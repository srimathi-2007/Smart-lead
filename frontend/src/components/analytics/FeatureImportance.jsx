import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from 'recharts';
import { formatFeatureName } from '../../utils/formatters';

export default function FeatureImportance({ data = [], title = 'Top Predictive Features' }) {
  const chartData = data.slice(0, 12).map((item) => ({
    label: formatFeatureName(item.feature).slice(0, 28),
    value: item.importance ?? item.mean_abs_shap ?? 0,
  }));

  return (
    <div className="card-surface p-5">
      <div className="mb-4">
        <h3 className="text-base font-semibold text-slate-900">{title}</h3>
        <p className="text-xs text-slate-500">Normalized driver weights from the active ML model</p>
      </div>
      <div className="h-80">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={chartData} layout="vertical" margin={{ top: 5, right: 20, left: 20, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
            <XAxis type="number" tick={{ fontSize: 11 }} />
            <YAxis dataKey="label" type="category" width={160} tick={{ fontSize: 11 }} />
            <Tooltip contentStyle={{ borderRadius: '0.75rem', borderColor: '#cbd5e1' }} />
            <Bar dataKey="value" fill="#0d9488" radius={[0, 6, 6, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
