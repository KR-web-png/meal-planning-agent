"""Decision engine - determines agent actions based on state."""

from enum import Enum
from typing import Optional

from agent.state import ConversationState, ConversationPhase


class AgentAction(str, Enum):
    """Possible actions the agent can take."""
    ASK_QUESTION = "ask_question"
    GENERATE_PLAN = "generate_plan"
    CLARIFY = "clarify"
    ACKNOWLEDGE = "acknowledge"
    CONTINUE_CONVERSATION = "continue_conversation"
    ERROR = "error"


class DecisionEngine:
    """Decides what action the agent should take based on current state.
    
    This is the "brain" of the agent that determines the appropriate
    response strategy for each conversation state.
    """
    
    def decide_action(self, state: ConversationState) -> AgentAction:
        """Decide what action to take based on conversation state.
        
        Args:
            state: Current conversation state
            
        Returns:
            AgentAction to take
        """
        # Ready to generate plan
        if state.phase == ConversationPhase.READY_TO_PLAN:
            return AgentAction.GENERATE_PLAN
        
        # Awaiting calendar confirmation after plan delivery
        if state.phase == ConversationPhase.AWAITING_CALENDAR_CONFIRMATION:
            return AgentAction.CONTINUE_CONVERSATION
        
        # Need more information
        if state.phase in [
            ConversationPhase.GATHERING_GOAL,
            ConversationPhase.GATHERING_PREFERENCES
        ]:
            return AgentAction.ASK_QUESTION
        
        # Plan delivered or follow-up, continue conversation
        if state.phase in [ConversationPhase.PLAN_DELIVERED, ConversationPhase.FOLLOW_UP]:
            return AgentAction.CONTINUE_CONVERSATION
        
        # Initial or unclear state
        if state.phase == ConversationPhase.INITIAL:
            return AgentAction.ASK_QUESTION
        
        # Planning in progress (should not normally reach this)
        if state.phase == ConversationPhase.PLANNING:
            return AgentAction.GENERATE_PLAN
        
        # Default to continuing conversation
        return AgentAction.CONTINUE_CONVERSATION
    
    def should_use_rag(self, state: ConversationState) -> bool:
        """Determine if RAG retrieval should be used.
        
        Args:
            state: Current conversation state
            
        Returns:
            True if RAG should be used, False otherwise
        """
        # Use RAG when generating meal plans
        return state.phase in [
            ConversationPhase.READY_TO_PLAN,
            ConversationPhase.PLANNING
        ]
    
    def get_rag_query(self, state: ConversationState) -> Optional[str]:
        """Generate a query for RAG retrieval based on state.
        
        Args:
            state: Current conversation state
            
        Returns:
            Query string for RAG or None if RAG not needed
        """
        if not self.should_use_rag(state):
            return None
        
        prefs = state.preferences
        query_parts = []
        
        # Include goal
        if prefs.goal:
            goal_text = prefs.goal.value.replace("_", " ")
            query_parts.append(f"{goal_text} meals")
        
        # Include dietary restrictions
        if prefs.dietary_restrictions:
            restrictions = " ".join(prefs.dietary_restrictions)
            query_parts.append(restrictions)
        
        # Include preferred ingredients
        if prefs.preferred_ingredients:
            ingredients = " ".join(prefs.preferred_ingredients[:3])  # Limit to top 3
            query_parts.append(ingredients)
        
        # Build query
        if query_parts:
            return " ".join(query_parts)
        
        return "healthy nutritious meals recipes"
    
    def validate_state_for_planning(self, state: ConversationState) -> tuple[bool, str]:
        """Validate that state has sufficient information for planning.
        
        Args:
            state: Current conversation state
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        prefs = state.preferences
        
        # Must have a goal
        if not prefs.goal:
            return False, "User goal is required"
        
        # Must have valid duration
        if prefs.plan_duration_days < 1:
            return False, "Plan duration must be at least 1 day"
        
        if prefs.plan_duration_days > 30:
            return False, "Plan duration cannot exceed 30 days"
        
        # For weight loss/muscle gain, should have calorie info
        from agent.schemas import UserGoal
        if prefs.goal in [UserGoal.WEIGHT_LOSS, UserGoal.MUSCLE_GAIN]:
            if not prefs.calorie_target and not prefs.additional_context:
                return False, f"Calorie target recommended for {prefs.goal.value}"
        
        return True, ""
