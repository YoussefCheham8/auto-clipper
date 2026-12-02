"""Unit + media checks for the 9:16 vertical reframe geometry."""
import json
import os
import subprocess
import sys
import tempfile
import threading

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from auto_clipper.analyzer import Moment
from auto_clipper.exporter import ClipExporter
from auto_clipper.ffmpeg import FFMpeg
from auto_clipper.reframe import (
    build_vertical_filter,
    crop_fraction,
    crop_x_fraction,
    focus_from_columns,
)


def main() -> None:
    # 16:9 source, 9:16 target: only 31.6% of the width survives.
    assert abs(crop_fraction(1920, 1080) - 0.3164) < 0.001
    assert crop_fraction(1080, 1920) == 1.0
    assert crop_x_fraction(0.5, 1920, 1080) == 0.5
    assert crop_x_fraction(0.15, 1920, 1080) == 0.0
    assert crop_x_fraction(0.9, 1920, 1080) == 1.0

    focused = build_vertical_filter(0.3, 1920, 1080)
    assert "scale=1080:1920" in focused
    assert "crop=1080:1920" in focused
    assert "setsar=1" in focused
    centered = build_vertical_filter(0.5, 1920, 1080)
    assert "(in_w-out_w)*0.5000" in centered

    columns = [0.0, 0.0, 9.0, 0.0, 0.0, 0.0, 0.0, 0.0] * 5
    assert focus_from_columns(columns, 0, 5, 1, 8) > 0.2
    assert focus_from_columns([], 0, 5, 1, 8) == 0.5
    assert focus_from_columns([0.0] * 40, 0, 5, 1, 8) == 0.5

    with tempfile.TemporaryDirectory() as folder:
        source = os.path.join(folder, "wide.mp4")
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=15:duration=6",
                "-f", "lavfi", "-i", "sine=frequency=440:duration=6",
                "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac",
                "-shortest", source,
            ],
            check=True,
        )
        ffmpeg = FFMpeg()
        meta = ffmpeg.probe(source)
        moment = Moment(
            index=1, start=1.0, end=3.0, duration=2.0, score=80,
            reasons=["Top moment"], focus=0.75,
        )
        out = os.path.join(folder, "vertical")
        exported = ClipExporter(ffmpeg, threading.Event(), lambda p, s: None).export_all(
            source,
            [moment],
            out,
            accurate=True,
            layout="vertical",
            source_size=(meta["width"], meta["height"]),
        )
        assert len(exported) == 1
        clip = exported[0]["output"]
        assert exported[0]["layout"] == "vertical"
        probe = subprocess.run(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "stream=codec_type,width,height",
                "-show_entries", "format=duration", "-of", "json", clip,
            ],
            capture_output=True, text=True, check=True,
        )
        info = json.loads(probe.stdout)
        streams = info["streams"]
        video = next(s for s in streams if s["codec_type"] == "video")
        print("vertical clip:", video, info["format"])
        assert (video["width"], video["height"]) == (1080, 1920)
        assert any(s["codec_type"] == "audio" for s in streams)
        assert 1.5 <= float(info["format"]["duration"]) <= 2.6
        assert os.path.getsize(clip) > 1000
        manifest = os.path.join(out, "highlights.txt")
        assert os.path.isfile(manifest)
        text = open(manifest, encoding="utf-8").read()
        assert "Vertical 9:16" in text

    print("REFRAME TEST PASSED")


if __name__ == "__main__":
    main()
