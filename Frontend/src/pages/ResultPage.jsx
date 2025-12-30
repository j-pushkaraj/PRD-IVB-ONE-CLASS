// // import ResultNotification from '../components/ResultNotification';
// // import ResultGallery from '../components/ResultGallery';
// // import StatusBadge from '../components/StatusBadge';
// // import { ArrowLeft } from 'lucide-react';

// // export default function ResultPage({ result, onBack }) {
// //   if (!result) return null;

// //   return (
// //     <div className="min-h-screen bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900">

// //       {/* Floating Notification */}
// //       <ResultNotification status={result.status} />

// //       <div className="max-w-7xl mx-auto px-6 py-12 pt-32">

// //         {/* Header */}
// //         <div className="flex items-center justify-between mb-10">
// //           <button
// //             onClick={onBack}
// //             className="flex items-center gap-2 text-gray-400 hover:text-white transition"
// //           >
// //             <ArrowLeft className="w-5 h-5" />
// //             Back
// //           </button>

// //           <h1 className="text-3xl md:text-4xl font-bold text-white text-center flex-1">
// //             Inspection Result
// //           </h1>

// //           <div className="w-20" />
// //         </div>

// //         {/* Metrics Section */}
// //         <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
// //           {/* Score */}
// //           <div className="bg-gray-800/60 backdrop-blur rounded-xl border border-gray-700 p-6">
// //             <p className="text-sm text-gray-400 mb-1">Anomaly Score</p>
// //             <p className="text-3xl font-bold text-white">
// //               {result.score.toFixed(2)}
// //             </p>
// //           </div>

// //           {/* Threshold */}
// //           <div className="bg-gray-800/60 backdrop-blur rounded-xl border border-gray-700 p-6">
// //             <p className="text-sm text-gray-400 mb-1">Threshold</p>
// //             <p className="text-3xl font-bold text-white">
// //               {result.threshold.toFixed(2)}
// //             </p>
// //           </div>

// //           {/* Status */}
// //           <div className="bg-gray-800/60 backdrop-blur rounded-xl border border-gray-700 p-6">
// //             <p className="text-sm text-gray-400 mb-2">Final Decision</p>
// //             <StatusBadge status={result.status} />
// //           </div>
// //         </div>

// //         {/* Divider */}
// //         <div className="border-t border-gray-700 mb-10" />

// //         {/* Image Gallery */}
// //         <ResultGallery
// //           status={result.status}
// //           images={{
// //             originalImage: result.originalImage,
// //             depthImage: result.depthImage,
// //             heatmap: result.heatmap,
// //             detectionImage: result.detectionImage
// //           }}
// //         />
// //       </div>
// //     </div>
// //   );
// // }





// // //raspberrypi compatible
// import ResultNotification from '../components/ResultNotification'
// import ResultGallery from '../components/ResultGallery'
// import StatusBadge from '../components/StatusBadge'
// import { ArrowLeft } from 'lucide-react'

// const API_BASE_URL = 'http://localhost:8000'

// export default function ResultPage({ result, onBack }) {
//   if (!result) return null

//   const format = (v) =>
//     typeof v === 'number' && !isNaN(v) ? v.toFixed(2) : 'N/A'

//   const images = [
//     {
//       title: 'Original Image',
//       url: result.original_url
//         ? `${API_BASE_URL}${result.original_url}`
//         : null
//     },
//     {
//       title: 'Depth Image',
//       url: result.depth_url
//         ? `${API_BASE_URL}${result.depth_url}`
//         : null
//     },
//     {
//       title: 'Anomaly Heatmap',
//       url: result.heatmap_url
//         ? `${API_BASE_URL}${result.heatmap_url}`
//         : null
//     },
//     {
//       title: 'Final Detection',
//       url: result.image_url
//         ? `${API_BASE_URL}${result.image_url}`
//         : null
//     }
//   ]

//   return (
//     <div className="min-h-screen bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900">
//       <ResultNotification status={result.status} />

//       <div className="max-w-7xl mx-auto px-6 py-12 pt-32">

//         {/* Header */}
//         <div className="flex items-center justify-between mb-10">
//           <button
//             onClick={onBack}
//             className="flex items-center gap-2 text-gray-400 hover:text-white"
//           >
//             <ArrowLeft className="w-5 h-5" />
//             Back
//           </button>

//           <h1 className="text-4xl font-bold text-white text-center flex-1">
//             Inspection Result
//           </h1>

//           <div className="w-20" />
//         </div>

//         {/* Metrics */}
//         <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
//           <Metric title="Anomaly Score" value={format(result.score)} />
//           <Metric title="Threshold" value={format(result.threshold)} />

//           <div className="bg-gray-800/60 rounded-xl border border-gray-700 p-6">
//             <p className="text-sm text-gray-400 mb-2">Final Decision</p>
//             <StatusBadge status={result.status} />
//           </div>
//         </div>

//         <div className="border-t border-gray-700 mb-10" />

//         {/* Images Grid */}
//         <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
//           {images.map(({ title, url }) => (
//             <div
//               key={title}
//               className="bg-gray-800/60 border border-gray-700 rounded-xl p-4"
//             >
//               <p className="text-sm text-gray-400 mb-2">{title}</p>

//               {url ? (
//                 <img
//                   src={url}
//                   alt={title}
//                   className="rounded-lg w-full object-contain bg-black"
//                   onError={(e) => {
//                     e.target.src = ''
//                     e.target.alt = 'Failed to load'
//                   }}
//                 />
//               ) : (
//                 <div className="h-64 flex items-center justify-center text-gray-500">
//                   Image not available
//                 </div>
//               )}
//             </div>
//           ))}
//         </div>
//       </div>
//     </div>
//   )
// }

// function Metric({ title, value }) {
//   return (
//     <div className="bg-gray-800/60 rounded-xl border border-gray-700 p-6">
//       <p className="text-sm text-gray-400 mb-1">{title}</p>
//       <p className="text-3xl font-bold text-white">{value}</p>
//     </div>
//   )
// }

import ResultNotification from '../components/ResultNotification'
import StatusBadge from '../components/StatusBadge'
import { ArrowLeft } from 'lucide-react'

const API_BASE_URL = 'http://localhost:8000'

export default function ResultPage({ result, onBack }) {
  if (!result) {
    return (
      <div className="min-h-screen bg-gray-900 flex items-center justify-center text-gray-400">
        No result available
      </div>
    )
  }

  const images = [
    {
      title: 'Original Image',
      url: result.originalImage
    },
    {
      title: 'Depth Image',
      url: result.depthImage
    },
    {
      title: 'Anomaly Heatmap',
      url: result.heatmap
    },
    {
      title: 'Final Detection',
      url: result.detectionImage
    }
  ]

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900 relative">

      {/* ✅ NOTIFICATION — MUST BE INSIDE RETURN */}
      {result.status && (
        <ResultNotification status={result.status} />
      )}

      <div className="max-w-7xl mx-auto px-6 py-12 pt-32">

        {/* Header */}
        <div className="flex items-center justify-between mb-10">
          <button
            onClick={onBack}
            className="flex items-center gap-2 text-gray-400 hover:text-white transition"
          >
            <ArrowLeft className="w-5 h-5" />
            Back
          </button>

          <h1 className="text-4xl font-bold text-white text-center flex-1">
            Inspection Result
          </h1>

          <div className="w-20" />
        </div>

        {/* Metrics */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
          <Metric title="Anomaly Score" value={result.score?.toFixed(2)} />
          <Metric title="Threshold" value={result.threshold?.toFixed(2)} />

          <div className="bg-gray-800/60 rounded-xl border border-gray-700 p-6">
            <p className="text-sm text-gray-400 mb-2">Final Decision</p>
            <StatusBadge status={result.status} />
          </div>
        </div>

        <div className="border-t border-gray-700 mb-10" />

        {/* Images */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {images.map(({ title, url }) => (
            <div
              key={title}
              className="bg-gray-800/60 border border-gray-700 rounded-xl p-4"
            >
              <p className="text-sm text-gray-400 mb-2">{title}</p>

              {url ? (
                <img
                  src={url}
                  alt={title}
                  className="rounded-lg w-full object-contain bg-black"
                />
              ) : (
                <div className="h-64 flex items-center justify-center text-gray-500">
                  Image not available
                </div>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

function Metric({ title, value }) {
  return (
    <div className="bg-gray-800/60 rounded-xl border border-gray-700 p-6">
      <p className="text-sm text-gray-400 mb-1">{title}</p>
      <p className="text-3xl font-bold text-white">
        {value ?? 'N/A'}
      </p>
    </div>
  )
}

