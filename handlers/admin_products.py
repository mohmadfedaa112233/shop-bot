from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.db import (
    get_all_products_admin, add_product, toggle_product,
    delete_product, get_product, get_product_categories, CATEGORIES
)
from handlers.admin_permissions import check_permission

async def admin_products_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """قائمة إدارة المنتجات"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    if not await check_permission(user_id, 'edit_services'):
        await query.edit_message_text("⛔ ليس لديك صلاحية.")
        return
    
    keyboard = [
        [InlineKeyboardButton("📋 عرض المنتجات", callback_data="admin_products_list")],
        [InlineKeyboardButton("➕ إضافة منتج", callback_data="admin_products_add")],
        [InlineKeyboardButton("📊 الفئات", callback_data="admin_products_categories")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="admin_panel")]
    ]
    
    await query.edit_message_text(
        "🛍️ **إدارة المنتجات**\n━━━━━━━━━━━━━━━━━━━\n📌 اختر الإجراء المناسب:",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def admin_products_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض جميع المنتجات"""
    query = update.callback_query
    await query.answer()
    
    products = get_all_products_admin()
    
    if not products:
        await query.edit_message_text(
            "📋 لا توجد منتجات.",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 رجوع", callback_data="admin_products")]
            ])
        )
        return
    
    text = "📋 **قائمة المنتجات:**\n━━━━━━━━━━━━━━━━━━━\n\n"
    current_category = None
    
    for product in products:
        pid, name, category, description, price, price_usd, is_price_fixed, is_active = product
        
        if category != current_category:
            current_category = category
            text += f"\n**{CATEGORIES.get(category, category)}**\n"
        
        status = "🟢 مفعل" if is_active else "🔴 غير مفعل"
        price_type = "ثابت" if is_price_fixed else "مفتوح"
        text += f"• `{pid}` {name} - {status}\n"
        text += f"  💰 {price} ل.س / {price_usd}$ ┃ {price_type}\n"
    
    text += "\n🔹 لتعديل منتج: `/edit_product <id>`"
    
    await query.edit_message_text(
        text,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع", callback_data="admin_products")]
        ])
    )

async def admin_products_add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """بدء عملية إضافة منتج جديد"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    if not await check_permission(user_id, 'edit_services'):
        await query.edit_message_text("⛔ ليس لديك صلاحية.")
        return
    
    context.user_data['add_product_step'] = 'name'
    
    await query.edit_message_text(
        "✏️ **إضافة منتج جديد**\n━━━━━━━━━━━━━━━━━━━\n\n"
        "📝 أدخل **اسم المنتج**:\n"
        "مثال: `ستيم` أو `نيتفلكس`",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 إلغاء", callback_data="admin_products")]
        ])
    )

async def add_product_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """استقبال اسم المنتج"""
    text = update.message.text
    context.user_data['new_product_name'] = text
    context.user_data['add_product_step'] = 'category'
    
    keyboard = []
    for key, value in CATEGORIES.items():
        keyboard.append([InlineKeyboardButton(value, callback_data=f"add_cat_{key}")])
    
    await update.message.reply_text(
        "📂 **اختر الفئة:**",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def add_product_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """اختيار الفئة"""
    query = update.callback_query
    await query.answer()
    
    category = query.data.split('_')[2]
    context.user_data['new_product_category'] = category
    context.user_data['add_product_step'] = 'description'
    
    await query.edit_message_text(
        "📝 **أدخل وصف المنتج** (اختياري):\n"
        "يمكنك كتابة وصف قصير، أو كتابة `تخطي`",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("⏭️ تخطي", callback_data="add_desc_skip")]
        ])
    )

async def add_product_description(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """استقبال وصف المنتج"""
    query = update.callback_query
    await query.answer()
    
    context.user_data['new_product_description'] = ''
    context.user_data['add_product_step'] = 'price'
    
    await query.edit_message_text(
        "💰 **أدخل سعر المنتج بالليرة السورية:**\n"
        "مثال: `5000`",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 إلغاء", callback_data="admin_products")]
        ])
    )

async def add_product_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """استقبال السعر بالليرة"""
    try:
        price = int(update.message.text)
        context.user_data['new_product_price'] = price
        context.user_data['add_product_step'] = 'price_type'
        
        await update.message.reply_text(
            "📊 **نوع السعر:**\n\n"
            "🔹 **سعر ثابت** ← العميل يدفع السعر المحدد\n"
            "🔹 **سعر مفتوح** ← العميل يحدد المبلغ اللي يريده\n\n"
            "اختر نوع السعر:",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔒 سعر ثابت", callback_data="price_fixed")],
                [InlineKeyboardButton("🔓 سعر مفتوح", callback_data="price_open")]
            ])
        )
    except ValueError:
        await update.message.reply_text("⚠️ الرجاء إدخال رقم صحيح.")

async def add_product_price_type(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """اختيار نوع السعر (ثابت أو مفتوح)"""
    query = update.callback_query
    await query.answer()
    
    is_price_fixed = 1 if "fixed" in query.data else 0
    context.user_data['new_product_is_price_fixed'] = is_price_fixed
    context.user_data['add_product_step'] = 'price_usd'
    
    price_type = "ثابت" if is_price_fixed else "مفتوح (العميل يحدد السعر)"
    
    await query.edit_message_text(
        f"💵 **أدخل سعر المنتج بالدولار:**\n"
        f"مثال: `5`\n\n"
        f"🔹 نوع السعر: *{price_type}*\n"
        f"🔹 إذا كان السعر مفتوحاً، هذا السعر سيكون مرجعياً فقط.",
        parse_mode='Markdown'
    )

async def add_product_price_usd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """استقبال السعر بالدولار"""
    try:
        price_usd = int(update.message.text)
        name = context.user_data.get('new_product_name')
        category = context.user_data.get('new_product_category')
        description = context.user_data.get('new_product_description', '')
        price = context.user_data.get('new_product_price')
        is_price_fixed = context.user_data.get('new_product_is_price_fixed', 1)
        
        product_id = add_product(name, category, description, price, price_usd, is_price_fixed)
        
        price_type = "ثابت" if is_price_fixed else "مفتوح (العميل يحدد السعر)"
        
        await update.message.reply_text(
            f"✅ **تم إضافة المنتج بنجاح!** 🎉\n\n"
            f"📋 الاسم: {name}\n"
            f"📂 الفئة: {CATEGORIES.get(category, category)}\n"
            f"📄 الوصف: {description or 'لا يوجد'}\n"
            f"💰 السعر: {price} ل.س / {price_usd}$\n"
            f"📊 نوع السعر: {price_type}\n"
            f"🆔 المعرف: {product_id}",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("➕ إضافة منتج آخر", callback_data="admin_products_add")],
                [InlineKeyboardButton("📋 عرض المنتجات", callback_data="admin_products_list")],
                [InlineKeyboardButton("🔙 رجوع", callback_data="admin_products")]
            ])
        )
        
        for key in ['new_product_name', 'new_product_category', 'new_product_description', 'new_product_price', 'new_product_is_price_fixed']:
            context.user_data.pop(key, None)
        context.user_data.pop('add_product_step', None)
        
    except ValueError:
        await update.message.reply_text("⚠️ الرجاء إدخال رقم صحيح.")

async def admin_products_categories(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض الفئات"""
    query = update.callback_query
    await query.answer()
    
    categories = get_product_categories()
    
    text = "📊 **الفئات المتاحة:**\n━━━━━━━━━━━━━━━━━━━\n\n"
    for cat in categories:
        text += f"• {CATEGORIES.get(cat, cat)}\n"
    
    await query.edit_message_text(
        text,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع", callback_data="admin_products")]
        ])
    )

async def cmd_edit_product(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """أمر تعديل منتج"""
    user_id = update.effective_user.id
    
    if not await check_permission(user_id, 'edit_services'):
        await update.message.reply_text("⛔ ليس لديك صلاحية.")
        return
    
    try:
        product_id = int(context.args[0])
        product = get_product(product_id)
        
        if not product:
            await update.message.reply_text("⚠️ المنتج غير موجود.")
            return
        
        pid, name, category, description, price, price_usd, is_price_fixed, is_active, created, updated = product
        
        keyboard = [
            [InlineKeyboardButton("✏️ تعديل الاسم", callback_data=f"edit_name_{pid}")],
            [InlineKeyboardButton("📂 تعديل الفئة", callback_data=f"edit_cat_{pid}")],
            [InlineKeyboardButton("💰 تعديل السعر", callback_data=f"edit_price_{pid}")],
            [InlineKeyboardButton("🔄 تغيير الحالة", callback_data=f"toggle_{pid}")],
            [InlineKeyboardButton("🗑️ حذف المنتج", callback_data=f"delete_{pid}")],
            [InlineKeyboardButton("🔙 رجوع", callback_data="admin_products_list")]
        ]
        
        status = "🟢 مفعل" if is_active else "🔴 غير مفعل"
        price_type = "ثابت" if is_price_fixed else "مفتوح"
        
        await update.message.reply_text(
            f"📋 **المنتج #{pid}**\n━━━━━━━━━━━━━━━━━━━\n"
            f"📝 الاسم: *{name}*\n"
            f"📂 الفئة: *{CATEGORIES.get(category, category)}*\n"
            f"📄 الوصف: {description or 'لا يوجد'}\n"
            f"💰 السعر: {price} ل.س / {price_usd}$\n"
            f"📊 نوع السعر: {price_type}\n"
            f"📊 الحالة: {status}\n\n"
            f"🔹 اختر الإجراء المناسب:",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        
    except (IndexError, ValueError):
        await update.message.reply_text(
            "⚠️ استخدم: `/edit_product <id>`\n"
            "مثال: `/edit_product 5`"
        )

async def cmd_toggle_product(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """تفعيل/إلغاء تفعيل منتج"""
    query = update.callback_query
    await query.answer()
    
    product_id = int(query.data.split('_')[1])
    product = get_product(product_id)
    
    if product:
        new_status = 0 if product[7] else 1
        toggle_product(product_id, new_status)
        status_text = "مفعل" if new_status else "غير مفعل"
        await query.edit_message_text(f"✅ تم تغيير حالة المنتج إلى *{status_text}*", parse_mode='Markdown')
    else:
        await query.edit_message_text("⚠️ المنتج غير موجود.")

async def cmd_delete_product(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """حذف منتج"""
    query = update.callback_query
    await query.answer()
    
    product_id = int(query.data.split('_')[1])
    product = get_product(product_id)
    
    if product:
        delete_product(product_id)
        await query.edit_message_text(f"🗑️ تم حذف المنتج *{product[1]}*", parse_mode='Markdown')
    else:
        await query.edit_message_text("⚠️ المنتج غير موجود.")
