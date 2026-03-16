import { useState, useEffect, useRef } from "react";
import { Play, Square, Circle, CheckCircle, StopCircle, Trash2, Camera, ChevronRight } from "lucide-react";
import { useNavigate } from "react-router-dom";

import { API_BASE } from "../config";

export default function Inspection() {
  const navigate = useNavigate();
  const [capturedImages, setCapturedImages] = useState([]);
  const [selectedImgIndex, setSelectedImgIndex] = useState(null);
  const [isAutoCapture, setIsAutoCapture] = useState(false);
  const [isInspecting, setIsInspecting] = useState(false);
  const [result, setResult] = useState(null);
  const [cameraActive, setCameraActive] = useState(false);
  const [feedTimestamp, setFeedTimestamp] = useState(Date.now());
  const autoRef = useRef(null);

  // ---------- CAPTURE FROM PI ----------
  const captureImage = async (autoInspect = false) => {
    try {
      const res = await fetch(`${API_BASE}/capture`, { method: "POST" });
      const data = await res.json();

      const imgUrl = `${API_BASE}/static/images/${data.filename}?t=${Date.now()}`;
      setCapturedImages(prev => {
        const newList = [...prev, imgUrl];
        setSelectedImgIndex(newList.length - 1); // Select latest by default
        return newList;
      });
      setResult(null); // Clear previous result when new image is captured

      if (autoInspect) {
        runInspection(imgUrl);
      }
    } catch {
      alert("Failed to capture image");
    }
  };

  const deleteCaptured = (index) => {
    setCapturedImages(prev => {
      const newList = prev.filter((_, i) => i !== index);
      if (selectedImgIndex === index) {
        setSelectedImgIndex(newList.length > 0 ? newList.length - 1 : null);
        setResult(null);
      } else if (selectedImgIndex > index) {
        setSelectedImgIndex(selectedImgIndex - 1);
      }
      return newList;
    });
  };

  // 🧹 Cleanup on Unmount
  useEffect(() => {
    return () => {
      fetch(`${API_BASE}/stop_camera`, { method: "POST", keepalive: true }).catch(() => { });
    };
  }, []);

  // ---------- TOGGLE FEED ----------
  const toggleCameraFeed = async (active) => {
    if (active) {
      setCameraActive(true);
      try {
        await fetch(`${API_BASE}/start_camera`, { method: "POST" });
      } catch (err) {
        console.error("Failed to start camera:", err);
      }
    } else {
      setCameraActive(false);
      setIsAutoCapture(false);
      try {
        await fetch(`${API_BASE}/stop_camera`, { method: "POST" });
      } catch (err) {
        console.error("Failed to stop camera:", err);
      }
    }
  };

  // 📸 Fast snapshot polling (10 FPS like Camera.jsx)
  useEffect(() => {
    let interval;
    if (cameraActive) {
      interval = setInterval(() => {
        setFeedTimestamp(Date.now());
      }, 250);
    } else {
      clearInterval(interval);
    }
    return () => clearInterval(interval);
  }, [cameraActive]);

  // ---------- AUTO CAPTURE ----------
  useEffect(() => {
    if (isAutoCapture) autoRef.current = setInterval(() => captureImage(true), 2000); // Auto mode does auto inspect
    else clearInterval(autoRef.current);
    return () => clearInterval(autoRef.current);
  }, [isAutoCapture]);

  // ---------- INSPECTION ----------
  const runInspection = async (targetUrl = null) => {
    const imgUrl = targetUrl || (selectedImgIndex !== null ? capturedImages[selectedImgIndex] : null);
    if (!imgUrl) return;

    setIsInspecting(true);
    setResult(null);

    try {
      const blob = await fetch(imgUrl).then(r => r.blob());
      const formData = new FormData();
      formData.append("file", blob, "inspect.jpg");

      const res = await fetch(`${API_BASE}/predict`, {
        method: "POST",
        body: formData,
      });

      const data = await res.json();
      if (data.error) throw new Error(data.error);

      setResult({
        dispatch: data.status === "GOOD" ? "NORMAL" : "DEFECT DETECTED",
        score: data.score,
        is_anomaly: data.is_anomaly,
        heatmap_url: `${API_BASE}${data.heatmap_url}?t=${Date.now()}`,
        threshold: data.threshold
      });
    } catch (err) {
      alert("Inspection failed: " + err.message);
    }

    setIsInspecting(false);
  };

  const activeImg = selectedImgIndex !== null ? capturedImages[selectedImgIndex] : null;

  return (
    <div className="min-h-screen bg-black text-white pt-24 pb-20">
      <div className="max-w-6xl mx-auto p-6">
        <h1 className="text-4xl font-bold mb-8">Raspberry Pi Inspection Mode</h1>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">

          {/* Main Viewport */}
          <div className="lg:col-span-2 space-y-6">
            <div className="bg-[#0f0f0f] p-3 rounded-2xl border border-[#1f1f1f] aspect-video relative overflow-hidden flex justify-center items-center shadow-2xl">
              {cameraActive ? (
                <div className="relative w-full h-full">
                  <img
                    src={`${API_BASE}/snapshot?t=${feedTimestamp}`}
                    alt="Inspection Feed"
                    className="w-full h-full object-contain rounded-xl"
                    onError={(e) => {
                      e.target.style.display = 'none';
                      setTimeout(() => { e.target.style.display = 'block'; }, 500);
                    }}
                  />
                  <div className="absolute top-4 left-4 bg-red-600 px-3 py-1 rounded-full text-[10px] font-black tracking-widest animate-pulse border border-red-400">
                    LIVE
                  </div>
                </div>
              ) : activeImg ? (
                <div className="relative w-full h-full group">
                  <img src={activeImg} className="w-full h-full object-contain rounded-xl" />
                  <div className="absolute top-4 left-4 bg-blue-600 px-3 py-1 rounded-full text-[10px] font-black tracking-widest border border-blue-400">
                    INSPECTION TARGET
                  </div>
                </div>
              ) : (
                <div className="flex flex-col items-center gap-5">
                  <div className="w-20 h-20 bg-zinc-900 rounded-full flex items-center justify-center border border-zinc-800">
                    <Camera className="w-8 h-8 text-zinc-600" />
                  </div>
                  <div className="text-center">
                    <p className="text-gray-400 font-medium">Camera Hardware Locked</p>
                    <p className="text-zinc-600 text-sm mt-1">Start feed to begin acquisition</p>
                  </div>
                  <button
                    onClick={() => toggleCameraFeed(true)}
                    className="px-8 py-3 bg-blue-600 rounded-xl font-bold hover:bg-blue-700 transition-all shadow-lg shadow-blue-500/20 active:scale-95"
                  >
                    Start Live Feed
                  </button>
                </div>
              )}
            </div>

            {/* Thumbs / Captured List */}
            {capturedImages.length > 0 && (
              <div className="bg-[#0f0f0f] p-5 rounded-2xl border border-[#1f1f1f] space-y-4">
                <div className="flex justify-between items-center">
                  <h3 className="text-[10px] font-black text-zinc-500 uppercase tracking-[0.2em]">Captured Pipeline</h3>
                  <button onClick={() => { setCapturedImages([]); setSelectedImgIndex(null); setResult(null); }} className="text-[10px] text-zinc-600 hover:text-red-500 transition-colors uppercase font-bold tracking-widest">Clear Cache</button>
                </div>
                <div className="flex gap-4 overflow-x-auto pb-2 scrollbar-hide">
                  {capturedImages.map((url, idx) => (
                    <div
                      key={idx}
                      onClick={() => { setSelectedImgIndex(idx); runInspection(url); }}
                      className={`relative group flex-shrink-0 cursor-pointer transition-all duration-300 ${selectedImgIndex === idx ? "ring-2 ring-blue-500 p-0.5 rounded-lg" : "opacity-60 hover:opacity-100"
                        }`}
                    >
                      <img src={url} className="h-20 w-32 object-cover rounded-lg" />
                      <button
                        onClick={(e) => { e.stopPropagation(); deleteCaptured(idx); }}
                        className="absolute -top-2 -right-2 bg-red-600 p-1.5 rounded-full text-white shadow-lg opacity-0 group-hover:opacity-100 transition-opacity border border-red-400"
                      >
                        <Trash2 className="w-3 h-3" />
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Controls & Mini Results */}
          <div className="space-y-6">
            <div className="bg-[#0f0f0f] p-6 rounded-2xl border border-[#1f1f1f] space-y-5 shadow-xl">
              <div className="space-y-3">
                {cameraActive ? (
                  <>
                    <button onClick={() => captureImage(false)} className="w-full bg-blue-600 hover:bg-blue-700 py-4 rounded-xl font-bold flex items-center justify-center gap-2 transition-all shadow-lg shadow-blue-500/20">
                      <Circle className="w-5 h-5 fill-current" /> Capture Frame
                    </button>
                    <button onClick={() => captureImage(true)} className="w-full bg-emerald-600 hover:bg-emerald-700 py-4 rounded-xl font-bold flex items-center justify-center gap-2 transition-all shadow-lg shadow-emerald-500/20">
                      <CheckCircle className="w-5 h-5" /> Capture & Inspect
                    </button>
                    <button onClick={() => toggleCameraFeed(false)} className="w-full bg-zinc-900 hover:bg-zinc-800 py-4 rounded-xl font-bold flex items-center justify-center gap-2 border border-zinc-800 transition-all text-zinc-300">
                      <Square className="w-5 h-5" /> Stop Live Feed
                    </button>
                  </>
                ) : (
                  <button onClick={() => toggleCameraFeed(true)} className="w-full bg-blue-600 hover:bg-blue-700 py-4 rounded-xl font-bold flex items-center justify-center gap-2 transition-all shadow-lg shadow-blue-500/20">
                    <Play className="w-5 h-5 fill-current" /> Initialize Feed
                  </button>
                )}

                <button
                  onClick={() => setIsAutoCapture(!isAutoCapture)}
                  disabled={!cameraActive}
                  className={`w-full py-4 rounded-xl font-bold flex items-center justify-center gap-2 transition-all border ${isAutoCapture
                    ? "bg-red-600/10 border-red-500/50 text-red-500"
                    : "bg-purple-600/10 border-purple-500/50 text-purple-500 hover:bg-purple-600/20"
                    } disabled:opacity-20 disabled:cursor-not-allowed`}
                >
                  {isAutoCapture ? <Square className="w-5 h-5" /> : <Play className="w-5 h-5" />}
                  {isAutoCapture ? "Stop Auto Sequence" : "Start Auto Sequence"}
                </button>

                <div className="pt-5 border-t border-zinc-800">
                  <div className="text-[10px] text-zinc-600 font-black uppercase tracking-widest mb-3">Model Inference</div>
                  <button
                    onClick={runInspection}
                    disabled={isInspecting || selectedImgIndex === null}
                    className="w-full bg-emerald-600 hover:bg-emerald-700 disabled:bg-zinc-900 disabled:text-zinc-700 py-4 rounded-xl font-black uppercase tracking-widest flex items-center justify-center gap-3 transition-all shadow-lg shadow-emerald-900/10 border border-emerald-500/30"
                  >
                    {isInspecting ? (
                      <div className="w-5 h-5 border-2 border-white/20 border-t-white rounded-full animate-spin" />
                    ) : (
                      <><CheckCircle className="w-5 h-5" /> Run Inference</>
                    )}
                  </button>
                </div>
              </div>
            </div>

            {/* Vertical Result Stack (Parity with Laptop) */}
            {result && (
              <div className={`p-6 rounded-2xl border transition-all animate-in zoom-in-95 duration-500 ${result.is_anomaly
                ? "border-red-500 bg-red-500/5"
                : "border-emerald-500 bg-emerald-500/5"
                }`}>
                <div className="space-y-6">
                  <div>
                    <span className="text-zinc-500 text-[10px] uppercase tracking-widest font-black">AI Evaluation</span>
                    <h2 className={`text-3xl font-black mt-1 ${result.is_anomaly ? "text-red-500" : "text-emerald-500"}`}>
                      {result.dispatch}
                    </h2>
                  </div>

                  <div className="flex items-center gap-3">
                    <div className="px-3 py-1.5 bg-zinc-900/50 rounded-lg text-xs border border-zinc-800">
                      <span className="text-zinc-500 mr-2">Score:</span>
                      <span className="font-mono text-zinc-100 font-bold">{result.score.toFixed(4)}</span>
                    </div>
                    <div className="px-3 py-1.5 bg-zinc-900/50 rounded-lg text-xs border border-zinc-800">
                      <span className="text-zinc-500 mr-2">Limit:</span>
                      <span className="font-mono text-zinc-100 italic">{(result.threshold || 5.0).toFixed(2)}</span>
                    </div>
                  </div>

                  {result.heatmap_url && (
                    <div className="pt-6 border-t border-zinc-800/50">
                      <p className="text-[10px] text-zinc-500 mb-4 uppercase tracking-[0.2em] font-black">PatchCore Spatial Analysis</p>
                      <div className="relative rounded-xl overflow-hidden border border-zinc-800 bg-black group">
                        <img
                          src={result.heatmap_url}
                          alt="Heatmap"
                          className="w-full h-auto object-contain transition-transform duration-700 group-hover:scale-105"
                        />
                        <div className={`absolute top-2 right-2 px-2 py-0.5 rounded text-[8px] font-bold uppercase border ${result.is_anomaly ? "bg-red-500/20 border-red-500/50 text-red-500" : "bg-emerald-500/20 border-emerald-500/50 text-emerald-500"
                          }`}>
                          Result Mask
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}