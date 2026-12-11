"""Password hashing and access tokens (authentication)."""

import os
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from enum import StrEnum

import jwt
from pwdlib import PasswordHash

# The signing key comes from the environment and is never committed to git.
# Without it (local development), a random key is generated at start-up,
# so tokens stop being valid when the application restarts.
SECRET_KEY = os.environ.get("JWT_SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError(
        "JWT_SECRET_KEY is not set. It is required to sign access tokens"
        "Generate one with: "
        "python3 -c 'import secrets; print(secrets.token_urlsafe(32))'"
    )
ALGORITHM = "HS256"
ACCESS_TOKEN_MINUTES = 60

_password_hash = PasswordHash.recommended()

DUMMY_PASSWORD_HASH = _password_hash.hash("not-a-real-password")


class Role(StrEnum):
    STUDENT = "student"
    PROFESSOR = "professor"


@dataclass(frozen=True)
class CurrentUser:
    id: int
    role: Role


def hash_password(password: str) -> str:
    return _password_hash.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return _password_hash.verify(password, password_hash)


def create_access_token(user: CurrentUser) -> str:
    expires_at = datetime.now(UTC) + timedelta(minutes=ACCESS_TOKEN_MINUTES)
    claims = {"sub": str(user.id), "role": user.role.value, "exp": expires_at}
    return jwt.encode(claims, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> CurrentUser | None:
    """Return the user in a valid token, or None if it is invalid or expired."""
    try:
        claims = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return CurrentUser(id=int(claims["sub"]), role=Role(claims["role"]))
    except (jwt.InvalidTokenError, KeyError, ValueError):
        return None
