"""
同步 API - 跨设备同步文章变更
"""
import logging
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from app.db.database import get_db
from app.services.sync import SyncService
from app.api.schemas import ArticleResponse

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()


class PushRequest(BaseModel):
    changes: list[dict]


class PushResponse(BaseModel):
    applied: int


class PullResponse(BaseModel):
    articles: list[ArticleResponse]
    sync_timestamp: datetime


@router.get("/pull", response_model=PullResponse)
async def pull_changes(
    last_sync: Optional[str] = Query(None, description="上次同步时间（ISO格式）"),
    db=Depends(get_db)
):
    """拉取服务器变更 - 获取指定时间后修改的文章"""
    logger.info(f"拉取同步，last_sync={last_sync}")

    sync_service = SyncService(db)

    last_sync_dt = None
    if last_sync:
        try:
            last_sync_dt = datetime.fromisoformat(last_sync.replace("Z", "+00:00"))
        except ValueError:
            logger.warning(f"时间解析失败: {last_sync}，返回全部文章")
            pass

    articles = await sync_service.sync_articles(last_sync_dt)
    logger.info(f"返回 {len(articles)} 篇文章")

    return PullResponse(
        articles=[ArticleResponse.model_validate(a) for a in articles],
        sync_timestamp=datetime.utcnow()
    )


@router.post("/push", response_model=PushResponse)
async def push_changes(
    request: PushRequest,
    db=Depends(get_db)
):
    """推送本地变更 - 将 is_read/is_favorite 变更同步到服务器"""
    logger.info(f"推送 {len(request.changes)} 条变更")
    sync_service = SyncService(db)
    result = await sync_service.push_user_changes(request.changes)
    logger.info(f"成功应用 {result['applied']} 条变更")
    return PushResponse(**result)
