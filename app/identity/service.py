from sqlalchemy.orm import Session

from app.identity import repository as identity_repository
from app.identity.errors import InvalidCredentialsError, ProfessorNotFoundError
from app.identity.models import Professor
from app.identity.security import (
    DUMMY_PASSWORD_HASH,
    CurrentUser,
    Role,
    verify_password,
)


def get_prof_or_raise(db: Session, prof_id: int) -> Professor:
    professor = identity_repository.get_by_id(db, prof_id)
    if professor is None:
        raise ProfessorNotFoundError(
            f"The professor with the {prof_id} does not exist."
        )
    return professor


def authenticate(db: Session, email: str, password: str) -> CurrentUser:
    """Return the matching user, or raise InvalidCredentialsError.

    The same error is raised for an unknown email and for a wrong password,
    so that an attacker cannot find out which emails are registered.
    """
    student = identity_repository.get_student_by_email(db, email)
    if student is not None and verify_password(password, student.password_hash):
        return CurrentUser(id=student.id, role=Role.STUDENT)
    professor = identity_repository.get_professor_by_email(db, email)
    if professor is not None and verify_password(password, professor.password_hash):
        return CurrentUser(id=professor.id, role=Role.PROFESSOR)
    if professor is None and student is None:
        # Hash a dummy password so every failed login does the same work and its
        # timing does not reveal which emails are registered.
        verify_password(password, DUMMY_PASSWORD_HASH)
    raise InvalidCredentialsError("Invalid email or password")
