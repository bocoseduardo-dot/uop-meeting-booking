from sqlalchemy.orm import Session

from app.identity import service as identity_service
from app.slots import repository as slot_repository
from app.slots.models import Slot
from app.slots.schemas import SlotCreate


def publish_slot(db: Session, slot_in: SlotCreate) -> Slot:
    identity_service.get_prof_or_raise(db, slot_in.professor_id)
    slot_out = Slot(**slot_in.model_dump())
    slot_repository.add(db, slot_out)
    db.commit()
    db.refresh(slot_out)
    return slot_out


def list_slots(db: Session) -> list[Slot]:
    return slot_repository.list_all(db)
