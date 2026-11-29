"""Resume section detection (SRDS 5.6.1).

A heading is a short line (<= 5 words) whose text, ignoring case, bullets and a trailing colon, is a known
section name. "Skills: Python, Java" also starts the skills section with the rest of the line as content.
Text before the first heading is the "header" (usually name and contact details).
"""

import re
from dataclasses import dataclass, field

_HEADINGS: dict[str, tuple[str, ...]] = {
    "summary": (
        "summary", "professional summary", "career summary", "profile", "professional profile", "objective",
        "career objective", "about me", "about", "personal statement", "overview",
    ),
    "skills": (
        "skills", "technical skills", "key skills", "core skills", "core competencies", "competencies",
        "technologies", "tech stack", "tools and technologies", "skills and tools", "technical proficiencies",
        "skills and abilities", "areas of expertise", "expertise", "programming languages",
    ),
    "experience": (
        "experience", "work experience", "professional experience", "employment", "employment history",
        "work history", "career history", "internships", "internship", "relevant experience",
        "industry experience",
    ),
    "education": ("education", "academic background", "academics", "qualifications", "academic qualifications",
                  "education and training"),
    "projects": ("projects", "personal projects", "academic projects", "key projects", "selected projects",
                 "project experience", "final year project", "portfolio"),
    "certifications": ("certifications", "certificates", "licenses and certifications", "courses",
                       "training", "certifications and courses", "awards and certifications"),
    "other": ("achievements", "awards", "honors", "publications", "languages", "interests", "hobbies",
              "volunteering", "volunteer experience", "extracurricular activities", "activities", "references"),
}
_LOOKUP = {name: section for section, names in _HEADINGS.items() for name in names}
_STRIP = re.compile(r"^[\s#•\-*–:|]+|[\s:|\-–]+$")
STANDARD_SECTIONS = ("summary", "skills", "experience", "education", "projects", "certifications")


@dataclass
class Sections:
    header: str = ""
    by_name: dict[str, str] = field(default_factory=dict)
    headings: list[str] = field(default_factory=list)  # canonical names in the order found

    def get(self, name: str) -> str:
        return self.by_name.get(name, "")

    def has(self, name: str) -> bool:
        return bool(self.by_name.get(name, "").strip()) or name in self.headings

    @property
    def standard_heading_count(self) -> int:
        return len({h for h in self.headings if h in STANDARD_SECTIONS})


def heading_of(line: str) -> tuple[str, str] | None:
    """(section, inline content) if the line is a section heading, else None."""
    stripped = line.strip()
    if not stripped or len(stripped) > 60:
        return None
    key = _heading_key(stripped)
    if key in _LOOKUP:
        return _LOOKUP[key], ""
    head, colon, rest = stripped.partition(":")
    # "Skills: Python, Java" starts a section, but "Languages: Python, Java" inside Skills is just a label.
    if colon and rest.strip() and _LOOKUP.get(_heading_key(head), "other") != "other":
        return _LOOKUP[_heading_key(head)], rest.strip()
    return None


def _heading_key(text: str) -> str:
    key = _STRIP.sub("", text).lower().replace("&", "and")
    key = re.sub(r"\s+", " ", key)
    return key if len(key.split()) <= 5 else ""


def split_sections(text: str) -> Sections:
    result = Sections()
    current: str | None = None
    buffers: dict[str, list[str]] = {}
    header_lines: list[str] = []

    for line in text.split("\n"):
        found = heading_of(line)
        if found:
            current, inline = found
            result.headings.append(current)
            buffers.setdefault(current, [])
            if inline:
                buffers[current].append(inline)
            continue
        if current is None:
            header_lines.append(line)
        else:
            buffers[current].append(line)

    result.header = "\n".join(header_lines).strip()
    result.by_name = {name: "\n".join(lines).strip() for name, lines in buffers.items()}
    return result
