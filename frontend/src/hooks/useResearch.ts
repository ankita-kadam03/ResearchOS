import { useState, useCallback } from 'react';
import { runResearch } from '../api/research';
import type { ResearchRequest, ResearchResponse, ResearchStatus } from '../types';

export function useResearch() {
  const [status, setStatus] = useState<ResearchStatus>('idle');
  const [result, setResult] = useState<ResearchResponse | null>(null);
  const [partialResult, setPartialResult] = useState<Partial<ResearchResponse> | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [currentStep, setCurrentStep] = useState(0);
  const [pdfReady, setPdfReady] = useState(false);

  const submit = useCallback(async (
    query: string,
    depth: string = 'standard',
    generatePdf: boolean = true,
    generatePptx: boolean = true,
    conversationId?: string
  ) => {
    setStatus('loading');
    setResult(null);
    setPartialResult(null);
    setError(null);
    setCurrentStep(1);
    setPdfReady(false);

    // Simulate step progression while waiting
    const stepTimers = [
      setTimeout(() => setCurrentStep(2), 4000),
      setTimeout(() => setCurrentStep(3), 9000),
      // Show partial PDF result around step 4 if PDF generation is enabled
      generatePdf && setTimeout(() => {
        setCurrentStep(4);
        setPdfReady(true);
        setStatus('partial');
        // Set partial result with query (PDF will be available once full result comes back)
        setPartialResult({
          query,
          summary: 'Generating comprehensive research summary...',
        });
      }, 12000),
      setTimeout(() => setCurrentStep(5), 19000),
    ];

    try {
      const request: ResearchRequest = {
        query,
        depth: depth as 'standard' | 'deep',
        generate_pdf: generatePdf,
        generate_presentation: generatePptx,
        conversation_id: conversationId,
      };

      const data = await runResearch(request);
      stepTimers.forEach(clearTimeout);
      setCurrentStep(5);
      setResult(data);
      setPartialResult(null);
      setStatus('success');
      setPdfReady(true);
    } catch (err) {
      stepTimers.forEach(clearTimeout);
      setError(err instanceof Error ? err.message : 'An unexpected error occurred.');
      setStatus('error');
      setCurrentStep(0);
      setPdfReady(false);
    }
  }, []);

  function reset() {
    setStatus('idle');
    setResult(null);
    setPartialResult(null);
    setError(null);
    setCurrentStep(0);
    setPdfReady(false);
  }

  return { status, result, partialResult, error, currentStep, pdfReady, submit, reset };
}
