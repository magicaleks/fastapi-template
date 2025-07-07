from datetime import UTC, datetime
from typing import Any, Optional

from bson import ObjectId
from fastapi import HTTPException
from fastapi.security import HTTPBearer
from starlette import status
from starlette.requests import Request
from starlette.responses import Response

from src.apps.base.responses import JsonResponse
from src.apps.public.security import jwt
from src.core.config import config
from src.models.users import UserModel
from src.repo import get_database
from src.repo.exceptions import UserDoesNotExist
from src.repo.interfaces.manager import DatabaseManagerInterface


class AuthUser(HTTPBearer):

    def __init__(
        self,
        *,
        required: bool = True,
    ) -> None:
        super().__init__(
            bearerFormat="Bearer <TOKEN>", scheme_name="Bearer", auto_error=True
        )
        self._required = required

    async def main(self, user_id: ObjectId) -> Optional[UserModel]:
        user = await get_database().users.get(key="_id", value=user_id, set_online=True)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found"
            )

        return user

    async def __call__(self, request: Request) -> Optional[UserModel]:
        try:
            try:
                credentials = await super().__call__(request)
                token = credentials.credentials
            except HTTPException:
                token = request.cookies.get(config().JWT_COOKIE_NAME)

            if not token:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
                )
            user_id = jwt.decode_token(token, token_type="access")
            if not user_id:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
                )

            return await self.main(user_id=user_id)

        except HTTPException as e:
            if e.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR:
                raise

            if self._required:
                raise

            return None


def auth_user(user_id: ObjectId, data: dict[str, Any] = None) -> Response:
    access_token = jwt.create_token(user_id, token_type="access")
    refresh_token = jwt.create_token(user_id, token_type="refresh")
    response = JsonResponse(
        status_code=status.HTTP_200_OK,
        content={"ok": True, "data": data},
    )
    now = datetime.now(UTC)
    response.set_cookie(
        key=config().JWT_COOKIE_NAME,
        value=access_token,
        expires=now + config().JWT_EXPIRATION_DELTA,
        domain=(None if config().ENVIRONMENT == "dev" else config().ROOT_SUBDOMAINS),
        httponly=True,
    )
    response.set_cookie(
        key=config().JWT_REFRESH_COOKIE_NAME,
        value=refresh_token,
        expires=now + config().JWT_REFRESH_EXPIRATION_DELTA,
        domain=(None if config().ENVIRONMENT == "dev" else config().ROOT_SUBDOMAINS),
        httponly=True,
    )
    return response


async def refresh_user_tokens(
    refresh_token: Optional[str], db: DatabaseManagerInterface
) -> Response:
    try:
        if not refresh_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect refresh token",
            )
        user_id = jwt.decode_token(refresh_token, token_type="refresh")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect refresh token",
            )
        user = await db.users.get(key="_id", value=user_id)
        return auth_user(user.id)
    except UserDoesNotExist:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )


def logout_user() -> Response:
    response = JsonResponse(status_code=status.HTTP_200_OK, content=None)
    response.delete_cookie(
        key=config().JWT_COOKIE_NAME,
        domain=(None if config().ENVIRONMENT == "dev" else config().ROOT_SUBDOMAINS),
        httponly=True,
    )
    response.delete_cookie(
        key=config().JWT_REFRESH_COOKIE_NAME,
        domain=(None if config().ENVIRONMENT == "dev" else config().ROOT_SUBDOMAINS),
        httponly=True,
    )
    return response
