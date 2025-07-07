from enum import StrEnum
from typing import Optional

from bson import ObjectId

from src.models.base import Currency, DatabaseModel
from src.models.users import AuthService


class TransactionType(StrEnum):
    deposit = "deposit"
    withdrawal = "withdrawal"
    spending = "spending"
    earning = "earning"
    penalty = "penalty"


class TransactionProvider(StrEnum):
    ukassa = "ukassa"
    crypto = "crypto"


class TransactionModel(DatabaseModel):
    user_id: ObjectId
    ai_id: int
    service: AuthService
    transaction_type: TransactionType
    transaction_provider: Optional[TransactionProvider] = None
    amount: float
    currency: Currency
    confirmed: bool = False
