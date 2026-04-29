# AI RSS Reader

桌面端 RSS 阅读器，支持多订阅源聚合、离线阅读、跨设备同步。

---

## 目录

- [功能特性](#功能特性)
- [快速开始](#快速开始)
- [用户指南](#用户指南)
- [维护文档](#维护文档)
- [开发指南](#开发指南)
- [技术架构](#技术架构)
- [版本历史](#版本历史)

---

## 功能特性

### 已实现
- [x] 添加/删除/刷新 RSS 订阅源
- [x] 订阅源列表管理
- [x] 文章列表阅读（三列布局）
- [x] 标记已读/未读（点击自动切换）
- [x] 收藏/取消收藏文章
- [x] 离线优先（本地 SQLite 缓存）
- [x] 后端同步服务
- [x] 文章内容 HTML 渲染与图片显示
- [x] 暗色主题界面

### 待实现
- [ ] 订阅源分类管理
- [ ] 文章搜索/筛选
- [ ] 用户认证系统
- [ ] 定时自动更新
- [ ] 跨设备冲突解决

---

## 快速开始

### 环境要求

| 组件 | 版本要求 |
|------|----------|
| Node.js | v18+ |
| Rust | 最新稳定版 |
| Python | 3.9+ |
| npm | 最新版 |

### 1. 安装依赖

**前端**
```bash
cd AI_RssReader
npm install
```

**后端**
```bash
cd AI_RssReader/backend
pip install -r requirements.txt
```

### 2. 启动服务

**后端（端口 8001）**
```bash
cd AI_RssReader/backend
python run.py
```

**前端开发服务器（端口 1420）**
```bash
cd AI_RssReader
npm run dev
```

**Tauri 开发模式**
```bash
cd AI_RssReader
npm run tauri dev
```

### 3. 生产构建

```bash
cd AI_RssReader
npm run tauri build
```

构建产物：
- `src-tauri/target/release/ai-rssreader.exe` - 可执行文件
- `src-tauri/target/release/bundle/msi/` - MSI 安装包
- `src-tauri/target/release/bundle/nsis/` - NSIS 安装包

---

## 用户指南

### 界面布局

```
┌─────────────┬──────────────────┬────────────────────────────────┐
│   侧边栏     │     文章列表      │         文章详情                │
│   240px     │     340px        │         flex: 1                │
│             │                  │                                │
│ [添加订阅源]  │                  │   文章标题                       │
│             │  文章标题1        │   作者 | 发布日期                 │
│ 订阅源列表    │  摘要...         │                                │
│             │                  │   文章正文（支持图片）             │
│ ──────────  │  文章标题2        │                                │
│ 全部文章     │  摘要...         │   [查看原文]                    │
│ ★ 已收藏    │                  │                                │
└─────────────┴──────────────────┴────────────────────────────────┘
```

### 基本操作

#### 添加订阅源
1. 点击侧边栏顶部的「添加订阅源」按钮
2. 在弹窗中输入 RSS URL（例如 `https://www.ithome.com/rss/`）
3. 点击「添加」或按回车
4. 等待解析完成，订阅源将出现在左侧列表

#### 查看文章
1. 点击左侧订阅源名称查看该源文章
2. 点击「全部文章」查看所有订阅源文章
3. 点击「已收藏」仅查看收藏的文章
4. 点击文章标题在右侧查看文章详情

#### 管理订阅源
- **刷新**：鼠标悬停在订阅源上，显示 🔄 按钮，点击刷新文章
- **删除**：鼠标悬停在订阅源上，显示 🗑️ 按钮，点击删除（会同时删除该源所有文章）

#### 文章操作
- **标记已读/未读**：点击文章自动切换已读状态
- **收藏**：点击文章标题旁的 ☆/★ 按钮收藏/取消收藏
- **查看原文**：点击文章详情页底部的「查看原文」链接

---

## 维护文档

### 常见问题

#### 1. 添加订阅源失败 "Failed to fetch"
**原因**：后端服务未启动或网络问题

**解决方法**：
```bash
# 检查后端是否运行
cd AI_RssReader/backend
python run.py

# 确认后端运行在端口 8001
# 如果端口被占用，修改 run.py 中的 port
```

#### 2. 添加订阅源提示 "订阅源已存在"
**原因**：该 RSS URL 已经被添加过

**解决方法**：
- 检查订阅源列表中是否已存在该源
- 如果列表中没有，可能是本地数据库与服务器不同步

#### 3. 文章图片不显示
**原因**：RSS 中的图片使用相对路径

**解决方法**：
- 已通过后端 `feed_parser.py` 自动修复相对 URL
- 删除后重新添加订阅源即可

#### 4. 编译失败 "拒绝访问"
**原因**：之前的应用实例仍在运行

**解决方法**：
```powershell
# 结束所有运行中的应用实例
taskkill /F /IM "ai-rssreader.exe"
```

#### 5. 后端端口被占用
**原因**：端口 8001 已被其他程序占用

**解决方法**：
1. 修改 `backend/run.py` 中的端口
2. 同时修改 `src/services/api.ts` 中的 `API_BASE`

### 日志查看

**前端日志**
- 浏览器开发者工具 (F12) → Console
- 日志前缀：`[API]`、`[STORE]`

**后端日志**
- 控制台直接输出
- 级别：INFO、WARNING、ERROR

### 数据库

**本地数据库位置**
- Windows: `%APPDATA%/com.tauri.ai-rssreader/data/rss.db`
- 或 `src-tauri/target/release/data/rss.db`

**服务器数据库**
- `backend/rss.db` (SQLite)

**数据库结构**
```sql
-- 订阅源表
feeds (id, url, title, description, icon_url, category_id, created_at, updated_at)

-- 文章表
articles (id, feed_id, title, url, summary, content, author, published_at, is_read, is_favorite, created_at, synced_at)
```

---

## 开发指南

### 项目结构

```
AI_RssReader/
├── src/                          # Vue 前端
│   ├── views/
│   │   └── HomeView.vue         # 主界面（三列布局）
│   ├── stores/
│   │   └── feeds.ts             # Pinia 状态管理
│   ├── services/
│   │   ├── api.ts               # API 调用
│   │   ├── localDb.ts          # 本地 SQLite 操作
│   │   └── sync.ts             # 同步逻辑
│   ├── types/
│   │   └── index.ts            # TypeScript 类型
│   ├── styles/
│   │   └── main.css            # 全局样式
│   ├── App.vue                  # 根组件
│   └── main.ts                  # 入口文件
│
├── src-tauri/                    # Tauri/Rust 后端
│   ├── src/
│   │   ├── lib.rs              # 入口，注册插件
│   │   ├── db.rs               # SQLite migrations
│   │   └── main.rs             # 主程序入口
│   ├── capabilities/
│   │   └── default.json         # 权限配置
│   ├── tauri.conf.json          # Tauri 配置
│   └── build.rs                 # 构建脚本
│
├── backend/                      # FastAPI 后端
│   ├── run.py                   # 启动入口 (端口 8001)
│   └── app/
│       ├── main.py             # FastAPI 入口
│       ├── api/
│       │   ├── feeds.py        # 订阅源 API
│       │   ├── articles.py     # 文章 API
│       │   └── sync.py         # 同步 API
│       ├── models/             # SQLAlchemy 模型
│       ├── services/
│       │   └── feed_parser.py  # RSS 解析服务
│       └── db/
│           └── database.py     # 数据库配置
│
├── docs/                        # 设计文档
└── dist/                       # 构建后的前端资源
```

### API 端点

后端地址：`http://localhost:8001/api`

#### 订阅源 `/feeds`
| 方法 | 路径 | 说明 | 请求体 |
|------|------|------|--------|
| POST | `/` | 添加订阅源 | `{ url: string }` |
| GET | `/` | 获取订阅源列表 | - |
| DELETE | `/{feed_id}` | 删除订阅源 | - |
| POST | `/{feed_id}/refresh` | 刷新订阅源 | - |

#### 文章 `/articles`
| 方法 | 路径 | 说明 | 查询参数 |
|------|------|------|----------|
| GET | `/` | 获取文章列表 | `feed_id`, `is_read`, `is_favorite`, `skip`, `limit` |
| PATCH | `/{article_id}` | 更新文章状态 | `{ is_read?, is_favorite? }` |

#### 同步 `/sync`
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/pull` | 拉取服务器变更 |
| POST | `/push` | 推送本地变更 |

### 配置说明

**前端 API 地址**
```typescript
// src/services/api.ts
const API_BASE = "http://localhost:8001/api"
```

**Tauri 权限**
```json
// src-tauri/capabilities/default.json
{
  "permissions": [
    "core:default",
    "sql:default",
    "http:default",
    "core:window:default"
  ]
}
```

### 添加新功能流程

1. **后端 API**：在 `backend/app/api/` 添加新的路由文件
2. **前端服务**：在 `src/services/` 添加 API 调用方法
3. **状态管理**：在 `src/stores/` 更新 store
4. **界面组件**：在 `src/views/` 更新组件
5. **类型定义**：在 `src/types/` 添加 TypeScript 类型

### 测试 RSS 源

| 名称 | URL |
|------|-----|
| IT之家 | `https://www.ithome.com/rss/` |
| Hacker News | `https://news.ycombinator.com/rss` |
| 少数派 | `https://sspai.com/feed` |

---

## 技术架构

### 数据流

```
用户操作 → Vue 组件 → Pinia Store
                          │
                          ├─→ API 调用 ──→ FastAPI 后端 ──→ SQLite
                          │
                          └─→ 本地 SQLite (离线优先)
```

### 离线优先策略

1. 应用启动时先加载本地 SQLite 数据
2. 同时后台调用 API 同步服务器数据
3. 用户操作立即更新本地 + 异步同步到服务器
4. API 失败时使用本地缓存数据

### 安全说明

- CORS 已配置允许所有来源（开发环境）
- 生产环境建议限制 `allow_origins`
- 未实现用户认证，订阅源数据公开

---

## 版本历史

| 版本 | 日期 | 更新内容 |
|------|------|----------|
| v0.1.0 | 2026-04-29 | 初始版本：订阅源管理、文章阅读、离线支持 |
