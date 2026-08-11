import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from config import ADMIN_ID
from utils.replies import get_welcome, get_time_based_reply
from database.db import get_user_first_order

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.chat.send_action(action="typing")
    await asyncio.sleep(0.3)
    
    user_id = update.effective_user.id
    username = update.effective_user.username or "عميل"
    
    context.user_data['username'] = username
    
    first_order = get_user_first_order(user_id)
    if first_order:
        first_date = first_order[0]
        welcome_msg = f"🌟 مرحباً بعودتك {username}! أول طلب لك كان في {first_date}، شكراً لثقتك بنا! ❤️"
    else:
        welcome_msg = f"🌟 أهلاً بك {username}! أنت عميل جديد، خصم 10% على أول طلب! 🎉"
    
    time_reply = get_time_based_reply()
    
    # ====== القائمة الرئيسية (عرضية) ======
    keyboard = [
        # الصف الأول: الخدمات الرئيسية
        [
            InlineKeyboardButton("📱 شحن", callback_data="charge"),
            InlineKeyboardButton("🎮 ألعاب", callback_data="games_charge"),
            InlineKeyboardButton("📱 شحن تطبيقات", callback_data="entertainment"),
        ],
        # الصف الثاني: الخدمات الإضافية
        [
            InlineKeyboardButton("🔄 تلقائي", callback_data="auto_recharge"),
            InlineKeyboardButton("💰 دفع", callback_data="payment_methods"),
            InlineKeyboardButton("📞 دعم", callback_data="support"),
        ],
        # الصف الثالث: حساباتي
        [
            InlineKeyboardButton("📜 طلباتي", callback_data="my_orders"),
            InlineKeyboardButton("🔄 استرداد", callback_data="refund"),
        ],
    ]
    
    if user_id == ADMIN_ID:
        keyboard.append([InlineKeyboardButton("⚙️ لوحة التحكم", callback_data="admin_panel")])
    
    text = (
        f"{welcome_msg}\n"
        f"━━━━━━━━━━━━━━━━━━━\n"
        f"{time_reply}\n\n"
        f"📌 اختر خدمتك المفضلة:"
    )
    
    await update.message.reply_text(
        text,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    await query.message.chat.send_action(action="typing")
    await asyncio.sleep(0.2)
    
    user_id = query.from_user.id
    username = context.user_data.get('username', 'عميل')
    
    # ====== القائمة الرئيسية (عرضية) ======
    keyboard = [
        # الصف الأول: الخدمات الرئيسية
        [
            InlineKeyboardButton("📱 شحن", callback_data="charge"),
            InlineKeyboardButton("🎮 ألعاب", callback_data="games_charge"),
            InlineKeyboardButton("📱 شحن تطبيقات", callback_data="entertainment"),
        ],
        # الصف الثاني: الخدمات الإضافية
        [
            InlineKeyboardButton("🔄 تلقائي", callback_data="auto_recharge"),
            InlineKeyboardButton("💰 دفع", callback_data="payment_methods"),
            InlineKeyboardButton("📞 دعم", callback_data="support"),
        ],
        # الصف الثالث: حساباتي
        [
            InlineKeyboardButton("📜 طلباتي", callback_data="my_orders"),
            InlineKeyboardButton("🔄 استرداد", callback_data="refund"),
        ],
    ]
    
    if user_id == ADMIN_ID:
        keyboard.append([InlineKeyboardButton("⚙️ لوحة التحكم", callback_data="admin_panel")])
    
    await query.edit_message_text(
        f"🌟 اهلاً بك *{username}*!\n━━━━━━━━━━━━━━━━━━━\n📌 اختر خدمتك المفضلة:",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
