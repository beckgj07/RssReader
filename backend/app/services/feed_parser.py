import feedparser
import httpx
from typing import Optional, Dict, Any


class FeedParser:
    @staticmethod
    async def fetch_feed(url: str) -> Optional[str]:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.text

    @staticmethod
    def parse(content: str) -> Dict[str, Any]:
        feed = feedparser.parse(content)

        if feed.bozo:
            raise ValueError(f"Failed to parse feed: {feed.bozo_exception}")

        result = {
            "title": feed.feed.get("title", ""),
            "description": feed.feed.get("description", ""),
            "icon_url": None,
            "entries": []
        }

        # Try to get icon/favicon
        if hasattr(feed.feed, "image") and feed.feed.image:
            result["icon_url"] = feed.feed.image.get("href")

        for entry in feed.entries[:50]:
            article = {
                "title": entry.get("title", ""),
                "url": entry.get("link", ""),
                "summary": entry.get("summary", ""),
                "content": entry.get("content", [{"value": ""}])[0].get("value", ""),
                "author": entry.get("author", ""),
                "published_at": None
            }

            if hasattr(entry, "published_parsed") and entry.published_parsed:
                from datetime import datetime
                article["published_at"] = datetime(*entry.published_parsed[:6])

            result["entries"].append(article)

        return result