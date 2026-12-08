import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Lock, Mail } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import Notification from '../components/common/Notification';

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await login(email, password);
      navigate('/dashboard');
    } catch (err) {
      setError(err.response?.data?.detail || 'Invalid login credentials.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-teal-50 via-white to-slate-100 p-4">
      <div className="w-full max-w-md card-surface p-8 space-y-6">
        <div className="flex items-center gap-3">
          <img src="/logo.svg" alt="SmartLead AI" className="w-10 h-10" />
          <div>
            <h1 className="text-xl font-bold text-slate-900">
              SmartLead <span className="text-teal-600">AI</span>
            </h1>
            <p className="text-xs text-slate-500">X Education Lead Scoring Platform</p>
          </div>
        </div>

        <div>
          <h2 className="text-lg font-semibold text-slate-900">Sign in to your workspace</h2>
          <p className="text-sm text-slate-500 mt-0.5">Access real-time lead predictions and analytics.</p>
        </div>

        <Notification type="error" message={error} onClose={() => setError('')} />

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Work Email</label>
            <div className="relative">
              <Mail className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="name@smartlead.demo"
                className="w-full pl-10 pr-4 py-2.5 text-sm border border-slate-200 rounded-xl focus:ring-2 focus:ring-teal-500 focus:outline-none"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Password</label>
            <div className="relative">
              <Lock className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Enter password"
                className="w-full pl-10 pr-4 py-2.5 text-sm border border-slate-200 rounded-xl focus:ring-2 focus:ring-teal-500 focus:outline-none"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="w-full py-2.5 rounded-xl text-sm font-semibold bg-teal-600 text-white hover:bg-teal-700 transition disabled:opacity-60"
          >
            {submitting ? 'Signing in...' : 'Sign In'}
          </button>
        </form>

        <div className="p-3.5 rounded-xl bg-teal-50 border border-teal-100 text-xs text-teal-900 space-y-1">
          <p className="font-semibold">Local Development Demo Accounts</p>
          <p>Seeded via <code>database/seed_data.py</code> (see README for demo role setup) or register a new account below.</p>
        </div>

        <p className="text-center text-sm text-slate-600">
          New team member?{' '}
          <Link to="/register" className="font-semibold text-teal-700 hover:text-teal-900">
            Create an account
          </Link>
        </p>
      </div>
    </div>
  );
}
