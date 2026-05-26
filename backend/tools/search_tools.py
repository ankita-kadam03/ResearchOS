# tools/search_tools.py
# =============================================
# CrewAI-compatible tool wrappers around Tavily
# =============================================

from crewai_tools import BaseTool
from pydantic import Field
from tools.tavily_tools import TavilySearchTool
from typing import ClassVar
import json


# Singleton instance — avoids re-initialising on every agent creation
_tavily = TavilySearchTool()


class WebSearchTool(BaseTool):
    """
    CrewAI tool: performs a live web search via Tavily.
    Returns a JSON string of structured results that agents can parse.
    """
    name: str = "Web Search"
    description: str = (
        "Search the internet for up-to-date information on any topic. "
        "Input: a plain-text search query. "
        "Output: JSON with keys 'answer' (quick synthesis) and 'sources' (list of title/url/snippet)."
    )

    def _run(self, query: str) -> str:
        raw = _tavily.search(query=query, max_results=8, search_depth="advanced")
        sources = _tavily.extract_sources(raw)
        answer = raw.get("answer", "")
        return json.dumps({"answer": answer, "sources": sources}, indent=2)


class DeepResearchTool(BaseTool):
    """
    CrewAI tool: performs a deeper multi-query Tavily search.
    Useful for the Research Agent that needs richer content.
    """
    name: str = "Deep Research Search"
    description: str = (
        "Perform an in-depth search on a topic by running multiple related queries. "
        "Input: a research topic string. "
        "Output: combined text from all sources for analysis."
    )

    def _run(self, topic: str) -> str:
        # Run two complementary queries for breadth
        q1 = _tavily.search(query=topic, max_results=6, search_depth="advanced", include_raw_content=False)
        q2 = _tavily.search(query=f"{topic} background history details", max_results=4, search_depth="advanced")

        combined = _tavily.get_combined_content(q1) + "\n\n" + _tavily.get_combined_content(q2)
        return combined[:12000]  # stay within LLM context window


class FactCheckSearchTool(BaseTool):
    """
    CrewAI tool: targeted search to verify a specific claim.
    """
    name: str = "Fact Check Search"
    description: str = (
        "Verify a specific claim by searching for corroborating or contradicting evidence. "
        "Input: a claim or statement to fact-check. "
        "Output: JSON with 'verdict' and 'evidence' fields."
    )

    def _run(self, claim: str) -> str:
        raw = _tavily.search(
            query=f"fact check: {claim}",
            max_results=5,
            search_depth="advanced",
            include_answer=True,
        )
        answer = raw.get("answer", "No direct answer found.")
        sources = _tavily.extract_sources(raw)
        return json.dumps({"verdict": answer, "evidence": sources[:3]}, indent=2)
