from typing import Optional, Dict, Any, List
from datetime import datetime
from bson import ObjectId
from pymongo import ReturnDocument
from app.db.database import get_database


class ReviewQueries:
    """Database queries for review operations"""

    @staticmethod
    def _lookup_pipeline() -> List[Dict[str, Any]]:
        return [
            {
                "$lookup": {
                    "from": "users",
                    "localField": "user_id",
                    "foreignField": "_id",
                    "as": "user",
                }
            },
            {"$unwind": {"path": "$user", "preserveNullAndEmptyArrays": True}},
            {
                "$lookup": {
                    "from": "books",
                    "localField": "book_id",
                    "foreignField": "_id",
                    "as": "book",
                }
            },
            {"$unwind": {"path": "$book", "preserveNullAndEmptyArrays": True}},
        ]

    @staticmethod
    async def create_review(review_data: Dict[str, Any]) -> Dict[str, Any]:
        database = await get_database()
        payload = {
            **review_data,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        }
        result = await database["reviews"].insert_one(payload)
        payload["_id"] = result.inserted_id
        return payload

    @staticmethod
    async def list_reviews_by_book(book_id: str, skip: int, limit: int) -> List[Dict[str, Any]]:
        if not ObjectId.is_valid(book_id):
            return []
        database = await get_database()
        cursor = (
            database["reviews"]
            .find({"book_id": ObjectId(book_id)})
            .sort("created_at", -1)
            .skip(skip)
            .limit(limit)
        )
        return [doc async for doc in cursor]

    @staticmethod
    async def list_reviews_by_book_with_relations(book_id: str, skip: int, limit: int) -> List[Dict[str, Any]]:
        if not ObjectId.is_valid(book_id):
            return []
        database = await get_database()
        pipeline = [
            {"$match": {"book_id": ObjectId(book_id)}},
            {"$sort": {"created_at": -1}},
            {"$skip": skip},
            {"$limit": limit},
        ]
        pipeline.extend(ReviewQueries._lookup_pipeline())
        cursor = database["reviews"].aggregate(pipeline)
        return [doc async for doc in cursor]

    @staticmethod
    async def list_reviews_by_user(user_id: str, skip: int, limit: int) -> List[Dict[str, Any]]:
        if not ObjectId.is_valid(user_id):
            return []
        database = await get_database()
        cursor = (
            database["reviews"]
            .find({"user_id": ObjectId(user_id)})
            .sort("created_at", -1)
            .skip(skip)
            .limit(limit)
        )
        return [doc async for doc in cursor]

    @staticmethod
    async def list_reviews_by_user_with_relations(user_id: str, skip: int, limit: int) -> List[Dict[str, Any]]:
        if not ObjectId.is_valid(user_id):
            return []
        database = await get_database()
        pipeline = [
            {"$match": {"user_id": ObjectId(user_id)}},
            {"$sort": {"created_at": -1}},
            {"$skip": skip},
            {"$limit": limit},
        ]
        pipeline.extend(ReviewQueries._lookup_pipeline())
        cursor = database["reviews"].aggregate(pipeline)
        return [doc async for doc in cursor]

    @staticmethod
    async def find_review_by_id(review_id: str) -> Optional[Dict[str, Any]]:
        if not ObjectId.is_valid(review_id):
            return None
        database = await get_database()
        return await database["reviews"].find_one({"_id": ObjectId(review_id)})

    @staticmethod
    async def find_review_with_relations(review_id: str) -> Optional[Dict[str, Any]]:
        if not ObjectId.is_valid(review_id):
            return None
        database = await get_database()
        pipeline = [{"$match": {"_id": ObjectId(review_id)}}]
        pipeline.extend(ReviewQueries._lookup_pipeline())
        cursor = database["reviews"].aggregate(pipeline)
        results = [doc async for doc in cursor]
        return results[0] if results else None

    @staticmethod
    async def update_review(review_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if not ObjectId.is_valid(review_id):
            return None
        database = await get_database()
        updates["updated_at"] = datetime.utcnow()
        return await database["reviews"].find_one_and_update(
            {"_id": ObjectId(review_id)},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )

    @staticmethod
    async def delete_review(review_id: str) -> Optional[Dict[str, Any]]:
        if not ObjectId.is_valid(review_id):
            return None
        database = await get_database()
        return await database["reviews"].find_one_and_delete({"_id": ObjectId(review_id)})
