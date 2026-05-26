import type { Source } from '../types';

interface Props {
  source: Source;
  index: number;
}

export function SourceCard({ source, index }: Props) {
  const scorePercent = Math.round(source.score * 100);
  const scoreColor = scorePercent >= 80 ? '#22c55e' : scorePercent >= 60 ? '#f59e0b' : '#ef4444';

  return (
    <a
      href={source.url}
      target="_blank"
      rel="noopener noreferrer"
      className="source-card"
    >
      <div className="source-index">{index + 1}</div>
      <div className="source-body">
        <p className="source-title">{source.title}</p>
        <p className="source-snippet">{source.snippet}</p>
        <p className="source-url">{source.url}</p>
      </div>
      <div className="source-score" style={{ color: scoreColor }}>
        {scorePercent}%
      </div>
    </a>
  );
}
