import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from 'recharts';

export default function LeadSourceChart({ data = [] }) {
  return (
    <div className="card-surface p-5">
      <div className="mb-4">
        <h3 className="text-base font-semibold text-slate-900">Lead Volume vs Enrolled Leads by Source</h3>
        <p className="text-xs text-slate-500">Top acquisition channels ranked by total prospective student enquiries</p>
      </div>
      <div className="h-72">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} margin={{ top: 10, right: 16, left: 0, bottom: 20 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
            <XAxis dataKey="source" tick={{ fontSize: 11, fill: '#475569' }} angle={-15} textAnchor="end" height={50} />
            <YAxis tick={{ fontSize: 11, fill: '#475569' }} />
            <Tooltip contentStyle={{ borderRadius: '0.75rem', borderColor: '#cbd5e1' }} />
            <Legend />
            <Bar dataKey="total" name="Total Leads" fill="#99f6e4" radius={[6, 6, 0, 0]} />
            <Bar dataKey="converted" name="Converted" fill="#0d9488" radius={[6, 6, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
