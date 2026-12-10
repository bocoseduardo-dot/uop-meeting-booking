from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.identity.security import CurrentUser, Role
from app.meetings import repository as meeting_repository
from app.meetings.errors import (
    InvalidMeetingTransitionError,
    MeetingNotFoundError,
    SlotAlreadyTakenError,
)
from app.meetings.models import Meeting, MeetingStatus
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


def _change_meeting_status(
    db: Session, meeting_id: int, user: CurrentUser, new_status: MeetingStatus
) -> Meeting:
    # Authorization
    if user.role != Role.PROFESSOR:
        raise PermissionDeniedError("Only prfessors can accept or decline meetings")
    meeting = meeting_repository.get_by_id(db, meeting_id)
    if meeting is None:
        raise MeetingNotFoundError(
            f"meeting with the requested id:{meeting_id} does not exist."
        )
    slot = slots_service.get_slot_or_raise(db, meeting.slot_id)
    if slot.professor_id != user.id:
        raise MeetingNotFoundError(
            f"meeting with the requested id:{meeting_id} does not exist."
        )
    if meeting.status != MeetingStatus.REQUESTED:
        raise InvalidMeetingTransitionError(
            "The meeting that you want to accept/decline is no longer requested"
        )
    meeting.status = new_status
    db.commit()
    db.refresh(meeting)
    return meeting


def accept_meeting(db: Session, meeting_id: int, user: CurrentUser) -> Meeting:
    return _change_meeting_status(db, meeting_id, user, MeetingStatus.ACCEPTED)


def decline_meeting(db: Session, meeting_id: int, user: CurrentUser) -> Meeting:
    return _change_meeting_status(db, meeting_id, user, MeetingStatus.DECLINED)
