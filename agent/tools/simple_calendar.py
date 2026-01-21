"""Simple calendar service using Google Calendar API key (read-only operations)."""

from datetime import datetime
from typing import List, Dict, Any, Optional
import httpx
from loguru import logger


class SimpleCalendarService:
    """Simplified Google Calendar service using API key.
    
    Note: API keys provide limited functionality. For full calendar access
    (creating events, reminders), you need OAuth 2.0 credentials.
    This service is for basic read operations only.
    """
    
    def __init__(self, api_key: str):
        """Initialize the simple calendar service.
        
        Args:
            api_key: Google Calendar API key
        """
        self.api_key = api_key
        self.base_url = "https://www.googleapis.com/calendar/v3"
    
    async def check_connection(self) -> bool:
        """Check if API key is valid.
        
        Returns:
            True if API key works, False otherwise
        """
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/users/me/calendarList",
                    params={"key": self.api_key}
                )
                return response.status_code == 200
        except Exception as e:
            logger.error(f"API key validation failed: {e}")
            return False
    
    def get_info(self) -> str:
        """Get information about API key limitations.
        
        Returns:
            Info message about what's possible with API key
        """
        return """
        ℹ️  Using Google Calendar API Key
        
        Current limitations:
        - Cannot create calendar events (requires OAuth 2.0)
        - Cannot set reminders (requires OAuth 2.0)
        - Read-only access to public calendars
        
        To enable full functionality (event creation, reminders):
        1. Follow the OAuth 2.0 setup guide in GOOGLE_CALENDAR_SETUP.md
        2. Download credentials.json from Google Cloud Console
        3. Set GOOGLE_CALENDAR_ENABLED=true in your config
        """
