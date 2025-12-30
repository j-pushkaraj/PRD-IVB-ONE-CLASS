// import { useState } from 'react';
// import TrainCard from '../components/TrainCard';
// import { ArrowLeft } from 'lucide-react';

// const API_BASE_URL = 'http://localhost:8000';

// export default function TrainingPage({
//   onBack,
//   onTrained // ✅ MUST MATCH App.jsx
// }) {
//   const [isTraining, setIsTraining] = useState(false);
//   const [status, setStatus] = useState(null);
//   const [threshold, setThreshold] = useState(null);

//   const handleTrain = async (files) => {
//     if (!files || files.length === 0) {
//       setStatus({ type: 'error', message: 'No images selected' });
//       return;
//     }

//     setIsTraining(true);
//     setStatus(null);
//     setThreshold(null);

//     try {
//       /* ---------- STEP 1: Upload Training Images ---------- */
//       const uploadFormData = new FormData();
//       files.forEach((file) => uploadFormData.append('files', file));

//       const uploadRes = await fetch(`${API_BASE_URL}/upload_train`, {
//         method: 'POST',
//         body: uploadFormData
//       });

//       if (!uploadRes.ok) {
//         throw new Error('Failed to upload training images');
//       }

//       /* ---------- STEP 2: Train Model ---------- */
//       const trainRes = await fetch(`${API_BASE_URL}/train`, {
//         method: 'POST'
//       });

//       const trainData = await trainRes.json();

//       if (!trainRes.ok) {
//         throw new Error(trainData.error || 'Training failed');
//       }

//       setThreshold(trainData.threshold);

//       setStatus({
//         type: 'success',
//         message: `Training completed successfully. Threshold set to ${trainData.threshold.toFixed(
//           2
//         )}`
//       });

//       /* 🔥 AUTO REDIRECT TO ANALYZE PAGE */
//       setTimeout(() => {
//         onTrained(); // ✅ THIS TRIGGERS NAVIGATION
//       }, 800);

//     } catch (error) {
//       console.error(error);
//       setStatus({
//         type: 'error',
//         message: error.message || 'Something went wrong during training'
//       });
//     } finally {
//       setIsTraining(false);
//     }
//   };

//   return (
//     <div className="min-h-screen bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900">
//       <div className="max-w-4xl mx-auto px-4 py-10">

//         {/* Header */}
//         <div className="flex items-center gap-4 mb-10">
//           <button
//             onClick={onBack}
//             className="flex items-center gap-2 text-gray-400 hover:text-white transition"
//           >
//             <ArrowLeft className="w-5 h-5" />
//             Back
//           </button>

//           <div className="flex-1 text-center">
//             <h1 className="text-4xl md:text-5xl font-bold text-white mb-2 bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent">
//               Train Vision Model
//             </h1>
//             <p className="text-gray-400 text-lg">
//               Upload good / normal images to train the model
//             </p>
//           </div>

//           <div className="w-16" />
//         </div>

//         {/* Train Card */}
//         <TrainCard
//           onTrain={handleTrain}
//           isTraining={isTraining}
//           status={status}
//         />

//         {/* Threshold Info */}
//         {threshold !== null && (
//           <div className="mt-6 text-center text-sm text-gray-400">
//             Current Model Threshold:{' '}
//             <span className="text-cyan-400 font-semibold">
//               {threshold.toFixed(2)}
//             </span>
//           </div>
//         )}
//       </div>
//     </div>
//   );
// }




//raspberrypi compatible
import { useState } from 'react'
import TrainCard from '../components/TrainCard'
import { ArrowLeft } from 'lucide-react'

const API_BASE_URL = 'http://localhost:8000'

function TrainingPage({ onBack, onTrained }) {
  const [isTraining, setIsTraining] = useState(false)
  const [status, setStatus] = useState(null)
  const [threshold, setThreshold] = useState(null)

  const safeFormat = (v) =>
    typeof v === 'number' ? v.toFixed(2) : 'N/A'

  const handleTrain = async (files) => {
    if (!files || files.length === 0) {
      setStatus({ type: 'error', message: 'No images selected' })
      return
    }

    setIsTraining(true)
    setStatus(null)
    setThreshold(null)

    try {
      const uploadFormData = new FormData()
      files.forEach((file) => uploadFormData.append('files', file))

      await fetch(`${API_BASE_URL}/upload_train`, {
        method: 'POST',
        body: uploadFormData
      })

      const res = await fetch(`${API_BASE_URL}/train`, { method: 'POST' })
      const data = await res.json()

      const t = typeof data.threshold === 'number' ? data.threshold : null
      setThreshold(t)

      setStatus({
        type: 'success',
        message:
          t !== null
            ? `Training completed. Threshold = ${safeFormat(t)}`
            : 'Training completed successfully'
      })

      setTimeout(onTrained, 800)

    } catch (e) {
      setStatus({ type: 'error', message: e.message })
    } finally {
      setIsTraining(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-900">
      <div className="max-w-4xl mx-auto px-4 py-10">

        <button onClick={onBack} className="text-gray-400 mb-6">
          <ArrowLeft className="inline w-4 h-4 mr-2" />
          Back
        </button>

        <TrainCard
          onTrain={handleTrain}
          isTraining={isTraining}
          status={status}
        />

        {threshold !== null && (
          <p className="text-center mt-4 text-gray-400">
            Threshold: <span className="text-cyan-400">{safeFormat(threshold)}</span>
          </p>
        )}
      </div>
    </div>
  )
}

export default TrainingPage
