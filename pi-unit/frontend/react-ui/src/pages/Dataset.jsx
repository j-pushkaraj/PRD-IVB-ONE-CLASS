import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Trash2,
  Upload,
  Camera,
  RefreshCw,
  CheckSquare,
  Square,
  X,
  Send,
  Loader2,
  Download,
<<<<<<< HEAD
=======
  ChevronRight,
>>>>>>> 962559c (Initial push to IVB-Project: merged laptop-unit and staging all files)
  Wifi
} from 'lucide-react'
import { API_BASE } from '../config'

export default function Dataset() {
  const navigate = useNavigate()

  const [images, setImages] = useState([]);
  const [selected, setSelected] = useState(new Set());
<<<<<<< HEAD
  const [progress, setProgress] = useState(0);
  const [refreshTimestamp, setRefreshTimestamp] = useState(() => Date.now());
=======
  const [isUploading, setIsUploading] = useState(false);
  const [isSyncing, setIsSyncing] = useState(false);
  const [progress, setProgress] = useState(0);
  const [refreshTimestamp, setRefreshTimestamp] = useState(Date.now());
>>>>>>> 962559c (Initial push to IVB-Project: merged laptop-unit and staging all files)

  // Upload Workflow State
  const [showUploadModal, setShowUploadModal] = useState(false)
  const [laptopIp, setLaptopIp] = useState(localStorage.getItem('laptop_ip') || '10.127.54.10')
  const [uploadStatus, setUploadStatus] = useState('idle') // idle, transferring, waiting, received, syncing
<<<<<<< HEAD
=======
  // progress is now declared above
  const [retrievalError, setRetrievalError] = useState(null)
>>>>>>> 962559c (Initial push to IVB-Project: merged laptop-unit and staging all files)

  // Fetch image list from backend
  const fetchImages = () => {
    console.log(`[DEBUG] Fetching images from: ${API_BASE}/dataset-list`);
<<<<<<< HEAD
    setRefreshTimestamp(() => Date.now()); // Update timestamp to bust cache ONCE per fetch
=======
    setRefreshTimestamp(Date.now()); // Update timestamp to bust cache ONCE per fetch
>>>>>>> 962559c (Initial push to IVB-Project: merged laptop-unit and staging all files)
    fetch(`${API_BASE}/dataset-list`)
      .then(res => res.json())
      .then(data => {
        console.log(`[DEBUG] Received ${data.images?.length || 0} images:`, data.images);
        setImages(data.images || [])
      })
      .catch((err) => {
        console.error("[DEBUG] Fetch images failed:", err);
        setImages([])
      })
  }

  useEffect(() => {
<<<<<<< HEAD
    // eslint-disable-next-line react-hooks/set-state-in-effect
=======
>>>>>>> 962559c (Initial push to IVB-Project: merged laptop-unit and staging all files)
    fetchImages()
  }, [])

  const toggleSelect = (name) => {
    setSelected(prev => {
      const next = new Set(prev)
      next.has(name) ? next.delete(name) : next.add(name)
      return next
    })
  }

  const selectAll = () => {
    if (selected.size === images.length) {
      setSelected(new Set())
    } else {
      setSelected(new Set(images))
    }
  }

  const deleteImage = async (name) => {
    await fetch(`${API_BASE}/delete/${name}`, { method: 'POST' })
    setImages(prev => prev.filter(img => img !== name))
    setSelected(prev => {
      const next = new Set(prev)
      next.delete(name)
      return next
    })
  }

  const deleteSelected = async () => {
    for (const img of selected) {
      await deleteImage(img)
    }
    setSelected(new Set())
  }

  // Handle Upload Process
  const handleStartUpload = async () => {
    localStorage.setItem('laptop_ip', laptopIp)
    setShowUploadModal(false)
    setUploadStatus('transferring')
    setProgress(0)

    // Simulate progress while waiting for fetch
    const progressInterval = setInterval(() => {
      setProgress(prev => (prev < 90 ? prev + 5 : prev))
    }, 500)

    try {
      const response = await fetch(`${API_BASE}/upload_to_laptop`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ laptop_ip: laptopIp })
      })

      clearInterval(progressInterval)

      if (response.ok) {
        setProgress(100)
        setImages([]) // ✅ AUTO CLEAR LOCAL IMAGES ON SUCCESS
        setUploadStatus('waiting')
      } else {
        const err = await response.json()
        alert("Upload failed: " + (err.error || "Unknown error"))
        setUploadStatus('idle')
      }
    } catch (e) {
      clearInterval(progressInterval)
      alert("Error connecting to backend: " + e.message)
      setUploadStatus('idle')
    }
  }

  // Poll for Model when waiting
  useEffect(() => {
    let interval
    if (uploadStatus === 'waiting') {
      interval = setInterval(() => {
        fetch(`${API_BASE}/check_model_status`)
          .then(res => res.json())
          .then(data => {
            if (data.exists) {
              setUploadStatus('received')
            }
          })
      }, 2000)
    }
    return () => clearInterval(interval)
  }, [uploadStatus])

  const handleSyncModel = async () => {
    setUploadStatus('syncing')
<<<<<<< HEAD
=======
    setRetrievalError(null)
>>>>>>> 962559c (Initial push to IVB-Project: merged laptop-unit and staging all files)
    try {
      const response = await fetch(`${API_BASE}/sync_model`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ laptop_ip: laptopIp })
      })
      if (response.ok) {
        setUploadStatus('received')
        alert("Model synced successfully!")
      } else {
<<<<<<< HEAD
        alert("Sync failed.")
=======
        const err = await response.json()
        setRetrievalError(err.error || "Failed to sync")
>>>>>>> 962559c (Initial push to IVB-Project: merged laptop-unit and staging all files)
        setUploadStatus('waiting')
      }
    } catch (e) {
      alert("Error syncing: " + e.message)
      setUploadStatus('waiting')
    }
  }

  const handleReceiveModel = () => {
    if (uploadStatus === 'received') {
      navigate('/inspection')
    }
  }

  return (
    <div className="min-h-screen bg-black pt-32 pb-12 relative">
      <div className="max-w-7xl mx-auto px-6">

        {/* HEADER */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold mb-3 text-white">
            Captured Dataset
          </h1>
          <p className="text-gray-400 text-lg">
            Review and manage captured images before upload
          </p>
        </div>

        {/* EMPTY STATE */}
        {images.length === 0 ? (
          <div className="bg-[#0f0f0f] border border-[#1f1f1f] rounded-xl p-16 text-center">
            <Camera className="w-16 h-16 text-gray-700 mx-auto mb-4" />
            <h3 className="text-xl font-semibold mb-2 text-white">
              No images captured yet
            </h3>
            <p className="text-gray-400 mb-6">
              Capture images using the camera module
            </p>
            <button
              onClick={() => navigate('/camera')}
              className="px-6 py-3 bg-blue-600 text-white rounded-lg font-semibold hover:bg-blue-700 transition-all"
            >
              Go to Camera
            </button>
          </div>
        ) : (
          <>
            {/* TOP CONTROLS */}
            <div className="bg-[#0f0f0f] border border-[#1f1f1f] rounded-xl p-4 mb-6 flex justify-between items-center">
              <div className="flex gap-3">
                <button
                  onClick={selectAll}
                  className="px-4 py-2 bg-[#1f1f1f] text-white rounded-lg hover:bg-[#2a2a2a] transition-all flex items-center gap-2 text-sm"
                >
                  {selected.size === images.length
                    ? <CheckSquare className="w-4 h-4" />
                    : <Square className="w-4 h-4" />}
                  Select All ({images.length})
                </button>

                {selected.size > 0 && (
                  <button
                    onClick={deleteSelected}
                    className="flex items-center gap-2 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 text-sm"
                  >
                    <Trash2 className="w-4 h-4" />
                    Delete Selected ({selected.size})
                  </button>
                )}
              </div>

              <div className="flex gap-3">
                <button
                  onClick={fetchImages}
                  className="px-4 py-2 bg-[#1f1f1f] text-white rounded-lg hover:bg-[#2a2a2a] transition-all flex items-center gap-2 text-sm border border-[#333]"
                >
                  <RefreshCw className="w-4 h-4" />
                  Refresh List
                </button>

                <button
                  onClick={() => navigate('/camera')}
                  className="px-4 py-2 bg-blue-600/10 text-blue-400 rounded-lg hover:bg-blue-600/20 transition-all flex items-center gap-2 text-sm border border-blue-500/20"
                >
                  <Camera className="w-4 h-4" />
                  Capture More
                </button>
              </div>
            </div>

            {/* IMAGE GRID */}
            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4 mb-8">
              {images.map(name => (
                <div
                  key={name}
                  onClick={() => toggleSelect(name)}
                  className={`relative cursor-pointer rounded-xl overflow-hidden border transition-all
                    ${selected.has(name)
                      ? 'border-blue-500 ring-2 ring-blue-500/20'
                      : 'border-[#1f1f1f] hover:border-[#2a2a2a]'}`}
                >
                  <img
                    src={`${API_BASE}/static/images/${name}?t=${refreshTimestamp}`}
                    alt={name}
                    className="w-full h-full object-cover aspect-square"
                  />

                  <div className="absolute top-2 right-2 flex gap-2">
                    <button
                      onClick={(e) => {
                        e.stopPropagation()
                        deleteImage(name)
                      }}
                      className="bg-red-600/80 p-1 rounded hover:bg-red-700"
                    >
                      <Trash2 className="w-4 h-4 text-white" />
                    </button>
                  </div>
                </div>
              ))}
            </div>

            {/* UPLOAD & MODEL STATUS SECTION */}
            <div className="bg-[#0b0b0b] border border-[#1f1f1f] rounded-xl p-6">

              {/* STATUS: IDLE */}
              {uploadStatus === 'idle' && (
                <div className="flex justify-between items-center">
                  <div>
                    <h3 className="text-xl font-semibold mb-2 text-white">
                      Ready to Upload
                    </h3>
                    <p className="text-gray-400">
                      Upload images to laptop for model training
                    </p>
                  </div>
                  <button
                    onClick={() => setShowUploadModal(true)}
                    className="px-6 py-3 bg-blue-600 text-white rounded-lg font-semibold hover:bg-blue-700 transition-all flex items-center gap-2"
                  >
                    <Upload className="w-5 h-5" />
                    Upload Images
                  </button>
                </div>
              )}

              {/* STATUS: TRANSFERRING */}
              {uploadStatus === 'transferring' && (
                <div>
                  <div className="flex justify-between items-center mb-2">
                    <h3 className="text-lg font-semibold text-white flex items-center gap-2">
                      <Loader2 className="w-5 h-5 animate-spin text-blue-500" />
                      Transferring to {laptopIp}...
                    </h3>
                    <span className="text-blue-400 font-mono">{progress}%</span>
                  </div>
                  <div className="w-full bg-[#1f1f1f] rounded-full h-2.5 overflow-hidden">
                    <div
                      className="bg-blue-600 h-2.5 rounded-full transition-all duration-200"
                      style={{ width: `${progress}%` }}
                    ></div>
                  </div>
                </div>
              )}

<<<<<<< HEAD
              {/* STATUS: WAITING FOR MODEL */}
              {(uploadStatus === 'waiting' || uploadStatus === 'received' || uploadStatus === 'syncing') && (
                <div className="flex justify-between items-center">
                  <div>
                    <h3 className={`text-xl font-semibold mb-2 flex items-center gap-2 ${uploadStatus === 'received' ? 'text-green-500' : 'text-yellow-500'}`}>
                      {(uploadStatus === 'received') ? <CheckSquare className="w-5 h-5" /> : <Loader2 className="w-5 h-5 animate-spin" />}
                      {uploadStatus === 'received' ? "Model Ready" : uploadStatus === 'syncing' ? "Syncing Model..." : "Waiting for Model"}
=======
              {/* STATUS: WAITING FOR MODEL or RETRIEVING OR ERROR */}
              {(uploadStatus === 'waiting' || uploadStatus === 'received' || uploadStatus === 'syncing') && (
                <div className="flex justify-between items-center">
                  <div>
                    <h3 className={`text-xl font-semibold mb-2 flex items-center gap-2 ${uploadStatus === 'received' ? 'text-green-500' :
                      uploadStatus === 'syncing' ? 'text-blue-500' : 'text-yellow-500'
                      }`}>
                      {uploadStatus === 'received' ? <CheckSquare className="w-5 h-5" /> : <Loader2 className="w-5 h-5 animate-spin" />}
                      {uploadStatus === 'received' ? "Model Ready" : uploadStatus === 'syncing' ? "Syncing Model..." : "Training in Progress..."}
>>>>>>> 962559c (Initial push to IVB-Project: merged laptop-unit and staging all files)
                    </h3>
                    <p className="text-gray-400">
                      {uploadStatus === 'received'
                        ? "The trained model has been successfully deployed to this device."
                        : uploadStatus === 'retrieving'
                          ? `Downloading trained model from laptop (${laptopIp})...`
                          : `Model is training on laptop (${laptopIp}). Waiting for push or manual pull.`}
                    </p>
                  </div>

                  <div className="flex gap-3">
                    {uploadStatus === 'waiting' && (
                      <button
                        onClick={handleSyncModel}
<<<<<<< HEAD
                        className="px-6 py-3 bg-blue-600 text-white rounded-lg font-semibold hover:bg-blue-700 transition-all flex items-center gap-2"
=======
                        className="px-6 py-3 bg-[#1f1f1f] text-white rounded-lg font-semibold hover:bg-[#2a2a2a] transition-all flex items-center gap-2 border border-[#333]"
>>>>>>> 962559c (Initial push to IVB-Project: merged laptop-unit and staging all files)
                      >
                        <RefreshCw className="w-5 h-5" />
                        Check & Sync
                      </button>
                    )}

                    <button
                      onClick={handleReceiveModel}
                      disabled={uploadStatus !== 'received'}
                      className={`px-6 py-3 rounded-lg font-semibold transition-all flex items-center gap-2 ${uploadStatus === 'received'
                        ? 'bg-green-600 text-white hover:bg-green-700'
                        : 'bg-[#1f1f1f] text-gray-500 border border-[#333] cursor-not-allowed'
                        }`}
                    >
                      <Download className="w-5 h-5" />
                      {uploadStatus === 'received' ? "Proceed to Inspection" : "Waiting..."}
                    </button>
                  </div>
                </div>
              )}

            </div>
          </>
        )}
      </div>

      {/* IP INPUT MODAL */}
      {showUploadModal && (
        <div className="fixed inset-0 bg-black/80 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="bg-[#141414] border border-[#2a2a2a] rounded-2xl p-6 max-w-md w-full shadow-2xl">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-2xl font-bold text-white">Enter Laptop IP</h2>
              <button
                onClick={() => setShowUploadModal(false)}
                className="text-gray-400 hover:text-white transition-colors"
              >
                <X className="w-6 h-6" />
              </button>
            </div>

            <p className="text-gray-400 mb-4">
              Enter the IP address of the laptop where the training server is running.
            </p>

            <input
              type="text"
              placeholder="e.g., 192.168.1.15"
              value={laptopIp}
              onChange={(e) => setLaptopIp(e.target.value)}
              className="w-full bg-[#0a0a0a] border border-[#333] rounded-lg px-4 py-3 text-white placeholder-gray-600 focus:outline-none focus:border-blue-500 mb-6 font-mono"
            />

            <div className="flex gap-3">
              <button
                onClick={() => setShowUploadModal(false)}
                className="flex-1 px-4 py-3 bg-[#1f1f1f] text-white rounded-lg font-semibold hover:bg-[#2a2a2a] transition-all"
              >
                Cancel
              </button>
              <button
                onClick={handleStartUpload}
                disabled={!laptopIp}
                className="flex-1 px-4 py-3 bg-blue-600 text-white rounded-lg font-semibold hover:bg-blue-700 transition-all flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <Send className="w-4 h-4" />
                Send Images
              </button>
            </div>
          </div>
        </div>
      )}

    </div>
  )
}