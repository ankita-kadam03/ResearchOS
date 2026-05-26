# agents/memory_agent.py
# =============================================
# Memory Agent — stores/retrieves context in ChromaDB + MongoDB
# =============================================

import os
import json
from datetime import datetime
from typing import Optional, Dict, Any, List

import chromadb
from chromadb.config import Settings
from loguru import logger


class MemoryAgent:
    """
    Manages persistent memory across research sessions.

    - ChromaDB: vector similarity store for semantic recall
    - MongoDB (via motor): structured document store for full results

    This is NOT a CrewAI Agent subclass — it operates as a service
    called before and after each crew run.
    """

    def __init__(self):
        self._init_chroma()
        logger.info("MemoryAgent initialised.")

    # ------------------------------------------------------------------
    # ChromaDB setup
    # ------------------------------------------------------------------

    def _init_chroma(self):
        """Connect to ChromaDB and get/create the research collection."""
        try:
            host = os.getenv("CHROMA_HOST", "localhost")
            port = int(os.getenv("CHROMA_PORT", 8000))
            collection_name = os.getenv("CHROMA_COLLECTION", "research_memory")

            self.chroma_client = chromadb.HttpClient(
                host=host,
                port=port,
                settings=Settings(anonymized_telemetry=False),
            )
            self.collection = self.chroma_client.get_or_create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"},
            )
            logger.info(f"ChromaDB connected: collection='{collection_name}'")
        except Exception as e:
            # Non-fatal: operate without vector memory if ChromaDB is unavailable
            logger.warning(f"ChromaDB unavailable ({e}). Vector memory disabled.")
            self.chroma_client = None
            self.collection = None

    # ------------------------------------------------------------------
    # Store
    # ------------------------------------------------------------------

    def store_research(
        self,
        research_id: str,
        query: str,
        summary: str,
        report: str,
        sources: List[Dict],
    ) -> bool:
        """
        Persist research results in ChromaDB for future semantic retrieval.

        Args:
            research_id: Unique session identifier.
            query: Original user query.
            summary: Agent-generated summary.
            report: Full report text.
            sources: List of source dicts.

        Returns:
            True if stored successfully, False otherwise.
        """
        if self.collection is None:
            return False

        try:
            # We embed the query + summary as the document for vector search
            document_text = f"Query: {query}\n\nSummary: {summary[:2000]}"
            metadata = {
                "research_id": research_id,
                "query": query[:200],
                "source_count": len(sources),
                "created_at": datetime.utcnow().isoformat(),
            }

            self.collection.upsert(
                ids=[research_id],
                documents=[document_text],
                metadatas=[metadata],
            )
            logger.info(f"[Memory] Stored research_id={research_id} in ChromaDB.")
            return True
        except Exception as e:
            logger.error(f"[Memory] ChromaDB store failed: {e}")
            return False

    # ------------------------------------------------------------------
    # Retrieve
    # ------------------------------------------------------------------

    def retrieve_similar(self, query: str, n_results: int = 3) -> List[Dict[str, Any]]:
        """
        Retrieve the most semantically similar past research sessions.

        Args:
            query: The new query to match against.
            n_results: How many similar results to return.

        Returns:
            List of metadata dicts for matching sessions.
        """
        if self.collection is None:
            return []

        try:
            count = self.collection.count()
            if count == 0:
                return []

            results = self.collection.query(
                query_texts=[query],
                n_results=min(n_results, count),
            )
            memories = []
            for i, meta in enumerate(results.get("metadatas", [[]])[0]):
                doc = results.get("documents", [[]])[0][i] if results.get("documents") else ""
                memories.append({**meta, "document": doc})
            logger.info(f"[Memory] Retrieved {len(memories)} similar sessions for query.")
            return memories
        except Exception as e:
            logger.error(f"[Memory] ChromaDB retrieve failed: {e}")
            return []

    def format_memory_context(self, memories: List[Dict[str, Any]]) -> str:
        """
        Format retrieved memories into a context string for agents.
        """
        if not memories:
            return "No relevant prior research found."

        lines = ["[Prior Research Context]"]
        for m in memories:
            lines.append(f"- Past Query: {m.get('query', 'N/A')}")
            lines.append(f"  Summary: {m.get('document', '')[:300]}")
        return "\n".join(lines)
