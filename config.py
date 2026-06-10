import os
from typing import List, Optional
from pydantic_settings import BaseSettings

_PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
_DATA_DIR = os.path.join(_PROJECT_ROOT, "data")


def _parse_admin_ids(value: str) -> List[int]:
    if not value or not value.strip():
        return []
    return [int(x.strip()) for x in value.split(",") if x.strip().isdigit()]


class Settings(BaseSettings):
    BOT_TOKEN: str = "YOUR_BOT_TOKEN_HERE"
    DOWNLOAD_DIR: str = os.path.join(_PROJECT_ROOT, "downloads")
    DATABASE_PATH: str = os.path.join(_DATA_DIR, "bot.db")
    COOKIES_OUTPUT_PATH: str = os.path.join(_DATA_DIR, "cookies.txt")

    # .env dan cookies — Render uchun COOKIES_BASE64 tavsiya etiladi
    COOKIES_BASE64: str = ""
    COOKIES_CONTENT: str = ""
    COOKIES_FILE: str = ""

    ADMIN_IDS: str = ""
    MAX_FILE_SIZE_MB: int = 20
    SEARCH_CACHE_TTL: int = 3600

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

    @property
    def admin_id_list(self) -> List[int]:
        return _parse_admin_ids(self.ADMIN_IDS)

    @property
    def max_file_size_bytes(self) -> int:
        return self.MAX_FILE_SIZE_MB * 1024 * 1024

    @property
    def project_root(self) -> str:
        return _PROJECT_ROOT


settings = Settings()

os.makedirs(settings.DOWNLOAD_DIR, exist_ok=True)
os.makedirs(_DATA_DIR, exist_ok=True)

_cookies_path: Optional[str] = None


def setup_cookies() -> Optional[str]:
    global _cookies_path
    if _cookies_path:
        return _cookies_path

    from utils.cookies_loader import resolve_cookies_content

    _cookies_path = resolve_cookies_content(
        cookies_base64=settings.COOKIES_BASE64,
        cookies_content=settings.COOKIES_CONTENT,
        cookies_file=settings.COOKIES_FILE,
        project_root=settings.project_root,
        default_output=settings.COOKIES_OUTPUT_PATH,
    )
    return _cookies_path


def get_cookies_path() -> Optional[str]:
    return _cookies_path or setup_cookies()
