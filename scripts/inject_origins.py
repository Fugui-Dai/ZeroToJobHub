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


_ORIGIN_FULL_RE = re.compile(
    r"([A-Za-z0-9+.#/\-]{2,20})\s*全称\s*([A-Za-z][A-Za-z0-9 ,\-/.&+]{2,60}?)(（[^）]{2,24}）)?(?=[，。；,]|$)"
)
_ORIGIN_LEAD_RE = re.compile(
    r"^([A-Za-z][A-Za-z0-9+.#/\-]{1,18})(?=\s*(?:是|由|源自|诞生|起源|最早|于\s*\d{4}|（))"
)


def _format_origin_lead(text: str) -> str:
    escaped = html.escape(text)

    def _repl_full(m: re.Match[str]) -> str:
        zh = f"（<strong>{m.group(3)[1:-1]}</strong>）" if m.group(3) else ""
        return f"<strong>{m.group(1)}</strong> 全称 <strong>{m.group(2).strip()}</strong>{zh}"

    out, n = _ORIGIN_FULL_RE.subn(_repl_full, escaped)
    if n == 0:
        out, _ = _ORIGIN_LEAD_RE.subn(r"<strong>\1</strong>", escaped, count=1)
    return out


def _format_inline(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    return escaped


def _render_box_body(val: str | list[str]) -> str:
    if isinstance(val, list):
        items = "".join(f"<li>{_format_inline(item)}</li>" for item in val if str(item).strip())
        return f'<ul class="ztjh-origin-list">{items}</ul>'
    return f"<p>{_format_inline(val)}</p>"


def build_block(entry: dict) -> str:
    era = html.escape(entry["era"])
    origin = _format_origin_lead(entry["origin"])
    why = html.escape(entry["why"])
    ver_raw = entry.get("version_why", "")
    diff_raw = entry.get("diff_vs_prev", "")
    ver_has = bool(ver_raw if isinstance(ver_raw, list) else str(ver_raw).strip())
    diff_has = bool(diff_raw if isinstance(diff_raw, list) else str(diff_raw).strip())
    evs = "".join(
        f'<li><span class="ztjh-origin-yr">{html.escape(ev["year"])}</span>'
        f'<span class="ztjh-origin-ev">{html.escape(ev["text"])}</span></li>'
        for ev in entry["events"]
    )
    extra = ""
    if ver_has or diff_has:
        cards = []
        if ver_has:
            cards.append(
                '      <div class="ztjh-origin-box ztjh-origin-ver">'
                '<span class="ztjh-origin-tag">命名与版本</span>'
                f'{_render_box_body(ver_raw)}</div>'
            )
        if diff_has:
            cards.append(
                '      <div class="ztjh-origin-box ztjh-origin-diff">'
                '<span class="ztjh-origin-tag">与前代的区别</span>'
                f'{_render_box_body(diff_raw)}</div>'
            )
        extra = '    <div class="ztjh-origin-grid">\n' + "\n".join(cards) + "\n    </div>\n"
    why_html = (
        f'    <p class="ztjh-origin-why"><span class="ztjh-origin-why-tag">为什么值得学</span><span>{why}</span></p>\n'
        if why
        else ""
    )
    return (
        f"{MARKER_START}\n"
        f'<section class="ztjh-origin-card" aria-label="介绍">\n'
        f'  <div class="ztjh-origin-head"><span>介绍</span><span class="ztjh-origin-era">{era}</span></div>\n'
        f'  <div class="ztjh-origin-body">\n'
        f'    <p class="ztjh-origin-lead">{origin}</p>\n'
        f'    <ol class="ztjh-origin-tl">{evs}</ol>\n'
        f"{extra}"
        f"{why_html}"
        f'  </div>\n'
        f'</section>\n'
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
    for m in H1_RE.finditer(cleaned):
        if not _in_ranges(m.start(), prot):
            p = m.end()
            return cleaned[:p] + "\n" + block + "\n" + cleaned[p:]
    pos = find_prereq_end(cleaned, prot)
    if pos != -1:
        return cleaned[:pos] + "\n" + block + "\n" + cleaned[pos:]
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
