import { useState, useCallback } from 'react'
import { uploadFile, deleteFile } from '@/services/file.service'
import type { FileRecord } from '@/types/common.types'

export function useFile() {
  const [attachedFiles, setAttachedFiles] = useState<FileRecord[]>([])
  const [uploading, setUploading] = useState(false)

  const attach = useCallback(async (file: File) => {
    setUploading(true)
    try {
      const record = await uploadFile(file)
      setAttachedFiles((prev) => [...prev, record])
      return record
    } finally {
      setUploading(false)
    }
  }, [])

  const detach = useCallback(async (fileId: string) => {
    await deleteFile(fileId)
    setAttachedFiles((prev) => prev.filter((f) => f.id !== fileId))
  }, [])

  const clear = useCallback(() => setAttachedFiles([]), [])

  return { attachedFiles, uploading, attach, detach, clear }
}
