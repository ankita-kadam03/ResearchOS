import { useState } from 'react';
import type { ResearchRequest } from '../types';

interface Props {
  onSubmit: (req: ResearchRequest) => void;
  loading: boolean;
}

export function SearchForm({ onSubmit, loading }: Props) {
  const [query, setQuery] = useState('');
  const [depth, setDepth] = useState<'standard' | 'deep'>('standard');
  const [generatePdf, setGeneratePdf] = useState(true);
  const [generatePptx, setGeneratePptx] = useState(false);

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!query.trim()) return;
    onSubmit({ query: query.trim(), depth, generate_pdf: generatePdf, generate_presentation: generatePptx });
  }

  return (
    <form onSubmit={handleSubmit} className="search-form">
      <div className="search-wrapper">
        <div className="search-border-glow" />
        <input
          className="query-input"
          type="text"
          placeholder="What do you want to research?"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          disabled={loading}
          autoFocus
        />
        <button className="submit-btn" type="submit" disabled={loading || !query.trim()}>
          {loading ? (
            <span className="btn-spinner" />
          ) : (
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
              <path d="M5 12h14M12 5l7 7-7 7" />
            </svg>
          )}
        </button>
      </div>

      <div className="options-row">
        <div className="depth-toggle">
          <button type="button" className={`depth-btn ${depth === 'standard' ? 'active' : ''}`}
            onClick={() => setDepth('standard')} disabled={loading}>STANDARD</button>
          <button type="button" className={`depth-btn ${depth === 'deep' ? 'active' : ''}`}
            onClick={() => setDepth('deep')} disabled={loading}>DEEP</button>
        </div>
        <div className="checkboxes">
          <label className="checkbox-label">
            <input type="checkbox" checked={generatePdf} onChange={(e) => setGeneratePdf(e.target.checked)} disabled={loading} />
            <span>PDF_REPORT</span>
          </label>
          <label className="checkbox-label">
            <input type="checkbox" checked={generatePptx} onChange={(e) => setGeneratePptx(e.target.checked)} disabled={loading} />
            <span>PPTX_SLIDES</span>
          </label>
        </div>
      </div>
    </form>
  );
}

