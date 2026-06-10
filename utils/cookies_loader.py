import base64
import os
import re
from typing import Optional
from utils.logging_config import get_logger

logger = get_logger(__name__)

_NETSCAPE_MARKERS = (
    "# netscape http cookie file",
    "# http cookie file",
    "# https://curl.haxx.se/rfc/cookie_spec.html",
)


def _decode_env_content(raw: str) -> str:
    text = raw.strip()
    if not text:
        return ""

    if (text.startswith('"') and text.endswith('"')) or (text.startswith("'") and text.endswith("'")):
        text = text[1:-1]

    text = text.replace("\\n", "\n").replace("\\t", "\t")
    return text


def _decode_base64(raw: str) -> str:
    data = raw.strip().strip('"').strip("'")
    if not data:
        return ""
    padding = "=" * (-len(data) % 4)
    return base64.b64decode(data + padding).decode("utf-8")


def _is_valid_netscape(content: str) -> bool:
    if not content or len(content) < 20:
        return False
    lower = content.lower()
    if any(marker in lower for marker in _NETSCAPE_MARKERS):
        return True
    return bool(re.search(r"\.(youtube|google|instagram)\.", content, re.IGNORECASE))


def _read_file(path: str) -> Optional[str]:
    if not path or not os.path.isfile(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        return content if _is_valid_netscape(content) else None
    except OSError:
        return None


def resolve_cookies_content(
    cookies_base64: str = "",
    cookies_content: str = "",
    cookies_file: str = "",
    project_root: str = "",
    default_output: str = "",
) -> Optional[str]:
    """
    .env dan cookies yuklash tartibi:
    1. COOKIES_BASE64  (Render uchun tavsiya etiladi)
    2. COOKIES_CONTENT (to'g'ridan-to'g'ri matn yoki \\n bilan)
    3. COOKIES_FILE    (mahalliy fayl yo'li)
    4. cookies.txt     (loyiha ildizidagi fayl)
    """
    content: Optional[str] = None
    source = ""

    if cookies_base64 and cookies_base64.strip():
        try:
            content = _decode_base64(cookies_base64)
            source = "COOKIES_BASE64"
        except Exception:
            logger.error("COOKIES_BASE64 dekodlashda xatolik. Base64 ni tekshiring.")
            return None

    if not content and cookies_content and cookies_content.strip():
        content = _decode_env_content(cookies_content)
        source = "COOKIES_CONTENT"

    if not content and cookies_file and cookies_file.strip():
        file_path = cookies_file
        if not os.path.isabs(file_path) and project_root:
            file_path = os.path.join(project_root, file_path)
        content = _read_file(file_path)
        if content:
            source = "COOKIES_FILE"

    if not content and project_root:
        for name in ("cookies.txt", os.path.join("data", "cookies.txt")):
            path = os.path.join(project_root, name)
            content = _read_file(path)
            if content:
                source = "cookies.txt"
                break

    if not content:
        return None

    if not _is_valid_netscape(content):
        logger.error("Cookies formati noto'g'ri. Netscape cookies.txt kerak.")
        return None

    try:
        os.makedirs(os.path.dirname(default_output), exist_ok=True)
        with open(default_output, "w", encoding="utf-8", newline="\n") as f:
            if not content.lstrip().startswith("#"):
                f.write("# Netscape HTTP Cookie File\n")
            f.write(content if content.endswith("\n") else content + "\n")
        logger.warning("Cookies yuklandi (%s).", source)
        return default_output
    except OSError:
        logger.error("Cookies faylini yozib bo'lmadi.")
        return None
