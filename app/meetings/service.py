from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.identity.security import CurrentUser, Role
from app.meetings import repository as meeting_repository
from app.meetings.errors import SlotAlreadyTakenError
from app.meetings.models import Meeting
from app.meetings.schemas import MeetingCreate
from app.shared.errors import PermissionDeniedError
from app.slots import service as slots_service


def request_meeting(
    db: Session, meeting_in: MeetingCreate, user: CurrentUser
) -> Meeting:
    """A student requests a meeting in a slot (US3)."""
    # Authorization: decided here, in the module that owns meetings.
    if user.role != Role.STUDENT:
        raise PermissionDeniedError("Only students can request meetings")
    slots_service.get_slot_or_raise(db, meeting_in.slot_id)
    # The student is always the identified user, never a value from the request.
    meeting = Meeting(**meeting_in.model_dump(), student_id=user.id)
    try:
        meeting_repository.add(db, meeting)
    except IntegrityError as error:
        db.rollback()
        if "UNIQUE constraint failed" not in str(error.orig):
            raise
        raise SlotAlreadyTakenError(
            f"The slot with ID {meeting_in.slot_id} already has an active meeting"
        ) from error
    db.commit()
    db.refresh(meeting)
    return meeting


def list_my_meetings(db: Session, user: CurrentUser) -> list[Meeting]:
    """Return only the meetings of the identified user (US5)."""
    if user.role == Role.STUDENT:
        return meeting_repository.list_by_student(db, user.id)
    slot_ids = slots_service.list_slot_ids_for_professor(db, user.id)
    return meeting_repository.list_by_slot_ids(db, slot_ids)
