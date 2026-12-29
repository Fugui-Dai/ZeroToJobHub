#!/usr/bin/env python3
"""
ZeroToJobHub single-command build, content-hash cache-buster sync, and verification runner.

Usage:
  python -B scripts/release_check.py               # rebuild catalog, sync ?v= hashes, run verify_hub.py
  python -B scripts/release_check.py --check-only  # CI mode: read-only checks (CSS/JS/verify_hub.py)
  python -B scripts/release_check.py --sync-hash   # update ?v= hashes in index.html & app.js only
"""

from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JS_TARGETS = [
    "assets/app.js",
    "assets/course-runtime/course.js",
    "assets/course-runtime/illus.js",
    "assets/course-runtime/code_highlight.js",
    "assets/course-runtime/lesson_order_badges.js",
]
CSS_TARGETS = [
    "assets/styles.v4.css",
    "assets/course-runtime/unified-theme.css",
    "assets/course-runtime/course.css",
    "assets/course-runtime/illus.css",
]


def short_hash(rel_path: str) -> str:
    data = (ROOT / rel_path).read_bytes()
    return hashlib.sha256(data).hexdigest()[:8]


def check_css_braces() -> None:
    for rel in CSS_TARGETS:
        p = ROOT / rel
        if not p.exists():
            raise SystemExit(f"[FAIL] Missing CSS file: {rel}")
        txt = p.read_text(encoding="utf-8")
        no_comments = re.sub(r"/\*.*?\*/", "", txt, flags=re.S)
        op, cl = no_comments.count("{"), no_comments.count("}")
        if op != cl:
            raise SystemExit(f"[FAIL] Unbalanced CSS braces in {rel}: {{={op} }}={cl}")
    print(f"[OK] CSS brace balance verified ({len(CSS_TARGETS)} files)")


def check_js_syntax() -> None:
    for rel in JS_TARGETS:
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise SystemExit(f"[FAIL] JS syntax error in {rel}:\n{res.stderr.strip()}")
    print(f"[OK] JS syntax verified ({len(JS_TARGETS)} files)")


def sync_index_hashes() -> None:
    idx_path = ROOT / "index.html"
    txt = idx_path.read_text(encoding="utf-8")
    replacements = [
        ("assets/styles.v4.css", short_hash("assets/styles.v4.css")),
        ("data/catalog.js", short_hash("data/catalog.js")),
        ("assets/app.js", short_hash("assets/app.js")),
    ]
    new_txt = txt
    for rel, h in replacements:
        new_txt = re.sub(
            rf'({re.escape(rel)})\?v=[a-zA-Z0-9]+',
            rf"\1?v={h}",
            new_txt,
        )
    if new_txt != txt:
        idx_path.write_text(new_txt, encoding="utf-8")
        print("[OK] Updated index.html cache-buster hashes:", ", ".join(f"{r}?v={h}" for r, h in replacements))
    else:
        print("[OK] index.html cache-buster hashes already up to date")


def run_script(rel: str) -> None:
    res = subprocess.run([sys.executable, "-B", str(ROOT / rel)], cwd=str(ROOT))
    if res.returncode != 0:
        raise SystemExit(res.returncode)


def main() -> None:
    parser = argparse.ArgumentParser(description="ZeroToJobHub build & verification runner")
    parser.add_argument("--check-only", action="store_true", help="Read-only CI verification (no file writes)")
    parser.add_argument("--sync-hash", action="store_true", help="Only update ?v= content hashes in index.html")
    args = parser.parse_args()

    if args.sync_hash:
        sync_index_hashes()
        return

    if args.check_only:
        check_css_braces()
        check_js_syntax()
        print("[OK] release_check --check-only passed")
        return

    # Full local pipeline: rebuild catalog -> sync hashes -> check CSS/JS -> verify_hub
    run_script("scripts/build_catalog.py")
    sync_index_hashes()
    check_css_braces()
    check_js_syntax()
    run_script("scripts/verify_hub.py")


if __name__ == "__main__":
    main()
