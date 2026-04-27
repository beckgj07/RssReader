"""
Sync service for cross-device synchronization.
Handles pulling changes from server and pushing local changes.
"""
from datetime import datetime
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.models.article import Article


class SyncService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def sync_articles(self, last_sync: Optional[datetime]) -> List[Article]:
        """
        Fetch articles modified since last_sync timestamp.
        Returns articles where is_read or is_favorite changed, or new articles.
        """
        query = select(Article)

        if last_sync:
            # Get articles modified since last sync
            query = query.where(Article.synced_at > last_sync)

        query = query.order_by(Article.synced_at.desc()).limit(500)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def push_user_changes(
        self, changes: List[dict]
    ) -> dict:
        """
        Push local read/favorite changes to server.
        Each change dict contains: {id, is_read, is_favorite}
        Returns dict with count of applied changes.
        """
        if not changes:
            return {"applied": 0}

        applied = 0
        for change in changes:
            article_id = change.get("id")
            if not article_id:
                continue

            update_dict = {}
            if "is_read" in change:
                update_dict["is_read"] = change["is_read"]
            if "is_favorite" in change:
                update_dict["is_favorite"] = change["is_favorite"]

            if update_dict:
                await self.db.execute(
                    update(Article)
                    .where(Article.id == article_id)
                    .values(**update_dict)
                )
                applied += 1

        await self.db.commit()
        return {"applied": applied}
