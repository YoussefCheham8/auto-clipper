# Changelog

All notable changes to Auto-Clipper are documented here.

## 2.0.0 - 2026-12-02

### Added

- Batch queue for multiple YouTube and Kick links.
- YouTube playlist and channel expansion with a configurable video limit.
- Automatic clip export after each queued video.
- Separate output folder for every queued video.
- Vertical 9:16 export at 1080x1920.
- Motion-based subject focus for vertical reframing.
- Queue controls to start, stop, clear finished items and remove entries.
- Queue progress, status and error reporting in the interface.
- Optional `cookies.txt` support for private or age-restricted videos.
- Download cache and a clear-cache action.
- Appearance panel with Aurora, Midnight, Sunset, Forest and Daylight themes.
- English, Arabic (RTL), French and Russian interface languages.
- Emoji labels throughout the interface.

### Improved

- Download handling with yt-dlp and friendly error messages.
- FFmpeg clip export with a reliable vertical re-encode path.
- Highlight metadata now includes the vertical focus point and export layout.
- README, tests and build recipe updated for the new features.

## 1.0.0

- Initial release: local highlight scanning, ranked moments and MP4 clip export.
