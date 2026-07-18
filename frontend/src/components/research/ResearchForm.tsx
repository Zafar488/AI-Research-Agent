import { useState } from "react";
import { useForm, Controller } from "react-hook-form";
import { motion, AnimatePresence } from "framer-motion";
import { FiSearch, FiSliders, FiChevronDown } from "react-icons/fi";
import { Button } from "@/components/ui/Button";
import type { Provider, ResearchRequest } from "@/types";

const MODEL_OPTIONS: Record<Provider, string[]> = {
  groq: ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"],
  openai: ["gpt-4o-mini", "gpt-4o", "gpt-4-turbo"],
};

interface FormValues {
  topic: string;
  provider: Provider;
  model_name: string;
  temperature: number;
}

interface ResearchFormProps {
  onSubmit: (payload: ResearchRequest) => void;
  isLoading: boolean;
  defaultProvider?: Provider;
  defaultModel?: string;
  defaultTemperature?: number;
}

export function ResearchForm({
  onSubmit,
  isLoading,
  defaultProvider = "groq",
  defaultModel,
  defaultTemperature = 0.3,
}: ResearchFormProps) {
  const [showAdvanced, setShowAdvanced] = useState(false);

  const { register, handleSubmit, control, watch, formState } = useForm<FormValues>({
    defaultValues: {
      topic: "",
      provider: defaultProvider,
      model_name: defaultModel || MODEL_OPTIONS[defaultProvider][0],
      temperature: defaultTemperature,
    },
  });

  const provider = watch("provider");

  const submit = (values: FormValues) => {
    onSubmit({
      topic: values.topic.trim(),
      provider: values.provider,
      model_name: values.model_name,
      temperature: Number(values.temperature),
    });
  };

  return (
    <form onSubmit={handleSubmit(submit)} className="w-full">
      <div className="rounded-2xl border border-border-light dark:border-border-dark bg-surface-light dark:bg-panel-dark shadow-panel p-2">
        <div className="flex items-center gap-2 px-3 py-2">
          <FiSearch className="h-5 w-5 shrink-0 text-slate-400" />
          <input
            {...register("topic", { required: true, minLength: 3, maxLength: 200 })}
            placeholder="What would you like to research today?"
            className="flex-1 bg-transparent py-2 text-base text-slate-800 dark:text-slate-100 placeholder:text-slate-400 focus:outline-none"
            autoFocus
          />
        </div>

        <div className="flex flex-wrap items-center justify-between gap-2 border-t border-border-light dark:border-border-dark px-3 pt-2.5">
          <button
            type="button"
            onClick={() => setShowAdvanced((v) => !v)}
            className="flex items-center gap-1.5 rounded-lg px-2 py-1.5 text-xs font-medium text-slate-500 dark:text-slate-400 hover:text-brand-600 dark:hover:text-brand-400 transition-colors"
          >
            <FiSliders className="h-3.5 w-3.5" />
            Advanced Settings
            <FiChevronDown
              className={`h-3.5 w-3.5 transition-transform ${showAdvanced ? "rotate-180" : ""}`}
            />
          </button>

          <Button
            type="submit"
            size="md"
            isLoading={isLoading}
            icon={<FiSearch className="h-4 w-4" />}
            disabled={!formState.isValid && formState.isSubmitted}
          >
            {isLoading ? "Researching..." : "Start Research"}
          </Button>
        </div>

        <AnimatePresence>
          {showAdvanced && (
            <motion.div
              initial={{ height: 0, opacity: 0 }}
              animate={{ height: "auto", opacity: 1 }}
              exit={{ height: 0, opacity: 0 }}
              transition={{ duration: 0.25 }}
              className="overflow-hidden"
            >
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 px-3 pt-3 pb-2">
                <div>
                  <label className="mb-1 block text-xs font-medium text-slate-500 dark:text-slate-400">
                    Provider
                  </label>
                  <select
                    {...register("provider")}
                    className="w-full rounded-lg border border-border-light dark:border-border-dark bg-panel-light dark:bg-surface-dark px-2.5 py-2 text-sm text-slate-700 dark:text-slate-200 focus:outline-none focus:ring-2 focus:ring-brand-500/40"
                  >
                    <option value="groq">Groq (Llama)</option>
                    <option value="openai">OpenAI</option>
                  </select>
                </div>

                <div>
                  <label className="mb-1 block text-xs font-medium text-slate-500 dark:text-slate-400">
                    Model
                  </label>
                  <select
                    {...register("model_name")}
                    className="w-full rounded-lg border border-border-light dark:border-border-dark bg-panel-light dark:bg-surface-dark px-2.5 py-2 text-sm text-slate-700 dark:text-slate-200 focus:outline-none focus:ring-2 focus:ring-brand-500/40"
                  >
                    {MODEL_OPTIONS[provider].map((m) => (
                      <option key={m} value={m}>
                        {m}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="mb-1 flex items-center justify-between text-xs font-medium text-slate-500 dark:text-slate-400">
                    <span>Temperature</span>
                    <Controller
                      control={control}
                      name="temperature"
                      render={({ field }) => <span>{Number(field.value).toFixed(2)}</span>}
                    />
                  </label>
                  <Controller
                    control={control}
                    name="temperature"
                    render={({ field }) => (
                      <input
                        type="range"
                        min={0}
                        max={1}
                        step={0.05}
                        value={field.value}
                        onChange={(e) => field.onChange(Number(e.target.value))}
                        className="w-full accent-brand-600"
                      />
                    )}
                  />
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </form>
  );
}
