"""CLI wrapper to import and score the X Education Leads.csv dataset into PostgreSQL/SQLite."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from database.seed_data import import_leads_from_csv, seed_demo_users, sync_active_model_version
from backend.app.database.session import SessionLocal, init_db


def main() -> None:
    parser = argparse.ArgumentParser(description="Import X Education Leads.csv into SmartLead AI database.")
    parser.add_argument("--csv", type=str, default=None, help="Optional path to Leads.csv")
    args = parser.parse_args()

    init_db()
    db = SessionLocal()
    try:
        users = seed_demo_users(db)
        mv = sync_active_model_version(db, admin_user_id=users["admin"].id)
        count = import_leads_from_csv(db, csv_path=args.csv, model_version=mv)
        print(f"Imported {count} leads successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
