"""
Study target calculation engine
"""

from datetime import datetime, timedelta
from typing import Dict, Tuple
import logging

from storage import StorageManager
from scheduler import ClassScheduler
from utils import get_current_weekday, get_days_until_week_end, get_today_date_str
from config import (
    DEFAULT_WEEKLY_TARGET_HOURS, CLASS_LOAD_THRESHOLDS, 
    LOAD_ADJUSTMENTS, WEEKDAYS
)

logger = logging.getLogger(__name__)


class StudyEngine:
    """Calculates adaptive study targets based on multiple factors"""
    
    def __init__(self, storage: StorageManager, scheduler: ClassScheduler):
        """
        Initialize study engine.
        
        Args:
            storage: Storage manager instance
            scheduler: Class scheduler instance
        """
        self.storage = storage
        self.scheduler = scheduler
    
    def _classify_day_load(self, class_hours: float) -> str:
        """
        Classify a day as heavy, moderate, light, or free based on class hours.
        
        Args:
            class_hours: Total class hours for the day
            
        Returns:
            Classification string (heavy/moderate/light/free)
        """
        if class_hours >= CLASS_LOAD_THRESHOLDS['heavy']:
            return 'heavy'
        elif class_hours >= CLASS_LOAD_THRESHOLDS['moderate']:
            return 'moderate'
        elif class_hours >= CLASS_LOAD_THRESHOLDS['light']:
            return 'light'
        else:
            return 'free'
    
    def _get_remaining_days_this_week(self) -> int:
        """
        Calculate remaining days in current week, excluding holidays.
        
        Returns:
            Number of workable days remaining (including today)
        """
        current_weekday = datetime.now().weekday()  # Monday=0, Sunday=6
        days_left = 7 - current_weekday  # Including today
        
        # Get holidays
        config = self.storage.get_config()
        holidays = config.get("holidays", [])
        
        # Count holidays in remaining days
        today = datetime.now().date()
        holiday_count = 0
        
        for i in range(days_left):
            future_date = today + timedelta(days=i)
            date_str = future_date.strftime("%Y-%m-%d")
            if date_str in holidays:
                holiday_count += 1
        
        workable_days = days_left - holiday_count
        return max(workable_days, 0)
    
    def _is_today_holiday(self) -> bool:
        """
        Check if today is marked as a holiday.
        
        Returns:
            True if today is a holiday
        """
        config = self.storage.get_config()
        holidays = config.get("holidays", [])
        today_date = get_today_date_str()
        return today_date in holidays
    
    def calculate_daily_target(self) -> Tuple[float, str]:
        """
        Calculate today's study target based on multiple factors.
        
        Algorithm:
        1. Base calculation: (weekly_target - completed_hours) / remaining_days
        2. Adjust based on class load for today
        3. Handle edge cases (no days left, target met, holiday)
        
        Returns:
            Tuple of (target_hours, explanation_text)
        """
        # Get configuration
        config = self.storage.get_config()
        weekly_target = config.get("weekly_target", DEFAULT_WEEKLY_TARGET_HOURS)
        completed_hours = config.get("completed_hours", 0.0)
        
        # Check if today is a holiday
        if self._is_today_holiday():
            logger.info("Today is marked as holiday - target set to 0")
            return 0.0, "Today is a holiday. No study target."
        
        # Calculate remaining hours
        remaining_hours = weekly_target - completed_hours
        
        # Edge case: Weekly target already met or exceeded
        if remaining_hours <= 0:
            logger.info("Weekly target already met")
            return 0.0, "Weekly target already achieved. Great job!"
        
        # Get remaining workable days
        remaining_days = self._get_remaining_days_this_week()
        
        # Edge case: No remaining days
        if remaining_days == 0:
            logger.warning("No remaining days in week")
            return 0.0, "No remaining days in week. Plan for next week."
        
        # Base calculation
        base_target = remaining_hours / remaining_days
        
        # Get today's class load
        today = get_current_weekday()
        today_date = get_today_date_str()
        class_hours = self.scheduler.get_class_load_for_day(today, today_date)
        
        # Classify day and get adjustment factor
        day_type = self._classify_day_load(class_hours)
        adjustment_factor = LOAD_ADJUSTMENTS[day_type]
        
        # Apply adjustment
        adjusted_target = base_target * adjustment_factor
        
        # Ensure target is reasonable (not negative, not too high)
        adjusted_target = max(0.0, min(adjusted_target, 12.0))
        
        # Build explanation
        explanation = self._build_explanation(
            remaining_hours, remaining_days, class_hours, 
            day_type, base_target, adjusted_target
        )
        
        logger.info(f"Calculated daily target: {adjusted_target:.1f} hours ({day_type} day)")
        
        return adjusted_target, explanation
    
    def _build_explanation(self, remaining_hours: float, remaining_days: int,
                          class_hours: float, day_type: str, 
                          base_target: float, adjusted_target: float) -> str:
        """
        Build human-readable explanation of target calculation.
        
        Args:
            remaining_hours: Hours left to study
            remaining_days: Days left in week
            class_hours: Class hours today
            day_type: Classification of today (heavy/moderate/light/free)
            base_target: Base target before adjustment
            adjusted_target: Final adjusted target
            
        Returns:
            Explanation string
        """
        lines = []
        
        lines.append(f"Remaining: {remaining_hours:.1f} hours over {remaining_days} days")
        lines.append(f"Base target: {base_target:.1f} hours/day")
        
        if class_hours > 0:
            lines.append(f"Today's classes: {class_hours:.1f} hours ({day_type} load)")
        else:
            lines.append(f"No classes today (free day)")
        
        if adjusted_target != base_target:
            change = "increased" if adjusted_target > base_target else "reduced"
            lines.append(f"Target {change} to {adjusted_target:.1f} hours")
        
        return "\n".join(lines)
    
    def get_weekly_progress(self) -> Dict:
        """
        Get current week's study progress.
        
        Returns:
            Dictionary with progress metrics
        """
        config = self.storage.get_config()
        weekly_target = config.get("weekly_target", DEFAULT_WEEKLY_TARGET_HOURS)
        completed_hours = config.get("completed_hours", 0.0)
        
        percentage = (completed_hours / weekly_target * 100) if weekly_target > 0 else 0
        deficit = max(0, weekly_target - completed_hours)
        
        return {
            "target": weekly_target,
            "completed": completed_hours,
            "percentage": percentage,
            "deficit": deficit,
            "remaining_days": self._get_remaining_days_this_week()
        }
    
    def update_completed_hours(self, hours: float):
        """
        Update completed study hours for the week.
        
        Args:
            hours: Total completed hours
        """
        self.storage.update_config({"completed_hours": hours})
        logger.info(f"Updated completed hours to {hours}")
    
    def add_study_hours(self, hours: float):
        """
        Add study hours to the current total.
        
        Args:
            hours: Hours to add
        """
        config = self.storage.get_config()
        current = config.get("completed_hours", 0.0)
        new_total = current + hours
        self.storage.update_config({"completed_hours": new_total})
        logger.info(f"Added {hours} hours. New total: {new_total}")
    
    def should_send_adjustment_alert(self) -> Tuple[bool, str]:
        """
        Determine if an adjustment alert should be sent.
        
        Returns:
            Tuple of (should_send, message)
        """
        progress = self.get_weekly_progress()
        
        # Check if significantly behind schedule
        if progress["remaining_days"] <= 2 and progress["deficit"] > 5:
            message = (
                f"You are behind schedule.\n"
                f"Deficit: {progress['deficit']:.1f} hours\n"
                f"Only {progress['remaining_days']} days remaining.\n"
                f"Consider increasing study time."
            )
            return True, message
        
        # Check if target impossible to reach
        if progress["remaining_days"] > 0:
            required_daily = progress["deficit"] / progress["remaining_days"]
            if required_daily > 10:
                message = (
                    f"Warning: Current deficit requires {required_daily:.1f} hours/day.\n"
                    f"This may not be achievable. Consider revising weekly target."
                )
                return True, message
        
        return False, ""
    
    def get_forecast(self) -> Dict[str, float]:
        """
        Get study target forecast for remaining days.
        
        Returns:
            Dictionary mapping date to predicted target
        """
        remaining_days = self._get_remaining_days_this_week()
        config = self.storage.get_config()
        holidays = config.get("holidays", [])
        
        forecast = {}
        today = datetime.now().date()
        
        for i in range(remaining_days):
            future_date = today + timedelta(days=i)
            date_str = future_date.strftime("%Y-%m-%d")
            day_name = future_date.strftime("%A").lower()
            
            if date_str in holidays:
                forecast[date_str] = 0.0
            else:
                class_hours = self.scheduler.get_class_load_for_day(day_name, date_str)
                day_type = self._classify_day_load(class_hours)
                # This is a simplified forecast, not accounting for cumulative progress
                forecast[date_str] = 4.0 * LOAD_ADJUSTMENTS[day_type]
        
        return forecast
