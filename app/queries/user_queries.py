from typing import Optional, Dict, Any
from datetime import datetime
from bson import ObjectId
from app.db.database import get_database


class UserQueries:
    """Database queries for user operations"""
    
    @staticmethod
    async def find_user_by_email(email: str) -> Optional[Dict[str, Any]]:
        """
        Find user by email
        
        Args:
            email: User email address
            
        Returns:
            User document or None
        """
        database = await get_database()
        return await database["users"].find_one({"email": email})
    
    @staticmethod
    async def find_user_by_username(user_name: str) -> Optional[Dict[str, Any]]:
        """
        Find user by username
        
        Args:
            user_name: Username
            
        Returns:
            User document or None
        """
        database = await get_database()
        return await database["users"].find_one({"username": user_name})

    @staticmethod
    async def find_user_by_id(user_id: Any) -> Optional[Dict[str, Any]]:
        if not user_id:
            return None
        if isinstance(user_id, str) and not ObjectId.is_valid(user_id):
            return None
        database = await get_database()
        lookup_id = ObjectId(user_id) if isinstance(user_id, str) else user_id
        return await database["users"].find_one({"_id": lookup_id})
    
    @staticmethod
    async def create_user(user_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a new user
        
        Args:
            user_name: Username
            email: User email address
            
        Returns:
            Created user document
        """
        database = await get_database()
        payload = {
            **user_data,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        }
        result = await database["users"].insert_one(payload)
        payload["_id"] = result.inserted_id
        return payload

