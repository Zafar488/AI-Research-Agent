import { FiMonitor, FiMoon, FiSun } from "react-icons/fi";
import { useTheme } from "@/context/ThemeContext";

const OPTIONS = [
  { mode: "light" as const, icon: FiSun, label: "Light" },
  { mode: "dark" as const, icon: FiMoon, label: "Dark" },
  { mode: "system" as const, icon: FiMonitor, label: "System" },
];

export function ThemeToggle() {
  const { mode, setMode } = useTheme();

  return (
    <div className="flex items-center gap-0.5 rounded-xl border border-border-light dark:border-border-dark bg-panel-light dark:bg-panel-dark p-1">
      {OPTIONS.map(({ mode: optionMode, icon: Icon, label }) => (
        <button
          key={optionMode}
          onClick={() => setMode(optionMode)}
          title={label}
          className={`grid h-7 w-7 place-items-center rounded-lg transition-colors ${
            mode === optionMode
              ? "bg-brand-500 text-white shadow-soft"
              : "text-slate-400 hover:text-slate-700 dark:hover:text-slate-200"
          }`}
        >
          <Icon className="h-3.5 w-3.5" />
        </button>
      ))}
    </div>
  );
}
