from app.shared.errors import DomainError


class ProfessorNotFoundError(DomainError):
    """Raised when a professor does not exist."""
