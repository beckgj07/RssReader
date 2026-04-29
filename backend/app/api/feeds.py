"""
订阅源 API - 添加/删除/刷新 RSS 订阅源
"""
import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.database import get_db
from app.models.feed import Feed
from app.models.article import Article
from app.services.feed_parser import FeedParser
from app.api.schemas import FeedCreate, FeedResponse

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/", response_model=FeedResponse)
async def create_feed(feed_data: FeedCreate, db: AsyncSession = Depends(get_db)):
    """创建订阅源 - 解析 RSS URL 并获取文章"""
    logger.info(f"添加订阅源: {feed_data.url}")

    # 检查订阅源是否已存在
    result = await db.execute(select(Feed).where(Feed.url == feed_data.url))
    existing_feed = result.scalar_one_or_none()
    if existing_feed:
        logger.warning(f"订阅源已存在: {feed_data.url}")
        raise HTTPException(status_code=400, detail="订阅源已存在")

    try:
        # 获取并解析 RSS
        content = await FeedParser.fetch_feed(feed_data.url)
        parsed = FeedParser.parse(content, feed_data.url)
        logger.info(f"成功解析订阅源: {parsed.get('title', '未知标题')}")
    except Exception as e:
        logger.error(f"解析 RSS 失败: {feed_data.url}, 错误: {e}")
        raise HTTPException(status_code=400, detail=f"无法解析 RSS 源: {str(e)}")

    # 创建订阅源
    feed = Feed(
        url=feed_data.url,
        title=parsed["title"],
        description=parsed["description"],
        icon_url=parsed["icon_url"]
    )
    db.add(feed)
    await db.commit()
    await db.refresh(feed)

    # 创建文章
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
    logger.info(f"订阅源创建成功: {feed.id}, 包含 {len(parsed['entries'])} 篇文章")

    return feed


@router.get("/", response_model=list[FeedResponse])
async def list_feeds(db: AsyncSession = Depends(get_db)):
    """获取所有订阅源列表"""
    logger.info("获取订阅源列表")
    result = await db.execute(select(Feed).order_by(Feed.created_at.desc()))
    feeds = result.scalars().all()
    logger.info(f"订阅源数量: {len(feeds)}")
    return feeds


@router.delete("/{feed_id}")
async def delete_feed(feed_id: int, db: AsyncSession = Depends(get_db)):
    """删除订阅源"""
    logger.info(f"删除订阅源: {feed_id}")
    result = await db.execute(select(Feed).where(Feed.id == feed_id))
    feed = result.scalar_one_or_none()
    if not feed:
        logger.warning(f"订阅源不存在: {feed_id}")
        raise HTTPException(status_code=404, detail="订阅源不存在")

    await db.delete(feed)
    await db.commit()
    logger.info(f"订阅源已删除: {feed_id}")

    return {"message": "订阅源删除成功"}


@router.post("/{feed_id}/refresh")
async def refresh_feed(feed_id: int, db: AsyncSession = Depends(get_db)):
    """刷新订阅源 - 获取新文章"""
    logger.info(f"刷新订阅源: {feed_id}")
    result = await db.execute(select(Feed).where(Feed.id == feed_id))
    feed = result.scalar_one_or_none()
    if not feed:
        logger.warning(f"订阅源不存在: {feed_id}")
        raise HTTPException(status_code=404, detail="订阅源不存在")

    try:
        content = await FeedParser.fetch_feed(feed.url)
        parsed = FeedParser.parse(content, feed.url)
    except Exception as e:
        logger.error(f"刷新 RSS 失败: {feed.url}, 错误: {e}")
        raise HTTPException(status_code=400, detail=f"刷新失败: {str(e)}")

    # 更新订阅源元数据
    feed.title = parsed["title"]
    feed.description = parsed["description"]
    feed.icon_url = parsed["icon_url"]

    # 获取已存在文章 URL 避免重复
    existing_result = await db.execute(select(Article.url).where(Article.feed_id == feed_id))
    existing_urls = set(row[0] for row in existing_result.fetchall())

    # 添加新文章
    new_count = 0
    for entry in parsed["entries"]:
        if entry["url"] not in existing_urls:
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
            new_count += 1

    await db.commit()
    logger.info(f"订阅源刷新完成: {feed_id}, 新增 {new_count} 篇文章")

    return {"message": f"刷新成功，新增 {new_count} 篇文章"}