import { useEffect, useState } from 'react';
import { RefreshCw, UploadCloud, Cpu, CheckCircle2 } from 'lucide-react';
import DashboardLayout from '../layouts/DashboardLayout';
import Loader from '../components/common/Loader';
import Notification from '../components/common/Notification';
import { analyticsService } from '../services/analyticsService';
import { useAuth } from '../hooks/useAuth';
import { formatDate } from '../utils/formatters';

export default function ModelManagement() {
  const { user } = useAuth();
  const [versions, setVersions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [retraining, setRetraining] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [feedback, setFeedback] = useState({ type: '', message: '' });

  const loadVersions = async () => {
    setLoading(true);
    try {
      const data = await analyticsService.listModelVersions();
      setVersions(data);
    } catch (err) {
      setFeedback({ type: 'error', message: err.response?.data?.detail || 'Failed to load model versions.' });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadVersions();
  }, []);

  const handleRetrain = async () => {
    setRetraining(true);
    setFeedback({ type: '', message: '' });
    try {
      const res = await analyticsService.retrainModel();
      setFeedback({
        type: 'success',
        message: `Retrained successfully: ${res.model_version?.algorithm} (${res.model_version?.version}) with Test ROC-AUC ${res.test_metrics?.roc_auc}.`,
      });
      await loadVersions();
    } catch (err) {
      setFeedback({
        type: 'error',
        message: err.response?.data?.detail || 'Retraining failed (requires admin or manager role).',
      });
    } finally {
      setRetraining(false);
    }
  };

  const handleUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    setFeedback({ type: '', message: '' });
    try {
      const res = await analyticsService.uploadDataset(file, true);
      setFeedback({
        type: 'success',
        message: `Uploaded & validated ${res.validation.row_count} rows. Best model: ${res.training_summary?.best_model_name}.`,
      });
      await loadVersions();
    } catch (err) {
      setFeedback({ type: 'error', message: err.response?.data?.detail || 'Dataset upload failed.' });
    } finally {
      setUploading(false);
    }
  };

  const active = versions.find((v) => v.is_active) || versions[0];
  const canRetrain = user?.role === 'admin' || user?.role === 'manager';

  return (
    <DashboardLayout title="Model Management & Retraining">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-bold text-slate-900">ML Model Registry &amp; Lifecycle</h2>
          <p className="text-sm text-slate-500">Inspect deployed model metrics, version history, and trigger retraining.</p>
        </div>
        <div className="flex items-center gap-3">
          <label className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl border border-teal-200 bg-white text-teal-800 text-sm font-semibold hover:bg-teal-50 cursor-pointer">
            <UploadCloud className="w-4 h-4" />
            {uploading ? 'Uploading...' : 'Upload Leads CSV'}
            <input type="file" accept=".csv" className="hidden" onChange={handleUpload} disabled={uploading} />
          </label>
          <button
            type="button"
            disabled={retraining || !canRetrain}
            onClick={handleRetrain}
            title={!canRetrain ? 'Requires Admin or Manager role' : 'Trigger full retraining pipeline'}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-teal-600 text-white text-sm font-semibold hover:bg-teal-700 disabled:opacity-50"
          >
            <RefreshCw className={`w-4 h-4 ${retraining ? 'animate-spin' : ''}`} />
            {retraining ? 'Retraining...' : 'Retrain Models'}
          </button>
        </div>
      </div>

      <Notification
        type={feedback.type || 'info'}
        message={feedback.message}
        onClose={() => setFeedback({ type: '', message: '' })}
      />

      {loading ? (
        <Loader message="Loading model registry..." />
      ) : (
        <>
          {active && (
            <div className="card-surface p-6 space-y-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="p-2.5 rounded-xl bg-teal-50 text-teal-700 border border-teal-100">
                    <Cpu className="w-5 h-5" />
                  </div>
                  <div>
                    <h3 className="text-base font-bold text-slate-900">
                      Active Model: {active.algorithm} ({active.version})
                    </h3>
                    <p className="text-xs text-slate-500">
                      Trained {formatDate(active.trained_at)} • {active.training_rows} training samples •{' '}
                      {active.feature_count} engineered features
                    </p>
                  </div>
                </div>
                <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
                  <CheckCircle2 className="w-3.5 h-3.5" />
                  Production Active
                </span>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-6 gap-3">
                <div className="p-3 rounded-xl bg-slate-50"><span className="text-xs text-slate-500 block">ROC-AUC</span><strong className="text-slate-900">{active.roc_auc.toFixed(4)}</strong></div>
                <div className="p-3 rounded-xl bg-slate-50"><span className="text-xs text-slate-500 block">Accuracy</span><strong className="text-slate-900">{(active.accuracy * 100).toFixed(2)}%</strong></div>
                <div className="p-3 rounded-xl bg-slate-50"><span className="text-xs text-slate-500 block">Precision</span><strong className="text-slate-900">{(active.precision_score * 100).toFixed(2)}%</strong></div>
                <div className="p-3 rounded-xl bg-slate-50"><span className="text-xs text-slate-500 block">Recall</span><strong className="text-slate-900">{(active.recall_score * 100).toFixed(2)}%</strong></div>
                <div className="p-3 rounded-xl bg-slate-50"><span className="text-xs text-slate-500 block">F1 Score</span><strong className="text-slate-900">{active.f1_score.toFixed(4)}</strong></div>
                <div className="p-3 rounded-xl bg-slate-50"><span className="text-xs text-slate-500 block">PR-AUC</span><strong className="text-slate-900">{active.pr_auc.toFixed(4)}</strong></div>
              </div>
            </div>
          )}

          <div className="card-surface overflow-hidden">
            <div className="px-5 py-4 border-b border-slate-200">
              <h3 className="text-base font-semibold text-slate-900">Model Version History</h3>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-sm text-left">
                <thead className="bg-slate-50 text-xs uppercase text-slate-500 border-b border-slate-200">
                  <tr>
                    <th className="px-5 py-3">Version</th>
                    <th className="px-4 py-3">Algorithm</th>
                    <th className="px-4 py-3">ROC-AUC</th>
                    <th className="px-4 py-3">Accuracy</th>
                    <th className="px-4 py-3">F1 Score</th>
                    <th className="px-4 py-3">Trained At</th>
                    <th className="px-4 py-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {versions.map((v) => (
                    <tr key={v.id}>
                      <td className="px-5 py-3 font-mono text-xs font-semibold">{v.version}</td>
                      <td className="px-4 py-3">{v.algorithm}</td>
                      <td className="px-4 py-3 font-semibold text-teal-800">{v.roc_auc.toFixed(4)}</td>
                      <td className="px-4 py-3">{(v.accuracy * 100).toFixed(2)}%</td>
                      <td className="px-4 py-3">{v.f1_score.toFixed(4)}</td>
                      <td className="px-4 py-3 text-slate-500">{formatDate(v.trained_at)}</td>
                      <td className="px-4 py-3">
                        {v.is_active ? (
                          <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-teal-100 text-teal-800">Active</span>
                        ) : (
                          <span className="px-2.5 py-0.5 rounded-full text-xs bg-slate-100 text-slate-600">Archived</span>
                        )}
                      </td>
                    </tr>
                  ))}
                  {versions.length === 0 && (
                    <tr>
                      <td colSpan={7} className="px-5 py-8 text-center text-slate-500">
                        No model versions registered yet.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </DashboardLayout>
  );
}
