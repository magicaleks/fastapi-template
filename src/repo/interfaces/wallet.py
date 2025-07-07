from typing import Optional

from bson import ObjectId

from src.apps.public.models.wallet import TransactionResponse
from src.models.base import Currency
from src.models.wallet import TransactionModel, TransactionProvider, TransactionType
from src.repo.interfaces.base import BaseManagerInterface


class WalletManagerInterface(BaseManagerInterface):

    async def get_all(
        self,
        user_id: ObjectId,
        start: int = 0,
        limit: int = 10,
    ) -> tuple[list[TransactionResponse], int]:
        aggregation = [
            {"$match": {"user_id": user_id}},
            {
                "$facet": {
                    "data": [
                        {
                            "$skip": start,
                        },
                        {
                            "$limit": limit,
                        },
                    ],
                    "meta": [
                        {"$count": "total_items"},
                    ],
                }
            },
        ]

        documents = await self.collection.aggregate(aggregation).to_list(length=1)
        if not documents or not documents[0].get("meta"):
            return [], 0

        docs = documents[0].get("data", [])
        total_items = documents[0].get("meta", [{}])[0].get("total_items", 0)

        res: list[TransactionResponse] = [
            TransactionResponse.model_validate(doc) for doc in docs
        ]

        return res, total_items

    async def create(
        self,
        user_id: ObjectId,
        transaction_type: TransactionType,
        amount: float,
        currency: Currency,
        transaction_provider: Optional[TransactionProvider] = None,
        confirmed: bool = False,
    ) -> TransactionModel:
        tx = TransactionModel(
            user_id=user_id,
            transaction_type=transaction_type,
            amount=amount,
            confirmed=confirmed,
            transaction_provider=transaction_provider,
        )

        res = await self.collection.insert_one(tx.model_dump(by_alias=True))

        return tx

    async def confirm(
        self,
        user_id: ObjectId,
        transaction_id: ObjectId,
    ) -> Optional[TransactionModel]:
        res = await self.collection.find_one_and_update(
            {"_id": transaction_id, "user_id": user_id}, {"$set": {"confirmed": True}}
        )
        return TransactionModel.model_validate(res) if res else None

    async def startup(self) -> None:
        pass
