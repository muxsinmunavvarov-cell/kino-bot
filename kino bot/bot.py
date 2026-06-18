# ============================================================
#   bot.py — Asosiy bot fayli
#   Kutubxona: python-telegram-bot==20.x
#   O'rnatish: pip install python-telegram-bot==20.7
# ============================================================

import logging
import asyncio
from telegram import Update, Bot
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    filters,
    ContextTypes,
)
from telegram.error import TelegramError

from config import BOT_TOKEN, CHANNELS, ADMIN_IDS, WELCOME_TEXT, BOT_NAME
from database import init_db, add_user, get_movie_by_code, increment_views, search_movies, get_recent_movies, get_top_movies
from keyboards import subscription_keyboard, main_menu, movie_keyboard, admin_menu
from admin import (
    admin_start,
    ADD_CODE, ADD_TITLE, ADD_DESC, ADD_FILE,
    handle_add_code, handle_add_title, handle_add_desc, handle_add_file,
    delete_movie_cmd,
    broadcast_start, broadcast_text, BROADCAST_MSG,
    stats_cmd,
    channel_status_cmd,
    settings_menu,
    cancel_conv,
)

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


# ════════════════════════════════════════════════════════════
#   OBUNA TEKSHIRUVI
# ════════════════════════════════════════════════════════════

async def check_subscriptions(bot: Bot, user_id: int) -> bool:
    """Foydalanuvchi barcha kanallarga obuna bo'lganmi?"""
    for ch in CHANNELS:
        try:
            member = await bot.get_chat_member(ch["id"], user_id)
            if member.status in ("left", "kicked", "restricted"):
                return False
        except TelegramError:
            # Bot kanalda admin bo'lmasa xato chiqadi — True qaytaramiz
            logger.warning(f"⚠️ Kanal tekshirib bo'lmadi: {ch['id']}")
    return True


# ════════════════════════════════════════════════════════════
#   START
# ════════════════════════════════════════════════════════════

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    add_user(user.id, user.username or "", user.full_name or "")

    subscribed = await check_subscriptions(context.bot, user.id)

    if not subscribed:
        await update.message.reply_text(
            "⚠️ <b>Botdan foydalanish uchun quyidagi kanallarga obuna bo'ling:</b>",
            parse_mode="HTML",
            reply_markup=subscription_keyboard(),
        )
        return

    # Admin bo'lsa admin menyusini ko'rsatish
    if user.id in ADMIN_IDS:
        await update.message.reply_text(
            f"{WELCOME_TEXT}\n\n🔐 <b>Siz admin sifatida kirgansiz!</b>",
            parse_mode="HTML",
            reply_markup=admin_menu(),
        )
    else:
        await update.message.reply_text(
            WELCOME_TEXT,
            parse_mode="HTML",
            reply_markup=main_menu(),
        )


# ════════════════════════════════════════════════════════════
#   OBUNA TEKSHIRISH CALLBACK
# ════════════════════════════════════════════════════════════

async def check_sub_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user = query.from_user

    subscribed = await check_subscriptions(context.bot, user.id)

    if subscribed:
        if user.id in ADMIN_IDS:
            await query.message.edit_text(
                f"✅ <b>Obuna tasdiqlandi!</b>\n\n{WELCOME_TEXT}",
                parse_mode="HTML",
            )
            await query.message.reply_text(
                "🔐 Admin panel:", reply_markup=admin_menu()
            )
        else:
            await query.message.edit_text(
                f"✅ <b>Obuna tasdiqlandi!</b>\n\n{WELCOME_TEXT}",
                parse_mode="HTML",
            )
            await query.message.reply_text(
                "📋 Menyu:", reply_markup=main_menu()
            )
    else:
        await query.answer(
            "❌ Hali ham barcha kanallarga obuna bo'lmadingiz!", show_alert=True
        )


# ════════════════════════════════════════════════════════════
#   KINO IZLASH (kod orqali)
# ════════════════════════════════════════════════════════════

async def find_movie(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Foydalanuvchi kino kodi yozganda."""
    user = update.effective_user
    text = update.message.text.strip()

    # Menyu tugmalarini tekshiramiz
    if text in ["🔍 Qidirish", "🎬 So'nggi kinolar", "📊 Top kinolar",
                "ℹ️ Yordam", "➕ Kino qo'shish", "🗑 Kino o'chirish",
                "📢 Hammaga xabar", "📊 Statistika", "📡 Kanal holati",
                "⚙️ Sozlamalar", "🔙 Asosiy menyu"]:
        return  # Bu tugmalar boshqa handler larda ishlanadi

    subscribed = await check_subscriptions(context.bot, user.id)
    if not subscribed:
        await update.message.reply_text(
            "⚠️ Avval kanallarga obuna bo'ling:",
            reply_markup=subscription_keyboard(),
        )
        return

    movie = get_movie_by_code(text.upper())
    if not movie:
        await update.message.reply_text(
            "❌ <b>Kino topilmadi!</b>\n\n"
            "Kino kodi noto'g'ri yoki mavjud emas.\n"
            "Kodni to'g'ri yozganingizga ishonch hosil qiling.",
            parse_mode="HTML",
        )
        return

    increment_views(movie["code"], user.id)
    caption = (
        f"🎬 <b>{movie['title']}</b>\n\n"
        f"{movie['description'] or ''}\n\n"
        f"📌 Kod: <code>{movie['code']}</code>\n"
        f"👁 Ko'rishlar: {movie['views'] + 1}"
    )

    try:
        if movie["file_type"] == "video":
            await update.message.reply_video(
                video=movie["file_id"],
                caption=caption,
                parse_mode="HTML",
                reply_markup=movie_keyboard(movie["code"]),
            )
        elif movie["file_type"] == "document":
            await update.message.reply_document(
                document=movie["file_id"],
                caption=caption,
                parse_mode="HTML",
                reply_markup=movie_keyboard(movie["code"]),
            )
        else:
            await update.message.reply_video(
                video=movie["file_id"],
                caption=caption,
                parse_mode="HTML",
                reply_markup=movie_keyboard(movie["code"]),
            )
    except TelegramError as e:
        logger.error(f"Kino yuborishda xato: {e}")
        await update.message.reply_text("❌ Kino yuborishda xato yuz berdi.")


# ════════════════════════════════════════════════════════════
#   MENYU TUGMALARI
# ════════════════════════════════════════════════════════════

async def search_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔍 Qidirish."""
    await update.message.reply_text(
        "🔍 <b>Qidirish</b>\n\nKino nomini yozing (kamida 2 harf):",
        parse_mode="HTML",
        reply_markup=main_menu(),
    )
    context.user_data["searching"] = True


async def recent_movies(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🎬 So'nggi kinolar."""
    movies = get_recent_movies(5)
    if not movies:
        await update.message.reply_text("📭 Hali kino yo'q.")
        return

    text = "🎬 <b>So'nggi qo'shilgan kinolar:</b>\n\n"
    for i, m in enumerate(movies, 1):
        text += f"{i}. <b>{m['title']}</b> — <code>{m['code']}</code>\n"
    text += "\n💡 Kino kodini yozing va kinoni oling!"

    await update.message.reply_text(text, parse_mode="HTML")


async def top_movies(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📊 Top kinolar."""
    movies = get_top_movies(10)
    if not movies:
        await update.message.reply_text("📭 Hali kino yo'q.")
        return

    text = "🏆 <b>Top 10 kino:</b>\n\n"
    for i, m in enumerate(movies, 1):
        text += f"{i}. <b>{m['title']}</b> — 👁 {m['views']}\n   Kod: <code>{m['code']}</code>\n"

    await update.message.reply_text(text, parse_mode="HTML")


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ℹ️ Yordam."""
    text = (
        "ℹ️ <b>Yordam</b>\n\n"
        "🎬 Kino olish uchun: kino kodini yozing\n"
        "🔍 Qidirish: kino nomini yozing\n"
        "📋 So'nggi kinolar: tugmani bosing\n\n"
        "📌 <b>Misol:</b> <code>KINO001</code> — shu kodni yozing\n\n"
        "❓ Muammo bo'lsa admin bilan bog'laning."
    )
    await update.message.reply_text(text, parse_mode="HTML")


async def back_to_main(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔙 Asosiy menyu."""
    user = update.effective_user
    if user.id in ADMIN_IDS:
        await update.message.reply_text(
            "🏠 Asosiy menyu", reply_markup=admin_menu()
        )
    else:
        await update.message.reply_text(
            "🏠 Asosiy menyu", reply_markup=main_menu()
        )


# ════════════════════════════════════════════════════════════
#   INLINE CALLBACK — view_CODE
# ════════════════════════════════════════════════════════════

async def view_again_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer("⏳ Yuborilmoqda...")
    code = query.data.replace("view_", "")
    movie = get_movie_by_code(code)
    if movie:
        caption = (
            f"🎬 <b>{movie['title']}</b>\n\n"
            f"{movie['description'] or ''}\n\n"
            f"📌 Kod: <code>{movie['code']}</code>\n"
            f"👁 Ko'rishlar: {movie['views']}"
        )
        try:
            if movie["file_type"] == "video":
                await query.message.reply_video(
                    video=movie["file_id"],
                    caption=caption,
                    parse_mode="HTML",
                )
            else:
                await query.message.reply_document(
                    document=movie["file_id"],
                    caption=caption,
                    parse_mode="HTML",
                )
        except TelegramError:
            await query.answer("❌ Xato yuz berdi", show_alert=True)


# ════════════════════════════════════════════════════════════
#   MAIN
# ════════════════════════════════════════════════════════════

def main():
    init_db()
    logger.info(f"🚀 {BOT_NAME} ishga tushmoqda...")

    app = Application.builder().token(BOT_TOKEN).build()

    # ── Admin ConversationHandler: Kino qo'shish ──────────
    add_movie_conv = ConversationHandler(
        entry_points=[MessageHandler(filters.Text(["➕ Kino qo'shish"]), handle_add_code)],
        states={
            ADD_CODE:  [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_add_code)],
            ADD_TITLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_add_title)],
            ADD_DESC:  [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_add_desc)],
            ADD_FILE:  [MessageHandler(filters.VIDEO | filters.Document.ALL, handle_add_file)],
        },
        fallbacks=[MessageHandler(filters.Text(["❌ Bekor qilish"]), cancel_conv)],
    )

    # ── Admin ConversationHandler: Broadcast ──────────────
    broadcast_conv = ConversationHandler(
        entry_points=[MessageHandler(filters.Text(["📢 Hammaga xabar"]), broadcast_start)],
        states={
            BROADCAST_MSG: [MessageHandler(filters.ALL & ~filters.COMMAND, broadcast_text)],
        },
        fallbacks=[MessageHandler(filters.Text(["❌ Bekor qilish"]), cancel_conv)],
    )

    # ── Handlerlarni ro'yxatdan o'tkazish ─────────────────
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin_start))

    app.add_handler(add_movie_conv)
    app.add_handler(broadcast_conv)

    # Admin tugmalari
    app.add_handler(MessageHandler(filters.Text(["🗑 Kino o'chirish"]), delete_movie_cmd))
    app.add_handler(MessageHandler(filters.Text(["📊 Statistika"]), stats_cmd))
    app.add_handler(MessageHandler(filters.Text(["📡 Kanal holati"]), channel_status_cmd))
    app.add_handler(MessageHandler(filters.Text(["⚙️ Sozlamalar"]), settings_menu))

    # Foydalanuvchi tugmalari
    app.add_handler(MessageHandler(filters.Text(["🔍 Qidirish"]), search_menu))
    app.add_handler(MessageHandler(filters.Text(["🎬 So'nggi kinolar"]), recent_movies))
    app.add_handler(MessageHandler(filters.Text(["📊 Top kinolar"]), top_movies))
    app.add_handler(MessageHandler(filters.Text(["ℹ️ Yordam"]), help_cmd))
    app.add_handler(MessageHandler(filters.Text(["🔙 Asosiy menyu"]), back_to_main))

    # Callback
    app.add_handler(CallbackQueryHandler(check_sub_callback, pattern="^check_sub$"))
    app.add_handler(CallbackQueryHandler(view_again_callback, pattern="^view_"))

    # Barcha xabarlar (kino kodi)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, find_movie))

    logger.info("✅ Bot tayyor. Polling boshlandi...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
