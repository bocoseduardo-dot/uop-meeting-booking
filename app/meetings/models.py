from enum import StrEnum

from sqlalchemy import ForeignKey, Index, String, text
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.database import Base


class MeetingStatus(StrEnum):
    REQUESTED = "requested"
    DECLINED = "declined"
    ACCEPTED = "accepted"


class Meeting(Base):
    __tablename__ = "meetings"
    id: Mapped[int] = mapped_column(primary_key=True)
    slot_id: Mapped[int] = mapped_column(ForeignKey("slots.id"))
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"))
    status: Mapped[str] = mapped_column(String(20), default=MeetingStatus.REQUESTED)
    reason: Mapped[str | None] = mapped_column(String(500))
    __table_args__ = (
        Index(
            "uq_active_meeting_per_slot",
            "slot_id",
            unique=True,
            sqlite_where=text("status IN ('requested', 'accepted')"),
        ),
    )
