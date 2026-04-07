# Adaptive Study + Class Notification System

A production-ready Python backend system that intelligently manages class reminders and calculates adaptive daily study targets based on your schedule, progress, and commitments.

## Features

### Core Functionality
- **Class Reminders**: Automatic notifications 10 minutes before each class
- **Adaptive Study Targets**: Dynamic calculation based on:
  - Weekly goal (default: 28 hours)
  - Hours already completed
  - Remaining days in week
  - Daily class load
  - Marked holidays
- **Holiday Management**: Mark days as holidays with automatic workload redistribution
- **Schedule Overrides**: Cancel or reschedule individual classes
- **Telegram Integration**: All notifications delivered via Telegram Bot
- **External Tracking**: Log study hours separately, system calculates targets

### Architecture
- **Modular Design**: Clean separation of concerns
- **JSON Storage**: Simple file-based data persistence
- **Error Handling**: Graceful failure recovery
- **Logging**: Comprehensive activity tracking
- **CLI Tool**: Easy management interface

## Project Structure

```
adaptive_study_system/
├── main.py              # Main application loop
├── scheduler.py         # Class schedule management
├── engine.py            # Study target calculation
├── notifier.py          # Telegram notification handler
├── storage.py           # JSON data management
├── utils.py             # Helper functions
├── config.py            # Configuration constants
├── cli.py               # Command-line interface
├── data/
│   ├── schedule.json    # Weekly class timetable
│   ├── overrides.json   # Cancelled/modified classes
│   └── config.json      # System configuration
├── requirements.txt     # Python dependencies
├── .env.example         # Environment variables template
└── README.md           # This file
```

## Installation

### Prerequisites
- Python 3.8 or higher
- Telegram account
- Telegram Bot Token (from @BotFather)

### Setup Steps

1. **Clone or download the project**
   ```bash
   cd adaptive_study_system
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Create Telegram Bot**
   - Open Telegram and search for @BotFather
   - Send `/newbot` and follow instructions
   - Copy the bot token

4. **Get your Chat ID**
   - Search for @userinfobot on Telegram
   - Send `/start`
   - Copy your chat ID (numerical value)

5. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your credentials
   ```

   Your `.env` file should look like:
   ```
   TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
   TELEGRAM_CHAT_ID=123456789
   ```

6. **Test the connection**
   ```bash
   python cli.py test
   ```

## Usage

### Running the System

Start the continuous notification system:
```bash
python main.py
```

The system will:
- Check for class reminders every minute
- Send daily study target at 6:00 AM
- Reset tracking weekly on Monday
- Log all activities

### CLI Management

The CLI tool provides easy management of all features:

#### Class Management

**Add a class:**
```bash
python cli.py class add monday "Engineering Mathematics II" 09:00 11:00
```

**List all classes:**
```bash
python cli.py class list
```

**Remove a class:**
```bash
python cli.py class remove monday "Engineering Mathematics II" 09:00
```

**Cancel a specific class occurrence:**
```bash
python cli.py class cancel 2026-04-07 "Data Structures" 14:00
```

#### Holiday Management

**Mark a day as holiday:**
```bash
python cli.py holiday add 2026-04-10
```

**Remove a holiday:**
```bash
python cli.py holiday remove 2026-04-10
```

**List all holidays:**
```bash
python cli.py holiday list
```

#### Study Tracking

**Set total completed hours:**
```bash
python cli.py study set 15.5
```

**Add study hours:**
```bash
python cli.py study add 3
```

**View weekly progress:**
```bash
python cli.py study progress
```

**Calculate today's target:**
```bash
python cli.py study target
```

#### System Status

**View overall status:**
```bash
python cli.py status
```

**Reset weekly tracking:**
```bash
python cli.py reset
```

## Study Target Calculation Logic

The engine uses a multi-factor algorithm:

### Base Calculation
```
remaining_hours = weekly_target - completed_hours
remaining_days = days_until_sunday - holidays
base_target = remaining_hours / remaining_days
```

### Class Load Adjustment

Days are classified as:
- **Heavy** (6+ hours of class): Target reduced to 70%
- **Moderate** (4-6 hours): Target reduced to 90%
- **Light** (2-4 hours): Target increased to 110%
- **Free** (0-2 hours): Target increased to 130%

### Example

If you have:
- 28 hours weekly target
- 10 hours already completed
- 4 days remaining
- Today has 2 hours of class (light load)

Calculation:
```
base_target = (28 - 10) / 4 = 4.5 hours
adjusted_target = 4.5 * 1.1 = 4.95 hours
```

## Data Files

### schedule.json
Stores weekly class timetable:
```json
{
  "classes": [
    {
      "day": "monday",
      "subject": "Engineering Mathematics II",
      "start_time": "09:00",
      "end_time": "11:00"
    }
  ]
}
```

### config.json
Stores system configuration:
```json
{
  "weekly_target": 28,
  "completed_hours": 15.5,
  "holidays": ["2026-04-10", "2026-04-11"],
  "week_start_date": "2026-04-06",
  "last_daily_notification": "2026-04-07",
  "notified_classes": []
}
```

### overrides.json
Stores temporary schedule changes:
```json
{
  "cancelled": [
    {
      "date": "2026-04-08",
      "subject": "Data Structures",
      "start_time": "14:00"
    }
  ],
  "modified": []
}
```

## Configuration

Edit `config.py` to customize:

- `NOTIFICATION_ADVANCE_MINUTES`: Minutes before class for reminder (default: 10)
- `DAILY_TARGET_NOTIFICATION_HOUR`: Hour to send daily target (default: 6)
- `DEFAULT_WEEKLY_TARGET_HOURS`: Weekly study goal (default: 28)
- `CLASS_LOAD_THRESHOLDS`: Hours to classify day load
- `LOAD_ADJUSTMENTS`: Target adjustment multipliers

## Deployment

### Option 1: Railway

1. Create account at [railway.app](https://railway.app)
2. Create new project
3. Connect GitHub repository or upload code
4. Add environment variables in settings:
   - `TELEGRAM_BOT_TOKEN`
   - `TELEGRAM_CHAT_ID`
5. Deploy

### Option 2: Render

1. Create account at [render.com](https://render.com)
2. Create new "Background Worker"
3. Connect repository
4. Set start command: `python main.py`
5. Add environment variables
6. Deploy

### Option 3: VPS (DigitalOcean, Linode, etc.)

1. SSH into server
2. Install Python 3.8+
3. Clone repository
4. Install dependencies
5. Create systemd service:

```ini
[Unit]
Description=Adaptive Study System
After=network.target

[Service]
Type=simple
User=youruser
WorkingDirectory=/path/to/adaptive_study_system
Environment="TELEGRAM_BOT_TOKEN=your_token"
Environment="TELEGRAM_CHAT_ID=your_chat_id"
ExecStart=/usr/bin/python3 main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

6. Enable and start:
```bash
sudo systemctl enable adaptive-study.service
sudo systemctl start adaptive-study.service
```

## Logging

Logs are written to:
- Console (stdout)
- `adaptive_study_system.log` file

View logs:
```bash
tail -f adaptive_study_system.log
```

## Edge Cases Handled

- **All days marked as holiday**: Target set to 0
- **Weekly target already met**: No additional target
- **No remaining days**: Warning message
- **Overlapping classes**: Validation prevents scheduling
- **Invalid time format**: Graceful error handling
- **Network failures**: Retry logic and logging
- **Missing Telegram credentials**: System runs without notifications

## Troubleshooting

### Notifications not received
1. Check Telegram credentials in `.env`
2. Verify bot token with @BotFather
3. Ensure chat ID is correct (use @userinfobot)
4. Check system logs for errors

### Class reminders not sent
1. Verify system is running (`python main.py`)
2. Check class schedule with `python cli.py class list`
3. Ensure current time is within 10 minutes before class
4. Check `notified_classes` in config.json

### Daily target not sent
1. Check system is running at 6:00 AM
2. Verify `last_daily_notification` in config.json
3. Check system logs

## Contributing

This is a production-ready system designed for personal use. Feel free to modify and extend according to your needs.

## License

MIT License - Free to use and modify

## Support

For issues or questions, check the logs first. Most problems are related to:
- Telegram credentials
- Time zone settings
- JSON file formatting

## Roadmap

Potential future enhancements:
- Database backend (PostgreSQL/SQLite)
- Web dashboard
- Mobile app
- Machine learning for target optimization
- Integration with calendar apps
- Study session timer

---

Built with focus on clean architecture, reliability, and ease of use.
