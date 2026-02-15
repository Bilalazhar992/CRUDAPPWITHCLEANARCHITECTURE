from typing import Optional, Dict, Any, List
from datetime import datetime
from bson import ObjectId
from pymongo import ReturnDocument
from app.db.database import get_database


class BookQueries:
    """Database queries for book operations"""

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
                    "from": "tags",
                    "localField": "tag_ids",
                    "foreignField": "_id",
                    "as": "tags",
                }
            },
            {
                "$lookup": {
                    "from": "reviews",
                    "let": {"bookId": "$_id"},
                    "pipeline": [
                        {"$match": {"$expr": {"$eq": ["$book_id", "$$bookId"]}}},
                        # **How it works:**

                        # 1. **`let: {"bookId": "$_id"}`** - Creates a variable `bookId` and stores the current book's `_id` in it
                        # 2. **`$$bookId`** - References that variable inside the pipeline (double `$$` means it's a variable)
                        # 3. **`$book_id`** - Refers to the review document's `book_id` field (single `$` means it's a field)

                        # ---

                        # ## Visual Explanation

                        # ### Without `let` (Doesn't work):
                        # ```
                        # 📚 Book {_id: "book1"}
                        #     ↓
                        # Enter "reviews" collection context
                        #     ↓
                        # Try to use "$_id" → ❌ This now means review._id, not book._id!
                        #     ↓
                        # Wrong matches or no matches
                        # ```

                        # ### With `let` (Works correctly):
                        # ```
                        # 📚 Book {_id: "book1"}
                        #     ↓
                        # Store book._id in variable $$bookId = "book1"
                        #     ↓
                        # Enter "reviews" collection context
                        #     ↓
                        # Match where review.book_id == $$bookId ("book1")
                        #     ↓
                        # ✅ Correct reviews found!
                        {"$sort": {"created_at": -1}},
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
                            "$project": {
                                "_id": 1,
                                "rating": 1,
                                "review_text": 1,
                                "created_at": 1,
                                "user": {
                                    "_id": "$user._id",
                                    "username": "$user.username",
                                    "email": "$user.email",
                                },
                            }
                        },
                    ],
                    "as": "reviews",
                }
            },
        ]

    @staticmethod
    async def create_book(book_data: Dict[str, Any]) -> Dict[str, Any]:
        database = await get_database()
        payload = {
            **book_data,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        }
        result = await database["books"].insert_one(payload)
        payload["_id"] = result.inserted_id
        return payload

    @staticmethod
    async def list_books(skip: int, limit: int) -> List[Dict[str, Any]]:
        database = await get_database()
        cursor = database["books"].find().skip(skip).limit(limit)
        return [doc async for doc in cursor]

    @staticmethod
    async def list_books_with_relations(skip: int, limit: int) -> List[Dict[str, Any]]:
        database = await get_database()
        pipeline = [{"$sort": {"created_at": -1}}, {"$skip": skip}, {"$limit": limit}]
        pipeline.extend(BookQueries._lookup_pipeline())
        cursor = database["books"].aggregate(pipeline)
        return [doc async for doc in cursor]

    @staticmethod
    async def find_book_by_id(book_id: str) -> Optional[Dict[str, Any]]:
        if not ObjectId.is_valid(book_id):
            return None
        database = await get_database()
        return await database["books"].find_one({"_id": ObjectId(book_id)})

    @staticmethod
    async def find_book_with_relations(book_id: str) -> Optional[Dict[str, Any]]:
        if not ObjectId.is_valid(book_id):
            return None
        database = await get_database()
        pipeline = [{"$match": {"_id": ObjectId(book_id)}}]
        pipeline.extend(BookQueries._lookup_pipeline())
        cursor = database["books"].aggregate(pipeline)
        results = [doc async for doc in cursor]
        return results[0] if results else None

    @staticmethod
    async def update_book(book_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if not ObjectId.is_valid(book_id):
            return None
        database = await get_database()
        updates["updated_at"] = datetime.utcnow()
        return await database["books"].find_one_and_update(
            {"_id": ObjectId(book_id)},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )

    @staticmethod
    async def delete_book(book_id: str) -> Optional[Dict[str, Any]]:
        if not ObjectId.is_valid(book_id):
            return None
        database = await get_database()
        return await database["books"].find_one_and_delete({"_id": ObjectId(book_id)})

    @staticmethod
    async def get_existing_tags(tag_names: List[str]) -> List[Dict[str, Any]]:
        """
        Get only existing tags from the database.
        Non-existent tags are ignored (not created).
        Only admins can create tags separately.
        """
        if not tag_names:
            return []
        
        # Normalize tag names (lowercase, trim whitespace)
        normalized = [name.strip().lower() for name in tag_names if name.strip()]
        
        if not normalized:
            return []
        
        database = await get_database()
        
        # Find only existing tags, ignore missing ones
        existing = await database["tags"].find(
            {"name": {"$in": normalized}}
        ).to_list(None)
        
        return existing

    @staticmethod
    async def get_tags_by_ids(tag_ids: List[Any]) -> List[Dict[str, Any]]:
        if not tag_ids:
            return []
        database = await get_database()
        return await database["tags"].find({"_id": {"$in": tag_ids}}).to_list(None)

