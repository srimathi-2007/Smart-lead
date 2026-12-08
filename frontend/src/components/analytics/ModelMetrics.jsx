export default function ModelMetrics({ metrics, modelName, version }) {
  if (!metrics) return null;

  const cards = [
    { label: 'ROC-AUC', value: metrics.roc_auc?.toFixed(4) },
    { label: 'Accuracy', value: `${(metrics.accuracy * 100).toFixed(2)}%` },
    { label: 'Precision', value: `${(metrics.precision * 100).toFixed(2)}%` },
    { label: 'Recall', value: `${(metrics.recall * 100).toFixed(2)}%` },
    { label: 'F1 Score', value: metrics.f1_score?.toFixed(4) },
    { label: 'PR-AUC', value: metrics.pr_auc?.toFixed(4) },
  ];

  return (
    <div className="card-surface p-5 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h3 className="text-base font-semibold text-slate-900">Held-Out Test Evaluation Metrics</h3>
          <p className="text-xs text-slate-500">
            Active Model: <strong className="text-teal-700">{modelName}</strong> ({version})
          </p>
        </div>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
        {cards.map((c) => (
          <div key={c.label} className="p-3.5 rounded-xl bg-teal-50/60 border border-teal-100">
            <p className="text-xs text-teal-800 font-medium">{c.label}</p>
            <p className="text-lg font-bold text-slate-900 mt-1">{c.value ?? '—'}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
