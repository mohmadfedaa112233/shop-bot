from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from config import ADMIN_ID

async def support(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """قسم الدعم الفني"""
    query = update.callback_query
    await query.answer()
    
    await query.edit_message_text(
        "📞 **الدعم الفني**\n\n"
        "🔹 **للتواصل المباشر:**\n"
        f"💬 تيليغرام: @{ADMIN_ID}\n"
        "📱 واتساب: رابط_الواتساب_حقك\n\n"
        "❓ **الأسئلة الشائعة:**\n"
        "- كم وقت الشحن؟ خلال 5-10 دقائق.\n"
        "- كيف أعرف أن الطلب تم؟ ستصل رسالة تأكيد.\n"
        "- ماذا لو تأخر الشحن؟ تواصل مع الدعم وسنحل المشكلة.\n"
        "- كيف ألغي طلباً؟ تواصل مع الدعم فوراً.\n\n"
        "نحن هنا لمساعدتك! 💪",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="main")]
        ])
    )
