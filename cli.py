"""
Command-line interface for managing the Adaptive Study System
"""

import sys
import argparse
from datetime import datetime

from storage import StorageManager
from scheduler import ClassScheduler
from notifier import TelegramNotifier
from engine import StudyEngine
from utils import format_hours, get_today_date_str


def setup_parser():
    """Setup argument parser"""
    parser = argparse.ArgumentParser(
        description="Adaptive Study System - Management CLI"
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Class management
    class_parser = subparsers.add_parser('class', help='Manage classes')
    class_sub = class_parser.add_subparsers(dest='action')
    
    # Add class
    add_class = class_sub.add_parser('add', help='Add a new class')
    add_class.add_argument('day', help='Day of week (monday-sunday)')
    add_class.add_argument('subject', help='Subject name')
    add_class.add_argument('start', help='Start time (HH:MM)')
    add_class.add_argument('end', help='End time (HH:MM)')
    
    # List classes
    class_sub.add_parser('list', help='List all classes')
    
    # Remove class
    remove_class = class_sub.add_parser('remove', help='Remove a class')
    remove_class.add_argument('day', help='Day of week')
    remove_class.add_argument('subject', help='Subject name')
    remove_class.add_argument('start', help='Start time (HH:MM)')
    
    # Cancel class
    cancel_class = class_sub.add_parser('cancel', help='Cancel a class for specific date')
    cancel_class.add_argument('date', help='Date (YYYY-MM-DD)')
    cancel_class.add_argument('subject', help='Subject name')
    cancel_class.add_argument('start', help='Start time (HH:MM)')
    
    # Holiday management
    holiday_parser = subparsers.add_parser('holiday', help='Manage holidays')
    holiday_sub = holiday_parser.add_subparsers(dest='action')
    
    # Add holiday
    add_holiday = holiday_sub.add_parser('add', help='Mark a day as holiday')
    add_holiday.add_argument('date', help='Date (YYYY-MM-DD)')
    
    # Remove holiday
    remove_holiday = holiday_sub.add_parser('remove', help='Remove a holiday')
    remove_holiday.add_argument('date', help='Date (YYYY-MM-DD)')
    
    # List holidays
    holiday_sub.add_parser('list', help='List all holidays')
    
    # Study management
    study_parser = subparsers.add_parser('study', help='Manage study hours')
    study_sub = study_parser.add_subparsers(dest='action')
    
    # Set completed hours
    set_hours = study_sub.add_parser('set', help='Set total completed hours')
    set_hours.add_argument('hours', type=float, help='Total hours completed')
    
    # Add hours
    add_hours = study_sub.add_parser('add', help='Add study hours')
    add_hours.add_argument('hours', type=float, help='Hours to add')
    
    # Show progress
    study_sub.add_parser('progress', help='Show weekly progress')
    
    # Calculate target
    study_sub.add_parser('target', help='Calculate today\'s study target')
    
    # Status
    subparsers.add_parser('status', help='Show system status')
    
    # Test notification
    subparsers.add_parser('test', help='Test Telegram notification')
    
    # Reset week
    subparsers.add_parser('reset', help='Reset weekly tracking')
    
    return parser


def display_schedule(storage):
    """Display all scheduled classes"""
    classes = storage.get_schedule()
    
    if not classes:
        print("No classes scheduled.")
        return
    
    # Group by day
    from config import WEEKDAYS
    
    print("\nWeekly Schedule:")
    print("-" * 60)
    
    for day in WEEKDAYS:
        day_classes = [c for c in classes if c['day'] == day]
        
        if day_classes:
            print(f"\n{day.capitalize()}:")
            for cls in sorted(day_classes, key=lambda x: x['start_time']):
                print(f"  {cls['start_time']} - {cls['end_time']}  {cls['subject']}")
    
    print()


def display_holidays(storage):
    """Display all holidays"""
    config = storage.get_config()
    holidays = config.get('holidays', [])
    
    if not holidays:
        print("No holidays scheduled.")
        return
    
    print("\nScheduled Holidays:")
    print("-" * 40)
    
    for date in sorted(holidays):
        try:
            date_obj = datetime.strptime(date, "%Y-%m-%d")
            day_name = date_obj.strftime("%A")
            print(f"  {date} ({day_name})")
        except ValueError:
            print(f"  {date} (invalid format)")
    
    print()


def display_progress(engine):
    """Display weekly progress"""
    progress = engine.get_weekly_progress()
    
    print("\nWeekly Progress:")
    print("-" * 40)
    print(f"Target:     {progress['target']:.1f} hours")
    print(f"Completed:  {progress['completed']:.1f} hours")
    print(f"Percentage: {progress['percentage']:.1f}%")
    print(f"Deficit:    {progress['deficit']:.1f} hours")
    print(f"Days Left:  {progress['remaining_days']}")
    print()


def display_target(engine):
    """Display today's study target"""
    target, explanation = engine.calculate_daily_target()
    
    print("\nToday's Study Target:")
    print("-" * 40)
    print(f"Target: {format_hours(target)}")
    print()
    print("Calculation:")
    print(explanation)
    print()


def display_status(storage, scheduler, engine):
    """Display overall system status"""
    config = storage.get_config()
    
    print("\nSystem Status:")
    print("=" * 60)
    
    # Configuration
    print("\nConfiguration:")
    print(f"  Weekly Target: {config.get('weekly_target', 0)} hours")
    print(f"  Week Start: {config.get('week_start_date', 'Not set')}")
    
    # Progress
    progress = engine.get_weekly_progress()
    print(f"\nProgress:")
    print(f"  Completed: {progress['completed']:.1f} / {progress['target']:.1f} hours")
    print(f"  Percentage: {progress['percentage']:.1f}%")
    
    # Today's classes
    today_classes = scheduler.get_today_classes()
    print(f"\nToday's Classes: {len(today_classes)}")
    for cls in today_classes:
        print(f"  {cls['start_time']} - {cls['end_time']}  {cls['subject']}")
    
    # Today's target
    target, _ = engine.calculate_daily_target()
    print(f"\nToday's Study Target: {format_hours(target)}")
    
    # Holidays
    holidays = config.get('holidays', [])
    print(f"\nScheduled Holidays: {len(holidays)}")
    
    print()


def main():
    """Main CLI entry point"""
    parser = setup_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Initialize components
    storage = StorageManager()
    notifier = TelegramNotifier()
    scheduler = ClassScheduler(storage, notifier)
    engine = StudyEngine(storage, scheduler)
    
    # Handle commands
    try:
        if args.command == 'class':
            if args.action == 'add':
                if scheduler.validate_class_time(args.day, args.start, args.end):
                    storage.add_class(args.day, args.subject, args.start, args.end)
                    print(f"Added class: {args.subject} on {args.day} at {args.start}")
                else:
                    print("Error: Invalid time or overlap detected")
            
            elif args.action == 'list':
                display_schedule(storage)
            
            elif args.action == 'remove':
                storage.remove_class(args.day, args.subject, args.start)
                print(f"Removed class: {args.subject} on {args.day} at {args.start}")
            
            elif args.action == 'cancel':
                storage.cancel_class(args.date, args.subject, args.start)
                print(f"Cancelled class: {args.subject} on {args.date}")
        
        elif args.command == 'holiday':
            if args.action == 'add':
                storage.add_holiday(args.date)
                print(f"Added holiday: {args.date}")
                notifier.send_holiday_confirmation(args.date)
            
            elif args.action == 'remove':
                storage.remove_holiday(args.date)
                print(f"Removed holiday: {args.date}")
            
            elif args.action == 'list':
                display_holidays(storage)
        
        elif args.command == 'study':
            if args.action == 'set':
                engine.update_completed_hours(args.hours)
                print(f"Set completed hours to {args.hours}")
            
            elif args.action == 'add':
                engine.add_study_hours(args.hours)
                config = storage.get_config()
                total = config.get('completed_hours', 0)
                print(f"Added {args.hours} hours. New total: {total:.1f}")
            
            elif args.action == 'progress':
                display_progress(engine)
            
            elif args.action == 'target':
                display_target(engine)
        
        elif args.command == 'status':
            display_status(storage, scheduler, engine)
        
        elif args.command == 'test':
            if notifier.test_connection():
                print("Telegram notification sent successfully!")
            else:
                print("Failed to send Telegram notification")
                print("Check your credentials and network connection")
        
        elif args.command == 'reset':
            confirm = input("Reset weekly tracking? This will clear completed hours. (y/n): ")
            if confirm.lower() == 'y':
                storage.reset_week()
                print("Weekly tracking reset successfully")
            else:
                print("Reset cancelled")
    
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
