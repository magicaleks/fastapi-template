from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated, Optional

from bson import ObjectId
from pydantic import BaseModel as _BaseModel
from pydantic import Field


class BaseModel(_BaseModel):
    model_config = {
        "frozen": False,
        "extra": "ignore",
        "validate_assignment": True,
        "arbitrary_types_allowed": True,
    }


class DatabaseModel(BaseModel):
    id: Annotated[ObjectId, Field(alias="_id", default_factory=ObjectId)]
    created_at: Annotated[datetime, Field(default_factory=lambda: datetime.now(UTC))]


class StrapiModel(DatabaseModel):
    document_id: Annotated[Optional[str], Field(validation_alias="documentId")] = None


class StrapiWithSortModel(StrapiModel):
    sort_id: Optional[int] = None


class WithMetaModel:
    meta_title: Optional[str] = None
    meta_description: Optional[str] = None


class Locale(StrEnum):
    ru = "ru"
    en = "en"


class Currency(StrEnum):
    usd = "USD"
    rub = "RUB"


class WithLocaleModel:
    locale: Optional[Locale] = None


class RequestModel(BaseModel):
    pass


class ResponseModel(BaseModel):
    pass
