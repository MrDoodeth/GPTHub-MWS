import { formatBytes } from '@/utils/formatters'
import type { FileRecord } from '@/types/common.types'

interface Props {
  files: FileRecord[]
  onRemove?: (id: string) => void
}

export function FileList({ files, onRemove }: Props) {
  if (files.length === 0) return null
  return (
    <div className="flex flex-wrap gap-2">
      {files.map((f) => (
        <div key={f.id} className="flex items-center gap-1.5 bg-surface-tertiary rounded-lg px-2.5 py-1 text-xs text-gray-300">
          <span className="truncate max-w-[120px]">{f.filename}</span>
          <span className="text-gray-500">{formatBytes(f.size)}</span>
          {onRemove && (
            <button onClick={() => onRemove(f.id)} className="text-gray-500 hover:text-red-400">✕</button>
          )}
        </div>
      ))}
    </div>
  )
}
