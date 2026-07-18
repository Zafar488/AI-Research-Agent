import { FiCheckCircle, FiCompass, FiSearch } from "react-icons/fi";
import { Card } from "@/components/ui/Card";
import type { ResearchResponse } from "@/types";

export function AgentPlanPanel({ result }: { result: ResearchResponse }) {
  if (!result.research_objective || !result.research_queries?.length) return null;

  return (
    <Card className="overflow-hidden">
      <div className="flex items-center justify-between gap-3 border-b border-border-light px-5 py-4 dark:border-border-dark">
        <div className="flex items-center gap-2">
          <FiCompass className="h-4 w-4 text-brand-500" />
          <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-100">
            Agent Research Plan
          </h3>
        </div>
        <span className="rounded-full bg-emerald-500/10 px-2.5 py-1 text-xs font-medium text-emerald-600 dark:text-emerald-400">
          {result.search_iterations ?? 1} search round{(result.search_iterations ?? 1) === 1 ? "" : "s"}
        </span>
      </div>

      <div className="grid gap-5 p-5 lg:grid-cols-[1.1fr_1fr]">
        <div>
          <p className="mb-1.5 text-xs font-semibold uppercase tracking-wide text-slate-400">
            Objective
          </p>
          <p className="text-sm leading-relaxed text-slate-600 dark:text-slate-300">
            {result.research_objective}
          </p>

          {!!result.required_evidence?.length && (
            <div className="mt-4 flex flex-wrap gap-2">
              {result.required_evidence.map((area) => (
                <span
                  key={area}
                  className="inline-flex items-center gap-1.5 rounded-full bg-slate-100 px-2.5 py-1 text-xs text-slate-600 dark:bg-white/5 dark:text-slate-300"
                >
                  <FiCheckCircle className="h-3 w-3 text-emerald-500" />
                  {area}
                </span>
              ))}
            </div>
          )}

          {result.evaluation_reason && (
            <div className="mt-4 rounded-lg border border-border-light p-3 dark:border-border-dark">
              <p className="mb-1 text-xs font-semibold text-slate-500 dark:text-slate-400">
                Evidence decision: {result.evidence_sufficient ? "Sufficient" : "Limit reached"}
              </p>
              <p className="text-xs leading-relaxed text-slate-500 dark:text-slate-400">
                {result.evaluation_reason}
              </p>
            </div>
          )}

          {!!result.information_gaps?.length && !result.evidence_sufficient && (
            <div className="mt-3">
              <p className="mb-1 text-xs font-semibold text-amber-600 dark:text-amber-400">
                Remaining evidence gaps
              </p>
              <ul className="list-disc space-y-1 pl-4 text-xs text-slate-500 dark:text-slate-400">
                {result.information_gaps.map((gap) => <li key={gap}>{gap}</li>)}
              </ul>
            </div>
          )}
        </div>

        <div>
          <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-400">
            Queries researched
          </p>
          <ol className="space-y-2">
            {result.research_queries.map((query, index) => (
              <li
                key={`${query}-${index}`}
                className="flex gap-2 rounded-lg bg-slate-50 px-3 py-2 text-xs text-slate-600 dark:bg-white/[0.03] dark:text-slate-300"
              >
                <FiSearch className="mt-0.5 h-3.5 w-3.5 shrink-0 text-brand-500" />
                <span>{query}</span>
              </li>
            ))}
          </ol>
        </div>
      </div>
      {result.review_iterations !== undefined && (
        <div className="flex flex-wrap items-center gap-2 border-t border-border-light px-5 py-3 text-xs dark:border-border-dark">
          <span className={result.report_approved ? "text-emerald-600 dark:text-emerald-400" : "text-amber-600 dark:text-amber-400"}>
            Report {result.report_approved ? "approved" : "completed at review limit"}
          </span>
          <span className="text-slate-400">•</span>
          <span className="text-slate-500 dark:text-slate-400">
            {result.review_iterations} review round{result.review_iterations === 1 ? "" : "s"}
          </span>
        </div>
      )}
    </Card>
  );
}
