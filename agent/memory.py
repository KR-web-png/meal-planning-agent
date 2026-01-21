"""In-memory conversation state storage.

This module provides short-term memory for active conversations.
For production, this should be replaced with persistent storage (e.g., PostgreSQL).
"""

from typing import Dict, Optional
from datetime import datetime, timedelta

from agent.state import ConversationState, ConversationPhase
from agent.schemas import UserPreferences


class ConversationMemory:
    """In-memory storage for conversation states.
    
    This is designed for easy replacement with a database backend.
    All methods are synchronous but follow a pattern that can be
    easily converted to async database calls.
    """
    
    def __init__(self, session_timeout_minutes: int = 30):
        """Initialize conversation memory.
        
        Args:
            session_timeout_minutes: Minutes before inactive sessions expire
        """
        self._sessions: Dict[str, ConversationState] = {}
        self._session_timeout = timedelta(minutes=session_timeout_minutes)
    
    def get_or_create_session(self, session_id: str) -> ConversationState:
        """Get existing session or create a new one.
        
        Args:
            session_id: Unique session identifier
            
        Returns:
            ConversationState for the session
        """
        # Clean up expired sessions first
        self._cleanup_expired_sessions()
        
        if session_id not in self._sessions:
            self._sessions[session_id] = ConversationState(
                session_id=session_id,
                phase=ConversationPhase.INITIAL,
                preferences=UserPreferences()
            )
        
        return self._sessions[session_id]
    
    def update_session(self, state: ConversationState) -> None:
        """Update a conversation session.
        
        Args:
            state: Updated conversation state
        """
        state.updated_at = datetime.utcnow()
        self._sessions[state.session_id] = state
    
    def delete_session(self, session_id: str) -> bool:
        """Delete a conversation session.
        
        Args:
            session_id: Session to delete
            
        Returns:
            True if session existed and was deleted, False otherwise
        """
        if session_id in self._sessions:
            del self._sessions[session_id]
            return True
        return False
    
    def get_session(self, session_id: str) -> Optional[ConversationState]:
        """Get a session without creating it.
        
        Args:
            session_id: Session identifier
            
        Returns:
            ConversationState if exists, None otherwise
        """
        return self._sessions.get(session_id)
    
    def _cleanup_expired_sessions(self) -> None:
        """Remove sessions that have exceeded timeout period."""
        current_time = datetime.utcnow()
        expired_sessions = [
            session_id
            for session_id, state in self._sessions.items()
            if current_time - state.updated_at > self._session_timeout
        ]
        
        for session_id in expired_sessions:
            del self._sessions[session_id]
    
    def get_active_session_count(self) -> int:
        """Get count of active sessions.
        
        Returns:
            Number of active sessions
        """
        self._cleanup_expired_sessions()
        return len(self._sessions)


# Global memory instance (replace with DI in production)
conversation_memory = ConversationMemory()
