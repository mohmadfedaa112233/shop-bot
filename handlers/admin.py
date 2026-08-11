from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from config import ADMIN_ID
from database.db import get_admin_stats, get_pending_orders, update_order_status, get_order_by_id, is_admin
from handlers.admin_permissions import check_permission
from datetime import datetime

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """لوحة تحكم الإدمن"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    
    if not is_admin(user_id):
        await query.edit_message_text("⛔ غير مصرح لك.")
        return
    
    # التحقق من الصلاحيات
    can_confirm = await check_permission(user_id, 'confirm')
    can_cancel = await check_permission(user_id, 'cancel')
    can_stats = await check_permission(user_id, 'stats')
    can_manage = await check_permission(user_id, 'manage_admins')
    can_broadcast = await check_permission(user_id, 'broadcast')
    can_edit = await check_permission(user_id, 'edit_services')
    
    keyboard = []
    
    if can_stats:
        keyboard.append([InlineKeyboardButton("📊 الإحصائيات", callback_data="admin_stats")])
        keyboard.append([InlineKeyboardButton("📋 الطلبات المعلقة", callback_data="admin_pending")])
    
    if can_confirm:
        keyboard.append([InlineKeyboardButton("✅ تأكيد طلب", callback_data="admin_confirm")])
    
    if can_cancel:
        keyboard.append([InlineKeyboardButton("❌ إلغاء طلب", callback_data="admin_cancel")])
    
    if can_broadcast:
        keyboard.append([InlineKeyboardButton("📢 إرسال إعلان", callback_data="admin_broadcast")])
    
    if can_manage:
        keyboard.append([InlineKeyboardButton("👥 إدارة الصلاحيات", callback_data="admin_permissions")])
    
    if can_edit:
        keyboard.append([InlineKeyboardButton("🛍️ إدارة المنتجات", callback_data="admin_products")])
    
    keyboard.append([InlineKeyboardButton("🔙 رجوع للقائمة", callback_data="main")])
    
    await query.edit_message_text(
        "⚙️ **لوحة التحكم**\n━━━━━━━━━━━━━━━━━━━\n📌 اختر الإجراء المناسب:",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def admin_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض الإحصائيات"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    
    if not await check_permission(user_id, 'stats'):
        await query.edit_message_text("⛔ ليس لديك صلاحية لعرض الإحصائيات.")
        return
    
    stats = get_admin_stats()
    
    await query.edit_message_text(
        f"📊 **الإحصائيات الخرافية** 📊\n\n"
        f"📋 إجمالي الطلبات: {stats['total_orders']}\n"
        f"⏳ طلبات معلقة: {stats['pending']}\n"
        f"✅ طلبات مكتملة: {stats['completed']}\n"
        f"💰 إجمالي الأرباح: {stats['profit']:,} ل.س\n"
        f"👥 عدد المستخدمين: {stats['users']}\n\n"
        f"✨ كل التوفيق لمتجرنا السحري! ✨",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع", callback_data="admin_panel")]
        ])
    )

async def admin_pending(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض الطلبات المعلقة"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    
    if not await check_permission(user_id, 'stats'):
        await query.edit_message_text("⛔ ليس لديك صلاحية.")
        return
    
    orders = get_pending_orders()
    
    if not orders:
        await query.edit_message_text(
            "📋 **لا توجد طلبات معلقة.**\n\n🌟 كل شيء تحت السيطرة!",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 رجوع", callback_data="admin_panel")]
            ])
        )
        return
    
    text = "📋 **الطلبات المعلقة:**\n\n"
    for order in orders:
        order_id, user_id_order, username, service, amount, total, date = order
        text += f"🔹 **#{order_id}** | @{username or user_id_order}\n"
        text += f"   📱 {service} | 💰 {amount}\n"
        text += f"   💵 {total} ل.س | 📅 {date}\n"
        text += f"   /confirm_order {order_id} لتأكيد\n\n"
    
    await query.edit_message_text(
        text,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع", callback_data="admin_panel")]
        ])
    )

async def admin_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """تعليمات تأكيد الطلب"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    
    if not await check_permission(user_id, 'confirm'):
        await query.edit_message_text("⛔ ليس لديك صلاحية لتأكيد الطلبات.")
        return
    
    await query.edit_message_text(
        "✏️ **تأكيد طلب:**\n\n"
        "أرسل الأمر التالي في الدردشة:\n"
        "`/confirm_order <رقم_الطلب>`\n\n"
        "📋 لعرض الطلبات المعلقة، استخدم زر 'الطلبات المعلقة'.",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع", callback_data="admin_panel")]
        ])
    )

async def admin_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """تعليمات إلغاء الطلب"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    
    if not await check_permission(user_id, 'cancel'):
        await query.edit_message_text("⛔ ليس لديك صلاحية لإلغاء الطلبات.")
        return
    
    await query.edit_message_text(
        "✏️ **إلغاء طلب:**\n\n"
        "أرسل الأمر التالي في الدردشة:\n"
        "`/cancel_order <رقم_الطلب>`\n\n"
        "⚠️ سيتم إلغاء الطلب وإعلام العميل.",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع", callback_data="admin_panel")]
        ])
    )

async def admin_back(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """العودة للوحة التحكم"""
    query = update.callback_query
    await query.answer()
    await admin_panel(update, context)

async def confirm_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """تأكيد الطلب (أمر للإدمن)"""
    user_id = update.effective_user.id
    
    if not await check_permission(user_id, 'confirm'):
        await update.message.reply_text("⛔ ليس لديك صلاحية لتأكيد الطلبات.")
        return
    
    try:
        order_id = int(context.args[0])
        order = get_order_by_id(order_id)
        
        if not order:
            await update.message.reply_text("⚠️ الطلب غير موجود.")
            return
        
        user_id_order, service, amount, total = order
        update_order_status(order_id, 'completed')
        
        await context.bot.send_message(
            chat_id=user_id_order,
            text=f"🎉 **تم شحن طلبك بنجاح!** 🎉\n\n"
                 f"📋 الطلب رقم: #{order_id}\n"
                 f"📱 الخدمة: {service}\n"
                 f"💰 المبلغ: {amount}\n"
                 f"💵 الإجمالي: {total} ل.س\n\n"
                 f"✅ أصبح رصيدك جاهزاً للاستخدام.\n"
                 f"شكراً لثقتك بنا! 🌟"
        )
        
        await update.message.reply_text(f"✅ تم تأكيد الطلب #{order_id} وإشعار العميل.")
        
    except ValueError:
        await update.message.reply_text("⚠️ استخدم: `/confirm_order <رقم_الطلب>`")
    except Exception as e:
        await update.message.reply_text(f"⚠️ حدث خطأ: {e}")
