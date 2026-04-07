"""
Utility functions for the Adaptive Study System
"""

from datetime import datetime, timedelta
from typing import Optional
import logging

logger = logging.getLogger(__name__)


def parse_time(time_str: str) -> Optional[datetime.time]:
    """
    Parse time string in HH:MM format.
    
    Args:
        time_str: Time string in "HH:MM" format
        
    Returns:
        datetime.time object or None if invalid
    """
    try:
        return datetime.strptime(time_str, "%H:%M").time()
    except ValueError:
        logger.error(f"Invalid time format: {time_str}. Expected HH:MM")
        return None


def time_to_minutes(time_obj: datetime.time) -> int:
    """
    Convert time object to minutes since midnight.
    
    Args:
        time_obj: datetime.time object
        
    Returns:
        Total minutes since midnight
    """
    return time_obj.hour * 60 + time_obj.minute


def get_current_weekday() -> str:
    """
    Get current day of week as lowercase string.
    
    Returns:
        Day name (e.g., 'monday', 'tuesday')
    """
    return datetime.now().strftime('%A').lower()


def get_days_until_week_end() -> int:
    """
    Calculate remaining days until end of current week (Sunday).
    
    Returns:
        Number of days remaining in week (including today)
    """
    current_weekday = datetime.now().weekday()  # Monday=0, Sunday=6
    days_remaining = 7 - current_weekday
    return days_remaining


def calculate_class_duration(start_time: str, end_time: str) -> float:
    """
    Calculate duration of a class in hours.
    
    Args:
        start_time: Start time in "HH:MM" format
        end_time: End time in "HH:MM" format
        
    Returns:
        Duration in hours (float)
    """
    start = parse_time(start_time)
    end = parse_time(end_time)
    
    if not start or not end:
        return 0.0
    
    start_minutes = time_to_minutes(start)
    end_minutes = time_to_minutes(end)
    
    duration_minutes = end_minutes - start_minutes
    
    # Handle edge case where class goes past midnight
    if duration_minutes < 0:
        duration_minutes += 24 * 60
    
    return duration_minutes / 60.0


def is_time_in_range(current_time: datetime.time, target_time: datetime.time, 
                     advance_minutes: int) -> bool:
    """
    Check if current time is within advance_minutes before target time.
    
    Args:
        current_time: Current time
        target_time: Target time to check against
        advance_minutes: Minutes before target to trigger
        
    Returns:
        True if within notification window
    """
    current_minutes = time_to_minutes(current_time)
    target_minutes = time_to_minutes(target_time)
    
    # Calculate the notification window
    notify_start = target_minutes - advance_minutes
    notify_end = target_minutes
    
    # Check if current time is within the window
    return notify_start <= current_minutes < notify_end


def format_hours(hours: float) -> str:
    """
    Format hours as human-readable string.
    
    Args:
        hours: Hours as float
        
    Returns:
        Formatted string (e.g., "2.5 hours", "1 hour")
    """
    if hours == 1.0:
        return "1 hour"
    elif hours < 1.0:
        minutes = int(hours * 60)
        return f"{minutes} minutes"
    else:
        return f"{hours:.1f} hours"


def get_week_start_date() -> datetime:
    """
    Get the start date of the current week (Monday).
    
    Returns:
        datetime object for Monday of current week
    """
    today = datetime.now()
    monday = today - timedelta(days=today.weekday())
    return monday.replace(hour=0, minute=0, second=0, microsecond=0)


def is_today(date_str: str) -> bool:
    """
    Check if a date string (YYYY-MM-DD) is today.
    
    Args:
        date_str: Date in "YYYY-MM-DD" format
        
    Returns:
        True if date is today
    """
    try:
        date = datetime.strptime(date_str, "%Y-%m-%d").date()
        return date == datetime.now().date()
    except ValueError:
        return False


def get_today_date_str() -> str:
    """
    Get today's date as YYYY-MM-DD string.
    
    Returns:
        Date string
    """
    return datetime.now().strftime("%Y-%m-%d")
