#!/usr/bin/env python3
"""
Idempotently unify the visual reader shell across ALL 360 courses in ZeroToJobHub:
- Removes legacy per-course light-mode :root accent overrides inside native HTMLs.
- Injects <!-- ZTJH_THEME_START -->
    <link rel="stylesheet" href="../../assets/course-runtime/unified-theme.css?v=9" />
    <script src="../../assets/course-runtime/reader-chrome.js?v=9" defer></script>
  <!-- ZTJH_THEME_END --> right before </head> (after inline <style> so unified tokens win).
- Bumps shared course.css href to ?v=9 for clean cache invalidation on native courses.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HUB = Path(__file__).resolve().parent.parent
MANIFEST = json.loads((HUB / "data" / "courses.manifest.json").read_text(encoding="utf-8"))
RT_THEME_LINK = (
    "<!-- ZTJH_THEME_START -->\n"
    '<link rel="stylesheet" href="../../assets/course-runtime/unified-theme.css?v=20" />\n'
    '<script src="../../assets/course-runtime/reader-chrome.js?v=13" defer></script>\n'
    "<!-- ZTJH_THEME_END -->"
)
ACCENT_OVERRIDE_RE = re.compile(
    r"\n?<style>\s*:root\s*\{\s*--accent:\s*[^;]+;\s*--accent-soft:\s*[^;]+;\s*\}\s*</style>",
    re.S,
)
THEME_BLOCK_RE = re.compile(r"<!-- ZTJH_THEME_START -->.*?<!-- ZTJH_THEME_END -->", re.S)
COURSE_CSS_RE = re.compile(r'href="(../../assets/course-runtime/course\.css)(?:\?v=[^"]*)?"')
COURSE_JS_RE = re.compile(r'src="(../../assets/course-runtime/course\.js)(?:\?v=[^"]*)?"')


def apply_to_html(path: Path) -> bool:
    orig = path.read_text(encoding="utf-8")
    txt = ACCENT_OVERRIDE_RE.sub("", orig, count=1)
    txt = COURSE_CSS_RE.sub(r'href="\1?v=11"', txt)
    txt = COURSE_JS_RE.sub(r'src="\1?v=10"', txt)
    if THEME_BLOCK_RE.search(txt):
        txt = THEME_BLOCK_RE.sub(RT_THEME_LINK, txt, count=1)
    else:
        m = re.search(r"</head>", txt, re.I)
        if not m:
            raise RuntimeError(f"Missing </head> in {path}")
        txt = txt[: m.start()] + RT_THEME_LINK + "\n" + txt[m.start() :]
    if txt != orig:
        path.write_text(txt, encoding="utf-8")
        return True
    return False


def main() -> None:
    updated = 0
    for c in MANIFEST["courses"]:
        hp = HUB / "courses" / c["slug"] / c["main_html"]
        if not hp.exists():
            continue
        if apply_to_html(hp):
            updated += 1
    print(f"[OK] apply_unified_theme v9: updated={updated} / {len(MANIFEST['courses'])}")


if __name__ == "__main__":
    main()
