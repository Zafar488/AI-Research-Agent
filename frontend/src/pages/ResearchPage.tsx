import { AnimatePresence, motion } from "framer-motion";
import { Hero } from "@/components/research/Hero";
import { ResearchForm } from "@/components/research/ResearchForm";
import { LoadingIndicator } from "@/components/research/LoadingIndicator";
import { SearchResultCard } from "@/components/research/SearchResultCard";
import { ReportViewer } from "@/components/research/ReportViewer";
import { StatsPanel } from "@/components/research/StatsPanel";
import { AgentPlanPanel } from "@/components/research/AgentPlanPanel";
import { useResearch } from "@/hooks/useResearch";
import { useSettings } from "@/hooks/useSettings";
import { useToast } from "@/context/ToastContext";
import { usePreferencesStore } from "@/context/PreferencesStore";
import type { Provider, ResearchRequest } from "@/types";

export default function ResearchPage() {
  const { step, result, error, isLoading, run } = useResearch();
  const { settings } = useSettings();
  const { showToast } = useToast();
  const prefs = usePreferencesStore();

  const handleSubmit = async (payload: ResearchRequest) => {
    try {
      await run(payload);
    } catch {
      showToast(error || "The research run failed. Check the backend logs for details.", "error");
    }
  };

  return (
    <div className="mx-auto max-w-6xl space-y-8">
      <Hero />

      <ResearchForm
        onSubmit={handleSubmit}
        isLoading={isLoading}
        defaultProvider={prefs.defaultProvider || (settings?.default_provider as Provider) || "groq"}
        defaultModel={prefs.defaultModel || settings?.default_model}
        defaultTemperature={prefs.defaultTemperature ?? settings?.default_temperature}
      />

      <AnimatePresence mode="wait">
        {isLoading && (
          <motion.div key="loading" exit={{ opacity: 0 }}>
            <LoadingIndicator currentStep={step} />
          </motion.div>
        )}

        {!isLoading && error && (
          <motion.div
            key="error"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="rounded-2xl border border-red-500/20 bg-red-500/5 p-5 text-sm text-red-600 dark:text-red-400"
          >
            <strong className="block mb-1">Research failed</strong>
            {error}
          </motion.div>
        )}

        {!isLoading && result && (
          <motion.div
            key="results"
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.35 }}
            className="space-y-6"
          >
            <AgentPlanPanel result={result} />

            <div>
              <h3 className="mb-3 text-sm font-semibold text-slate-800 dark:text-slate-100">
                Search Results
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {result.sources.map((source, i) => (
                  <SearchResultCard key={source.url} source={source} index={i + 1} />
                ))}
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-[1fr_280px] gap-6 items-start">
              <ReportViewer result={result} />
              <StatsPanel result={result} />
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
