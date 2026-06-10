<div align="center">

# 🎵 TopTuneX Bot

**Tezkor media yuklovchi va musiqa aniqlash Telegram boti**

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![aiogram](https://img.shields.io/badge/aiogram-3.x-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://docs.aiogram.dev)
[![yt-dlp](https://img.shields.io/badge/yt--dlp-latest-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://github.com/yt-dlp/yt-dlp)
[![Docker](https://img.shields.io/badge/Docker-ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)
[![Render](https://img.shields.io/badge/Render-deploy-46E3B7?style=for-the-badge&logo=render&logoColor=white)](https://render.com)

Telegram: [@TopTuneX_bot](https://t.me/TopTuneX_bot)

</div>

---

## 📖 Loyiha haqida

**TopTuneX** — foydalanuvchilarga ijtimoiy tarmoqlardan video yuklab olish, musiqa qidirish va yuborilgan fayllardan qo'shiqni aniqlash imkonini beruvchi zamonaviy Telegram bot.

Bot yuqori tezlikda ishlaydi, yuklangan fayllarni foydalanuvchiga yuborilgandan so'ng avtomatik o'chiradi va YouTube hamda Instagram bloklanishlariga qarshi cookies tizimi bilan himoyalangan.

---

## ✨ Imkoniyatlar

| Funksiya | Tavsif |
|----------|--------|
| 🔗 **Media yuklash** | YouTube, TikTok, Instagram, Pinterest havolalaridan video yuklab olish |
| 🎧 **Musiqa qidiruv** | Qo'shiq yoki ijrochi nomi bo'yicha tez qidirish va to'liq audio yuklash |
| 🔍 **Shazam aniqlash** | Video/audio fayl yuborish orqali ichidagi musiqani aniqlash |
| 📁 **Fayl qo'llab-quvvatlash** | Video, audio, ovozli xabar va hujjatlarni qayta ishlash |
| 🛠 **Admin panel** | Statistika, foydalanuvchilar ro'yxati, ommaviy xabar yuborish |
| 🔒 **Xavfsizlik** | Token va ID lar terminalda yashiriladi, fayllar avtomatik tozalanadi |
| ☁️ **Cloud-ready** | Docker va Render orqali deploy qilishga tayyor |

---

## 🏗 Arxitektura

```mermaid
flowchart LR
    User([👤 Foydalanuvchi]) --> Bot[🤖 TopTuneX Bot]
    Bot --> Handlers[Handlers]
    Handlers --> Media[Media Service<br/>yt-dlp]
    Handlers --> Music[Music Service<br/>Shazam]
    Handlers --> Admin[Admin Panel]
    Media --> Cookies[(🍪 Cookies)]
    Bot --> DB[(🗄 SQLite)]
    Media --> Temp[📂 Temp Files]
    Temp -->|yuborilgach| Delete[🗑 O'chirish]
```

---

## 🛠 Texnologiyalar

| Qatlam | Texnologiya |
|--------|-------------|
| Bot framework | [aiogram 3.x](https://docs.aiogram.dev) |
| Media yuklash | [yt-dlp](https://github.com/yt-dlp/yt-dlp) |
| Musiqa aniqlash | [shazamio](https://github.com/dotX12/shazamio) |
| Audio qayta ishlash | FFmpeg |
| Ma'lumotlar bazasi | SQLite |
| Konfiguratsiya | pydantic-settings |
| Deploy | Docker, Render |

---

## 📁 Loyiha tuzilmasi

```
Bot/
├── main.py                  # Bot kirish nuqtasi
├── config.py                # Sozlamalar va cookies
├── database.py              # SQLite foydalanuvchilar bazasi
├── handlers/
│   ├── message_handlers.py  # Xabarlar va havolalar
│   ├── callback_handlers.py # Inline tugmalar
│   ├── upload_handlers.py   # Fayl yuklash
│   └── admin_handlers.py    # Admin panel
├── services/
│   ├── media_service.py     # Video/audio yuklash
│   ├── music_recognition.py   # Shazam va qidiruv
│   └── download_flow.py       # Yuklash jarayoni
├── middlewares/
│   └── user_middleware.py     # Foydalanuvchi kuzatuvi
├── utils/                     # Yordamchi modullar
├── scripts/
│   └── encode_cookies.py      # Cookies → Base64
├── Dockerfile
├── render.yaml
└── requirements.txt
```

---

## 🚀 O'rnatish

### Talablar

- Python **3.11+**
- **FFmpeg** ([yuklab olish](https://ffmpeg.org/download.html))
- Telegram **Bot Token** ([@BotFather](https://t.me/BotFather))

### 1-qadam — Repozitoriyani tayyorlash

```bash
git clone https://github.com/sanjarbek404/TopTuneX.git
cd TopTuneX
```

### 2-qadam — Virtual muhit va kutubxonalar

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate

pip install -r requirements.txt
```

### 3-qadam — Muhit o'zgaruvchilari

`.env.example` faylidan nusxa oling:

```bash
cp .env.example .env
```

`.env` faylini to'ldiring:

```env
BOT_TOKEN=your_telegram_bot_token
ADMIN_IDS=123456789
COOKIES_BASE64=
MAX_FILE_SIZE_MB=20
SEARCH_CACHE_TTL=3600
```

### 4-qadam — Ishga tushirish

```bash
python main.py
```

---

## 🍪 Cookies sozlash

YouTube va Instagram botlarni bloklashi mumkin. Buning oldini olish uchun brauzer cookies laridan foydalaniladi.

### Cookies eksport qilish

1. Brauzerda [YouTube](https://youtube.com) va [Instagram](https://instagram.com) ga kiring
2. [Get cookies.txt LOCALLY](https://chromewebstore.google.com/detail/get-cookiestxt-locally/cclelndahbckbenkjhflpdbgdldlbecc) kengaytmasi bilan `cookies.txt` eksport qiling

### `.env` ga qo'shish

**Tavsiya etiladi — Base64 (Render uchun ham):**

```bash
python scripts/encode_cookies.py cookies.txt
```

Chiqgan qiymatni `.env` ga yozing:

```env
COOKIES_BASE64=PCFET0NUWVBFIGh0bWw...
```

**Alternativ usullar:**

```env
# To'g'ridan-to'g'ri matn
COOKIES_CONTENT=# Netscape HTTP Cookie File\n.youtube.com\tTRUE\t...

# Mahalliy fayl yo'li
COOKIES_FILE=cookies.txt
```

> Cookies muddati tugaydi. Haftada bir marta yangilab turish tavsiya etiladi.

---

## ☁️ Render da deploy

### Docker orqali (tavsiya)

1. Kodni **GitHub** ga yuklang
2. [Render Dashboard](https://dashboard.render.com) → **New +** → **Background Worker**
3. **Docker** runtime tanlang
4. Quyidagi environment o'zgaruvchilarni qo'shing:

| O'zgaruvchi | Qiymat |
|-------------|--------|
| `BOT_TOKEN` | Telegram bot tokeni |
| `ADMIN_IDS` | Admin Telegram ID (vergul bilan) |
| `COOKIES_BASE64` | `encode_cookies.py` dan olingan base64 |

5. **Deploy** tugmasini bosing

### Blueprint orqali

Repoda `render.yaml` mavjud. Render da **New Blueprint Instance** tanlab, avtomatik deploy qilishingiz mumkin.

```bash
# Mahalliy Docker test
docker build -t toptunex-bot .
docker run --env-file .env toptunex-bot
```

---

## 🛠 Admin panel

Admin huquqi berish uchun Telegram ID ni `ADMIN_IDS` ga qo'shing.

> ID ni bilish: [@userinfobot](https://t.me/userinfobot)

| Buyruq | Vazifa |
|--------|--------|
| `/admin` | Admin panelni ochish |
| `/start` | Bosh menyu |
| `/help` | Qo'llanma |
| `/cancel` | Xabar yuborishni bekor qilish |

**Admin panel imkoniyatlari:**
- 📊 Statistika (foydalanuvchilar, yuklamalar, faollik)
- 👥 Foydalanuvchilar ro'yxati
- 📢 Barcha foydalanuvchilarga xabar yuborish

---

## 💬 Foydalanuvchi uchun

```
/start          → Botni ishga tushirish
Havola yuborish → Video yuklab olish
Musiqa nomi     → Qidiruv va yuklash
Video/Audio     → Musiqani aniqlash
```

**Qo'llab-quvvatlanadigan platformalar:**

`YouTube` · `TikTok` · `Instagram` · `Pinterest`

---

## ⚙️ Muhit o'zgaruvchilari

| O'zgaruvchi | Majburiy | Tavsif | Standart |
|-------------|----------|--------|----------|
| `BOT_TOKEN` | ✅ | Telegram bot tokeni | — |
| `ADMIN_IDS` | ❌ | Admin ID lar (vergul bilan) | — |
| `COOKIES_BASE64` | ❌ | Base64 cookies (Render uchun) | — |
| `COOKIES_CONTENT` | ❌ | To'g'ridan-to'g'ri cookies matni | — |
| `COOKIES_FILE` | ❌ | Mahalliy cookies fayl yo'li | — |
| `MAX_FILE_SIZE_MB` | ❌ | Maksimal fayl hajmi (MB) | `20` |
| `SEARCH_CACHE_TTL` | ❌ | Qidiruv keshi (sekund) | `3600` |

---

## 👨‍💻 Muallif

<div align="center">

**Sanjarbek Otabekov**

Telegram bot dasturchi · Media & Music Tools

[![Telegram](https://img.shields.io/badge/Telegram-@TopTuneX__bot-26A5E4?style=flat-square&logo=telegram&logoColor=white)](https://t.me/TopTuneX_bot)

</div>

---

<div align="center">

⭐ Agar loyiha foydali bo'lsa, yulduzcha qo'yishni unutmang!

**© 2026 Sanjarbek Otabekov. Barcha huquqlar himoyalangan.**

</div>
