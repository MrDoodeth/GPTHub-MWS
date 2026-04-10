import api from './api'

export async function generateImage(prompt: string): Promise<string> {
  const { data } = await api.post<{ url: string }>('/images/generate', { prompt })
  return data.url
}
