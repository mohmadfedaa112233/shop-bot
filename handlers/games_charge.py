from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.db import get_products_by_category, get_product
import asyncio

async def games_charge_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """قائمة شحن الألعاب"""
    query = update.callback_query
    await query.answer()
    
    products = get_products_by_category('game')
    
    if not products:
        await query.edit_message_text(
            "🎮 **شحن ألعاب**\n━━━━━━━━━━━━━━━━━━━\n\n"
            "📭 لا توجد ألعاب متاحة حالياً.\n"
            "🔹 سيتم إضافتها قريباً!",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔍 ┃ بحث في الألعاب", callback_data="search_game")],
                [InlineKeyboardButton("🔙 رجوع", callback_data="main")]
            ])
        )
        return
    
    keyboard = []
    for product in products:
        pid, name, cat, description, price, price_usd, is_price_fixed = product
        price_display = f"{price} ل.س" if is_price_fixed else "💰 يحدده العميل"
        keyboard.append([InlineKeyboardButton(f"🎮 {name} - {price_display}", callback_data=f"game_prod_{pid}")])
    
    keyboard.append([InlineKeyboardButton("🔍 ┃ بحث في الألعاب", callback_data="search_game")])
    keyboard.append([InlineKeyboardButton("🔙 رجوع للقائمة", callback_data="main")])
    
    await query.edit_message_text(
        "🎮 **شحن ألعاب**\n━━━━━━━━━━━━━━━━━━━\n"
        "👇 اختر اللعبة اللي تريد شحنها:",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def game_product_charge(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """شحن لعبة معينة - يطلب ID اللاعب"""
    query = update.callback_query
    await query.answer()
    
    product_id = int(query.data.split('_')[2])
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
    context.user_data['step'] = 'game_id'
    
    await query.edit_message_text(
        f"🎮 **{name}**\n━━━━━━━━━━━━━━━━━━━\n"
        f"📄 {description or 'لا يوجد وصف'}\n"
        f"💰 السعر: {price} ل.س / {price_usd}$\n"
        f"📊 نوع السعر: {'ثابت' if is_price_fixed else 'مفتوح (العميل يحدد السعر)'}\n\n"
        f"🆔 **أدخل ID اللاعب:**\n"
        f"📝 أدخل معرفك في اللعبة\n"
        f"مثال: `Player_123` أو `123456789`\n\n"
        f"🔹 يمكنك إلغاء العملية بكتابة /cancel",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 ┃ رجوع", callback_data="games_charge")]
        ])
    )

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
