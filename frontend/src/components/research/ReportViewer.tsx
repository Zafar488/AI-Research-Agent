import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  FiCopy,
  FiDownload,
  FiPrinter,
  FiMaximize2,
  FiMinimize2,
  FiShare2,
  FiCheck,
  FiFileText,
} from "react-icons/fi";
import { Card } from "@/components/ui/Card";
import { api } from "@/services/api";
import { parseReportSections } from "@/utils/parseReport";
import { useToast } from "@/context/ToastContext";
import type { ResearchResponse } from "@/types";

interface ReportViewerProps {
  result: ResearchResponse;
}

export function ReportViewer({ result }: ReportViewerProps) {
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [copied, setCopied] = useState(false);
  const { showToast } = useToast();

  const sections = parseReportSections(result.report);

  const handleCopy = async () => {
    await navigator.clipboard.writeText(result.text_report);
    setCopied(true);
    showToast("Report copied to clipboard.", "success");
    setTimeout(() => setCopied(false), 1500);
  };

  const handleDownload = (fmt: "txt" | "md" | "json") => {
    const url = api.downloadUrl(result.id, fmt);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${result.id}.${fmt}`;
    document.body.appendChild(link);
    link.click();
    link.remove();
  };

  const handleShare = async () => {
    const shareUrl = `${window.location.origin}/history/${result.id}`;
    await navigator.clipboard.writeText(shareUrl);
    showToast("Shareable link copied to clipboard.", "success");
  };

  const content = (
    <Card className={`overflow-hidden ${isFullscreen ? "h-full rounded-none border-0" : ""}`}>
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-border-light dark:border-border-dark px-5 py-4 print:hidden">
        <div className="flex items-center gap-2 min-w-0">
          <FiFileText className="h-4 w-4 shrink-0 text-brand-500" />
          <h3 className="truncate font-semibold text-sm text-slate-800 dark:text-slate-100">
            {result.topic}
          </h3>
        </div>
        <div className="flex flex-wrap items-center gap-1.5">
          <ToolbarButton onClick={handleCopy} icon={copied ? FiCheck : FiCopy} label="Copy" />
          <ToolbarButton onClick={() => handleDownload("txt")} icon={FiDownload} label="TXT" />
          <ToolbarButton onClick={() => handleDownload("md")} icon={FiDownload} label="MD" />
          <ToolbarButton onClick={() => handleDownload("json")} icon={FiDownload} label="JSON" />
          <ToolbarButton onClick={() => window.print()} icon={FiPrinter} label="Print" />
          <ToolbarButton onClick={handleShare} icon={FiShare2} label="Share" />
          <ToolbarButton
            onClick={() => setIsFullscreen((v) => !v)}
            icon={isFullscreen ? FiMinimize2 : FiMaximize2}
            label={isFullscreen ? "Exit" : "Fullscreen"}
          />
        </div>
      </div>

      <div
        id="print-area"
        className="max-h-[70vh] overflow-y-auto px-6 py-6 print:max-h-none print:overflow-visible"
      >
        <div className="prose prose-sm dark:prose-invert max-w-none">
          {sections.map((section) => (
            <section key={section.heading} className="mb-6 last:mb-0">
              <h4 className="mb-2 font-display text-base font-bold text-slate-800 dark:text-white">
                {section.heading}
              </h4>
              <div className="space-y-1.5 text-sm leading-relaxed text-slate-600 dark:text-slate-300">
                {section.content.split("\n").map((line, i) =>
                  line.trim().startsWith("-") ? (
                    <div key={i} className="flex gap-2 pl-1">
                      <span className="mt-1.5 h-1 w-1 shrink-0 rounded-full bg-brand-500" />
                      <span>{line.replace(/^-\s*/, "")}</span>
                    </div>
                  ) : line.trim() ? (
                    <p key={i}>{line}</p>
                  ) : null,
                )}
              </div>
            </section>
          ))}

          <section className="mt-8 border-t border-border-light dark:border-border-dark pt-5">
            <h4 className="mb-3 font-display text-base font-bold text-slate-800 dark:text-white">
              References
            </h4>
            <ol className="space-y-1.5 text-sm">
              {result.sources.map((s, i) => (
                <li key={s.url} className="text-slate-500 dark:text-slate-400">
                  {i + 1}.{" "}
                  <a
                    href={s.url}
                    target="_blank"
                    rel="noreferrer"
                    className="text-brand-600 dark:text-brand-400 hover:underline"
                  >
                    {s.title}
                  </a>
                </li>
              ))}
            </ol>
          </section>
        </div>
      </div>
    </Card>
  );

  return (
    <AnimatePresence>
      {isFullscreen ? (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="fixed inset-0 z-[80] bg-panel-light dark:bg-surface-dark p-4 sm:p-8"
        >
          {content}
        </motion.div>
      ) : (
        content
      )}
    </AnimatePresence>
  );
}

function ToolbarButton({
  onClick,
  icon: Icon,
  label,
}: {
  onClick: () => void;
  icon: typeof FiCopy;
  label: string;
}) {
  return (
    <button
      onClick={onClick}
      className="inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-medium text-slate-500 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-white/5 hover:text-brand-600 dark:hover:text-brand-400 transition-colors"
    >
      <Icon className="h-3.5 w-3.5" />
      <span className="hidden sm:inline">{label}</span>
    </button>
  );
}
