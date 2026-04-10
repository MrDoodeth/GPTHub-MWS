export interface Message {
  id: string
  role: 'user' | 'assistant' | 'system'
  content: string
  model?: string
  created_at?: string
}

export interface Chat {
  id: string
  title: string
  updated_at: string
}

export interface ChatRequest {
  chat_id?: string
  message: string
  model?: string
  file_ids?: string[]
  image_urls?: string[]
}

export interface ChatResponse {
  chat_id: string
  message_id: string
  content: string
  model: string
}
