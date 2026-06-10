import html
import os
import uuid
from typing import Optional
from aiogram.types import Message, FSInputFile
from services.media_service import media_service
from services.music_recognition import music_recognition_service
from utils.file_cleanup import safe_remove, safe_remove_many
from database import db
from utils.logging_config import get_logger

logger = get_logger(__name__)


async def recognize_and_send_full_song(
    message: Message,
    audio_path: str,
    status_msg: Optional[Message] = None,
    extra_cleanup: Optional[list] = None,
) -> bool:
    """Shazam orqali musiqani aniqlab, to'liq versiyasini yuklab yuborish."""
    cleanup_paths = list(extra_cleanup or [])
    cleanup_paths.append(audio_path)
    song_id = str(uuid.uuid4())[:8]

    try:
        music_info = await music_recognition_service.recognize_audio(audio_path)
        if not music_info:
            if status_msg:
                await status_msg.edit_text("❌ Musiqa aniqlanmadi. Boshqa audio yoki aniqroq qism yuboring.")
            return False

        full_song_url = await music_recognition_service.search_full_song(music_info)
        if not full_song_url:
            text = (
                f"🎧 <b>Topilgan musiqa:</b> {html.escape(music_info['full_title'])}\n\n"
                "Lekin uning to'liq versiyasini topa olmadim."
            )
            if status_msg:
                await status_msg.edit_text(text, parse_mode="HTML")
            else:
                await message.answer(text, parse_mode="HTML")
            return False

        file_path = await media_service.download_audio(full_song_url, song_id)
        cleanup_paths.append(file_path)

        filename = music_info["full_title"].replace("/", "_").replace("\\", "_") + ".m4a"
        audio_file = FSInputFile(file_path, filename=filename)
        await message.answer_audio(
            audio=audio_file,
            caption=(
                f"🎧 <b>{html.escape(music_info['full_title'])}</b>\n\n"
                "🎸 @TopTuneX_bot orqali yuklab olindi"
            ),
            parse_mode="HTML",
        )
        db.increment_downloads(message.from_user.id)

        if status_msg:
            await status_msg.delete()
        return True
    except Exception:
        logger.exception("Musiqa yuborishda xatolik")
        if status_msg:
            await status_msg.edit_text("❌ Musiqani qidirish va yuklashda xatolik yuz berdi.")
        else:
            await message.answer("❌ Musiqani qidirish va yuklashda xatolik yuz berdi.")
        return False
    finally:
        safe_remove_many(cleanup_paths)
