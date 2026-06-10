import logging
import re
from typing import Optional


_TOKEN_RE = re.compile(r"\b\d{8,}:[A-Za-z0-9_-]{20,}\b")
_BOT_ID_RE = re.compile(r"\bbot id=\d+\b", re.IGNORECASE)
_USER_ID_RE = re.compile(r"\buser_id[=:]\s*\d+\b", re.IGNORECASE)
_UPDATE_ID_RE = re.compile(r"\bUpdate id=\d+\b", re.IGNORECASE)
_NUMERIC_ID_RE = re.compile(r"\bid=\d{6,}\b")


def _redact(message: str) -> str:
    message = _TOKEN_RE.sub("[TOKEN]", message)
    message = _BOT_ID_RE.sub("bot id=[HIDDEN]", message)
    message = _USER_ID_RE.sub("user_id=[HIDDEN]", message)
    message = _UPDATE_ID_RE.sub("Update id=[HIDDEN]", message)
    message = _NUMERIC_ID_RE.sub("id=[HIDDEN]", message)
    return message


class SafeLogFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = _redact(record.msg)
        if record.args:
            record.args = tuple(
                _redact(arg) if isinstance(arg, str) else arg for arg in record.args
            )
        return True


class SafeFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        formatted = super().format(record)
        return _redact(formatted)


def setup_logging(level: int = logging.WARNING) -> None:
    root = logging.getLogger()
    root.handlers.clear()
    root.setLevel(level)

    handler = logging.StreamHandler()
    handler.setLevel(level)
    handler.setFormatter(SafeFormatter("%(levelname)s: %(message)s"))
    handler.addFilter(SafeLogFilter())
    root.addHandler(handler)

    for name in (
        "aiogram",
        "aiogram.dispatcher",
        "aiogram.event",
        "symphonia_core",
        "symphonia_bundle_mp3",
        "shazamio",
        "httpx",
        "aiohttp",
        "yt_dlp",
        "urllib3",
    ):
        logging.getLogger(name).setLevel(logging.CRITICAL)


def get_logger(name: Optional[str] = None) -> logging.Logger:
    return logging.getLogger(name or "bot")
