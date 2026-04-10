export const API_BASE = import.meta.env.VITE_API_URL ?? ''

export const SUPPORTED_FILE_TYPES = [
  'text/plain',
  'application/pdf',
  'text/markdown',
  'application/json',
  'text/csv',
]

export const MAX_FILE_SIZE_MB = 50
