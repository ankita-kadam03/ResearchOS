# crew/research_crew.py
# =============================================
# ResearchCrew — Direct Groq API implementation
# Bypasses CrewAI agent loop entirely for reliability
# Each "agent" is a direct Groq API call with a system prompt
# =============================================

import os
import json
import uuid
import re
from datetime import datetime
from typing import Dict, Any, List, Optional

from groq import Groq
from loguru import logger

from agents.memory_agent import MemoryAgent
from tools.tavily_tools import TavilySearchTool
from crew.pdf_generator import generate_pdf_report
from crew.pptx_generator import generate_pptx_presentation


class ResearchCrew:
    """
    Multi-agent research pipeline using direct Groq API calls.
    Each agent is implemented as a focused LLM call with a specialist system prompt.
    Pipeline: Search → Research → FactCheck → Report → Presentation
    """

    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not set in .env")
        self.groq = Groq(api_key=api_key)
        self.model = os.getenv("GROQ_MODEL", "llama3-8b-8192")
        self.tavily = TavilySearchTool()
        self.memory_agent = MemoryAgent()
        logger.info(f"ResearchCrew ready | model={self.model}")

    def _call_llm(self, system: str, user: str, max_tokens: int = 2048) -> str:
        """Make a single Groq API call and return the response text."""
        try:
            response = self.groq.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                temperature=0.3,
                max_tokens=max_tokens,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"[LLM] Groq API call failed: {e}")
            return ""

    async def run(
        self,
        query: str,
        depth: str = "standard",
        generate_presentation: bool = True,
        generate_pdf: bool = True,
    ) -> Dict[str, Any]:
        research_id = str(uuid.uuid4())
        logger.info(f"[Crew] Starting | id={research_id} | query='{query}'")

        # ── 1. Memory context ─────────────────────────────────────────
        prior_memories = self.memory_agent.retrieve_similar(query)
        memory_context = self.memory_agent.format_memory_context(prior_memories)

        # ── 2. SEARCH AGENT — Tavily web search ───────────────────────
        logger.info("[Agent 1/5] Search Agent running...")
        max_results = 12 if depth == "deep" else 6
        raw_search = self.tavily.search(query=query, max_results=max_results, search_depth="advanced")
        sources = self.tavily.extract_sources(raw_search)
        raw_content = self.tavily.get_combined_content(raw_search)
        logger.info(f"[Agent 1/5] Found {len(sources)} sources.")

        # ── 3. RESEARCH AGENT — Synthesise summary ────────────────────
        logger.info("[Agent 2/5] Research Agent running...")
        summary = self._call_llm(
            system=(
                "You are a Senior Research Analyst. Your job is to synthesise web search results "
                "into a clear, structured research summary. Always use markdown headings. "
                "Be factual, objective, and thorough."
            ),
            user=(
                f"Topic: {query}\n\n"
                f"Prior research context:\n{memory_context}\n\n"
                f"Web search results:\n{raw_content[:6000]}\n\n"
                "Write a comprehensive structured summary with these sections:\n"
                "## Overview\n## Key Facts\n## Background\n"
                "## Current Developments\n## Notable People/Organisations\n## Statistics & Data\n"
                "Write at least 400 words. Be factual and cite source information."
            ),
            max_tokens=2048,
        )
        logger.info("[Agent 2/5] Summary generated.")

        # ── 4. FACT-CHECK AGENT — Verify claims ───────────────────────
        logger.info("[Agent 3/5] Fact-Check Agent running...")

        # Run a secondary verification search
        verify_search = self.tavily.search(
            query=f"fact check {query} verified information",
            max_results=4,
            search_depth="advanced",
        )
        verify_content = self.tavily.get_combined_content(verify_search)

        fact_check_raw = self._call_llm(
            system=(
                "You are an expert fact-checker. Review research summaries and verify claims. "
                "Always respond with ONLY valid JSON — no markdown, no extra text."
            ),
            user=(
                f"Research summary to fact-check:\n{summary[:3000]}\n\n"
                f"Verification sources:\n{verify_content[:3000]}\n\n"
                "Return ONLY this JSON structure (no markdown fences):\n"
                '{"verified_claims": ["claim 1", "claim 2"], '
                '"disputed_claims": ["claim 3"], '
                '"confidence_score": 0.85, '
                '"notes": "Brief methodology explanation"}'
            ),
            max_tokens=1024,
        )

        # Parse fact check JSON
        fact_check = _parse_fact_check(fact_check_raw)
        logger.info(f"[Agent 3/5] Fact-check done | confidence={fact_check['confidence_score']}")

        # ── 5. REPORT AGENT — Write full report ───────────────────────
        logger.info("[Agent 4/5] Report Agent running...")
        report = self._call_llm(
            system=(
                "You are a professional research report writer with 20 years of experience. "
                "Write comprehensive, publication-ready reports in formal markdown format."
            ),
            user=(
                f"Write a detailed research report on: {query}\n\n"
                f"Research Summary:\n{summary}\n\n"
                f"Fact-Check Results:\n{json.dumps(fact_check, indent=2)}\n\n"
                f"Sources available: {len(sources)}\n\n"
                "Structure the report with:\n"
                "# Research Report: " + query + "\n"
                "## 1. Executive Summary\n"
                "## 2. Background & Context\n"
                "## 3. Key Findings\n"
                "## 4. Analysis & Implications\n"
                "## 5. Fact-Check Summary\n"
                "## 6. Conclusion\n"
                "## 7. References\n\n"
                "Write at least 600 words. Be thorough and professional."
            ),
            max_tokens=3000,
        )
        logger.info("[Agent 4/5] Report generated.")

        # ── 6. PRESENTATION AGENT — Create slide outline ──────────────
        logger.info("[Agent 5/5] Presentation Agent running...")
        ppt_raw = self._call_llm(
            system=(
                "You are a presentation designer. Convert research reports into PowerPoint outlines. "
                "ALWAYS respond with ONLY valid JSON — no markdown, no code fences, no extra text whatsoever."
            ),
            user=(
                f"Convert this research report into a slide deck outline.\n\n"
                f"Report:\n{report[:4000]}\n\n"
                "Return ONLY this exact JSON structure:\n"
                "{\n"
                f'  "title": "Research: {query}",\n'
                '  "subtitle": "Generated by ResearchOS",\n'
                '  "slides": [\n'
                '    {"title": "Slide Title Here", "bullets": ["Bullet point 1", "Bullet point 2", "Bullet point 3"]}\n'
                "  ]\n"
                "}\n"
                "Generate exactly 8 slides covering: Introduction, Overview, Key Facts, "
                "Background, Findings, Analysis, Fact-Check, Conclusion."
            ),
            max_tokens=2048,
        )
        presentation_json = _parse_json_safe(ppt_raw)
        logger.info(f"[Agent 5/5] Presentation outline {'generated' if presentation_json else 'failed to parse'}.")

        # ── 7. Generate files ─────────────────────────────────────────
        pdf_path:  Optional[str] = None
        pptx_path: Optional[str] = None

        if generate_pdf:
            logger.info(f"[Crew] Generating PDF for {research_id}...")
            pdf_path = generate_pdf_report(
                research_id=research_id,
                query=query,
                summary=summary,
                report=report,
                sources=sources,
            )
            logger.info(f"[Crew] PDF generated: {pdf_path}")

        if generate_presentation and presentation_json:
            logger.info(f"[Crew] Generating PPTX for {research_id}...")
            pptx_path = generate_pptx_presentation(
                research_id=research_id,
                presentation_data=presentation_json,
            )
            logger.info(f"[Crew] PPTX generated: {pptx_path}")

        # ── 8. Store memory ───────────────────────────────────────────
        self.memory_agent.store_research(
            research_id=research_id,
            query=query,
            summary=summary,
            report=report,
            sources=sources,
        )

        logger.info(f"[Crew] Done | pdf={pdf_path} | pptx={pptx_path}")

        return {
            "research_id": research_id,
            "query": query,
            "summary": summary,
            "sources": sources,
            "fact_check": fact_check,
            "report": report,
            "presentation": pptx_path,
            "pdf_report": pdf_path,
            "created_at": datetime.utcnow(),
        }


# ──────────────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────────────

def _parse_fact_check(raw: str) -> Dict:
    default = {
        "verified_claims": [],
        "disputed_claims": [],
        "confidence_score": 0.75,
        "notes": "Auto-generated fact check.",
    }
    parsed = _parse_json_safe(raw)
    if parsed:
        return {**default, **parsed}
    return default


def _parse_json_safe(raw: str) -> Optional[Dict]:
    if not raw:
        return None
    try:
        # Strip markdown fences if present
        cleaned = re.sub(r"```(?:json)?", "", raw)
        cleaned = re.sub(r"```", "", cleaned).strip()
        return json.loads(cleaned)
    except Exception:
        # Try to find JSON object within the text
        match = re.search(r'\{.*\}', raw, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except Exception:
                pass
        logger.warning("[Crew] Could not parse JSON from LLM output.")
        return None