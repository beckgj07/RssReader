"""
文章 API - 获取/更新文章列表
"""
import logging
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func
from typing import Optional

from app.db.database import get_db
from app.models.article import Article
from app.api.schemas import ArticleResponse, ArticleUpdate

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()


class ArticleListResponse(BaseModel):
    items: list[ArticleResponse]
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
    """获取文章列表 - 支持按订阅源/已读/收藏筛选"""
    logger.info(f"获取文章列表: feed_id={feed_id}, is_read={is_read}, is_favorite={is_favorite}, skip={skip}, limit={limit}")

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

    # 获取总数
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # 获取分页结果
    query = query.order_by(Article.published_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    articles = result.scalars().all()

    has_more = skip + len(articles) < total
    logger.info(f"返回 {len(articles)} 篇文章，总计 {total} 篇")

    return ArticleListResponse(items=articles, total=total, has_more=has_more)


@router.get("/{article_id}", response_model=ArticleResponse)
async def get_article(article_id: int, db: AsyncSession = Depends(get_db)):
    """获取单篇文章详情"""
    logger.info(f"获取文章详情: {article_id}")
    result = await db.execute(select(Article).where(Article.id == article_id))
    article = result.scalar_one_or_none()
    if not article:
        logger.warning(f"文章不存在: {article_id}")
        raise HTTPException(status_code=404, detail="文章不存在")
    return article


@router.patch("/{article_id}")
async def update_article(
    article_id: int,
    update_data: ArticleUpdate,
    db: AsyncSession = Depends(get_db)
):
    """更新文章 - 修改已读/收藏状态"""
    logger.info(f"更新文章: {article_id}, 数据: {update_data}")
    result = await db.execute(select(Article).where(Article.id == article_id))
    article = result.scalar_one_or_none()
    if not article:
        logger.warning(f"文章不存在: {article_id}")
        raise HTTPException(status_code=404, detail="文章不存在")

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
        logger.info(f"文章更新成功: {article_id}")

    return {"message": "文章更新成功"}