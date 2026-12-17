import { Link, NavLink } from "react-router-dom";
import { Activity, Moon, Sun, LogIn, LayoutDashboard, Menu, X } from "lucide-react";
import { useState } from "react";
import { useTheme } from "../context/ThemeContext.jsx";
import { useAuth } from "../context/AuthContext.jsx";

export default function Navbar() {
  const { dark, toggleTheme } = useTheme();
  const { user } = useAuth();
  const [open, setOpen] = useState(false);

  const linkClass = ({ isActive }) =>
    `text-sm font-medium transition-colors ${
      isActive ? "text-blue-600 dark:text-sky-400" : "text-soft hover:text-ink"
    }`;

  return (
    <header className="sticky top-0 z-40 border-b border-line bg-surface/90 backdrop-blur-md">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-[#0B2545] via-blue-700 to-indigo-600 flex items-center justify-center text-white shadow-sm">
            <Activity className="w-5 h-5" />
          </div>
          <div>
            <span className="font-bold text-ink text-base tracking-tight block leading-none">
              Fertility Assessment AI
            </span>
            <span className="text-[11px] text-soft">Explainable Clinical Support</span>
          </div>
        </Link>

        <nav className="hidden md:flex items-center gap-7">
          <NavLink to="/" className={linkClass}>Home</NavLink>
          <NavLink to="/about" className={linkClass}>About Project</NavLink>
          <NavLink to="/dashboard" className={linkClass}>Dashboard</NavLink>
          <NavLink to="/assess/couple" className={linkClass}>Start Assessment</NavLink>
        </nav>

        <div className="flex items-center gap-2.5">
          <button
            onClick={toggleTheme}
            aria-label="Toggle theme"
            className="p-2 rounded-lg border border-line text-soft hover:text-ink hover:bg-subtle transition-colors"
          >
            {dark ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
          </button>

          {user ? (
            <Link
              to="/dashboard"
              className="inline-flex items-center gap-1.5 rounded-xl bg-[#0B2545] hover:bg-blue-800 dark:bg-sky-500 dark:hover:bg-sky-400 dark:text-slate-950 text-white text-sm font-semibold px-4 py-2 transition-colors"
            >
              <LayoutDashboard className="w-4 h-4" />
              <span className="hidden sm:inline">Dashboard</span>
            </Link>
          ) : (
            <Link
              to="/login"
              className="inline-flex items-center gap-1.5 rounded-xl bg-[#0B2545] hover:bg-blue-800 dark:bg-sky-500 dark:hover:bg-sky-400 dark:text-slate-950 text-white text-sm font-semibold px-4 py-2 transition-colors"
            >
              <LogIn className="w-4 h-4" />
              <span>Sign In</span>
            </Link>
          )}

          <button
            onClick={() => setOpen((o) => !o)}
            className="md:hidden p-2 rounded-lg border border-line text-ink"
            aria-label="Toggle navigation"
          >
            {open ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>
      </div>

      {open && (
        <div className="md:hidden border-t border-line bg-surface px-4 py-3 space-y-2">
          <Link to="/" onClick={() => setOpen(false)} className="block py-1.5 text-sm font-medium text-ink">Home</Link>
          <Link to="/about" onClick={() => setOpen(false)} className="block py-1.5 text-sm font-medium text-ink">About Project</Link>
          <Link to="/dashboard" onClick={() => setOpen(false)} className="block py-1.5 text-sm font-medium text-ink">Dashboard</Link>
          <Link to="/assess/couple" onClick={() => setOpen(false)} className="block py-1.5 text-sm font-medium text-blue-600">Start Assessment</Link>
        </div>
      )}
    </header>
  );
}
