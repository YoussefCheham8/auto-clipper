"""Offline checks for link validation and yt-dlp option building."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from auto_clipper.downloader import (  # noqa: E402
    DownloadError,
    build_format,
    is_collection_url,
    normalize_url,
    ytdlp_info,
)


def expect_error(value: str, code: str) -> None:
    try:
        normalize_url(value)
    except DownloadError as exc:
        assert exc.code == code, (value, exc.code, code)
    else:
        raise AssertionError(f"{value!r} should have failed with {code}")


def main() -> None:
    assert normalize_url("youtu.be/abc123") == "https://youtu.be/abc123"
    assert normalize_url("https://www.youtube.com/watch?v=abc123") == (
        "https://www.youtube.com/watch?v=abc123"
    )
    assert normalize_url("m.youtube.com/shorts/abc123") == (
        "https://m.youtube.com/shorts/abc123"
    )
    assert normalize_url("https://kick.com/video/abc123") == (
        "https://kick.com/video/abc123"
    )
    assert normalize_url("  https://kick.com/xyz/clips/clip_123  ") == (
        "https://kick.com/xyz/clips/clip_123"
    )

    expect_error("", "bad_url")
    expect_error("javascript:alert(1)", "bad_url")
    expect_error("ftp://youtube.com/watch?v=x", "bad_url")
    expect_error("https://example.com/watch?v=x", "unsupported")
    expect_error("https://vimeo.com/12345", "unsupported")
    expect_error("https://www.youtube.com/playlist?list=PL123", "playlist")

    collection = "https://www.youtube.com/playlist?list=PL123"
    assert is_collection_url(collection)
    assert is_collection_url("https://www.youtube.com/@somechannel")
    assert is_collection_url("https://www.youtube.com/channel/UC123/videos")
    assert not is_collection_url("https://www.youtube.com/watch?v=abc123")
    assert not is_collection_url("https://kick.com/xyz")
    assert normalize_url(collection, allow_playlist=True) == collection

    capped = build_format(1080)
    assert "height<=1080" in capped and "avc1" in capped
    assert "height<=720" in build_format(720)
    assert "height<=" not in build_format(0)

    info = ytdlp_info()
    assert "available" in info and "version" in info
    print("yt-dlp:", info)
    print("DOWNLOADER TEST PASSED")


if __name__ == "__main__":
    main()
