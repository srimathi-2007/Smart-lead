export default function ConfusionMatrix({ data }) {
  if (!data) return null;
  const { tn = 0, fp = 0, fn = 0, tp = 0 } = data;
  const total = tn + fp + fn + tp || 1;

  return (
    <div className="card-surface p-5">
      <div className="mb-4">
        <h3 className="text-base font-semibold text-slate-900">Confusion Matrix (Test Split)</h3>
        <p className="text-xs text-slate-500">Actual vs Predicted lead conversions on held-out test set</p>
      </div>
      <div className="grid grid-cols-2 gap-3 max-w-md mx-auto">
        <div className="p-4 rounded-xl bg-teal-50 border border-teal-200 text-center">
          <p className="text-xs font-medium text-teal-800">True Negative (TN)</p>
          <p className="text-2xl font-bold text-slate-900 mt-1">{tn}</p>
          <p className="text-xs text-slate-500">{((tn / total) * 100).toFixed(1)}%</p>
        </div>
        <div className="p-4 rounded-xl bg-amber-50 border border-amber-200 text-center">
          <p className="text-xs font-medium text-amber-800">False Positive (FP)</p>
          <p className="text-2xl font-bold text-slate-900 mt-1">{fp}</p>
          <p className="text-xs text-slate-500">{((fp / total) * 100).toFixed(1)}%</p>
        </div>
        <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-center">
          <p className="text-xs font-medium text-rose-800">False Negative (FN)</p>
          <p className="text-2xl font-bold text-slate-900 mt-1">{fn}</p>
          <p className="text-xs text-slate-500">{((fn / total) * 100).toFixed(1)}%</p>
        </div>
        <div className="p-4 rounded-xl bg-teal-600 text-white text-center shadow-sm">
          <p className="text-xs font-medium text-teal-100">True Positive (TP)</p>
          <p className="text-2xl font-bold mt-1">{tp}</p>
          <p className="text-xs text-teal-100">{((tp / total) * 100).toFixed(1)}%</p>
        </div>
      </div>
    </div>
  );
}
