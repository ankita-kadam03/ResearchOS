# models/request_models.py
# =============================================
# Pydantic models for all API request/response
# =============================================

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ResearchRequest(BaseModel):
    """Incoming research query payload."""
    query: str = Field(..., min_length=3, max_length=2000, description="The research topic or question")
    depth: Optional[str] = Field(default="standard", description="Research depth: 'quick' | 'standard' | 'deep'")
    generate_presentation: Optional[bool] = Field(default=True, description="Whether to generate a PPTX file")
    generate_pdf: Optional[bool] = Field(default=True, description="Whether to generate a PDF report")
    conversation_id: Optional[str] = Field(None, description="Optional conversation ID to save results to")

    model_config = {
        "json_schema_extra": {
            "example": {
                "query": "Tell me about DeepSeek",
                "depth": "standard",
                "generate_presentation": True,
                "generate_pdf": True,
                "conversation_id": None,
            }
        }
    }


class SourceItem(BaseModel):
    """A single source URL with metadata."""
    title: str
    url: str
    snippet: Optional[str] = None
    score: Optional[float] = None


class FactCheckResult(BaseModel):
    """Structured fact-check output."""
    verified_claims: List[str] = []
    disputed_claims: List[str] = []
    confidence_score: float = Field(ge=0.0, le=1.0)
    notes: Optional[str] = None


class ResearchResponse(BaseModel):
    """Full research result returned to the client."""
    query: str
    summary: str
    sources: List[SourceItem]
    fact_check: FactCheckResult
    report: str
    presentation: Optional[str] = Field(None, description="Path or URL to the generated .pptx file")
    pdf_report: Optional[str] = Field(None, description="Path or URL to the generated PDF file")
    research_id: str = Field(..., description="Unique ID for this research session (stored in MongoDB)")
    created_at: datetime = Field(default_factory=datetime.utcnow)


class HealthResponse(BaseModel):
    status: str
    llm_provider: str
    version: str = "1.0.0"
