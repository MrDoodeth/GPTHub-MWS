import { useEffect } from 'react'
import { useMemoryStore } from '@/stores/memory.store'

export function useMemory() {
  const store = useMemoryStore()
  useEffect(() => {
    store.load()
  }, [])
  return store
}
