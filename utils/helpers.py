import re
from urllib.parse import urlparse, urlunparse
from typing import Optional

URL_PATTERN = re.compile(
    r"^https?://"
    r"(?:[\w.-]+\.)+[a-z]{2,}"
    r"(?:/[^\s]*)?$",
    re.IGNORECASE,
)

INSTAGRAM_DOMAINS = ("instagram.com", "instagr.am")
TIKTOK_DOMAINS = ("tiktok.com", "vm.tiktok.com", "vt.tiktok.com")


def is_valid_url(text: str) -> bool:
    return bool(URL_PATTERN.match(text.strip()))


def normalize_url(url: str) -> str:
    """Havoladan keraksiz tracking parametrlarini olib tashlash."""
    url = url.strip()
    parsed = urlparse(url)

    path = parsed.path.rstrip("/") or "/"
    if "instagram.com" in parsed.netloc.lower():
        parts = [p for p in path.split("/") if p]
        if len(parts) >= 2 and parts[0] in ("reel", "reels", "p", "tv"):
            path = f"/{parts[0]}/{parts[1]}/"
        return urlunparse((parsed.scheme, parsed.netloc, path, "", "", ""))

    if any(d in parsed.netloc.lower() for d in TIKTOK_DOMAINS):
        return urlunparse((parsed.scheme, parsed.netloc, path, "", "", ""))

    return urlunparse((parsed.scheme, parsed.netloc, parsed.path, parsed.params, parsed.query, ""))


def is_pinterest_url(text: str) -> bool:
    lower = text.lower()
    return "pinterest.com" in lower or "pin.it" in lower


def is_instagram_url(text: str) -> bool:
    lower = text.lower()
    return any(d in lower for d in INSTAGRAM_DOMAINS)


def is_tiktok_url(text: str) -> bool:
    lower = text.lower()
    return any(d in lower for d in TIKTOK_DOMAINS)


def format_duration(seconds) -> str:
    if not seconds:
        return "N/A"
    total = int(float(seconds))
    minutes, secs = divmod(total, 60)
    hours, minutes = divmod(minutes, 60)
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def format_size(bytes_size: int) -> str:
    if not bytes_size:
        return "N/A"
    size = float(bytes_size)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} PB"
