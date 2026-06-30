export interface ResearchRequest {
  query: string;
  depth: 'standard' | 'deep';
  generate_presentation: boolean;
  generate_pdf: boolean;
  conversation_id?: string;
}

export interface Source {
  title: string;
  url: string;
  snippet: string;
  score: number;
}

export interface FactCheck {
  verified_claims: string[];
  disputed_claims: string[];
  confidence_score: number;
  notes: string;
}

export interface ResearchResponse {
  research_id: string;
  query: string;
  summary: string;
  sources: Source[];
  fact_check: FactCheck;
  report: string;
  presentation?: string;
  pdf_report?: string;
  created_at: string;
}

export type ResearchStatus = 'idle' | 'loading' | 'partial' | 'success' | 'error';

export interface AgentStep {
  id: number;
  name: string;
  label: string;
  description: string;
}

export const AGENT_STEPS: AgentStep[] = [
  { id: 1, name: 'search', label: 'Search Agent', description: 'Searching the web for relevant sources…' },
  { id: 2, name: 'research', label: 'Research Agent', description: 'Synthesising and summarising findings…' },
  { id: 3, name: 'factcheck', label: 'Fact-Check Agent', description: 'Verifying claims and scoring confidence…' },
  { id: 4, name: 'report', label: 'Report Agent', description: 'Writing the full research report…' },
  { id: 5, name: 'presentation', label: 'Presentation Agent', description: 'Generating slide deck outline…' },
];

// Conversation history types
export interface ConversationItem {
  query: string;
  summary: string;
  sources: Source[];
  fact_check?: FactCheck;
  report?: string;
  pdf_report?: string;
  presentation?: string;
  research_id?: string;
  created_at: string;
}

export interface Conversation {
  id: string;
  title: string;
  items: ConversationItem[];
  created_at: string;
  updated_at: string;
}

export interface ConversationSummary {
  id: string;
  title: string;
  item_count: number;
  created_at: string;
  updated_at: string;
}
