"""Download ESCO occupation data for the 29 SkillForge careers into data/esco/esco_careers.json (plan Phase F5).

ESCO (European Skills, Competences, Qualifications and Occupations) is published by the European Commission and is
free to reuse with a credit line: "ESCO, European Commission, https://esco.ec.europa.eu". For each career we keep the
matching ESCO occupation(s) with their description, other job titles and essential / optional skills.

ESCO has no occupation for some newer jobs (DevOps, cloud, MLOps, AI or blockchain engineer). Those careers use the
closest ESCO occupations and are marked "closest" so the app never claims more than ESCO says.

Run (needs internet):  .\\.venv\\Scripts\\python.exe scripts\\fetch_esco.py
"""

import json
import ssl
import sys
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

import certifi

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "esco" / "esco_careers.json"
API = "https://ec.europa.eu/esco/api"
LANG = "en"
MAX_ALT_TITLES = 12

# career -> [(ESCO occupation title, "same" | "closest")]; titles are looked up with the search API
CAREERS: dict[str, list[tuple[str, str]]] = {
    "role_fullstack_ai": [("software developer", "closest"), ("ICT intelligent systems designer", "closest")],
    "role_ml_engineer": [("ICT intelligent systems designer", "closest"), ("data scientist", "closest")],
    "role_cloud_devops": [("ICT system administrator", "closest"), ("integration engineer", "closest")],
    "role_data_scientist": [("data scientist", "same")],
    "role_frontend_architect": [("user interface developer", "same")],
    "role_backend_engineer": [("software developer", "closest")],
    "role_mobile_developer": [("mobile application developer", "same")],
    "role_data_analyst": [("data analyst", "same")],
    "role_cybersecurity_analyst": [("ICT security technician", "closest"), ("ethical hacker", "closest")],
    "role_data_engineer": [("data warehouse designer", "closest"), ("database developer", "closest")],
    "role_fullstack_developer": [("web developer", "same")],
    "role_ai_engineer": [("ICT intelligent systems designer", "closest"), ("software developer", "closest")],
    "role_mlops_engineer": [("ICT intelligent systems designer", "closest"), ("ICT system integration consultant", "closest")],
    "role_bi_analyst": [("data analyst", "closest"), ("business intelligence manager", "closest")],
    "role_cloud_engineer": [("ICT system architect", "closest"), ("ICT system administrator", "closest")],
    "role_devsecops_engineer": [("ICT security administrator", "closest"), ("ICT security technician", "closest")],
    "role_network_engineer": [("ICT network engineer", "same")],
    "role_it_support": [("ICT help desk agent", "same"), ("ICT system administrator", "same")],
    "role_database_administrator": [("database administrator", "same")],
    "role_qa_engineer": [("software tester", "same")],
    "role_android_developer": [("mobile application developer", "same")],
    "role_ios_developer": [("mobile application developer", "same")],
    "role_game_developer": [("digital games developer", "same")],
    "role_ui_ux_designer": [("user interface designer", "same"), ("user experience analyst", "same")],
    "role_product_manager": [("ICT product manager", "same")],
    "role_technical_writer": [("technical communicator", "same")],
    "role_blockchain_developer": [("software developer", "closest")],
    "role_wordpress_developer": [("web developer", "same")],
    "role_embedded_engineer": [("embedded systems software developer", "same")],
}

_ctx = ssl.create_default_context(cafile=certifi.where())  # the ESCO server's chain isn't in every default store


def _get(path: str, **params) -> dict:
    url = f"{API}/{path}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "SkillForge student project"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=40, context=_ctx) as res:
                return json.loads(res.read())
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))
    raise RuntimeError("unreachable")


def find_occupation(title: str) -> str:
    """The URI of the ESCO occupation whose preferred title is exactly `title`."""
    res = _get("search", text=title, type="occupation", language=LANG, limit=10)
    for hit in res["_embedded"]["results"]:
        if hit["title"].lower() == title.lower():
            return hit["uri"]
    raise SystemExit(f"ESCO has no occupation titled {title!r}; pick another in CAREERS")


def occupation(uri: str) -> dict:
    data = _get("resource/occupation", uri=uri, language=LANG)
    links = data.get("_links", {})

    def skills(key: str) -> list[dict]:
        return [{"title": s["title"], "uri": s["href"].split("uri=")[-1] if "uri=" in s.get("href", "") else s.get("uri", "")}
                for s in links.get(key, [])]

    return {
        "uri": uri,
        "title": data.get("title") or data.get("preferredLabel", {}).get(LANG, ""),
        "description": data.get("description", {}).get(LANG, {}).get("literal", "").strip(),
        "alternative_titles": data.get("alternativeLabel", {}).get(LANG, [])[:MAX_ALT_TITLES],
        "essential_skills": skills("hasEssentialSkill"),
        "optional_skills": skills("hasOptionalSkill"),
    }


def main() -> int:
    cache: dict[str, dict] = {}
    careers = {}
    for role_id, wanted in CAREERS.items():
        occs = []
        for title, match in wanted:
            if title not in cache:
                cache[title] = occupation(find_occupation(title))
                print(f"  {title}: {len(cache[title]['essential_skills'])} essential, "
                      f"{len(cache[title]['optional_skills'])} optional skills")
            occs.append({**cache[title], "match": match})
        careers[role_id] = {"occupations": occs}
    data = {
        "source": {
            "name": "ESCO (European Skills, Competences, Qualifications and Occupations)",
            "publisher": "European Commission",
            "url": "https://esco.ec.europa.eu",
            "licence_note": "ESCO is free to reuse, including commercially, with the credit line 'ESCO, European "
                            "Commission'. See https://esco.ec.europa.eu/en/about-esco/data-science-and-esco/terms-use",
            "fetched_at": date.today().isoformat(),
            "language": LANG,
        },
        "careers": careers,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {len(careers)} careers ({len(cache)} ESCO occupations) to {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
