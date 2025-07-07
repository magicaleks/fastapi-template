import secrets
from typing import Optional

from bson import ObjectId

from src.models.confirmations import ConfirmationModel, ConfirmationType
from src.repo.base import BaseModelManager
from src.repo.exceptions import EntityDoesNotExist
from src.repo.interfaces.confirms import ConfirmsManagerInterface
from src.utils.mail import get_mail
from src.utils.urls import gen_confirm_url


class ConfirmsManager(BaseModelManager, ConfirmsManagerInterface):

    async def create(
        self,
        confirmation_type: ConfirmationType,
        user_id: ObjectId,
        email: Optional[str] = None,
        registered: bool = False,
    ) -> ConfirmationModel:
        confirm = ConfirmationModel(
            confirmation_type=confirmation_type,
            user_id=user_id,
            token=secrets.token_hex(24),
            email=email,
            registered=registered,
        )

        if confirm.confirmation_type == ConfirmationType.email and confirm.registered:
            get_mail().send_targeted(
                "confirm",
                recipient=confirm.email,
                context={"confirm_url": gen_confirm_url(confirm)},
            )
        elif confirm.confirmation_type == ConfirmationType.email:
            get_mail().send_targeted(
                "update_email",
                recipient=confirm.email,
                context={"confirm_url": gen_confirm_url(confirm)},
            )
        else:
            get_mail().send_targeted(
                "password",
                recipient=confirm.email,
                context={"reset_url": gen_confirm_url(confirm)},
            )

        await self.collection.insert_one(confirm.model_dump(by_alias=True))
        return confirm

    async def confirm(
        self, token: str, password: Optional[str] = None
    ) -> ConfirmationModel:
        data = await self.collection.find_one_and_update(
            {"token": token, "confirmed": password is not None},
            {"$set": {"confirmed": True}},
        )
        if not data:
            raise EntityDoesNotExist

        confirm = ConfirmationModel.model_validate(data)
        if confirm.confirmation_type == ConfirmationType.email:
            await self._parent.users.update(
                user_id=confirm.user_id, field="email", value=confirm.email, force=True
            )
            if confirm.registered:
                get_mail().send_targeted("registered", confirm.email)
        elif confirm.confirmation_type == ConfirmationType.password and password:
            get_mail().send_targeted("password_changed", confirm.email)
            await self._parent.users.update(
                user_id=confirm.user_id,
                field="password",
                value=password,
            )

        return confirm

    async def startup(self) -> None:
        pass
