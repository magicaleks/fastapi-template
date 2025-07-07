from abc import abstractmethod
from typing import Optional

from bson import ObjectId

from src.models.confirmations import ConfirmationModel, ConfirmationType
from src.repo.interfaces.base import BaseManagerInterface


class ConfirmsManagerInterface(BaseManagerInterface):

    @abstractmethod
    async def create(
        self,
        confirmation_type: ConfirmationType,
        user_id: ObjectId,
        email: Optional[str] = None,
        registered: bool = False,
    ) -> ConfirmationModel:
        pass

    @abstractmethod
    async def confirm(
        self, token: str, password: Optional[str] = None
    ) -> ConfirmationModel:
        pass
