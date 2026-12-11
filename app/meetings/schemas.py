from pydantic import BaseModel, ConfigDict, Field


class MeetingBase(BaseModel):
    slot_id: int
    reason: str | None = Field(default=None, min_length=1, max_length=500)


class MeetingCreate(MeetingBase):
    """What a student sends. The student is the identified user, never a field."""


class MeetingRead(MeetingBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    student_id: int
    status: str
