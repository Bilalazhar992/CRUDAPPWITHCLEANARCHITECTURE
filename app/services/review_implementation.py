from typing import Dict, Any
from bson import ObjectId
from app.queries.review_queries import ReviewQueries
from app.queries.book_queries import BookQueries
from app.utils.response_service import ResponseService
from app.utils.constants import CODE, STATUS
from app.utils.messages import MESSAGES
from app.models.review import ReviewDetail


class ReviewImplementation:
    """Business logic implementation for review operations"""

    def __init__(self):
        self.review_queries = ReviewQueries()
        self.book_queries = BookQueries()

    def _is_owner_or_admin(self, review: Dict[str, Any], user: Dict[str, Any]) -> bool:
        if user.get("role") == "admin":
            return True
        return review.get("user_id") == user.get("_id")

    def _format_review_with_relations(self, review: Dict[str, Any]) -> Dict[str, Any]:
        user = review.get("user") or {}
        book = review.get("book") or {}
        detail = ReviewDetail(
            _id=review.get("_id"),
            rating=review.get("rating"),
            review_text=review.get("review_text"),
            created_at=review.get("created_at"),
            updated_at=review.get("updated_at"),
            user=user if user else None,
            book=book if book else None,
        )
        return detail.model_dump(by_alias=False)

    async def create_review(self, data: Dict[str, Any], current_user: Dict[str, Any]) -> Dict[str, Any]:
        try:
            book_id = data.get("book_id")
            if not book_id or not ObjectId.is_valid(book_id):
                ResponseService.status = CODE.BAD_REQUEST
                return ResponseService.response_service(
                    STATUS.VALIDATION_ERROR,
                    "Invalid book id",
                    MESSAGES.INVALID_PARAMETERS,
                )

            book = await self.book_queries.find_book_by_id(book_id)
            if not book:
                ResponseService.status = CODE.RECORD_NOT_FOUND
                return ResponseService.response_service(
                    STATUS.NOT_FOUND,
                    "Book not found",
                    MESSAGES.BOOK_NOT_FOUND,
                )

            payload = {
                "rating": data.get("rating"),
                "review_text": data.get("review_text"),
                "book_id": ObjectId(book_id),
                "user_id": current_user.get("_id"),
            }
            review = await self.review_queries.create_review(payload)
            review_with_relations = await self.review_queries.find_review_with_relations(str(review.get("_id")))
            if not review_with_relations:
                ResponseService.status = CODE.RECORD_NOT_FOUND
                return ResponseService.response_service(
                    STATUS.NOT_FOUND,
                    "Review not found",
                    MESSAGES.REVIEW_NOT_FOUND,
                )

            ResponseService.status = CODE.CREATED
            return ResponseService.response_service(
                STATUS.SUCCESS,
                self._format_review_with_relations(review_with_relations),
                MESSAGES.REVIEW_CREATED_SUCCESS,
            )
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def list_reviews_by_book(self, book_id: str, skip: int, limit: int) -> Dict[str, Any]:
        try:
            if not ObjectId.is_valid(book_id):
                ResponseService.status = CODE.BAD_REQUEST
                return ResponseService.response_service(
                    STATUS.VALIDATION_ERROR,
                    "Invalid book id",
                    MESSAGES.INVALID_PARAMETERS,
                )

            book = await self.book_queries.find_book_by_id(book_id)
            if not book:
                ResponseService.status = CODE.RECORD_NOT_FOUND
                return ResponseService.response_service(
                    STATUS.NOT_FOUND,
                    "Book not found",
                    MESSAGES.BOOK_NOT_FOUND,
                )

            reviews = await self.review_queries.list_reviews_by_book_with_relations(book_id, skip, limit)
            items = [self._format_review_with_relations(review) for review in reviews]

            ResponseService.status = CODE.OK
            return ResponseService.response_service(
                STATUS.SUCCESS,
                items,
                MESSAGES.REVIEWS_FETCHED_SUCCESS,
            )
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def list_reviews_by_user(
        self,
        user_id: str,
        current_user: Dict[str, Any],
        skip: int,
        limit: int,
    ) -> Dict[str, Any]:
        try:
            if not ObjectId.is_valid(user_id):
                ResponseService.status = CODE.BAD_REQUEST
                return ResponseService.response_service(
                    STATUS.VALIDATION_ERROR,
                    "Invalid user id",
                    MESSAGES.INVALID_PARAMETERS,
                )

            if current_user.get("role") != "admin" and str(current_user.get("_id")) != user_id:
                ResponseService.status = CODE.FORBIDDEN
                return ResponseService.response_service(
                    STATUS.FORBIDDEN,
                    "Forbidden",
                    MESSAGES.PERMISSION_DENIED,
                )

            reviews = await self.review_queries.list_reviews_by_user_with_relations(user_id, skip, limit)
            items = [self._format_review_with_relations(review) for review in reviews]

            ResponseService.status = CODE.OK
            return ResponseService.response_service(
                STATUS.SUCCESS,
                items,
                MESSAGES.REVIEWS_FETCHED_SUCCESS,
            )
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def get_review(self, review_id: str) -> Dict[str, Any]:
        try:
            review = await self.review_queries.find_review_with_relations(review_id)
            if not review:
                ResponseService.status = CODE.RECORD_NOT_FOUND
                return ResponseService.response_service(
                    STATUS.NOT_FOUND,
                    "Review not found",
                    MESSAGES.REVIEW_NOT_FOUND,
                )

            ResponseService.status = CODE.OK
            return ResponseService.response_service(
                STATUS.SUCCESS,
                self._format_review_with_relations(review),
                MESSAGES.REVIEW_FETCHED_SUCCESS,
            )
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def update_review(
        self,
        review_id: str,
        data: Dict[str, Any],
        current_user: Dict[str, Any],
    ) -> Dict[str, Any]:
        try:
            review = await self.review_queries.find_review_by_id(review_id)
            if not review:
                ResponseService.status = CODE.RECORD_NOT_FOUND
                return ResponseService.response_service(
                    STATUS.NOT_FOUND,
                    "Review not found",
                    MESSAGES.REVIEW_NOT_FOUND,
                )

            if not self._is_owner_or_admin(review, current_user):
                ResponseService.status = CODE.FORBIDDEN
                return ResponseService.response_service(
                    STATUS.FORBIDDEN,
                    "Forbidden",
                    MESSAGES.PERMISSION_DENIED,
                )

            if not data:
                ResponseService.status = CODE.BAD_REQUEST
                return ResponseService.response_service(
                    STATUS.VALIDATION_ERROR,
                    "No fields to update",
                    MESSAGES.NO_FIELDS_TO_UPDATE,
                )

            updated = await self.review_queries.update_review(review_id, data)
            if not updated:
                ResponseService.status = CODE.RECORD_NOT_FOUND
                return ResponseService.response_service(
                    STATUS.NOT_FOUND,
                    "Review not found",
                    MESSAGES.REVIEW_NOT_FOUND,
                )

            updated_with_relations = await self.review_queries.find_review_with_relations(review_id)
            if not updated_with_relations:
                ResponseService.status = CODE.RECORD_NOT_FOUND
                return ResponseService.response_service(
                    STATUS.NOT_FOUND,
                    "Review not found",
                    MESSAGES.REVIEW_NOT_FOUND,
                )

            ResponseService.status = CODE.OK
            return ResponseService.response_service(
                STATUS.SUCCESS,
                self._format_review_with_relations(updated_with_relations),
                MESSAGES.REVIEW_UPDATED_SUCCESS,
            )
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def delete_review(self, review_id: str, current_user: Dict[str, Any]) -> Dict[str, Any]:
        try:
            review = await self.review_queries.find_review_by_id(review_id)
            if not review:
                ResponseService.status = CODE.RECORD_NOT_FOUND
                return ResponseService.response_service(
                    STATUS.NOT_FOUND,
                    "Review not found",
                    MESSAGES.REVIEW_NOT_FOUND,
                )

            if not self._is_owner_or_admin(review, current_user):
                ResponseService.status = CODE.FORBIDDEN
                return ResponseService.response_service(
                    STATUS.FORBIDDEN,
                    "Forbidden",
                    MESSAGES.PERMISSION_DENIED,
                )

            await self.review_queries.delete_review(review_id)
            ResponseService.status = CODE.OK
            return ResponseService.response_service(
                STATUS.SUCCESS,
                "Review deleted",
                MESSAGES.REVIEW_DELETED_SUCCESS,
            )
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )
