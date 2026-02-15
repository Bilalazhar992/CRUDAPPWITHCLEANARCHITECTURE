from fastapi import Request
from app.services.book_implementation import BookImplementation
from app.utils.response_service import ResponseService
from app.utils.constants import CODE, STATUS
from app.utils.messages import MESSAGES
from app.models.book import BookCreate, BookUpdate


class BookController:
    """Controller for handling book-related HTTP requests"""

    def __init__(self):
        self.book_implementation = BookImplementation()

    async def create_book(self, request: Request, book_data: BookCreate, current_user: dict):
        try:
            response = await self.book_implementation.create_book(
                book_data.model_dump(),
                current_user,
            )
            return response
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def list_books(self, request: Request, skip: int, limit: int):
        try:
            response = await self.book_implementation.list_books(skip, limit)
            return response
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def get_book(self, request: Request, book_id: str):
        try:
            response = await self.book_implementation.get_book(book_id)
            return response
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def update_book(
        self,
        request: Request,
        book_id: str,
        book_data: BookUpdate,
        current_user: dict,
    ):
        try:
            response = await self.book_implementation.update_book(
                book_id,
                book_data.model_dump(exclude_unset=True),
                current_user,
            )
            return response
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def delete_book(self, request: Request, book_id: str, current_user: dict):
        try:
            response = await self.book_implementation.delete_book(book_id, current_user)
            return response
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

