import os
import sqlite3
from typing import Optional, Dict, Any
from datetime import datetime
from base64 import b64encode, b64decode

# Get Telegram token from environment variable
TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN')

# Your API endpoint URL
API_URL = "https://api.tryboxy.com/api/v1/merchants/orders/request"

# Database file path
DB_FILE = "user_data.db"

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

def init_db():
    """Initialize the database."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS user_credentials
        (telegram_id TEXT PRIMARY KEY,
         api_key TEXT,
         api_secret TEXT,
         login_time TEXT)
    ''')
    conn.commit()
    conn.close()

def encrypt_value(value: str) -> str:
    """Simple encryption for storing sensitive data."""
    return b64encode(value.encode()).decode()

def decrypt_value(value: str) -> str:
    """Decrypt stored sensitive data."""
    return b64decode(value.encode()).decode()

def set_credentials(chat_id: int, api_key: str, api_secret: str) -> None:
    """Save API credentials for a user."""
    init_db()
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('INSERT OR REPLACE INTO user_credentials VALUES (?, ?, ?, ?)',
              (str(chat_id),
               encrypt_value(api_key),
               encrypt_value(api_secret),
               datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_credentials(chat_id: int) -> Optional[Dict[str, str]]:
    """Get API credentials for a user."""
    init_db()
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('SELECT api_key, api_secret FROM user_credentials WHERE telegram_id = ?',
              (str(chat_id),))
    result = c.fetchone()
    conn.close()
    
    if result:
        return {
            'api_key': decrypt_value(result[0]),
            'api_secret': decrypt_value(result[1])
        }
    return None

def is_user_logged_in(chat_id: int) -> bool:
    """Check if user is already logged in."""
    init_db()
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('SELECT 1 FROM user_credentials WHERE telegram_id = ?', (str(chat_id),))
    result = c.fetchone() is not None
    conn.close()
    return result

def get_user_info(chat_id: int) -> Optional[Dict[str, Any]]:
    """Get full user information including login time."""
    init_db()
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('SELECT * FROM user_credentials WHERE telegram_id = ?', (str(chat_id),))
    result = c.fetchone()
    conn.close()
    
    if result:
        return {
            'telegram_id': result[0],
            'api_key': decrypt_value(result[1]),
            'api_secret': decrypt_value(result[2]),
            'login_time': result[3]
        }
    return None

def delete_credentials(chat_id: int) -> bool:
    """Delete user credentials."""
    init_db()
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('DELETE FROM user_credentials WHERE telegram_id = ?', (str(chat_id),))
    deleted = c.rowcount > 0
    conn.commit()
    conn.close()
    return deleted

def get_default_order_settings() -> Dict[str, Any]:
    """Get default order settings."""
    return DEFAULT_ORDER_SETTINGS.copy()