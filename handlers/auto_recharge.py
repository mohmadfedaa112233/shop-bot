from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

async def setup_auto_recharge(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """إعداد الشحن التلقائي"""
    query = update.callback_query
    await query.answer()

    keyboard = [
        [InlineKeyboardButton("📱 إعداد جديد", callback_data="auto_new")],
        [InlineKeyboardButton("📋 عرض الإعداد", callback_data="auto_view")],
        [InlineKeyboardButton("🔙 رجوع للقائمة", callback_data="main")]
    ]

    await query.edit_message_text(
        "🔄 **الشحن التلقائي**\n\n"
        "🔹 هذه الخدمة تتيح لك شحن رصيد جوالك تلقائياً كل شهر.\n"
        "🔹 اختر الإعداد المناسب لك:\n\n"
        "📱 سيرياتيل أو MTN\n"
        "💰 أي مبلغ تريده\n"
        "📅 اليوم المناسب لك",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def auto_new(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """إعداد جديد للشحن التلقائي"""
    query = update.callback_query
    await query.answer()

    await query.edit_message_text(
        "📱 **إعداد الشحن التلقائي الجديد**\n\n"
        "الرجاء إدخال رقم جوالك (مع رمز الدولة):\n"
        "مثال: 00963123456789\n\n"
        "🔹 يمكنك إلغاء العملية بأمر /cancel",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع", callback_data="auto_recharge")]
        ])
    )
    context.user_data['auto_step'] = 'phone'

async def auto_view(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض إعداد الشحن التلقائي الحالي"""
    query = update.callback_query
    await query.answer()

    await query.edit_message_text(
        "📋 **لا يوجد إعداد للشحن التلقائي حالياً.**\n\n"
        "🔹 استخدم زر 'إعداد جديد' لتفعيل الخدمة.",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع", callback_data="auto_recharge")]
        ])
    )

async def auto_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """استقبال رقم الجوال للشحن التلقائي"""
    text = update.message.text.strip()

    if len(text) < 10:
        await update.message.reply_text("⚠️ الرقم قصير جداً. الرجاء إدخال رقم صحيح مع رمز الدولة.")
        return

    context.user_data['auto_phone'] = text
    context.user_data['auto_step'] = 'provider'

    keyboard = [
        [InlineKeyboardButton("📱 سيرياتيل", callback_data="auto_provider_syriatel")],
        [InlineKeyboardButton("📱 MTN", callback_data="auto_provider_mtn")],
        [InlineKeyboardButton("🔙 إلغاء", callback_data="auto_recharge")]
    ]

    await update.message.reply_text(
        "📡 اختر مشغل الجوال:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def auto_provider(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """اختيار مشغل الجوال"""
    query = update.callback_query
    await query.answer()

    provider = "سيرياتيل" if "syriatel" in query.data else "MTN"
    context.user_data['auto_provider'] = provider
    context.user_data['auto_step'] = 'amount'

    keyboard = [
        [InlineKeyboardButton("500 ل.س", callback_data="auto_amount_500"),
         InlineKeyboardButton("1000 ل.س", callback_data="auto_amount_1000")],
        [InlineKeyboardButton("2000 ل.س", callback_data="auto_amount_2000"),
         InlineKeyboardButton("5000 ل.س", callback_data="auto_amount_5000")],
        [InlineKeyboardButton("🔙 إلغاء", callback_data="auto_recharge")]
    ]

    await query.edit_message_text(
        "💰 **اختر المبلغ الشهري:**",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def auto_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """اختيار المبلغ"""
    query = update.callback_query
    await query.answer()

    amount = int(query.data.split('_')[2])
    context.user_data['auto_amount'] = amount
    context.user_data['auto_step'] = 'day'

    # أزرار اختيار اليوم (من 1 إلى 28)
    keyboard = []
    row = []
    for i in range(1, 29):
        row.append(InlineKeyboardButton(str(i), callback_data=f"auto_day_{i}"))
        if len(row) == 7:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)

    keyboard.append([InlineKeyboardButton("🔙 إلغاء", callback_data="auto_recharge")])

    await query.edit_message_text(
        "📅 **اختر يوم الشحن:**\n\n"
        "في أي يوم من الشهر تريد شحن رصيدك تلقائياً؟",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def auto_day(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """تحديد يوم الشحن"""
    query = update.callback_query
    await query.answer()

    day = int(query.data.split('_')[2])
    phone = context.user_data.get('auto_phone', 'غير محدد')
    provider = context.user_data.get('auto_provider', 'غير محدد')
    amount = context.user_data.get('auto_amount', 0)

    await query.edit_message_text(
        f"✅ **تم إعداد الشحن التلقائي بنجاح!** 🎉\n\n"
        f"📱 الرقم: {phone}\n"
        f"📡 المشغل: {provider}\n"
        f"💰 المبلغ: {amount} ل.س\n"
        f"📅 يوم الشحن: {day} من كل شهر\n\n"
        f"🔹 سيتم شحن رصيدك تلقائياً في يوم {day} من كل شهر.\n"
        f"🔹 يمكنك إلغاء الخدمة في أي وقت.\n\n"
        f"🌟 شكراً لثقتك بنا!",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="main")]
        ])
    )
async def send_recharge_reminder(bot, user_id, recharge_day):
    """إرسال تذكير للعميل بالشحن التلقائي"""
    await bot.send_message(
        chat_id=user_id,
        text=f"🔔 **تذكير بالشحن التلقائي** 🔔\n\n"
             f"غداً هو يوم {recharge_day} من الشهر، موعد شحن رصيدك التلقائي.\n"
             f"تأكد من وجود رصيد كافٍ في محفظتك.\n\n"
             f"🔹 يمكنك إلغاء الخدمة من قائمة 'الشحن التلقائي'.\n"
             f"🌟 شكراً لثقتك بنا!",
        parse_mode='Markdown'
    )
