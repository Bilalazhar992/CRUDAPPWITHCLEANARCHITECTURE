from typing import List
from fastapi import APIRouter, Request, Depends
from app.controllers.book_controller import BookController
from app.models.book import BookCreate, BookUpdate, BookDetail
from app.models.base_schema import ResponseEnvelope
from app.utils.auth import get_current_user


router = APIRouter(prefix="/api/books", tags=["Books"])
book_controller = BookController()


@router.post("/", response_model=ResponseEnvelope[BookDetail])
async def create_book(
    request: Request,
    book_data: BookCreate,
    current_user: dict = Depends(get_current_user),
):
    return await book_controller.create_book(request, book_data, current_user)


@router.get("/", response_model=ResponseEnvelope[List[BookDetail]])
async def list_books(request: Request, skip: int = 0, limit: int = 50):
    return await book_controller.list_books(request, skip, limit)


@router.get("/{book_id}", response_model=ResponseEnvelope[BookDetail])
async def get_book(request: Request, book_id: str):
    return await book_controller.get_book(request, book_id)


@router.put("/{book_id}", response_model=ResponseEnvelope[BookDetail])
async def update_book(
    request: Request,
    book_id: str,
    book_data: BookUpdate,
    current_user: dict = Depends(get_current_user),
):
    return await book_controller.update_book(request, book_id, book_data, current_user)


@router.delete("/{book_id}", response_model=ResponseEnvelope[str])
async def delete_book(
    request: Request,
    book_id: str,
    current_user: dict = Depends(get_current_user),
):
    return await book_controller.delete_book(request, book_id, current_user)

