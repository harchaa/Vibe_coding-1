export type BudgetTier = 'low' | 'medium' | 'high';

export interface RecommendationRequest {
  localities: string[];
  min_cost: number;
  max_cost: number;
  cuisines: string[];
  min_rating: number;
  additional_preferences?: string;
  top_k?: number;
}

export interface RecommendationCard {
  rank: number;
  name: string;
  cuisines: string[];
  rating: number | null;
  estimated_cost: number | null;
  budget_tier: BudgetTier | null;
  explanation: string;
}

export interface RecommendationMeta {
  candidates_considered: number;
  llm_used: boolean;
  latency_ms: number;
}

export interface RecommendationResponse {
  summary: string;
  recommendations: RecommendationCard[];
  meta: RecommendationMeta;
}
