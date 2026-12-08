import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from 'recharts';

export default function ConversionChart({ data = [] }) {
  return (
    <div className="card-surface p-5">
      <div className="mb-4">
        <h3 className="text-base font-semibold text-slate-900">Conversion Rate by Lead Source</h3>
        <p className="text-xs text-slate-500">Historical X Education conversion efficiency across acquisition channels</p>
      </div>
      <div className="h-72">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data} margin={{ top: 10, right: 16, left: 0, bottom: 20 }}>
            <defs>
              <linearGradient id="tealConv" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#0d9488" stopOpacity={0.35} />
                <stop offset="95%" stopColor="#0d9488" stopOpacity={0.02} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
            <XAxis dataKey="source" tick={{ fontSize: 11, fill: '#475569' }} angle={-15} textAnchor="end" height={50} />
            <YAxis tick={{ fontSize: 11, fill: '#475569' }} unit="%" />
            <Tooltip
              formatter={(value) => [`${value}%`, 'Conversion Rate']}
              contentStyle={{ borderRadius: '0.75rem', borderColor: '#cbd5e1' }}
            />
            <Area type="monotone" dataKey="conversion_rate" stroke="#0d9488" strokeWidth={2.5} fill="url(#tealConv)" />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
