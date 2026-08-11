import os
import logging
import asyncio
import sys
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# ========== الإعدادات ==========
TOKEN = os.environ.get("TOKEN")
if not TOKEN:
    print("❌ خطأ: TOKEN غير موجود في متغيرات البيئة")
    sys.exit(1)

ADMIN_ID = int(os.environ.get("ADMIN_ID", 123456789))

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ========== دالة الترحيب ==========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🌟 مرحباً بك في المتجر السحري! 🌟\n"
        "━━━━━━━━━━━━━━━━━━━\n"
        "📌 اختر خدمتك المفضلة من القائمة:",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("📱 شحن", callback_data="charge")],
            [InlineKeyboardButton("🎮 ألعاب", callback_data="games")],
            [InlineKeyboardButton("📱 شحن تطبيقات", callback_data="apps")],
        ])
    )

# ========== دالة زر شحن ==========
async def charge(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "📱 **شحن رصيد الجوال**\n━━━━━━━━━━━━━━━━━━━\n👇 اختر شركة الجوال:",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("📱 سيرياتيل", callback_data="syriatel")],
            [InlineKeyboardButton("📱 MTN", callback_data="mtn")],
            [InlineKeyboardButton("🔙 رجوع", callback_data="main")]
        ])
    )

# ========== دالة رجوع ==========
async def main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "🌟 مرحباً بك في المتجر السحري! 🌟\n"
        "━━━━━━━━━━━━━━━━━━━\n"
        "📌 اختر خدمتك المفضلة من القائمة:",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("📱 شحن", callback_data="charge")],
            [InlineKeyboardButton("🎮 ألعاب", callback_data="games")],
            [InlineKeyboardButton("📱 شحن تطبيقات", callback_data="apps")],
        ])
    )

# ========== دالة ألعاب ==========
async def games(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "🎮 **شحن ألعاب**\n━━━━━━━━━━━━━━━━━━━\n"
        "👇 اختر اللعبة:",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🎮 فيفا", callback_data="fifa")],
            [InlineKeyboardButton("🎮 ببجي", callback_data="pubg")],
            [InlineKeyboardButton("🔙 رجوع", callback_data="main")]
        ])
    )

# ========== دالة تطبيقات ==========
async def apps(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "📱 **شحن تطبيقات**\n━━━━━━━━━━━━━━━━━━━\n"
        "👇 اختر التطبيق:",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("💬 واتساب", callback_data="whatsapp")],
            [InlineKeyboardButton("💬 تيليغرام", callback_data="telegram")],
            [InlineKeyboardButton("🔙 رجوع", callback_data="main")]
        ])
    )

# ========== دالة رئيسية ==========
def main():
    print("🪄 بدء تشغيل المتجر السحري...")
    
    try:
        # بناء التطبيق
        app = Application.builder().token(TOKEN).build()
        
        # الأوامر
        app.add_handler(CommandHandler("start", start))
        
        # أزرار القائمة الرئيسية
        app.add_handler(CallbackQueryHandler(main_menu, pattern="^main$"))
        app.add_handler(CallbackQueryHandler(charge, pattern="^charge$"))
        app.add_handler(CallbackQueryHandler(games, pattern="^games$"))
        app.add_handler(CallbackQueryHandler(apps, pattern="^apps$"))
        
        # أزرار الألعاب
        app.add_handler(CallbackQueryHandler(lambda q,c: q.answer(), pattern="^fifa$"))
        app.add_handler(CallbackQueryHandler(lambda q,c: q.answer(), pattern="^pubg$"))
        
        # أزرار التطبيقات
        app.add_handler(CallbackQueryHandler(lambda q,c: q.answer(), pattern="^whatsapp$"))
        app.add_handler(CallbackQueryHandler(lambda q,c: q.answer(), pattern="^telegram$"))
        
        print("✅ تم إضافة جميع المعالجات!")
        print("🚀 البوت يعمل...")
        
        # تشغيل البوت
        app.run_polling()
        
    except Exception as e:
        print(f"❌ خطأ: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
