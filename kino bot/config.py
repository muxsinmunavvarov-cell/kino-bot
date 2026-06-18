# ============================================================
#   config.py — Bot sozlamalari
#   Bu faylni .env ga ko'chirish tavsiya etiladi
# ============================================================

BOT_TOKEN = "8811495006:AAGSTwy2qhlEw7ar-hrPuaq9M20IWdFU7Jo"          # @BotFather dan oling

# Admin ID lari (Telegram user ID)
ADMIN_IDS = [ 8760217648]                    # o'zingizning ID ni yozing

# Majburiy obuna kanallari (4 ta)
CHANNELS = [
    {"id": "@kanal1", "name": "📢 Kanal 1", "url": "https://t.me/+wjUyw6fsZMljYWIy"},
    {"id": "@kanal2", "name": "🎬 Kanal 2", "url": "https://t.me/+_dN4PZbU6JlhNGZi"},
    {"id": "@kanal3", "name": "🎥 Kanal 3", "url": "https://t.me/+zCtsotsXs51kNzhi"},
    {"id": "@kanal4", "name": "🍿 Kanal 4", "url": "https://t.me/+9zINq1_GsZ1hNjky"},
]

# Bot sozlamalari
BOT_NAME = " kayfi bot🎥 "
WELCOME_TEXT = (
    "🎬 <b>Kino Botga Xush Kelibsiz!</b>\n\n"
    "Bu botda minglab kinolarni topishingiz mumkin.\n"
    "Kino kodini yuboring yoki qidirish tugmasini bosing.\n\n"
    "🔥 Har kuni yangi kinolar qo'shiladi!"
)

# SQLite fayl nomi
DB_NAME = "kinobot.db"
