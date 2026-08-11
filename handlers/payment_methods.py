from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from config import SHAM_CASH_NUMBER, SYRIATEL_CASH_NUMBER

async def payment_methods(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض طرق الدفع المتاحة"""
    query = update.callback_query
    await query.answer()
    
    text = (
        "💰 **طرق الدفع المتاحة** 💰\n\n"
        f"1️⃣ **شام كاش**\n"
        f"   📱 رقم المحفظة: `{SHAM_CASH_NUMBER}`\n\n"
        f"2️⃣ **سيرياتيل كاش**\n"
        f"   📱 رقم المحفظة: `{SYRIATEL_CASH_NUMBER}`\n\n"
        "🔹 بعد التحويل، ارسل صورة الإيداع أو كود العملية.\n"
        "🔹 سنقوم بتأكيد طلبك فوراً.\n\n"
        "🌟 شكراً لثقتك بنا!"
    )
    
    await query.edit_message_text(
        text,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع للقائمة", callback_data="main")]
        ])
    )
