"""
Adaptive Study + Class Notification System
Main entry point with Telegram Bot integration
"""

import os
import sys
import time
import logging
from datetime import datetime
import requests

from storage import StorageManager
from notifier import TelegramNotifier
from scheduler import ClassScheduler
from engine import StudyEngine
from bot_handler import TelegramBotHandler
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
    """Main system controller with bot integration"""
    
    def __init__(self):
        """Initialize all system components"""
        logger.info("Initializing Adaptive Study System with Bot...")
        
        # Initialize components
        self.storage = StorageManager()
        self.notifier = TelegramNotifier()
        self.scheduler = ClassScheduler(self.storage, self.notifier)
        self.engine = StudyEngine(self.storage, self.scheduler)
        self.bot_handler = TelegramBotHandler(
            self.storage, self.scheduler, self.engine, self.notifier
        )
        
        # Track last processed update
        self.last_update_id = 0
        
        logger.info("System initialized successfully")
    
    def get_bot_updates(self):
        """
        Poll Telegram for new messages.
        Uses long polling to get updates efficiently.
        """
        if not self.notifier.enabled:
            return []
        
        try:
            url = f"https://api.telegram.org/bot{self.notifier.token}/getUpdates"
            params = {
                'offset': self.last_update_id + 1,
                'timeout': 30,  # Long polling timeout
                'allowed_updates': ['message']
            }
            
            response = requests.get(url, params=params, timeout=35)
            
            if response.status_code == 200:
                data = response.json()
                if data['ok']:
                    return data['result']
            else:
                logger.error(f"Failed to get updates: {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error getting updates: {e}")
        except Exception as e:
            logger.error(f"Error getting updates: {e}")
        
        return []
    
    def process_bot_updates(self):
        """Process incoming bot messages and respond"""
        updates = self.get_bot_updates()
        
        for update in updates:
            try:
                # Update last_update_id
                self.last_update_id = update['update_id']
                
                # Get message
                if 'message' not in update:
                    continue
                
                message = update['message']
                
                # Only process text messages
                if 'text' not in message:
                    continue
                
                text = message['text']
                chat_id = str(message['chat']['id'])
                
                # Only respond to authorized chat
                if chat_id != self.notifier.chat_id:
                    logger.warning(f"Unauthorized chat attempt: {chat_id}")
                    continue
                
                logger.info(f"Received command: {text}")
                
                # Process command
                response = self.bot_handler.process_command(text)
                
                if response:
                    # Send response
                    self.notifier.send_message(response)
                    logger.info("Response sent")
                
            except Exception as e:
                logger.error(f"Error processing update: {e}", exc_info=True)
    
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
                
                # Send notification about week reset
                self.notifier.send_message(
                    "<b>New Week Started</b>\n\n"
                    "Weekly tracking has been reset.\n"
                    "Completed hours: 0\n\n"
                    "Use /target to see today's goal!"
                )
    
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
        
        # Send startup notification
        if self.notifier.enabled:
            logger.info("Sending startup notification...")
            startup_msg = (
                "<b>System Started</b>\n\n"
                "Adaptive Study System is now running!\n\n"
                "Use /help to see all commands\n"
                "Use /status to check your progress"
            )
            self.notifier.send_message(startup_msg)
        
        last_check_time = 0
        
        try:
            while True:
                current_time = time.time()
                
                # Process bot updates (always, with short delay)
                try:
                    self.process_bot_updates()
                except Exception as e:
                    logger.error(f"Error processing bot updates: {e}", exc_info=True)
                
                # Run system checks once per minute
                if current_time - last_check_time >= CHECK_INTERVAL_SECONDS:
                    self.run_system_checks()
                    last_check_time = current_time
                
                # Small delay to prevent CPU spinning
                time.sleep(1)
                
        except KeyboardInterrupt:
            logger.info("System stopped by user")
            if self.notifier.enabled:
                self.notifier.send_message("System stopped")
        except Exception as e:
            logger.error(f"Fatal error in main loop: {e}", exc_info=True)
            if self.notifier.enabled:
                self.notifier.send_message(f"System error: {str(e)}")
            raise


def main():
    """Main entry point"""
    try:
        # Display startup banner
        print("=" * 60)
        print("  Adaptive Study + Class Notification System")
        print("  Bot-Controlled Version")
        print("=" * 60)
        print()
        
        # Check environment variables
        if not os.getenv('TELEGRAM_BOT_TOKEN') or not os.getenv('TELEGRAM_CHAT_ID'):
            print("ERROR: Telegram credentials not found!")
            print("Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID environment variables")
            print()
            print("The system cannot run without Telegram configuration.")
            sys.exit(1)
        
        print("Telegram credentials found")
        print("Bot will handle all interactions via Telegram commands")
        print()
        print("Send /help to your bot to see available commands")
        print()
        
        # Initialize and run system
        system = AdaptiveStudySystem()
        system.run()
        
    except Exception as e:
        logger.error(f"Failed to start system: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()