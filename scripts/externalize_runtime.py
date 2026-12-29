#!/usr/bin/env python3
"""
Zero-loss, idempotent runtime externalizer for ZeroToJobHub.
Replaces duplicated inline CSS/JS blocks inside course HTML pages with shared
references to ../../assets/course-runtime/* (100% file:// and http:// compatible).

Preserves 100% of prose, appendices, interactive widgets, .prereq-card,
ZTJH_MASTER_END sections, and WebP illustration markup byte-for-byte.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HUB = Path(__file__).resolve().parent.parent
MANIFEST = json.loads((HUB / "data" / "courses.manifest.json").read_text(encoding="utf-8"))
RT_REL = "../../assets/course-runtime"

HL_BLOCK_RE = re.compile(
    r"<!-- ZTJH_HL_START -->\s*<script>(.*?)</script>\s*<!-- ZTJH_HL_END -->",
    re.S,
)
ORDER_BLOCK_RE = re.compile(
    r"<!-- ZTJH_ORDER_START -->\s*<script>(.*?)</script>\s*<!-- ZTJH_ORDER_END -->",
    re.S,
)
ILLUS_CSS_RE = re.compile(
    r"(<!-- ZTJH_ILLUS_START -->\s*)<style>.*?</style>",
    re.S,
)
ILLUS_JS_RE = re.compile(
    r'<script>\s*\(function\(\)\{\s*var lb=document\.getElementById\("ztjhIllusLb"\);.*?</script>(\s*<!-- ZTJH_ILLUS_END -->)',
    re.S,
)
MAIN_CSS_RE = re.compile(
    r"<style>\s*(:root\s*\{\s*color-scheme:\s*light;.*?)</style>",
    re.S,
)
MAIN_JS_RE = re.compile(
    r"<script>\s*(\(function\(\)\s*\{\s*const LS_DONE\s*=.*?)</script>",
    re.S,
)


def externalize_course_html(path: Path, is_mirror: bool) -> tuple[bool, int]:
    """Return (changed, bytes_saved)."""
    orig = path.read_text(encoding="utf-8")
    before_bytes = len(orig.encode("utf-8"))
    txt = orig

    # 1. Code highlighter (all 198 courses)
    txt = HL_BLOCK_RE.sub(
        f'<!-- ZTJH_HL_START -->\n<script src="{RT_REL}/code_highlight.js"></script>\n<!-- ZTJH_HL_END -->',
        txt,
        count=1,
    )

    # 2. Lesson order badges (all 198 courses)
    txt = ORDER_BLOCK_RE.sub(
        f'<!-- ZTJH_ORDER_START -->\n<script src="{RT_REL}/lesson_order_badges.js"></script>\n<!-- ZTJH_ORDER_END -->',
        txt,
        count=1,
    )

    # 3. Illustration gallery CSS + lightbox JS (all 181 courses with galleries)
    txt = ILLUS_CSS_RE.sub(
        rf'\1<link rel="stylesheet" href="{RT_REL}/illus.css" />',
        txt,
        count=1,
    )
    txt = ILLUS_JS_RE.sub(
        rf'<script src="{RT_REL}/illus.js"></script>\1',
        txt,
        count=1,
    )

    # 4. Native textbook reader CSS + JS (all 180 hobby_book_builder HTMLs)
    if not is_mirror:
        m_css = MAIN_CSS_RE.search(txt)
        if m_css:
            css_body = m_css.group(1)
            # Extract light-mode :root block only
            root_m = re.search(r":root\s*\{(.*?)\}", css_body, re.S)
            if root_m:
                root_block = root_m.group(1)
                acc = re.search(r"--accent:\s*([^;]+);", root_block)
                accs = re.search(r"--accent-soft:\s*([^;]+);", root_block)
                if acc and accs:
                    replacement = (
                        f'<link rel="stylesheet" href="{RT_REL}/course.css" />\n'
                        f'<style>:root {{ --accent: {acc.group(1).strip()}; --accent-soft: {accs.group(1).strip()}; }}</style>'
                    )
                    txt = txt[: m_css.start()] + replacement + txt[m_css.end() :]

        m_js = MAIN_JS_RE.search(txt)
        if m_js:
            js_body = m_js.group(1)
            dm = re.search(r'const LS_DONE = "([^"]+)";', js_body)
            tm = re.search(r'const LS_THEME = "([^"]+)_theme";', js_body)
            nm = re.search(r"const TOTAL = (\d+);", js_body)
            if dm and tm and nm:
                done_key = dm.group(1)
                prefix = tm.group(1)
                total = int(nm.group(1))
                cfg = {"prefix": prefix, "total": total}
                if done_key != f"{prefix}_done":
                    cfg["doneKey"] = done_key
                cfg_json = json.dumps(cfg, ensure_ascii=False)
                replacement = (
                    f"<script>window.ZTJH_COURSE = {cfg_json};</script>\n"
                    f'<script src="{RT_REL}/course.js"></script>'
                )
                txt = txt[: m_js.start()] + replacement + txt[m_js.end() :]

    if txt != orig:
        path.write_text(txt, encoding="utf-8")
        after_bytes = len(txt.encode("utf-8"))
        return True, before_bytes - after_bytes
    return False, 0


def main() -> None:
    updated = 0
    saved = 0
    for c in MANIFEST["courses"]:
        hp = HUB / "courses" / c["slug"] / c["main_html"]
        if not hp.exists():
            continue
        changed, delta = externalize_course_html(hp, bool(c.get("source_dir")))
        if changed:
            updated += 1
            saved += delta
    print(f"[OK] externalize_runtime: updated={updated} / {len(MANIFEST['courses'])}, saved={saved/1024/1024:.2f} MB ({saved:,} bytes)")


if __name__ == "__main__":
    main()
