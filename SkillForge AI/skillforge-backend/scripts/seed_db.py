"""Create tables and load data/seed/*.json into the database (safe to run again).

Usage (from skillforge-backend/):  .\\.venv\\Scripts\\python.exe scripts\\seed_db.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import get_settings  # noqa: E402
from app.db import SessionLocal, init_db  # noqa: E402
from app.seed import SeedError, load_seed_files, upsert  # noqa: E402


def main() -> int:
    settings = get_settings()
    init_db()
    data = load_seed_files(settings.seed_dir)
    with SessionLocal() as db:
        try:
            counts = upsert(db, data)
        except SeedError as exc:
            print(exc)
            return 1
    print(f"Database: {settings.database_url}")
    print(
        f"Seeded {counts.skills} skills, {counts.aliases} aliases, {counts.prerequisites} prerequisite links, "
        f"{counts.roles} roles ({counts.role_skills} role skills), "
        f"{counts.resources} resources ({counts.resource_skills} resource-skill links)."
    )
    for kind, ids in counts.stale.items():
        print(f"Note: {len(ids)} {kind} are in the database but no longer in the seed files: {', '.join(ids)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
