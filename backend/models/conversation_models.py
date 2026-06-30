# models/conversation_models.py
# =============================================
# Conversation history models for MongoDB
# =============================================

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from bson import ObjectId


class ConversationItem(BaseModel):
    """A single research result in a conversation."""
    query: str
    summary: str
    sources: List[dict]
    fact_check: Optional[dict] = None
    report: Optional[str] = None
    pdf_report: Optional[str] = None
    presentation: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    research_id: Optional[str] = None


class Conversation(BaseModel):
    """Full conversation document for MongoDB."""
    id: Optional[str] = Field(default=None, alias="_id")
    title: str = Field(description="User-friendly title for the conversation")
    items: List[ConversationItem] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True


class ConversationSummary(BaseModel):
    """Lightweight summary for list endpoints."""
    id: str = Field(alias="_id")
    title: str
    item_count: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        populate_by_name = True


class CreateConversationRequest(BaseModel):
    """Request to create a new conversation."""
    title: str = Field(..., min_length=1, max_length=200)


class UpdateConversationRequest(BaseModel):
    """Request to update conversation metadata."""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
