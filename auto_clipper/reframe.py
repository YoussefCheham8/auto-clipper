from __future__ import annotations

"""Geometry helpers for turning landscape footage into 9:16 vertical clips."""

from array import array

TARGET_WIDTH = 1080
TARGET_HEIGHT = 1920


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, float(value)))


def clamp_focus(value: float | None, low: float = 0.08, high: float = 0.92) -> float:
    """Clamp a horizontal focus point expressed as a fraction of the frame."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return 0.5
    if number != number:  # NaN
        return 0.5
    return clamp(number, low, high)


def crop_fraction(width: int, height: int) -> float:
    """Fraction of the source width that remains after cropping to 9:16."""
    width = int(width or 0)
    height = int(height or 0)
    if width <= 0 or height <= 0:
        return 1.0
    source_aspect = width / height
    target_aspect = TARGET_WIDTH / TARGET_HEIGHT
    if source_aspect <= target_aspect:
        # Source is already as tall (or taller) than 9:16; crop vertically.
        return 1.0
    return clamp(target_aspect / source_aspect, 0.0, 1.0)


def crop_x_fraction(center: float, width: int, height: int) -> float:
    """Map a source centre point to the crop filter's 0..1 x position."""
    center = clamp_focus(center)
    visible = crop_fraction(width, height)
    if visible >= 0.999:
        return 0.5
    # x = center*w - crop_w/2  =>  x/(w-crop_w) = (center - visible/2)/(1-visible)
    return clamp((center - visible / 2.0) / (1.0 - visible), 0.0, 1.0)


def build_vertical_filter(
    focus: float | None = 0.5,
    width: int = 0,
    height: int = 0,
    target_width: int = TARGET_WIDTH,
    target_height: int = TARGET_HEIGHT,
) -> str:
    """FFmpeg filter that fills a 9:16 frame around the given focus point."""
    x_fraction = crop_x_fraction(focus, width, height)
    return (
        f"scale={int(target_width)}:{int(target_height)}"
        f":force_original_aspect_ratio=increase:flags=lanczos,"
        f"crop={int(target_width)}:{int(target_height)}"
        f":(in_w-out_w)*{x_fraction:.4f}:(in_h-out_h)*0.5,"
        "setsar=1"
    )


def focus_from_columns(
    columns: array | list[float],
    start: float,
    end: float,
    fps: float,
    width: int,
) -> float:
    """Find the busiest horizontal region of a clip from per-frame column energy.

    ``columns`` is a flat sequence of ``frames * width`` values. Global camera
    motion affects every column equally, so each frame's mean is removed before
    summing; what remains is the region where something is actually moving.
    """
    width = int(width or 0)
    if width <= 0 or not columns:
        return 0.5
    fps = float(fps or 0)
    if fps <= 0:
        return 0.5
    frames = len(columns) // width
    if frames <= 0:
        return 0.5
    first = max(0, int(float(start) * fps))
    last = min(frames, max(first + 1, int(float(end) * fps)))
    if first >= last:
        return 0.5

    activity = [0.0] * width
    for frame in range(first, last):
        row = columns[frame * width : (frame + 1) * width]
        mean = sum(row) / float(width)
        for index, value in enumerate(row):
            delta = value - mean
            if delta > 0.0:
                activity[index] += delta

    total = sum(activity)
    if total <= 1e-6:
        return 0.5
    centroid = sum((index + 0.5) * value for index, value in enumerate(activity)) / total
    return clamp(centroid / width, 0.08, 0.92)
