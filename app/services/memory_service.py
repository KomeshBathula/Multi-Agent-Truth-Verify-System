"""
Memory Service for the Multi-Agent Truth Verifier system.

This service provides persistence for past queries, allowing the system to:
1. Learn from previous verifications
2. Provide context from similar past queries
3. Track patterns in critic findings and confidence scores

Storage: JSON file (can be upgraded to SQLite for production)
"""

import os
import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)


@dataclass
class MemoryEntry:
    """A single memory entry from a past query."""
    query: str
    final_answer: str
    confidence_score: float
    confidence_level: str
    critic_flaws: List[str]
    supported_claims_count: int
    unsupported_claims_count: int
    sources_used: List[str]
    timestamp: str
    query_id: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MemoryEntry':
        """Create from dictionary."""
        return cls(**data)


class MemoryService:
    """
    Memory/persistence service for learning from past queries.
    
    Features:
    - Save every query result to persistent storage
    - Retrieve similar past queries for context
    - Track patterns in verifications over time
    - Provide memory context to agents for better reasoning
    """
    
    def __init__(self, storage_path: Optional[str] = None):
        """
        Initialize memory service.
        
        Args:
            storage_path: Path to JSON storage file
        """
        self.storage_path = storage_path or os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            "memory_store.json"
        )
        
        # Ensure storage file exists
        self._ensure_storage()
        
        logger.info(f"Memory service initialized with storage: {self.storage_path}")
    
    def _ensure_storage(self) -> None:
        """Ensure storage file exists."""
        if not os.path.exists(self.storage_path):
            with open(self.storage_path, 'w') as f:
                json.dump({"entries": [], "metadata": {"created": datetime.now().isoformat()}}, f)
            logger.info(f"Created new memory storage file: {self.storage_path}")
    
    def _load_storage(self) -> Dict[str, Any]:
        """Load storage from file."""
        try:
            with open(self.storage_path, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {"entries": [], "metadata": {"created": datetime.now().isoformat()}}
    
    def _save_storage(self, data: Dict[str, Any]) -> None:
        """Save storage to file."""
        with open(self.storage_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def save_query(
        self,
        query: str,
        final_answer: str,
        confidence_score: float,
        confidence_level: str,
        critic_flaws: List[str],
        supported_claims_count: int,
        unsupported_claims_count: int,
        sources_used: List[str]
    ) -> str:
        """
        Save a query result to memory.
        
        Args:
            query: The original user query
            final_answer: The system's final answer
            confidence_score: Computed confidence (0-1)
            confidence_level: Confidence level string
            critic_flaws: List of flaws identified by critic
            supported_claims_count: Number of supported claims
            unsupported_claims_count: Number of unsupported claims
            sources_used: List of evidence sources used
        
        Returns:
            str: Query ID for reference
        """
        query_id = f"q_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{hash(query) % 10000:04d}"
        
        entry = MemoryEntry(
            query=query,
            final_answer=final_answer,
            confidence_score=confidence_score,
            confidence_level=confidence_level,
            critic_flaws=critic_flaws,
            supported_claims_count=supported_claims_count,
            unsupported_claims_count=unsupported_claims_count,
            sources_used=sources_used,
            timestamp=datetime.now().isoformat(),
            query_id=query_id
        )
        
        storage = self._load_storage()
        storage["entries"].append(entry.to_dict())
        storage["metadata"]["last_updated"] = datetime.now().isoformat()
        storage["metadata"]["total_queries"] = len(storage["entries"])
        
        self._save_storage(storage)
        
        logger.info(f"Saved query to memory: {query_id}")
        return query_id
    
    def get_similar_queries(self, query: str, max_results: int = 3) -> List[MemoryEntry]:
        """
        Find similar past queries for context.
        
        Uses simple keyword matching (can be upgraded to embedding similarity).
        
        Args:
            query: Current query to find similar entries for
            max_results: Maximum number of results to return
        
        Returns:
            List[MemoryEntry]: Similar past queries
        """
        storage = self._load_storage()
        entries = storage.get("entries", [])
        
        if not entries:
            return []
        
        # Simple keyword-based similarity
        query_words = set(query.lower().split())
        
        scored_entries = []
        for entry_data in entries:
            entry_words = set(entry_data["query"].lower().split())
            
            # Jaccard similarity
            intersection = len(query_words & entry_words)
            union = len(query_words | entry_words)
            similarity = intersection / union if union > 0 else 0
            
            if similarity > 0.1:  # Threshold for relevance
                scored_entries.append((similarity, entry_data))
        
        # Sort by similarity (descending)
        scored_entries.sort(key=lambda x: x[0], reverse=True)
        
        # Return top results as MemoryEntry objects
        results = []
        for _, entry_data in scored_entries[:max_results]:
            try:
                results.append(MemoryEntry.from_dict(entry_data))
            except (KeyError, TypeError) as e:
                logger.warning(f"Skipping malformed memory entry: {e}")
        
        logger.info(f"Found {len(results)} similar past queries")
        return results
    
    def get_memory_context(self, query: str) -> str:
        """
        Get formatted memory context for agents.
        
        This provides past query context that can be included in prompts.
        
        Args:
            query: Current query
        
        Returns:
            str: Formatted memory context
        """
        similar = self.get_similar_queries(query, max_results=3)
        
        if not similar:
            return "NO PREVIOUS SIMILAR QUERIES FOUND IN MEMORY."
        
        context_parts = ["MEMORY CONTEXT (Similar Past Queries):"]
        
        for i, entry in enumerate(similar, 1):
            context_parts.append(f"""
--- Past Query {i} ---
Query: {entry.query}
Answer: {entry.final_answer[:200]}...
Confidence: {entry.confidence_score:.2f} ({entry.confidence_level})
Critic Flaws: {', '.join(entry.critic_flaws[:3]) if entry.critic_flaws else 'None noted'}
Evidence: {entry.supported_claims_count} supported, {entry.unsupported_claims_count} unsupported
Sources: {', '.join(entry.sources_used[:3]) if entry.sources_used else 'None'}
""")
        
        return "\n".join(context_parts)
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get memory statistics.
        
        Returns:
            Dict with statistics about stored queries
        """
        storage = self._load_storage()
        entries = storage.get("entries", [])
        
        if not entries:
            return {
                "total_queries": 0,
                "avg_confidence": 0.0,
                "high_confidence_count": 0,
                "low_confidence_count": 0
            }
        
        confidences = [e.get("confidence_score", 0.5) for e in entries]
        
        return {
            "total_queries": len(entries),
            "avg_confidence": sum(confidences) / len(confidences),
            "high_confidence_count": len([c for c in confidences if c >= 0.7]),
            "low_confidence_count": len([c for c in confidences if c < 0.4]),
            "first_query": entries[0].get("timestamp", "unknown"),
            "last_query": entries[-1].get("timestamp", "unknown")
        }
    
    def clear_memory(self) -> None:
        """Clear all stored memories. Use with caution."""
        with open(self.storage_path, 'w') as f:
            json.dump({
                "entries": [], 
                "metadata": {
                    "created": datetime.now().isoformat(),
                    "cleared": datetime.now().isoformat()
                }
            }, f)
        logger.warning("Memory storage cleared")


# Global service instance
_memory_service_instance = None


def get_memory_service() -> MemoryService:
    """Get the global memory service instance."""
    global _memory_service_instance
    if _memory_service_instance is None:
        _memory_service_instance = MemoryService()
    return _memory_service_instance
