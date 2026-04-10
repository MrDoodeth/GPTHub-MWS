import { useState, useRef, useCallback } from 'react'
import { useChat } from '@/hooks/useChat'
import { useVoice } from '@/hooks/useVoice'
import { useFile } from '@/hooks/useFile'
import { useChatStore } from '@/stores/chat.store'
import { Button } from '@/components/common/Button'
import { formatBytes } from '@/utils/formatters'

export function MessageInput() {
  const [text, setText] = useState('')
  const fileInputRef = useRef<HTMLInputElement>(null)
  const { sendMessage, isStreaming } = useChat()
  const { attachedFiles, uploading, attach, detach, clear } = useFile()

  const handleTranscript = useCallback((transcript: string) => {
    setText((prev) => prev + (prev ? ' ' : '') + transcript)
  }, [])

  const { isRecording, startRecording, stopRecording } = useVoice(handleTranscript)

  const submit = async () => {
    if (!text.trim() && attachedFiles.length === 0) return
    const fileIds = attachedFiles.map((f) => f.id)
    await sendMessage(text.trim(), fileIds)
    setText('')
    clear()
  }

  const onKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      submit()
    }
  }

  const onFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) await attach(file)
    e.target.value = ''
  }

  return (
    <div className="border-t border-gray-700 p-4 bg-surface">
      {/* Attached files */}
      {attachedFiles.length > 0 && (
        <div className="flex flex-wrap gap-2 mb-2">
          {attachedFiles.map((f) => (
            <div key={f.id} className="flex items-center gap-1.5 bg-surface-tertiary rounded-lg px-2.5 py-1 text-xs text-gray-300">
              <span className="truncate max-w-[120px]">{f.filename}</span>
              <span className="text-gray-500">{formatBytes(f.size)}</span>
              <button onClick={() => detach(f.id)} className="text-gray-500 hover:text-red-400">✕</button>
            </div>
          ))}
        </div>
      )}

      <div className="flex items-end gap-2">
        {/* File attach */}
        <button
          onClick={() => fileInputRef.current?.click()}
          disabled={uploading}
          className="btn-ghost p-2 flex-shrink-0 text-gray-400 hover:text-gray-200"
          title="Attach file"
        >
          📎
        </button>
        <input ref={fileInputRef} type="file" className="hidden" onChange={onFileChange} />

        {/* Voice */}
        <button
          onMouseDown={startRecording}
          onMouseUp={stopRecording}
          onTouchStart={startRecording}
          onTouchEnd={stopRecording}
          className={`btn-ghost p-2 flex-shrink-0 ${isRecording ? 'text-red-400' : 'text-gray-400 hover:text-gray-200'}`}
          title="Hold to record voice"
        >
          🎤
        </button>

        {/* Text input */}
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={onKeyDown}
          placeholder="Message GPTHub… (Shift+Enter for newline)"
          rows={1}
          className="flex-1 input-base resize-none max-h-40 overflow-y-auto"
          style={{ height: 'auto' }}
          onInput={(e) => {
            const t = e.currentTarget
            t.style.height = 'auto'
            t.style.height = `${Math.min(t.scrollHeight, 160)}px`
          }}
        />

        {/* Send */}
        <Button
          onClick={submit}
          disabled={isStreaming || (!text.trim() && attachedFiles.length === 0)}
          className="flex-shrink-0"
          size="sm"
        >
          ↑
        </Button>
      </div>
    </div>
  )
}
