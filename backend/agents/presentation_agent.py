# agents/presentation_agent.py
# =============================================
# Presentation Agent — creates PPTX slide outlines
# =============================================

from crewai import Agent
from loguru import logger


def create_presentation_agent(llm) -> Agent:
    """
    Build the Presentation Agent.

    Responsibility:
        - Convert the research report into a structured slide deck outline
        - Output valid JSON that the PPT generator can consume
        - Keep slides concise: title + 3-5 bullet points each
    """
    logger.info("Creating Presentation Agent...")

    return Agent(
        role="Executive Presentation Designer",
        goal=(
            "Transform the research report into a structured PowerPoint presentation outline. "
            "Output ONLY a valid JSON object (no markdown, no explanation) with this structure:\n"
            "{\n"
            '  "title": "Presentation Title",\n'
            '  "subtitle": "subtitle text",\n'
            '  "slides": [\n'
            '    {"title": "Slide Title", "bullets": ["point 1", "point 2", "point 3"]},\n'
            "    ...\n"
            "  ]\n"
            "}\n"
            "Generate 8-12 slides covering: title, agenda, key findings, analysis, conclusion."
        ),
        backstory=(
            "You are a McKinsey-trained strategy consultant and presentation guru with 15 years "
            "of experience creating board-level slide decks. You have an innate talent for "
            "distilling complex research into crisp, memorable slides. You follow the Minto "
            "Pyramid Principle: lead with the conclusion, support with evidence. Every slide "
            "tells one clear story. Your decks have helped secure over $2 billion in funding."
        ),
        tools=[],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=3,
    )
