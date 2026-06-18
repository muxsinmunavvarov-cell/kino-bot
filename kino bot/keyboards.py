# ============================================================
#   keyboards.py — Barcha tugmalar (InlineKeyboard & Reply)
# ============================================================

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup
from config import CHANNELS


# ── Obuna tekshirish tugmalari ────────────────────────────

def subscription_keyboard():
    """4 ta kanal + Tekshirish tugmasi."""
    buttons = []
    for ch in CHANNELS:
        buttons.append([InlineKeyboardButton(ch["name"], url=ch["url"])])
    buttons.append([InlineKeyboardButton("✅ Obunani tekshirish", callback_data="check_sub")])
    return InlineKeyboardMarkup(buttons)


# ── Asosiy menyu (Reply) ───────────────────────────────────

def main_menu():
    keyboard = [
        ["🔍 Qidirish", "🎬 So'nggi kinolar"],
        ["📊 Top kinolar", "ℹ️ Yordam"],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


# ── Admin panel (Reply) ───────────────────────────────────

def admin_menu():
    keyboard = [
        ["➕ Kino qo'shish", "🗑 Kino o'chirish"],
        ["📢 Hammaga xabar", "📊 Statistika"],
        ["📡 Kanal holati", "⚙️ Sozlamalar"],
        ["🔙 Asosiy menyu"],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


# ── Kino yuborish inline ──────────────────────────────────

def movie_keyboard(code: str):
    """Kino ostidagi inline tugma."""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔁 Yana ko'rish", callback_data=f"view_{code}")]
    ])


# ── Bekor qilish ──────────────────────────────────────────

def cancel_keyboard():
    return ReplyKeyboardMarkup([["❌ Bekor qilish"]], resize_keyboard=True)


# ── Tasdiqlash ────────────────────────────────────────────

def confirm_keyboard(action: str):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ Ha", callback_data=f"confirm_{action}"),
            InlineKeyboardButton("❌ Yo'q", callback_data="cancel_action"),
        ]
    ])
