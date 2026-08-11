import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.db import get_products_by_category, get_product

USD_TO_SYP = 15000

# ========== قائمة الشحن ==========
async def charge_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    await query.message.chat.send_action(action="typing")
    await asyncio.sleep(0.2)
    
    keyboard = [
        [InlineKeyboardButton("📱 ┃ سيرياتيل", callback_data="syriatel")],
        [InlineKeyboardButton("📱 ┃ MTN", callback_data="mtn")],
        [InlineKeyboardButton("🔍 ┃ بحث في شحن جوال", callback_data="search_mobile")],
        [InlineKeyboardButton("🔙 ┃ رجوع للقائمة", callback_data="main")]
    ]
    
    await query.edit_message_text(
        "📱 **شحن رصيد الجوال**\n━━━━━━━━━━━━━━━━━━━\n👇 اختر شركة الجوال:",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ========== شحن سيرياتيل ==========
async def syriatel_charge(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    await query.message.chat.send_action(action="typing")
    await asyncio.sleep(0.2)
    
    context.user_data['charge_type'] = 'سيرياتيل'
    context.user_data['provider'] = 'syriatel'
    context.user_data['step'] = 'phone'
    
    await query.edit_message_text(
        "📱 **شحن رصيد سيرياتيل**\n━━━━━━━━━━━━━━━━━━━\n\n"
        "✏️ **أدخل رقم الجوال اللي تريد شحنه:**\n"
        "مثال: `0933333333`\n\n"
        "🔹 يمكنك إلغاء العملية بكتابة /cancel",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 ┃ رجوع", callback_data="charge")]
        ])
    )

# ========== شحن MTN ==========
async def mtn_charge(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    await query.message.chat.send_action(action="typing")
    await asyncio.sleep(0.2)
    
    context.user_data['charge_type'] = 'MTN'
    context.user_data['provider'] = 'mtn'
    context.user_data['step'] = 'phone'
    
    await query.edit_message_text(
        "📱 **شحن رصيد MTN**\n━━━━━━━━━━━━━━━━━━━\n\n"
        "✏️ **أدخل رقم الجوال اللي تريد شحنه:**\n"
        "مثال: `0933333333`\n\n"
        "🔹 يمكنك إلغاء العملية بكتابة /cancel",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 ┃ رجوع", callback_data="charge")]
        ])
    )

# ========== معالجة رقم الجوال ==========
async def process_phone_number(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    phone = text.replace(' ', '').replace('-', '').replace('+', '')
    
    if not phone.startswith('09') or len(phone) != 10:
        await update.message.reply_text(
            "⚠️ **رقم غير صحيح!**\n\n"
            "🔹 الرقم يجب أن يكون 10 أرقام ويبدأ بـ `09`\n"
            "🔹 مثال: `0933333333`\n\n"
            "📝 أعد إدخال الرقم:",
            parse_mode='Markdown'
        )
        return
    
    context.user_data['phone_number'] = phone
    context.user_data['step'] = 'currency'
    
    await update.message.reply_text(
        f"✅ تم حفظ الرقم: `{phone}`\n\n"
        "💰 **اختر العملة:**",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("💵 ┃ ليرة سورية", callback_data="currency_syp")],
            [InlineKeyboardButton("💵 ┃ دولار أمريكي", callback_data="currency_usd")]
        ])
    )

# ========== معالجة ID اللاعب ==========
async def process_game_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالجة ID اللاعب المدخل"""
    game_id = update.message.text.strip()
    
    if len(game_id) < 3:
        await update.message.reply_text(
            "⚠️ **ID اللاعب قصير جداً!**\n\n"
            "📝 الرجاء إدخال ID صحيح (أكثر من 3 أحرف).",
            parse_mode='Markdown'
        )
        return
    
    context.user_data['game_id'] = game_id
    context.user_data['step'] = 'currency'
    
    await update.message.reply_text(
        f"✅ تم حفظ ID اللاعب: `{game_id}`\n\n"
        "💰 **اختر العملة:**",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("💵 ┃ ليرة سورية", callback_data="currency_syp")],
            [InlineKeyboardButton("💵 ┃ دولار أمريكي", callback_data="currency_usd")]
        ])
    )

# ========== اختيار العملة ==========
async def select_currency(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    await query.message.chat.send_action(action="typing")
    await asyncio.sleep(0.2)
    
    currency = "syp" if "syp" in query.data else "usd"
    context.user_data['currency'] = currency
    
    is_price_fixed = context.user_data.get('is_price_fixed', False)
    product_id = context.user_data.get('product_id')
    product_category = context.user_data.get('product_category', '')
    
    # تحديد نوع المعرف
    if product_category == 'game':
        identifier = context.user_data.get('game_id', 'غير محدد')
        identifier_label = "🆔 ID اللاعب"
    else:
        identifier = context.user_data.get('phone_number', 'غير محدد')
        identifier_label = "📱 الرقم"
    
    if is_price_fixed and product_id:
        product = get_product(product_id)
        if product:
            price = product[4] if currency == "syp" else product[5]
            total = price
            context.user_data['amount'] = price
            context.user_data['total'] = total
            context.user_data['step'] = None
            
            service = context.user_data.get('charge_type', context.user_data.get('product_name', 'غير محدد'))
            currency_symbol = "ل.س" if currency == "syp" else "$"
            
            keyboard = [
                [InlineKeyboardButton("💳 ┃ شام كاش", callback_data="sham_cash")],
                [InlineKeyboardButton("📱 ┃ سيرياتيل كاش", callback_data="syriatel_cash")],
                [InlineKeyboardButton("🔙 ┃ إلغاء", callback_data="main")]
            ]
            
            await query.edit_message_text(
                f"📋 **ملخص طلبك**\n━━━━━━━━━━━━━━━━━━━\n\n"
                f"📱 الخدمة: *{service}*\n"
                f"{identifier_label}: `{identifier}`\n"
                f"💰 المبلغ: *{price} {currency_symbol}*\n"
                f"💵 الإجمالي: *{total} {currency_symbol}*\n\n"
                f"👇 اختر طريقة الدفع:",
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
            return
    
    # السعر مفتوح
    context.user_data['step'] = 'amount'
    
    if currency == "syp":
        amounts = [500, 1000, 2000, 5000, 10000, 20000, 50000]
        currency_symbol = "ل.س"
    else:
        amounts = [1, 5, 10, 20, 50, 100]
        currency_symbol = "$"
    
    keyboard = []
    row = []
    for i, amount in enumerate(amounts):
        row.append(InlineKeyboardButton(f"{amount} {currency_symbol}", callback_data=f"amount_{amount}"))
        if len(row) == 2:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    
    keyboard.append([InlineKeyboardButton("✏️ ┃ كتابة مبلغ مخصص", callback_data="custom_amount")])
    keyboard.append([InlineKeyboardButton("🔙 ┃ رجوع", callback_data="charge")])
    
    currency_name = "ليرة سورية" if currency == "syp" else "دولار أمريكي"
    product_name = context.user_data.get('product_name', context.user_data.get('charge_type', 'غير محدد'))
    
    text = (
        f"💰 **اختر المبلغ**\n"
        f"━━━━━━━━━━━━━━━━━━━\n"
        f"🛍️ المنتج: *{product_name}*\n"
        f"{identifier_label}: `{identifier}`\n"
        f"💵 العملة: *{currency_name}*\n\n"
        f"👇 اختر من الأزرار السريعة، أو اضغط 'كتابة مبلغ مخصص'"
    )
    
    await query.edit_message_text(
        text,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ========== اختيار المبلغ من الأزرار ==========
async def amount_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    await query.message.chat.send_action(action="typing")
    await asyncio.sleep(0.2)
    
    amount = int(query.data.split('_')[1])
    currency = context.user_data.get('currency', 'syp')
    
    if currency == "usd":
        total_syp = int(amount * USD_TO_SYP)
        total_display = f"{amount}$ ({total_syp:,} ل.س)"
        total = total_syp
    else:
        total_display = f"{amount:,} ل.س"
        total = amount
    
    context.user_data['amount'] = amount
    context.user_data['total'] = total
    context.user_data['step'] = None
    
    phone = context.user_data.get('phone_number', 'غير محدد')
    game_id = context.user_data.get('game_id', 'غير محدد')
    product_category = context.user_data.get('product_category', '')
    
    if product_category == 'game':
        identifier = game_id
        identifier_label = "🆔 ID اللاعب"
    else:
        identifier = phone
        identifier_label = "📱 الرقم"
    
    service = context.user_data.get('charge_type', context.user_data.get('product_name', 'غير محدد'))
    
    keyboard = [
        [InlineKeyboardButton("💳 ┃ شام كاش", callback_data="sham_cash")],
        [InlineKeyboardButton("📱 ┃ سيرياتيل كاش", callback_data="syriatel_cash")],
        [InlineKeyboardButton("🔙 ┃ إلغاء", callback_data="main")]
    ]
    
    text = (
        "📋 **ملخص طلبك**\n"
        "━━━━━━━━━━━━━━━━━━━\n"
        f"📱 الخدمة: *{service}*\n"
        f"{identifier_label}: `{identifier}`\n"
        f"💰 المبلغ: *{total_display}*\n"
        f"💵 الإجمالي: *{total:,} ل.س*\n\n"
        "👇 اختر طريقة الدفع:"
    )
    
    await query.edit_message_text(
        text,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ========== كتابة مبلغ مخصص ==========
async def custom_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    await query.message.chat.send_action(action="typing")
    await asyncio.sleep(0.2)
    
    currency = context.user_data.get('currency', 'syp')
    currency_name = "ليرة سورية" if currency == "syp" else "دولار أمريكي"
    context.user_data['step'] = 'amount'
    
    phone = context.user_data.get('phone_number', 'غير محدد')
    game_id = context.user_data.get('game_id', 'غير محدد')
    product_category = context.user_data.get('product_category', '')
    
    if product_category == 'game':
        identifier = game_id
        identifier_label = "🆔 ID اللاعب"
    else:
        identifier = phone
        identifier_label = "📱 الرقم"
    
    product_name = context.user_data.get('product_name', context.user_data.get('charge_type', 'غير محدد'))
    
    text = (
        f"✏️ **أدخل المبلغ المخصص**\n"
        f"━━━━━━━━━━━━━━━━━━━\n"
        f"🛍️ المنتج: *{product_name}*\n"
        f"{identifier_label}: `{identifier}`\n"
        f"💵 العملة: *{currency_name}*\n\n"
        f"📝 اكتب المبلغ الذي تريد شحنه:\n"
        f"🔹 أنت من يحدد المبلغ، بدون حدود!\n"
        f"🔹 يمكنك إلغاء العملية بكتابة /cancel"
    )
    
    await query.edit_message_text(
        text,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 ┃ رجوع", callback_data="charge")]
        ])
    )

# ========== معالجة المبلغ المدخل ==========
async def process_charge_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    step = context.user_data.get('step')
    
    # معالجة رقم الجوال
    if step == 'phone':
        await process_phone_number(update, context)
        return
    
    # معالجة ID اللاعب
    if step == 'game_id':
        await process_game_id(update, context)
        return
    
    # معالجة المبلغ
    if step == 'amount':
        try:
            amount = float(text.replace(',', ''))
            if amount <= 0:
                await update.message.reply_text("⚠️ الرجاء إدخال مبلغ أكبر من صفر.")
                return
            
            currency = context.user_data.get('currency', 'syp')
            phone = context.user_data.get('phone_number', 'غير محدد')
            game_id = context.user_data.get('game_id', 'غير محدد')
            product_category = context.user_data.get('product_category', '')
            
            if product_category == 'game':
                identifier = game_id
                identifier_label = "🆔 ID اللاعب"
            else:
                identifier = phone
                identifier_label = "📱 الرقم"
            
            if currency == "usd":
                total_syp = int(amount * USD_TO_SYP)
                total_display = f"{amount}$ ({total_syp:,} ل.س)"
                total = total_syp
            else:
                amount = int(amount)
                total_display = f"{amount:,} ل.س"
                total = amount
            
            context.user_data['amount'] = amount
            context.user_data['total'] = total
            context.user_data['step'] = None
            
            service = context.user_data.get('charge_type', context.user_data.get('product_name', 'غير محدد'))
            
            keyboard = [
                [InlineKeyboardButton("💳 ┃ شام كاش", callback_data="sham_cash")],
                [InlineKeyboardButton("📱 ┃ سيرياتيل كاش", callback_data="syriatel_cash")],
                [InlineKeyboardButton("🔙 ┃ إلغاء", callback_data="main")]
            ]
            
            await update.message.reply_text(
                f"📋 **ملخص طلبك**\n━━━━━━━━━━━━━━━━━━━\n\n"
                f"📱 الخدمة: *{service}*\n"
                f"{identifier_label}: `{identifier}`\n"
                f"💰 المبلغ: *{total_display}*\n"
                f"💵 الإجمالي: *{total:,} ل.س*\n\n"
                f"👇 اختر طريقة الدفع:",
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
            return
        except ValueError:
            await update.message.reply_text("⚠️ الرجاء إدخال رقم صحيح.")
            return
    
    await update.message.reply_text(
        "🔹 استخدم الأزرار للتنقل، أو اكتب /start للبدء من جديد."
    )

# ========== المنتجات ==========
async def product_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    category = query.data.split('_')[2]
    products = get_products_by_category(category)
    
    if not products:
        await query.edit_message_text(
            "📭 لا توجد منتجات في هذه الفئة حالياً.",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 رجوع", callback_data="entertainment")]
            ])
        )
        return
    
    keyboard = []
    for product in products:
        pid, name, cat, desc, price, price_usd, is_price_fixed = product
        if is_price_fixed:
            price_display = f"{price} ل.س"
        else:
            price_display = "💰 يحدده العميل"
        keyboard.append([InlineKeyboardButton(f"{name} - {price_display}", callback_data=f"prod_{pid}")])
    
    keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="entertainment")])
    
    cat_name = "جوال" if category == "mobile" else "تطبيقات دردشة" if category == "chat_app" else "ألعاب" if category == "game" else "اشتراكات"
    
    await query.edit_message_text(
        f"🛍️ **{cat_name}**\n━━━━━━━━━━━━━━━━━━━\n👇 اختر المنتج:",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def product_charge(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    product_id = int(query.data.split('_')[1])
    product = get_product(product_id)
    
    if not product:
        await query.edit_message_text("⚠️ المنتج غير موجود.")
        return
    
    pid, name, category, description, price, price_usd, is_price_fixed, is_active = product[:8]
    
    context.user_data['product_id'] = product_id
    context.user_data['product_name'] = name
    context.user_data['product_category'] = category
    context.user_data['charge_type'] = name
    context.user_data['is_price_fixed'] = is_price_fixed
    context.user_data['product_price'] = price
    context.user_data['product_price_usd'] = price_usd
    
    # تحديد الخطوة حسب الفئة
    if category == 'game':
        context.user_data['step'] = 'game_id'
        id_label = "🆔 ID اللاعب"
        id_example = "Player_123"
    else:
        context.user_data['step'] = 'phone'
        id_label = "📱 رقم الجوال"
        id_example = "0933333333"
    
    await query.edit_message_text(
        f"🛍️ **{name}**\n━━━━━━━━━━━━━━━━━━━\n"
        f"📄 {description or 'لا يوجد وصف'}\n"
        f"💰 السعر: {price} ل.س / {price_usd}$\n"
        f"📊 نوع السعر: {'ثابت' if is_price_fixed else 'مفتوح (العميل يحدد السعر)'}\n\n"
        f"📱 **أدخل {id_label}:**\n"
        f"مثال: `{id_example}`",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 ┃ رجوع", callback_data="entertainment")]
        ])
    )
