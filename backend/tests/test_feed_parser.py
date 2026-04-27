import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.feed_parser import FeedParser


RSS_SAMPLE = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Test Feed</title>
    <description>A test RSS feed</description>
    <link>https://example.com</link>
    <item>
      <title>Test Article 1</title>
      <link>https://example.com/article1</link>
      <description>First article summary</description>
      <pubDate>Mon, 01 Jan 2024 12:00:00 GMT</pubDate>
      <author>John Doe</author>
    </item>
    <item>
      <title>Test Article 2</title>
      <link>https://example.com/article2</link>
      <description>Second article summary</description>
      <pubDate>Tue, 02 Jan 2024 12:00:00 GMT</pubDate>
      <author>Jane Smith</author>
    </item>
  </channel>
</rss>"""


def test_parse_valid_rss():
    result = FeedParser.parse(RSS_SAMPLE)

    assert result["title"] == "Test Feed"
    assert result["description"] == "A test RSS feed"
    assert len(result["entries"]) == 2

    assert result["entries"][0]["title"] == "Test Article 1"
    assert result["entries"][0]["url"] == "https://example.com/article1"
    assert result["entries"][0]["summary"] == "First article summary"
    assert result["entries"][0]["author"] == "John Doe"

    assert result["entries"][1]["title"] == "Test Article 2"
    assert result["entries"][1]["url"] == "https://example.com/article2"