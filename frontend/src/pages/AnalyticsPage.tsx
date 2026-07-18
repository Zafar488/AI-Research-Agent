import { FiSearch, FiClock, FiTrendingUp, FiActivity } from "react-icons/fi";
import { StatCard } from "@/components/analytics/StatCard";
import {
  WeeklySearchesChart,
  MonthlySearchesChart,
  PopularTopicsChart,
  ProviderUsageChart,
} from "@/components/analytics/AnalyticsCharts";
import { HistoryCard } from "@/components/history/HistoryCard";
import { SkeletonCard } from "@/components/ui/Skeleton";
import { useAnalytics } from "@/hooks/useAnalytics";
import { useHistory } from "@/hooks/useHistory";

export default function AnalyticsPage() {
  const { data, isLoading, error } = useAnalytics();
  const { deleteItem } = useHistory();

  if (isLoading) {
    return (
      <div className="mx-auto max-w-6xl grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {Array.from({ length: 4 }).map((_, i) => (
          <SkeletonCard key={i} />
        ))}
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="mx-auto max-w-6xl rounded-2xl border border-red-500/20 bg-red-500/5 p-5 text-sm text-red-600 dark:text-red-400">
        {error || "Could not load analytics."}
      </div>
    );
  }

  const topProvider = Object.entries(data.provider_usage).sort((a, b) => b[1] - a[1])[0];

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <div>
        <h2 className="font-display text-2xl font-bold text-slate-800 dark:text-white">Analytics</h2>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Real usage statistics computed from your saved research history.
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard icon={FiSearch} label="Total Searches" value={data.total_searches} />
        <StatCard
          icon={FiClock}
          label="Avg Execution Time"
          value={`${data.average_execution_time_seconds}s`}
        />
        <StatCard
          icon={FiTrendingUp}
          label="Top Provider"
          value={topProvider ? `${topProvider[0]} (${topProvider[1]})` : "—"}
        />
        <StatCard icon={FiActivity} label="Topics Tracked" value={data.popular_topics.length} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <WeeklySearchesChart data={data.weekly_searches} />
        <MonthlySearchesChart data={data.monthly_searches} />
        <PopularTopicsChart data={data.popular_topics} />
        <ProviderUsageChart data={data.provider_usage} />
      </div>

      <div>
        <h3 className="mb-3 text-sm font-semibold text-slate-800 dark:text-slate-100">
          Recent Activity
        </h3>
        {data.recent_activity.length === 0 ? (
          <p className="text-sm text-slate-400">No recent activity yet.</p>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {data.recent_activity.map((item) => (
              <HistoryCard key={item.id} item={item} onDelete={deleteItem} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
