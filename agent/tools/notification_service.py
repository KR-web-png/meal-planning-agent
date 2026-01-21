"""Notification service for meal preparation reminders."""

from datetime import datetime
from typing import Dict, Any, Optional, Callable
from enum import Enum
import asyncio

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.date import DateTrigger
from loguru import logger


class NotificationType(Enum):
    """Types of notifications supported."""
    EMAIL = "email"
    BROWSER = "browser"
    CONSOLE = "console"  # For testing/development


class NotificationService:
    """Service for scheduling and sending meal preparation notifications.
    
    Uses APScheduler to trigger notifications at the right time.
    """
    
    def __init__(self):
        """Initialize the notification service."""
        self.scheduler = AsyncIOScheduler()
        self.notification_handlers = {
            NotificationType.CONSOLE: self._console_notification,
            # Can add EMAIL and BROWSER handlers later
        }
        self.scheduled_notifications = {}
    
    def start(self):
        """Start the scheduler."""
        if not self.scheduler.running:
            self.scheduler.start()
            logger.info("Notification scheduler started")
    
    def stop(self):
        """Stop the scheduler."""
        if self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("Notification scheduler stopped")
    
    async def schedule_meal_reminder(
        self,
        meal_name: str,
        reminder_time: datetime,
        meal_time: datetime,
        notification_type: NotificationType = NotificationType.CONSOLE,
        **extra_data
    ) -> str:
        """Schedule a meal preparation reminder.
        
        Args:
            meal_name: Name of the meal
            reminder_time: When to send the notification
            meal_time: When the meal should be ready
            notification_type: Type of notification to send
            **extra_data: Additional data to include in notification
            
        Returns:
            Job ID for the scheduled notification
        """
        handler = self.notification_handlers.get(notification_type, self._console_notification)
        
        # Calculate time until meal
        time_until_meal = (meal_time - reminder_time).total_seconds() / 60
        
        notification_data = {
            'meal_name': meal_name,
            'reminder_time': reminder_time,
            'meal_time': meal_time,
            'minutes_until_meal': int(time_until_meal),
            **extra_data
        }
        
        # Schedule the notification
        job = self.scheduler.add_job(
            handler,
            trigger=DateTrigger(run_date=reminder_time),
            args=[notification_data],
            id=f"meal_{meal_name}_{reminder_time.timestamp()}",
            replace_existing=True
        )
        
        self.scheduled_notifications[job.id] = notification_data
        logger.info(f"Scheduled reminder for {meal_name} at {reminder_time}")
        
        return job.id
    
    async def schedule_meal_plan_reminders(
        self,
        meal_plan: Dict[str, Any],
        start_date: datetime,
        default_prep_times: Optional[Dict[str, int]] = None,
        notification_type: NotificationType = NotificationType.CONSOLE
    ) -> Dict[str, list]:
        """Schedule notifications for an entire meal plan.
        
        Args:
            meal_plan: Meal plan structure
            start_date: Starting date for the meal plan
            default_prep_times: Default prep times by meal type
            notification_type: Type of notifications to send
            
        Returns:
            Dictionary with scheduled job IDs
        """
        if not default_prep_times:
            default_prep_times = {
                'breakfast': 20,
                'lunch': 30,
                'dinner': 45,
                'snack': 10
            }
        
        from datetime import timedelta
        
        scheduled_jobs = []
        current_date = start_date
        
        for day_plan in meal_plan.get('days', []):
            for meal in day_plan.get('meals', []):
                meal_type = meal.get('type', 'meal').lower()
                meal_name = meal.get('name', 'Meal')
                
                # Get meal time
                meal_time = self._get_meal_time(current_date, meal_type)
                prep_time = default_prep_times.get(meal_type, 30)
                reminder_time = meal_time - timedelta(minutes=prep_time)
                
                # Only schedule if in the future
                if reminder_time > datetime.now():
                    job_id = await self.schedule_meal_reminder(
                        meal_name=meal_name,
                        reminder_time=reminder_time,
                        meal_time=meal_time,
                        notification_type=notification_type,
                        ingredients=meal.get('ingredients', []),
                        description=meal.get('description', '')
                    )
                    scheduled_jobs.append(job_id)
            
            current_date += timedelta(days=1)
        
        logger.info(f"Scheduled {len(scheduled_jobs)} meal reminders")
        return {'job_ids': scheduled_jobs, 'count': len(scheduled_jobs)}
    
    def cancel_notification(self, job_id: str) -> bool:
        """Cancel a scheduled notification.
        
        Args:
            job_id: ID of the job to cancel
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.scheduler.remove_job(job_id)
            if job_id in self.scheduled_notifications:
                del self.scheduled_notifications[job_id]
            logger.info(f"Cancelled notification {job_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to cancel notification {job_id}: {e}")
            return False
    
    def get_scheduled_notifications(self) -> Dict[str, Any]:
        """Get all scheduled notifications.
        
        Returns:
            Dictionary of scheduled notifications
        """
        return self.scheduled_notifications.copy()
    
    async def _console_notification(self, data: Dict[str, Any]):
        """Send a console notification (for testing/development).
        
        Args:
            data: Notification data
        """
        meal_name = data.get('meal_name')
        minutes_until = data.get('minutes_until_meal', 0)
        ingredients = data.get('ingredients', [])
        
        logger.info("=" * 60)
        logger.info("🔔 MEAL PREPARATION REMINDER 🔔")
        logger.info("=" * 60)
        logger.info(f"Meal: {meal_name}")
        logger.info(f"Time to prepare: {minutes_until} minutes until meal time")
        
        if ingredients:
            logger.info("\nIngredients needed:")
            for ing in ingredients:
                logger.info(f"  - {ing}")
        
        logger.info("=" * 60)
    
    def _get_meal_time(self, date: datetime, meal_type: str) -> datetime:
        """Get default meal time based on meal type."""
        time_map = {
            'breakfast': (8, 0),
            'lunch': (12, 30),
            'dinner': (19, 0),
            'snack': (15, 0),
        }
        
        hour, minute = time_map.get(meal_type.lower(), (12, 0))
        return date.replace(hour=hour, minute=minute, second=0, microsecond=0)
    
    # Placeholder for future email notifications
    async def _email_notification(self, data: Dict[str, Any]):
        """Send an email notification (to be implemented).
        
        Args:
            data: Notification data
        """
        logger.warning("Email notifications not yet implemented")
        # TODO: Implement email sending using SMTP
    
    # Placeholder for future browser notifications
    async def _browser_notification(self, data: Dict[str, Any]):
        """Send a browser notification (to be implemented).
        
        Args:
            data: Notification data
        """
        logger.warning("Browser notifications not yet implemented")
        # TODO: Implement using WebSockets or Server-Sent Events
