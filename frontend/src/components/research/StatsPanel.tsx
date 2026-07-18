import { FiClock, FiCpu, FiLink, FiType, FiCalendar } from "react-icons/fi";
import { Card } from "@/components/ui/Card";
import type { ResearchResponse } from "@/types";

function formatTimestamp(iso: string): string {
  try {
    return new Date(iso).toLocaleString(undefined, {
      dateStyle: "medium",
      timeStyle: "short",
    });
  } catch {
    return iso;
  }
}

const STATS = (result: ResearchResponse) => [
  { icon: FiClock, label: "Execution Time", value: `${result.execution_time_seconds}s` },
  { icon: FiCpu, label: "Provider", value: `${result.provider} · ${result.model_name}` },
  { icon: FiLink, label: "Sources", value: String(result.source_count) },
  { icon: FiType, label: "Words Generated", value: result.word_count.toLocaleString() },
  { icon: FiCalendar, label: "Generated", value: formatTimestamp(result.created_at) },
];

export function StatsPanel({ result }: { result: ResearchResponse }) {
  return (
    <Card className="p-5">
      <h3 className="mb-4 text-sm font-semibold text-slate-800 dark:text-slate-100">
        Research Statistics
      </h3>
      <div className="space-y-4">
        {STATS(result).map(({ icon: Icon, label, value }) => (
          <div key={label} className="flex items-center gap-3">
            <div className="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-brand-500/10 text-brand-600 dark:text-brand-400">
              <Icon className="h-4 w-4" />
            </div>
            <div className="min-w-0">
              <p className="text-[11px] uppercase tracking-wide text-slate-400">{label}</p>
              <p className="truncate text-sm font-medium text-slate-700 dark:text-slate-200">
                {value}
              </p>
            </div>
          </div>
        ))}
      </div>
    </Card>
  );
}
