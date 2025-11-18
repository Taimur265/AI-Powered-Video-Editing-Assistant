import { create } from 'zustand'

interface Clip {
  id: string
  source_id: string
  source_filename: string
  start_time: number
  duration: number
  in_point: number
  out_point: number
  effects: any[]
  transitions: any
}

interface Track {
  id: string
  type: 'video' | 'audio'
  clips: Clip[]
}

interface Timeline {
  id: string
  name: string
  tracks: Track[]
  duration: number
  fps: number
}

interface Suggestion {
  id: string
  suggestion_type: string
  timeline_position: number
  details: any
  reasoning: string
  confidence_score: number
  status: string
}

interface EditorState {
  projectId: string | null
  timeline: Timeline | null
  selectedClipId: string | null
  playheadPosition: number
  zoom: number
  isPlaying: boolean
  suggestions: Suggestion[]

  setProjectId: (id: string) => void
  setTimeline: (timeline: Timeline) => void
  selectClip: (clipId: string | null) => void
  setPlayheadPosition: (position: number) => void
  setZoom: (zoom: number) => void
  setIsPlaying: (isPlaying: boolean) => void
  setSuggestions: (suggestions: Suggestion[]) => void
  updateClip: (clipId: string, updates: Partial<Clip>) => void
  deleteClip: (clipId: string) => void
}

export const useEditorStore = create<EditorState>((set) => ({
  projectId: null,
  timeline: null,
  selectedClipId: null,
  playheadPosition: 0,
  zoom: 1,
  isPlaying: false,
  suggestions: [],

  setProjectId: (id) => set({ projectId: id }),

  setTimeline: (timeline) => set({ timeline }),

  selectClip: (clipId) => set({ selectedClipId: clipId }),

  setPlayheadPosition: (position) => set({ playheadPosition: position }),

  setZoom: (zoom) => set({ zoom: Math.max(0.1, Math.min(10, zoom)) }),

  setIsPlaying: (isPlaying) => set({ isPlaying }),

  setSuggestions: (suggestions) => set({ suggestions }),

  updateClip: (clipId, updates) => set((state) => {
    if (!state.timeline) return state

    const newTimeline = { ...state.timeline }
    newTimeline.tracks = newTimeline.tracks.map(track => ({
      ...track,
      clips: track.clips.map(clip =>
        clip.id === clipId ? { ...clip, ...updates } : clip
      )
    }))

    return { timeline: newTimeline }
  }),

  deleteClip: (clipId) => set((state) => {
    if (!state.timeline) return state

    const newTimeline = { ...state.timeline }
    newTimeline.tracks = newTimeline.tracks.map(track => ({
      ...track,
      clips: track.clips.filter(clip => clip.id !== clipId)
    }))

    return { timeline: newTimeline, selectedClipId: null }
  }),
}))
