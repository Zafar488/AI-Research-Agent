/**
 * These types mirror `backend_api/schemas.py` field-for-field.
 * Keep them in sync with the backend if you add/change fields there.
 */

export type Provider = "openai" | "groq";

export interface ResearchRequest {
  topic: string;
  provider?: Provider;
  model_name?: string;
  temperature?: number;
  save_json?: boolean;
}

export interface SourceOut {
  title: string;
  url: string;
  content: string;
  snippet: string;
}

export interface ResearchResponse {
  id: string;
  topic: string;
  provider: string;
  model_name: string;
  execution_time_seconds: number;
  word_count: number;
  source_count: number;
  research_objective?: string;
  research_queries?: string[];
  required_evidence?: string[];
  search_iterations?: number;
  evidence_sufficient?: boolean;
  information_gaps?: string[];
  evaluation_reason?: string;
  review_iterations?: number;
  report_approved?: boolean;
  reviewer_feedback?: string[];
  sources: SourceOut[];
  report: string;
  text_report: string;
  markdown_report: string;
  created_at: string;
}

export interface HistoryItem {
  id: string;
  topic: string;
  provider: string;
  model_name: string;
  execution_time_seconds: number;
  word_count: number;
  source_count: number;
  created_at: string;
}

export interface HistoryListResponse {
  items: HistoryItem[];
  total: number;
}

export interface PopularTopic {
  topic: string;
  count: number;
}

export interface PeriodCount {
  period: string;
  count: number;
}

export interface AnalyticsResponse {
  total_searches: number;
  average_execution_time_seconds: number;
  provider_usage: Record<string, number>;
  popular_topics: PopularTopic[];
  weekly_searches: PeriodCount[];
  monthly_searches: PeriodCount[];
  recent_activity: HistoryItem[];
}

export interface SettingsResponse {
  default_provider: string;
  default_model: string;
  default_temperature: number;
  max_search_results: number;
  openai_configured: boolean;
  groq_configured: boolean;
}

export interface ApiErrorShape {
  detail: string;
}
