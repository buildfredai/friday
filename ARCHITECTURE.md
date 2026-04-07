# Project Architecture

Complete technical documentation for the Adaptive Study + Class Notification System.

## System Overview

The system is a modular Python backend application that:
1. Monitors class schedule and sends timely reminders
2. Calculates adaptive daily study targets based on multiple factors
3. Delivers all notifications via Telegram Bot API
4. Runs continuously as a background service

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                         main.py                              │
│                   (Main System Loop)                         │
│  - Runs continuous checks every 60 seconds                  │
│  - Coordinates all subsystems                               │
│  - Handles errors and logging                               │
└─────────────────┬───────────────────────────────────────────┘
                  │
     ┌────────────┼────────────┬────────────┬─────────────┐
     │            │            │            │             │
┌────▼────┐  ┌───▼────┐  ┌───▼────┐  ┌───▼────┐  ┌─────▼─────┐
│scheduler│  │ engine │  │notifier│  │storage │  │   utils   │
│   .py   │  │  .py   │  │  .py   │  │  .py   │  │    .py    │
└────┬────┘  └───┬────┘  └───┬────┘  └───┬────┘  └───────────┘
     │           │            │            │
     │  ┌────────▼────────────▼────────────▼────┐
     │  │     JSON Data Storage Layer            │
     │  │  - schedule.json (class timetable)     │
     │  │  - config.json (system settings)       │
     │  │  - overrides.json (schedule changes)   │
     │  └────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────┐
│   Telegram Bot API          │
│   (External Service)        │
└─────────────────────────────┘
```

## Module Breakdown

### 1. main.py
**Purpose**: Main application entry point and system controller

**Key Functions**:
- `AdaptiveStudySystem.__init__()`: Initialize all subsystems
- `run_system_checks()`: Execute periodic checks
- `check_daily_notification()`: Trigger daily target notification
- `check_class_reminders()`: Scan for upcoming classes
- `run()`: Main infinite loop

**Dependencies**: All modules

**Call Frequency**: Continuous (60-second intervals)

---

### 2. storage.py
**Purpose**: JSON file persistence layer

**Key Classes**:
- `StorageManager`: Manages all data operations

**Key Methods**:
- `get_schedule()`: Retrieve class timetable
- `add_class()`: Add new class
- `get_config()`: Get system configuration
- `update_config()`: Modify settings
- `add_holiday()`: Mark holiday
- `mark_class_notified()`: Track sent notifications

**Data Files**:
- `schedule.json`: Weekly class schedule
- `config.json`: System state and settings
- `overrides.json`: Temporary schedule modifications

**Design Pattern**: Repository pattern for data access

---

### 3. scheduler.py
**Purpose**: Class schedule management and reminders

**Key Classes**:
- `ClassScheduler`: Manages class schedule and timing

**Key Methods**:
- `get_today_classes()`: Get today's classes with overrides applied
- `get_class_load_for_day()`: Calculate total class hours
- `check_and_send_reminders()`: Check for upcoming classes
- `validate_class_time()`: Prevent overlapping classes

**Algorithm**: Time-window detection for reminders
```python
if (target_time - current_time) <= ADVANCE_MINUTES:
    send_reminder()
```

---

### 4. engine.py
**Purpose**: Adaptive study target calculation

**Key Classes**:
- `StudyEngine`: Calculates dynamic study targets

**Key Methods**:
- `calculate_daily_target()`: Main calculation logic
- `get_weekly_progress()`: Progress metrics
- `should_send_adjustment_alert()`: Detect if behind schedule

**Core Algorithm**:
```python
# Step 1: Base calculation
remaining_hours = weekly_target - completed_hours
remaining_days = days_left - holidays
base_target = remaining_hours / remaining_days

# Step 2: Classify today's load
class_hours = get_class_load_for_day(today)
day_type = classify(class_hours)  # heavy/moderate/light/free

# Step 3: Apply adjustment
adjustment = LOAD_ADJUSTMENTS[day_type]
final_target = base_target * adjustment

# Step 4: Bounds checking
final_target = max(0, min(final_target, 12))
```

**Load Classification**:
- Heavy (6+ hrs): 0.7x multiplier
- Moderate (4-6 hrs): 0.9x multiplier
- Light (2-4 hrs): 1.1x multiplier
- Free (0-2 hrs): 1.3x multiplier

---

### 5. notifier.py
**Purpose**: Telegram Bot API integration

**Key Classes**:
- `TelegramNotifier`: Handles all notifications

**Key Methods**:
- `send_message()`: Generic message sender
- `send_class_reminder()`: Class-specific format
- `send_daily_target()`: Daily target format
- `test_connection()`: Verify credentials

**API Integration**:
```python
POST https://api.telegram.org/bot{TOKEN}/sendMessage
{
    "chat_id": CHAT_ID,
    "text": message,
    "parse_mode": "HTML"
}
```

**Error Handling**: Graceful degradation if Telegram unavailable

---

### 6. utils.py
**Purpose**: Shared utility functions

**Key Functions**:
- `parse_time()`: Convert "HH:MM" to time object
- `time_to_minutes()`: Convert to minutes since midnight
- `calculate_class_duration()`: Duration in hours
- `format_hours()`: Human-readable time format
- `get_current_weekday()`: Get day name

**Design**: Pure functions with no side effects

---

### 7. config.py
**Purpose**: System-wide constants and settings

**Key Constants**:
- `NOTIFICATION_ADVANCE_MINUTES`: 10
- `DAILY_TARGET_NOTIFICATION_HOUR`: 6
- `DEFAULT_WEEKLY_TARGET_HOURS`: 28
- `CLASS_LOAD_THRESHOLDS`: {heavy: 6, moderate: 4, light: 2}
- `LOAD_ADJUSTMENTS`: {heavy: 0.7, moderate: 0.9, light: 1.1, free: 1.3}

**Customization**: All magic numbers centralized here

---

### 8. cli.py
**Purpose**: Command-line management interface

**Command Structure**:
```
cli.py class {add|list|remove|cancel}
cli.py holiday {add|remove|list}
cli.py study {set|add|progress|target}
cli.py status
cli.py test
cli.py reset
```

**Use Case**: Manual system management and testing

---

## Data Flow

### Startup Flow
```
1. main.py initializes
2. Loads environment variables (Telegram credentials)
3. Creates StorageManager → initializes JSON files
4. Creates TelegramNotifier → validates credentials
5. Creates ClassScheduler → loads schedule
6. Creates StudyEngine → ready for calculations
7. Tests Telegram connection
8. Enters main loop
```

### Class Reminder Flow
```
1. Every 60 seconds: check_class_reminders()
2. Get today's classes from scheduler
3. For each class:
   a. Check if within notification window
   b. Check if already notified today
   c. If both pass: send_class_reminder()
   d. Mark as notified
```

### Daily Target Flow
```
1. At 6:00 AM: check_daily_notification()
2. Check if already sent today
3. If not:
   a. calculate_daily_target()
   b. send_daily_target()
   c. Mark as sent
4. Optionally: check if adjustment alert needed
```

### Target Calculation Flow
```
1. Get config: weekly_target, completed_hours, holidays
2. Calculate remaining_hours
3. Calculate remaining_days (excluding holidays)
4. Handle edge cases (target met, no days left, holiday)
5. Get today's class load
6. Classify day type
7. Apply adjustment multiplier
8. Return target + explanation
```

---

## State Management

### Weekly State Reset
**Trigger**: Every Monday at 00:00

**Actions**:
1. completed_hours → 0
2. week_start_date → current date
3. last_daily_notification → null
4. notified_classes → []

**Importance**: Prevents accumulation of old data

### Daily State Reset
**Trigger**: Every day at 00:00

**Actions**:
1. notified_classes → []

**Importance**: Allows re-notification for recurring classes

---

## Error Handling Strategy

### Levels:
1. **Graceful Degradation**: System continues if Telegram unavailable
2. **Logging**: All errors logged with context
3. **Retry Logic**: Network errors retried
4. **Validation**: Input validation prevents bad data
5. **Safe Defaults**: Missing config uses defaults

### Critical Paths:
- Main loop: Try-catch prevents crash
- Telegram API: Timeout + error logging
- JSON operations: Validate before write
- Time parsing: Return None on error

---

## Performance Characteristics

### Resource Usage:
- **Memory**: ~50-100 MB
- **CPU**: <1% (spikes at check intervals)
- **Network**: Minimal (only Telegram API calls)
- **Disk**: <1 MB (JSON files)

### Scalability:
- **Classes**: Handles 50+ classes efficiently
- **Notifications**: Rate-limited by Telegram (30 msg/sec)
- **Storage**: JSON suitable for personal use
- **For large scale**: Migrate to database

---

## Security Considerations

### Credentials:
- Never hardcoded
- Environment variables only
- Not logged anywhere

### Data:
- Local JSON files (no cloud sync by default)
- No sensitive data stored
- Telegram chat private by default

### API:
- Read-only Telegram access
- No write to external services
- Minimal attack surface

---

## Testing Strategy

### Unit Tests:
- `test_system.py`: Component validation
- Tests storage, utils, scheduler, engine
- Mock Telegram for testing

### Integration:
- `cli.py test`: End-to-end Telegram test
- `cli.py status`: System health check

### Manual:
- Run test_system.py before deployment
- Use cli.py for functional testing
- Monitor logs for runtime errors

---

## Extension Points

### Easy Extensions:
1. **Additional notification types**: Modify notifier.py
2. **New calculation factors**: Adjust engine.py
3. **Different storage**: Replace storage.py
4. **Web dashboard**: Add Flask/FastAPI frontend
5. **Multiple users**: Add user_id to data model

### Architecture Supports:
- Pluggable storage backends
- Multiple notification channels
- Custom calculation algorithms
- Event-driven enhancements

---

## Design Principles

1. **Separation of Concerns**: Each module has single responsibility
2. **DRY**: Common code in utils
3. **Configuration Over Code**: Settings in config.py
4. **Fail Gracefully**: Never crash on external failures
5. **Logging**: Comprehensive activity tracking
6. **Testability**: Modular design enables testing
7. **Simplicity**: Prefer simple over clever

---

## Future Roadmap

### Phase 1 (Current):
- ✓ Core functionality
- ✓ Telegram integration
- ✓ JSON storage

### Phase 2:
- Database backend (SQLite/PostgreSQL)
- Web dashboard
- Mobile app

### Phase 3:
- Machine learning for target optimization
- Calendar integration
- Study session tracker

---

This architecture provides a solid foundation for a production-ready personal productivity system while remaining simple enough for individual deployment and maintenance.
