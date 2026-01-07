"""
Context Manager for the Travel Agent Application.

This module handles session and context management for conversations.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta
import json
import uuid

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ContextManager:
    """
    Manages conversation context and session data.
    
    Responsibilities:
    - Track conversation history
    - Store user preferences and trip details
    - Persist context across sessions
    - Provide relevant context to agents
    """
    
    def __init__(self, session_id: Optional[str] = None):
        """Initialize context manager."""
        self.session_id = session_id or str(uuid.uuid4())
        self.created_at = datetime.utcnow()
        self.last_activity = datetime.utcnow()
        
        # Context storage
        self._context: Dict[str, Any] = {
            "session_id": self.session_id,
            "conversation_history": [],
            "current_trip": None,
            "user_preferences": {},
            "extracted_entities": {},
            "temporary_data": {},
        }
    
    def add_message(self, role: str, content: str, metadata: Optional[Dict[str, Any]] = None) -> None:
        """
        Add a message to conversation history.
        
        Args:
            role: Message role (user, assistant, system)
            content: Message content
            metadata: Optional metadata
        """
        message = {
            "id": str(uuid.uuid4()),
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat(),
            "metadata": metadata or {}
        }
        
        self._context["conversation_history"].append(message)
        self.last_activity = datetime.utcnow()
        
        # Keep last 50 messages to manage memory
        if len(self._context["conversation_history"]) > 50:
            self._context["conversation_history"] = self._context["conversation_history"][-50:]
        
        logger.debug(f"Added {role} message to context")
    
    def get_recent_messages(self, count: int = 10) -> List[Dict[str, Any]]:
        """Get the most recent messages."""
        return self._context["conversation_history"][-count:]
    
    def get_conversation_summary(self) -> str:
        """Get a summary of the conversation for context."""
        messages = self.get_recent_messages(10)
        
        if not messages:
            return "No previous conversation."
        
        summary_parts = []
        for msg in messages:
            role_emoji = "👤" if msg["role"] == "user" else "🤖"
            content = msg["content"][:100] + "..." if len(msg["content"]) > 100 else msg["content"]
            summary_parts.append(f"{role_emoji}: {content}")
        
        return "\n".join(summary_parts)
    
    def set_current_trip(self, trip_data: Dict[str, Any]) -> None:
        """Set the current trip being planned."""
        self._context["current_trip"] = {
            **trip_data,
            "updated_at": datetime.utcnow().isoformat()
        }
        logger.info(f"Set current trip: {trip_data.get('destination', 'Unknown')}")
    
    def get_current_trip(self) -> Optional[Dict[str, Any]]:
        """Get the current trip being planned."""
        return self._context["current_trip"]
    
    def update_trip(self, updates: Dict[str, Any]) -> None:
        """Update current trip with new information."""
        if self._context["current_trip"]:
            self._context["current_trip"].update(updates)
            self._context["current_trip"]["updated_at"] = datetime.utcnow().isoformat()
    
    def set_preference(self, key: str, value: Any) -> None:
        """Set a user preference."""
        self._context["user_preferences"][key] = value
    
    def get_preference(self, key: str, default: Any = None) -> Any:
        """Get a user preference."""
        return self._context["user_preferences"].get(key, default)
    
    def get_all_preferences(self) -> Dict[str, Any]:
        """Get all user preferences."""
        return self._context["user_preferences"]
    
    def extract_entity(self, entity_type: str, value: Any) -> None:
        """Store an extracted entity from conversation."""
        if entity_type not in self._context["extracted_entities"]:
            self._context["extracted_entities"][entity_type] = []
        
        self._context["extracted_entities"][entity_type].append({
            "value": value,
            "extracted_at": datetime.utcnow().isoformat()
        })
    
    def get_entity(self, entity_type: str) -> Optional[Any]:
        """Get the most recent extracted entity of a type."""
        entities = self._context["extracted_entities"].get(entity_type, [])
        if entities:
            return entities[-1]["value"]
        return None
    
    def set_temporary(self, key: str, value: Any, ttl_minutes: int = 30) -> None:
        """Set temporary data with expiration."""
        self._context["temporary_data"][key] = {
            "value": value,
            "expires_at": (datetime.utcnow() + timedelta(minutes=ttl_minutes)).isoformat()
        }
    
    def get_temporary(self, key: str) -> Optional[Any]:
        """Get temporary data if not expired."""
        data = self._context["temporary_data"].get(key)
        if data:
            expires_at = datetime.fromisoformat(data["expires_at"])
            if datetime.utcnow() < expires_at:
                return data["value"]
            else:
                # Clean up expired data
                del self._context["temporary_data"][key]
        return None
    
    def get_full_context(self) -> Dict[str, Any]:
        """Get the full context for agent use."""
        return {
            "session_id": self.session_id,
            "current_trip": self._context["current_trip"],
            "preferences": self._context["user_preferences"],
            "recent_messages": self.get_recent_messages(5),
            "extracted_entities": {
                k: v[-1]["value"] if v else None 
                for k, v in self._context["extracted_entities"].items()
            }
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Export context as dictionary."""
        return {
            "session_id": self.session_id,
            "created_at": self.created_at.isoformat(),
            "last_activity": self.last_activity.isoformat(),
            "context": self._context
        }
    
    def clear(self) -> None:
        """Clear all context data."""
        self._context = {
            "session_id": self.session_id,
            "conversation_history": [],
            "current_trip": None,
            "user_preferences": {},
            "extracted_entities": {},
            "temporary_data": {},
        }
        logger.info("Context cleared")
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ContextManager":
        """Create context manager from dictionary."""
        instance = cls(session_id=data.get("session_id"))
        instance._context = data.get("context", instance._context)
        if "created_at" in data:
            instance.created_at = datetime.fromisoformat(data["created_at"])
        if "last_activity" in data:
            instance.last_activity = datetime.fromisoformat(data["last_activity"])
        return instance
