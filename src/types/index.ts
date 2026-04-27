export interface Feed {
  id: number
  url: string
  title: string | null
  description: string | null
  icon_url: string | null
  category_id: number | null
  created_at: string | null
  updated_at?: string
}

export interface Article {
  id: number
  feed_id: number
  title: string | null
  url: string | null
  summary: string | null
  content: string | null
  author: string | null
  published_at: string | null
  is_read: boolean
  is_favorite: boolean
  created_at: string | null
  synced_at?: string
}

export interface Category {
  id: number
  name: string
  sort_order: number
}

export interface ArticleListResponse {
  items: Article[]
  total: number
  has_more: boolean
}
