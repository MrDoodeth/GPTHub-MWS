export interface FileRecord {
  id: string
  filename: string
  content_type: string
  size: number
  indexed: boolean
}

export interface MemoryItem {
  id: string
  content: string
  category: string
  created_at: string
}

export interface ModelInfo {
  id: string
  name: string
  type: string
}

export interface SearchResult {
  title: string
  url: string
  snippet: string
}
