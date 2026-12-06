from sqlalchemy import select
from sqlalchemy.orm import Session

from app.slots.models import Slot


def add(db: Session, slot: Slot) -> Slot:
    db.add(slot)
    db.flush()
    return slot


def list_all(db: Session) -> list[Slot]:
    return list(db.scalars(select(Slot)).all())


def get_by_id(db: Session, slot_id: int) -> Slot | None:
    return db.get(Slot, slot_id)


def list_ids_by_professor(db: Session, professor_id: int) -> list[int]:
    return list(db.scalars(select(Slot.id).where(Slot.professor_id == professor_id)))
