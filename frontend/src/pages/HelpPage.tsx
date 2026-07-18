import { useState } from "react";
import { FiChevronDown } from "react-icons/fi";
import { Card } from "@/components/ui/Card";

const FAQS = [
  {
    q: "Why did my research request fail?",
    a: "This usually means the backend API couldn't reach Tavily or your chosen LLM provider — check that TAVILY_API_KEY and the matching provider key (OPENAI_API_KEY or GROQ_API_KEY) are set in the backend's .env file, and that backend_api is running.",
  },
  {
    q: "Where are my reports saved?",
    a: "Every research run is saved on the server in the output/ folder as .txt, .md, and .json files. The History page reads directly from those JSON files.",
  },
  {
    q: "Can I switch between OpenAI and Groq per request?",
    a: "Yes — open Advanced Settings on the Research page, or set a default in Settings. This is passed to the backend per-request without changing your .env file.",
  },
  {
    q: "Why is analytics empty?",
    a: "Analytics is computed entirely from your saved research history. Run at least one research query and it will populate automatically.",
  },
  {
    q: "How do I connect this frontend to my own backend URL?",
    a: "Set VITE_API_BASE_URL in frontend/.env to your backend_api server's URL, then rebuild or restart the dev server.",
  },
];

export default function HelpPage() {
  const [openIndex, setOpenIndex] = useState<number | null>(0);

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <h2 className="font-display text-2xl font-bold text-slate-800 dark:text-white">
          Help &amp; FAQ
        </h2>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Common questions about running and using the Research Agent.
        </p>
      </div>

      <Card className="divide-y divide-border-light dark:divide-border-dark p-2">
        {FAQS.map((faq, i) => (
          <div key={faq.q} className="p-4">
            <button
              onClick={() => setOpenIndex(openIndex === i ? null : i)}
              className="flex w-full items-center justify-between gap-3 text-left"
            >
              <span className="text-sm font-medium text-slate-800 dark:text-slate-100">
                {faq.q}
              </span>
              <FiChevronDown
                className={`h-4 w-4 shrink-0 text-slate-400 transition-transform ${
                  openIndex === i ? "rotate-180" : ""
                }`}
              />
            </button>
            {openIndex === i && (
              <p className="mt-2 text-sm text-slate-500 dark:text-slate-400 leading-relaxed">
                {faq.a}
              </p>
            )}
          </div>
        ))}
      </Card>
    </div>
  );
}
