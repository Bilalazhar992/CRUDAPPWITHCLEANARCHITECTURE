from typing import Dict, Any
from app.queries.book_queries import BookQueries
from app.models.book import BookDetail
from app.utils.response_service import ResponseService
from app.utils.constants import CODE, STATUS
from app.utils.messages import MESSAGES


class BookImplementation:
    """Business logic implementation for book operations"""

    def __init__(self):
        self.book_queries = BookQueries()

    def _is_owner_or_admin(self, book: Dict[str, Any], user: Dict[str, Any]) -> bool:
        if user.get("role") == "admin":
            return True
        return book.get("user_id") == user.get("_id")

    def _format_book_with_relations(self, book: Dict[str, Any]) -> Dict[str, Any]:
        user = book.get("user") or {}
        tags = book.get("tags", [])
        reviews = book.get("reviews", [])
        detail = BookDetail(
            _id=book.get("_id"),
            title=book.get("title"),
            author=book.get("author"),
            publisher=book.get("publisher"),
            published_date=book.get("published_date"),
            page_count=book.get("page_count"),
            language=book.get("language"),
            created_at=book.get("created_at"),
            updated_at=book.get("updated_at"),
            user=user if user else None,
            tags=tags,
            reviews=reviews,
        )
        return detail.model_dump(by_alias=False)

    async def create_book(self, data: Dict[str, Any], current_user: Dict[str, Any]) -> Dict[str, Any]:
        try:
            tag_names = [name.strip() for name in data.get("tag_names", []) if name.strip()]
            tags = await self.book_queries.get_existing_tags(tag_names)
            tag_ids = [tag.get("_id") for tag in tags]

            payload = {
                "title": data.get("title"),
                "author": data.get("author"),
                "publisher": data.get("publisher"),
                "published_date": data.get("published_date"),
                "page_count": data.get("page_count"),
                "language": data.get("language"),
                "user_id": current_user.get("_id"),
                "tag_ids": tag_ids,
            }

            book = await self.book_queries.create_book(payload)
            book_with_relations = await self.book_queries.find_book_with_relations(str(book.get("_id")))
            if not book_with_relations:
                ResponseService.status = CODE.RECORD_NOT_FOUND
                return ResponseService.response_service(
                    STATUS.NOT_FOUND,
                    "Book not found",
                    MESSAGES.BOOK_NOT_FOUND,
                )
            ResponseService.status = CODE.CREATED
            return ResponseService.response_service(
                STATUS.SUCCESS,
                self._format_book_with_relations(book_with_relations),
                MESSAGES.BOOK_CREATED_SUCCESS,
            )
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def list_books(self, skip: int, limit: int) -> Dict[str, Any]:
        try:
            books = await self.book_queries.list_books_with_relations(skip, limit)
            items = [self._format_book_with_relations(book) for book in books]
            ResponseService.status = CODE.OK
            return ResponseService.response_service(
                STATUS.SUCCESS,
                items,
                MESSAGES.BOOKS_FETCHED_SUCCESS,
            )
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def get_book(self, book_id: str) -> Dict[str, Any]:
        try:
            book = await self.book_queries.find_book_with_relations(book_id)
            if not book:
                ResponseService.status = CODE.RECORD_NOT_FOUND
                return ResponseService.response_service(
                    STATUS.NOT_FOUND,
                    "Book not found",
                    MESSAGES.BOOK_NOT_FOUND,
                )

            ResponseService.status = CODE.OK
            return ResponseService.response_service(
                STATUS.SUCCESS,
                self._format_book_with_relations(book),
                MESSAGES.BOOK_FETCHED_SUCCESS,
            )
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def update_book(
        self,
        book_id: str,
        data: Dict[str, Any],
        current_user: Dict[str, Any],
    ) -> Dict[str, Any]:
        try:
            book = await self.book_queries.find_book_by_id(book_id)
            if not book:
                ResponseService.status = CODE.RECORD_NOT_FOUND
                return ResponseService.response_service(
                    STATUS.NOT_FOUND,
                    "Book not found",
                    MESSAGES.BOOK_NOT_FOUND,
                )

            if not self._is_owner_or_admin(book, current_user):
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

            updated = await self.book_queries.update_book(book_id, data)
            if not updated:
                ResponseService.status = CODE.RECORD_NOT_FOUND
                return ResponseService.response_service(
                    STATUS.NOT_FOUND,
                    "Book not found",
                    MESSAGES.BOOK_NOT_FOUND,
                )

            updated_with_relations = await self.book_queries.find_book_with_relations(book_id)
            if not updated_with_relations:
                ResponseService.status = CODE.RECORD_NOT_FOUND
                return ResponseService.response_service(
                    STATUS.NOT_FOUND,
                    "Book not found",
                    MESSAGES.BOOK_NOT_FOUND,
                )

            ResponseService.status = CODE.OK
            return ResponseService.response_service(
                STATUS.SUCCESS,
                self._format_book_with_relations(updated_with_relations),
                MESSAGES.BOOK_UPDATED_SUCCESS,
            )
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def delete_book(self, book_id: str, current_user: Dict[str, Any]) -> Dict[str, Any]:
        try:
            book = await self.book_queries.find_book_by_id(book_id)
            if not book:
                ResponseService.status = CODE.RECORD_NOT_FOUND
                return ResponseService.response_service(
                    STATUS.NOT_FOUND,
                    "Book not found",
                    MESSAGES.BOOK_NOT_FOUND,
                )

            if not self._is_owner_or_admin(book, current_user):
                ResponseService.status = CODE.FORBIDDEN
                return ResponseService.response_service(
                    STATUS.FORBIDDEN,
                    "Forbidden",
                    MESSAGES.PERMISSION_DENIED,
                )

            await self.book_queries.delete_book(book_id)
            ResponseService.status = CODE.OK
            return ResponseService.response_service(
                STATUS.SUCCESS,
                "Book deleted",
                MESSAGES.BOOK_DELETED_SUCCESS,
            )
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

