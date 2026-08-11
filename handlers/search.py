from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.db import get_all_products, get_products_by_category
from database.db import CATEGORIES

async def search_in_category(update: Update, context: ContextTypes.DEFAULT_TYPE, category=None):
    """البحث داخل فئة معينة"""
    query = update.callback_query
    await query.answer()
    
    context.user_data['search_category'] = category
    context.user_data['search_type'] = 'category'
    
    category_name = {
        'mobile': 'شحن جوال',
        'game': 'ألعاب',
        'chat_app': 'تطبيقات دردشة',
        'subscription': 'اشتراكات'
    }.get(category, 'المنتجات')
    
    await query.edit_message_text(
        f"🔍 **البحث في {category_name}**\n━━━━━━━━━━━━━━━━━━━\n\n"
        f"📝 اكتب اسم المنتج أو جزء منه:\n"
        f"🔹 مثال: `ستيم` أو `ببجي`\n\n"
        f"🔹 يمكنك إلغاء العملية بكتابة /cancel",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع", callback_data="charge")]
        ])
    )

async def search_all_products(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """البحث في جميع المنتجات"""
    query = update.callback_query
    await query.answer()
    
    context.user_data['search_type'] = 'all_products'
    
    await query.edit_message_text(
        f"🔍 **البحث في جميع المنتجات**\n━━━━━━━━━━━━━━━━━━━\n\n"
        f"📝 اكتب اسم المنتج أو جزء منه:\n"
        f"🔹 مثال: `ستيم` أو `سيرياتيل`\n\n"
        f"🔹 يمكنك إلغاء العملية بكتابة /cancel",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع", callback_data="main")]
        ])
    )

async def process_search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالجة البحث"""
    text = update.message.text.strip()
    search_type = context.user_data.get('search_type')
    category = context.user_data.get('search_category')
    
    if not search_type:
        await update.message.reply_text(
            "🔹 استخدم الأزرار للبحث، أو اكتب /start للبدء من جديد."
        )
        return
    
    if search_type == 'category' and category:
        await search_category_results(update, context, text, category)
    
    elif search_type == 'all_products':
        await search_all_products_results(update, context, text)
    
    # تنظيف
    context.user_data.pop('search_type', None)
    context.user_data.pop('search_category', None)

async def search_category_results(update: Update, context: ContextTypes.DEFAULT_TYPE, query_text, category):
    """عرض نتائج البحث داخل فئة"""
    products = get_products_by_category(category)
    results = []
    
    for product in products:
        pid, name, cat, description, price, price_usd, is_price_fixed = product
        if query_text.lower() in name.lower() or query_text.lower() in description.lower():
            results.append(product)
    
    category_name = {
        'mobile': 'شحن جوال',
        'game': 'ألعاب',
        'chat_app': 'تطبيقات دردشة',
        'subscription': 'اشتراكات'
    }.get(category, 'المنتجات')
    
    if not results:
        await update.message.reply_text(
            f"🔍 **نتائج البحث في {category_name}: {query_text}**\n━━━━━━━━━━━━━━━━━━━\n\n"
            f"❌ لا توجد نتائج تطابق بحثك.",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 رجوع", callback_data="main")]
            ])
        )
        return
    
    text = f"🔍 **نتائج البحث في {category_name}: {query_text}**\n━━━━━━━━━━━━━━━━━━━\n\n"
    for product in results:
        pid, name, cat, description, price, price_usd, is_price_fixed = product
        price_display = f"{price} ل.س" if is_price_fixed else "💰 يحدده العميل"
        text += f"• **{name}**\n"
        text += f"  💰 {price_display}\n"
        text += f"  📄 {description or 'لا يوجد وصف'}\n\n"
    
    await update.message.reply_text(
        text,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع", callback_data="main")]
        ])
    )

async def search_all_products_results(update: Update, context: ContextTypes.DEFAULT_TYPE, query_text):
    """عرض نتائج البحث في جميع المنتجات"""
    products = get_all_products()
    results = []
    
    for product in products:
        pid, name, category, description, price, price_usd, is_price_fixed = product
        if query_text.lower() in name.lower() or query_text.lower() in description.lower():
            results.append(product)
    
    if not results:
        await update.message.reply_text(
            f"🔍 **نتائج البحث عن: {query_text}**\n━━━━━━━━━━━━━━━━━━━\n\n"
            f"❌ لا توجد نتائج تطابق بحثك.",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 رجوع", callback_data="main")]
            ])
        )
        return
    
    text = f"🔍 **نتائج البحث عن: {query_text}**\n━━━━━━━━━━━━━━━━━━━\n\n"
    for product in results[:10]:
        pid, name, category, description, price, price_usd, is_price_fixed = product
        price_display = f"{price} ل.س" if is_price_fixed else "💰 يحدده العميل"
        text += f"• **{name}**\n"
        text += f"  📂 {CATEGORIES.get(category, category)}\n"
        text += f"  💰 {price_display}\n"
        text += f"  📄 {description or 'لا يوجد وصف'}\n\n"
    
    if len(results) > 10:
        text += f"🔹 و {len(results) - 10} نتيجة أخرى..."
    
    await update.message.reply_text(
        text,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع", callback_data="main")]
        ])
    )
