from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
import asyncio

USD_TO_SYP = 15000

async def entertainment_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    keyboard = [
        [InlineKeyboardButton("💬 واتساب", callback_data="whatsapp")],
        [InlineKeyboardButton("💬 تيليغرام", callback_data="telegram")],
        [InlineKeyboardButton("💬 فيسبوك ماسنجر", callback_data="messenger")],
        [InlineKeyboardButton("💬 سناب شات", callback_data="snapchat")],
        [InlineKeyboardButton("🔍 ┃ بحث في تطبيقات الدردشة", callback_data="search_chat")],
        [InlineKeyboardButton("🔙 ┃ رجوع للقائمة الرئيسية", callback_data="main")]
    ]
    
    await query.edit_message_text(
    "📱 اختر تطبيق الدردشة اللي تريد شحنه:",
    reply_markup=InlineKeyboardMarkup(keyboard)
)

async def whatsapp_charge(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    context.user_data['charge_type'] = 'واتساب'
    context.user_data['app_type'] = 'whatsapp'
    context.user_data['step'] = 'app_amount'
    
    keyboard = [
        [InlineKeyboardButton("5$", callback_data="wa_5"),
         InlineKeyboardButton("10$", callback_data="wa_10")],
        [InlineKeyboardButton("20$", callback_data="wa_20"),
         InlineKeyboardButton("50$", callback_data="wa_50")],
        [InlineKeyboardButton("✏️ ┃ كتابة مبلغ مخصص", callback_data="custom_wa")],
        [InlineKeyboardButton("🔙 ┃ رجوع للقائمة الرئيسية", callback_data="main")]
    ]
    
    await query.edit_message_text(
        "💬 **واتساب**\n━━━━━━━━━━━━━━━━━━━\n"
        "💰 اختر الفئة المناسبة:",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def telegram_charge(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    context.user_data['charge_type'] = 'تيليغرام'
    context.user_data['app_type'] = 'telegram'
    context.user_data['step'] = 'app_amount'
    
    keyboard = [
        [InlineKeyboardButton("5$", callback_data="tg_5"),
         InlineKeyboardButton("10$", callback_data="tg_10")],
        [InlineKeyboardButton("20$", callback_data="tg_20"),
         InlineKeyboardButton("50$", callback_data="tg_50")],
        [InlineKeyboardButton("✏️ ┃ كتابة مبلغ مخصص", callback_data="custom_tg")],
        [InlineKeyboardButton("🔙 ┃ رجوع للقائمة الرئيسية", callback_data="main")]
    ]
    
    await query.edit_message_text(
        "💬 **تيليغرام**\n━━━━━━━━━━━━━━━━━━━\n"
        "💰 اختر الفئة المناسبة:",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def messenger_charge(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    context.user_data['charge_type'] = 'فيسبوك ماسنجر'
    context.user_data['app_type'] = 'messenger'
    context.user_data['step'] = 'app_amount'
    
    keyboard = [
        [InlineKeyboardButton("5$", callback_data="ms_5"),
         InlineKeyboardButton("10$", callback_data="ms_10")],
        [InlineKeyboardButton("20$", callback_data="ms_20"),
         InlineKeyboardButton("50$", callback_data="ms_50")],
        [InlineKeyboardButton("✏️ ┃ كتابة مبلغ مخصص", callback_data="custom_ms")],
        [InlineKeyboardButton("🔙 ┃ رجوع للقائمة الرئيسية", callback_data="main")]
    ]
    
    await query.edit_message_text(
        "💬 **فيسبوك ماسنجر**\n━━━━━━━━━━━━━━━━━━━\n"
        "💰 اختر الفئة المناسبة:",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def snapchat_charge(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    context.user_data['charge_type'] = 'سناب شات'
    context.user_data['app_type'] = 'snapchat'
    context.user_data['step'] = 'app_amount'
    
    keyboard = [
        [InlineKeyboardButton("5$", callback_data="sc_5"),
         InlineKeyboardButton("10$", callback_data="sc_10")],
        [InlineKeyboardButton("20$", callback_data="sc_20"),
         InlineKeyboardButton("50$", callback_data="sc_50")],
        [InlineKeyboardButton("✏️ ┃ كتابة مبلغ مخصص", callback_data="custom_sc")],
        [InlineKeyboardButton("🔙 ┃ رجوع للقائمة الرئيسية", callback_data="main")]
    ]
    
    await query.edit_message_text(
        "💬 **سناب شات**\n━━━━━━━━━━━━━━━━━━━\n"
        "💰 اختر الفئة المناسبة:",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ========== معالجات اختيار المبالغ ==========
async def app_amount_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    try:
        amount = int(query.data.split('_')[1])
    except:
        await query.edit_message_text("⚠️ حدث خطأ. حاول مرة أخرى.")
        return
    
    context.user_data['amount'] = amount
    context.user_data['total'] = amount
    context.user_data['step'] = None
    
    service = context.user_data.get('charge_type', 'غير محدد')
    
    keyboard = [
        [InlineKeyboardButton("💳 ┃ شام كاش", callback_data="sham_cash")],
        [InlineKeyboardButton("📱 ┃ سيرياتيل كاش", callback_data="syriatel_cash")],
        [InlineKeyboardButton("🔙 ┃ إلغاء", callback_data="main")]
    ]
    
    text = (
        "📋 **ملخص طلبك**\n"
        "━━━━━━━━━━━━━━━━━━━\n"
        f"📱 الخدمة: *{service}*\n"
        f"💰 المبلغ: *{amount}$*\n"
        f"💵 الإجمالي: *{amount}$*\n\n"
        "👇 اختر طريقة الدفع:"
    )
    
    await query.edit_message_text(
        text,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def custom_app_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    context.user_data['step'] = 'app_amount'
    
    await query.edit_message_text(
        "✏️ **أدخل المبلغ المخصص بالدولار:**\n\n"
        "🔹 أنت من يحدد المبلغ!\n"
        "🔹 يمكنك إلغاء العملية بكتابة /cancel",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 ┃ رجوع للقائمة الرئيسية", callback_data="main")]
        ])
    )

async def process_app_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    
    if context.user_data.get('step') == 'app_amount':
        try:
            amount = float(text.replace(',', ''))
            if amount <= 0:
                await update.message.reply_text("⚠️ الرجاء إدخال مبلغ أكبر من صفر.")
                return
            
            amount = int(amount)
            context.user_data['amount'] = amount
            context.user_data['total'] = amount
            context.user_data['step'] = None
            
            service = context.user_data.get('charge_type', 'غير محدد')
            
            keyboard = [
                [InlineKeyboardButton("💳 ┃ شام كاش", callback_data="sham_cash")],
                [InlineKeyboardButton("📱 ┃ سيرياتيل كاش", callback_data="syriatel_cash")],
                [InlineKeyboardButton("🔙 ┃ إلغاء", callback_data="main")]
            ]
            
            await update.message.reply_text(
                f"📋 **ملخص طلبك**\n━━━━━━━━━━━━━━━━━━━\n\n"
                f"📱 الخدمة: *{service}*\n"
                f"💰 المبلغ: *{amount}$*\n"
                f"💵 الإجمالي: *{amount}$*\n\n"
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
