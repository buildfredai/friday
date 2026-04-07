# Cloud Deployment Guide

Step-by-step instructions for deploying the Adaptive Study System to cloud platforms.

## Option 1: Railway (Recommended for Beginners)

Railway offers free tier with 500 hours/month and $5 credit.

### Steps:

1. **Create Railway Account**
   - Go to [railway.app](https://railway.app)
   - Sign up with GitHub

2. **Create New Project**
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Authorize Railway to access your GitHub
   - Select your repository

3. **Configure Environment Variables**
   - Go to project settings
   - Click "Variables"
   - Add:
     - `TELEGRAM_BOT_TOKEN` = your bot token
     - `TELEGRAM_CHAT_ID` = your chat ID

4. **Deploy**
   - Railway will automatically detect Python and deploy
   - Wait for deployment to complete
   - Check logs to verify system is running

5. **Monitor**
   - View logs: Click on service → Logs
   - Check metrics: CPU, Memory usage

### Railway CLI (Optional)

Install Railway CLI for easier management:
```bash
npm install -g @railway/cli
railway login
railway link
railway logs
```

---

## Option 2: Render

Render offers free tier with 750 hours/month.

### Steps:

1. **Create Render Account**
   - Go to [render.com](https://render.com)
   - Sign up with GitHub

2. **Create New Background Worker**
   - Dashboard → New → Background Worker
   - Connect repository
   - Name: adaptive-study-system

3. **Configure Build & Deploy**
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python main.py`
   - **Region**: Choose closest to you

4. **Add Environment Variables**
   - Scroll to "Environment Variables"
   - Add:
     - `TELEGRAM_BOT_TOKEN`
     - `TELEGRAM_CHAT_ID`

5. **Deploy**
   - Click "Create Background Worker"
   - Wait for deployment
   - Check logs

6. **Monitor**
   - Logs tab shows real-time output
   - Metrics tab shows resource usage

---

## Option 3: Docker on Any VPS

Works on DigitalOcean, Linode, Vultr, AWS, GCP, Azure, etc.

### Prerequisites:
- VPS with Docker installed
- SSH access

### Steps:

1. **SSH into your server**
   ```bash
   ssh user@your-server-ip
   ```

2. **Clone repository**
   ```bash
   git clone https://github.com/yourusername/adaptive-study-system
   cd adaptive-study-system
   ```

3. **Create .env file**
   ```bash
   nano .env
   ```
   
   Add:
   ```
   TELEGRAM_BOT_TOKEN=your_token_here
   TELEGRAM_CHAT_ID=your_chat_id_here
   ```

4. **Build and run with Docker Compose**
   ```bash
   docker-compose up -d
   ```

5. **Check status**
   ```bash
   docker-compose ps
   docker-compose logs -f
   ```

6. **Auto-restart on boot**
   ```bash
   docker update --restart unless-stopped adaptive-study-system
   ```

### Management Commands:
```bash
# Stop
docker-compose down

# Restart
docker-compose restart

# View logs
docker-compose logs -f

# CLI commands
docker-compose exec adaptive-study python cli.py status
```

---

## Option 4: Systemd Service (Linux VPS)

For running directly on Linux without Docker.

### Steps:

1. **SSH and setup**
   ```bash
   ssh user@your-server
   cd /home/user
   git clone https://github.com/yourusername/adaptive-study-system
   cd adaptive-study-system
   pip install -r requirements.txt
   ```

2. **Configure environment**
   ```bash
   nano .env
   # Add credentials
   ```

3. **Create systemd service**
   ```bash
   sudo cp adaptive-study.service /etc/systemd/system/
   sudo nano /etc/systemd/system/adaptive-study.service
   ```
   
   Edit:
   - Replace `YOUR_USERNAME` with your username
   - Replace `/path/to/adaptive_study_system` with actual path
   - Add your Telegram credentials

4. **Enable and start**
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable adaptive-study.service
   sudo systemctl start adaptive-study.service
   ```

5. **Check status**
   ```bash
   sudo systemctl status adaptive-study.service
   sudo journalctl -u adaptive-study.service -f
   ```

---

## Persistent Data Considerations

### Railway & Render
- ⚠️ Free tiers have ephemeral storage
- Data files reset on restart
- Solutions:
  - Use external storage (S3, Google Drive API)
  - Upgrade to paid tier with persistent volumes
  - Manual backup via CLI before restarts

### VPS & Docker
- ✅ Data persists automatically
- Stored in `./data` directory
- Survives container restarts
- Backup regularly: `cp -r data backup_$(date +%F)`

---

## Cost Comparison

| Platform | Free Tier | Paid Tier | Persistent Storage |
|----------|-----------|-----------|-------------------|
| Railway | 500 hrs/mo + $5 credit | $5/mo | Paid only |
| Render | 750 hrs/mo | $7/mo | Paid only |
| DigitalOcean | $0 | $4/mo | ✓ Included |
| Linode | $0 | $5/mo | ✓ Included |
| Oracle Cloud | Free forever | - | ✓ Included |

**Recommendation**: 
- **Beginners**: Railway or Render (easiest)
- **Budget**: Oracle Cloud Free Tier
- **Full control**: DigitalOcean/Linode

---

## Monitoring

### Check if system is running:
```bash
# Railway
railway logs

# Render
# Use web dashboard → Logs

# Docker
docker-compose logs -f

# Systemd
sudo journalctl -u adaptive-study.service -f
```

### Test notifications:
```bash
python cli.py test
```

### View status:
```bash
python cli.py status
```

---

## Troubleshooting

### System not starting
1. Check logs for errors
2. Verify Python version (3.8+)
3. Ensure all dependencies installed

### No notifications received
1. Verify credentials: `python cli.py test`
2. Check Telegram bot is not blocked
3. Verify chat ID is correct

### High memory usage
- Expected: 50-100 MB
- If higher: Check for log file size
- Rotate logs regularly

---

## Security Best Practices

1. **Never commit .env to Git**
   - Already in .gitignore
   - Always use environment variables

2. **Restrict bot access**
   - Only you should have chat access
   - Don't share bot token

3. **Regular updates**
   ```bash
   git pull
   pip install -r requirements.txt --upgrade
   # Restart service
   ```

4. **Backup data regularly**
   ```bash
   python maintenance.py  # Option 1
   ```

---

## Support

If you encounter issues:
1. Check system logs
2. Run test script: `python test_system.py`
3. Verify configuration files in `data/`
4. Test Telegram connection: `python cli.py test`
