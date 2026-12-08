import { useEffect, useState } from 'react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from 'recharts';
import DashboardLayout from '../layouts/DashboardLayout';
import ModelMetrics from '../components/analytics/ModelMetrics';
import ConfusionMatrix from '../components/analytics/ConfusionMatrix';
import RocCurve from '../components/analytics/RocCurve';
import FeatureImportance from '../components/analytics/FeatureImportance';
import Loader from '../components/common/Loader';
import Notification from '../components/common/Notification';
import { analyticsService } from '../services/analyticsService';

export default function Analytics() {
  const [evaluation, setEvaluation] = useState(null);
  const [engagement, setEngagement] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const load = async () => {
      setLoading(true);
      try {
        const [evalData, engData] = await Promise.all([
          analyticsService.getModelEvaluation(),
          analyticsService.getEngagement(),
        ]);
        setEvaluation(evalData);
        setEngagement(engData);
      } catch (err) {
        setError(err.response?.data?.detail || 'Analytics data unavailable. Train the model first.');
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  return (
    <DashboardLayout title="Model Evaluation & Engagement Analytics">
      <Notification type="error" message={error} onClose={() => setError('')} />

      {loading ? (
        <Loader message="Loading model evaluation curves and SHAP summary..." />
      ) : (
        <>
          {evaluation && (
            <>
              <ModelMetrics
                metrics={evaluation.test_metrics}
                modelName={evaluation.best_model_name}
                version={evaluation.version}
              />

              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <ConfusionMatrix data={evaluation.confusion_matrix} />
                <RocCurve curves={evaluation.curves} />
              </div>

              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <FeatureImportance
                  data={evaluation.feature_importance}
                  title="Global Feature Importance"
                />
                <FeatureImportance
                  data={evaluation.shap_summary}
                  title="SHAP Mean |Impact| Summary"
                />
              </div>

              <div className="card-surface overflow-hidden">
                <div className="px-5 py-4 border-b border-slate-200">
                  <h3 className="text-base font-semibold text-slate-900">Model Comparison Leaderboard (Validation Set)</h3>
                  <p className="text-xs text-slate-500">All 5 algorithms evaluated with 5-fold CV and selected on validation ROC-AUC</p>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-sm text-left">
                    <thead className="bg-slate-50 text-xs uppercase text-slate-500 border-b border-slate-200">
                      <tr>
                        <th className="px-5 py-3">Algorithm</th>
                        <th className="px-4 py-3">CV ROC-AUC</th>
                        <th className="px-4 py-3">Val ROC-AUC</th>
                        <th className="px-4 py-3">Val Accuracy</th>
                        <th className="px-4 py-3">Val F1</th>
                        <th className="px-4 py-3">Selected</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {evaluation.validation_leaderboard?.map((row) => (
                        <tr key={row.model_name} className={row.is_selected ? 'bg-teal-50/50' : ''}>
                          <td className="px-5 py-3 font-semibold text-slate-900">{row.model_name}</td>
                          <td className="px-4 py-3">{row.cv_metrics?.cv_roc_auc_mean?.toFixed(4)}</td>
                          <td className="px-4 py-3 font-medium text-teal-800">{row.validation_metrics?.roc_auc?.toFixed(4)}</td>
                          <td className="px-4 py-3">{(row.validation_metrics?.accuracy * 100).toFixed(2)}%</td>
                          <td className="px-4 py-3">{row.validation_metrics?.f1_score?.toFixed(4)}</td>
                          <td className="px-4 py-3">
                            {row.is_selected ? (
                              <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-teal-600 text-white">
                                Selected
                              </span>
                            ) : (
                              '—'
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </>
          )}

          {engagement && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="card-surface p-5">
                <h3 className="text-base font-semibold text-slate-900 mb-3">Conversion Rate by Time Spent on Website</h3>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={engagement.by_time_spent}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis dataKey="bucket" tick={{ fontSize: 11 }} />
                      <YAxis unit="%" tick={{ fontSize: 11 }} />
                      <Tooltip formatter={(v) => `${v}%`} />
                      <Bar dataKey="conversion_rate" name="Conversion Rate (%)" fill="#0d9488" radius={[6, 6, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div className="card-surface p-5">
                <h3 className="text-base font-semibold text-slate-900 mb-3">Conversion Rate by Occupation</h3>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={engagement.by_occupation} layout="vertical" margin={{ left: 30 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis type="number" unit="%" tick={{ fontSize: 11 }} />
                      <YAxis dataKey="occupation" type="category" width={130} tick={{ fontSize: 11 }} />
                      <Tooltip formatter={(v) => `${v}%`} />
                      <Bar dataKey="conversion_rate" name="Conversion Rate (%)" fill="#14b8a6" radius={[0, 6, 6, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>
          )}
        </>
      )}
    </DashboardLayout>
  );
}
