import { useCallback } from 'react'
import { useChatStore } from '@/stores/chat.store'
import { streamMessage } from '@/services/chat.service'
import type { Message } from '@/types/chat.types'

export function useChat() {
  const store = useChatStore()

  const sendMessage = useCallback(
    async (text: string, fileIds: string[] = [], imageUrls: string[] = []) => {
      if (!text.trim()) return

      // Optimistically add user message
      const userMsg: Message = {
        id: crypto.randomUUID(),
        role: 'user',
        content: text,
      }
      store.appendMessage(userMsg)

      // Placeholder for streaming assistant response
      const assistantMsg: Message = {
        id: crypto.randomUUID(),
        role: 'assistant',
        content: '',
      }
      store.appendMessage(assistantMsg)
      store.setStreaming(true)

      await streamMessage(
        {
          chat_id: store.activeChatId ?? undefined,
          message: text,
          model: store.selectedModel ?? undefined,
          file_ids: fileIds,
          image_urls: imageUrls,
        },
        (chunk) => {
          if (chunk.chat_id && !store.activeChatId) {
            store.setActiveChatId(chunk.chat_id)
          }
          if (chunk.content) {
            store.appendToLastAssistant(chunk.content)
          }
        },
        () => {
          store.setStreaming(false)
          store.loadChats() // refresh sidebar
        },
      )
    },
    [store],
  )

  return { sendMessage, isStreaming: store.isStreaming }
}
