import { useState } from "react";
import { FiExternalLink, FiCopy, FiCheck } from "react-icons/fi";
import { Card } from "@/components/ui/Card";
import type { SourceOut } from "@/types";

function getDomain(url: string): string {
  try {
    return new URL(url).hostname.replace("www.", "");
  } catch {
    return url;
  }
}

export function SearchResultCard({ source, index }: { source: SourceOut; index: number }) {
  const [copied, setCopied] = useState(false);
  const domain = getDomain(source.url);

  const handleCopy = async () => {
    await navigator.clipboard.writeText(source.url);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  return (
    <Card hover className="p-4">
      <div className="flex items-start gap-3">
        <img
          src={`https://www.google.com/s2/favicons?domain=${domain}&sz=64`}
          alt=""
          className="h-8 w-8 shrink-0 rounded-lg border border-border-light dark:border-border-dark bg-white object-contain p-1"
          onError={(e) => {
            (e.target as HTMLImageElement).style.visibility = "hidden";
          }}
        />
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-1.5 text-xs text-slate-400 dark:text-slate-500">
            <span className="font-medium text-slate-500 dark:text-slate-400">
              {index}.
            </span>
            <span className="truncate">{domain}</span>
          </div>
          <h4 className="mt-0.5 truncate font-semibold text-sm text-slate-800 dark:text-slate-100">
            {source.title}
          </h4>
          <p className="mt-1.5 text-xs leading-relaxed text-slate-500 dark:text-slate-400 line-clamp-3">
            {source.snippet || source.content.slice(0, 180)}
          </p>

          <div className="mt-3 flex items-center gap-2">
            <a
              href={source.url}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1 rounded-lg bg-brand-500/10 px-2.5 py-1 text-xs font-medium text-brand-600 dark:text-brand-400 hover:bg-brand-500/20 transition-colors"
            >
              <FiExternalLink className="h-3 w-3" /> Visit Source
            </a>
            <button
              onClick={handleCopy}
              className="inline-flex items-center gap-1 rounded-lg bg-slate-500/10 px-2.5 py-1 text-xs font-medium text-slate-500 dark:text-slate-400 hover:bg-slate-500/20 transition-colors"
            >
              {copied ? <FiCheck className="h-3 w-3" /> : <FiCopy className="h-3 w-3" />}
              {copied ? "Copied" : "Copy URL"}
            </button>
          </div>
        </div>
      </div>
    </Card>
  );
}
