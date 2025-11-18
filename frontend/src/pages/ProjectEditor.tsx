import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import {
  getProject,
  getFootage,
  getTimelines,
  getSuggestions,
  generateRoughCut,
  uploadFootage,
  createExport,
} from '../services/api'
import { useEditorStore } from '../store/editorStore'
import VideoPreview from '../components/VideoPreview'
import Timeline from '../components/Timeline'
import SuggestionsPanel from '../components/SuggestionsPanel'
import FootageUploader from '../components/FootageUploader'
import {
  PlayIcon,
  PauseIcon,
  ScissorsIcon,
  ArrowDownTrayIcon,
  SparklesIcon,
} from '@heroicons/react/24/outline'

export default function ProjectEditor() {
  const { projectId } = useParams<{ projectId: string }>()
  const queryClient = useQueryClient()
  const [showUploader, setShowUploader] = useState(false)
  const [showExportModal, setShowExportModal] = useState(false)

  const {
    setProjectId,
    setTimeline,
    setSuggestions,
    isPlaying,
    setIsPlaying,
  } = useEditorStore()

  // Fetch project data
  const { data: project } = useQuery({
    queryKey: ['project', projectId],
    queryFn: () => getProject(projectId!),
    enabled: !!projectId,
  })

  const { data: footage, isLoading: footageLoading } = useQuery({
    queryKey: ['footage', projectId],
    queryFn: () => getFootage(projectId!),
    enabled: !!projectId,
  })

  const { data: timelines } = useQuery({
    queryKey: ['timelines', projectId],
    queryFn: () => getTimelines(projectId!),
    enabled: !!projectId,
  })

  const { data: suggestionsData } = useQuery({
    queryKey: ['suggestions', projectId],
    queryFn: () => getSuggestions(projectId!),
    enabled: !!projectId,
  })

  // Set project ID in store
  useEffect(() => {
    if (projectId) {
      setProjectId(projectId)
    }
  }, [projectId, setProjectId])

  // Set timeline in store
  useEffect(() => {
    if (timelines?.data?.length > 0) {
      const latestTimeline = timelines.data[0]
      setTimeline({
        id: latestTimeline.id,
        name: latestTimeline.name || 'Timeline',
        tracks: latestTimeline.timeline_data?.tracks || [],
        duration: latestTimeline.total_duration || 0,
        fps: latestTimeline.timeline_data?.fps || 30,
      })
    }
  }, [timelines, setTimeline])

  // Set suggestions in store
  useEffect(() => {
    if (suggestionsData?.data) {
      setSuggestions(suggestionsData.data)
    }
  }, [suggestionsData, setSuggestions])

  // Upload mutation
  const uploadMutation = useMutation({
    mutationFn: (file: File) => uploadFootage(projectId!, file),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['footage', projectId] })
      setShowUploader(false)
      toast.success('Footage uploaded and analysis started')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Upload failed')
    },
  })

  // Generate rough cut mutation
  const roughCutMutation = useMutation({
    mutationFn: () => generateRoughCut(projectId!, {
      remove_silences: true,
      remove_filler_words: true,
      select_best_takes: true,
      pacing: 'medium',
    }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['timelines', projectId] })
      queryClient.invalidateQueries({ queryKey: ['suggestions', projectId] })
      toast.success('Rough cut generated')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to generate rough cut')
    },
  })

  // Export mutation
  const exportMutation = useMutation({
    mutationFn: (format: string) => createExport({
      project_id: projectId,
      timeline_id: timelines?.data?.[0]?.id,
      export_format: format,
      settings: {},
    }),
    onSuccess: () => {
      setShowExportModal(false)
      toast.success('Export started')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Export failed')
    },
  })

  return (
    <div className="h-screen flex flex-col">
      {/* Header */}
      <header className="h-14 bg-editor-surface border-b border-editor-accent flex items-center justify-between px-4">
        <div className="flex items-center gap-4">
          <h1 className="font-semibold">{project?.data?.name || 'Loading...'}</h1>
          <span className="text-sm text-gray-400">
            {project?.data?.status}
          </span>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={() => setShowUploader(true)}
            className="px-3 py-1.5 text-sm bg-editor-accent hover:bg-opacity-80 rounded transition-colors"
          >
            Upload Footage
          </button>

          <button
            onClick={() => roughCutMutation.mutate()}
            disabled={roughCutMutation.isPending || !footage?.data?.length}
            className="flex items-center gap-2 px-3 py-1.5 text-sm bg-primary-600 hover:bg-primary-700 rounded transition-colors disabled:opacity-50"
          >
            <SparklesIcon className="w-4 h-4" />
            {roughCutMutation.isPending ? 'Generating...' : 'Auto Rough Cut'}
          </button>

          <button
            onClick={() => setShowExportModal(true)}
            disabled={!timelines?.data?.length}
            className="flex items-center gap-2 px-3 py-1.5 text-sm bg-green-600 hover:bg-green-700 rounded transition-colors disabled:opacity-50"
          >
            <ArrowDownTrayIcon className="w-4 h-4" />
            Export
          </button>
        </div>
      </header>

      {/* Main content */}
      <div className="flex-1 flex overflow-hidden">
        {/* Left panel - Video preview */}
        <div className="w-2/3 flex flex-col">
          <div className="flex-1 p-4">
            <VideoPreview footage={footage?.data || []} />
          </div>

          {/* Playback controls */}
          <div className="h-12 bg-editor-surface border-t border-editor-accent flex items-center justify-center gap-4">
            <button
              onClick={() => setIsPlaying(!isPlaying)}
              className="p-2 hover:bg-editor-accent rounded transition-colors"
            >
              {isPlaying ? (
                <PauseIcon className="w-5 h-5" />
              ) : (
                <PlayIcon className="w-5 h-5" />
              )}
            </button>
          </div>
        </div>

        {/* Right panel - Suggestions */}
        <div className="w-1/3 border-l border-editor-accent overflow-y-auto">
          <SuggestionsPanel />
        </div>
      </div>

      {/* Timeline */}
      <div className="h-64 border-t border-editor-accent">
        <Timeline />
      </div>

      {/* Upload Modal */}
      {showUploader && (
        <FootageUploader
          onUpload={(file) => uploadMutation.mutate(file)}
          onClose={() => setShowUploader(false)}
          isUploading={uploadMutation.isPending}
        />
      )}

      {/* Export Modal */}
      {showExportModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="bg-editor-surface p-6 rounded-lg w-full max-w-md">
            <h2 className="text-xl font-semibold mb-4">Export Project</h2>
            <div className="space-y-3">
              {[
                { format: 'mp4', label: 'MP4 Video', desc: 'Standard video file' },
                { format: 'premiere_xml', label: 'Premiere Pro XML', desc: 'Import into Premiere' },
                { format: 'davinci_xml', label: 'DaVinci Resolve XML', desc: 'Import into DaVinci' },
                { format: 'fcpxml', label: 'Final Cut Pro XML', desc: 'Import into FCP' },
              ].map((option) => (
                <button
                  key={option.format}
                  onClick={() => exportMutation.mutate(option.format)}
                  disabled={exportMutation.isPending}
                  className="w-full p-4 text-left bg-editor-accent hover:bg-opacity-80 rounded-lg transition-colors disabled:opacity-50"
                >
                  <div className="font-medium">{option.label}</div>
                  <div className="text-sm text-gray-400">{option.desc}</div>
                </button>
              ))}
            </div>
            <button
              onClick={() => setShowExportModal(false)}
              className="mt-4 w-full py-2 text-gray-400 hover:text-white transition-colors"
            >
              Cancel
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
