from typing import List
from fastapi import APIRouter, Request, Depends
from app.controllers.review_controller import ReviewController
from app.models.review import ReviewCreate, ReviewUpdate, ReviewDetail
from app.models.base_schema import ResponseEnvelope
from app.utils.auth import get_current_user


router = APIRouter(prefix="/api/reviews", tags=["Reviews"])
review_controller = ReviewController()


@router.post("/", response_model=ResponseEnvelope[ReviewDetail])
async def create_review(
    request: Request,
    review_data: ReviewCreate,
    current_user: dict = Depends(get_current_user),
):
    return await review_controller.create_review(request, review_data, current_user)


@router.get("/book/{book_id}", response_model=ResponseEnvelope[List[ReviewDetail]])
async def list_reviews_by_book(
    request: Request,
    book_id: str,
    skip: int = 0,
    limit: int = 50,
):
    return await review_controller.list_reviews_by_book(request, book_id, skip, limit)


@router.get("/user/{user_id}", response_model=ResponseEnvelope[List[ReviewDetail]])
async def list_reviews_by_user(
    request: Request,
    user_id: str,
    skip: int = 0,
    limit: int = 50,
    current_user: dict = Depends(get_current_user),
):
    return await review_controller.list_reviews_by_user(
        request,
        user_id,
        current_user,
        skip,
        limit,
    )


@router.get("/{review_id}", response_model=ResponseEnvelope[ReviewDetail])
async def get_review(request: Request, review_id: str):
    return await review_controller.get_review(request, review_id)


@router.put("/{review_id}", response_model=ResponseEnvelope[ReviewDetail])
async def update_review(
    request: Request,
    review_id: str,
    review_data: ReviewUpdate,
    current_user: dict = Depends(get_current_user),
):
    return await review_controller.update_review(request, review_id, review_data, current_user)


@router.delete("/{review_id}", response_model=ResponseEnvelope[str])
async def delete_review(
    request: Request,
    review_id: str,
    current_user: dict = Depends(get_current_user),
):
    return await review_controller.delete_review(request, review_id, current_user)
