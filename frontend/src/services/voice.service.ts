import api from './api'

export async function transcribeAudio(blob: Blob): Promise<string> {
  const form = new FormData()
  form.append('file', blob, 'audio.webm')
  const { data } = await api.post<{ text: string }>('/voice/transcribe', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data.text
}

export async function synthesizeSpeech(text: string): Promise<ArrayBuffer> {
  const { data } = await api.post<ArrayBuffer>(
    '/voice/synthesize',
    { text },
    { responseType: 'arraybuffer' },
  )
  return data
}
