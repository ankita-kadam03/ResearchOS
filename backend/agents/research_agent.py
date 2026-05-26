# agents/research_agent.py
# =============================================
# Research Agent — synthesises raw data into structured summaries
# =============================================

from crewai import Agent
from tools.search_tools import DeepResearchTool
from loguru import logger


def create_research_agent(llm) -> Agent:
    """
    Build the Research Agent.

    Responsibility:
        - Read the collected search results
        - Synthesise a coherent, structured summary
        - Identify key themes, people, dates, and statistics
    """
    logger.info("Creating Research Agent...")

    return Agent(
        role="Senior Research Analyst",
        goal=(
            "Analyse raw search results and synthesise them into a well-structured, "
            "insightful summary. Identify key facts, important figures, historical context, "
            "and current developments. Produce a comprehensive yet concise analysis that "
            "a decision-maker could act on immediately."
        ),
        backstory=(
            "You are a former Oxford academic and investigative journalist who spent a decade "
            "writing analytical reports for think-tanks and Fortune 500 companies. You have "
            "an exceptional ability to cut through noise, identify the most important "
            "information, and present it with clarity and precision. You write in clear, "
            "professional English and always structure your output with headings."
        ),
        tools=[DeepResearchTool()],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=5,
    )
