import { useRef, useEffect } from 'react'
import ReactPlayer from 'react-player'
import { useEditorStore } from '../store/editorStore'

interface VideoPreviewProps {
  footage: any[]
}

export default function VideoPreview({ footage }: VideoPreviewProps) {
  const playerRef = useRef<ReactPlayer>(null)
  const {
    timeline,
    playheadPosition,
    isPlaying,
    setPlayheadPosition,
    setIsPlaying,
  } = useEditorStore()

  // Find the current clip based on playhead position
  const getCurrentClip = () => {
    if (!timeline?.tracks?.[0]?.clips) return null

    for (const clip of timeline.tracks[0].clips) {
      if (
        playheadPosition >= clip.start_time &&
        playheadPosition < clip.start_time + clip.duration
      ) {
        return clip
      }
    }
    return null
  }

  const currentClip = getCurrentClip()
  const currentFootage = footage.find(f => f.id === currentClip?.source_id)

  // Calculate the actual video time based on clip's in/out points
  const getVideoTime = () => {
    if (!currentClip) return 0
    const clipOffset = playheadPosition - currentClip.start_time
    return currentClip.in_point + clipOffset
  }

  return (
    <div className="video-player-container w-full h-full flex items-center justify-center">
      {currentFootage ? (
        <ReactPlayer
          ref={playerRef}
          url={`/api/v1/footage/stream/${currentFootage.id}`}
          playing={isPlaying}
          controls={false}
          width="100%"
          height="100%"
          onProgress={({ playedSeconds }) => {
            if (currentClip) {
              const newPosition = currentClip.start_time + (playedSeconds - currentClip.in_point)
              setPlayheadPosition(newPosition)
            }
          }}
          onEnded={() => setIsPlaying(false)}
          config={{
            file: {
              attributes: {
                crossOrigin: 'anonymous',
              },
            },
          }}
        />
      ) : (
        <div className="text-gray-400 text-center">
          <p className="mb-2">No footage loaded</p>
          <p className="text-sm">Upload footage to get started</p>
        </div>
      )}
    </div>
  )
}
