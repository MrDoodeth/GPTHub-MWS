// Simple animated bars shown while recording
interface Props {
  isActive: boolean
}

export function VoiceVisualizer({ isActive }: Props) {
  if (!isActive) return null
  return (
    <div className="flex items-center gap-0.5 h-5">
      {Array.from({ length: 5 }).map((_, i) => (
        <span
          key={i}
          className="w-1 bg-red-400 rounded-full animate-pulse"
          style={{
            height: `${40 + Math.random() * 60}%`,
            animationDelay: `${i * 0.1}s`,
          }}
        />
      ))}
    </div>
  )
}
