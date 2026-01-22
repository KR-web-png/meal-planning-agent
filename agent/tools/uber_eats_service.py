"""Uber Eats integration for restaurant meal ordering."""

from typing import Dict, Any, List, Optional
from urllib.parse import quote_plus
from agent.schemas import UserPreferences, UserGoal
from agent.meal_order_storage import meal_order_storage
from loguru import logger
from config import settings


class UberEatsService:
    """Service for suggesting restaurant meals and generating Uber Eats links.
    
    Uses LLM to suggest restaurant-style meals that align with user goals
    and generates deep links to Uber Eats for easy ordering.
    """
    
    def __init__(self, llm_client, rag_retriever):
        """Initialize the Uber Eats service.
        
        Args:
            llm_client: LLM client for generating meal suggestions
            rag_retriever: RAG retriever for nutritional context
        """
        self.llm_client = llm_client
        self.rag_retriever = rag_retriever
        self.base_url = "https://www.ubereats.com/search"
    
    async def suggest_restaurant_meal(
        self,
        preferences: UserPreferences,
        location: str,
        previous_suggestions: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Suggest a restaurant meal that aligns with user goals.
        
        Args:
            preferences: User preferences and goals
            location: User's location (city or zip code)
            previous_suggestions: List of previously suggested meals to avoid
            
        Returns:
            Dictionary with meal suggestion and ordering info
        """
        # Build prompt for LLM
        prompt = self._build_suggestion_prompt(preferences, previous_suggestions)
        
        # Generate suggestion
        response = await self.llm_client.generate(prompt)
        
        # Parse the response
        meal_data = self._parse_meal_suggestion(response)
        meal_data['location'] = location
        
        # Store the meal suggestion and get a unique ID
        meal_id = meal_order_storage.store_meal(meal_data)
        
        # Generate custom order page URL
        meal_data['order_url'] = f"{settings.app_url}/order/{meal_id}"
        
        # Keep the direct Uber Eats link as backup
        meal_data['uber_eats_url'] = self.generate_uber_eats_link(
            meal_name=meal_data['name'],
            location=location
        )
        
        logger.info(f"Suggested restaurant meal: {meal_data['name']} ({meal_data.get('calories', 'N/A')} cal) - Order ID: {meal_id}")
        
        return meal_data
    
    def generate_uber_eats_link(self, meal_name: str, location: str) -> str:
        """Generate Uber Eats deep link with pre-filled search and location.
        
        Args:
            meal_name: Name of the meal to search for
            location: User's location (city, state or zip code)
            
        Returns:
            Uber Eats URL with search parameters and location
        """
        # URL encode the meal name
        encoded_meal = quote_plus(meal_name)
        
        # Try to parse location into city format for Uber Eats
        # Uber Eats uses format: /city/city-name-state or /feed?q=meal
        city_slug = self._format_location_for_url(location)
        
        # Try multiple URL formats to maximize chances of working
        # Format 1: City-specific feed with search
        if city_slug:
            url = f"https://www.ubereats.com/city/{city_slug}?q={encoded_meal}"
        else:
            # Format 2: General feed with search (fallback)
            url = f"https://www.ubereats.com/feed?q={encoded_meal}"
        
        logger.info(f"Generated Uber Eats link: {url}")
        return url
    
    def _format_location_for_url(self, location: str) -> str:
        """Format location into Uber Eats city slug format.
        
        Args:
            location: User's location string
            
        Returns:
            Formatted city slug (e.g., 'los-angeles-ca') or empty string
        """
        # Clean and format location
        # Examples: "Los Angeles, CA" -> "los-angeles-ca"
        #          "New York" -> "new-york"
        #          "90210" -> "" (zip codes don't work in city URL)
        
        if not location:
            return ""
        
        # Remove extra spaces and convert to lowercase
        location = location.strip().lower()
        
        # If it's just numbers (zip code), return empty
        if location.replace(" ", "").isdigit():
            return ""
        
        # Replace spaces and commas with hyphens
        location = location.replace(", ", "-").replace(",", "-").replace(" ", "-")
        
        # Remove any special characters except hyphens
        import re
        location = re.sub(r'[^a-z0-9-]', '', location)
        
        # Remove multiple consecutive hyphens
        location = re.sub(r'-+', '-', location)
        
        # Remove leading/trailing hyphens
        location = location.strip('-')
        
        return location
    
    def _build_suggestion_prompt(
        self,
        preferences: UserPreferences,
        previous_suggestions: Optional[List[str]] = None
    ) -> str:
        """Build prompt for LLM to suggest a restaurant meal.
        
        Args:
            preferences: User preferences
            previous_suggestions: Previously suggested meals to avoid
            
        Returns:
            Prompt string for LLM
        """
        # Goal-specific calorie ranges
        calorie_guidance = {
            UserGoal.WEIGHT_LOSS: "400-600 calories (lean protein, vegetables, whole grains)",
            UserGoal.MUSCLE_GAIN: "600-900 calories (high protein 35-50g, moderate carbs)",
            UserGoal.HEALTH: "500-700 calories (balanced macros, nutrient-dense)",
            UserGoal.SPORTS: "600-850 calories (balanced macros, energy-focused)",
            UserGoal.LIFESTYLE: "500-750 calories (balanced, sustainable)"
        }
        
        goal = preferences.goal or UserGoal.HEALTH
        cal_range = calorie_guidance.get(goal, "500-700 calories")
        
        # Build restrictions text
        restrictions_text = ""
        if preferences.dietary_restrictions:
            restrictions_text = f"\n- MUST respect dietary restrictions: {', '.join(preferences.dietary_restrictions)}"
        if preferences.allergies:
            restrictions_text += f"\n- MUST avoid allergens: {', '.join(preferences.allergies)}"
        
        # Build preferences text
        preferences_text = ""
        if preferences.preferred_ingredients:
            preferences_text = f"\n- Prefer ingredients: {', '.join(preferences.preferred_ingredients)}"
        if preferences.disliked_ingredients:
            preferences_text += f"\n- Avoid ingredients: {', '.join(preferences.disliked_ingredients)}"
        
        # Previous suggestions
        avoid_text = ""
        if previous_suggestions:
            avoid_text = f"\n- DO NOT suggest these (already suggested): {', '.join(previous_suggestions)}"
        
        prompt = f"""You are a nutrition expert helping a user order from a restaurant via Uber Eats.

User Goal: {goal.value}
Target Calories: {cal_range}{restrictions_text}{preferences_text}{avoid_text}

TASK: Suggest ONE restaurant-style meal that:
1. Can be commonly found in restaurants (not home-cooked recipes)
2. Aligns perfectly with the user's goal and calorie target
3. Respects all dietary restrictions and allergies
4. Is popular and widely available (think: salads, bowls, grilled dishes, etc.)

Provide ONLY the following information in this EXACT format:

MEAL NAME: [exact name of the meal, simple and searchable]
DESCRIPTION: [brief 1-sentence description]
CALORIES: [estimated calories as a number]
PROTEIN: [grams of protein]
CARBS: [grams of carbs]
FATS: [grams of fats]
WHY IT FITS: [1 sentence explaining why this meal supports their {goal.value} goal]

Example format:
MEAL NAME: Grilled Chicken Caesar Salad
DESCRIPTION: Fresh romaine lettuce with grilled chicken breast, parmesan, and light Caesar dressing
CALORIES: 450
PROTEIN: 38
CARBS: 22
FATS: 18
WHY IT FITS: High protein supports muscle maintenance during weight loss while keeping calories controlled
"""
        
        return prompt
    
    def _parse_meal_suggestion(self, llm_response: str) -> Dict[str, Any]:
        """Parse LLM response into structured meal data.
        
        Args:
            llm_response: Raw LLM response
            
        Returns:
            Structured meal data dictionary
        """
        lines = llm_response.strip().split('\n')
        meal_data = {
            'name': '',
            'description': '',
            'calories': None,
            'protein_g': None,
            'carbs_g': None,
            'fat_g': None,
            'why_it_fits': ''
        }
        
        for line in lines:
            line = line.strip()
            if line.startswith('MEAL NAME:'):
                meal_data['name'] = line.replace('MEAL NAME:', '').strip()
            elif line.startswith('DESCRIPTION:'):
                meal_data['description'] = line.replace('DESCRIPTION:', '').strip()
            elif line.startswith('CALORIES:'):
                try:
                    meal_data['calories'] = int(line.replace('CALORIES:', '').strip())
                except ValueError:
                    meal_data['calories'] = None
            elif line.startswith('PROTEIN:'):
                try:
                    meal_data['protein_g'] = int(line.replace('PROTEIN:', '').strip().replace('g', ''))
                except ValueError:
                    meal_data['protein_g'] = None
            elif line.startswith('CARBS:'):
                try:
                    meal_data['carbs_g'] = int(line.replace('CARBS:', '').strip().replace('g', ''))
                except ValueError:
                    meal_data['carbs_g'] = None
            elif line.startswith('FATS:'):
                try:
                    meal_data['fat_g'] = int(line.replace('FATS:', '').strip().replace('g', ''))
                except ValueError:
                    meal_data['fat_g'] = None
            elif line.startswith('WHY IT FITS:'):
                meal_data['why_it_fits'] = line.replace('WHY IT FITS:', '').strip()
        
        # Fallback values
        if not meal_data['name']:
            meal_data['name'] = "Healthy Restaurant Meal"
        if not meal_data['description']:
            meal_data['description'] = "A nutritious meal from a local restaurant"
        
        return meal_data
    
    def format_meal_suggestion_message(self, meal_data: Dict[str, Any]) -> str:
        """Format meal suggestion into a user-friendly message.
        
        Args:
            meal_data: Meal suggestion data
            
        Returns:
            Formatted message string
        """
        message = f"""🍽️ **Restaurant Meal Suggestion**

**{meal_data['name']}**
{meal_data['description']}

📊 **Nutritional Information:**
• Calories: {meal_data.get('calories', 'N/A')} kcal
• Protein: {meal_data.get('protein_g', 'N/A')}g
• Carbs: {meal_data.get('carbs_g', 'N/A')}g
• Fats: {meal_data.get('fat_g', 'N/A')}g

✅ **Why this meal:** {meal_data.get('why_it_fits', 'It aligns with your nutritional goals')}

🛵 **Ready to Order?**

Click here to view your personalized meal page and choose your delivery platform:
👉 {meal_data.get('order_url', '#')}

You'll be able to order from:
• Uber Eats
• PickMe Food
• WhatsApp

Would you like to order this meal, or would you prefer a different suggestion?
"""
        return message
