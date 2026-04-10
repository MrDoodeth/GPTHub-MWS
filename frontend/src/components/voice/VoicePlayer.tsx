import { useRef } from 'react'

interface Props {
  audioBuffer?: ArrayBuffer | null
}

export function VoicePlayer({ audioBuffer }: Props) {
  const audioRef = useRef<HTMLAudioElement>(null)

  const play = () => {
    if (!audioBuffer || !audioRef.current) return
    const blob = new Blob([audioBuffer], { type: 'audio/mpeg' })
    audioRef.current.src = URL.createObjectURL(blob)
    audioRef.current.play()
  }

  if (!audioBuffer) return null

  return (
    <div>
      <audio ref={audioRef} hidden />
      <button onClick={play} className="btn-ghost text-sm">▶ Play response</button>
    </div>
  )
}
