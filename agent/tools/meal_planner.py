"""Meal planner tool - generates meal plans using LLM and RAG."""

from typing import Dict, Any, List, Optional
import json

from agent.schemas import UserPreferences, MealPlan, DayMealPlan, Meal
from agent.utils import extract_json_from_text, validate_meal_plan_structure, build_context_from_preferences


class MealPlanner:
    """Tool for generating structured meal plans.
    
    Uses LLM with RAG context to generate meal plans that are:
    - Aligned with user goals
    - Grounded in retrieved nutrition knowledge
    - Properly structured and validated
    """
    
    def __init__(self, llm_client, rag_retriever):
        """Initialize the meal planner.
        
        Args:
            llm_client: LLM client instance (OllamaClient)
            rag_retriever: RAG retriever instance for context
        """
        self.llm_client = llm_client
        self.rag_retriever = rag_retriever
    
    async def generate_meal_plan(
        self,
        preferences: UserPreferences,
        retrieved_context: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Generate a meal plan based on user preferences.
        
        Args:
            preferences: User preferences and requirements
            retrieved_context: Optional pre-retrieved context from RAG
            
        Returns:
            Structured meal plan dictionary
        """
        # Build the prompt
        prompt = self._build_meal_plan_prompt(preferences, retrieved_context)
        
        # Generate using LLM
        response = await self.llm_client.generate(prompt)
        
        # Extract and validate JSON
        meal_plan = extract_json_from_text(response)
        
        # Validate structure
        is_valid, error = validate_meal_plan_structure(meal_plan)
        if not is_valid:
            # If validation fails, return a fallback plan
            return self._create_fallback_plan(preferences, error)
        
        return meal_plan
    
    def _build_meal_plan_prompt(
        self,
        preferences: UserPreferences,
        retrieved_context: Optional[List[str]] = None
    ) -> str:
        """Build the LLM prompt for meal plan generation.
        
        Args:
            preferences: User preferences
            retrieved_context: Retrieved nutrition knowledge
            
        Returns:
            Complete prompt for LLM
        """
        # User context
        user_context = build_context_from_preferences(preferences)
        
        # Retrieved knowledge context
        context_section = ""
        if retrieved_context:
            context_section = "\n\nRelevant Nutrition Knowledge:\n"
            for i, doc in enumerate(retrieved_context[:5], 1):  # Limit to top 5
                context_section += f"{i}. {doc}\n"
        
        # Preferred ingredients emphasis
        ingredients_instruction = ""
        if preferences.preferred_ingredients:
            ingredients_list = ", ".join(preferences.preferred_ingredients)
            ingredients_instruction = f"\n- PRIORITIZE these ingredients: {ingredients_list}"
        
        # Complexity preference
        complexity_instruction = ""
        if preferences.complexity_preference == "simple":
            complexity_instruction = "\n- Keep recipes SIMPLE and EASY to prepare with minimal ingredients and steps"
        elif preferences.complexity_preference == "complex":
            complexity_instruction = "\n- Create more SOPHISTICATED and ELABORATE recipes with interesting techniques"
        
        # Additional context
        additional_instruction = ""
        if preferences.additional_context:
            additional_instruction = f"\n- Additional preferences: {preferences.additional_context}"
        
        # Build prompt with emphasis on variety
        prompt = f"""You are a professional nutritionist creating a personalized meal plan.

User Requirements:
{user_context}
{context_section}

CRITICAL INSTRUCTIONS:
1. Create a {preferences.plan_duration_days}-day meal plan with {preferences.meal_count_per_day} meals per day
2. Each meal must support the user's goal: {preferences.goal.value if preferences.goal else 'balanced nutrition'}
3. Respect all dietary restrictions and allergies
4. Use the nutrition knowledge provided above to ground your recommendations{ingredients_instruction}{complexity_instruction}{additional_instruction}
5. **ENSURE MAXIMUM VARIETY**: Each day should have COMPLETELY DIFFERENT meals. No meal should repeat across the {preferences.plan_duration_days} days
6. Vary protein sources, cooking methods, cuisines, and ingredients throughout the plan
7. Make meals interesting and diverse to prevent boredom
8. Provide specific meal names and brief recipes
9. Explain WHY each meal supports the user's goal

Output Format (MUST be valid JSON):
{{
  "days": [
    {{
      "day": "Day 1",
      "meals": [
        {{
          "name": "Unique meal name here",
          "type": "breakfast|lunch|dinner|snack",
          "recipe": "Brief recipe with cooking method and ingredients",
          "reason": "Why this meal supports the goal",
          "calories": 500,
          "protein_g": 30,
          "carbs_g": 50,
          "fat_g": 15
        }}
      ]
    }}
  ]
}}

IMPORTANT: The "type" field MUST be one of: "breakfast", "lunch", or "dinner" (NO SNACKS).

REMEMBER: Make each meal unique and varied. No repetition of meals across different days!

Generate the diverse meal plan now as valid JSON:"""
        
        return prompt
    
    def _create_fallback_plan(
        self,
        preferences: UserPreferences,
        error_msg: str
    ) -> Dict[str, Any]:
        """Create a fallback meal plan when generation fails.
        
        Args:
            preferences: User preferences
            error_msg: Error message from validation
            
        Returns:
            Basic fallback meal plan
        """
        # Create a simple, safe meal plan
        days = []
        for day_num in range(preferences.plan_duration_days):
            meals = [
                {
                    "name": "Balanced Breakfast",
                    "recipe": "Oatmeal with fruits and nuts",
                    "reason": "Provides sustained energy and fiber",
                    "calories": 400
                },
                {
                    "name": "Healthy Lunch",
                    "recipe": "Grilled chicken salad with mixed vegetables",
                    "reason": "High protein, low calorie, nutrient-dense",
                    "calories": 500
                },
                {
                    "name": "Nutritious Dinner",
                    "recipe": "Baked fish with quinoa and steamed broccoli",
                    "reason": "Omega-3 fatty acids and complete protein",
                    "calories": 600
                }
            ]
            
            days.append({
                "day": f"Day {day_num + 1}",
                "meals": meals[:preferences.meal_count_per_day]
            })
        
        return {
            "days": days,
            "total_days": preferences.plan_duration_days,
            "goal": preferences.goal.value if preferences.goal else "balanced nutrition",
            "note": "This is a basic template. For personalized plans, please ensure all requirements are provided."
        }
