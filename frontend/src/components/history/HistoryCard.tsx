import { useNavigate } from "react-router-dom";
import { FiClock, FiCpu, FiLink, FiTrash2, FiExternalLink, FiDownload } from "react-icons/fi";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { api } from "@/services/api";
import type { HistoryItem } from "@/types";

interface HistoryCardProps {
  item: HistoryItem;
  onDelete: (id: string) => void;
}

export function HistoryCard({ item, onDelete }: HistoryCardProps) {
  const navigate = useNavigate();

  const formattedDate = new Date(item.created_at).toLocaleString(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  });

  return (
    <Card hover className="p-4">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0 flex-1">
          <h4 className="truncate font-semibold text-sm text-slate-800 dark:text-slate-100">
            {item.topic}
          </h4>
          <div className="mt-2 flex flex-wrap items-center gap-2">
            <Badge tone="brand">{item.provider}</Badge>
            <Badge tone="neutral">{item.model_name}</Badge>
          </div>
        </div>
      </div>

      <div className="mt-3 grid grid-cols-3 gap-2 text-xs text-slate-500 dark:text-slate-400">
        <div className="flex items-center gap-1">
          <FiClock className="h-3 w-3" /> {item.execution_time_seconds}s
        </div>
        <div className="flex items-center gap-1">
          <FiLink className="h-3 w-3" /> {item.source_count} sources
        </div>
        <div className="flex items-center gap-1">
          <FiCpu className="h-3 w-3" /> {item.word_count}w
        </div>
      </div>

      <p className="mt-2 text-[11px] text-slate-400">{formattedDate}</p>

      <div className="mt-3 flex items-center gap-2 border-t border-border-light dark:border-border-dark pt-3">
        <button
          onClick={() => navigate(`/history/${item.id}`)}
          className="inline-flex items-center gap-1 rounded-lg bg-brand-500/10 px-2.5 py-1 text-xs font-medium text-brand-600 dark:text-brand-400 hover:bg-brand-500/20 transition-colors"
        >
          <FiExternalLink className="h-3 w-3" /> Open
        </button>
        <a
          href={api.downloadUrl(item.id, "md")}
          download={`${item.id}.md`}
          className="inline-flex items-center gap-1 rounded-lg bg-slate-500/10 px-2.5 py-1 text-xs font-medium text-slate-500 dark:text-slate-400 hover:bg-slate-500/20 transition-colors"
        >
          <FiDownload className="h-3 w-3" /> Download
        </a>
        <button
          onClick={() => onDelete(item.id)}
          className="ml-auto inline-flex items-center gap-1 rounded-lg bg-red-500/10 px-2.5 py-1 text-xs font-medium text-red-500 dark:text-red-400 hover:bg-red-500/20 transition-colors"
        >
          <FiTrash2 className="h-3 w-3" /> Delete
        </button>
      </div>
    </Card>
  );
}
