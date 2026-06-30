# tools/tavily_tools.py
# =============================================
# Tavily API wrapper — web search for agents
# =============================================

import os
from typing import List, Dict, Any, Optional
from tavily import TavilyClient
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential


class TavilySearchTool:
    """
    Wraps the Tavily search API for use by CrewAI agents.
    Provides both simple search and deep research modes.
    """

    def __init__(self):
        api_key = os.getenv("TAVILY_API_KEY")
        if not api_key:
            raise ValueError("TAVILY_API_KEY is not set in environment variables.")
        self.client = TavilyClient(api_key=api_key)
        logger.info("TavilySearchTool initialised.")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def search(
        self,
        query: str,
        max_results: int = 8,
        search_depth: str = "advanced",  # "basic" or "advanced"
        include_answer: bool = True,
        include_raw_content: bool = False,
    ) -> Dict[str, Any]:
        """
        Perform a Tavily search and return structured results.

        Args:
            query: The search query string.
            max_results: Maximum number of results to fetch.
            search_depth: "basic" for speed, "advanced" for quality.
            include_answer: Ask Tavily to synthesise a quick answer.
            include_raw_content: Include full page HTML/text.

        Returns:
            Dict with keys: answer, results (list of sources), query
        """
        logger.info(f"[Tavily] Searching: '{query[:100]}...' | depth={search_depth} | max={max_results}")
        
        try:
            response = self.client.search(
                query=query,
                search_depth=search_depth,
                max_results=max_results,
                include_answer=include_answer,
                include_raw_content=include_raw_content,
            )
            logger.info(f"[Tavily] Got {len(response.get('results', []))} results.")
            return response
        except Exception as e:
            logger.error(f"[Tavily] Search failed for query: '{query[:100]}...' | Error: {str(e)}")
            raise

    def extract_sources(self, tavily_response: Dict[str, Any]) -> List[Dict[str, str]]:
        """
        Converts raw Tavily response into a clean list of source dicts.

        Returns:
            List of { title, url, snippet, score }
        """
        sources = []
        for item in tavily_response.get("results", []):
            sources.append({
                "title": item.get("title", "Untitled"),
                "url": item.get("url", ""),
                "snippet": item.get("content", "")[:400],   # cap snippet length
                "score": round(item.get("score", 0.0), 4),
            })
        return sources

    def get_combined_content(self, tavily_response: Dict[str, Any]) -> str:
        """
        Concatenates all result snippets into one text block
        so agents can reason over the raw search content.
        """
        parts = []
        answer = tavily_response.get("answer")
        if answer:
            parts.append(f"[Tavily Summary]\n{answer}\n")

        for i, item in enumerate(tavily_response.get("results", []), 1):
            title = item.get("title", "")
            url = item.get("url", "")
            content = item.get("content", "")
            parts.append(f"[Source {i}] {title}\nURL: {url}\n{content}\n")

        return "\n---\n".join(parts)
