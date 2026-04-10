import { useRef } from 'react'
import { uploadFile } from '@/services/file.service'
import type { FileRecord } from '@/types/common.types'

interface Props {
  onUploaded: (file: FileRecord) => void
}

export function FileUploader({ onUploaded }: Props) {
  const inputRef = useRef<HTMLInputElement>(null)

  const onChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    const record = await uploadFile(file)
    onUploaded(record)
    e.target.value = ''
  }

  return (
    <>
      <button onClick={() => inputRef.current?.click()} className="btn-ghost text-sm">
        📎 Attach file
      </button>
      <input ref={inputRef} type="file" className="hidden" onChange={onChange} />
    </>
  )
}
