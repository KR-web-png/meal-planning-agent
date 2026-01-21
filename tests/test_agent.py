"""Unit tests for the meal planning agent."""

import pytest
from agent.goal_analyzer import GoalAnalyzer
from agent.schemas import UserGoal, UserPreferences
from agent.conversation_manager import ConversationManager
from agent.state import ConversationState, ConversationPhase
from agent.decision_engine import DecisionEngine, AgentAction
from agent.utils import validate_meal_plan_structure, extract_json_from_text


class TestGoalAnalyzer:
    """Tests for goal analyzer module."""
    
    @pytest.mark.asyncio
    async def test_extract_weight_loss_goal(self):
        analyzer = GoalAnalyzer()
        
        assert await analyzer.extract_goal("I want to lose weight") == UserGoal.WEIGHT_LOSS
        assert await analyzer.extract_goal("Help me with weight loss") == UserGoal.WEIGHT_LOSS
        assert await analyzer.extract_goal("I need to slim down") == UserGoal.WEIGHT_LOSS
    
    @pytest.mark.asyncio
    async def test_extract_muscle_gain_goal(self):
        analyzer = GoalAnalyzer()
        
        assert await analyzer.extract_goal("I want to build muscle") == UserGoal.MUSCLE_GAIN
        assert await analyzer.extract_goal("Help me bulk up") == UserGoal.MUSCLE_GAIN
        assert await analyzer.extract_goal("Muscle gain plan") == UserGoal.MUSCLE_GAIN
    
    @pytest.mark.asyncio
    async def test_extract_calorie_target(self):
        analyzer = GoalAnalyzer()
        
        assert await analyzer.extract_calorie_target("I want 2000 calories") == 2000
        assert await analyzer.extract_calorie_target("Target is 1500 kcal") == 1500
        assert await analyzer.extract_calorie_target("About 2500 calories per day") == 2500
    
    def test_extract_plan_duration(self):
        analyzer = GoalAnalyzer()
        
        assert analyzer.extract_plan_duration("I need 3 days") == 3
        assert analyzer.extract_plan_duration("Make it for one week") == 7
        assert analyzer.extract_plan_duration("2 weeks plan") == 14
    
    def test_extract_dietary_restrictions(self):
        analyzer = GoalAnalyzer()
        
        restrictions = analyzer.extract_dietary_restrictions("I'm vegetarian")
        assert "vegetarian" in restrictions
        
        restrictions = analyzer.extract_dietary_restrictions("I follow a vegan diet")
        assert "vegan" in restrictions
        
        restrictions = analyzer.extract_dietary_restrictions("I'm on keto")
        assert "keto" in restrictions


class TestConversationManager:
    """Tests for conversation manager."""
    
    @pytest.mark.asyncio
    async def test_initial_greeting(self):
        manager = ConversationManager()
        state = ConversationState(session_id="test123")
        
        state, response, needs_more = await manager.process_user_message(
            state, "Hello"
        )
        
        assert needs_more is True
        assert "goal" in response.lower()
    
    @pytest.mark.asyncio
    async def test_goal_extraction(self):
        manager = ConversationManager()
        state = ConversationState(session_id="test123")
        
        state, response, needs_more = await manager.process_user_message(
            state, "I want to lose weight"
        )
        
        assert state.preferences.goal == UserGoal.WEIGHT_LOSS
        assert needs_more is True  # Should ask for more info
    
    @pytest.mark.asyncio
    async def test_complete_information_flow(self):
        manager = ConversationManager()
        state = ConversationState(session_id="test123")
        
        # First message with all info
        state, response, needs_more = await manager.process_user_message(
            state,
            "I want to lose weight with 1800 calories for 3 days"
        )
        
        assert state.preferences.goal == UserGoal.WEIGHT_LOSS
        assert state.preferences.calorie_target == 1800
        assert state.preferences.plan_duration_days == 3


class TestDecisionEngine:
    """Tests for decision engine."""
    
    def test_initial_phase_asks_question(self):
        engine = DecisionEngine()
        state = ConversationState(session_id="test123")
        
        action = engine.decide_action(state)
        assert action == AgentAction.ASK_QUESTION
    
    def test_ready_to_plan_generates(self):
        engine = DecisionEngine()
        state = ConversationState(session_id="test123")
        state.update_phase(ConversationPhase.READY_TO_PLAN)
        state.preferences.goal = UserGoal.WEIGHT_LOSS
        
        action = engine.decide_action(state)
        assert action == AgentAction.GENERATE_PLAN
    
    def test_should_use_rag(self):
        engine = DecisionEngine()
        state = ConversationState(session_id="test123")
        
        # Not ready to plan yet
        assert engine.should_use_rag(state) is False
        
        # Ready to plan
        state.update_phase(ConversationPhase.READY_TO_PLAN)
        assert engine.should_use_rag(state) is True
    
    def test_get_rag_query(self):
        engine = DecisionEngine()
        state = ConversationState(session_id="test123")
        state.update_phase(ConversationPhase.READY_TO_PLAN)
        state.preferences.goal = UserGoal.WEIGHT_LOSS
        
        query = engine.get_rag_query(state)
        assert query is not None
        assert "weight loss" in query.lower()


class TestUtilityFunctions:
    """Tests for utility functions."""
    
    def test_validate_meal_plan_valid(self):
        valid_plan = {
            "days": [
                {
                    "day": "Day 1",
                    "meals": [
                        {
                            "name": "Breakfast",
                            "recipe": "Oatmeal with fruits",
                            "reason": "High fiber for satiety"
                        }
                    ]
                }
            ]
        }
        
        is_valid, error = validate_meal_plan_structure(valid_plan)
        assert is_valid is True
        assert error == ""
    
    def test_validate_meal_plan_missing_days(self):
        invalid_plan = {"meals": []}
        
        is_valid, error = validate_meal_plan_structure(invalid_plan)
        assert is_valid is False
        assert "days" in error
    
    def test_extract_json_from_text(self):
        text = """
        Here is your meal plan:
        ```json
        {
            "days": [{"day": "Day 1", "meals": []}]
        }
        ```
        """
        
        result = extract_json_from_text(text)
        assert "days" in result
        assert len(result["days"]) == 1


class TestConversationState:
    """Tests for conversation state."""
    
    def test_state_initialization(self):
        state = ConversationState(session_id="test123")
        
        assert state.session_id == "test123"
        assert state.phase == ConversationPhase.INITIAL
        assert len(state.conversation_history) == 0
    
    def test_add_message(self):
        state = ConversationState(session_id="test123")
        
        state.add_message("user", "Hello")
        state.add_message("agent", "Hi there!")
        
        assert len(state.conversation_history) == 2
        assert state.conversation_history[0]["role"] == "user"
        assert state.conversation_history[1]["role"] == "agent"
    
    def test_is_ready_to_plan(self):
        state = ConversationState(session_id="test123")
        
        # Not ready without goal
        assert state.is_ready_to_plan() is False
        
        # Ready with goal
        state.preferences.goal = UserGoal.HEALTH
        assert state.is_ready_to_plan() is True
        
        # Weight loss needs calorie target
        state.preferences.goal = UserGoal.WEIGHT_LOSS
        assert state.is_ready_to_plan() is False
        
        state.preferences.calorie_target = 1800
        assert state.is_ready_to_plan() is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
