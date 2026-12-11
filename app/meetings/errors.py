from app.shared.errors import DomainError


class SlotAlreadyTakenError(DomainError):
    """Raised when a slot already has an active (requested or accepted) meeting."""


class MeetingNotFoundError(DomainError):
    """Raised when a meeting does not exist or is in another professor's slot.

    Both cases are reported the same way on purpose, to avoid revealing
    which meetings exist.
    """


class InvalidMeetingTransitionError(DomainError):
    """Raised when tring accepting or declining a meeting that is no longer requested"""
