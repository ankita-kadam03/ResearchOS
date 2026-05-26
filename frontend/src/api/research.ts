import type { ResearchRequest, ResearchResponse } from '../types';

const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8080';

export async function runResearch(request: ResearchRequest): Promise<ResearchResponse> {
  const res = await fetch(`${BASE_URL}/api/v1/research`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(request),
  });

  if (!res.ok) {
    const error = await res.text();
    throw new Error(error || `Request failed with status ${res.status}`);
  }

  return res.json();
}

export function getReportUrl(filename: string): string {
  return `${BASE_URL}/api/v1/reports/${filename}`;
}

export function getPresentationUrl(filename: string): string {
  return `${BASE_URL}/api/v1/presentations/${filename}`;
}

export async function checkHealth(): Promise<boolean> {
  try {
    const res = await fetch(`${BASE_URL}/api/v1/health`);
    return res.ok;
  } catch {
    return false;
  }
}
