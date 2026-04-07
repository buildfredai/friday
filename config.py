"""
Configuration constants for the Adaptive Study System
"""

# Time settings
NOTIFICATION_ADVANCE_MINUTES = 10  # Minutes before class to send reminder
DAILY_TARGET_NOTIFICATION_HOUR = 6  # Hour to send daily study target (24-hour format)
DAILY_TARGET_NOTIFICATION_MINUTE = 0

# Study settings
DEFAULT_WEEKLY_TARGET_HOURS = 28  # Default weekly study target
DAYS_IN_WEEK = 7

# Class load adjustment factors
CLASS_LOAD_THRESHOLDS = {
    'heavy': 6,    # Hours of class in a day considered heavy
    'moderate': 4,  # Hours of class considered moderate
    'light': 2      # Hours of class considered light
}

# Adjustment multipliers for study target based on class load
LOAD_ADJUSTMENTS = {
    'heavy': 0.7,    # Reduce target to 70% on heavy days
    'moderate': 0.9,  # Reduce target to 90% on moderate days
    'light': 1.1,    # Increase target to 110% on light days
    'free': 1.3      # Increase target to 130% on free days
}

# Days of week
WEEKDAYS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']

# Logging settings
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_LEVEL = 'INFO'

# System check interval
CHECK_INTERVAL_SECONDS = 60  # Check every minute
