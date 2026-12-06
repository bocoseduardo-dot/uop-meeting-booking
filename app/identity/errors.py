from app.shared.errors import DomainError


class ProfessorNotFoundError(DomainError):
    """Raised when a professor does not exist."""


class InvalidCredentialsError(DomainError):
    """Raised when an email and password do not match any user."""
