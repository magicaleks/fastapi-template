from datetime import datetime
from enum import StrEnum
from typing import Annotated, Optional, Union, Any

from pydantic import Field

from src.models.base import BaseModel, Currency, DatabaseModel


class AuthService(StrEnum):
    qubu = "qubu"
    qudata = "qudata"
    system = "system"


class UserBalance(BaseModel):
    """
    Abstract model for user balance; Cannot be used directly
    """

    fiat: float = 0
    fiat_currency: Currency = Currency.usd
    tokens: float = 0  # TODO: or int? or must be convertable


class Oauth2Provider(StrEnum):
    google = "google-oauth2"
    github = "github"


class Oauth2Connection(BaseModel):
    user_id: Union[int, str]
    data: dict[str, Any]
    provider: Oauth2Provider


class UserStatus(StrEnum):
    registration = "registration"
    active = "active"
    blocked = "blocked"
    deleted = "deleted"


class ScopePermissions:
    pass



class UserModel(DatabaseModel):
    ai_id: int
    username: Annotated[Optional[str], Field(min_length=3, max_length=64)] = None
    first_name: Annotated[Optional[str], Field(min_length=1, max_length=128)] = None
    last_name: Annotated[Optional[str], Field(min_length=1, max_length=128)] = None
    password: Annotated[Optional[str], Field(max_length=64)] = None
    avatar: Optional[str] = None
    email: Optional[str] = None
    last_login: Optional[datetime] = None
    services: list[AuthService] = []
    oauth2_connections: dict[Oauth2Provider, Oauth2Connection] = {}
    scopes: dict[AuthService, list[str]] = {}
    status: UserStatus = UserStatus.registration
