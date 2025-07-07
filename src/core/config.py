# Загружаем конфигурации из env и json-файлов
from datetime import timedelta
from functools import lru_cache
from pathlib import Path
from typing import Literal, Optional, Tuple, Type

from pydantic_settings import (
    BaseSettings,
    DotEnvSettingsSource,
    EnvSettingsSource,
    JsonConfigSettingsSource,
    PydanticBaseSettingsSource,
)


class JsonConfig(BaseSettings):
    # CORE
    API_VERSION: str = "v0"
    ENVIRONMENT: Literal["dev", "test", "prod"] = "dev"

    # LOGGING
    LOGGING_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    LOGGING_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    # REPO
    MONGO_URI: str = "mongodb://localhost:27018"
    MONGO_DATABASE: str = f"QUDATA_{ENVIRONMENT.upper()}"

    REDIS_URI: str = "redis://localhost:6379"
    REDIS_PREFIX: str = "QUDATA_"

    R2_ENDPOINT_URL: str
    R2_ACCESS_KEY_ID: str
    R2_SECRET_ACCESS_KEY: str
    R2_ACCOUNT_ID: str
    S3_BUCKET_NAME: str = "qubu_id"
    S3_AVATARS_PATH: str = "/avatars"

    # RL
    RL_TIMES: int = 10
    RL_SECONDS: int = 5

    # MAIL
    SES_REGION: str
    SES_ACCESS_KEY_ID: str
    SES_SECRET_ACCESS_KEY: str
    SES_MAIL_SOURCE: str = "no_reply@qudata.ai"

    # HEADERS
    API_KEY_HEADER: str = "X-Api-Key"
    REAL_IP_HEADER: str = "X-Real-IP"

    # OAUTH2
    GOOGLE_OAUTH2_CLIENT_ID: str
    GOOGLE_OAUTH2_CLIENT_SECRET: str
    GOOGLE_OAUTH2_SCOPES: list[str] = ["email"]

    GITHUB_OAUTH2_CLIENT_ID: str
    GITHUB_OAUTH2_CLIENT_SECRET: str
    GITHUB_OAUTH2_SCOPES: list[str] = ["user:email"]

    # AUTH
    SECRET_KEY: str

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        print("DEBUG: MONGO_URI sources:")
        print(f"1. From kwargs: {kwargs.get('MONGO_URI')}")
        print(f"2. From env: {self.model_config.get('env_file')}")
        print(f"3. From json: {self.model_config.get('json_file')}")
        print(f"4. Final value: {self.MONGO_URI}")

    class Config:
        APP_PATH = Path(__file__).parent.parent.parent
        json_file = APP_PATH.joinpath("config.json")
        json_file_encoding = "utf-8"
        env_file = APP_PATH.joinpath(".env")
        env_file_encoding = "utf-8"
        case_sensitive = False

    @classmethod
    def settings_customise_sources(
        cls, settings_cls: Type[BaseSettings], **kwargs
    ) -> Tuple[PydanticBaseSettingsSource, ...]:
        # Приоритет переменным окружения
        return (
            EnvSettingsSource(
                settings_cls,
                case_sensitive=False,
            ),
            DotEnvSettingsSource(
                settings_cls,
                env_file=settings_cls.model_config["env_file"],
                env_file_encoding=settings_cls.model_config["env_file_encoding"],
            ),
            JsonConfigSettingsSource(
                settings_cls,
                json_file=settings_cls.model_config["json_file"],
                json_file_encoding=settings_cls.model_config["json_file_encoding"],
            ),
        )


class Config(JsonConfig):
    APP_PATH: Path = Path(__file__).parent.parent.parent.resolve()
    PROJECT_NAME: str = "QubuID API"

    # FILES
    ASSETS_PATH: Path = APP_PATH.joinpath("assets").resolve()
    LOGS_PATH: Path = ASSETS_PATH.joinpath("logs").resolve()
    MAIL_PATH: Path = ASSETS_PATH.joinpath("mail").resolve()
    MAIL_TEMPLATES_PATH: Path = MAIL_PATH.joinpath("templates").resolve()

    # DOMAINS
    MAIN_DOMAIN: str = "https://id.qubu.ai"


@lru_cache
def config() -> Config:
    return Config()


config().ASSETS_PATH.mkdir(parents=True, exist_ok=True)
config().LOGS_PATH.mkdir(parents=True, exist_ok=True)
config().MAIL_TEMPLATES_PATH.mkdir(parents=True, exist_ok=True)
