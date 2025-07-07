from abc import abstractmethod
from typing import Optional

from bson import ObjectId

from src.apps.public.models.wallet import TransactionResponse
from src.models.base import Currency
from src.models.wallet import TransactionModel, TransactionProvider, TransactionType
from src.repo.base import BaseModelManager
from src.repo.interfaces.wallet import WalletManagerInterface


class WalletManager(BaseModelManager, WalletManagerInterface):

    @abstractmethod
    async def get_all(
        self,
        user_id: ObjectId,
    ) -> list[TransactionResponse]:
        pass

    @abstractmethod
    async def create(
        self,
        user_id: ObjectId,
        transaction_type: TransactionType,
        amount: float,
        currency: Currency,
        transaction_provider: Optional[TransactionProvider] = None,
        confirmed: bool = False,
    ) -> TransactionResponse:
        pass

    @abstractmethod
    async def confirm(
        self,
        user_id: ObjectId,
        transaction_id: ObjectId,
    ) -> TransactionModel:
        pass
