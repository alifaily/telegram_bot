# order_parser.py
import re
import json
from typing import Dict, List, Optional, Any
import config

def format_phone_number(phone: str) -> str:
    """
    Format phone number to include country code 964.
    
    Rules:
    - If number starts with 964 and has 13 digits: keep as is
    - If number starts with 0 and has 11 digits: remove 0 and add 964
    - If number has 10 digits and doesn't start with 964: add 964
    - Otherwise: return as is
    """
    # Remove any spaces or special characters
    phone = re.sub(r'[^\d]', '', phone.strip())
    
    # Check if the phone number contains only digits
    if not phone.isdigit():
        return phone  # Return original if not all digits
    
    # If already has 964 prefix and is 13 digits, return as is
    if phone.startswith('964') and len(phone) == 13:
        return phone
    
    # If starts with 0 and has 11 digits, remove 0 and add 964
    if phone.startswith('0') and len(phone) == 11:
        return '964' + phone[1:]
    
    # If has 10 digits and doesn't start with 964, add 964
    if len(phone) == 10 and not phone.startswith('964'):
        return '964' + phone
    
    # Otherwise return as is
    return phone

def parse_products(products_text: str) -> List[Dict[str, Any]]:
    """
    Parse products from text into list of product dictionaries.
    
    Supports multiple formats:
    - "product, quantity: 2, price: 1000"
    - "product - quantity: 2 - price: 1000"
    - "product | quantity: 2 | price: 1000"
    - "product quantity: 2 price: 1000"
    """
    products = []
    lines = products_text.strip().split('\n')
    
    for line in lines:
        line = line.strip()
        if not line.startswith('-'):
            continue
            
        # Remove the leading dash
        product_line = line[1:].strip()
        
        # Try different separators
        separators = [',', '-', '|']
        parts = None
        
        for sep in separators:
            if sep in product_line:
                parts = [p.strip() for p in product_line.split(sep)]
                break
        
        if not parts:
            # If no separators found, try to parse by keywords
            parts = [product_line]
        
        if len(parts) >= 1:
            title = parts[0].strip()
            quantity = 1
            price = 0
            
            # Look for quantity and price in the parts
            for part in parts[1:]:
                part = part.strip().lower()
                if 'الكمية:' in part or 'quantity:' in part:
                    try:
                        quantity = int(re.search(r'\d+', part).group())
                    except:
                        quantity = 1
                elif 'السعر:' in part or 'price:' in part:
                    try:
                        price = int(re.search(r'\d+', part).group())
                    except:
                        price = 0
            
            products.append({
                "title": title,
                "price": price,
                "quantity": quantity
            })
    
    return products

def validate_order_data(order_data: Dict[str, Any]) -> bool:
    """
    Validate that all required fields are present in the order data.
    """
    # Check if contact object exists and has required fields
    contact = order_data.get('contact', {})
    if not contact:
        return False
    
    required_contact_fields = ['full_name', 'phone', 'address_text', 'region_name']
    for field in required_contact_fields:
        if not contact.get(field):
            return False
    
    # Check if products list is not empty
    if not order_data.get('products') or len(order_data['products']) == 0:
        return False
    
    return True

def parse_order_text(text: str) -> Optional[Dict[str, Any]]:
    """
    Parse Arabic text message into structured order data.
    
    Expected format:
    الاسم: [name]
    الهاتف: [phone]
    العنوان: [address]
    المنطقة: [region]
    الوصف: [description] (optional)
    المنتجات:
    - [product1], الكمية: [qty], السعر: [price]
    - [product2], الكمية: [qty], السعر: [price]
    """
    # Normalize line endings
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    
    # Extract main fields using regex
    name_match = re.search(r'الاسم:\s*(.+)', text, re.MULTILINE)
    phone_match = re.search(r'الهاتف:\s*(.+)', text, re.MULTILINE)
    address_match = re.search(r'العنوان:\s*(.+)', text, re.MULTILINE)
    region_match = re.search(r'المنطقة:\s*(.+)', text, re.MULTILINE)
    description_match = re.search(r'الوصف:\s*(.+)', text, re.MULTILINE)
    custom_id_match = re.search(r'الرقم_المخصص:\s*(.+)', text, re.MULTILINE)
    
    if not all([name_match, phone_match, address_match, region_match]):
        return None
    
    # Extract products section
    products_start = text.find('المنتجات:')
    if products_start == -1:
        return None
    
    products_text = text[products_start + len('المنتجات:'):]
    products = parse_products(products_text)
    
    if not products:
        return None
    
    # Format phone number
    phone = format_phone_number(phone_match.group(1).strip())
    
    # Get default order settings
    default_settings = config.get_default_order_settings()
    
    # Build order data with proper contact structure
    order_data = {
        "description": description_match.group(1).strip() if description_match else "Order from Telegram",
        "products": products,
        "contact": {
            "full_name": name_match.group(1).strip(),
            "phone": phone,
            "address_text": address_match.group(1).strip(),
            "region_name": region_match.group(1).strip(),
            "secondary_phone": None,
            "email": None,
            "province_code": default_settings["province_code"]
        },
        **default_settings  # Include all default settings
    }
    
    # Add optional fields if present
    if custom_id_match:
        order_data["custom_id"] = custom_id_match.group(1).strip()
    
    return order_data
