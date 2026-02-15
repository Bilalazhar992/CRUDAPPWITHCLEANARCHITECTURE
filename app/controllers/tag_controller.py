from fastapi import Request
from app.services.tag_implementation import TagImplementation
from app.utils.response_service import ResponseService
from app.utils.constants import CODE, STATUS
from app.utils.messages import MESSAGES
from app.models.tag import TagCreate, TagUpdate


class TagController:
    """Controller for handling tag-related HTTP requests"""

    def __init__(self):
        self.tag_implementation = TagImplementation()

    async def create_tag(self, request: Request, tag_data: TagCreate):
        try:
            return await self.tag_implementation.create_tag(tag_data.model_dump())
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def list_tags(self, request: Request, skip: int, limit: int):
        try:
            return await self.tag_implementation.list_tags(skip, limit)
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def get_tag(self, request: Request, tag_id: str):
        try:
            return await self.tag_implementation.get_tag(tag_id)
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def update_tag(self, request: Request, tag_id: str, tag_data: TagUpdate):
        try:
            return await self.tag_implementation.update_tag(
                tag_id,
                tag_data.model_dump(exclude_unset=True),
            )
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def delete_tag(self, request: Request, tag_id: str):
        try:
            return await self.tag_implementation.delete_tag(tag_id)
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )
