#!/usr/bin/env python3
"""
Import class schedule from CSV file
Useful for batch importing your entire weekly schedule
"""

import sys
import csv
from storage import StorageManager
from scheduler import ClassScheduler
from notifier import TelegramNotifier


def import_from_csv(csv_file):
    """
    Import schedule from CSV file.
    
    CSV format:
    day,subject,start_time,end_time
    monday,Engineering Mathematics II,09:00,11:00
    monday,Data Structures,14:00,16:00
    ...
    """
    storage = StorageManager()
    notifier = TelegramNotifier()
    scheduler = ClassScheduler(storage, notifier)
    
    imported = 0
    skipped = 0
    
    print(f"Importing schedule from: {csv_file}")
    print("-" * 60)
    
    try:
        with open(csv_file, 'r') as f:
            reader = csv.DictReader(f)
            
            for row in reader:
                day = row['day'].strip().lower()
                subject = row['subject'].strip()
                start = row['start_time'].strip()
                end = row['end_time'].strip()
                
                # Validate
                if scheduler.validate_class_time(day, start, end):
                    storage.add_class(day, subject, start, end)
                    print(f"  [OK] {day.capitalize()}: {subject} ({start}-{end})")
                    imported += 1
                else:
                    print(f"  [SKIP] {day.capitalize()}: {subject} ({start}-{end}) - Invalid or overlap")
                    skipped += 1
        
        print("-" * 60)
        print(f"Import complete: {imported} classes added, {skipped} skipped")
        
    except FileNotFoundError:
        print(f"Error: File not found: {csv_file}")
        sys.exit(1)
    except KeyError as e:
        print(f"Error: Missing required column: {e}")
        print("Required columns: day, subject, start_time, end_time")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


def export_to_csv(output_file="schedule.csv"):
    """Export current schedule to CSV"""
    storage = StorageManager()
    classes = storage.get_schedule()
    
    with open(output_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['day', 'subject', 'start_time', 'end_time'])
        writer.writeheader()
        
        for cls in sorted(classes, key=lambda x: (x['day'], x['start_time'])):
            writer.writerow(cls)
    
    print(f"Schedule exported to: {output_file}")


def create_sample_csv():
    """Create sample CSV file"""
    sample_data = [
        ['day', 'subject', 'start_time', 'end_time'],
        ['monday', 'Engineering Mathematics II', '09:00', '11:00'],
        ['monday', 'Data Structures', '14:00', '16:00'],
        ['tuesday', 'Database Systems', '10:00', '12:00'],
        ['wednesday', 'Engineering Mathematics II', '09:00', '11:00'],
        ['wednesday', 'Operating Systems', '15:00', '17:00'],
        ['thursday', 'Computer Networks', '11:00', '13:00'],
        ['friday', 'Data Structures Lab', '14:00', '17:00'],
    ]
    
    with open('schedule_sample.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerows(sample_data)
    
    print("Created sample file: schedule_sample.csv")
    print("Edit this file and import with: python import_schedule.py schedule_sample.csv")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:")
        print("  Import: python import_schedule.py schedule.csv")
        print("  Export: python import_schedule.py --export [filename.csv]")
        print("  Sample: python import_schedule.py --sample")
        sys.exit(1)
    
    if sys.argv[1] == '--export':
        output = sys.argv[2] if len(sys.argv) > 2 else 'schedule.csv'
        export_to_csv(output)
    elif sys.argv[1] == '--sample':
        create_sample_csv()
    else:
        import_from_csv(sys.argv[1])
