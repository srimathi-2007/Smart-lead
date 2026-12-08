import { Menu, LogOut, UserCircle2, Sparkles } from 'lucide-react';
import { useAuth } from '../../hooks/useAuth';

export default function Navbar({ onToggleSidebar, title }) {
  const { user, logout } = useAuth();

  return (
    <header className="sticky top-0 z-30 bg-white/95 backdrop-blur border-b border-slate-200 px-4 lg:px-8 h-16 flex items-center justify-between">
      <div className="flex items-center gap-3">
        <button
          type="button"
          onClick={onToggleSidebar}
          className="lg:hidden p-2 rounded-lg text-slate-600 hover:bg-teal-50 hover:text-teal-700"
          aria-label="Toggle navigation"
        >
          <Menu className="w-5 h-5" />
        </button>
        <div>
          <h1 className="text-lg font-semibold text-slate-900 tracking-tight">{title || 'SmartLead AI'}</h1>
          <p className="text-xs text-slate-500 hidden sm:block">X Education Real-Time Lead Conversion Intelligence</p>
        </div>
      </div>

      <div className="flex items-center gap-4">
        <span className="hidden md:inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium bg-teal-50 text-teal-700 border border-teal-200">
          <Sparkles className="w-3.5 h-3.5" />
          ML Scoring Active
        </span>

        {user && (
          <div className="flex items-center gap-3">
            <div className="text-right hidden sm:block">
              <p className="text-sm font-medium text-slate-800 leading-none">{user.full_name}</p>
              <p className="text-xs text-teal-700 capitalize mt-0.5">{user.role.replace('_', ' ')}</p>
            </div>
            <UserCircle2 className="w-8 h-8 text-teal-600" />
            <button
              type="button"
              onClick={logout}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium text-slate-600 hover:text-rose-700 hover:bg-rose-50 border border-slate-200 transition"
            >
              <LogOut className="w-3.5 h-3.5" />
              Sign Out
            </button>
          </div>
        )}
      </div>
    </header>
  );
}
