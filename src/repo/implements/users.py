from datetime import UTC, datetime
from typing import Any, Literal, Optional, Union

from bson import ObjectId
from fastapi import UploadFile
from pymongo import ReturnDocument

from src.apps.public.models.auth import Oauth2Provider
from src.apps.public.security.crypto import encrypt_password
from src.core.config import config
from src.models.confirmations import ConfirmationType
from src.models.users import UserModel
from src.repo.base import BaseModelManager
from src.repo.exceptions import UserAlreadyExists, UserDoesNotExist
from src.repo.interfaces.users import UsersManagerInterface
from src.utils.mail import get_mail
from src.utils.urls import gen_confirm_url


class UsersManager(BaseModelManager, UsersManagerInterface):

    async def get(
        self,
        key: Literal["_id", "email_or_username"],
        value: Union[ObjectId, str],
        set_online: bool = False,
    ) -> Optional[UserModel]:
        filt = {}
        if key == "_id":
            filt["_id"] = value
        elif key == "email_or_username":
            filt["$or"] = [{"email": value}, {"username": value}]

        res = await self.collection.find_one_and_update(
            filt,
            {"$set": {"last_login": datetime.now(UTC)}},
            return_document=ReturnDocument.BEFORE,
        )
        if res:
            return UserModel.model_validate(res)

        raise UserDoesNotExist

    async def auth(
        self, email_or_username: str, orig_password: str
    ) -> Optional[UserModel]:
        encrypted = encrypt_password(orig_password)
        res = await self.collection.find_one_and_update(
            {
                "$or": [{"email": email_or_username}, {"username": email_or_username}],
                "password": encrypted,
            },
            {
                "$set": {"last_login": datetime.now(UTC)},
            },
            return_document=ReturnDocument.BEFORE,
        )
        if res:
            return UserModel.model_validate(res)

        raise UserDoesNotExist

    async def oauth(
        self, data: dict[str, Any], provider: Oauth2Provider
    ) -> Optional[UserModel]:
        email = data["email"]
        username = data.get("login") or email.split("@")[0]
        res = await self.collection.find_one_and_update(
            {
                "email": email,
            },
            {
                "$set": {"last_login": datetime.now(UTC)},
            },
            return_document=ReturnDocument.AFTER,
        )
        if res:
            return UserModel.model_validate(res)

        return await self.create(username, email)

    async def create(
        self, username: str, email: str, orig_password: Optional[str] = None
    ) -> UserModel:
        if not await self.collection.find_one(
            {"$or": [{"username": username}, {"email": email}]}
        ):

            kwargs = {
                "username": username,
                "password": encrypt_password(orig_password) if orig_password else None,
            }

            lead = await self._parent.leads.get(key="email", value=email)

            if lead:
                kwargs["_id"] = lead.user_id

            user = UserModel(**kwargs)
            await self.collection.insert_one(user.model_dump(by_alias=True))
            await self._parent.confirms.create(
                confirmation_type=ConfirmationType.email,
                user_id=user.id,
                email=email,
                registered=True,
            )
            return user

        raise UserAlreadyExists

    async def update(
        self,
        user_id: ObjectId,
        field: Literal["password", "email", "avatar"],
        value: Union[str, str, UploadFile],
        force: bool = False,
    ) -> None:
        if not force:
            if field == "email":
                await self._parent.confirms.create(
                    confirmation_type=ConfirmationType.email,
                    user_id=user_id,
                    email=value,
                )
            elif field == "password":
                value = encrypt_password(value)
            elif field == "avatar":
                key = f"{config().S3_AVATARS_PATH}/{user_id}"
                self._parent.s3_client.upload_fileobj(
                    Fileobj=value.file,
                    Bucket=config().S3_BUCKET_NAME,
                    Key=key,
                    ExtraArgs={"ContentType": value.content_type},
                )
                value = key.removeprefix("/")

        await self.collection.update_one({"_id": user_id}, {"$set": {field: value}})

    async def restore_password(self, email: str) -> None:
        user = await self.get(key="email_or_username", value=email)
        if user:
            confirm = await self._parent.confirms.create(
                confirmation_type=ConfirmationType.password,
                user_id=user.id,
            )
            get_mail().send_targeted(
                "password", email, {"reset_url": gen_confirm_url(confirm)}
            )

    async def startup(self) -> None:
        pass
