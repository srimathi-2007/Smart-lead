import DashboardLayout from '../layouts/DashboardLayout';
import { useAuth } from '../hooks/useAuth';

const WORKFLOW_STEPS = [
  '1. Prospective student visits the X Education website.',
  '2. Student submits an enquiry form (simulated in AI Lead Scoring page).',
  '3. Lead information enters the SmartLead AI CRM database.',
  '4. FastAPI backend validates and persists the lead record.',
  '5. Active ML model predicts conversion probability without target leakage.',
  '6. Scoring engine assigns a 0–100 Lead Score.',
  '7. Platform classifies into High (80–100), Medium (50–79), or Low (0–49) Potential.',
  '8. Sales team reviews High-Potential leads first on Lead Management.',
  '9. Counselors record follow-up calls and enrollment outcomes in Lead Details.',
  '10. Recorded outcomes feed future model retraining in Model Management.',
];

export default function Settings() {
  const { user } = useAuth();

  return (
    <DashboardLayout title="Workspace Settings & Business Workflow">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card-surface p-6 space-y-3">
          <h3 className="text-base font-semibold text-slate-900">Authenticated Profile</h3>
          <dl className="space-y-2 text-sm">
            <div><dt className="text-xs text-slate-500">Full Name</dt><dd className="font-medium">{user?.full_name}</dd></div>
            <div><dt className="text-xs text-slate-500">Email</dt><dd className="font-medium">{user?.email}</dd></div>
            <div><dt className="text-xs text-slate-500">Assigned Role</dt><dd className="font-medium capitalize">{user?.role?.replace('_', ' ')}</dd></div>
          </dl>
        </div>

        <div className="card-surface p-6 space-y-3">
          <h3 className="text-base font-semibold text-slate-900">Lead Scoring Threshold Policy</h3>
          <div className="space-y-2 text-sm">
            <div className="p-3 rounded-xl bg-teal-50 border border-teal-200 flex justify-between">
              <span className="font-semibold text-teal-900">High Potential</span>
              <span className="font-bold text-teal-800">80 – 100</span>
            </div>
            <div className="p-3 rounded-xl bg-amber-50 border border-amber-200 flex justify-between">
              <span className="font-semibold text-amber-900">Medium Potential</span>
              <span className="font-bold text-amber-800">50 – 79</span>
            </div>
            <div className="p-3 rounded-xl bg-slate-100 border border-slate-200 flex justify-between">
              <span className="font-semibold text-slate-800">Low Potential</span>
              <span className="font-bold text-slate-700">0 – 49</span>
            </div>
          </div>
        </div>
      </div>

      <div className="card-surface p-6 space-y-3">
        <h3 className="text-base font-semibold text-slate-900">End-to-End Real-World Business Workflow</h3>
        <p className="text-xs text-slate-500">
          Historical analysis uses the public X Education dataset (9,240 rows); live student enquiries are simulated
          separately through the AI Lead Scoring intake flow.
        </p>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5 pt-2">
          {WORKFLOW_STEPS.map((step) => (
            <div key={step} className="p-3 rounded-xl bg-slate-50 border border-slate-100 text-sm text-slate-700">
              {step}
            </div>
          ))}
        </div>
      </div>
    </DashboardLayout>
  );
}
