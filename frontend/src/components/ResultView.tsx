import { useState } from 'react';
import type { ResearchResponse } from '../types';
import { SourceCard } from './SourceCard';
import { FactCheckPanel } from './FactCheckPanel';
import { getReportUrl, getPresentationUrl } from '../api/research';

interface Props {
  result: ResearchResponse;
  onNewSearch: () => void;
}

type Tab = 'summary' | 'report' | 'sources' | 'factcheck';

export function ResultView({ result, onNewSearch }: Props) {
  const [tab, setTab] = useState<Tab>('summary');
  const reportFilename = result.pdf_report?.split('/').pop();
  const pptxFilename = result.presentation?.split('/').pop();

  return (
    <div className="result-view">
      <div className="result-header">
        <div>
          <p className="result-meta">▸ RESEARCH COMPLETE · {new Date(result.created_at).toLocaleString()}</p>
          <h2 className="result-query">{result.query}</h2>
          <p className="result-id">ID: {result.research_id}</p>
        </div>
        <button className="btn-ghost" onClick={onNewSearch}>
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <polyline points="15 18 9 12 15 6" />
          </svg>
          NEW_QUERY
        </button>
      </div>

      {(reportFilename || pptxFilename) && (
        <div className="download-bar">
          {reportFilename && (
            <a href={getReportUrl(reportFilename)} target="_blank" rel="noopener noreferrer" className="download-btn pdf">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
                <polyline points="14 2 14 8 20 8" />
              </svg>
              DOWNLOAD_PDF
            </a>
          )}
          {pptxFilename && (
            <a href={getPresentationUrl(pptxFilename)} target="_blank" rel="noopener noreferrer" className="download-btn pptx">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <rect x="2" y="3" width="20" height="14" rx="2" />
                <line x1="12" y1="17" x2="12" y2="21" />
              </svg>
              DOWNLOAD_PPTX
            </a>
          )}
        </div>
      )}

      <div className="tabs">
        {(['summary', 'report', 'sources', 'factcheck'] as Tab[]).map((t) => (
          <button key={t} className={`tab-btn ${tab === t ? 'active' : ''}`} onClick={() => setTab(t)}>
            {t === 'summary' && 'SUMMARY'}
            {t === 'report' && 'FULL_REPORT'}
            {t === 'sources' && `SOURCES [${result.sources.length}]`}
            {t === 'factcheck' && 'FACT_CHECK'}
          </button>
        ))}
      </div>

      <div className="tab-content">
        {tab === 'summary' && <div className="summary-content"><p>{result.summary}</p></div>}
        {tab === 'report' && <div className="report-content"><pre>{result.report}</pre></div>}
        {tab === 'sources' && (
          <div className="sources-content">
            {result.sources.map((src, i) => <SourceCard key={i} source={src} index={i} />)}
          </div>
        )}
        {tab === 'factcheck' && <FactCheckPanel factCheck={result.fact_check} />}
      </div>
    </div>
  );
}
