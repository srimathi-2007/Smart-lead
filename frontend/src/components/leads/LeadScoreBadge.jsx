export default function LeadScoreBadge({ score, category }) {
  if (score === null || score === undefined) {
    return (
      <span className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium bg-slate-100 text-slate-600">
        Unscored
      </span>
    );
  }

  const styleMap = {
    'High Potential': 'bg-teal-100 text-teal-800 border-teal-200',
    'Medium Potential': 'bg-amber-100 text-amber-800 border-amber-200',
    'Low Potential': 'bg-slate-100 text-slate-700 border-slate-200',
  };

  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold border ${
        styleMap[category] || styleMap['Low Potential']
      }`}
    >
      <span>{score}/100</span>
      <span className="opacity-80">• {category}</span>
    </span>
  );
}
