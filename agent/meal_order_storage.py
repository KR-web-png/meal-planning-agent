"""Storage for meal order suggestions with unique IDs."""

import uuid
from typing import Dict, Any, Optional
from datetime import datetime, timedelta


class MealOrderStorage:
    """In-memory storage for meal order suggestions.
    
    Stores meal suggestions with unique IDs for landing page access.
    Each suggestion expires after 24 hours.
    """
    
    def __init__(self):
        """Initialize the storage."""
        self._orders: Dict[str, Dict[str, Any]] = {}
    
    def store_meal(self, meal_data: Dict[str, Any]) -> str:
        """Store a meal suggestion and return unique ID.
        
        Args:
            meal_data: Meal suggestion data including name, description, nutrition, etc.
            
        Returns:
            Unique meal ID for the landing page URL
        """
        # Generate unique ID
        meal_id = str(uuid.uuid4())[:8]  # Short ID like 'a1b2c3d4'
        
        # Add expiry time (24 hours)
        meal_data['created_at'] = datetime.now()
        meal_data['expires_at'] = datetime.now() + timedelta(hours=24)
        meal_data['meal_id'] = meal_id
        
        # Store
        self._orders[meal_id] = meal_data
        
        return meal_id
    
    def get_meal(self, meal_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a meal suggestion by ID.
        
        Args:
            meal_id: Unique meal ID
            
        Returns:
            Meal data if found and not expired, None otherwise
        """
        meal_data = self._orders.get(meal_id)
        
        if not meal_data:
            return None
        
        # Check if expired
        if datetime.now() > meal_data['expires_at']:
            # Remove expired meal
            del self._orders[meal_id]
            return None
        
        return meal_data
    
    def cleanup_expired(self):
        """Remove expired meal suggestions."""
        now = datetime.now()
        expired_ids = [
            meal_id for meal_id, data in self._orders.items()
            if now > data['expires_at']
        ]
        
        for meal_id in expired_ids:
            del self._orders[meal_id]
    
    def get_stats(self) -> Dict[str, int]:
        """Get storage statistics.
        
        Returns:
            Dictionary with storage stats
        """
        self.cleanup_expired()
        return {
            'total_meals': len(self._orders),
            'active_meals': len(self._orders)
        }


# Global instance
meal_order_storage = MealOrderStorage()
