/**
 * Local SQLite database service via Tauri SQL plugin.
 * Provides offline-first data access for feeds and articles.
 */
import Database from "@tauri-apps/plugin-sql"

export interface LocalFeed {
  id?: number
  url: string
  title: string | null
  description: string | null
  icon_url: string | null
  category_id: number | null
  created_at?: string
  updated_at?: string | null
}

export interface LocalArticle {
  id?: number
  feed_id: number
  title: string | null
  url: string | null
  summary: string | null
  author: string | null
  published_at: string | null
  is_read: number // 0 or 1, stored as INTEGER in SQLite
  is_favorite: number // 0 or 1, stored as INTEGER in SQLite
  created_at?: string
}

let db: Database | null = null

async function getDb(): Promise<Database> {
  if (!db) {
    db = await Database.load("sqlite:rssreader.db")
  }
  return db
}

// ============================================================================
// Feed operations
// ============================================================================

export async function getFeeds(): Promise<LocalFeed[]> {
  const database = await getDb()
  return database.select<LocalFeed[]>("SELECT * FROM feeds ORDER BY created_at DESC")
}

export async function saveFeed(feed: LocalFeed): Promise<number> {
  const database = await getDb()
  if (feed.id !== undefined) {
    await database.execute(
      `UPDATE feeds SET url = ?, title = ?, description = ?, icon_url = ?, category_id = ?, updated_at = datetime('now') WHERE id = ?`,
      [feed.url, feed.title, feed.description, feed.icon_url, feed.category_id, feed.id]
    )
    return feed.id
  } else {
    const result = await database.execute(
      `INSERT INTO feeds (url, title, description, icon_url, category_id) VALUES (?, ?, ?, ?, ?)`,
      [feed.url, feed.title, feed.description, feed.icon_url, feed.category_id]
    )
    return result.lastInsertId as number
  }
}

// ============================================================================
// Article operations
// ============================================================================

export async function getArticles(feedId?: number): Promise<LocalArticle[]> {
  const database = await getDb()
  if (feedId !== undefined) {
    return database.select<LocalArticle[]>(
      "SELECT * FROM articles WHERE feed_id = ? ORDER BY published_at DESC",
      [feedId]
    )
  }
  return database.select<LocalArticle[]>("SELECT * FROM articles ORDER BY published_at DESC")
}

export async function saveArticle(article: LocalArticle): Promise<number> {
  const database = await getDb()
  if (article.id !== undefined) {
    await database.execute(
      `UPDATE articles SET feed_id = ?, title = ?, url = ?, summary = ?, author = ?, published_at = ?, is_read = ?, is_favorite = ? WHERE id = ?`,
      [article.feed_id, article.title, article.url, article.summary, article.author, article.published_at, article.is_read, article.is_favorite, article.id]
    )
    return article.id
  } else {
    const result = await database.execute(
      `INSERT INTO articles (feed_id, title, url, summary, author, published_at, is_read, is_favorite) VALUES (?, ?, ?, ?, ?, ?, ?, ?)`,
      [article.feed_id, article.title, article.url, article.summary, article.author, article.published_at, article.is_read ?? 0, article.is_favorite ?? 0]
    )
    return result.lastInsertId as number
  }
}

export async function updateArticleRead(id: number, isRead: boolean): Promise<void> {
  const database = await getDb()
  await database.execute("UPDATE articles SET is_read = ? WHERE id = ?", [isRead ? 1 : 0, id])
}

export async function updateArticleFavorite(id: number, isFavorite: boolean): Promise<void> {
  const database = await getDb()
  await database.execute("UPDATE articles SET is_favorite = ? WHERE id = ?", [isFavorite ? 1 : 0, id])
}

export async function deleteFeed(id: number): Promise<void> {
  const database = await getDb()
  await database.execute("DELETE FROM feeds WHERE id = ?", [id])
}

export async function deleteArticle(id: number): Promise<void> {
  const database = await getDb()
  await database.execute("DELETE FROM articles WHERE id = ?", [id])
}

export async function deleteArticlesByFeed(feedId: number): Promise<void> {
  const database = await getDb()
  await database.execute("DELETE FROM articles WHERE feed_id = ?", [feedId])
}
