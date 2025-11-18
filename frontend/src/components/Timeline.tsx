import { useRef, useState, useEffect } from 'react'
import { useEditorStore } from '../store/editorStore'
import clsx from 'clsx'

export default function Timeline() {
  const timelineRef = useRef<HTMLDivElement>(null)
  const [isDragging, setIsDragging] = useState(false)

  const {
    timeline,
    selectedClipId,
    playheadPosition,
    zoom,
    selectClip,
    setPlayheadPosition,
    setZoom,
    updateClip,
  } = useEditorStore()

  const pixelsPerSecond = 50 * zoom
  const timelineWidth = (timeline?.duration || 60) * pixelsPerSecond

  // Handle timeline click to move playhead
  const handleTimelineClick = (e: React.MouseEvent) => {
    if (!timelineRef.current) return

    const rect = timelineRef.current.getBoundingClientRect()
    const x = e.clientX - rect.left + timelineRef.current.scrollLeft
    const newPosition = x / pixelsPerSecond

    setPlayheadPosition(Math.max(0, Math.min(newPosition, timeline?.duration || 0)))
  }

  // Handle zoom with scroll
  const handleWheel = (e: React.WheelEvent) => {
    if (e.ctrlKey || e.metaKey) {
      e.preventDefault()
      const delta = e.deltaY > 0 ? 0.9 : 1.1
      setZoom(zoom * delta)
    }
  }

  // Format time for display
  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60)
    const secs = Math.floor(seconds % 60)
    const frames = Math.floor((seconds % 1) * (timeline?.fps || 30))
    return `${mins}:${secs.toString().padStart(2, '0')}:${frames.toString().padStart(2, '0')}`
  }

  // Generate time markers
  const markers = []
  const markerInterval = zoom < 0.5 ? 10 : zoom < 1 ? 5 : 1
  for (let i = 0; i <= (timeline?.duration || 60); i += markerInterval) {
    markers.push(i)
  }

  return (
    <div className="h-full flex flex-col bg-editor-bg">
      {/* Toolbar */}
      <div className="h-8 bg-editor-surface border-b border-editor-accent flex items-center px-4 justify-between">
        <div className="text-sm text-gray-400">
          {formatTime(playheadPosition)}
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setZoom(zoom * 0.8)}
            className="px-2 py-1 text-xs bg-editor-accent rounded hover:bg-opacity-80"
          >
            -
          </button>
          <span className="text-xs text-gray-400">{Math.round(zoom * 100)}%</span>
          <button
            onClick={() => setZoom(zoom * 1.2)}
            className="px-2 py-1 text-xs bg-editor-accent rounded hover:bg-opacity-80"
          >
            +
          </button>
        </div>
      </div>

      {/* Timeline ruler */}
      <div
        ref={timelineRef}
        className="flex-1 overflow-x-auto overflow-y-hidden relative"
        onWheel={handleWheel}
        onClick={handleTimelineClick}
      >
        <div style={{ width: timelineWidth, minHeight: '100%' }}>
          {/* Time markers */}
          <div className="h-6 bg-editor-surface border-b border-editor-accent relative">
            {markers.map((time) => (
              <div
                key={time}
                className="absolute top-0 h-full flex flex-col items-center"
                style={{ left: time * pixelsPerSecond }}
              >
                <span className="text-xs text-gray-500">{time}s</span>
                <div className="flex-1 w-px bg-editor-accent" />
              </div>
            ))}
          </div>

          {/* Tracks */}
          <div className="py-2 px-2">
            {timeline?.tracks?.map((track) => (
              <div key={track.id} className="mb-2">
                <div className="text-xs text-gray-500 mb-1 capitalize">
                  {track.type} Track
                </div>
                <div className="timeline-track">
                  {track.clips.map((clip) => (
                    <div
                      key={clip.id}
                      className={clsx('timeline-clip', {
                        'selected': clip.id === selectedClipId,
                      })}
                      style={{
                        left: clip.start_time * pixelsPerSecond,
                        width: clip.duration * pixelsPerSecond,
                      }}
                      onClick={(e) => {
                        e.stopPropagation()
                        selectClip(clip.id)
                      }}
                    >
                      <div className="px-2 py-1 text-xs truncate">
                        {clip.source_filename || 'Clip'}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ))}

            {(!timeline?.tracks || timeline.tracks.length === 0) && (
              <div className="text-center py-8 text-gray-500">
                No timeline data. Generate a rough cut to get started.
              </div>
            )}
          </div>

          {/* Playhead */}
          <div
            className="absolute top-0 bottom-0 w-0.5 bg-red-500 pointer-events-none"
            style={{ left: playheadPosition * pixelsPerSecond }}
          >
            <div className="absolute -top-1 left-1/2 -translate-x-1/2 w-3 h-3 bg-red-500 rotate-45" />
          </div>
        </div>
      </div>
    </div>
  )
}
