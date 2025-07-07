from enum import StrEnum
from typing import Optional

from src.models.base import DatabaseModel


class ConfirmationType(StrEnum):
    email = "email"
    password = "password"


class ConfirmationModel(DatabaseModel):
    confirmation_type: ConfirmationType
    ai_id: int
    token: str
    email: Optional[str] = None
    registered: bool = False
    confirmed: bool = False
