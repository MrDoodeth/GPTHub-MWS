import { useEffect, useRef } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { useChatStore } from '@/stores/chat.store'
import { TypingIndicator } from '@/components/common/Loading'
import type { Message } from '@/types/chat.types'

function MessageBubble({ msg }: { msg: Message }) {
  const isUser = msg.role === 'user'
  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}>
      {!isUser && (
        <div className="w-7 h-7 rounded-full bg-accent flex items-center justify-center text-xs font-bold mr-2 flex-shrink-0 mt-1">
          AI
        </div>
      )}
      <div
        className={`max-w-[75%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
          isUser
            ? 'bg-accent text-white rounded-br-sm'
            : 'bg-surface-secondary text-gray-100 rounded-bl-sm'
        }`}
      >
        {isUser ? (
          <p className="whitespace-pre-wrap">{msg.content}</p>
        ) : (
          <div className="prose-dark">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{msg.content || '…'}</ReactMarkdown>
          </div>
        )}
        {msg.model && (
          <p className="text-xs mt-1 opacity-50">{msg.model}</p>
        )}
      </div>
    </div>
  )
}

export function MessageList() {
  const { messages, isStreaming } = useChatStore()
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  if (messages.length === 0) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center text-center px-4">
        <h2 className="text-2xl font-semibold text-gray-300 mb-2">GPTHub</h2>
        <p className="text-gray-500 text-sm max-w-xs">
          Your unified AI workspace. Send a message, attach a file, or use voice input to get started.
        </p>
      </div>
    )
  }

  return (
    <div className="flex-1 overflow-y-auto px-4 py-6">
      {messages.map((msg) => (
        <MessageBubble key={msg.id} msg={msg} />
      ))}
      {isStreaming && (
        <div className="flex justify-start mb-4">
          <div className="w-7 h-7 rounded-full bg-accent flex items-center justify-center text-xs font-bold mr-2 flex-shrink-0 mt-1">
            AI
          </div>
          <div className="bg-surface-secondary rounded-2xl rounded-bl-sm">
            <TypingIndicator />
          </div>
        </div>
      )}
      <div ref={bottomRef} />
    </div>
  )
}
