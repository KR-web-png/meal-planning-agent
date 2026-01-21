"""Google Calendar integration for meal planning reminders."""

from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any, Optional
from pathlib import Path
import json
import tzlocal

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from loguru import logger

# If modifying these scopes, delete the token.json file
SCOPES = ['https://www.googleapis.com/auth/calendar']


class CalendarService:
    """Google Calendar service for creating meal preparation reminders.
    
    Handles OAuth authentication and calendar event creation.
    """
    
    def __init__(self, credentials_path: str = "credentials.json", token_path: str = "token.json"):
        """Initialize the calendar service.
        
        Args:
            credentials_path: Path to Google OAuth credentials JSON
            token_path: Path to store/load user tokens
        """
        self.credentials_path = credentials_path
        self.token_path = token_path
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google Calendar API using OAuth 2.0."""
        creds = None
        
        # Load existing token if available
        if Path(self.token_path).exists():
            creds = Credentials.from_authorized_user_file(self.token_path, SCOPES)
        
        # If no valid credentials, authenticate
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not Path(self.credentials_path).exists():
                    logger.warning(f"Credentials file not found at {self.credentials_path}")
                    logger.info("Please download OAuth 2.0 credentials from Google Cloud Console")
                    return
                
                # Check if it's a web or desktop app credential
                with open(self.credentials_path, 'r') as f:
                    cred_data = json.load(f)
                
                # Handle both web and installed (desktop) app types
                if 'web' in cred_data:
                    # Web application - use fixed port for reliable callback
                    logger.info("Web application credentials detected")
                    logger.info("Starting OAuth flow on port 8765...")
                    logger.info("Opening browser for authentication...")
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_path, 
                        SCOPES
                    )
                    # Use a fixed port that's less likely to be in use
                    try:
                        creds = flow.run_local_server(
                            port=8765,
                            open_browser=True,
                            authorization_prompt_message='Please visit this URL to authorize: {url}',
                            success_message='✅ Authorization successful! You can close this window and return to the app.',
                        )
                    except OSError as e:
                        if "10048" in str(e):
                            logger.warning("Port 8765 in use, trying 8766...")
                            creds = flow.run_local_server(
                                port=8766,
                                open_browser=True,
                                authorization_prompt_message='Please visit this URL to authorize: {url}',
                                success_message='✅ Authorization successful! You can close this window and return to the app.',
                            )
                        else:
                            raise
                else:
                    # Desktop application
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_path, SCOPES
                    )
                    creds = flow.run_local_server(port=0)
            
            # Save credentials for future use
            with open(self.token_path, 'w') as token:
                token.write(creds.to_json())
        
        self.service = build('calendar', 'v3', credentials=creds)
        logger.info("Successfully authenticated with Google Calendar")
    
    def create_meal_reminder(
        self,
        meal_name: str,
        meal_time: datetime,
        prep_time_minutes: int = 30,
        description: Optional[str] = None,
        ingredients: Optional[List[str]] = None
    ) -> Optional[Dict[str, Any]]:
        """Create a calendar event for meal preparation.
        
        Args:
            meal_name: Name of the meal
            meal_time: When the meal should be ready
            prep_time_minutes: How long before meal_time to send reminder
            description: Additional meal details
            ingredients: List of ingredients needed
            
        Returns:
            Created event details or None if failed
        """
        if not self.service:
            logger.error("Calendar service not authenticated")
            return None
        
        try:
            # Set reminder 2 hours before meal time
            # Keep in local timezone (no UTC conversion)
            reminder_time = meal_time - timedelta(hours=2)
            
            # Build event description
            event_description = description or f"Reminder: {meal_name} at {meal_time.strftime('%I:%M %p')}"
            if ingredients:
                event_description += f"\n\nIngredients needed:\n" + "\n".join(f"- {ing}" for ing in ingredients)
            
            # Get local timezone
            local_tz = tzlocal.get_localzone()
            tz_name = str(local_tz)
            
            # Format as RFC3339 with timezone
            reminder_str = reminder_time.strftime('%Y-%m-%dT%H:%M:%S')
            
            # Create a 30-minute reminder event (not spanning to meal time)
            end_time = reminder_time + timedelta(minutes=30)
            end_str = end_time.strftime('%Y-%m-%dT%H:%M:%S')
            
            # Create event as a reminder notification
            event = {
                'summary': f'🔔 Meal Reminder: {meal_name}',
                'description': event_description,
                'start': {
                    'dateTime': reminder_str,
                    'timeZone': tz_name,
                },
                'end': {
                    'dateTime': end_str,
                    'timeZone': tz_name,
                },
                'reminders': {
                    'useDefault': False,
                    'overrides': [
                        {'method': 'popup', 'minutes': 0},  # Popup at event start
                    ],
                },
                'colorId': '11',  # Red color for visibility
            }
            
            created_event = self.service.events().insert(
                calendarId='primary',
                body=event
            ).execute()
            
            logger.info(f"Created calendar event for {meal_name} (reminder: {reminder_time.strftime('%H:%M')}, meal: {meal_time.strftime('%H:%M')})")
            return created_event
            
        except HttpError as error:
            logger.error(f"Google Calendar API error: {error}")
            return None
        except Exception as error:
            logger.error(f"Failed to create calendar event: {type(error).__name__}: {error}")
            logger.error(f"Meal: {meal_name}, Reminder time: {reminder_str}")
            return None
    
    def create_meal_plan_reminders(
        self,
        meal_plan: Dict[str, Any],
        start_date: datetime,
        default_prep_times: Optional[Dict[str, int]] = None,
        skip_past_meals: bool = False,
        current_time: Optional[datetime] = None
    ) -> List[Dict[str, Any]]:
        """Create calendar reminders for an entire meal plan.
        
        Args:
            meal_plan: Meal plan structure with days and meals
            start_date: Starting date for the meal plan
            default_prep_times: Default prep times by meal type (breakfast, lunch, dinner)
            skip_past_meals: Whether to skip meals that have already passed today
            current_time: Current time (required if skip_past_meals is True)
            
        Returns:
            List of created calendar events
        """
        if not default_prep_times:
            default_prep_times = {
                'breakfast': 20,
                'lunch': 30,
                'dinner': 45,
                'snack': 10
            }
        
        created_events = []
        current_date = start_date
        
        logger.info(f"Starting calendar creation: {len(meal_plan.get('days', []))} days planned")
        logger.info(f"Start date: {start_date}, Skip past: {skip_past_meals}, Current time: {current_time}")
        
        # Iterate through meal plan days
        day_num = 0
        for day_plan in meal_plan.get('days', []):
            day_num += 1
            logger.info(f"Processing day {day_num}: {current_date.strftime('%Y-%m-%d')}")
            
            for meal in day_plan.get('meals', []):
                meal_type = meal.get('type', 'meal').lower()
                meal_name = meal.get('name', 'Meal')
                
                # Determine meal time based on type
                meal_time = self._get_meal_time(current_date, meal_type)
                
                # Get prep time
                prep_time = default_prep_times.get(meal_type, 30)
                
                # Calculate reminder time (2 hours before meal)
                reminder_time = meal_time - timedelta(hours=2)
                
                logger.info(f"  Meal: {meal_name} ({meal_type}) - Reminder: {reminder_time.strftime('%Y-%m-%d %H:%M')}, Meal: {meal_time.strftime('%Y-%m-%d %H:%M')}")
                
                # Skip past meals if requested (check reminder time, not meal time)
                if skip_past_meals and current_time and reminder_time < current_time:
                    logger.info(f"  ⏭️  Skipping - reminder time {reminder_time.strftime('%H:%M')} has passed (current: {current_time.strftime('%H:%M')})")
                    continue
                
                # Extract ingredients if available
                ingredients = meal.get('ingredients', [])
                
                logger.info(f"  📅 Creating calendar event for {meal_name}...")
                
                # Create the event
                event = self.create_meal_reminder(
                    meal_name=meal_name,
                    meal_time=meal_time,
                    prep_time_minutes=prep_time,
                    description=meal.get('description'),
                    ingredients=ingredients
                )
                
                if event:
                    logger.info(f"  ✅ Event created: {event.get('id', 'unknown')}")
                    created_events.append(event)
                else:
                    logger.error(f"  ❌ Failed to create event for {meal_name}")
            
            # Move to next day
            current_date += timedelta(days=1)
        
        logger.info(f"Created {len(created_events)} calendar reminders for meal plan")
        return created_events
    
    def _get_meal_time(self, date: datetime, meal_type: str) -> datetime:
        """Get default meal time based on meal type.
        
        Args:
            date: The date for the meal
            meal_type: Type of meal (breakfast, lunch, dinner, snack)
            
        Returns:
            Datetime for when the meal should be ready
        """
        time_map = {
            'breakfast': (8, 0),   # 8:00 AM
            'lunch': (12, 30),     # 12:30 PM
            'dinner': (19, 0),     # 7:00 PM
            'snack': (15, 0),      # 3:00 PM
        }
        
        hour, minute = time_map.get(meal_type.lower(), (12, 0))
        return date.replace(hour=hour, minute=minute, second=0, microsecond=0)
    
    def delete_event(self, event_id: str) -> bool:
        """Delete a calendar event.
        
        Args:
            event_id: ID of the event to delete
            
        Returns:
            True if successful, False otherwise
        """
        if not self.service:
            logger.error("Calendar service not authenticated")
            return False
        
        try:
            self.service.events().delete(
                calendarId='primary',
                eventId=event_id
            ).execute()
            logger.info(f"Deleted calendar event {event_id}")
            return True
        except HttpError as error:
            logger.error(f"Failed to delete event: {error}")
            return False
