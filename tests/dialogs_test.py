"""The native file dialogs must use filters pywebview accepts."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from webview.util import parse_file_type

from auto_clipper.dialogs import ALL_FILTER, COOKIES_FILTER, VIDEO_FILTER


def main() -> None:
    for label, value in (
        ("video", VIDEO_FILTER),
        ("all", ALL_FILTER),
        ("cookies", COOKIES_FILTER),
    ):
        description, extensions = parse_file_type(value)
        assert description, label
        assert extensions.startswith("*"), label
        print(f"{label}: {description} -> {extensions}")
    print("DIALOGS TEST PASSED")


if __name__ == "__main__":
    main()
