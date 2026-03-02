// import { useState, useEffect, useRef } from "react";
// import {
//   Play,
//   Square,
//   Circle,
//   CheckCircle,
//   StopCircle,
// } from "lucide-react";

// const API_BASE_URL = "http://localhost:5003";

// export default function Inspection({
//   isModelTrained = true,
//   onInspectionResult = () => {},
// }) {
//   const [isAutoCapture, setIsAutoCapture] = useState(false);
//   const [capturedImages, setCapturedImages] = useState([]);
//   const [isInspecting, setIsInspecting] = useState(false);
//   const [result, setResult] = useState(null);

//   const autoIntervalRef = useRef(null);

//   /* ---------------- CAPTURE IMAGE FROM PI BACKEND ---------------- */
//   const captureImage = async () => {
//     try {
//       const res = await fetch(`${API_BASE_URL}/capture`);
//       if (!res.ok) throw new Error("Capture failed");

//       const blob = await res.blob();

//       const reader = new FileReader();
//       reader.onloadend = () => {
//         setCapturedImages((prev) => [...prev.slice(-4), reader.result]);
//       };
//       reader.readAsDataURL(blob);
//     } catch (err) {
//       alert("Failed to capture from Raspberry Pi camera");
//     }
//   };

//   /* ---------------- AUTO CAPTURE ---------------- */
//   useEffect(() => {
//     if (isAutoCapture) {
//       autoIntervalRef.current = setInterval(() => {
//         captureImage();
//       }, 2000);
//     } else {
//       clearInterval(autoIntervalRef.current);
//     }

//     return () => clearInterval(autoIntervalRef.current);
//   }, [isAutoCapture]);

//   /* ---------------- RUN INSPECTION ---------------- */
//   const runInspection = async () => {
//     if (capturedImages.length === 0) return;

//     setIsInspecting(true);

//     try {
//       const base64 = capturedImages[capturedImages.length - 1];
//       const byteString = atob(base64.split(",")[1]);
//       const mimeString = base64.split(",")[0].split(":")[1].split(";")[0];

//       const ab = new ArrayBuffer(byteString.length);
//       const ia = new Uint8Array(ab);

//       for (let i = 0; i < byteString.length; i++) {
//         ia[i] = byteString.charCodeAt(i);
//       }

//       const blob = new Blob([ab], { type: mimeString });

//       const formData = new FormData();
//       formData.append("file", blob, "capture.jpg");

//       const res = await fetch(`${API_BASE_URL}/predict`, {
//         method: "POST",
//         body: formData,
//       });

//       if (!res.ok) throw new Error("Prediction failed");

//       const data = await res.json();

//       const finalResult = {
//         status: data.status,
//         confidence: data.score,
//         dispatch:
//           data.status === "GOOD"
//             ? "OK TO DISPATCH"
//             : "NOT OK TO DISPATCH",
//       };

//       setResult(finalResult);
//       onInspectionResult(finalResult);
//     } catch (err) {
//       alert("Inspection failed");
//     }

//     setIsInspecting(false);
//   };

//   /* ---------------- MODEL NOT TRAINED ---------------- */
//   if (!isModelTrained) {
//     return (
//       <div className="min-h-screen bg-black flex items-center justify-center text-white">
//         <h2 className="text-2xl">Model Not Trained</h2>
//       </div>
//     );
//   }

//   /* ---------------- UI ---------------- */
//   return (
//     <div className="min-h-screen bg-black pt-24 pb-12 text-white">
//       <div className="max-w-6xl mx-auto px-6">
//         <h1 className="text-4xl font-bold mb-8">
//           Raspberry Pi Inspection Mode
//         </h1>

//         <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
//           {/* IMAGE PREVIEW */}
//           <div className="lg:col-span-2 bg-[#111] rounded-xl border border-[#222] p-4 flex items-center justify-center">
//             {capturedImages.length > 0 ? (
//               <img
//                 src={capturedImages[capturedImages.length - 1]}
//                 alt="Captured"
//                 className="max-h-[400px] rounded-lg"
//               />
//             ) : (
//               <div className="text-gray-500">
//                 No image captured
//               </div>
//             )}
//           </div>

//           {/* CONTROLS */}
//           <div className="bg-[#111] rounded-xl border border-[#222] p-6 space-y-4">
//             <button
//               onClick={captureImage}
//               className="w-full bg-blue-600 py-3 rounded-lg flex justify-center gap-2"
//             >
//               <Circle /> Capture From Pi
//             </button>

//             <button
//               onClick={() => setIsAutoCapture(!isAutoCapture)}
//               className="w-full bg-purple-600 py-3 rounded-lg flex justify-center gap-2"
//             >
//               {isAutoCapture ? <Square /> : <Play />}
//               {isAutoCapture ? "Stop Auto Capture" : "Start Auto Capture"}
//             </button>

//             <button
//               onClick={runInspection}
//               disabled={isInspecting}
//               className="w-full bg-green-600 py-3 rounded-lg flex justify-center gap-2 disabled:opacity-50"
//             >
//               {isInspecting ? "Inspecting..." : <><CheckCircle /> Run Inspection</>}
//             </button>

//             <button
//               onClick={() => {
//                 setCapturedImages([]);
//                 setResult(null);
//               }}
//               className="w-full bg-red-600 py-3 rounded-lg flex justify-center gap-2"
//             >
//               <StopCircle /> Clear
//             </button>

//             <div className="text-sm text-gray-400 pt-4 border-t border-[#222]">
//               Captured: {capturedImages.length}
//             </div>
//           </div>
//         </div>

//         {/* RESULT */}
//         {result && (
//           <div
//             className={`mt-10 p-8 rounded-xl border-2 ${
//               result.status === "GOOD"
//                 ? "border-green-500 bg-green-500/10"
//                 : "border-red-500 bg-red-500/10"
//             }`}
//           >
//             <h2
//               className={`text-3xl font-bold mb-3 ${
//                 result.status === "GOOD"
//                   ? "text-green-400"
//                   : "text-red-400"
//               }`}
//             >
//               {result.dispatch}
//             </h2>

//             <p className="text-gray-300">
//               Confidence: {(result.confidence * 100).toFixed(1)}%
//             </p>
//           </div>
//         )}
//       </div>
//     </div>
//   );
// }















import { useState, useEffect, useRef } from "react";
import { Play, Square, Circle, CheckCircle, StopCircle } from "lucide-react";

const API_BASE_URL = "http://localhost:5003";

export default function Inspection() {
  const [capturedImages, setCapturedImages] = useState([]);
  const [isAutoCapture, setIsAutoCapture] = useState(false);
  const [isInspecting, setIsInspecting] = useState(false);
  const [result, setResult] = useState(null);
  const autoRef = useRef(null);

  // ---------- CAPTURE FROM PI ----------
  const captureImage = async () => {
    try {
      const res = await fetch(`${API_BASE_URL}/capture`, { method: "POST" });
      const data = await res.json();

      const imgUrl = `${API_BASE_URL}/static/images/${data.filename}?t=${Date.now()}`;
      setCapturedImages(prev => [...prev.slice(-4), imgUrl]);
    } catch {
      alert("Failed to capture from Raspberry Pi camera");
    }
  };

  // ---------- AUTO CAPTURE ----------
  useEffect(() => {
    if (isAutoCapture) autoRef.current = setInterval(captureImage, 2000);
    else clearInterval(autoRef.current);
    return () => clearInterval(autoRef.current);
  }, [isAutoCapture]);

  // ---------- INSPECTION ----------
  const runInspection = async () => {
    if (!capturedImages.length) return;
    setIsInspecting(true);

    try {
      const blob = await fetch(capturedImages.at(-1)).then(r => r.blob());
      const formData = new FormData();
      formData.append("file", blob);

      const res = await fetch(`${API_BASE_URL}/predict`, {
        method: "POST",
        body: formData,
      });

      const data = await res.json();

      setResult({
        dispatch: data.status === "GOOD" ? "🟢 OK TO DISPATCH" : "🔴 NOT OK",
        score: data.score,
      });
    } catch {
      alert("Inspection failed");
    }

    setIsInspecting(false);
  };

  return (
    <div className="min-h-screen bg-black text-white pt-24">
      <div className="max-w-6xl mx-auto p-6">
        <h1 className="text-4xl font-bold mb-8">Raspberry Pi Inspection Mode</h1>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 bg-[#111] p-4 rounded-xl border border-[#222] flex justify-center items-center">
            {capturedImages.length ? (
              <img src={capturedImages.at(-1)} className="max-h-[420px] rounded" />
            ) : (
              <span className="text-gray-500">No image captured</span>
            )}
          </div>

          <div className="bg-[#111] p-6 rounded-xl border border-[#222] space-y-4">
            <button onClick={captureImage} className="w-full bg-blue-600 py-3 rounded-lg flex justify-center gap-2">
              <Circle /> Capture From Pi
            </button>

            <button onClick={() => setIsAutoCapture(!isAutoCapture)} className="w-full bg-purple-600 py-3 rounded-lg flex justify-center gap-2">
              {isAutoCapture ? <Square /> : <Play />}
              {isAutoCapture ? "Stop Auto Capture" : "Start Auto Capture"}
            </button>

            <button onClick={runInspection} disabled={isInspecting} className="w-full bg-green-600 py-3 rounded-lg">
              {isInspecting ? "Inspecting..." : "Run Inspection"}
            </button>

            <button onClick={() => { setCapturedImages([]); setResult(null); }} className="w-full bg-red-600 py-3 rounded-lg">
              <StopCircle /> Clear
            </button>
          </div>
        </div>

        {result && (
          <div className="mt-10 p-8 border-2 rounded-xl border-green-500 bg-green-500/10">
            <h2 className="text-3xl font-bold">{result.dispatch}</h2>
            <p>Confidence: {(result.score * 100).toFixed(1)}%</p>
          </div>
        )}
      </div>
    </div>
  );
}