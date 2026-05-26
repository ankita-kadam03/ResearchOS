import type { FactCheck } from '../types';

interface Props {
  factCheck: FactCheck;
}

export function FactCheckPanel({ factCheck }: Props) {
  const scorePercent = Math.round(factCheck.confidence_score * 100);

  return (
    <div className="factcheck-panel">
      <div className="factcheck-header">
        <h3>Fact Check</h3>
        <div className="confidence-badge">
          <div
            className="confidence-ring"
            style={{ '--score': scorePercent } as React.CSSProperties}
          >
            <span>{scorePercent}%</span>
          </div>
          <span className="confidence-label">Confidence</span>
        </div>
      </div>

      {factCheck.notes && (
        <p className="factcheck-notes">{factCheck.notes}</p>
      )}

      {factCheck.verified_claims.length > 0 && (
        <div className="claims-section">
          <h4 className="claims-title verified">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
              <polyline points="20 6 9 17 4 12" />
            </svg>
            Verified Claims
          </h4>
          <ul className="claims-list">
            {factCheck.verified_claims.map((claim, i) => (
              <li key={i} className="claim verified">{claim}</li>
            ))}
          </ul>
        </div>
      )}

      {factCheck.disputed_claims.length > 0 && (
        <div className="claims-section">
          <h4 className="claims-title disputed">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
              <circle cx="12" cy="12" r="10" /><line x1="12" y1="8" x2="12" y2="12" /><line x1="12" y1="16" x2="12.01" y2="16" />
            </svg>
            Disputed Claims
          </h4>
          <ul className="claims-list">
            {factCheck.disputed_claims.map((claim, i) => (
              <li key={i} className="claim disputed">{claim}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
