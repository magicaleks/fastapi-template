from fastapi import FastAPI, HTTPException

# from fastapi_oauth2.router import router as oauth2_router
from starlette import status
from starlette.middleware.cors import SAFELISTED_HEADERS, CORSMiddleware

from src.apps.base.app import BaseApplication
from src.apps.base.handlers import handle_http_exception, handle_not_found_exception
from src.apps.base.responses import JsonResponse
from src.apps.public.routes import router
from src.core.config import config
from src.core.xlogging import XLogger
from src.repo.exceptions import EntityDoesNotExist


class PublicApplication(BaseApplication):

    # noinspection PyTypeChecker
    def _middlewares(self, app: FastAPI) -> None:
        if config().ENVIRONMENT == "prod":
            allowed_origins = [
                "https://qudata.ai",
                "https://www.qudata.ai",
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

    # noinspection PyTypeChecker
    def _handlers(self, app: FastAPI) -> None:

        app.add_exception_handler(EntityDoesNotExist, handle_not_found_exception)
        app.add_exception_handler(status.HTTP_404_NOT_FOUND, handle_http_exception)
        app.add_exception_handler(HTTPException, handle_http_exception)

    def _routes(self, app: FastAPI) -> None:
        app.include_router(router)
        # app.include_router(oauth2_router)


Public = PublicApplication(
    app=FastAPI(
        debug=config().ENVIRONMENT != "prod",
        title=config().PUBLIC_PROJECT_NAME,
        version=config().PUBLIC_VERSION,
        default_response_class=JsonResponse,
        servers=(
            [
                {
                    "url": config().PUBLIC_APP_DOMAIN,
                    "description": "Production environment",
                },
            ]
        ),
    ),
    base_path_or_host=config().PUBLIC_APP_PATH,
    logger=XLogger("public"),
)
