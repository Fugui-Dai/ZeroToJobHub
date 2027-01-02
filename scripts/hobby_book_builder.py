#!/usr/bin/env python3
"""
Reusable zero-dependency course builder for ZeroToJobHub hobby & career textbooks.
Reads course.json + chapters/*.md + optional widgets/*.html and outputs:
  1. Single-file complete Markdown textbook (.md)
  2. Single-file 100% offline interactive HTML textbook (.html)
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path


HUB_SCRIPTS_DIR = Path(__file__).resolve().parent
HUB_RUNTIME_DIR = HUB_SCRIPTS_DIR.parent / "assets" / "course-runtime"


def _load_highlighter_js() -> str:
    """Load the zero-dependency offline syntax highlighter (used by --standalone mode)."""
    hp = HUB_RUNTIME_DIR / "code_highlight.js"
    return hp.read_text(encoding="utf-8").strip() if hp.exists() else ""


def _load_order_js() -> str:
    """Load the zero-dependency offline lesson-order badge script (used by --standalone mode)."""
    op = HUB_RUNTIME_DIR / "lesson_order_badges.js"
    return op.read_text(encoding="utf-8").strip() if op.exists() else ""


def _clean_latex_expr(expr: str) -> str:
    """Convert common LaTeX math tokens into clean offline Unicode/HTML readable by zero-foundation learners."""
    s = expr.strip()
    # Unwrap \text{...} / \mathrm{...} / \mathbf{...} / \operatorname{...}
    for _ in range(4):
        s2 = re.sub(r"\\(?:text|mathrm|mathbf|textbf|operatorname)\{([^{}]*)\}", r"\1", s)
        if s2 == s:
            break
        s = s2
    # Convert \sqrt{A} -> √(A) before \frac so nested \frac{...}{\sqrt{...}} works cleanly
    for _ in range(4):
        s2 = re.sub(r"\\sqrt\{([^{}]*)\}", r"√(\1)", s)
        if s2 == s:
            break
        s = s2
    # Convert \frac{A}{B} -> (A) ÷ (B) cleanly
    for _ in range(4):
        s2 = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"(\1) ÷ (\2)", s)
        if s2 == s:
            break
        s = s2
    repl = [
        (r"\Longleftrightarrow", "⟺"),
        (r"\Leftrightarrow", "⇔"),
        (r"\leftrightarrow", "↔"),
        (r"\Rightarrow", "⇒"),
        (r"\rightarrow", "→"),
        (r"\leftarrow", "←"),
        (r"\to", "→"),
        (r"\times", "×"),
        (r"\cdot", "·"),
        (r"\div", "÷"),
        (r"\pm", "±"),
        (r"\approx", "≈"),
        (r"\neq", "≠"),
        (r"\leq", "≤"),
        (r"\geq", "≥"),
        (r"\le", "≤"),
        (r"\ge", "≥"),
        (r"\Delta", "Δ"),
        (r"\Omega", "Ω"),
        (r"\alpha", "α"),
        (r"\beta", "β"),
        (r"\gamma", "γ"),
        (r"\theta", "θ"),
        (r"\lambda", "λ"),
        (r"\mu", "μ"),
        (r"\pi", "π"),
        (r"\sigma", "σ"),
        (r"\omega", "ω"),
        (r"\partial", "∂"),
        (r"\nabla", "∇"),
        (r"\sum", "Σ"),
        (r"\infty", "∞"),
        (r"\in", "∈"),
        (r"\ldots", "…"),
        (r"\cdots", "…"),
        (r"\dots", "…"),
        (r"\%", "%"),
        (r"\,", " "),
        (r"\;", " "),
        (r"\quad", "  "),
        (r"\left", ""),
        (r"\right", ""),
    ]
    for k, v in repl:
        s = s.replace(k, v)
    s = re.sub(r"\^\{([^{}]+)\}", r"^\1", s)
    s = re.sub(r"_\{([^{}]+)\}", r"_\1", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def format_inline(raw: str) -> str:
    """Convert inline Markdown safely to HTML."""
    placeholders: list[str] = []

    def stash(snippet: str) -> str:
        idx = len(placeholders)
        placeholders.append(snippet)
        return f"\x00PH{idx}\x00"

    def repl_code(m: re.Match[str]) -> str:
        code = m.group(1)
        esc = html.escape(code)
        badge_map = {
            "【零基础必修】": "badge badge-core",
            "【核心必学】": "badge badge-core",
            "【进阶精通】": "badge badge-plus",
            "【求职考证】": "badge badge-career",
            "【看方向选学】": "badge badge-opt",
        }
        if code in badge_map:
            return stash(f'<span class="{badge_map[code]}">{esc}</span>')
        return stash(f"<code>{esc}</code>")

    text = re.sub(r"`([^`]+)`", repl_code, raw)
    # Render inline $$...$$ or $...$ LaTeX cleanly offline
    text = re.sub(
        r"\$\$([^$\n]+)\$\$",
        lambda m: stash(f'<span class="formula-inline">{html.escape(_clean_latex_expr(m.group(1)))}</span>'),
        text,
    )
    text = re.sub(
        r"(?<!\$)\$(?!\s)(?!\d)([^$\n\u4e00-\u9fff]{1,80}?)(?<!\s)\$(?!\$)",
        lambda m: stash(f'<span class="formula-inline">{html.escape(_clean_latex_expr(m.group(1)))}</span>'),
        text,
    )
    text = re.sub(
        r"(?<!\$)\$(?!\s)(?!\d)([^$\n]*\\(?:text|frac|sqrt|times|approx|cdot|mathbf|mathrm|operatorname)[^$\n]*)(?<!\s)\$(?!\$)",
        lambda m: stash(f'<span class="formula-inline">{html.escape(_clean_latex_expr(m.group(1)))}</span>'),
        text,
    )
    # Preserve the explicitly safe merge separator used by Markdown chapter files.
    text = re.sub(
        r'<hr\s+class=["\']ztjh-merge-sep["\']\s*/?>',
        lambda _: stash('<hr class="ztjh-merge-sep" />'),
        text,
        flags=re.I,
    )
    # Preserve safe intentional inline formatting tags (e.g. <br> inside tables) without unescaping HTML tutorial code
    text = re.sub(r"<br\s*/?>", lambda _: stash("<br />"), text, flags=re.I)
    text = re.sub(
        r"<(strong|b|em|i|code)>([^<\n]+)</\1>",
        lambda m: stash(f"<{m.group(1).lower()}>{html.escape(m.group(2), quote=False)}</{m.group(1).lower()}>"),
        text,
        flags=re.I,
    )
    text = html.escape(text, quote=False)

    def repl_link(m: re.Match[str]) -> str:
        label, url = m.group(1), m.group(2).strip()
        if url.startswith(("https://", "http://", "#", "./", "../")):
            safe_url = html.escape(url, quote=True)
            ext = ' target="_blank" rel="noopener noreferrer"' if url.startswith("http") else ""
            return f'<a href="{safe_url}"{ext}>{label}</a>'
        return m.group(0)

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", text)

    for idx, snippet in enumerate(placeholders):
        text = text.replace(f"\x00PH{idx}\x00", snippet)
    return text


def detect_tag(title: str) -> str:
    if "【求职考证】" in title:
        return "career"
    if "【进阶精通】" in title:
        return "plus"
    if "【看方向选学】" in title:
        return "opt"
    return "core"


def strip_badges(title: str) -> str:
    t = re.sub(r"`([^`]+)`", r"\1", title)
    t = re.sub(r"\*\*([^*]+)\*\*", r"\1", t)
    t = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"\1", t)
    t = re.sub(r"【(?:零基础必修|核心必学|进阶精通|求职考证|看方向选学)】", "", t)
    return re.sub(r"\s+", " ", t).strip()


_ROOT_THEME_SEL_RE = re.compile(
    r"^(?P<head>"
    r"(?:html|body|:root)(?:\[[^\]]+\]|\.[A-Za-z0-9_-]+|:not\([^)]*\)|:root)*"
    r"|\[data-(?:theme|ui-theme)[^\]]*\]"
    r"|\.(?:dark|theme-dark|theme-light)(?=\s|>|$)"
    r")(?P<rest>.*)$"
)


def _rewrite_widget_selector(s: str, scope: str) -> str:
    """Keep html/body/:root/[data-theme] qualifiers BEFORE #widget-<id> so dark mode actually matches."""
    if s in ("body", "html", ":root"):
        return scope
    if s.startswith("body ") or s.startswith("html ") or s.startswith(":root "):
        return f"{scope} {s.split(' ', 1)[1].strip()}"
    m = _ROOT_THEME_SEL_RE.match(s)
    if m:
        head = m.group("head").strip()
        rest = m.group("rest").strip()
        # Only hoist when head carries a theme/state qualifier (not plain html/body/:root)
        if head not in ("html", "body", ":root"):
            # Collapse redundant trailing "body" right after html[data-theme="..."]
            if rest == "body":
                rest = ""
            elif rest.startswith("body "):
                rest = rest[5:].strip()
            elif rest.startswith("body>"):
                rest = rest[4:].strip()
            if rest:
                return f"{head} {scope} {rest}"
            return f"{head} {scope}"
    return f"{scope} {s}"


def _scope_css_block(css_text: str, scope: str) -> str:
    """Prefix CSS selectors inside a widget stylesheet so global rules never leak while preserving theme selectors."""
    out: list[str] = []
    i = 0
    n = len(css_text)
    while i < n:
        brace = css_text.find("{", i)
        if brace == -1:
            out.append(css_text[i:])
            break
        header = css_text[i:brace].strip()
        # Strip leading comments from selector header if any
        header_clean = re.sub(r"/\*[\s\S]*?\*/", "", header).strip()
        # Find matching closing brace
        depth = 1
        j = brace + 1
        while j < n and depth > 0:
            if css_text[j] == "{":
                depth += 1
            elif css_text[j] == "}":
                depth -= 1
            j += 1
        body = css_text[brace + 1 : j - 1]
        if header_clean.startswith("@media") or header_clean.startswith("@supports"):
            out.append(f"{header_clean}{{{_scope_css_block(body, scope)}}}")
        elif header_clean.startswith("@"):
            out.append(f"{header_clean}{{{body}}}")
        else:
            sels = []
            for raw_sel in header_clean.split(","):
                s = raw_sel.strip()
                if not s:
                    continue
                sels.append(_rewrite_widget_selector(s, scope))
            if sels:
                out.append(f"{', '.join(sels)}{{{body}}}")
        i = j
    return "\n".join(out)


def normalize_widget_html(raw: str, wid: str) -> str:
    """Unwrap standalone <!doctype html> widgets, scope CSS under #widget-<wid>, and add fallback dark-mode rules."""
    scripts: list[str] = []

    def _protect_script(match: re.Match[str]) -> str:
        token = f"<!--__ZTJH_SCRIPT_BLOCK_{len(scripts)}__-->"
        scripts.append(match.group(0))
        return token

    protected = re.sub(r"(?is)<script\b[^>]*>.*?</script>", _protect_script, raw)

    def _restore_scripts(html_text: str) -> str:
        for index, script in enumerate(scripts):
            html_text = html_text.replace(f"<!--__ZTJH_SCRIPT_BLOCK_{index}__-->", script)
        return html_text

    low = protected.lower()
    if "<!doctype" not in low and "<html" not in low:
        out = re.sub(r"<h1(\b[^>]*)>([\s\S]*?)</h1>", r"<h2\1>\2</h2>", protected, flags=re.I)
        return _restore_scripts(out)
    scope = f"#widget-{wid}"
    raw_css_parts: list[str] = []
    styles: list[str] = []
    head_m = re.search(r"(?is)<head\b[^>]*>(.*?)</head>", protected)
    if head_m:
        for sm in re.finditer(r"(?is)<style\b[^>]*>(.*?)</style>", head_m.group(1)):
            raw_css_parts.append(sm.group(1))
            styles.append(_scope_css_block(sm.group(1), scope))
    body_m = re.search(r"(?is)<body\b[^>]*>(.*?)</body>", protected)
    body_html = body_m.group(1).strip() if body_m else protected
    # Demote widget <h1> to <h2> so each course page keeps a single semantic <h1>
    body_html = re.sub(r"<h1(\b[^>]*)>([\s\S]*?)</h1>", r"<h2\1>\2</h2>", body_html, flags=re.I)
    # Scope any inline <style> left inside body too
    def _scope_inline(m):
        raw_css_parts.append(m.group(1))
        return f"<style>{_scope_css_block(m.group(1), scope)}</style>"
    body_html = re.sub(r"(?is)<style\b[^>]*>(.*?)</style>", _scope_inline, body_html)

    combined_css = "\n".join(raw_css_parts)
    has_native_dark = bool(re.search(
        r"data-theme\s*=\s*['\"]?dark|prefers-color-scheme\s*:\s*dark|\.theme-dark\b|html\.dark\b",
        combined_css,
        re.I,
    ))
    base_css = f"{scope}{{border-radius:12px;overflow:hidden;padding:0;margin:0;background:transparent}}"
    if has_native_dark:
        # Widget ships its own dark palette — do NOT stomp its custom tokens/badges with !important slate overrides.
        dark_css = base_css
    else:
        dark_css = (
            f"{base_css}\n"
            f"html[data-theme='dark'] {scope} .wrap,html[data-theme='dark'] {scope} .card,"
            f"html[data-theme='dark'] {scope} .panel,html[data-theme='dark'] {scope} .box,"
            f"html[data-theme='dark'] {scope} .step,html[data-theme='dark'] {scope} .calc-box,"
            f"html[data-theme='dark'] {scope} .k,html[data-theme='dark'] {scope} .kpi,"
            f"html[data-theme='dark'] {scope} .tip,html[data-theme='dark'] {scope} .state,"
            f"html[data-theme='dark'] {scope} .node:not(.on),html[data-theme='dark'] {scope} .g,"
            f"html[data-theme='dark'] {scope} label.item{{"
            "background:#1e293b!important;color:#e2e8f0!important;border-color:#334155!important}\n"
            f"html[data-theme='dark'] {scope} .res,html[data-theme='dark'] {scope} .detail,"
            f"html[data-theme='dark'] {scope} .out,html[data-theme='dark'] {scope} .note,"
            f"html[data-theme='dark'] {scope} .result,html[data-theme='dark'] {scope} .summary{{"
            "background:#0f172a!important;color:#e2e8f0!important;border-color:#334155!important}\n"
            f"html[data-theme='dark'] {scope} .sub,html[data-theme='dark'] {scope} label,"
            f"html[data-theme='dark'] {scope} small,html[data-theme='dark'] {scope} p{{"
            "color:#cbd5e1!important}\n"
            f"html[data-theme='dark'] {scope} h3,html[data-theme='dark'] {scope} h4,"
            f"html[data-theme='dark'] {scope} b,html[data-theme='dark'] {scope} strong{{"
            "color:#f1f5f9!important}\n"
            f"html[data-theme='dark'] {scope} input,html[data-theme='dark'] {scope} select,"
            f"html[data-theme='dark'] {scope} textarea{{"
            "background:#0f172a!important;color:#f1f5f9!important;border-color:#475569!important}\n"
            f"html[data-theme='dark'] {scope} button:not(.primary){{"
            "background:#334155!important;color:#f1f5f9!important;border-color:#475569!important}\n"
            f"html[data-theme='dark'] {scope} .step.active{{"
            "background:rgba(14,165,233,.2)!important;border-color:#38bdf8!important}\n"
            f"html[data-theme='dark'] {scope} .step.done{{"
            "background:rgba(16,185,129,.18)!important;border-color:#34d399!important}\n"
            f"html[data-theme='dark'] {scope} code{{"
            "background:#0f172a!important;color:#7dd3fc!important}\n"
            f"html[data-theme='dark'] {scope} table,html[data-theme='dark'] {scope} th,html[data-theme='dark'] {scope} td{{"
            "border-color:#334155!important;color:#e2e8f0!important}\n"
            f"html[data-theme='dark'] {scope} th{{background:#0f172a!important}}"
        )
    style_tag = f"<style>{''.join(styles)}\n{dark_css}</style>\n"
    return _restore_scripts(style_tag + body_html)


def split_table_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith(r"\|"):
        s = s[:-1]
    cells: list[str] = []
    buf: list[str] = []
    in_code = False
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if ch == "\\" and i + 1 < n and s[i + 1] == "|":
            buf.append("|")
            i += 2
            continue
        if ch == "`":
            in_code = not in_code
            buf.append(ch)
            i += 1
            continue
        if ch == "|" and not in_code:
            cells.append("".join(buf).strip())
            buf = []
            i += 1
            continue
        buf.append(ch)
        i += 1
    cells.append("".join(buf).strip())
    return cells


def is_table_sep(line: str) -> bool:
    s = line.strip()
    if "|" not in s:
        return False
    cells = split_table_row(s)
    return bool(cells) and all(bool(re.fullmatch(r":?-{2,}:?", c)) for c in cells)


def parse_markdown(md_text: str, widgets_map: dict[str, str]) -> tuple[str, list[dict], int]:
    lines = md_text.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    toc: list[dict] = []
    current_stage: dict | None = None
    lesson_count = 0
    stage_count = 0
    in_lesson = False
    in_details = False

    def close_lesson() -> None:
        nonlocal in_lesson
        if in_lesson:
            out.append("</div></article>")
            in_lesson = False

    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Widget embed marker: <!-- WIDGET:id -->
        wm = re.fullmatch(r"<!--\s*WIDGET:([A-Za-z0-9_-]+)\s*-->", stripped)
        if wm:
            wid = wm.group(1)
            if wid in widgets_map:
                out.append(f'<div class="widget-embed" id="widget-{wid}">{widgets_map[wid]}</div>')
            else:
                print(f"WARNING: Unknown widget '{wid}'", file=sys.stderr)
            i += 1
            continue

        # Raw <details> / </details> passthrough for collapsible Q&A, checklists, and deep-dive blocks
        if re.match(r"^<details\b", stripped, re.I):
            in_details = True
            cm = re.search(r'class=["\']([^"\']+)["\']', stripped, re.I)
            dcls = cm.group(1) if cm else "qa-box"
            out.append(f'<details class="{html.escape(dcls)}">')
            rest = re.sub(r"^<details[^>]*>", "", stripped, flags=re.I).strip()
            if rest:
                sm = re.match(r"^<summary>(.*?)</summary>(.*)$", rest, re.I)
                if sm:
                    out.append(f"<summary>{format_inline(sm.group(1))}</summary><div class='qa-body'>")
                    if sm.group(2).strip():
                        out.append(f"<p>{format_inline(sm.group(2).strip())}</p>")
            i += 1
            continue

        if in_details and re.match(r"^<summary>", stripped, re.I):
            sm = re.match(r"^<summary>(.*?)</summary>", stripped, re.I)
            title_s = sm.group(1) if sm else stripped
            out.append(f"<summary>{format_inline(title_s)}</summary><div class='qa-body'>")
            i += 1
            continue

        if in_details and stripped.lower() == "</details>":
            out.append("</div></details>")
            in_details = False
            i += 1
            continue

        # Display math block $$...$$ (100% offline readable formula box)
        if stripped.startswith("$$"):
            if stripped.endswith("$$") and len(stripped) > 4:
                expr = _clean_latex_expr(stripped[2:-2])
                out.append(f'<div class="formula-box"><code>{html.escape(expr)}</code></div>')
                i += 1
                continue
            math_lines = [stripped[2:]]
            i += 1
            while i < n:
                ml = lines[i].strip()
                if ml.endswith("$$"):
                    math_lines.append(ml[:-2])
                    i += 1
                    break
                math_lines.append(ml)
                i += 1
            expr = _clean_latex_expr(" ".join(math_lines))
            out.append(f'<div class="formula-box"><code>{html.escape(expr)}</code></div>')
            continue

        # Fenced code block
        fence_m = re.match(r"^(`{3,})\s*([A-Za-z0-9_+-]*)\s*$", stripped)
        if fence_m:
            fence = fence_m.group(1)
            lang = fence_m.group(2) or "text"
            code_lines: list[str] = []
            i += 1
            while i < n:
                if lines[i].strip().startswith(fence) and lines[i].strip().strip("`") == "":
                    i += 1
                    break
                code_lines.append(lines[i])
                i += 1
            escaped_code = html.escape("\n".join(code_lines))
            safe_lang = html.escape(lang)
            out.append(
                f'<div class="code-block">'
                f'<div class="code-head"><span class="code-lang">{safe_lang}</span>'
                f'<button type="button" class="copy-btn" data-copy>复制</button></div>'
                f'<pre><code class="lang-{safe_lang}">{escaped_code}</code></pre>'
                f'</div>'
            )
            continue

        # Horizontal rule
        if re.fullmatch(r"(?:-{3,}|\*{3,}|_{3,})", stripped):
            out.append("<hr />")
            i += 1
            continue

        # Headings
        hm = re.match(r"^(#{1,5})\s+(.*)$", line)
        if hm:
            level = len(hm.group(1))
            raw_title = hm.group(2).strip()
            plain_title = strip_badges(raw_title)

            if level == 1:
                out.append(f'<h1 id="top" class="book-title">{format_inline(raw_title)}</h1>')
            elif level == 2:
                close_lesson()
                stage_count += 1
                sid = f"stage-{stage_count}"
                current_stage = {"id": sid, "title": plain_title, "items": []}
                toc.append(current_stage)
                out.append(f'<section class="stage-banner" id="{sid}"><h2>{format_inline(raw_title)}</h2></section>')
            elif level == 3:
                close_lesson()
                is_lesson = bool(re.match(r"^第\s*\d+\s*课|^附录", plain_title))
                if is_lesson:
                    lesson_count += 1
                    lid = f"lesson-{lesson_count}"
                    tag = detect_tag(raw_title)
                    if current_stage is None:
                        stage_count += 1
                        current_stage = {"id": f"stage-{stage_count}", "title": "课程正文", "items": []}
                        toc.append(current_stage)
                    current_stage["items"].append({"id": lid, "title": plain_title, "tag": tag})
                    in_lesson = True
                    out.append(
                        f'<article class="lesson-card" id="{lid}" data-lesson="{lid}" data-tag="{tag}" data-title="{html.escape(plain_title, quote=True)}">'
                        f'<div class="lesson-head">'
                        f'<h3 class="lesson-title">{format_inline(raw_title)}</h3>'
                        f'<label class="done-toggle" title="标记本课已学完">'
                        f'<input type="checkbox" data-done-check="{lid}" />'
                        f'<span>已学完</span></label>'
                        f'</div><div class="lesson-body">'
                    )
                else:
                    sub_id = f"sec-{stage_count}-{i}"
                    out.append(f'<h3 id="{sub_id}" class="sub-h3">{format_inline(raw_title)}</h3>')
            elif level == 4:
                out.append(f'<h4 class="sub-h4">{format_inline(raw_title)}</h4>')
            else:
                out.append(f'<h5 class="sub-h5">{format_inline(raw_title)}</h5>')
            i += 1
            continue

        # Table
        if "|" in stripped and i + 1 < n and is_table_sep(lines[i + 1]):
            headers = split_table_row(stripped)
            i += 2
            rows: list[list[str]] = []
            while i < n and lines[i].strip() and "|" in lines[i]:
                rows.append(split_table_row(lines[i]))
                i += 1
            ths = "".join(f"<th>{format_inline(c)}</th>" for c in headers)
            trs = []
            for r in rows:
                padded = r + [""] * max(0, len(headers) - len(r))
                tds = "".join(f"<td>{format_inline(c)}</td>" for c in padded[: len(headers)])
                trs.append(f"<tr>{tds}</tr>")
            out.append(
                '<div class="table-wrap"><table><thead><tr>'
                + ths
                + "</tr></thead><tbody>"
                + "".join(trs)
                + "</tbody></table></div>"
            )
            continue

        # Blockquote / Callout
        if stripped.startswith(">"):
            bq_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            callout_cls = "callout"
            first = bq_lines[0] if bq_lines else ""
            cm = re.match(r"^\[!(TIP|WARNING|NOTE|CAUTION|IMPORTANT)\]\s*(.*)$", first, re.I)
            if cm:
                kind = cm.group(1).lower()
                callout_cls = f"callout callout-{kind}"
                bq_lines[0] = cm.group(2).strip()
                if not bq_lines[0]:
                    bq_lines = bq_lines[1:]
            elif any(k in first for k in ("避坑", "警告", "红线", "安全", "受伤", "禁忌", "千万别")):
                callout_cls = "callout callout-warning"
            elif any(k in first for k in ("大白话", "类比", "术语", "名词", "比喻")):
                callout_cls = "callout callout-tip"
            inner_html = "<br />".join(format_inline(l) for l in bq_lines if l != "")
            out.append(f'<blockquote class="{callout_cls}">{inner_html}</blockquote>')
            continue

        # Unordered / Ordered list (supports 1-level nested sub-bullets cleanly)
        ul_m = re.match(r"^(\s*)[-*+]\s+(.*)$", line)
        ol_m = re.match(r"^(\s*)\d+[.)]\s+(.*)$", line)
        if ul_m or ol_m:
            is_ol = bool(ol_m)
            base_indent = len((ul_m or ol_m).group(1).expandtabs(2))
            tag_name = "ol" if is_ol else "ul"
            items_html: list[str] = []

            def _fmt_li_content(raw_c: str) -> str:
                tm = re.match(r"^\[( |x|X)\]\s+(.*)$", raw_c)
                if tm:
                    checked = " checked" if tm.group(1).lower() == "x" else ""
                    return (
                        f'<label><input type="checkbox"{checked} /> '
                        f'<span>{format_inline(tm.group(2))}</span></label>'
                    )
                return format_inline(raw_c)

            while i < n:
                cur = lines[i]
                m_ul = re.match(r"^(\s*)[-*+]\s+(.*)$", cur)
                m_ol = re.match(r"^(\s*)\d+[.)]\s+(.*)$", cur)
                m2 = m_ol if is_ol else m_ul
                if not m2:
                    break
                cur_indent = len(m2.group(1).expandtabs(2))
                if cur_indent > base_indent and items_html:
                    sub_tag = "ol" if (m_ol and not m_ul) else "ul"
                    sub_items: list[str] = []
                    while i < n:
                        sc = lines[i]
                        sm_ul = re.match(r"^(\s*)[-*+]\s+(.*)$", sc)
                        sm_ol = re.match(r"^(\s*)\d+[.)]\s+(.*)$", sc)
                        sm = sm_ul or sm_ol
                        if not sm or len(sm.group(1).expandtabs(2)) <= base_indent:
                            break
                        sub_c = sm.group(2).strip()
                        sub_cls = ' class="task-item"' if re.match(r"^\[( |x|X)\]\s+", sub_c) else ""
                        sub_items.append(f"<li{sub_cls}>{_fmt_li_content(sub_c)}</li>")
                        i += 1
                    prev = items_html[-1]
                    if prev.endswith("</li>"):
                        items_html[-1] = prev[:-5] + f"<{sub_tag}>{''.join(sub_items)}</{sub_tag}></li>"
                    continue
                content = m2.group(2).strip()
                li_cls = ' class="task-item"' if re.match(r"^\[( |x|X)\]\s+", content) else ""
                items_html.append(f"<li{li_cls}>{_fmt_li_content(content)}</li>")
                i += 1
            out.append(f"<{tag_name}>{''.join(items_html)}</{tag_name}>")
            continue

        # Paragraph
        para_lines: list[str] = []
        while i < n:
            cur = lines[i]
            cs = cur.strip()
            if (
                not cs
                or cs.startswith(("#", ">", "```", "$$", "<!-- WIDGET:", "<details", "</details>", "<summary"))
                or re.fullmatch(r"(?:-{3,}|\*{3,}|_{3,})", cs)
                or re.match(r"^\s*[-*+]\s+", cur)
                or re.match(r"^\s*\d+[.)]\s+", cur)
                or ("|" in cs and i + 1 < n and is_table_sep(lines[i + 1]))
            ):
                break
            para_lines.append(cs)
            i += 1
        if para_lines:
            out.append(f"<p>{format_inline(' '.join(para_lines))}</p>")

    if in_details:
        out.append("</div></details>")
    close_lesson()
    return "\n".join(out), toc, lesson_count


def render_toc_html(toc: list[dict]) -> str:
    parts: list[str] = []
    for idx, stage in enumerate(toc):
        open_attr = " open" if idx < 2 else ""
        items_li = []
        for item in stage["items"]:
            items_li.append(
                f'<li data-toc-id="{item["id"]}" data-tag="{item["tag"]}">'
                f'<a href="#{item["id"]}" class="toc-link">'
                f'<span class="toc-dot" data-dot="{item["id"]}"></span>'
                f'<span class="toc-text">{html.escape(item["title"])}</span>'
                f'</a></li>'
            )
        if not items_li:
            parts.append(
                f'<div class="toc-stage-only"><a href="#{stage["id"]}" class="toc-stage-link">{html.escape(stage["title"])}</a></div>'
            )
        else:
            parts.append(
                f'<details class="toc-group"{open_attr}>'
                f'<summary class="toc-stage-head"><span>{html.escape(stage["title"])}</span>'
                f'<span class="toc-count">{len(items_li)}</span></summary>'
                f'<ul class="toc-list">{"".join(items_li)}</ul>'
                f'</details>'
            )
    return "\n".join(parts)


def build_prereq_banner(slug: str) -> str:
    """Single-source-of-truth prerequisite banner injected from data/courses.manifest.json."""
    manifest_path = Path(__file__).resolve().parent.parent / "data" / "courses.manifest.json"
    if not manifest_path.exists():
        return ""
    try:
        m = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError) as exc:
        print(f"[WARN] prerequisite banner manifest unavailable: {exc}", file=sys.stderr)
        return ""
    by_slug = {c["slug"]: c for c in m.get("courses", [])}
    c = by_slug.get(slug)
    if not c:
        return ""
    lvl = c.get("prereq_level", "零基础")
    note = c.get("prereq_note", "无需先修基础")
    vbase = c.get("version_baseline", "")
    cls = "pr-adv" if lvl == "进阶" else ("pr-req" if lvl == "需先修" else "pr-zero")
    prefix = "顺手看：" if lvl == "零基础" else "先学："
    pills = []
    for pr in c.get("prerequisites", []):
        target = by_slug.get(pr.get("slug", ""))
        if not target:
            continue
        href = f"../{target['slug']}/{target['main_html']}"
        pills.append(f'<a class="pr-link" href="{html.escape(href, quote=True)}">{prefix}{html.escape(pr.get("label", target["short_title"]))} →</a>')
    meta_txt = f' · {html.escape(vbase)}' if vbase else ''
    pills_html = f'<div class="pr-links">{"".join(pills)}</div>' if pills else ""
    return (
        f'<div class="prereq-card">'
        f'<div class="pr-row"><span class="pr-pill {cls}">{html.escape(lvl)}</span>'
        f'<span class="pr-text"><strong>前置：</strong>{html.escape(note)}{meta_txt}</span></div>'
        f'{pills_html}</div>'
    )


def build_html_document(
    cfg: dict,
    body_html: str,
    toc_html: str,
    lesson_count: int,
    widget_buttons: list[tuple[str, str]],
    standalone: bool = False,
) -> str:
    title = html.escape(cfg["title"])
    short_title = html.escape(cfg.get("short_title", cfg["title"]))
    subtitle = html.escape(cfg.get("subtitle", ""))
    accent = cfg.get("accent", "#0f766e")
    accent_soft = cfg.get("accent_soft", "#ccfbf1")
    prefix = cfg["storage_prefix"]
    prereq_html = build_prereq_banner(cfg.get("slug", ""))

    w_btns_html = ""
    if widget_buttons and cfg.get("show_tool_bar", True):
        links = "".join(
            f'<a class="tool-pill" href="#widget-{html.escape(wid)}">🛠 {html.escape(label)}</a>'
            for wid, label in widget_buttons
        )
        w_btns_html = f'<div class="tool-bar"><span class="tool-bar-label">内置离线互动工具：</span>{links}</div>'

    return f"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<link rel="icon" href="../../assets/logo.svg" type="image/svg+xml" />
<link rel="icon" href="../../assets/favicon-32.png" type="image/png" sizes="32x32" />
<title>{title}</title>
<style>
:root {{
  color-scheme: light;
  --bg: #f6f8fb;
  --surface: #ffffff;
  --surface-2: #f1f5f9;
  --text: #1e293b;
  --muted: #64748b;
  --border: #e2e8f0;
  --accent: {accent};
  --accent-soft: {accent_soft};
  --ok: #16a34a;
  --ok-soft: #dcfce7;
  --warn-bg: #fff7ed;
  --warn-border: #f97316;
  --tip-bg: #f0fdf4;
  --tip-border: #16a34a;
  --code-bg: #0f172a;
  --code-head: #1e293b;
  --code-fg: #e2e8f0;
  --sidebar-w: 310px;
  --font-size: 16px;
}}
html[data-theme="dark"] {{
  color-scheme: dark;
  --bg: #0b1120;
  --surface: #111827;
  --surface-2: #1e293b;
  --text: #e2e8f0;
  --muted: #94a3b8;
  --border: #263348;
  --accent: #8bb8ea;
  --accent-soft: rgba(139, 184, 234, 0.16);
  --ok: #4ade80;
  --ok-soft: rgba(74, 222, 128, 0.15);
  --warn-bg: rgba(249, 115, 22, 0.14);
  --warn-border: #fb923c;
  --tip-bg: rgba(22, 163, 74, 0.14);
  --tip-border: #4ade80;
  --code-bg: #020617;
  --code-head: #0f172a;
  --code-fg: #e2e8f0;
}}
* {{ box-sizing: border-box; }}
html {{ font-size: var(--font-size); scrollbar-color: rgba(100,116,139,.45) transparent; scrollbar-width: thin; }}
::-webkit-scrollbar {{ width: 7px; height: 7px; }}
::-webkit-scrollbar-track {{ background: transparent; }}
::-webkit-scrollbar-thumb {{ background: rgba(100,116,139,.38); border-radius: 99px; }}
::-webkit-scrollbar-thumb:hover {{ background: rgba(100,116,139,.58); }}
html[data-theme="dark"] ::-webkit-scrollbar-thumb {{ background: rgba(148,163,184,.32); }}
html[data-theme="dark"] ::-webkit-scrollbar-thumb:hover {{ background: rgba(148,163,184,.52); }}
.lesson-card, .stage-banner, .widget-embed {{ scroll-margin-top: 70px; }}
.formula-box {{
  margin: 12px 0; padding: 12px 16px; border-radius: 10px;
  background: var(--surface-2); border: 1px solid var(--border);
  border-left: 3.5px solid var(--accent);
  overflow-x: auto; font-size: 0.95rem; line-height: 1.7;
}}
.formula-box code {{
  background: transparent; padding: 0; color: var(--text);
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, "Microsoft YaHei", monospace;
  font-weight: 600; white-space: pre-wrap;
}}
.formula-inline {{
  display: inline-block; padding: 1px 6px; border-radius: 5px;
  background: var(--surface-2); font-weight: 600;
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, "Microsoft YaHei", monospace;
}}
body {{
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.78;
}}
.topbar {{
  position: sticky; top: 0; z-index: 50;
  height: 54px; padding: 0 16px;
  display: flex; align-items: center; gap: 10px;
  background: var(--surface); border-bottom: 1px solid var(--border);
}}
.menu-btn, .ctrl-btn {{
  border: 1px solid var(--border); background: var(--surface-2); color: var(--text);
  border-radius: 8px; padding: 5px 10px; cursor: pointer; font-size: 13px;
  display: inline-flex; align-items: center; gap: 4px; white-space: nowrap;
}}
.ctrl-btn:hover, .menu-btn:hover {{ border-color: var(--accent); color: var(--accent); }}
.brand {{ font-weight: 700; font-size: 15px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; flex: 1; }}
.progress-pill {{
  font-size: 12px; font-weight: 600; padding: 4px 10px; border-radius: 999px;
  background: var(--accent-soft); color: var(--accent); white-space: nowrap;
}}
.layout {{ display: flex; min-height: calc(100vh - 54px); }}
.sidebar {{
  width: var(--sidebar-w); flex-shrink: 0;
  background: var(--surface); border-right: 1px solid var(--border);
  position: sticky; top: 54px; height: calc(100vh - 54px);
  display: flex; flex-direction: column; overflow: hidden;
}}
body.sidebar-collapsed .sidebar {{ display: none; }}
.side-controls {{ padding: 12px; border-bottom: 1px solid var(--border); display: flex; flex-direction: column; gap: 8px; }}
.search-input {{
  width: 100%; padding: 8px 10px; border-radius: 8px;
  border: 1px solid var(--border); background: var(--surface-2); color: var(--text); font-size: 13px;
}}
.search-input:focus {{ outline: 2px solid var(--accent); border-color: transparent; }}
.filter-row {{ display: flex; flex-wrap: wrap; gap: 5px; }}
.filter-chip {{
  font-size: 11px; padding: 3px 8px; border-radius: 999px; border: 1px solid var(--border);
  background: var(--surface); color: var(--muted); cursor: pointer;
}}
.filter-chip.active {{ background: var(--accent); color: #fff; border-color: var(--accent); }}
.prog-bar-wrap {{ height: 6px; background: var(--surface-2); border-radius: 999px; overflow: hidden; }}
.prog-bar-fill {{ height: 100%; width: 0%; background: var(--accent); transition: width 0.25s ease; }}
.toc-scroll {{ flex: 1; overflow-y: auto; padding: 8px 10px 28px; }}
.toc-group {{ margin-bottom: 6px; }}
.toc-stage-head {{
  cursor: pointer; list-style: none; font-size: 13px; font-weight: 700;
  padding: 6px 8px; border-radius: 8px; display: flex; justify-content: space-between; align-items: center;
  background: var(--surface-2); color: var(--text);
}}
.toc-stage-head::-webkit-details-marker {{ display: none; }}
.toc-count {{ font-size: 11px; color: var(--muted); font-weight: 600; }}
.toc-list {{ list-style: none; padding: 4px 0 0 0; margin: 0; }}
.toc-link {{
  display: flex; align-items: flex-start; gap: 8px;
  padding: 5px 8px; border-radius: 6px; text-decoration: none;
  color: var(--muted); font-size: 12.5px; line-height: 1.45;
}}
.toc-link:hover {{ background: var(--surface-2); color: var(--text); }}
.toc-link.active {{ background: var(--accent-soft); color: var(--accent); font-weight: 600; }}
.toc-dot {{
  width: 8px; height: 8px; border-radius: 50%; margin-top: 5px; flex-shrink: 0;
  border: 1.5px solid var(--border); background: transparent;
}}
.toc-dot.done {{ background: var(--ok); border-color: var(--ok); }}
.toc-stage-only {{ padding: 4px 0; }}
.toc-stage-link {{ font-size: 13px; font-weight: 700; color: var(--accent); text-decoration: none; display: block; padding: 6px 8px; }}
.main {{ flex: 1; min-width: 0; padding: 26px 32px 96px; max-width: 980px; margin: 0 auto; }}
.hero-sub {{ color: var(--muted); font-size: 0.96rem; margin-top: -8px; margin-bottom: 18px; }}
.book-title {{ font-size: 1.95rem; line-height: 1.3; margin: 0 0 12px; color: var(--text); }}
.tool-bar {{
  display: flex; flex-wrap: wrap; align-items: center; gap: 8px;
  padding: 12px 14px; margin: 16px 0 22px; border-radius: 12px;
  background: var(--surface); border: 1px solid var(--border);
}}
.tool-bar-label {{ font-size: 13px; font-weight: 700; color: var(--muted); }}
.tool-pill {{
  font-size: 13px; font-weight: 600; text-decoration: none;
  padding: 5px 12px; border-radius: 999px;
  background: var(--accent-soft); color: var(--accent);
}}
.tool-pill:hover {{ filter: brightness(0.95); }}
.stage-banner {{
  margin: 34px 0 18px; padding: 14px 18px; border-radius: 12px;
  background: linear-gradient(135deg, var(--accent-soft), var(--surface));
  border-left: 5px solid var(--accent);
}}
.stage-banner h2 {{ margin: 0; font-size: 1.35rem; }}
.lesson-card {{
  background: var(--surface); border: 1px solid var(--border);
  border-radius: 14px; padding: 20px 24px; margin-bottom: 20px;
  box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
}}
.lesson-card.is-done {{ border-color: var(--ok); }}
.lesson-head {{
  display: flex; align-items: flex-start; justify-content: space-between; gap: 12px;
  padding-bottom: 12px; margin-bottom: 14px; border-bottom: 1px solid var(--border);
}}
.lesson-title {{ margin: 0; font-size: 1.2rem; line-height: 1.4; }}
.done-toggle {{
  display: inline-flex; align-items: center; gap: 6px; flex-shrink: 0;
  font-size: 12.5px; font-weight: 600; cursor: pointer;
  padding: 4px 10px; border-radius: 999px; border: 1px solid var(--border);
  background: var(--surface-2); color: var(--muted); user-select: none;
}}
.lesson-card.is-done .done-toggle {{ background: var(--ok-soft); color: var(--ok); border-color: var(--ok); }}
.sub-h3 {{ font-size: 1.15rem; margin: 22px 0 10px; }}
.sub-h4 {{ font-size: 1.02rem; margin: 18px 0 8px; color: var(--accent); }}
.sub-h5 {{ font-size: 0.95rem; margin: 14px 0 6px; }}
.badge {{
  display: inline-block; font-size: 11px; font-weight: 700; padding: 2px 7px;
  border-radius: 6px; vertical-align: middle; margin-left: 4px;
}}
.badge-core {{ background: #dbeafe; color: #1d4ed8; }}
.badge-plus {{ background: #ede9fe; color: #6d28d9; }}
.badge-career {{ background: #fef3c7; color: #b45309; }}
.badge-opt {{ background: #e2e8f0; color: #475569; }}
html[data-theme="dark"] .filter-chip.active {{ background: var(--accent); color: #0b1120; border-color: var(--accent); }}
html[data-theme="dark"] .badge-core {{ background: rgba(59,130,246,0.22); color: #93c5fd; }}
html[data-theme="dark"] .badge-plus {{ background: rgba(148,175,215,0.20); color: #a5b8d9; }}
html[data-theme="dark"] .badge-career {{ background: rgba(245,158,11,0.22); color: #fcd34d; }}
html[data-theme="dark"] .badge-opt {{ background: rgba(148,163,184,0.2); color: #cbd5e1; }}
p {{ margin: 0 0 12px; }}
ul, ol {{ margin: 0 0 14px; padding-left: 1.45em; }}
li {{ margin-bottom: 5px; }}
li.task-item {{ list-style: none; margin-left: -1.2em; }}
code {{
  font-family: ui-monospace, SFMono-Regular, Consolas, "Cascadia Code", monospace;
  font-size: 0.88em; padding: 1px 5px; border-radius: 5px;
  background: var(--surface-2); border: 1px solid var(--border);
}}
.code-block {{ margin: 14px 0; border-radius: 10px; overflow: hidden; border: 1px solid var(--border); }}
.code-head {{
  display: flex; justify-content: space-between; align-items: center;
  padding: 6px 12px; background: var(--code-head); color: #94a3b8; font-size: 12px;
}}
.copy-btn {{
  border: 1px solid #334155; background: #0f172a; color: #e2e8f0;
  border-radius: 6px; padding: 2px 8px; cursor: pointer; font-size: 12px;
}}
.code-block pre {{
  margin: 0; padding: 14px; overflow-x: auto; background: var(--code-bg); color: var(--code-fg);
  font-size: 0.87rem; line-height: 1.55;
}}
.code-block pre code {{ background: none; border: none; padding: 0; color: inherit; }}
.callout {{
  margin: 14px 0; padding: 12px 16px; border-radius: 10px;
  border-left: 4px solid var(--accent); background: var(--surface-2); font-size: 0.95rem;
}}
.callout-tip {{ border-left-color: var(--tip-border); background: var(--tip-bg); }}
.callout-warning, .callout-caution {{ border-left-color: var(--warn-border); background: var(--warn-bg); }}
.table-wrap {{ overflow-x: auto; margin: 14px 0; }}
table {{ width: 100%; border-collapse: collapse; font-size: 0.92rem; }}
th, td {{ border: 1px solid var(--border); padding: 8px 11px; text-align: left; vertical-align: top; }}
th {{ background: var(--surface-2); font-weight: 700; }}
.qa-box {{
  margin: 14px 0; border: 1px solid var(--border); border-radius: 10px;
  background: var(--surface-2); overflow: hidden;
}}
.qa-box > summary {{
  cursor: pointer; padding: 10px 14px; font-weight: 700; font-size: 0.95rem; color: var(--accent);
}}
.qa-body {{ padding: 4px 16px 14px; border-top: 1px solid var(--border); background: var(--surface); }}
.widget-embed {{
  margin: 18px 0; padding: 18px; border-radius: 14px;
  background: var(--surface); border: 1.5px solid var(--accent);
  box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06);
}}
.widget-embed svg {{ max-width: 100%; height: auto; display: block; margin: 0 auto; }}
.back-top {{
  position: fixed; right: 16px; bottom: 16px; z-index: 40;
  width: 38px; height: 38px; padding: 0;
  display: grid; place-items: center;
  border: 1px solid var(--border); background: var(--surface); color: var(--text);
  border-radius: 999px; cursor: pointer; font-size: 15px; font-weight: 700;
  box-shadow: 0 4px 12px rgba(0,0,0,0.14);
  opacity: 0; pointer-events: none; transform: translateY(8px);
  transition: opacity 0.2s ease, transform 0.2s ease;
}}
.back-top.show {{ opacity: 0.86; pointer-events: auto; transform: translateY(0); }}
.back-top:hover {{ opacity: 1; border-color: var(--accent); color: var(--accent); }}
.search-status {{ font-size: 12px; color: var(--muted); }}
.prereq-card {{ margin: 12px 0 16px; padding: 12px 15px; border: 1px solid var(--border); border-left: 4px solid var(--accent); border-radius: 12px; background: var(--surface); display: flex; flex-direction: column; gap: 8px; }}
.pr-row {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; font-size: 13.5px; line-height: 1.5; }}
.pr-pill {{ display: inline-block; font-size: 11.5px; font-weight: 700; padding: 2px 9px; border-radius: 999px; white-space: nowrap; }}
.pr-pill.pr-zero {{ background: rgba(16,185,129,.15); color: #047857; }}
.pr-pill.pr-req {{ background: rgba(245,158,11,.18); color: #b45309; }}
.pr-pill.pr-adv {{ background: rgba(124,58,237,.16); color: #6d28d9; }}
html[data-theme="dark"] .pr-pill.pr-zero {{ background: rgba(16,185,129,.24); color: #6ee7b7; }}
html[data-theme="dark"] .pr-pill.pr-req {{ background: rgba(245,158,11,.24); color: #fcd34d; }}
html[data-theme="dark"] .pr-pill.pr-adv {{ background: rgba(148,175,215,.20); color: #a5b8d9; }}
.pr-text {{ color: var(--text); }}
.pr-links {{ display: flex; flex-wrap: wrap; gap: 6px; }}
.pr-link {{ font-size: 12px; font-weight: 600; color: var(--accent); text-decoration: none; padding: 3px 10px; border-radius: 999px; border: 1px solid var(--border); background: var(--surface-2); }}
.pr-link:hover {{ border-color: var(--accent); }}
.hidden {{ display: none !important; }}
hr {{ border: none; border-top: 1px solid var(--border); margin: 24px 0; }}
@media (max-width: 900px) {{
  .sidebar {{
    position: fixed; left: 0; top: 54px; z-index: 45;
    box-shadow: 4px 0 24px rgba(0,0,0,0.18);
  }}
  body:not(.sidebar-open-mobile) .sidebar {{ display: none; }}
  .main {{ padding: 18px 14px 72px; }}
  .lesson-card {{ padding: 16px; }}
  .ctrl-hide-sm {{ display: none; }}
}}
@media print {{
  .topbar, .sidebar, .back-top, .done-toggle, .tool-bar {{ display: none !important; }}
  .main {{ max-width: none; padding: 0; }}
  .lesson-card {{ break-inside: avoid; box-shadow: none; }}
  details.qa-box {{ display: block; }}
}}
</style>
</head>
<body>
<header class="topbar">
  <button type="button" class="menu-btn" id="menuBtn" title="显示/隐藏目录">☰ 目录</button>
  <div class="brand">{short_title}</div>
  <span class="progress-pill" id="progPill">0 / {lesson_count}</span>
  <button type="button" class="ctrl-btn ctrl-hide-sm" id="fontDown" title="缩小字号">A-</button>
  <button type="button" class="ctrl-btn ctrl-hide-sm" id="fontUp" title="放大字号">A+</button>
  <button type="button" class="ctrl-btn" id="themeBtn" title="切换深浅色">◐ 主题</button>
</header>
<div class="layout">
  <aside class="sidebar" id="sidebar">
    <div class="side-controls">
      <input type="search" class="search-input" id="searchInput" placeholder="搜索（/）" />
      <div class="search-status" id="searchStatus">{lesson_count} 节</div>
      <div class="filter-row" id="filterRow">
        <button type="button" class="filter-chip active" data-filter="all">全部</button>
        <button type="button" class="filter-chip" data-filter="core">零基础必修</button>
        <button type="button" class="filter-chip" data-filter="plus">进阶精通</button>
        <button type="button" class="filter-chip" data-filter="career">求职考证</button>
        <button type="button" class="filter-chip" data-filter="todo">未学完</button>
      </div>
      <div class="prog-bar-wrap"><div class="prog-bar-fill" id="progFill"></div></div>
    </div>
    <nav class="toc-scroll" id="tocNav">
      {toc_html}
    </nav>
  </aside>
  <main class="main" id="mainContent">
    {f'<p class="hero-sub">{subtitle}</p>' if subtitle else ''}
    {prereq_html}
    {w_btns_html}
    {body_html}
  </main>
</div>
<button type="button" class="back-top" id="backTop" title="回到顶部" aria-label="回到顶部">↑</button>
<script>
(function() {{
  const LS_DONE = "{prefix}_done";
  const LS_THEME = "{prefix}_theme";
  const LS_FONT = "{prefix}_font";
  const LS_LAST = "{prefix}_last";
  const TOTAL = {lesson_count};

  let doneSet = new Set();
  try {{
    const raw = JSON.parse(localStorage.getItem(LS_DONE) || "[]");
    if (Array.isArray(raw)) doneSet = new Set(raw);
  }} catch (_) {{}}

  const saveDone = () => localStorage.setItem(LS_DONE, JSON.stringify([...doneSet]));

  // Theme
  const applyTheme = (t) => {{
    document.documentElement.setAttribute("data-theme", t);
    localStorage.setItem(LS_THEME, t);
  }};
  const savedTheme = localStorage.getItem(LS_THEME);
  if (savedTheme === "dark" || savedTheme === "light") applyTheme(savedTheme);
  document.getElementById("themeBtn").addEventListener("click", () => {{
    const cur = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    applyTheme(cur);
  }});

  // Font size
  let fontSize = parseInt(localStorage.getItem(LS_FONT) || "16", 10);
  if (isNaN(fontSize) || fontSize < 13 || fontSize > 22) fontSize = 16;
  const applyFont = () => {{
    document.documentElement.style.setProperty("--font-size", fontSize + "px");
    localStorage.setItem(LS_FONT, String(fontSize));
  }};
  applyFont();
  document.getElementById("fontDown").addEventListener("click", () => {{ fontSize = Math.max(13, fontSize - 1); applyFont(); }});
  document.getElementById("fontUp").addEventListener("click", () => {{ fontSize = Math.min(22, fontSize + 1); applyFont(); }});

  // Sidebar toggle
  document.getElementById("menuBtn").addEventListener("click", () => {{
    if (window.innerWidth <= 900) {{
      document.body.classList.toggle("sidebar-open-mobile");
    }} else {{
      document.body.classList.toggle("sidebar-collapsed");
    }}
  }});

  // Progress render
  const cards = [...document.querySelectorAll(".lesson-card")];
  const updateProgress = () => {{
    const pct = TOTAL ? Math.round((doneSet.size / TOTAL) * 100) : 0;
    document.getElementById("progPill").textContent = doneSet.size + " / " + TOTAL + " (" + pct + "%)";
    document.getElementById("progFill").style.width = pct + "%";
    cards.forEach((card) => {{
      const id = card.dataset.lesson;
      const done = doneSet.has(id);
      card.classList.toggle("is-done", done);
      const cb = card.querySelector("[data-done-check]");
      if (cb) cb.checked = done;
      const dot = document.querySelector('[data-dot="' + id + '"]');
      if (dot) dot.classList.toggle("done", done);
    }});
  }};

  document.addEventListener("change", (e) => {{
    const cb = e.target.closest("[data-done-check]");
    if (!cb) return;
    const id = cb.dataset.doneCheck;
    if (cb.checked) doneSet.add(id); else doneSet.delete(id);
    saveDone();
    updateProgress();
    applyFilter();
  }});

  // Filter & Search
  let curFilter = "all";
  const searchInput = document.getElementById("searchInput");
  const searchStatus = document.getElementById("searchStatus");

  const applyFilter = () => {{
    const q = searchInput.value.trim().toLowerCase();
    let visible = 0;
    cards.forEach((card) => {{
      const id = card.dataset.lesson;
      const tag = card.dataset.tag || "core";
      const matchTag = curFilter === "all"
        || (curFilter === "todo" && !doneSet.has(id))
        || (curFilter === tag);
      const matchText = !q || card.textContent.toLowerCase().includes(q);
      const show = matchTag && matchText;
      card.classList.toggle("hidden", !show);
      const tocLi = document.querySelector('[data-toc-id="' + id + '"]');
      if (tocLi) tocLi.classList.toggle("hidden", !show);
      if (show) visible++;
    }});
    searchStatus.textContent = q || curFilter !== "all"
      ? "匹配到 " + visible + " / " + TOTAL + " 课"
      : "共 " + TOTAL + " 节课程 / 附录";
  }};

  document.getElementById("filterRow").addEventListener("click", (e) => {{
    const btn = e.target.closest(".filter-chip");
    if (!btn) return;
    curFilter = btn.dataset.filter;
    document.querySelectorAll(".filter-chip").forEach((b) => b.classList.toggle("active", b === btn));
    applyFilter();
  }});
  searchInput.addEventListener("input", applyFilter);

  // Copy code (with execCommand fallback for file:// / restricted contexts)
  document.addEventListener("click", (e) => {{
    const btn = e.target.closest("[data-copy]");
    if (!btn) return;
    const code = btn.closest(".code-block")?.querySelector("pre code")?.textContent || "";
    const ok = () => {{ btn.textContent = "已复制"; setTimeout(() => btn.textContent = "复制", 1500); }};
    const fallback = () => {{
      try {{
        const ta = document.createElement("textarea");
        ta.value = code; ta.style.position = "fixed"; ta.style.opacity = "0";
        document.body.appendChild(ta); ta.select();
        const copied = document.execCommand("copy");
        document.body.removeChild(ta);
        if (copied) ok(); else {{ btn.textContent = "请手动复制"; setTimeout(() => btn.textContent = "复制", 1500); }}
      }} catch (_) {{ btn.textContent = "请手动复制"; setTimeout(() => btn.textContent = "复制", 1500); }}
    }};
    if (navigator.clipboard && navigator.clipboard.writeText) {{
      navigator.clipboard.writeText(code).then(ok).catch(fallback);
    }} else fallback();
  }});

  // Track last visited TOC link & jump crisply (avoids smooth-scroll blank frames inside iframes)
  document.getElementById("tocNav").addEventListener("click", (e) => {{
    const a = e.target.closest(".toc-link");
    if (!a) return;
    const href = a.getAttribute("href") || "";
    localStorage.setItem(LS_LAST, href);
    document.querySelectorAll(".toc-link.active").forEach((el) => el.classList.remove("active"));
    a.classList.add("active");
    if (href.startsWith("#")) {{
      const target = document.getElementById(href.slice(1));
      if (target) {{
        e.preventDefault();
        // Expand hidden ancestor if filtered
        if (target.classList.contains("hidden")) {{
          curFilter = "all";
          searchInput.value = "";
          document.querySelectorAll(".filter-chip").forEach((b) => b.classList.toggle("active", b.dataset.filter === "all"));
          applyFilter();
        }}
        target.scrollIntoView({{ behavior: "auto", block: "start" }});
      }}
    }}
    if (window.innerWidth <= 900) document.body.classList.remove("sidebar-open-mobile");
  }});

  // Shortcuts & Back to top
  document.addEventListener("keydown", (e) => {{
    if (e.key === "/" && document.activeElement !== searchInput && !["INPUT","TEXTAREA","SELECT"].includes(document.activeElement?.tagName)) {{
      e.preventDefault(); searchInput.focus();
    }} else if (e.key === "Escape" && document.activeElement === searchInput) {{
      searchInput.value = ""; applyFilter(); searchInput.blur();
    }}
  }});
  const backTopBtn = document.getElementById("backTop");
  backTopBtn.addEventListener("click", () => window.scrollTo({{ top: 0, behavior: "smooth" }}));
  const onScrollTopBtn = () => backTopBtn.classList.toggle("show", window.scrollY > 360);
  window.addEventListener("scroll", onScrollTopBtn, {{ passive: true }});
  onScrollTopBtn();

  updateProgress();
}})();
</script>
<!-- ZTJH_HL_START -->
<script>
{_load_highlighter_js()}
</script>
<!-- ZTJH_HL_END -->
<!-- ZTJH_ORDER_START -->
<script>
{_load_order_js()}
</script>
<!-- ZTJH_ORDER_END -->
</body>
</html>
"""


def build_course(course_dir: Path, standalone: bool = False, export_md: bool = False) -> None:
    cfg_path = course_dir / "course.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    chapters_dir = course_dir / "chapters"
    widgets_dir = course_dir / "widgets"

    md_parts: list[str] = []
    for ch in cfg["chapters"]:
        p = chapters_dir / ch
        if not p.exists():
            raise FileNotFoundError(f"Missing chapter file: {p}")
        md_parts.append(p.read_text(encoding="utf-8").strip())
    merged_md = "\n\n".join(md_parts) + "\n"

    # Load widgets
    widgets_map: dict[str, str] = {}
    widget_buttons: list[tuple[str, str]] = []
    for w_entry in cfg.get("widgets", []):
        wid = w_entry["id"]
        label = w_entry["label"]
        wfile = widgets_dir / w_entry["file"]
        if not wfile.exists():
            raise FileNotFoundError(f"Missing widget file: {wfile}")
        widgets_map[wid] = normalize_widget_html(wfile.read_text(encoding="utf-8"), wid)
        widget_buttons.append((wid, label))

    # Write merged MD only for multi-chapter courses (or when --export-md is passed) to avoid duplicating single-chapter chapters/book.md
    out_md = course_dir / f"{cfg['output_basename']}.md"
    if len(cfg["chapters"]) > 1 or export_md:
        clean_md = re.sub(
            r"<!--\s*WIDGET:([A-Za-z0-9_-]+)\s*-->",
            r"> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `\1`。",
            merged_md,
        )
        out_md.write_text(clean_md, encoding="utf-8")
        md_info = f"md={out_md.stat().st_size/1024:.1f}KB"
    else:
        md_info = "md=chapters/book.md(ssot)"

    # Build HTML
    body_html, toc, lesson_count = parse_markdown(merged_md, widgets_map)
    toc_html = render_toc_html(toc)
    html_doc = build_html_document(cfg, body_html, toc_html, lesson_count, widget_buttons, standalone=standalone)
    if not standalone:
        rt_rel = "../../assets/course-runtime"
        anti_fouc = (
            '<script>(function(){try{'
            'if(window.self!==window.top)document.documentElement.classList.add("ztjh-embedded");'
            'var p=JSON.parse(localStorage.getItem("hub_prefs_v1")||"{}");'
            'var dk={d:1,e:1,f:1,h:1};'
            'var lt=localStorage.getItem(' + json.dumps(cfg["storage_prefix"] + "_theme") + ');'
            'var emb=(window.self!==window.top);'
            'var pm=p.uiTheme?(dk[p.uiTheme]?"dark":"light"):null;'
            'var m=emb?(pm||lt||"light"):((lt==="dark"||lt==="light")?lt:(pm||"light"));'
            'document.documentElement.setAttribute("data-theme",m);'
            'var ui=p.uiTheme||(m==="dark"?"h":"g");'
            'document.documentElement.setAttribute("data-ui-theme",ui);'
            'if(p.font==="serif"||p.font==="sans")document.documentElement.setAttribute("data-font",p.font);'
            'if(p.size==="large")document.documentElement.setAttribute("data-size","large");'
            '}catch(_){}})();</script>\n'
        )
        html_doc = re.sub(
            r"<style>\s*:root\s*\{\s*color-scheme:\s*light;.*?</style>",
            anti_fouc
            + f'<link rel="stylesheet" href="{rt_rel}/course.css?v=11" />\n'
            f'<!-- ZTJH_THEME_START -->\n<link rel="stylesheet" href="{rt_rel}/unified-theme.css?v=21" />\n'
            f'<script src="{rt_rel}/reader-chrome.js?v=13" defer></script>\n<!-- ZTJH_THEME_END -->',
            html_doc,
            count=1,
            flags=re.S,
        )
        course_cfg = json.dumps({"prefix": cfg["storage_prefix"], "total": lesson_count}, ensure_ascii=False)
        html_doc = re.sub(
            r"<script>\s*\(function\(\)\s*\{\s*const LS_DONE\s*=.*?</script>",
            f'<script>window.ZTJH_COURSE = {course_cfg};</script>\n<script src="{rt_rel}/course.js?v=10"></script>',
            html_doc,
            count=1,
            flags=re.S,
        )
        html_doc = re.sub(
            r"<!-- ZTJH_HL_START -->\s*<script>.*?</script>\s*<!-- ZTJH_HL_END -->",
            f'<!-- ZTJH_HL_START -->\n<script src="{rt_rel}/code_highlight.js"></script>\n<!-- ZTJH_HL_END -->',
            html_doc,
            count=1,
            flags=re.S,
        )
        html_doc = re.sub(
            r"<!-- ZTJH_ORDER_START -->\s*<script>.*?</script>\s*<!-- ZTJH_ORDER_END -->",
            f'<!-- ZTJH_ORDER_START -->\n<script src="{rt_rel}/lesson_order_badges.js"></script>\n<!-- ZTJH_ORDER_END -->',
            html_doc,
            count=1,
            flags=re.S,
        )
        if re.search(r'<code\b[^>]*class=["\'][^"\']*\blang-html-demo\b', html_doc, re.I):
            html_doc = html_doc.replace(
                "<!-- ZTJH_ORDER_END -->",
                f'<!-- ZTJH_ORDER_END -->\n<script src="{rt_rel}/html_demo_live.js"></script>',
                1,
            )
    out_html = course_dir / f"{cfg['output_basename']}.html"
    out_html.write_text(html_doc, encoding="utf-8")

    # Quick offline audit
    ext_assets = re.findall(r'(?:src|href)=["\'](https?://[^"\']+)["\']', html_doc, re.I)
    ext_scripts = re.findall(r'<script[^>]+src=["\'](https?://[^"\']+)["\']', html_doc, re.I)
    print(
        f"[OK] {cfg['slug']}: lessons={lesson_count}, stages={len(toc)}, "
        f"{md_info}, html={out_html.stat().st_size/1024:.1f}KB, "
        f"ext_scripts={len(ext_scripts)}, ext_links={len(ext_assets)}"
    )
    if ext_scripts:
        raise RuntimeError(f"External scripts found in offline HTML: {ext_scripts}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a not in ("--standalone", "--export-md")]
    standalone_flag = "--standalone" in sys.argv[1:]
    export_md_flag = "--export-md" in sys.argv[1:]
    if not args:
        print("Usage: python hobby_book_builder.py [--standalone] [--export-md] <course_dir> [<course_dir2> ...]", file=sys.stderr)
        sys.exit(1)
    for arg in args:
        build_course(Path(arg).resolve(), standalone=standalone_flag, export_md=export_md_flag)
