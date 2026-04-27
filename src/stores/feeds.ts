import { defineStore } from "pinia"
import { ref, computed } from "vue"
import type { Feed, Article } from "@/types"
import { api } from "@/services/api"
import * as localDb from "@/services/localDb"
import * as syncService from "@/services/sync"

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
      // Load from localDb first for offline-first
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
      }
      // Then sync with API in background
      try {
        // Push local changes first, then pull server changes
        const { pulled } = await syncService.full()
        // Reload feeds list after sync
        const apiFeedsData = await api.feeds.list()
        feeds.value = apiFeedsData
        // Merge server changes with local articles
        // Update existing articles by ID, keep local articles not in pull, add new articles
        const serverArticleIds = new Set(pulled.articles.map(a => a.id))
        const mergedArticles = articles.value.map(localArticle => {
          const serverArticle = pulled.articles.find(a => a.id === localArticle.id)
          return serverArticle || localArticle
        })
        const newArticles = pulled.articles.filter(a => !serverArticleIds.has(a.id))
        articles.value = [...mergedArticles, ...newArticles]
        // Persist to localDb
        for (const feed of apiFeedsData) {
          await localDb.saveFeed({
            url: feed.url,
            title: feed.title,
            description: feed.description,
            icon_url: feed.icon_url,
            category_id: feed.category_id,
          })
        }
        for (const article of articles.value) {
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
        // If API fails but we have local data, just use local data
        if (feeds.value.length === 0) {
          throw apiError
        }
        console.warn("API sync failed, using local data:", apiError)
      }
    } catch (e) {
      error.value = e instanceof Error ? e.message : "Failed to load feeds"
      console.error("Failed to load feeds:", e)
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
      error.value = e instanceof Error ? e.message : "Failed to add feed"
      console.error("Failed to add feed:", e)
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
      error.value = e instanceof Error ? e.message : "Failed to remove feed"
      console.error("Failed to remove feed:", e)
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
        console.error("Failed to persist read state to local DB:", e)
      })
      try {
        await api.articles.update(id, { is_read: newValue })
      } catch (e) {
        // Revert on error
        article.is_read = !newValue
        console.error("Failed to toggle read:", e)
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
        console.error("Failed to persist favorite state to local DB:", e)
      })
      try {
        await api.articles.update(id, { is_favorite: newValue })
      } catch (e) {
        // Revert on error
        article.is_favorite = !newValue
        console.error("Failed to toggle favorite:", e)
      }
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
    toggleRead,
    toggleFavorite,
    selectFeed,
  }
})
