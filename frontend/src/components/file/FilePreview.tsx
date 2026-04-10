import type { FileRecord } from '@/types/common.types'

interface Props {
  file: FileRecord
}

export function FilePreview({ file }: Props) {
  return (
    <div className="bg-surface-secondary rounded-lg p-3 text-sm text-gray-300">
      <p className="font-medium">{file.filename}</p>
      <p className="text-xs text-gray-500 mt-0.5">{file.content_type}</p>
      {file.indexed && (
        <span className="inline-block mt-1 text-xs bg-accent/20 text-accent rounded px-1.5 py-0.5">
          Indexed for RAG
        </span>
      )}
    </div>
  )
}
