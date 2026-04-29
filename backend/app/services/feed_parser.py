import feedparser
import httpx
from typing import Optional, Dict, Any
from html import unescape
import re


class FeedParser:
    @staticmethod
    async def fetch_feed(url: str) -> Optional[str]:
        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.text

    @staticmethod
    def _fix_relative_urls(html_content: str, base_url: str) -> str:
        """Fix relative image URLs to absolute URLs"""
        if not html_content:
            return html_content
        # Fix src="/path" to absolute URL
        html_content = re.sub(
            r'src="/(?!/)',
            f'src="{base_url}/',
            html_content
        )
        # Fix src='/' to absolute URL
        html_content = re.sub(
            r"src='/(?!')",
            f"src='{base_url}/",
            html_content
        )
        return html_content

    @staticmethod
    def parse(content: str, feed_url: str = "") -> Dict[str, Any]:
        feed = feedparser.parse(content)

        if feed.bozo:
            raise ValueError(f"Failed to parse feed: {feed.bozo_exception}")

        result = {
            "title": feed.feed.get("title", ""),
            "description": feed.feed.get("description", ""),
            "icon_url": None,
            "entries": []
        }

        # Get base URL for fixing relative links
        feed_bozo = feed.feed.get("link") or feed_url
        from urllib.parse import urlparse
        base_url = ""
        if feed_bozo:
            parsed = urlparse(feed_bozo)
            base_url = f"{parsed.scheme}://{parsed.netloc}"

        # Try to get icon/favicon
        if hasattr(feed.feed, "image") and feed.feed.image:
            result["icon_url"] = feed.feed.image.get("href")
        elif hasattr(feed.feed, "icon"):
            result["icon_url"] = feed.feed.icon

        for entry in feed.entries[:50]:
            # Prefer full content over summary
            raw_content = ""
            if hasattr(entry, "content") and entry.content:
                raw_content = entry.content[0].get("value", "")
            elif hasattr(entry, "summary"):
                raw_content = entry.summary

            # If content is mostly HTML, use it; otherwise use summary
            content_value = ""
            summary_value = entry.get("summary", "")

            if raw_content and ("<" in raw_content or "&lt;" in raw_content):
                content_value = unescape(raw_content) if "&" in raw_content else raw_content
                content_value = FeedParser._fix_relative_urls(content_value, base_url)

            if summary_value and not content_value:
                summary_value = unescape(summary_value) if "&" in summary_value else summary_value
                summary_value = FeedParser._fix_relative_urls(summary_value, base_url)

            article = {
                "title": entry.get("title", ""),
                "url": entry.get("link", ""),
                "summary": summary_value,
                "content": content_value,
                "author": entry.get("author", ""),
                "published_at": None
            }

            if hasattr(entry, "published_parsed") and entry.published_parsed:
                from datetime import datetime
                article["published_at"] = datetime(*entry.published_parsed[:6])

            result["entries"].append(article)

        return result