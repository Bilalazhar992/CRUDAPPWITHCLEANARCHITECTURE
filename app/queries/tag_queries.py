from typing import Optional, Dict, Any, List
from datetime import datetime
from bson import ObjectId
from pymongo import ReturnDocument
from app.db.database import get_database


class TagQueries:
    """Database queries for tag operations"""

    @staticmethod
    async def create_tag(tag_data: Dict[str, Any]) -> Dict[str, Any]:
        database = await get_database()
        payload = {
            **tag_data,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        }
        result = await database["tags"].insert_one(payload)
        payload["_id"] = result.inserted_id
        return payload

    @staticmethod
    async def list_tags(skip: int, limit: int) -> List[Dict[str, Any]]:
        database = await get_database()
        cursor = database["tags"].find().sort("created_at", -1).skip(skip).limit(limit)
        return [doc async for doc in cursor]

    @staticmethod
    async def find_tag_by_id(tag_id: str) -> Optional[Dict[str, Any]]:
        if not ObjectId.is_valid(tag_id):
            return None
        database = await get_database()
        return await database["tags"].find_one({"_id": ObjectId(tag_id)})

    @staticmethod
    async def find_tag_by_name(name: str) -> Optional[Dict[str, Any]]:
        database = await get_database()
        return await database["tags"].find_one({"name": name})

    @staticmethod
    async def update_tag(tag_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if not ObjectId.is_valid(tag_id):
            return None
        database = await get_database()
        updates["updated_at"] = datetime.utcnow()
        return await database["tags"].find_one_and_update(
            {"_id": ObjectId(tag_id)},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )

    @staticmethod
    async def delete_tag(tag_id: str) -> Optional[Dict[str, Any]]:
        if not ObjectId.is_valid(tag_id):
            return None
        database = await get_database()
        return await database["tags"].find_one_and_delete({"_id": ObjectId(tag_id)})
