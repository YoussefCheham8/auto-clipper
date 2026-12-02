from __future__ import annotations

import os
import re
import threading
from typing import Callable
from urllib.parse import urlparse

from .ffmpeg import FFMpeg

MEDIA_EXTENSIONS = {
    ".mp4", ".mkv", ".webm", ".mov", ".m4v", ".ts", ".flv", ".avi", ".mpg",
}

YOUTUBE_HOSTS = {
    "youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtu.be",
    "youtube-nocookie.com",
}
KICK_HOSTS = {"kick.com"}
ALLOWED_HOSTS = YOUTUBE_HOSTS | KICK_HOSTS


class DownloadError(RuntimeError):
    """A download problem with a stable code the UI can translate."""

    def __init__(self, message: str, code: str = "download_failed"):
        super().__init__(message)
        self.code = code


def ytdlp_info() -> dict:
    """Report whether yt-dlp is importable, without crashing app startup."""
    try:
        import yt_dlp

        return {
            "available": True,
            "version": getattr(getattr(yt_dlp, "version", None), "__version__", ""),
        }
    except Exception as exc:  # pragma: no cover - depends on install
        return {"available": False, "version": "", "error": str(exc)}


def _clean_host(parsed) -> str:
    host = (parsed.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    return host


def _is_youtube_collection_path(path: str) -> bool:
    clean = (path or "").rstrip("/").lower()
    if clean == "/playlist":
        return True
    if clean.startswith("/@"):
        return True
    return bool(re.match(r"^/(channel|c|user)/[^/]+", clean))


def is_collection_url(url: str) -> bool:
    """True for a YouTube playlist or channel URL."""
    try:
        parsed = urlparse(str(url or "").strip())
    except ValueError:
        return False
    if not parsed.netloc:
        return False
    host = _clean_host(parsed)
    if host not in YOUTUBE_HOSTS:
        return False
    return _is_youtube_collection_path(parsed.path)


def is_kick_channel_url(url: str) -> bool:
    """True for a bare Kick channel page (not a VOD/clip link)."""
    try:
        parsed = urlparse(str(url or "").strip())
    except ValueError:
        return False
    host = _clean_host(parsed)
    if host not in KICK_HOSTS:
        return False
    parts = [part for part in (parsed.path or "").split("/") if part]
    if not parts:
        return True
    if parts[0].lower() in ("video", "videos", "clip", "clips"):
        return False
    return len(parts) == 1


def normalize_url(raw: str, allow_playlist: bool = False) -> str:
    """Validate and tidy a YouTube or Kick link."""
    value = (raw or "").strip().strip("<>\"'")
    if not value:
        raise DownloadError("Paste a YouTube or Kick link first.", "bad_url")
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", value) and not re.match(
        r"^https?://", value, re.IGNORECASE
    ):
        raise DownloadError("Only web links are supported.", "bad_url")
    if not re.match(r"^https?://", value, re.IGNORECASE):
        value = "https://" + value
    parsed = urlparse(value)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise DownloadError("That does not look like a valid link.", "bad_url")
    host = _clean_host(parsed)
    if host not in ALLOWED_HOSTS:
        raise DownloadError("Only YouTube and Kick links are supported.", "unsupported")
    if host in YOUTUBE_HOSTS and _is_youtube_collection_path(parsed.path):
        if not allow_playlist:
            raise DownloadError(
                "That is a playlist or channel link. Add it in the Batch queue instead.",
                "playlist",
            )
    return value


def build_format(max_height: int) -> str:
    """Prefer H.264 + AAC for maximum compatibility, capped at max_height."""
    cap = f"[height<={int(max_height)}]" if max_height and int(max_height) > 0 else ""
    return (
        f"bv*{cap}[vcodec^=avc1]+ba[acodec^=mp4a]/"
        f"bv*{cap}[ext=mp4]+ba[ext=m4a]/"
        f"bv*{cap}+ba/"
        f"b{cap}/b"
    )


def _size(num: float) -> str:
    value = float(num or 0)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if value < 1024 or unit == "TB":
            return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"
        value /= 1024.0
    return f"{value:.1f} TB"


def _clock(seconds) -> str:
    try:
        total = max(0, int(float(seconds)))
    except (TypeError, ValueError):
        return ""
    minutes, secs = divmod(total, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes}:{secs:02d}"


def _classify(message: str) -> str:
    lower = (message or "").lower()
    if any(
        key in lower
        for key in (
            "private video",
            "sign in",
            "login",
            "log in",
            "members-only",
            "join this channel",
            "confirm your age",
            "age-restricted",
            "age restricted",
            "cookies",
            "account",
        )
    ):
        return "private"
    if "not available in your country" in lower or "geo" in lower or "blocked in your country" in lower:
        return "geo"
    if "live" in lower or "premieres in" in lower or "upcoming" in lower:
        return "live"
    if "unsupported url" in lower:
        return "unsupported"
    return "download_failed"


def _friendly(message: str) -> tuple[str, str]:
    code = _classify(message)
    if code == "private":
        return (
            "This video is private, age-restricted or members-only. "
            "Add a cookies.txt file in Downloads settings.",
            code,
        )
    if code == "geo":
        return "This video is not available in your region.", code
    if code == "live":
        return "Live streams are not supported. Use a finished video or a clip.", code
    if code == "unsupported":
        return "Only YouTube and Kick links are supported.", code
    cleaned = re.sub(r"^ERROR:\s*", "", (message or "").strip(), flags=re.IGNORECASE)
    cleaned = re.sub(r"\x1b\[[0-9;]*m", "", cleaned)
    return cleaned[-400:] or "The download failed. Try updating yt-dlp.", code


class MediaDownloader:
    """Download a YouTube/Kick video into a reusable local cache."""

    def __init__(
        self,
        ffmpeg: FFMpeg,
        cancel: threading.Event,
        on_progress: Callable[[int, str], None],
        cache_dir: str,
        max_height: int = 1080,
        cookies_file: str = "",
    ):
        self.ffmpeg = ffmpeg
        self.cancel = cancel
        self.on_progress = on_progress
        self.cache_dir = cache_dir
        self.max_height = int(max_height or 0)
        self.cookies_file = cookies_file or ""
        self._peak = 0

    # ------------------------------------------------------------------
    def download(self, url: str) -> dict:
        try:
            import yt_dlp
            from yt_dlp.utils import DownloadError as YtDlpError
        except Exception as exc:  # pragma: no cover - depends on install
            raise DownloadError(
                "yt-dlp is not installed. Run: py -m pip install yt-dlp", "missing_ytdlp"
            ) from exc

        if not self.ffmpeg.available:
            raise DownloadError(
                "FFmpeg is missing. Install it or set its path in Settings.",
                "ffmpeg_missing",
            )

        os.makedirs(self.cache_dir, exist_ok=True)
        self.on_progress(1, "Checking link…")

        options = self._options()
        try:
            with yt_dlp.YoutubeDL(options) as ydl:
                info = self._preflight(ydl, url)
                cached = self._cache_file(info)
                if cached:
                    self.on_progress(100, "Using cached download")
                    return self._result(info, cached, url)

                self.on_progress(2, "Starting download…")
                try:
                    info = ydl.extract_info(url, download=True)
                except InterruptedError:
                    raise
                except YtDlpError as exc:
                    message, code = _friendly(str(exc))
                    raise DownloadError(message, code) from exc

                if not info:
                    raise DownloadError("Could not read this link.", "download_failed")
                if info.get("_type") == "playlist":
                    entries = [item for item in (info.get("entries") or []) if item]
                    if not entries:
                        raise DownloadError("No video was found at this link.", "download_failed")
                    info = entries[0]

                path = self._resolve_path(ydl, info)
                if not path:
                    raise DownloadError(
                        "The download finished but no video file was found.",
                        "download_failed",
                    )
                self.on_progress(100, "Download complete")
                return self._result(info, path, url)
        except DownloadError:
            raise
        except InterruptedError:
            raise
        except Exception as exc:
            if self.cancel.is_set():
                raise InterruptedError("cancelled") from exc
            message, code = _friendly(str(exc))
            raise DownloadError(message, code) from exc

    # ------------------------------------------------------------------
    def _options(self) -> dict:
        options: dict = {
            "format": build_format(self.max_height),
            "outtmpl": os.path.join(
                self.cache_dir,
                "%(extractor_key)s",
                "%(id)s",
                "%(title).70B [%(id)s].%(ext)s",
            ),
            "merge_output_format": "mp4",
            "noplaylist": True,
            "quiet": True,
            "no_warnings": True,
            "noprogress": True,
            "windowsfilenames": True,
            "overwrites": False,
            "continuedl": True,
            "retries": 3,
            "fragment_retries": 3,
            "socket_timeout": 20,
            "concurrent_fragment_downloads": 4,
            "progress_hooks": [self._progress_hook],
            "postprocessor_hooks": [self._post_hook],
        }
        if self.ffmpeg.ffmpeg_path:
            options["ffmpeg_location"] = self.ffmpeg.ffmpeg_path
        if self.cookies_file and os.path.isfile(self.cookies_file):
            options["cookiefile"] = self.cookies_file
        return options

    def _preflight(self, ydl, url: str) -> dict:
        try:
            info = ydl.extract_info(url, download=False)
        except Exception as exc:
            message, code = _friendly(str(exc))
            raise DownloadError(message, code) from exc
        if not info:
            raise DownloadError("Could not read this link.", "download_failed")
        if info.get("_type") == "playlist":
            entries = [item for item in (info.get("entries") or []) if item]
            if not entries:
                raise DownloadError("No video was found at this link.", "download_failed")
            info = entries[0]
        live_status = str(info.get("live_status") or "").lower()
        if info.get("is_live") or live_status in ("is_live", "is_upcoming"):
            raise DownloadError(
                "Live streams are not supported. Use a finished video or a clip.", "live"
            )
        return info

    def _progress_hook(self, data: dict) -> None:
        if self.cancel.is_set():
            raise InterruptedError("cancelled")
        status = data.get("status")
        if status == "downloading":
            total = data.get("total_bytes") or data.get("total_bytes_estimate") or 0
            done = data.get("downloaded_bytes") or 0
            percent = int(done * 100 / total) if total else 0
            parts: list[str] = []
            if total:
                parts.append(f"{_size(done)} / {_size(total)}")
            elif done:
                parts.append(_size(done))
            speed = data.get("speed")
            if speed:
                parts.append(f"{_size(speed)}/s")
            eta = _clock(data.get("eta"))
            if eta:
                parts.append(f"ETA {eta}")
            # yt-dlp reports each stream (video, then audio) separately; keep the
            # bar moving forward instead of jumping back to 1% for the audio pass.
            self._peak = max(self._peak, max(1, min(99, percent)))
            self.on_progress(self._peak, " · ".join(parts))
        elif status == "finished":
            self._peak = 99
            self.on_progress(99, "Merging audio and video…")

    def _post_hook(self, data: dict) -> None:
        if self.cancel.is_set():
            raise InterruptedError("cancelled")
        if data.get("status") == "finished":
            self.on_progress(99, "Finishing up…")

    # ------------------------------------------------------------------
    def _cache_file(self, info: dict) -> str | None:
        folder = self._cache_folder(info)
        if not folder or not os.path.isdir(folder):
            return None
        for name in os.listdir(folder):
            if os.path.splitext(name)[1].lower() not in MEDIA_EXTENSIONS:
                continue
            path = os.path.join(folder, name)
            try:
                # yt-dlp only writes the final extension after a complete download,
                # so any real media file here is safe to reuse.
                if os.path.isfile(path) and os.path.getsize(path) > 1024:
                    return path
            except OSError:
                continue
        return None

    def _cache_folder(self, info: dict) -> str:
        extractor = str(info.get("extractor_key") or info.get("extractor") or "media")
        video_id = str(info.get("id") or "")
        if not video_id:
            return ""
        return os.path.join(self.cache_dir, extractor, video_id)

    def _resolve_path(self, ydl, info: dict) -> str | None:
        candidates: list[str] = []
        for item in info.get("requested_downloads") or []:
            for key in ("filepath", "_filename"):
                if item.get(key):
                    candidates.append(item[key])
        for key in ("filepath", "_filename"):
            if info.get(key):
                candidates.append(info[key])
        try:
            candidates.append(ydl.prepare_filename(info))
        except Exception:
            pass
        for candidate in candidates:
            if candidate and os.path.isfile(candidate):
                return candidate
        # Post-processing can change the extension; fall back to the cache folder.
        folder = self._cache_folder(info)
        if folder and os.path.isdir(folder):
            files = [
                os.path.join(folder, name)
                for name in os.listdir(folder)
                if os.path.splitext(name)[1].lower() in MEDIA_EXTENSIONS
            ]
            files = [path for path in files if os.path.isfile(path)]
            if files:
                return max(files, key=os.path.getsize)
        return None

    def _result(self, info: dict, path: str, url: str) -> dict:
        return {
            "path": path,
            "title": info.get("title") or os.path.splitext(os.path.basename(path))[0],
            "id": info.get("id") or "",
            "webpage_url": info.get("webpage_url") or url,
            "duration": info.get("duration") or 0,
        }


def _entry_from_info(info: dict) -> dict:
    """Turn a (possibly flat) yt-dlp entry into a queue-friendly dict."""
    page = str(info.get("webpage_url") or "")
    raw = str(info.get("url") or "")
    video_id = str(info.get("id") or "")
    if page.startswith("http"):
        url = page
    elif raw.startswith("http"):
        url = raw
    elif video_id:
        url = f"https://www.youtube.com/watch?v={video_id}"
    else:
        url = ""
    return {
        "url": url,
        "title": info.get("title") or video_id,
        "id": video_id,
        "duration": info.get("duration") or 0,
    }


def list_entries(
    url: str,
    limit: int = 10,
    cookies_file: str = "",
) -> dict:
    """List the videos inside a YouTube playlist or channel without downloading."""
    try:
        import yt_dlp
    except Exception as exc:  # pragma: no cover - depends on install
        raise DownloadError(
            "yt-dlp is not installed. Run: py -m pip install yt-dlp", "missing_ytdlp"
        ) from exc

    if not is_collection_url(url):
        raise DownloadError(
            "Playlists and channels are only supported for YouTube. "
            "Add Kick videos one by one.",
            "unsupported",
        )

    limit = max(1, min(50, int(limit or 10)))
    options: dict = {
        "extract_flat": "in_playlist",
        "skip_download": True,
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "playlistend": limit,
        "noplaylist": False,
        "ignoreerrors": True,
        "socket_timeout": 20,
        "windowsfilenames": True,
    }
    if cookies_file and os.path.isfile(cookies_file):
        options["cookiefile"] = cookies_file

    try:
        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=False)
    except DownloadError:
        raise
    except Exception as exc:
        message, code = _friendly(str(exc))
        raise DownloadError(message, code) from exc

    if not info:
        raise DownloadError("Could not read this playlist or channel.", "download_failed")

    if info.get("_type") != "playlist":
        entry = _entry_from_info(info)
        entries = [entry] if entry["url"] else []
        return {
            "title": info.get("title") or "",
            "entries": entries,
            "count": len(entries),
            "playlist_count": len(entries),
            "truncated": False,
        }

    raw_entries = [item for item in (info.get("entries") or []) if item]
    entries: list[dict] = []
    seen: set[str] = set()
    for raw in raw_entries:
        live = str(raw.get("live_status") or "").lower()
        if raw.get("is_live") or live in ("is_live", "is_upcoming"):
            continue
        entry = _entry_from_info(raw)
        if not entry["url"] or entry["url"] in seen:
            continue
        seen.add(entry["url"])
        entries.append(entry)
        if len(entries) >= limit:
            break

    total = info.get("playlist_count") or info.get("n_entries") or len(raw_entries)
    try:
        total = int(total)
    except (TypeError, ValueError):
        total = len(raw_entries)
    return {
        "title": info.get("title") or "",
        "entries": entries,
        "count": len(entries),
        "playlist_count": total,
        "truncated": len(entries) < total,
    }
