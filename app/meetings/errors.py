from app.shared.errors import DomainError


class SlotAlreadyTakenError(DomainError):
    """Raised when the requested slot has been requested before and its accepted or requested"""


class MeetingNotFoundError(DomainError):
    """Raised when the requested meeting does not exist or its published by other professor."""


class InvalidMeetingTransitionError(DomainError):
    """Raised when accepting or declining a meeting that is no longer requested"""
