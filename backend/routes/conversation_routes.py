# routes/conversation_routes.py
# =============================================
# FastAPI router — conversation history endpoints
# =============================================

from fastapi import APIRouter, HTTPException, Query
from loguru import logger

from models.conversation_models import (
    CreateConversationRequest,
    UpdateConversationRequest,
    Conversation,
    ConversationSummary,
)
from services.db_service import MongoDBService

router = APIRouter(prefix="/api/v1/conversations", tags=["Conversations"])


@router.post(
    "",
    response_model=dict,
    summary="Create a new conversation",
)
async def create_conversation(request: CreateConversationRequest):
    """Create a new empty conversation."""
    logger.info(f"Creating conversation: {request.title}")
    
    try:
        conversation_id = await MongoDBService.create_conversation(request.title)
        return {
            "id": conversation_id,
            "title": request.title,
            "items": [],
            "created_at": None,  # Will be set by DB
        }
    except Exception as e:
        logger.error(f"Failed to create conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "",
    summary="List all conversations",
)
async def list_conversations(
    limit: int = Query(50, ge=1, le=100),
    skip: int = Query(0, ge=0),
):
    """List all conversations, sorted by most recent."""
    logger.info(f"Listing conversations: limit={limit}, skip={skip}")
    
    try:
        conversations, total = await MongoDBService.list_conversations(limit, skip)
        return {
            "conversations": conversations,
            "total": total,
            "limit": limit,
            "skip": skip,
        }
    except Exception as e:
        logger.error(f"Failed to list conversations: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/{conversation_id}",
    summary="Get a specific conversation",
)
async def get_conversation(conversation_id: str):
    """Retrieve a single conversation with all its research items."""
    logger.info(f"Getting conversation: {conversation_id}")
    
    try:
        conversation = await MongoDBService.get_conversation(conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        return conversation
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put(
    "/{conversation_id}",
    summary="Update conversation metadata",
)
async def update_conversation(
    conversation_id: str,
    request: UpdateConversationRequest,
):
    """Update conversation title or other metadata."""
    logger.info(f"Updating conversation: {conversation_id}")
    
    try:
        if request.title:
            conversation = await MongoDBService.update_conversation_title(
                conversation_id, request.title
            )
        else:
            conversation = await MongoDBService.get_conversation(conversation_id)
        
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        return conversation
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete(
    "/{conversation_id}",
    summary="Delete a conversation",
)
async def delete_conversation(conversation_id: str):
    """Delete a conversation and all its research items."""
    logger.info(f"Deleting conversation: {conversation_id}")
    
    try:
        deleted = await MongoDBService.delete_conversation(conversation_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        return {"message": "Conversation deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))
