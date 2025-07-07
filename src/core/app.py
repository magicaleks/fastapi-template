from asyncio import get_event_loop
from contextlib import asynccontextmanager

import redis.asyncio as redis
from fastapi import FastAPI, HTTPException
from fastapi_limiter import FastAPILimiter
from starlette import status
from starlette.middleware.cors import CORSMiddleware, SAFELISTED_HEADERS

from src.api.handlers import handle_not_found_exception, handle_http_exception
from src.api.responses import JsonResponse
from src.api.routes import router
from src.core.config import config
from src.core.xlogging import get_logger
from src.repo import get_database
from src.repo.exceptions import EntityDoesNotExist


@asynccontextmanager
async def lifespan(_app: FastAPI):

    print("Current mongodb uri:", config().MONGO_URI)
    await get_database().healthcheck()
    await get_database().startup()

    loop = get_event_loop()

    get_logger("uvicorn")
    get_logger("uvicorn.error")
    get_logger("uvicorn.access")

    redis_connection = redis.from_url(
        config().REDIS_URI, encoding="utf-8", decode_responses=True
    )
    await FastAPILimiter.init(redis_connection, prefix=config().REDIS_PREFIX)

    background_tasks = [loop.create_task(task) for task in []]

    yield

    for task in background_tasks:
        if not task.cancelled():
            task.cancel()


app = FastAPI(
    debug=config().ENVIRONMENT != "prod",
    title=config().PROJECT_NAME,
    version=config().API_VERSION,
    default_response_class=JsonResponse,
    servers=(
        [
            {
                "url": config().MAIN_DOMAIN,
                "description": "Production environment",
            },
        ]
    ),
)


if config().ENVIRONMENT == "prod":
    allowed_origins = [
        "https://id.qubu.ai",
        "http://localhost:3000",
    ]
else:
    allowed_origins = [
        "*",
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=(
        ["*"] if config().ENVIRONMENT == "dev" else SAFELISTED_HEADERS
    ),  # Или укажите конкретные заголовки
    expose_headers=["*"],
)



app.add_exception_handler(EntityDoesNotExist, handle_not_found_exception)
app.add_exception_handler(status.HTTP_404_NOT_FOUND, handle_http_exception)
app.add_exception_handler(HTTPException, handle_http_exception)


app.include_router(router)
