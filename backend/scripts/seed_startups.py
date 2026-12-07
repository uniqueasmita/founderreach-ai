
import csv
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, Base, engine
from app.models import Startup, Founder

Base.metadata.create_all(bind=engine)

CSV_PATH = os.path.join(
    os.path.dirname(__file__),
    "../../data/startups.csv"
)

db = SessionLocal()

try:
    with open(CSV_PATH, encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        added = 0
        skipped = 0

        for row in reader:
            name = row["startup_name"].strip()

            if not name:
                continue

            startup = db.query(Startup).filter_by(name=name).first()

            if startup:
                skipped += 1
                continue

            startup = Startup(
                name=name,
                website=row["website"],
                industry=row["industry"],
                location=row["location"],
                description=row["description"],
                stage=row["stage"],
                employee_range=row["employee_range"],
                source_url=row["source_url"],
            )

            db.add(startup)
            db.flush()

            founder_name = row["founder_name"].strip()

            if founder_name:
                founder = Founder(
                    startup_id=startup.id,
                    full_name=founder_name,
                    designation=row["founder_role"],
                    linkedin_url=row["founder_linkedin"],
                    bio=row["founder_bio"],
                    source_url=row["source_url"],
                )
                db.add(founder)

            added += 1

        db.commit()

        print(f"Startups added: {added}")
        print(f"Duplicates skipped: {skipped}")

except Exception:
    db.rollback()
    raise

finally:
    db.close()
