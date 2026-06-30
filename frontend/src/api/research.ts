import type { ResearchRequest, ResearchResponse, Conversation, ConversationSummary } from '../types';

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

// Conversation history API functions
export async function createConversation(title: string): Promise<Conversation> {
  const res = await fetch(`${BASE_URL}/api/v1/conversations`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title }),
  });

  if (!res.ok) {
    const error = await res.text();
    throw new Error(error || `Failed to create conversation`);
  }

  return res.json();
}

export async function listConversations(limit: number = 50, skip: number = 0): Promise<{ conversations: Conversation[]; total: number }> {
  const res = await fetch(
    `${BASE_URL}/api/v1/conversations?limit=${limit}&skip=${skip}`
  );

  if (!res.ok) {
    throw new Error('Failed to list conversations');
  }

  return res.json();
}

export async function getConversation(conversationId: string): Promise<Conversation> {
  const res = await fetch(`${BASE_URL}/api/v1/conversations/${conversationId}`);

  if (!res.ok) {
    if (res.status === 404) {
      throw new Error('Conversation not found');
    }
    throw new Error('Failed to get conversation');
  }

  return res.json();
}

export async function updateConversationTitle(conversationId: string, title: string): Promise<Conversation> {
  const res = await fetch(`${BASE_URL}/api/v1/conversations/${conversationId}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title }),
  });

  if (!res.ok) {
    throw new Error('Failed to update conversation');
  }

  return res.json();
}

export async function deleteConversation(conversationId: string): Promise<void> {
  const res = await fetch(`${BASE_URL}/api/v1/conversations/${conversationId}`, {
    method: 'DELETE',
  });

  if (!res.ok) {
    throw new Error('Failed to delete conversation');
  }
}
