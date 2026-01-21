"""Ingredient filter tool - filters meals based on ingredients."""

from typing import List, Dict, Any


class IngredientFilter:
    """Tool for filtering and validating meals based on ingredients.
    
    Ensures meals comply with:
    - User allergies
    - Dietary restrictions
    - Ingredient preferences
    """
    
    def __init__(self):
        """Initialize the ingredient filter."""
        # Common ingredient mappings for dietary restrictions
        self.restriction_mappings = {
            "vegetarian": ["meat", "chicken", "beef", "pork", "fish", "seafood"],
            "vegan": ["meat", "chicken", "beef", "pork", "fish", "seafood", 
                     "dairy", "milk", "cheese", "eggs", "honey"],
            "gluten-free": ["wheat", "barley", "rye", "bread", "pasta"],
            "dairy-free": ["milk", "cheese", "yogurt", "butter", "cream"],
            "keto": ["rice", "pasta", "bread", "potato", "sugar"],
        }
    
    def validate_meal(
        self,
        meal: Dict[str, Any],
        dietary_restrictions: List[str],
        allergies: List[str],
        disliked_ingredients: List[str]
    ) -> tuple[bool, str]:
        """Validate a meal against user constraints.
        
        Args:
            meal: Meal dictionary with name and recipe
            dietary_restrictions: List of dietary restrictions
            allergies: List of allergies
            disliked_ingredients: List of disliked ingredients
            
        Returns:
            Tuple of (is_valid, reason_if_invalid)
        """
        meal_text = f"{meal.get('name', '')} {meal.get('recipe', '')}".lower()
        
        # Check allergies (highest priority)
        for allergy in allergies:
            if allergy.lower() in meal_text:
                return False, f"Contains allergen: {allergy}"
        
        # Check dietary restrictions
        for restriction in dietary_restrictions:
            if restriction in self.restriction_mappings:
                forbidden_ingredients = self.restriction_mappings[restriction]
                for ingredient in forbidden_ingredients:
                    if ingredient in meal_text:
                        return False, f"Not {restriction}: contains {ingredient}"
        
        # Check disliked ingredients (lower priority)
        for disliked in disliked_ingredients:
            if disliked.lower() in meal_text:
                return False, f"Contains disliked ingredient: {disliked}"
        
        return True, ""
    
    def filter_meal_plan(
        self,
        meal_plan: Dict[str, Any],
        dietary_restrictions: List[str],
        allergies: List[str],
        disliked_ingredients: List[str]
    ) -> tuple[Dict[str, Any], List[str]]:
        """Filter a complete meal plan, removing invalid meals.
        
        Args:
            meal_plan: Complete meal plan dictionary
            dietary_restrictions: List of dietary restrictions
            allergies: List of allergies
            disliked_ingredients: List of disliked ingredients
            
        Returns:
            Tuple of (filtered_meal_plan, list_of_removed_meals)
        """
        removed_meals = []
        
        for day in meal_plan.get("days", []):
            valid_meals = []
            for meal in day.get("meals", []):
                is_valid, reason = self.validate_meal(
                    meal,
                    dietary_restrictions,
                    allergies,
                    disliked_ingredients
                )
                
                if is_valid:
                    valid_meals.append(meal)
                else:
                    removed_meals.append(f"{meal.get('name', 'Unknown')}: {reason}")
            
            day["meals"] = valid_meals
        
        return meal_plan, removed_meals
    
    def suggest_substitutions(
        self,
        removed_ingredients: List[str],
        dietary_restrictions: List[str]
    ) -> Dict[str, str]:
        """Suggest ingredient substitutions based on restrictions.
        
        Args:
            removed_ingredients: Ingredients that were removed
            dietary_restrictions: User's dietary restrictions
            
        Returns:
            Dictionary mapping removed ingredients to substitutions
        """
        # Common substitutions
        substitutions = {
            "chicken": "tofu or tempeh",
            "beef": "lentils or mushrooms",
            "fish": "chickpeas or beans",
            "milk": "almond milk or oat milk",
            "cheese": "nutritional yeast or cashew cheese",
            "eggs": "flax eggs or chia seeds",
            "butter": "olive oil or coconut oil",
            "pasta": "zucchini noodles or cauliflower rice",
            "bread": "lettuce wraps or almond flour bread",
        }
        
        suggestions = {}
        for ingredient in removed_ingredients:
            ingredient_lower = ingredient.lower()
            for key, value in substitutions.items():
                if key in ingredient_lower:
                    suggestions[ingredient] = value
                    break
        
        return suggestions
