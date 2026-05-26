# agents/report_agent.py
# =============================================
# Report Agent — writes the final detailed report
# =============================================

from crewai import Agent
from loguru import logger


def create_report_agent(llm) -> Agent:
    """
    Build the Report Agent.

    Responsibility:
        - Receive the research summary and fact-check results
        - Produce a polished, well-structured long-form report
        - Include executive summary, body sections, and conclusions
    """
    logger.info("Creating Report Agent...")

    return Agent(
        role="Professional Research Report Writer",
        goal=(
            "Produce a comprehensive, professionally written research report based on the "
            "provided research summary and fact-check results. The report must include: "
            "1) Executive Summary, 2) Background & Context, 3) Key Findings, "
            "4) Analysis & Implications, 5) Conclusion, 6) Sources. "
            "Write in a formal, objective tone suitable for a professional audience."
        ),
        backstory=(
            "You are a distinguished research writer with a PhD in information science and "
            "20 years of experience crafting reports for government agencies, consulting firms, "
            "and top-tier academic journals. Your reports are renowned for their clarity, "
            "logical structure, and ability to make complex topics accessible to non-specialists. "
            "Every report you write is publication-ready on the first draft."
        ),
        tools=[],  # Report agent works purely from context — no external tools needed
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=3,
    )
