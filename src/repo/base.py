import boto3
from botocore.exceptions import ClientError
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorCollection
from mypy_boto3_s3.client import S3Client
from pymongo.errors import OperationFailure

from src.core.config import config
from src.repo.interfaces.manager import DatabaseManagerInterface


class CannotConnectToDatabase(Exception):
    pass


class MongoManager:

    client = AsyncIOMotorClient(config().MONGO_URI)

    @classmethod
    async def _mongo_healthcheck(cls) -> None:
        try:
            await cls.client.server_info()
        except OperationFailure as e:
            raise CannotConnectToDatabase(*e.args)


class BaseModelManager:

    collection_name: str
    collection: AsyncIOMotorCollection
    _parent: DatabaseManagerInterface

    def __init__(self, collection: str, parent: DatabaseManagerInterface) -> None:
        self.collection_name = collection
        self.collection = parent.client[config().MONGO_DATABASE][self.collection_name]
        self._parent = parent
