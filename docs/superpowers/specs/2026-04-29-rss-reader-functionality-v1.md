# AI RSS Reader - 功能规格书

日期：2026-04-29
版本：v0.1.0 (已上线)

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
                              ▼ sync
┌─────────────────────────────────────────────────────────────────┐
│                    FastAPI Backend (localhost:8001)             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │   REST API   │  │  SQLAlchemy  │  │   aiosqlite SQLite   │  │
│  │  /api/feeds  │  │   异步ORM     │  │   (服务器端存储)      │  │
│  │  /api/articles│ │              │  │                     │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 二、已实现功能

### 2.1 订阅源管理 ✅

| 功能 | 状态 | 说明 |
|------|------|------|
| 添加订阅源 | ✅ | 输入 RSS URL，自动解析并创建 |
| 删除订阅源 | ✅ | 鼠标悬停显示删除按钮，确认后删除 |
| 刷新订阅源 | ✅ | 鼠标悬停显示刷新按钮，旋转动画表示加载中 |
| 订阅源列表 | ✅ | 侧边栏展示所有订阅源 |
| 全部文章视图 | ✅ | 聚合所有订阅源文章 |
| 已收藏视图 | ✅ | 单独查看收藏的文章 |

**待实现：**
- [ ] 订阅源分类（技术/媒体/视频等）
- [ ] 分类管理（增删改）
- [ ] 编辑订阅源
- [ ] 订阅源排序/拖拽
- [ ] 定时自动抓取

### 2.2 文章阅读 ✅

| 功能 | 状态 | 说明 |
|------|------|------|
| 文章列表 | ✅ | 三列布局：侧边栏→列表→详情 |
| 文章详情 | ✅ | 展示标题/作者/时间/正文 |
| 标记已读/未读 | ✅ | 点击文章自动标记，点击切换 |
| 收藏/取消收藏 | ✅ | 星标按钮，随时收藏 |
| 查看原文 | ✅ | 外部链接打开原始页面 |
| HTML内容渲染 | ✅ | 支持图片、链接、代码块等样式 |
| 相对URL修复 | ✅ | 自动将相对图片URL转为绝对URL |

**待实现：**
- [ ] 文章搜索/关键字筛选
- [ ] 按日期范围筛选
- [ ] 按来源筛选
- [ ] 文章内容过滤（屏蔽词）

### 2.3 离线支持 ✅

| 功能 | 状态 | 说明 |
|------|------|------|
| 本地 SQLite | ✅ | tauri-plugin-sql 实现 |
| 离线阅读 | ✅ | 已缓存文章可离线浏览 |
| 离线添加订阅 | ✅ | 本地先保存，后台同步 |
| 状态持久化 | ✅ | 已读/收藏状态本地缓存 |
| API失败回退 | ✅ | API失败时自动使用本地数据 |

**待实现：**
- [ ] 离线文章内容缓存完整性
- [ ] 离线时的同步队列

### 2.4 跨设备同步 ✅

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
│             │                  │   标题                          │
│ ○ 订阅源1   │ 标题1            │   作者 | 日期                   │
│   🔄 🗑️    │ 摘要...          │                                │
│ ○ 订阅源2   │                  │   正文内容（HTML渲染）           │
│   🔄 🗑️    │ 标题2            │   图片正常显示                   │
│             │ 摘要...          │                                │
│ ──────────  │                  │   [查看原文]                    │
│ 全部文章     │ 标题3            │                                │
│ ★ 已收藏    │ 摘要...          │                                │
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
| 订阅源操作按钮 | 隐藏 | 显示 🔄 🗑️ | - |
| 文章项 | surface-2 | surface-3 | surface-4 + 左边框蓝 |
| 已读文章 | 标题普通 | - | - |
| 未读文章 | 标题加粗 | - | - |
| 收藏按钮 | ☆ 灰色 | ☆ 橙色 hover | ★ 橙色 active |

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

## 六、核心文件说明

### 前端 (Vue 3)
| 文件 | 说明 |
|------|------|
| `src/views/HomeView.vue` | 主界面，三列布局，包含订阅源管理、文章列表、文章详情 |
| `src/stores/feeds.ts` | Pinia store，管理订阅源和文章的全局状态 |
| `src/services/api.ts` | API 调用服务，封装所有后端接口请求 |
| `src/services/localDb.ts` | 本地 SQLite 操作，提供离线数据存取 |
| `src/services/sync.ts` | 同步服务，处理跨设备数据同步 |

### 后端 (FastAPI)
| 文件 | 说明 |
|------|------|
| `backend/run.py` | 启动入口，端口 8001 |
| `backend/app/main.py` | FastAPI 应用入口，CORS 配置 |
| `backend/app/api/feeds.py` | 订阅源 CRUD API |
| `backend/app/api/articles.py` | 文章查询/更新 API |
| `backend/app/services/feed_parser.py` | RSS/Atom 解析，支持相对 URL 修复 |

### Tauri (Rust)
| 文件 | 说明 |
|------|------|
| `src-tauri/src/lib.rs` | Tauri 插件注册（SQL, HTTP） |
| `src-tauri/src/db.rs` | SQLite 表结构迁移 |
| `src-tauri/capabilities/default.json` | 权限配置 |

---

## 七、已知问题与修复记录

| 日期 | 问题 | 解决方案 |
|------|------|----------|
| 2026-04-28 | CORS 跨域错误 | 后端添加 `allow_origins=["*"]` |
| 2026-04-28 | API 路径不匹配 | 前端 API_BASE 添加 `/api` 前缀 |
| 2026-04-28 | 端口 8000 被占用 | 切换到端口 8001 |
| 2026-04-29 | 文章图片不显示 | 修复 feed_parser.py，添加相对 URL 转为绝对 URL |
| 2026-04-29 | HTML 内容渲染 | 前端使用 `v-html` 渲染，添加 `:deep()` CSS 样式 |

---

## 八、待改进功能

| 优先级 | 功能 | 说明 |
|--------|------|------|
| 高 | 文章搜索 | 按关键字筛选文章 |
| 中 | 订阅源分类 | 技术/媒体/视频等分类管理 |
| 中 | 用户认证 | 登录注册，多设备区分 |
| 中 | 自动更新 | 定时抓取订阅源更新文章 |
| 低 | 离线队列 | 离线操作同步队列 |

---

## 九、测试建议

1. **添加订阅源测试**
   - IT之家：`https://www.ithome.com/rss/`
   - 预期：成功解析，文章列表展示，图片正常显示

2. **删除/刷新测试**
   - 鼠标悬停在订阅源上显示操作按钮
   - 点击刷新后图标旋转动画
   - 删除前有确认提示

3. **离线测试**
   - 停止后端服务
   - 启动应用
   - 预期：本地数据正常展示

4. **生产构建测试**
   ```bash
   npm run tauri build
   ```
   - 预期：生成 .exe/.msi 安装包

---

*最后更新：2026-04-29 v0.1.0*
