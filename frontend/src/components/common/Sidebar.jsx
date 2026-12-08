import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  Users,
  Sparkles,
  BarChart3,
  Cpu,
  FileSpreadsheet,
  Settings,
  X,
} from 'lucide-react';

const navItems = [
  { to: '/dashboard', label: 'Overview', icon: LayoutDashboard },
  { to: '/leads', label: 'Lead Management', icon: Users },
  { to: '/lead-scoring', label: 'AI Lead Scoring', icon: Sparkles },
  { to: '/analytics', label: 'Analytics & SHAP', icon: BarChart3 },
  { to: '/models', label: 'Model Management', icon: Cpu },
  { to: '/reports', label: 'Reports & Export', icon: FileSpreadsheet },
  { to: '/settings', label: 'Settings & Workflow', icon: Settings },
];

export default function Sidebar({ open, onClose }) {
  return (
    <>
      {open && (
        <div
          className="fixed inset-0 z-40 bg-slate-900/40 lg:hidden"
          onClick={onClose}
          aria-hidden="true"
        />
      )}
      <aside
        className={`fixed inset-y-0 left-0 z-50 w-64 bg-white border-r border-slate-200 flex flex-col transform transition-transform duration-200 lg:static lg:translate-x-0 ${
          open ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="h-16 px-5 flex items-center justify-between border-b border-slate-200">
          <div className="flex items-center gap-2.5">
            <img src="/logo.svg" alt="SmartLead AI" className="w-8 h-8" />
            <div>
              <span className="text-base font-bold text-slate-900 tracking-tight">SmartLead</span>
              <span className="text-base font-bold text-teal-600 ml-1">AI</span>
            </div>
          </div>
          <button type="button" onClick={onClose} className="lg:hidden p-1 text-slate-500 hover:text-slate-800">
            <X className="w-5 h-5" />
          </button>
        </div>

        <nav className="flex-1 p-4 space-y-1 overflow-y-auto">
          {navItems.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              onClick={onClose}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition ${
                  isActive
                    ? 'bg-teal-600 text-white shadow-sm'
                    : 'text-slate-600 hover:bg-teal-50 hover:text-teal-800'
                }`
              }
            >
              <Icon className="w-4 h-4 shrink-0" />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="p-4 m-4 rounded-xl bg-teal-50 border border-teal-100">
          <p className="text-xs font-semibold text-teal-900">X Education Dataset</p>
          <p className="text-xs text-teal-700 mt-1">
            Leakage-free ML pipeline scoring prospective students on a 0–100 scale.
          </p>
        </div>
      </aside>
    </>
  );
}
