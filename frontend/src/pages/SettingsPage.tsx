import { useEffect } from "react";
import { FiCheckCircle, FiXCircle } from "react-icons/fi";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { ThemeToggle } from "@/components/layout/ThemeToggle";
import { SkeletonCard } from "@/components/ui/Skeleton";
import { useSettings } from "@/hooks/useSettings";
import { usePreferencesStore } from "@/context/PreferencesStore";
import type { Provider } from "@/types";

const MODEL_OPTIONS: Record<Provider, string[]> = {
  groq: ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"],
  openai: ["gpt-4o-mini", "gpt-4o", "gpt-4-turbo"],
};

export default function SettingsPage() {
  const { settings, isLoading, error } = useSettings();
  const prefs = usePreferencesStore();

  useEffect(() => {
    document.documentElement.classList.toggle("reduce-motion", !prefs.animationsEnabled);
  }, [prefs.animationsEnabled]);

  const provider = prefs.defaultProvider || (settings?.default_provider as Provider) || "groq";

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div>
        <h2 className="font-display text-2xl font-bold text-slate-800 dark:text-white">Settings</h2>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Preferences are saved locally in your browser. Backend configuration comes from your
          server's <code className="text-xs">.env</code> file.
        </p>
      </div>

      <Card className="p-5 space-y-4">
        <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-100">Appearance</h3>
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm font-medium text-slate-700 dark:text-slate-200">Theme</p>
            <p className="text-xs text-slate-400">Light, dark, or match your system.</p>
          </div>
          <ThemeToggle />
        </div>
        <div className="flex items-center justify-between border-t border-border-light dark:border-border-dark pt-4">
          <div>
            <p className="text-sm font-medium text-slate-700 dark:text-slate-200">Animations</p>
            <p className="text-xs text-slate-400">Disable motion effects across the app.</p>
          </div>
          <button
            onClick={() => prefs.setAnimationsEnabled(!prefs.animationsEnabled)}
            className={`relative h-6 w-11 rounded-full transition-colors ${
              prefs.animationsEnabled ? "bg-brand-600" : "bg-slate-300 dark:bg-slate-700"
            }`}
          >
            <span
              className={`absolute top-0.5 h-5 w-5 rounded-full bg-white shadow transition-transform ${
                prefs.animationsEnabled ? "translate-x-5" : "translate-x-0.5"
              }`}
            />
          </button>
        </div>
      </Card>

      <Card className="p-5 space-y-4">
        <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-100">
          Default Research Settings
        </h3>
        <p className="text-xs text-slate-400 -mt-2">
          Used to prefill the research form. You can still change these per-request.
        </p>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="mb-1 block text-xs font-medium text-slate-500 dark:text-slate-400">
              Default Provider
            </label>
            <select
              value={provider}
              onChange={(e) => prefs.setDefaultProvider(e.target.value as Provider)}
              className="w-full rounded-lg border border-border-light dark:border-border-dark bg-panel-light dark:bg-surface-dark px-2.5 py-2 text-sm text-slate-700 dark:text-slate-200 focus:outline-none focus:ring-2 focus:ring-brand-500/40"
            >
              <option value="groq">Groq (Llama)</option>
              <option value="openai">OpenAI</option>
            </select>
          </div>
          <div>
            <label className="mb-1 block text-xs font-medium text-slate-500 dark:text-slate-400">
              Default Model
            </label>
            <select
              value={prefs.defaultModel || MODEL_OPTIONS[provider][0]}
              onChange={(e) => prefs.setDefaultModel(e.target.value)}
              className="w-full rounded-lg border border-border-light dark:border-border-dark bg-panel-light dark:bg-surface-dark px-2.5 py-2 text-sm text-slate-700 dark:text-slate-200 focus:outline-none focus:ring-2 focus:ring-brand-500/40"
            >
              {MODEL_OPTIONS[provider].map((m) => (
                <option key={m} value={m}>
                  {m}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div>
          <label className="mb-1 flex items-center justify-between text-xs font-medium text-slate-500 dark:text-slate-400">
            <span>Default Temperature</span>
            <span>{(prefs.defaultTemperature ?? settings?.default_temperature ?? 0.3).toFixed(2)}</span>
          </label>
          <input
            type="range"
            min={0}
            max={1}
            step={0.05}
            value={prefs.defaultTemperature ?? settings?.default_temperature ?? 0.3}
            onChange={(e) => prefs.setDefaultTemperature(Number(e.target.value))}
            className="w-full accent-brand-600"
          />
        </div>
      </Card>

      <Card className="p-5 space-y-4">
        <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-100">
          Backend Configuration
        </h3>
        {isLoading && <SkeletonCard />}
        {error && (
          <p className="text-sm text-red-500">Could not reach the backend: {error}</p>
        )}
        {settings && (
          <div className="space-y-3 text-sm">
            <Row label="Server Default Provider">
              <Badge tone="brand">{settings.default_provider}</Badge>
            </Row>
            <Row label="Server Default Model">
              <Badge tone="neutral">{settings.default_model}</Badge>
            </Row>
            <Row label="Max Search Results">
              <span className="text-slate-600 dark:text-slate-300">{settings.max_search_results}</span>
            </Row>
            <Row label="OpenAI Key Configured">
              <ConfiguredIcon ok={settings.openai_configured} />
            </Row>
            <Row label="Groq Key Configured">
              <ConfiguredIcon ok={settings.groq_configured} />
            </Row>
          </div>
        )}
      </Card>
    </div>
  );
}

function Row({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div className="flex items-center justify-between">
      <span className="text-slate-500 dark:text-slate-400">{label}</span>
      {children}
    </div>
  );
}

function ConfiguredIcon({ ok }: { ok: boolean }) {
  return ok ? (
    <FiCheckCircle className="h-4 w-4 text-emerald-500" />
  ) : (
    <FiXCircle className="h-4 w-4 text-red-400" />
  );
}
