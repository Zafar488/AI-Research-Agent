import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { Provider } from "@/types";

interface PreferencesState {
  defaultProvider: Provider | null;
  defaultModel: string | null;
  defaultTemperature: number | null;
  animationsEnabled: boolean;
  setDefaultProvider: (provider: Provider) => void;
  setDefaultModel: (model: string) => void;
  setDefaultTemperature: (temp: number) => void;
  setAnimationsEnabled: (enabled: boolean) => void;
  reset: () => void;
}

export const usePreferencesStore = create<PreferencesState>()(
  persist(
    (set) => ({
      defaultProvider: null,
      defaultModel: null,
      defaultTemperature: null,
      animationsEnabled: true,
      setDefaultProvider: (provider) => set({ defaultProvider: provider }),
      setDefaultModel: (model) => set({ defaultModel: model }),
      setDefaultTemperature: (temp) => set({ defaultTemperature: temp }),
      setAnimationsEnabled: (enabled) => set({ animationsEnabled: enabled }),
      reset: () =>
        set({
          defaultProvider: null,
          defaultModel: null,
          defaultTemperature: null,
          animationsEnabled: true,
        }),
    }),
    { name: "research-agent-preferences" },
  ),
);
