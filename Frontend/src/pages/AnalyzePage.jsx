// import { useState } from 'react';
// import AnalyzeCard from '../components/AnalyzeCard';

// const API_BASE_URL = 'http://localhost:8000';

// export default function AnalyzePage({ onAnalyze }) {
//   const [error, setError] = useState(null);

//   const handleAnalyze = async (file) => {
//     setError(null);

//     try {
//       /* ---------- Prepare form data ---------- */
//       const formData = new FormData();
//       formData.append('file', file);

//       /* ---------- Call Flask /predict ---------- */
//       const res = await fetch(`${API_BASE_URL}/predict`, {
//         method: 'POST',
//         body: formData
//       });

//       const data = await res.json();

//       if (!res.ok) {
//         throw new Error(data.error || 'Prediction failed');
//       }

//       /* ---------- Normalize backend response ---------- */
//       const result = {
//         status: data.status,                 // GOOD / DEFECT
//         score: data.score,
//         threshold: data.threshold,
//         originalImage: `${API_BASE_URL}${data.original_url}`,
//         depthImage: `${API_BASE_URL}${data.depth_url}`,
//         heatmap: `${API_BASE_URL}${data.heatmap_url}`,
//         detectionImage: `${API_BASE_URL}${data.image_url}`
//       };

//       /* ---------- Move to Result page ---------- */
//       onAnalyze(result);
//     } catch (err) {
//       console.error(err);
//       setError(err.message || 'Something went wrong during analysis');
//     }
//   };

//   return (
//     <div className="min-h-screen bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900">
//       <div className="max-w-4xl mx-auto px-4 py-12">
//         {/* Header */}
//         <div className="text-center mb-12">
//           <h1 className="text-4xl md:text-5xl font-bold text-white mb-3 bg-gradient-to-r from-purple-400 to-pink-500 bg-clip-text text-transparent">
//             Anomaly Detection
//           </h1>
//           <p className="text-gray-400 text-lg">
//             Upload or capture an image for inspection
//           </p>
//         </div>

//         {/* Analyze Card */}
//         <AnalyzeCard onAnalyze={handleAnalyze} />

//         {/* Error Message */}
//         {error && (
//           <div className="mt-6 p-4 rounded-lg border border-red-500/50 bg-red-500/10 text-red-400 text-sm text-center">
//             {error}
//           </div>
//         )}
//       </div>
//     </div>
//   );
// }


import { useState } from 'react'
import AnalyzeCard from '../components/AnalyzeCard'

const API_BASE_URL = 'http://localhost:8000'

export default function AnalyzePage({ onAnalyze, onBack }) {
  const [error, setError] = useState(null)

  const handleAnalyze = async (file) => {
    setError(null)

    try {
      const formData = new FormData()
      formData.append('file', file)

      const res = await fetch(`${API_BASE_URL}/predict`, {
        method: 'POST',
        body: formData
      })

      const data = await res.json()

      if (!res.ok) {
        throw new Error(data.error || 'Prediction failed')
      }

      /* 🔒 NORMALIZE RESULT HERE (ONLY HERE) */
      const result = {
        status: data.status,
        score: data.score,
        threshold: data.threshold,

        originalImage: `${API_BASE_URL}${data.original_url}`,
        depthImage: `${API_BASE_URL}${data.depth_url}`,
        heatmap: `${API_BASE_URL}${data.heatmap_url}`,
        detectionImage: `${API_BASE_URL}${data.image_url}`
      }

      console.log('FINAL RESULT OBJECT:', result) // 🔍 DEBUG LINE

      onAnalyze(result)
    } catch (err) {
      console.error(err)
      setError(err.message || 'Something went wrong')
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900">
      <div className="max-w-4xl mx-auto px-4 py-12">

        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-white mb-3">
            Anomaly Detection
          </h1>
          <p className="text-gray-400">
            Upload or capture an image for inspection
          </p>
        </div>

        <AnalyzeCard onAnalyze={handleAnalyze} />

        {error && (
          <div className="mt-6 p-4 rounded-lg border border-red-500/50 bg-red-500/10 text-red-400 text-center">
            {error}
          </div>
        )}
      </div>
    </div>
  )
}
