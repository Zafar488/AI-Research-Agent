import axios, { AxiosError } from "axios";
import type {
  AnalyticsResponse,
  HistoryListResponse,
  ResearchRequest,
  ResearchResponse,
  SettingsResponse,
} from "@/types";

const BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export const apiClient = axios.create({
  baseURL: BASE_URL,
  timeout: 600_000, // bounded autonomous search/review loops can take several minutes
  headers: { "Content-Type": "application/json" },
});

/** Extract a friendly message from a FastAPI error response, or a generic fallback. */
export function extractErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const axiosErr = error as AxiosError<{ detail?: string }>;
    if (axiosErr.response?.data?.detail) return axiosErr.response.data.detail;
    if (axiosErr.code === "ECONNABORTED") {
      return "The request took too long. The research run may still be processing on the server.";
    }
    if (!axiosErr.response) {
      return "Could not reach the backend API. Is it running at " + BASE_URL + "?";
    }
  }
  return "An unexpected error occurred.";
}

export const api = {
  health: () => apiClient.get<{ status: string; config_loaded: boolean }>("/api/health"),

  getSettings: () => apiClient.get<SettingsResponse>("/api/settings"),

  runResearch: (payload: ResearchRequest) =>
    apiClient.post<ResearchResponse>("/api/research", payload),

  getHistory: () => apiClient.get<HistoryListResponse>("/api/history"),

  getHistoryRecord: (id: string) => apiClient.get(`/api/history/${id}`),

  deleteHistoryRecord: (id: string) => apiClient.delete(`/api/history/${id}`),

  getAnalytics: () => apiClient.get<AnalyticsResponse>("/api/analytics"),

  downloadUrl: (id: string, fmt: "txt" | "md" | "json") =>
    `${BASE_URL}/api/download/${id}/${fmt}`,
};
