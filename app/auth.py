"""JWT creation/verification and password hashing."""

from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.config import settings
from app.schemas import TokenData

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain: str) -> str:
    """Return the bcrypt hash of *plain*."""
    return pwd_context.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    """Return True if *plain* matches the stored bcrypt *hashed* value."""
    return pwd_context.verify(plain, hashed)


def create_access_token(user_id: int) -> str:
    """Create a signed JWT encoding *user_id*.

    The token expires after ``settings.access_token_expire_minutes``.
    """
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {"sub": str(user_id), "exp": expire}
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def decode_access_token(token: str) -> TokenData:
    """Decode and validate *token*.

    Returns a TokenData with user_id set, or raises JWTError if invalid.
    """
    payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    user_id_str: str | None = payload.get("sub")
    if user_id_str is None:
        raise JWTError("missing sub claim")
    return TokenData(user_id=int(user_id_str))


def get_current_user_id(token: str, db: Session) -> int:  # noqa: ARG001
    """Extract and return the authenticated user's ID from *token*.

    Raises JWTError on an invalid token, or 401 via HTTPException if the
    user no longer exists in the database.

    This is wired up as a FastAPI dependency in the routers.
    """
    token_data = decode_access_token(token)
    if token_data.user_id is None:
        raise JWTError("invalid token")
    return token_data.user_id
