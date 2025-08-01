# telegram_bot.py
import logging
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler, CallbackQueryHandler

import config
from api_client import post_order, test_api_credentials
from order_parser import parse_order_text, validate_order_data

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a message when the command /start is issued."""
    chat_id = update.message.chat_id
    
    # Check if user is already logged in
    if config.is_user_logged_in(chat_id):
        # User is logged in - show order and status buttons
        keyboard = [
            [InlineKeyboardButton("📦 إضافة طلب جديد", callback_data="new_order")],
            [InlineKeyboardButton("📊 حالة الاتصال", callback_data="status")],
            [InlineKeyboardButton("🚪 تسجيل الخروج", callback_data="logout")],
            [InlineKeyboardButton("📋 المساعدة", callback_data="help")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "مرحباً بك في بوت الطلبات! 🛒\n\n"
            "✅ **أنت مسجل الدخول بالفعل**\n"
            "يمكنك إضافة طلبات جديدة أو التحقق من حالة الاتصال.",
            reply_markup=reply_markup
        )
    else:
        # User is not logged in - show login button
        keyboard = [
            [InlineKeyboardButton("🔑 تسجيل الدخول", callback_data="login")],
            [InlineKeyboardButton("📋 المساعدة", callback_data="help")],
            [InlineKeyboardButton("📊 حالة الاتصال", callback_data="status")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "مرحباً بك في بوت الطلبات! 🛒\n\n"
            "اختر من الأزرار أدناه للبدء:",
            reply_markup=reply_markup
        )

async def welcome_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send welcome message when user joins the chat."""
    # Create inline keyboard
    keyboard = [
        [InlineKeyboardButton("🚀 ابدأ الآن", callback_data="start")],
        [InlineKeyboardButton("📋 المساعدة", callback_data="help")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "مرحباً بك في بوت الطلبات! 🛒\n\n"
        "اضغط على زر 'ابدأ الآن' للبدء في استخدام البوت.",
        reply_markup=reply_markup
    )

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle button callbacks."""
    query = update.callback_query
    await query.answer()
    
    # Create a fake update object with the message from the callback query
    class FakeUpdate:
        def __init__(self, message):
            self.message = message
            self.callback_query = query
    
    # Use the message from the callback query
    fake_update = FakeUpdate(query.message)
    
    if query.data == "login":
        # Send a new message to start the login process
        await query.message.reply_text(
            "🔑 **إدخال بيانات API**\n\n"
            "يرجى إرسال API Key الخاص بك.\n"
            "يمكنك إلغاء العملية في أي وقت باستخدام `/cancel`",
            parse_mode='Markdown'
        )
        # Set the conversation state
        context.user_data['login_state'] = 'waiting_for_key'
    elif query.data == "help":
        await help_command(fake_update, context)
    elif query.data == "status":
        await status_command(fake_update, context)
    elif query.data == "logout":
        await logout_command(fake_update, context)
    elif query.data == "start":
        await start(fake_update, context)
    elif query.data == "cancel_login":
        await cancel(fake_update, context)
    elif query.data == "retry":
        # For retry, just show the main menu
        await start(fake_update, context)
    elif query.data == "new_order":
        # Show order instructions
        await query.message.reply_text(
            "📦 **إضافة طلب جديد**\n\n"
            "أرسل تفاصيل الطلب بالشكل التالي:\n\n"
            "```\n"
            "الاسم: أحمد محمد\n"
            "الهاتف: 07700000000\n"
            "العنوان: ساحه بیروت ، بغداد\n"
            "المنطقة: شارع فلسطين\n"
            "الوصف: طلب ملابس\n"
            "المنتجات:\n"
            "- تي شيرت, الكمية: 2, السعر: 25000\n"
            "- بنطلون جينز, الكمية: 1, السعر: 45000\n"
            "```\n\n"
            "💡 **ملاحظة:** سيتم تنسيق رقم الهاتف تلقائياً لإضافة رمز البلد 964",
            parse_mode='Markdown'
        )
    elif query.data == "test_credentials":
        # Test existing credentials
        chat_id = query.message.chat_id
        credentials = config.get_credentials(chat_id)
        
        if not credentials:
            await query.message.reply_text(
                "❌ **لا توجد بيانات API محفوظة**\n"
                "يرجى تسجيل الدخول أولاً.",
                parse_mode='Markdown'
            )
            return
        
        # Test the credentials
        await query.message.reply_text(
            "⏳ **جاري اختبار الاتصال...**\n"
            "يرجى الانتظار...",
            parse_mode='Markdown'
        )
        
        # Run the credential test in a separate thread
        loop = asyncio.get_event_loop()
        test_result = await loop.run_in_executor(
            None,
            test_api_credentials,
            credentials['api_key'],
            credentials['api_secret']
        )
        
        if test_result["success"]:
            await query.message.reply_text(
                "✅ **الاتصال يعمل بشكل صحيح!**\n\n"
                "🔐 **بيانات API صحيحة**\n"
                "يمكنك إرسال الطلبات بأمان.",
                parse_mode='Markdown'
            )
        else:
            error_message = test_result.get('details', test_result.get('error', 'حدث خطأ غير معروف'))
            
            # Create retry keyboard
            keyboard = [
                [InlineKeyboardButton("🔄 إعادة تسجيل الدخول", callback_data="login")],
                [InlineKeyboardButton("📋 المساعدة", callback_data="help")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.message.reply_text(
                f"❌ **فشل في الاتصال**\n\n"
                f"**الخطأ:** {error_message}\n\n"
                f"يرجى إعادة تسجيل الدخول ببيانات API صحيحة.",
                parse_mode='Markdown',
                reply_markup=reply_markup
            )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a message when the command /help is issued."""
    help_text = """
📋 **دليل الاستخدام:**

1️⃣ **تسجيل الدخول:**
   استخدم `/login` أو اضغط على زر "تسجيل الدخول" لإدخال API Key و API Secret

2️⃣ **إرسال طلب:**
   أرسل تفاصيل الطلب بالشكل التالي:
   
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

3️⃣ **الأوامر المتاحة:**
   - `/start` - بدء البوت
   - `/login` - تسجيل بيانات API
   - `/logout` - حذف بيانات API
   - `/status` - عرض حالة الاتصال
   - `/help` - هذه الرسالة

4️⃣ **إلغاء العملية:**
   استخدم `/cancel` في أي وقت لإلغاء العملية الحالية

💡 **ملاحظة:** سيتم تنسيق رقم الهاتف تلقائياً لإضافة رمز البلد 964
"""
    
    # Create inline keyboard for help
    keyboard = [
        [InlineKeyboardButton("🔑 تسجيل الدخول", callback_data="login")],
        [InlineKeyboardButton("📊 حالة الاتصال", callback_data="status")],
        [InlineKeyboardButton("🏠 العودة للرئيسية", callback_data="start")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(help_text, parse_mode='Markdown', reply_markup=reply_markup)

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Check user's login status."""
    chat_id = update.message.chat_id
    credentials = config.get_credentials(chat_id)
    user_info = config.get_user_info(chat_id)
    
    # Create inline keyboard
    keyboard = [
        [InlineKeyboardButton("🔑 تسجيل الدخول", callback_data="login")],
        [InlineKeyboardButton("🚪 تسجيل الخروج", callback_data="logout")],
        [InlineKeyboardButton("🏠 العودة للرئيسية", callback_data="start")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if credentials and user_info:
        # Format login time
        login_time = user_info.get('login_time', 'غير معروف')
        if login_time != 'غير معروف':
            try:
                from datetime import datetime
                dt = datetime.fromisoformat(login_time)
                login_time = dt.strftime("%Y-%m-%d %H:%M:%S")
            except:
                pass
        
        # Add test credentials button for logged in users
        keyboard = [
            [InlineKeyboardButton("🧪 اختبار الاتصال", callback_data="test_credentials")],
            [InlineKeyboardButton("📦 إضافة طلب جديد", callback_data="new_order")],
            [InlineKeyboardButton("🚪 تسجيل الخروج", callback_data="logout")],
            [InlineKeyboardButton("🏠 العودة للرئيسية", callback_data="start")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        status_text = (
            "✅ **تم تسجيل الدخول بنجاح!**\n\n"
            f"🆔 **معرف التليجرام:** {chat_id}\n"
            f"⏰ **وقت تسجيل الدخول:** {login_time}\n\n"
            "يمكنك الآن إرسال الطلبات أو اختبار الاتصال."
        )
    else:
        status_text = "❌ **لم يتم تسجيل الدخول بعد**\nاستخدم زر تسجيل الدخول لتسجيل بيانات API الخاصة بك."
    
    await update.message.reply_text(status_text, parse_mode='Markdown', reply_markup=reply_markup)

async def logout_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Logout user by deleting their credentials."""
    chat_id = update.message.chat_id
    if config.delete_credentials(chat_id):
        logout_text = "✅ **تم تسجيل الخروج بنجاح!**\nتم حذف بيانات API الخاصة بك."
    else:
        logout_text = "❌ **لم يتم العثور على بيانات تسجيل دخول**\nاستخدم زر تسجيل الدخول لتسجيل الدخول أولاً."
    
    # Create inline keyboard
    keyboard = [
        [InlineKeyboardButton("🔑 تسجيل الدخول", callback_data="login")],
        [InlineKeyboardButton("🏠 العودة للرئيسية", callback_data="start")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(logout_text, parse_mode='Markdown', reply_markup=reply_markup)

# States for conversation
API_KEY, API_SECRET = range(2)

async def login_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Starts the conversation and asks for the API key."""
    logger.info(f"Login started for chat_id: {update.message.chat_id}")
    
    # Create cancel button
    keyboard = [[InlineKeyboardButton("❌ إلغاء", callback_data="cancel_login")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "🔑 **إدخال بيانات API**\n\n"
        "يرجى إرسال API Key الخاص بك.\n"
        "يمكنك إلغاء العملية في أي وقت باستخدام زر الإلغاء.",
        parse_mode='Markdown',
        reply_markup=reply_markup
    )
    return API_KEY

async def receive_api_key(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Saves the API key and asks for the API secret."""
    logger.info(f"Received API key for chat_id: {update.message.chat_id}")
    context.user_data['api_key'] = update.message.text.strip()
    
    # Delete the message with the key for security
    try:
        await update.message.delete()
        logger.info("Deleted message containing API key")
    except Exception as e:
        logger.warning(f"Failed to delete message: {e}")
    
    # Create cancel button
    keyboard = [[InlineKeyboardButton("❌ إلغاء", callback_data="cancel_login")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
        
    await update.message.reply_text(
        "✅ **تم حفظ API Key**\n\n"
        "الآن، يرجى إرسال API Secret الخاص بك.",
        parse_mode='Markdown',
        reply_markup=reply_markup
    )
    return API_SECRET

async def receive_api_secret(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Saves the API secret and ends the conversation."""
    chat_id = update.message.chat_id
    api_key = context.user_data.get('api_key')
    api_secret = update.message.text.strip()

    logger.info(f"Received API secret for chat_id: {chat_id}")

    # Delete the message with the secret for security
    try:
        await update.message.delete()
        logger.info("Deleted message containing API secret")
    except Exception as e:
        logger.warning(f"Failed to delete message: {e}")

    if not api_key:
        logger.error("No API key found in context")
        await update.message.reply_text(
            "❌ **حدث خطأ**\n"
            "يرجى البدء من جديد باستخدام `/login`",
            parse_mode='Markdown'
        )
        return ConversationHandler.END

    # Test the API credentials before saving
    await update.message.reply_text(
        "⏳ **جاري اختبار بيانات API...**\n"
        "يرجى الانتظار...",
        parse_mode='Markdown'
    )
    
    # Run the credential test in a separate thread
    loop = asyncio.get_event_loop()
    test_result = await loop.run_in_executor(
        None,
        test_api_credentials,
        api_key,
        api_secret
    )
    
    if test_result["success"]:
        # Credentials are valid - save them
        config.set_credentials(chat_id, api_key, api_secret)
        
        # Create success keyboard with order button
        keyboard = [
            [InlineKeyboardButton("📦 إضافة طلب جديد", callback_data="new_order")],
            [InlineKeyboardButton("📊 حالة الاتصال", callback_data="status")],
            [InlineKeyboardButton("🏠 العودة للرئيسية", callback_data="start")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "✅ **تم حفظ البيانات بنجاح!**\n\n"
            "🔐 **تم التحقق من صحة بيانات API**\n"
            "يمكنك الآن إرسال الطلبات أو استخدام زر 'إضافة طلب جديد'.",
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
    else:
        # Credentials are invalid
        error_message = test_result.get('details', test_result.get('error', 'حدث خطأ غير معروف'))
        
        # Create retry keyboard
        keyboard = [
            [InlineKeyboardButton("🔄 إعادة المحاولة", callback_data="login")],
            [InlineKeyboardButton("📋 المساعدة", callback_data="help")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            f"❌ **فشل في التحقق من بيانات API**\n\n"
            f"**الخطأ:** {error_message}\n\n"
            f"يرجى التأكد من صحة API Key و API Secret والمحاولة مرة أخرى.",
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
        
        context.user_data.clear()
        return

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancels and ends the conversation."""
    logger.info(f"Login cancelled for chat_id: {update.message.chat_id}")
    
    # Create main menu keyboard
    keyboard = [
        [InlineKeyboardButton("🔑 تسجيل الدخول", callback_data="login")],
        [InlineKeyboardButton("📋 المساعدة", callback_data="help")],
        [InlineKeyboardButton("📊 حالة الاتصال", callback_data="status")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "❌ **تم إلغاء العملية**\n"
        "لم يتم حفظ أي بيانات.",
        parse_mode='Markdown',
        reply_markup=reply_markup
    )
    context.user_data.clear()
    return ConversationHandler.END

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle regular text messages to parse for orders."""
    chat_id = update.message.chat_id
    text = update.message.text
    logger.info(f"Received message from chat_id {chat_id}: '{text}'")
    logger.info(f"Full message length: {len(text)} characters")
    logger.info(f"Message lines: {text.split(chr(10))}")

    # Check if we're in login state
    if context.user_data.get('login_state') == 'waiting_for_key':
        # Handle API key input
        context.user_data['api_key'] = text.strip()
        context.user_data['login_state'] = 'waiting_for_secret'
        
        # Delete the message for security
        try:
            await update.message.delete()
        except:
            pass
            
        await update.message.reply_text(
            "✅ **تم حفظ API Key**\n\n"
            "الآن، يرجى إرسال API Secret الخاص بك.",
            parse_mode='Markdown'
        )
        return
    elif context.user_data.get('login_state') == 'waiting_for_secret':
        # Handle API secret input
        chat_id = update.message.chat_id
        api_key = context.user_data.get('api_key')
        api_secret = text.strip()

        # Delete the message for security
        try:
            await update.message.delete()
        except:
            pass

        if not api_key:
            await update.message.reply_text(
                "❌ **حدث خطأ**\n"
                "يرجى البدء من جديد باستخدام `/login`",
                parse_mode='Markdown'
            )
            context.user_data.clear()
            return

        # Test the API credentials before saving
        await update.message.reply_text(
            "⏳ **جاري اختبار بيانات API...**\n"
            "يرجى الانتظار...",
            parse_mode='Markdown'
        )
        
        # Run the credential test in a separate thread
        loop = asyncio.get_event_loop()
        test_result = await loop.run_in_executor(
            None,
            test_api_credentials,
            api_key,
            api_secret
        )
        
        if test_result["success"]:
            # Credentials are valid - save them
            config.set_credentials(chat_id, api_key, api_secret)
            
            # Create success keyboard with order button
            keyboard = [
                [InlineKeyboardButton("📦 إضافة طلب جديد", callback_data="new_order")],
                [InlineKeyboardButton("📊 حالة الاتصال", callback_data="status")],
                [InlineKeyboardButton("🏠 العودة للرئيسية", callback_data="start")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                "✅ **تم حفظ البيانات بنجاح!**\n\n"
                "🔐 **تم التحقق من صحة بيانات API**\n"
                "يمكنك الآن إرسال الطلبات أو استخدام زر 'إضافة طلب جديد'.",
                parse_mode='Markdown',
                reply_markup=reply_markup
            )
        else:
            # Credentials are invalid
            error_message = test_result.get('details', test_result.get('error', 'حدث خطأ غير معروف'))
            
            # Create retry keyboard
            keyboard = [
                [InlineKeyboardButton("🔄 إعادة المحاولة", callback_data="login")],
                [InlineKeyboardButton("📋 المساعدة", callback_data="help")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                f"❌ **فشل في التحقق من بيانات API**\n\n"
                f"**الخطأ:** {error_message}\n\n"
                f"يرجى التأكد من صحة API Key و API Secret والمحاولة مرة أخرى.",
                parse_mode='Markdown',
                reply_markup=reply_markup
            )
        
        context.user_data.clear()
        return

    # 1. Check if user is authenticated
    credentials = config.get_credentials(chat_id)
    if not credentials:
        logger.warning(f"No credentials found for chat_id {chat_id}")
        
        # Create login keyboard
        keyboard = [
            [InlineKeyboardButton("🔑 تسجيل الدخول", callback_data="login")],
            [InlineKeyboardButton("📋 المساعدة", callback_data="help")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "❌ **لم يتم تسجيل الدخول**\n\n"
            "يرجى استخدام زر تسجيل الدخول لتسجيل بيانات API أولاً.",
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
        return

    logger.info(f"Credentials found for chat_id {chat_id}")

    # 2. Try to parse the message as an order
    logger.info("Attempting to parse order text...")
    logger.info(f"Raw message: {repr(text)}")
    logger.info(f"Message lines: {[repr(line) for line in text.split(chr(10))]}")
    
    order_data = parse_order_text(text)
    
    if not order_data:
        logger.info("Message was not recognized as an order")
        
        # Create help keyboard
        keyboard = [
            [InlineKeyboardButton("📋 المساعدة", callback_data="help")],
            [InlineKeyboardButton("🔑 تسجيل الدخول", callback_data="login")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "❌ **لم أفهم هذا كطلب**\n\n"
            "يرجى التأكد من أن الرسالة تحتوي على تفاصيل الطلب بالشكل الصحيح.\n\n"
            "**الشكل المطلوب:**\n"
            "```\n"
            "الاسم: أحمد محمد\n"
            "الهاتف: 07700000000\n"
            "العنوان: ساحه بیروت ، بغداد\n"
            "المنطقة: شارع فلسطين\n"
            "الوصف: طلب ملابس\n"
            "المنتجات:\n"
            "- تي شيرت, الكمية: 2, السعر: 25000\n"
            "- بنطلون جينز, الكمية: 1, السعر: 45000\n"
            "```\n\n"
            "استخدم زر المساعدة لمعرفة المزيد.",
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
        return

    # 3. Validate the order data
    logger.info(f"Parsed order data: {order_data}")
    if not validate_order_data(order_data):
        logger.warning("Order data validation failed")
        logger.warning(f"Order data structure: {order_data}")
        
        # Create help keyboard
        keyboard = [
            [InlineKeyboardButton("📋 المساعدة", callback_data="help")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "❌ **بيانات الطلب غير مكتملة**\n\n"
            "يرجى التأكد من وجود جميع البيانات المطلوبة:\n"
            "- الاسم\n"
            "- الهاتف\n"
            "- العنوان\n"
            "- المنطقة\n"
            "- المنتجات",
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
        return

    logger.info(f"Successfully parsed order data: {order_data}")

    # 4. Post the order to the API
    await update.message.reply_text(
        "⏳ **جاري معالجة الطلب...**\n"
        "يرجى الانتظار...",
        parse_mode='Markdown'
    )
    logger.info("Posting order to API...")

    # Run the synchronous post_order function in a separate thread to avoid blocking the bot
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(
        None,  # Use the default thread pool executor
        post_order,
        credentials['api_key'],
        credentials['api_secret'],
        order_data
    )

    # 5. Report the result to the user
    if result["success"]:
        logger.info(f"Order created successfully. API Response: {result['data']}")
        
        # Create success keyboard
        keyboard = [
            [InlineKeyboardButton("📊 حالة الاتصال", callback_data="status")],
            [InlineKeyboardButton("🏠 العودة للرئيسية", callback_data="start")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "✅ **تم إنشاء الطلب بنجاح!**",
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
    else:
        error_message = result.get('details', result.get('error', 'حدث خطأ غير معروف'))
        logger.error(f"Failed to create order. Error: {error_message}")
        
        # Create retry keyboard
        keyboard = [
            [InlineKeyboardButton("🔄 إعادة المحاولة", callback_data="retry")],
            [InlineKeyboardButton("📋 المساعدة", callback_data="help")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        # Clean up error message for Telegram
        if isinstance(error_message, dict):
            error_text = "❌ **فشل في إنشاء الطلب**\n\nحدث خطأ في معالجة الطلب. يرجى المحاولة مرة أخرى."
        else:
            error_text = f"❌ **فشل في إنشاء الطلب**\n\n{str(error_message)[:200]}"
        
        await update.message.reply_text(
            error_text,
            parse_mode='Markdown',
            reply_markup=reply_markup
        )

def main() -> None:
    """Start the bot."""
    application = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()

    # Add command handlers first
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("logout", logout_command))
    application.add_handler(CommandHandler("login", login_start))
    
    # Add welcome message handler for new users
    application.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome_message))
    
    # Add callback query handler for buttons
    application.add_handler(CallbackQueryHandler(button_callback))

    # Add message handler for orders and login
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Run the bot until the user presses Ctrl-C
    logger.info("Starting bot...")
    application.run_polling()

if __name__ == "__main__":
    main()
