import { useEffect, useState } from 'react';
import { Download, FileSpreadsheet, FileJson, Image as ImageIcon } from 'lucide-react';
import DashboardLayout from '../layouts/DashboardLayout';
import Notification from '../components/common/Notification';
import { analyticsService } from '../services/analyticsService';
import { formatDate } from '../utils/formatters';

const CHART_FILES = [
  { name: 'confusion_matrix.png', label: 'Confusion Matrix Plot' },
  { name: 'roc_curve.png', label: 'ROC Curve Plot' },
  { name: 'pr_curve.png', label: 'Precision-Recall Curve' },
  { name: 'feature_importance.png', label: 'Feature Importance Chart' },
  { name: 'shap_summary.png', label: 'SHAP Impact Summary' },
  { name: 'eda_conversion_sources.png', label: 'EDA Channel Conversion' },
];

export default function Reports() {
  const [categoryFilter, setCategoryFilter] = useState('');
  const [reports, setReports] = useState([]);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const loadReports = async () => {
    try {
      const list = await analyticsService.listReports();
      setReports(list);
    } catch {
      // Non-blocking
    }
  };

  useEffect(() => {
    loadReports();
  }, []);

  const triggerDownload = (blob, filename) => {
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.URL.revokeObjectURL(url);
  };

  const handleExportCsv = async () => {
    setError('');
    try {
      const blob = await analyticsService.downloadCsv(categoryFilter);
      triggerDownload(blob, 'smartlead_scored_leads.csv');
      setMessage('Scored leads CSV downloaded.');
      loadReports();
    } catch {
      setError('Failed to export scored leads CSV.');
    }
  };

  const handleExportAnalytics = async () => {
    setError('');
    try {
      const blob = await analyticsService.downloadAnalyticsJson();
      triggerDownload(blob, 'smartlead_analytics_report.json');
      setMessage('Analytics report downloaded.');
      loadReports();
    } catch {
      setError('Failed to export analytics report.');
    }
  };

  const handleDownloadMetrics = async () => {
    setError('');
    try {
      const blob = await analyticsService.downloadMetricsJson();
      triggerDownload(blob, 'model_evaluation_metrics.json');
      setMessage('Model metrics JSON downloaded.');
    } catch {
      setError('Model metrics file is not available yet.');
    }
  };

  return (
    <DashboardLayout title="Reports & Exports">
      <Notification type="success" message={message} onClose={() => setMessage('')} />
      <Notification type="error" message={error} onClose={() => setError('')} />

      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        <div className="card-surface p-5 space-y-4">
          <div className="flex items-center gap-2.5">
            <FileSpreadsheet className="w-5 h-5 text-teal-600" />
            <h3 className="text-base font-semibold text-slate-900">Export Scored Leads CSV</h3>
          </div>
          <p className="text-xs text-slate-500">
            Download Lead ID, source, engagement metrics, conversion probability, 0–100 score, and segment.
          </p>
          <select
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            className="w-full px-3 py-2 text-sm border border-slate-200 rounded-xl"
          >
            <option value="">All Lead Categories</option>
            <option value="High Potential">High Potential Only</option>
            <option value="Medium Potential">Medium Potential Only</option>
            <option value="Low Potential">Low Potential Only</option>
          </select>
          <button
            type="button"
            onClick={handleExportCsv}
            className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-teal-600 text-white text-sm font-semibold hover:bg-teal-700"
          >
            <Download className="w-4 h-4" />
            Download CSV
          </button>
        </div>

        <div className="card-surface p-5 space-y-4">
          <div className="flex items-center gap-2.5">
            <FileJson className="w-5 h-5 text-teal-600" />
            <h3 className="text-base font-semibold text-slate-900">Analytics &amp; Evaluation Report</h3>
          </div>
          <p className="text-xs text-slate-500">
            Download complete JSON bundle of funnel KPIs, engagement breakdowns, and test evaluation metrics.
          </p>
          <button
            type="button"
            onClick={handleExportAnalytics}
            className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-teal-600 text-white text-sm font-semibold hover:bg-teal-700"
          >
            <Download className="w-4 h-4" />
            Download Analytics Report
          </button>
        </div>

        <div className="card-surface p-5 space-y-4">
          <div className="flex items-center gap-2.5">
            <FileJson className="w-5 h-5 text-teal-600" />
            <h3 className="text-base font-semibold text-slate-900">ML Model Metrics</h3>
          </div>
          <p className="text-xs text-slate-500">
            Download raw model comparison leaderboard, confusion matrix, ROC points, and SHAP summary.
          </p>
          <button
            type="button"
            onClick={handleDownloadMetrics}
            className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl border border-teal-600 text-teal-700 text-sm font-semibold hover:bg-teal-50"
          >
            <Download className="w-4 h-4" />
            Download Model Metrics
          </button>
        </div>
      </div>

      <div className="card-surface p-5 space-y-4">
        <div className="flex items-center gap-2">
          <ImageIcon className="w-5 h-5 text-teal-600" />
          <h3 className="text-base font-semibold text-slate-900">Download Generated Evaluation Charts</h3>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {CHART_FILES.map((chart) => (
            <a
              key={chart.name}
              href={`/api/v1/reports/figures/${chart.name}`}
              download={chart.name}
              className="flex items-center justify-between px-4 py-3 rounded-xl border border-slate-200 hover:border-teal-300 hover:bg-teal-50/40 text-sm font-medium text-slate-700"
            >
              <span>{chart.label}</span>
              <Download className="w-4 h-4 text-teal-600" />
            </a>
          ))}
        </div>
      </div>

      <div className="card-surface overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-200">
          <h3 className="text-base font-semibold text-slate-900">Recent Export History</h3>
        </div>
        <div className="divide-y divide-slate-100">
          {reports.map((r) => (
            <div key={r.id} className="px-5 py-3 flex items-center justify-between text-sm">
              <div>
                <p className="font-medium text-slate-900">{r.report_name}</p>
                <p className="text-xs text-slate-500">{r.report_type} • {r.row_count.toLocaleString()} rows</p>
              </div>
              <span className="text-xs text-slate-400">{formatDate(r.created_at)}</span>
            </div>
          ))}
          {reports.length === 0 && (
            <p className="px-5 py-6 text-sm text-slate-500">No exports generated in this session yet.</p>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
}
