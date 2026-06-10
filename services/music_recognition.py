import asyncio
import hashlib
from shazamio import Shazam
from typing import Dict, Any, Optional, List
from services.media_service import media_service
from utils.cache import memory_cache
from utils.logging_config import get_logger
from config import settings

logger = get_logger(__name__)


class MusicRecognitionService:
    def __init__(self):
        self.shazam = Shazam()

    async def recognize_audio(self, file_path: str) -> Optional[Dict[str, Any]]:
        try:
            out = await self.shazam.recognize(file_path)
            if "track" in out:
                track = out["track"]
                title = track.get("title", "")
                artist = track.get("subtitle", "")
                return {
                    "title": title,
                    "artist": artist,
                    "full_title": f"{artist} - {title}".strip(" -"),
                    "raw": track,
                }
        except Exception:
            logger.debug("Shazam aniqlashda xatolik", exc_info=True)
        return None

    def _search_sync(self, query: str, limit: int = 1) -> List[Dict[str, Any]]:
        search_url = f"ytsearch{limit}:{query}"
        info = media_service._extract_info_sync(search_url, flat=True)
        entries = info.get("entries") or []
        results = []
        for entry in entries:
            if not entry:
                continue
            video_id = entry.get("id")
            url = entry.get("url") or entry.get("webpage_url")
            if video_id and url and not url.startswith("http"):
                url = f"https://www.youtube.com/watch?v={video_id}"
            results.append({
                "title": entry.get("title", "Noma'lum"),
                "duration": entry.get("duration", 0),
                "url": url,
            })
        return results

    async def search_music_list(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        cache_key = f"search:{hashlib.md5(f'{query}:{limit}'.encode()).hexdigest()}"
        cached = memory_cache.get(cache_key)
        if cached:
            return cached

        try:
            results = await asyncio.to_thread(self._search_sync, query, limit)
            if results:
                memory_cache.set(cache_key, results, ttl=settings.SEARCH_CACHE_TTL)
            return results
        except Exception:
            logger.exception("Musiqa ro'yxatini qidirishda xatolik")
        return []

    async def search_full_song(self, music_info: Dict[str, Any]) -> Optional[str]:
        title = music_info.get("title", "")
        artist = music_info.get("artist", "")
        queries = [
            f"{artist} - {title} official audio",
            f"{artist} {title} audio",
            music_info.get("full_title", f"{artist} {title}"),
        ]
        for q in queries:
            if not q.strip():
                continue
            try:
                results = await asyncio.to_thread(self._search_sync, q, 1)
                if results and results[0].get("url"):
                    return results[0]["url"]
            except Exception:
                logger.debug("To'liq qo'shiq qidiruvda xatolik", exc_info=True)
        return None


music_recognition_service = MusicRecognitionService()
