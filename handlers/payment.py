import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from config import ADMIN_ID, SHAM_CASH_NUMBER, SYRIATEL_CASH_NUMBER
from database.db import save_order
from utils.replies import get_completion
from datetime import datetime

async def sham_cash(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """طريقة الدفع عبر شام كاش"""
    query = update.callback_query
    await query.answer()
    
    await query.message.chat.send_action(action="typing")
    await asyncio.sleep(0.2)
    
    total = context.user_data.get('total', 0)
    service = context.user_data.get('charge_type', 'غير محدد')
    phone = context.user_data.get('phone_number', 'غير محدد')
    amount = context.user_data.get('amount', 0)
    
    text = (
        f"💳 **طريقة الدفع: شام كاش**\n"
        f"━━━━━━━━━━━━━━━━━━━\n"
        f"📱 رقم الجوال المستهدف: `{phone}`\n"
        f"📱 رقم المحفظة: `{SHAM_CASH_NUMBER}`\n"
        f"💰 المبلغ المطلوب: *{total} ل.س*\n"
        f"📱 الخدمة: *{service}*\n\n"
        f"📸 بعد التحويل، أرسل صورة الإيداع أو كود العملية هنا.\n"
        f"✅ سنقوم بتأكيد طلبك فوراً."
    )
    
    await query.edit_message_text(
        text,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("✅ ┃ تم الدفع", callback_data="payment_done")],
            [InlineKeyboardButton("🔙 ┃ إلغاء", callback_data="main")]
        ])
    )

async def syriatel_cash(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """طريقة الدفع عبر سيرياتيل كاش"""
    query = update.callback_query
    await query.answer()
    
    await query.message.chat.send_action(action="typing")
    await asyncio.sleep(0.2)
    
    total = context.user_data.get('total', 0)
    service = context.user_data.get('charge_type', 'غير محدد')
    phone = context.user_data.get('phone_number', 'غير محدد')
    amount = context.user_data.get('amount', 0)
    
    text = (
        f"💳 **طريقة الدفع: سيرياتيل كاش**\n"
        f"━━━━━━━━━━━━━━━━━━━\n"
        f"📱 رقم الجوال المستهدف: `{phone}`\n"
        f"📱 رقم المحفظة: `{SYRIATEL_CASH_NUMBER}`\n"
        f"💰 المبلغ المطلوب: *{total} ل.س*\n"
        f"📱 الخدمة: *{service}*\n\n"
        f"📸 بعد التحويل، أرسل صورة الإيداع أو كود العملية هنا.\n"
        f"✅ سنقوم بتأكيد طلبك فوراً."
    )
    
    await query.edit_message_text(
        text,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("✅ ┃ تم الدفع", callback_data="payment_done")],
            [InlineKeyboardButton("🔙 ┃ إلغاء", callback_data="main")]
        ])
    )

async def payment_done(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """تأكيد الدفع وحفظ الطلب"""
    query = update.callback_query
    await query.answer()
    
    await query.message.chat.send_action(action="typing")
    await asyncio.sleep(0.3)
    
    user_id = query.from_user.id
    username = query.from_user.username or "غير معروف"
    service = context.user_data.get('charge_type', 'غير محدد')
    amount = context.user_data.get('amount', 0)
    total = context.user_data.get('total', 0)
    phone = context.user_data.get('phone_number', 'غير محدد')
    
    # حفظ الطلب في قاعدة البيانات مع رقم الجوال
    order_id = save_order(user_id, username, service, str(amount), total, 'pending')
    completion_msg = get_completion()
    
    text = (
        f"🎉 {completion_msg}\n"
        f"━━━━━━━━━━━━━━━━━━━\n"
        f"✅ **تم استلام طلبك #{order_id} بنجاح!**\n\n"
        f"📱 الخدمة: *{service}*\n"
        f"📱 الرقم المستهدف: `{phone}`\n"
        f"💰 المبلغ: *{amount}*\n"
        f"💵 الإجمالي: *{total} ل.س*\n\n"
        f"🔹 سيتم معالجة طلبك في أقرب وقت.\n"
        f"🔹 ستتلقى رسالة تأكيد عند اكتمال الشحن.\n\n"
        f"🌟 شكراً لثقتك بنا!"
    )
    
    await query.edit_message_text(
        text,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🏠 ┃ القائمة الرئيسية", callback_data="main")]
        ])
    )
    
    # إشعار للإدمن مع رقم الجوال
    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=f"🆕 **طلب جديد #{order_id}**\n\n"
             f"👤 العميل: @{username}\n"
             f"🆔 المعرف: {user_id}\n"
             f"📱 الرقم المستهدف: {phone}\n"
             f"📋 الخدمة: {service}\n"
             f"💰 المبلغ: {amount}\n"
             f"💵 الإجمالي: {total} ل.س\n"
             f"📅 التاريخ: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
             f"لتأكيد الطلب: /confirm_order {order_id}",
        parse_mode='Markdown'
    )
    
    # تنظيف بيانات الجلسة
    context.user_data.pop('phone_number', None)
    context.user_data.pop('step', None)
    context.user_data.pop('currency', None)
    context.user_data.pop('amount', None)
    context.user_data.pop('total', None)

async def cancel_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """إلغاء الطلب (للاستخدام الداخلي)"""
    user_id = update.effective_user.id
    
    if user_id != ADMIN_ID:
        await update.message.reply_text("⛔ هذا الأمر مخصص للإدمن فقط.")
        return
    
    try:
        order_id = int(context.args[0])
        order = get_order_by_id(order_id)
        
        if not order:
            await update.message.reply_text("⚠️ الطلب غير موجود.")
            return
        
        user_id_order, service, amount, total = order
        update_order_status(order_id, 'cancelled')
        
        await context.bot.send_message(
            chat_id=user_id_order,
            text=f"❌ **تم إلغاء طلبك #{order_id}**\n\n"
                 f"📱 الخدمة: {service}\n"
                 f"💰 المبلغ: {amount}\n"
                 f"💵 الإجمالي: {total} ل.س\n\n"
                 f"🔹 إذا كان لديك استفسار، تواصل مع الدعم الفني.\n"
                 f"نأسف للإزعاج! 🙏"
        )
        
        await update.message.reply_text(f"✅ تم إلغاء الطلب #{order_id} وإشعار العميل.")
        
    except ValueError:
        await update.message.reply_text("⚠️ استخدم: `/cancel_order <رقم_الطلب>`")
    except Exception as e:
        await update.message.reply_text(f"⚠️ حدث خطأ: {e}")
