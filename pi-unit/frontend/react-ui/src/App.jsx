// import { Routes, Route } from "react-router-dom";
// import Navigation from "./components/Navigation";

// import Home from "./pages/Home";
// import Camera from "./pages/Camera";
// import Dataset from "./pages/Dataset";
// import Inspection from "./pages/Inspection"

// export default function App() {
//   return (
//     <div className="min-h-screen bg-black text-white">
//       <Navigation />

//       <Routes>
//         <Route path="/" element={<Home />} />
//         <Route path="/camera" element={<Camera />} />
//         <Route path="/dataset" element={<Dataset />} />
//         <Route path="/inspection" element={<Inspection />} />
//       </Routes>
//     </div>
//   );
// }




import { useState } from "react";
import { Routes, Route } from "react-router-dom";
import Navigation from "./components/Navigation";

import Home from "./pages/Home";
import Camera from "./pages/Camera";
import Dataset from "./pages/Dataset";
import Inspection from "./pages/Inspection";

export default function App() {
  // Model state
  const [isModelTrained, setIsModelTrained] = useState(true); 
  const [threshold, setThreshold] = useState(0.5);

  // Handle inspection result
  const handleInspectionResult = (result) => {
    console.log("Inspection Result:", result);
  };

  return (
    <div className="min-h-screen bg-black text-white">
      <Navigation />

      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/camera" element={<Camera />} />
        <Route path="/dataset" element={<Dataset />} />

        <Route
          path="/inspection"
          element={
            <Inspection
              onNavigate={() => {}}
              isModelTrained={isModelTrained}
              threshold={threshold}
              onInspectionResult={handleInspectionResult}
            />
          }
        />
      </Routes>
    </div>
  );
}