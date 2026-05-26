import { AGENT_STEPS } from '../types';

interface Props {
  currentStep: number;
}

export function AgentProgress({ currentStep }: Props) {
  const progressPct = Math.round((currentStep / AGENT_STEPS.length) * 100);

  return (
    <div className="agent-progress">
      <div className="progress-header">
        <span className="progress-title">▸ PIPELINE EXECUTING</span>
        <div className="progress-bar-outer">
          <div className="progress-bar-inner" style={{ width: `${progressPct}%` }} />
        </div>
      </div>

      <div className="steps">
        {AGENT_STEPS.map((step) => {
          const done = currentStep > step.id;
          const active = currentStep === step.id;
          return (
            <div key={step.id} className={`step ${done ? 'done' : ''} ${active ? 'active' : ''}`}>
              <div className="step-icon">
                {done ? (
                  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3">
                    <polyline points="20 6 9 17 4 12" />
                  </svg>
                ) : active ? (
                  <div className="pulse-ring" />
                ) : (
                  String(step.id).padStart(2, '0')
                )}
              </div>
              <div className="step-info">
                <span className="step-name">{step.label}</span>
                {active && <span className="step-desc">{step.description}</span>}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
