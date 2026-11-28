from sqlalchemy.orm import Session

from app.identity import repository as professor_repository
from app.identity.errors import ProfessorNotFoundError
from app.identity.models import Professor


def get_prof_or_raise(db: Session, prof_id: int) -> Professor:
    professor = professor_repository.get_by_id(db, prof_id)
    if professor is None:
        raise ProfessorNotFoundError(
            f"The professor with the {prof_id} does not exist."
        )
    return professor
