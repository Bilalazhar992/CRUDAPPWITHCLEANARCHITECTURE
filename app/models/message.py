from pydantic import  BaseModel, Field
from datetime import datetime

from app.models.base_schema import MongoBaseModel, PyObjectId



class MessageSchema(MongoBaseModel):
    
    sender_id: PyObjectId
    receiver_id: PyObjectId # User ID of the receiver
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_read: bool = False

    class Config:
        populate_by_name = True
        json_encoders = {datetime: lambda v: v.isoformat()}

        json_schema_extra = {
            "example": {
                "sender_id": "user_123",
                "receiver_id": "user_456",
                "content": "Hello there!",
                "created_at": "2023-10-10T12:00:00"
            }
        }

class MessageCreate(BaseModel):
    receiver_id: PyObjectId
    content: str