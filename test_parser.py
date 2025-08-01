#!/usr/bin/env python3
"""
Test script for the order parser
Run this to test if your order text parsing works correctly
"""

from order_parser import parse_order_text, validate_order_data, format_phone_number

def test_phone_formatting():
    """Test phone number formatting."""
    test_cases = [
        ("07725359227", "9647725359227"),  # 11 digits starting with 0
        ("9647725359227", "9647725359227"),  # Already formatted
        ("7725359227", "9647725359227"),  # 10 digits without 964
        ("12345678901", "12345678901"),  # 11 digits not starting with 0
        ("1234567890", "9641234567890"),  # 10 digits
    ]
    
    print("🧪 Testing phone number formatting:")
    for input_phone, expected in test_cases:
        result = format_phone_number(input_phone)
        status = "✅" if result == expected else "❌"
        print(f"  {status} {input_phone} → {result} (expected: {expected})")

def test_order_parsing():
    """Test order parsing with different phone formats."""
    
    # Test case 1: Phone starting with 0
    order1 = """
الاسم: أحمد محمد
الهاتف: 07725359227
العنوان: ساحه بیروت ، بغداد
المنطقة: شارع فلسطين
الوصف: طلب ملابس
المنتجات:
- تي شيرت, الكمية: 2, السعر: 25000
- بنطلون جينز, الكمية: 1, السعر: 45000
"""
    
    # Test case 2: Phone already with 964
    order2 = """
الاسم: فاطمة علي
الهاتف: 9647725359227
العنوان: شارع 14  رمضان، بغداد
المنطقة: المنصور
الوصف: طلب إلكترونيات
المنتجات:
- لابتوب, الكمية: 1, السعر: 1500000
- سماعات, الكمية: 2, السعر: 50000
"""
    
    # Test case 3: Phone with 10 digits
    order3 = """
الاسم: محمد أحمد
الهاتف: 7725359227
العنوان: شارع الکورنیش ، البصرة
المنطقة: البصرة
الوصف: طلب كتب
المنتجات:
- كتاب برمجة, الكمية: 3, السعر: 35000
- قلم جاف, الكمية: 5, السعر: 2000
"""
    
    test_cases = [
        ("Phone starting with 0", order1),
        ("Phone with 964 prefix", order2),
        ("Phone with 10 digits", order3),
    ]
    
    print("\n🧪 Testing order parsing with phone formatting:")
    for test_name, order_text in test_cases:
        result = parse_order_text(order_text)
        if result:
            phone = result.get('phone', 'N/A')
            print(f"  ✅ {test_name}: {phone}")
        else:
            print(f"  ❌ {test_name}: Failed to parse")

def test_invalid_orders():
    """Test invalid order formats."""
    
    invalid_orders = [
        # Missing phone
        """
الاسم: أحمد محمد
العنوان: ساحه بیروت ، بغداد
المنطقة: شارع فلسطين
المنتجات:
- تي شيرت, الكمية: 2, السعر: 25000
""",
        # Missing products
        """
الاسم: أحمد محمد
الهاتف: 07725359227
العنوان: ساحه بیروت ، بغداد
المنطقة: شارع فلسطين
""",
        # Invalid phone format
        """
الاسم: أحمد محمد
الهاتف: abc123
العنوان: ساحه بیروت ، بغداد
المنطقة: شارع فلسطين
المنتجات:
- تي شيرت, الكمية: 2, السعر: 25000
""",
    ]
    
    print("\n🧪 Testing invalid orders:")
    for i, order_text in enumerate(invalid_orders, 1):
        result = parse_order_text(order_text)
        if result is None:
            print(f"  ✅ Invalid order {i}: Correctly rejected")
        else:
            print(f"  ❌ Invalid order {i}: Should have been rejected")

if __name__ == "__main__":
    print("🚀 Starting parser tests...\n")
    
    # Test phone formatting
    test_phone_formatting()
    
    # Test order parsing
    test_order_parsing()
    
    # Test invalid orders
    test_invalid_orders()
    
    print("\n✅ Testing completed!")
    print("\n💡 To test with your API, run the bot and send a real order.") 