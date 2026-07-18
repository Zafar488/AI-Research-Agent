import { FiGithub, FiBookOpen } from "react-icons/fi";

const VERSION = "1.0.0";

export function Footer() {
  return (
    <footer className="border-t border-border-light dark:border-border-dark px-6 py-5 text-xs text-slate-400 dark:text-slate-500">
      <div className="flex flex-col sm:flex-row items-center justify-between gap-3">
        <p>AI Research Agent &copy; {new Date().getFullYear()} — v{VERSION}</p>
        <div className="flex items-center gap-4">
          <a
            href="https://github.com"
            target="_blank"
            rel="noreferrer"
            className="flex items-center gap-1.5 hover:text-brand-500 transition-colors"
          >
            <FiGithub className="h-3.5 w-3.5" /> GitHub
          </a>
          <a href="/help" className="flex items-center gap-1.5 hover:text-brand-500 transition-colors">
            <FiBookOpen className="h-3.5 w-3.5" /> Documentation
          </a>
        </div>
      </div>
    </footer>
  );
}
