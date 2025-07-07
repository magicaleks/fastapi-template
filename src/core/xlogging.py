import sys
from functools import lru_cache
from logging import FileHandler, Formatter, StreamHandler, getLogger

from src.core.config import config


class XLogger:

    def __init__(self, service_name: str) -> None:
        self._service_name = service_name
        self._logger = getLogger(service_name)
        self._setting()

    def _setting(self) -> None:
        self._logger.setLevel(config().LOGGING_LEVEL)
        self._logger.handlers.clear()

        filename = (
            config()
            .LOGS_PATH.joinpath(f"{config().ENVIRONMENT}-logs")
            .with_suffix(".txt")
        )
        self._logger.addHandler(FileHandler(filename=filename, encoding="utf-8"))
        self._logger.addHandler(StreamHandler(stream=sys.stdout))

        for handler in self._logger.handlers:
            handler.setFormatter(Formatter(fmt=config().LOGGING_FORMAT))

    def info(self, message: str) -> None:
        self._logger.info(message)

    def warning(self, message: str) -> None:
        self._logger.warning(message)

    def error(self, message: str, exc: Exception) -> None:
        self._logger.error(message, exc_info=exc)


@lru_cache
def get_logger(service_name: str) -> XLogger:
    return XLogger(service_name)
