import json
from typing import Optional, Type, Union

from starlette import status
from starlette.responses import JSONResponse as _JSONResponse

from src.models.base import BaseModel, ResponseModel


class OkResponse[T: Union[ResponseModel, list[ResponseModel]]](BaseModel):
    ok: bool = True
    data: Optional[T] = None


class PaginationResponse(OkResponse):
    total_items: int = 0


class ErrorResponse(BaseModel):
    ok: bool = False
    message: Optional[str] = None
    data: None = None


class JsonResponse(_JSONResponse):

    def render(self, content: Union[dict, str, None]) -> bytes:
        if self.status_code >= status.HTTP_400_BAD_REQUEST:
            data = ErrorResponse(message=content)
            return data.model_dump_json(
                by_alias=True,
                indent=None,
            ).encode("utf-8")
        else:
            if content is None:
                return (
                    OkResponse(data=None)
                    .model_dump_json(
                        by_alias=True,
                        indent=None,
                    )
                    .encode("utf-8")
                )
            else:
                return json.dumps(content, ensure_ascii=False).encode("utf-8")


def response_docs(
    response_model: Union[Type, None], with_pagination: bool = False
) -> Type[OkResponse]:
    if with_pagination:
        return PaginationResponse[response_model]
    else:
        return OkResponse[response_model] if response_model is not None else None


def response(
    data: Union[
        ResponseModel, list[ResponseModel], dict, tuple[list[ResponseModel], int], None
    ],
) -> OkResponse:
    if isinstance(data, tuple):
        return PaginationResponse[type(data[0])](data=data[0], total_items=data[1])
    else:
        return OkResponse[type(data)](data=data)
