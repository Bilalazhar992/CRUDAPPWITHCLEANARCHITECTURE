from fastapi import Request
from app.services.review_implementation import ReviewImplementation
from app.utils.response_service import ResponseService
from app.utils.constants import CODE, STATUS
from app.utils.messages import MESSAGES
from app.models.review import ReviewCreate, ReviewUpdate


class ReviewController:
    """Controller for handling review-related HTTP requests"""

    def __init__(self):
        self.review_implementation = ReviewImplementation()

    async def create_review(self, request: Request, review_data: ReviewCreate, current_user: dict):
        try:
            return await self.review_implementation.create_review(
                review_data.model_dump(),
                current_user,
            )
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def list_reviews_by_book(self, request: Request, book_id: str, skip: int, limit: int):
        try:
            return await self.review_implementation.list_reviews_by_book(book_id, skip, limit)
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def list_reviews_by_user(
        self,
        request: Request,
        user_id: str,
        current_user: dict,
        skip: int,
        limit: int,
    ):
        try:
            return await self.review_implementation.list_reviews_by_user(
                user_id,
                current_user,
                skip,
                limit,
            )
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def get_review(self, request: Request, review_id: str):
        try:
            return await self.review_implementation.get_review(review_id)
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def update_review(
        self,
        request: Request,
        review_id: str,
        review_data: ReviewUpdate,
        current_user: dict,
    ):
        try:
            return await self.review_implementation.update_review(
                review_id,
                review_data.model_dump(exclude_unset=True),
                current_user,
            )
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def delete_review(self, request: Request, review_id: str, current_user: dict):
        try:
            return await self.review_implementation.delete_review(review_id, current_user)
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )
