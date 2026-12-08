import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ReferenceLine,
} from 'recharts';

export default function RocCurve({ curves }) {
  if (!curves?.roc_curve) return null;

  return (
    <div className="card-surface p-5">
      <div className="mb-4 flex items-center justify-between">
        <div>
          <h3 className="text-base font-semibold text-slate-900">ROC Curve (Test Split)</h3>
          <p className="text-xs text-slate-500">True Positive Rate vs False Positive Rate</p>
        </div>
        <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-teal-50 text-teal-800 border border-teal-200">
          AUC: {curves.roc_auc}
        </span>
      </div>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={curves.roc_curve} margin={{ top: 10, right: 16, left: 0, bottom: 10 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
            <XAxis dataKey="fpr" type="number" domain={[0, 1]} tick={{ fontSize: 11 }} label={{ value: 'FPR', position: 'insideBottom', offset: -4, fontSize: 11 }} />
            <YAxis dataKey="tpr" type="number" domain={[0, 1]} tick={{ fontSize: 11 }} />
            <Tooltip formatter={(v) => Number(v).toFixed(3)} />
            <ReferenceLine
              segment={[{ x: 0, y: 0 }, { x: 1, y: 1 }]}
              stroke="#94a3b8"
              strokeDasharray="4 4"
            />
            <Line type="monotone" dataKey="tpr" stroke="#0d9488" strokeWidth={2.5} dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
