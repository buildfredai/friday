"""
Adaptive Study + Class Notification System
Main entry point and system loop
"""

import os
import sys
import time
import logging
from datetime import datetime

from storage import StorageManager
from notifier import TelegramNotifier
from scheduler import ClassScheduler
from engine import StudyEngine
from utils import get_today_date_str
from config import (
    CHECK_INTERVAL_SECONDS, DAILY_TARGET_NOTIFICATION_HOUR,
    DAILY_TARGET_NOTIFICATION_MINUTE, LOG_FORMAT, LOG_LEVEL
)

# Configure logging
logging.basicConfig(
    level=LOG_LEVEL,
    format=LOG_FORMAT,
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('adaptive_study_system.log')
    ]
)

logger = logging.getLogger(__name__)


class AdaptiveStudySystem:
    """Main system controller"""
    
    def __init__(self):
        """Initialize all system components"""
        logger.info("Initializing Adaptive Study System...")
        
        # Initialize components
        self.storage = StorageManager()
        self.notifier = TelegramNotifier()
        self.scheduler = ClassScheduler(self.storage, self.notifier)
        self.engine = StudyEngine(self.storage, self.scheduler)
        
        # Track last daily notification date
        self.last_notification_date = None
        
        logger.info("System initialized successfully")
    
    def check_daily_notification(self):
        """
        Check if daily study target notification should be sent.
        Sends once per day at configured time.
        """
        now = datetime.now()
        current_date = get_today_date_str()
        
        # Get last notification date from config
        config = self.storage.get_config()
        last_notified = config.get("last_daily_notification")
        
        # Check if it's time to send daily notification
        if (now.hour == DAILY_TARGET_NOTIFICATION_HOUR and 
            now.minute == DAILY_TARGET_NOTIFICATION_MINUTE):
            
            # Only send if we haven't already sent today
            if last_notified != current_date:
                self.send_daily_target_notification()
                self.storage.update_config({"last_daily_notification": current_date})
                logger.info("Sent daily target notification")
    
    def send_daily_target_notification(self):
        """Calculate and send daily study target"""
        target, explanation = self.engine.calculate_daily_target()
        
        # Send notification
        self.notifier.send_daily_target(target, explanation)
        
        # Check if adjustment alert needed
        should_alert, alert_message = self.engine.should_send_adjustment_alert()
        if should_alert:
            self.notifier.send_adjustment_alert(alert_message)
    
    def check_class_reminders(self):
        """Check and send class reminders"""
        self.scheduler.check_and_send_reminders()
    
    def clear_old_notifications(self):
        """
        Clear notification tracking at start of new day.
        This ensures reminders can be sent again for recurring classes.
        """
        now = datetime.now()
        
        # Clear at midnight
        if now.hour == 0 and now.minute == 0:
            self.storage.clear_daily_notifications()
            logger.info("Cleared daily notification tracking")
    
    def check_week_reset(self):
        """
        Check if a new week has started and reset tracking.
        Resets on Monday at midnight.
        """
        now = datetime.now()
        
        # Check if it's Monday at midnight
        if now.weekday() == 0 and now.hour == 0 and now.minute == 0:
            config = self.storage.get_config()
            week_start = config.get("week_start_date")
            current_date = get_today_date_str()
            
            # Only reset if we haven't already reset this week
            if week_start != current_date:
                self.storage.reset_week()
                logger.info("New week started - reset tracking data")
    
    def run_system_checks(self):
        """
        Run all system checks.
        Called every minute by the main loop.
        """
        try:
            # Check for week reset
            self.check_week_reset()
            
            # Clear old notification tracking
            self.clear_old_notifications()
            
            # Check and send class reminders
            self.check_class_reminders()
            
            # Check if daily notification should be sent
            self.check_daily_notification()
            
        except Exception as e:
            logger.error(f"Error in system checks: {e}", exc_info=True)
    
    def run(self):
        """
        Main system loop.
        Runs continuously, checking every minute.
        """
        logger.info("Starting main system loop...")
        logger.info(f"Check interval: {CHECK_INTERVAL_SECONDS} seconds")
        
        # Test Telegram connection on startup
        if self.notifier.enabled:
            logger.info("Testing Telegram connection...")
            if self.notifier.test_connection():
                logger.info("Telegram connection successful")
            else:
                logger.warning("Telegram connection test failed")
        
        try:
            while True:
                # Run system checks
                self.run_system_checks()
                
                # Wait before next check
                time.sleep(CHECK_INTERVAL_SECONDS)
                
        except KeyboardInterrupt:
            logger.info("System stopped by user")
        except Exception as e:
            logger.error(f"Fatal error in main loop: {e}", exc_info=True)
            raise


def main():
    """Main entry point"""
    try:
        # Display startup banner
        print("=" * 60)
        print("  Adaptive Study + Class Notification System")
        print("=" * 60)
        print()
        
        # Check environment variables
        if not os.getenv('TELEGRAM_BOT_TOKEN') or not os.getenv('TELEGRAM_CHAT_ID'):
            print("WARNING: Telegram credentials not found!")
            print("Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID environment variables")
            print("The system will run but notifications will only be logged.")
            print()
        
        # Initialize and run system
        system = AdaptiveStudySystem()
        system.run()
        
    except Exception as e:
        logger.error(f"Failed to start system: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
