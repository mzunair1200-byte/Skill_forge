"""Make an existing account an admin (or take it away), so it can open the admin dashboard (plan Phase F6).

The app itself can never make anyone an admin. Sign up in the app first, then run:
    .\\.venv\\Scripts\\python.exe scripts\\make_admin.py --email you@example.com
    .\\.venv\\Scripts\\python.exe scripts\\make_admin.py --email you@example.com --remove
    .\\.venv\\Scripts\\python.exe scripts\\make_admin.py --list
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import select  # noqa: E402

from app.db import SessionLocal, init_db  # noqa: E402
from app.models import UserAccount  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--email", help="email of a member account (guests can't be admins)")
    parser.add_argument("--remove", action="store_true", help="take admin rights away")
    parser.add_argument("--list", action="store_true", help="show the current admins")
    args = parser.parse_args()
    init_db()  # adds the is_admin column to an older database
    with SessionLocal() as db:
        if args.list or not args.email:
            admins = list(db.scalars(select(UserAccount).where(UserAccount.is_admin.is_(True))))
            print("Admins:", ", ".join(a.email or a.account_id for a in admins) or "none")
            return 0 if args.list else 1
        account = db.scalar(select(UserAccount).where(UserAccount.email == args.email.strip().lower()))
        if account is None:
            print(f"No account with the email {args.email}. Sign up in the app first.")
            return 1
        if account.is_guest:
            print("That is a guest account. Guests can't be admins.")
            return 1
        account.is_admin = not args.remove
        db.commit()
        print(f"{account.email} is {'now an admin' if account.is_admin else 'no longer an admin'}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
