from abc import abstractmethod

from motor.motor_asyncio import AsyncIOMotorCollection


class BaseManagerInterface:
    collection_name: str
    collection: AsyncIOMotorCollection

    @abstractmethod
    async def startup(self) -> None:
        pass
