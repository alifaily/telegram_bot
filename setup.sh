#!/bin/bash

# Telegram Bot Deployment Setup Script
# This script helps you set up your bot for deployment

echo "🤖 Telegram Bot Deployment Setup"
echo "================================"

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo "❌ Git is not installed. Please install Git first."
    exit 1
fi

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

echo "✅ Prerequisites check passed"

# Create .github/workflows directory if it doesn't exist
mkdir -p .github/workflows

echo ""
echo "📁 Files to upload to GitHub:"
echo "├── telegram_bot.py"
echo "├── api_client.py"
echo "├── order_parser.py"
echo "├── config.py"
echo "├── requirements.txt"
echo "├── deploy.py"
echo "├── .github/workflows/bot.yml"
echo "├── README.md"
echo "└── DEPLOYMENT.md"

echo ""
echo "🚀 Next steps:"
echo "1. Create a GitHub repository"
echo "2. Upload these files to your repository"
echo "3. Set up GitHub Secrets with your bot token"
echo "4. Run the workflow to deploy"

echo ""
echo "📖 For detailed instructions, see DEPLOYMENT.md"
echo "📚 For help, see README.md"

echo ""
echo "🔑 Don't forget to:"
echo "- Get your bot token from @BotFather"
echo "- Make your repository PUBLIC (required for free GitHub Actions)"
echo "- Set TELEGRAM_BOT_TOKEN in GitHub Secrets"

echo ""
echo "✅ Setup complete! Follow the deployment guide to deploy your bot." 