#!/usr/bin/env python3
"""
Idempotently inject dashed offline image placeholder cards for pending Doubao illustrations
listed in docs/doubao-placeholders.json.

- Automatically skips any slot whose target WebP file already exists on disk!
- Zero broken <img> tags, zero external links, fully light/dark adaptive via illus.css.
- Idempotent marker block: <!-- ZTJH_PLACEHOLDER_START --> ... <!-- ZTJH_PLACEHOLDER_END -->.
- After dropping generated WebPs into assets/illustrations/<slug>/, re-run:
    python scripts/inject_illustrations.py
    python scripts/inject_placeholders.py
  and completed placeholders disappear automatically while real zoomable WebPs appear!
"""

from __future__ import annotations

import html
import json
import re
from collections import defaultdict
from pathlib import Path

HUB = Path(__file__).resolve().parent.parent
MANIFEST = json.loads((HUB / "data" / "courses.manifest.json").read_text(encoding="utf-8"))
PH_JSON = HUB / "docs" / "doubao-placeholders.json"

MARKER_START = "<!-- ZTJH_PLACEHOLDER_START -->"
MARKER_END = "<!-- ZTJH_PLACEHOLDER_END -->"
BLOCK_RE = re.compile(r"\n?<!-- ZTJH_PLACEHOLDER_START -->.*?<!-- ZTJH_PLACEHOLDER_END -->\n?", re.S)


def build_placeholder_block(pending: list[dict], has_illus_css: bool) -> str:
    css_tag = "" if has_illus_css else '<link rel="stylesheet" href="../../assets/course-runtime/illus.css" />\n'
    cards = []
    for s in pending:
        pid = html.escape(s["id"])
        cap = html.escape(s["caption"])
        path_txt = html.escape(s["target_path"])
        aspect = html.escape(s.get("aspect", "16:9"))
        cards.append(
            f'<figure class="ztjh-ph-card" data-ph-id="{pid}">'
            f'<div class="ztjh-ph-canvas">'
            f'<span class="ztjh-ph-id">{pid}</span>'
            f'<span class="ztjh-ph-badge">占位图 · 待豆包生成（{aspect}）</span>'
            f'<span class="ztjh-ph-path">{path_txt}</span>'
            f'</div>'
            f'<figcaption class="ztjh-ph-cap">{cap}</figcaption>'
            f'</figure>'
        )
    n = len(cards)
    return (
        f"{MARKER_START}\n"
        f"{css_tag}"
        f'<section class="ztjh-ph-sec" id="ztjh-placeholders" aria-label="待补配图占位清单">\n'
        f'  <div class="ztjh-ph-head">\n'
        f'    <h2>待补图解占位（{n} 张 · 可交由豆包生成）</h2>\n'
        f'    <span>总清单与提示词见 docs/DOUBAO_IMAGE_PLACEHOLDERS_2026-12-28.md · 放回 WebP 后重跑脚本自动替换</span>\n'
        f'  </div>\n'
        f'  <div class="ztjh-ph-grid">{"".join(cards)}</div>\n'
        f'</section>\n'
        f"{MARKER_END}"
    )


def inject_block(raw: str, block: str) -> str:
    cleaned = BLOCK_RE.sub("", raw)
    if not block:
        return cleaned
    # Place right after ZTJH_ILLUS_END when present
    ill_end = "<!-- ZTJH_ILLUS_END -->"
    idx = cleaned.find(ill_end)
    if idx != -1:
        pos = idx + len(ill_end)
        return cleaned[:pos] + "\n" + block + cleaned[pos:]
    # Otherwise place before master-craftsman block or before </body>
    for pat in (
        r'<article\b[^>]*id="lesson-\d+"[^>]*>[^<]*<div[^>]*>[^<]*<h[12][^>]*>[^<]*(?:老师傅压箱底|实战要点与随身工具箱)',
        r'<section\b[^>]*class="[^"]*master',
    ):
        mm = re.search(pat, cleaned, re.S)
        if mm:
            return cleaned[:mm.start()] + block + "\n" + cleaned[mm.start():]
    m_main = cleaned.rfind("</main>")
    if m_main != -1:
        return cleaned[:m_main] + block + "\n" + cleaned[m_main:]
    m_body = cleaned.rfind("</body>")
    if m_body != -1:
        return cleaned[:m_body] + block + "\n" + cleaned[m_body:]
    return cleaned + "\n" + block + "\n"


def main() -> None:
    if not PH_JSON.exists():
        print("[SKIP] docs/doubao-placeholders.json not found.")
        return
    data = json.loads(PH_JSON.read_text(encoding="utf-8"))
    by_slug: dict[str, list[dict]] = defaultdict(list)
    for slot in data.get("slots", []):
        by_slug[slot["slug"]].append(slot)

    courses_by_slug = {c["slug"]: c for c in MANIFEST["courses"]}
    updated = 0
    total_pending = 0
    total_done = 0

    for slug, slots in sorted(by_slug.items()):
        c = courses_by_slug.get(slug)
        if not c:
            continue
        main_html = None
        for cand in (
            HUB / "courses" / slug / c["main_html"],
            HUB / "courses" / str(c.get("source_dir") or slug) / c["main_html"],
            HUB / "courses" / c["main_html"],
        ):
            if cand.exists():
                main_html = cand
                break
        if main_html is None:
            print(f"[WARN] HTML not found for {slug}")
            continue
        pending = [s for s in slots if not (HUB / s["target_path"]).exists()]
        done = len(slots) - len(pending)
        total_pending += len(pending)
        total_done += done

        raw = main_html.read_text(encoding="utf-8", errors="ignore")
        has_illus_css = "course-runtime/illus.css" in BLOCK_RE.sub("", raw)
        block = build_placeholder_block(pending, has_illus_css) if pending else ""
        new_html = inject_block(raw, block)
        if new_html != raw:
            main_html.write_text(new_html, encoding="utf-8")
            updated += 1

    print(
        f"[OK] placeholders injected: {updated} courses updated, "
        f"pending={total_pending}, fulfilled={total_done}"
    )


if __name__ == "__main__":
    main()
