import { useRef } from 'react'
import { useImageStore } from '@/stores/image.store'

export function ImageUploader() {
  const inputRef = useRef<HTMLInputElement>(null)
  const { addImage } = useImageStore()

  const onChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    const url = URL.createObjectURL(file)
    addImage(url)
    e.target.value = ''
  }

  return (
    <>
      <button onClick={() => inputRef.current?.click()} className="btn-ghost text-sm">
        🖼 Image
      </button>
      <input ref={inputRef} type="file" accept="image/*" className="hidden" onChange={onChange} />
    </>
  )
}
