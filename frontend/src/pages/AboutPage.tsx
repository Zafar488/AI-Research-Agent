import { FiCompass, FiGithub, FiCode } from "react-icons/fi";
import { Card } from "@/components/ui/Card";

export default function AboutPage() {
  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <Card className="p-8 text-center">
        <div className="mx-auto mb-4 grid h-14 w-14 place-items-center rounded-2xl bg-gradient-to-br from-brand-500 to-brand-700 text-white shadow-glow">
          <FiCompass className="h-7 w-7" />
        </div>
        <h2 className="font-display text-2xl font-bold text-slate-800 dark:text-white">
          AI Research Agent
        </h2>
        <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
          A full-stack AI research tool: a Python/LangChain backend that searches the live web
          via Tavily and synthesizes findings with an LLM, paired with this React dashboard.
        </p>
      </Card>

      <Card className="p-6 space-y-4">
        <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-100">Tech Stack</h3>
        <div className="grid grid-cols-2 gap-3 text-sm text-slate-500 dark:text-slate-400">
          <div className="flex items-center gap-2">
            <FiCode className="h-4 w-4 text-brand-500" /> Python, LangChain, FastAPI
          </div>
          <div className="flex items-center gap-2">
            <FiCode className="h-4 w-4 text-brand-500" /> React, TypeScript, Vite
          </div>
          <div className="flex items-center gap-2">
            <FiCode className="h-4 w-4 text-brand-500" /> Tailwind CSS, Framer Motion
          </div>
          <div className="flex items-center gap-2">
            <FiCode className="h-4 w-4 text-brand-500" /> Tavily Search, Groq / OpenAI
          </div>
        </div>
      </Card>

      <div className="text-center">
        <a
          href="https://github.com"
          target="_blank"
          rel="noreferrer"
          className="inline-flex items-center gap-2 text-sm font-medium text-brand-600 dark:text-brand-400 hover:underline"
        >
          <FiGithub className="h-4 w-4" /> View on GitHub
        </a>
      </div>
    </div>
  );
}
