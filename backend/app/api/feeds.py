from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.db.database import get_db
from app.models.feed import Feed
from app.models.article import Article
from app.services.feed_parser import FeedParser
from app.api.schemas import FeedCreate, FeedResponse


router = APIRouter()


@router.post("/", response_model=FeedResponse)
async def create_feed(feed_data: FeedCreate, db: AsyncSession = Depends(get_db)):
    # Check if feed already exists
    result = await db.execute(select(Feed).where(Feed.url == feed_data.url))
    existing_feed = result.scalar_one_or_none()
    if existing_feed:
        raise HTTPException(status_code=400, detail="Feed already exists")

    # Fetch and parse the feed
    content = await FeedParser.fetch_feed(feed_data.url)
    parsed = FeedParser.parse(content)

    # Create feed
    feed = Feed(
        url=feed_data.url,
        title=parsed["title"],
        description=parsed["description"],
        icon_url=parsed["icon_url"]
    )
    db.add(feed)
    await db.commit()
    await db.refresh(feed)

    # Create articles
    for entry in parsed["entries"]:
        article = Article(
            feed_id=feed.id,
            title=entry["title"],
            url=entry["url"],
            summary=entry["summary"],
            content=entry["content"],
            author=entry["author"],
            published_at=entry["published_at"]
        )
        db.add(article)

    await db.commit()

    return feed


@router.get("/", response_model=List[FeedResponse])
async def list_feeds(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Feed).order_by(Feed.created_at.desc()))
    feeds = result.scalars().all()
    return feeds


@router.delete("/{feed_id}")
async def delete_feed(feed_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Feed).where(Feed.id == feed_id))
    feed = result.scalar_one_or_none()
    if not feed:
        raise HTTPException(status_code=404, detail="Feed not found")

    # Delete associated articles first
    articles_result = await db.execute(select(Article).where(Article.feed_id == feed_id))
    articles = articles_result.scalars().all()
    for article in articles:
        await db.delete(article)

    await db.delete(feed)
    await db.commit()

    return {"message": "Feed deleted successfully"}