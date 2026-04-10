interface Props {
  urls: string[]
  onRemove: (url: string) => void
}

export function ImagePreview({ urls, onRemove }: Props) {
  if (urls.length === 0) return null
  return (
    <div className="flex flex-wrap gap-2 mb-2">
      {urls.map((url) => (
        <div key={url} className="relative group w-16 h-16">
          <img src={url} alt="attached" className="w-16 h-16 object-cover rounded-lg" />
          <button
            onClick={() => onRemove(url)}
            className="absolute -top-1 -right-1 hidden group-hover:flex w-5 h-5 bg-red-500 rounded-full items-center justify-center text-xs text-white"
          >
            ✕
          </button>
        </div>
      ))}
    </div>
  )
}
