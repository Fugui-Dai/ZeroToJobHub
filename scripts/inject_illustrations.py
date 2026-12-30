#!/usr/bin/env python3
"""
Idempotently embed offline WebP illustrations from assets/illustrations/<slug>/
into each course's local HTML copy under E:/ZeroToJobHub/courses/<slug>/.

- Strictly offline (relative ../../assets/illustrations/<slug>/<file>.webp paths).
- Strictly idempotent via <!-- ZTJH_ILLUS_START --> ... <!-- ZTJH_ILLUS_END -->.
- Never touches C:/Users/11154/.gemini/antigravity/scratch.
- Placed outside wiped <main> on dynamic mirrors (embedded/postgresql/apple-dev)
  and right before the inline master-craftsman block when present.
- Includes light/dark adaptive CSS and click-to-zoom lightbox (vanilla JS, zero external deps).
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

HUB = Path(__file__).resolve().parent.parent
MANIFEST = json.loads((HUB / "data" / "courses.manifest.json").read_text(encoding="utf-8"))
ILL_ROOT = HUB / "assets" / "illustrations"

MARKER_START = "<!-- ZTJH_ILLUS_START -->"
MARKER_END = "<!-- ZTJH_ILLUS_END -->"
BLOCK_RE = re.compile(r"\n?<!-- ZTJH_ILLUS_START -->.*?<!-- ZTJH_ILLUS_END -->\n?", re.S)


def load_captions() -> dict[str, str]:
    captions: dict[str, str] = {}
    for doc_rel in (
        "docs/doubao-prompts-all-306-complete.md",
        "docs/doubao-prompts-pilates-hiking-10.md",
    ):
        dp = HUB / doc_rel
        if not dp.exists():
            continue
        for line in dp.read_text(encoding="utf-8", errors="ignore").splitlines():
            mm = re.search(
                r"assets/illustrations/([a-z0-9-]+/[a-zA-Z0-9_.-]+\.webp)`?[（(]([^）)]+)",
                line,
            )
            if mm:
                rel, meta = mm.group(1), mm.group(2)
                parts = [x.strip() for x in meta.split("·")]
                cap = parts[1] if len(parts) >= 2 else parts[0]
                captions[rel] = cap
    extra = HUB / "docs" / "doubao-captions-extra.json"
    if extra.exists():
        try:
            captions.update(json.loads(extra.read_text(encoding="utf-8")))
        except Exception as exc:  # noqa: BLE001
            print(f"[WARN] captions extra unreadable: {exc}")
    ph = HUB / "docs" / "doubao-placeholders.json"
    if ph.exists():
        try:
            for slot in json.loads(ph.read_text(encoding="utf-8")).get("slots", []):
                rel = slot["target_path"].removeprefix("assets/illustrations/")
                captions[rel] = slot["caption"]
        except Exception as exc:  # noqa: BLE001
            print(f"[WARN] placeholders captions unreadable: {exc}")
    return captions


def fallback_caption(filename: str) -> str:
    stem = re.sub(r"^\d+[-_]*", "", Path(filename).stem)
    stem = stem.replace("-", " ").replace("_", " ").strip()
    return stem.title() if stem else "课程示意图"


def build_gallery_block(slug: str, webps: list[Path], captions: dict[str, str]) -> str:
    cards = []
    for i, wp in enumerate(webps, 1):
        rel_ill = wp.relative_to(ILL_ROOT).as_posix()
        src = f"../../assets/illustrations/{rel_ill}"
        cap = captions.get(rel_ill) or fallback_caption(wp.name)
        cap_esc = html.escape(cap)
        src_esc = html.escape(src)
        cards.append(
            f'<figure class="ztjh-illus-card" data-ztjh-zoom="{src_esc}" data-ztjh-cap="{cap_esc}">'
            f'<div class="ztjh-illus-imgwrap"><img src="{src_esc}" alt="{cap_esc}" loading="lazy" decoding="async"></div>'
            f'<figcaption><span class="ztjh-illus-idx">{i:02d}</span><span>{cap_esc}</span></figcaption>'
            f'</figure>'
        )

    n = len(cards)
    return f"""{MARKER_START}
<link rel="stylesheet" href="../../assets/course-runtime/illus.css" />
<section class="ztjh-illus-sec" id="ztjh-illustrations" aria-label="本课图解速览">
  <div class="ztjh-illus-head">
    <h2>本课图解速览（{n} 张）</h2>
    <span>离线本地高清图 · 点击任意图片可放大查看</span>
  </div>
  <div class="ztjh-illus-grid">{"".join(cards)}</div>
</section>
<div class="ztjh-illus-lb" id="ztjhIllusLb" role="dialog" aria-modal="true" aria-label="图解放大预览">
  <img id="ztjhIllusLbImg" src="" alt="" />
  <p id="ztjhIllusLbCap"></p>
</div>
<script src="../../assets/course-runtime/illus.js"></script>
{MARKER_END}"""


def insert_block(html_text: str, block: str, is_mirror: bool, slug: str) -> str:
    if MARKER_START in html_text and MARKER_END in html_text:
        return re.sub(
            r"<!-- ZTJH_ILLUS_START -->.*?<!-- ZTJH_ILLUS_END -->",
            lambda _: block,
            html_text,
            count=1,
            flags=re.S,
        )
    cleaned = BLOCK_RE.sub("", html_text)
    if is_mirror:
        anchor = "<!-- ZTJH_MASTER_END_START -->"
        idx = cleaned.find(anchor)
        if idx != -1:
            return cleaned[:idx] + block + "\n" + cleaned[idx:]
    else:
        for pat in (
            r'<article\b[^>]*id="lesson-\d+"[^>]*>[^<]*<div[^>]*>[^<]*<h[12][^>]*>[^<]*(?:老师傅压箱底|实战要点与随身工具箱)',
            r'<section\b[^>]*class="[^"]*master',
        ):
            mm = re.search(pat, cleaned, re.S)
            if mm:
                return cleaned[:mm.start()] + block + "\n" + cleaned[mm.start():]
        m_main = cleaned.rfind("</main>")
        if m_main != -1 and slug not in ("embedded-course", "postgresql-course", "apple-dev-course"):
            return cleaned[:m_main] + block + "\n" + cleaned[m_main:]
    m_body = cleaned.rfind("</body>")
    if m_body != -1:
        return cleaned[:m_body] + block + "\n" + cleaned[m_body:]
    return cleaned + "\n" + block + "\n"


def main() -> None:
    import sys
    if "--force-legacy-gallery" not in sys.argv:
        print(
            "[GUARD] ZeroToJobHub has migrated all illustrations inline into lesson bodies "
            "(no bottom gallery sections). Refusing to overwrite with legacy bottom gallery. "
            "Pass --force-legacy-gallery only if you intentionally want the old bottom gallery."
        )
        return
    captions = load_captions()
    updated = 0
    total_imgs = 0
    skipped_missing = []

    for c in MANIFEST["courses"]:
        slug = c["slug"]
        ill_dir = ILL_ROOT / slug
        if not ill_dir.is_dir():
            continue
        webps = sorted(p for p in ill_dir.glob("*.webp") if p.is_file())
        if not webps:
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
            skipped_missing.append(slug)
            continue
        raw = main_html.read_text(encoding="utf-8", errors="ignore")
        block = build_gallery_block(slug, webps, captions)
        new_html = insert_block(raw, block, bool(c.get("source_dir")), slug)
        if new_html != raw:
            main_html.write_text(new_html, encoding="utf-8")
            updated += 1
        total_imgs += len(webps)

    print(f"[OK] illustrations injected: {updated} courses updated, {total_imgs} webp images wired, missing_html={skipped_missing}")


if __name__ == "__main__":
    main()
