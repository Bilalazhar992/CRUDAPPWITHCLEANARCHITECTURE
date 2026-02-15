from typing import Dict, Any
from app.queries.tag_queries import TagQueries
from app.utils.response_service import ResponseService
from app.utils.constants import CODE, STATUS
from app.utils.messages import MESSAGES
from app.models.tag import TagResponse


class TagImplementation:
    """Business logic implementation for tag operations"""

    def __init__(self):
        self.tag_queries = TagQueries()

    def _normalize_name(self, name: str) -> str:
        return name.strip().lower()

    def _format_tag(self, tag: Dict[str, Any]) -> Dict[str, Any]:
        detail = TagResponse(
            _id=tag.get("_id"),
            name=tag.get("name"),
            created_at=tag.get("created_at"),
            updated_at=tag.get("updated_at"),
        )
        return detail.model_dump(by_alias=False)

    async def create_tag(self, data: Dict[str, Any]) -> Dict[str, Any]:
        try:
            name = self._normalize_name(data.get("name", ""))
            if not name:
                ResponseService.status = CODE.BAD_REQUEST
                return ResponseService.response_service(
                    STATUS.VALIDATION_ERROR,
                    "Name is required",
                    MESSAGES.INVALID_PARAMETERS,
                )

            existing = await self.tag_queries.find_tag_by_name(name)
            if existing:
                ResponseService.status = CODE.CONFLICT
                return ResponseService.response_service(
                    STATUS.DUPLICATE,
                    "Tag already exists",
                    MESSAGES.DUPLICATE_TAG,
                )

            tag = await self.tag_queries.create_tag({"name": name})
            ResponseService.status = CODE.CREATED
            return ResponseService.response_service(
                STATUS.SUCCESS,
                self._format_tag(tag),
                MESSAGES.TAG_CREATED_SUCCESS,
            )
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def list_tags(self, skip: int, limit: int) -> Dict[str, Any]:
        try:
            tags = await self.tag_queries.list_tags(skip, limit)
            items = [self._format_tag(tag) for tag in tags]
            ResponseService.status = CODE.OK
            return ResponseService.response_service(
                STATUS.SUCCESS,
                items,
                MESSAGES.TAGS_FETCHED_SUCCESS,
            )
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def get_tag(self, tag_id: str) -> Dict[str, Any]:
        try:
            tag = await self.tag_queries.find_tag_by_id(tag_id)
            if not tag:
                ResponseService.status = CODE.RECORD_NOT_FOUND
                return ResponseService.response_service(
                    STATUS.NOT_FOUND,
                    "Tag not found",
                    MESSAGES.TAG_NOT_FOUND,
                )

            ResponseService.status = CODE.OK
            return ResponseService.response_service(
                STATUS.SUCCESS,
                self._format_tag(tag),
                MESSAGES.TAG_FETCHED_SUCCESS,
            )
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def update_tag(self, tag_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        try:
            if not data:
                ResponseService.status = CODE.BAD_REQUEST
                return ResponseService.response_service(
                    STATUS.VALIDATION_ERROR,
                    "No fields to update",
                    MESSAGES.NO_FIELDS_TO_UPDATE,
                )

            name = data.get("name")
            if name:
                name = self._normalize_name(name)
                if not name:
                    ResponseService.status = CODE.BAD_REQUEST
                    return ResponseService.response_service(
                        STATUS.VALIDATION_ERROR,
                        "Name is required",
                        MESSAGES.INVALID_PARAMETERS,
                    )

                existing = await self.tag_queries.find_tag_by_name(name)
                if existing and str(existing.get("_id")) != tag_id:
                    ResponseService.status = CODE.CONFLICT
                    return ResponseService.response_service(
                        STATUS.DUPLICATE,
                        "Tag already exists",
                        MESSAGES.DUPLICATE_TAG,
                    )

                data["name"] = name

            updated = await self.tag_queries.update_tag(tag_id, data)
            if not updated:
                ResponseService.status = CODE.RECORD_NOT_FOUND
                return ResponseService.response_service(
                    STATUS.NOT_FOUND,
                    "Tag not found",
                    MESSAGES.TAG_NOT_FOUND,
                )

            ResponseService.status = CODE.OK
            return ResponseService.response_service(
                STATUS.SUCCESS,
                self._format_tag(updated),
                MESSAGES.TAG_UPDATED_SUCCESS,
            )
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )

    async def delete_tag(self, tag_id: str) -> Dict[str, Any]:
        try:
            deleted = await self.tag_queries.delete_tag(tag_id)
            if not deleted:
                ResponseService.status = CODE.RECORD_NOT_FOUND
                return ResponseService.response_service(
                    STATUS.NOT_FOUND,
                    "Tag not found",
                    MESSAGES.TAG_NOT_FOUND,
                )

            ResponseService.status = CODE.OK
            return ResponseService.response_service(
                STATUS.SUCCESS,
                "Tag deleted",
                MESSAGES.TAG_DELETED_SUCCESS,
            )
        except Exception as error:
            ResponseService.status = CODE.INTERNAL_SERVER_ERROR
            return ResponseService.response_service(
                STATUS.EXCEPTION,
                str(error),
                MESSAGES.EXCEPTION,
            )
