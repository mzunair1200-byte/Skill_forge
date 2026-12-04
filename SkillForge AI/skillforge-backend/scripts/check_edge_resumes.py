"""Run the edge-case resumes (tests/fixtures/edge_resumes/, see make_edge_resumes.py) through the running backend
and compare with expected.json. Prints a Markdown table (for HANDOFF.md) and exits 1 if any case fails.

Needs the backend on 127.0.0.1:8001 with the AI models ready. Each case uses a fresh guest account, deleted after.
Usage (from skillforge-backend/):  .\\.venv\\Scripts\\python.exe scripts\\check_edge_resumes.py
"""

import json
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from screenshot_app import api, wait_for_models  # noqa: E402

API = "http://127.0.0.1:8001/api"
FOLDER = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "edge_resumes"
TYPES = {".pdf": "application/pdf", ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}


def analyse(token: str, pid: str, path: Path) -> tuple[int, dict, float]:
    b = uuid.uuid4().hex
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{path.name}\"\r\n"
            f"Content-Type: {TYPES[path.suffix]}\r\n\r\n").encode() + path.read_bytes() + f"\r\n--{b}--\r\n".encode()
    api("POST", f"/profiles/{pid}/resume", token, raw=body, ctype=f"multipart/form-data; boundary={b}")
    req = urllib.request.Request(f"{API}/profiles/{pid}/resume/analysis", method="POST",
                                 headers={"Authorization": f"Bearer {token}"})
    started = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=120) as res:
            return res.status, json.loads(res.read()), time.perf_counter() - started
    except urllib.error.HTTPError as err:
        return err.code, json.loads(err.read() or b"{}"), time.perf_counter() - started


def check(case: dict) -> tuple[bool, str, str]:
    g = api("POST", "/auth/guest", body={"remember_me": False})
    token, pid = g["token"], g["profile_id"]
    try:
        status, data, seconds = analyse(token, pid, FOLDER / case["file"])
    finally:
        api("DELETE", "/auth/account", token)
    problems = []
    if status != case["status"]:
        problems.append(f"status {status}, expected {case['status']}")
    if status != 200:
        return not problems, "; ".join(problems) or f"{status}: {data.get('detail', '')}", ""
    skills = data["extracted_skills"]
    names = {s["skill_name"] for s in skills}
    flagged = {s["skill_name"] for s in skills if not s["confirmed_by_user"]}
    missing = [n for n in case["must_have"] if n not in names]
    wrong = [n for n in case["must_not_have"] if n in names]
    if missing:
        problems.append("not found: " + ", ".join(missing))
    if wrong:
        problems.append("should not be there: " + ", ".join(wrong))
    # 2026-12-04: skills suggested from a phrase ("Wrote clear documentation" -> Technical Writing, to review) are a
    # separate feature (tests/test_resume_limits.py). The typo and skill-count checks below judge only skills found
    # by name, which is what those cases were written for; implied ones are still listed in the table.
    implied = {s["skill_name"] for s in skills if (s.get("flagged_reason") or "").startswith("Your resume mentions")}
    by_name = names - implied
    allowed = set(case["must_have"]) | set(case.get("found_or_flagged", []))
    if "found_or_flagged" in case:
        extra = sorted(by_name - allowed)
        if extra:
            problems.append("turned into another skill: " + ", ".join(extra))
    if "max_skills" in case and len(by_name) > case["max_skills"]:
        problems.append(f"{len(by_name)} skills, expected at most {case['max_skills']}")
    if "max_seconds" in case and seconds > case["max_seconds"]:
        problems.append(f"took {seconds:.1f} s")
    shown = ", ".join(sorted(
        n + (" (suggested from a phrase)" if n in implied else " (to review)" if n in flagged else "") for n in names
    )) or "none"
    return not problems, "; ".join(problems) or f"OK ({seconds:.1f} s)", shown


def main() -> int:
    wait_for_models()
    cases = json.loads((FOLDER / "expected.json").read_text(encoding="utf-8"))
    rows, failed = [], 0
    for case in cases:
        ok, note, shown = check(case)
        failed += not ok
        rows.append(f"| {case['file']} | {case['tests']} | {'Pass' if ok else '**Fail**'} | {note} | {shown} |")
        print(("PASS " if ok else "FAIL ") + case["file"], "-", note, file=sys.stderr)
    print("| File | What it tests | Result | Notes | Skills found |")
    print("|---|---|---|---|---|")
    print("\n".join(rows))
    print(f"\n{len(cases) - failed} of {len(cases)} passed", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
