import { Link } from 'react-router-dom';
import LeadScoreBadge from '../leads/LeadScoreBadge';
import { formatProbability } from '../../utils/formatters';

export default function RecentLeads({ leads = [] }) {
  return (
    <div className="card-surface overflow-hidden">
      <div className="px-5 py-4 border-b border-slate-200 flex items-center justify-between">
        <div>
          <h3 className="text-base font-semibold text-slate-900">Recent &amp; Prioritized Leads</h3>
          <p className="text-xs text-slate-500">Latest student enquiries and scored records</p>
        </div>
        <Link to="/leads" className="text-xs font-semibold text-teal-700 hover:text-teal-900">
          View All Leads →
        </Link>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-sm text-left">
          <thead className="bg-slate-50 text-xs uppercase text-slate-500 border-b border-slate-200">
            <tr>
              <th className="px-5 py-3">Lead</th>
              <th className="px-4 py-3">Source</th>
              <th className="px-4 py-3">Visits</th>
              <th className="px-4 py-3">Time (s)</th>
              <th className="px-4 py-3">Probability</th>
              <th className="px-4 py-3">Score &amp; Segment</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {leads.map((lead) => (
              <tr key={lead.id} className="hover:bg-teal-50/40 transition">
                <td className="px-5 py-3 font-medium text-slate-900">
                  <Link to={`/leads/${lead.id}`} className="hover:text-teal-700">
                    {lead.full_name}
                  </Link>
                </td>
                <td className="px-4 py-3 text-slate-600">{lead.lead_source}</td>
                <td className="px-4 py-3 text-slate-600">{lead.total_visits}</td>
                <td className="px-4 py-3 text-slate-600">{lead.time_spent}</td>
                <td className="px-4 py-3 text-slate-700 font-medium">
                  {formatProbability(lead.conversion_probability)}
                </td>
                <td className="px-4 py-3">
                  <LeadScoreBadge score={lead.lead_score} category={lead.lead_category} />
                </td>
              </tr>
            ))}
            {leads.length === 0 && (
              <tr>
                <td colSpan={6} className="px-5 py-8 text-center text-slate-500">
                  No leads available yet.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
