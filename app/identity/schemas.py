from pydantic import BaseModel, ConfigDict, Field


class ProfessorRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=1, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"  # noqa: S105 - OAuth 2.0 token type, not a secret
