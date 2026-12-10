from sqlalchemy import select
from sqlalchemy.orm import Session

from app.meetings.models import Meeting


def add(db: Session, meeting: Meeting) -> Meeting:
    db.add(meeting)
    db.flush()
    return meeting


def list_by_student(db: Session, student_id: int) -> list[Meeting]:
    return list(db.scalars(select(Meeting).where(Meeting.student_id == student_id)))


def list_by_slot_ids(db: Session, slot_ids: list[int]) -> list[Meeting]:
    if not slot_ids:
        return []
    return list(db.scalars(select(Meeting).where(Meeting.slot_id.in_(slot_ids))))


def get_by_id(db: Session, meeting_id: int) -> Meeting | None:
    return db.get(Meeting, meeting_id)
