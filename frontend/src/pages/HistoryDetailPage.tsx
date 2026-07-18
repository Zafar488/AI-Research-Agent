import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { FiArrowLeft } from "react-icons/fi";
import { ReportViewer } from "@/components/research/ReportViewer";
import { StatsPanel } from "@/components/research/StatsPanel";
import { SkeletonCard } from "@/components/ui/Skeleton";
import { Button } from "@/components/ui/Button";
import { api, extractErrorMessage } from "@/services/api";
import type { ResearchResponse } from "@/types";

export default function HistoryDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [record, setRecord] = useState<ResearchResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    if (!id) return;
    setIsLoading(true);
    api
      .getHistoryRecord(id)
      .then((res) => setRecord(res.data as ResearchResponse))
      .catch((err) => setError(extractErrorMessage(err)))
      .finally(() => setIsLoading(false));
  }, [id]);

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <Button variant="ghost" size="sm" icon={<FiArrowLeft className="h-4 w-4" />} onClick={() => navigate("/history")}>
        Back to History
      </Button>

      {isLoading && (
        <div className="grid grid-cols-1 lg:grid-cols-[1fr_280px] gap-6">
          <SkeletonCard />
          <SkeletonCard />
        </div>
      )}

      {!isLoading && error && (
        <div className="rounded-2xl border border-red-500/20 bg-red-500/5 p-5 text-sm text-red-600 dark:text-red-400">
          {error}
        </div>
      )}

      {!isLoading && record && (
        <div className="grid grid-cols-1 lg:grid-cols-[1fr_280px] gap-6 items-start">
          <ReportViewer result={record} />
          <StatsPanel result={record} />
        </div>
      )}
    </div>
  );
}
