# main.py
# =============================================
# ResearchOS — FastAPI application entry point
# =============================================

import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
load_dotenv()  # Load .env before anything else

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger
import uvicorn

from routes.research_routes import router as research_router
from routes.conversation_routes import router as conversation_router
from services.db_service import MongoDBService

import sys
sys.path.insert(0, os.path.dirname(__file__))

# ──────────────────────────────────────────────────────────────────────
# Lifespan: startup / shutdown hooks
# ──────────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Run startup logic (validate env, pre-warm services) before yielding,
    then run cleanup on shutdown.
    """
    logger.info("=" * 60)
    logger.info("  ResearchOS starting up...")
    logger.info("=" * 60)

    # Validate critical environment variables
    required_vars = ["TAVILY_API_KEY"]
    missing = [v for v in required_vars if not os.getenv(v)]
    if missing:
        logger.error(f"Missing required environment variables: {missing}")
        raise RuntimeError(f"Missing env vars: {missing}")

    provider = os.getenv("LLM_PROVIDER", "groq").lower()
    if provider == "groq" and not os.getenv("GROQ_API_KEY"):
        raise RuntimeError("LLM_PROVIDER=groq but GROQ_API_KEY is not set.")

    logger.info(f"LLM provider   : {provider}")
    logger.info(f"Tavily key     : {'SET' if os.getenv('TAVILY_API_KEY') else 'MISSING'}")
    logger.info(f"MongoDB URI    : {os.getenv('MONGO_URI', 'Not configured')}")
    logger.info(f"ChromaDB       : {os.getenv('CHROMA_HOST', 'localhost')}:{os.getenv('CHROMA_PORT', 8000)}")

    # Initialize MongoDB
    try:
        await MongoDBService.connect()
        logger.info("✓ MongoDB connected successfully")
    except Exception as e:
        logger.warning(f"⚠ MongoDB connection failed: {e}. Conversation history will not be available.")

    yield  # Application runs here

    # Cleanup on shutdown
    try:
        await MongoDBService.disconnect()
        logger.info("✓ MongoDB disconnected")
    except Exception as e:
        logger.error(f"Error disconnecting MongoDB: {e}")

    logger.info("ResearchOS shutting down. Goodbye.")


# ──────────────────────────────────────────────────────────────────────
# App factory
# ──────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="ResearchOS API",
    description=(
        "🤖 ResearchOS — AI-powered multi-agent research platform.\n\n"
        "Runs a collaborative crew of AI agents (Search → Research → FactCheck → Report → Presentation) "
        "to produce comprehensive research reports from a single query."
    ),
    version="1.0.0",
    contact={"name": "ResearchOS", "url": "https://github.com/your-org/researchos"},
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # Tighten this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routes ─────────────────────────────────────────────────────────────
app.include_router(research_router)
app.include_router(conversation_router)


# ── Global exception handler ──────────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred. Check server logs for details."},
    )


# ── Root endpoint ─────────────────────────────────────────────────────
@app.get("/", tags=["Root"])
async def root():
    return {
        "service": "ResearchOS",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "research": "POST /api/v1/research",
            "health": "GET /api/v1/health",
            "download_report": "GET /api/v1/reports/{filename}",
            "download_presentation": "GET /api/v1/presentations/{filename}",
        },
    }


# ──────────────────────────────────────────────────────────────────────
# Entrypoint
# ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    host = os.getenv("APP_HOST", "0.0.0.0")
    port = int(os.getenv("APP_PORT", 8080))
    debug = os.getenv("DEBUG", "false").lower() == "true"

    logger.info(f"Starting Uvicorn on {host}:{port} | debug={debug}")
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=False,
        log_level="info",
    )
