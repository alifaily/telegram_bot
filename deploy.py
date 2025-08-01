#!/usr/bin/env python3
"""
Deployment script for Telegram Bot
This script runs the bot with proper error handling and restart capabilities
"""

import os
import sys
import time
import logging
import signal
import subprocess
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

def signal_handler(signum, frame):
    """Handle shutdown signals gracefully."""
    logger.info(f"Received signal {signum}, shutting down gracefully...")
    sys.exit(0)

def run_bot():
    """Run the bot with error handling and restart capabilities."""
    max_restarts = 10
    restart_count = 0
    restart_delay = 5  # seconds
    
    while restart_count < max_restarts:
        try:
            logger.info(f"Starting bot (attempt {restart_count + 1}/{max_restarts})")
            
            # Run the bot
            process = subprocess.Popen(
                [sys.executable, 'telegram_bot.py'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Monitor the process
            while process.poll() is None:
                time.sleep(1)
            
            # Check if process exited with error
            if process.returncode != 0:
                stdout, stderr = process.communicate()
                logger.error(f"Bot process exited with code {process.returncode}")
                if stdout:
                    logger.error(f"STDOUT: {stdout}")
                if stderr:
                    logger.error(f"STDERR: {stderr}")
                
                restart_count += 1
                if restart_count < max_restarts:
                    logger.info(f"Restarting bot in {restart_delay} seconds...")
                    time.sleep(restart_delay)
                    restart_delay = min(restart_delay * 2, 60)  # Exponential backoff
                else:
                    logger.error("Max restart attempts reached, exiting...")
                    break
            else:
                logger.info("Bot process exited normally")
                break
                
        except KeyboardInterrupt:
            logger.info("Received keyboard interrupt, shutting down...")
            break
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            restart_count += 1
            if restart_count < max_restarts:
                logger.info(f"Restarting bot in {restart_delay} seconds...")
                time.sleep(restart_delay)
            else:
                logger.error("Max restart attempts reached, exiting...")
                break

def main():
    """Main deployment function."""
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Check if required environment variables are set
    bot_token = os.environ.get('TELEGRAM_BOT_TOKEN')
    if not bot_token or bot_token == 'YOUR_TELEGRAM_BOT_TOKEN':
        logger.error("TELEGRAM_BOT_TOKEN environment variable not set!")
        logger.error("Please set the TELEGRAM_BOT_TOKEN environment variable")
        sys.exit(1)
    
    # Check if required files exist
    required_files = ['telegram_bot.py', 'config.py', 'api_client.py', 'order_parser.py']
    for file in required_files:
        if not Path(file).exists():
            logger.error(f"Required file {file} not found!")
            sys.exit(1)
    
    logger.info("Starting Telegram Bot deployment...")
    logger.info(f"Python version: {sys.version}")
    logger.info(f"Working directory: {os.getcwd()}")
    
    # Run the bot
    run_bot()

if __name__ == "__main__":
    main() 






