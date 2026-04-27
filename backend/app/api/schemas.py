from pydantic import BaseModel, HttpUrl, field_validator
from typing import Optional, List
from datetime import datetime


class FeedCreate(BaseModel):
    url: str

    @field_validator('url')
    @classmethod
    def validate_url(cls, v: str) -> str:
        if not v.startswith(('http://', 'https://')):
            raise ValueError('URL must start with http:// or https://')
        return v


class FeedResponse(BaseModel):
    id: int
    url: str
    title: Optional[str] = None
    description: Optional[str] = None
    icon_url: Optional[str] = None
    category_id: Optional[int] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ArticleResponse(BaseModel):
    id: int
    feed_id: int
    title: Optional[str] = None
    url: Optional[str] = None
    summary: Optional[str] = None
    content: Optional[str] = None
    author: Optional[str] = None
    published_at: Optional[datetime] = None
    is_read: bool = False
    is_favorite: bool = False
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ArticleUpdate(BaseModel):
    is_read: Optional[bool] = None
    is_favorite: Optional[bool] = None