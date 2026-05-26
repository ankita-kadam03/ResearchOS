import { useState } from 'react';
import { runResearch } from '../api/research';
import type { ResearchRequest, ResearchResponse, ResearchStatus } from '../types';

export function useResearch() {
  const [status, setStatus] = useState<ResearchStatus>('idle');
  const [result, setResult] = useState<ResearchResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [currentStep, setCurrentStep] = useState(0);

  async function submit(request: ResearchRequest) {
    setStatus('loading');
    setResult(null);
    setError(null);
    setCurrentStep(1);

    // Simulate step progression while waiting
    const stepTimers = [
      setTimeout(() => setCurrentStep(2), 4000),
      setTimeout(() => setCurrentStep(3), 9000),
      setTimeout(() => setCurrentStep(4), 14000),
      setTimeout(() => setCurrentStep(5), 19000),
    ];

    try {
      const data = await runResearch(request);
      stepTimers.forEach(clearTimeout);
      setCurrentStep(5);
      setResult(data);
      setStatus('success');
    } catch (err) {
      stepTimers.forEach(clearTimeout);
      setError(err instanceof Error ? err.message : 'An unexpected error occurred.');
      setStatus('error');
      setCurrentStep(0);
    }
  }

  function reset() {
    setStatus('idle');
    setResult(null);
    setError(null);
    setCurrentStep(0);
  }

  return { status, result, error, currentStep, submit, reset };
}
