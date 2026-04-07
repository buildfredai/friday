"""
Class scheduler and reminder system
"""

from datetime import datetime
from typing import List, Dict, Optional
import logging

from storage import StorageManager
from notifier import TelegramNotifier
from utils import (
    parse_time, time_to_minutes, get_current_weekday,
    is_time_in_range, calculate_class_duration, get_today_date_str
)
from config import NOTIFICATION_ADVANCE_MINUTES

logger = logging.getLogger(__name__)


class ClassScheduler:
    """Manages class schedule and sends reminders"""
    
    def __init__(self, storage: StorageManager, notifier: TelegramNotifier):
        """
        Initialize class scheduler.
        
        Args:
            storage: Storage manager instance
            notifier: Telegram notifier instance
        """
        self.storage = storage
        self.notifier = notifier
    
    def get_today_classes(self) -> List[Dict]:
        """
        Get all classes scheduled for today.
        
        Returns:
            List of class dictionaries with applied overrides
        """
        today = get_current_weekday()
        today_date = get_today_date_str()
        
        # Get base schedule
        all_classes = self.storage.get_schedule()
        today_classes = [c for c in all_classes if c["day"] == today]
        
        # Get overrides
        overrides = self.storage.get_overrides()
        cancelled = overrides.get("cancelled", [])
        modified = overrides.get("modified", [])
        
        # Apply cancellations
        active_classes = []
        for cls in today_classes:
            is_cancelled = any(
                c["date"] == today_date and 
                c["subject"] == cls["subject"] and 
                c["start_time"] == cls["start_time"]
                for c in cancelled
            )
            
            if not is_cancelled:
                active_classes.append(cls)
        
        # Apply modifications
        final_classes = []
        for cls in active_classes:
            # Check if this class has a time modification
            modification = next(
                (m for m in modified 
                 if m["date"] == today_date and 
                 m["subject"] == cls["subject"] and 
                 m["original_start"] == cls["start_time"]),
                None
            )
            
            if modification:
                # Use modified time
                modified_class = cls.copy()
                modified_class["start_time"] = modification["new_start"]
                modified_class["end_time"] = modification["new_end"]
                final_classes.append(modified_class)
            else:
                final_classes.append(cls)
        
        return final_classes
    
    def get_class_load_for_day(self, day: str, date: Optional[str] = None) -> float:
        """
        Calculate total class hours for a specific day.
        
        Args:
            day: Day of week (monday-sunday)
            date: Optional specific date for override checking
            
        Returns:
            Total class hours for the day
        """
        # Get base schedule for the day
        all_classes = self.storage.get_schedule()
        day_classes = [c for c in all_classes if c["day"] == day.lower()]
        
        # If date provided, apply overrides
        if date:
            overrides = self.storage.get_overrides()
            cancelled = overrides.get("cancelled", [])
            modified = overrides.get("modified", [])
            
            # Filter out cancelled classes
            day_classes = [
                c for c in day_classes
                if not any(
                    cancel["date"] == date and 
                    cancel["subject"] == c["subject"] and 
                    cancel["start_time"] == c["start_time"]
                    for cancel in cancelled
                )
            ]
            
            # Apply time modifications
            for i, cls in enumerate(day_classes):
                modification = next(
                    (m for m in modified 
                     if m["date"] == date and 
                     m["subject"] == cls["subject"] and 
                     m["original_start"] == cls["start_time"]),
                    None
                )
                
                if modification:
                    day_classes[i] = cls.copy()
                    day_classes[i]["start_time"] = modification["new_start"]
                    day_classes[i]["end_time"] = modification["new_end"]
        
        # Calculate total duration
        total_hours = sum(
            calculate_class_duration(c["start_time"], c["end_time"])
            for c in day_classes
        )
        
        return total_hours
    
    def check_and_send_reminders(self):
        """
        Check if any class is starting soon and send reminders.
        Should be called every minute.
        """
        today_classes = self.get_today_classes()
        current_time = datetime.now().time()
        today_date = get_today_date_str()
        
        # Get already notified classes
        config = self.storage.get_config()
        notified = config.get("notified_classes", [])
        
        for cls in today_classes:
            start_time = parse_time(cls["start_time"])
            
            if not start_time:
                continue
            
            # Check if we should send reminder
            if is_time_in_range(current_time, start_time, NOTIFICATION_ADVANCE_MINUTES):
                # Create unique key for this class
                class_key = f"{today_date}_{cls['subject']}_{cls['start_time']}"
                
                # Only send if not already notified today
                if class_key not in notified:
                    success = self.notifier.send_class_reminder(
                        cls["subject"],
                        cls["start_time"],
                        NOTIFICATION_ADVANCE_MINUTES
                    )
                    
                    if success:
                        self.storage.mark_class_notified(class_key)
                        logger.info(f"Sent reminder for {cls['subject']} at {cls['start_time']}")
    
    def get_weekly_class_load(self) -> Dict[str, float]:
        """
        Get class load for each day of the week.
        
        Returns:
            Dictionary mapping day names to hours
        """
        from config import WEEKDAYS
        
        load = {}
        for day in WEEKDAYS:
            load[day] = self.get_class_load_for_day(day)
        
        return load
    
    def validate_class_time(self, day: str, start_time: str, end_time: str) -> bool:
        """
        Validate that a new class doesn't overlap with existing classes.
        
        Args:
            day: Day of week
            subject: Subject name
            start_time: Start time in HH:MM
            end_time: End time in HH:MM
            
        Returns:
            True if no overlap, False if overlap detected
        """
        start = parse_time(start_time)
        end = parse_time(end_time)
        
        if not start or not end:
            logger.error("Invalid time format")
            return False
        
        start_minutes = time_to_minutes(start)
        end_minutes = time_to_minutes(end)
        
        if start_minutes >= end_minutes:
            logger.error("Start time must be before end time")
            return False
        
        # Check for overlaps with existing classes
        existing_classes = self.storage.get_schedule()
        day_classes = [c for c in existing_classes if c["day"] == day.lower()]
        
        for cls in day_classes:
            existing_start = time_to_minutes(parse_time(cls["start_time"]))
            existing_end = time_to_minutes(parse_time(cls["end_time"]))
            
            # Check for overlap
            if not (end_minutes <= existing_start or start_minutes >= existing_end):
                logger.error(f"Overlap detected with {cls['subject']} ({cls['start_time']}-{cls['end_time']})")
                return False
        
        return True
