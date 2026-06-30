import { useEffect, useRef, useState } from 'react';
import { SearchForm } from './components/SearchForm';
import { AgentProgress } from './components/AgentProgress';
import { ResultView } from './components/ResultView';
import { PartialResultView } from './components/PartialResultView';
import { ConversationHistory } from './components/ConversationHistory';
import { useResearch } from './hooks/useResearch';
import type { Conversation, ResearchResponse, ResearchRequest } from './types';
import './App.css';

function ParticleCanvas() {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let animId: number;
    const particles: { x: number; y: number; vx: number; vy: number; opacity: number; size: number }[] = [];

    const resize = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    };
    resize();
    window.addEventListener('resize', resize);

    for (let i = 0; i < 55; i++) {
      particles.push({
        x: Math.random() * window.innerWidth,
        y: Math.random() * window.innerHeight,
        vx: (Math.random() - 0.5) * 0.25,
        vy: (Math.random() - 0.5) * 0.25,
        opacity: Math.random() * 0.4 + 0.05,
        size: Math.random() * 1.5 + 0.5,
      });
    }

    const draw = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      for (const p of particles) {
        p.x += p.vx;
        p.y += p.vy;
        if (p.x < 0) p.x = canvas.width;
        if (p.x > canvas.width) p.x = 0;
        if (p.y < 0) p.y = canvas.height;
        if (p.y > canvas.height) p.y = 0;

        ctx.beginPath();
        ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(99, 179, 237, ${p.opacity})`;
        ctx.fill();
      }

      // Draw connections
      for (let i = 0; i < particles.length; i++) {
        for (let j = i + 1; j < particles.length; j++) {
          const dx = particles[i].x - particles[j].x;
          const dy = particles[i].y - particles[j].y;
          const dist = Math.sqrt(dx * dx + dy * dy);
          if (dist < 120) {
            ctx.beginPath();
            ctx.moveTo(particles[i].x, particles[i].y);
            ctx.lineTo(particles[j].x, particles[j].y);
            ctx.strokeStyle = `rgba(99,179,237,${0.06 * (1 - dist / 120)})`;
            ctx.lineWidth = 0.5;
            ctx.stroke();
          }
        }
      }

      animId = requestAnimationFrame(draw);
    };
    draw();
    return () => {
      cancelAnimationFrame(animId);
      window.removeEventListener('resize', resize);
    };
  }, []);

  return <canvas id="bg-canvas" ref={canvasRef} />;
}

export default function App() {
  const { status, result, partialResult, error, currentStep, pdfReady, submit, reset } = useResearch();
  const [currentConversation, setCurrentConversation] = useState<Conversation | null>(null);
  const [selectedResults, setSelectedResults] = useState<ResearchResponse | null>(null);

  const handleSelectConversation = (conversation: Conversation) => {
    setCurrentConversation(conversation);
    // Always display the most recent item if available
    if (conversation.items && conversation.items.length > 0) {
      const lastItem = conversation.items[conversation.items.length - 1];
      setSelectedResults({
        query: lastItem.query,
        summary: lastItem.summary,
        sources: lastItem.sources,
        fact_check: lastItem.fact_check || { verified_claims: [], disputed_claims: [], confidence_score: 0, notes: '' },
        report: lastItem.report || '',
        pdf_report: lastItem.pdf_report,
        presentation: lastItem.presentation,
        research_id: lastItem.research_id || '',
        created_at: lastItem.created_at,
      });
    }
  };

  const handleNewChat = () => {
    setCurrentConversation(null);
    setSelectedResults(null);
    reset();
  };

  const handleSubmitWithConversation = async (request: ResearchRequest) => {
    // Pass the request with conversation_id if one is selected
    const requestWithConversation: ResearchRequest = {
      ...request,
      conversation_id: currentConversation?.id,
    };
    await submit(
      requestWithConversation.query,
      requestWithConversation.depth,
      requestWithConversation.generate_pdf,
      requestWithConversation.generate_presentation,
      requestWithConversation.conversation_id
    );
  };

  return (
    <>
      <ParticleCanvas />
      <div className="grid-overlay" />
      <div className="app-with-sidebar">
        <aside className="sidebar">
          <ConversationHistory
            onSelectConversation={handleSelectConversation}
            onNewChat={handleNewChat}
            currentConversationId={currentConversation?.id}
          />
        </aside>
        <div className="app">
          <header className="header">
            <div className="logo">
              <div className="logo-icon">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <circle cx="11" cy="11" r="7" />
                  <line x1="21" y1="21" x2="16.65" y2="16.65" />
                  <path d="M11 8v3h3" />
                </svg>
              </div>
              <div className="logo-text">
                <span className="logo-name">ResearchOS</span>
                <span className="logo-sub">Multi-Agent Platform</span>
              </div>
            </div>
            <div className="header-right">
              <div className="status-indicator">
                <span className="status-dot" />
                SYSTEM ONLINE
              </div>
              <span className="header-version">v1.0</span>
            </div>
          </header>

          <main className="main">
            {status === 'idle' && !selectedResults ? (
              <div className="hero">
                <div className="hero-eyebrow">
                  <span className="eyebrow-dot" />
                  AI-Powered Research Pipeline
                </div>
                <h1 className="hero-title">
                  <span className="title-line1">Research anything,</span>
                  <span className="title-line2">intelligently.</span>
                </h1>
                <p className="hero-sub">
                  Five specialized AI agents collaborate in real-time — searching
                  the web, synthesising findings, verifying claims, and delivering
                  polished reports and presentations.
                </p>

                <SearchForm onSubmit={handleSubmitWithConversation} loading={false} />

                {error && (
                  <div className="error-box">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <circle cx="12" cy="12" r="10" /><line x1="12" y1="8" x2="12" y2="12" /><line x1="12" y1="16" x2="12.01" y2="16" />
                    </svg>
                    {error}
                  </div>
                )}

                <div className="agents-grid">
                  {[
                    ['01', 'SEARCH'],
                    ['02', 'RESEARCH'],
                    ['03', 'FACT-CHECK'],
                    ['04', 'REPORT'],
                    ['05', 'SLIDES'],
                  ].map(([num, name]) => (
                    <div key={num} className="agent-chip">
                      <span className="chip-num">{num}</span>
                      {name}
                    </div>
                  ))}
                </div>
              </div>
            ) : status === 'error' && !selectedResults ? (
              <div className="hero">
                <div className="hero-eyebrow">
                  <span className="eyebrow-dot" />
                  AI-Powered Research Pipeline
                </div>
                <h1 className="hero-title">
                  <span className="title-line1">Research anything,</span>
                  <span className="title-line2">intelligently.</span>
                </h1>
                <p className="hero-sub">
                  Five specialized AI agents collaborate in real-time — searching
                  the web, synthesising findings, verifying claims, and delivering
                  polished reports and presentations.
                </p>

                <SearchForm onSubmit={handleSubmitWithConversation} loading={false} />

                {error && (
                  <div className="error-box">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <circle cx="12" cy="12" r="10" /><line x1="12" y1="8" x2="12" y2="12" /><line x1="12" y1="16" x2="12.01" y2="16" />
                    </svg>
                    {error}
                  </div>
                )}

                <div className="agents-grid">
                  {[
                    ['01', 'SEARCH'],
                    ['02', 'RESEARCH'],
                    ['03', 'FACT-CHECK'],
                    ['04', 'REPORT'],
                    ['05', 'SLIDES'],
                  ].map(([num, name]) => (
                    <div key={num} className="agent-chip">
                      <span className="chip-num">{num}</span>
                      {name}
                    </div>
                  ))}
                </div>
              </div>
            ) : status === 'loading' && !pdfReady ? (
              <div className="loading-view">
                <SearchForm onSubmit={handleSubmitWithConversation} loading={true} />
                <AgentProgress currentStep={currentStep} />
              </div>
            ) : status === 'partial' && partialResult ? (
              <PartialResultView result={partialResult} currentStep={currentStep} onNewSearch={handleNewChat} />
            ) : (result || selectedResults) ? (
              <ResultView result={result || selectedResults!} onNewSearch={handleNewChat} />
            ) : null}
          </main>

          <footer className="footer">
            BUILT WITH FASTAPI · CREWAI · GROQ · TAVILY · CHROMADB
          </footer>
        </div>
      </div>
    </>
  );
}
