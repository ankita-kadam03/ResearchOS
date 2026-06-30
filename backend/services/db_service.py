# services/db_service.py
# =============================================
# MongoDB service for conversation history
# =============================================

import os
from datetime import datetime
from typing import Optional, List
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import DESCENDING
from bson import ObjectId
from loguru import logger

from models.conversation_models import Conversation, ConversationItem


class MongoDBService:
    """Async MongoDB service for conversation storage."""
    
    _client: Optional[AsyncIOMotorClient] = None
    _db: Optional[AsyncIOMotorDatabase] = None
    
    @classmethod
    async def connect(cls):
        """Connect to MongoDB."""
        if cls._client is not None:
            return
            
        mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017")
        logger.info(f"Connecting to MongoDB: {mongo_uri}")
        
        cls._client = AsyncIOMotorClient(mongo_uri)  # ✅ Fixed: was AsyncClient
        cls._db = cls._client.get_database("researchos")
        
        # Create indexes
        await cls._create_indexes()
        logger.info("MongoDB connected and indexes created")
    
    @classmethod
    async def disconnect(cls):
        """Disconnect from MongoDB."""
        if cls._client is not None:
            cls._client.close()
            cls._client = None
            cls._db = None
            logger.info("MongoDB disconnected")
    
    @classmethod
    async def _create_indexes(cls):
        """Create necessary indexes."""
        if cls._db is None:
            return
        
        conversations = cls._db.conversations
        # Index for sorting by created_at
        await conversations.create_index([("created_at", DESCENDING)])
        # TTL index to auto-delete conversations after 90 days (optional)
        # await conversations.create_index([("created_at", DESCENDING)], expireAfterSeconds=90*24*60*60)
    
    @classmethod
    async def create_conversation(cls, title: str) -> str:
        """Create a new conversation and return its ID."""
        if cls._db is None:
            raise RuntimeError("Database not connected")
        
        conv_data = {
            "title": title,
            "items": [],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        }
        
        result = await cls._db.conversations.insert_one(conv_data)
        logger.info(f"Created conversation: {result.inserted_id}")
        return str(result.inserted_id)
    
    @classmethod
    async def get_conversation(cls, conversation_id: str) -> Optional[dict]:
        """Retrieve a single conversation by ID."""
        if cls._db is None:
            raise RuntimeError("Database not connected")
        
        try:
            obj_id = ObjectId(conversation_id)
        except:
            return None
        
        conv = await cls._db.conversations.find_one({"_id": obj_id})
        if conv:
            conv["id"] = str(conv["_id"])
            del conv["_id"]  # Remove ObjectId field for JSON serialization
        return conv
    
    @classmethod
    async def list_conversations(cls, limit: int = 50, skip: int = 0) -> tuple[List[dict], int]:
        """List all conversations, sorted by most recent."""
        if cls._db is None:
            raise RuntimeError("Database not connected")
        
        total = await cls._db.conversations.count_documents({})
        
        conversations = await cls._db.conversations.find(
            {}
        ).sort("created_at", DESCENDING).skip(skip).limit(limit).to_list(limit)
        
        for conv in conversations:
            conv["id"] = str(conv["_id"])
            del conv["_id"]  # Remove ObjectId field for JSON serialization
            conv["item_count"] = len(conv.get("items", []))
        
        return conversations, total
    
    @classmethod
    async def add_research_to_conversation(
        cls, 
        conversation_id: str, 
        research_data: dict
    ) -> Optional[dict]:
        """Add a research result to a conversation."""
        if cls._db is None:
            raise RuntimeError("Database not connected")
        
        try:
            obj_id = ObjectId(conversation_id)
        except:
            return None
        
        research_item = {
            "query": research_data.get("query"),
            "summary": research_data.get("summary"),
            "sources": research_data.get("sources", []),
            "fact_check": research_data.get("fact_check"),
            "report": research_data.get("report"),
            "pdf_report": research_data.get("pdf_report"),
            "presentation": research_data.get("presentation"),
            "research_id": research_data.get("research_id"),
            "created_at": datetime.utcnow(),
        }
        
        result = await cls._db.conversations.update_one(
            {"_id": obj_id},
            {
                "$push": {"items": research_item},
                "$set": {"updated_at": datetime.utcnow()},
            }
        )
        
        if result.modified_count > 0:
            return await cls.get_conversation(conversation_id)
        return None
    
    @classmethod
    async def update_conversation_title(cls, conversation_id: str, title: str) -> Optional[dict]:
        """Update conversation title."""
        if cls._db is None:
            raise RuntimeError("Database not connected")
        
        try:
            obj_id = ObjectId(conversation_id)
        except:
            return None
        
        result = await cls._db.conversations.update_one(
            {"_id": obj_id},
            {
                "$set": {
                    "title": title,
                    "updated_at": datetime.utcnow(),
                }
            }
        )
        
        if result.modified_count > 0:
            return await cls.get_conversation(conversation_id)
        return None
    
    @classmethod
    async def delete_conversation(cls, conversation_id: str) -> bool:
        """Delete a conversation."""
        if cls._db is None:
            raise RuntimeError("Database not connected")
        
        try:
            obj_id = ObjectId(conversation_id)
        except:
            return False
        
        result = await cls._db.conversations.delete_one({"_id": obj_id})
        logger.info(f"Deleted conversation: {conversation_id}")
        return result.deleted_count > 0
    
    @classmethod
    async def delete_research_item(cls, conversation_id: str, item_index: int) -> Optional[dict]:
        """Delete a specific research item from a conversation."""
        if cls._db is None:
            raise RuntimeError("Database not connected")
        
        try:
            obj_id = ObjectId(conversation_id)
        except:
            return None
        
        # Get the conversation to find the item
        conv = await cls.get_conversation(conversation_id)
        if not conv or item_index >= len(conv.get("items", [])):
            return None
        
        # Remove item by index
        items = conv["items"]
        items.pop(item_index)
        
        result = await cls._db.conversations.update_one(
            {"_id": obj_id},
            {
                "$set": {
                    "items": items,
                    "updated_at": datetime.utcnow(),
                }
            }
        )
        
        if result.modified_count > 0:
            return await cls.get_conversation(conversation_id)
        return None