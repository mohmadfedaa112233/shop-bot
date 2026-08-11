from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from utils.replies import get_joke

async def joke(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """أمر النكتة"""
    joke_text = get_joke()
    await update.message.reply_text(
        f"{joke_text}\n\n🔙 للرجوع استخدم /start",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="main")]
        ])
    )

async def joke_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """زر النكتة"""
    query = update.callback_query
    await query.answer()
    joke_text = get_joke()
    await query.edit_message_text(
        f"{joke_text}\n\n🔙 ارجع للقائمة الرئيسية:",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="main")]
        ])
    )

