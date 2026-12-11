"""Create example users for local development.

Never use these accounts in production.
"""

import os

from sqlalchemy import select

from app.identity.models import Professor, Student
from app.identity.security import hash_password
from app.meetings.models import Meeting  # noqa: F401
from app.shared.database import Base, SessionLocal, engine
from app.slots.models import Slot  # noqa: F401

# Development password only, not a real secret. Override it with SEED_PASSWORD.
SEED_PASSWORD = os.environ.get("SEED_PASSWORD", "dev-password")


def main() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        professor_email = "professor@example.com"
        if (
            db.scalar(select(Professor).where(Professor.email == professor_email))
            is None
        ):
            db.add(
                Professor(
                    name="Example Professor",
                    email=professor_email,
                    password_hash=hash_password(SEED_PASSWORD),
                )
            )
        student_email = "student@example.com"
        if db.scalar(select(Student).where(Student.email == student_email)) is None:
            db.add(
                Student(
                    name="Example Student",
                    email=student_email,
                    password_hash=hash_password(SEED_PASSWORD),
                )
            )
        db.commit()


if __name__ == "__main__":
    main()
