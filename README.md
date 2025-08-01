# Telegram Order Bot

A Telegram bot that integrates with a delivery API to create orders. Users can log in with their API credentials and send order details in Arabic text format.

## Features

- 🔐 **Secure API Credential Management** - Store and validate API credentials
- 📱 **Interactive Telegram Interface** - Easy-to-use buttons and commands
- 🌍 **Arabic Language Support** - Full Arabic interface and order parsing
- 📞 **Phone Number Formatting** - Automatic country code formatting
- 🔄 **Auto-restart Capability** - Handles crashes and restarts automatically
- 📊 **Status Monitoring** - Check connection status and user info
- 🛡️ **Error Handling** - Comprehensive error handling and user feedback

## Quick Start

### 1. Get Your Telegram Bot Token

1. Message [@BotFather](https://t.me/botfather) on Telegram
2. Send `/newbot`
3. Follow the instructions to create your bot
4. Copy the bot token (looks like: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### 2. Deploy to GitHub Actions

#### Step 1: Create GitHub Repository

1. Go to [GitHub](https://github.com) and create a new repository
2. Name it something like `telegram-order-bot`
3. Make it **Public** (required for free GitHub Actions)

#### Step 2: Upload Your Code

1. Clone your repository locally:
```bash
git clone https://github.com/YOUR_USERNAME/telegram-order-bot.git
cd telegram-order-bot
```

2. Copy all your bot files to this directory:
   - `telegram_bot.py`
   - `api_client.py`
   - `order_parser.py`
   - `config.py`
   - `requirements.txt`
   - `deploy.py`
   - `.github/workflows/bot.yml`

3. Commit and push your code:
```bash
git add .
git commit -m "Initial bot deployment"
git push origin main
```

#### Step 3: Set Up GitHub Secrets

1. Go to your repository on GitHub
2. Click **Settings** → **Secrets and variables** → **Actions**
3. Click **New repository secret**
4. Name: `TELEGRAM_BOT_TOKEN`
5. Value: Your bot token from Step 1
6. Click **Add secret**

#### Step 4: Deploy

1. Go to **Actions** tab in your repository
2. Click on **Deploy Telegram Bot** workflow
3. Click **Run workflow** → **Run workflow**
4. The bot will start running on GitHub's servers

### 3. Test Your Bot

1. Find your bot on Telegram (using the username you created)
2. Send `/start` to begin
3. Follow the login process to add your API credentials
4. Send an order in the specified format

## Order Format

Send orders in this exact format:

```
الاسم: أحمد محمد
الهاتف: 07700000000
العنوان: ساحه بیروت ، بغداد
المنطقة: شارع فلسطين
الوصف: طلب ملابس
المنتجات:
- تي شيرت, الكمية: 2, السعر: 25000
- بنطلون جينز, الكمية: 1, السعر: 45000
```

## Bot Commands

- `/start` - Start the bot and show main menu
- `/help` - Show help and order format
- `/login` - Login with API credentials
- `/logout` - Logout and clear credentials
- `/status` - Check connection status

## Features Explained

### 🔐 Credential Validation
- Tests API credentials before saving
- Validates connection to API server
- Provides detailed error messages

### 📱 Smart Interface
- Different menus for logged-in vs non-logged-in users
- Interactive buttons for all actions
- Automatic welcome message for new users

### 🌍 Arabic Support
- Full Arabic interface
- Parses Arabic order text
- Handles Arabic phone numbers and addresses

### 📞 Phone Number Formatting
- Automatically adds country code 964
- Supports multiple input formats:
  - `07725359227` → `9647725359227`
  - `9647725359227` → `9647725359227` (unchanged)
  - `7725359227` → `9647725359227`

### 🔄 Auto-restart
- Handles crashes gracefully
- Restarts automatically on errors
- Exponential backoff to prevent spam

## File Structure

```
telegram-order-bot/
├── telegram_bot.py          # Main bot logic
├── api_client.py            # API communication
├── order_parser.py          # Order text parsing
├── config.py               # Configuration and credentials
├── deploy.py               # Deployment script
├── requirements.txt         # Python dependencies
├── .github/workflows/
│   └── bot.yml            # GitHub Actions workflow
└── README.md              # This file
```

## Troubleshooting

### Bot Not Responding
1. Check GitHub Actions logs for errors
2. Verify your bot token is correct
3. Make sure the bot is not blocked by users

### API Connection Issues
1. Verify your API credentials are correct
2. Check if the API server is accessible
3. Use the "Test Connection" button in the bot

### Order Parsing Issues
1. Make sure you're using the exact format
2. Check that all required fields are present
3. Verify phone number format

## Monitoring

### GitHub Actions Logs
1. Go to your repository → Actions
2. Click on the latest workflow run
3. View logs for any errors

### Bot Logs
The bot creates detailed logs that you can view in the GitHub Actions output.

## Security Features

- ✅ API credentials are deleted from chat after entry
- ✅ Credentials are validated before saving
- ✅ Secure storage in JSON file
- ✅ No sensitive data in logs

## Support

If you encounter issues:

1. Check the GitHub Actions logs
2. Verify your bot token and API credentials
3. Test the order format with the exact example
4. Use the "Test Connection" feature in the bot

## License

This project is open source and available under the MIT License. 