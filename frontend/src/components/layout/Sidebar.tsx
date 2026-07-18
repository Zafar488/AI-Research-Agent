import { NavLink } from "react-router-dom";
import { motion } from "framer-motion";
import {
  FiSearch,
  FiClock,
  FiBarChart2,
  FiSettings,
  FiHelpCircle,
  FiInfo,
  FiChevronsLeft,
  FiChevronsRight,
  FiX,
  FiCompass,
} from "react-icons/fi";
import { useUIStore } from "@/context/UIStore";

const NAV_ITEMS = [
  { to: "/", label: "Research", icon: FiSearch, end: true },
  { to: "/history", label: "History", icon: FiClock },
  { to: "/analytics", label: "Analytics", icon: FiBarChart2 },
  { to: "/settings", label: "Settings", icon: FiSettings },
  { to: "/about", label: "About", icon: FiInfo },
  { to: "/help", label: "Help", icon: FiHelpCircle },
];

export function Sidebar() {
  const { sidebarCollapsed, toggleSidebar, mobileSidebarOpen, setMobileSidebarOpen } = useUIStore();

  return (
    <>
      {/* Mobile overlay */}
      {mobileSidebarOpen && (
        <div
          className="fixed inset-0 z-40 bg-slate-950/50 backdrop-blur-sm lg:hidden"
          onClick={() => setMobileSidebarOpen(false)}
        />
      )}

      <motion.aside
        animate={{ width: sidebarCollapsed ? 76 : 248 }}
        transition={{ duration: 0.25, ease: "easeInOut" }}
        className={`fixed lg:sticky top-0 z-50 h-screen shrink-0 flex-col border-r border-border-light dark:border-border-dark bg-surface-light dark:bg-surface-dark
          ${mobileSidebarOpen ? "flex" : "hidden lg:flex"}`}
      >
        <div className="flex items-center justify-between px-4 py-5">
          <div className="flex items-center gap-2.5 overflow-hidden">
            <div className="grid h-9 w-9 shrink-0 place-items-center rounded-xl bg-gradient-to-br from-brand-500 to-brand-700 text-white shadow-glow">
              <FiCompass className="h-5 w-5" />
            </div>
            {!sidebarCollapsed && (
              <span className="font-display text-[15px] font-bold text-slate-800 dark:text-white whitespace-nowrap">
                Research Agent
              </span>
            )}
          </div>
          <button
            className="lg:hidden text-slate-400 hover:text-slate-600 dark:hover:text-slate-200"
            onClick={() => setMobileSidebarOpen(false)}
          >
            <FiX className="h-5 w-5" />
          </button>
        </div>

        <nav className="flex-1 px-3 space-y-1 overflow-y-auto">
          {NAV_ITEMS.map(({ to, label, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              onClick={() => setMobileSidebarOpen(false)}
              className={({ isActive }) =>
                `group relative flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all duration-200 ${
                  isActive
                    ? "bg-brand-500/10 text-brand-600 dark:text-brand-400"
                    : "text-slate-500 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-white/5 hover:text-slate-800 dark:hover:text-slate-100"
                }`
              }
            >
              {({ isActive }) => (
                <>
                  {isActive && (
                    <motion.span
                      layoutId="sidebar-active-indicator"
                      className="absolute left-0 top-1/2 -translate-y-1/2 h-6 w-1 rounded-r-full bg-brand-500"
                    />
                  )}
                  <Icon className="h-[18px] w-[18px] shrink-0" />
                  {!sidebarCollapsed && <span className="whitespace-nowrap">{label}</span>}
                </>
              )}
            </NavLink>
          ))}
        </nav>

        <div className="p-3 border-t border-border-light dark:border-border-dark">
          <button
            onClick={toggleSidebar}
            className="hidden lg:flex w-full items-center justify-center gap-2 rounded-xl px-3 py-2.5 text-sm font-medium text-slate-500 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-white/5 hover:text-slate-800 dark:hover:text-slate-100 transition-colors"
          >
            {sidebarCollapsed ? (
              <FiChevronsRight className="h-[18px] w-[18px]" />
            ) : (
              <>
                <FiChevronsLeft className="h-[18px] w-[18px]" />
                <span>Collapse</span>
              </>
            )}
          </button>
        </div>
      </motion.aside>
    </>
  );
}
