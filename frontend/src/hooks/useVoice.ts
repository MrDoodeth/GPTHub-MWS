import { useRef, useCallback } from 'react'
import { useVoiceStore } from '@/stores/voice.store'
import { transcribeAudio } from '@/services/voice.service'

export function useVoice(onTranscript: (text: string) => void) {
  const mediaRecorder = useRef<MediaRecorder | null>(null)
  const chunks = useRef<Blob[]>([])
  const store = useVoiceStore()

  const startRecording = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      mediaRecorder.current = new MediaRecorder(stream)
      chunks.current = []

      mediaRecorder.current.ondataavailable = (e) => {
        if (e.data.size > 0) chunks.current.push(e.data)
      }

      mediaRecorder.current.onstop = async () => {
        const blob = new Blob(chunks.current, { type: 'audio/webm' })
        try {
          const text = await transcribeAudio(blob)
          store.setTranscript(text)
          onTranscript(text)
        } catch {
          // STT failed — user can type manually
        }
        stream.getTracks().forEach((t) => t.stop())
      }

      mediaRecorder.current.start()
      store.setRecording(true)
    } catch (err) {
      console.error('Microphone access denied', err)
    }
  }, [store, onTranscript])

  const stopRecording = useCallback(() => {
    mediaRecorder.current?.stop()
    store.setRecording(false)
  }, [store])

  return {
    isRecording: store.isRecording,
    startRecording,
    stopRecording,
  }
}
