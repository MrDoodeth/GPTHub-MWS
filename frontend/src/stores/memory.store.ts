import { create } from 'zustand'
import type { MemoryItem } from '@/types/common.types'
import { listMemories, deleteMemory, createMemory } from '@/services/memory.service'

interface MemoryState {
  items: MemoryItem[]
  load: () => Promise<void>
  add: (content: string, category?: string) => Promise<void>
  remove: (id: string) => Promise<void>
}

export const useMemoryStore = create<MemoryState>((set) => ({
  items: [],

  load: async () => {
    const items = await listMemories()
    set({ items })
  },

  add: async (content, category = 'fact') => {
    const item = await createMemory(content, category)
    set((s) => ({ items: [item, ...s.items] }))
  },

  remove: async (id) => {
    await deleteMemory(id)
    set((s) => ({ items: s.items.filter((m) => m.id !== id) }))
  },
}))
