"""Turn the Education, Experience and Projects sections into records (FR-12, FR-19).

Heuristic and forgiving: resumes vary a lot, so anything not recognised is simply left out, and the user
can see (and later edit) the result on the Profile page. Each entry starts at a blank line, or at a
non-bullet line that follows bullet lines.
"""

import re
from dataclasses import dataclass, field

from app.services.resume_analyzer.ats_scorer import BULLET_LINE, MONTH_DATE, NUMERIC_DATE, YEAR

_DATE = rf"({MONTH_DATE.pattern}|{NUMERIC_DATE.pattern}|\b(19|20)\d{{2}}\b)"
_RANGE = re.compile(rf"{_DATE}\s*(-|–|—|to|until)\s*({_DATE}|present|current|now|ongoing|date)", re.I)
_PRESENT = re.compile(r"^(present|current|now|ongoing|date)$", re.I)
_URL = re.compile(r"(https?://\S+|www\.\S+|github\.com/\S+|gitlab\.com/\S+)", re.I)
_INSTITUTION = re.compile(r"\b(university|college|institute|school|academy|campus|polytechnic)\b", re.I)
_DEGREE = re.compile(
    r"\b(bachelor'?s?|master'?s?|doctorate|ph\.?\s?d|b\.?\s?sc?|m\.?\s?sc?|bs[a-z]{0,2}|ms[a-z]{0,2}|bba|mba|"
    r"b\.?e|m\.?e|bcs|mcs|associate|diploma|intermediate|matric(ulation)?|f\.?\s?sc|ics|a[- ]levels?|"
    r"o[- ]levels?|high school)\b",
    re.I,
)
_TITLE_SPLIT = re.compile(r"\s+(?:at|@)\s+|\s+[|–—-]\s+|,\s+")
_PART_SPLIT = re.compile(r"\s+[|–—-]\s+|,\s+|\s+at\s+")
_MAX_ENTRIES = 10


@dataclass
class EducationEntry:
    institution: str = ""
    degree: str = ""
    field: str = ""
    start_year: int | None = None
    end_year: int | None = None


@dataclass
class ExperienceEntry:
    title: str = ""
    organization: str = ""
    type: str = "job"
    start_date: str = ""
    end_date: str | None = None
    description: str = ""


@dataclass
class ProjectEntry:
    title: str = ""
    description: str = ""
    link: str | None = None
    skills: list[str] = field(default_factory=list)


def split_entries(text: str) -> list[list[str]]:
    entries: list[list[str]] = []
    current: list[str] = []
    last_was_bullet = False
    for raw in text.split("\n"):
        line = raw.strip()
        is_bullet = bool(BULLET_LINE.match(line))
        if not line or (not is_bullet and last_was_bullet):
            if current:
                entries.append(current)
            current = []
        if line:
            current.append(line)
            last_was_bullet = is_bullet
        else:
            last_was_bullet = False
    if current:
        entries.append(current)
    return entries[:_MAX_ENTRIES]


def parse_education(text: str) -> list[EducationEntry]:
    # Education entries rarely use bullets: also start a new entry when a second degree or institution line appears.
    groups: list[list[str]] = []
    for entry in split_entries(text):
        group: list[str] = []
        for line in entry:
            starts_new = bool(_DEGREE.search(line) and any(_DEGREE.search(x) for x in group)) or bool(
                _INSTITUTION.search(line) and any(_INSTITUTION.search(x) for x in group)
            )
            if starts_new and group:
                groups.append(group)
                group = []
            group.append(line)
        if group:
            groups.append(group)

    results: list[EducationEntry] = []
    for group in groups[:_MAX_ENTRIES]:
        joined = " ".join(group)
        # "BS Computer Science - Northfield University" holds both parts: split such lines first.
        parts = [p for line in group for p in _PART_SPLIT.split(_strip_dates(line)) if p.strip()]
        institution = next((p.strip() for p in parts if _INSTITUTION.search(p)), "")
        degree_part = next((p.strip() for p in parts if _DEGREE.search(p) and not _INSTITUTION.search(p)), "")
        if not institution and not degree_part:
            continue
        degree, field_name = _split_degree(degree_part) if degree_part else ("", "")
        years = sorted(int(y.group()) for y in YEAR.finditer(joined))
        results.append(EducationEntry(
            institution=_clip(institution),
            degree=_clip(degree),
            field=_clip(field_name),
            start_year=years[0] if len(years) >= 2 else None,
            end_year=years[-1] if years else None,
        ))
    return results


def parse_experience(text: str) -> list[ExperienceEntry]:
    results: list[ExperienceEntry] = []
    for entry in split_entries(text):
        header = [x for x in entry if not BULLET_LINE.match(x)]
        bullets = [BULLET_LINE.sub("", x) for x in entry if BULLET_LINE.match(x)]
        if not header:
            continue
        start, end = _date_range(" ".join(header) or " ".join(entry))
        clean_header = [h for h in (_strip_dates(x) for x in header) if h]
        if not clean_header:
            continue
        title, org = _split_title(clean_header[0])
        if not org and len(clean_header) > 1:
            org = clean_header[1]
        extra = clean_header[2:] if len(clean_header) > 2 else []
        lowered = title.lower()
        kind = ("internship" if "intern" in lowered else "freelance" if "freelanc" in lowered
                else "research" if "research" in lowered else "job")
        results.append(ExperienceEntry(
            title=_clip(title), organization=_clip(org), type=kind,
            start_date=start or "", end_date=end,
            description="\n".join(bullets or extra)[:2000],
        ))
    return results


def parse_projects(text: str, find_skills) -> list[ProjectEntry]:
    """`find_skills(text) -> list[str]` returns dictionary skill names mentioned in the text."""
    results: list[ProjectEntry] = []
    for entry in split_entries(text):
        joined = "\n".join(entry)
        link_match = _URL.search(joined)
        first = BULLET_LINE.sub("", entry[0])
        title = _strip_dates(_URL.sub("", first)).strip(" |–—-:")
        title = re.split(r"\s+[|–—]\s+|:\s", title)[0].strip()
        rest = [BULLET_LINE.sub("", x) for x in entry[1:]]
        if not title:
            continue
        results.append(ProjectEntry(
            title=_clip(title),
            description="\n".join(rest)[:2000],
            link=link_match.group(0).rstrip(").,") if link_match else None,
            skills=find_skills(joined)[:15],
        ))
    return results


# ---------- helpers ----------

def _date_range(text: str) -> tuple[str | None, str | None]:
    match = _RANGE.search(text)
    if match:
        parts = re.split(r"\s*(?:-|–|—|\bto\b|\buntil\b)\s*", match.group(0), maxsplit=1, flags=re.I)
        start = parts[0].strip()
        end = parts[1].strip() if len(parts) > 1 else None
        return start, None if end is None or _PRESENT.match(end) else end
    single = MONTH_DATE.search(text) or NUMERIC_DATE.search(text) or YEAR.search(text)
    return (single.group(0), None) if single else (None, None)


def _strip_dates(text: str) -> str:
    text = _RANGE.sub("", text)
    text = MONTH_DATE.sub("", text)
    text = NUMERIC_DATE.sub("", text)
    text = re.sub(r"\b(19|20)\d{2}\b", "", text)
    text = re.sub(r"\(\s*\)|\bGPA\b.*$|\bCGPA\b.*$", "", text, flags=re.I)
    return re.sub(r"\s{2,}", " ", text).strip(" ,|–—-:()")


def _split_title(line: str) -> tuple[str, str]:
    parts = [p.strip() for p in _TITLE_SPLIT.split(line, maxsplit=1) if p.strip()]
    if len(parts) == 2:
        return parts[0], parts[1]
    return line, ""


def _split_degree(text: str) -> tuple[str, str]:
    """'Bachelor of Science in Computer Science' -> (Bachelor of Science, Computer Science);
    'BS Computer Science' -> (BS, Computer Science); 'Intermediate (Pre-Engineering)' -> (Intermediate, Pre-Engineering)."""
    text = text.strip(" ,|")
    match = re.search(r"\s+in\s+(.+)$", text, re.I)
    if match:
        return text[: match.start()].strip(" ,"), match.group(1).strip(" ,")
    match = re.match(r"^(.+?)\s*\((.+)\)\s*$", text)
    if match:
        return match.group(1).strip(), match.group(2).strip()
    found = _DEGREE.search(text)
    if found and found.start() == 0:
        rest = text[found.end():].strip(" .,:-–")
        if re.match(r"^of\s", rest, re.I):  # "Bachelor of Science" with no field
            return text, ""
        return found.group(0).strip(), rest
    return text, ""


def _clip(value: str, limit: int = 200) -> str:
    return value.strip()[:limit]
