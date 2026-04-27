"""
Sync API endpoints for cross-device synchronization.
"""
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from app.db.database import get_db
from app.services.sync import SyncService
from app.api.schemas import ArticleResponse


router = APIRouter()


class PushRequest(BaseModel):
    changes: List[dict]


class PushResponse(BaseModel):
    applied: int


class PullResponse(BaseModel):
    articles: List[ArticleResponse]
    sync_timestamp: datetime


@router.get("/pull", response_model=PullResponse)
async def pull_changes(
    last_sync: Optional[str] = Query(None, description="ISO format datetime of last sync"),
    db=Depends(get_db)
):
    """
    Pull server changes since last_sync.
    Returns articles modified since the given timestamp.
    """
    sync_service = SyncService(db)

    last_sync_dt = None
    if last_sync:
        try:
            last_sync_dt = datetime.fromisoformat(last_sync.replace("Z", "+00:00"))
        except ValueError:
            # If parsing fails, just return all articles
            pass

    articles = await sync_service.sync_articles(last_sync_dt)

    return PullResponse(
        articles=[ArticleResponse.model_validate(a) for a in articles],
        sync_timestamp=datetime.utcnow()
    )


@router.post("/push", response_model=PushResponse)
async def push_changes(
    request: PushRequest,
    db=Depends(get_db)
):
    """
    Push local changes (is_read, is_favorite) to server.
    Takes a list of {id, is_read, is_favorite} objects.
    """
    sync_service = SyncService(db)
    result = await sync_service.push_user_changes(request.changes)
    return PushResponse(**result)
