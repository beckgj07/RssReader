import type { Feed, ArticleListResponse } from "@/types"

const API_BASE = "http://localhost:8000"

async function fetchJson<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch(url, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options?.headers,
    },
  })
  if (!response.ok) {
    const error = await response.text()
    throw new Error(`HTTP ${response.status}: ${error}`)
  }
  return response.json()
}

export const api = {
  feeds: {
    list: () => fetchJson<Feed[]>(`${API_BASE}/feeds/`),

    create: (url: string) =>
      fetchJson<Feed>(`${API_BASE}/feeds/`, {
        method: "POST",
        body: JSON.stringify({ url }),
      }),

    delete: (id: number) =>
      fetchJson<{ message: string }>(`${API_BASE}/feeds/${id}`, {
        method: "DELETE",
      }),

    refresh: (id: number) =>
      fetchJson<{ message: string }>(`${API_BASE}/feeds/${id}/refresh`, {
        method: "POST",
      }),
  },

  articles: {
    list: (params?: {
      feed_id?: number
      is_read?: boolean
      is_favorite?: boolean
      skip?: number
      limit?: number
    }) => {
      const query = new URLSearchParams()
      if (params?.feed_id !== undefined) query.set("feed_id", String(params.feed_id))
      if (params?.is_read !== undefined) query.set("is_read", String(params.is_read))
      if (params?.is_favorite !== undefined) query.set("is_favorite", String(params.is_favorite))
      if (params?.skip !== undefined) query.set("skip", String(params.skip))
      if (params?.limit !== undefined) query.set("limit", String(params.limit))
      return fetchJson<ArticleListResponse>(`${API_BASE}/articles/?${query}`)
    },

    update: (id: number, data: { is_read?: boolean; is_favorite?: boolean }) =>
      fetchJson<{ message: string }>(`${API_BASE}/articles/${id}`, {
        method: "PATCH",
        body: JSON.stringify(data),
      }),
  },
}
