from functools import lru_cache

from fastapi import Depends
from fastapi.params import Depends as DependsClass
from fastapi_limiter.depends import RateLimiter

from src.core.config import config
from src.utils.rl import api_identifier


@lru_cache
def get_api_rl_dependency() -> DependsClass:
    return Depends(
        RateLimiter(
            times=config().RL_TIMES,
            seconds=config().RL_SECONDS,
            identifier=api_identifier,
        )
    )
