from app.shared.errors import DomainError


class SlotAlreadyTakenError(DomainError):
    """Raised when the requested slot has been requested before and its accepted or requested"""
