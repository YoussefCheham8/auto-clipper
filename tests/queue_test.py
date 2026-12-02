"""Batch queue model + unattended pipeline test (no network)."""
import os
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import auto_clipper.api as api_module  # noqa: E402
from auto_clipper.api import Api  # noqa: E402
from auto_clipper.downloader import DownloadError  # noqa: E402
from auto_clipper.queue import (  # noqa: E402
    DONE,
    ERROR,
    new_item,
    summarize,
    unique_output_dir,
)


class TestApi(Api):
    """Api bound to a throwaway settings file so tests never touch real prefs."""

    def __init__(self, settings_path: str) -> None:
        self._settings_path = settings_path
        super().__init__()

    def _settings_file(self) -> str:
        return self._settings_path


class FakeDownloader:
    """Pretend every URL maps to the local sample video (or fails on 'bad')."""

    source = ""
    calls: list[str] = []

    def __init__(self, **kwargs) -> None:
        self.on_progress = kwargs.get("on_progress")

    def download(self, url: str) -> dict:
        FakeDownloader.calls.append(url)
        if "bad" in url:
            raise DownloadError("This video is private.", "private")
        if self.on_progress:
            self.on_progress(40, "Downloading video…")
            self.on_progress(100, "Downloading video…")
        video_id = url.rstrip("/").rsplit("/", 1)[-1]
        return {
            "path": FakeDownloader.source,
            "title": f"Fake video {video_id}",
            "id": video_id,
            "webpage_url": url,
            "duration": 12,
        }


def wait_queue(api: Api, timeout: int = 180) -> dict:
    end = time.time() + timeout
    while time.time() < end:
        state = api.get_state()
        if not state["queue_running"]:
            return state
        time.sleep(0.1)
    raise TimeoutError("queue did not finish")


def main() -> None:
    with tempfile.TemporaryDirectory() as folder:
        # --- pure model helpers ---
        base = os.path.join(folder, "clips")
        os.makedirs(base)
        first = unique_output_dir(base, "My: video?", "abc")
        assert os.path.basename(first) == "My_ video"
        os.makedirs(first)
        second = unique_output_dir(base, "My: video?", "abc")
        assert second != first and os.path.isdir(os.path.dirname(second))
        item = new_item("https://youtu.be/abc", title="T", video_id="abc")
        assert item.status == "pending" and item.as_dict()["title"] == "T"
        assert summarize([item])["pending"] == 1
        assert summarize([item])["total"] == 1

        # --- validation / duplicate handling (no network for single videos) ---
        api = TestApi(os.path.join(folder, "settings.json"))
        api.update_settings({"output_dir": base})
        rejected = api.add_to_queue("https://example.com/watch?v=1")
        assert not rejected["ok"] and rejected["code"] == "unsupported"
        added = api.add_to_queue("https://youtu.be/abc123\nhttps://youtu.be/abc123")
        assert added["ok"] and added["added"] == 1 and added["skipped"] == 1
        assert api.remove_queue_item(added["queue"][0]["id"])["ok"]
        assert api.expand_playlist("https://youtu.be/abc123")["code"] == "not_playlist"

        # --- run the fake pipeline ---
        source = os.path.join(folder, "sample.mp4")
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-f", "lavfi", "-i", "testsrc2=size=320x240:rate=15:duration=12",
                "-f", "lavfi", "-i", "sine=frequency=440:duration=12",
                "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac",
                "-shortest", source,
            ],
            check=True,
        )
        FakeDownloader.source = source
        FakeDownloader.calls = []
        original = api_module.MediaDownloader
        api_module.MediaDownloader = FakeDownloader
        try:
            api.update_settings(
                {
                    "clip_length": 3,
                    "max_clips": 1,
                    "sensitivity": 60,
                    "accurate": True,
                    "auto_export": True,
                    "layout": "original",
                }
            )
            for name in ("good1", "good2", "good3"):
                api._queue.append(new_item(f"https://youtu.be/{name}"))
            assert api.start_queue()["ok"]
            state = wait_queue(api)
            summary = state["queue_summary"]
            print("queue summary:", summary)
            assert summary["done"] == 3 and summary["failed"] == 0
            done = [entry for entry in state["queue"] if entry["status"] == DONE]
            folders = {entry["output_dir"] for entry in done}
            assert len(folders) == 3
            for entry in done:
                assert entry["clips"] >= 1
                assert os.path.isdir(entry["output_dir"])
                clips = [n for n in os.listdir(entry["output_dir"]) if n.endswith(".mp4")]
                assert clips, entry["output_dir"]
                assert os.path.isfile(os.path.join(entry["output_dir"], "highlights.txt"))

            # One broken link must not stop the rest.
            api._queue.append(new_item("https://youtu.be/bad1"))
            api._queue.append(new_item("https://youtu.be/good4"))
            assert api.start_queue()["ok"]
            state = wait_queue(api)
            summary = state["queue_summary"]
            print("queue summary after error:", summary)
            assert summary["done"] == 4 and summary["failed"] == 1
            failed = [entry for entry in state["queue"] if entry["status"] == ERROR]
            assert len(failed) == 1 and failed[0]["error_code"] == "private"
            assert failed[0]["clips"] == 0
        finally:
            api_module.MediaDownloader = original

    print("QUEUE TEST PASSED")


if __name__ == "__main__":
    main()
