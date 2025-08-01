# Deployment Guide

## Step-by-Step Deployment to GitHub Actions

### Prerequisites
- GitHub account
- Telegram bot token from @BotFather

### Step 1: Create GitHub Repository

1. Go to [GitHub](https://github.com)
2. Click **New repository**
3. Repository name: `telegram-order-bot`
4. Make it **Public** (required for free GitHub Actions)
5. Click **Create repository**

### Step 2: Upload Your Bot Files

1. Clone your repository:
```bash
git clone https://github.com/YOUR_USERNAME/telegram-order-bot.git
cd telegram-order-bot
```

2. Copy all these files to the repository:
   - `telegram_bot.py`
   - `api_client.py`
   - `order_parser.py`
   - `config.py`
   - `requirements.txt`
   - `deploy.py`
   - `.github/workflows/bot.yml`
   - `README.md`

3. Commit and push:
```bash
git add .
git commit -m "Initial bot deployment"
git push origin main
```

### Step 3: Set Up GitHub Secrets

1. Go to your repository on GitHub
2. Click **Settings** tab
3. Click **Secrets and variables** → **Actions**
4. Click **New repository secret**
5. Name: `TELEGRAM_BOT_TOKEN`
6. Value: Your bot token from @BotFather
7. Click **Add secret**

### Step 4: Deploy the Bot

1. Go to **Actions** tab in your repository
2. You should see **Deploy Telegram Bot** workflow
3. Click **Run workflow** → **Run workflow**
4. The bot will start running on GitHub's servers

### Step 5: Test Your Bot

1. Find your bot on Telegram
2. Send `/start`
3. Follow the login process
4. Test with an order

## Alternative Deployment Options

### Option 1: Railway.app (Recommended)

1. Go to [Railway.app](https://railway.app)
2. Connect your GitHub repository
3. Add environment variable: `TELEGRAM_BOT_TOKEN`
4. Deploy automatically

### Option 2: Heroku

1. Create `Procfile`:
```
worker: python deploy.py
```

2. Deploy to Heroku:
```bash
heroku create your-bot-name
heroku config:set TELEGRAM_BOT_TOKEN=your_token
git push heroku main
```

### Option 3: DigitalOcean App Platform

1. Connect your GitHub repository
2. Set environment variables
3. Deploy with automatic scaling

## Monitoring Your Bot

### GitHub Actions Logs
1. Go to repository → Actions
2. Click on latest workflow run
3. View logs for errors

### Bot Status
- Use `/status` command in your bot
- Check "Test Connection" feature
- Monitor user feedback

## Troubleshooting

### Bot Not Starting
1. Check GitHub Actions logs
2. Verify bot token is correct
3. Ensure repository is public

### Bot Not Responding
1. Check if workflow is running
2. Verify bot token in secrets
3. Check for errors in logs

### API Issues
1. Test connection in bot
2. Verify API credentials
3. Check API server status

## Security Notes

- ✅ Bot token is stored securely in GitHub Secrets
- ✅ API credentials are validated before saving
- ✅ Messages with credentials are deleted
- ✅ No sensitive data in logs

## Cost

- **GitHub Actions**: Free for public repositories
- **Railway**: Free tier available
- **Heroku**: Free tier discontinued, paid plans
- **DigitalOcean**: Paid plans only

## Support

If you need help:
1. Check the logs first
2. Verify all steps were followed
3. Test with simple commands
4. Check bot token and API credentials 