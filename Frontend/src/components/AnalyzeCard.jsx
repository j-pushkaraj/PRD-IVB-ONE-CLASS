// import { useState } from 'react'
// import { Loader2, Search } from 'lucide-react'
// import ImageUploader from './ImageUploader'
// import CameraInput from './CameraInput'

// export default function AnalyzeCard({ onAnalyze }) {
//   const [image, setImage] = useState(null)
//   const [isAnalyzing, setIsAnalyzing] = useState(false)
//   const [cameraOpen, setCameraOpen] = useState(false)

//   /* -------- Upload from device -------- */
//   const handleImagesSelected = (files) => {
//     if (!files || files.length === 0) return

//     const file = files[0]

//     if (image?.url) URL.revokeObjectURL(image.url)

//     setImage({
//       file,
//       url: URL.createObjectURL(file)
//     })
//   }

//   /* -------- Camera finish (single image) -------- */
//   const handleCameraFinish = (files) => {
//     if (!files || files.length === 0) return

//     const file = files[0]

//     if (image?.url) URL.revokeObjectURL(image.url)

//     setImage({
//       file,
//       url: URL.createObjectURL(file)
//     })

//     setCameraOpen(false)
//   }

//   /* -------- Analyze -------- */
//   const handleAnalyze = async () => {
//     if (!image || isAnalyzing) return

//     setIsAnalyzing(true)
//     try {
//       await onAnalyze(image.file)
//     } finally {
//       setIsAnalyzing(false)
//     }
//   }

//   /* -------- Change image -------- */
//   const handleChangeImage = () => {
//     if (image?.url) URL.revokeObjectURL(image.url)
//     setImage(null)
//   }

//   return (
//     <div className="bg-gray-800/50 backdrop-blur-sm rounded-xl shadow-2xl border border-gray-700 p-8">
//       <h2 className="text-2xl font-bold text-white mb-2">Analyze Test Image</h2>
//       <p className="text-gray-400 mb-6">
//         Upload or capture an image to detect anomalies
//       </p>

//       <div className="space-y-6">
//         {!image ? (
//           <>
//             {/* -------- Upload -------- */}
//             <div>
//               <h3 className="text-sm font-semibold text-gray-300 mb-3">
//                 Upload from Device
//               </h3>
//               <ImageUploader
//                 onImagesSelected={handleImagesSelected}
//                 multiple={false}
//               />
//             </div>

//             {/* -------- Divider -------- */}
//             <div className="relative">
//               <div className="absolute inset-0 flex items-center">
//                 <div className="w-full border-t border-gray-700"></div>
//               </div>
//               <div className="relative flex justify-center text-sm">
//                 <span className="px-2 bg-gray-800/50 text-gray-500">OR</span>
//               </div>
//             </div>

//             {/* -------- Camera -------- */}
//             <div>
//               <h3 className="text-sm font-semibold text-gray-300 mb-3">
//                 Capture from Camera
//               </h3>

//               <button
//                 onClick={() => setCameraOpen(true)}
//                 className="w-full h-40 border-2 border-dashed border-gray-600 rounded-lg
//                            hover:border-cyan-500 flex items-center justify-center
//                            text-gray-400 hover:text-cyan-400 transition"
//               >
//                 Open Camera
//               </button>

//               <CameraInput
//                 active={cameraOpen}
//                 onClose={() => setCameraOpen(false)}
//                 onFinish={handleCameraFinish}
//               />
//             </div>
//           </>
//         ) : (
//           <div>
//             <div className="flex items-center justify-between mb-3">
//               <h3 className="text-sm font-semibold text-gray-300">
//                 Image Preview
//               </h3>
//               <button
//                 onClick={handleChangeImage}
//                 className="text-xs text-cyan-400 hover:text-cyan-300 transition"
//               >
//                 Change Image
//               </button>
//             </div>

//             <div className="relative rounded-lg overflow-hidden border-2 border-gray-700 bg-gray-900">
//               <img
//                 src={image.url}
//                 alt="Test sample"
//                 className="w-full h-auto object-contain"
//               />
//             </div>
//           </div>
//         )}

//         {/* -------- Analyze Button -------- */}
//         <button
//           onClick={handleAnalyze}
//           disabled={!image || isAnalyzing}
//           className="w-full py-3 px-6 bg-gradient-to-r from-purple-500 to-pink-600
//                      hover:from-purple-600 hover:to-pink-700
//                      text-white font-semibold rounded-lg shadow-lg
//                      disabled:opacity-50 disabled:cursor-not-allowed
//                      transition-all duration-200 flex items-center justify-center gap-2"
//         >
//           {isAnalyzing ? (
//             <>
//               <Loader2 className="w-5 h-5 animate-spin" />
//               Analyzing Image...
//             </>
//           ) : (
//             <>
//               <Search className="w-5 h-5" />
//               Analyze Image
//             </>
//           )}
//         </button>
//       </div>
//     </div>
//   )
// }




import { useState } from 'react'
import { Loader2, Search } from 'lucide-react'
import ImageUploader from './ImageUploader'
import CameraInput from './CameraInput'

export default function AnalyzeCard({ onAnalyze }) {
  const [image, setImage] = useState(null)
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [cameraOpen, setCameraOpen] = useState(false)

  /* -------- Upload from device -------- */
  const handleImagesSelected = (files) => {
    if (!files || files.length === 0) return

    const file = files[0]

    if (image?.url) URL.revokeObjectURL(image.url)

    setImage({
      file,
      url: URL.createObjectURL(file)
    })
  }

  /* -------- Camera finish (single image) -------- */
  const handleCameraFinish = (files) => {
    if (!files || files.length === 0) return

    const file = files[0]

    if (image?.url) URL.revokeObjectURL(image.url)

    setImage({
      file,
      url: URL.createObjectURL(file)
    })

    setCameraOpen(false)
  }

  /* -------- Analyze -------- */
  const handleAnalyze = async () => {
    if (!image || isAnalyzing) return

    setIsAnalyzing(true)
    try {
      await onAnalyze(image.file)
    } finally {
      setIsAnalyzing(false)
    }
  }

  /* -------- Change image -------- */
  const handleChangeImage = () => {
    if (image?.url) URL.revokeObjectURL(image.url)
    setImage(null)
  }

  return (
    <div className="bg-gray-800/50 backdrop-blur-sm rounded-xl shadow-2xl border border-gray-700 p-8">
      <h2 className="text-2xl font-bold text-white mb-2">Analyze Test Image</h2>
      <p className="text-gray-400 mb-6">
        Upload or capture an image to detect anomalies
      </p>

      <div className="space-y-6">
        {!image ? (
          <>
            {/* -------- Upload -------- */}
            <div>
              <h3 className="text-sm font-semibold text-gray-300 mb-3">
                Upload from Device
              </h3>
              <ImageUploader
                onImagesSelected={handleImagesSelected}
                multiple={false}
              />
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
          </>
        ) : (
          <div>
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-sm font-semibold text-gray-300">
                Image Preview
              </h3>
              <button
                onClick={handleChangeImage}
                className="text-xs text-cyan-400 hover:text-cyan-300 transition"
              >
                Change Image
              </button>
            </div>

            <div className="relative rounded-lg overflow-hidden border-2 border-gray-700 bg-gray-900">
              <img
                src={image.url}
                alt="Test sample"
                className="w-full h-auto object-contain"
              />
            </div>
          </div>
        )}

        {/* -------- Analyze Button -------- */}
        <button
          onClick={handleAnalyze}
          disabled={!image || isAnalyzing}
          className="w-full py-3 px-6 bg-gradient-to-r from-purple-500 to-pink-600
                     hover:from-purple-600 hover:to-pink-700
                     text-white font-semibold rounded-lg shadow-lg
                     disabled:opacity-50 disabled:cursor-not-allowed
                     transition-all duration-200 flex items-center justify-center gap-2"
        >
          {isAnalyzing ? (
            <>
              <Loader2 className="w-5 h-5 animate-spin" />
              Analyzing Image...
            </>
          ) : (
            <>
              <Search className="w-5 h-5" />
              Analyze Image
            </>
          )}
        </button>
      </div>
    </div>
  )
}
