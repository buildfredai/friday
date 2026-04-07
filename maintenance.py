#!/usr/bin/env python3
"""
Maintenance and utility script for Adaptive Study System
Provides shortcuts for common administrative tasks
"""

import sys
import json
from datetime import datetime, timedelta
from storage import StorageManager
from scheduler import ClassScheduler
from notifier import TelegramNotifier
from engine import StudyEngine


def backup_data(storage):
    """Create backup of all data files"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = f"backup_{timestamp}"
    
    import os
    import shutil
    
    os.makedirs(backup_dir, exist_ok=True)
    
    files = ['schedule.json', 'config.json', 'overrides.json']
    for file in files:
        src = os.path.join(storage.data_dir, file)
        dst = os.path.join(backup_dir, file)
        if os.path.exists(src):
            shutil.copy2(src, dst)
    
    print(f"Backup created in: {backup_dir}")
    return backup_dir


def restore_data(backup_dir, storage):
    """Restore data from backup"""
    import os
    import shutil
    
    if not os.path.exists(backup_dir):
        print(f"Error: Backup directory not found: {backup_dir}")
        return False
    
    files = ['schedule.json', 'config.json', 'overrides.json']
    for file in files:
        src = os.path.join(backup_dir, file)
        dst = os.path.join(storage.data_dir, file)
        if os.path.exists(src):
            shutil.copy2(src, dst)
    
    print(f"Data restored from: {backup_dir}")
    return True


def weekly_report(storage, scheduler, engine):
    """Generate weekly study report"""
    progress = engine.get_weekly_progress()
    
    print("\n" + "=" * 60)
    print("WEEKLY STUDY REPORT")
    print("=" * 60)
    
    # Progress section
    print("\nProgress:")
    print(f"  Target:     {progress['target']:.1f} hours")
    print(f"  Completed:  {progress['completed']:.1f} hours")
    print(f"  Percentage: {progress['percentage']:.1f}%")
    print(f"  Deficit:    {progress['deficit']:.1f} hours")
    
    # Status
    if progress['percentage'] >= 100:
        status = "TARGET MET - Excellent work!"
    elif progress['percentage'] >= 90:
        status = "ON TRACK - Keep it up!"
    elif progress['percentage'] >= 70:
        status = "SLIGHTLY BEHIND - Push a bit harder"
    else:
        status = "SIGNIFICANTLY BEHIND - Need to catch up"
    
    print(f"\nStatus: {status}")
    
    # Weekly class summary
    weekly_load = scheduler.get_weekly_class_load()
    total_classes = sum(weekly_load.values())
    
    print(f"\nClass Hours This Week: {total_classes:.1f} hours")
    
    # Recommendations
    print("\nRecommendations:")
    if progress['remaining_days'] > 0:
        daily_needed = progress['deficit'] / progress['remaining_days']
        print(f"  - Study {daily_needed:.1f} hours/day to meet target")
    
    if progress['percentage'] < 70 and progress['remaining_days'] <= 2:
        print("  - Consider revising weekly target or extending deadline")
    
    print("=" * 60 + "\n")


def clear_old_overrides(storage):
    """Remove old cancelled/modified class entries"""
    overrides = storage.get_overrides()
    today = datetime.now().date()
    
    # Keep only future overrides
    cancelled = [
        c for c in overrides.get('cancelled', [])
        if datetime.strptime(c['date'], '%Y-%m-%d').date() >= today
    ]
    
    modified = [
        m for m in overrides.get('modified', [])
        if datetime.strptime(m['date'], '%Y-%m-%d').date() >= today
    ]
    
    cleaned = {
        'cancelled': cancelled,
        'modified': modified
    }
    
    import os
    with open(os.path.join(storage.data_dir, 'overrides.json'), 'w') as f:
        json.dump(cleaned, f, indent=2)
    
    old_count = len(overrides.get('cancelled', [])) + len(overrides.get('modified', []))
    new_count = len(cancelled) + len(modified)
    
    print(f"Cleaned {old_count - new_count} old override(s)")


def export_schedule(storage):
    """Export schedule to human-readable format"""
    from config import WEEKDAYS
    
    classes = storage.get_schedule()
    
    output_file = "schedule_export.txt"
    
    with open(output_file, 'w') as f:
        f.write("WEEKLY CLASS SCHEDULE\n")
        f.write("=" * 60 + "\n\n")
        
        for day in WEEKDAYS:
            day_classes = [c for c in classes if c['day'] == day]
            
            if day_classes:
                f.write(f"{day.upper()}\n")
                f.write("-" * 40 + "\n")
                
                for cls in sorted(day_classes, key=lambda x: x['start_time']):
                    f.write(f"{cls['start_time']} - {cls['end_time']}  {cls['subject']}\n")
                
                f.write("\n")
    
    print(f"Schedule exported to: {output_file}")


def show_menu():
    """Display interactive menu"""
    print("\n" + "=" * 60)
    print("ADAPTIVE STUDY SYSTEM - MAINTENANCE MENU")
    print("=" * 60)
    print("\n1. Backup Data")
    print("2. Restore Data")
    print("3. Weekly Report")
    print("4. Clean Old Overrides")
    print("5. Export Schedule")
    print("6. Reset Week")
    print("7. Exit")
    print()


def main():
    """Main menu loop"""
    storage = StorageManager()
    notifier = TelegramNotifier()
    scheduler = ClassScheduler(storage, notifier)
    engine = StudyEngine(storage, scheduler)
    
    while True:
        show_menu()
        choice = input("Enter choice (1-7): ").strip()
        
        if choice == '1':
            backup_data(storage)
        
        elif choice == '2':
            backup_dir = input("Enter backup directory name: ").strip()
            restore_data(backup_dir, storage)
        
        elif choice == '3':
            weekly_report(storage, scheduler, engine)
        
        elif choice == '4':
            clear_old_overrides(storage)
        
        elif choice == '5':
            export_schedule(storage)
        
        elif choice == '6':
            confirm = input("Reset weekly tracking? (y/n): ").strip().lower()
            if confirm == 'y':
                storage.reset_week()
                print("Weekly tracking reset")
        
        elif choice == '7':
            print("Goodbye!")
            break
        
        else:
            print("Invalid choice. Try again.")
        
        input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()
