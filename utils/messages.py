import html
from typing import Optional


def get_welcome_message(first_name: Optional[str] = None, username: Optional[str] = None) -> str:
    if first_name:
        greeting = f"Assalomu alaykum, <b>{html.escape(first_name)}</b>!"
    else:
        greeting = "Assalomu alaykum!"

    user_line = ""
    if username:
        user_line = f"\n👤 @{html.escape(username)}"

    return (
        f"🎵 {greeting}\n"
        f"<b>@TopTuneX_bot</b> ga xush kelibsiz — sizning shaxsiy media va musiqa yordamchingiz!{user_line}\n\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "✨ <b>Nima qila olaman?</b>\n\n"
        "🔗 <b>Havola yuboring</b> — video yuklab beraman\n"
        "   YouTube · TikTok · Instagram · Pinterest\n\n"
        "🎧 <b>Musiqa nomini yozing</b> — tez qidirib topaman\n\n"
        "📁 <b>Video yoki audio yuboring</b> — ichidagi musiqani aniqlab, to'liq versiyasini beraman\n\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "⚡ <b>Tez, aniq va qulay</b>\n"
        "Yuklangan barcha fayllar yuborilgandan so'ng avtomatik o'chiriladi.\n\n"
        "👇 Boshlash uchun havola, fayl yoki musiqa nomini yuboring!"
    )


def get_help_message() -> str:
    return (
        "📖 <b>@TopTuneX_bot — Qo'llanma</b>\n\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "1️⃣ <b>Video yuklab olish</b>\n"
        "YouTube, TikTok, Instagram yoki Pinterest havolasini yuboring.\n"
        "Bot videoni yuklab, sizga yuboradi.\n\n"
        "2️⃣ <b>Musiqa qidirish</b>\n"
        "Qo'shiq yoki ijrochi nomini yozing.\n"
        "Ro'yxatdan keraklisini tanlang — to'liq audio yuboriladi.\n\n"
        "3️⃣ <b>Fayldan musiqa topish</b>\n"
        "Video, audio, ovozli xabar yoki video xabar yuboring.\n"
        "Bot Shazam orqali musiqani aniqlaydi va to'liq qo'shiqni yuklab beradi.\n\n"
        "4️⃣ <b>Videodan musiqa</b>\n"
        "Video yuklangandan keyin <b>«Musiqani topish»</b> tugmasini bosing.\n\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "💡 <b>Maslahatlar</b>\n"
        "• Havola to'liq va ochiq bo'lsin\n"
        "• Musiqa qidiruvda aniq nom yozing\n"
        "• Fayl hajmi 20 MB dan oshmasin\n\n"
        "Savollar bo'lsa — /start buyrug'ini qayta yuboring."
    )


def get_platforms_message() -> str:
    return (
        "🌐 <b>Qo'llab-quvvatlanadigan platformalar</b>\n\n"
        "▶️ <b>YouTube</b> — video va musiqa\n"
        "🎵 <b>TikTok</b> — qisqa videolar\n"
        "📸 <b>Instagram</b> — reels va postlar\n"
        "📌 <b>Pinterest</b> — video va rasmlar\n\n"
        "Shuningdek, to'g'ridan-to'g'ri <b>video</b>, <b>audio</b> va "
        "<b>ovozli xabar</b> yuborishingiz mumkin.\n\n"
        "Havolani yoki faylni shu yerga yuboring — qolganini men qilaman! 🚀"
    )
