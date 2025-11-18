import { Outlet, Link, useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import {
  HomeIcon,
  FolderIcon,
  ArrowRightOnRectangleIcon,
} from '@heroicons/react/24/outline'

export default function Layout() {
  const { user, logout } = useAuthStore()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <div className="min-h-screen bg-editor-bg">
      {/* Sidebar */}
      <aside className="fixed left-0 top-0 h-full w-16 bg-editor-surface flex flex-col items-center py-4 border-r border-editor-accent">
        <div className="text-2xl font-bold text-primary-500 mb-8">V</div>

        <nav className="flex-1 flex flex-col gap-2">
          <Link
            to="/"
            className="p-3 rounded-lg hover:bg-editor-accent transition-colors"
            title="Dashboard"
          >
            <HomeIcon className="w-6 h-6" />
          </Link>
          <Link
            to="/projects"
            className="p-3 rounded-lg hover:bg-editor-accent transition-colors"
            title="Projects"
          >
            <FolderIcon className="w-6 h-6" />
          </Link>
        </nav>

        <button
          onClick={handleLogout}
          className="p-3 rounded-lg hover:bg-editor-accent transition-colors text-red-400"
          title="Logout"
        >
          <ArrowRightOnRectangleIcon className="w-6 h-6" />
        </button>
      </aside>

      {/* Main content */}
      <main className="ml-16 min-h-screen">
        <Outlet />
      </main>
    </div>
  )
}
