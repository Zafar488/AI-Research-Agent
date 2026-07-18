import type { ReactNode } from "react";
import { Card } from "@/components/ui/Card";

export function ChartCard({ title, children }: { title: string; children: ReactNode }) {
  return (
    <Card className="p-5">
      <h3 className="mb-4 text-sm font-semibold text-slate-800 dark:text-slate-100">{title}</h3>
      {children}
    </Card>
  );
}
