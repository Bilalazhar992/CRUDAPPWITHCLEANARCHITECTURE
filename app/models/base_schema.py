from typing import Optional, Generic, TypeVar
from datetime import datetime
from pydantic import BaseModel, Field, BeforeValidator, ConfigDict
from typing_extensions import Annotated

# --- 1. Helper for ObjectId ---
# MongoDB uses ObjectIds, but Pydantic works with Strings. 
# This helper converts ObjectId -> str automatically.
PyObjectId = Annotated[str, BeforeValidator(str)]

class MongoBaseModel(BaseModel):
    """Base model for all documents to handle _id and timestamps"""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
        json_encoders={datetime: lambda dt: dt.isoformat()}
    )


T = TypeVar("T")


class ResponseMetadata(BaseModel):
    status: str
    message: str
    responseCode: int


class ResponsePayload(BaseModel, Generic[T]):
    data: Optional[T] = None


class ResponseEnvelope(BaseModel, Generic[T]):
    metadata: ResponseMetadata
    payload: ResponsePayload[T]