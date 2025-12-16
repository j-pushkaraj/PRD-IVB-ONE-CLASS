export default function StatusBadge({ status }) {
  const isGood = status === 'GOOD';

  return (
    <span
      className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold ${
        isGood
          ? 'bg-green-500/20 text-green-400 border border-green-500/50'
          : 'bg-red-500/20 text-red-400 border border-red-500/50'
      }`}
    >
      {status}
    </span>
  );
}
