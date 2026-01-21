"""Conversation manager - orchestrates the conversation flow."""

from typing import Optional

from agent.state import ConversationState, ConversationPhase
from agent.schemas import UserPreferences, UserGoal
from agent.goal_analyzer import GoalAnalyzer


class ConversationManager:
    """Manages the conversation flow and state transitions.
    
    Responsible for:
    - Determining what questions to ask
    - Updating conversation state
    - Deciding when enough information is gathered
    """
    
    def __init__(self, llm_client=None):
        """Initialize the conversation manager.
        
        Args:
            llm_client: Optional LLM client for intent extraction
        """
        self.goal_analyzer = GoalAnalyzer(llm_client=llm_client)
    
    async def process_user_message(
        self, 
        state: ConversationState, 
        user_message: str
    ) -> tuple[ConversationState, str, bool]:
        """Process user message and update state.
        
        Args:
            state: Current conversation state
            user_message: User's message content
            
        Returns:
            Tuple of (updated_state, agent_response, needs_more_info)
        """
        # Add user message to history
        state.add_message("user", user_message)
        
        # Analyze the message for information using LLM
        analysis = await self.goal_analyzer.analyze_message(user_message)
        
        # Update preferences based on analysis
        self._update_preferences(state, analysis)
        
        # Determine next action based on current phase
        if state.phase == ConversationPhase.INITIAL:
            return await self._handle_initial_phase(state, analysis, user_message)
        
        elif state.phase == ConversationPhase.GATHERING_GOAL:
            return await self._handle_gathering_goal_phase(state, analysis, user_message)
        
        elif state.phase == ConversationPhase.GATHERING_PREFERENCES:
            return self._handle_gathering_preferences_phase(state, analysis)
        
        elif state.phase == ConversationPhase.PLAN_DELIVERED:
            return self._handle_follow_up_phase(state, user_message)
        
        # Default fallback
        return state, "I'm not sure how to help with that. Can you tell me your meal planning goal?", True
    
    def _update_preferences(
        self, 
        state: ConversationState,
        analysis: dict
    ) -> None:
        """Update user preferences based on message analysis.
        
        Args:
            state: Current conversation state
            analysis: Analysis results from goal_analyzer
        """
        preferences = state.preferences
        
        if analysis["goal"] and not preferences.goal:
            preferences.goal = analysis["goal"]
        
        if analysis["calorie_target"] and not preferences.calorie_target:
            preferences.calorie_target = analysis["calorie_target"]
        
        if analysis["plan_duration"]:
            preferences.plan_duration_days = analysis["plan_duration"]
        
        # Append dietary restrictions (avoid duplicates)
        for restriction in analysis["dietary_restrictions"]:
            if restriction not in preferences.dietary_restrictions:
                preferences.dietary_restrictions.append(restriction)
        
        # Append allergies (avoid duplicates)
        for allergy in analysis["allergies"]:
            if allergy not in preferences.allergies:
                preferences.allergies.append(allergy)
        
        # Extract preferred ingredients from the message
        if analysis.get("preferred_ingredients"):
            for ingredient in analysis["preferred_ingredients"]:
                if ingredient not in preferences.preferred_ingredients:
                    preferences.preferred_ingredients.append(ingredient)
        
        # Extract complexity preference
        if analysis.get("complexity_preference") and not preferences.complexity_preference:
            preferences.complexity_preference = analysis["complexity_preference"]
        
        # Capture any additional context from the message
        # Get the last user message from history (role: 'user')
        user_input_lower = ""
        if state.conversation_history:
            for msg in reversed(state.conversation_history):
                if msg.get("role") == "user":
                    user_input_lower = msg.get("content", "").lower()
                    break
        
        if user_input_lower:
            # Extract additional context that might be useful
            context_additions = []
            if "simple" in user_input_lower or "easy" in user_input_lower:
                context_additions.append("Keep meals simple and easy to prepare")
            if "quick" in user_input_lower:
                context_additions.append("Prioritize quick preparation time")
            if "healthy" in user_input_lower:
                context_additions.append("Focus on healthy options")
            if "budget" in user_input_lower or "cheap" in user_input_lower or "affordable" in user_input_lower:
                context_additions.append("Keep ingredients affordable")
            
            if context_additions:
                new_context = ". ".join(context_additions)
                if preferences.additional_context:
                    preferences.additional_context += ". " + new_context
                else:
                    preferences.additional_context = new_context
    
    async def _handle_initial_phase(
        self, 
        state: ConversationState, 
        analysis: dict,
        user_message: str
    ) -> tuple[ConversationState, str, bool]:
        """Handle the initial conversation phase.
        
        Args:
            state: Current conversation state
            analysis: Analysis of user message
            user_message: Original user message
            
        Returns:
            Tuple of (updated_state, agent_response, needs_more_info)
        """
        if analysis["goal"]:
            # Goal identified, use LLM to determine duration and provide explanation
            duration, explanation = await self._get_duration_and_explanation_for_goal(analysis["goal"], user_message)
            state.preferences.plan_duration_days = duration
            
            # Move to gathering preferences
            state.update_phase(ConversationPhase.GATHERING_PREFERENCES)
            
            # Check if we already have enough info
            if state.is_ready_to_plan():
                state.update_phase(ConversationPhase.READY_TO_PLAN)
                response = self._build_confirmation_message(state.preferences)
                return state, response, False
            
            # Build response with goal explanation and duration
            response = f"{explanation}\n\nI've created a **{duration}-day meal plan** to help you achieve your goal effectively. "
            
            # Ask for next information
            next_question = self._get_next_question(state)
            response += next_question
            return state, response, True
        else:
            # No goal identified yet
            state.update_phase(ConversationPhase.GATHERING_GOAL)
            response = (
                "I'd be happy to help you create a personalized meal plan! "
                "What's your primary goal? For example, are you looking to lose weight, "
                "build muscle, improve your health, support athletic performance, or maintain a balanced lifestyle?"
            )
            return state, response, True
    
    async def _handle_gathering_goal_phase(
        self, 
        state: ConversationState, 
        analysis: dict,
        user_message: str
    ) -> tuple[ConversationState, str, bool]:
        """Handle goal gathering phase.
        
        Args:
            state: Current conversation state
            analysis: Analysis of user message
            user_message: Original user message
            
        Returns:
            Tuple of (updated_state, agent_response, needs_more_info)
        """
        if analysis["goal"]:
            # Use LLM to determine duration and provide explanation based on goal
            duration, explanation = await self._get_duration_and_explanation_for_goal(analysis["goal"], user_message)
            state.preferences.plan_duration_days = duration
            
            state.update_phase(ConversationPhase.GATHERING_PREFERENCES)
            
            # Build response with goal explanation and duration
            response = f"{explanation}\n\nI've created a **{duration}-day meal plan** to help you achieve your goal effectively. "
            
            next_question = self._get_next_question(state)
            response += next_question
            
            return state, response, True
        else:
            response = (
                "I'm not sure I understood your goal. Could you clarify? "
                "Are you interested in weight loss, muscle gain, general health, "
                "sports performance, or lifestyle maintenance?"
            )
            return state, response, True
    
    async def _get_duration_and_explanation_for_goal(self, goal: UserGoal, user_message: str) -> tuple[int, str]:
        """Use LLM to determine appropriate duration and explanation for a goal.
        
        Args:
            goal: User's primary goal
            user_message: User's original message describing their goal
            
        Returns:
            Tuple of (days, explanation)
        """
        prompt = f"""You are a nutrition expert. A user has expressed their meal planning goal: "{user_message}"

Their primary goal category is: {goal.value}

Based on this goal, provide:
1. An appropriate meal plan duration in days (typically 14-30 days)
2. A brief, encouraging explanation (2-3 sentences) about why this goal is important and what the meal plan will focus on

Respond in EXACTLY this format:
DURATION: <number of days>
EXPLANATION: <your explanation here>

Example:
DURATION: 30
EXPLANATION: Great! Weight loss is about creating a sustainable calorie deficit while maintaining proper nutrition. A well-structured meal plan helps you lose weight safely at 0.5-1kg per week, preserving muscle mass and energy levels.
"""

        try:
            response = await self.goal_analyzer.llm_client.generate(prompt)
            
            # Parse the response
            duration = 21  # Default fallback
            explanation = "I'll create a balanced meal plan to help you achieve your goals."
            
            lines = response.strip().split('\n')
            for line in lines:
                if line.startswith('DURATION:'):
                    try:
                        duration = int(line.replace('DURATION:', '').strip())
                    except ValueError:
                        pass
                elif line.startswith('EXPLANATION:'):
                    explanation = line.replace('EXPLANATION:', '').strip()
            
            # Ensure duration is reasonable (between 7 and 90 days)
            duration = max(7, min(90, duration))
            
            return duration, explanation
            
        except Exception as e:
            # Fallback to reasonable defaults if LLM fails
            default_durations = {
                UserGoal.WEIGHT_LOSS: 30,
                UserGoal.MUSCLE_GAIN: 30,
                UserGoal.HEALTH: 21,
                UserGoal.SPORTS: 21,
                UserGoal.LIFESTYLE: 14,
            }
            
            default_explanations = {
                UserGoal.WEIGHT_LOSS: "Great! I'll create a balanced meal plan focused on sustainable weight loss.",
                UserGoal.MUSCLE_GAIN: "Excellent! I'll create a meal plan to support muscle growth and recovery.",
                UserGoal.HEALTH: "Wonderful! I'll create a nutritious meal plan for overall health.",
                UserGoal.SPORTS: "Perfect! I'll create a meal plan to enhance your athletic performance.",
                UserGoal.LIFESTYLE: "Great choice! I'll create a balanced meal plan for sustainable healthy eating.",
            }
            
            duration = default_durations.get(goal, 21)
            explanation = default_explanations.get(goal, "I'll create a balanced meal plan to help you achieve your goals.")
            
            return duration, explanation
    
    def _handle_gathering_preferences_phase(
        self, 
        state: ConversationState, 
        analysis: dict
    ) -> tuple[ConversationState, str, bool]:
        """Handle preferences gathering phase.
        
        Args:
            state: Current conversation state
            analysis: Analysis of user message
            
        Returns:
            Tuple of (updated_state, agent_response, needs_more_info)
        """
        if state.is_ready_to_plan():
            state.update_phase(ConversationPhase.READY_TO_PLAN)
            response = self._build_confirmation_message(state.preferences)
            return state, response, False
        else:
            next_question = self._get_next_question(state)
            return state, next_question, True
    
    def _handle_follow_up_phase(
        self, 
        state: ConversationState, 
        user_message: str
    ) -> tuple[ConversationState, str, bool]:
        """Handle follow-up after plan delivery.
        
        Args:
            state: Current conversation state
            user_message: User's message
            
        Returns:
            Tuple of (updated_state, agent_response, needs_more_info)
        """
        user_message_lower = user_message.lower()
        
        # Check if user wants another plan
        if any(phrase in user_message_lower for phrase in ["another", "new plan", "different", "try again"]):
            # Reset to gather new preferences
            state.update_phase(ConversationPhase.INITIAL)
            state.preferences = UserPreferences()
            response = "I'd be happy to create a new meal plan for you! What would you like to focus on?"
            return state, response, True
        
        # Otherwise, thank them
        response = "You're welcome! Feel free to ask for another meal plan anytime."
        return state, response, False
    
    def _get_next_question(self, state: ConversationState) -> str:
        """Determine the next question to ask the user.
        
        Args:
            state: Current conversation state
            
        Returns:
            Next question to ask or confirmation message
        """
        prefs = state.preferences
        
        # Check if user has provided enough info to proceed
        # If they've given additional context, be flexible
        if prefs.additional_context or prefs.complexity_preference:
            # User has provided specific preferences, be more flexible
            if prefs.goal and prefs.plan_duration_days > 1:
                # We have the essentials, acknowledge their input
                return self._build_flexible_response(state)
        
        # Priority order of questions - follow specific flow
        
        # 1. First get the goal
        if not prefs.goal:
            return "What's your primary goal for this meal plan? (e.g., weight loss, muscle gain, general health, sports performance, or balanced lifestyle)"
        
        # 2. After goal is identified, automatically set duration and explain
        # Skip asking about duration - auto-set based on goal
        
        # 3. Ask about preferred ingredients
        if not prefs.preferred_ingredients and "ingredients_asked" not in state.missing_info:
            # Mark that we asked about ingredients to avoid asking again
            state.missing_info = ["ingredients_asked"]
            return "Do you have any preferred ingredients you'd like to include in your meals? (e.g., chicken, fish, rice, vegetables, etc.) Feel free to share any other preferences too!"
        
        # 4. Ask about calorie target for weight loss/muscle gain goals
        if prefs.goal in [UserGoal.WEIGHT_LOSS, UserGoal.MUSCLE_GAIN]:
            if not prefs.calorie_target and "calories_asked" not in state.missing_info:
                state.missing_info.append("calories_asked")
                if prefs.goal == UserGoal.WEIGHT_LOSS:
                    return "What's your daily calorie target for weight loss? (e.g., 1500, 1800, 2000 calories) Or I can suggest one for you."
                else:
                    return "What's your daily calorie target for muscle gain? (e.g., 2500, 3000, 3500 calories) Or I can suggest one for you."
        
        # 5. Check for dietary restrictions or allergies
        if not prefs.dietary_restrictions and not prefs.allergies:
            if "restrictions_asked" not in state.missing_info:
                state.missing_info.append("restrictions_asked")
                return "Do you have any dietary restrictions or allergies I should know about? (e.g., vegetarian, vegan, gluten-free, allergic to nuts) Or say 'none' to continue."
        
        # If we get here, we should have enough info
        return self._build_flexible_response(state)
    
    def _build_flexible_response(self, state: ConversationState) -> str:
        """Build a flexible response acknowledging user's preferences.
        
        Args:
            state: Current conversation state
            
        Returns:
            Acknowledgment message
        """
        prefs = state.preferences
        parts = ["Perfect!"]
        
        if prefs.complexity_preference:
            parts.append(f"I'll create a {prefs.complexity_preference} meal plan for you.")
        
        if prefs.additional_context:
            parts.append("I've noted your preferences.")
        
        parts.append("Let me create your personalized meal plan now.")
        
        return " ".join(parts)
    
    def _build_confirmation_message(self, preferences: UserPreferences) -> str:
        """Build a confirmation message summarizing collected preferences.
        
        Args:
            preferences: User preferences
            
        Returns:
            Confirmation message
        """
        parts = ["Perfect! Let me create a meal plan for you based on:"]
        
        if preferences.goal:
            goal_text = preferences.goal.value.replace("_", " ").title()
            parts.append(f"- Goal: {goal_text}")
        
        if preferences.calorie_target:
            parts.append(f"- Daily calories: {preferences.calorie_target}")
        
        parts.append(f"- Duration: {preferences.plan_duration_days} day(s)")
        
        if preferences.dietary_restrictions:
            restrictions = ", ".join(preferences.dietary_restrictions)
            parts.append(f"- Dietary restrictions: {restrictions}")
        
        if preferences.allergies:
            allergies = ", ".join(preferences.allergies)
            parts.append(f"- Allergies: {allergies}")
        
        parts.append("\nGenerating your personalized meal plan...")
        
        return "\n".join(parts)
