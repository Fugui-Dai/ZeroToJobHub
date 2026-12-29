#!/usr/bin/env python3
"""
Generate lightweight 640x360 WebP cover thumbnails for ZeroToJobHub v6.0.
Keeps original high-res JPEGs in assets/covers/ untouched for fallback & archival.
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
COVERS_DIR = ROOT / "assets" / "covers"
BY_COURSE_DIR = COVERS_DIR / "by-course"
THUMBS_DIR = COVERS_DIR / "thumbs"
THUMBS_GROUP_DIR = COVERS_DIR / "thumbs-group"

THUMB_SIZE = (640, 360)
WEBP_QUALITY = 78


def convert_one(src: Path, dst: Path) -> tuple[int, int]:
    dst.parent.mkdir(parents=True, exist_ok=True)
    orig_bytes = src.stat().st_size
    if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
        return orig_bytes, dst.stat().st_size
    with Image.open(src) as img:
        rgb = img.convert("RGB")
        # Crop/fit nicely to exact 16:9 before downsampling for crisp uniform cards
        sw, sh = rgb.size
        target_ratio = THUMB_SIZE[0] / THUMB_SIZE[1]
        cur_ratio = sw / sh if sh else target_ratio
        if abs(cur_ratio - target_ratio) > 0.02:
            if cur_ratio > target_ratio:
                nw = int(sh * target_ratio)
                left = (sw - nw) // 2
                rgb = rgb.crop((left, 0, left + nw, sh))
            else:
                nh = int(sw / target_ratio)
                top = (sh - nh) // 2
                rgb = rgb.crop((0, top, sw, top + nh))
        resized = rgb.resize(THUMB_SIZE, Image.Resampling.LANCZOS)
        resized.save(dst, "WEBP", quality=WEBP_QUALITY, method=6)
    return orig_bytes, dst.stat().st_size


def main() -> None:
    total_orig = 0
    total_new = 0
    count_course = 0
    for src in sorted(BY_COURSE_DIR.glob("cover-*.jpg")):
        dst = THUMBS_DIR / (src.stem + ".webp")
        o, n = convert_one(src, dst)
        total_orig += o
        total_new += n
        count_course += 1

    count_group = 0
    for src in sorted(COVERS_DIR.glob("*.jpg")):
        if src.name.startswith("bg-"):
            continue
        dst = THUMBS_GROUP_DIR / (src.stem + ".webp")
        o, n = convert_one(src, dst)
        total_orig += o
        total_new += n
        count_group += 1

    ratio = (total_orig / total_new) if total_new else 0
    print(
        f"[OK] course thumbs={count_course}, group thumbs={count_group} | "
        f"orig={total_orig/1024/1024:.2f}MB -> webp={total_new/1024/1024:.2f}MB "
        f"({ratio:.1f}x smaller)"
    )


if __name__ == "__main__":
    main()
