from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.meetings import repository as meeting_repository
from app.meetings.errors import SlotAlreadyTakenError
from app.meetings.models import Meeting
from app.meetings.schemas import MeetingCreate
from app.slots import service as slots_service


def request_meeting(db: Session, meeting_in: MeetingCreate) -> Meeting:
    slots_service.get_slot_or_raise(db, meeting_in.slot_id)
    meeting_out = Meeting(**meeting_in.model_dump())
    try:
        meeting_repository.add(db, meeting_out)
    except IntegrityError as error:
        db.rollback()
        raise SlotAlreadyTakenError(
            f"The slot with the id {meeting_out.slot_id} is already requested or accepted."
        ) from error
    db.commit()
    db.refresh(meeting_out)
    return meeting_out
