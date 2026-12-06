class DomainError(Exception):
    """Base class for business rule violations."""


class PermissionDeniedError(DomainError):
    """Raised when an identified user is not allowed to perform an action."""
