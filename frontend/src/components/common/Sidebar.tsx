import { useEffect } from 'react'
import { useChatStore } from '@/stores/chat.store'
import { useAuthStore } from '@/stores/auth.store'
import { Button } from './Button'
import { formatDate } from '@/utils/formatters'

export function Sidebar() {
  const { chats, activeChatId, loadChats, selectChat, deleteChat, newChat } = useChatStore()
  const { logout } = useAuthStore()

  useEffect(() => {
    loadChats()
  }, [])

  return (
    <aside className="w-64 flex-shrink-0 flex flex-col bg-surface h-full border-r border-gray-700">
      {/* Header */}
      <div className="p-3 border-b border-gray-700">
        <Button
          variant="ghost"
          className="w-full justify-center border border-gray-600 hover:border-gray-500"
          onClick={newChat}
        >
          + New chat
        </Button>
      </div>

      {/* Chat list */}
      <nav className="flex-1 overflow-y-auto p-2 space-y-0.5">
        {chats.length === 0 && (
          <p className="text-gray-500 text-xs text-center py-4">No chats yet</p>
        )}
        {chats.map((chat) => (
          <div
            key={chat.id}
            className={`group flex items-center justify-between rounded-lg px-3 py-2 cursor-pointer transition-colors ${
              activeChatId === chat.id
                ? 'bg-surface-tertiary text-white'
                : 'text-gray-300 hover:bg-surface-secondary'
            }`}
            onClick={() => selectChat(chat.id)}
          >
            <span className="text-sm truncate flex-1">{chat.title}</span>
            <button
              className="hidden group-hover:block text-gray-500 hover:text-red-400 ml-1 text-xs"
              onClick={(e) => {
                e.stopPropagation()
                deleteChat(chat.id)
              }}
            >
              ✕
            </button>
          </div>
        ))}
      </nav>

      {/* Footer */}
      <div className="p-3 border-t border-gray-700">
        <Button variant="ghost" size="sm" className="w-full justify-center" onClick={logout}>
          Sign out
        </Button>
      </div>
    </aside>
  )
}
