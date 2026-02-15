
from pydantic import BaseModel, ConfigDict, Field
from app.models.base_schema import MongoBaseModel, PyObjectId
from typing import List
from datetime import datetime


from typing import Optional



class Book(MongoBaseModel):
    title: str
    author: str
    publisher: str
    published_date: str # Keeping simple as string for now
    page_count: int
    language: str
    
    # Relationships (References)
    user_id: PyObjectId  # The User who created the book
    tag_ids: List[PyObjectId] = [] # List of Tag IDs (Many-to-Many made simple)



# --- Book Creation Schema (User-Friendly) ---
class BookCreate(BaseModel):
    """
    Schema for creating a book. User-friendly - no IDs required.
    Tag names are provided, and user_id is auto-assigned.
    """
    title: str = Field(..., min_length=1, max_length=200)
    author: str = Field(..., min_length=1, max_length=100)
    publisher: str = Field(..., min_length=1, max_length=100)
    published_date: str  # Could be validated further
    page_count: int = Field(..., gt=0)
    language: str = Field(..., min_length=2, max_length=50)
    tag_names: List[str] = Field(default=[], description="List of tag names (not IDs)")

# --- Shared Schemas ---
class UserSummary(BaseModel):
    id: PyObjectId = Field(alias="_id")
    username: str
    email: str

class BookUpdate(BaseModel):
    """Schema for updating a book"""
    title: Optional[str] = None
    author: Optional[str] = None
    publisher: Optional[str] = None
    published_date: Optional[str] = None
    page_count: Optional[int] = None
    language: Optional[str] = None

class TagSummary(BaseModel):
    id: PyObjectId = Field(alias="_id")
    name: str

class ReviewSummary(BaseModel):
    id: PyObjectId = Field(alias="_id")
    rating: int
    review_text: str
    created_at: datetime
    user: Optional[UserSummary] = None

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True
    )

# --- Book Response Schema ---
class BookDetail(BaseModel):
    # CHANGE 1: Use PyObjectId instead of str
    id: PyObjectId = Field(alias="_id") 
    
    title: str
    author: str
    publisher: str
    published_date: str
    page_count: int
    language: str
    created_at: datetime
    updated_at: datetime
    
    # Nested Objects
    user: Optional[UserSummary] = None
    tags: List[TagSummary] = []
    reviews: List[ReviewSummary] = []

    # CHANGE 2: Update Config to allow population by name
    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True
    )
    