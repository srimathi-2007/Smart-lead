import LeadScoreBadge from './LeadScoreBadge';
import { formatDate, formatFeatureName, formatProbability } from '../../utils/formatters';

export default function LeadDetails({ lead, activities = [] }) {
  if (!lead) return null;
  const pred = lead.latest_prediction;

  return (
    <div className="space-y-6">
      <div className="card-surface p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-3">
            <h2 className="text-xl font-bold text-slate-900">
              {lead.full_name || `Lead #${lead.lead_number}`}
            </h2>
            <span className="px-2.5 py-0.5 rounded-md text-xs font-medium bg-slate-100 text-slate-700">
              {lead.sales_status}
            </span>
          </div>
          <p className="text-sm text-slate-500 mt-1">
            Prospect ID: {lead.prospect_id} • Lead #{lead.lead_number} •{' '}
            {lead.is_historical ? 'Historical X Education Record' : 'Live CRM Lead'}
          </p>
        </div>

        <div className="flex flex-col items-start md:items-end gap-1.5">
          <LeadScoreBadge score={pred?.lead_score} category={pred?.lead_category} />
          <p className="text-xs text-slate-600">
            Conversion Probability:{' '}
            <strong className="text-slate-900">{formatProbability(pred?.conversion_probability)}</strong>
          </p>
        </div>
      </div>

      {pred?.recommended_action && (
        <div className="px-5 py-4 rounded-xl bg-teal-50 border border-teal-200 text-sm text-teal-900">
          <strong>Recommended Sales Action:</strong> {pred.recommended_action}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card-surface p-5 space-y-3">
          <h3 className="text-base font-semibold text-slate-900">Lead Profile &amp; Engagement</h3>
          <dl className="grid grid-cols-2 gap-3 text-sm">
            <div><dt className="text-xs text-slate-500">Lead Origin</dt><dd className="font-medium">{lead.lead_origin}</dd></div>
            <div><dt className="text-xs text-slate-500">Lead Source</dt><dd className="font-medium">{lead.lead_source}</dd></div>
            <div><dt className="text-xs text-slate-500">Total Visits</dt><dd className="font-medium">{lead.total_visits}</dd></div>
            <div><dt className="text-xs text-slate-500">Time on Website</dt><dd className="font-medium">{lead.total_time_spent_on_website} sec</dd></div>
            <div><dt className="text-xs text-slate-500">Page Views / Visit</dt><dd className="font-medium">{lead.page_views_per_visit}</dd></div>
            <div><dt className="text-xs text-slate-500">Last Activity</dt><dd className="font-medium">{lead.last_activity || '—'}</dd></div>
            <div><dt className="text-xs text-slate-500">Occupation</dt><dd className="font-medium">{lead.current_occupation || '—'}</dd></div>
            <div><dt className="text-xs text-slate-500">Specialization</dt><dd className="font-medium">{lead.specialization || '—'}</dd></div>
            <div><dt className="text-xs text-slate-500">Location</dt><dd className="font-medium">{[lead.city, lead.country].filter(Boolean).join(', ') || '—'}</dd></div>
            <div><dt className="text-xs text-slate-500">Historical Outcome</dt><dd className="font-medium">{lead.converted === 1 ? 'Converted (1)' : lead.converted === 0 ? 'Not Converted (0)' : 'Pending'}</dd></div>
          </dl>
        </div>

        <div className="card-surface p-5 space-y-3">
          <h3 className="text-base font-semibold text-slate-900">AI Feature Explanation (SHAP)</h3>
          {pred?.explanation_json?.length > 0 ? (
            <div className="space-y-2.5">
              {pred.explanation_json.map((item) => (
                <div key={item.feature} className="flex items-center justify-between text-sm py-1.5 border-b border-slate-100 last:border-0">
                  <span className="text-slate-700 font-medium">{formatFeatureName(item.feature)}</span>
                  <span
                    className={`px-2 py-0.5 rounded text-xs font-semibold ${
                      item.impact >= 0 ? 'bg-teal-50 text-teal-700' : 'bg-rose-50 text-rose-700'
                    }`}
                  >
                    {item.impact >= 0 ? '+' : ''}
                    {item.impact}
                  </span>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-sm text-slate-500">No SHAP explanation drivers stored for this record.</p>
          )}
        </div>
      </div>

      <div className="card-surface p-5">
        <h3 className="text-base font-semibold text-slate-900 mb-3">Sales Follow-Up &amp; Activity Log</h3>
        <div className="space-y-3">
          {activities.map((act) => (
            <div key={act.id} className="flex items-start justify-between gap-4 p-3 rounded-xl bg-slate-50 border border-slate-100 text-sm">
              <div>
                <span className="text-xs font-semibold uppercase tracking-wider text-teal-700">
                  {act.action_type.replaceAll('_', ' ')}
                </span>
                <p className="text-slate-800 mt-0.5">{act.description}</p>
              </div>
              <span className="text-xs text-slate-400 whitespace-nowrap">{formatDate(act.created_at)}</span>
            </div>
          ))}
          {activities.length === 0 && (
            <p className="text-sm text-slate-500">No follow-up activities recorded yet.</p>
          )}
        </div>
      </div>
    </div>
  );
}
