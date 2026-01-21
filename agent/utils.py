"""Utility functions for the meal planning agent."""

from typing import List, Dict, Any
import json


def format_meal_plan_for_display(meal_plan: Dict[str, Any]) -> str:
    """Format a meal plan dictionary into readable text.
    
    Args:
        meal_plan: Meal plan dictionary with days and meals
        
    Returns:
        Formatted string representation of the meal plan
    """
    if not meal_plan or "days" not in meal_plan:
        return "No meal plan available."
    
    lines = ["📋 **Your Personalized Meal Plan**\n"]
    
    for day_plan in meal_plan["days"]:
        day = day_plan.get("day", "Unknown Day")
        lines.append(f"\n### {day}")
        lines.append("-" * 50)
        
        meals = day_plan.get("meals", [])
        for i, meal in enumerate(meals, 1):
            lines.append(f"\n**Meal {i}: {meal.get('name', 'Unnamed Meal')}**")
            
            if meal.get("recipe"):
                lines.append(f"*Recipe:* {meal['recipe']}")
            
            # Nutrition info if available
            nutrition_parts = []
            if meal.get("calories"):
                nutrition_parts.append(f"{meal['calories']} cal")
            if meal.get("protein_g"):
                nutrition_parts.append(f"{meal['protein_g']}g protein")
            if meal.get("carbs_g"):
                nutrition_parts.append(f"{meal['carbs_g']}g carbs")
            if meal.get("fat_g"):
                nutrition_parts.append(f"{meal['fat_g']}g fat")
            
            if nutrition_parts:
                lines.append(f"*Nutrition:* {', '.join(nutrition_parts)}")
            
            if meal.get("reason"):
                lines.append(f"*Why this meal:* {meal['reason']}")
    
    lines.append("\n" + "=" * 50)
    lines.append("\n💡 *Enjoy your meals and stay consistent with your goals!*")
    
    return "\n".join(lines)


def validate_meal_plan_structure(meal_plan: Dict[str, Any]) -> tuple[bool, str]:
    """Validate that a meal plan has the correct structure.
    
    Args:
        meal_plan: Meal plan dictionary to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not isinstance(meal_plan, dict):
        return False, "Meal plan must be a dictionary"
    
    if "days" not in meal_plan:
        return False, "Meal plan must contain 'days' key"
    
    if not isinstance(meal_plan["days"], list):
        return False, "'days' must be a list"
    
    if len(meal_plan["days"]) == 0:
        return False, "Meal plan must contain at least one day"
    
    for i, day in enumerate(meal_plan["days"]):
        if not isinstance(day, dict):
            return False, f"Day {i} must be a dictionary"
        
        if "day" not in day:
            return False, f"Day {i} missing 'day' field"
        
        if "meals" not in day:
            return False, f"Day {i} missing 'meals' field"
        
        if not isinstance(day["meals"], list):
            return False, f"Day {i} 'meals' must be a list"
        
        for j, meal in enumerate(day["meals"]):
            if not isinstance(meal, dict):
                return False, f"Day {i}, Meal {j} must be a dictionary"
            
            required_fields = ["name", "recipe", "reason"]
            for field in required_fields:
                if field not in meal:
                    return False, f"Day {i}, Meal {j} missing required field '{field}'"
    
    return True, ""


def extract_json_from_text(text: str) -> Dict[str, Any]:
    """Extract JSON object from text that may contain additional content.
    
    Args:
        text: Text that may contain JSON
        
    Returns:
        Extracted JSON object or empty dict if not found
    """
    # Try to find JSON block in code fence
    if "```json" in text:
        start = text.find("```json") + 7
        end = text.find("```", start)
        if end != -1:
            json_text = text[start:end].strip()
            try:
                return json.loads(json_text)
            except json.JSONDecodeError:
                pass
    
    # Try to find raw JSON object
    start_idx = text.find("{")
    end_idx = text.rfind("}")
    
    if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
        json_text = text[start_idx:end_idx + 1]
        try:
            return json.loads(json_text)
        except json.JSONDecodeError:
            pass
    
    return {}


def build_context_from_preferences(preferences: "UserPreferences") -> str:
    """Build a context string from user preferences for LLM prompts.
    
    Args:
        preferences: User preferences object
        
    Returns:
        Formatted context string
    """
    parts = []
    
    if preferences.goal:
        goal_text = preferences.goal.value.replace("_", " ")
        parts.append(f"Goal: {goal_text}")
    
    if preferences.calorie_target:
        parts.append(f"Daily calorie target: {preferences.calorie_target} calories")
    
    if preferences.meal_count_per_day:
        parts.append(f"Meals per day: {preferences.meal_count_per_day}")
    
    if preferences.plan_duration_days:
        parts.append(f"Plan duration: {preferences.plan_duration_days} days")
    
    if preferences.dietary_restrictions:
        restrictions = ", ".join(preferences.dietary_restrictions)
        parts.append(f"Dietary restrictions: {restrictions}")
    
    if preferences.allergies:
        allergies = ", ".join(preferences.allergies)
        parts.append(f"Allergies: {allergies}")
    
    if preferences.preferred_ingredients:
        ingredients = ", ".join(preferences.preferred_ingredients)
        parts.append(f"Preferred ingredients: {ingredients}")
    
    if preferences.disliked_ingredients:
        ingredients = ", ".join(preferences.disliked_ingredients)
        parts.append(f"Disliked ingredients: {ingredients}")
    
    if preferences.additional_context:
        parts.append(f"Additional context: {preferences.additional_context}")
    
    return "\n".join(parts)
