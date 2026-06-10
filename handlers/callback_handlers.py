import html
from aiogram import Router, F
from aiogram.types import CallbackQuery, FSInputFile
from utils.cache import memory_cache
from utils.file_cleanup import safe_remove
from utils.messages import get_welcome_message, get_help_message, get_platforms_message
from services.media_service import media_service
from services.music_recognition import music_recognition_service
from handlers.keyboards import get_start_keyboard
from utils.telegram_helpers import safe_edit_text
from utils.logging_config import get_logger
from database import db

router = Router()
logger = get_logger(__name__)


@router.callback_query(F.data == "start:home")
async def start_home(callback: CallbackQuery):
    user = callback.from_user
    welcome_text = get_welcome_message(
        first_name=user.first_name,
        username=user.username,
    )
    await safe_edit_text(
        callback.message,
        welcome_text,
        reply_markup=get_start_keyboard(),
        parse_mode="HTML",
    )
    await callback.answer()


@router.callback_query(F.data == "start:help")
async def start_help(callback: CallbackQuery):
    await safe_edit_text(
        callback.message,
        get_help_message(),
        reply_markup=get_start_keyboard(),
        parse_mode="HTML",
    )
    await callback.answer()


@router.callback_query(F.data == "start:platforms")
async def start_platforms(callback: CallbackQuery):
    await safe_edit_text(
        callback.message,
        get_platforms_message(),
        reply_markup=get_start_keyboard(),
        parse_mode="HTML",
    )
    await callback.answer()


@router.callback_query(F.data == "start:search_hint")
async def start_search_hint(callback: CallbackQuery):
    await safe_edit_text(
        callback.message,
        "🎧 <b>Musiqa qidirish</b>\n\n"
        "Qo'shiq yoki ijrochi nomini yozing.\n\n"
        "<i>Masalan:</i>\n"
        "• <code>Sevgi olmasam</code>\n"
        "• <code>Billie Eilish lovely</code>\n"
        "• <code>Shoxrux Begzod</code>\n\n"
        "Natijalar ro'yxatidan kerakli qo'shiqni tanlang — "
        "to'liq audio yuklab beriladi! 🎵",
        reply_markup=get_start_keyboard(),
        parse_mode="HTML",
    )
    await callback.answer()


@router.callback_query(F.data.startswith("audio:"))
async def process_audio_download(callback: CallbackQuery):
    video_id = callback.data.split(":")[1]
    context = memory_cache.get(video_id)

    if not context:
        await callback.answer(
            "Sessiya vaqti tugagan. Iltimos, havolani qaytadan yuboring.", show_alert=True
        )
        return

    status_msg = await callback.message.answer("⏳")
    await callback.answer()
    file_path = None

    try:
        url = context["url"]
        file_path = await media_service.download_audio(url, video_id)
        safe_title = html.escape(context["metadata"].get("title", "Audio"))
        filename = context["metadata"].get("title", "Audio").replace("/", "_").replace("\\", "_") + ".m4a"

        audio_file = FSInputFile(file_path, filename=filename)
        await callback.message.answer_audio(
            audio=audio_file,
            caption=f"🎵 <b>{safe_title}</b>\n\n🎸 @TopTuneX_bot orqali yuklab olindi",
            parse_mode="HTML",
        )
        db.increment_downloads(callback.from_user.id)
        await status_msg.delete()
    except Exception:
        logger.exception("Audio yuklashda xatolik")
        await callback.message.answer("❌ Audioni ajratib olishda xatolik yuz berdi.")
    finally:
        safe_remove(file_path)


@router.callback_query(F.data.startswith("dl_search:"))
async def process_search_download(callback: CallbackQuery):
    parts = callback.data.split(":")
    search_id = parts[1]
    index = int(parts[2])

    results = memory_cache.get(search_id)
    if not results or index >= len(results):
        await callback.answer(
            "Sessiya vaqti tugagan. Iltimos, musiqani qaytadan qidiring.", show_alert=True
        )
        return

    res = results[index]
    status_msg = await callback.message.answer("⏳")
    await callback.answer()
    file_path = None

    try:
        url = res["url"]
        file_path = await media_service.download_audio(url, f"{search_id}_{index}")
        safe_title = html.escape(res.get("title", "Audio"))
        filename = res.get("title", "Audio").replace("/", "_").replace("\\", "_") + ".m4a"

        audio_file = FSInputFile(file_path, filename=filename)
        await callback.message.answer_audio(
            audio=audio_file,
            caption=f"🎧 <b>{safe_title}</b>\n\n🎸 @TopTuneX_bot orqali yuklab olindi",
            parse_mode="HTML",
        )
        db.increment_downloads(callback.from_user.id)
        await status_msg.delete()
        await callback.message.delete()
    except Exception:
        logger.exception("Qidiruv yuklashida xatolik")
        await callback.message.answer("❌ Musiqani yuklab olishda xatolik yuz berdi.")
    finally:
        safe_remove(file_path)


@router.callback_query(F.data.startswith("find_music:"))
async def process_find_music(callback: CallbackQuery):
    video_id = callback.data.split(":")[1]
    context = memory_cache.get(video_id)

    if not context:
        await callback.answer(
            "Sessiya vaqti tugagan. Iltimos, havolani qaytadan yuboring.", show_alert=True
        )
        return

    status_msg = await callback.message.answer("⏳")
    await callback.answer()
    snippet_path = None
    file_path = None

    try:
        url = context["url"]
        snippet_path = await media_service.download_snippet(url, video_id)
        music_info = await music_recognition_service.recognize_audio(snippet_path)

        if not music_info:
            await status_msg.delete()
            await callback.message.answer("❌ Bu videodan musiqa topilmadi.")
            return

        full_song_url = await music_recognition_service.search_full_song(music_info)
        if not full_song_url:
            await status_msg.delete()
            await callback.message.answer(
                f"🎧 <b>Topilgan musiqa:</b> {html.escape(music_info['full_title'])}\n\n"
                "Lekin uning to'liq versiyasini topa olmadim.",
                parse_mode="HTML",
            )
            return

        file_path = await media_service.download_audio(full_song_url, video_id + "_song")
        filename = music_info["full_title"].replace("/", "_").replace("\\", "_") + ".m4a"
        audio_file = FSInputFile(file_path, filename=filename)

        await callback.message.answer_audio(
            audio=audio_file,
            caption=(
                f"🎧 <b>{html.escape(music_info['full_title'])}</b>\n\n"
                "🎸 @TopTuneX_bot orqali yuklab olindi"
            ),
            parse_mode="HTML",
        )
        db.increment_downloads(callback.from_user.id)
        await status_msg.delete()
    except Exception:
        logger.exception("Musiqa topishda xatolik")
        await callback.message.answer("❌ Musiqani qidirish va yuklashda xatolik yuz berdi.")
    finally:
        safe_remove(snippet_path)
        safe_remove(file_path)
