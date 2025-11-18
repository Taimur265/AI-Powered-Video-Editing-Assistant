import { useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import {
  CloudArrowUpIcon,
  XMarkIcon,
} from '@heroicons/react/24/outline'

interface FootageUploaderProps {
  onUpload: (file: File) => void
  onClose: () => void
  isUploading: boolean
}

export default function FootageUploader({
  onUpload,
  onClose,
  isUploading,
}: FootageUploaderProps) {
  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      onUpload(acceptedFiles[0])
    }
  }, [onUpload])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'video/*': ['.mp4', '.mov', '.avi', '.mkv', '.webm'],
    },
    maxFiles: 1,
    disabled: isUploading,
  })

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div className="bg-editor-surface p-6 rounded-lg w-full max-w-lg">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold">Upload Footage</h2>
          <button
            onClick={onClose}
            className="p-1 hover:bg-editor-accent rounded transition-colors"
          >
            <XMarkIcon className="w-5 h-5" />
          </button>
        </div>

        <div
          {...getRootProps()}
          className={`
            border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors
            ${isDragActive
              ? 'border-primary-500 bg-primary-500/10'
              : 'border-editor-accent hover:border-gray-500'}
            ${isUploading ? 'opacity-50 cursor-not-allowed' : ''}
          `}
        >
          <input {...getInputProps()} />
          <CloudArrowUpIcon className="w-12 h-12 mx-auto mb-4 text-gray-400" />
          {isUploading ? (
            <p className="text-gray-400">Uploading...</p>
          ) : isDragActive ? (
            <p className="text-primary-500">Drop your video here</p>
          ) : (
            <>
              <p className="text-gray-400 mb-2">
                Drag and drop your video file here
              </p>
              <p className="text-sm text-gray-500">
                or click to browse
              </p>
            </>
          )}
        </div>

        <div className="mt-4 text-sm text-gray-500">
          <p>Supported formats: MP4, MOV, AVI, MKV, WebM</p>
          <p>Maximum file size: 10GB</p>
        </div>
      </div>
    </div>
  )
}
