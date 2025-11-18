import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { getProjects } from '../services/api'
import { useAuthStore } from '../store/authStore'
import {
  FolderPlusIcon,
  ClockIcon,
  FilmIcon,
} from '@heroicons/react/24/outline'

export default function Dashboard() {
  const user = useAuthStore((state) => state.user)

  const { data: projectsData, isLoading } = useQuery({
    queryKey: ['projects'],
    queryFn: () => getProjects(1, 5),
  })

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">
          Welcome back{user?.full_name ? `, ${user.full_name}` : ''}
        </h1>
        <p className="text-gray-400">
          Let's create something amazing today.
        </p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
        <div className="bg-editor-surface p-6 rounded-lg">
          <div className="flex items-center gap-3 mb-2">
            <FolderPlusIcon className="w-5 h-5 text-primary-500" />
            <span className="text-gray-400">Projects Used</span>
          </div>
          <div className="text-2xl font-bold">
            {user?.projects_used || 0} / {user?.monthly_project_limit || 3}
          </div>
        </div>

        <div className="bg-editor-surface p-6 rounded-lg">
          <div className="flex items-center gap-3 mb-2">
            <FilmIcon className="w-5 h-5 text-green-500" />
            <span className="text-gray-400">Exports Used</span>
          </div>
          <div className="text-2xl font-bold">
            {user?.exports_used || 0} / {user?.monthly_export_limit || 5}
          </div>
        </div>

        <div className="bg-editor-surface p-6 rounded-lg">
          <div className="flex items-center gap-3 mb-2">
            <ClockIcon className="w-5 h-5 text-yellow-500" />
            <span className="text-gray-400">Subscription</span>
          </div>
          <div className="text-2xl font-bold capitalize">
            {user?.subscription_tier || 'Free'}
          </div>
        </div>
      </div>

      {/* Recent Projects */}
      <div className="bg-editor-surface rounded-lg p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold">Recent Projects</h2>
          <Link
            to="/projects"
            className="text-primary-500 hover:underline text-sm"
          >
            View all
          </Link>
        </div>

        {isLoading ? (
          <div className="text-center py-8 text-gray-400">Loading...</div>
        ) : projectsData?.data?.projects?.length === 0 ? (
          <div className="text-center py-8">
            <p className="text-gray-400 mb-4">No projects yet</p>
            <Link
              to="/projects"
              className="inline-flex items-center gap-2 px-4 py-2 bg-primary-600 hover:bg-primary-700 rounded-lg transition-colors"
            >
              <FolderPlusIcon className="w-5 h-5" />
              Create your first project
            </Link>
          </div>
        ) : (
          <div className="space-y-3">
            {projectsData?.data?.projects?.map((project: any) => (
              <Link
                key={project.id}
                to={`/project/${project.id}`}
                className="block p-4 bg-editor-accent rounded-lg hover:bg-opacity-80 transition-colors"
              >
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-medium">{project.name}</h3>
                    <p className="text-sm text-gray-400">
                      {project.description || 'No description'}
                    </p>
                  </div>
                  <span className={`
                    px-2 py-1 text-xs rounded-full
                    ${project.status === 'completed' ? 'bg-green-500/20 text-green-400' :
                      project.status === 'processing' ? 'bg-yellow-500/20 text-yellow-400' :
                      'bg-gray-500/20 text-gray-400'}
                  `}>
                    {project.status}
                  </span>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
