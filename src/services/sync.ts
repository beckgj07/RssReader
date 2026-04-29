/**
 * Sync service for cross-device synchronization.
 * Handles pulling changes from server and pushing local changes.
 */
import * as localDb from "@/services/localDb"
import type { Article } from "@/types"

const LAST_SYNC_KEY = "last_sync_timestamp"

// 日志工具
const logger = {
  info: (message: string, data?: unknown) => console.log(`[SYNC] ${message}`, data ?? ""),
  error: (message: string, error?: unknown) => console.error(`[SYNC ERROR] ${message}`, error ?? ""),
}

export interface ArticleChange {
  id: number
  is_read?: boolean
  is_favorite?: boolean
}

export interface PullResult {
  articles: Article[]
  sync_timestamp: string
}

export interface PushResult {
  applied: number
}

/**
 * Get the last sync timestamp from local storage.
 */
export function getLastSync(): string | null {
  return localStorage.getItem(LAST_SYNC_KEY)
}

/**
 * Save the last sync timestamp to local storage.
 */
export function saveLastSync(timestamp: string): void {
  localStorage.setItem(LAST_SYNC_KEY, timestamp)
}

/**
 * Pull server changes since last sync.
 * Fetches articles modified on server and updates local DB.
 */
export async function pull(): Promise<PullResult> {
  const lastSync = getLastSync()
  logger.info(`开始拉取同步，last_sync=${lastSync ?? "无"}`)

  // Fetch changes from server
  const response = await fetch(
    `http://localhost:8000/api/sync/pull${lastSync ? `?last_sync=${encodeURIComponent(lastSync)}` : ""}`
  )

  if (!response.ok) {
    const errorMsg = `拉取失败: HTTP ${response.status}`
    logger.error(errorMsg)
    throw new Error("拉取服务器变更失败，请检查网络连接")
  }

  const data: PullResult = await response.json()
  logger.info(`成功拉取 ${data.articles.length} 篇文章`)

  // Update local DB with server changes
  for (const article of data.articles) {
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

  // Update last sync timestamp
  saveLastSync(data.sync_timestamp)

  return data
}

/**
 * Push local changes to server.
 * Takes a list of article changes (id, is_read, is_favorite).
 */
export async function push(changes: ArticleChange[]): Promise<PushResult> {
  if (changes.length === 0) {
    return { applied: 0 }
  }

  const response = await fetch("http://localhost:8000/api/sync/push", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ changes }),
  })

  if (!response.ok) {
    const errorMsg = `推送失败: HTTP ${response.status}`
    logger.error(errorMsg)
    throw new Error("推送本地变更失败，请检查网络连接")
  }

  return response.json()
}

/**
 * Full sync: push local changes first, then pull server changes.
 * This ensures local changes are reflected before fetching updates.
 */
export async function full(): Promise<{ pushed: PushResult; pulled: PullResult }> {
  // Get local changes that haven't been pushed
  const localArticles = await localDb.getArticles()
  const changes: ArticleChange[] = localArticles
    .filter((a) => a.id !== undefined)
    .map((a) => ({
      id: a.id!,
      is_read: Boolean(a.is_read),
      is_favorite: Boolean(a.is_favorite),
    }))

  // Push changes first
  const pushed = await push(changes)

  // Then pull server changes
  const pulled = await pull()

  return { pushed, pulled }
}
