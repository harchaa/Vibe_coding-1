import type { HealthResponse } from '../types/health';
import type { RecommendationRequest, RecommendationResponse } from '../types/recommendations';

const API_BASE = import.meta.env.VITE_API_URL ?? '';

export async function fetchHealth(): Promise<HealthResponse> {
  const res = await fetch(`${API_BASE}/api/v1/health`);
  if (!res.ok) throw new Error(`Health check failed (${res.status})`);
  return res.json() as Promise<HealthResponse>;
}

export async function fetchLocations(): Promise<string[]> {
  const res = await fetch(`${API_BASE}/api/v1/meta/locations`);
  if (!res.ok) throw new Error(`Failed to fetch locations (${res.status})`);
  const data = (await res.json()) as { locations: string[] };
  return data.locations;
}

export async function fetchCuisines(): Promise<string[]> {
  const res = await fetch(`${API_BASE}/api/v1/meta/cuisines`);
  if (!res.ok) throw new Error(`Failed to fetch cuisines (${res.status})`);
  const data = (await res.json()) as { cuisines: string[] };
  return data.cuisines;
}

export class NoMatchesError extends Error {
  readonly code = 'NO_MATCHES' as const;
}

export async function postRecommendations(
  req: RecommendationRequest,
  signal?: AbortSignal,
): Promise<RecommendationResponse> {
  const res = await fetch(`${API_BASE}/api/v1/recommendations`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(req),
    signal,
  });

  if (res.status === 404) {
    throw new NoMatchesError(
      'No restaurants match your criteria. Try relaxing some filters.',
    );
  }

  if (!res.ok) {
    const text = await res.text().catch(() => '');
    throw new Error(`Request failed (${res.status})${text ? ': ' + text : ''}`);
  }

  return res.json() as Promise<RecommendationResponse>;
}

export function getApiBaseUrl(): string {
  return API_BASE;
}
