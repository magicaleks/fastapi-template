from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.responses import Response

from src.api.responses import JsonResponse


async def handle_not_found_exception(
    request: Request, exception: Exception
) -> Response:
    raise HTTPException(status_code=404, detail="Not Found")


async def handle_http_exception(_: Request, exception: HTTPException) -> Response:
    return JsonResponse(
        content=exception.detail,
        status_code=exception.status_code,
        headers=exception.headers,
    )
