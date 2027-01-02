#!/usr/bin/env python3
"""
Read-only incremental mirror sync from scratch -> E:\\ZeroToJobHub\\courses\\.
Safety guarantee: NEVER writes, moves, renames, or deletes anything inside scratch_root.
Also offline-ifies the 5 widget HTML copies that reference gstatic Tailwind.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError) as exc:
    print(f"[WARN] stdout/stderr UTF-8 reconfigure unavailable: {exc}", file=sys.__stderr__)

HUB_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = HUB_ROOT / "data" / "courses.manifest.json"

SKIP_DIR_NAMES = {"__pycache__", "target", "历史版本（全30课）"}
SKIP_SUFFIXES = {".pyc", ".dumpstream", ".class"}

WIDGET_PATCHES = {
    "android-framework-course/android_layers.html": {
        "css_rel": "../../assets/vendor/tw-offline.css",
        "title": None,
    },
    "apple-dev-course/swiftui_first_look.html": {
        "css_rel": "../../assets/vendor/tw-offline.css",
        "title": None,
    },
    "embedded-course/mcu_gpio_demo.html": {
        "css_rel": "../../assets/vendor/tw-offline.css",
        "title": "MCU GPIO 引脚与电路互动演示（离线版）",
    },
    "linux-ubuntu-course/widgets/computer_kitchen.html": {
        "css_rel": "../../../assets/vendor/tw-offline.css",
        "title": "电脑厨房：CPU / 内存 / 硬盘互动比喻（离线版）",
    },
    "linux-ubuntu-course/widgets/linux_layers.html": {
        "css_rel": "../../../assets/vendor/tw-offline.css",
        "title": "Linux 系统分层互动图（离线版）",
    },
}


def should_skip(rel_parts: tuple[str, ...], name: str, include_archive: bool) -> bool:
    for part in rel_parts:
        if part in SKIP_DIR_NAMES:
            if include_archive and part == "历史版本（全30课）":
                continue
            return True
    suffix = Path(name).suffix.lower()
    return suffix in SKIP_SUFFIXES


def patch_widget_copy(dst_file: Path, rel_key: str, dry_run: bool) -> bool:
    spec = WIDGET_PATCHES.get(rel_key)
    if not spec:
        return False
    text = dst_file.read_text(encoding="utf-8")
    orig = text
    # Replace gstatic Tailwind script tag with local offline stylesheet
    pattern = re.compile(
        r'<script[^>]+src=["\']https://www\.gstatic\.com/antigravity/web/dev/tailwindcss\.min\.js["\'][^>]*>\s*</script>',
        re.I,
    )
    if pattern.search(text):
        text = pattern.sub(f'<link rel="stylesheet" href="{spec["css_rel"]}" />', text)
    # Add missing <title> cleanly
    if spec["title"] and not re.search(r"<title\b", text, re.I):
        if re.search(r"<head\b[^>]*>", text, re.I):
            text = re.sub(
                r"(<head\b[^>]*>)",
                rf"\1\n<title>{spec['title']}</title>",
                text,
                count=1,
                flags=re.I,
            )
        else:
            text = f"<!DOCTYPE html>\n<html lang=\"zh-CN\"><head><meta charset=\"UTF-8\" /><meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\" /><title>{spec['title']}</title><link rel=\"stylesheet\" href=\"{spec['css_rel']}\" /></head><body>\n{text}\n</body></html>\n"
    if text != orig:
        if not dry_run:
            dst_file.write_text(text, encoding="utf-8")
        return True
    return False


def build_meta_panel_html(course: dict, by_slug: dict[str, dict]) -> str:
    """Build a self-contained, scoped, collapsible drawer injected ONLY into E:\\ZeroToJobHub\\courses\\ copies."""
    import html as _h
    lvl = course.get("prereq_level", "零基础")
    note = course.get("prereq_note", "无需先修基础")
    vbase = course.get("version_baseline", "")
    vdate = course.get("verified_date", "2026-12")
    cls = "ztjh-adv" if lvl == "进阶" else ("ztjh-req" if lvl == "需先修" else "ztjh-zero")
    prefix = "顺手看：" if lvl == "零基础" else "先学："

    pr_links = []
    for pr in course.get("prerequisites", []):
        target = by_slug.get(pr.get("slug", ""))
        if target:
            href = f"../{target['slug']}/{target['main_html']}"
            pr_links.append(f'<a class="ztjh-chip" href="{_h.escape(href, quote=True)}">{prefix}{_h.escape(pr.get("label", target["short_title"]))} →</a>')

    extras_links = [
        f'<a class="ztjh-chip" href="{_h.escape(ex["path"], quote=True)}">{_h.escape(ex["label"])}</a>'
        for ex in course.get("extras", [])
    ]
    official_links = [
        f'<a class="ztjh-chip" href="{_h.escape(l["url"], quote=True)}" target="_blank" rel="noopener noreferrer">{_h.escape(l["label"])} ↗</a>'
        for l in course.get("official_links", [])
    ]
    tips_items = "".join(f"<li>{_esc_md_inline(t)}</li>" for t in course.get("master_tips", []))
    tools_items = "".join(f"<li>{_esc_md_inline(t)}</li>" for t in course.get("master_tools", []))
    pitfall = course.get("master_pitfall", "").strip()
    workflow = course.get("master_workflow", "").strip()

    vbase_html = f" · {_h.escape(vbase)}" if vbase else ""
    pr_chips_html = f'<div class="ztjh-chips">{"".join(pr_links)}</div>' if pr_links else ""
    sections = [
        f'<div class="ztjh-sec"><div class="ztjh-lbl">前置基础</div>'
        f'<p class="ztjh-p"><span class="ztjh-badge {cls}">{_h.escape(lvl)}</span> {_h.escape(note)}'
        f'{vbase_html}</p>'
        f'{pr_chips_html}</div>'
    ]
    if tips_items:
        sections.append(f'<div class="ztjh-sec"><div class="ztjh-lbl">老师傅压箱底绝招</div><ul class="ztjh-ul">{tips_items}</ul></div>')
    if pitfall:
        sections.append(f'<div class="ztjh-sec"><div class="ztjh-lbl">翻车复盘 &amp; 救火顺序</div><p class="ztjh-p">{_esc_md_inline(pitfall)}</p></div>')
    if tools_items:
        wf_html = f'<p class="ztjh-p" style="margin-top:6px"><strong>组合口诀：</strong>{_esc_md_inline(workflow)}</p>' if workflow else ""
        sections.append(f'<div class="ztjh-sec"><div class="ztjh-lbl">随身工具箱</div><ul class="ztjh-ul">{tools_items}</ul>{wf_html}</div>')
    if extras_links:
        sections.append(f'<div class="ztjh-sec"><div class="ztjh-lbl">本课独立演示与速查页</div><div class="ztjh-chips">{"".join(extras_links)}</div></div>')
    if official_links:
        sections.append(f'<div class="ztjh-sec"><div class="ztjh-lbl">官网与权威文档（核验 {_h.escape(vdate)}）</div><div class="ztjh-chips">{"".join(official_links)}</div></div>')

    return (
        "\n<!-- ZTJH_META_PANEL_START -->\n"
        "<style>"
        ".ztjh-meta-root{position:fixed;right:18px;bottom:74px;z-index:2147483000;font-family:system-ui,-apple-system,'Segoe UI','Microsoft YaHei',sans-serif}"
        ".ztjh-meta-btn{border:1px solid rgba(15,23,42,.18);border-radius:999px;padding:9px 14px;background:#0f172a;color:#fff;font-size:13px;font-weight:700;cursor:pointer;box-shadow:0 8px 24px rgba(15,23,42,.24);display:inline-flex;align-items:center;gap:6px}"
        ".ztjh-meta-btn:hover{filter:brightness(1.12)}"
        ".ztjh-meta-drawer{display:none;position:fixed;right:18px;bottom:120px;width:min(420px,calc(100vw - 32px));max-height:70dvh;overflow-y:auto;background:#fff;color:#0f172a;border:1px solid #cbd5e1;border-radius:14px;box-shadow:0 18px 46px rgba(15,23,42,.26);padding:14px 16px;text-align:left;line-height:1.55}"
        ".ztjh-meta-root.open .ztjh-meta-drawer{display:block}"
        ".ztjh-hd{display:flex;justify-content:space-between;align-items:center;padding-bottom:8px;margin-bottom:10px;border-bottom:1px solid #e2e8f0;font-size:14px;font-weight:800}"
        ".ztjh-x{border:none;background:transparent;font-size:16px;cursor:pointer;color:inherit;padding:2px 6px}"
        ".ztjh-sec{margin-bottom:12px}.ztjh-sec:last-child{margin-bottom:0}"
        ".ztjh-lbl{font-size:12px;font-weight:800;color:#475569;margin-bottom:4px;letter-spacing:.02em}"
        ".ztjh-p{margin:0 0 6px;font-size:13px}"
        ".ztjh-ul{margin:0;padding-left:18px;font-size:12.8px}.ztjh-ul li{margin:4px 0}"
        ".ztjh-chips{display:flex;flex-wrap:wrap;gap:6px}"
        ".ztjh-chip{display:inline-block;padding:4px 9px;border-radius:999px;font-size:12px;font-weight:600;text-decoration:none;border:1px solid #cbd5e1;background:#f8fafc;color:#0369a1}"
        ".ztjh-chip:hover{border-color:#0284c7}"
        ".ztjh-badge{display:inline-block;padding:1px 8px;border-radius:999px;font-size:11.5px;font-weight:700}"
        ".ztjh-zero{background:#dcfce7;color:#047857}.ztjh-req{background:#fef3c7;color:#b45309}.ztjh-adv{background:#ede9fe;color:#6d28d9}"
        "html[data-theme='dark'] .ztjh-meta-drawer,html.dark .ztjh-meta-drawer,body.theme-dark .ztjh-meta-drawer{background:#0f172a;color:#e2e8f0;border-color:#334155}"
        "html[data-theme='dark'] .ztjh-hd,html.dark .ztjh-hd,body.theme-dark .ztjh-hd{border-color:#334155}"
        "html[data-theme='dark'] .ztjh-lbl,html.dark .ztjh-lbl,body.theme-dark .ztjh-lbl{color:#94a3b8}"
        "html[data-theme='dark'] .ztjh-chip,html.dark .ztjh-chip,body.theme-dark .ztjh-chip{background:#1e293b;border-color:#475569;color:#7dd3fc}"
        "html[data-theme='dark'] .ztjh-meta-btn,html.dark .ztjh-meta-btn,body.theme-dark .ztjh-meta-btn{background:#2563eb;border-color:rgba(255,255,255,.2)}"
        "@media print{.ztjh-meta-root{display:none!important}}"
        "</style>"
        '<div class="ztjh-meta-root" id="ztjhMetaRoot">'
        '<div class="ztjh-meta-drawer" role="dialog" aria-label="本课资料与老师傅绝招">'
        '<div class="ztjh-hd"><span>本课资料 · 老师傅绝招</span><button type="button" class="ztjh-x" id="ztjhMetaClose" aria-label="关闭">✕</button></div>'
        + "".join(sections)
        + "</div>"
        '<button type="button" class="ztjh-meta-btn" id="ztjhMetaToggle">本课资料 · 老师傅</button>'
        "</div>"
        "<script>(function(){var r=document.getElementById('ztjhMetaRoot'),b=document.getElementById('ztjhMetaToggle'),x=document.getElementById('ztjhMetaClose');if(!r||!b)return;b.addEventListener('click',function(e){e.stopPropagation();r.classList.toggle('open');});if(x)x.addEventListener('click',function(){r.classList.remove('open');});document.addEventListener('click',function(e){if(!r.contains(e.target))r.classList.remove('open');});})();</script>"
        "\n<!-- ZTJH_META_PANEL_END -->\n"
    )


def inject_meta_panel(dst_file: Path, course: dict, by_slug: dict[str, dict], dry_run: bool) -> bool:
    """Idempotently inject or refresh ZTJH_META_PANEL inside a mirrored main HTML copy."""
    text = dst_file.read_text(encoding="utf-8")
    snippet = build_meta_panel_html(course, by_slug)
    pat = re.compile(r"\n?<!-- ZTJH_META_PANEL_START -->.*?<!-- ZTJH_META_PANEL_END -->\n?", re.S)
    if pat.search(text):
        new_text = pat.sub(lambda _: snippet, text)
    elif re.search(r"</body>", text, re.I):
        new_text = re.sub(r"</body>", lambda _: snippet + "</body>", text, count=1, flags=re.I)
    else:
        return False
    if new_text != text:
        if not dry_run:
            dst_file.write_text(new_text, encoding="utf-8")
        return True
    return False


# Mirrors whose JS directly overwrites main.innerHTML (keep ZTJH_MASTER_END outside <main>).
MASTER_END_OUTSIDE_WRAP = {
    "embedded-course": ("310px", "861px", "960px"),     # sidebar-w, min-width bp, max-width
    "postgresql-course": ("320px", "901px", "970px"),
}
MASTER_END_AFTER_MAIN = {
    "apple-dev-course": "860px",  # </main> sits inside .main (already offset by --sidebar-w)
}


def _esc_md_inline(raw: str) -> str:
    """Escape HTML then turn simple `code` and **bold** spans into clean HTML."""
    import html as _h
    placeholders: list[str] = []

    def _stash(m: re.Match[str]) -> str:
        placeholders.append(f"<code>{_h.escape(m.group(1))}</code>")
        return f"\x00C{len(placeholders) - 1}\x00"

    s = re.sub(r"`([^`]+)`", _stash, raw)
    s = _h.escape(s, quote=False)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    for i, repl in enumerate(placeholders):
        s = s.replace(f"\x00C{i}\x00", repl)
    return s


def build_master_end_html(course: dict) -> str:
    """Build visible inline master-craftsman section injected ONLY into E:\\ZeroToJobHub\\courses\\ mirror copies."""
    import html as _h
    slug = course["slug"]
    tips = course.get("master_tips", [])
    tools = course.get("master_tools", [])
    pitfall = course.get("master_pitfall", "").strip()
    workflow = course.get("master_workflow", "").strip()
    if not (tips or tools or pitfall or workflow):
        return ""

    extra_css = ""
    if slug in MASTER_END_OUTSIDE_WRAP:
        sw, bp, mw = MASTER_END_OUTSIDE_WRAP[slug]
        extra_css = (
            f"@media (min-width:{bp}){{.ztjh-me-wrap{{padding-left:calc({sw} + 28px);padding-right:28px}}}}"
            f".ztjh-me-inner{{max-width:{mw};margin:0 auto}}"
        )
    elif slug in MASTER_END_AFTER_MAIN:
        mw = MASTER_END_AFTER_MAIN[slug]
        extra_css = f".ztjh-me-inner{{max-width:{mw};margin:0 auto}}"
    else:
        extra_css = ".ztjh-me-wrap{padding:0}.ztjh-me-inner{max-width:100%}"

    tips_li = "".join(f"<li>{_esc_md_inline(t)}</li>" for t in tips)
    tools_li = "".join(f"<li>{_esc_md_inline(t)}</li>" for t in tools)
    pit_html = (
        f'<div class="ztjh-me-blk"><h3 class="ztjh-me-h3">二、新人最常「交学费」翻车复盘 &amp; 标准救火顺序</h3>'
        f'<div class="ztjh-me-callout ztjh-me-warn">{_esc_md_inline(pitfall)}</div></div>'
        if pitfall else ""
    )
    wf_html = f'<div class="ztjh-me-callout ztjh-me-tip"><strong>组合用法口诀：</strong>{_esc_md_inline(workflow)}</div>' if workflow else ""

    return (
        "\n<!-- ZTJH_MASTER_END_START -->\n"
        "<style>"
        ".ztjh-me-wrap{box-sizing:border-box;width:100%;padding:0 20px 28px;margin-top:32px;clear:both;font-family:system-ui,-apple-system,'Segoe UI','Microsoft YaHei',sans-serif}"
        ".ztjh-me-card{background:linear-gradient(180deg,#fffbf2 0%,#ffffff 100%);color:#1e293b;border:1px solid #f0d7a8;border-left:5px solid #d97706;border-radius:14px;padding:24px 26px;box-shadow:0 8px 26px rgba(15,23,42,.06);line-height:1.72;text-align:left}"
        ".ztjh-me-badge{display:inline-block;padding:2px 10px;border-radius:999px;background:#fef3c7;color:#92400e;font-size:12px;font-weight:700;margin-bottom:8px;letter-spacing:.02em}"
        ".ztjh-me-h2{margin:0 0 14px;font-size:21px;line-height:1.35;font-weight:800;color:#0f172a;border:none;padding:0}"
        ".ztjh-me-blk{margin-top:16px}"
        ".ztjh-me-h3{margin:0 0 8px;font-size:15.5px;font-weight:800;color:#92400e;border:none;padding:0}"
        ".ztjh-me-ol,.ztjh-me-ul{margin:0;padding-left:22px;font-size:14.5px}"
        ".ztjh-me-ol li,.ztjh-me-ul li{margin:6px 0}"
        ".ztjh-me-card code{background:#f1f5f9;color:#0f172a;padding:1px 6px;border-radius:5px;font-size:.9em;font-family:ui-monospace,SFMono-Regular,Consolas,monospace}"
        ".ztjh-me-callout{margin-top:8px;padding:11px 14px;border-radius:10px;font-size:14.2px}"
        ".ztjh-me-warn{background:#fef2f2;border:1px solid #fecaca;color:#7f1d1d}"
        ".ztjh-me-tip{background:#f0f9ff;border:1px solid #bae6fd;color:#0c4a6e}"
        ".ztjh-me-ok{background:#ecfdf5;border:1px solid #a7f3d0;color:#064e3b}"
        "html[data-theme='sepia'] .ztjh-me-card{background:#fbf5e6;border-color:#d8c398;color:#2e2518}"
        "html[data-theme='dark'] .ztjh-me-card,html.dark .ztjh-me-card,body.theme-dark .ztjh-me-card{background:linear-gradient(180deg,#1e1b16 0%,#111827 100%);color:#e2e8f0;border-color:#78350f;border-left-color:#f59e0b}"
        "html[data-theme='dark'] .ztjh-me-h2,html.dark .ztjh-me-h2,body.theme-dark .ztjh-me-h2{color:#fef3c7}"
        "html[data-theme='dark'] .ztjh-me-h3,html.dark .ztjh-me-h3,body.theme-dark .ztjh-me-h3{color:#fcd34d}"
        "html[data-theme='dark'] .ztjh-me-badge,html.dark .ztjh-me-badge,body.theme-dark .ztjh-me-badge{background:#451a03;color:#fde68a}"
        "html[data-theme='dark'] .ztjh-me-card code,html.dark .ztjh-me-card code,body.theme-dark .ztjh-me-card code{background:#1e293b;color:#93c5fd}"
        "html[data-theme='dark'] .ztjh-me-warn,html.dark .ztjh-me-warn,body.theme-dark .ztjh-me-warn{background:rgba(127,29,29,.28);border-color:#7f1d1d;color:#fecaca}"
        "html[data-theme='dark'] .ztjh-me-tip,html.dark .ztjh-me-tip,body.theme-dark .ztjh-me-tip{background:rgba(12,74,110,.32);border-color:#0369a1;color:#bae6fd}"
        "html[data-theme='dark'] .ztjh-me-ok,html.dark .ztjh-me-ok,body.theme-dark .ztjh-me-ok{background:rgba(6,78,59,.3);border-color:#047857;color:#a7f3d0}"
        + extra_css +
        "@media print{.ztjh-me-wrap{padding:0!important;margin-top:18px;break-inside:avoid}.ztjh-me-card{box-shadow:none}}"
        "</style>"
        '<section class="ztjh-me-wrap" id="ztjhMasterSection" aria-label="老师傅压箱底实战手册">'
        '<div class="ztjh-me-inner"><div class="ztjh-me-card">'
        '<span class="ztjh-me-badge">师父真传 · ' + _h.escape(course.get("short_title", course.get("title", ""))) + '</span>'
        '<h2 class="ztjh-me-h2">老师傅压箱底：实战绝招与随身工具箱</h2>'
        '<div class="ztjh-me-blk"><h3 class="ztjh-me-h3">一、一线老师傅 3 条保命 / 提效绝招</h3><ol class="ztjh-me-ol">' + tips_li + '</ol></div>'
        + pit_html +
        '<div class="ztjh-me-blk"><h3 class="ztjh-me-h3">三、随身工具箱与老手组合口诀</h3><ul class="ztjh-me-ul">' + tools_li + '</ul>' + wf_html + '</div>'
        '</div></div></section>'
        "\n<!-- ZTJH_MASTER_END_END -->\n"
    )


def inject_master_end(dst_file: Path, course: dict, dry_run: bool) -> bool:
    """Idempotently inject visible inline ZTJH_MASTER_END section ONLY into E:\\ZeroToJobHub\\courses\\ mirror copies."""
    text = dst_file.read_text(encoding="utf-8")
    snippet = build_master_end_html(course)
    if not snippet:
        return False
    pat = re.compile(r"\n?<!-- ZTJH_MASTER_END_START -->.*?<!-- ZTJH_MASTER_END_END -->\n?", re.S)
    # Remove any old block first so placement stays exact if strategy changed
    stripped = pat.sub("", text)
    slug = course["slug"]
    if slug in MASTER_END_OUTSIDE_WRAP:
        m = re.search(r"</main>\s*</div>", stripped, re.I)
        if not m:
            return False
        new_text = stripped[:m.end()] + snippet + stripped[m.end():]
    elif slug in MASTER_END_AFTER_MAIN:
        m = re.search(r"</main>", stripped, re.I)
        if not m:
            return False
        new_text = stripped[:m.end()] + snippet + stripped[m.end():]
    else:
        m = re.search(r"</main>", stripped, re.I)
        if not m:
            return False
        new_text = stripped[:m.start()] + snippet + stripped[m.start():]
    if new_text != text:
        if not dry_run:
            dst_file.write_text(new_text, encoding="utf-8")
        return True
    return False


def inject_unified_theme(dst_file: Path, dry_run: bool) -> bool:
    """Idempotently inject shared unified-theme.css right before </head>."""
    snippet = (
        '\n<!-- ZTJH_THEME_START -->\n'
        '<link rel="stylesheet" href="../../assets/course-runtime/unified-theme.css?v=21" />\n'
        '<script src="../../assets/course-runtime/reader-chrome.js?v=13" defer></script>\n'
        '<!-- ZTJH_THEME_END -->\n'
    )
    text = dst_file.read_text(encoding="utf-8")
    pat = re.compile(r"\n?<!-- ZTJH_THEME_START -->.*?<!-- ZTJH_THEME_END -->\n?", re.S)
    stripped = pat.sub("", text)
    m = re.search(r"</head>", stripped, re.I)
    if not m:
        return False
    new_text = stripped[:m.start()] + snippet + stripped[m.start():]
    if new_text != text:
        if not dry_run:
            dst_file.write_text(new_text, encoding="utf-8")
        return True
    return False


def inject_highlighter(dst_file: Path, dry_run: bool) -> bool:
    """Idempotently inject shared offline syntax highlighter ref before </body>."""
    hl_path = HUB_ROOT / "assets" / "course-runtime" / "code_highlight.js"
    if not hl_path.exists():
        return False
    snippet = '\n<!-- ZTJH_HL_START -->\n<script src="../../assets/course-runtime/code_highlight.js"></script>\n<!-- ZTJH_HL_END -->\n'
    text = dst_file.read_text(encoding="utf-8")
    pat = re.compile(r"\n?<!-- ZTJH_HL_START -->.*?<!-- ZTJH_HL_END -->\n?", re.S)
    stripped = pat.sub("", text)
    m = re.search(r"</body>", stripped, re.I)
    if not m:
        return False
    new_text = stripped[:m.start()] + snippet + stripped[m.start():]
    if new_text != text:
        if not dry_run:
            dst_file.write_text(new_text, encoding="utf-8")
        return True
    return False


def inject_order_badges(dst_file: Path, dry_run: bool) -> bool:
    """Idempotently inject shared offline lesson order badges ref (① ② ③ ...) before </body>."""
    op = HUB_ROOT / "assets" / "course-runtime" / "lesson_order_badges.js"
    if not op.exists():
        return False
    snippet = '\n<!-- ZTJH_ORDER_START -->\n<script src="../../assets/course-runtime/lesson_order_badges.js"></script>\n<!-- ZTJH_ORDER_END -->\n'
    text = dst_file.read_text(encoding="utf-8")
    pat = re.compile(r"\n?<!-- ZTJH_ORDER_START -->.*?<!-- ZTJH_ORDER_END -->\n?", re.S)
    stripped = pat.sub("", text)
    m = re.search(r"</body>", stripped, re.I)
    if not m:
        return False
    new_text = stripped[:m.start()] + snippet + stripped[m.start():]
    if new_text != text:
        if not dry_run:
            dst_file.write_text(new_text, encoding="utf-8")
        return True
    return False


def strip_notes_boxes(dst_file: Path, slug: str, dry_run: bool) -> bool:
    """Remove per-lesson '📝 我的学习笔记' .notes-box widgets from mirrored HTML copies (idempotent)."""
    if slug not in ("android-framework-course", "apple-dev-course", "postgresql-course"):
        return False
    text = dst_file.read_text(encoding="utf-8")
    new_text = text
    if slug == "android-framework-course":
        new_text = re.sub(
            r"const notesHtml = showNotes \? `\s*<div class=\"notes-box\">.*?</div>` : '';",
            "const notesHtml = '';",
            new_text,
            flags=re.S,
        )
        new_text = re.sub(
            r"\n\s*<button type=\"button\" class=\"btn\" onclick=\"openSync\(\)\">我的笔记 \(\$\{noteCnt\} 课\)</button>",
            "",
            new_text,
        )
        new_text = re.sub(r"\$\{hasNote \? '<span class=\"note-dot\"[^>]*>📝</span>' : ''\}", "", new_text)
    elif slug == "apple-dev-course":
        new_text = re.sub(
            r"\n\s*'<div class=\"stat-box\"><div class=\"num\">' \+ notesCount \+ ' 篇</div><div class=\"lbl\">我的课堂笔记</div></div>' \+",
            "",
            new_text,
        )
        new_text = re.sub(
            r"\n\s*\(standalone \? \(\s*'<div class=\"notes-box\">'.*?</div>'\s*\) : ''\) \+",
            "",
            new_text,
            flags=re.S,
        )
    elif slug == "postgresql-course":
        new_text = re.sub(
            r"const notesBlock =\s*`<div class=\"notes-box\">`.*?`</div>`;",
            'const notesBlock = "";',
            new_text,
            flags=re.S,
        )
    if new_text != text:
        if not dry_run:
            dst_file.write_text(new_text, encoding="utf-8")
        return True
    return False


def main() -> None:
    parser = argparse.ArgumentParser(description="Read-only sync of scratch IT tutorials into ZeroToJobHub.")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without copying files.")
    parser.add_argument("--include-archive", action="store_true", help="Also copy archived versions (e.g. Cocos 30-lesson archive).")
    args = parser.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    scratch_root = Path(manifest["scratch_root"]).resolve()
    courses_root = Path(manifest["courses_root"]).resolve()

    # Safety assertion: destination must stay strictly inside E:\ZeroToJobHub\courses
    if courses_root != (HUB_ROOT / "courses").resolve():
        raise RuntimeError(f"Refusing to sync to unexpected destination: {courses_root}")

    if not scratch_root.exists():
        raise FileNotFoundError(f"Scratch root not found: {scratch_root}")

    registered_src = set()
    by_slug = {c["slug"]: c for c in manifest["courses"]}
    copied = 0
    skipped = 0
    unchanged = 0
    patched = 0
    meta_patched = 0
    master_end_patched = 0

    for course in manifest["courses"]:
        src_name = course.get("source_dir")
        if not src_name:
            continue  # Native hobby course already lives in E:\ZeroToJobHub\courses
        registered_src.add(src_name)
        src_dir = (scratch_root / src_name).resolve()
        dst_dir = (courses_root / course["slug"]).resolve()

        # Double-check paths
        assert scratch_root in src_dir.parents, f"Source outside scratch_root: {src_dir}"
        assert courses_root in dst_dir.parents, f"Destination outside courses_root: {dst_dir}"

        if not src_dir.exists():
            print(f"[WARN] Missing source dir: {src_dir}", file=sys.stderr)
            continue

        for dirpath, dirnames, filenames in os.walk(src_dir):
            cur = Path(dirpath)
            rel_dir = cur.relative_to(src_dir)
            # Prune skipped directories in place (read-only walk)
            dirnames[:] = [
                d for d in sorted(dirnames)
                if not should_skip(rel_dir.parts + (d,), "", args.include_archive)
            ]
            for fname in sorted(filenames):
                if should_skip(rel_dir.parts, fname, args.include_archive):
                    skipped += 1
                    continue
                src_file = cur / fname
                dst_file = dst_dir / rel_dir / fname
                need_copy = True
                if dst_file.exists():
                    s_stat = src_file.stat()
                    d_stat = dst_file.stat()
                    # Re-copy if size differs or source is newer (widget & main HTML copies may have been patched locally)
                    rel_key = f"{course['slug']}/{(rel_dir / fname).as_posix()}"
                    is_main_html = (rel_dir / fname).as_posix() == course["main_html"]
                    if rel_key in WIDGET_PATCHES or is_main_html:
                        need_copy = s_stat.st_mtime > d_stat.st_mtime + 1.0
                    elif s_stat.st_size == d_stat.st_size and abs(s_stat.st_mtime - d_stat.st_mtime) < 1.0:
                        need_copy = False
                if need_copy:
                    if not args.dry_run:
                        dst_file.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(src_file, dst_file)
                    copied += 1
                else:
                    unchanged += 1

                rel_key = f"{course['slug']}/{(rel_dir / fname).as_posix()}"
                if rel_key in WIDGET_PATCHES and dst_file.exists():
                    if patch_widget_copy(dst_file, rel_key, args.dry_run):
                        patched += 1
                elif rel_key in WIDGET_PATCHES and args.dry_run:
                    patched += 1
                if rel_key == "c-zero-to-job/cheatsheet.html" and dst_file.exists():
                    inject_highlighter(dst_file, args.dry_run)
                if (rel_dir / fname).as_posix() == course["main_html"] and dst_file.exists():
                    strip_notes_boxes(dst_file, course["slug"], args.dry_run)
                    inject_unified_theme(dst_file, args.dry_run)
                    inject_highlighter(dst_file, args.dry_run)
                    inject_order_badges(dst_file, args.dry_run)
                    if inject_meta_panel(dst_file, course, by_slug, args.dry_run):
                        meta_patched += 1
                    if inject_master_end(dst_file, course, args.dry_run):
                        master_end_patched += 1

    # Detect unregistered new folders in scratch
    actual_dirs = {p.name for p in scratch_root.iterdir() if p.is_dir()}
    new_dirs = sorted(actual_dirs - registered_src)
    mode = "DRY-RUN" if args.dry_run else "SYNC DONE"
    print(f"[{mode}] copied={copied}, unchanged={unchanged}, skipped={skipped}, widgets_patched={patched}, meta_panels_patched={meta_patched}, master_ends_patched={master_end_patched}")
    if new_dirs:
        print(f"[INFO] Unregistered directories found in scratch: {new_dirs}")


if __name__ == "__main__":
    main()
