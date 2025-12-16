import { useEffect, useRef, useState } from 'react'
import { Camera, X, Check } from 'lucide-react'

export default function CameraInput({ active, onFinish, onClose }) {
  const videoRef = useRef(null)
  const canvasRef = useRef(null)
  const streamRef = useRef(null)

  const [capturedFiles, setCapturedFiles] = useState([])

  /* -------------------- Start Camera -------------------- */
  useEffect(() => {
    if (!active) return

    const startCamera = async () => {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: 'environment' }
        })
        streamRef.current = stream
        videoRef.current.srcObject = stream
      } catch (err) {
        alert('Unable to access camera')
        onClose()
      }
    }

    startCamera()

    return () => stopCamera()
  }, [active])

  /* -------------------- Stop Camera -------------------- */
  const stopCamera = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop())
      streamRef.current = null
    }
  }

  /* -------------------- Capture -------------------- */
  const captureImage = () => {
    const video = videoRef.current
    const canvas = canvasRef.current

    canvas.width = video.videoWidth
    canvas.height = video.videoHeight

    const ctx = canvas.getContext('2d')
    ctx.drawImage(video, 0, 0)

    canvas.toBlob(blob => {
      if (!blob) return
      const file = new File([blob], `capture_${Date.now()}.jpg`, {
        type: 'image/jpeg'
      })
      setCapturedFiles(prev => [...prev, file])
    }, 'image/jpeg', 0.95)
  }

  /* -------------------- Finish -------------------- */
  const handleFinish = () => {
    stopCamera()
    onFinish(capturedFiles)
    setCapturedFiles([])
  }

  /* -------------------- Cancel -------------------- */
  const handleCancel = () => {
    stopCamera()
    setCapturedFiles([])
    onClose()
  }

  if (!active) return null

  return (
    <div className="fixed inset-0 z-50 bg-black flex flex-col">
      {/* Video */}
      <video
        ref={videoRef}
        autoPlay
        playsInline
        className="flex-1 object-contain bg-black"
      />

      <canvas ref={canvasRef} className="hidden" />

      {/* Controls */}
      <div className="p-4 bg-gray-900 flex items-center justify-between">
        <span className="text-sm text-gray-300">
          Captured: {capturedFiles.length}
        </span>

        <div className="flex gap-4">
          <button
            onClick={captureImage}
            className="px-5 py-2 bg-cyan-600 text-white rounded-lg flex items-center gap-2"
          >
            <Camera size={18} /> Capture
          </button>

          <button
            onClick={handleFinish}
            className="px-5 py-2 bg-green-600 text-white rounded-lg flex items-center gap-2"
          >
            <Check size={18} /> Finish
          </button>

          <button
            onClick={handleCancel}
            className="px-5 py-2 bg-red-600 text-white rounded-lg flex items-center gap-2"
          >
            <X size={18} /> Cancel
          </button>
        </div>
      </div>
    </div>
  )
}
