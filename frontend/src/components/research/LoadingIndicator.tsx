import { motion } from "framer-motion";
import { FiCheck, FiLoader } from "react-icons/fi";
import type { ResearchStep } from "@/hooks/useResearch";

const STEPS: { key: ResearchStep; label: string }[] = [
  { key: "planning", label: "Creating an autonomous research plan..." },
  { key: "searching", label: "Running multiple targeted searches..." },
  { key: "collecting", label: "Cleaning and merging evidence..." },
  { key: "analyzing", label: "Analyzing collected evidence..." },
  { key: "generating", label: "Generating report..." },
  { key: "references", label: "Preparing references..." },
];

export function LoadingIndicator({ currentStep }: { currentStep: ResearchStep }) {
  const currentIndex = STEPS.findIndex((s) => s.key === currentStep);
  const progressPercent =
    currentIndex >= 0 ? ((currentIndex + 1) / STEPS.length) * 100 : 0;

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      className="rounded-2xl border border-border-light dark:border-border-dark bg-surface-light dark:bg-panel-dark shadow-panel p-6"
    >
      <div className="mb-5 h-1.5 w-full overflow-hidden rounded-full bg-slate-200/60 dark:bg-white/[0.06]">
        <motion.div
          className="h-full rounded-full bg-gradient-to-r from-brand-500 to-brand-600"
          animate={{ width: `${progressPercent}%` }}
          transition={{ duration: 0.4 }}
        />
      </div>

      <div className="space-y-3">
        {STEPS.map((step, index) => {
          const isDone = index < currentIndex;
          const isActive = index === currentIndex;
          return (
            <div key={step.key} className="flex items-center gap-3">
              <div
                className={`grid h-6 w-6 shrink-0 place-items-center rounded-full border transition-colors ${
                  isDone
                    ? "border-emerald-500 bg-emerald-500 text-white"
                    : isActive
                      ? "border-brand-500 text-brand-500"
                      : "border-slate-300 dark:border-slate-700 text-slate-300 dark:text-slate-700"
                }`}
              >
                {isDone ? (
                  <FiCheck className="h-3.5 w-3.5" />
                ) : isActive ? (
                  <FiLoader className="h-3.5 w-3.5 animate-spin" />
                ) : (
                  <span className="h-1.5 w-1.5 rounded-full bg-current" />
                )}
              </div>
              <span
                className={`text-sm transition-colors ${
                  isDone
                    ? "text-slate-400 dark:text-slate-500 line-through"
                    : isActive
                      ? "text-slate-800 dark:text-white font-medium"
                      : "text-slate-400 dark:text-slate-600"
                }`}
              >
                {step.label}
              </span>
            </div>
          );
        })}
      </div>
    </motion.div>
  );
}
