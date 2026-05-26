# agents/search_agent.py
# =============================================
# Search Agent — finds and collects raw sources
# =============================================

from crewai import Agent
from tools.search_tools import WebSearchTool
from loguru import logger


def create_search_agent(llm) -> Agent:
    """
    Build the Search Agent.

    Responsibility:
        - Accept the user's research query
        - Run targeted web searches via Tavily
        - Return structured source data for the Research Agent
    """
    logger.info("Creating Search Agent...")

    return Agent(
        role="Lead Web Research Specialist",
        goal=(
            "Conduct comprehensive web searches to gather accurate, up-to-date information "
            "on the given topic. Collect at least 6 high-quality sources with titles, URLs, "
            "and relevant content snippets. Prioritise authoritative and recent sources."
        ),
        backstory=(
            "You are an elite digital researcher with 15 years of experience finding needles "
            "in haystacks across the internet. You have mastered the art of crafting precise "
            "search queries to surface the most relevant and credible information. You are "
            "methodical, thorough, and always verify that your sources are legitimate."
        ),
        tools=[WebSearchTool()],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=5,
    )
