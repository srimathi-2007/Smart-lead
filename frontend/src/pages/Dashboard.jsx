import { useEffect, useState } from 'react';
import {
  Users,
  Flame,
  TrendingUp,
  Activity,
  Award,
  UploadCloud,
  AlertTriangle,
} from 'lucide-react';
import DashboardLayout from '../layouts/DashboardLayout';
import StatCard from '../components/dashboard/StatCard';
import ConversionChart from '../components/dashboard/ConversionChart';
import LeadSourceChart from '../components/dashboard/LeadSourceChart';
import LeadScoreChart from '../components/dashboard/LeadScoreChart';
import RecentLeads from '../components/dashboard/RecentLeads';
import Loader from '../components/common/Loader';
import Notification from '../components/common/Notification';
import { analyticsService } from '../services/analyticsService';
import { formatNumber, formatPercent } from '../utils/formatters';

export default function Dashboard() {
  const [overview, setOverview] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [uploading, setUploading] = useState(false);
  const [uploadMsg, setUploadMsg] = useState('');

  const fetchOverview = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await analyticsService.getOverview();
      setOverview(data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load dashboard overview.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOverview();
  }, []);

  const handleDatasetUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    setError('');
    setUploadMsg('');
    try {
      const res = await analyticsService.uploadDataset(file, true);
      setUploadMsg(
        `Dataset uploaded (${res.validation.row_count} rows). Trained ${res.training_summary?.best_model_name} and imported ${res.imported_leads} leads.`
      );
      await fetchOverview();
    } catch (err) {
      setError(err.response?.data?.detail || 'Dataset upload failed.');
    } finally {
      setUploading(false);
    }
  };

  return (
    <DashboardLayout title="Executive Overview">
      {loading ? (
        <Loader message="Loading SmartLead AI metrics..." />
      ) : (
        <>
          <Notification type="error" message={error} onClose={() => setError('')} />
          <Notification type="success" message={uploadMsg} onClose={() => setUploadMsg('')} />

          {overview && !overview.dataset_present && (
            <div className="card-surface p-8 border-2 border-dashed border-teal-300 bg-teal-50/40 text-center space-y-4">
              <div className="w-12 h-12 rounded-2xl bg-teal-100 text-teal-700 flex items-center justify-center mx-auto">
                <AlertTriangle className="w-6 h-6" />
              </div>
              <h2 className="text-lg font-bold text-slate-900">X Education Dataset Missing</h2>
              <p className="text-sm text-slate-600 max-w-xl mx-auto">
                The original X Education <code>Leads.csv</code> (9,240 records, 37 columns) was not found in{' '}
                <code>ml_engine/data/raw/Leads.csv</code> or the database. Upload the authentic CSV below to validate,
                train the ML models, and populate the dashboard — no synthetic placeholder data will be used.
              </p>
              <label className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-teal-600 text-white text-sm font-semibold hover:bg-teal-700 cursor-pointer">
                <UploadCloud className="w-4 h-4" />
                {uploading ? 'Validating & Training...' : 'Upload Leads.csv'}
                <input type="file" accept=".csv" className="hidden" onChange={handleDatasetUpload} disabled={uploading} />
              </label>
            </div>
          )}

          {overview && overview.dataset_present && (
            <>
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
                <StatCard
                  title="Total Leads"
                  value={formatNumber(overview.total_leads)}
                  subtitle="Historical + Live CRM"
                  icon={Users}
                  accent="teal"
                />
                <StatCard
                  title="High Potential"
                  value={formatNumber(overview.high_potential_leads)}
                  subtitle="Score 80–100"
                  icon={Flame}
                  accent="emerald"
                />
                <StatCard
                  title="Medium Potential"
                  value={formatNumber(overview.medium_potential_leads)}
                  subtitle="Score 50–79"
                  icon={Activity}
                  accent="amber"
                />
                <StatCard
                  title="Low Potential"
                  value={formatNumber(overview.low_potential_leads)}
                  subtitle="Score 0–49"
                  icon={Users}
                  accent="slate"
                />
                <StatCard
                  title="Historical Conv."
                  value={formatPercent(overview.historical_conversion_rate, 2)}
                  subtitle="Actual X Education rate"
                  icon={TrendingUp}
                  accent="teal"
                />
                <StatCard
                  title="Model ROC-AUC"
                  value={overview.model_auc ? overview.model_auc.toFixed(4) : '—'}
                  subtitle={overview.active_model_name || 'Not trained'}
                  icon={Award}
                  accent="emerald"
                />
              </div>

              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                <div className="lg:col-span-2">
                  <LeadSourceChart data={overview.source_performance} />
                </div>
                <LeadScoreChart data={overview.score_distribution} />
              </div>

              <ConversionChart data={overview.source_performance} />

              <RecentLeads leads={overview.recent_leads} />
            </>
          )}
        </>
      )}
    </DashboardLayout>
  );
}
