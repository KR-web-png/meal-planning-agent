"""Data schemas for the meal planning agent."""

from enum import Enum
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class UserGoal(str, Enum):
    """Supported user goals for meal planning."""
    WEIGHT_LOSS = "weight_loss"
    MUSCLE_GAIN = "muscle_gain"
    HEALTH = "health"
    SPORTS = "sports"
    LIFESTYLE = "lifestyle"


class UserMessage(BaseModel):
    """Incoming user message."""
    session_id: str = Field(..., description="Unique session identifier")
    message: str = Field(..., description="User's message content")


class AgentResponse(BaseModel):
    """Agent response to user."""
    session_id: str
    message: str
    needs_more_info: bool = Field(
        default=False,
        description="Whether agent needs more information from user"
    )
    meal_plan: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Generated meal plan if available"
    )


class UserPreferences(BaseModel):
    """User preferences collected during conversation."""
    goal: Optional[UserGoal] = None
    dietary_restrictions: List[str] = Field(default_factory=list)
    allergies: List[str] = Field(default_factory=list)
    preferred_ingredients: List[str] = Field(default_factory=list)
    disliked_ingredients: List[str] = Field(default_factory=list)
    meal_count_per_day: int = 3
    plan_duration_days: int = 1
    calorie_target: Optional[int] = None
    additional_context: str = ""
    complexity_preference: Optional[str] = None  # "simple", "moderate", "complex"


class Meal(BaseModel):
    """Single meal in a meal plan."""
    name: str = Field(..., description="Name of the meal")
    recipe: str = Field(..., description="Recipe or preparation instructions")
    reason: str = Field(..., description="Why this meal supports the user's goal")
    calories: Optional[int] = Field(None, description="Estimated calories")
    protein_g: Optional[int] = Field(None, description="Protein in grams")
    carbs_g: Optional[int] = Field(None, description="Carbohydrates in grams")
    fat_g: Optional[int] = Field(None, description="Fat in grams")


class DayMealPlan(BaseModel):
    """Meal plan for a single day."""
    day: str = Field(..., description="Day label (e.g., 'Day 1', 'Monday')")
    meals: List[Meal] = Field(..., description="List of meals for the day")


class MealPlan(BaseModel):
    """Complete multi-day meal plan."""
    days: List[DayMealPlan] = Field(..., description="Meal plans for each day")
    total_days: int = Field(..., description="Total number of days in plan")
    goal: str = Field(..., description="User's primary goal")


class RetrievedDocument(BaseModel):
    """Document retrieved from vector store."""
    content: str = Field(..., description="Document text content")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Document metadata")
    score: float = Field(..., description="Similarity/relevance score")
