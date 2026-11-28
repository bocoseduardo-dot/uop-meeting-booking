from pydantic import BaseModel, ConfigDict


class ProfessorRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
