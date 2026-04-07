"""
Telegram notification handler
"""

import os
import requests
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class TelegramNotifier:
    """Handles sending notifications via Telegram Bot API"""
    
    def __init__(self):
        """Initialize Telegram notifier with credentials from environment"""
        self.token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.chat_id = os.getenv('TELEGRAM_CHAT_ID')
        
        if not self.token or not self.chat_id:
            logger.warning("Telegram credentials not found in environment variables")
            logger.warning("Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID to enable notifications")
            self.enabled = False
        else:
            self.enabled = True
            logger.info("Telegram notifier initialized successfully")
        
        self.api_url = f"https://api.telegram.org/bot{self.token}/sendMessage"
    
    def send_message(self, message: str, disable_notification: bool = False) -> bool:
        """
        Send a message via Telegram.
        
        Args:
            message: Message text to send
            disable_notification: If True, send silently
            
        Returns:
            True if message sent successfully, False otherwise
        """
        if not self.enabled:
            logger.warning("Telegram not enabled. Message not sent:")
            logger.warning(f"  {message}")
            return False
        
        try:
            payload = {
                'chat_id': self.chat_id,
                'text': message,
                'parse_mode': 'HTML',
                'disable_notification': disable_notification
            }
            
            response = requests.post(self.api_url, json=payload, timeout=10)
            
            if response.status_code == 200:
                logger.info("Telegram message sent successfully")
                logger.debug(f"Message: {message[:50]}...")
                return True
            else:
                logger.error(f"Failed to send Telegram message: {response.status_code}")
                logger.error(f"Response: {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error sending Telegram message: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error sending Telegram message: {e}")
            return False
    
    def send_class_reminder(self, subject: str, start_time: str, minutes_before: int) -> bool:
        """
        Send class reminder notification.
        
        Args:
            subject: Subject name
            start_time: Class start time
            minutes_before: Minutes before class
            
        Returns:
            True if sent successfully
        """
        message = (
            f"<b>Class Reminder</b>\n"
            f"Subject: {subject}\n"
            f"Time: {start_time}\n"
            f"Starting in {minutes_before} minutes"
        )
        return self.send_message(message)
    
    def send_daily_target(self, target_hours: float, breakdown: str = "") -> bool:
        """
        Send daily study target notification.
        
        Args:
            target_hours: Target study hours for today
            breakdown: Optional breakdown/explanation
            
        Returns:
            True if sent successfully
        """
        message = (
            f"<b>Daily Study Target</b>\n"
            f"Target: {target_hours:.1f} hours\n"
        )
        
        if breakdown:
            message += f"\n{breakdown}"
        
        return self.send_message(message)
    
    def send_adjustment_alert(self, message_text: str) -> bool:
        """
        Send schedule adjustment alert.
        
        Args:
            message_text: Alert message
            
        Returns:
            True if sent successfully
        """
        message = f"<b>Study Alert</b>\n{message_text}"
        return self.send_message(message)
    
    def send_weekly_summary(self, completed: float, target: float, 
                           deficit: float, percentage: float) -> bool:
        """
        Send weekly study summary.
        
        Args:
            completed: Hours completed
            target: Target hours
            deficit: Deficit hours
            percentage: Completion percentage
            
        Returns:
            True if sent successfully
        """
        status = "On Track" if percentage >= 90 else "Behind Schedule"
        
        message = (
            f"<b>Weekly Summary</b>\n"
            f"Completed: {completed:.1f} / {target:.1f} hours\n"
            f"Percentage: {percentage:.1f}%\n"
            f"Status: {status}\n"
        )
        
        if deficit > 0:
            message += f"Deficit: {deficit:.1f} hours"
        
        return self.send_message(message)
    
    def send_holiday_confirmation(self, date: str) -> bool:
        """
        Send holiday marked confirmation.
        
        Args:
            date: Holiday date
            
        Returns:
            True if sent successfully
        """
        message = f"<b>Holiday Marked</b>\nDate: {date}\nStudy target adjusted for remaining days."
        return self.send_message(message)
    
    def test_connection(self) -> bool:
        """
        Test Telegram connection.
        
        Returns:
            True if connection successful
        """
        if not self.enabled:
            logger.error("Cannot test connection: Telegram not enabled")
            return False
        
        test_message = "Adaptive Study System - Connection Test"
        return self.send_message(test_message)
