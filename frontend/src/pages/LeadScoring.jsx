import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Sparkles, Globe, CheckCircle2 } from 'lucide-react';
import DashboardLayout from '../layouts/DashboardLayout';
import LeadForm from '../components/leads/LeadForm';
import LeadScoreBadge from '../components/leads/LeadScoreBadge';
import Notification from '../components/common/Notification';
import { leadService } from '../services/leadService';
import { formatFeatureName, formatProbability } from '../utils/formatters';

export default function LeadScoring() {
  const [saveToCrm, setSaveToCrm] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  const handlePredict = async (formData) => {
    setSubmitting(true);
    setError('');
    try {
      const res = await leadService.scoreLead({ ...formData, save_to_crm: saveToCrm });
      setResult(res);
    } catch (err) {
      setError(err.response?.data?.detail || 'Prediction failed.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <DashboardLayout title="AI Real-Time Lead Scoring">
      <div className="p-4 rounded-xl bg-teal-50 border border-teal-200 flex items-start gap-3 text-sm text-teal-900">
        <Globe className="w-5 h-5 text-teal-700 shrink-0 mt-0.5" />
        <div>
          <strong>Simulated Live Website Enquiry &amp; Instant Scoring Workflow:</strong> Enter prospective student
          enquiry details below to calculate real-time conversion probability, assign a 0–100 lead score, inspect SHAP
          explanations, and optionally persist the enquiry into the CRM.
        </div>
      </div>

      <Notification type="error" message={error} onClose={() => setError('')} />

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-7 card-surface p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-semibold text-slate-900">Prospective Student Enquiry Form</h2>
            <label className="inline-flex items-center gap-2 text-xs font-medium text-slate-700 cursor-pointer">
              <input
                type="checkbox"
                checked={saveToCrm}
                onChange={(e) => setSaveToCrm(e.target.checked)}
                className="rounded text-teal-600 focus:ring-teal-500"
              />
              Save enquiry to CRM
            </label>
          </div>
          <LeadForm
            onSubmit={handlePredict}
            submitting={submitting}
            submitLabel="Predict Conversion & Generate Score"
          />
        </div>

        <div className="lg:col-span-5 space-y-4">
          {!result ? (
            <div className="card-surface p-8 text-center space-y-3">
              <div className="w-12 h-12 rounded-2xl bg-teal-50 text-teal-600 flex items-center justify-center mx-auto">
                <Sparkles className="w-6 h-6" />
              </div>
              <h3 className="text-base font-semibold text-slate-900">Ready to Score</h3>
              <p className="text-sm text-slate-500">
                Submit the enquiry form to view conversion probability, lead segment (High/Medium/Low), and SHAP feature
                attributions.
              </p>
            </div>
          ) : (
            <div className="card-surface p-6 space-y-5">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs uppercase tracking-wider text-slate-500 font-medium">Prediction Result</p>
                  <p className="text-3xl font-bold text-slate-900 mt-1">{result.lead_score} / 100</p>
                </div>
                <LeadScoreBadge score={result.lead_score} category={result.lead_category} />
              </div>

              <div className="grid grid-cols-2 gap-3 p-3.5 rounded-xl bg-slate-50 border border-slate-100 text-sm">
                <div>
                  <span className="text-xs text-slate-500 block">Conversion Probability</span>
                  <strong className="text-slate-900">{formatProbability(result.conversion_probability)}</strong>
                </div>
                <div>
                  <span className="text-xs text-slate-500 block">Active Model</span>
                  <strong className="text-slate-900">{result.model_name}</strong>
                </div>
              </div>

              <div className="p-3.5 rounded-xl bg-teal-50 border border-teal-100 text-xs text-teal-900">
                <strong>Recommended Action:</strong> {result.recommended_action}
              </div>

              {result.saved_lead_id && (
                <div className="flex items-center justify-between p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-xs text-emerald-900">
                  <span className="inline-flex items-center gap-1.5 font-medium">
                    <CheckCircle2 className="w-4 h-4" />
                    Lead saved to CRM (#{result.saved_lead_id})
                  </span>
                  <Link to={`/leads/${result.saved_lead_id}`} className="font-semibold underline">
                    Review in CRM →
                  </Link>
                </div>
              )}

              <div>
                <h4 className="text-sm font-semibold text-slate-900 mb-2">Top Contributing Features (SHAP)</h4>
                <div className="space-y-2">
                  {result.top_features.map((feat) => (
                    <div key={feat.feature} className="flex items-center justify-between text-xs py-1.5 border-b border-slate-100 last:border-0">
                      <span className="font-medium text-slate-700">{formatFeatureName(feat.feature)}</span>
                      <span
                        className={`px-2 py-0.5 rounded font-semibold ${
                          feat.impact >= 0 ? 'bg-teal-50 text-teal-700' : 'bg-rose-50 text-rose-700'
                        }`}
                      >
                        {feat.impact >= 0 ? '+' : ''}
                        {feat.impact}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
}
