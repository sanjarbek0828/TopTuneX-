import os
import uuid
from typing import Optional
from aiogram import Router, F, Bot
from aiogram.types import Message, ReactionTypeEmoji
from config import settings
from services.media_service import media_service
from services.download_flow import recognize_and_send_full_song
from utils.file_cleanup import safe_remove
from utils.logging_config import get_logger

router = Router()
logger = get_logger(__name__)

AUDIO_MIME_PREFIXES = ("audio/",)
VIDEO_MIME_PREFIXES = ("video/",)


def _is_media_document(mime: Optional[str]) -> bool:
    if not mime:
        return False
    return mime.startswith(AUDIO_MIME_PREFIXES) or mime.startswith(VIDEO_MIME_PREFIXES)


async def _download_telegram_file(bot: Bot, message: Message, file_id: str, dest: str) -> None:
    file = await bot.get_file(file_id)
    if file.file_size and file.file_size > settings.max_file_size_bytes:
        raise ValueError("FILE_TOO_LARGE")
    await bot.download_file(file.file_path, dest)


@router.message(F.video | F.audio | F.voice | F.video_note)
async def handle_media_upload(message: Message, bot: Bot):
    try:
        await message.react([ReactionTypeEmoji(type="emoji", emoji="⚡")])
    except Exception:
        pass

    status_msg = await message.answer("🔍 Fayl tahlil qilinmoqda...")

    file_id = None
    if message.video:
        file_id = message.video.file_id
    elif message.audio:
        file_id = message.audio.file_id
    elif message.voice:
        file_id = message.voice.file_id
    elif message.video_note:
        file_id = message.video_note.file_id

    if not file_id:
        await status_msg.edit_text("❌ Fayl topilmadi.")
        return

    upload_id = str(uuid.uuid4())[:8]
    raw_path = os.path.join(settings.DOWNLOAD_DIR, f"{upload_id}_upload")
    extracted_path = None

    try:
        await _download_telegram_file(bot, message, file_id, raw_path)

        is_video = bool(message.video or message.video_note)
        if is_video:
            extracted_path = await media_service.extract_audio_from_file(raw_path, upload_id)
            audio_path = extracted_path
        else:
            audio_path = raw_path
            if not raw_path.endswith((".m4a", ".mp3", ".ogg", ".opus", ".wav")):
                extracted_path = await media_service.extract_audio_from_file(raw_path, upload_id)
                audio_path = extracted_path

        await recognize_and_send_full_song(
            message,
            audio_path,
            status_msg=status_msg,
            extra_cleanup=[raw_path],
        )
    except ValueError as e:
        if str(e) == "FILE_TOO_LARGE":
            await status_msg.edit_text(
                f"❌ Fayl juda katta. Maksimal hajm: {settings.MAX_FILE_SIZE_MB} MB"
            )
        else:
            await status_msg.edit_text("❌ Faylni qayta ishlashda xatolik yuz berdi.")
    except Exception:
        logger.exception("Media yuklashda xatolik")
        await status_msg.edit_text("❌ Faylni tahlil qilishda xatolik yuz berdi.")
    finally:
        safe_remove(raw_path)
        if extracted_path and extracted_path != raw_path:
            safe_remove(extracted_path)


@router.message(F.document)
async def handle_document_upload(message: Message, bot: Bot):
    doc = message.document
    if not doc or not _is_media_document(doc.mime_type):
        return

    try:
        await message.react([ReactionTypeEmoji(type="emoji", emoji="⚡")])
    except Exception:
        pass

    status_msg = await message.answer("🔍 Fayl tahlil qilinmoqda...")
    upload_id = str(uuid.uuid4())[:8]
    ext = os.path.splitext(doc.file_name or "")[1] or ".bin"
    raw_path = os.path.join(settings.DOWNLOAD_DIR, f"{upload_id}_upload{ext}")
    extracted_path = None

    try:
        await _download_telegram_file(bot, message, doc.file_id, raw_path)

        is_video = doc.mime_type and doc.mime_type.startswith(VIDEO_MIME_PREFIXES)
        if is_video:
            extracted_path = await media_service.extract_audio_from_file(raw_path, upload_id)
            audio_path = extracted_path
        else:
            audio_path = raw_path
            if not ext.lower() in (".m4a", ".mp3", ".ogg", ".opus", ".wav", ".flac"):
                extracted_path = await media_service.extract_audio_from_file(raw_path, upload_id)
                audio_path = extracted_path

        await recognize_and_send_full_song(
            message,
            audio_path,
            status_msg=status_msg,
            extra_cleanup=[raw_path],
        )
    except ValueError as e:
        if str(e) == "FILE_TOO_LARGE":
            await status_msg.edit_text(
                f"❌ Fayl juda katta. Maksimal hajm: {settings.MAX_FILE_SIZE_MB} MB"
            )
        else:
            await status_msg.edit_text("❌ Faylni qayta ishlashda xatolik yuz berdi.")
    except Exception:
        logger.exception("Hujjat yuklashda xatolik")
        await status_msg.edit_text("❌ Faylni tahlil qilishda xatolik yuz berdi.")
    finally:
        safe_remove(raw_path)
        if extracted_path and extracted_path != raw_path:
            safe_remove(extracted_path)
