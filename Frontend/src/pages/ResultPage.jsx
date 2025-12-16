import ResultNotification from '../components/ResultNotification';
import ResultGallery from '../components/ResultGallery';
import StatusBadge from '../components/StatusBadge';
import { ArrowLeft } from 'lucide-react';

export default function ResultPage({ result, onBack }) {
  if (!result) return null;

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900">

      {/* Floating Notification */}
      <ResultNotification status={result.status} />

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

          <h1 className="text-3xl md:text-4xl font-bold text-white text-center flex-1">
            Inspection Result
          </h1>

          <div className="w-20" />
        </div>

        {/* Metrics Section */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
          {/* Score */}
          <div className="bg-gray-800/60 backdrop-blur rounded-xl border border-gray-700 p-6">
            <p className="text-sm text-gray-400 mb-1">Anomaly Score</p>
            <p className="text-3xl font-bold text-white">
              {result.score.toFixed(2)}
            </p>
          </div>

          {/* Threshold */}
          <div className="bg-gray-800/60 backdrop-blur rounded-xl border border-gray-700 p-6">
            <p className="text-sm text-gray-400 mb-1">Threshold</p>
            <p className="text-3xl font-bold text-white">
              {result.threshold.toFixed(2)}
            </p>
          </div>

          {/* Status */}
          <div className="bg-gray-800/60 backdrop-blur rounded-xl border border-gray-700 p-6">
            <p className="text-sm text-gray-400 mb-2">Final Decision</p>
            <StatusBadge status={result.status} />
          </div>
        </div>

        {/* Divider */}
        <div className="border-t border-gray-700 mb-10" />

        {/* Image Gallery */}
        <ResultGallery
          status={result.status}
          images={{
            originalImage: result.originalImage,
            depthImage: result.depthImage,
            heatmap: result.heatmap,
            detectionImage: result.detectionImage
          }}
        />
      </div>
    </div>
  );
}
