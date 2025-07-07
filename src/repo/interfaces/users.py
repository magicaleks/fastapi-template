from abc import abstractmethod
from typing import Any, Literal, Optional, Union

from bson import ObjectId
from fastapi import UploadFile
from pydantic import EmailStr

from src.apps.public.models.auth import Oauth2Provider
from src.models.users import UserModel
from src.repo.interfaces.base import BaseManagerInterface


class UsersManagerInterface(BaseManagerInterface):

    @abstractmethod
    async def get(
        self,
        key: Literal["_id", "email_or_username"],
        value: Union[ObjectId, str],
        set_online: bool = False,
    ) -> Optional[UserModel]:
        pass

    @abstractmethod
    async def auth(
        self, email_or_username: str, orig_password: str
    ) -> Optional[UserModel]:
        pass

    @abstractmethod
    async def oauth(
        self, data: dict[str, Any], provider: Oauth2Provider
    ) -> Optional[UserModel]:
        pass

    @abstractmethod
    async def create(
        self, username: str, email: EmailStr, orig_password: Optional[str] = None
    ) -> UserModel:
        pass

    @abstractmethod
    async def update(
        self,
        user_id: ObjectId,
        field: Literal["password", "email", "avatar"],
        value: Union[str, str, UploadFile],
        force: bool = False,
    ) -> None:
        pass

    @abstractmethod
    async def restore_password(self, email: str) -> None:
        pass
