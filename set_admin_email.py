#!/usr/bin/env python3
"""Replace old super-admin email with amarnexus26@gmail.com in live DB."""
from app import create_app
from extensions import db
from models import AdminUser

OLD = "amarnexussourcing5@gmail.com"
NEW = "amarnexus26@gmail.com"


def main():
    app = create_app()
    with app.app_context():
        new = AdminUser.query.filter_by(email=NEW).first()
        old = AdminUser.query.filter_by(email=OLD).first()
        if old and new:
            db.session.delete(old)
            db.session.commit()
            print(f"[Admin] removed old {OLD}; {NEW} already existed")
        elif old:
            old.email = NEW
            db.session.commit()
            print(f"[Admin] email changed {OLD} -> {NEW}")
        elif new:
            print(f"[Admin] {NEW} already set, nothing to do")
        else:
            print("[Admin] neither old nor new admin found (seed will create new on restart)")


if __name__ == "__main__":
    main()
