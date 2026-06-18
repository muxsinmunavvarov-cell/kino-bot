# ============================================================
#   admin.py — Admin panel handlerlari
# ============================================================

import logging
import asyncio
from telegram import Update, Bot
from telegram.ext import ContextTypes, ConversationHandler
from telegram.error import TelegramError

from config import ADMIN_IDS, CHANNELS, BOT_NAME
from database import (
    add_movie, delete_movie, count_movies, count_users,
    get_all_users, get_recent_movies, get_top_movies
)
from keyboards import admin_menu, main_menu, cancel_keyboard

logger = logging.getLogger(__name__)


# ════════════════════════════════════════════════════════════
#   ADMIN TEKSHIRUVI
# ════════════════════════════════════════════════════════════

def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


def admin_only(func):
    """Decorator: faqat adminlar uchun."""
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not is_admin(update.effective_user.id):
            await update.message.reply_text("❌ Sizda ruxsat yo'q!")
            return ConversationHandler.END
        return await func(update, context)
    return wrapper


# ════════════════════════════════════════════════════════════
#   ADMIN START
# ════════════════════════════════════════════════════════════

async def admin_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ Sizda ruxsat yo'q!")
        return
    await update.message.reply_text(
        "🔐 <b>Admin Panel</b>\n\nXush kelibsiz!",
        parse_mode="HTML",
        reply_markup=admin_menu(),
    )


# ════════════════════════════════════════════════════════════
#   KINO QO'SHISH — ConversationHandler
# ════════════════════════════════════════════════════════════

ADD_CODE, ADD_TITLE, ADD_DESC, ADD_FILE = range(4)


async def handle_add_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Birinchi qadam: kino kodi so'rash."""
    if not is_admin(update.effective_user.id):
        return ConversationHandler.END

    await update.message.reply_text(
        "➕ <b>Yangi kino qo'shish</b>\n\n"
        "1️⃣ Kino kodini yozing (masalan: <code>KINO001</code>):\n\n"
        "❌ Bekor qilish uchun tugmani bosing.",
        parse_mode="HTML",
        reply_markup=cancel_keyboard(),
    )
    return ADD_CODE


async def handle_add_title(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ikkinchi qadam: sarlavha."""
    code = update.message.text.strip().upper()

    # Mavjudligini tekshirish
    from database import get_movie_by_code
    if get_movie_by_code(code):
        await update.message.reply_text(
            f"⚠️ <b>{code}</b> kodi allaqachon mavjud!\n\nBoshqa kod yozing:",
            parse_mode="HTML",
        )
        return ADD_CODE

    context.user_data["movie_code"] = code
    await update.message.reply_text(
        "2️⃣ Kino sarlavhasini yozing (masalan: <b>Joker 2024</b>):",
        parse_mode="HTML",
    )
    return ADD_TITLE


async def handle_add_desc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Uchinchi qadam: tavsif."""
    context.user_data["movie_title"] = update.message.text.strip()
    await update.message.reply_text(
        "3️⃣ Kino tavsifini yozing (ixtiyoriy — o'tkazib yuborish uchun <code>-</code> yozing):",
        parse_mode="HTML",
    )
    return ADD_DESC


async def handle_add_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """To'rtinchi qadam: fayl."""
    desc = update.message.text.strip()
    context.user_data["movie_desc"] = "" if desc == "-" else desc
    await update.message.reply_text(
        "4️⃣ Endi kino faylini yuboring (video yoki hujjat sifatida):",
        parse_mode="HTML",
    )
    return ADD_FILE


async def save_movie(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Beshinchi qadam: saqlash."""
    msg = update.message

    if msg.video:
        file_id = msg.video.file_id
        file_type = "video"
    elif msg.document:
        file_id = msg.document.file_id
        file_type = "document"
    else:
        await msg.reply_text("❌ Faqat video yoki hujjat yuboring!")
        return ADD_FILE

    code  = context.user_data.get("movie_code")
    title = context.user_data.get("movie_title")
    desc  = context.user_data.get("movie_desc", "")
    admin_id = update.effective_user.id

    success = add_movie(code, title, desc, file_id, file_type, admin_id)

    if success:
        await msg.reply_text(
            f"✅ <b>Kino muvaffaqiyatli qo'shildi!</b>\n\n"
            f"📌 Kod: <code>{code}</code>\n"
            f"🎬 Sarlavha: <b>{title}</b>",
            parse_mode="HTML",
            reply_markup=admin_menu(),
        )
    else:
        await msg.reply_text(
            "❌ Saqlashda xato yuz berdi. Qaytadan urinib ko'ring.",
            reply_markup=admin_menu(),
        )

    context.user_data.clear()
    return ConversationHandler.END


# handle_add_file aslida faylni kutadi, uni to'g'irlaymiz:
_handle_add_file_orig = handle_add_file

async def handle_add_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """To'rtinchi qadam yoki beshinci qadam."""
    msg = update.message

    # Fayl yuborilganda
    if msg.video or msg.document:
        return await save_movie(update, context)

    # Matn — tavsif
    desc = msg.text.strip() if msg.text else "-"
    context.user_data["movie_desc"] = "" if desc == "-" else desc
    await msg.reply_text(
        "4️⃣ Endi kino faylini yuboring (video yoki hujjat sifatida):",
        parse_mode="HTML",
    )
    return ADD_FILE


# ════════════════════════════════════════════════════════════
#   KINO O'CHIRISH
# ════════════════════════════════════════════════════════════

async def delete_movie_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    await update.message.reply_text(
        "🗑 <b>Kino o'chirish</b>\n\n"
        "O'chirmoqchi bo'lgan kino kodini yozing:\n"
        "(masalan: <code>KINO001</code>)",
        parse_mode="HTML",
        reply_markup=cancel_keyboard(),
    )
    context.user_data["deleting"] = True


# ── O'chirish holatini bot.py dagi find_movie handle qiladi ─
# Quyidagi funksiya bot.py dan chaqiriladi:

async def process_delete(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """bot.py dan chaqiriladi."""
    code = update.message.text.strip().upper()
    from database import get_movie_by_code
    movie = get_movie_by_code(code)
    if not movie:
        await update.message.reply_text(
            f"❌ <code>{code}</code> kodli kino topilmadi!",
            parse_mode="HTML",
        )
    else:
        delete_movie(code)
        await update.message.reply_text(
            f"✅ <b>{movie['title']}</b> kinosi o'chirildi!",
            parse_mode="HTML",
            reply_markup=admin_menu(),
        )
    context.user_data.pop("deleting", None)


# ════════════════════════════════════════════════════════════
#   STATISTIKA
# ════════════════════════════════════════════════════════════

async def stats_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return

    total_users  = count_users()
    total_movies = count_movies()
    top          = get_top_movies(3)
    recent       = get_recent_movies(3)

    top_text = ""
    for i, m in enumerate(top, 1):
        top_text += f"  {i}. {m['title']} — 👁 {m['views']}\n"

    recent_text = ""
    for m in recent:
        recent_text += f"  • {m['title']} (<code>{m['code']}</code>)\n"

    text = (
        f"📊 <b>Bot statistikasi</b>\n\n"
        f"👥 Foydalanuvchilar: <b>{total_users}</b>\n"
        f"🎬 Kinolar: <b>{total_movies}</b>\n\n"
        f"🏆 <b>Top 3 kino:</b>\n{top_text or 'Hali yo\'q'}\n"
        f"🆕 <b>So'nggi qo'shilganlar:</b>\n{recent_text or 'Hali yo\'q'}"
    )
    await update.message.reply_text(text, parse_mode="HTML", reply_markup=admin_menu())


# ════════════════════════════════════════════════════════════
#   BROADCAST — Hammaga xabar
# ════════════════════════════════════════════════════════════

BROADCAST_MSG = 10


async def broadcast_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return ConversationHandler.END

    await update.message.reply_text(
        "📢 <b>Hammaga xabar yuborish</b>\n\n"
        "Yubormoqchi bo'lgan xabarni yozing:\n"
        "(matn, rasm, video — hammasi qabul qilinadi)\n\n"
        "❌ Bekor qilish uchun tugmani bosing.",
        parse_mode="HTML",
        reply_markup=cancel_keyboard(),
    )
    return BROADCAST_MSG


async def broadcast_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return ConversationHandler.END

    users = get_all_users()
    total = len(users)

    await update.message.reply_text(
        f"⏳ <b>{total} ta foydalanuvchiga xabar yuborilmoqda...</b>",
        parse_mode="HTML",
    )

    success = 0
    failed  = 0

    for user_id in users:
        try:
            await update.message.copy_to(user_id)
            success += 1
            await asyncio.sleep(0.05)  # Flood limitdan himoya
        except TelegramError:
            failed += 1

    await update.message.reply_text(
        f"✅ <b>Xabar yuborish tugadi!</b>\n\n"
        f"✔️ Muvaffaqiyatli: <b>{success}</b>\n"
        f"❌ Yuborilmadi: <b>{failed}</b>",
        parse_mode="HTML",
        reply_markup=admin_menu(),
    )
    return ConversationHandler.END


# ════════════════════════════════════════════════════════════
#   KANAL HOLATI
# ════════════════════════════════════════════════════════════

async def channel_status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return

    text = "📡 <b>Kanal holati:</b>\n\n"

    for ch in CHANNELS:
        try:
            chat = await context.bot.get_chat(ch["id"])
            member_count = await context.bot.get_chat_member_count(ch["id"])
            bot_member = await context.bot.get_chat_member(ch["id"], context.bot.id)
            is_admin_str = "✅ Admin" if bot_member.status in ("administrator", "creator") else "❌ Admin emas"
            text += (
                f"📢 <b>{chat.title}</b>\n"
                f"   👥 A'zolar: {member_count}\n"
                f"   🤖 Bot: {is_admin_str}\n\n"
            )
        except TelegramError as e:
            text += f"📢 {ch['id']} — ❌ Xato: {str(e)[:50]}\n\n"

    await update.message.reply_text(text, parse_mode="HTML", reply_markup=admin_menu())


# ════════════════════════════════════════════════════════════
#   SOZLAMALAR
# ════════════════════════════════════════════════════════════

async def settings_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return

    text = (
        "⚙️ <b>Bot sozlamalari</b>\n\n"
        f"🤖 Bot nomi: <b>{BOT_NAME}</b>\n"
        f"👥 Majburiy kanallar soni: <b>{len(CHANNELS)}</b>\n\n"
        "<b>Kanallar:</b>\n"
    )
    for i, ch in enumerate(CHANNELS, 1):
        text += f"{i}. {ch['name']} — {ch['id']}\n"

    text += (
        "\n📌 <b>Sozlamalarni o'zgartirish uchun</b> "
        "<code>config.py</code> faylini tahrirlang."
    )

    await update.message.reply_text(text, parse_mode="HTML", reply_markup=admin_menu())


# ════════════════════════════════════════════════════════════
#   BEKOR QILISH
# ════════════════════════════════════════════════════════════

async def cancel_conv(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    uid = update.effective_user.id
    await update.message.reply_text(
        "❌ Bekor qilindi.",
        reply_markup=admin_menu() if uid in ADMIN_IDS else main_menu(),
    )
    return ConversationHandler.END
