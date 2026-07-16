from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from apps.cores.auth import get_current_user
from apps.cores.database import get_db
from apps.schemas.setting import (
    SettingGroupResponse,
    SettingUpdateItem,
    SettingItemResponse,
)
from apps.service.setting_service import SettingService

router = APIRouter(
    prefix="/api/settings",
    tags=["系统设置"],
    dependencies=[Depends(get_current_user)],
)


@router.get("", response_model=list[SettingGroupResponse])
async def get_settings(db: Annotated[AsyncSession, Depends(get_db)]):
    return await SettingService(db).get_all()


@router.put("", response_model=list[SettingItemResponse])
async def update_settings(
    data: list[SettingUpdateItem],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    return await SettingService(db).update_settings(data)
