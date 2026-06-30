# routes/research_routes.py
# =============================================
# FastAPI router — /research and supporting endpoints
# =============================================

import os
from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from loguru import logger

from models.request_models import ResearchRequest, ResearchResponse, HealthResponse
from crew.research_crew import ResearchCrew
from services.db_service import MongoDBService

router = APIRouter(prefix="/api/v1", tags=["Research"])

# Shared crew instance (initialised once at startup)
_crew: ResearchCrew | None = None


def get_crew() -> ResearchCrew:
    """Lazy-initialise the ResearchCrew singleton."""
    global _crew
    if _crew is None:
        _crew = ResearchCrew()
    return _crew


# ──────────────────────────────────────────────────────────────────────
# Routes
# ──────────────────────────────────────────────────────────────────────

@router.post(
    "/research",
    response_model=ResearchResponse,
    summary="Run the full multi-agent research pipeline",
)
async def run_research(request: ResearchRequest):
    query = request.query.strip()
    
    # Extract actual topic if system prompt template is being used
    if "Research Topic:" in query:
        # Extract the topic after "Research Topic:"
        parts = query.split("Research Topic:")
        if len(parts) > 1:
            topic = parts[-1].strip()
            if topic:
                query = topic
                logger.info(f"[Route] Extracted topic from template: '{query}'")
    
    # Validate query is reasonable length (Tavily has limits)
    if len(query) > 500:
        logger.warning(f"[Route] Query exceeds 500 chars ({len(query)}), truncating")
        query = query[:500]
    
    logger.info(f"[Route] POST /research | query='{query}' | depth={request.depth}")

    try:
        crew = get_crew()
        result = await crew.run(
            query=query,
            depth=request.depth,                                      # ← pass depth
            generate_presentation=request.generate_presentation,
            generate_pdf=request.generate_pdf,
        )
    except ValueError as ve:
        logger.error(f"[Route] Configuration error: {ve}")
        raise HTTPException(status_code=500, detail=f"Configuration error: {str(ve)}")
    except Exception as e:
        logger.exception(f"[Route] Research pipeline failed: {e}")
        raise HTTPException(status_code=500, detail=f"Research pipeline error: {str(e)}")

    # ← Fix: extract just the filename from full absolute path
    if result.get("pdf_report"):
        result["pdf_report"] = os.path.basename(result["pdf_report"])
    if result.get("presentation"):
        result["presentation"] = os.path.basename(result["presentation"])

    try:
        response = ResearchResponse(**result)
    except Exception as e:
        logger.error(f"[Route] Response serialisation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Response serialisation error: {str(e)}")

    # Save to conversation history if conversation_id is provided
    if request.conversation_id:
        try:
            await MongoDBService.add_research_to_conversation(
                request.conversation_id,
                result
            )
            logger.info(f"[Route] Research saved to conversation: {request.conversation_id}")
        except Exception as e:
            logger.warning(f"[Route] Failed to save to conversation history: {e}")
            # Don't fail the request if conversation save fails

    logger.info(f"[Route] Research complete | research_id={result.get('research_id')}")
    return response


@router.get(
    "/reports/{filename}",
    summary="Download a generated PDF report",
)
async def download_report(filename: str):
    base_dir = os.path.join(os.path.dirname(__file__), "..", "outputs", "reports")
    filepath = os.path.join(base_dir, filename)

    if not os.path.isfile(filepath):
        raise HTTPException(status_code=404, detail=f"Report '{filename}' not found.")
    if not os.path.abspath(filepath).startswith(os.path.abspath(base_dir)):
        raise HTTPException(status_code=400, detail="Invalid filename.")

    return FileResponse(
        path=filepath,
        media_type="application/pdf",
        filename=filename,
    )


@router.get(
    "/presentations/{filename}",
    summary="Download a generated PowerPoint presentation",
)
async def download_presentation(filename: str):
    base_dir = os.path.join(os.path.dirname(__file__), "..", "outputs", "presentations")
    filepath = os.path.join(base_dir, filename)

    if not os.path.isfile(filepath):
        raise HTTPException(status_code=404, detail=f"Presentation '{filename}' not found.")
    if not os.path.abspath(filepath).startswith(os.path.abspath(base_dir)):
        raise HTTPException(status_code=400, detail="Invalid filename.")

    return FileResponse(
        path=filepath,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        filename=filename,
    )


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
)
async def health_check():
    provider = os.getenv("LLM_PROVIDER", "groq")
    return HealthResponse(status="ok", llm_provider=provider)