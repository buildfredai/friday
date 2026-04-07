"""
Telegram Bot Command Handler
Handles all user interactions via Telegram bot commands
"""

import os
import logging
from datetime import datetime
from typing import Optional

from storage import StorageManager
from scheduler import ClassScheduler
from engine import StudyEngine
from notifier import TelegramNotifier
from utils import get_today_date_str
from config import WEEKDAYS

logger = logging.getLogger(__name__)


class TelegramBotHandler:
    """Handles Telegram bot commands and user interactions"""
    
    def __init__(self, storage: StorageManager, scheduler: ClassScheduler, 
                 engine: StudyEngine, notifier: TelegramNotifier):
        """
        Initialize bot handler.
        
        Args:
            storage: Storage manager instance
            scheduler: Class scheduler instance
            engine: Study engine instance
            notifier: Telegram notifier instance
        """
        self.storage = storage
        self.scheduler = scheduler
        self.engine = engine
        self.notifier = notifier
        
        # Track user state for multi-step commands
        self.user_state = {}
    
    def handle_start(self) -> str:
        """Handle /start command"""
        message = (
            "<b>Welcome to Adaptive Study System</b>\n\n"
            "I'm your intelligent study assistant. I'll help you:\n"
            "- Send class reminders\n"
            "- Calculate daily study targets\n"
            "- Manage your schedule\n"
            "- Track your progress\n\n"
            "Use /help to see all commands"
        )
        return message
    
    def handle_help(self) -> str:
        """Handle /help command"""
        message = (
            "<b>Available Commands</b>\n\n"
            "<b>Schedule Management:</b>\n"
            "/addclass - Add a new class\n"
            "/schedule - View weekly schedule\n"
            "/cancelclass - Cancel specific class\n"
            "/deleteclasss - Remove class permanently\n\n"
            "<b>Holiday Management:</b>\n"
            "/holiday - Mark/unmark holiday\n"
            "/holidays - View all holidays\n\n"
            "<b>Study Tracking:</b>\n"
            "/study - Set completed hours\n"
            "/addhours - Add study hours\n"
            "/target - Today's study target\n"
            "/progress - Weekly progress\n\n"
            "<b>System:</b>\n"
            "/status - System overview\n"
            "/reset - Reset weekly tracking\n"
            "/help - Show this message"
        )
        return message
    
    def handle_status(self) -> str:
        """Handle /status command - show system overview"""
        config = self.storage.get_config()
        progress = self.engine.get_weekly_progress()
        today_classes = self.scheduler.get_today_classes()
        target, _ = self.engine.calculate_daily_target()
        
        message = (
            "<b>System Status</b>\n\n"
            f"<b>Weekly Progress:</b>\n"
            f"Target: {progress['target']:.1f} hours\n"
            f"Completed: {progress['completed']:.1f} hours\n"
            f"Percentage: {progress['percentage']:.1f}%\n"
            f"Remaining: {progress['deficit']:.1f} hours\n\n"
            f"<b>Today's Target:</b> {target:.1f} hours\n\n"
            f"<b>Today's Classes:</b> {len(today_classes)}\n"
        )
        
        if today_classes:
            for cls in today_classes:
                message += f"  {cls['start_time']} - {cls['subject']}\n"
        else:
            message += "  No classes today\n"
        
        holidays = config.get('holidays', [])
        message += f"\n<b>Upcoming Holidays:</b> {len(holidays)}"
        
        return message
    
    def handle_schedule(self) -> str:
        """Handle /schedule command - display weekly schedule"""
        all_classes = self.storage.get_schedule()
        
        if not all_classes:
            return "No classes scheduled yet. Use /addclass to add classes."
        
        message = "<b>Weekly Class Schedule</b>\n\n"
        
        for day in WEEKDAYS:
            day_classes = [c for c in all_classes if c['day'] == day]
            
            if day_classes:
                message += f"<b>{day.capitalize()}</b>\n"
                sorted_classes = sorted(day_classes, key=lambda x: x['start_time'])
                for cls in sorted_classes:
                    duration = self.scheduler.get_class_load_for_day(day, None)
                    message += f"  {cls['start_time']}-{cls['end_time']} {cls['subject']}\n"
                message += "\n"
        
        return message
    
    def handle_addclass(self, args: str = "") -> str:
        """
        Handle /addclass command
        
        Format: /addclass <day> <subject> <start_time> <end_time>
        Example: /addclass monday Math 09:00 11:00
        """
        if not args:
            return (
                "<b>Add New Class</b>\n\n"
                "Usage: /addclass <day> <subject> <start> <end>\n\n"
                "Example:\n"
                "/addclass monday Math 09:00 11:00\n\n"
                "Days: monday, tuesday, wednesday, thursday, friday, saturday, sunday\n"
                "Time format: HH:MM (24-hour)"
            )
        
        parts = args.split(maxsplit=3)
        if len(parts) != 4:
            return "Error: Invalid format. Use: /addclass <day> <subject> <start> <end>"
        
        day, subject, start_time, end_time = parts
        day = day.lower()
        
        if day not in WEEKDAYS:
            return f"Error: Invalid day '{day}'. Must be one of: {', '.join(WEEKDAYS)}"
        
        # Validate time format
        if not self.scheduler.validate_class_time(day, start_time, end_time):
            return "Error: Invalid time format or overlapping class detected"
        
        # Add the class
        self.storage.add_class(day, subject, start_time, end_time)
        
        return (
            f"Class added successfully!\n\n"
            f"<b>{subject}</b>\n"
            f"Day: {day.capitalize()}\n"
            f"Time: {start_time} - {end_time}\n\n"
            f"Use /schedule to view full schedule"
        )
    
    def handle_deleteclass(self, args: str = "") -> str:
        """
        Handle /deleteclass command - permanently remove from schedule
        
        Format: /deleteclass <day> <subject> <start_time>
        """
        if not args:
            return (
                "<b>Delete Class</b>\n\n"
                "Usage: /deleteclass <day> <subject> <start>\n\n"
                "Example:\n"
                "/deleteclass monday Math 09:00\n\n"
                "This permanently removes the class from weekly schedule."
            )
        
        parts = args.split(maxsplit=2)
        if len(parts) != 3:
            return "Error: Invalid format. Use: /deleteclass <day> <subject> <start>"
        
        day, subject, start_time = parts
        day = day.lower()
        
        self.storage.remove_class(day, subject, start_time)
        
        return (
            f"Class removed from schedule:\n\n"
            f"<b>{subject}</b>\n"
            f"Day: {day.capitalize()}\n"
            f"Time: {start_time}\n\n"
            f"Use /schedule to verify"
        )
    
    def handle_cancelclass(self, args: str = "") -> str:
        """
        Handle /cancelclass command - cancel for specific date
        
        Format: /cancelclass <date> <subject> <start_time>
        """
        if not args:
            today = get_today_date_str()
            return (
                "<b>Cancel Class</b>\n\n"
                "Usage: /cancelclass <date> <subject> <start>\n\n"
                "Example:\n"
                f"/cancelclass {today} Math 09:00\n\n"
                "Date format: YYYY-MM-DD\n"
                "This cancels class for specific date only."
            )
        
        parts = args.split(maxsplit=2)
        if len(parts) != 3:
            return "Error: Invalid format. Use: /cancelclass <date> <subject> <start>"
        
        date, subject, start_time = parts
        
        # Validate date format
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            return "Error: Invalid date format. Use YYYY-MM-DD"
        
        self.storage.cancel_class(date, subject, start_time)
        
        return (
            f"Class cancelled for {date}:\n\n"
            f"<b>{subject}</b>\n"
            f"Time: {start_time}\n\n"
            f"This is a one-time cancellation."
        )
    
    def handle_holiday(self, args: str = "") -> str:
        """
        Handle /holiday command
        
        Format: /holiday <date> [remove]
        """
        if not args:
            today = get_today_date_str()
            return (
                "<b>Holiday Management</b>\n\n"
                "Mark holiday:\n"
                f"/holiday {today}\n\n"
                "Remove holiday:\n"
                f"/holiday {today} remove\n\n"
                "Date format: YYYY-MM-DD"
            )
        
        parts = args.split()
        date = parts[0]
        is_remove = len(parts) > 1 and parts[1].lower() == "remove"
        
        # Validate date format
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            return "Error: Invalid date format. Use YYYY-MM-DD"
        
        if is_remove:
            self.storage.remove_holiday(date)
            return f"Holiday removed: {date}"
        else:
            self.storage.add_holiday(date)
            
            # Recalculate and notify about target change
            target, explanation = self.engine.calculate_daily_target()
            
            return (
                f"Holiday marked: {date}\n\n"
                f"Study target redistributed across remaining days.\n\n"
                f"Use /target to see updated target"
            )
    
    def handle_holidays(self) -> str:
        """Handle /holidays command - list all holidays"""
        config = self.storage.get_config()
        holidays = config.get('holidays', [])
        
        if not holidays:
            return "No holidays scheduled. Use /holiday <date> to mark holidays."
        
        message = "<b>Scheduled Holidays</b>\n\n"
        
        sorted_holidays = sorted(holidays)
        for date in sorted_holidays:
            try:
                date_obj = datetime.strptime(date, "%Y-%m-%d")
                day_name = date_obj.strftime("%A")
                message += f"{date} ({day_name})\n"
            except ValueError:
                message += f"{date}\n"
        
        return message
    
    def handle_study(self, args: str = "") -> str:
        """
        Handle /study command - set total completed hours
        
        Format: /study <hours>
        """
        if not args:
            config = self.storage.get_config()
            current = config.get('completed_hours', 0)
            return (
                f"<b>Study Hours Management</b>\n\n"
                f"Current: {current:.1f} hours\n\n"
                f"Set total hours:\n"
                f"/study 15.5\n\n"
                f"Add hours:\n"
                f"/addhours 3"
            )
        
        try:
            hours = float(args)
            if hours < 0:
                return "Error: Hours cannot be negative"
            
            self.engine.update_completed_hours(hours)
            
            progress = self.engine.get_weekly_progress()
            target, _ = self.engine.calculate_daily_target()
            
            return (
                f"Study hours updated: {hours:.1f}\n\n"
                f"<b>Weekly Progress:</b>\n"
                f"Target: {progress['target']:.1f} hours\n"
                f"Completed: {progress['completed']:.1f} hours\n"
                f"Remaining: {progress['deficit']:.1f} hours\n\n"
                f"Today's target: {target:.1f} hours"
            )
        except ValueError:
            return "Error: Invalid number format"
    
    def handle_addhours(self, args: str = "") -> str:
        """
        Handle /addhours command - add to current total
        
        Format: /addhours <hours>
        """
        if not args:
            return (
                "<b>Add Study Hours</b>\n\n"
                "Add hours to current total:\n"
                "/addhours 3\n"
                "/addhours 2.5"
            )
        
        try:
            hours = float(args)
            if hours < 0:
                return "Error: Hours cannot be negative"
            
            config = self.storage.get_config()
            old_total = config.get('completed_hours', 0)
            
            self.engine.add_study_hours(hours)
            
            new_total = old_total + hours
            progress = self.engine.get_weekly_progress()
            
            return (
                f"Added {hours:.1f} hours\n\n"
                f"Previous: {old_total:.1f} hours\n"
                f"New total: {new_total:.1f} hours\n\n"
                f"<b>Weekly Progress:</b>\n"
                f"Target: {progress['target']:.1f} hours\n"
                f"Completed: {progress['completed']:.1f} hours\n"
                f"Percentage: {progress['percentage']:.1f}%"
            )
        except ValueError:
            return "Error: Invalid number format"
    
    def handle_target(self) -> str:
        """Handle /target command - show today's study target"""
        target, explanation = self.engine.calculate_daily_target()
        
        message = (
            f"<b>Today's Study Target</b>\n\n"
            f"<b>{target:.1f} hours</b>\n\n"
            f"<b>Breakdown:</b>\n"
        )
        
        # Add explanation
        for line in explanation.split('\n'):
            if line.strip():
                message += f"{line}\n"
        
        return message
    
    def handle_progress(self) -> str:
        """Handle /progress command - show weekly progress"""
        progress = self.engine.get_weekly_progress()
        
        # Calculate status
        if progress['percentage'] >= 100:
            status = "TARGET MET"
            emoji = ""
        elif progress['percentage'] >= 90:
            status = "ON TRACK"
            emoji = ""
        elif progress['percentage'] >= 70:
            status = "SLIGHTLY BEHIND"
            emoji = ""
        else:
            status = "BEHIND SCHEDULE"
            emoji = ""
        
        message = (
            f"<b>Weekly Progress Report</b>\n\n"
            f"<b>Status:</b> {status}\n\n"
            f"Target: {progress['target']:.1f} hours\n"
            f"Completed: {progress['completed']:.1f} hours\n"
            f"Percentage: {progress['percentage']:.1f}%\n"
            f"Deficit: {progress['deficit']:.1f} hours\n"
            f"Days remaining: {progress['remaining_days']}\n\n"
        )
        
        # Add recommendation
        if progress['remaining_days'] > 0 and progress['deficit'] > 0:
            daily_needed = progress['deficit'] / progress['remaining_days']
            message += f"<b>To meet target:</b>\n"
            message += f"Study {daily_needed:.1f} hours/day\n"
        
        return message
    
    def handle_reset(self) -> str:
        """Handle /reset command - reset weekly tracking"""
        # Get confirmation (in real implementation, use inline keyboard)
        self.storage.reset_week()
        
        return (
            "<b>Weekly Tracking Reset</b>\n\n"
            "All weekly data has been reset:\n"
            "- Completed hours: 0\n"
            "- Week start date: updated\n"
            "- Notification tracking: cleared\n\n"
            "Ready for new week!"
        )
    
    def process_command(self, message_text: str) -> Optional[str]:
        """
        Process incoming command and return response.
        
        Args:
            message_text: Full message text from user
            
        Returns:
            Response message to send back, or None if not a command
        """
        if not message_text.startswith('/'):
            return None
        
        # Parse command and arguments
        parts = message_text.split(maxsplit=1)
        command = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""
        
        # Route to appropriate handler
        handlers = {
            '/start': lambda: self.handle_start(),
            '/help': lambda: self.handle_help(),
            '/status': lambda: self.handle_status(),
            '/schedule': lambda: self.handle_schedule(),
            '/addclass': lambda: self.handle_addclass(args),
            '/deleteclass': lambda: self.handle_deleteclass(args),
            '/cancelclass': lambda: self.handle_cancelclass(args),
            '/holiday': lambda: self.handle_holiday(args),
            '/holidays': lambda: self.handle_holidays(),
            '/study': lambda: self.handle_study(args),
            '/addhours': lambda: self.handle_addhours(args),
            '/target': lambda: self.handle_target(),
            '/progress': lambda: self.handle_progress(),
            '/reset': lambda: self.handle_reset(),
        }
        
        handler = handlers.get(command)
        
        if handler:
            try:
                response = handler()
                logger.info(f"Processed command: {command}")
                return response
            except Exception as e:
                logger.error(f"Error processing command {command}: {e}", exc_info=True)
                return f"Error processing command: {str(e)}"
        else:
            return (
                f"Unknown command: {command}\n\n"
                f"Use /help to see available commands"
            )