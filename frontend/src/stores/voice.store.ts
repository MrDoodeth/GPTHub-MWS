import { create } from 'zustand'

interface VoiceState {
  isRecording: boolean
  transcript: string
  setRecording: (v: boolean) => void
  setTranscript: (t: string) => void
  clearTranscript: () => void
}

export const useVoiceStore = create<VoiceState>((set) => ({
  isRecording: false,
  transcript: '',
  setRecording: (v) => set({ isRecording: v }),
  setTranscript: (t) => set({ transcript: t }),
  clearTranscript: () => set({ transcript: '' }),
}))
