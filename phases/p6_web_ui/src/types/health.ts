export interface HealthChecks {
  api: string;
  database: string;
  llm: string;
}

export interface HealthData {
  restaurant_count: number;
  last_ingest_at: string | null;
  last_processed_at: string | null;
}

export interface HealthResponse {
  status: string;
  service: string;
  version: string;
  phase: number;
  user_input_channel: string;
  checks: HealthChecks;
  data?: HealthData;
}
