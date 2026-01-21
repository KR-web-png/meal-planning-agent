"""Explanation generator tool - generates natural language explanations."""

from typing import Dict, Any, List

from agent.schemas import UserPreferences


class ExplanationGenerator:
    """Tool for generating natural language explanations.
    
    Provides clear, user-friendly explanations for:
    - Why specific meals were chosen
    - How meals support user goals
    - Nutritional reasoning
    """
    
    def __init__(self):
        """Initialize the explanation generator."""
        self.goal_strategies = {
            "weight_loss": {
                "focus": "calorie deficit, high protein, high fiber",
                "benefits": "keeping you full while reducing overall calories"
            },
            "muscle_gain": {
                "focus": "high protein, adequate carbs, calorie surplus",
                "benefits": "supporting muscle recovery and growth"
            },
            "health": {
                "focus": "nutrient density, balanced macros, whole foods",
                "benefits": "providing comprehensive nutrition for overall wellness"
            },
            "sports": {
                "focus": "performance nutrition, timing, recovery",
                "benefits": "optimizing athletic performance and recovery"
            },
            "lifestyle": {
                "focus": "balance, sustainability, enjoyment",
                "benefits": "maintaining long-term healthy eating habits"
            }
        }
    
    def explain_meal_choice(
        self,
        meal: Dict[str, Any],
        preferences: UserPreferences
    ) -> str:
        """Generate explanation for why a specific meal was chosen.
        
        Args:
            meal: Meal dictionary
            preferences: User preferences
            
        Returns:
            Natural language explanation
        """
        # Start with the meal's built-in reason if available
        if meal.get("reason"):
            return meal["reason"]
        
        # Generate based on goal and meal properties
        goal = preferences.goal.value if preferences.goal else "balanced nutrition"
        strategy = self.goal_strategies.get(goal, {})
        
        explanation_parts = []
        
        # Protein content
        if meal.get("protein_g") and meal["protein_g"] >= 25:
            explanation_parts.append(f"high protein content ({meal['protein_g']}g)")
        
        # Calorie awareness
        if preferences.calorie_target:
            if meal.get("calories"):
                if goal == "weight_loss" and meal["calories"] < 500:
                    explanation_parts.append("calorie-controlled portion")
                elif goal == "muscle_gain" and meal["calories"] > 600:
                    explanation_parts.append("calorie-dense for muscle growth")
        
        # Combine parts
        if explanation_parts:
            return f"This meal supports your {goal.replace('_', ' ')} goal through " + \
                   ", ".join(explanation_parts) + "."
        
        # Fallback
        return f"This meal aligns with your {goal.replace('_', ' ')} goal."
    
    def generate_plan_summary(
        self,
        meal_plan: Dict[str, Any],
        preferences: UserPreferences
    ) -> str:
        """Generate a summary explanation for the entire meal plan.
        
        Args:
            meal_plan: Complete meal plan
            preferences: User preferences
            
        Returns:
            Summary explanation
        """
        goal = preferences.goal.value if preferences.goal else "balanced nutrition"
        strategy = self.goal_strategies.get(goal, {})
        
        summary_parts = [
            f"This {preferences.plan_duration_days}-day meal plan is designed for {goal.replace('_', ' ')}."
        ]
        
        if strategy:
            summary_parts.append(
                f"It focuses on {strategy.get('focus', 'balanced nutrition')}, "
                f"{strategy.get('benefits', 'supporting your goals')}."
            )
        
        # Total meals
        total_meals = sum(len(day.get("meals", [])) for day in meal_plan.get("days", []))
        summary_parts.append(f"You'll enjoy {total_meals} carefully planned meals.")
        
        # Dietary considerations
        if preferences.dietary_restrictions:
            restrictions = ", ".join(preferences.dietary_restrictions)
            summary_parts.append(f"All meals are {restrictions}.")
        
        if preferences.allergies:
            allergies = ", ".join(preferences.allergies)
            summary_parts.append(f"No meals contain {allergies}.")
        
        return " ".join(summary_parts)
    
    def generate_tips(self, preferences: UserPreferences) -> List[str]:
        """Generate helpful tips based on user goal.
        
        Args:
            preferences: User preferences
            
        Returns:
            List of helpful tips
        """
        goal = preferences.goal.value if preferences.goal else "lifestyle"
        
        tips_by_goal = {
            "weight_loss": [
                "Stay hydrated - drink at least 8 glasses of water daily",
                "Eat slowly and mindfully to recognize fullness cues",
                "Prepare meals in advance to avoid impulsive choices",
                "Don't skip meals - it can lead to overeating later"
            ],
            "muscle_gain": [
                "Consume protein within 2 hours after workouts",
                "Don't neglect carbohydrates - they fuel your training",
                "Be consistent with meal timing for optimal results",
                "Consider a post-workout protein shake for convenience"
            ],
            "health": [
                "Eat a variety of colorful vegetables daily",
                "Choose whole grains over refined options",
                "Include healthy fats like avocado, nuts, and olive oil",
                "Limit processed foods and added sugars"
            ],
            "sports": [
                "Time your meals around training sessions",
                "Prioritize recovery nutrition after intense workouts",
                "Stay well-hydrated before, during, and after activity",
                "Adjust portions based on training intensity"
            ],
            "lifestyle": [
                "Focus on sustainability over perfection",
                "Enjoy your food and eat mindfully",
                "Plan ahead but stay flexible",
                "Listen to your body's hunger and fullness signals"
            ]
        }
        
        return tips_by_goal.get(goal, tips_by_goal["lifestyle"])[:3]  # Return top 3 tips
