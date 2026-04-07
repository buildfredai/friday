"""
Storage management for JSON data files
"""

import json
import os
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class StorageManager:
    """Manages JSON file storage for the system"""
    
    def __init__(self, data_dir: str = "data"):
        """
        Initialize storage manager.
        
        Args:
            data_dir: Directory path for data files
        """
        self.data_dir = data_dir
        self.schedule_file = os.path.join(data_dir, "schedule.json")
        self.overrides_file = os.path.join(data_dir, "overrides.json")
        self.config_file = os.path.join(data_dir, "config.json")
        
        # Ensure data directory exists
        os.makedirs(data_dir, exist_ok=True)
        
        # Initialize files if they don't exist
        self._initialize_files()
    
    def _initialize_files(self):
        """Create default files if they don't exist"""
        
        # Default schedule structure
        if not os.path.exists(self.schedule_file):
            default_schedule = {
                "classes": []
            }
            self._write_json(self.schedule_file, default_schedule)
            logger.info("Created default schedule.json")
        
        # Default overrides structure
        if not os.path.exists(self.overrides_file):
            default_overrides = {
                "cancelled": [],
                "modified": []
            }
            self._write_json(self.overrides_file, default_overrides)
            logger.info("Created default overrides.json")
        
        # Default config structure
        if not os.path.exists(self.config_file):
            default_config = {
                "weekly_target": 28,
                "completed_hours": 0.0,
                "holidays": [],
                "week_start_date": datetime.now().strftime("%Y-%m-%d"),
                "last_daily_notification": None,
                "notified_classes": []
            }
            self._write_json(self.config_file, default_config)
            logger.info("Created default config.json")
    
    def _read_json(self, filepath: str) -> Dict:
        """
        Read JSON file.
        
        Args:
            filepath: Path to JSON file
            
        Returns:
            Dictionary of file contents
        """
        try:
            with open(filepath, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error reading {filepath}: {e}")
            return {}
    
    def _write_json(self, filepath: str, data: Dict):
        """
        Write data to JSON file.
        
        Args:
            filepath: Path to JSON file
            data: Dictionary to write
        """
        try:
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2)
            logger.debug(f"Successfully wrote to {filepath}")
        except Exception as e:
            logger.error(f"Error writing to {filepath}: {e}")
    
    # Schedule operations
    def get_schedule(self) -> List[Dict]:
        """
        Get all scheduled classes.
        
        Returns:
            List of class dictionaries
        """
        data = self._read_json(self.schedule_file)
        return data.get("classes", [])
    
    def add_class(self, day: str, subject: str, start_time: str, end_time: str):
        """
        Add a new class to the schedule.
        
        Args:
            day: Day of week (monday-sunday)
            subject: Subject name
            start_time: Start time in HH:MM format
            end_time: End time in HH:MM format
        """
        data = self._read_json(self.schedule_file)
        
        new_class = {
            "day": day.lower(),
            "subject": subject,
            "start_time": start_time,
            "end_time": end_time
        }
        
        data["classes"].append(new_class)
        self._write_json(self.schedule_file, data)
        logger.info(f"Added class: {subject} on {day} at {start_time}")
    
    def remove_class(self, day: str, subject: str, start_time: str):
        """
        Remove a class from the schedule.
        
        Args:
            day: Day of week
            subject: Subject name
            start_time: Start time
        """
        data = self._read_json(self.schedule_file)
        
        classes = data.get("classes", [])
        filtered = [
            c for c in classes 
            if not (c["day"] == day.lower() and 
                   c["subject"] == subject and 
                   c["start_time"] == start_time)
        ]
        
        data["classes"] = filtered
        self._write_json(self.schedule_file, data)
        logger.info(f"Removed class: {subject} on {day} at {start_time}")
    
    # Override operations
    def get_overrides(self) -> Dict:
        """
        Get all schedule overrides.
        
        Returns:
            Dictionary with cancelled and modified lists
        """
        return self._read_json(self.overrides_file)
    
    def cancel_class(self, date: str, subject: str, start_time: str):
        """
        Mark a class as cancelled for a specific date.
        
        Args:
            date: Date in YYYY-MM-DD format
            subject: Subject name
            start_time: Start time
        """
        data = self._read_json(self.overrides_file)
        
        cancellation = {
            "date": date,
            "subject": subject,
            "start_time": start_time
        }
        
        data["cancelled"].append(cancellation)
        self._write_json(self.overrides_file, data)
        logger.info(f"Cancelled class: {subject} on {date} at {start_time}")
    
    def modify_class_time(self, date: str, subject: str, original_start: str, 
                          new_start: str, new_end: str):
        """
        Modify class time for a specific date.
        
        Args:
            date: Date in YYYY-MM-DD format
            subject: Subject name
            original_start: Original start time
            new_start: New start time
            new_end: New end time
        """
        data = self._read_json(self.overrides_file)
        
        modification = {
            "date": date,
            "subject": subject,
            "original_start": original_start,
            "new_start": new_start,
            "new_end": new_end
        }
        
        data["modified"].append(modification)
        self._write_json(self.overrides_file, data)
        logger.info(f"Modified class: {subject} on {date} to {new_start}-{new_end}")
    
    # Config operations
    def get_config(self) -> Dict:
        """
        Get system configuration.
        
        Returns:
            Configuration dictionary
        """
        return self._read_json(self.config_file)
    
    def update_config(self, updates: Dict):
        """
        Update configuration values.
        
        Args:
            updates: Dictionary of values to update
        """
        config = self._read_json(self.config_file)
        config.update(updates)
        self._write_json(self.config_file, config)
        logger.debug(f"Updated config: {list(updates.keys())}")
    
    def add_holiday(self, date: str):
        """
        Mark a date as holiday.
        
        Args:
            date: Date in YYYY-MM-DD format
        """
        config = self._read_json(self.config_file)
        holidays = config.get("holidays", [])
        
        if date not in holidays:
            holidays.append(date)
            config["holidays"] = holidays
            self._write_json(self.config_file, config)
            logger.info(f"Added holiday: {date}")
    
    def remove_holiday(self, date: str):
        """
        Remove a holiday.
        
        Args:
            date: Date in YYYY-MM-DD format
        """
        config = self._read_json(self.config_file)
        holidays = config.get("holidays", [])
        
        if date in holidays:
            holidays.remove(date)
            config["holidays"] = holidays
            self._write_json(self.config_file, config)
            logger.info(f"Removed holiday: {date}")
    
    def reset_week(self):
        """Reset weekly tracking data"""
        config = self._read_json(self.config_file)
        config["completed_hours"] = 0.0
        config["week_start_date"] = datetime.now().strftime("%Y-%m-%d")
        config["last_daily_notification"] = None
        config["notified_classes"] = []
        self._write_json(self.config_file, config)
        logger.info("Reset weekly tracking data")
    
    def mark_class_notified(self, class_key: str):
        """
        Mark a class as already notified for today.
        
        Args:
            class_key: Unique identifier for the class (day_subject_time)
        """
        config = self._read_json(self.config_file)
        notified = config.get("notified_classes", [])
        
        if class_key not in notified:
            notified.append(class_key)
            config["notified_classes"] = notified
            self._write_json(self.config_file, config)
    
    def clear_daily_notifications(self):
        """Clear daily notification tracking"""
        config = self._read_json(self.config_file)
        config["notified_classes"] = []
        self._write_json(self.config_file, config)
        logger.debug("Cleared daily notification tracking")
