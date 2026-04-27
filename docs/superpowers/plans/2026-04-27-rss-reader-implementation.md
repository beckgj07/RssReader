# AI RSS Reader Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Tauri desktop RSS reader with Vue 3 frontend and Python FastAPI backend, supporting multi-device sync via self-hosted backend.

**Architecture:** Tauri app with Vue 3 frontend communicates with FastAPI backend via REST API. Frontend has local SQLite for offline support, syncs with backend for cross-device consistency.

**Tech Stack:** Tauri 2.x, Vue 3 + TypeScript + Vite, Python FastAPI, SQLite (SQLAlchemy), RSS parsing via feedparser.

---

## Project Structure

```
AI_RssReader/
├── src/                          # Vue frontend
│   ├── components/               # Vue components
│   ├── views/                    # Page views
│   ├── stores/                   # Pinia stores
│   ├── services/                 # API services
│   ├── types/                    # TypeScript types
│   └── App.vue
├── src-tauri/                    # Tauri Rust backend
│   ├── src/
│   │   ├── main.rs              # Entry point
│   │   ├── commands.rs           # Tauri commands
│   │   └── db.rs                # Local SQLite
│   ├── Cargo.toml
│   └── tauri.conf.json
├── backend/                      # FastAPI backend
│   ├── app/
│   │   ├── main.py              # FastAPI entry
│   │   ├── api/                 # API routes
│   │   ├── models/              # Pydantic models
│   │   ├── services/             # Business logic
│   │   └── db/                  # Database
│   ├── requirements.txt
│   └── run.py
└── docs/superpowers/
    ├── specs/
    └── plans/
```

---

## Task 1: Initialize Tauri Project

**Files:**
- Create: `AI_RssReader/package.json`
- Create: `AI_RssReader/vite.config.ts`
- Create: `AI_RssReader/tsconfig.json`
- Create: `AI_RssReader/index.html`
- Create: `AI_RssReader/src/main.ts`
- Create: `AI_RssReader/src/App.vue`
- Create: `AI_RssReader/src/vite-env.d.ts`
- Create: `AI_RssReader/src-tauri/Cargo.toml`
- Create: `AI_RssReader/src-tauri/src/main.rs`
- Create: `AI_RssReader/src-tauri/src/lib.rs`
- Create: `AI_RssReader/src-tauri/tauri.conf.json`
- Create: `AI_RssReader/src-tauri/build.rs`
- Create: `AI_RssReader/.gitignore`
- Create: `AI_RssReader/src/styles/main.css`

- [ ] **Step 1: Create package.json**

```json
{
  "name": "ai-rss-reader",
  "version": "0.1.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vue-tsc --noEmit && vite build",
    "preview": "vite preview",
    "tauri": "tauri"
  },
  "dependencies": {
    "vue": "^3.4.0",
    "vue-router": "^4.2.0",
    "pinia": "^2.1.0",
    "@tauri-apps/api": "^2.0.0",
    "@tauri-apps/plugin-sql": "^2.0.0"
  },
  "devDependencies": {
    "@vitejs/plugin-vue": "^5.0.0",
    "typescript": "^5.3.0",
    "vite": "^5.0.0",
    "vue-tsc": "^1.8.0",
    "@tauri-apps/cli": "^2.0.0"
  }
}
```

- [ ] **Step 2: Create vite.config.ts**

```typescript
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  clearScreen: false,
  server: {
    port: 1420,
    strictPort: true,
    watch: {
      ignored: ['**/src-tauri/**'],
    },
  },
})
```

- [ ] **Step 3: Create tsconfig.json**

```json
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "module": "ESNext",
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "preserve",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true,
    "paths": {
      "@/*": ["./src/*"]
    }
  },
  "include": ["src/**/*.ts", "src/**/*.d.ts", "src/**/*.tsx", "src/**/*.vue"],
  "references": [{ "path": "./tsconfig.node.json" }]
}
```

- [ ] **Step 4: Create tsconfig.node.json**

```json
{
  "compilerOptions": {
    "composite": true,
    "skipLibCheck": true,
    "module": "ESNext",
    "moduleResolution": "bundler",
    "allowSyntheticDefaultImports": true
  },
  "include": ["vite.config.ts"]
}
```

- [ ] **Step 5: Create index.html**

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <link rel="icon" type="image/svg+xml" href="/vite.svg" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AI RSS Reader</title>
</head>
<body>
  <div id="app"></div>
  <script type="module" src="/src/main.ts"></script>
</body>
</html>
```

- [ ] **Step 6: Create src/main.ts**

```typescript
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import './styles/main.css'

const app = createApp(App)
app.use(createPinia())
app.use(router)
app.mount('#app')
```

- [ ] **Step 7: Create src/App.vue**

```vue
<template>
  <router-view />
</template>

<script setup lang="ts">
</script>
```

- [ ] **Step 8: Create src/vite-env.d.ts**

```typescript
/// <reference types="vite/client" />

declare module '*.vue' {
  import type { DefineComponent } from 'vue'
  const component: DefineComponent<{}, {}, any>
  export default component
}
```

- [ ] **Step 9: Create src/styles/main.css**

```css
:root {
  --color-surface-1: #0f1117;
  --color-surface-2: #161922;
  --color-surface-3: #1e212b;
  --color-surface-4: #262a36;
  --color-accent-blue: #3b82f6;
  --color-text-primary: #ffffff;
  --color-text-secondary: #9ca3af;
  --color-text-muted: #6b7280;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body, #app {
  height: 100%;
  width: 100%;
  overflow: hidden;
}

body {
  font-family: 'Inter', system-ui, -apple-system, sans-serif;
  background-color: var(--color-surface-1);
  color: var(--color-text-primary);
}

a {
  color: inherit;
  text-decoration: none;
}

button {
  font-family: inherit;
  border: none;
  background: none;
  cursor: pointer;
}

input {
  font-family: inherit;
}

::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

::-webkit-scrollbar-track {
  background: transparent;
}

::-webkit-scrollbar-thumb {
  background: var(--color-accent-blue);
  border-radius: 3px;
}
```

- [ ] **Step 10: Create src/router/index.ts**

```typescript
import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '@/views/HomeView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
  ],
})

export default router
```

- [ ] **Step 11: Create src/views/HomeView.vue**

```vue
<template>
  <div class="home">
    <aside class="sidebar">
      <div class="sidebar-header">
        <button class="btn-add-feed">添加订阅源</button>
      </div>
      <nav class="feed-list">
        <div class="feed-category">
          <div class="category-header">技术</div>
          <div class="feed-item">Hacker News</div>
          <div class="feed-item">InfoQ</div>
        </div>
      </nav>
      <div class="sidebar-footer">
        <div class="feed-item">全部文章</div>
        <div class="feed-item">已收藏</div>
      </div>
    </aside>
    <main class="article-list">
      <div class="list-header">
        <h2>全部文章</h2>
      </div>
      <div class="articles">
        <div class="article-item">
          <div class="article-thumb"></div>
          <div class="article-content">
            <h3>文章标题</h3>
            <p class="article-meta">来源 · 日期</p>
            <p class="article-summary">摘要...</p>
          </div>
        </div>
      </div>
    </main>
    <article class="article-detail">
      <div class="detail-header">
        <h1>文章标题</h1>
      </div>
      <div class="detail-content">
        <p>文章内容...</p>
      </div>
    </article>
  </div>
</template>

<script setup lang="ts">
</script>

<style scoped>
.home {
  display: flex;
  height: 100vh;
}
</style>
```

- [ ] **Step 12: Create Cargo.toml**

```toml
[package]
name = "ai-rss-reader"
version = "0.1.0"
description = "AI RSS Reader Desktop App"
authors = ["you"]
edition = "2021"

[lib]
name = "ai_rss_reader_lib"
crate-type = ["lib", "cdylib", "staticlib"]

[build-dependencies]
tauri-build = { version = "2", features = [] }

[dependencies]
tauri = { version = "2", features = ["devtools"] }
tauri-plugin-sql = { version = "2", features = ["sqlite"] }
serde = { version = "1", features = ["derive"] }
serde_json = "1"

[profile.release]
panic = "abort"
codegen-units = 1
lto = true
opt-level = "s"
strip = true
```

- [ ] **Step 13: Create src-tauri/build.rs**

```rust
fn main() {
    tauri_build::build()
}
```

- [ ] **Step 14: Create src-tauri/src/main.rs**

```rust
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

fn main() {
    ai_rss_reader_lib::run()
}
```

- [ ] **Step 15: Create src-tauri/src/lib.rs**

```rust
use tauri::Manager;

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_sql::Builder::new().build())
        .setup(|app| {
            let window = app.get_webview_window("main").unwrap();
            window.set_title("AI RSS Reader").unwrap();
            Ok(())
        })
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
```

- [ ] **Step 16: Create src-tauri/tauri.conf.json**

```json
{
  "$schema": "https://schema.tauri.app/config/2",
  "productName": "AI RSS Reader",
  "version": "0.1.0",
  "identifier": "com.rssreader.app",
  "build": {
    "devtools": true,
    "frontendDist": "../dist",
    "devUrl": "http://localhost:1420",
    "beforeDevCommand": "npm run dev",
    "beforeBuildCommand": "npm run build"
  },
  "app": {
    "windows": [
      {
        "title": "AI RSS Reader",
        "width": 1280,
        "height": 800,
        "minWidth": 900,
        "minHeight": 600,
        "resizable": true,
        "fullscreen": false
      }
    ],
    "security": {
      "csp": null
    }
  },
  "bundle": {
    "active": true,
    "targets": "all",
    "icon": [
      "icons/32x32.png",
      "icons/128x128.png",
      "icons/128x128@2x.png",
      "icons/icon.icns",
      "icons/icon.ico"
    ]
  },
  "plugins": {
    "sql": {
      "preload": ["sqlite:rss.db"]
    }
  }
}
```

- [ ] **Step 17: Create .gitignore**

```
node_modules
dist
src-tauri/target
*.db
.DS_Store
.env
```

- [ ] **Step 18: Install dependencies and verify**

```bash
cd AI_RssReader
npm install
npm run build
```

Expected: Build completes without errors

- [ ] **Step 19: Commit**

```bash
git add -A
git commit -m "feat: initialize Tauri project with Vue 3 frontend"
```

---

## Task 2: Implement RSS Feed Parser Backend

**Files:**
- Create: `AI_RssReader/backend/requirements.txt`
- Create: `AI_RssReader/backend/run.py`
- Create: `AI_RssReader/backend/app/__init__.py`
- Create: `AI_RssReader/backend/app/main.py`
- Create: `AI_RssReader/backend/app/models/__init__.py`
- Create: `AI_RssReader/backend/app/models/feed.py`
- Create: `AI_RssReader/backend/app/models/article.py`
- Create: `AI_RssReader/backend/app/models/user.py`
- Create: `AI_RssReader/backend/app/db/__init__.py`
- Create: `AI_RssReader/backend/app/db/database.py`
- Create: `AI_RssReader/backend/app/services/__init__.py`
- Create: `AI_RssReader/backend/app/services/feed_parser.py`
- Create: `AI_RssReader/backend/app/api/__init__.py`
- Create: `AI_RssReader/backend/app/api/feeds.py`
- Create: `AI_RssReader/backend/app/api/articles.py`
- Create: `AI_RssReader/backend/tests/test_feed_parser.py`

- [ ] **Step 1: Create requirements.txt**

```
fastapi==0.109.0
uvicorn[standard]==0.27.0
feedparser==6.0.10
sqlalchemy==2.0.25
aiosqlite==0.19.0
pydantic==2.5.3
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
httpx==0.26.0
```

- [ ] **Step 2: Create app/__init__.py**

```python
```

- [ ] **Step 3: Create app/models/__init__.py**

```python
from .feed import Feed
from .article import Article
from .user import User

__all__ = ["Feed", "Article", "User"]
```

- [ ] **Step 4: Create app/models/feed.py**

```python
from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.database import Base

class Feed(Base):
    __tablename__ = "feeds"

    id = Column(Integer, primary_key=True, index=True)
    url = Column(String(500), unique=True, nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    icon_url = Column(String(500), nullable=True)
    category_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    articles = relationship("Article", back_populates="feed", cascade="all, delete-orphan")
```

- [ ] **Step 5: Create app/models/article.py**

```python
from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.database import Base

class Article(Base):
    __tablename__ = "articles"

    id = Column(Integer, primary_key=True, index=True)
    feed_id = Column(Integer, ForeignKey("feeds.id"), nullable=False, index=True)
    title = Column(String(500), nullable=False, index=True)
    url = Column(String(1000), nullable=False, index=True)
    summary = Column(Text, nullable=True)
    content = Column(Text, nullable=True)
    author = Column(String(255), nullable=True)
    published_at = Column(DateTime, nullable=True, index=True)
    is_read = Column(Boolean, default=False, index=True)
    is_favorite = Column(Boolean, default=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    synced_at = Column(DateTime, nullable=True)

    feed = relationship("Feed", back_populates="articles")
```

- [ ] **Step 6: Create app/models/user.py**

```python
from sqlalchemy import Column, Integer, String, DateTime, Boolean
from datetime import datetime
from app.db.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    nickname = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
```

- [ ] **Step 7: Create app/db/__init__.py**

```python
```

- [ ] **Step 8: Create app/db/database.py**

```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base

Base = declarative_base()

DATABASE_URL = "sqlite+aiosqlite:///./rss.db"

engine = create_async_engine(DATABASE_URL, echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def get_db():
    async with async_session() as session:
        yield session

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
```

- [ ] **Step 9: Create app/services/__init__.py**

```python
```

- [ ] **Step 10: Create app/services/feed_parser.py**

```python
import feedparser
import httpx
from typing import Optional
from datetime import datetime

class FeedParser:
    @staticmethod
    async def fetch_feed(url: str) -> dict:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.text

    @staticmethod
    def parse(content: str, url: str) -> dict:
        feed = feedparser.parse(content)
        if feed.bozo:
            raise ValueError(f"Invalid feed: {feed.bozo_exception}")

        return {
            "title": feed.feed.get("title", ""),
            "description": feed.feed.get("description", ""),
            "icon_url": feed.feed.get("icon", feed.feed.get("logo", "")),
            "url": url,
            "entries": [
                {
                    "title": entry.get("title", ""),
                    "url": entry.get("link", ""),
                    "summary": entry.get("summary", ""),
                    "content": entry.get("content", [{}])[0].get("value", "") if entry.get("content") else "",
                    "author": entry.get("author", ""),
                    "published_at": _parse_date(entry),
                }
                for entry in feed.entries
            ]
        }

def _parse_date(entry) -> Optional[datetime]:
    if hasattr(entry, "published_parsed") and entry.published_parsed:
        try:
            from time import mktime
            return datetime.fromtimestamp(mktime(entry.published_parsed))
        except Exception:
            pass
    return None
```

- [ ] **Step 11: Create app/api/__init__.py**

```python
```

- [ ] **Step 12: Create app/api/feeds.py**

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.database import get_db
from app.models.feed import Feed
from app.models.article import Article
from app.services.feed_parser import FeedParser
from pydantic import BaseModel

router = APIRouter(prefix="/feeds", tags=["feeds"])

class FeedCreate(BaseModel):
    url: str
    category_id: int | None = None

class FeedResponse(BaseModel):
    id: int
    url: str
    title: str
    description: str | None

    class Config:
        from_attributes = True

@router.post("/", response_model=FeedResponse)
async def create_feed(
    feed_data: FeedCreate,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Feed).where(Feed.url == feed_data.url))
    existing = result.scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=400, detail="Feed already exists")

    content = await FeedParser.fetch_feed(feed_data.url)
    parsed = FeedParser.parse(content, feed_data.url)

    feed = Feed(
        url=feed_data.url,
        title=parsed["title"],
        description=parsed["description"],
        icon_url=parsed["icon_url"],
        category_id=feed_data.category_id,
    )
    db.add(feed)
    await db.flush()

    for entry in parsed["entries"]:
        article = Article(
            feed_id=feed.id,
            title=entry["title"],
            url=entry["url"],
            summary=entry["summary"],
            content=entry["content"],
            author=entry["author"],
            published_at=entry["published_at"],
        )
        db.add(article)

    await db.commit()
    await db.refresh(feed)
    return feed

@router.get("/", response_model=list[FeedResponse])
async def list_feeds(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Feed).order_by(Feed.title))
    return result.scalars().all()

@router.delete("/{feed_id}")
async def delete_feed(feed_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Feed).where(Feed.id == feed_id))
    feed = result.scalar_one_or_none()
    if not feed:
        raise HTTPException(status_code=404, detail="Feed not found")
    await db.delete(feed)
    await db.commit()
    return {"ok": True}
```

- [ ] **Step 13: Create app/api/articles.py**

```python
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from app.db.database import get_db
from app.models.article import Article
from pydantic import BaseModel

router = APIRouter(prefix="/articles", tags=["articles"])

class ArticleResponse(BaseModel):
    id: int
    feed_id: int
    title: str
    url: str
    summary: str | None
    author: str | None
    published_at: str | None
    is_read: bool
    is_favorite: bool

    class Config:
        from_attributes = True

@router.get("/", response_model=list[ArticleResponse])
async def list_articles(
    feed_id: int | None = Query(None),
    is_read: bool | None = Query(None),
    is_favorite: bool | None = Query(None),
    search: str | None = Query(None),
    limit: int = Query(50, le=200),
    offset: int = Query(0),
    db: AsyncSession = Depends(get_db)
):
    query = select(Article)
    filters = []

    if feed_id is not None:
        filters.append(Article.feed_id == feed_id)
    if is_read is not None:
        filters.append(Article.is_read == is_read)
    if is_favorite is not None:
        filters.append(Article.is_favorite == is_favorite)
    if search:
        filters.append(Article.title.ilike(f"%{search}%"))

    if filters:
        query = query.where(and_(*filters))

    query = query.order_by(Article.published_at.desc()).limit(limit).offset(offset)
    result = await db.execute(query)
    return result.scalars().all()

@router.patch("/{article_id}")
async def update_article(
    article_id: int,
    is_read: bool | None = None,
    is_favorite: bool | None = None,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Article).where(Article.id == article_id))
    article = result.scalar_one_or_none()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")

    if is_read is not None:
        article.is_read = is_read
    if is_favorite is not None:
        article.is_favorite = is_favorite

    await db.commit()
    return {"ok": True}
```

- [ ] **Step 14: Create app/main.py**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db.database import init_db
from app.api import feeds, articles

app = FastAPI(title="AI RSS Reader API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(feeds.router)
app.include_router(articles.router)

@app.on_event("startup")
async def startup():
    await init_db()

@app.get("/health")
async def health():
    return {"status": "ok"}
```

- [ ] **Step 15: Create run.py**

```python
import uvicorn

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
```

- [ ] **Step 16: Create tests/test_feed_parser.py**

```python
import pytest
from app.services.feed_parser import FeedParser

def test_parse_valid_rss():
    rss_content = """<?xml version="1.0" encoding="UTF-8"?>
    <rss version="2.0">
      <channel>
        <title>Test Feed</title>
        <description>A test feed</description>
        <link>https://example.com</link>
        <item>
          <title>Test Article</title>
          <link>https://example.com/article1</link>
          <summary>Test summary</summary>
        </item>
      </channel>
    </rss>"""

    result = FeedParser.parse(rss_content, "https://example.com/feed.xml")
    assert result["title"] == "Test Feed"
    assert len(result["entries"]) == 1
    assert result["entries"][0]["title"] == "Test Article"
```

- [ ] **Step 17: Run tests**

```bash
cd AI_RssReader/backend
pip install -r requirements.txt
pytest tests/test_feed_parser.py -v
```

Expected: Test passes

- [ ] **Step 18: Commit**

```bash
git add -A
git commit -m "feat(backend): add FastAPI backend with RSS feed parser"
```

---

## Task 3: Connect Vue Frontend to Backend API

**Files:**
- Create: `AI_RssReader/src/services/api.ts`
- Create: `AI_RssReader/src/types/index.ts`
- Modify: `AI_RssReader/src/views/HomeView.vue`
- Create: `AI_RssReader/src/stores/feeds.ts`

- [ ] **Step 1: Create src/types/index.ts**

```typescript
export interface Feed {
  id: number
  url: string
  title: string
  description: string | null
  icon_url: string | null
  category_id: number | null
}

export interface Article {
  id: number
  feed_id: number
  title: string
  url: string
  summary: string | null
  author: string | null
  published_at: string | null
  is_read: boolean
  is_favorite: boolean
}

export interface Category {
  id: number
  name: string
  sort_order: number
}
```

- [ ] **Step 2: Create src/services/api.ts**

```typescript
const API_BASE = "http://localhost:8000"

async function fetchJson<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch(url, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options?.headers,
    },
  })
  if (!response.ok) {
    throw new Error(`HTTP ${response.status}`)
  }
  return response.json()
}

export const api = {
  feeds: {
    list: () => fetchJson<Feed[]>(`${API_BASE}/feeds/`),
    create: (url: string, categoryId?: number) =>
      fetchJson<Feed>(`${API_BASE}/feeds/`, {
        method: "POST",
        body: JSON.stringify({ url, category_id: categoryId }),
      }),
    delete: (id: number) =>
      fetchJson(`${API_BASE}/feeds/${id}`, { method: "DELETE" }),
  },
  articles: {
    list: (params?: {
      feed_id?: number
      is_read?: boolean
      is_favorite?: boolean
      search?: string
    }) => {
      const query = new URLSearchParams()
      if (params?.feed_id) query.set("feed_id", String(params.feed_id))
      if (params?.is_read !== undefined) query.set("is_read", String(params.is_read))
      if (params?.is_favorite !== undefined) query.set("is_favorite", String(params.is_favorite))
      if (params?.search) query.set("search", params.search)
      return fetchJson<Article[]>(`${API_BASE}/articles/?${query}`)
    },
    update: (id: number, data: { is_read?: boolean; is_favorite?: boolean }) =>
      fetchJson(`${API_BASE}/articles/${id}`, {
        method: "PATCH",
        body: JSON.stringify(data),
      }),
  },
}
```

- [ ] **Step 3: Create src/stores/feeds.ts**

```typescript
import { defineStore } from "pinia"
import { ref, computed } from "vue"
import type { Feed, Article } from "@/types"
import { api } from "@/services/api"

export const useFeedStore = defineStore("feeds", () => {
  const feeds = ref<Feed[]>([])
  const articles = ref<Article[]>([])
  const selectedFeedId = ref<number | null>(null)
  const loading = ref(false)

  const selectedFeedArticles = computed(() => {
    if (selectedFeedId.value === null) return articles.value
    return articles.value.filter((a) => a.feed_id === selectedFeedId.value)
  })

  async function loadFeeds() {
    loading.value = true
    try {
      feeds.value = await api.feeds.list()
      articles.value = await api.articles.list()
    } finally {
      loading.value = false
    }
  }

  async function addFeed(url: string, categoryId?: number) {
    const feed = await api.feeds.create(url, categoryId)
    feeds.value.push(feed)
    const newArticles = await api.articles.list({ feed_id: feed.id })
    articles.value.push(...newArticles)
  }

  async function removeFeed(id: number) {
    await api.feeds.delete(id)
    feeds.value = feeds.value.filter((f) => f.id !== id)
    articles.value = articles.value.filter((a) => a.feed_id !== id)
  }

  async function toggleRead(id: number) {
    const article = articles.value.find((a) => a.id === id)
    if (article) {
      await api.articles.update(id, { is_read: !article.is_read })
      article.is_read = !article.is_read
    }
  }

  async function toggleFavorite(id: number) {
    const article = articles.value.find((a) => a.id === id)
    if (article) {
      await api.articles.update(id, { is_favorite: !article.is_favorite })
      article.is_favorite = !article.is_favorite
    }
  }

  function selectFeed(id: number | null) {
    selectedFeedId.value = id
  }

  return {
    feeds,
    articles,
    selectedFeedId,
    selectedFeedArticles,
    loading,
    loadFeeds,
    addFeed,
    removeFeed,
    toggleRead,
    toggleFavorite,
    selectFeed,
  }
})
```

- [ ] **Step 4: Update src/views/HomeView.vue**

```vue
<template>
  <div class="home">
    <aside class="sidebar">
      <div class="sidebar-header">
        <button class="btn-add-feed" @click="showAddFeed = true">添加订阅源</button>
      </div>
      <nav class="feed-list">
        <div
          v-for="feed in feeds"
          :key="feed.id"
          class="feed-item"
          :class="{ active: selectedFeedId === feed.id }"
          @click="selectFeed(feed.id)"
        >
          <span class="feed-icon">{{ feed.title[0] }}</span>
          <span class="feed-title">{{ feed.title }}</span>
        </div>
      </nav>
      <div class="sidebar-footer">
        <div class="feed-item" :class="{ active: selectedFeedId === null }" @click="selectFeed(null)">
          全部文章
        </div>
      </div>
    </aside>
    <main class="article-list">
      <div class="list-header">
        <h2>{{ selectedFeedId ? feeds.find(f => f.id === selectedFeedId)?.title : '全部文章' }}</h2>
      </div>
      <div class="articles">
        <div
          v-for="article in selectedFeedArticles"
          :key="article.id"
          class="article-item"
          :class="{ read: article.is_read }"
        >
          <h3>{{ article.title }}</h3>
          <p class="article-meta">{{ article.author }} · {{ article.published_at }}</p>
          <p class="article-summary">{{ article.summary }}</p>
        </div>
      </div>
    </main>
    <article class="article-detail">
      <div class="detail-placeholder">选择文章查看详情</div>
    </article>

    <!-- Add Feed Modal -->
    <div v-if="showAddFeed" class="modal-overlay" @click.self="showAddFeed = false">
      <div class="modal">
        <h3>添加订阅源</h3>
        <input v-model="newFeedUrl" type="url" placeholder="输入 RSS URL" />
        <button @click="handleAddFeed">添加</button>
        <button @click="showAddFeed = false">取消</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue"
import { useFeedStore } from "@/stores/feeds"

const store = useFeedStore()
const { feeds, selectedFeedId, selectedFeedArticles, selectFeed, addFeed } = store

const showAddFeed = ref(false)
const newFeedUrl = ref("")

onMounted(() => {
  store.loadFeeds()
})

async function handleAddFeed() {
  if (newFeedUrl.value) {
    await addFeed(newFeedUrl.value)
    newFeedUrl.value = ""
    showAddFeed.value = false
  }
}
</script>

<style scoped>
.home {
  display: flex;
  height: 100vh;
}
.sidebar {
  width: 200px;
  background: var(--color-surface-2);
  border-right: 1px solid var(--color-surface-3);
  display: flex;
  flex-direction: column;
}
.sidebar-header {
  padding: 16px;
}
.btn-add-feed {
  width: 100%;
  padding: 8px 16px;
  background: var(--color-accent-blue);
  color: white;
  border-radius: 6px;
}
.feed-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px;
}
.feed-item {
  padding: 8px 12px;
  border-radius: 6px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
}
.feed-item:hover {
  background: var(--color-surface-3);
}
.feed-item.active {
  background: var(--color-surface-4);
}
.feed-icon {
  width: 24px;
  height: 24px;
  border-radius: 4px;
  background: var(--color-accent-blue);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
}
.sidebar-footer {
  padding: 8px;
  border-top: 1px solid var(--color-surface-3);
}
.article-list {
  width: 360px;
  border-right: 1px solid var(--color-surface-3);
  display: flex;
  flex-direction: column;
}
.list-header {
  padding: 16px;
  border-bottom: 1px solid var(--color-surface-3);
}
.articles {
  flex: 1;
  overflow-y: auto;
}
.article-item {
  padding: 16px;
  border-bottom: 1px solid var(--color-surface-3);
  cursor: pointer;
}
.article-item.read {
  opacity: 0.6;
}
.article-detail {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}
.detail-placeholder {
  color: var(--color-text-muted);
}
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
}
.modal {
  background: var(--color-surface-2);
  padding: 24px;
  border-radius: 8px;
  width: 400px;
}
</style>
```

- [ ] **Step 5: Test the integration**

Start backend: `cd AI_RssReader/backend && python run.py`
Start frontend: `npm run dev`
Open http://localhost:1420

Expected: Page loads, you can add a feed URL

- [ ] **Step 6: Commit**

```bash
git add -A
git commit -m "feat: connect Vue frontend to FastAPI backend"
```

---

## Task 4: Add Tauri Commands for Local SQLite

**Files:**
- Modify: `AI_RssReader/src-tauri/src/lib.rs`
- Create: `AI_RssReader/src-tauri/src/db.rs`
- Create: `AI_RssReader/src/services/localDb.ts`
- Modify: `AI_RssReader/src/stores/feeds.ts`

- [ ] **Step 1: Create src-tauri/src/db.rs**

```rust
use tauri_plugin_sql::{Migration, Migrations};

pub fn get_migrations() -> Vec<Migration> {
    vec![
        Migration {
            version: 1,
            description: "create_initial_tables",
            sql: r#"
                CREATE TABLE IF NOT EXISTS feeds (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    url TEXT UNIQUE NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT,
                    icon_url TEXT,
                    category_id INTEGER,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS articles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    feed_id INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    url TEXT NOT NULL,
                    summary TEXT,
                    content TEXT,
                    author TEXT,
                    published_at DATETIME,
                    is_read BOOLEAN DEFAULT 0,
                    is_favorite BOOLEAN DEFAULT 0,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    synced_at DATETIME,
                    FOREIGN KEY (feed_id) REFERENCES feeds(id)
                );
                CREATE INDEX IF NOT EXISTS idx_articles_feed_id ON articles(feed_id);
                CREATE INDEX IF NOT EXISTS idx_articles_is_read ON articles(is_read);
                CREATE INDEX IF NOT EXISTS idx_articles_is_favorite ON articles(is_favorite);
            "#,
            kind: tauri_plugin_sql::MigrationKind::Up,
        },
    ]
}
```

- [ ] **Step 2: Update src-tauri/src/lib.rs**

```rust
use tauri_plugin_sql::{Builder, Migrations};

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    let migrations = db::get_migrations();

    tauri::Builder::default()
        .plugin(
            Builder::new()
                .add_migrations("sqlite:rss.db", migrations)
                .build(),
        )
        .setup(|app| {
            let window = app.get_webview_window("main").unwrap();
            window.set_title("AI RSS Reader").unwrap();
            Ok(())
        })
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
```

- [ ] **Step 3: Create src/services/localDb.ts**

```typescript
import Database from "@tauri-apps/plugin-sql"

let db: Database | null = null

async function getDb(): Promise<Database> {
  if (!db) {
    db = await Database.load("sqlite:rss.db")
  }
  return db
}

export interface LocalFeed {
  id: number
  url: string
  title: string
  description: string | null
  icon_url: string | null
  category_id: number | null
}

export interface LocalArticle {
  id: number
  feed_id: number
  title: string
  url: string
  summary: string | null
  author: string | null
  published_at: string | null
  is_read: number
  is_favorite: number
}

export const localDb = {
  async getFeeds(): Promise<LocalFeed[]> {
    const db = await getDb()
    return db.select("SELECT * FROM feeds ORDER BY title")
  },

  async getArticles(feedId?: number): Promise<LocalArticle[]> {
    const db = await getDb()
    if (feedId) {
      return db.select("SELECT * FROM articles WHERE feed_id = ? ORDER BY published_at DESC", [feedId])
    }
    return db.select("SELECT * FROM articles ORDER BY published_at DESC")
  },

  async saveFeed(feed: Omit<LocalFeed, "id">): Promise<number> {
    const db = await getDb()
    const result = await db.execute(
      "INSERT INTO feeds (url, title, description, icon_url, category_id) VALUES (?, ?, ?, ?, ?)",
      [feed.url, feed.title, feed.description, feed.icon_url, feed.category_id]
    )
    return result.lastInsertId
  },

  async saveArticle(article: Omit<LocalArticle, "id">): Promise<number> {
    const db = await getDb()
    const result = await db.execute(
      "INSERT INTO articles (feed_id, title, url, summary, author, published_at, is_read, is_favorite) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
      [article.feed_id, article.title, article.url, article.summary, article.author, article.published_at, article.is_read, article.is_favorite]
    )
    return result.lastInsertId
  },

  async updateArticleRead(id: number, is_read: number): Promise<void> {
    const db = await getDb()
    await db.execute("UPDATE articles SET is_read = ? WHERE id = ?", [is_read, id])
  },

  async updateArticleFavorite(id: number, is_favorite: number): Promise<void> {
    const db = await getDb()
    await db.execute("UPDATE articles SET is_favorite = ? WHERE id = ?", [is_favorite, id])
  },
}
```

- [ ] **Step 4: Update src/stores/feeds.ts to use local DB**

```typescript
import { defineStore } from "pinia"
import { ref, computed } from "vue"
import type { Feed, Article } from "@/types"
import { localDb } from "@/services/localDb"
import { api } from "@/services/api"

export const useFeedStore = defineStore("feeds", () => {
  const feeds = ref<Feed[]>([])
  const articles = ref<Article[]>([])
  const selectedFeedId = ref<number | null>(null)
  const loading = ref(false)
  const syncEnabled = ref(false)

  const selectedFeedArticles = computed(() => {
    if (selectedFeedId.value === null) return articles.value
    return articles.value.filter((a) => a.feed_id === selectedFeedId.value)
  })

  async function loadFeeds() {
    loading.value = true
    try {
      feeds.value = await localDb.getFeeds()
      articles.value = await localDb.getArticles()
    } finally {
      loading.value = false
    }
  }

  async function addFeed(url: string, categoryId?: number) {
    const content = await api.feeds.create(url, categoryId)
    const feedId = await localDb.saveFeed({
      url,
      title: content.title,
      description: content.description,
      icon_url: content.icon_url,
      category_id: categoryId ?? null,
    })
    feeds.value.push({ id: feedId, url, title: content.title, description: content.description, icon_url: content.icon_url, category_id: categoryId ?? null })
  }

  async function removeFeed(id: number) {
    await api.feeds.delete(id)
    feeds.value = feeds.value.filter((f) => f.id !== id)
    articles.value = articles.value.filter((a) => a.feed_id !== id)
  }

  async function toggleRead(id: number) {
    const article = articles.value.find((a) => a.id === id)
    if (article) {
      await localDb.updateArticleRead(id, article.is_read ? 0 : 1)
      article.is_read = !article.is_read
    }
  }

  async function toggleFavorite(id: number) {
    const article = articles.value.find((a) => a.id === id)
    if (article) {
      await localDb.updateArticleFavorite(id, article.is_favorite ? 0 : 1)
      article.is_favorite = !article.is_favorite
    }
  }

  function selectFeed(id: number | null) {
    selectedFeedId.value = id
  }

  return {
    feeds,
    articles,
    selectedFeedId,
    selectedFeedArticles,
    loading,
    loadFeeds,
    addFeed,
    removeFeed,
    toggleRead,
    toggleFavorite,
    selectFeed,
  }
})
```

- [ ] **Step 5: Commit**

```bash
git add -A
git commit -m "feat: add local SQLite support via Tauri"
```

---

## Task 5: Sync User State

**Files:**
- Create: `AI_RssReader/backend/app/services/sync.py`
- Create: `AI_RssReader/backend/app/api/sync.py`
- Modify: `AI_RssReader/backend/app/main.py`
- Create: `AI_RssReader/src/services/sync.ts`
- Modify: `AI_RssReader/src/stores/feeds.ts`

- [ ] **Step 1: Create backend/app/services/sync.py**

```python
from datetime import datetime
from typing import Optional

async def sync_articles(user_id: int, last_sync: Optional[datetime], db) -> dict:
    """Sync articles modified since last_sync for a user"""
    from app.models.article import Article
    from app.models.feed import Feed
    from sqlalchemy import select, or_

    query = select(Article).join(Feed)
    if last_sync:
        query = query.where(Article.synced_at > last_sync)

    result = await db.execute(query)
    articles = result.scalars().all()

    return {
        "articles": [
            {
                "id": a.id,
                "feed_id": a.feed_id,
                "title": a.title,
                "url": a.url,
                "is_read": a.is_read,
                "is_favorite": a.is_favorite,
                "synced_at": a.synced_at.isoformat() if a.synced_at else None,
            }
            for a in articles
        ],
        "synced_at": datetime.utcnow().isoformat(),
    }

async def push_user_changes(user_id: int, changes: list, db) -> dict:
    """Push local changes to server"""
    from app.models.article import Article
    from sqlalchemy import select

    updated_ids = []
    for change in changes:
        result = await db.execute(select(Article).where(Article.id == change["id"]))
        article = result.scalar_one_or_none()
        if article:
            if "is_read" in change:
                article.is_read = change["is_read"]
            if "is_favorite" in change:
                article.is_favorite = change["is_favorite"]
            article.synced_at = datetime.utcnow()
            updated_ids.append(article.id)

    await db.commit()
    return {"updated": updated_ids}
```

- [ ] **Step 2: Create backend/app/api/sync.py**

```python
from fastapi import APIRouter, Depends, Query
from datetime import datetime
from app.db.database import get_db
from app.services.sync import sync_articles, push_user_changes

router = APIRouter(prefix="/sync", tags=["sync"])

@router.get("/pull")
async def pull_sync(
    last_sync: str | None = Query(None),
    db = Depends(get_db)
):
    last_sync_dt = datetime.fromisoformat(last_sync) if last_sync else None
    return await sync_articles(user_id=1, last_sync=last_sync_dt, db=db)

@router.post("/push")
async def push_sync(changes: list, db = Depends(get_db)):
    return await push_user_changes(user_id=1, changes=changes, db=db)
```

- [ ] **Step 3: Update backend/app/main.py**

```python
from app.api import feeds, articles, sync

app.include_router(feeds.router)
app.include_router(articles.router)
app.include_router(sync.router)
```

- [ ] **Step 4: Create src/services/sync.ts**

```typescript
import { localDb } from "./localDb"
import { api } from "./api"

let lastSyncTime: string | null = null

export const sync = {
  async pull(): Promise<void> {
    const data = await fetch(`http://localhost:8000/sync/pull?last_sync=${lastSyncTime || ""}`)
    const result = await data.json()

    for (const article of result.articles) {
      await localDb.updateArticleRead(article.id, article.is_read ? 1 : 0)
      await localDb.updateArticleFavorite(article.id, article.is_favorite ? 1 : 0)
    }

    lastSyncTime = result.synced_at
  },

  async push(): Promise<void> {
    const localArticles = await localDb.getArticles()
    const changed = localArticles.filter(a => !a.synced_at)

    if (changed.length > 0) {
      const changes = changed.map(a => ({
        id: a.id,
        is_read: Boolean(a.is_read),
        is_favorite: Boolean(a.is_favorite),
      }))

      await fetch("http://localhost:8000/sync/push", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(changes),
      })
    }
  },

  async full(): Promise<void> {
    await this.push()
    await this.pull()
  },
}
```

- [ ] **Step 5: Commit**

```bash
git add -A
git commit -m "feat: add sync functionality for cross-device support"
```

---

## Task 6: Build Production Package

**Files:**
- Modify: `AI_RssReader/src-tauri/tauri.conf.json`
- Create: `AI_RssReader/README.md`

- [ ] **Step 1: Update tauri.conf.json for production**

Update the build section with proper icons and app identity.

- [ ] **Step 2: Build release**

```bash
npm run tauri build
```

Expected: `.exe` and `.msi` installers in `src-tauri/target/release/bundle/`

- [ ] **Step 3: Create README.md**

Document how to run and build the project.

- [ ] **Step 4: Final commit**

```bash
git add -A
git commit -m "feat: add production build configuration"
```

---

## Summary

| Task | Description | Files |
|------|-------------|-------|
| 1 | Initialize Tauri project | package.json, vite.config.ts, Vue files, Rust files |
| 2 | RSS parser backend | FastAPI app, feedparser, SQLAlchemy models |
| 3 | Connect frontend to backend | API service, Pinia store, HomeView |
| 4 | Local SQLite via Tauri | Rust DB migrations, localDb service |
| 5 | Sync functionality | Sync API endpoints, sync service |
| 6 | Production build | Build config, README |

**Plan complete and saved to `docs/superpowers/plans/2026-04-27-rss-reader-implementation.md`.**

**Two execution options:**

**1. Subagent-Driven (recommended)** - I dispatch a fresh subagent per task, review between tasks, fast iteration

**2. Inline Execution** - Execute tasks in this session using executing-plans, batch execution with checkpoints

Which approach?