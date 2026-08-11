from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from utils.replies import get_smart_response

async def handle_smart_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالج الرسائل الذكية"""
    text = update.message.text
    
    # إذا كان المستخدم في حالة انتظار إدخال المبلغ
    if 'charge_type' in context.user_data and 'amount' not in context.user_data:
        try:
            amount = int(text)
            if amount < 500 or amount > 10000:
                await update.message.reply_text("⚠️ المبلغ خارج النطاق المسموح (500-10000 ل.س). حاول مرة أخرى.")
                return
            
            total = amount  # بدون رسوم
            context.user_data['amount'] = amount
            context.user_data['total'] = total
            
            keyboard = [
                [InlineKeyboardButton("💳 شام كاش", callback_data="sham_cash")],
                [InlineKeyboardButton("📱 سيرياتيل كاش", callback_data="syriatel_cash")],
                [InlineKeyboardButton("🔙 إلغاء", callback_data="main")]
            ]
            
            await update.message.reply_text(
                f"📋 **ملخص طلبك:**\n\n"
                f"📱 الخدمة: {context.user_data.get('charge_type', 'غير محدد')}\n"
                f"💰 المبلغ: {amount} ل.س\n"
                f"💵 الإجمالي: {total} ل.س\n\n"
                f"💰 اختر طريقة الدفع:",
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
            return
        except ValueError:
            pass
    
    # استخدام المحادثة الذكية
    response = get_smart_response(text)
    
    await update.message.reply_text(
        f"{response}\n\n🔙 للرجوع للقائمة الرئيسية استخدم /start",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="main")]
        ])
    )
