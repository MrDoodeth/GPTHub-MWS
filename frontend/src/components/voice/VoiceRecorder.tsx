// VoiceRecorder UI is embedded in MessageInput via useVoice hook.
// This component is a standalone version for use in other contexts.
import { useVoice } from '@/hooks/useVoice'

interface Props {
  onTranscript: (text: string) => void
}

export function VoiceRecorder({ onTranscript }: Props) {
  const { isRecording, startRecording, stopRecording } = useVoice(onTranscript)

  return (
    <button
      onMouseDown={startRecording}
      onMouseUp={stopRecording}
      className={`w-12 h-12 rounded-full flex items-center justify-center text-xl transition-colors ${
        isRecording ? 'bg-red-500 animate-pulse' : 'bg-surface-tertiary hover:bg-gray-600'
      }`}
      title={isRecording ? 'Recording… release to stop' : 'Hold to record'}
    >
      🎤
    </button>
  )
}
