import { useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { useEditorStore } from '../store/editorStore'
import { updateSuggestion } from '../services/api'
import {
  CheckIcon,
  XMarkIcon,
  LightBulbIcon,
  FilmIcon,
  ScissorsIcon,
  MusicalNoteIcon,
} from '@heroicons/react/24/outline'

export default function SuggestionsPanel() {
  const { projectId, suggestions, setSuggestions, setPlayheadPosition } = useEditorStore()
  const queryClient = useQueryClient()

  const updateMutation = useMutation({
    mutationFn: ({ suggestionId, feedback }: { suggestionId: string; feedback: any }) =>
      updateSuggestion(projectId!, suggestionId, feedback),
    onSuccess: (_, { suggestionId, feedback }) => {
      // Update local state
      setSuggestions(
        suggestions.map(s =>
          s.id === suggestionId ? { ...s, status: feedback.status } : s
        )
      )
      toast.success(feedback.status === 'accepted' ? 'Suggestion accepted' : 'Suggestion rejected')
    },
  })

  const getSuggestionIcon = (type: string) => {
    switch (type) {
      case 'cut':
        return <ScissorsIcon className="w-5 h-5" />
      case 'broll':
        return <FilmIcon className="w-5 h-5" />
      case 'transition':
        return <LightBulbIcon className="w-5 h-5" />
      default:
        return <LightBulbIcon className="w-5 h-5" />
    }
  }

  const getSuggestionColor = (type: string) => {
    switch (type) {
      case 'cut':
        return 'text-red-400'
      case 'broll':
        return 'text-blue-400'
      case 'transition':
        return 'text-purple-400'
      default:
        return 'text-yellow-400'
    }
  }

  const pendingSuggestions = suggestions.filter(s => s.status === 'pending')

  return (
    <div className="p-4">
      <h2 className="text-lg font-semibold mb-4">
        Edit Suggestions
        {pendingSuggestions.length > 0 && (
          <span className="ml-2 text-sm text-gray-400">
            ({pendingSuggestions.length} pending)
          </span>
        )}
      </h2>

      {suggestions.length === 0 ? (
        <div className="text-center py-8 text-gray-400">
          <LightBulbIcon className="w-12 h-12 mx-auto mb-3 opacity-50" />
          <p>No suggestions yet</p>
          <p className="text-sm mt-1">Generate a rough cut to get AI suggestions</p>
        </div>
      ) : (
        <div className="space-y-3">
          {suggestions.map((suggestion) => (
            <div
              key={suggestion.id}
              className={`suggestion-card ${
                suggestion.status !== 'pending' ? 'opacity-50' : ''
              }`}
              onClick={() => setPlayheadPosition(suggestion.timeline_position)}
            >
              <div className="flex items-start gap-3">
                <div className={getSuggestionColor(suggestion.suggestion_type)}>
                  {getSuggestionIcon(suggestion.suggestion_type)}
                </div>
                <div className="flex-1">
                  <div className="flex items-center justify-between mb-1">
                    <span className="font-medium capitalize">
                      {suggestion.suggestion_type.replace('_', ' ')}
                    </span>
                    <span className="text-xs text-gray-500">
                      {Math.floor(suggestion.timeline_position)}s
                    </span>
                  </div>
                  <p className="text-sm text-gray-400 mb-2">
                    {suggestion.reasoning}
                  </p>
                  <div className="flex items-center justify-between">
                    <span className="text-xs text-gray-500">
                      {Math.round(suggestion.confidence_score * 100)}% confidence
                    </span>
                    {suggestion.status === 'pending' && (
                      <div className="flex items-center gap-1">
                        <button
                          onClick={(e) => {
                            e.stopPropagation()
                            updateMutation.mutate({
                              suggestionId: suggestion.id,
                              feedback: { status: 'accepted' },
                            })
                          }}
                          className="p-1.5 hover:bg-green-500/20 rounded text-green-400 transition-colors"
                          title="Accept"
                        >
                          <CheckIcon className="w-4 h-4" />
                        </button>
                        <button
                          onClick={(e) => {
                            e.stopPropagation()
                            updateMutation.mutate({
                              suggestionId: suggestion.id,
                              feedback: { status: 'rejected' },
                            })
                          }}
                          className="p-1.5 hover:bg-red-500/20 rounded text-red-400 transition-colors"
                          title="Reject"
                        >
                          <XMarkIcon className="w-4 h-4" />
                        </button>
                      </div>
                    )}
                    {suggestion.status !== 'pending' && (
                      <span className={`text-xs ${
                        suggestion.status === 'accepted' ? 'text-green-400' : 'text-red-400'
                      }`}>
                        {suggestion.status}
                      </span>
                    )}
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
