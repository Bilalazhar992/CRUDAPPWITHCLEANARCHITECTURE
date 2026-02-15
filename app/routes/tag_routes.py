from typing import List
from fastapi import APIRouter, Request, Depends
from app.controllers.tag_controller import TagController
from app.models.tag import TagCreate, TagUpdate, TagResponse
from app.models.base_schema import ResponseEnvelope
from app.utils.auth import require_roles


router = APIRouter(prefix="/api/tags", tags=["Tags"])
tag_controller = TagController()


@router.post("/", response_model=ResponseEnvelope[TagResponse])
async def create_tag(
    request: Request,
    tag_data: TagCreate,
    _: dict = Depends(require_roles("admin")),
):
    return await tag_controller.create_tag(request, tag_data)


@router.get("/", response_model=ResponseEnvelope[List[TagResponse]])
async def list_tags(request: Request, skip: int = 0, limit: int = 50):
    return await tag_controller.list_tags(request, skip, limit)


@router.get("/{tag_id}", response_model=ResponseEnvelope[TagResponse])
async def get_tag(request: Request, tag_id: str):
    return await tag_controller.get_tag(request, tag_id)


@router.put("/{tag_id}", response_model=ResponseEnvelope[TagResponse])
async def update_tag(
    request: Request,
    tag_id: str,
    tag_data: TagUpdate,
    _: dict = Depends(require_roles("admin")),
):
    return await tag_controller.update_tag(request, tag_id, tag_data)


@router.delete("/{tag_id}", response_model=ResponseEnvelope[str])
async def delete_tag(
    request: Request,
    tag_id: str,
    _: dict = Depends(require_roles("admin")),
):
    return await tag_controller.delete_tag(request, tag_id)
