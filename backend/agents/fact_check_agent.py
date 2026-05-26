# agents/fact_check_agent.py
# =============================================
# Fact Check Agent — verifies claims and scores confidence
# =============================================

from crewai import Agent
from tools.search_tools import FactCheckSearchTool
from loguru import logger


def create_fact_check_agent(llm) -> Agent:
    """
    Build the Fact-Check Agent.

    Responsibility:
        - Extract key claims from the research summary
        - Cross-check each claim against independent sources
        - Assign a confidence score (0.0 – 1.0) to the overall report
        - Flag any disputed or unverified claims
    """
    logger.info("Creating Fact-Check Agent...")

    return Agent(
        role="Expert Fact-Checker and Verification Specialist",
        goal=(
            "Review the research summary and verify the accuracy of key claims by searching "
            "for corroborating evidence. Identify any disputed, misleading, or unverified "
            "statements. Output a structured fact-check report with a confidence score "
            "between 0.0 (completely unreliable) and 1.0 (fully verified)."
        ),
        backstory=(
            "You are a veteran fact-checker who worked for Reuters and PolitiFact for over "
            "a decade. You have developed a rigorous, systematic approach to verifying claims "
            "by cross-referencing multiple independent sources. You are deeply skeptical by "
            "nature and hold every claim to the highest evidential standards. You never accept "
            "a statement as true unless it is corroborated by at least two authoritative sources."
        ),
        tools=[FactCheckSearchTool()],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=6,
    )
