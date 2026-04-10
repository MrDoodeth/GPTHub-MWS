import api from './api'
import type { MemoryItem } from '@/types/common.types'

export async function listMemories(): Promise<MemoryItem[]> {
  const { data } = await api.get<MemoryItem[]>('/memory/')
  return data
}

export async function createMemory(content: string, category = 'fact'): Promise<MemoryItem> {
  const { data } = await api.post<MemoryItem>('/memory/', { content, category })
  return data
}

export async function deleteMemory(id: string): Promise<void> {
  await api.delete(`/memory/${id}`)
}
