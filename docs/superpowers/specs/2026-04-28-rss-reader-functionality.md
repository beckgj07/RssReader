# AI RSS Reader - 功能规格书

日期：2026-04-28
版本：v0.1.0 (已实现)

---

## 一、技术架构

```
┌─────────────────────────────────────────────────────────────────┐
│                        Tauri Desktop App                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │   Vue 3 UI   │  │  Pinia Store │  │   SQLite (本地)      │  │
│  │  3-panel布局  │  │   状态管理    │  │   离线优先          │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼ sync (可选)
┌─────────────────────────────────────────────────────────────────┐
│                      FastAPI Backend (localhost:8000)             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │   REST API   │  │  SQLAlchemy  │  │   aiosqlite SQLite   │  │
│  │  /api/feeds  │  │   异步ORM     │  │   (服务器端存储)      │  │
│  │  /api/sync   │  │              │  │                     │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 二、已实现功能

### 2.1 订阅源管理

| 功能 | 状态 | 说明 |
|------|------|------|
| 添加订阅源 | ✅ | 输入 RSS URL，自动解析并创建 |
| 删除订阅源 | ✅ | 级联删除所有关联文章 |
| 刷新订阅源 | ✅ | 手动刷新，检测新文章 |
| 订阅源列表 | ✅ | 侧边栏展示所有订阅源 |
| 全部文章视图 | ✅ | 聚合所有订阅源文章 |

**待实现：**
- [ ] 订阅源分类（技术/媒体/视频等）
- [ ] 分类管理（增删改）
- [ ] 编辑订阅源
- [ ] 订阅源排序/拖拽
- [ ] 定时自动抓取

### 2.2 文章阅读

| 功能 | 状态 | 说明 |
|------|------|------|
| 文章列表 | ✅ | 三列布局：侧边栏→列表→详情 |
| 文章详情 | ✅ | 展示标题/作者/时间/正文 |
| 标记已读/未读 | ✅ | 点击文章自动标记，点击切换 |
| 收藏/取消收藏 | ✅ | 星标按钮，随时收藏 |
| 查看原文 | ✅ | 外部链接打开原始页面 |

**待实现：**
- [ ] 文章搜索/关键字筛选
- [ ] 按日期范围筛选
- [ ] 按来源筛选
- [ ] 文章内容过滤（屏蔽词）

### 2.3 离线支持

| 功能 | 状态 | 说明 |
|------|------|------|
| 本地 SQLite | ✅ | tauri-plugin-sql 实现 |
| 离线阅读 | ✅ | 已缓存文章可离线浏览 |
| 离线添加订阅 | ✅ | 本地先保存，后台同步 |
| 状态持久化 | ✅ | 已读/收藏状态本地缓存 |

**待实现：**
- [ ] 离线文章内容缓存完整性
- [ ] 离线时的同步队列

### 2.4 跨设备同步

| 功能 | 状态 | 说明 |
|------|------|------|
| 同步服务 API | ✅ | `/api/sync/pull`, `/api/sync/push` |
| 推送本地变更 | ✅ | is_read, is_favorite 同步到服务器 |
| 拉取服务器变更 | ✅ | 获取其他设备的修改 |
| 完整同步流程 | ✅ | 先 push 再 pull |
| 离线优先策略 | ✅ | 本地优先，API 失败时使用本地数据 |

**待实现：**
- [ ] 用户认证系统（登录/注册）
- [ ] 多设备冲突解决
- [ ] 同步状态指示器

---

## 三、UI/UX 规格

### 3.1 布局结构（三列布局）

```
┌─────────────┬──────────────────┬────────────────────────────────┐
│   侧边栏     │     文章列表      │         文章详情                │
│   240px     │     340px        │         flex: 1                │
│             │                  │                                │
│ [添加按钮]   │ [全部文章]        │                                │
│             │                  │   标题                         │
│ ○ 订阅源1   │ 标题1            │   作者 | 日期                   │
│ ○ 订阅源2   │ 摘要...          │                                │
│ ○ 订阅源3   │                  │   正文内容...                   │
│             │ 标题2            │                                │
│ ──────────  │ 摘要...          │   [查看原文]                    │
│ 全部文章     │                  │                                │
│ ★ 已收藏    │ 标题3            │                                │
└─────────────┴──────────────────┴────────────────────────────────┘
```

### 3.2 暗色主题配色

```css
--color-surface-1: #0f172a    /* 主背景 */
--color-surface-2: #1e293b    /* 卡片/侧边栏 */
--color-surface-3: #334155    /* 边框/分隔线 */
--color-surface-4: #475569    /* 选中状态 */

--color-text-primary: #f1f5f9  /* 主文本 */
--color-text-secondary: #94a3b8 /* 次要文本 */
--color-text-muted: #64748b    /* 辅助文本 */

--color-accent-blue: #3b82f6   /* 主色调/按钮 */
--color-accent-orange: #f97316 /* 收藏星标 */
```

### 3.3 交互状态

| 元素 | 默认 | Hover | Active/选中 |
|------|------|-------|-------------|
| 订阅源项 | surface-2 | surface-3 | surface-4 + 左边框蓝 |
| 文章项 | surface-2 | surface-3 | surface-4 + 左边框蓝 |
| 已读文章 | 标题普通 | - | - |
| 未读文章 | 标题加粗 | - | - |
| 收藏按钮 | ☆ 灰色 | ☆ 橙色 | ★ 橙色 |

---

## 四、数据模型

### 4.1 本地 SQLite (Tauri)

**feeds 表**
```sql
CREATE TABLE feeds (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  url TEXT NOT NULL UNIQUE,
  title TEXT,
  description TEXT,
  icon_url TEXT,
  category_id INTEGER,
  created_at TEXT,
  updated_at TEXT
);
```

**articles 表**
```sql
CREATE TABLE articles (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  feed_id INTEGER NOT NULL,
  title TEXT,
  url TEXT,
  summary TEXT,
  content TEXT,
  author TEXT,
  published_at TEXT,
  is_read INTEGER DEFAULT 0,
  is_favorite INTEGER DEFAULT 0,
  created_at TEXT,
  FOREIGN KEY (feed_id) REFERENCES feeds(id) ON DELETE CASCADE
);
```

### 4.2 服务器端 (FastAPI/SQLAlchemy)

**Feed 模型**
- id, url, title, description, icon_url
- category_id, created_at, updated_at

**Article 模型**
- id, feed_id, title, url, summary, content
- author, published_at, is_read, is_favorite
- created_at, synced_at

---

## 五、API 端点

### 5.1 订阅源 API `/api/feeds`

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/` | 创建订阅源（解析RSS） |
| GET | `/` | 获取所有订阅源列表 |
| DELETE | `/{feed_id}` | 删除订阅源 |
| POST | `/{feed_id}/refresh` | 刷新订阅源，获取新文章 |

### 5.2 文章 API `/api/articles`

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/` | 获取文章列表（支持 feed_id, limit, offset 过滤） |
| PATCH | `/{article_id}` | 更新文章（is_read, is_favorite） |

### 5.3 同步 API `/api/sync`

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/pull` | 拉取服务器变更（可选 last_sync 时间戳） |
| POST | `/push` | 推送本地变更（changes 列表） |

---

## 六、同步机制详解

### 6.1 完整同步流程 (full sync)

```
1. 获取本地所有文章
2. 构造 changes 数组: [{id, is_read, is_favorite}, ...]
3. POST /api/sync/push 推送变更
4. GET /api/sync/pull?last_sync={timestamp} 拉取服务器变更
5. 合并: 优先用服务器数据更新本地
6. 保存新的 last_sync 时间戳
```

### 6.2 离线优先策略

- 先加载本地 SQLite 数据立即展示
- 后台异步调用 sync 服务
- API 失败时不影响使用本地数据
- 本地状态变更立即写入 SQLite

---

## 七、当前缺陷/待改进

| 问题 | 优先级 | 说明 |
|------|--------|------|
| 无文章搜索 | 高 | 用户无法按关键字筛选文章 |
| 无分类管理 | 中 | 无法对订阅源分类 |
| 无用户认证 | 中 | 同步功能无法区分用户 |
| 无自动更新 | 中 | 订阅源不会自动刷新 |
| 无文章内容缓存 | 低 | 离线时文章内容可能不完整 |

---

## 八、文件结构

```
AI_RssReader/
├── src/                          # Vue 前端
│   ├── views/
│   │   └── HomeView.vue          # 主界面（三列布局）
│   ├── stores/
│   │   └── feeds.ts              # Pinia 状态管理
│   ├── services/
│   │   ├── api.ts                # API 调用
│   │   ├── localDb.ts            # 本地 SQLite 操作
│   │   └── sync.ts               # 同步逻辑
│   └── types/
│       └── index.ts              # TypeScript 类型
│
├── src-tauri/                    # Tauri/Rust 后端
│   ├── src/
│   │   ├── lib.rs                # 入口，注册插件
│   │   └── db.rs                 # SQLite migrations
│   ├── icons/                    # 应用图标
│   └── tauri.conf.json           # Tauri 配置
│
├── backend/                      # FastAPI 后端
│   └── app/
│       ├── main.py               # FastAPI 入口
│       ├── api/
│       │   ├── feeds.py          # 订阅源 API
│       │   ├── articles.py       # 文章 API
│       │   └── sync.py           # 同步 API
│       ├── models/               # SQLAlchemy 模型
│       ├── services/             # 业务逻辑
│       └── db/                   # 数据库配置
│
└── docs/superpowers/             # 设计文档
```

---

## 九、测试建议

1. **添加订阅源测试**
   - 输入：`https://news.ycombinator.com/rss`
   - 预期：成功解析，文章列表展示

2. **离线测试**
   - 断开网络，启动应用
   - 预期：本地数据正常展示

3. **同步测试**
   - 启动后端 `python -m uvicorn main:app --reload`
   - 添加/标记文章后检查 API 请求

---

*最后更新：2026-04-28*