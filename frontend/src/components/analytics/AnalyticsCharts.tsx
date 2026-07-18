import {
  ResponsiveContainer,
  LineChart,
  Line,
  AreaChart,
  Area,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from "recharts";
import { ChartCard } from "./ChartCard";
import type { AnalyticsResponse } from "@/types";

const COLORS = ["#4f46e5", "#818cf8", "#c7d2fe", "#312e81", "#a5b4fc"];

const tooltipStyle = {
  borderRadius: 12,
  border: "1px solid rgba(148,163,184,0.2)",
  fontSize: 12,
  background: "rgba(20, 20, 30, 0.9)",
  color: "#fff",
};

export function WeeklySearchesChart({ data }: { data: AnalyticsResponse["weekly_searches"] }) {
  return (
    <ChartCard title="Weekly Searches">
      {data.length === 0 ? (
        <EmptyState />
      ) : (
        <ResponsiveContainer width="100%" height={220}>
          <AreaChart data={data}>
            <defs>
              <linearGradient id="weeklyGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#4f46e5" stopOpacity={0.4} />
                <stop offset="95%" stopColor="#4f46e5" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.15)" />
            <XAxis dataKey="period" tick={{ fontSize: 11 }} stroke="#94a3b8" />
            <YAxis allowDecimals={false} tick={{ fontSize: 11 }} stroke="#94a3b8" />
            <Tooltip contentStyle={tooltipStyle} />
            <Area type="monotone" dataKey="count" stroke="#4f46e5" fill="url(#weeklyGradient)" strokeWidth={2} />
          </AreaChart>
        </ResponsiveContainer>
      )}
    </ChartCard>
  );
}

export function MonthlySearchesChart({ data }: { data: AnalyticsResponse["monthly_searches"] }) {
  return (
    <ChartCard title="Monthly Searches">
      {data.length === 0 ? (
        <EmptyState />
      ) : (
        <ResponsiveContainer width="100%" height={220}>
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.15)" />
            <XAxis dataKey="period" tick={{ fontSize: 11 }} stroke="#94a3b8" />
            <YAxis allowDecimals={false} tick={{ fontSize: 11 }} stroke="#94a3b8" />
            <Tooltip contentStyle={tooltipStyle} />
            <Line type="monotone" dataKey="count" stroke="#818cf8" strokeWidth={2.5} dot={{ r: 3 }} />
          </LineChart>
        </ResponsiveContainer>
      )}
    </ChartCard>
  );
}

export function PopularTopicsChart({ data }: { data: AnalyticsResponse["popular_topics"] }) {
  return (
    <ChartCard title="Popular Topics">
      {data.length === 0 ? (
        <EmptyState />
      ) : (
        <ResponsiveContainer width="100%" height={240}>
          <BarChart data={data} layout="vertical" margin={{ left: 12 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.15)" horizontal={false} />
            <XAxis type="number" allowDecimals={false} tick={{ fontSize: 11 }} stroke="#94a3b8" />
            <YAxis
              type="category"
              dataKey="topic"
              width={110}
              tick={{ fontSize: 11 }}
              stroke="#94a3b8"
            />
            <Tooltip contentStyle={tooltipStyle} />
            <Bar dataKey="count" fill="#4f46e5" radius={[0, 6, 6, 0]} />
          </BarChart>
        </ResponsiveContainer>
      )}
    </ChartCard>
  );
}

export function ProviderUsageChart({ data }: { data: AnalyticsResponse["provider_usage"] }) {
  const chartData = Object.entries(data).map(([provider, count]) => ({ name: provider, value: count }));

  return (
    <ChartCard title="Provider Usage (OpenAI vs Groq)">
      {chartData.length === 0 ? (
        <EmptyState />
      ) : (
        <ResponsiveContainer width="100%" height={220}>
          <PieChart>
            <Pie
              data={chartData}
              dataKey="value"
              nameKey="name"
              innerRadius={55}
              outerRadius={80}
              paddingAngle={3}
            >
              {chartData.map((_, i) => (
                <Cell key={i} fill={COLORS[i % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip contentStyle={tooltipStyle} />
            <Legend wrapperStyle={{ fontSize: 12 }} />
          </PieChart>
        </ResponsiveContainer>
      )}
    </ChartCard>
  );
}

function EmptyState() {
  return (
    <div className="flex h-[200px] items-center justify-center text-sm text-slate-400 dark:text-slate-500">
      No data yet — run a research query to see analytics here.
    </div>
  );
}
