<script setup lang="ts">
import { ref } from 'vue'

// Mock data for the 3-panel layout
const feeds = ref([
  { id: 1, name: 'Hacker News', unread: 12 },
  { id: 2, name: 'TechCrunch', unread: 5 },
  { id: 3, name: 'Reddit r/programming', unread: 8 },
])

const articles = ref([
  { id: 1, title: 'New AI Model Achieves State-of-the-Art Results', feed: 'Hacker News', time: '2h ago', unread: true },
  { id: 2, title: 'Startup Raises $100M for Decentralized Social Network', feed: 'TechCrunch', time: '4h ago', unread: true },
  { id: 3, title: 'The Future of Web Development in 2026', feed: 'Reddit r/programming', time: '6h ago', unread: false },
])

const selectedArticle = ref<typeof articles.value[0] | null>(null)

const selectArticle = (article: typeof articles.value[0]) => {
  selectedArticle.value = article
  article.unread = false
}

const selectFeed = (feed: typeof feeds.value[0]) => {
  console.log('Selected feed:', feed.name)
}
</script>

<template>
  <div class="home">
    <!-- Sidebar - Feed List -->
    <aside class="sidebar">
      <div class="sidebar-header">
        <h2>Feeds</h2>
      </div>
      <nav class="feed-list">
        <button
          v-for="feed in feeds"
          :key="feed.id"
          class="feed-item"
          :class="{ active: feed.unread > 0 }"
          @click="selectFeed(feed)"
        >
          <span class="feed-name">{{ feed.name }}</span>
          <span v-if="feed.unread" class="feed-badge">{{ feed.unread }}</span>
        </button>
      </nav>
    </aside>

    <!-- Article List -->
    <section class="article-list">
      <div class="article-list-header">
        <h2>Articles</h2>
      </div>
      <div class="articles">
        <button
          v-for="article in articles"
          :key="article.id"
          class="article-item"
          :class="{ unread: article.unread, selected: selectedArticle?.id === article.id }"
          @click="selectArticle(article)"
        >
          <div class="article-title">{{ article.title }}</div>
          <div class="article-meta">
            <span class="article-feed">{{ article.feed }}</span>
            <span class="article-time">{{ article.time }}</span>
          </div>
        </button>
      </div>
    </section>

    <!-- Article Detail -->
    <main class="article-detail">
      <template v-if="selectedArticle">
        <article class="detail-content">
          <h1 class="detail-title">{{ selectedArticle.title }}</h1>
          <div class="detail-meta">
            <span>{{ selectedArticle.feed }}</span>
            <span>{{ selectedArticle.time }}</span>
          </div>
          <div class="detail-body">
            <p>Article content would be displayed here. This is a placeholder for the article detail view.</p>
          </div>
        </article>
      </template>
      <template v-else>
        <div class="detail-placeholder">
          <p>Select an article to read</p>
        </div>
      </template>
    </main>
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
  width: 220px;
  min-width: 220px;
  background-color: var(--color-surface-2);
  border-right: 1px solid var(--color-surface-3);
  display: flex;
  flex-direction: column;
}

.sidebar-header {
  padding: 20px 16px;
  border-bottom: 1px solid var(--color-surface-3);
}

.sidebar-header h2 {
  font-size: 14px;
  font-weight: 600;
  color: var(--color-text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.feed-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px;
}

.feed-item {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 12px;
  margin-bottom: 4px;
  background: transparent;
  border: none;
  border-radius: 6px;
  color: var(--color-text-primary);
  font-size: 14px;
  cursor: pointer;
  transition: background-color 0.15s;
  text-align: left;
}

.feed-item:hover {
  background-color: var(--color-surface-3);
}

.feed-item.active {
  background-color: var(--color-surface-3);
}

.feed-badge {
  background-color: var(--color-accent-blue);
  color: white;
  font-size: 11px;
  font-weight: 600;
  padding: 2px 6px;
  border-radius: 10px;
}

/* Article List */
.article-list {
  width: 320px;
  min-width: 320px;
  background-color: var(--color-surface-2);
  border-right: 1px solid var(--color-surface-3);
  display: flex;
  flex-direction: column;
}

.article-list-header {
  padding: 20px 16px;
  border-bottom: 1px solid var(--color-surface-3);
}

.article-list-header h2 {
  font-size: 14px;
  font-weight: 600;
  color: var(--color-text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.articles {
  flex: 1;
  overflow-y: auto;
}

.article-item {
  width: 100%;
  padding: 14px 16px;
  background: transparent;
  border: none;
  border-bottom: 1px solid var(--color-surface-3);
  color: var(--color-text-primary);
  cursor: pointer;
  transition: background-color 0.15s;
  text-align: left;
}

.article-item:hover {
  background-color: var(--color-surface-3);
}

.article-item.selected {
  background-color: var(--color-surface-3);
  border-left: 3px solid var(--color-accent-blue);
}

.article-item.unread .article-title {
  font-weight: 600;
}

.article-title {
  font-size: 14px;
  margin-bottom: 6px;
  line-height: 1.4;
}

.article-meta {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: var(--color-text-muted);
}

/* Article Detail */
.article-detail {
  flex: 1;
  background-color: var(--color-surface-1);
  overflow-y: auto;
}

.detail-content {
  max-width: 720px;
  margin: 0 auto;
  padding: 40px 24px;
}

.detail-title {
  font-size: 28px;
  font-weight: 700;
  margin-bottom: 16px;
  line-height: 1.3;
}

.detail-meta {
  display: flex;
  gap: 16px;
  color: var(--color-text-muted);
  font-size: 14px;
  margin-bottom: 24px;
  padding-bottom: 24px;
  border-bottom: 1px solid var(--color-surface-3);
}

.detail-body {
  font-size: 16px;
  line-height: 1.7;
  color: var(--color-text-primary);
}

.detail-placeholder {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--color-text-muted);
}
</style>
