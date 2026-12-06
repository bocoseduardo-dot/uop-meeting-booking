from app.shared.errors import DomainError


class SlotNotFoundError(DomainError):
    """Raised when a Slot does not exist"""
