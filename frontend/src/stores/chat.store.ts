import { create } from 'zustand'
import type { Chat, Message } from '@/types/chat.types'
import { listChats, getMessages, deleteChat } from '@/services/chat.service'

interface ChatState {
  chats: Chat[]
  activeChatId: string | null
  messages: Message[]
  isStreaming: boolean
  selectedModel: string | null

  loadChats: () => Promise<void>
  selectChat: (chatId: string) => Promise<void>
  setActiveChatId: (id: string | null) => void
  appendMessage: (msg: Message) => void
  appendToLastAssistant: (content: string) => void
  setStreaming: (v: boolean) => void
  setSelectedModel: (model: string | null) => void
  deleteChat: (chatId: string) => Promise<void>
  newChat: () => void
}

export const useChatStore = create<ChatState>((set, get) => ({
  chats: [],
  activeChatId: null,
  messages: [],
  isStreaming: false,
  selectedModel: null,

  loadChats: async () => {
    const chats = await listChats()
    set({ chats })
  },

  selectChat: async (chatId) => {
    const messages = await getMessages(chatId)
    set({ activeChatId: chatId, messages })
  },

  setActiveChatId: (id) => set({ activeChatId: id }),

  appendMessage: (msg) => set((s) => ({ messages: [...s.messages, msg] })),

  appendToLastAssistant: (content) =>
    set((s) => {
      const msgs = [...s.messages]
      const last = msgs[msgs.length - 1]
      if (last?.role === 'assistant') {
        msgs[msgs.length - 1] = { ...last, content: last.content + content }
      }
      return { messages: msgs }
    }),

  setStreaming: (v) => set({ isStreaming: v }),

  setSelectedModel: (model) => set({ selectedModel: model }),

  deleteChat: async (chatId) => {
    await deleteChat(chatId)
    set((s) => ({
      chats: s.chats.filter((c) => c.id !== chatId),
      activeChatId: s.activeChatId === chatId ? null : s.activeChatId,
      messages: s.activeChatId === chatId ? [] : s.messages,
    }))
  },

  newChat: () => set({ activeChatId: null, messages: [] }),
}))
