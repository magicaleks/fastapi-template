from functools import lru_cache

from src.repo.implements.manager import DatabaseManager


@lru_cache
def get_database() -> DatabaseManager:
    return DatabaseManager()
