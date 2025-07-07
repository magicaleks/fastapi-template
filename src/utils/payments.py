from typing import Union

from src.apps.public.models.wallet import DepositResponse
from src.models.wallet import TransactionModel


async def create_payment(tx: TransactionModel) -> Union[DepositResponse]:
    pass
