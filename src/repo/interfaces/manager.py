from motor.motor_asyncio import AsyncIOMotorClient

from src.repo.interfaces.confirms import ConfirmsManagerInterface
from src.repo.interfaces.users import UsersManagerInterface
from src.repo.interfaces.wallet import WalletManagerInterface


class DatabaseManagerInterface:

    client: AsyncIOMotorClient
    users: UsersManagerInterface
    confirms: ConfirmsManagerInterface
    wallet: WalletManagerInterface
