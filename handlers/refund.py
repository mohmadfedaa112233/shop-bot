from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.db import (
    get_user_orders, add_refund, get_user_refunds,
    get_pending_refunds, update_refund_status, get_refund
)
from handlers.admin_permissions import check_permission
from config import ADMIN_ID
import asyncio

# ========== قائمة الاستردادات ==========
async def refund_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """قائمة الاستردادات للعميل"""
    query = update.callback_query
    await query.answer()
    
    await query.edit_message_text(
        "🔄 **طلب استرداد**\n━━━━━━━━━━━━━━━━━━━\n\n"
        "📝 لطلب استرداد، الرجاء التواصل مع الدعم الفني.\n"
        "🔹 يمكنك كتابة سبب الاسترداد وسنقوم بمراجعته.\n\n"
        "📝 اكتب سبب طلب الاسترداد:\n"
        "🔹 مثال: المبلغ غير صحيح، تأخر الشحن، إلخ.\n\n"
        "🔹 يمكنك إلغاء العملية بكتابة /cancel",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع", callback_data="main")]
        ])
    )

async def request_refund(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """بدء طلب استرداد"""
    query = update.callback_query
    await query.answer()
    
    context.user_data['refund_step'] = 'reason'
    
    await query.edit_message_text(
        "✏️ **طلب استرداد**\n━━━━━━━━━━━━━━━━━━━\n\n"
        "📝 اكتب سبب طلب الاسترداد:\n"
        "🔹 مثال: المبلغ غير صحيح، تأخر الشحن، إلخ.\n\n"
        "🔹 يمكنك إلغاء العملية بكتابة /cancel",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 إلغاء", callback_data="main")]
        ])
    )

async def process_refund_reason(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالجة سبب الاسترداد"""
    reason = update.message.text.strip()
    user_id = update.effective_user.id
    username = update.effective_user.username or "غير معروف"
    
    if len(reason) < 5:
        await update.message.reply_text(
            "⚠️ السبب قصير جداً! الرجاء كتابة سبب مفصل."
        )
        return
    
    # حفظ طلب الاسترداد (مبسط)
    refund_id = add_refund(0, user_id, username, reason, 0)
    
    await update.message.reply_text(
        f"✅ **تم تقديم طلب الاسترداد بنجاح!**\n\n"
        f"📋 سيتم مراجعة طلبك من قبل الإدارة.\n"
        f"📝 السبب: {reason}\n\n"
        f"🔹 سيتم إعلامك عند البت في الطلب.",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="main")]
        ])
    )
    
    # إشعار للإدمن
    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=f"🆕 **طلب استرداد جديد**\n\n"
             f"👤 العميل: @{username}\n"
             f"🆔 المعرف: {user_id}\n"
             f"📝 السبب: {reason}\n\n"
             f"📋 قم بمراجعة الطلب.",
        parse_mode='Markdown'
    )

# ========== عرض طلبات الاسترداد للعميل ==========
async def my_refunds(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض طلبات الاسترداد للعميل"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    refunds = get_user_refunds(user_id)
    
    if not refunds:
        await query.edit_message_text(
            "📋 **طلبات الاسترداد**\n━━━━━━━━━━━━━━━━━━━\n\n"
            "📭 لا توجد طلبات استرداد سابقة.",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 رجوع", callback_data="main")]
            ])
        )
        return
    
    text = "📋 **طلبات الاسترداد الخاصة بك:**\n━━━━━━━━━━━━━━━━━━━\n\n"
    for refund in refunds:
        rid, order_id, reason, amount, status, date = refund
        status_emoji = "🟢" if status == "approved" else "🔴" if status == "rejected" else "🟡"
        status_text = "مقبول" if status == "approved" else "مرفوض" if status == "rejected" else "قيد المراجعة"
        text += f"{status_emoji} #{rid} - {status_text}\n"
        text += f"   📅 {date}\n"
        text += f"   📝 {reason[:50]}...\n\n"
    
    await query.edit_message_text(
        text,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع", callback_data="main")]
        ])
    )

# ========== أوامر الإدمن للاسترداد ==========
async def confirm_refund(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """تأكيد طلب استرداد (للمشرف)"""
    user_id = update.effective_user.id
    
    if not await check_permission(user_id, 'confirm'):
        await update.message.reply_text("⛔ ليس لديك صلاحية.")
        return
    
    try:
        refund_id = int(context.args[0])
        refund = get_refund(refund_id)
        
        if not refund:
            await update.message.reply_text("⚠️ طلب الاسترداد غير موجود.")
            return
        
        update_refund_status(refund_id, 'approved')
        
        # إشعار العميل
        user_id_refund = refund[2]
        await context.bot.send_message(
            chat_id=user_id_refund,
            text=f"✅ **تم قبول طلب الاسترداد #{refund_id}!**\n\n"
                 f"🔹 سيتم إرجاع المبلغ خلال 24 ساعة.",
            parse_mode='Markdown'
        )
        
        await update.message.reply_text(f"✅ تم قبول طلب الاسترداد #{refund_id}.")
        
    except ValueError:
        await update.message.reply_text("⚠️ استخدم: `/confirm_refund <id>`")

async def reject_refund(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """رفض طلب استرداد (للمشرف)"""
    user_id = update.effective_user.id
    
    if not await check_permission(user_id, 'confirm'):
        await update.message.reply_text("⛔ ليس لديك صلاحية.")
        return
    
    try:
        refund_id = int(context.args[0])
        refund = get_refund(refund_id)
        
        if not refund:
            await update.message.reply_text("⚠️ طلب الاسترداد غير موجود.")
            return
        
        update_refund_status(refund_id, 'rejected')
        
        # إشعار العميل
        user_id_refund = refund[2]
        await context.bot.send_message(
            chat_id=user_id_refund,
            text=f"❌ **تم رفض طلب الاسترداد #{refund_id}!**\n\n"
                 f"🔹 للاستفسار، تواصل مع الدعم الفني.",
            parse_mode='Markdown'
        )
        
        await update.message.reply_text(f"❌ تم رفض طلب الاسترداد #{refund_id}.")
        
    except ValueError:
        await update.message.reply_text("⚠️ استخدم: `/reject_refund <id>`")

# ========== عرض طلبات الاسترداد المعلقة للإدمن ==========
async def admin_refunds(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض طلبات الاسترداد المعلقة للمشرف"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    
    if not await check_permission(user_id, 'stats'):
        await query.edit_message_text("⛔ ليس لديك صلاحية.")
        return
    
    refunds = get_pending_refunds()
    
    if not refunds:
        await query.edit_message_text(
            "📋 **طلبات الاسترداد المعلقة**\n━━━━━━━━━━━━━━━━━━━\n\n"
            "✅ لا توجد طلبات استرداد معلقة.",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 رجوع", callback_data="admin_panel")]
            ])
        )
        return
    
    text = "📋 **طلبات الاسترداد المعلقة:**\n━━━━━━━━━━━━━━━━━━━\n\n"
    for refund in refunds:
        rid, order_id, user_id_refund, username, reason, amount, created = refund
        text += f"🔹 #{rid} | @{username or user_id_refund}\n"
        text += f"   📝 {reason[:40]}...\n"
        text += f"   /confirm_refund {rid} أو /reject_refund {rid}\n\n"
    
    await query.edit_message_text(
        text,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع", callback_data="admin_panel")]
        ])
    )
