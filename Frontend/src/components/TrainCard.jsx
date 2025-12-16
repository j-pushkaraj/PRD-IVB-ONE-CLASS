import { useState } from 'react'
import { Loader2, CheckCircle, XCircle, Trash2 } from 'lucide-react'
import ImageUploader from './ImageUploader'
import CameraInput from './CameraInput'

export default function TrainCard({
  onTrain,     // async function(File[])
  isTraining,  // boolean
  status       // { type: 'success' | 'error', message: string } | null
}) {
  const [images, setImages] = useState([])
  const [cameraOpen, setCameraOpen] = useState(false)

  /* ---------------- Upload from Device ---------------- */
  const handleImagesSelected = (files) => {
    const mapped = files.map(file => ({
      file,
      url: URL.createObjectURL(file),
      id: crypto.randomUUID()
    }))
    setImages(prev => [...prev, ...mapped])
  }

  /* ---------------- Camera Finish ---------------- */
  const handleCameraFinish = (files) => {
    const mapped = files.map(file => ({
      file,
      url: URL.createObjectURL(file),
      id: crypto.randomUUID()
    }))

    setImages(prev => [...prev, ...mapped])
    setCameraOpen(false)
  }

  /* ---------------- Remove Single ---------------- */
  const removeImage = (id) => {
    setImages(prev => {
      const removed = prev.find(img => img.id === id)
      if (removed) URL.revokeObjectURL(removed.url)
      return prev.filter(img => img.id !== id)
    })
  }

  /* ---------------- Clear All ---------------- */
  const clearAllImages = () => {
    images.forEach(img => URL.revokeObjectURL(img.url))
    setImages([])
  }

  /* ---------------- Start Training ---------------- */
  const handleStartTraining = async () => {
    if (images.length === 0 || isTraining) return
    const files = images.map(img => img.file)
    await onTrain(files)
  }

  return (
    <div className="bg-gray-800/50 backdrop-blur-sm rounded-xl shadow-2xl border border-gray-700 p-8">
      <h2 className="text-2xl font-bold text-white mb-2">Train Model</h2>
      <p className="text-gray-400 mb-6">Upload good images for training</p>

      <div className="space-y-6">

        {/* -------- Upload -------- */}
        <div>
          <h3 className="text-sm font-semibold text-gray-300 mb-3">
            Upload from Device
          </h3>
          <ImageUploader onImagesSelected={handleImagesSelected} multiple />
        </div>

        {/* -------- Divider -------- */}
        <div className="relative">
          <div className="absolute inset-0 flex items-center">
            <div className="w-full border-t border-gray-700"></div>
          </div>
          <div className="relative flex justify-center text-sm">
            <span className="px-2 bg-gray-800/50 text-gray-500">OR</span>
          </div>
        </div>

        {/* -------- Camera -------- */}
        <div>
          <h3 className="text-sm font-semibold text-gray-300 mb-3">
            Capture from Camera
          </h3>

          <button
            onClick={() => setCameraOpen(true)}
            className="w-full h-40 border-2 border-dashed border-gray-600 rounded-lg
                       hover:border-cyan-500 flex items-center justify-center
                       text-gray-400 hover:text-cyan-400 transition"
          >
            Open Camera
          </button>

          <CameraInput
            active={cameraOpen}
            onClose={() => setCameraOpen(false)}
            onFinish={handleCameraFinish}
          />
        </div>

        {/* -------- Preview Grid -------- */}
        {images.length > 0 && (
          <div>
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-sm font-semibold text-gray-300">
                Selected Images ({images.length})
              </h3>
              <button
                onClick={clearAllImages}
                className="text-xs text-red-400 hover:text-red-300"
              >
                Clear All
              </button>
            </div>

            <div className="grid grid-cols-3 sm:grid-cols-4 gap-3">
              {images.map(image => (
                <div key={image.id} className="relative group">
                  <img
                    src={image.url}
                    alt="Training sample"
                    className="w-full h-24 object-cover rounded-lg
                               border-2 border-gray-700
                               group-hover:border-cyan-500 transition"
                  />
                  <button
                    onClick={() => removeImage(image.id)}
                    className="absolute -top-2 -right-2 p-1
                               bg-red-500 rounded-full
                               opacity-0 group-hover:opacity-100"
                  >
                    <Trash2 className="w-3 h-3 text-white" />
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* -------- Train Button -------- */}
        <button
          onClick={handleStartTraining}
          disabled={isTraining || images.length === 0}
          className="w-full py-3 px-6 bg-gradient-to-r
                     from-cyan-500 to-blue-600
                     text-white font-semibold rounded-lg shadow-lg
                     disabled:opacity-50 flex items-center justify-center gap-2"
        >
          {isTraining ? (
            <>
              <Loader2 className="w-5 h-5 animate-spin" />
              Training Model...
            </>
          ) : (
            'Start Training'
          )}
        </button>

        {/* -------- Status -------- */}
        {status && (
          <div
            className={`p-4 rounded-lg border flex gap-3 ${
              status.type === 'success'
                ? 'bg-green-500/10 border-green-500/50 text-green-400'
                : 'bg-red-500/10 border-red-500/50 text-red-400'
            }`}
          >
            {status.type === 'success'
              ? <CheckCircle className="w-5 h-5" />
              : <XCircle className="w-5 h-5" />}
            <p className="text-sm">{status.message}</p>
          </div>
        )}

      </div>
    </div>
  )
}
