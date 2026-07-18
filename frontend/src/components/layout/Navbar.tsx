import { useNavigate, useLocation } from "react-router-dom";
import { useState, type KeyboardEvent } from "react";
import { FiMenu, FiSearch, FiSettings, FiUser } from "react-icons/fi";
import { useUIStore } from "@/context/UIStore";
import { ThemeToggle } from "./ThemeToggle";

const PAGE_TITLES: Record<string, string> = {
  "/": "Research",
  "/history": "History",
  "/analytics": "Analytics",
  "/settings": "Settings",
  "/about": "About",
  "/help": "Help",
};

export function Navbar() {
  const { setMobileSidebarOpen } = useUIStore();
  const navigate = useNavigate();
  const location = useLocation();
  const [query, setQuery] = useState("");

  const title = PAGE_TITLES[location.pathname] ?? "Research Agent";

  const handleSearchKeyDown = (e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter" && query.trim()) {
      navigate(`/history?q=${encodeURIComponent(query.trim())}`);
    }
  };

  return (
    <header className="sticky top-0 z-30 flex items-center gap-3 border-b border-border-light dark:border-border-dark bg-surface-light/80 dark:bg-surface-dark/80 backdrop-blur-md px-4 py-3 lg:px-6">
      <button
        className="lg:hidden text-slate-500 dark:text-slate-300"
        onClick={() => setMobileSidebarOpen(true)}
      >
        <FiMenu className="h-6 w-6" />
      </button>

      <h1 className="font-display text-lg font-bold text-slate-800 dark:text-white shrink-0">
        {title}
      </h1>

      <div className="relative ml-2 hidden md:block flex-1 max-w-md">
        <FiSearch className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" />
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={handleSearchKeyDown}
          placeholder="Search your research history..."
          className="w-full rounded-xl border border-border-light dark:border-border-dark bg-panel-light dark:bg-panel-dark py-2 pl-9 pr-3 text-sm text-slate-700 dark:text-slate-200 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-brand-500/40 transition-all"
        />
      </div>

      <div className="ml-auto flex items-center gap-3">
        <ThemeToggle />
        <button
          onClick={() => navigate("/settings")}
          className="grid h-9 w-9 place-items-center rounded-xl border border-border-light dark:border-border-dark text-slate-500 dark:text-slate-300 hover:text-brand-600 dark:hover:text-brand-400 hover:border-brand-400 transition-colors"
          title="Settings"
        >
          <FiSettings className="h-4 w-4" />
        </button>
        <div className="grid h-9 w-9 place-items-center rounded-xl bg-gradient-to-br from-brand-500 to-brand-700 text-white shadow-soft">
          <FiUser className="h-4 w-4" />
        </div>
      </div>
    </header>
  );
}
