#!/usr/bin/env python3
"""
Idempotently inject a clean, collapsible "由来与历史 · 命名与版本演进" opening card
into ALL 359 courses using data/course-origins.json as Single Source of Truth.

Supports optional rich fields:
  - version_why : 为什么叫这个名字 / 这个版本号（含 LTS / Living Standard / 跳号说明）
  - diff_vs_prev: 和前代 / 易混概念的核心区别

- Zero JS runtime, zero CORS/fetch issues on file://, instant first paint, printable.
- Never inserts inside <script> or <style> tags!
- Idempotent marker block: <!-- ZTJH_ORIGIN_START --> ... <!-- ZTJH_ORIGIN_END -->.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

HUB = Path(__file__).resolve().parent.parent
MANIFEST = json.loads((HUB / "data" / "courses.manifest.json").read_text(encoding="utf-8"))
ORIGINS = json.loads((HUB / "data" / "course-origins.json").read_text(encoding="utf-8"))["items"]

MARKER_START = "<!-- ZTJH_ORIGIN_START -->"
MARKER_END = "<!-- ZTJH_ORIGIN_END -->"
BLOCK_RE = re.compile(r"\n?<!-- ZTJH_ORIGIN_START -->.*?<!-- ZTJH_ORIGIN_END -->\n?", re.S)
PREREQ_OPEN_RE = re.compile(r'<div\s+class="prereq-card"[^>]*>', re.I)
DIV_TAG_RE = re.compile(r"<(/?)div\b[^>]*>", re.I)
H1_RE = re.compile(r"(<h1\b[^>]*>.*?</h1>)", re.S | re.I)
MAIN_RE = re.compile(r"(<main\b[^>]*>)", re.I)
SCRIPT_STYLE_RE = re.compile(r"<(script|style)\b[^>]*>.*?</\1>", re.S | re.I)


def build_block(entry: dict) -> str:
    era = html.escape(entry["era"])
    origin = html.escape(entry["origin"])
    why = html.escape(entry["why"])
    ver_why = html.escape(entry.get("version_why", "").strip())
    diff_prev = html.escape(entry.get("diff_vs_prev", "").strip())
    evs = "".join(
        f'<li><span class="ztjh-origin-yr">{html.escape(ev["year"])}</span>'
        f'<span class="ztjh-origin-ev">{html.escape(ev["text"])}</span></li>'
        for ev in entry["events"]
    )
    extra = ""
    if ver_why:
        extra += f'    <p class="ztjh-origin-ver"><strong>为什么叫这个名字 / 版本号：</strong>{ver_why}</p>\n'
    if diff_prev:
        extra += f'    <p class="ztjh-origin-diff"><strong>和前代 / 易混概念的区别：</strong>{diff_prev}</p>\n'
    return (
        f"{MARKER_START}\n"
        f'<details class="ztjh-origin-card" open>\n'
        f'  <summary><span>由来与历史 · 命名与版本演进</span><span class="ztjh-origin-era">{era}</span></summary>\n'
        f'  <div class="ztjh-origin-body">\n'
        f'    <p class="ztjh-origin-lead">{origin}</p>\n'
        f"{extra}"
        f'    <ol class="ztjh-origin-tl">{evs}</ol>\n'
        f'    <p class="ztjh-origin-why"><strong>为什么今天依然值得学：</strong>{why}</p>\n'
        f'  </div>\n'
        f'</details>\n'
        f"{MARKER_END}"
    )


def _protected_ranges(s: str) -> list[tuple[int, int]]:
    return [(m.start(), m.end()) for m in SCRIPT_STYLE_RE.finditer(s)]


def _in_ranges(pos: int, ranges: list[tuple[int, int]]) -> bool:
    return any(a <= pos < b for a, b in ranges)


def find_prereq_end(s: str, prot: list[tuple[int, int]]) -> int:
    for m in PREREQ_OPEN_RE.finditer(s):
        if _in_ranges(m.start(), prot):
            continue
        depth = 1
        for tm in DIV_TAG_RE.finditer(s, m.end()):
            depth += -1 if tm.group(1) == "/" else 1
            if depth == 0:
                return tm.end()
    return -1


def inject_html(raw: str, block: str) -> str:
    cleaned = BLOCK_RE.sub("", raw)
    prot = _protected_ranges(cleaned)
    pos = find_prereq_end(cleaned, prot)
    if pos != -1:
        return cleaned[:pos] + "\n" + block + "\n" + cleaned[pos:]
    for m in H1_RE.finditer(cleaned):
        if not _in_ranges(m.start(), prot):
            p = m.end()
            return cleaned[:p] + "\n" + block + "\n" + cleaned[p:]
    for m in MAIN_RE.finditer(cleaned):
        if not _in_ranges(m.start(), prot):
            p = m.end()
            return cleaned[:p] + "\n" + block + "\n" + cleaned[p:]
    return cleaned


def main() -> None:
    updated = 0
    missing = []
    for c in MANIFEST["courses"]:
        slug = c["slug"]
        hp = HUB / "courses" / slug / c["main_html"]
        if not hp.exists():
            continue
        entry = ORIGINS.get(slug)
        if not entry:
            missing.append(slug)
            continue
        raw = hp.read_text(encoding="utf-8")
        new_raw = inject_html(raw, build_block(entry))
        if new_raw != raw:
            hp.write_text(new_raw, encoding="utf-8")
            updated += 1
    print(f"[OK] inject_origins: updated={updated} / {len(MANIFEST['courses'])}, missing={len(missing)}")
    if missing:
        print("  MISSING:", missing)


if __name__ == "__main__":
    main()
