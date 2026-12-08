export default function StatCard({ title, value, subtitle, icon: Icon, accent = 'teal' }) {
  const accentMap = {
    teal: 'bg-teal-50 text-teal-700 border-teal-100',
    emerald: 'bg-emerald-50 text-emerald-700 border-emerald-100',
    amber: 'bg-amber-50 text-amber-700 border-amber-100',
    slate: 'bg-slate-100 text-slate-700 border-slate-200',
  };

  return (
    <div className="card-surface p-5 flex items-start justify-between gap-4 hover:border-teal-200 transition">
      <div>
        <p className="text-xs font-medium uppercase tracking-wider text-slate-500">{title}</p>
        <p className="text-2xl font-bold text-slate-900 mt-1.5">{value}</p>
        {subtitle && <p className="text-xs text-slate-500 mt-1">{subtitle}</p>}
      </div>
      {Icon && (
        <div className={`p-2.5 rounded-xl border ${accentMap[accent] || accentMap.teal}`}>
          <Icon className="w-5 h-5" />
        </div>
      )}
    </div>
  );
}
