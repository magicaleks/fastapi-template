from src.repo.base import MongoManager, S3Manager
from src.repo.implements.confirms import ConfirmsManager
from src.repo.implements.users import UsersManager
from src.repo.implements.wallet import WalletManager
from src.repo.interfaces.base import BaseManagerInterface
from src.repo.interfaces.confirms import ConfirmsManagerInterface
from src.repo.interfaces.manager import DatabaseManagerInterface
from src.repo.interfaces.users import UsersManagerInterface
from src.repo.interfaces.wallet import WalletManagerInterface


class DatabaseManager(MongoManager, DatabaseManagerInterface):

    def __init__(self) -> None:
        self.users: UsersManagerInterface = UsersManager(
            collection="users", parent=self
        )
        self.confirms: ConfirmsManagerInterface = ConfirmsManager(
            collection="confirms", parent=self
        )
        self.wallet: WalletManagerInterface = WalletManager(
            collection="wallets", parent=self
        )

    async def healthcheck(self) -> None:
        for method in dir(self):
            if method.startswith("_") and method.endswith("healthcheck"):
                await getattr(self, method)()

    async def startup(self) -> None:
        for mngr in self.__dict__.values():
            if isinstance(mngr, BaseManagerInterface):
                await mngr.startup()
