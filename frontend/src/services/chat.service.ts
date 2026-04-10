import api from './api'
import type { Chat, ChatRequest, ChatResponse, Message } from '@/types/chat.types'

export async function listChats(): Promise<Chat[]> {
  const { data } = await api.get<Chat[]>('/chat/')
  return data
}

export async function getMessages(chatId: string): Promise<Message[]> {
  const { data } = await api.get<Message[]>(`/chat/${chatId}/messages`)
  return data
}

export async function sendMessage(body: ChatRequest): Promise<ChatResponse> {
  const { data } = await api.post<ChatResponse>('/chat/', body)
  return data
}

export async function deleteChat(chatId: string): Promise<void> {
  await api.delete(`/chat/${chatId}`)
}

/**
 * Stream a chat response via SSE.
 * Calls onChunk for every parsed JSON chunk, onDone when stream ends.
 */
export async function streamMessage(
  body: ChatRequest,
  onChunk: (chunk: { content?: string; chat_id?: string; model?: string; error?: string }) => void,
  onDone: () => void,
): Promise<void> {
  const token = localStorage.getItem('access_token')
  const baseUrl = import.meta.env.VITE_API_URL ?? ''

  const response = await fetch(`${baseUrl}/api/v1/chat/stream`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: token ? `Bearer ${token}` : '',
    },
    body: JSON.stringify(body),
  })

  const reader = response.body?.getReader()
  if (!reader) {
    onDone()
    return
  }

  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop() ?? ''

    for (const line of lines) {
      if (line.startsWith('data: ')) {
        const raw = line.slice(6).trim()
        if (raw === '[DONE]') {
          onDone()
          return
        }
        try {
          const parsed = JSON.parse(raw)
          onChunk(parsed)
        } catch {
          // skip malformed line
        }
      }
    }
  }

  onDone()
}
