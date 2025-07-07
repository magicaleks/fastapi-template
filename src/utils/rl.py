from starlette.requests import Request

from src.core.config import config


async def api_identifier(request: Request) -> str:
    token = request.headers.get(config().API_KEY_HEADER)
    real_ip = request.headers.get(config().REAL_IP_HEADER)
    return token or real_ip
