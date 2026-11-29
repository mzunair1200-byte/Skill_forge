"""ATS score (SRDS Algorithm 5.1, Table 5.15, FR-16/17).

Five criteria, four checks each; a criterion's score = passed / 4. Total = round(100 * sum(weight * score)).
Every criterion below ATS_LOW_SCORE gets one suggestion naming the failed checks in plain words
(severity high < 0.5, medium < ATS_LOW_SCORE).
"""

import re
from dataclasses import dataclass

from app.config import ScoringConfig
from app.services.resume_analyzer.sections import Sections, heading_of
from app.services.resume_analyzer.text_extractor import ExtractedDoc

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
PHONE = re.compile(r"\+?\d[\d\s().-]{8,}\d")
LINK = re.compile(r"(linkedin\.com|github\.com|gitlab\.com|behance\.net|dribbble\.com|https?://|www\.)", re.I)
_MONTH = r"(jan(uary)?|feb(ruary)?|mar(ch)?|apr(il)?|may|june?|july?|aug(ust)?|sep(t(ember)?)?|oct(ober)?|nov(ember)?|dec(ember)?)"
MONTH_DATE = re.compile(rf"\b{_MONTH}\.?,?\s+(19|20)\d{{2}}\b", re.I)
NUMERIC_DATE = re.compile(r"\b((0?[1-9]|1[0-2])[/.-](19|20)\d{2}|(19|20)\d{2}[/.-](0[1-9]|1[0-2]))\b")
YEAR = re.compile(r"\b(19|20)\d{2}\b")
BULLET_LINE = re.compile(r"^\s*([•●▪◦‣∙·■➢➤►▶✓✔*–-]|\d{1,2}[.)])\s+")
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")
_NUMBER = re.compile(r"(?<![\w/.-])(\d[\d,]*(\.\d+)?)(\s*(%|percent|k\b|m\b|x\b|\+))?", re.I)

CRITERIA_TITLES = {
    "section_availability": "Add the missing sections",
    "contact_information": "Complete your contact details",
    "structure_formatting": "Make the layout easier for ATS software to read",
    "readability": "Make your resume easier to scan",
    "skills_experience": "Show more evidence of your skills",
}


@dataclass
class Check:
    passed: bool
    advice: str  # shown when the check fails


@dataclass
class AtsScore:
    total: int
    criteria: dict[str, int]  # 0-100 per criterion
    suggestions: list[dict]
    checks: dict[str, list[Check]]


def score_resume(doc: ExtractedDoc, sections: Sections, recognised_skills: int, config: ScoringConfig) -> AtsScore:
    checks = {
        "section_availability": _section_checks(doc, sections),
        "contact_information": _contact_checks(doc),
        "structure_formatting": _structure_checks(doc, sections),
        "readability": _readability_checks(doc),
        "skills_experience": _content_checks(sections, recognised_skills),
    }
    fractions = {name: sum(c.passed for c in cs) / len(cs) for name, cs in checks.items()}
    total = round(100 * sum(config.ATS_WEIGHTS[name] * value for name, value in fractions.items()))
    suggestions = []
    for name, value in fractions.items():
        if value < config.ATS_LOW_SCORE:
            failed = [c.advice for c in checks[name] if not c.passed]
            suggestions.append({
                "criterion": name,
                "severity": "high" if value < 0.5 else "medium",
                "title": CRITERIA_TITLES[name],
                "message": " ".join(failed),
            })
    order = {"high": 0, "medium": 1, "low": 2}
    suggestions.sort(key=lambda s: order[s["severity"]])
    return AtsScore(
        total=max(0, min(100, total)),
        criteria={name: round(100 * value) for name, value in fractions.items()},
        suggestions=suggestions,
        checks=checks,
    )


# ---------- criteria ----------

def _section_checks(doc: ExtractedDoc, s: Sections) -> list[Check]:
    return [
        Check(s.has("skills"), "Add a Skills section that lists your technical skills."),
        Check(s.has("experience") or s.has("projects"),
              "Add an Experience or Projects section that shows what you have worked on."),
        Check(s.has("education"), "Add an Education section with your degree and university."),
        Check(bool(EMAIL.search(doc.text) or PHONE.search(doc.text)),
              "Put your email address and phone number at the top."),
    ]


def _contact_checks(doc: ExtractedDoc) -> list[Check]:
    return [
        Check(_first_line_is_name(doc.text), "Start the resume with your full name on its own line."),
        Check(bool(EMAIL.search(doc.text)), "Add a professional email address."),
        Check(_has_phone(doc.text), "Add a phone number."),
        Check(bool(LINK.search(doc.text)), "Add a link to your LinkedIn, GitHub or portfolio."),
    ]


def _structure_checks(doc: ExtractedDoc, s: Sections) -> list[Check]:
    tokens = doc.text.split()
    readable = sum(1 for t in tokens if sum(ch.isalnum() for ch in t) >= len(t) / 2)
    month, numeric = bool(MONTH_DATE.search(doc.text)), bool(NUMERIC_DATE.search(doc.text))
    pages_ok = doc.file_type != "pdf" or all(n >= 20 for n in doc.page_word_counts)
    return [
        Check(bool(tokens) and readable / len(tokens) >= 0.8,
              "Some text could not be read. Avoid unusual fonts, symbols and text inside images."),
        Check(s.standard_heading_count >= 3,
              "Use clear standard headings such as Summary, Skills, Experience, Projects and Education."),
        Check(bool(YEAR.search(doc.text)) and not (month and numeric),
              "Write all dates in one format, for example 'Jan 2024 - Present'."),
        Check(pages_ok, "A page has almost no readable text. Don't use scanned pages or images of text."),
    ]


def _readability_checks(doc: ExtractedDoc) -> list[Check]:
    lines = doc.text.split("\n")
    blocks = _blocks(lines)
    sentences = [s for b in blocks for s in _SENTENCE_END.split(b) if s.split()]
    avg = sum(len(s.split()) for s in sentences) / len(sentences) if sentences else 0
    words = doc.word_count
    return [
        Check(sum(1 for ln in lines if BULLET_LINE.match(ln)) >= 3,
              "Use bullet points to list your responsibilities and achievements."),
        Check(0 < avg <= 25, "Use shorter sentences (25 words or fewer)."),
        Check(all(len(b.split()) <= 80 for b in blocks), "Break long paragraphs into short bullet points."),
        Check(300 <= words <= 1200,
              f"Aim for 300 to 1,200 words (yours has about {words}). "
              + ("Add more detail about your work and projects." if words < 300 else "Cut older or less relevant detail.")),
    ]


def _content_checks(s: Sections, recognised_skills: int) -> list[Check]:
    work = "\n".join(x for x in (s.get("experience"), s.get("projects")) if x)
    return [
        Check(s.has("skills"), "List your skills in their own section so ATS software can find them."),
        Check(recognised_skills >= 5,
              "Name more specific tools and technologies (for example Python, React, SQL, Docker)."),
        Check(bool(YEAR.search(work)), "Add start and end dates to your experience and projects."),
        Check(_has_measurable_result(work), "Add numbers that show results, such as '30% faster' or '500 users'."),
    ]


# ---------- helpers ----------

def _first_line_is_name(text: str) -> bool:
    first = next((ln.strip() for ln in text.split("\n") if ln.strip()), "")
    words = first.replace(",", " ").split()
    if not 2 <= len(words) <= 4 or len(first) > 40 or heading_of(first):
        return False
    return all(re.fullmatch(r"[A-Z][A-Za-z.'-]*", w) for w in words)


def _has_phone(text: str) -> bool:
    return any(10 <= sum(ch.isdigit() for ch in m.group()) <= 15 for m in PHONE.finditer(text))


def _has_measurable_result(text: str) -> bool:
    for match in _NUMBER.finditer(text):
        value = match.group(1).replace(",", "")
        if match.group(4):  # %, k, m, x, +
            return True
        if re.fullmatch(r"(19|20)\d{2}", value):
            continue  # a year, not a result
        if value.isdigit() and int(value) <= 12 and MONTH_DATE.search(text[max(0, match.start() - 10): match.end() + 6]):
            continue
        return True
    return False


def _blocks(lines: list[str]) -> list[str]:
    """Paragraph-like blocks: a new block starts at a blank line, a bullet or a heading."""
    blocks: list[list[str]] = []
    current: list[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped or BULLET_LINE.match(line) or heading_of(stripped):
            if current:
                blocks.append(current)
            current = [BULLET_LINE.sub("", stripped)] if stripped and not heading_of(stripped) else []
            continue
        current.append(stripped)
    if current:
        blocks.append(current)
    return [" ".join(b) for b in blocks if b]
