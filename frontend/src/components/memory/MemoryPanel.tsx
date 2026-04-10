import { useState } from 'react'
import { useMemory } from '@/hooks/useMemory'
import { Button } from '@/components/common/Button'

export function MemoryPanel() {
  const { items, add, remove } = useMemory()
  const [newFact, setNewFact] = useState('')
  const [open, setOpen] = useState(false)

  const submit = async () => {
    if (!newFact.trim()) return
    await add(newFact.trim())
    setNewFact('')
  }

  return (
    <div className="border-l border-gray-700 bg-surface flex flex-col w-64 flex-shrink-0">
      <button
        onClick={() => setOpen((v) => !v)}
        className="flex items-center justify-between px-4 py-3 text-sm font-medium text-gray-300 hover:bg-surface-secondary border-b border-gray-700"
      >
        <span>🧠 Memory ({items.length})</span>
        <span>{open ? '▲' : '▼'}</span>
      </button>

      {open && (
        <div className="flex-1 overflow-y-auto p-3 space-y-2">
          {items.length === 0 && (
            <p className="text-gray-500 text-xs text-center py-2">No memories yet</p>
          )}
          {items.map((m) => (
            <div key={m.id} className="group flex items-start gap-2 bg-surface-secondary rounded-lg p-2">
              <p className="text-xs text-gray-300 flex-1 leading-relaxed">{m.content}</p>
              <button
                onClick={() => remove(m.id)}
                className="hidden group-hover:block text-gray-500 hover:text-red-400 text-xs flex-shrink-0"
              >
                ✕
              </button>
            </div>
          ))}

          <div className="flex gap-1 mt-3">
            <input
              value={newFact}
              onChange={(e) => setNewFact(e.target.value)}
              placeholder="Add a fact…"
              className="input-base text-xs flex-1 py-1"
              onKeyDown={(e) => e.key === 'Enter' && submit()}
            />
            <Button size="sm" onClick={submit}>+</Button>
          </div>
        </div>
      )}
    </div>
  )
}
