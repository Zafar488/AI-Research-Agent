import { useCallback, useState } from "react";
import { api, extractErrorMessage } from "@/services/api";
import type { ResearchRequest, ResearchResponse } from "@/types";

export type ResearchStep =
  | "idle"
  | "planning"
  | "searching"
  | "collecting"
  | "analyzing"
  | "generating"
  | "references"
  | "done"
  | "error";

interface UseResearchState {
  step: ResearchStep;
  result: ResearchResponse | null;
  error: string | null;
  isLoading: boolean;
}

/**
 * Wraps POST /api/research. The backend call is a single request/response
 * (not streamed), so the step sequence below is a simulated progress
 * indicator timed to typical search+LLM latency - it always resolves to
 * the real "done" or "error" state once the actual response arrives.
 */
export function useResearch() {
  const [state, setState] = useState<UseResearchState>({
    step: "idle",
    result: null,
    error: null,
    isLoading: false,
  });

  const run = useCallback(async (payload: ResearchRequest) => {
    setState({ step: "planning", result: null, error: null, isLoading: true });

    const stepTimers: ReturnType<typeof setTimeout>[] = [];
    const schedule = (step: ResearchStep, delayMs: number) => {
      stepTimers.push(
        setTimeout(() => {
          setState((prev) => (prev.isLoading ? { ...prev, step } : prev));
        }, delayMs),
      );
    };
    schedule("searching", 1800);
    schedule("collecting", 4800);
    schedule("analyzing", 7500);
    schedule("generating", 10500);
    schedule("references", 14000);

    try {
      const response = await api.runResearch(payload);
      stepTimers.forEach(clearTimeout);
      setState({ step: "done", result: response.data, error: null, isLoading: false });
      return response.data;
    } catch (err) {
      stepTimers.forEach(clearTimeout);
      const message = extractErrorMessage(err);
      setState({ step: "error", result: null, error: message, isLoading: false });
      throw new Error(message);
    }
  }, []);

  const reset = useCallback(() => {
    setState({ step: "idle", result: null, error: null, isLoading: false });
  }, []);

  return { ...state, run, reset };
}
