"""
Test script for Adaptive Study System
Verifies all components work correctly
"""

import os
import sys
from datetime import datetime

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    try:
        import storage
        import notifier
        import scheduler
        import engine
        import utils
        import config
        print("  [PASS] All modules imported successfully")
        return True
    except ImportError as e:
        print(f"  [FAIL] Import error: {e}")
        return False


def test_storage():
    """Test storage manager"""
    print("\nTesting storage manager...")
    try:
        from storage import StorageManager
        
        storage = StorageManager(data_dir="test_data")
        
        # Test schedule operations
        storage.add_class("monday", "Test Subject", "10:00", "11:00")
        classes = storage.get_schedule()
        assert len(classes) > 0, "Failed to add class"
        
        # Test config operations
        storage.update_config({"weekly_target": 30})
        config = storage.get_config()
        assert config["weekly_target"] == 30, "Failed to update config"
        
        # Test holiday operations
        storage.add_holiday("2026-04-10")
        config = storage.get_config()
        assert "2026-04-10" in config["holidays"], "Failed to add holiday"
        
        # Cleanup
        import shutil
        shutil.rmtree("test_data")
        
        print("  [PASS] Storage manager working correctly")
        return True
    except Exception as e:
        print(f"  [FAIL] Storage error: {e}")
        return False


def test_utils():
    """Test utility functions"""
    print("\nTesting utility functions...")
    try:
        from utils import (
            parse_time, time_to_minutes, calculate_class_duration,
            format_hours, get_current_weekday
        )
        
        # Test time parsing
        time_obj = parse_time("14:30")
        assert time_obj.hour == 14 and time_obj.minute == 30, "Time parsing failed"
        
        # Test time to minutes
        minutes = time_to_minutes(time_obj)
        assert minutes == 870, "Time to minutes conversion failed"
        
        # Test duration calculation
        duration = calculate_class_duration("09:00", "11:00")
        assert duration == 2.0, "Duration calculation failed"
        
        # Test hour formatting
        formatted = format_hours(2.5)
        assert "2.5" in formatted or "150" in formatted, "Hour formatting failed"
        
        # Test weekday
        weekday = get_current_weekday()
        assert weekday in ['monday', 'tuesday', 'wednesday', 'thursday', 
                          'friday', 'saturday', 'sunday'], "Invalid weekday"
        
        print("  [PASS] Utility functions working correctly")
        return True
    except Exception as e:
        print(f"  [FAIL] Utils error: {e}")
        return False


def test_scheduler():
    """Test class scheduler"""
    print("\nTesting class scheduler...")
    try:
        from storage import StorageManager
        from notifier import TelegramNotifier
        from scheduler import ClassScheduler
        
        storage = StorageManager(data_dir="test_data")
        notifier = TelegramNotifier()
        scheduler = ClassScheduler(storage, notifier)
        
        # Add a class
        storage.add_class("tuesday", "Test Class", "10:00", "12:00")
        
        # Test class load calculation
        load = scheduler.get_class_load_for_day("tuesday")
        assert load == 2.0, "Class load calculation failed"
        
        # Test validation
        valid = scheduler.validate_class_time("tuesday", "13:00", "14:00")
        assert valid == True, "Validation failed for non-overlapping class"
        
        # Cleanup
        import shutil
        shutil.rmtree("test_data")
        
        print("  [PASS] Scheduler working correctly")
        return True
    except Exception as e:
        print(f"  [FAIL] Scheduler error: {e}")
        return False


def test_engine():
    """Test study engine"""
    print("\nTesting study engine...")
    try:
        from storage import StorageManager
        from notifier import TelegramNotifier
        from scheduler import ClassScheduler
        from engine import StudyEngine
        
        storage = StorageManager(data_dir="test_data")
        notifier = TelegramNotifier()
        scheduler = ClassScheduler(storage, notifier)
        engine = StudyEngine(storage, scheduler)
        
        # Test target calculation
        target, explanation = engine.calculate_daily_target()
        assert target >= 0, "Invalid target calculated"
        assert isinstance(explanation, str), "Invalid explanation"
        
        # Test progress
        progress = engine.get_weekly_progress()
        assert "target" in progress, "Missing target in progress"
        assert "completed" in progress, "Missing completed in progress"
        
        # Test hour updates
        engine.update_completed_hours(10.0)
        config = storage.get_config()
        assert config["completed_hours"] == 10.0, "Failed to update hours"
        
        # Cleanup
        import shutil
        shutil.rmtree("test_data")
        
        print("  [PASS] Engine working correctly")
        return True
    except Exception as e:
        print(f"  [FAIL] Engine error: {e}")
        return False


def test_notifier():
    """Test Telegram notifier (connection only)"""
    print("\nTesting Telegram notifier...")
    try:
        from notifier import TelegramNotifier
        
        notifier = TelegramNotifier()
        
        # Check if credentials are available
        if notifier.enabled:
            print("  [INFO] Telegram credentials found")
            print("  [SKIP] Not sending test message (use cli.py test for that)")
        else:
            print("  [INFO] Telegram credentials not found (expected in test)")
            print("  [INFO] Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID to enable")
        
        print("  [PASS] Notifier initialized correctly")
        return True
    except Exception as e:
        print(f"  [FAIL] Notifier error: {e}")
        return False


def main():
    """Run all tests"""
    print("=" * 60)
    print("Adaptive Study System - Component Tests")
    print("=" * 60)
    
    results = []
    
    results.append(("Imports", test_imports()))
    results.append(("Storage", test_storage()))
    results.append(("Utils", test_utils()))
    results.append(("Scheduler", test_scheduler()))
    results.append(("Engine", test_engine()))
    results.append(("Notifier", test_notifier()))
    
    print("\n" + "=" * 60)
    print("Test Results:")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"  {name:.<20} {status}")
    
    print("-" * 60)
    print(f"  Total: {passed}/{total} tests passed")
    print("=" * 60)
    
    if passed == total:
        print("\nAll tests passed! System is ready to use.")
        return 0
    else:
        print("\nSome tests failed. Please check the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
