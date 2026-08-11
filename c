import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters
from config import TOKEN, ADMIN_ID

# استيراد المعالجات من handlers
from handlers import (
    start, main_menu,
    charge_menu, syriatel_charge, mtn_charge, apps_charge,
    sham_cash, syriatel_cash, payment_done, cancel_order,
    support, my_orders,
    admin_panel, admin_stats, admin_pending, admin_confirm, admin_cancel, admin_back, confirm_order,
    setup_auto_recharge,
    handle_smart_chat,
    joke, joke_button
)

# إعداد التسجيل
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def main():
    print("🪄 بدء تشغيل المتجر السحري...")
    
    app = Application.builder().token(TOKEN).build()
    
    # ========== الأوامر ==========
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("joke", joke))
    app.add_handler(CommandHandler("confirm_order", confirm_order))
    app.add_handler(CommandHandler("cancel_order", cancel_order))
    
    # ========== القائمة الرئيسية ==========
    app.add_handler(CallbackQueryHandler(main_menu, pattern="^main$"))
    
    # ========== خدمات الشحن ==========
    app.add_handler(CallbackQueryHandler(charge_menu, pattern="^charge$"))
    app.add_handler(CallbackQueryHandler(syriatel_charge, pattern="^syriatel$"))
    app.add_handler(CallbackQueryHandler(mtn_charge, pattern="^mtn$"))
    app.add_handler(CallbackQueryHandler(apps_charge, pattern="^entertainment$"))
    
    # ========== الدفع ==========
    app.add_handler(CallbackQueryHandler(sham_cash, pattern="^sham_cash$"))
    app.add_handler(CallbackQueryHandler(syriatel_cash, pattern="^syriatel_cash$"))
    app.add_handler(CallbackQueryHandler(payment_done, pattern="^payment_done$"))
    
    # ========== الدعم والطلبات ==========
    app.add_handler(CallbackQueryHandler(support, pattern="^support$"))
    app.add_handler(CallbackQueryHandler(my_orders, pattern="^my_orders$"))
    
    # ========== الشحن التلقائي ==========
    app.add_handler(CallbackQueryHandler(setup_auto_recharge, pattern="^auto_recharge$"))
    
    # ========== النكات ==========
    app.add_handler(CallbackQueryHandler(joke_button, pattern="^joke$"))
    
    # ========== الإدمن ==========
    app.add_handler(CallbackQueryHandler(admin_panel, pattern="^admin_panel$"))
    app.add_handler(CallbackQueryHandler(admin_stats, pattern="^admin_stats$"))
    app.add_handler(CallbackQueryHandler(admin_pending, pattern="^admin_pending$"))
    app.add_handler(CallbackQueryHandler(admin_confirm, pattern="^admin_confirm$"))
    app.add_handler(CallbackQueryHandler(admin_cancel, pattern="^admin_cancel$"))
    app.add_handler(CallbackQueryHandler(admin_back, pattern="^admin_back$"))
    
    # ========== الرسائل النصية ==========
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_smart_chat))
    
    # ========== تشغيل البوت ==========
    print("✅ البوت يعمل! 🚀")
    app.run_polling()

if __name__ == "__main__":
    main()

