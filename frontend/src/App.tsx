import { useAuthStore } from '@/stores/auth.store'
import { AuthForm } from '@/components/common/AuthForm'
import { Sidebar } from '@/components/common/Sidebar'
import { ChatWindow } from '@/components/chat/ChatWindow'
import { MemoryPanel } from '@/components/memory/MemoryPanel'

export default function App() {
  const { isAuthenticated } = useAuthStore()

  if (!isAuthenticated) {
    return <AuthForm />
  }

  return (
    <div className="flex h-screen overflow-hidden bg-surface">
      <Sidebar />
      <ChatWindow />
      <MemoryPanel />
    </div>
  )
}
