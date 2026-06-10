import asyncio
import os
import subprocess
import yt_dlp
import aiohttp
from typing import Dict, Any, List, Optional
from config import settings, setup_cookies
from utils.helpers import is_instagram_url, normalize_url
from utils.logging_config import get_logger

logger = get_logger(__name__)


class MediaService:
    USER_AGENT = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )

    def __init__(self):
        self.download_dir = settings.DOWNLOAD_DIR
        self.cookies_path = setup_cookies()

    def _base_opts(self) -> Dict[str, Any]:
        opts: Dict[str, Any] = {
            "quiet": True,
            "no_warnings": True,
            "no_color": True,
            "http_headers": {
                "User-Agent": self.USER_AGENT,
                "Accept-Language": "en-US,en;q=0.9",
            },
            "noplaylist": True,
            "retries": 5,
            "fragment_retries": 5,
            "socket_timeout": 30,
            "geo_bypass": True,
            "sleep_interval": 1,
            "max_sleep_interval": 5,
            "extractor_retries": 3,
            "extractor_args": {
                "youtube": {
                    "player_client": ["android", "web", "tv_embedded"],
                    "player_skip": ["webpage"],
                },
                "instagram": {
                    "api_hostname": "i.instagram.com",
                },
            },
        }
        if self.cookies_path:
            opts["cookiefile"] = self.cookies_path
            opts["extractor_args"]["youtube"]["player_client"] = ["web", "android", "tv_embedded"]
        return opts

    def _video_format_specs(self, url: str) -> List[str]:
        if is_instagram_url(url):
            return [
                "best",
                "bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo+bestaudio/best",
            ]
        return [
            "bestvideo[height<=?1080][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=?1080]+bestaudio/best[height<=?1080]",
            "bestvideo+bestaudio/best",
            "best",
        ]

    def _extract_info_sync(self, url: str, flat: bool = False) -> Dict[str, Any]:
        url = normalize_url(url)
        ydl_opts = {**self._base_opts(), "skip_download": True}
        if flat:
            ydl_opts["extract_flat"] = "in_playlist"
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            return ydl.extract_info(url, download=False)

    async def get_metadata(self, url: str, flat: bool = False) -> Dict[str, Any]:
        return await asyncio.to_thread(self._extract_info_sync, url, flat)

    def _download_sync(self, url: str, format_spec: str, outtmpl: str) -> str:
        url = normalize_url(url)
        ydl_opts = {
            **self._base_opts(),
            "format": format_spec,
            "outtmpl": outtmpl,
            "merge_output_format": "mp4",
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        if not os.path.exists(outtmpl):
            base = outtmpl.rsplit(".", 1)[0]
            for ext in ("mp4", "mkv", "webm"):
                candidate = f"{base}.{ext}"
                if os.path.exists(candidate):
                    if candidate != outtmpl:
                        os.rename(candidate, outtmpl)
                    return outtmpl
        return outtmpl

    async def download_video(self, url: str, video_id: str) -> str:
        url = normalize_url(url)
        outtmpl = os.path.join(self.download_dir, f"{video_id}_video.mp4")
        last_error: Optional[Exception] = None

        for format_spec in self._video_format_specs(url):
            try:
                return await asyncio.to_thread(self._download_sync, url, format_spec, outtmpl)
            except Exception as e:
                last_error = e
                safe_remove = outtmpl
                if os.path.exists(safe_remove):
                    os.remove(safe_remove)

        if last_error:
            raise last_error
        raise RuntimeError("Video yuklab bo'lmadi")

    def _download_audio_sync(self, url: str, outtmpl: str) -> str:
        url = normalize_url(url)
        base_tmpl = outtmpl.rsplit(".", 1)[0]
        ydl_opts = {
            **self._base_opts(),
            "format": "bestaudio[ext=m4a]/bestaudio/best",
            "outtmpl": base_tmpl + ".%(ext)s",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "m4a",
            }],
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        return base_tmpl + ".m4a"

    async def download_audio(self, url: str, video_id: str) -> str:
        outtmpl = os.path.join(self.download_dir, f"{video_id}_audio.m4a")
        return await asyncio.to_thread(self._download_audio_sync, url, outtmpl)

    def _download_snippet_sync(self, url: str, outtmpl: str) -> str:
        url = normalize_url(url)
        base_tmpl = outtmpl.rsplit(".", 1)[0]
        temp_audio = base_tmpl + "_full.m4a"

        ydl_opts = {
            **self._base_opts(),
            "format": "bestaudio/best",
            "outtmpl": base_tmpl + "_full.%(ext)s",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "m4a",
            }],
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        if not os.path.exists(temp_audio):
            for ext in ("m4a", "mp3", "webm", "opus"):
                candidate = f"{base_tmpl}_full.{ext}"
                if os.path.exists(candidate):
                    temp_audio = candidate
                    break

        self._trim_audio(temp_audio, outtmpl, start_sec=15, duration_sec=25)
        if os.path.exists(temp_audio) and temp_audio != outtmpl:
            os.remove(temp_audio)
        return outtmpl

    def _trim_audio(self, input_path: str, output_path: str, start_sec: int = 15, duration_sec: int = 25) -> None:
        if not os.path.exists(input_path) or os.path.getsize(input_path) < 1000:
            raise RuntimeError("Audio fayl bo'sh yoki noto'g'ri formatda")

        cmd = [
            "ffmpeg", "-y", "-i", input_path,
            "-ss", str(start_sec), "-t", str(duration_sec),
            "-acodec", "aac", "-b:a", "128k", "-ar", "44100",
            output_path,
        ]
        result = subprocess.run(cmd, capture_output=True, timeout=60)
        if result.returncode != 0 or not os.path.exists(output_path):
            raise RuntimeError("Audio qayta ishlashda xatolik")

    async def download_snippet(self, url: str, video_id: str) -> str:
        outtmpl = os.path.join(self.download_dir, f"{video_id}_snippet.m4a")
        return await asyncio.to_thread(self._download_snippet_sync, url, outtmpl)

    async def extract_audio_from_file(self, input_path: str, output_id: str) -> str:
        outtmpl = os.path.join(self.download_dir, f"{output_id}_extracted.m4a")
        snippet_path = os.path.join(self.download_dir, f"{output_id}_snippet.m4a")

        def _extract():
            cmd = [
                "ffmpeg", "-y", "-i", input_path,
                "-vn", "-acodec", "aac", "-b:a", "192k", "-ar", "44100",
                outtmpl,
            ]
            result = subprocess.run(cmd, capture_output=True, timeout=120)
            if result.returncode != 0 or not os.path.exists(outtmpl):
                raise RuntimeError("Videodan audio ajratib bo'lmadi")
            self._trim_audio(outtmpl, snippet_path, start_sec=0, duration_sec=30)
            return snippet_path

        return await asyncio.to_thread(_extract)

    async def download_image(self, image_url: str, video_id: str) -> str:
        outtmpl = os.path.join(self.download_dir, f"{video_id}_image.jpg")
        headers = {"User-Agent": self.USER_AGENT}
        async with aiohttp.ClientSession() as session:
            async with session.get(image_url, headers=headers) as resp:
                if resp.status == 200:
                    os.makedirs(self.download_dir, exist_ok=True)
                    with open(outtmpl, "wb") as f:
                        f.write(await resp.read())
        return outtmpl

    def is_video_content(self, metadata: Dict[str, Any]) -> bool:
        formats = metadata.get("formats", [])
        for fmt in formats:
            if fmt.get("vcodec", "none") != "none" and fmt.get("acodec", "none") != "none":
                return True
        duration = metadata.get("duration")
        return bool(duration and duration > 0)

    async def scrape_pinterest(self, url: str, video_id: str) -> Dict[str, Any]:
        import re

        headers = {
            "User-Agent": self.USER_AGENT,
            "Accept": "text/html,application/xhtml+xml",
            "Accept-Language": "en-US,en;q=0.9",
        }
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, allow_redirects=True) as resp:
                if resp.status != 200:
                    return {"type": "error"}
                html_text = await resp.text()

        og_image = None
        match = re.search(
            r'<meta[^>]*property=["\']og:image["\'][^>]*content=["\']([^"\']+)["\']',
            html_text,
        )
        if not match:
            match = re.search(
                r'<meta[^>]*content=["\']([^"\']+)["\'][^>]*property=["\']og:image["\']',
                html_text,
            )
        if match:
            og_image = match.group(1).replace("&amp;", "&")

        title = "Pinterest"
        title_match = re.search(
            r'<meta[^>]*property=["\']og:title["\'][^>]*content=["\']([^"\']+)["\']',
            html_text,
        )
        if title_match:
            title = title_match.group(1).replace("&amp;", "&")

        if og_image:
            og_image = (
                og_image.replace("/236x/", "/originals/")
                .replace("/474x/", "/originals/")
                .replace("/736x/", "/originals/")
            )
            image_path = await self.download_image(og_image, video_id)
            return {"type": "image", "path": image_path, "title": title}

        return {"type": "error"}


media_service = MediaService()
