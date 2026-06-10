from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def get_start_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        [
            InlineKeyboardButton(text="📖 Qo'llanma", callback_data="start:help"),
            InlineKeyboardButton(text="🌐 Platformalar", callback_data="start:platforms"),
        ],
        [InlineKeyboardButton(text="🎵 Musiqa qidirish", callback_data="start:search_hint")],
        [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="start:home")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_media_keyboard(video_id: str) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text="🔍 Musiqani topish", callback_data=f"find_music:{video_id}")],
        [InlineKeyboardButton(text="🎵 Asl audioni yuklash", callback_data=f"audio:{video_id}")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_search_results_keyboard(search_id: str, results: list) -> InlineKeyboardMarkup:
    from utils.helpers import format_duration

    buttons = []
    for i, res in enumerate(results):
        title = res.get("title", "Noma'lum")
        if len(title) > 35:
            title = title[:35] + "..."
        duration = res.get("duration", 0)
        dur_str = format_duration(duration) if duration else "—"
        btn_text = f"{i + 1}. {title} ({dur_str})"
        buttons.append([
            InlineKeyboardButton(text=btn_text, callback_data=f"dl_search:{search_id}:{i}")
        ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_admin_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text="📊 Statistika", callback_data="admin:stats")],
        [InlineKeyboardButton(text="👥 Foydalanuvchilar", callback_data="admin:users:0")],
        [InlineKeyboardButton(text="📢 Xabar yuborish", callback_data="admin:broadcast")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_admin_users_keyboard(page: int, total_pages: int) -> InlineKeyboardMarkup:
    buttons = []
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="⬅️ Orqaga", callback_data=f"admin:users:{page - 1}"))
    if page < total_pages - 1:
        nav.append(InlineKeyboardButton(text="➡️ Keyingi", callback_data=f"admin:users:{page + 1}"))
    if nav:
        buttons.append(nav)
    buttons.append([InlineKeyboardButton(text="🔙 Admin panel", callback_data="admin:stats")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)
