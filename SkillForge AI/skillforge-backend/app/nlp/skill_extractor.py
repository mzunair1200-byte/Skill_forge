"""Skill extraction from resume sections (SRDS Table 5.4: SkillExtractor, 5.6.2).

1. spaCy PhraseMatcher over every dictionary name and alias, case-insensitive (attr LOWER).
   Names flagged `case_sensitive` (Go, C, R, Swift) use a second matcher on exact text (attr ORTH) and only
   count inside the Skills section, so "Go-to-market" in a job description is not the Go language.
   Overlapping hits keep the longest span ("C++" beats "C").
2. Extra candidates: what is left of the Skills section after removing exact hits, split on commas, bullets,
   pipes etc. These go to the normalizer, which maps them by embedding similarity or flags/drops them.
"""

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from app.nlp.skill_dictionary import SkillDictionary

if TYPE_CHECKING:  # spaCy takes ~15 s to import: only the background model loader imports it
    from spacy.language import Language

_SPLIT = re.compile(r"[,;|•●▪◦·\n\t]+|\s+-\s+|\s+and\s+|\(|\)")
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


@dataclass(frozen=True)
class Candidate:
    text: str  # as written in the resume
    section: str  # resume section where it was found
    skill_id: str | None = None  # set for exact dictionary hits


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
        """Dictionary skills mentioned in `text` (one Candidate per hit)."""
        doc = self.nlp.make_doc(text)
        spans = []
        for match_id, start, end in self._lower(doc):
            spans.append(doc[start:end])
            spans[-1].label_ = self.nlp.vocab.strings[match_id]
        if section == "skills":
            for match_id, start, end in self._exact(doc):
                spans.append(doc[start:end])
                spans[-1].label_ = self.nlp.vocab.strings[match_id]
        return [Candidate(span.text, section, span.label_) for span in self._filter_spans(spans)]

    def extract(self, sections: dict[str, str], header: str = "") -> list[Candidate]:
        """`header` is the text before the first heading; a resume with no headings is all header."""
        candidates: list[Candidate] = []
        parts = dict(sections)
        if header.strip():
            parts["other"] = (parts.get("other", "") + "\n" + header).strip()
        for section, text in parts.items():
            if not text.strip():
                continue
            hits = self.find_exact(text, section)
            candidates.extend(hits)
            if section == "skills":
                candidates.extend(self._leftover_terms(text, hits))
        return candidates

    def _leftover_terms(self, text: str, hits: list[Candidate]) -> list[Candidate]:
        remaining = text
        for hit in sorted(hits, key=lambda h: len(h.text), reverse=True):
            remaining = re.sub(rf"(?<!\w){re.escape(hit.text)}(?!\w)", _HIT, remaining)
        out: list[Candidate] = []
        seen: set[str] = set()
        for line in remaining.split("\n"):
            line = _LABEL.sub("", line.strip())
            for chunk in _SPLIT.split(line):
                if _HIT in chunk:
                    continue  # the chunk was already explained by an exact match ("Postgres DB" -> Postgres)
                term = _FILLER.sub(" ", chunk)
                term = re.sub(r"\s+", " ", term).strip(" .:/-*+&")
                words = term.split()
                if not (2 <= len(term) <= 40 and 1 <= len(words) <= 4) or not re.search(r"[A-Za-z]", term):
                    continue
                if term.lower() in _NOISE or all(w.lower() in _NOISE for w in words):
                    continue
                if term.lower() not in seen:
                    seen.add(term.lower())
                    out.append(Candidate(term, "skills"))
        return out
