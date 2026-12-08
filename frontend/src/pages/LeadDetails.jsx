import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowLeft, MessageSquarePlus } from 'lucide-react';
import DashboardLayout from '../layouts/DashboardLayout';
import LeadDetailsView from '../components/leads/LeadDetails';
import Loader from '../components/common/Loader';
import Notification from '../components/common/Notification';
import { leadService } from '../services/leadService';

export default function LeadDetails() {
  const { id } = useParams();
  const [detail, setDetail] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [followUp, setFollowUp] = useState({
    action_type: 'follow_up_call',
    description: '',
    sales_status: 'Contacted',
    converted: '',
  });
  const [submitting, setSubmitting] = useState(false);

  const loadDetail = async () => {
    setLoading(true);
    try {
      const data = await leadService.getLeadDetail(id);
      setDetail(data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load lead details.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDetail();
  }, [id]);

  const handleFollowUp = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setError('');
    setSuccess('');
    try {
      const payload = {
        action_type: followUp.action_type,
        description: followUp.description,
        sales_status: followUp.sales_status || null,
        converted: followUp.converted === '' ? null : Number(followUp.converted),
      };
      await leadService.addFollowUp(id, payload);
      setFollowUp((prev) => ({ ...prev, description: '' }));
      setSuccess('Follow-up activity logged and lead status updated.');
      await loadDetail();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to record follow-up.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <DashboardLayout title="Lead Intelligence Detail">
      <Link to="/leads" className="inline-flex items-center gap-1.5 text-sm font-medium text-teal-700 hover:text-teal-900">
        <ArrowLeft className="w-4 h-4" />
        Back to Lead Management
      </Link>

      <Notification type="error" message={error} onClose={() => setError('')} />
      <Notification type="success" message={success} onClose={() => setSuccess('')} />

      {loading ? (
        <Loader message="Loading lead profile and SHAP drivers..." />
      ) : (
        detail && (
          <>
            <LeadDetailsView lead={detail.lead} activities={detail.activities} />

            <div className="card-surface p-5 space-y-4">
              <div className="flex items-center gap-2">
                <MessageSquarePlus className="w-5 h-5 text-teal-600" />
                <h3 className="text-base font-semibold text-slate-900">Record Sales Follow-Up &amp; Outcome</h3>
              </div>
              <form onSubmit={handleFollowUp} className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div>
                  <label className="block text-xs font-medium text-slate-700 mb-1">Activity Type</label>
                  <select
                    value={followUp.action_type}
                    onChange={(e) => setFollowUp({ ...followUp, action_type: e.target.value })}
                    className="w-full px-3 py-2 text-sm border border-slate-200 rounded-xl"
                  >
                    <option value="follow_up_call">Counselor Phone Call</option>
                    <option value="demo_scheduled">Course Demo Scheduled</option>
                    <option value="email_sent">Follow-up Email Sent</option>
                    <option value="enrollment_closed">Enrollment Outcome Recorded</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-700 mb-1">Sales Status</label>
                  <select
                    value={followUp.sales_status}
                    onChange={(e) => setFollowUp({ ...followUp, sales_status: e.target.value })}
                    className="w-full px-3 py-2 text-sm border border-slate-200 rounded-xl"
                  >
                    <option value="New">New</option>
                    <option value="Contacted">Contacted</option>
                    <option value="Qualified">Qualified</option>
                    <option value="Enrolled">Enrolled</option>
                    <option value="Lost">Lost</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-700 mb-1">Conversion Outcome (for retraining)</label>
                  <select
                    value={followUp.converted}
                    onChange={(e) => setFollowUp({ ...followUp, converted: e.target.value })}
                    className="w-full px-3 py-2 text-sm border border-slate-200 rounded-xl"
                  >
                    <option value="">Pending</option>
                    <option value="1">Converted (Enrolled)</option>
                    <option value="0">Not Converted</option>
                  </select>
                </div>
                <div className="md:col-span-3">
                  <label className="block text-xs font-medium text-slate-700 mb-1">Counselor Notes</label>
                  <textarea
                    required
                    rows={2}
                    value={followUp.description}
                    onChange={(e) => setFollowUp({ ...followUp, description: e.target.value })}
                    placeholder="Summarize student discussion, course interest, and next steps..."
                    className="w-full px-3 py-2 text-sm border border-slate-200 rounded-xl focus:ring-2 focus:ring-teal-500 focus:outline-none"
                  />
                </div>
                <div className="md:col-span-3 flex justify-end">
                  <button
                    type="submit"
                    disabled={submitting}
                    className="px-5 py-2 rounded-xl text-sm font-semibold bg-teal-600 text-white hover:bg-teal-700 disabled:opacity-60"
                  >
                    {submitting ? 'Saving...' : 'Log Activity'}
                  </button>
                </div>
              </form>
            </div>
          </>
        )
      )}
    </DashboardLayout>
  );
}
