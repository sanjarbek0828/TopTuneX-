import time
import json
import os
from typing import Any, Optional
from utils.logging_config import get_logger

logger = get_logger(__name__)

CACHE_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "downloads", "cache.json")


class PersistentCache:
    def __init__(self, ttl: int = 86400):
        self.default_ttl = ttl
        self.cache = self._load()

    def _load(self) -> dict:
        try:
            if os.path.exists(CACHE_FILE):
                with open(CACHE_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                now = time.time()
                return {k: v for k, v in data.items() if v.get("expires_at", 0) > now}
        except Exception:
            logger.debug("Kesh yuklashda xatolik", exc_info=True)
        return {}

    def _save(self) -> None:
        try:
            os.makedirs(os.path.dirname(CACHE_FILE), exist_ok=True)
            with open(CACHE_FILE, "w", encoding="utf-8") as f:
                json.dump(self.cache, f, ensure_ascii=False)
        except Exception:
            logger.debug("Kesh saqlashda xatolik", exc_info=True)

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        self.cache[key] = {
            "value": value,
            "expires_at": time.time() + (ttl if ttl is not None else self.default_ttl),
        }
        self._save()

    def get(self, key: str) -> Optional[Any]:
        item = self.cache.get(key)
        if item:
            if time.time() > item["expires_at"]:
                del self.cache[key]
                self._save()
                return None
            return item["value"]
        return None


memory_cache = PersistentCache(ttl=86400)
