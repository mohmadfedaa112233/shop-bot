import asyncio
from datetime import datetime
from database.db import get_all_active_recharges
from handlers.auto_recharge import send_recharge_reminder

async def send_reminders(bot):
    """إرسال تذكيرات للعملاء قبل يوم من الشحن"""
    today = datetime.now().day
    recharges = get_all_active_recharges()
    
    for recharge in recharges:
        recharge_day = recharge[5]  # مؤشر العمود recharge_day
        user_id = recharge[1]       # مؤشر العمود user_id
        
        # إذا كان غداً هو يوم الشحن
        if (recharge_day - today) == 1:
            await send_recharge_reminder(bot, user_id, recharge_day)

async def start_scheduler(bot):
    """جدولة المهام"""
    while True:
        await asyncio.sleep(3600)  # كل ساعة
        try:
            await send_reminders(bot)
        except Exception as e:
            print(f"⚠️ خطأ في التذكيرات: {e}")
