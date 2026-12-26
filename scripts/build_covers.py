#!/usr/bin/env python3
"""Batch download + compress per-course cover images into assets/covers/by-course/.

Input: a JSON map { "<slug>": "<image-url>" } (path via --pending, default assets/covers/_pending.json).
Output: assets/covers/by-course/cover-<slug>.jpg, resized to max width 1200, JPEG quality 80.
Existing files are kept unless --force. Safe to re-run; only listed slugs are touched.
"""
from __future__ import annotations

import argparse
import io
import json
from pathlib import Path
from urllib.request import Request, urlopen

from PIL import Image

HUB = Path(__file__).resolve().parent.parent
OUT = HUB / "assets" / "covers" / "by-course"
OUT_FALLBACK = HUB / "assets" / "covers"
MAX_W = 1200
QUALITY = 80


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pending", default=str(HUB / "assets" / "covers" / "_pending.json"))
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--fallback", action="store_true", help="write domain fallback covers to covers/cover-<group>.jpg")
    args = ap.parse_args()

    pending_path = Path(args.pending)
    if not pending_path.exists():
        print(f"pending file not found: {pending_path}")
        return 1
    mapping = json.loads(pending_path.read_text(encoding="utf-8"))
    out_dir = OUT_FALLBACK if args.fallback else OUT
    out_dir.mkdir(parents=True, exist_ok=True)

    ok, fail = 0, []
    for slug, url in mapping.items():
        dest = out_dir / f"cover-{slug}.jpg"
        if dest.exists() and not args.force:
            ok += 1
            continue
        try:
            req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
            raw = urlopen(req, timeout=30).read()
            img = Image.open(io.BytesIO(raw)).convert("RGB")
            if img.width > MAX_W:
                h = round(img.height * MAX_W / img.width)
                img = img.resize((MAX_W, h), Image.LANCZOS)
            img.save(dest, "JPEG", quality=QUALITY, optimize=True)
            ok += 1
            print(f"OK  {slug}  {img.width}x{img.height}  {dest.stat().st_size//1024} KB")
        except Exception as e:  # noqa: BLE001
            fail.append((slug, str(e)))
            print(f"ERR {slug}: {e}")

    print(f"\nDone: {ok} ok, {len(fail)} failed")
    if fail:
        for s, e in fail:
            print(f"  - {s}: {e}")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
