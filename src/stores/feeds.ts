import { defineStore } from "pinia"
import { ref, computed } from "vue"
import type { Feed, Article } from "@/types"
import { api } from "@/services/api"
import * as localDb from "@/services/localDb"

// 日志工具
const logger = {
  info: (message: string, data?: unknown) => console.log(`[STORE] ${message}`, data ?? ""),
  warn: (message: string, data?: unknown) => console.warn(`[STORE WARN] ${message}`, data ?? ""),
  error: (message: string, error?: unknown) => console.error(`[STORE ERROR] ${message}`, error ?? ""),
}

export const useFeedStore = defineStore("feeds", () => {
  const feeds = ref<Feed[]>([])
  const articles = ref<Article[]>([])
  const selectedFeedId = ref<number | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  const selectedFeedArticles = computed(() => {
    if (selectedFeedId.value === null) return articles.value
    return articles.value.filter((a) => a.feed_id === selectedFeedId.value)
  })

  async function loadFeeds() {
    loading.value = true
    error.value = null
    try {
      // Load from API first (backend is source of truth)
      try {
        const apiFeedsData = await api.feeds.list()
        feeds.value = apiFeedsData
        logger.info(`从后端加载 ${apiFeedsData.length} 个订阅源`)

        // Load articles for all feeds
        const allArticles: Article[] = []
        for (const feed of apiFeedsData) {
          try {
            const articlesData = await api.articles.list({ feed_id: feed.id, limit: 100 })
            allArticles.push(...articlesData.items)
          } catch (e) {
            logger.warn(`加载订阅源 ${feed.id} 的文章失败`, e)
          }
        }
        articles.value = allArticles
        logger.info(`共加载 ${allArticles.length} 篇文章`)

        // Persist to localDb for offline
        for (const feed of apiFeedsData) {
          await localDb.saveFeed({
            url: feed.url,
            title: feed.title,
            description: feed.description,
            icon_url: feed.icon_url,
            category_id: feed.category_id,
          })
        }
        for (const article of allArticles) {
          await localDb.saveArticle({
            id: article.id,
            feed_id: article.feed_id,
            title: article.title,
            url: article.url,
            summary: article.summary,
            author: article.author,
            published_at: article.published_at,
            is_read: article.is_read ? 1 : 0,
            is_favorite: article.is_favorite ? 1 : 0,
          })
        }
      } catch (apiError) {
        logger.warn("API 请求失败，尝试使用本地数据", apiError)
        // Fallback to localDb if API fails
        const [localFeeds, localArticles] = await Promise.all([
          localDb.getFeeds(),
          localDb.getArticles(),
        ])
        if (localFeeds.length > 0) {
          feeds.value = localFeeds.map(f => ({
            id: f.id!,
            url: f.url,
            title: f.title || "",
            description: f.description,
            icon_url: f.icon_url,
            category_id: f.category_id,
            created_at: f.created_at || null,
            updated_at: f.updated_at ?? undefined,
          }))
          articles.value = localArticles.map(a => ({
            id: a.id!,
            feed_id: a.feed_id,
            title: a.title || "",
            url: a.url || "",
            summary: a.summary,
            content: null,
            author: a.author,
            published_at: a.published_at,
            is_read: Boolean(a.is_read),
            is_favorite: Boolean(a.is_favorite),
            created_at: a.created_at || null,
            synced_at: undefined,
          }))
        } else {
          throw apiError
        }
      }
    } catch (e) {
      error.value = e instanceof Error ? e.message : "加载订阅源失败"
      logger.error("加载订阅源异常", e)
    } finally {
      loading.value = false
    }
  }

  async function addFeed(url: string) {
    loading.value = true
    error.value = null
    try {
      const feed = await api.feeds.create(url)
      feeds.value.unshift(feed)
      // Persist to localDb
      await localDb.saveFeed({
        url: feed.url,
        title: feed.title,
        description: feed.description,
        icon_url: feed.icon_url,
        category_id: feed.category_id,
      })
      // Load articles for the new feed
      const articlesData = await api.articles.list({ feed_id: feed.id, limit: 100 })
      articles.value = [...articles.value, ...articlesData.items]
      // Persist articles to localDb
      for (const article of articlesData.items) {
        await localDb.saveArticle({
          feed_id: article.feed_id,
          title: article.title,
          url: article.url,
          summary: article.summary,
          author: article.author,
          published_at: article.published_at,
          is_read: article.is_read ? 1 : 0,
          is_favorite: article.is_favorite ? 1 : 0,
        })
      }
    } catch (e) {
      error.value = e instanceof Error ? e.message : "添加订阅源失败"
      logger.error("添加订阅源异常", e)
      throw e
    } finally {
      loading.value = false
    }
  }

  async function removeFeed(id: number) {
    loading.value = true
    error.value = null
    try {
      await api.feeds.delete(id)
      feeds.value = feeds.value.filter((f) => f.id !== id)
      articles.value = articles.value.filter((a) => a.feed_id !== id)
      if (selectedFeedId.value === id) {
        selectedFeedId.value = null
      }
      // Remove from localDb
      await localDb.deleteArticlesByFeed(id)
      await localDb.deleteFeed(id)
    } catch (e) {
      error.value = e instanceof Error ? e.message : "删除订阅源失败"
      logger.error("删除订阅源异常", e)
      throw e
    } finally {
      loading.value = false
    }
  }

  async function toggleRead(id: number) {
    const article = articles.value.find((a) => a.id === id)
    if (article) {
      const newValue = !article.is_read
      // Optimistic update
      article.is_read = newValue
      // Persist to local DB immediately for offline-first
      localDb.updateArticleRead(id, newValue).catch((e) => {
        logger.error("保存已读状态到本地数据库失败", e)
      })
      try {
        await api.articles.update(id, { is_read: newValue })
      } catch (e) {
        // Revert on error
        article.is_read = !newValue
        logger.error("更新已读状态失败", e)
      }
    }
  }

  async function toggleFavorite(id: number) {
    const article = articles.value.find((a) => a.id === id)
    if (article) {
      const newValue = !article.is_favorite
      // Optimistic update
      article.is_favorite = newValue
      // Persist to local DB immediately for offline-first
      localDb.updateArticleFavorite(id, newValue).catch((e) => {
        logger.error("保存收藏状态到本地数据库失败", e)
      })
      try {
        await api.articles.update(id, { is_favorite: newValue })
      } catch (e) {
        // Revert on error
        article.is_favorite = !newValue
        logger.error("更新收藏状态失败", e)
      }
    }
  }

  async function refreshFeed(id: number) {
    loading.value = true
    error.value = null
    try {
      await api.feeds.refresh(id)
      // Reload articles for this feed
      const articlesData = await api.articles.list({ feed_id: id, limit: 100 })
      // Remove old articles for this feed and add new ones
      articles.value = articles.value.filter((a) => a.feed_id !== id)
      articles.value = [...articles.value, ...articlesData.items]
      logger.info(`刷新订阅源 ${id} 成功，获取 ${articlesData.items.length} 篇文章`)
    } catch (e) {
      error.value = e instanceof Error ? e.message : "刷新订阅源失败"
      logger.error("刷新订阅源异常", e)
      throw e
    } finally {
      loading.value = false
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
    error,
    loadFeeds,
    addFeed,
    removeFeed,
    refreshFeed,
    toggleRead,
    toggleFavorite,
    selectFeed,
  }
})
