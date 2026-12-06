from fastapi import APIRouter, HTTPException, status

from app.identity import service as identity_service
from app.identity.errors import InvalidCredentialsError
from app.identity.schemas import LoginRequest, TokenResponse
from app.identity.security import create_access_token
from app.shared.dependencies import SessionDep

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(credentials: LoginRequest, db: SessionDep) -> TokenResponse:
    try:
        user = identity_service.authenticate(
            db, credentials.email, credentials.password
        )
    except InvalidCredentialsError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=str(error)
        ) from error
    return TokenResponse(access_token=create_access_token(user))
