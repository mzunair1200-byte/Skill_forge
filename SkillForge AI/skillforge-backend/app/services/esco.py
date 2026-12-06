"""ESCO occupation data for each career (plan Phase F5), read from data/esco/esco_careers.json.

The file is made by scripts/fetch_esco.py. ESCO is published by the European Commission and free to reuse with the
credit line "ESCO, European Commission"; the app always shows that source. Without the file, careers simply have no
ESCO section.
"""

import json
from functools import lru_cache
from pathlib import Path

ESCO_FILE = Path(__file__).resolve().parents[2] / "data" / "esco" / "esco_careers.json"
MAX_TASKS = 8  # essential ESCO skills shown per occupation ("what the job involves")
MAX_ALT_TITLES = 6


@lru_cache(maxsize=1)
def _load(path: str) -> dict:
    p = Path(path)
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


def esco_for(role_id: str, path: Path = ESCO_FILE) -> dict | None:
    """{source, occupations: [{title, match, description, alternative_titles, essential_skills, url}]} or None."""
    data = _load(str(path))
    career = data.get("careers", {}).get(role_id)
    if not career:
        return None
    return {
        "source": "ESCO, European Commission",
        "source_url": data.get("source", {}).get("url", "https://esco.ec.europa.eu"),
        "occupations": [
            {
                "title": o["title"],
                "match": o["match"],  # "same" job, or the "closest" ESCO occupation (newer jobs aren't in ESCO)
                "description": o["description"],
                "alternative_titles": o["alternative_titles"][:MAX_ALT_TITLES],
                "essential_skills": [s["title"] for s in o["essential_skills"]][:MAX_TASKS],
                "essential_count": len(o["essential_skills"]),
                "optional_count": len(o["optional_skills"]),
                "url": o["uri"],
            }
            for o in career["occupations"]
        ],
    }
