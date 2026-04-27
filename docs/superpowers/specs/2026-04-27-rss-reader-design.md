# AI RSS Reader - 设计规格书

日期：2026-04-27

## 概述

桌面端 RSS 阅读器，聚合多个订阅源，支持跨设备同步。

## 技术栈

| 层级 | 技术 |
|------|------|
| 桌面框架 | Tauri (Rust + Web) |
| 前端 | Vue 3 + TypeScript |
| 后端 | Python FastAPI |
| 数据库 | SQLite |
| 同步 | 自建后端服务 |

## 功能需求

### 1. 订阅源管理
- 添加/删除/编辑 RSS 订阅源
- 按分类整理订阅源（技术/媒体/视频等）
- 支持 RSS/Atom 格式解析
- 自动定时抓取更新

### 2. 文章阅读
- 文章列表（标题/摘要/来源/时间）
- 文章详情阅读
- 标记已读/未读
- 收藏/取消收藏
- 搜索文章

### 3. 跨设备同步
- 用户账户系统
- 订阅源和阅读状态同步
- 后端 API 服务

### 4. 离线支持
- 本地缓存文章内容
- 无网络时可阅读

## 数据模型

### 订阅源 (Feed)
- id, url, title, description, icon
- category_id, created_at, updated_at

### 分类 (Category)
- id, name, sort_order

### 文章 (Article)
- id, feed_id, title, url, summary, content
- published_at, is_read, is_favorite
- created_at, synced_at

### 用户 (User)
- id, email, password_hash
- created_at, last_login

## 架构

```
┌─────────────────┐      ┌─────────────────┐
│   Tauri App     │      │   Backend API   │
│   (Vue 3 UI)    │◄────►│   (FastAPI)     │
│                 │      │                 │
│  - 本地 SQLite   │      │  - PostgreSQL   │
│  - 离线缓存      │      │  - 用户认证      │
└─────────────────┘      └─────────────────┘
```

## 设计风格

- 暗色主题为主
- 冷色调配色（蓝/灰）
- 左侧订阅源列表 + 中间文章列表 + 右侧详情
- 简洁实用，信息密度适中

## 项目结构

```
AI_RssReader/
├── src/                    # Tauri 前端 (Vue)
├── src-tauri/              # Tauri 后端 (Rust)
├── backend/                # Python FastAPI 后端
├── docs/                   # 文档
│   └── superpowers/
│       └── specs/
├── index.html              # 界面预览
└── README.md
```

## 待开发

1. Tauri 项目初始化
2. Vue 前端搭建
3. FastAPI 后端搭建
4. SQLite 数据层
5. 订阅源解析
6. 同步功能