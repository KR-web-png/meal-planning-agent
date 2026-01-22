"""Conversation state management."""

from enum import Enum
from typing import Optional, List
from dataclasses import dataclass, field
from datetime import datetime

from agent.schemas import UserPreferences, UserGoal


class ConversationPhase(str, Enum):
    """Phases of the conversation flow."""
    INITIAL = "initial"
    GATHERING_GOAL = "gathering_goal"
    GATHERING_PREFERENCES = "gathering_preferences"
    READY_TO_PLAN = "ready_to_plan"
    PLANNING = "planning"
    PLAN_DELIVERED = "plan_delivered"
    AWAITING_CALENDAR_CONFIRMATION = "awaiting_calendar_confirmation"
    AWAITING_UBER_EATS_CONFIRMATION = "awaiting_uber_eats_confirmation"
    AWAITING_USER_LOCATION = "awaiting_user_location"
    SUGGESTING_RESTAURANT_MEAL = "suggesting_restaurant_meal"
    AWAITING_MEAL_FEEDBACK = "awaiting_meal_feedback"
    FOLLOW_UP = "follow_up"


@dataclass
class ConversationState:
    """State for a single conversation session.
    
    Tracks all information gathered from the user and the current
    phase of the conversation.
    """
    
    session_id: str
    phase: ConversationPhase = ConversationPhase.INITIAL
    preferences: UserPreferences = field(default_factory=UserPreferences)
    conversation_history: List[dict] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    
    # Tracking what information we still need
    missing_info: List[str] = field(default_factory=list)
    current_question: Optional[str] = None
    
    # Store meal plan for calendar creation
    last_meal_plan: Optional[dict] = None
    
    # Track weekly meal plans for multi-week planning
    total_duration_days: int = 0
    current_week: int = 1
    weekly_meal_plans: List[dict] = field(default_factory=list)
    
    # Uber Eats integration
    user_location: Optional[str] = None
    current_restaurant_suggestion: Optional[dict] = None
    previous_restaurant_suggestions: List[str] = field(default_factory=list)
    
    def add_message(self, role: str, content: str) -> None:
        """Add a message to conversation history.
        
        Args:
            role: Either 'user' or 'agent'
            content: Message content
        """
        self.conversation_history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat()
        })
        self.updated_at = datetime.utcnow()
    
    def update_phase(self, new_phase: ConversationPhase) -> None:
        """Update the conversation phase.
        
        Args:
            new_phase: New phase to transition to
        """
        self.phase = new_phase
        self.updated_at = datetime.utcnow()
    
    def is_ready_to_plan(self) -> bool:
        """Check if we have enough information to generate a meal plan.
        
        Returns:
            True if ready, False otherwise
        """
        # Minimum required: user goal and plan duration
        if not self.preferences.goal:
            return False
        
        if self.preferences.plan_duration_days < 1:
            return False
        
        # For weight loss/muscle gain, we should have calorie info
        # But we can proceed if they've been asked about other preferences
        if self.preferences.goal in [UserGoal.WEIGHT_LOSS, UserGoal.MUSCLE_GAIN]:
            # If we haven't asked about ingredients yet, not ready
            if not self.missing_info:
                return False
        
        # If we have goal, duration, and have asked about preferences, we're ready
        if "ingredients_asked" in self.missing_info or "restrictions_asked" in self.missing_info:
            return True
        
        return False
    
    def get_missing_information(self) -> List[str]:
        """Identify what information is still needed.
        
        Returns:
            List of missing information items
        """
        missing = []
        
        if not self.preferences.goal:
            missing.append("goal")
        
        if self.preferences.goal in [UserGoal.WEIGHT_LOSS, UserGoal.MUSCLE_GAIN]:
            if not self.preferences.calorie_target:
                missing.append("calorie_target")
        
        # Duration is always good to confirm
        if self.preferences.plan_duration_days <= 0:
            missing.append("plan_duration")
        
        return missing
