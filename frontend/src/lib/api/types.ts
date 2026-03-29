export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface UserResponse {
  id: string;
  email: string;
  full_name: string;
  company: string | null;
  subscription_tier: string;
  is_active: boolean;
  created_at: string;
}

export interface ProjectResponse {
  id: string;
  name: string;
  description: string | null;
  created_at: string;
  updated_at: string;
}

export interface AnalysisResponse {
  id: string;
  project_id: string;
  content_type: string;
  status: "pending" | "processing" | "completed" | "failed";
  original_filename: string;
  created_at: string;
  completed_at: string | null;
}

export interface ScoreBreakdown {
  attention: number;
  emotion: number;
  memory: number;
  cognitive_load: number;
  decision: number;
}

export interface TimelinePoint {
  timestamp_ms: number;
  attention: number;
  emotion: number;
  memory: number;
  cognitive_load: number;
  decision: number;
}

export interface Peak {
  timestamp_ms: number;
  metric: string;
  score: number;
  label: string | null;
}

export interface Dropoff {
  timestamp_ms: number;
  metric: string;
  drop_amount: number;
  label: string | null;
}

export interface RegionActivation {
  region: string;
  activation: number;
}

export interface Recommendation {
  category: string;
  severity: "info" | "warning" | "critical";
  title: string;
  description: string;
  timestamp_ms?: number;
}

export interface AnalysisResultResponse {
  id: string;
  analysis_id: string;
  scores: ScoreBreakdown;
  timeline: TimelinePoint[];
  brain_region_activations: RegionActivation[];
  peaks: Peak[];
  dropoffs: Dropoff[];
  recommendations: Recommendation[];
  created_at: string;
}

export interface UploadResponse {
  file_url: string;
  content_type: string;
  original_filename: string;
}

export interface MetricComparison {
  metric: string;
  score_a: number;
  score_b: number;
  difference: number;
  winner: "a" | "b";
}

export interface ABTestResponse {
  id: string;
  name: string;
  project_id: string;
  analysis_a_id: string;
  analysis_b_id: string;
  winner: "a" | "b" | null;
  comparisons: MetricComparison[];
  created_at: string;
}

export interface UsageStats {
  analyses_used: number;
  analyses_limit: number | null;
  tier: string;
}
