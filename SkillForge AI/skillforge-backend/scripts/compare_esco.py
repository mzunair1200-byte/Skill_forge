"""Compare each career's skill list with ESCO (plan Phase F5) and write data/esco/esco_comparison.json.

Every ESCO skill title is mapped to a SkillForge dictionary skill the same way resume terms are: exact name or alias,
else the closest name / alias by meaning when the similarity is at least T_SKILL_MATCH (0.80). ESCO skills are often
broad ("perform data cleansing", "statistics"), so many map to nothing; those are counted, not guessed.

For each career the file lists:
- agreed:       our skills that ESCO also lists (essential or optional) for the matching occupation(s)
- suggestions:  dictionary skills ESCO marks essential / optional that our career doesn't list yet (team to review)
- unmatched:    how many ESCO skills have no dictionary skill (often broad tasks, not tools)

Run after fetch_esco.py:  .\\.venv\\Scripts\\python.exe scripts\\compare_esco.py
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.config import SCORING, get_settings  # noqa: E402
from app.db import SessionLocal  # noqa: E402
from app.models import CareerRole, RoleSkill  # noqa: E402
from app.nlp.embedding_service import EmbeddingService  # noqa: E402
from app.nlp.skill_dictionary import SkillDictionary  # noqa: E402
from sqlalchemy import select  # noqa: E402

ESCO = ROOT / "data" / "esco" / "esco_careers.json"
OUT = ROOT / "data" / "esco" / "esco_comparison.json"


def main() -> int:
    data = json.loads(ESCO.read_text(encoding="utf-8"))
    settings = get_settings()
    embeddings = EmbeddingService(settings.embedding_model, cache_dir=settings.cache_dir)
    with SessionLocal() as db:
        dictionary = SkillDictionary.from_db(db)
        dictionary.attach_embeddings(embeddings)
        roles = {r.role_id: r.title for r in db.scalars(select(CareerRole))}
        role_skills: dict[str, set[str]] = {}
        for rs in db.scalars(select(RoleSkill)):
            role_skills.setdefault(rs.role_id, set()).add(rs.skill_id)

    titles = sorted({s["title"] for c in data["careers"].values() for o in c["occupations"]
                     for s in o["essential_skills"] + o["optional_skills"]})
    vectors = embeddings.encode(titles)
    mapped: dict[str, tuple[str, float]] = {}
    for title, vec in zip(titles, vectors):
        hit = dictionary.lookup(title)
        if hit:
            mapped[title] = (hit.skill_id, 1.0)
            continue
        best = dictionary.best_term_match(vec)
        if best and best[1] >= SCORING.T_SKILL_MATCH:
            mapped[title] = (best[0].skill_id, round(float(best[1]), 3))
    print(f"{len(mapped)} of {len(titles)} ESCO skill titles map to a SkillForge skill")

    out = {"source": data["source"], "threshold": SCORING.T_SKILL_MATCH, "careers": {}}
    for role_id, career in data["careers"].items():
        ours = role_skills.get(role_id, set())
        level: dict[str, str] = {}
        esco_terms: dict[str, list[str]] = {}
        total = unmatched = 0
        for occ in career["occupations"]:
            for kind, key in (("essential", "essential_skills"), ("optional", "optional_skills")):
                for s in occ[key]:
                    total += 1
                    if s["title"] not in mapped:
                        unmatched += 1
                        continue
                    sid = mapped[s["title"]][0]
                    if level.get(sid) != "essential":
                        level[sid] = kind
                    esco_terms.setdefault(sid, []).append(s["title"])
        name = lambda sid: dictionary.get(sid).name if dictionary.get(sid) else sid  # noqa: E731
        out["careers"][role_id] = {
            "title": roles.get(role_id, role_id),
            "esco_occupations": [{"title": o["title"], "match": o["match"]} for o in career["occupations"]],
            "agreed": sorted(name(s) for s in ours & set(level)),
            "suggestions": [
                {"skill_id": sid, "name": name(sid), "esco": level[sid], "esco_terms": sorted(set(esco_terms[sid]))[:3]}
                for sid in sorted(set(level) - ours, key=lambda x: (level[x] != "essential", name(x)))
            ],
            "esco_skills": total,
            "unmatched": unmatched,
        }
        c = out["careers"][role_id]
        print(f"{c['title']:34s} agreed {len(c['agreed']):2d} | suggestions "
              f"{sum(s['esco'] == 'essential' for s in c['suggestions']):2d} essential, "
              f"{sum(s['esco'] == 'optional' for s in c['suggestions']):2d} optional | unmatched {unmatched}/{total}")
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
