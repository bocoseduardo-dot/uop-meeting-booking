from sqlalchemy.orm import Session

from app.identity import service as identity_service
from app.identity.security import CurrentUser, Role
from app.shared.errors import PermissionDeniedError
from app.slots import repository as slot_repository
from app.slots.errors import SlotNotFoundError
from app.slots.models import Slot
from app.slots.schemas import SlotCreate


def publish_slot(db: Session, slot_in: SlotCreate, user: CurrentUser) -> Slot:
    if user.role != Role.PROFESSOR:
        raise PermissionDeniedError("Only professors can publish slots.")
    identity_service.get_prof_or_raise(db, prof_id=user.id)
    slot_out = Slot(**slot_in.model_dump(), professor_id=user.id)
    slot_repository.add(db, slot_out)
    db.commit()
    db.refresh(slot_out)
    return slot_out


def get_slot_or_raise(db: Session, slot_id: int) -> Slot:
    slot = slot_repository.get_by_id(db, slot_id)
    if slot is None:
        raise SlotNotFoundError(f"The slot with the id {slot_id} does not exist")
    return slot


def list_slots(db: Session) -> list[Slot]:
    return slot_repository.list_all(db)


def list_slot_ids_for_professor(db: Session, professor_id: int) -> list[int]:
    """Public function for other modules: the ids of a professor's slots."""
    return slot_repository.list_ids_by_professor(db, professor_id)
