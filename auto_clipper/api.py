from __future__ import annotations

import json
import logging
import os
import shutil
import threading
from typing import Any

from .analyzer import HighlightAnalyzer
from .dialogs import ALL_FILTER, COOKIES_FILTER, browse_file, browse_folder
from .downloader import (
    DownloadError,
    MediaDownloader,
    is_collection_url,
    is_kick_channel_url,
    list_entries,
    normalize_url,
    ytdlp_info,
)
from .exporter import ClipExporter
from .ffmpeg import FFMpeg, FFMpegError
from .queue import (
    ANALYZING,
    CANCELLED,
    DONE,
    DOWNLOADING,
    ERROR,
    EXPORTING,
    PENDING,
    QueueItem,
    new_item,
    next_pending,
    summarize,
    unique_output_dir,
)
from .utils import file_info, is_video_file

log = logging.getLogger("autoclipper")

DEFAULTS: dict[str, Any] = {
    "clip_length": 20,
    "max_clips": 5,
    "sensitivity": 65,
    "accurate": True,
    "output_dir": "",
    "ffmpeg_path": "",
    "theme": "aurora",
    "language": "en",
    "max_height": 1080,
    "cookies_file": "",
    "downloads_dir": "",
    "layout": "original",
    "playlist_limit": 10,
    "auto_export": True,
}

THEMES = {"aurora", "midnight", "sunset", "forest", "daylight"}
LANGUAGES = {"en", "ar", "fr", "ru"}
LAYOUTS = {"original", "vertical"}


class Api:
    """Python side of the pywebview JavaScript bridge."""

    def __init__(self) -> None:
        self.ffmpeg = FFMpeg()
        self._window = None
        self._lock = threading.RLock()
        self._worker: threading.Thread | None = None
        self._queue: list[QueueItem] = []
        self._queue_running = False
        self._queue_stop = threading.Event()
        self.settings = dict(DEFAULTS)
        self.settings.update(self._read_settings())
        if self.settings.get("ffmpeg_path"):
            self.ffmpeg.set_paths(self.settings["ffmpeg_path"])
        self.state: dict[str, Any] = {
            "status": "idle",
            "progress": 0,
            "stage": "",
            "message": "",
            "error": "",
            "error_code": "",
            "source": None,
            "moments": [],
            "exported": [],
            "settings": dict(self.settings),
            "ffmpeg": self._health(),
            "queue": [],
            "queue_running": False,
            "queue_summary": summarize([]),
            "queue_message": "",
        }

    # ------------------------------------------------------------------
    # Window / settings
    # ------------------------------------------------------------------
    def attach_window(self, window) -> None:
        self._window = window
        window.events.loaded += self._on_loaded

    def _on_loaded(self) -> None:
        try:
            from webview.dom import DOMEventHandler

            body = self._window.dom.get_element("body")
            if body is not None:
                body.on("dragover", DOMEventHandler(lambda event: None, prevent_default=True))
                body.on("drop", DOMEventHandler(lambda event: None, prevent_default=True))

            zone = self._window.dom.get_element("#drop-zone")
            if zone is not None:
                zone.on("drop", DOMEventHandler(self._handle_drop, prevent_default=True))
        except Exception:
            log.exception("Could not install drag and drop handlers")

    def _handle_drop(self, event: dict) -> None:
        try:
            files = (event or {}).get("dataTransfer", {}).get("files", [])
            for item in files:
                path = item.get("pywebviewFullPath") or item.get("path")
                if path:
                    self.load_file(path)
                    break
        except Exception:
            log.exception("Drop handling failed")

    def _settings_file(self) -> str:
        root = os.environ.get("APPDATA") or os.path.expanduser("~")
        folder = os.path.join(root, "Auto-Clipper")
        os.makedirs(folder, exist_ok=True)
        return os.path.join(folder, "settings.json")

    def _read_settings(self) -> dict:
        try:
            with open(self._settings_file(), "r", encoding="utf-8") as handle:
                data = json.load(handle)
            if not isinstance(data, dict):
                return {}
            # Ignore unknown/stale keys left by older builds.
            return {key: value for key, value in data.items() if key in DEFAULTS}
        except (OSError, ValueError):
            return {}

    def _persist_settings(self) -> None:
        try:
            with open(self._settings_file(), "w", encoding="utf-8") as handle:
                json.dump(self.settings, handle, indent=2)
        except OSError:
            pass

    def _health(self) -> dict:
        info = self.ffmpeg.info()
        info["ytdlp"] = ytdlp_info()
        return info

    def update_settings(self, options: dict | None = None) -> dict:
        options = options or {}
        for key in (
            "clip_length",
            "max_clips",
            "sensitivity",
            "accurate",
            "output_dir",
            "theme",
            "language",
            "max_height",
            "cookies_file",
            "downloads_dir",
            "layout",
            "playlist_limit",
            "auto_export",
        ):
            if key not in options:
                continue
            value = options[key]
            if key == "theme" and value not in THEMES:
                continue
            if key == "language" and value not in LANGUAGES:
                continue
            if key == "layout" and value not in LAYOUTS:
                continue
            if key == "playlist_limit":
                try:
                    value = int(value)
                except (TypeError, ValueError):
                    continue
                value = min(50, max(1, value))
            if key == "auto_export":
                value = bool(value)
            if key == "max_height":
                try:
                    value = int(value)
                except (TypeError, ValueError):
                    continue
                value = 0 if value <= 0 else min(2160, max(240, value))
            if key in ("output_dir", "cookies_file", "downloads_dir"):
                value = str(value or "")
            self.settings[key] = value
        with self._lock:
            self.state["settings"] = dict(self.settings)
        self._persist_settings()
        return {"ok": True, "settings": dict(self.settings)}

    def set_ffmpeg_path(self, path: str) -> dict:
        info = self.ffmpeg.set_paths(path)
        self.settings["ffmpeg_path"] = self.ffmpeg.ffmpeg_path or ""
        health = dict(info)
        health["ytdlp"] = ytdlp_info()
        with self._lock:
            self.state["ffmpeg"] = health
            self.state["settings"] = dict(self.settings)
        self._persist_settings()
        return {"ok": info["available"], "ffmpeg": health}

    # ------------------------------------------------------------------
    # State
    # ------------------------------------------------------------------
    def get_state(self) -> dict:
        with self._lock:
            return dict(self.state)

    def get_health(self) -> dict:
        return self._health()

    def _set(self, **changes) -> None:
        with self._lock:
            self.state.update(changes)

    def _progress(self, value: int, stage: str) -> None:
        with self._lock:
            self.state["progress"] = int(max(0, min(100, value)))
            self.state["stage"] = stage

    def _download_progress(self, value: int, detail: str) -> None:
        with self._lock:
            self.state["status"] = "downloading"
            self.state["progress"] = int(max(0, min(100, value)))
            self.state["stage"] = "Downloading video…"
            self.state["message"] = detail

    # ------------------------------------------------------------------
    # File selection
    # ------------------------------------------------------------------
    def browse_file(self) -> dict:
        if not self._window:
            return {"ok": False, "error": "Window is not ready.", "code": "window"}
        path = browse_file(self._window)
        if not path:
            return {"ok": False, "cancelled": True}
        return self.load_file(path)

    def browse_output_folder(self) -> dict:
        if not self._window:
            return {"ok": False, "error": "Window is not ready.", "code": "window"}
        path = browse_folder(self._window)
        if not path:
            return {"ok": False, "cancelled": True}
        return self.update_settings({"output_dir": path})

    def browse_cookies_file(self) -> dict:
        if not self._window:
            return {"ok": False, "error": "Window is not ready.", "code": "window"}
        path = browse_file(self._window, (COOKIES_FILTER, ALL_FILTER))
        if not path:
            return {"ok": False, "cancelled": True}
        result = self.update_settings({"cookies_file": path})
        result["cookies_file"] = path
        return result

    def load_file(self, path: str) -> dict:
        try:
            path = os.path.abspath(str(path).strip().strip('"'))
            if not os.path.isfile(path):
                return {"ok": False, "error": "That file does not exist.", "code": "missing_file"}
            if not is_video_file(path):
                return {
                    "ok": False,
                    "error": "Unsupported file type. Choose a video or audio file.",
                    "code": "unsupported_file",
                }
            if not self.ffmpeg.available:
                self.ffmpeg.set_paths(self.settings.get("ffmpeg_path", ""))
            if not self.ffmpeg.available:
                return {
                    "ok": False,
                    "error": "FFmpeg is missing. Install FFmpeg or set its path in Settings.",
                    "code": "ffmpeg_missing",
                }
            return self._activate_source(path, origin="file")
        except FFMpegError as exc:
            return {"ok": False, "error": str(exc), "code": "media"}
        except Exception as exc:
            log.exception("load_file failed")
            return {"ok": False, "error": str(exc), "code": "media"}

    def _activate_source(
        self, path: str, origin: str = "file", url: str = "", title: str = ""
    ) -> dict:
        try:
            meta = self.ffmpeg.probe(path)
            if meta["duration"] <= 0:
                return {
                    "ok": False,
                    "error": "This file has no readable media stream.",
                    "code": "media",
                }
            source = file_info(path)
            source.update(meta)
            source["origin"] = origin
            source["url"] = url
            source["title"] = title or os.path.splitext(source["name"])[0]
            if title:
                source["name"] = title
            self._set(
                source=source,
                moments=[],
                exported=[],
                status="idle",
                progress=0,
                stage="",
                message="Ready to analyse",
                error="",
                error_code="",
            )
            if not self.settings.get("output_dir"):
                if origin == "url":
                    folder = os.path.join(
                        os.path.expanduser("~"), "Videos", "AutoClipper_Clips"
                    )
                else:
                    folder = os.path.join(os.path.dirname(path), "AutoClipper_Clips")
                self.update_settings({"output_dir": folder})
            return {"ok": True, "source": source}
        except FFMpegError as exc:
            return {"ok": False, "error": str(exc), "code": "media"}
        except Exception as exc:
            log.exception("_activate_source failed")
            return {"ok": False, "error": str(exc), "code": "media"}

    # ------------------------------------------------------------------
    # Link downloads
    # ------------------------------------------------------------------
    def _downloads_dir(self) -> str:
        configured = str(self.settings.get("downloads_dir") or "")
        if configured:
            return configured
        root = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        return os.path.join(root, "Auto-Clipper", "downloads")

    def load_url(self, url: str) -> dict:
        with self._lock:
            if self._worker and self._worker.is_alive():
                return {"ok": False, "error": "A task is already running.", "code": "busy"}
        if not ytdlp_info()["available"]:
            return {
                "ok": False,
                "error": "yt-dlp is not installed. Run: py -m pip install yt-dlp",
                "code": "missing_ytdlp",
            }
        if not self.ffmpeg.available:
            self.ffmpeg.set_paths(self.settings.get("ffmpeg_path", ""))
        if not self.ffmpeg.available:
            return {
                "ok": False,
                "error": "FFmpeg is missing. Install FFmpeg or set its path in Settings.",
                "code": "ffmpeg_missing",
            }
        try:
            link = normalize_url(url)
        except DownloadError as exc:
            return {"ok": False, "error": str(exc), "code": exc.code}

        self.ffmpeg.reset_cancel()
        self._set(
            status="downloading",
            progress=0,
            stage="Checking link…",
            message="",
            error="",
            error_code="",
            source=None,
            moments=[],
            exported=[],
        )
        self._worker = threading.Thread(target=self._download_worker, args=(link,), daemon=True)
        self._worker.start()
        return {"ok": True}

    def _download_worker(self, url: str) -> None:
        try:
            downloader = MediaDownloader(
                ffmpeg=self.ffmpeg,
                cancel=self.ffmpeg._cancelled,
                on_progress=self._download_progress,
                cache_dir=self._downloads_dir(),
                max_height=int(self.settings.get("max_height") or 1080),
                cookies_file=str(self.settings.get("cookies_file") or ""),
            )
            info = downloader.download(url)
            result = self._activate_source(
                info["path"],
                origin="url",
                url=info.get("webpage_url") or url,
                title=info.get("title") or "",
            )
            if not result.get("ok"):
                self._set(
                    status="error",
                    error=result.get("error", "The download could not be opened."),
                    error_code=result.get("code", "media"),
                    stage="",
                    message="Download failed",
                )
                return
            self._set(progress=0, stage="", message="Ready to analyse", error="", error_code="")
        except InterruptedError:
            self._set(
                status="idle",
                progress=0,
                stage="",
                message="Download cancelled",
                error="",
                error_code="",
            )
        except DownloadError as exc:
            self._set(
                status="error",
                error=str(exc),
                error_code=exc.code,
                stage="",
                message="Download failed",
            )
        except Exception as exc:
            log.exception("download failed")
            self._set(
                status="error",
                error=str(exc),
                error_code="download_failed",
                stage="",
                message="Download failed",
            )
        finally:
            self._worker = None

    def clear_downloads(self) -> dict:
        with self._lock:
            if self._worker and self._worker.is_alive():
                return {"ok": False, "error": "A task is already running.", "code": "busy"}
            source = self.state.get("source")
        folder = self._downloads_dir()
        try:
            shutil.rmtree(folder, ignore_errors=True)
            os.makedirs(folder, exist_ok=True)
            # If the loaded video came from the cache, it no longer exists.
            if source and self._is_inside(source.get("path", ""), folder):
                self._set(
                    status="idle",
                    progress=0,
                    stage="",
                    message="",
                    error="",
                    error_code="",
                    source=None,
                    moments=[],
                    exported=[],
                )
            return {"ok": True}
        except OSError as exc:
            return {"ok": False, "error": str(exc), "code": "download_failed"}

    @staticmethod
    def _is_inside(path: str, folder: str) -> bool:
        if not path or not folder:
            return False
        try:
            return os.path.commonpath(
                [os.path.abspath(path), os.path.abspath(folder)]
            ) == os.path.abspath(folder)
        except ValueError:
            return False

    # ------------------------------------------------------------------
    # Batch queue
    # ------------------------------------------------------------------
    def _publish_queue(self, message: str | None = None) -> None:
        with self._lock:
            self.state["queue"] = [item.as_dict() for item in self._queue]
            self.state["queue_running"] = bool(self._queue_running)
            self.state["queue_summary"] = summarize(self._queue)
            if message is not None:
                self.state["queue_message"] = message

    def _queue_item(self, item_id: str) -> QueueItem | None:
        with self._lock:
            return next(
                (item for item in self._queue if item.id == str(item_id)), None
            )

    def expand_playlist(self, url: str, limit: int | None = None) -> dict:
        """Read a YouTube playlist/channel without downloading anything."""
        try:
            link = normalize_url(url, allow_playlist=True)
        except DownloadError as exc:
            return {"ok": False, "error": str(exc), "code": exc.code}
        if not is_collection_url(link):
            return {
                "ok": False,
                "error": "That link is a single video. Add it directly instead.",
                "code": "not_playlist",
            }
        cap = int(limit or self.settings.get("playlist_limit") or 10)
        try:
            listing = list_entries(
                link,
                limit=cap,
                cookies_file=str(self.settings.get("cookies_file") or ""),
            )
        except DownloadError as exc:
            return {"ok": False, "error": str(exc), "code": exc.code}
        result = {"ok": True}
        result.update(listing)
        return result

    def add_to_queue(self, urls, options: dict | None = None) -> dict:
        """Add one or more links (including playlists) to the batch queue."""
        self.update_settings(options or {})
        with self._lock:
            if self._worker and self._worker.is_alive():
                return {"ok": False, "error": "A task is already running.", "code": "busy"}
        text = urls if isinstance(urls, str) else "\n".join(str(item) for item in (urls or []))
        lines = [line.strip().strip("<>\"'") for line in text.replace("\r", "\n").split("\n")]
        lines = [line for line in lines if line]
        if not lines:
            return {"ok": False, "error": "Paste at least one link.", "code": "bad_url"}

        with self._lock:
            existing = {item.url for item in self._queue if not item.finished}
        added = 0
        skipped = 0
        expanded: list[dict] = []
        errors: list[dict] = []
        cookies = str(self.settings.get("cookies_file") or "")
        cap = int(self.settings.get("playlist_limit") or 10)

        for line in lines:
            try:
                link = normalize_url(line, allow_playlist=True)
            except DownloadError as exc:
                errors.append({"url": line, "error": str(exc), "code": exc.code})
                continue
            if is_kick_channel_url(link):
                errors.append(
                    {
                        "url": line,
                        "error": "Kick channels are not supported. Paste Kick VODs one by one.",
                        "code": "unsupported",
                    }
                )
                continue
            if is_collection_url(link):
                try:
                    listing = list_entries(link, limit=cap, cookies_file=cookies)
                except DownloadError as exc:
                    errors.append({"url": link, "error": str(exc), "code": exc.code})
                    continue
                if not listing["entries"]:
                    errors.append(
                        {
                            "url": link,
                            "error": "No downloadable videos were found in this playlist or channel.",
                            "code": "empty_collection",
                        }
                    )
                    continue
                expanded.append(
                    {
                        "url": link,
                        "title": listing.get("title") or "",
                        "count": listing["count"],
                        "total": listing.get("playlist_count") or listing["count"],
                    }
                )
                sources = listing["entries"]
            else:
                sources = [{"url": link, "title": "", "id": ""}]

            for entry in sources:
                entry_url = entry.get("url") or link
                if entry_url in existing:
                    skipped += 1
                    continue
                self._queue.append(
                    new_item(
                        entry_url,
                        title=entry.get("title") or "",
                        video_id=entry.get("id") or "",
                    )
                )
                existing.add(entry_url)
                added += 1

        if added:
            self._publish_queue(f"Added {added} video{'s' if added != 1 else ''} to the queue")
        else:
            self._publish_queue("Nothing new was added")
        result = {
            "ok": added > 0,
            "added": added,
            "skipped": skipped,
            "expanded": expanded,
            "errors": errors,
            "queue": [item.as_dict() for item in self._queue],
        }
        if not added:
            first = errors[0] if errors else None
            result["error"] = (
                first["error"] if first else "Those links are already queued."
            )
            result["code"] = first["code"] if first else "duplicate"
        return result

    def remove_queue_item(self, item_id: str) -> dict:
        with self._lock:
            item = next(
                (entry for entry in self._queue if entry.id == str(item_id)), None
            )
            if item is None:
                return {"ok": False, "error": "That queue item is gone.", "code": "missing_item"}
            if item.active:
                return {
                    "ok": False,
                    "error": "This video is running. Stop the queue first.",
                    "code": "busy",
                }
            self._queue.remove(item)
        self._publish_queue()
        return {"ok": True}

    def clear_queue(self) -> dict:
        with self._lock:
            self._queue = [item for item in self._queue if not item.finished]
        self._publish_queue()
        return {"ok": True}

    def start_queue(self) -> dict:
        with self._lock:
            if self._worker and self._worker.is_alive():
                return {"ok": False, "error": "A task is already running.", "code": "busy"}
            if not any(item.status == PENDING for item in self._queue):
                return {
                    "ok": False,
                    "error": "Add videos to the queue first.",
                    "code": "empty_queue",
                }
            self._queue_stop.clear()
            self._queue_running = True
        self.ffmpeg.reset_cancel()
        self._set(
            status="downloading",
            progress=0,
            stage="Starting queue…",
            message="",
            error="",
            error_code="",
        )
        self._publish_queue("Queue started")
        self._worker = threading.Thread(target=self._queue_worker, daemon=True)
        self._worker.start()
        return {"ok": True}

    def stop_queue(self) -> dict:
        with self._lock:
            if not self._queue_running:
                return {
                    "ok": False,
                    "error": "The queue is not running.",
                    "code": "not_running",
                }
            self._queue_stop.set()
        self.ffmpeg.cancel()
        self._set(stage="Stopping queue…")
        return {"ok": True}

    def _queue_progress(self, item: QueueItem, value: int, stage: str) -> None:
        item.progress = int(max(0, min(100, value)))
        item.message = stage
        self._progress(item.progress, stage)
        self._publish_queue()

    def _process_queue_item(self, item: QueueItem) -> None:
        if self._queue_stop.is_set():
            raise InterruptedError("cancelled")
        item.status = DOWNLOADING
        item.progress = 0
        item.message = "Downloading…"
        item.error = ""
        item.error_code = ""
        self._set(
            status="downloading",
            progress=0,
            stage="Downloading video…",
            message=item.title or item.url,
            error="",
            error_code="",
        )
        self._publish_queue()

        try:
            downloader = MediaDownloader(
                ffmpeg=self.ffmpeg,
                cancel=self.ffmpeg._cancelled,
                on_progress=lambda value, detail: self._queue_progress(item, value, detail),
                cache_dir=self._downloads_dir(),
                max_height=int(self.settings.get("max_height") or 1080),
                cookies_file=str(self.settings.get("cookies_file") or ""),
            )
            info = downloader.download(item.url)
            item.video_id = info.get("id") or item.video_id
            if not item.title:
                item.title = info.get("title") or ""
            result = self._activate_source(
                info["path"],
                origin="url",
                url=info.get("webpage_url") or item.url,
                title=item.title,
            )
            if not result.get("ok"):
                raise DownloadError(
                    result.get("error") or "The download could not be opened.",
                    result.get("code") or "media",
                )
            source = result["source"]
            item.title = item.title or source.get("name") or item.url
            if self._queue_stop.is_set():
                raise InterruptedError("cancelled")

            item.status = ANALYZING
            item.progress = 0
            item.message = "Finding highlights…"
            self._set(
                status="analyzing",
                progress=0,
                stage="Starting…",
                message=f"{item.title}: finding highlights",
                error="",
                error_code="",
                moments=[],
                exported=[],
            )
            self._publish_queue()
            analyzer = HighlightAnalyzer(
                self.ffmpeg,
                self.ffmpeg._cancelled,
                lambda value, stage: self._queue_progress(item, value, stage),
            )
            moments = analyzer.analyze(
                source=source["path"],
                duration=float(source["duration"]),
                has_audio=bool(source.get("has_audio")),
                clip_length=float(self.settings["clip_length"]),
                max_clips=int(self.settings["max_clips"]),
                sensitivity=float(self.settings["sensitivity"]) / 100.0,
            )
            self._set(
                status="ready",
                progress=100,
                stage="Complete",
                message=f"{item.title}: found {len(moments)} moments",
                moments=[moment.as_dict() for moment in moments],
                exported=[],
            )
            if self._queue_stop.is_set():
                raise InterruptedError("cancelled")

            if not self.settings.get("auto_export", True):
                item.status = DONE
                item.progress = 100
                item.clips = 0
                item.message = f"{len(moments)} moments analyzed"
                self._publish_queue()
                return

            item.status = EXPORTING
            item.progress = 0
            item.message = "Exporting clips…"
            self._set(
                status="exporting",
                progress=0,
                stage="Preparing…",
                message=f"{item.title}: exporting clips",
                error="",
                error_code="",
            )
            self._publish_queue()
            base = self.settings.get("output_dir") or os.path.join(
                os.path.expanduser("~"), "Videos", "AutoClipper_Clips"
            )
            item.output_dir = unique_output_dir(base, item.title, item.video_id)
            os.makedirs(item.output_dir, exist_ok=True)
            exporter = ClipExporter(
                self.ffmpeg,
                self.ffmpeg._cancelled,
                lambda value, stage: self._queue_progress(item, value, stage),
            )
            exported = exporter.export_all(
                source["path"],
                moments,
                item.output_dir,
                accurate=bool(self.settings.get("accurate")),
                layout=str(self.settings.get("layout") or "original"),
                source_size=(int(source.get("width") or 0), int(source.get("height") or 0)),
            )
            item.clips = len(exported)
            item.status = DONE
            item.progress = 100
            item.message = f"{len(exported)} clips saved"
            self._set(
                status="done",
                progress=100,
                stage="Complete",
                message=f"{item.title}: {len(exported)} clips saved",
                exported=exported,
            )
            self._publish_queue()
        except InterruptedError:
            item.status = CANCELLED
            item.progress = 0
            item.message = "Stopped"
            self._set(status="idle", progress=0, stage="", message="Queue stopped")
            self._publish_queue()
            raise
        except DownloadError as exc:
            item.status = ERROR
            item.error = str(exc)
            item.error_code = exc.code
            item.message = "Download failed"
            self._set(
                status="idle",
                progress=0,
                stage="",
                message=f"{item.title or item.url}: {exc}",
            )
            self._publish_queue()
        except Exception as exc:
            log.exception("queue item failed")
            failed_stage = item.status
            item.status = ERROR
            item.error = str(exc)
            item.error_code = "export_failed" if failed_stage == EXPORTING else "media"
            item.message = "Failed"
            self._set(
                status="idle",
                progress=0,
                stage="",
                message=f"{item.title or item.url}: {exc}",
            )
            self._publish_queue()

    def _queue_worker(self) -> None:
        try:
            while not self._queue_stop.is_set():
                with self._lock:
                    item = next_pending(self._queue)
                if item is None:
                    break
                self._process_queue_item(item)
        except InterruptedError:
            pass
        except Exception:
            log.exception("queue failed")
        finally:
            with self._lock:
                self._queue_running = False
                self._worker = None
                pending = any(entry.status == PENDING for entry in self._queue)
            summary = summarize(self._queue)
            stopped = self._queue_stop.is_set() and (
                pending or summary["cancelled"] > 0
            )
            if stopped:
                self._set(status="idle", progress=0, stage="", message="Queue stopped")
                message = "Queue stopped"
            elif summary["failed"] and not summary["done"]:
                self._set(
                    status="error",
                    progress=0,
                    stage="",
                    message="Queue finished with errors",
                )
                message = "Queue finished with errors"
            else:
                message = (
                    f"Queue finished — {summary['done']} done, "
                    f"{summary['failed']} failed"
                )
                self._set(progress=100, stage="Complete", message=message)
            self._publish_queue(message)

    # ------------------------------------------------------------------
    # Analysis
    # ------------------------------------------------------------------
    def analyze(self, options: dict | None = None) -> dict:
        with self._lock:
            if self._worker and self._worker.is_alive():
                return {"ok": False, "error": "A task is already running.", "code": "busy"}
            source = self.state["source"]
        if not source:
            return {"ok": False, "error": "Choose a video first.", "code": "no_source"}
        self.update_settings(options)
        self.ffmpeg.reset_cancel()
        self._set(
            status="analyzing", progress=0, stage="Starting…",
            message="Finding your best moments", error="", error_code="", moments=[], exported=[],
        )
        self._worker = threading.Thread(
            target=self._analyze_worker, args=(dict(source),), daemon=True
        )
        self._worker.start()
        return {"ok": True}

    def _analyze_worker(self, source: dict) -> None:
        try:
            analyzer = HighlightAnalyzer(
                self.ffmpeg, self.ffmpeg._cancelled, self._progress
            )
            moments = analyzer.analyze(
                source=source["path"],
                duration=float(source["duration"]),
                has_audio=bool(source.get("has_audio")),
                clip_length=float(self.settings["clip_length"]),
                max_clips=int(self.settings["max_clips"]),
                sensitivity=float(self.settings["sensitivity"]) / 100.0,
            )
            self._set(
                status="ready",
                progress=100,
                stage="Complete",
                message=f"Found {len(moments)} highlight moments",
                moments=[moment.as_dict() for moment in moments],
                exported=[],
            )
        except InterruptedError:
            self._set(status="idle", progress=0, stage="", message="Analysis cancelled")
        except Exception as exc:
            log.exception("analysis failed")
            self._set(
                status="error", error=str(exc), error_code="media",
                stage="", message="Analysis failed",
            )
        finally:
            self._worker = None

    # ------------------------------------------------------------------
    # Export
    # ------------------------------------------------------------------
    def export_clips(self, options: dict | None = None) -> dict:
        with self._lock:
            if self._worker and self._worker.is_alive():
                return {"ok": False, "error": "A task is already running.", "code": "busy"}
            source = self.state["source"]
            stored = [dict(item) for item in self.state["moments"]]
        if not source or not stored:
            return {"ok": False, "error": "Find highlight moments first.", "code": "no_moments"}
        self.update_settings(options)
        from .analyzer import Moment

        moments = [
            Moment(
                index=int(item["index"]),
                start=float(item["start"]),
                end=float(item["end"]),
                duration=float(item["duration"]),
                score=int(item["score"]),
                reasons=list(item.get("reasons", [])),
                thumbnail=item.get("thumbnail", ""),
                focus=float(item.get("focus", 0.5)),
            )
            for item in stored
        ]
        output_dir = self.settings.get("output_dir") or os.path.join(
            os.path.dirname(source["path"]), "AutoClipper_Clips"
        )
        self.ffmpeg.reset_cancel()
        self._set(
            status="exporting", progress=0, stage="Preparing…",
            message="Exporting clips", error="", error_code="",
        )
        self._worker = threading.Thread(
            target=self._export_worker,
            args=(
                source["path"],
                moments,
                output_dir,
                str(self.settings.get("layout") or "original"),
                (int(source.get("width") or 0), int(source.get("height") or 0)),
            ),
            daemon=True,
        )
        self._worker.start()
        return {"ok": True}

    def _export_worker(
        self,
        source_path: str,
        moments,
        output_dir: str,
        layout: str = "original",
        source_size: tuple[int, int] = (0, 0),
    ) -> None:
        try:
            exporter = ClipExporter(
                self.ffmpeg, self.ffmpeg._cancelled, self._progress
            )
            exported = exporter.export_all(
                source_path,
                moments,
                output_dir,
                accurate=bool(self.settings["accurate"]),
                layout=layout,
                source_size=source_size,
            )
            self._set(
                status="done",
                progress=100,
                stage="Complete",
                message=f"{len(exported)} clips saved",
                exported=exported,
            )
        except InterruptedError:
            self._set(status="ready", progress=0, stage="", message="Export cancelled")
        except Exception as exc:
            log.exception("export failed")
            self._set(
                status="error", error=str(exc), error_code="export_failed",
                stage="", message="Export failed",
            )
        finally:
            self._worker = None

    # ------------------------------------------------------------------
    # Utility actions
    # ------------------------------------------------------------------
    def cancel(self) -> dict:
        if self._queue_running:
            return self.stop_queue()
        self.ffmpeg.cancel()
        self._set(stage="Cancelling…")
        return {"ok": True}

    def open_folder(self) -> dict:
        path = self.settings.get("output_dir") or ""
        if not path:
            return {"ok": False, "error": "No output folder selected.", "code": "no_output"}
        try:
            os.makedirs(path, exist_ok=True)
            os.startfile(path)  # type: ignore[attr-defined]
            return {"ok": True}
        except Exception as exc:
            return {"ok": False, "error": str(exc), "code": "output_failed"}

    def open_clip(self, index: int) -> dict:
        with self._lock:
            clips = list(self.state["exported"])
        match = next((item for item in clips if item["index"] == int(index)), None)
        if not match or not os.path.isfile(match["output"]):
            return {
                "ok": False,
                "error": "Export this clip before playing it.",
                "code": "not_exported",
            }
        try:
            os.startfile(match["output"])  # type: ignore[attr-defined]
            return {"ok": True}
        except Exception as exc:
            return {"ok": False, "error": str(exc), "code": "output_failed"}

    def clear(self) -> dict:
        with self._lock:
            if self._worker and self._worker.is_alive():
                return {"ok": False, "error": "Wait for the current task to finish.", "code": "busy"}
        self._set(
            status="idle", progress=0, stage="", message="",
            error="", error_code="", source=None, moments=[], exported=[],
        )
        return {"ok": True}
