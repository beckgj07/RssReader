from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func
from typing import List, Optional

from app.db.database import get_db
from app.models.article import Article
from app.api.schemas import ArticleResponse, ArticleUpdate


router = APIRouter()


class ArticleListResponse(BaseModel):
    items: List[ArticleResponse]
    total: int
    has_more: bool

    class Config:
        from_attributes = True


@router.get("/", response_model=ArticleListResponse)
async def list_articles(
    feed_id: Optional[int] = Query(None),
    is_read: Optional[bool] = Query(None),
    is_favorite: Optional[bool] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    query = select(Article)
    count_query = select(func.count(Article.id))

    if feed_id is not None:
        query = query.where(Article.feed_id == feed_id)
        count_query = count_query.where(Article.feed_id == feed_id)
    if is_read is not None:
        query = query.where(Article.is_read == is_read)
        count_query = count_query.where(Article.is_read == is_read)
    if is_favorite is not None:
        query = query.where(Article.is_favorite == is_favorite)
        count_query = count_query.where(Article.is_favorite == is_favorite)

    # Get total count
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # Get paginated results
    query = query.order_by(Article.published_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    articles = result.scalars().all()

    has_more = skip + len(articles) < total

    return ArticleListResponse(items=articles, total=total, has_more=has_more)


@router.get("/{article_id}", response_model=ArticleResponse)
async def get_article(article_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Article).where(Article.id == article_id))
    article = result.scalar_one_or_none()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return article


@router.patch("/{article_id}")
async def update_article(
    article_id: int,
    update_data: ArticleUpdate,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Article).where(Article.id == article_id))
    article = result.scalar_one_or_none()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")

    update_dict = {}
    if update_data.is_read is not None:
        update_dict["is_read"] = update_data.is_read
    if update_data.is_favorite is not None:
        update_dict["is_favorite"] = update_data.is_favorite

    if update_dict:
        await db.execute(
            update(Article).where(Article.id == article_id).values(**update_dict)
        )
        await db.commit()

    return {"message": "Article updated successfully"}