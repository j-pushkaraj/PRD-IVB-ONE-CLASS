// import { useEffect, useRef, useState } from "react";
// import { useNavigate } from "react-router-dom";
// import {
//   Camera as CameraIcon,
//   Play,
//   Square,
//   StopCircle,
//   ChevronRight,
//   Circle
// } from "lucide-react";

// export default function Camera() {
//   const navigate = useNavigate();

//   const [isAutoCapture, setIsAutoCapture] = useState(false);
//   const [captureCount, setCaptureCount] = useState(0);

//   // 🔁 Fetch image count every second
//   useEffect(() => {
//     const interval = setInterval(async () => {
//       try {
//         const res = await fetch("/dataset-count");
//         const data = await res.json();
//         setCaptureCount(data.count);
//       } catch (err) {
//         console.error("Count fetch error", err);
//       }
//     }, 1000);

//     return () => clearInterval(interval);
//   }, []);

//   // 📸 Manual Capture
//   const handleManualCapture = async () => {
//     try {
//       await fetch("/capture", {
//         method: "POST"
//       });
//     } catch (err) {
//       console.error("Manual capture failed", err);
//     }
//   };

//   // 🔁 Auto Capture Toggle
//   const toggleAutoCapture = async () => {
//     try {
//       const res = await fetch("/toggle_auto_capture", {
//         method: "POST"
//       });
//       const data = await res.json();
//       setIsAutoCapture(data.active);
//     } catch (err) {
//       console.error("Auto capture toggle failed", err);
//     }
//   };

//   return (
//     <div className="min-h-screen bg-black pt-24 pb-12">
//       <div className="max-w-7xl mx-auto px-6">

//         {/* Header */}
//         <div className="mb-8">
//           <h1 className="text-4xl font-bold text-white mb-3">
//             Camera & Image Acquisition
//           </h1>
//           <p className="text-gray-400 text-lg">
//             Capture product images for dataset creation
//           </p>
//         </div>

//         <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

//           {/* Camera Feed */}
//           <div className="lg:col-span-2">
//             <div className="bg-[#0f0f0f] border border-[#1f1f1f] rounded-xl overflow-hidden">
//               <div className="aspect-video bg-black relative">
//                 <img
//                   src="/video_feed"
//                   alt="Live Camera"
//                   className="w-full h-full object-cover"
//                 />

//                 {isAutoCapture && (
//                   <div className="absolute top-4 right-4 px-3 py-1.5 bg-blue-500/20 border border-blue-500/30 rounded-full flex items-center gap-2">
//                     <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse" />
//                     <span className="text-xs font-medium text-blue-400">
//                       Auto Capturing
//                     </span>
//                   </div>
//                 )}
//               </div>
//             </div>
//           </div>

//           {/* Controls */}
//           <div className="space-y-6">
//             <div className="bg-[#0f0f0f] border border-[#1f1f1f] rounded-xl p-6">
//               <h2 className="text-xl font-semibold text-white mb-4">
//                 Image Acquisition
//               </h2>

//               <div className="space-y-3">
//                 <button
//                   onClick={toggleAutoCapture}
//                   className={`w-full flex items-center justify-center gap-2 px-4 py-3 rounded-lg font-semibold transition-all ${isAutoCapture
//                       ? "bg-red-600 hover:bg-red-700"
//                       : "bg-blue-600 hover:bg-blue-700"
//                     }`}
//                 >
//                   {isAutoCapture ? (
//                     <>
//                       <Square className="w-5 h-5" />
//                       Stop Auto Capture
//                     </>
//                   ) : (
//                     <>
//                       <Play className="w-5 h-5" />
//                       Start Auto Capture
//                     </>
//                   )}
//                 </button>

//                 <button
//                   onClick={handleManualCapture}
//                   className="w-full flex items-center justify-center gap-2 px-4 py-3 bg-[#141414] text-white rounded-lg font-semibold hover:bg-[#1a1a1a] transition-all border border-[#1f1f1f]"
//                 >
//                   <Circle className="w-5 h-5" />
//                   Manual Capture
//                 </button>
//               </div>

//               <div className="mt-6 pt-6 border-t border-[#1f1f1f]">
//                 <div className="flex items-center justify-between mb-2">
//                   <span className="text-sm text-gray-400">Images Captured</span>
//                   <span className="text-2xl font-bold text-white">
//                     {captureCount}
//                   </span>
//                 </div>
//                 <p className="text-xs text-gray-500">
//                   Auto capture records one image per second
//                 </p>
//               </div>

//               {captureCount > 0 && (
//                 <button
//                   onClick={() => navigate("/dataset")}
//                   className="w-full mt-6 flex items-center justify-center gap-2 px-4 py-3 bg-gradient-to-r from-green-600 to-emerald-600 text-white rounded-lg font-semibold hover:from-green-700 hover:to-emerald-700 transition-all"
//                 >
//                   Finish Capturing
//                   <ChevronRight className="w-5 h-5" />
//                 </button>
//               )}
//             </div>
//           </div>

//         </div>
//       </div>
//     </div>
//   );
// }











import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Play,
  Square,
  ChevronRight,
  Circle
} from "lucide-react";

const API_BASE_URL = "http://localhost:5003";

export default function Camera() {
  const navigate = useNavigate();

  const [isAutoCapture, setIsAutoCapture] = useState(false);
  const [captureCount, setCaptureCount] = useState(0);

  // 🔁 Fetch image count every second
  useEffect(() => {
    const interval = setInterval(async () => {
      try {
        const res = await fetch(`${API_BASE_URL}/dataset-count`);
        const data = await res.json();
        setCaptureCount(data.count);
      } catch (err) {
        console.error("Count fetch error", err);
      }
    }, 1000);

    return () => clearInterval(interval);
  }, []);

  // 📸 Manual Capture
  const handleManualCapture = async () => {
    try {
      await fetch(`${API_BASE_URL}/capture`, {
        method: "POST"
      });
    } catch (err) {
      console.error("Manual capture failed", err);
    }
  };

  // 🔁 Auto Capture Toggle
  const toggleAutoCapture = async () => {
    try {
      const res = await fetch(`${API_BASE_URL}/toggle_auto_capture`, {
        method: "POST"
      });
      const data = await res.json();
      setIsAutoCapture(data.active);
    } catch (err) {
      console.error("Auto capture toggle failed", err);
    }
  };

  return (
    <div className="min-h-screen bg-black pt-24 pb-12">
      <div className="max-w-7xl mx-auto px-6">

        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-white mb-3">
            Camera & Image Acquisition
          </h1>
          <p className="text-gray-400 text-lg">
            Capture product images for dataset creation
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

          {/* Camera Feed */}
          <div className="lg:col-span-2">
            <div className="bg-[#0f0f0f] border border-[#1f1f1f] rounded-xl overflow-hidden">
              <div className="aspect-video bg-black relative">

                {/* 🔥 LIVE CAMERA STREAM */}
                <img
                  src={`${API_BASE_URL}/video_feed`}
                  alt="Live Camera"
                  className="w-full h-full object-cover"
                />

                {isAutoCapture && (
                  <div className="absolute top-4 right-4 px-3 py-1.5 bg-blue-500/20 border border-blue-500/30 rounded-full flex items-center gap-2">
                    <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse" />
                    <span className="text-xs font-medium text-blue-400">
                      Auto Capturing
                    </span>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Controls */}
          <div className="space-y-6">
            <div className="bg-[#0f0f0f] border border-[#1f1f1f] rounded-xl p-6">
              <h2 className="text-xl font-semibold text-white mb-4">
                Image Acquisition
              </h2>

              <div className="space-y-3">
                <button
                  onClick={toggleAutoCapture}
                  className={`w-full flex items-center justify-center gap-2 px-4 py-3 rounded-lg font-semibold transition-all ${
                    isAutoCapture
                      ? "bg-red-600 hover:bg-red-700"
                      : "bg-blue-600 hover:bg-blue-700"
                  }`}
                >
                  {isAutoCapture ? (
                    <>
                      <Square className="w-5 h-5" />
                      Stop Auto Capture
                    </>
                  ) : (
                    <>
                      <Play className="w-5 h-5" />
                      Start Auto Capture
                    </>
                  )}
                </button>

                <button
                  onClick={handleManualCapture}
                  className="w-full flex items-center justify-center gap-2 px-4 py-3 bg-[#141414] text-white rounded-lg font-semibold hover:bg-[#1a1a1a] transition-all border border-[#1f1f1f]"
                >
                  <Circle className="w-5 h-5" />
                  Manual Capture
                </button>
              </div>

              <div className="mt-6 pt-6 border-t border-[#1f1f1f]">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm text-gray-400">Images Captured</span>
                  <span className="text-2xl font-bold text-white">
                    {captureCount}
                  </span>
                </div>
                <p className="text-xs text-gray-500">
                  Auto capture records one image per second
                </p>
              </div>

              {captureCount > 0 && (
                <button
                  onClick={() => navigate("/dataset")}
                  className="w-full mt-6 flex items-center justify-center gap-2 px-4 py-3 bg-gradient-to-r from-green-600 to-emerald-600 text-white rounded-lg font-semibold hover:from-green-700 hover:to-emerald-700 transition-all"
                >
                  Finish Capturing
                  <ChevronRight className="w-5 h-5" />
                </button>
              )}
            </div>
          </div>

        </div>
      </div>
    </div>
  );
}
