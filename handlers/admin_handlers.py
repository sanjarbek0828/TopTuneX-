import html
import time
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import settings
from database import db
from handlers.keyboards import get_admin_keyboard, get_admin_users_keyboard
from utils.telegram_helpers import safe_edit_text

router = Router()


class AdminStates(StatesGroup):
    waiting_broadcast = State()


def is_admin(user_id: int) -> bool:
    return user_id in settings.admin_id_list


@router.message(Command("admin"))
async def cmd_admin(message: Message):
    if not is_admin(message.from_user.id):
        return

    stats = db.get_stats()
    text = (
        "🛠 <b>Admin panel</b>\n\n"
        f"👥 Jami foydalanuvchilar: <b>{stats['total_users']}</b>\n"
        f"📥 Jami yuklamalar: <b>{stats['total_downloads']}</b>\n"
        f"🟢 Bugun faol: <b>{stats['active_today']}</b>\n"
        f"📅 Haftada faol: <b>{stats['active_week']}</b>\n"
    )
    await message.answer(text, reply_markup=get_admin_keyboard(), parse_mode="HTML")


@router.callback_query(F.data == "admin:stats")
async def admin_stats(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return

    stats = db.get_stats()
    text = (
        "📊 <b>Statistika</b>\n\n"
        f"👥 Jami foydalanuvchilar: <b>{stats['total_users']}</b>\n"
        f"📥 Jami yuklamalar: <b>{stats['total_downloads']}</b>\n"
        f"🟢 Bugun faol: <b>{stats['active_today']}</b>\n"
        f"📅 Haftada faol: <b>{stats['active_week']}</b>\n"
    )
    await safe_edit_text(callback.message, text, reply_markup=get_admin_keyboard(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("admin:users:"))
async def admin_users(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return

    page = int(callback.data.split(":")[2])
    per_page = 10
    offset = page * per_page
    users = db.get_users(limit=per_page, offset=offset)
    total = db.get_user_count()
    total_pages = max(1, (total + per_page - 1) // per_page)

    if not users:
        text = "👥 Foydalanuvchilar ro'yxati bo'sh."
    else:
        lines = [f"👥 <b>Foydalanuvchilar</b> (sahifa {page + 1}/{total_pages})\n"]
        for i, u in enumerate(users, start=offset + 1):
            name = u.get("first_name") or "—"
            username = f"@{u['username']}" if u.get("username") else "username yo'q"
            last_active = time.strftime("%d.%m.%Y %H:%M", time.localtime(u["last_active"]))
            lines.append(
                f"{i}. <b>{html.escape(name)}</b> ({html.escape(username)})\n"
                f"   ID: <code>{u['user_id']}</code> | Yuklamalar: {u['download_count']} | "
                f"Oxirgi faollik: {last_active}"
            )
        text = "\n".join(lines)

    await safe_edit_text(
        callback.message,
        text,
        reply_markup=get_admin_users_keyboard(page, total_pages),
        parse_mode="HTML",
    )
    await callback.answer()


@router.callback_query(F.data == "admin:broadcast")
async def admin_broadcast_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return

    await state.set_state(AdminStates.waiting_broadcast)
    await callback.message.answer(
        "📢 Barcha foydalanuvchilarga yuboriladigan xabarni yozing.\n"
        "Bekor qilish uchun /cancel yozing."
    )
    await callback.answer()


@router.message(Command("cancel"), AdminStates.waiting_broadcast)
async def admin_broadcast_cancel(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.clear()
    await message.answer("❌ Xabar yuborish bekor qilindi.")


@router.message(AdminStates.waiting_broadcast)
async def admin_broadcast_send(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return

    await state.clear()
    users = db.get_users(limit=10000, offset=0)
    sent = 0
    failed = 0

    status = await message.answer(f"📤 Xabar yuborilmoqda... 0/{len(users)}")

    for u in users:
        try:
            await message.bot.copy_message(
                chat_id=u["user_id"],
                from_chat_id=message.chat.id,
                message_id=message.message_id,
            )
            sent += 1
        except Exception:
            failed += 1

        if (sent + failed) % 20 == 0:
            try:
                await status.edit_text(f"📤 Xabar yuborilmoqda... {sent + failed}/{len(users)}")
            except Exception:
                pass

    await status.edit_text(
        f"✅ Xabar yuborildi!\n\n"
        f"Muvaffaqiyatli: <b>{sent}</b>\n"
        f"Xatolik: <b>{failed}</b>",
        parse_mode="HTML",
    )
