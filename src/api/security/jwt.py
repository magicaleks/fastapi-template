from datetime import UTC, datetime
from typing import Literal, Optional

from bson import ObjectId
from jose import JWTError, jwt

from src.core.config import config


def create_token(
    user_id: ObjectId, token_type: Literal["access", "refresh"] = "access"
) -> str:
    if token_type == "access":
        expire = datetime.now(UTC) + config().JWT_EXPIRATION_DELTA
    else:
        expire = datetime.now(UTC) + config().JWT_REFRESH_EXPIRATION_DELTA
    to_encode = {"sub": str(user_id), "exp": expire, "type": token_type}
    return jwt.encode(to_encode, config().JWT_SECRET, algorithm=config().JWT_ALGORITHM)


def decode_token(
    token: str, token_type: Literal["access", "refresh"] = "access"
) -> Optional[ObjectId]:
    try:
        decoded = jwt.decode(
            token, config().JWT_SECRET, algorithms=[config().JWT_ALGORITHM]
        )
        now = datetime.now(UTC)
        if decoded["type"] == token_type and decoded["exp"] > now.timestamp():
            return ObjectId(decoded["sub"])
    except JWTError:
        return None
