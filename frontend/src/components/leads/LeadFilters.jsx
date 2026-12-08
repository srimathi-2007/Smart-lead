import SearchBar from '../common/SearchBar';

export default function LeadFilters({ params, onChange }) {
  return (
    <div className="card-surface p-4 flex flex-wrap items-center gap-3">
      <SearchBar
        value={params.search || ''}
        onChange={(val) => onChange({ search: val })}
      />

      <select
        value={params.lead_category || ''}
        onChange={(e) => onChange({ lead_category: e.target.value })}
        className="px-3 py-2 text-sm bg-white border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-teal-500"
      >
        <option value="">All Categories</option>
        <option value="High Potential">High Potential (80–100)</option>
        <option value="Medium Potential">Medium Potential (50–79)</option>
        <option value="Low Potential">Low Potential (0–49)</option>
      </select>

      <select
        value={params.lead_source || ''}
        onChange={(e) => onChange({ lead_source: e.target.value })}
        className="px-3 py-2 text-sm bg-white border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-teal-500"
      >
        <option value="">All Sources</option>
        <option value="Google">Google</option>
        <option value="Direct Traffic">Direct Traffic</option>
        <option value="Olark Chat">Olark Chat</option>
        <option value="Organic Search">Organic Search</option>
        <option value="Reference">Reference</option>
        <option value="Welingak Website">Welingak Website</option>
        <option value="Referral Sites">Referral Sites</option>
      </select>

      <select
        value={params.sales_status || ''}
        onChange={(e) => onChange({ sales_status: e.target.value })}
        className="px-3 py-2 text-sm bg-white border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-teal-500"
      >
        <option value="">All Sales Statuses</option>
        <option value="New">New</option>
        <option value="Contacted">Contacted</option>
        <option value="Qualified">Qualified</option>
        <option value="Enrolled">Enrolled</option>
        <option value="Lost">Lost</option>
      </select>

      <select
        value={params.sort_by || 'score_desc'}
        onChange={(e) => onChange({ sort_by: e.target.value })}
        className="px-3 py-2 text-sm bg-white border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-teal-500"
      >
        <option value="score_desc">Highest Score First</option>
        <option value="score_asc">Lowest Score First</option>
        <option value="newest">Newest First</option>
      </select>
    </div>
  );
}
