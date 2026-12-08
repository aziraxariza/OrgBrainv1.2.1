"""Seed a single demo organization for local development."""
import os
from app.database import SessionLocal
from app.models.organization import Organization
from app.synthetic.generator import generate_organization


def main():
    db = SessionLocal()
    try:
        if db.query(Organization).first() is not None:
            print("[seed] organization already exists, skipping seed")
            return
        admin_email = os.getenv("DEMO_ADMIN_EMAIL", "admin@havn.local")
        admin_password = os.getenv("DEMO_ADMIN_PASSWORD")
        if not admin_password:
            raise RuntimeError("Set DEMO_ADMIN_PASSWORD in backend/.env before seeding demo data")
        org = generate_organization(db, admin_email=admin_email, admin_password=admin_password)
        print(f"[seed] Demo organization ready. org_id={org.organization_id} login={admin_email}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
