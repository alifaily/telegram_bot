# config.py
import json
import os
from typing import Optional, Dict, Any
from datetime import datetime

# IMPORTANT: Replace "YOUR_TELEGRAM_BOT_TOKEN" with the new token you get from BotFather.
TELEGRAM_BOT_TOKEN = "8433355554:AAH0ydBeHsHN9U-m_fh91LJ34Lml0uMZfEM"

# Your API endpoint URL from the curl command
API_URL = "https://api.tryboxy.com/api/v1/merchants/orders/request"

# File to store user credentials persistently
CREDENTIALS_FILE = "user_credentials.json"

# Default values for orders
DEFAULT_ORDER_SETTINGS = {
    "is_fragile": False,
    "ready_to_pick_up": False,
    "fee_customer_payable": None,
    "shipment_fee_type": "BY_MERCHANT",
    "payment_type": "COLLECT_ON_DELIVERY",
    "pick_up_type": "PICK_UP",
    "saved_pick_up_address_uid": "01K1HBVMWTBNWQYJWEQETNVV4W",
    "size": "M",
    "province_code": "BGD"
}

def load_credentials() -> Dict[str, Dict[str, str]]:
    """Load credentials from file."""
    if os.path.exists(CREDENTIALS_FILE):
        try:
            with open(CREDENTIALS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}
    return {}

def save_credentials(credentials: Dict[str, Dict[str, str]]) -> None:
    """Save credentials to file."""
    with open(CREDENTIALS_FILE, 'w', encoding='utf-8') as f:
        json.dump(credentials, f, ensure_ascii=False, indent=2)

def set_credentials(chat_id: int, api_key: str, api_secret: str) -> None:
    """Save API credentials for a user."""
    credentials = load_credentials()
    credentials[str(chat_id)] = {
        'api_key': api_key,
        'api_secret': api_secret,
        'telegram_id': chat_id,
        'login_time': datetime.now().isoformat()
    }
    save_credentials(credentials)

def get_credentials(chat_id: int) -> Optional[Dict[str, str]]:
    """Get API credentials for a user."""
    credentials = load_credentials()
    user_creds = credentials.get(str(chat_id))
    if user_creds:
        return {
            'api_key': user_creds['api_key'],
            'api_secret': user_creds['api_secret']
        }
    return None

def is_user_logged_in(chat_id: int) -> bool:
    """Check if user is already logged in."""
    credentials = load_credentials()
    return str(chat_id) in credentials

def get_user_info(chat_id: int) -> Optional[Dict[str, Any]]:
    """Get full user information including login time."""
    credentials = load_credentials()
    return credentials.get(str(chat_id))

def delete_credentials(chat_id: int) -> bool:
    """Deletes user credentials."""
    credentials = load_credentials()
    if str(chat_id) in credentials:
        del credentials[str(chat_id)]
        save_credentials(credentials)
        return True
    return False

def get_default_order_settings() -> Dict[str, Any]:
    """Get default order settings."""
    return DEFAULT_ORDER_SETTINGS.copy()