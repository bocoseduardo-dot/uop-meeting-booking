from sqlalchemy import select
from sqlalchemy.orm import Session

from app.identity.models import Professor, Student


def get_by_id(db: Session, Professor_id: int) -> Professor | None:
    return db.get(Professor, Professor_id)


def get_professor_by_email(db: Session, email: str) -> Professor | None:
    return db.scalar(select(Professor).where(Professor.email == email))


def get_student_by_email(db: Session, email: str) -> Student | None:
    return db.scalar(select(Student).where(Student.email == email))
