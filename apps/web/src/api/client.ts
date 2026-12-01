import type { components } from './schema';

export type HealthResponse = components['schemas']['HealthResponse'];
export type Problem = components['schemas']['Problem'];

const API_BASE = '/api';

export class ApiError extends Error {
  constructor(readonly problem: Problem) {
    super(problem.detail ?? problem.title);
    this.name = 'ApiError';
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: { Accept: 'application/json', ...init?.headers },
  });
  if (!response.ok) {
    const problem = (await response.json().catch(() => ({
      title: response.statusText,
      status: response.status,
    }))) as Problem;
    throw new ApiError(problem);
  }
  return (await response.json()) as T;
}

export function getHealth(): Promise<HealthResponse> {
  return request<HealthResponse>('/v1/health');
}
