from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from config import ADMIN_ID
from database.db import is_admin, get_admin, get_all_admins, add_admin, remove_admin, update_admin_permissions

async def check_permission(user_id, permission):
    """التحقق من صلاحية محددة"""
    admin = get_admin(user_id)
    if not admin:
        return False
    
    # الإدمن الرئيسي (صاحب التوكن) لديه كل الصلاحيات
    if user_id == ADMIN_ID:
        return True
    
    permissions = {
        'confirm': 4,      # can_confirm_orders
        'cancel': 5,       # can_cancel_orders
        'stats': 6,        # can_view_stats
        'manage_admins': 7, # can_manage_admins
        'broadcast': 8,    # can_broadcast
        'edit_services': 9 # can_edit_services
    }
    
    idx = permissions.get(permission)
    if idx is None:
        return False
    
    return bool(admin[idx])

async def admin_permissions_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """قائمة إدارة الصلاحيات (للإدمن الرئيسي فقط)"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    
    if user_id != ADMIN_ID:
        await query.edit_message_text("⛔ هذا الأمر مخصص للإدمن الرئيسي فقط.")
        return
    
    admins = get_all_admins()
    
    text = "📋 **قائمة الإدمن:**\n━━━━━━━━━━━━━━━━━━━\n\n"
    if admins:
        for admin in admins:
            user_id_admin, username, role = admin
            text += f"👤 @{username or user_id_admin} ┃ دور: {role}\n"
    else:
        text += "📭 لا يوجد إدمن إضافيون.\n"
    
    text += "\n🔹 **الأدوار المتاحة:**\n"
    text += "• `admin` ┃ صلاحيات كاملة\n"
    text += "• `manager` ┃ تأكيد وإلغاء الطلبات + إحصائيات\n"
    text += "• `support` ┃ فقط عرض الطلبات والدعم\n"
    text += "• `viewer` ┃ فقط عرض الإحصائيات\n"
    
    keyboard = [
        [InlineKeyboardButton("➕ إضافة إدمن", callback_data="add_admin_form")],
        [InlineKeyboardButton("🗑️ حذف إدمن", callback_data="remove_admin_form")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="admin_panel")]
    ]
    
    await query.edit_message_text(
        text,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def add_admin_form(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """طلب إضافة إدمن جديد"""
    query = update.callback_query
    await query.answer()
    
    await query.edit_message_text(
        "✏️ **إضافة إدمن جديد**\n\n"
        "أرسل الأمر التالي في الدردشة:\n"
        "`/add_admin <user_id> <role>`\n\n"
        "📌 مثال: `/add_admin 123456789 manager`\n\n"
        "🔹 الأدوار المتاحة: `admin`, `manager`, `support`, `viewer`",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع", callback_data="admin_permissions")]
        ])
    )

async def remove_admin_form(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """طلب حذف إدمن"""
    query = update.callback_query
    await query.answer()
    
    await query.edit_message_text(
        "✏️ **حذف إدمن**\n\n"
        "أرسل الأمر التالي في الدردشة:\n"
        "`/remove_admin <user_id>`\n\n"
        "📌 مثال: `/remove_admin 123456789`",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع", callback_data="admin_permissions")]
        ])
    )

async def cmd_add_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """أمر إضافة إدمن"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ هذا الأمر مخصص للإدمن الرئيسي فقط.")
        return
    
    try:
        user_id = int(context.args[0])
        role = context.args[1] if len(context.args) > 1 else 'support'
        
        if role not in ['admin', 'manager', 'support', 'viewer']:
            await update.message.reply_text("⚠️ دور غير صحيح. الأدوار المتاحة: admin, manager, support, viewer")
            return
        
        permissions = {
            'admin': {'can_confirm_orders': 1, 'can_cancel_orders': 1, 'can_view_stats': 1, 'can_manage_admins': 1, 'can_broadcast': 1, 'can_edit_services': 1},
            'manager': {'can_confirm_orders': 1, 'can_cancel_orders': 1, 'can_view_stats': 1, 'can_manage_admins': 0, 'can_broadcast': 0, 'can_edit_services': 0},
            'support': {'can_confirm_orders': 0, 'can_cancel_orders': 0, 'can_view_stats': 1, 'can_manage_admins': 0, 'can_broadcast': 0, 'can_edit_services': 0},
            'viewer': {'can_confirm_orders': 0, 'can_cancel_orders': 0, 'can_view_stats': 1, 'can_manage_admins': 0, 'can_broadcast': 0, 'can_edit_services': 0}
        }
        
        try:
            user = await context.bot.get_chat(user_id)
            username = user.username or str(user_id)
        except:
            username = str(user_id)
        
        add_admin(user_id, username, role, permissions[role])
        await update.message.reply_text(f"✅ تم إضافة @{username} كـ *{role}* بنجاح!", parse_mode='Markdown')
        
    except (IndexError, ValueError):
        await update.message.reply_text("⚠️ استخدم: `/add_admin <user_id> <role>`\nمثال: `/add_admin 123456789 manager`")

async def cmd_remove_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """أمر حذف إدمن"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ هذا الأمر مخصص للإدمن الرئيسي فقط.")
        return
    
    try:
        user_id = int(context.args[0])
        
        if user_id == ADMIN_ID:
            await update.message.reply_text("⚠️ لا يمكن حذف الإدمن الرئيسي.")
            return
        
        remove_admin(user_id)
        await update.message.reply_text(f"✅ تم حذف الإدمن {user_id} بنجاح!")
        
    except (IndexError, ValueError):
        await update.message.reply_text("⚠️ استخدم: `/remove_admin <user_id>`\nمثال: `/remove_admin 123456789`")
