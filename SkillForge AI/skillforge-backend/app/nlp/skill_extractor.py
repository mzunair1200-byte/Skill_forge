"""Skill extraction from resume sections (SRDS Table 5.4: SkillExtractor, 5.6.2).

1. spaCy PhraseMatcher over every dictionary name and alias, case-insensitive (attr LOWER).
   Names flagged `case_sensitive` (Go, C, R, Swift) use a second matcher on exact text (attr ORTH) and only
   count inside the Skills section, so "Go-to-market" in a job description is not the Go language.
   Overlapping hits keep the longest span ("C++" beats "C").
2. Extra candidates: what is left of the Skills section after removing exact hits, split on commas, bullets,
   pipes etc. These go to the normalizer, which maps them by embedding similarity or flags/drops them.
3. Negation / intent (team document: only skills the resume supports): a mention is left out when the words just
   before it, in the same sentence, say the person doesn't know it or only plans to learn it ("no experience with
   Java", "not familiar with", "currently learning Docker", "planning to learn", "want to learn"). A contrast word
   ("but", "however", ...) ends the negated part: "No Java but strong Python" keeps Python.
4. (2026-12-04) Implied skills, resume analysis only (`implied=True`): phrases such as "built dashboards" or "led a
   team of 4" suggest a general skill (app/nlp/implied_skills.py); the normalizer flags them for review.
5. (2026-12-04) A resume without a Skills heading: lines that look like a skills list (3+ short items, 2+ of them
   known skills) are read like a Skills section, so unknown items on them still reach the normalizer.
6. (2026-12-04) Urdu: the Urdu comma, full stop and semicolon are read as their English versions (same length, so
   positions stay right), so "پائتھن، SQL" splits like "Python, SQL"; Urdu names of skills are aliases in skills.json.
"""

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from app.nlp.implied_skills import IMPLIED_RULES
from app.nlp.skill_dictionary import SkillDictionary

if TYPE_CHECKING:  # spaCy takes ~15 s to import: only the background model loader imports it
    from spacy.language import Language

_SPLIT = re.compile(r"[,;|•●▪◦·\n\t]+|\s+-\s+|\s+and\s+|\(|\)")
# Urdu punctuation -> the English character of the same length (keeps every position in the text the same).
_URDU_PUNCT = str.maketrans({"،": ",", "۔": ".", "؛": ";", "؟": "?"})
_LABEL = re.compile(r"^[A-Za-z &/]{2,30}:\s*")
_HIT = "\x00"  # marks where an exact match was removed from a chunk
# Generic words: category labels in skills tables ("Programming | Python, R") and filler.
_NOISE = {
    "and", "etc", "others", "other", "tools", "skills", "languages", "frameworks", "libraries", "technologies",
    "databases", "platforms", "familiar", "basic", "basics", "intermediate", "advanced", "proficient", "expert",
    "knowledge", "experience", "including", "with", "of", "in", "the", "a", "programming", "analysis",
    "visualization", "visualisation", "development", "design", "data", "web", "frontend", "backend", "mobile",
    "cloud", "devops", "testing", "ai", "soft", "technical", "core", "concepts", "fundamentals", "software",
    "engineering", "management", "systems", "operating", "tooling", "stack",
}
# Proficiency words removed from a candidate before matching ("Docker basics" -> "Docker").
_FILLER = re.compile(
    r"\b(basics?|fundamentals|familiar(ity)? with|knowledge of|beginner|intermediate|advanced|proficient in|"
    r"hands[- ]on|exposure to|working knowledge|understanding of)\b",
    re.I,
)

# ---------- negation / intent ----------
# Sentence end: . ! ? followed by space (not "Node.js"), or ; or a new line.
_SENTENCE_END = re.compile(r"[.!?](?=\s)|[;\n]")
_CONTRAST = re.compile(r"\b(?:but|however|although|though|whereas|while|except)\b", re.I)
_NEGATION_WINDOW = 8  # words before the mention that are checked for a negation phrase
_NEGATION = re.compile(
    r"\b(?:"
    r"no(?:\s+prior|\s+real|\s+practical|\s+professional)?\s+(?:experience|knowledge|exposure)"
    r"|without\s+(?:any\s+)?(?:experience|knowledge)"
    r"|not\s+(?:yet\s+)?(?:familiar|experienced|proficient|comfortable)"
    r"|unfamiliar"
    r"|never\s+(?:used|worked|learned|learnt)"
    r"|(?:do\s+not|don'?t|does\s+not|doesn'?t)\s+(?:know|have)"
    r"|currently\s+(?:learning|studying)"
    r"|(?:plan|plans|planning|want|wants|wanting|would\s+like|hope|hoping|aim|aiming|intend|intending|"
    r"eager|keen|looking\s+forward)\s+to\s+(?:learn|study|start)"
    r"|interested\s+in\s+learning"
    r")\b",
    re.I,
)
# A line or sentence that starts with "Learning" / "Currently learning" (e.g. "Learning: Docker, Kubernetes").
# Anchored to the start so "Machine Learning: TensorFlow" is not affected.
_LEARNING_LABEL = re.compile(r"^\W*(?:currently\s+)?(?:learning|studying|to\s+learn)\b", re.I)


# For implied-skill phrases the verb is part of the phrase ("led a team"), so a plain "never" / "not" / "didn't"
# right before it negates it: "I have never led a team".
_NOT_BEFORE = re.compile(r"\b(?:never|not|no|didn'?t|haven'?t|hasn'?t|without)\s+(?:\w+\s+)?$", re.I)


def is_negated(text: str, pos: int) -> bool:
    """True if the mention starting at `pos` in `text` is said to be unknown or only planned."""
    start = 0
    for m in _SENTENCE_END.finditer(text, 0, pos):
        start = m.end()
    clause = _CONTRAST.split(text[start:pos])[-1]
    if _LEARNING_LABEL.search(clause):
        return True
    window = " ".join(clause.split()[-_NEGATION_WINDOW:])
    return bool(_NEGATION.search(window))


@dataclass(frozen=True)
class Candidate:
    text: str  # as written in the resume
    section: str  # resume section where it was found
    skill_id: str | None = None  # set for exact dictionary hits
    implied: bool = False  # found through what the person did ("built dashboards"), not by name


class SkillExtractor:
    def __init__(self, dictionary: SkillDictionary, nlp: "Language") -> None:
        from spacy.matcher import PhraseMatcher
        from spacy.util import filter_spans

        self._filter_spans = filter_spans
        self.dictionary = dictionary
        self.nlp = nlp
        self._lower = PhraseMatcher(nlp.vocab, attr="LOWER")
        self._exact = PhraseMatcher(nlp.vocab, attr="ORTH")
        lower_patterns: dict[str, list] = {}
        exact_patterns: dict[str, list] = {}
        for term in dictionary.terms():
            target = exact_patterns if term.case_sensitive else lower_patterns
            target.setdefault(term.skill_id, []).append(nlp.make_doc(term.text))
        for skill_id, patterns in lower_patterns.items():
            self._lower.add(skill_id, patterns)
        for skill_id, patterns in exact_patterns.items():
            self._exact.add(skill_id, patterns)

    def find_exact(self, text: str, section: str = "other") -> list[Candidate]:
        """Dictionary skills mentioned in `text` (one Candidate per hit), leaving out negated mentions."""
        return [c for c, negated in self._find(text.translate(_URDU_PUNCT), section) if not negated]

    def _find(self, text: str, section: str) -> list[tuple[Candidate, bool]]:
        """Every dictionary hit with a flag: True when the mention is negated ("no experience with Java")."""
        doc = self.nlp.make_doc(text)
        spans = []
        for match_id, start, end in self._lower(doc):
            spans.append(doc[start:end])
            spans[-1].label_ = self.nlp.vocab.strings[match_id]
        if section == "skills":
            for match_id, start, end in self._exact(doc):
                spans.append(doc[start:end])
                spans[-1].label_ = self.nlp.vocab.strings[match_id]
        return [
            (Candidate(span.text, section, span.label_), is_negated(text, span.start_char))
            for span in self._filter_spans(spans)
        ]

    def extract(
        self,
        sections: dict[str, str],
        header: str = "",
        skipped: list[Candidate] | None = None,
        implied: bool = False,
    ) -> list[Candidate]:
        """`header` is the text before the first heading; a resume with no headings is all header.

        Negated mentions are left out; pass a list as `skipped` to collect them (used for the analysis stages).
        `implied=True` (resume analysis only) also returns general skills suggested by what the person did.
        """
        candidates: list[Candidate] = []
        parts = {name: text.translate(_URDU_PUNCT) for name, text in sections.items()}
        if header.strip():
            parts["other"] = (parts.get("other", "") + "\n" + header.translate(_URDU_PUNCT)).strip()
        has_skills_section = bool(parts.get("skills", "").strip())
        for section, text in parts.items():
            if not text.strip():
                continue
            found = self._find(text, section)
            if implied and section != "skills":
                candidates.extend(self._implied(text, section, {c.skill_id for c, _ in found}, skipped))
            if not has_skills_section and section != "skills":
                for line in text.split("\n"):
                    line_hits = [c for c, _ in self._find(line, section)]
                    if _looks_like_skill_list(line, line_hits):
                        candidates.extend(self._leftover_terms(line, line_hits, skipped))
            hits = [c for c, negated in found if not negated]
            candidates.extend(hits)
            if skipped is not None:
                skipped.extend(c for c, negated in found if negated)
            if section == "skills":
                # all hits (negated too) are removed first, so "Learning: Docker" doesn't come back as a leftover
                candidates.extend(self._leftover_terms(text, [c for c, _ in found], skipped))
        return candidates

    def _implied(
        self, text: str, section: str, named: set[str | None], skipped: list[Candidate] | None
    ) -> list[Candidate]:
        """General skills suggested by phrases in `text`, except skills the same section already names."""
        out: list[Candidate] = []
        seen: set[str] = set()
        for rule in IMPLIED_RULES:
            if rule.skill_id in named or rule.skill_id in seen or self.dictionary.get(rule.skill_id) is None:
                continue
            for m in rule.pattern.finditer(text):
                phrase = " ".join(m.group(0).split())
                if is_negated(text, m.start()) or _NOT_BEFORE.search(text[max(0, m.start() - 40):m.start()]):
                    if skipped is not None:
                        skipped.append(Candidate(phrase, section, rule.skill_id, implied=True))
                    continue
                seen.add(rule.skill_id)
                out.append(Candidate(phrase, section, rule.skill_id, implied=True))
                break
        return out

    def _leftover_terms(
        self, text: str, hits: list[Candidate], skipped: list[Candidate] | None = None
    ) -> list[Candidate]:
        remaining = text
        for hit in sorted(hits, key=lambda h: len(h.text), reverse=True):
            remaining = re.sub(rf"(?<!\w){re.escape(hit.text)}(?!\w)", _HIT, remaining)
        out: list[Candidate] = []
        seen: set[str] = set()
        for raw_line in remaining.split("\n"):
            raw_line = raw_line.strip()
            label = _LABEL.match(raw_line)
            offset = label.end() if label else 0
            line = raw_line[offset:]
            for chunk, pos in _chunks(line):
                if _HIT in chunk:
                    continue  # the chunk was already explained by an exact match ("Postgres DB" -> Postgres)
                term = _FILLER.sub(" ", chunk)
                term = re.sub(r"\s+", " ", term).strip(" .:/-*+&")
                words = term.split()
                if not (2 <= len(term) <= 40 and 1 <= len(words) <= 4) or not re.search(r"[A-Za-z]", term):
                    continue
                if term.lower() in _NOISE or all(w.lower() in _NOISE for w in words):
                    continue
                # checked at the chunk's end, so "No experience with Rust" as one chunk counts as negated too
                if is_negated(raw_line, offset + pos + len(chunk)):
                    if skipped is not None:
                        skipped.append(Candidate(term, "skills"))
                    continue
                if term.lower() not in seen:
                    seen.add(term.lower())
                    out.append(Candidate(term, "skills"))
        return out


def _looks_like_skill_list(line: str, hits: list[Candidate]) -> bool:
    """A line such as "Python, Docker, Kubernetes, Grafna" outside a Skills section: 3+ short items separated by
    commas, pipes or bullets, and 2+ of them known skills. Sentences ("I used Python and Docker to ...") don't count."""
    body = _LABEL.sub("", line.strip(), count=1)
    items = [c.strip() for c, _ in _chunks(body) if c.strip()]
    if len(items) < 3 or len(hits) < 2:
        return False
    if not re.search(r"[,|•●▪;]", body):
        return False
    return all(len(item.split()) <= 4 for item in items)


def _chunks(line: str):
    """`_SPLIT.split(line)` with each piece's start position."""
    pos = 0
    for sep in _SPLIT.finditer(line):
        yield line[pos:sep.start()], pos
        pos = sep.end()
    yield line[pos:], pos
