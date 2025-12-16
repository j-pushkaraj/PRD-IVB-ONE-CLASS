import { useState } from "react";
import HomePage from "./pages/HomePage";
import TrainingPage from "./pages/TrainingPage";
import AnalyzePage from "./pages/AnalyzePage";
import ResultPage from "./pages/ResultPage";

export default function App() {
  const [page, setPage] = useState("home");
  const [result, setResult] = useState(null);

  /* ---------------- TRAIN PAGE ---------------- */
  if (page === "train") {
    return (
      <TrainingPage
        onBack={() => setPage("home")}
        onTrained={() => setPage("analyze")} // ✅ AUTO REDIRECT AFTER TRAIN
      />
    );
  }

  /* ---------------- ANALYZE PAGE ---------------- */
  if (page === "analyze") {
    return (
      <AnalyzePage
        onBack={() => setPage("home")}
        onAnalyze={(res) => {
          setResult(res);
          setPage("result");
        }}
      />
    );
  }

  /* ---------------- RESULT PAGE ---------------- */
  if (page === "result") {
    return (
      <ResultPage
        result={result}
        onBackAnalyze={() => setPage("analyze")}
        onBackHome={() => setPage("home")}
      />
    );
  }

  /* ---------------- HOME PAGE ---------------- */
  return (
    <HomePage
      onTrain={() => setPage("train")}
      onAnalyze={() => setPage("analyze")}
    />
  );
}
