<script setup lang="ts">
import { ref, onMounted, computed } from "vue"
import { useFeedStore } from "@/stores/feeds"
import type { Article } from "@/types"

const store = useFeedStore()

const showAddFeed = ref(false)
const newFeedUrl = ref("")
const addFeedError = ref<string | null>(null)
const addFeedLoading = ref(false)

const showFavorites = ref(false)
const selectedArticle = ref<Article | null>(null)
const refreshingFeedId = ref<number | null>(null)

const selectedFeedArticles = computed(() => {
  let articles = store.selectedFeedArticles
  if (showFavorites.value) {
    articles = articles.filter((a) => a.is_favorite)
  }
  return articles
})
const selectedFeedTitle = computed(() => {
  if (store.selectedFeedId === null) return "全部文章"
  const feed = store.feeds.find((f) => f.id === store.selectedFeedId)
  return feed?.title || "未知订阅源"
})

onMounted(() => {
  store.loadFeeds()
})

async function handleAddFeed() {
  if (!newFeedUrl.value.trim()) return

  addFeedLoading.value = true
  addFeedError.value = null
  try {
    await store.addFeed(newFeedUrl.value.trim())
    newFeedUrl.value = ""
    showAddFeed.value = false
  } catch (e) {
    addFeedError.value = e instanceof Error ? e.message : "添加订阅源失败"
  } finally {
    addFeedLoading.value = false
  }
}

function handleSelectFeed(id: number | null) {
  store.selectFeed(id)
}

function handleSelectArticle(article: Article) {
  selectedArticle.value = article
  if (article && !article.is_read) {
    store.toggleRead(article.id)
  }
}

function handleToggleFavorite(articleId: number) {
  store.toggleFavorite(articleId)
}

function handleShowFavorites(show: boolean) {
  showFavorites.value = show
}

async function handleRefreshFeed(feedId: number) {
  refreshingFeedId.value = feedId
  try {
    await store.refreshFeed(feedId)
  } catch (e) {
    console.error("刷新失败:", e)
  } finally {
    refreshingFeedId.value = null
  }
}

async function handleDeleteFeed(feedId: number) {
  if (!confirm("确定要删除这个订阅源吗？相关文章也会被删除。")) return
  try {
    await store.removeFeed(feedId)
  } catch (e) {
    console.error("删除失败:", e)
  }
}
</script>

<template>
  <div class="home">
    <!-- Sidebar - Feed List -->
    <aside class="sidebar">
      <div class="sidebar-header">
        <button class="btn-add-feed" @click="showAddFeed = true">添加订阅源</button>
      </div>
      <nav class="feed-list">
        <div
          v-for="feed in store.feeds"
          :key="feed.id"
          class="feed-item"
          :class="{ active: store.selectedFeedId === feed.id }"
          @click="handleSelectFeed(feed.id)"
        >
          <span class="feed-icon">{{ (feed.title || feed.url)[0]?.toUpperCase() }}</span>
          <span class="feed-title">{{ feed.title || feed.url }}</span>
          <div class="feed-actions" @click.stop>
            <button
              class="btn-icon"
              :class="{ spinning: refreshingFeedId === feed.id }"
              :disabled="refreshingFeedId === feed.id"
              @click="handleRefreshFeed(feed.id)"
              title="刷新"
            >
              🔄
            </button>
            <button
              class="btn-icon btn-delete"
              @click="handleDeleteFeed(feed.id)"
              title="删除"
            >
              🗑️
            </button>
          </div>
        </div>
        <div v-if="store.feeds.length === 0 && !store.loading" class="empty-state">
          暂无订阅源
        </div>
      </nav>
      <div class="sidebar-footer">
        <div
          class="feed-item"
          :class="{ active: store.selectedFeedId === null && !showFavorites }"
          @click="handleSelectFeed(null); handleShowFavorites(false)"
        >
          全部文章
        </div>
        <div
          class="feed-item"
          :class="{ active: showFavorites }"
          @click="handleShowFavorites(true)"
        >
          已收藏
        </div>
      </div>
    </aside>

    <!-- Article List -->
    <section class="article-list">
      <div class="article-list-header">
        <h2>{{ selectedFeedTitle }}</h2>
        <span v-if="store.loading" class="loading-indicator">加载中...</span>
      </div>
      <div class="articles">
        <div
          v-for="article in selectedFeedArticles"
          :key="article.id"
          class="article-item"
          :class="{ unread: !article.is_read, selected: selectedArticle?.id === article.id }"
          @click="handleSelectArticle(article)"
        >
          <div class="article-header">
            <div class="article-title">{{ article.title || "无标题" }}</div>
            <button
              class="btn-favorite"
              :class="{ active: article.is_favorite }"
              @click.stop="handleToggleFavorite(article.id)"
            >
              {{ article.is_favorite ? "★" : "☆" }}
            </button>
          </div>
          <div class="article-meta">
            <span class="article-author">{{ article.author || "未知作者" }}</span>
            <span class="article-time">{{ article.published_at || "" }}</span>
          </div>
          <div v-if="article.summary" class="article-summary">
            {{ article.summary.length > 100 ? article.summary.substring(0, 100) + "..." : article.summary }}
          </div>
        </div>
        <div v-if="selectedFeedArticles.length === 0 && !store.loading" class="empty-state">
          暂无文章
        </div>
      </div>
    </section>

    <!-- Article Detail -->
    <main class="article-detail">
      <div v-if="selectedArticle" class="detail-content">
        <div class="detail-header">
          <h1 class="detail-title">{{ selectedArticle.title || "无标题" }}</h1>
          <button
            class="btn-favorite btn-favorite-large"
            :class="{ active: selectedArticle.is_favorite }"
            @click="handleToggleFavorite(selectedArticle.id)"
          >
            {{ selectedArticle.is_favorite ? "★ 已收藏" : "☆ 收藏" }}
          </button>
        </div>
        <div class="detail-meta">
          <span class="detail-author">{{ selectedArticle.author || "未知作者" }}</span>
          <span class="detail-date">{{ selectedArticle.published_at || "" }}</span>
        </div>
        <div class="detail-body" v-html="selectedArticle.content || selectedArticle.summary || '无内容'"></div>
        <div v-if="selectedArticle.url" class="detail-footer">
          <a :href="selectedArticle.url" target="_blank" rel="noopener noreferrer" class="btn-original">
            查看原文
          </a>
        </div>
      </div>
      <div v-else class="detail-placeholder">
        <p>选择一个订阅源查看文章</p>
      </div>
    </main>

    <!-- Add Feed Modal -->
    <div v-if="showAddFeed" class="modal-overlay" @click.self="showAddFeed = false">
      <div class="modal">
        <h3>添加订阅源</h3>
        <input
          v-model="newFeedUrl"
          type="url"
          placeholder="输入 RSS URL，例如 https://example.com/feed.xml"
          @keyup.enter="handleAddFeed"
        />
        <div v-if="addFeedError" class="error-message">{{ addFeedError }}</div>
        <div class="modal-actions">
          <button class="btn-primary" :disabled="addFeedLoading" @click="handleAddFeed">
            {{ addFeedLoading ? "添加中..." : "添加" }}
          </button>
          <button class="btn-secondary" @click="showAddFeed = false">取消</button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.home {
  width: 100%;
  height: 100vh;
  display: flex;
  background-color: var(--color-surface-1);
  color: var(--color-text-primary);
}

/* Sidebar */
.sidebar {
  width: 240px;
  min-width: 240px;
  background-color: var(--color-surface-2);
  border-right: 1px solid var(--color-surface-3);
  display: flex;
  flex-direction: column;
}

.sidebar-header {
  padding: 16px;
}

.btn-add-feed {
  width: 100%;
  padding: 10px 16px;
  background: var(--color-accent-blue);
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: background-color 0.15s;
}

.btn-add-feed:hover {
  background: #2563eb;
}

.feed-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px;
}

.feed-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  margin-bottom: 4px;
  border-radius: 6px;
  cursor: pointer;
  transition: background-color 0.15s;
  font-size: 14px;
}

.feed-item:hover {
  background-color: var(--color-surface-3);
}

.feed-item.active {
  background-color: var(--color-surface-4);
}

.feed-icon {
  width: 28px;
  height: 28px;
  border-radius: 6px;
  background: var(--color-accent-blue);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 600;
  flex-shrink: 0;
}

.feed-title {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
}

.feed-actions {
  display: none;
  gap: 4px;
}

.feed-item:hover .feed-actions {
  display: flex;
}

.btn-icon {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 12px;
  padding: 2px 4px;
  border-radius: 4px;
  opacity: 0.6;
  transition: opacity 0.15s, background-color 0.15s;
}

.btn-icon:hover {
  opacity: 1;
  background-color: var(--color-surface-4);
}

.btn-icon:disabled {
  opacity: 0.3;
  cursor: not-allowed;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.btn-icon.spinning {
  animation: spin 1s linear infinite;
  opacity: 1;
}

.btn-delete:hover {
  color: #ef4444;
}

.sidebar-footer {
  padding: 8px;
  border-top: 1px solid var(--color-surface-3);
}

.sidebar-footer .feed-item {
  color: var(--color-text-secondary);
}

/* Article List */
.article-list {
  width: 340px;
  min-width: 340px;
  background-color: var(--color-surface-2);
  border-right: 1px solid var(--color-surface-3);
  display: flex;
  flex-direction: column;
}

.article-list-header {
  padding: 16px;
  border-bottom: 1px solid var(--color-surface-3);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.article-list-header h2 {
  font-size: 14px;
  font-weight: 600;
  color: var(--color-text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.loading-indicator {
  font-size: 12px;
  color: var(--color-text-muted);
}

.articles {
  flex: 1;
  overflow-y: auto;
}

.article-item {
  padding: 14px 16px;
  border-bottom: 1px solid var(--color-surface-3);
  cursor: pointer;
  transition: background-color 0.15s;
}

.article-item:hover {
  background-color: var(--color-surface-3);
}

.article-item.unread .article-title {
  font-weight: 600;
}

.article-item.selected {
  background-color: var(--color-surface-4);
  border-left: 3px solid var(--color-accent-blue);
}

.article-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 8px;
}

.article-title {
  font-size: 14px;
  margin-bottom: 6px;
  line-height: 1.4;
  color: var(--color-text-primary);
  flex: 1;
}

.btn-favorite {
  background: none;
  border: none;
  font-size: 16px;
  cursor: pointer;
  color: var(--color-text-muted);
  padding: 2px 4px;
  transition: color 0.15s;
}

.btn-favorite:hover {
  color: #f59e0b;
}

.btn-favorite.active {
  color: #f59e0b;
}

.article-meta {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: var(--color-text-muted);
  margin-bottom: 6px;
}

.article-summary {
  font-size: 12px;
  color: var(--color-text-secondary);
  line-height: 1.4;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* Article Detail */
.article-detail {
  flex: 1;
  background-color: var(--color-surface-1);
  overflow-y: auto;
}

.detail-placeholder {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--color-text-muted);
  font-size: 14px;
}

.detail-content {
  padding: 24px 32px;
  max-width: 800px;
}

.detail-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
  margin-bottom: 12px;
}

.detail-title {
  font-size: 22px;
  font-weight: 700;
  line-height: 1.3;
  color: var(--color-text-primary);
  flex: 1;
}

.btn-favorite-large {
  font-size: 14px;
  padding: 6px 12px;
  border-radius: 6px;
  background: var(--color-surface-2);
  border: 1px solid var(--color-surface-3);
}

.btn-favorite-large:hover {
  background: var(--color-surface-3);
}

.btn-favorite-large.active {
  color: #f59e0b;
  border-color: #f59e0b;
}

.detail-meta {
  display: flex;
  gap: 16px;
  font-size: 13px;
  color: var(--color-text-muted);
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid var(--color-surface-3);
}

.detail-body {
  font-size: 15px;
  line-height: 1.7;
  color: var(--color-text-primary);
}

.detail-body :deep(img) {
  max-width: 100%;
  width: 100%;
  height: auto;
  border-radius: 8px;
  margin: 16px 0;
  display: block;
}

.detail-body :deep(p) {
  margin-bottom: 16px;
  word-wrap: break-word;
  overflow-wrap: break-word;
}

.detail-body :deep(a) {
  color: var(--color-accent-blue);
  text-decoration: none;
}

.detail-body :deep(a:hover) {
  text-decoration: underline;
}

.detail-body :deep(h1),
.detail-body :deep(h2),
.detail-body :deep(h3) {
  margin: 24px 0 12px 0;
  font-weight: 600;
}

.detail-body :deep(pre) {
  background: var(--color-surface-2);
  padding: 16px;
  border-radius: 8px;
  overflow-x: auto;
  margin: 16px 0;
}

.detail-body :deep(code) {
  font-family: 'Fira Code', monospace;
  font-size: 13px;
}

.detail-body :deep(blockquote) {
  border-left: 3px solid var(--color-accent-blue);
  margin: 16px 0;
  padding-left: 16px;
  color: var(--color-text-secondary);
}

.detail-footer {
  margin-top: 24px;
  padding-top: 16px;
  border-top: 1px solid var(--color-surface-3);
}

.btn-original {
  display: inline-block;
  padding: 10px 20px;
  background: var(--color-accent-blue);
  color: white;
  text-decoration: none;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  transition: background-color 0.15s;
}

.btn-original:hover {
  background: #2563eb;
}

/* Empty State */
.empty-state {
  padding: 20px;
  text-align: center;
  color: var(--color-text-muted);
  font-size: 13px;
}

/* Modal */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal {
  background: var(--color-surface-2);
  padding: 24px;
  border-radius: 12px;
  width: 420px;
  border: 1px solid var(--color-surface-3);
}

.modal h3 {
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 16px;
  color: var(--color-text-primary);
}

.modal input {
  width: 100%;
  padding: 12px 14px;
  background: var(--color-surface-1);
  border: 1px solid var(--color-surface-3);
  border-radius: 8px;
  color: var(--color-text-primary);
  font-size: 14px;
  margin-bottom: 12px;
}

.modal input:focus {
  outline: none;
  border-color: var(--color-accent-blue);
}

.modal input::placeholder {
  color: var(--color-text-muted);
}

.error-message {
  color: #ef4444;
  font-size: 13px;
  margin-bottom: 12px;
}

.modal-actions {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
}

.btn-primary {
  padding: 10px 20px;
  background: var(--color-accent-blue);
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: background-color 0.15s;
}

.btn-primary:hover:not(:disabled) {
  background: #2563eb;
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-secondary {
  padding: 10px 20px;
  background: var(--color-surface-3);
  color: var(--color-text-primary);
  border: none;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: background-color 0.15s;
}

.btn-secondary:hover {
  background: var(--color-surface-4);
}
</style>
