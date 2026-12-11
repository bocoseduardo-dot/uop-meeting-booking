from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.identity.schemas import ProfessorRead


class SlotBase(BaseModel):
    starts_at: datetime
    ends_at: datetime
    location: str = Field(min_length=1, max_length=100)

    @model_validator(mode="after")
    def check_dates(self):
        if self.ends_at <= self.starts_at:
            raise ValueError("ends_at must be after starts_at")
        return self


class SlotCreate(SlotBase):
    """What a professor sends. The professor is the identified user, never a field."""


class SlotRead(SlotBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    professor: ProfessorRead
