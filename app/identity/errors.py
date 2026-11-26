from app.shared.errors import DomainError


class ProfessorNotFoundError(DomainError):
    """Raised when a slot refears to a professor that doesnt exist"""
