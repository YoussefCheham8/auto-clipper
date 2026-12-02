from __future__ import annotations

"""Small, UI-friendly model for the batch queue."""

import os
import re
import uuid
from dataclasses import dataclass, field

PENDING = "pending"
DOWNLOADING = "downloading"
ANALYZING = "analyzing"
EXPORTING = "exporting"
DONE = "done"
ERROR = "error"
CANCELLED = "cancelled"

ACTIVE_STATUSES = {DOWNLOADING, ANALYZING, EXPORTING}
FINISHED_STATUSES = {DONE, ERROR, CANCELLED}


@dataclass
class QueueItem:
    id: str
    url: str
    title: str = ""
    status: str = PENDING
    progress: int = 0
    message: str = ""
    error: str = ""
    error_code: str = ""
    output_dir: str = ""
    clips: int = 0
    video_id: str = ""

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "url": self.url,
            "title": self.title,
            "status": self.status,
            "progress": int(self.progress),
            "message": self.message,
            "error": self.error,
            "error_code": self.error_code,
            "output_dir": self.output_dir,
            "clips": int(self.clips),
            "video_id": self.video_id,
        }

    @property
    def active(self) -> bool:
        return self.status in ACTIVE_STATUSES

    @property
    def finished(self) -> bool:
        return self.status in FINISHED_STATUSES


def new_item(url: str, title: str = "", video_id: str = "") -> QueueItem:
    return QueueItem(
        id=uuid.uuid4().hex[:10],
        url=url,
        title=title or "",
        video_id=video_id or "",
    )


def next_pending(items: list[QueueItem]) -> QueueItem | None:
    return next((item for item in items if item.status == PENDING), None)


def summarize(items: list[QueueItem]) -> dict:
    done = sum(1 for item in items if item.status == DONE)
    failed = sum(1 for item in items if item.status == ERROR)
    cancelled = sum(1 for item in items if item.status == CANCELLED)
    pending = sum(1 for item in items if item.status == PENDING)
    active = sum(1 for item in items if item.active)
    return {
        "total": len(items),
        "done": done,
        "failed": failed,
        "cancelled": cancelled,
        "pending": pending,
        "active": active,
        "clips": sum(item.clips for item in items),
    }


def _stem(title: str, video_id: str) -> str:
    clean = re.sub(r"[^\w\-. ]+", "_", title or "").strip(" ._-")
    clean = re.sub(r"\s+", " ", clean)[:70].strip(" ._-")
    if not clean:
        clean = (video_id or "video").strip()
    return clean or "video"


def unique_output_dir(base: str, title: str, video_id: str = "") -> str:
    """Return a per-video subfolder that does not collide with an existing one."""
    base = base or "."
    stem = _stem(title, video_id)
    candidate = os.path.join(base, stem)
    if not os.path.exists(candidate):
        return candidate
    suffix = (video_id or "").strip() or "2"
    numbered = os.path.join(base, f"{stem} [{suffix}]")
    if not os.path.exists(numbered):
        return numbered
    for index in range(2, 1000):
        numbered = os.path.join(base, f"{stem} [{suffix}-{index}]")
        if not os.path.exists(numbered):
            return numbered
    return candidate
