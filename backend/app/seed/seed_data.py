"""Seed demo users and sample sales CSV dataset."""

import os
from pathlib import Path

from app.database import SessionLocal, init_db
from app.models.user import User
from app.services.auth_service import register_user
from app.services.csv_upload_service import list_datasets, upload_csv_dataset

SAMPLE_CSV = Path(__file__).parent / "sample_sales.csv"


def seed() -> None:
    init_db()
    db = SessionLocal()
    try:
        if not db.query(User).filter(User.email == "analyst@demo.com").first():
            user = register_user(db, "analyst@demo.com", "Demo Analyst", "demo1234")
        else:
            user = db.query(User).filter(User.email == "analyst@demo.com").first()

        if not db.query(User).filter(User.email == "manager@demo.com").first():
            register_user(db, "manager@demo.com", "Demo Manager", "demo1234")

        existing = [d.name for d in list_datasets(db, user)]
        if "Sales Demo" not in existing and SAMPLE_CSV.exists():
            upload_csv_dataset(db, user, "Sales Demo", str(SAMPLE_CSV), "sample_sales.csv")
            print("Seeded Sales Demo dataset for analyst@demo.com")
        print("Seed complete. Login: analyst@demo.com / demo1234")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
