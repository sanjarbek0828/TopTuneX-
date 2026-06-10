import uuid
import html
from aiogram import Router, F
from aiogram.types import Message, FSInputFile, ReactionTypeEmoji
from utils.helpers import is_valid_url, is_pinterest_url, is_instagram_url, normalize_url
from utils.logging_config import get_logger
from utils.cache import memory_cache
from utils.file_cleanup import safe_remove
from services.media_service import media_service
from services.music_recognition import music_recognition_service
from handlers.keyboards import get_media_keyboard, get_search_results_keyboard, get_start_keyboard
from utils.messages import get_welcome_message, get_help_message
from database import db

router = Router()
logger = get_logger(__name__)


@router.message(F.text.startswith("/start"))
async def cmd_start(message: Message):
    user = message.from_user
    welcome_text = get_welcome_message(
        first_name=user.first_name if user else None,
        username=user.username if user else None,
    )
    await message.answer(
        welcome_text,
        reply_markup=get_start_keyboard(),
        parse_mode="HTML",
    )


@router.message(F.text.startswith("/help"))
async def cmd_help(message: Message):
    await message.answer(
        get_help_message(),
        reply_markup=get_start_keyboard(),
        parse_mode="HTML",
    )


@router.message(F.text)
async def handle_url(message: Message):
    text = message.text.strip()

    if text.startswith("/"):
        return

    try:
        await message.react([ReactionTypeEmoji(type="emoji", emoji="⚡")])
    except Exception:
        pass

    if not is_valid_url(text):
        status_msg = await message.answer(
            f"🔍 <b>{html.escape(text)}</b> izlanmoqda...", parse_mode="HTML"
        )
        try:
            search_id = str(uuid.uuid4())[:8]
            results = await music_recognition_service.search_music_list(text, limit=10)

            if not results:
                await status_msg.edit_text("❌ Kechirasiz, bunday nomli musiqa topilmadi.")
                return

            memory_cache.set(search_id, results)
            keyboard = get_search_results_keyboard(search_id, results)
            await status_msg.edit_text(
                f"🎧 <b>{html.escape(text)}</b> bo'yicha natijalar. Musiqani tanlang:",
                reply_markup=keyboard,
                parse_mode="HTML",
            )
        except Exception:
            logger.exception("Musiqa qidiruvida xatolik")
            await status_msg.edit_text("❌ Musiqani izlashda xatolik yuz berdi.")
        return

    url = normalize_url(text)
    status_msg = await message.answer("⏳")
    video_id = str(uuid.uuid4())[:8]
    video_path = None
    image_path = None

    try:
        if is_pinterest_url(url):
            try:
                metadata = await media_service.get_metadata(url)
                is_video = media_service.is_video_content(metadata)
            except Exception:
                is_video = False
                metadata = {}

            if is_video:
                video_path = await media_service.download_video(url, video_id)
                title = metadata.get("title", "Pinterest Video")
                safe_title = html.escape(title)

                memory_cache.set(video_id, {"url": url, "metadata": metadata})
                keyboard = get_media_keyboard(video_id)
                video_file = FSInputFile(video_path)
                await message.answer_video(
                    video=video_file,
                    caption=f"✅ <b>{safe_title}</b>\n\n🎬 @TopTuneX_bot orqali yuklab olindi",
                    reply_markup=keyboard,
                    parse_mode="HTML",
                )
                db.increment_downloads(message.from_user.id)
                await status_msg.delete()
            else:
                result = await media_service.scrape_pinterest(url, video_id)
                if result["type"] == "error":
                    await status_msg.edit_text("❌ Bu Pinterest postdan media topilmadi.")
                    return

                title = result.get("title", "Pinterest Rasm")
                safe_title = html.escape(title)
                image_path = result["path"]

                photo_file = FSInputFile(image_path)
                await message.answer_photo(
                    photo=photo_file,
                    caption=f"🖼 <b>{safe_title}</b>\n\n📌 @TopTuneX_bot orqali yuklab olindi",
                    parse_mode="HTML",
                )
                db.increment_downloads(message.from_user.id)
                await status_msg.delete()
        else:
            metadata = await media_service.get_metadata(url)
            video_path = await media_service.download_video(url, video_id)

            memory_cache.set(video_id, {"url": url, "metadata": metadata})
            title = metadata.get("title", "Video")
            safe_title = html.escape(title)
            keyboard = get_media_keyboard(video_id)

            video_file = FSInputFile(video_path)
            await message.answer_video(
                video=video_file,
                caption=f"✅ <b>{safe_title}</b>\n\n🎬 @TopTuneX_bot orqali yuklab olindi",
                reply_markup=keyboard,
                parse_mode="HTML",
            )
            db.increment_downloads(message.from_user.id)
            await status_msg.delete()

    except Exception:
        logger.exception("Havola qayta ishlashda xatolik")
        error_text = (
            "❌ Uzr, bu havolani yuklab olishda xatolik yuz berdi.\n"
            "Havolani tekshirib qaytadan urinib ko'ring."
        )
        if is_instagram_url(url):
            error_text += (
                "\n\n📌 <b>Instagram uchun:</b> post ochiq (public) bo'lishi kerak. "
                "Agar xatolik davom etsa, brauzerdan <code>cookies.txt</code> eksport qilib qo'ying."
            )
        await status_msg.edit_text(error_text, parse_mode="HTML")
    finally:
        safe_remove(video_path)
        safe_remove(image_path)
