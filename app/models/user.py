from app.models.base_schema import MongoBaseModel, PyObjectId
from pydantic import EmailStr
from pydantic import BaseModel, Field
from typing import Optional


class User(MongoBaseModel):
    username: str
    email: EmailStr
    first_name: str
    last_name: str
    role: str = "user"
    is_verified: bool = False
    
    
    password_hash: str


class UserSignupRequest(BaseModel):
    """Schema for user signup request"""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=8, max_length=100)

class UserUpdate(BaseModel):
    """Schema for updating user profile"""
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    role: Optional[str] = Field(None, description="Only admins can change roles")

class UserResponse(BaseModel):
    """Schema for user response (without password)"""
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    username: str
    email: str
    first_name: str
    last_name: str
    role: str
    is_verified: bool

    class Config:
        from_attributes = True
        populate_by_name = True


class AuthUserSummary(BaseModel):
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    username: str
    email: str
    role: str

    class Config:
        populate_by_name = True


class LoginRequest(BaseModel):
    """Schema for login request"""
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)


class TokenResponse(BaseModel):
    """Schema for token response"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class LoginResponse(TokenResponse):
    expires_at: str
    user: AuthUserSummary


class RefreshResponse(TokenResponse):
    expires_at: str


class RefreshTokenRequest(BaseModel):
    """Schema for refresh token request"""
    refresh_token: str


class LogoutRequest(BaseModel):
    """Schema for logout request"""
    refresh_token: Optional[str] = None
