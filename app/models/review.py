from app.models.base_schema import MongoBaseModel, PyObjectId
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from pydantic import Field
class Review(MongoBaseModel):
    rating: int = Field(lt=6, gt=0) # 1 to 5
    review_text: str
    
    # Relationships
    user_id: PyObjectId
    book_id: PyObjectId

# --- Review Creation Schema (User-Friendly) ---
class ReviewCreate(BaseModel):
    """
    Schema for creating a review. User-friendly - no user_id required.
    User ID is auto-assigned from authentication.
    """
    book_id: str = Field(..., description="ID of the book being reviewed")
    rating: int = Field(..., ge=1, le=5, description="Rating from 1 to 5")
    review_text: str = Field(..., min_length=10, max_length=1000, description="Review content")

# --- Review Update Schema ---
class ReviewUpdate(BaseModel):
    """Schema for updating a review. Only rating and text can be updated."""
    rating: Optional[int] = Field(None, ge=1, le=5)
    review_text: Optional[str] = Field(None, min_length=10, max_length=1000)

# --- Review Response Schema ---
class ReviewResponse(BaseModel):
    """Response schema for review with additional details"""
    id: str = Field(alias="_id")
    rating: int
    review_text: str
    book_id: str
    user_id: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        populate_by_name = True


class ReviewUserSummary(BaseModel):
    id: PyObjectId = Field(alias="_id")
    username: str
    email: str


class ReviewBookSummary(BaseModel):
    id: PyObjectId = Field(alias="_id")
    title: str
    author: str


class ReviewDetail(BaseModel):
    id: PyObjectId = Field(alias="_id")
    rating: int
    review_text: str
    created_at: datetime
    updated_at: datetime
    user: Optional[ReviewUserSummary] = None
    book: Optional[ReviewBookSummary] = None

    class Config:
        populate_by_name = True
