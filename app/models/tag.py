from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from app.models.base_schema import MongoBaseModel


class Tag(MongoBaseModel):
    name: str


class TagCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)


class TagUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=50)


class TagResponse(BaseModel):
    id: str = Field(alias="_id")
    name: str
    created_at: datetime
    updated_at: datetime

    class Config:
        populate_by_name = True