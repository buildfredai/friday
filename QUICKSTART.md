# Quick Start Guide

Get the Adaptive Study System running in 5 minutes.

## Step 1: Install Dependencies

```bash
cd adaptive_study_system
pip install -r requirements.txt
```

## Step 2: Get Telegram Credentials

### Create Bot
1. Open Telegram and search for `@BotFather`
2. Send `/newbot`
3. Follow instructions to create your bot
4. Copy the bot token (looks like: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### Get Chat ID
1. Search for `@userinfobot` on Telegram
2. Send `/start`
3. Copy your ID (a number like: `123456789`)

## Step 3: Configure Environment

```bash
export TELEGRAM_BOT_TOKEN="your_bot_token_here"
export TELEGRAM_CHAT_ID="your_chat_id_here"
```

Or create a `.env` file:
```bash
cp .env.example .env
nano .env  # Edit and add your credentials
```

## Step 4: Test Connection

```bash
python cli.py test
```

You should receive a test message on Telegram.

## Step 5: Add Your Classes

```bash
# Add classes for your schedule
python cli.py class add monday "Engineering Mathematics II" 09:00 11:00
python cli.py class add monday "Data Structures" 14:00 16:00
python cli.py class add tuesday "Database Systems" 10:00 12:00
```

View your schedule:
```bash
python cli.py class list
```

## Step 6: Set Your Study Progress

```bash
# Set how many hours you've studied this week
python cli.py study set 10
```

## Step 7: Check Today's Target

```bash
python cli.py study target
```

## Step 8: Run the System

```bash
python main.py
```

The system is now running and will:
- Send class reminders 10 minutes before each class
- Send daily study target at 6:00 AM
- Automatically adjust targets based on your schedule

## Common Commands

### Update Study Hours
```bash
python cli.py study add 3  # Add 3 hours to your total
```

### Mark Holiday
```bash
python cli.py holiday add 2026-04-10
```

### Cancel a Class
```bash
python cli.py class cancel 2026-04-08 "Data Structures" 14:00
```

### Check Status
```bash
python cli.py status
```

### View Progress
```bash
python cli.py study progress
```

## Tips

1. **Update your study hours regularly** for accurate targets
2. **Mark holidays in advance** so the system redistributes workload
3. **Check logs** if something doesn't work: `tail -f adaptive_study_system.log`
4. **Run in background** on a server for 24/7 operation

## Troubleshooting

**Not receiving notifications?**
- Check `.env` has correct credentials
- Verify bot token with `python cli.py test`
- Ensure system is running (`python main.py`)

**Wrong study target?**
- Check your completed hours: `python cli.py study progress`
- Verify class schedule: `python cli.py class list`
- Check holidays: `python cli.py holiday list`

## Next Steps

- Deploy to a cloud server (see README.md)
- Set up as a systemd service (see adaptive-study.service)
- Customize notification times in config.py

---

You're all set! The system will now help you stay on track with your studies.
