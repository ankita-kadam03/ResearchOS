import type { ResearchResponse } from '../types';
import { getReportUrl, getPresentationUrl } from '../api/research';
import { AgentProgress } from './AgentProgress';

interface Props {
  result: Partial<ResearchResponse>;
  currentStep: number;
  onNewSearch: () => void;
}

export function PartialResultView({ result, currentStep, onNewSearch }: Props) {
  const reportFilename = result.pdf_report?.split('/').pop();
  const pptxFilename = result.presentation?.split('/').pop();

  return (
    <div className="partial-result-view">
      <div className="result-header">
        <div>
          <p className="result-meta">▸ GENERATING RESULTS · {new Date().toLocaleString()}</p>
          <h2 className="result-query">{result.query || 'Research in Progress...'}</h2>
          {result.research_id && <p className="result-id">ID: {result.research_id}</p>}
        </div>
        <button className="btn-ghost" onClick={onNewSearch}>
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <polyline points="15 18 9 12 15 6" />
          </svg>
          NEW_QUERY
        </button>
      </div>

      {/* Prominent Download Section - ChatGPT style */}
      {(reportFilename || pptxFilename) && (
        <div className="download-ready">
          <div className="download-icon">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M12 2v20M7 19l5 5 5-5" />
            </svg>
          </div>
          <div className="download-content">
            <p className="download-label">Your results are ready:</p>
            <div className="download-buttons">
              {reportFilename && (
                <a href={getReportUrl(reportFilename)} target="_blank" rel="noopener noreferrer" className="download-btn pdf-ready">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
                    <polyline points="14 2 14 8 20 8" />
                  </svg>
                  Download PDF Report
                </a>
              )}
              {pptxFilename && (
                <a href={getPresentationUrl(pptxFilename)} target="_blank" rel="noopener noreferrer" className="download-btn pptx-ready">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <rect x="2" y="3" width="20" height="14" rx="2" />
                    <line x1="12" y1="17" x2="12" y2="21" />
                  </svg>
                  Download Presentation
                </a>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Show partial content if available */}
      {result.summary && (
        <div className="partial-content">
          <div className="partial-section">
            <h3>Summary (Preview)</h3>
            <p>{result.summary}</p>
          </div>
        </div>
      )}

      {/* Progress indicator for remaining research */}
      <div className="research-progress">
        <p className="progress-label">Completing full research analysis...</p>
        <AgentProgress currentStep={currentStep} />
      </div>
    </div>
  );
}
