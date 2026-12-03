from sqlalchemy import select
from sqlalchemy.orm import Session

from app.meetings.models import Meeting


def add(db: Session, meeting: Meeting) -> Meeting:
    db.add(meeting)
    db.flush()
    return meeting
