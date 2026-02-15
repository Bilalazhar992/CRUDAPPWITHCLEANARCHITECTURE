from fastapi import APIRouter, Depends, HTTPException
from typing import List
from app.utils.auth import get_current_user  # Use your existing HTTP auth here
from app.queries.message_queries import MessageQueries
from app.models.message import MessageSchema

router = APIRouter(prefix="/api/chat", tags=["Chat"])

@router.get("/history/{other_user_id}", response_model=List[MessageSchema])
async def get_history(
    other_user_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Fetches conversation history between current user and another user.
    """
    user_id = str(current_user["_id"])
    return await MessageQueries.get_chat_history(user_id, other_user_id)