from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.db import get_user_orders

async def my_orders(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض طلبات العميل السابقة"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    orders = get_user_orders(user_id)
    
    if not orders:
        await query.edit_message_text(
            "📜 **ليس لديك أي طلبات سابقة.**\n\n"
            "✨ ابدأ أول طلب لك الآن!",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="main")]
            ])
        )
        return
    
    text = "📜 **طلباتي السابقة:**\n\n"
    for order in orders:
        service, amount, total, status, date = order
        status_emoji = "✅" if status == "completed" else "⏳" if status == "pending" else "❌"
        status_text = "مكتمل" if status == "completed" else "قيد المعالجة" if status == "pending" else "ملغي"
        text += f"{status_emoji} **{service}**\n"
        text += f"   💰 المبلغ: {amount} | 💵 الإجمالي: {total} ل.س\n"
        text += f"   📅 التاريخ: {date}\n"
        text += f"   📌 الحالة: {status_text}\n\n"
    
    await query.edit_message_text(
        text,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="main")]
        ])
    )
