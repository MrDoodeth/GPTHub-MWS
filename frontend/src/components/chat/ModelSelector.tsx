import { useEffect, useState } from 'react'
import { useChatStore } from '@/stores/chat.store'
import api from '@/services/api'
import type { ModelInfo } from '@/types/common.types'

const FALLBACK_MODELS: ModelInfo[] = [
  { id: 'mistral-nemo-instruct-2407', name: 'Mistral Nemo', type: 'text' },
  { id: 'llava', name: 'LLaVA (Vision)', type: 'vlm' },
]

export function ModelSelector() {
  const [models, setModels] = useState<ModelInfo[]>(FALLBACK_MODELS)
  const { selectedModel, setSelectedModel } = useChatStore()

  useEffect(() => {
    api.get<ModelInfo[]>('/models/').then((r) => setModels(r.data)).catch(() => {})
  }, [])

  return (
    <select
      value={selectedModel ?? ''}
      onChange={(e) => setSelectedModel(e.target.value || null)}
      className="bg-surface-tertiary border border-gray-600 rounded-lg px-2 py-1 text-sm text-gray-200
                 focus:outline-none focus:border-accent"
    >
      <option value="">Auto (smart routing)</option>
      {models.map((m) => (
        <option key={m.id} value={m.id}>{m.name}</option>
      ))}
    </select>
  )
}
