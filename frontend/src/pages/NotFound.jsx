import { Link } from 'react-router-dom';

export default function NotFound() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-slate-50 p-6 text-center space-y-4">
      <h1 className="text-5xl font-bold text-teal-700">404</h1>
      <p className="text-lg font-semibold text-slate-900">Page not found</p>
      <p className="text-sm text-slate-500">The SmartLead AI route you requested does not exist.</p>
      <Link to="/dashboard" className="px-5 py-2.5 rounded-xl bg-teal-600 text-white text-sm font-semibold hover:bg-teal-700">
        Return to Dashboard
      </Link>
    </div>
  );
}
