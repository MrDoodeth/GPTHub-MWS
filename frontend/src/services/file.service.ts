import api from './api'
import type { FileRecord } from '@/types/common.types'

export async function uploadFile(file: File): Promise<FileRecord> {
  const form = new FormData()
  form.append('file', file)
  const { data } = await api.post<FileRecord>('/files/upload', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

export async function listFiles(): Promise<FileRecord[]> {
  const { data } = await api.get<FileRecord[]>('/files/')
  return data
}

export async function deleteFile(fileId: string): Promise<void> {
  await api.delete(`/files/${fileId}`)
}
