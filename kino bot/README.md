# 🎬 Kino Bot — O'rnatish Qo'llanmasi

## Fayllar tarkibi
```
kinobot/
├── bot.py          # Asosiy bot
├── admin.py        # Admin panel
├── database.py     # SQLite baza
├── keyboards.py    # Tugmalar
├── config.py       # Sozlamalar ← BU FAYLNI SOZLANG
└── requirements.txt
```

---

## 1. O'rnatish

```bash
pip install python-telegram-bot==20.7
```

---

## 2. config.py ni sozlash

```python
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"   # @BotFather dan olingan token

ADMIN_IDS = [123456789]              # Telegram ID ingiz
                                     # ID ni bilish: @userinfobot

CHANNELS = [
    {"id": "@sizning_kanal1", "name": "📢 Kanal 1", "url": "https://t.me/sizning_kanal1"},
    {"id": "@sizning_kanal2", "name": "🎬 Kanal 2", "url": "https://t.me/sizning_kanal2"},
    {"id": "@sizning_kanal3", "name": "🎥 Kanal 3", "url": "https://t.me/sizning_kanal3"},
    {"id": "@sizning_kanal4", "name": "🍿 Kanal 4", "url": "https://t.me/sizning_kanal4"},
]
```

---

## 3. Botni kanalga admin qilish (MUHIM!)

Har bir kanalda:
1. Kanal sozlamalari → Adminlar → Admin qo'shish
2. Botingizni qidiring va qo'shing
3. "A'zolarni ko'rish" ruxsatini bering

Bu bo'lmasa obuna tekshiruvi ishlamaydi!

---

## 4. Ishga tushirish

```bash
python bot.py
```

---

## Admin panel buyruqlari

| Tugma | Vazifasi |
|-------|---------|
| ➕ Kino qo'shish | Yangi kino qo'shish (kod → sarlavha → tavsif → fayl) |
| 🗑 Kino o'chirish | Kod orqali kino o'chirish |
| 📢 Hammaga xabar | Barcha foydalanuvchilarga xabar yuborish |
| 📊 Statistika | Foydalanuvchilar, kinolar, top kinolar |
| 📡 Kanal holati | Kanallar va bot admin holati |
| ⚙️ Sozlamalar | Bot konfiguratsiyasini ko'rish |

---

## Foydalanuvchi qanday kino oladi?

1. Bot start → kanal obuna tekshiruvi
2. Admin kino qo'shadi (masalan kod: `ACTION001`)
3. Foydalanuvchi `ACTION001` yozadi → kino keladi ✅

---

## Xatoliklar va yechimi

| Xato | Sabab | Yechim |
|------|-------|--------|
| "Bot admin emas" | Bot kanalda admin emas | Kanalga admin qiling |
| "Token noto'g'ri" | BOT_TOKEN xato | @BotFather dan yangilang |
| "Flood limit" | Tez xabar yuborildi | Avtomatik kutiladi |
