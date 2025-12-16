import {
  Brain,
  Zap,
  Eye,
  Cpu,
  TrendingUp,
  Shield,
  Clock,
} from "lucide-react";

export default function HomePage({ onTrain, onAnalyze }) {
  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-950 via-gray-900 to-gray-950">

      {/* ================= NAVBAR ================= */}
      <nav className="sticky top-0 z-40 backdrop-blur-md bg-gray-900/80 border-b border-gray-800">
        <div className="max-w-7xl mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-gradient-to-br from-cyan-500 to-blue-600 rounded-lg">
              <Brain className="w-5 h-5 text-white" />
            </div>
            <span className="text-xl font-bold text-white">
              Self Learning Vision System
            </span>
          </div>

          <div className="hidden md:flex items-center gap-6">
            <button className="text-gray-400 hover:text-white text-sm">Docs</button>
            <button className="text-gray-400 hover:text-white text-sm">API</button>
            <button className="text-gray-400 hover:text-white text-sm">Support</button>
          </div>
        </div>
      </nav>

      {/* ================= HERO ================= */}
      <section className="max-w-7xl mx-auto px-4 py-24 text-center">
        <div className="inline-flex items-center gap-2 px-4 py-2 bg-cyan-500/10 border border-cyan-500/50 rounded-full mb-8">
          <Zap className="w-4 h-4 text-cyan-400" />
          <span className="text-sm text-cyan-400 font-medium">
            AI-Powered Quality Control
          </span>
        </div>

        <h1 className="text-6xl md:text-7xl font-bold text-white mb-6">
          Detect Anomalies with
          <span className="block bg-gradient-to-r from-cyan-400 via-blue-500 to-teal-400 bg-clip-text text-transparent">
            Precision AI
          </span>
        </h1>

        <p className="text-xl text-gray-400 max-w-3xl mx-auto mb-12">
          One-Class Classification using PaDiM for industrial-grade anomaly detection.
        </p>

        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <button
            onClick={onTrain}
            className="px-8 py-4 bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-600 hover:to-blue-700 text-white font-semibold rounded-xl shadow-lg"
          >
            Start Training
          </button>
          <button
            onClick={onAnalyze}
            className="px-8 py-4 bg-gray-800 hover:bg-gray-700 text-white font-semibold rounded-xl border border-gray-700"
          >
            Test Detection
          </button>
        </div>
      </section>

      {/* ================= FEATURE CARDS ================= */}
      <section className="max-w-7xl mx-auto px-4 mb-24 grid grid-cols-1 md:grid-cols-3 gap-6">
        <Feature icon={Eye} title="Real-time Detection" desc="Instant image analysis using deep learning." />
        <Feature icon={Cpu} title="One-Class Learning" desc="Train using only good samples (PaDiM)." />
        <Feature icon={TrendingUp} title="High Accuracy" desc="Minimal false positives in production." />
      </section>

      {/* ================= HOW IT WORKS ================= */}
      <section className="max-w-7xl mx-auto px-4 mb-24">
        <h2 className="text-4xl font-bold text-white text-center mb-12">
          How It Works
        </h2>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          <Step step="1" title="Train Your Model" />
          <Step step="2" title="Analyze Test Images" />
          <Step step="3" title="Get Visual Results" />
        </div>
      </section>

      {/* ================= PRODUCTION FEATURES ================= */}
      <section className="max-w-7xl mx-auto px-4 mb-24 grid grid-cols-1 md:grid-cols-2 gap-12 items-center">
        <div>
          <h2 className="text-4xl font-bold text-white mb-6">
            Production-Ready Features
          </h2>

          <ul className="space-y-4">
            <List icon={Shield} title="Enterprise-grade Security" />
            <List icon={Clock} title="Minimal Training Time" />
            <List icon={Eye} title="Anomaly Heatmaps & Depth Vision" />
            <List icon={Cpu} title="Advanced ML with PaDiM" />
          </ul>
        </div>

        <div className="bg-gray-800/40 border border-gray-700 rounded-2xl p-12 flex items-center justify-center">
          <Brain className="w-24 h-24 text-cyan-400 opacity-80" />
        </div>
      </section>

      {/* ================= USE CASES ================= */}
      <section className="max-w-7xl mx-auto px-4 mb-24 grid grid-cols-1 md:grid-cols-2 gap-8">
        <UseCase title="For Manufacturing" items={[
          "Surface defect detection",
          "Automated quality checks",
          "Reduced manual inspection",
          "Consistent production quality",
        ]} />

        <UseCase title="For Researchers" items={[
          "PaDiM-based experimentation",
          "Visual explainability",
          "Dataset-driven training",
          "Academic & industrial ready",
        ]} />
      </section>

      {/* ================= CTA ================= */}
      <section className="max-w-7xl mx-auto px-4 mb-24">
        <div className="bg-gradient-to-r from-cyan-500/10 via-blue-500/10 to-teal-500/10 border border-cyan-500/30 rounded-2xl p-12 text-center">
          <h2 className="text-4xl font-bold text-white mb-6">
            Ready to Transform Quality Control?
          </h2>
          <p className="text-gray-300 mb-8">
            Deploy AI-powered anomaly detection in minutes.
          </p>
          <button
            onClick={onTrain}
            className="px-8 py-4 bg-gradient-to-r from-cyan-500 to-blue-600 text-white font-semibold rounded-xl shadow-lg"
          >
            Get Started Now
          </button>
        </div>
      </section>

      {/* ================= FOOTER ================= */}
      <footer className="border-t border-gray-800 bg-gray-900/50 backdrop-blur-sm">
        <div className="max-w-7xl mx-auto px-4 py-12 grid grid-cols-1 md:grid-cols-4 gap-8 text-gray-400 text-sm">
          <div>
            <div className="flex items-center gap-2 mb-4">
              <Brain className="w-5 h-5 text-cyan-400" />
              <span className="font-bold text-white">SLVS</span>
            </div>
            <p>Industrial anomaly detection powered by AI.</p>
          </div>

          <FooterCol title="Product" items={["Features", "Docs", "API"]} />
          <FooterCol title="Resources" items={["Blog", "Support", "Guides"]} />
          <FooterCol title="Company" items={["About", "Contact", "Privacy"]} />
        </div>

        <div className="border-t border-gray-800 py-6 text-center text-gray-500 text-xs">
          © 2024 Self Learning Vision System · Powered by PaDiM
        </div>
      </footer>
    </div>
  );
}

/* ================= HELPERS ================= */

function Feature({ icon: Icon, title, desc }) {
  return (
    <div className="bg-gray-800/40 border border-gray-700 rounded-xl p-6">
      <Icon className="w-8 h-8 text-cyan-400 mb-4" />
      <h3 className="text-lg font-semibold text-white mb-2">{title}</h3>
      <p className="text-gray-400 text-sm">{desc}</p>
    </div>
  );
}

function Step({ step, title }) {
  return (
    <div>
      <div className="w-12 h-12 mb-4 rounded-full bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center text-white font-bold">
        {step}
      </div>
      <h3 className="text-xl font-semibold text-white mb-2">{title}</h3>
      <p className="text-gray-400">
        Simple workflow optimized for industry use.
      </p>
    </div>
  );
}

function List({ icon: Icon, title }) {
  return (
    <li className="flex items-center gap-3">
      <Icon className="w-5 h-5 text-cyan-400" />
      <span className="text-gray-300">{title}</span>
    </li>
  );
}

function UseCase({ title, items }) {
  return (
    <div className="bg-gray-800/40 border border-gray-700 rounded-xl p-8">
      <h3 className="text-xl font-bold text-white mb-4">{title}</h3>
      <ul className="space-y-2 text-gray-400 text-sm">
        {items.map((i) => (
          <li key={i}>• {i}</li>
        ))}
      </ul>
    </div>
  );
}

function FooterCol({ title, items }) {
  return (
    <div>
      <h4 className="text-white font-semibold mb-4">{title}</h4>
      <ul className="space-y-2">
        {items.map((i) => (
          <li key={i} className="hover:text-white cursor-pointer">
            {i}
          </li>
        ))}
      </ul>
    </div>
  );
}
