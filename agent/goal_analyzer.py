"""Goal analysis module.

Extracts and validates user goals from natural language input using LLM.
"""

from typing import Optional
import re
import json

from agent.schemas import UserGoal


class GoalAnalyzer:
    """Analyzes user input to extract meal planning goals using LLM-based intent extraction."""
    
    def __init__(self, llm_client=None):
        """Initialize the goal analyzer.
        
        Args:
            llm_client: Optional LLM client for intent extraction
        """
        self.llm_client = llm_client
    
    async def extract_goal(self, user_input: str) -> Optional[UserGoal]:
        """Extract user goal from natural language input using LLM.
        
        Args:
            user_input: User's message
            
        Returns:
            Detected UserGoal or None if no clear goal found
        """
        if not self.llm_client:
            # Fallback to keyword-based extraction if no LLM client
            return self._extract_goal_keywords(user_input)
        
        try:
            prompt = f"""Analyze this user message and identify their meal planning goal.

User message: "{user_input}"

Available goals:
- weight_loss: User wants to lose weight, slim down, reduce body fat
- muscle_gain: User wants to build muscle, gain mass, bulk up, get stronger
- health: User wants general health, wellness, balanced nutrition
- sports: User is an athlete, training for competition, needs performance nutrition
- lifestyle: User wants sustainable eating, maintenance, balanced lifestyle

Respond with ONLY the goal identifier (e.g., "weight_loss") or "none" if no clear goal is mentioned.
Do not explain, just provide the goal identifier."""

            response = await self.llm_client.generate(
                prompt=prompt,
                temperature=0.1,  # Low temperature for consistent extraction
                max_tokens=20
            )
            
            # Parse response
            goal_str = response.strip().lower().replace('"', '').replace("'", "")
            
            # Map to UserGoal enum
            goal_mapping = {
                "weight_loss": UserGoal.WEIGHT_LOSS,
                "muscle_gain": UserGoal.MUSCLE_GAIN,
                "health": UserGoal.HEALTH,
                "sports": UserGoal.SPORTS,
                "lifestyle": UserGoal.LIFESTYLE,
            }
            
            return goal_mapping.get(goal_str)
            
        except Exception as e:
            print(f"LLM goal extraction failed: {e}, falling back to keywords")
            return self._extract_goal_keywords(user_input)
    
    def _extract_goal_keywords(self, user_input: str) -> Optional[UserGoal]:
        """Fallback keyword-based goal extraction.
        
        Args:
            user_input: User's message
            
        Returns:
            Detected UserGoal or None if no clear goal found
        """
        goal_keywords = {
            UserGoal.WEIGHT_LOSS: ["lose weight", "weight loss", "slim down", "fat loss", "diet"],
            UserGoal.MUSCLE_GAIN: ["muscle gain", "build muscle", "bulk up", "gain muscle"],
            UserGoal.HEALTH: ["healthy", "health", "wellness", "balanced"],
            UserGoal.SPORTS: ["sports", "athletic", "performance", "training", "athlete"],
            UserGoal.LIFESTYLE: ["lifestyle", "maintain", "sustainable"],
        }
        
        user_input_lower = user_input.lower()
        
        for goal, keywords in goal_keywords.items():
            if any(keyword in user_input_lower for keyword in keywords):
                return goal
        
        return None
    
    async def extract_calorie_target(self, user_input: str) -> Optional[int]:
        """Extract calorie target from user input using LLM.
        
        Args:
            user_input: User's message
            
        Returns:
            Calorie target if found, None otherwise
        """
        if not self.llm_client:
            return self._extract_calorie_regex(user_input)
        
        try:
            prompt = f"""Extract the daily calorie target from this message.

User message: "{user_input}"

If a calorie target is mentioned (like "2000 calories", "1500 kcal"), respond with ONLY the number.
If no calorie target is mentioned, respond with "none".
Examples:
- "I want 2000 calories per day" -> 2000
- "around 1500 kcal" -> 1500
- "help me lose weight" -> none

Response (number only or "none"):]"""

            response = await self.llm_client.generate(
                prompt=prompt,
                temperature=0.1,
                max_tokens=10
            )
            
            # Parse response
            text = response.strip().lower()
            if text == "none" or not text.isdigit():
                return self._extract_calorie_regex(user_input)
            
            calories = int(text)
            if 1000 <= calories <= 4000:
                return calories
                
        except Exception:
            pass
        
        return self._extract_calorie_regex(user_input)
    
    def _extract_calorie_regex(self, user_input: str) -> Optional[int]:
        """Fallback regex-based calorie extraction."""
        calorie_patterns = [
            r'(\d{3,4})\s*(?:calories|cals|kcal)',
            r'(\d{3,4})\s*cal\b',
        ]
        
        for pattern in calorie_patterns:
            match = re.search(pattern, user_input, re.IGNORECASE)
            if match:
                calories = int(match.group(1))
                if 1000 <= calories <= 4000:
                    return calories
        
        return None
    
    def extract_plan_duration(self, user_input: str) -> Optional[int]:
        """Extract plan duration in days from user input.
        
        Args:
            user_input: User's message
            
        Returns:
            Number of days if found, None otherwise
        """
        # Look for patterns like "3 days", "one week", "2 months"
        duration_patterns = [
            (r'(\d+)\s*days?', 1),  # "3 days"
            (r'one\s+day', 1),
            (r'(\d+)\s*weeks?', 7),  # "2 weeks" -> 14 days
            (r'one\s+week', 7),
            (r'a\s+week', 7),
            (r'(\d+)\s*months?', 30),  # "3 months" -> 90 days
            (r'one\s+month', 30),
            (r'a\s+month', 30),
        ]
        
        for pattern, multiplier in duration_patterns:
            match = re.search(pattern, user_input, re.IGNORECASE)
            if match:
                if match.groups():
                    days = int(match.group(1)) * multiplier
                else:
                    days = multiplier
                
                # Sanity check (1-30 days)
                if 1 <= days <= 30:
                    return days
        
        return None
    
    def extract_dietary_restrictions(self, user_input: str) -> list[str]:
        """Extract dietary restrictions from user input.
        
        Args:
            user_input: User's message
            
        Returns:
            List of detected dietary restrictions
        """
        # Check for "none" or "no" responses
        user_input_lower = user_input.lower().strip()
        if user_input_lower in ["none", "no", "nope", "no preference", "nothing"]:
            return []
        
        restrictions = []
        restriction_keywords = {
            "vegetarian": ["vegetarian", "veggie", "no meat"],
            "vegan": ["vegan", "plant-based", "plant based"],
            "gluten-free": ["gluten-free", "gluten free", "no gluten", "celiac"],
            "dairy-free": ["dairy-free", "dairy free", "no dairy", "lactose"],
            "keto": ["keto", "ketogenic", "low-carb", "low carb"],
            "paleo": ["paleo", "paleolithic"],
            "halal": ["halal"],
            "kosher": ["kosher"],
        }
        
        for restriction, keywords in restriction_keywords.items():
            if any(keyword in user_input_lower for keyword in keywords):
                restrictions.append(restriction)
        
        return restrictions
    
    def extract_preferred_ingredients(self, user_input: str) -> list[str]:
        """Extract preferred ingredients from user input.
        
        Args:
            user_input: User's message
            
        Returns:
            List of preferred ingredients
        """
        user_input_lower = user_input.lower().strip()
        
        # Check for "none" or "no preference" responses
        if user_input_lower in ["none", "no", "nope", "no preference", "nothing", "anything"]:
            return []
        
        # Common ingredients to look for
        ingredients = []
        ingredient_keywords = [
            "chicken", "beef", "pork", "fish", "salmon", "tuna", "shrimp",
            "turkey", "lamb", "tofu", "tempeh",
            "rice", "quinoa", "pasta", "bread", "oats",
            "broccoli", "spinach", "kale", "carrots", "tomatoes",
            "eggs", "cheese", "yogurt", "milk",
            "beans", "lentils", "chickpeas",
            "avocado", "nuts", "almonds", "peanuts",
            "sweet potato", "potato", "vegetables", "fruits"
        ]
        
        for ingredient in ingredient_keywords:
            if ingredient in user_input_lower:
                ingredients.append(ingredient)
        
        return ingredients
    
    def extract_complexity_preference(self, user_input: str) -> Optional[str]:
        """Extract meal complexity preference from user input.
        
        Args:
            user_input: User's message
            
        Returns:
            Complexity level: "simple", "moderate", or "complex"
        """
        user_input_lower = user_input.lower()
        
        # Simple meal indicators
        simple_keywords = [
            "simple", "easy", "quick", "basic", "straightforward",
            "minimal", "uncomplicated", "plain", "easy to make"
        ]
        
        # Complex meal indicators
        complex_keywords = [
            "complex", "fancy", "gourmet", "elaborate", "sophisticated",
            "advanced", "challenging"
        ]
        
        for keyword in simple_keywords:
            if keyword in user_input_lower:
                return "simple"
        
        for keyword in complex_keywords:
            if keyword in user_input_lower:
                return "complex"
        
        return None
    
    def extract_allergies(self, user_input: str) -> list[str]:
        """Extract food allergies from user input.
        
        Args:
            user_input: User's message
            
        Returns:
            List of detected allergies
        """
        allergies = []
        allergy_keywords = {
            "nuts": ["nut allergy", "allergic to nuts", "no nuts", "peanut"],
            "shellfish": ["shellfish", "shrimp", "crab", "lobster"],
            "eggs": ["egg allergy", "allergic to eggs", "no eggs"],
            "soy": ["soy allergy", "allergic to soy", "no soy"],
            "fish": ["fish allergy", "allergic to fish"],
        }
        
        user_input_lower = user_input.lower()
        for allergy, keywords in allergy_keywords.items():
            if any(keyword in user_input_lower for keyword in keywords):
                allergies.append(allergy)
        
        return allergies
    
    async def analyze_message(self, user_input: str) -> dict:
        """Perform comprehensive analysis of user message using LLM.
        
        Args:
            user_input: User's message
            
        Returns:
            Dictionary containing all extracted information
        """
        return {
            "goal": await self.extract_goal(user_input),
            "calorie_target": await self.extract_calorie_target(user_input),
            "plan_duration": self.extract_plan_duration(user_input),
            "dietary_restrictions": self.extract_dietary_restrictions(user_input),
            "allergies": self.extract_allergies(user_input),
            "preferred_ingredients": self.extract_preferred_ingredients(user_input),
            "complexity_preference": self.extract_complexity_preference(user_input),
        }
