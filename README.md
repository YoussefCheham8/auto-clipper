# Auto-Clipper

**Version 2.0.0** — [changelog](CHANGELOG.md)

A Windows desktop app that finds the most exciting moments in a video automatically and exports them as ready-to-share clips.

<img width="2560" height="1440" alt="C3apture" src="https://github.com/user-attachments/assets/9c65be86-11df-4da8-b306-35dbbb179259" />

<img width="1254" height="1254" alt="Emblème lion couronné anti-publicité" src="https://github.com/user-attachments/assets/03c07a77-22d0-4e92-a7ce-c2c3479125fa" />


## What it does

1. Paste a **YouTube / Kick link** in the bar at the top, drop a video, or click **Choose video**.
2. Adjust clip length, number of clips and sensitivity.
3. Click **Find best moments**. Auto-Clipper scans:
   - audio energy peaks (cheers, outbursts, loud dialogue),
   - visual motion and scene changes (action, cuts),
   - and combines them into a highlight score for every candidate window.
4. Preview the ranked moments with generated thumbnails.
5. Click **Export all clips** to save MP4 files into the output folder — or switch
   **Export layout** to **Vertical 9:16** for ready-to-post shorts.

Everything is processed locally. Nothing is uploaded anywhere. Links are downloaded
only when you paste one, with the free open-source [yt-dlp](https://github.com/yt-dlp/yt-dlp)
library — no API key, account, or paid service.

## Batch queue & playlists 🗂️

Open **Batch queue** to paste many links at once, one per line. You can mix:

- single YouTube videos and Shorts,
- YouTube **playlists**, **channels** and `@handles`,
- Kick VODs (Kick channels are not supported; add their VODs one by one).

Each playlist/channel is expanded to the first **10 videos** by default (5, 10, 25 or 50
in the queue panel). Press **Start queue** and Auto-Clipper downloads, analyses and exports
every video without further clicks:

- clips go to their own folder: `AutoClipper_Clips/<video title>/clip_….mp4`,
- a broken link is marked ❌ and the rest of the queue keeps going,
- **Stop** cancels the current video and keeps every clip already exported,
- re-adding a link is instant thanks to the download cache,
- **Clear finished** tidies up completed rows.

## Vertical 9:16 clips 📱

Set **Clip settings → Export layout** to **Vertical 9:16**. Each clip is cropped and
scaled to **1080×1920** around the busiest part of the frame (motion-based subject focus),
then encoded as H.264/AAC. The original layout still uses fast stream copy when
**Precise cuts** is off. The 9:16 focus point is also used for the preview thumbnails.

## Links, cookies and cache

- Supported links: **YouTube** (videos, Shorts, youtu.be, playlists and channels) and **Kick**
  (finished VODs and clips). Live streams are rejected because they never end.
- Downloads are capped at **1080p** by default (choose 720p or "best" in **Downloads** settings).
- Videos are cached in `%LOCALAPPDATA%\Auto-Clipper\downloads`; re-analysing or re-exporting
  the same link is instant. Use **Clear downloaded videos** to free space.
- For private, members-only or age-restricted videos, export a `cookies.txt` from your
  browser and pick it in **Downloads → Cookies file**. Without cookies those videos fail by design.
- Only use this with content you own or have permission to download. Downloading may be
  against the platform's terms of service.

## Appearance & language

Open **Appearance** to switch between five themes — **Aurora** (the original look),
**Midnight**, **Sunset**, **Forest** and **Daylight** — with a smooth animated transition.
The language picker supports **English, العربية (Arabic, right-to-left), Français and Русский**.
Theme and language are saved in the settings file.

## Download / run

<img width="2560" height="1440" alt="2Capture" src="https://github.com/user-attachments/assets/22dbb88a-01be-4921-b283-08b87bde5956" />

Double-click it to start. On first launch Windows may show a "Windows protected your PC" warning — choose **More info → Run anyway** (the app is unsigned because it was built locally).

## Requirements

- Windows 10/11 with WebView2 (installed by default with Edge).
- **FFmpeg + ffprobe** on `PATH` or installed in a common location. If Auto-Clipper shows "FFmpeg missing", either:
  - install FFmpeg from [ffmpeg.org](https://ffmpeg.org/download.html) and add its `bin` folder to `PATH`, or
  - place `ffmpeg.exe` and `ffprobe.exe` in a `bin` folder next to `Auto-Clipper.exe`, or
  - set the full path to `ffmpeg.exe` via the app's log/settings (`%APPDATA%\Auto-Clipper\settings.json`, key `ffmpeg_path`).
- **yt-dlp** for link downloads (installed by `requirements.txt` and bundled into the EXE).
  If extracting a link suddenly stops working, update it with `py -m pip install -U yt-dlp`
  (or rebuild the EXE).

## Build from source

```bat
build.bat
```

The build must use a Python where **pythonnet/.NET works**. Check with
`py -3.15 -c "import clr"` (any version that prints nothing is fine).
`build.bat` automatically picks a working interpreter; if a build opens an
error like *"failed to create .NET runtime"*, the wrong Python was used —
install/reinstall `pywebview` + `pythonnet` for that interpreter and rebuild.

Or manually:

```bat
pip install -r requirements.txt
pyinstaller --noconfirm --clean Auto-Clipper.spec
```

The installer output is a single file: `dist\Auto-Clipper.exe`.

## Project layout

| Path | Purpose |
| --- | --- |
| `main.py` | Entry point: creates the native window |
| `auto_clipper/api.py` | Python ↔ JavaScript bridge, background jobs, settings |
| `auto_clipper/downloader.py` | YouTube/Kick downloads via yt-dlp, cache, cookies and playlist expansion |
| `auto_clipper/queue.py` | Batch queue items, status summary and per-video output folders |
| `auto_clipper/analyzer.py` | Audio/motion scanning and highlight scoring |
| `auto_clipper/reframe.py` | 9:16 crop geometry and motion-based subject focus |
| `auto_clipper/exporter.py` | FFmpeg clip cutting, vertical reframe and highlight report |
| `auto_clipper/ffmpeg.py` | Binary discovery, probing and subprocess helpers |
| `ui/` | HTML/CSS/JS interface, themes and translations |
| `tests/` | Headless pipeline, downloader and UI bridge tests |

## Settings

Settings are stored in `%APPDATA%\Auto-Clipper\settings.json`:

```json
{
  "clip_length": 20,
  "max_clips": 5,
  "sensitivity": 65,
  "accurate": true,
  "output_dir": "",
  "ffmpeg_path": "",
  "theme": "aurora",
  "language": "en",
  "max_height": 1080,
  "cookies_file": "",
  "downloads_dir": "",
  "layout": "original",
  "playlist_limit": 10,
  "auto_export": true
}
```

- **layout** is `original` (16:9 stream copy) or `vertical` (9:16 at 1080×1920). **playlist_limit** is how many videos are taken from each playlist/channel (1–50). **auto_export** makes the batch queue export clips right after each analysis.

- **Precise cuts** re-encodes each clip with `libx264`/`aac` for frame-accurate trims. Turn it off for a much faster stream copy (clip boundaries snap to keyframes).
- **Sensitivity** controls how strict the highlight selection is and how much separation is required between clips.
- **theme** is one of `aurora`, `midnight`, `sunset`, `forest`, `daylight`; **language** is one of `en`, `ar`, `fr`, `ru`.

## Tests

```bat
python tests/smoke_test.py
python tests/api_test.py
python tests/downloader_test.py
python tests/queue_test.py
python tests/reframe_test.py
python tests/ui_bridge_test.py
```

`downloader_test.py` runs fully offline. `queue_test.py` fakes the downloader so the
whole batch pipeline runs without network. `reframe_test.py` checks the crop math and
exports a real 1080×1920 clip. A real network download is not part of the automated tests.
