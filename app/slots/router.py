from fastapi import APIRouter, HTTPException

from app.identity.errors import ProfessorNotFoundError
from app.shared.dependencies import SessionDep
from app.slots import service as slot_service
from app.slots.schemas import SlotCreate, SlotRead
from app.identity.dependencies import CurrentUserDep
from app.shared.errors import PermissionDeniedError

router = APIRouter(prefix="/slots")


@router.post("", response_model=SlotRead, status_code=201)
def create_slot(slot_in: SlotCreate, db: SessionDep, user: CurrentUserDep):
    try:
        return slot_service.publish_slot(db, slot_in, user)
    except ProfessorNotFoundError as error:
        raise HTTPException(status_code=401, detail=str(error)) from error
    except PermissionDeniedError as error:
        raise HTTPException(status_code=403, detail=str(error)) from error


@router.get("", response_model=list[SlotRead])
def list_slots(db: SessionDep):
    return slot_service.list_slots(db)
