import { useState } from 'react';
import { validateLeadForm } from '../../utils/validators';

const INITIAL_STATE = {
  full_name: '',
  email: '',
  phone: '',
  lead_origin: 'API',
  lead_source: 'Google',
  total_visits: 4,
  total_time_spent_on_website: 720,
  page_views_per_visit: 3.0,
  last_activity: 'Email Opened',
  specialization: 'Marketing Management',
  current_occupation: 'Working Professional',
  country: 'India',
  city: 'Mumbai',
  do_not_email: 'No',
  do_not_call: 'No',
  sales_status: 'New',
};

export default function LeadForm({ initialData = null, onSubmit, onCancel, submitting = false, submitLabel = 'Save & Score Lead' }) {
  const [form, setForm] = useState({ ...INITIAL_STATE, ...(initialData || {}) });
  const [errors, setErrors] = useState({});

  const handleChange = (field, value) => {
    setForm((prev) => ({ ...prev, [field]: value }));
    if (errors[field]) setErrors((prev) => ({ ...prev, [field]: undefined }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    const errs = validateLeadForm(form);
    if (Object.keys(errs).length > 0) {
      setErrors(errs);
      return;
    }
    onSubmit({
      ...form,
      total_visits: Number(form.total_visits),
      total_time_spent_on_website: Number(form.total_time_spent_on_website),
      page_views_per_visit: Number(form.page_views_per_visit),
      email: form.email || null,
      phone: form.phone || null,
    });
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">Student Name</label>
          <input
            type="text"
            value={form.full_name || ''}
            onChange={(e) => handleChange('full_name', e.target.value)}
            placeholder="e.g., Ananya Verma"
            className="w-full px-3 py-2 text-sm border border-slate-200 rounded-xl focus:ring-2 focus:ring-teal-500 focus:outline-none"
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">Email</label>
          <input
            type="email"
            value={form.email || ''}
            onChange={(e) => handleChange('email', e.target.value)}
            placeholder="student@example.edu"
            className="w-full px-3 py-2 text-sm border border-slate-200 rounded-xl focus:ring-2 focus:ring-teal-500 focus:outline-none"
          />
          {errors.email && <p className="text-xs text-rose-600 mt-1">{errors.email}</p>}
        </div>
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">Lead Origin</label>
          <select
            value={form.lead_origin}
            onChange={(e) => handleChange('lead_origin', e.target.value)}
            className="w-full px-3 py-2 text-sm border border-slate-200 rounded-xl focus:ring-2 focus:ring-teal-500 focus:outline-none"
          >
            <option value="API">API</option>
            <option value="Landing Page Submission">Landing Page Submission</option>
            <option value="Lead Add Form">Lead Add Form</option>
            <option value="Lead Import">Lead Import</option>
          </select>
        </div>
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">Lead Source</label>
          <select
            value={form.lead_source}
            onChange={(e) => handleChange('lead_source', e.target.value)}
            className="w-full px-3 py-2 text-sm border border-slate-200 rounded-xl focus:ring-2 focus:ring-teal-500 focus:outline-none"
          >
            <option value="Google">Google</option>
            <option value="Direct Traffic">Direct Traffic</option>
            <option value="Olark Chat">Olark Chat</option>
            <option value="Organic Search">Organic Search</option>
            <option value="Reference">Reference</option>
            <option value="Welingak Website">Welingak Website</option>
            <option value="Referral Sites">Referral Sites</option>
            <option value="Facebook">Facebook</option>
          </select>
        </div>
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">Total Website Visits</label>
          <input
            type="number"
            min="0"
            step="1"
            value={form.total_visits}
            onChange={(e) => handleChange('total_visits', e.target.value)}
            className="w-full px-3 py-2 text-sm border border-slate-200 rounded-xl focus:ring-2 focus:ring-teal-500 focus:outline-none"
          />
          {errors.total_visits && <p className="text-xs text-rose-600 mt-1">{errors.total_visits}</p>}
        </div>
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">Time Spent on Website (sec)</label>
          <input
            type="number"
            min="0"
            step="10"
            value={form.total_time_spent_on_website}
            onChange={(e) => handleChange('total_time_spent_on_website', e.target.value)}
            className="w-full px-3 py-2 text-sm border border-slate-200 rounded-xl focus:ring-2 focus:ring-teal-500 focus:outline-none"
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">Page Views Per Visit</label>
          <input
            type="number"
            min="0"
            step="0.5"
            value={form.page_views_per_visit}
            onChange={(e) => handleChange('page_views_per_visit', e.target.value)}
            className="w-full px-3 py-2 text-sm border border-slate-200 rounded-xl focus:ring-2 focus:ring-teal-500 focus:outline-none"
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">Last Activity</label>
          <select
            value={form.last_activity || 'Email Opened'}
            onChange={(e) => handleChange('last_activity', e.target.value)}
            className="w-full px-3 py-2 text-sm border border-slate-200 rounded-xl focus:ring-2 focus:ring-teal-500 focus:outline-none"
          >
            <option value="Email Opened">Email Opened</option>
            <option value="SMS Sent">SMS Sent</option>
            <option value="Olark Chat Conversation">Olark Chat Conversation</option>
            <option value="Page Visited on Website">Page Visited on Website</option>
            <option value="Converted to Lead">Converted to Lead</option>
            <option value="Email Bounced">Email Bounced</option>
            <option value="Unreachable">Unreachable</option>
          </select>
        </div>
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">Current Occupation</label>
          <select
            value={form.current_occupation || 'Unemployed'}
            onChange={(e) => handleChange('current_occupation', e.target.value)}
            className="w-full px-3 py-2 text-sm border border-slate-200 rounded-xl focus:ring-2 focus:ring-teal-500 focus:outline-none"
          >
            <option value="Working Professional">Working Professional</option>
            <option value="Unemployed">Unemployed</option>
            <option value="Student">Student</option>
            <option value="Other">Other</option>
          </select>
        </div>
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">Specialization</label>
          <input
            type="text"
            value={form.specialization || ''}
            onChange={(e) => handleChange('specialization', e.target.value)}
            className="w-full px-3 py-2 text-sm border border-slate-200 rounded-xl focus:ring-2 focus:ring-teal-500 focus:outline-none"
          />
        </div>
      </div>

      <div className="flex justify-end gap-3 pt-2">
        {onCancel && (
          <button
            type="button"
            onClick={onCancel}
            className="px-4 py-2 rounded-xl text-sm font-medium border border-slate-200 text-slate-700 hover:bg-slate-50"
          >
            Cancel
          </button>
        )}
        <button
          type="submit"
          disabled={submitting}
          className="px-5 py-2 rounded-xl text-sm font-semibold bg-teal-600 text-white hover:bg-teal-700 disabled:opacity-60"
        >
          {submitting ? 'Processing...' : submitLabel}
        </button>
      </div>
    </form>
  );
}
