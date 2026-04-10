import { ModelSelector } from './ModelSelector'
import { MessageList } from './MessageList'
import { MessageInput } from './MessageInput'

export function ChatWindow() {
  return (
    <div className="flex-1 flex flex-col h-full overflow-hidden">
      {/* Top bar */}
      <header className="flex items-center justify-between px-4 py-2 border-b border-gray-700 bg-surface flex-shrink-0">
        <span className="text-sm text-gray-400">Model:</span>
        <ModelSelector />
      </header>

      {/* Messages */}
      <MessageList />

      {/* Input */}
      <MessageInput />
    </div>
  )
}
