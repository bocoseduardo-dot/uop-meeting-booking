from sqlalchemy.orm import Session

from app.identity.models import Professor


def get_by_id(db: Session, Professor_id: int) -> Professor | None:
    return db.get(Professor, Professor_id)
