import { CheckCircle, XCircle } from 'lucide-react';

export default function ResultNotification({ status }) {
  const isGood = status === 'GOOD';

  return (
    <div className="fixed top-6 left-1/2 -translate-x-1/2 z-50">
      <div
        className={`flex items-center gap-3 px-6 py-4 rounded-xl shadow-2xl border backdrop-blur-md
          ${
            isGood
              ? 'bg-green-500/10 border-green-500/40 text-green-400'
              : 'bg-red-500/10 border-red-500/40 text-red-400'
          }
        `}
      >
        {isGood ? (
          <CheckCircle className="w-6 h-6" />
        ) : (
          <XCircle className="w-6 h-6" />
        )}

        <div>
          <p className="text-sm font-semibold tracking-wide">
            {isGood ? 'Product Passed Inspection' : 'Defect Detected'}
          </p>
          <p className="text-xs opacity-80">
            AI-based anomaly analysis completed
          </p>
        </div>
      </div>
    </div>
  );
}
