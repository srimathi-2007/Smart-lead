import { Eye, Pencil, Trash2 } from 'lucide-react';
import { Link } from 'react-router-dom';
import LeadScoreBadge from './LeadScoreBadge';
import { formatProbability } from '../../utils/formatters';

export default function LeadTable({ leads = [], onEdit, onDelete }) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm text-left">
        <thead className="bg-slate-50 text-xs uppercase text-slate-500 border-b border-slate-200">
          <tr>
            <th className="px-5 py-3">Lead ID</th>
            <th className="px-4 py-3">Lead Source</th>
            <th className="px-4 py-3">Visits</th>
            <th className="px-4 py-3">Time on Site</th>
            <th className="px-4 py-3">Last Activity</th>
            <th className="px-4 py-3">Probability</th>
            <th className="px-4 py-3">Score &amp; Category</th>
            <th className="px-4 py-3">Status</th>
            <th className="px-4 py-3 text-right">Actions</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100">
          {leads.map((lead) => {
            const pred = lead.latest_prediction;
            return (
              <tr key={lead.id} className="hover:bg-teal-50/40 transition">
                <td className="px-5 py-3">
                  <Link to={`/leads/${lead.id}`} className="font-semibold text-teal-800 hover:underline">
                    #{lead.lead_number}
                  </Link>
                  <p className="text-xs text-slate-500">{lead.full_name || 'Prospective Student'}</p>
                </td>
                <td className="px-4 py-3 text-slate-700">{lead.lead_source}</td>
                <td className="px-4 py-3 text-slate-600">{lead.total_visits}</td>
                <td className="px-4 py-3 text-slate-600">{lead.total_time_spent_on_website}s</td>
                <td className="px-4 py-3 text-slate-600 max-w-[160px] truncate">{lead.last_activity || '—'}</td>
                <td className="px-4 py-3 font-medium text-slate-800">
                  {pred ? formatProbability(pred.conversion_probability) : '—'}
                </td>
                <td className="px-4 py-3">
                  <LeadScoreBadge score={pred?.lead_score} category={pred?.lead_category} />
                </td>
                <td className="px-4 py-3">
                  <span className="px-2 py-0.5 rounded-md text-xs font-medium bg-slate-100 text-slate-700">
                    {lead.sales_status}
                  </span>
                </td>
                <td className="px-4 py-3 text-right">
                  <div className="inline-flex items-center gap-1">
                    <Link
                      to={`/leads/${lead.id}`}
                      className="p-1.5 rounded-lg text-slate-500 hover:text-teal-700 hover:bg-teal-50"
                      title="View Details"
                    >
                      <Eye className="w-4 h-4" />
                    </Link>
                    <button
                      type="button"
                      onClick={() => onEdit(lead)}
                      className="p-1.5 rounded-lg text-slate-500 hover:text-teal-700 hover:bg-teal-50"
                      title="Edit Lead"
                    >
                      <Pencil className="w-4 h-4" />
                    </button>
                    <button
                      type="button"
                      onClick={() => onDelete(lead)}
                      className="p-1.5 rounded-lg text-slate-500 hover:text-rose-700 hover:bg-rose-50"
                      title="Delete Lead"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </td>
              </tr>
            );
          })}
          {leads.length === 0 && (
            <tr>
              <td colSpan={9} className="px-5 py-10 text-center text-slate-500">
                No matching leads found.
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}
