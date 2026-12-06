from fastapi import APIRouter, HTTPException

from app.identity.dependencies import CurrentUserDep
from app.meetings import service as meeting_service
from app.meetings.errors import SlotAlreadyTakenError
from app.meetings.schemas import MeetingCreate, MeetingRead
from app.shared.dependencies import SessionDep
from app.shared.errors import PermissionDeniedError
from app.slots.errors import SlotNotFoundError

router = APIRouter(prefix="/meetings", tags=["meetings"])


@router.post("", response_model=MeetingRead, status_code=201)
def request_meeting(meeting_in: MeetingCreate, db: SessionDep, user: CurrentUserDep):
    try:
        return meeting_service.request_meeting(db, meeting_in, user)
    except PermissionDeniedError as error:
        raise HTTPException(status_code=403, detail=str(error)) from error
    except SlotNotFoundError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except SlotAlreadyTakenError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error


@router.get("/me", response_model=list[MeetingRead])
def list_my_meetings(db: SessionDep, user: CurrentUserDep):
    return meeting_service.list_my_meetings(db, user)
