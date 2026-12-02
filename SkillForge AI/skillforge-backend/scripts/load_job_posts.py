"""Load a job-post file into the database and rebuild the per-role statistics (plan Phase E2).

Usage (from skillforge-backend/, after scripts/seed_db.py):
    .\\.venv\\Scripts\\python.exe scripts\\load_job_posts.py                 # data/jobs/sample_job_posts.json
    .\\.venv\\Scripts\\python.exe scripts\\load_job_posts.py --file other.json
    .\\.venv\\Scripts\\python.exe scripts\\load_job_posts.py --remap         # map stored posts again (new roles)

Loading the same source again replaces its posts (safe to rerun). Needs the NLP models (~1 minute to load),
because skills are found with the same extractor as resumes. The server does not need a restart.
"""

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.config import get_settings  # noqa: E402
from app.db import SessionLocal, init_db  # noqa: E402
from app.nlp.skill_dictionary import SkillDictionary  # noqa: E402
from app.services.market.job_data import JobDataError, load_job_posts, remap_roles  # noqa: E402

DEFAULT_FILE = ROOT / "data" / "jobs" / "sample_job_posts.json"
DEFAULT_RULES = ROOT / "data" / "jobs" / "role_title_rules.json"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--file", type=Path, default=DEFAULT_FILE)
    parser.add_argument("--rules", type=Path, default=DEFAULT_RULES)
    parser.add_argument("--remap", action="store_true", help="only map stored posts to roles again")
    args = parser.parse_args()

    settings = get_settings()
    init_db()
    if args.remap:
        with SessionLocal() as db:
            changed = remap_roles(db, args.rules)
        print(f"Re-mapped job posts: {changed} changed role. Statistics rebuilt.")
        return 0

    started = time.perf_counter()
    print("Loading the NLP models (about a minute)...")
    from app.main import load_spacy
    from app.nlp.embedding_service import EmbeddingService
    from app.nlp.skill_extractor import SkillExtractor

    with SessionLocal() as db:
        dictionary = SkillDictionary.from_db(db)
    if len(dictionary) == 0:
        print("The skill dictionary is empty. Run scripts/seed_db.py first.")
        return 1
    embeddings = EmbeddingService(settings.embedding_model, cache_dir=settings.cache_dir)
    dictionary.attach_embeddings(embeddings)
    extractor = SkillExtractor(dictionary, load_spacy(settings.spacy_model))

    print(f"Reading {args.file} ...")
    with SessionLocal() as db:
        try:
            summary = load_job_posts(db, args.file, args.rules, extractor, dictionary, embeddings)
        except JobDataError as exc:
            print("The file was not loaded:")
            for problem in exc.problems[:30]:
                print(f"  - {problem}")
            return 1
    print("\n".join(summary.lines()))
    if summary.source_type == "synthetic":
        print("Note: this is SAMPLE (synthetic) job data for testing. It is not evidence about the real job market.")
    print(f"Done in {time.perf_counter() - started:.0f} s.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
