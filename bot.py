import logging
import traceback
import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters
from config import TOKEN, ADMIN_ID

from handlers import (
    start, main_menu,
    charge_menu, syriatel_charge, mtn_charge,
    select_currency, amount_selected, custom_amount, process_charge_amount,
    process_phone_number, process_game_id,
    product_menu, product_charge,
    entertainment_menu, whatsapp_charge, telegram_charge, messenger_charge, snapchat_charge,
    app_amount_selected, custom_app_amount, process_app_amount,
    games_charge_menu, game_product_charge,
    payment_methods,
    sham_cash, syriatel_cash, payment_done, cancel_order,
    support, my_orders,
    refund_menu, request_refund, process_refund_reason,
    my_refunds, confirm_refund, reject_refund, admin_refunds,
    search_in_category, search_all_products, process_search,
    admin_panel, admin_stats, admin_pending, admin_confirm, admin_cancel, admin_back, confirm_order,
    admin_permissions_menu, add_admin_form, remove_admin_form, cmd_add_admin, cmd_remove_admin,
    admin_products_menu, admin_products_list, admin_products_add, admin_products_categories,
    add_product_name, add_product_category, add_product_description,
    add_product_price, add_product_price_usd, add_product_price_type,
    cmd_edit_product, cmd_toggle_product, cmd_delete_product,
    setup_auto_recharge,
    handle_smart_chat
)

from scheduler import start_scheduler

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def main():
    print("🪄 بدء تشغيل المتجر السحري المحسن...")
    
    try:
        app = Application.builder().token(TOKEN).build()
        
        # ========== الأوامر ==========
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CommandHandler("confirm_order", confirm_order))
        app.add_handler(CommandHandler("cancel_order", cancel_order))
        app.add_handler(CommandHandler("confirm_refund", confirm_refund))
        app.add_handler(CommandHandler("reject_refund", reject_refund))
        
        # ========== القائمة الرئيسية ==========
        app.add_handler(CallbackQueryHandler(main_menu, pattern="^main$"))
        
        # ========== الفاصل ==========
        app.add_handler(CallbackQueryHandler(lambda u,c: c.answer(), pattern="^none$"))
        
        # ========== شحن رصيد جوال ==========
        app.add_handler(CallbackQueryHandler(charge_menu, pattern="^charge$"))
        app.add_handler(CallbackQueryHandler(syriatel_charge, pattern="^syriatel$"))
        app.add_handler(CallbackQueryHandler(mtn_charge, pattern="^mtn$"))
        
        # ========== اختيار العملة والمبلغ ==========
        app.add_handler(CallbackQueryHandler(select_currency, pattern="^currency_"))
        app.add_handler(CallbackQueryHandler(amount_selected, pattern="^amount_"))
        app.add_handler(CallbackQueryHandler(custom_amount, pattern="^custom_amount$"))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, process_charge_amount))
        
        # ========== المنتجات ==========
        app.add_handler(CallbackQueryHandler(product_menu, pattern="^prod_category_"))
        app.add_handler(CallbackQueryHandler(product_charge, pattern="^prod_"))
        
        # ========== تطبيقات الدردشة ==========
        app.add_handler(CallbackQueryHandler(entertainment_menu, pattern="^entertainment$"))
        app.add_handler(CallbackQueryHandler(whatsapp_charge, pattern="^whatsapp$"))
        app.add_handler(CallbackQueryHandler(telegram_charge, pattern="^telegram$"))
        app.add_handler(CallbackQueryHandler(messenger_charge, pattern="^messenger$"))
        app.add_handler(CallbackQueryHandler(snapchat_charge, pattern="^snapchat$"))
        app.add_handler(CallbackQueryHandler(app_amount_selected, pattern="^wa_"))
        app.add_handler(CallbackQueryHandler(app_amount_selected, pattern="^tg_"))
        app.add_handler(CallbackQueryHandler(app_amount_selected, pattern="^ms_"))
        app.add_handler(CallbackQueryHandler(app_amount_selected, pattern="^sc_"))
        app.add_handler(CallbackQueryHandler(custom_app_amount, pattern="^custom_wa$"))
        app.add_handler(CallbackQueryHandler(custom_app_amount, pattern="^custom_tg$"))
        app.add_handler(CallbackQueryHandler(custom_app_amount, pattern="^custom_ms$"))
        app.add_handler(CallbackQueryHandler(custom_app_amount, pattern="^custom_sc$"))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, process_app_amount))
        
        # ========== شحن ألعاب ==========
        app.add_handler(CallbackQueryHandler(games_charge_menu, pattern="^games_charge$"))
        app.add_handler(CallbackQueryHandler(game_product_charge, pattern="^game_prod_"))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, process_game_id))
        
        # ========== طرق الدفع ==========
        app.add_handler(CallbackQueryHandler(payment_methods, pattern="^payment_methods$"))
        
        # ========== الدفع ==========
        app.add_handler(CallbackQueryHandler(sham_cash, pattern="^sham_cash$"))
        app.add_handler(CallbackQueryHandler(syriatel_cash, pattern="^syriatel_cash$"))
        app.add_handler(CallbackQueryHandler(payment_done, pattern="^payment_done$"))
        
        # ========== الدعم والطلبات ==========
        app.add_handler(CallbackQueryHandler(support, pattern="^support$"))
        app.add_handler(CallbackQueryHandler(my_orders, pattern="^my_orders$"))
        
        # ========== الاستردادات ==========
        app.add_handler(CallbackQueryHandler(refund_menu, pattern="^refund$"))
        app.add_handler(CallbackQueryHandler(request_refund, pattern="^refund_order_"))
        app.add_handler(CallbackQueryHandler(my_refunds, pattern="^my_refunds$"))
        app.add_handler(CallbackQueryHandler(admin_refunds, pattern="^admin_refunds$"))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, process_refund_reason))
        
        # ========== البحث ==========
        app.add_handler(CallbackQueryHandler(search_all_products, pattern="^search_all$"))
        app.add_handler(CallbackQueryHandler(lambda u,c: search_in_category(u,c,'mobile'), pattern="^search_mobile$"))
        app.add_handler(CallbackQueryHandler(lambda u,c: search_in_category(u,c,'game'), pattern="^search_game$"))
        app.add_handler(CallbackQueryHandler(lambda u,c: search_in_category(u,c,'chat_app'), pattern="^search_chat$"))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, process_search))
        
        # ========== الشحن التلقائي ==========
        app.add_handler(CallbackQueryHandler(setup_auto_recharge, pattern="^auto_recharge$"))
        
        # ========== الإدمن ==========
        app.add_handler(CallbackQueryHandler(admin_panel, pattern="^admin_panel$"))
        app.add_handler(CallbackQueryHandler(admin_stats, pattern="^admin_stats$"))
        app.add_handler(CallbackQueryHandler(admin_pending, pattern="^admin_pending$"))
        app.add_handler(CallbackQueryHandler(admin_confirm, pattern="^admin_confirm$"))
        app.add_handler(CallbackQueryHandler(admin_cancel, pattern="^admin_cancel$"))
        app.add_handler(CallbackQueryHandler(admin_back, pattern="^admin_back$"))
        
        # ========== إدارة الصلاحيات ==========
        app.add_handler(CallbackQueryHandler(admin_permissions_menu, pattern="^admin_permissions$"))
        app.add_handler(CallbackQueryHandler(add_admin_form, pattern="^add_admin_form$"))
        app.add_handler(CallbackQueryHandler(remove_admin_form, pattern="^remove_admin_form$"))
        app.add_handler(CommandHandler("add_admin", cmd_add_admin))
        app.add_handler(CommandHandler("remove_admin", cmd_remove_admin))
        
        # ========== إدارة المنتجات ==========
        app.add_handler(CallbackQueryHandler(admin_products_menu, pattern="^admin_products$"))
        app.add_handler(CallbackQueryHandler(admin_products_list, pattern="^admin_products_list$"))
        app.add_handler(CallbackQueryHandler(admin_products_add, pattern="^admin_products_add$"))
        app.add_handler(CallbackQueryHandler(admin_products_categories, pattern="^admin_products_categories$"))
        app.add_handler(CallbackQueryHandler(add_product_category, pattern="^add_cat_"))
        app.add_handler(CallbackQueryHandler(add_product_description, pattern="^add_desc_skip$"))
        app.add_handler(CallbackQueryHandler(add_product_price_type, pattern="^price_"))
        app.add_handler(CallbackQueryHandler(cmd_toggle_product, pattern="^toggle_"))
        app.add_handler(CallbackQueryHandler(cmd_delete_product, pattern="^delete_"))
        app.add_handler(CommandHandler("edit_product", cmd_edit_product))
        
        # ========== الرسائل النصية العامة ==========
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_smart_chat))
        
        print("✅ تم إضافة جميع المعالجات!")
        print("🔄 تشغيل المؤقت للتذكيرات...")
        
        async def start_scheduler_task():
            await start_scheduler(app.bot)
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.create_task(start_scheduler_task())
        
        print("🚀 البوت يعمل بسرعة فائقة!")
        app.run_polling()
        
    except Exception as e:
        print(f"❌ خطأ: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    main()
