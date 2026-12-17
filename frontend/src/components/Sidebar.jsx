import { NavLink, Link } from "react-router-dom";
import {
  LayoutDashboard, UserCheck, Users, Sparkles, Brain,
  History, Settings, LogOut, Activity, Sun, Moon, Home as HomeIcon,
} from "lucide-react";
import { useAuth } from "../context/AuthContext.jsx";
import { useTheme } from "../context/ThemeContext.jsx";

const NAV_ITEMS = [
  { to: "/dashboard", label: "Overview", icon: LayoutDashboard, end: true },
  { to: "/assess/female", label: "Female Assessment", icon: Sparkles },
  { to: "/assess/male", label: "Male Assessment", icon: UserCheck },
  { to: "/assess/couple", label: "Couple Assessment", icon: Users },
  { to: "/xai", label: "Explainable AI", icon: Brain },
  { to: "/history", label: "History & Reports", icon: History },
  { to: "/settings", label: "Privacy & Settings", icon: Settings },
];

export default function Sidebar() {
  const { user, signOut } = useAuth();
  const { dark, toggleTheme } = useTheme();

  return (
    <aside className="w-full lg:w-64 shrink-0 border-b lg:border-b-0 lg:border-r border-line bg-surface flex flex-col justify-between">
      <div className="p-4">
        <Link to="/" className="flex items-center gap-2.5 px-2 py-2 mb-5">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-[#0B2545] via-blue-700 to-indigo-600 text-white flex items-center justify-center">
            <Activity className="w-4 h-4" />
          </div>
          <div>
            <p className="font-bold text-sm text-ink leading-tight">Fertility AI</p>
            <p className="text-[11px] text-soft capitalize">{user?.role || "Clinician"} Portal</p>
          </div>
        </Link>

        <nav className="flex lg:flex-col gap-1 overflow-x-auto pb-2 lg:pb-0">
          {NAV_ITEMS.map(({ to, label, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              className={({ isActive }) =>
                `flex items-center gap-2.5 px-3 py-2 rounded-xl text-sm font-medium shrink-0 transition-colors ${
                  isActive
                    ? "bg-[#0B2545] text-white dark:bg-sky-500 dark:text-slate-950"
                    : "text-soft hover:text-ink hover:bg-subtle"
                }`
              }
            >
              <Icon className="w-4 h-4 shrink-0" />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>
      </div>

      <div className="p-4 border-t border-line space-y-2 hidden lg:block">
        <div className="px-2 py-1 text-xs text-soft truncate">
          Signed in as <strong className="text-ink">{user?.full_name}</strong>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={toggleTheme}
            className="flex-1 inline-flex items-center justify-center gap-1.5 rounded-lg border border-line px-2.5 py-1.5 text-xs font-medium text-soft hover:text-ink hover:bg-subtle"
          >
            {dark ? <Sun className="w-3.5 h-3.5" /> : <Moon className="w-3.5 h-3.5" />}
            {dark ? "Light" : "Dark"}
          </button>
          <Link
            to="/"
            className="inline-flex items-center justify-center rounded-lg border border-line px-2.5 py-1.5 text-xs font-medium text-soft hover:text-ink hover:bg-subtle"
            title="Public Home"
          >
            <HomeIcon className="w-3.5 h-3.5" />
          </Link>
          <button
            onClick={signOut}
            className="inline-flex items-center justify-center rounded-lg border border-rose-200 dark:border-rose-900 px-2.5 py-1.5 text-xs font-medium text-rose-600 dark:text-rose-400 hover:bg-rose-50 dark:hover:bg-rose-950/30"
            title="Sign out"
          >
            <LogOut className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>
    </aside>
  );
}
