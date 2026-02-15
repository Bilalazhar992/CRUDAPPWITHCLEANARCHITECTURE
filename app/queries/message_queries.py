from typing import List

from app.db.database import get_database
from app.models.message import MessageSchema
from fastapi.encoders import jsonable_encoder

class MessageQueries:
    @staticmethod
    async def create_message(message_data: MessageSchema) -> MessageSchema:
        # Convert Pydantic model to dict
        msg_dict = jsonable_encoder(message_data)
        database = await get_database()
        # ---------------------------------------------------------
        # FIX IS HERE: Remove '_id' if it is None
        # This forces MongoDB to generate a unique ObjectId
        # ---------------------------------------------------------
        if "_id" in msg_dict and msg_dict["_id"] is None:
            del msg_dict["_id"]

        new_msg = await database["messages"].insert_one(msg_dict)
        
        # Fetch the created message to return it
        created_msg = await database["messages"].find_one({"_id": new_msg.inserted_id})
        return MessageSchema(**created_msg)

    @staticmethod
    async def get_chat_history(user1: str, user2: str, limit: int = 50) -> List[MessageSchema]:
        database = await get_database()
        cursor = database["messages"].find({
            "$or": [
                {"sender_id": user1, "receiver_id": user2},
                {"sender_id": user2, "receiver_id": user1}
            ]
        }).sort("created_at", -1).limit(limit)

        messages = await cursor.to_list(length=limit)
        return [MessageSchema(**msg) for msg in messages][::-1]