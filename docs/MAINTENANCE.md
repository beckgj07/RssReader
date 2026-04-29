# AI RSS Reader - 维护文档

## 目录

- [环境配置](#环境配置)
- [本地开发](#本地开发)
- [生产部署](#生产部署)
- [故障排查](#故障排查)
- [性能优化](#性能优化)
- [安全建议](#安全建议)
- [备份与恢复](#备份与恢复)

---

## 环境配置

### Node.js 环境

```bash
# 检查版本
node --version  # 需要 v18+

# 如果版本过低，使用 nvm 升级 (Windows)
nvm install 18
nvm use 18
```

### Python 环境

```bash
# 检查版本
python --version  # 需要 3.9+

# 推荐使用虚拟环境
cd AI_RssReader/backend
python -m venv venv

# 激活虚拟环境 (Windows)
.\venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### Rust 环境

```bash
# 检查版本
rustc --version
cargo --version

# 如果需要更新
rustup update
```

### 前端依赖

```bash
cd AI_RssReader
npm install
```

### 后端依赖 (requirements.txt)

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

---

## 本地开发

### 启动后端服务

```bash
cd AI_RssReader/backend

# 方式1：直接运行
python run.py

# 方式2：使用 uvicorn
python -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload

# 方式3：使用虚拟环境
.\venv\Scripts\activate
python run.py
```

后端运行信息：
- 地址：`http://localhost:8001`
- API 文档：`http://localhost:8001/docs`
- 热重载：已启用

### 启动前端开发服务器

```bash
cd AI_RssReader
npm run dev
```

前端运行信息：
- 地址：`http://localhost:1420`
- 热重载：已启用

### 启动 Tauri 开发模式

```bash
cd AI_RssReader
npm run tauri dev
```

注意：需要同时启动后端服务

### 代码检查

```bash
# TypeScript 类型检查
cd AI_RssReader
npm run build

# Rust 代码检查
cd AI_RssReader/src-tauri
cargo check
```

---

## 生产部署

### 编译应用

```bash
cd AI_RssReader
npm run tauri build
```

### 构建产物

| 文件 | 路径 |
|------|------|
| 可执行文件 | `src-tauri/target/release/ai-rssreader.exe` |
| MSI 安装包 | `src-tauri/target/release/bundle/msi/AI RSS Reader_0.1.0_x64_en-US.msi` |
| NSIS 安装包 | `src-tauri/target/release/bundle/nsis/AI RSS Reader_0.1.0_x64-setup.exe` |

### 部署后端服务

#### 使用 Docker (推荐)

```dockerfile
# backend/Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8001
CMD ["python", "run.py"]
```

```bash
# 构建镜像
docker build -t ai-rssreader-backend ./backend

# 运行容器
docker run -d -p 8001:8001 --name rss-backend ai-rssreader-backend
```

#### 使用 systemd (Linux)

```ini
# /etc/systemd/system/rss-reader-backend.service
[Unit]
Description=AI RSS Reader Backend
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/path/to/AI_RssReader/backend
ExecStart=/path/to/venv/bin/python run.py
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable rss-reader-backend
sudo systemctl start rss-reader-backend
```

### 更新应用

1. 停止旧服务
2. 备份数据库
3. 部署新版本
4. 启动服务

---

## 故障排查

### 常见错误

#### 1. `python: command not found`

**Windows**：使用 `py` 或 `python3` 代替

```bash
py run.py
```

#### 2. `npm run tauri build` 失败 - 文件被占用

**原因**：之前的应用实例仍在运行

```powershell
# 强制结束所有实例
taskkill /F /IM "ai-rssreader.exe"

# 或者使用 PowerShell
Get-Process | Where-Object {$_.Path -like "*ai-rssreader*"} | Stop-Process -Force
```

#### 3. CORS 错误

**表现**：`Access-Control-Allow-Origin` 头缺失

**解决**：检查后端 CORS 配置

```python
# backend/app/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制为具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

#### 4. 数据库锁定

**表现**：`database is locked`

**解决**：

```python
# backend/app/db/database.py
engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    connect_args={"check_same_thread": False}  # 仅用于 SQLite
)
```

#### 5. 前端 API 请求失败

**检查**：
1. 后端是否运行在端口 8001
2. 前端 API_BASE 配置是否正确
3. 防火墙是否允许端口访问

```bash
# 测试后端连通性
curl http://localhost:8001/api/feeds/
```

### 日志级别

**后端日志**：在 `backend/app/main.py` 中配置

```python
logging.basicConfig(level=logging.DEBUG)  # 开发环境
logging.basicConfig(level=logging.INFO)    # 生产环境
```

**前端日志**：浏览器控制台查看

| 前缀 | 来源 |
|------|------|
| `[API]` | src/services/api.ts |
| `[STORE]` | src/stores/feeds.ts |

---

## 性能优化

### 前端优化

1. **路由懒加载**
```typescript
// src/router/index.ts
const HomeView = () => import('@/views/HomeView.vue')
```

2. **组件按需引入**
```typescript
import { defineAsyncComponent } from 'vue'
const HeavyComponent = defineAsyncComponent(() => import('./HeavyComponent.vue'))
```

3. **图片懒加载**
```vue
<img v-lazy="src" />
```

### 后端优化

1. **数据库索引**
```sql
CREATE INDEX idx_articles_feed_id ON articles(feed_id);
CREATE INDEX idx_articles_published_at ON articles(published_at);
```

2. **分页查询**
```python
# 默认每页 50 条，最大 100 条
limit: int = Query(50, ge=1, le=100)
```

3. **连接池**
```python
# backend/app/db/database.py
engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    pool_size=10,
    max_overflow=20
)
```

### RSS 解析优化

```python
# 限制解析条目数量
for entry in feed.entries[:50]:  # 最多 50 条
```

---

## 安全建议

### 生产环境

1. **CORS 配置**
```python
allow_origins=["https://your-domain.com"]  # 限制来源
```

2. **用户认证**（待实现）
- 添加 JWT 认证
- 订阅源与用户绑定

3. **输入验证**
```python
# 验证 URL 格式
from pydantic import BaseModel, HttpUrl

class FeedCreate(BaseModel):
    url: HttpUrl  # 自动验证 URL 格式
```

4. **速率限制**
```python
from fastapi import FastAPI, Request
from slowapi import Limiter

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
```

### 数据安全

1. **数据库备份**
```bash
# 备份
cp backend/rss.db backend/rss.db.backup

# 加密备份
gpg -c backend/rss.db.backup
```

2. **敏感信息**
- 不要提交 `.env` 文件
- 使用环境变量存储密钥

---

## 备份与恢复

### 数据库备份

```bash
# 方式1：直接复制
cp backend/rss.db "backup/rss_$(date +%Y%m%d).db"

# 方式2：SQLite dump
sqlite3 backend/rss.db ".dump" > "backup/rss_$(date +%Y%m%d).sql"
```

### 数据库恢复

```bash
# 方式1：从复制的文件
cp backup/rss_20260429.db backend/rss.db

# 方式2：从 SQL dump
sqlite3 backend/rss.db < backup/rss_20260429.sql
```

### 完整备份脚本

```bash
#!/bin/bash
# backup.sh

BACKUP_DIR="./backups"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# 备份数据库
cp backend/rss.db "$BACKUP_DIR/rss_$DATE.db"

# 备份配置文件
cp -r src-tauri/tauri.conf.json "$BACKUP_DIR/"

echo "Backup completed: $DATE"
```

---

## 监控

### 健康检查

```bash
curl http://localhost:8001/health
# 响应: {"status": "ok"}
```

### 性能指标

| 指标 | 阈值 | 说明 |
|------|------|------|
| API 响应时间 | < 500ms | 单次请求 |
| 订阅源解析 | < 30s | RSS 抓取超时 |
| 文章加载 | < 100ms | 本地 SQLite |

---

*最后更新：2026-04-29*
