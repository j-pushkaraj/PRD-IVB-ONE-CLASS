// export default function ResultGallery({ images, status }) {
//   const isGood = status === 'GOOD';

//   const imageCards = [
//     { label: 'Original Image', src: images.originalImage },
//     { label: 'Depth Image', src: images.depthImage },
//     { label: 'Anomaly Heatmap', src: images.heatmap },
//     {
//       label: 'Final Detection',
//       src: images.detectionImage,
//       highlight: true
//     }
//   ];

//   return (
//     <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
//       {imageCards.map((card, index) => (
//         <div
//           key={index}
//           className={`bg-gray-800/50 backdrop-blur-sm rounded-xl overflow-hidden border-2 transition-all duration-200 ${
//             card.highlight
//               ? isGood
//                 ? 'border-green-500 shadow-lg shadow-green-500/20'
//                 : 'border-red-500 shadow-lg shadow-red-500/20'
//               : 'border-gray-700 hover:border-gray-600'
//           }`}
//         >
//           <div className="p-4 border-b border-gray-700">
//             <h3 className="text-sm font-semibold text-gray-300">
//               {card.label}
//             </h3>
//           </div>

//           <div className="aspect-square bg-gray-900 flex items-center justify-center">
//             <img
//               src={card.src}
//               alt={card.label}
//               className="w-full h-full object-contain"
//             />
//           </div>
//         </div>
//       ))}
//     </div>
//   );
// }



//raspberrypi compatible
export default function ResultGallery({ images = {}, status }) {
  const isGood = status === 'GOOD'

  const imageCards = [
    { label: 'Original Image', src: images.originalImage },
    { label: 'Depth Image', src: images.depthImage },
    { label: 'Anomaly Heatmap', src: images.heatmap },
    {
      label: 'Final Detection',
      src: images.detectionImage,
      highlight: true
    }
  ]

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
      {imageCards.map((card, index) => (
        <div
          key={index}
          className={`bg-gray-800/50 backdrop-blur-sm rounded-xl overflow-hidden border-2 transition-all duration-200 ${
            card.highlight
              ? isGood
                ? 'border-green-500 shadow-lg shadow-green-500/20'
                : 'border-red-500 shadow-lg shadow-red-500/20'
              : 'border-gray-700 hover:border-gray-600'
          }`}
        >
          <div className="p-4 border-b border-gray-700">
            <h3 className="text-sm font-semibold text-gray-300">
              {card.label}
            </h3>
          </div>

          <div className="aspect-square bg-gray-900 flex items-center justify-center">
            {card.src ? (
              <img
                src={card.src}
                alt={card.label}
                className="w-full h-full object-contain"
                onError={(e) => {
                  e.target.onerror = null
                  e.target.style.display = 'none'
                }}
              />
            ) : (
              <p className="text-gray-500 text-sm">
                Image not available
              </p>
            )}
          </div>
        </div>
      ))}
    </div>
  )
}
