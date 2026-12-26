# -*- coding: utf-8 -*-
"""Merge chapter Markdown files into one complete MD and one offline-ready interactive HTML."""
import html
import json
import os
import re
from pathlib import Path
from widgets import WIDGET_CSS, WIDGET_HTML, WIDGET_JS

BASE_DIR = Path(r"C:\Users\11154\.gemini\antigravity\scratch\unity-3d-course")
CHAPTER_DIR = BASE_DIR / "chapters"
OUT_MD = BASE_DIR / "Unity3D_零基础到求职完整教程.md"
OUT_HTML = BASE_DIR / "Unity3D_零基础到求职完整教程.html"

CHAPTER_FILES = [
    "00_intro.md",
    "01_stage1.md",
    "02_stage2.md",
    "03_stage3.md",
    "04_stage4.md",
    "05_stage5.md",
    "06_stage6.md",
    "07_stage7.md",
    "08_stage8.md",
    "09_appendix.md",
]


def inline_md(text: str) -> str:
    """Convert inline markdown safely after escaping HTML."""
    # Preserve inline code spans first
    code_spans = []

    def save_code(m):
        code_spans.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00CODE{len(code_spans) - 1}\x00"

    text = re.sub(r"`([^`]+)`", save_code, text)
    text = html.escape(text)
    # Links [label](url)
    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^)]+)\)",
        r'<a href="\2" target="_blank" rel="noopener">\1</a>',
        text,
    )
    # Bold then italic
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)
    # Restore code spans
    for i, span in enumerate(code_spans):
        text = text.replace(f"\x00CODE{i}\x00", span)
    return text


def highlight_code(code: str, lang: str) -> str:
    """Lightweight safe syntax highlighter for C#, HLSL, Bash."""
    escaped = html.escape(code)
    lang = (lang or "").lower().strip()
    if lang not in ("csharp", "cs", "hlsl", "bash", "sh"):
        return escaped

    if lang in ("bash", "sh"):
        out_lines = []
        for line in escaped.splitlines():
            if line.lstrip().startswith("#"):
                out_lines.append(f'<span class="tok-com">{line}</span>')
            elif "#" in line:
                idx = line.index("#")
                cmd = line[:idx]
                com = line[idx:]
                out_lines.append(f'{cmd}<span class="tok-com">{com}</span>')
            else:
                out_lines.append(line)
        return "\n".join(out_lines)

    # C# / HLSL token highlighter matching on raw text, then escaping per token
    keywords = (
        r"using|public|private|protected|internal|static|readonly|const|class|struct|interface|"
        r"abstract|virtual|override|void|int|float|double|bool|string|var|new|return|if|else|"
        r"switch|case|default|break|continue|for|foreach|in|while|do|try|catch|finally|throw|"
        r"true|false|null|this|base|event|delegate|async|await|yield|out|ref|params|namespace|"
        r"half|half4|float2|float3|float4|Varyings|SV_Target"
    )
    token_re = re.compile(
        r"(?P<comment>//[^\n]*)"
        r'|(?P<string>"(?:\\.|[^"\\])*")'
        r"|(?P<number>\b\d+(?:\.\d+)?f?\b)"
        r"|(?P<keyword>\b(?:" + keywords + r")\b)"
    )

    parts = []
    pos = 0
    for m in token_re.finditer(code):
        if m.start() > pos:
            parts.append(html.escape(code[pos : m.start()]))
        tok = html.escape(m.group(0))
        if m.group("comment") is not None:
            parts.append(f'<span class="tok-com">{tok}</span>')
        elif m.group("string") is not None:
            parts.append(f'<span class="tok-str">{tok}</span>')
        elif m.group("number") is not None:
            parts.append(f'<span class="tok-num">{tok}</span>')
        elif m.group("keyword") is not None:
            parts.append(f'<span class="tok-kw">{tok}</span>')
        else:
            parts.append(tok)
        pos = m.end()
    if pos < len(code):
        parts.append(html.escape(code[pos:]))
    return "".join(parts)


def convert_md_to_html(md_text: str, collect_toc: bool = True):
    """Parse markdown into clean semantic HTML + TOC structure."""
    lines = md_text.splitlines()
    n = len(lines)
    i = 0
    out = []
    toc = []
    current_group = None
    lesson_counter = 0
    section_counter = 0

    def close_list_stack(stack):
        while stack:
            out.append(f"</{stack.pop()}>")

    list_stack = []

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # Interactive widget placeholder <!-- WIDGET:name -->
        wm = re.match(r"^<!--\s*WIDGET:([a-z0-9_]+)\s*-->$", stripped)
        if wm:
            close_list_stack(list_stack)
            wname = wm.group(1)
            if wname in WIDGET_HTML:
                out.append(WIDGET_HTML[wname])
            i += 1
            continue

        # Collapsible <details><summary>...</summary>...</details> block
        if stripped == "<details>":
            close_list_stack(list_stack)
            i += 1
            summary_raw = "查看参考答案"
            if i < n:
                sm = re.match(r"^<summary>(.*)</summary>$", lines[i].strip())
                if sm:
                    summary_raw = sm.group(1).strip()
                    i += 1
            inner_lines = []
            while i < n and lines[i].strip() != "</details>":
                inner_lines.append(lines[i])
                i += 1
            if i < n and lines[i].strip() == "</details>":
                i += 1
            inner_html, _, _ = convert_md_to_html("\n".join(inner_lines), collect_toc=False)
            out.append(
                f'<details class="ans-box">'
                f'<summary>{inline_md(summary_raw)}</summary>'
                f'<div class="ans-body">{inner_html}</div>'
                f'</details>'
            )
            continue

        # Fenced code block
        if stripped.startswith("```"):
            close_list_stack(list_stack)
            lang = stripped[3:].strip()
            i += 1
            code_lines = []
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # skip closing ```
            raw_code = "\n".join(code_lines)
            lang_label = lang.upper() if lang else "CODE"
            highlighted = highlight_code(raw_code, lang)
            out.append(
                f'<div class="code-wrap">'
                f'<div class="code-bar"><span class="code-lang">{html.escape(lang_label)}</span>'
                f'<button type="button" class="copy-btn" onclick="copyCode(this)">复制</button></div>'
                f'<pre><code class="lang-{html.escape(lang)}">{highlighted}</code></pre>'
                f'</div>'
            )
            continue

        # Horizontal rule
        if re.match(r"^-{3,}$", stripped):
            close_list_stack(list_stack)
            out.append("<hr>")
            i += 1
            continue

        # Headings
        hm = re.match(r"^(#{1,4})\s+(.*)$", line)
        if hm:
            close_list_stack(list_stack)
            level = len(hm.group(1))
            title_raw = hm.group(2).strip()
            title_html = inline_md(title_raw)
            section_counter += 1
            sec_id = f"sec-{section_counter}"

            if level == 1:
                current_group = {"id": sec_id, "title": title_raw, "items": []}
                toc.append(current_group)
                out.append(f'<h1 id="{sec_id}" class="stage-title">{title_html}</h1>')
            elif level == 2:
                lesson_match = re.match(r"^第\s*(\d+)\s*课", title_raw)
                if lesson_match:
                    lesson_num = int(lesson_match.group(1))
                    lesson_counter += 1
                    lid = f"lesson-{lesson_num}"
                    if current_group is None:
                        current_group = {"id": "sec-0", "title": "课程", "items": []}
                        toc.append(current_group)
                    current_group["items"].append(
                        {"id": lid, "title": title_raw, "lesson": lesson_num}
                    )
                    badge = (
                        '<span class="badge-new">新增必修</span>'
                        if "【新增必修】" in title_raw
                        else (
                            '<span class="badge-proj">实战项目</span>'
                            if "【实战项目" in title_raw
                            else ""
                        )
                    )
                    display_title = inline_md(
                        title_raw.replace("【新增必修】", "").strip()
                    )
                    out.append(
                        f'<h2 id="{lid}" class="lesson-title" data-lesson="{lesson_num}">'
                        f'<label class="lesson-check" title="标记本课已完成">'
                        f'<input type="checkbox" data-lesson-cb="{lesson_num}" onchange="toggleLesson({lesson_num}, this.checked)">'
                        f'<span class="check-box"></span>'
                        f'</label>'
                        f'<span class="lesson-text">{display_title} {badge}</span>'
                        f'</h2>'
                    )
                else:
                    if current_group is None:
                        current_group = {"id": "sec-0", "title": "总览", "items": []}
                        toc.append(current_group)
                    current_group["items"].append(
                        {"id": sec_id, "title": title_raw, "lesson": None}
                    )
                    out.append(f'<h2 id="{sec_id}" class="sub-stage-title">{title_html}</h2>')
            elif level == 3:
                out.append(f'<h3 id="{sec_id}">{title_html}</h3>')
            else:
                out.append(f'<h4 id="{sec_id}">{title_html}</h4>')
            i += 1
            continue

        # Tables
        if "|" in line and i + 1 < n and re.match(r"^\s*\|?[\s:\-|]+\|[\s:\-|]*$", lines[i + 1]):
            close_list_stack(list_stack)
            headers = [c.strip() for c in line.strip().strip("|").split("|")]
            i += 2  # skip header and separator
            rows = []
            while i < n and "|" in lines[i] and lines[i].strip():
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            thead = "".join(f"<th>{inline_md(h)}</th>" for h in headers)
            tbody_rows = []
            for r in rows:
                tds = "".join(f"<td>{inline_md(c)}</td>" for c in r)
                tbody_rows.append(f"<tr>{tds}</tr>")
            out.append(
                f'<div class="table-wrap"><table><thead><tr>{thead}</tr></thead>'
                f'<tbody>{"".join(tbody_rows)}</tbody></table></div>'
            )
            continue

        # Blockquote
        if stripped.startswith(">"):
            close_list_stack(list_stack)
            bq_lines = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            bq_html = "<br>".join(inline_md(bl) for bl in bq_lines if bl.strip() != "")
            cls = "callout callout-task" if "通关作业" in "".join(bq_lines) else "callout"
            out.append(f'<blockquote class="{cls}">{bq_html}</blockquote>')
            continue

        # Unordered / task list
        ul_m = re.match(r"^(\s*)[-*]\s+(.*)$", line)
        if ul_m:
            indent = len(ul_m.group(1))
            content = ul_m.group(2)
            # Simple 1-level / 2-level list handling
            if not list_stack:
                out.append("<ul>")
                list_stack.append("ul")
            task_m = re.match(r"^\[([ xX])\]\s+(.*)$", content)
            if task_m:
                checked = " checked" if task_m.group(1).lower() == "x" else ""
                item_id = f"chk-{section_counter}-{i}"
                out.append(
                    f'<li class="task-item"><label>'
                    f'<input type="checkbox" data-extra-cb="{item_id}"{checked} onchange="saveExtra()"> '
                    f'<span>{inline_md(task_m.group(2))}</span></label></li>'
                )
            else:
                cls = ' class="nested-li"' if indent >= 2 else ""
                out.append(f"<li{cls}>{inline_md(content)}</li>")
            i += 1
            continue

        # Ordered list
        ol_m = re.match(r"^(\s*)\d+\.\s+(.*)$", line)
        if ol_m:
            content = ol_m.group(2)
            if not list_stack or list_stack[-1] != "ol":
                if list_stack:
                    close_list_stack(list_stack)
                out.append("<ol>")
                list_stack.append("ol")
            out.append(f"<li>{inline_md(content)}</li>")
            i += 1
            continue

        # Blank line
        if not stripped:
            close_list_stack(list_stack)
            i += 1
            continue

        # Paragraph
        close_list_stack(list_stack)
        para = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith(("#", ">", "```", "- ", "* ", "<details>", "<!--"))
                or re.match(r"^\d+\.\s+", nxt)
                or re.match(r"^-{3,}$", nxt)
                or ("|" in lines[i] and i + 1 < n and re.match(r"^\s*\|?[\s:\-|]+\|", lines[i + 1]))
            ):
                break
            para.append(nxt)
            i += 1
        out.append(f"<p>{'<br>'.join(inline_md(p) for p in para)}</p>")

    close_list_stack(list_stack)
    return "\n".join(out), toc, lesson_counter


def build_sidebar_html(toc):
    parts = []
    for idx, grp in enumerate(toc):
        open_attr = " open" if idx <= 1 else ""
        items_html = []
        for it in grp["items"]:
            lnum = it["lesson"]
            if lnum is not None:
                short = it["title"].replace("【新增必修】", "★ ").replace("【实战项目 ", "◆ 项目")
                short = short.replace("】", " ")
                items_html.append(
                    f'<a class="nav-item" href="#{it["id"]}" data-nav-lesson="{lnum}" data-search="{html.escape(it["title"].lower())}">'
                    f'<span class="nav-dot" id="dot-{lnum}"></span>'
                    f'<span class="nav-label">{html.escape(short)}</span>'
                    f'</a>'
                )
            else:
                items_html.append(
                    f'<a class="nav-item" href="#{it["id"]}" data-search="{html.escape(it["title"].lower())}">'
                    f'<span class="nav-dot nav-dot-plain"></span>'
                    f'<span class="nav-label">{html.escape(it["title"])}</span>'
                    f'</a>'
                )
        parts.append(
            f'<details class="nav-group"{open_attr}>'
            f'<summary>{html.escape(grp["title"])}</summary>'
            f'<div class="nav-items">{"".join(items_html)}</div>'
            f'</details>'
        )
    return "\n".join(parts)


def main():
    merged_parts = []
    for fname in CHAPTER_FILES:
        fpath = CHAPTER_DIR / fname
        content = fpath.read_text(encoding="utf-8").strip()
        merged_parts.append(content)
    full_md = "\n\n---\n\n".join(merged_parts) + "\n"
    OUT_MD.write_text(full_md, encoding="utf-8")

    body_html, toc, lesson_count = convert_md_to_html(full_md)
    sidebar_html = build_sidebar_html(toc)

    html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Unity 3D 零基础到求职实战 · 完整 52 课教程手册</title>
<style>
:root {{
  --bg: #f6f8fb;
  --surface: #ffffff;
  --surface-2: #f1f5f9;
  --border: #e2e8f0;
  --text: #1e293b;
  --muted: #64748b;
  --accent: #2563eb;
  --accent-soft: #eff6ff;
  --ok: #10b981;
  --ok-soft: #ecfdf5;
  --warn: #d97706;
  --warn-soft: #fffbeb;
  --code-bg: #0f172a;
  --code-text: #e2e8f0;
  --sidebar-w: 300px;
  --shadow: 0 4px 20px rgba(15, 23, 42, 0.06);
}}
[data-theme="dark"] {{
  --bg: #0b1120;
  --surface: #111827;
  --surface-2: #1f2937;
  --border: #2b3547;
  --text: #e5e7eb;
  --muted: #94a3b8;
  --accent: #60a5fa;
  --accent-soft: rgba(59, 130, 246, 0.16);
  --ok: #34d399;
  --ok-soft: rgba(16, 185, 129, 0.14);
  --warn: #fbbf24;
  --warn-soft: rgba(245, 158, 11, 0.12);
  --code-bg: #060b16;
  --code-text: #e2e8f0;
  --shadow: 0 4px 24px rgba(0, 0, 0, 0.35);
}}
* {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; }}
body {{
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.78;
  font-size: 15.5px;
}}
.read-progress {{
  position: fixed;
  top: 0; left: 0; right: 0;
  height: 3px;
  background: transparent;
  z-index: 200;
}}
.read-progress-fill {{
  height: 100%;
  width: 0%;
  background: linear-gradient(90deg, #2563eb, #10b981);
  transition: width 0.08s linear;
}}
.topbar {{
  display: none;
  position: fixed;
  top: 0; left: 0; right: 0;
  height: 54px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  padding: 0 14px;
  align-items: center;
  justify-content: space-between;
  z-index: 150;
}}
.topbar-title {{
  font-weight: 700;
  font-size: 14.5px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}}
.icon-btn {{
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text);
  border-radius: 8px;
  padding: 6px 10px;
  cursor: pointer;
  font-size: 13px;
  font-weight: 600;
}}
.icon-btn:hover {{ border-color: var(--accent); color: var(--accent); }}
.sidebar {{
  position: fixed;
  top: 0; left: 0; bottom: 0;
  width: var(--sidebar-w);
  background: var(--surface);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  z-index: 160;
  transition: transform 0.22s ease;
}}
.sb-header {{
  padding: 18px 16px 12px;
  border-bottom: 1px solid var(--border);
}}
.sb-brand {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 10px;
}}
.sb-brand h2 {{
  margin: 0;
  font-size: 15.5px;
  color: var(--text);
}}
.sb-progress {{
  background: var(--surface-2);
  border-radius: 999px;
  height: 8px;
  overflow: hidden;
  margin: 6px 0 4px;
}}
.sb-progress-bar {{
  height: 100%;
  width: 0%;
  background: linear-gradient(90deg, var(--accent), var(--ok));
  transition: width 0.25s ease;
}}
.sb-meta {{
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: var(--muted);
}}
.sb-search {{
  width: 100%;
  margin-top: 10px;
  padding: 8px 10px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--bg);
  color: var(--text);
  font-size: 13px;
  outline: none;
}}
.sb-search:focus {{ border-color: var(--accent); }}
.sb-nav {{
  flex: 1;
  overflow-y: auto;
  padding: 10px 10px 28px;
}}
.nav-group {{
  margin-bottom: 6px;
}}
.nav-group summary {{
  cursor: pointer;
  list-style: none;
  font-size: 12.5px;
  font-weight: 700;
  color: var(--text);
  padding: 7px 8px;
  border-radius: 8px;
  background: var(--surface-2);
  user-select: none;
}}
.nav-group summary::-webkit-details-marker {{ display: none; }}
.nav-group summary:hover {{ color: var(--accent); }}
.nav-items {{
  display: flex;
  flex-direction: column;
  padding: 4px 0 4px 4px;
  gap: 2px;
}}
.nav-item {{
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 5px 8px;
  border-radius: 7px;
  color: var(--muted);
  text-decoration: none;
  font-size: 12.6px;
  line-height: 1.4;
  transition: background 0.12s, color 0.12s;
}}
.nav-item:hover {{ background: var(--accent-soft); color: var(--accent); }}
.nav-item.active {{ background: var(--accent-soft); color: var(--accent); font-weight: 600; }}
.nav-dot {{
  flex-shrink: 0;
  width: 9px;
  height: 9px;
  border-radius: 50%;
  border: 1.8px solid var(--border);
  margin-top: 4px;
}}
.nav-dot.done {{
  background: var(--ok);
  border-color: var(--ok);
}}
.nav-dot-plain {{
  width: 5px;
  height: 5px;
  background: var(--border);
  border: none;
  margin: 6px 2px 0;
}}
.sb-footer {{
  padding: 10px 14px;
  border-top: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  gap: 6px;
}}
.sb-footer-row {{
  display: flex;
  gap: 6px;
}}
.sb-footer .icon-btn {{ flex: 1; text-align: center; font-size: 12px; }}
.overlay {{
  display: none;
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.45);
  z-index: 155;
}}
.main {{
  margin-left: var(--sidebar-w);
  padding: 32px 24px 96px;
}}
.content {{
  max-width: 880px;
  margin: 0 auto;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 40px 44px 56px;
  box-shadow: var(--shadow);
}}
h1.stage-title {{
  font-size: 26px;
  line-height: 1.35;
  margin: 46px 0 18px;
  padding: 14px 18px;
  border-radius: 12px;
  background: linear-gradient(135deg, var(--accent-soft), transparent);
  border-left: 5px solid var(--accent);
  scroll-margin-top: 24px;
}}
h1.stage-title:first-child {{ margin-top: 0; }}
h2.lesson-title {{
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 20px;
  margin: 34px 0 14px;
  padding-bottom: 8px;
  border-bottom: 1px solid var(--border);
  scroll-margin-top: 24px;
}}
h2.lesson-title.is-done .lesson-text {{
  color: var(--ok);
}}
h2.sub-stage-title {{
  font-size: 20px;
  margin: 30px 0 12px;
  padding-bottom: 6px;
  border-bottom: 1px dashed var(--border);
  scroll-margin-top: 24px;
}}
.lesson-check {{
  display: inline-flex;
  align-items: center;
  cursor: pointer;
  flex-shrink: 0;
}}
.lesson-check input {{ display: none; }}
.check-box {{
  width: 21px;
  height: 21px;
  border-radius: 6px;
  border: 2px solid var(--border);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  transition: all 0.15s;
  background: var(--bg);
}}
.lesson-check input:checked + .check-box {{
  background: var(--ok);
  border-color: var(--ok);
}}
.lesson-check input:checked + .check-box::after {{
  content: "✓";
  color: #fff;
  font-size: 13px;
  font-weight: 800;
}}
.badge-new, .badge-proj {{
  display: inline-block;
  font-size: 11px;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 999px;
  vertical-align: middle;
  margin-left: 6px;
}}
.badge-new {{ background: var(--warn-soft); color: var(--warn); border: 1px solid var(--warn); }}
.badge-proj {{ background: var(--ok-soft); color: var(--ok); border: 1px solid var(--ok); }}
h3 {{ font-size: 16.5px; margin: 22px 0 8px; color: var(--text); }}
h4 {{ font-size: 15px; margin: 16px 0 6px; color: var(--muted); }}
p {{ margin: 10px 0; }}
hr {{ border: none; border-top: 1px solid var(--border); margin: 32px 0; }}
ul, ol {{ padding-left: 22px; margin: 8px 0 12px; }}
li {{ margin: 5px 0; }}
li.nested-li {{ margin-left: 18px; list-style-type: circle; }}
li.task-item {{ list-style: none; margin-left: -18px; }}
li.task-item label {{ display: flex; align-items: flex-start; gap: 8px; cursor: pointer; }}
li.task-item input {{ margin-top: 5px; accent-color: var(--ok); }}
code {{
  font-family: "JetBrains Mono", "Cascadia Code", Consolas, Monaco, monospace;
  font-size: 0.89em;
  background: var(--surface-2);
  color: var(--accent);
  padding: 2px 6px;
  border-radius: 5px;
}}
.code-wrap {{
  margin: 14px 0 18px;
  border-radius: 11px;
  overflow: hidden;
  border: 1px solid #1e293b;
  background: var(--code-bg);
}}
.code-bar {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 6px 12px;
  background: rgba(255, 255, 255, 0.05);
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}}
.code-lang {{ font-size: 11px; font-weight: 700; color: #94a3b8; letter-spacing: 0.05em; }}
.copy-btn {{
  background: rgba(255, 255, 255, 0.09);
  border: none;
  color: #cbd5e1;
  font-size: 11.5px;
  padding: 3px 9px;
  border-radius: 5px;
  cursor: pointer;
}}
.copy-btn:hover {{ background: var(--accent); color: #fff; }}
pre {{
  margin: 0;
  padding: 14px 16px;
  overflow-x: auto;
  color: var(--code-text);
  font-size: 13.4px;
  line-height: 1.62;
}}
pre code {{
  background: transparent;
  color: inherit;
  padding: 0;
  font-size: inherit;
}}
.tok-com {{ color: #6b7280; font-style: italic; }}
.tok-str {{ color: #86efac; }}
.tok-num {{ color: #fca5a5; }}
.tok-kw {{ color: #93c5fd; font-weight: 600; }}
.table-wrap {{
  overflow-x: auto;
  margin: 14px 0 18px;
  border-radius: 10px;
  border: 1px solid var(--border);
}}
table {{
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}}
th, td {{
  padding: 10px 12px;
  border-bottom: 1px solid var(--border);
  text-align: left;
  vertical-align: top;
}}
th {{ background: var(--surface-2); font-weight: 700; }}
tr:last-child td {{ border-bottom: none; }}
.callout {{
  margin: 14px 0;
  padding: 12px 16px;
  border-left: 4px solid var(--accent);
  background: var(--accent-soft);
  border-radius: 0 10px 10px 0;
  font-size: 14.5px;
}}
.callout-task {{
  border-left-color: var(--ok);
  background: var(--ok-soft);
}}
.back-top {{
  position: fixed;
  right: 22px;
  bottom: 22px;
  width: 42px;
  height: 42px;
  border-radius: 50%;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  font-size: 18px;
  box-shadow: var(--shadow);
  cursor: pointer;
  display: none;
  z-index: 120;
}}
.back-top:hover {{ border-color: var(--accent); color: var(--accent); }}
@media (max-width: 960px) {{
  .topbar {{ display: flex; }}
  .sidebar {{ transform: translateX(-100%); box-shadow: var(--shadow); }}
  .sidebar.open {{ transform: translateX(0); }}
  .overlay.show {{ display: block; }}
  .main {{ margin-left: 0; padding: 68px 12px 72px; }}
  .content {{ padding: 24px 18px 40px; border-radius: 12px; }}
  h1.stage-title {{ font-size: 21px; scroll-margin-top: 66px; }}
  h2.lesson-title, h2.sub-stage-title {{ font-size: 17.5px; scroll-margin-top: 66px; }}
}}
@media print {{
  .sidebar, .topbar, .back-top, .copy-btn, .read-progress {{ display: none !important; }}
  .main {{ margin-left: 0; padding: 0; }}
  .content {{ border: none; box-shadow: none; padding: 0; max-width: 100%; }}
  body {{ background: #fff; color: #000; font-size: 11.5pt; }}
  .code-wrap {{ border: 1px solid #cbd5e1; break-inside: avoid; }}
  pre {{ white-space: pre-wrap; word-break: break-word; color: #111; background: #f8fafc; }}
  .tok-com {{ color: #64748b; }}
  .tok-str {{ color: #166534; }}
  .tok-num {{ color: #b91c1c; }}
  .tok-kw {{ color: #1d4ed8; }}
  h1.stage-title {{ page-break-before: always; background: #f1f5f9 !important; }}
  h1.stage-title:first-child {{ page-break-before: avoid; }}
}}
{WIDGET_CSS}
</style>
</head>
<body>
<div class="read-progress"><div class="read-progress-fill" id="readFill"></div></div>

<header class="topbar">
  <button type="button" class="icon-btn" onclick="toggleSidebar(true)">☰ 目录</button>
  <span class="topbar-title">Unity 3D · 52 课完整教程</span>
  <button type="button" class="icon-btn" onclick="toggleTheme()" id="themeBtnMob">🌙</button>
</header>

<div class="overlay" id="overlay" onclick="toggleSidebar(false)"></div>

<aside class="sidebar" id="sidebar">
  <div class="sb-header">
    <div class="sb-brand">
      <h2>🎮 Unity 3D 教程手册</h2>
      <button type="button" class="icon-btn" onclick="toggleTheme()" id="themeBtnDesk" title="切换深浅色">🌙</button>
    </div>
    <div class="sb-progress"><div class="sb-progress-bar" id="progBar"></div></div>
    <div class="sb-meta">
      <span id="progText">已完成 0 / {lesson_count} 课</span>
      <span id="progPct">0%</span>
    </div>
    <input type="search" class="sb-search" id="searchInput" placeholder="搜索课程、名词（如 对象池、GC）…" oninput="filterNav(this.value)">
  </div>
  <nav class="sb-nav" id="sbNav">
    {sidebar_html}
  </nav>
  <div class="sb-footer">
    <div class="sb-footer-row">
      <button type="button" class="icon-btn" onclick="exportProgress()" title="把学习进度保存成 JSON 文件，发到手机或新电脑导入">⬇ 导出进度</button>
      <button type="button" class="icon-btn" onclick="document.getElementById('importFile').click()" title="从导出的 JSON 文件恢复学习进度">⬆ 导入进度</button>
      <input type="file" id="importFile" accept=".json,application/json" style="display:none" onchange="importProgress(this)">
    </div>
    <div class="sb-footer-row">
      <button type="button" class="icon-btn" onclick="window.print()">🖨 打印 / PDF</button>
      <button type="button" class="icon-btn" onclick="resetProgress()">↺ 重置进度</button>
    </div>
  </div>
</aside>

<main class="main">
  <article class="content" id="content">
    {body_html}
  </article>
</main>

<button type="button" class="back-top" id="backTop" onclick="window.scrollTo({{top:0,behavior:'smooth'}})" title="回到顶部">↑</button>

<script>
const TOTAL_LESSONS = {lesson_count};
const KEY_LESSONS = 'unity3d_course_done_v1';
const KEY_EXTRA = 'unity3d_course_extra_v1';
const KEY_THEME = 'unity3d_course_theme_v1';

function getDoneSet() {{
  try {{ return new Set(JSON.parse(localStorage.getItem(KEY_LESSONS) || '[]')); }}
  catch (e) {{ return new Set(); }}
}}
function saveDoneSet(s) {{
  localStorage.setItem(KEY_LESSONS, JSON.stringify([...s]));
}}
function updateProgressUI() {{
  const done = getDoneSet();
  document.querySelectorAll('[data-lesson-cb]').forEach(cb => {{
    const n = Number(cb.dataset.lessonCb);
    const isDone = done.has(n);
    cb.checked = isDone;
    const h2 = cb.closest('h2.lesson-title');
    if (h2) h2.classList.toggle('is-done', isDone);
    const dot = document.getElementById('dot-' + n);
    if (dot) dot.classList.toggle('done', isDone);
  }});
  const count = done.size;
  const pct = TOTAL_LESSONS ? Math.round((count / TOTAL_LESSONS) * 100) : 0;
  document.getElementById('progBar').style.width = pct + '%';
  document.getElementById('progText').textContent = `已完成 ${{count}} / ${{TOTAL_LESSONS}} 课`;
  document.getElementById('progPct').textContent = pct + '%';
}}
function toggleLesson(n, checked) {{
  const done = getDoneSet();
  if (checked) done.add(n); else done.delete(n);
  saveDoneSet(done);
  updateProgressUI();
}}
function saveExtra() {{
  const state = {{}};
  document.querySelectorAll('[data-extra-cb]').forEach(cb => {{
    state[cb.dataset.extraCb] = cb.checked;
  }});
  localStorage.setItem(KEY_EXTRA, JSON.stringify(state));
}}
function loadExtra() {{
  try {{
    const state = JSON.parse(localStorage.getItem(KEY_EXTRA) || '{{}}');
    document.querySelectorAll('[data-extra-cb]').forEach(cb => {{
      if (cb.dataset.extraCb in state) cb.checked = !!state[cb.dataset.extraCb];
    }});
  }} catch (e) {{}}
}}
function resetProgress() {{
  if (!confirm('确定要清空所有已勾选的课程进度吗？')) return;
  localStorage.removeItem(KEY_LESSONS);
  localStorage.removeItem(KEY_EXTRA);
  document.querySelectorAll('[data-extra-cb]').forEach(cb => cb.checked = false);
  updateProgressUI();
}}
function exportProgress() {{
  let extra = {{}};
  try {{ extra = JSON.parse(localStorage.getItem(KEY_EXTRA) || '{{}}'); }} catch (e) {{}}
  const payload = {{
    app: 'unity3d-52-course',
    version: 1,
    exportedAt: new Date().toISOString(),
    lessons: [...getDoneSet()].sort((a, b) => a - b),
    extra: extra,
    theme: document.documentElement.getAttribute('data-theme') || 'light'
  }};
  const blob = new Blob([JSON.stringify(payload, null, 2)], {{ type: 'application/json' }});
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'unity3d_progress.json';
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}}
function importProgress(input) {{
  const file = input.files && input.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {{
    try {{
      const data = JSON.parse(String(reader.result || ''));
      if (!data || !Array.isArray(data.lessons)) throw new Error('格式无效');
      const valid = [...new Set(data.lessons.map(Number).filter(n => Number.isInteger(n) && n >= 1 && n <= TOTAL_LESSONS))];
      saveDoneSet(new Set(valid));
      if (data.extra && typeof data.extra === 'object') {{
        localStorage.setItem(KEY_EXTRA, JSON.stringify(data.extra));
        loadExtra();
      }}
      if (data.theme === 'dark' || data.theme === 'light') {{
        applyTheme(data.theme);
        if (typeof c3dDraw === 'function') c3dDraw();
        if (typeof dcDraw === 'function') dcDraw();
      }}
      updateProgressUI();
      alert(`已成功导入 ${{valid.length}} / ${{TOTAL_LESSONS}} 课的学习进度！`);
    }} catch (err) {{
      alert('导入失败：请选择本手册导出的 unity3d_progress.json 文件。');
    }} finally {{
      input.value = '';
    }}
  }};
  reader.readAsText(file, 'utf-8');
}}
function applyTheme(theme) {{
  document.documentElement.setAttribute('data-theme', theme);
  const icon = theme === 'dark' ? '☀️' : '🌙';
  document.getElementById('themeBtnDesk').textContent = icon;
  document.getElementById('themeBtnMob').textContent = icon;
  localStorage.setItem(KEY_THEME, theme);
}}
function toggleTheme() {{
  const cur = document.documentElement.getAttribute('data-theme') || 'light';
  applyTheme(cur === 'dark' ? 'light' : 'dark');
  if (typeof c3dDraw === 'function') c3dDraw();
  if (typeof dcDraw === 'function') dcDraw();
}}
function toggleSidebar(open) {{
  document.getElementById('sidebar').classList.toggle('open', open);
  document.getElementById('overlay').classList.toggle('show', open);
}}
function filterNav(q) {{
  const kw = q.trim().toLowerCase();
  document.querySelectorAll('.nav-group').forEach(grp => {{
    let any = false;
    grp.querySelectorAll('.nav-item').forEach(it => {{
      const hit = !kw || it.dataset.search.includes(kw);
      it.style.display = hit ? 'flex' : 'none';
      if (hit) any = true;
    }});
    grp.style.display = any ? 'block' : 'none';
    if (kw && any) grp.open = true;
  }});
}}
function copyCode(btn) {{
  const code = btn.closest('.code-wrap').querySelector('pre code').innerText;
  const done = () => {{
    const old = btn.textContent;
    btn.textContent = '已复制 ✓';
    setTimeout(() => btn.textContent = old, 1400);
  }};
  if (navigator.clipboard && window.isSecureContext) {{
    navigator.clipboard.writeText(code).then(done).catch(() => fallbackCopy(code, done));
  }} else {{
    fallbackCopy(code, done);
  }}
}}
function fallbackCopy(text, cb) {{
  const ta = document.createElement('textarea');
  ta.value = text;
  ta.style.position = 'fixed';
  ta.style.left = '-9999px';
  document.body.appendChild(ta);
  ta.select();
  try {{ document.execCommand('copy'); cb(); }} catch (e) {{}}
  document.body.removeChild(ta);
}}

// Close mobile drawer when clicking a nav link
document.querySelectorAll('.nav-item').forEach(a => {{
  a.addEventListener('click', () => {{
    if (window.innerWidth <= 960) toggleSidebar(false);
    document.querySelectorAll('.nav-item.active').forEach(x => x.classList.remove('active'));
    a.classList.add('active');
  }});
}});

// Reading progress + back to top
window.addEventListener('scroll', () => {{
  const docH = document.documentElement.scrollHeight - window.innerHeight;
  const pct = docH > 0 ? Math.min(100, Math.max(0, (window.scrollY / docH) * 100)) : 0;
  document.getElementById('readFill').style.width = pct + '%';
  document.getElementById('backTop').style.display = window.scrollY > 500 ? 'block' : 'none';
}}, {{ passive: true }});

// Init
applyTheme(localStorage.getItem(KEY_THEME) || (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'));
updateProgressUI();
loadExtra();
{WIDGET_JS}
</script>
</body>
</html>
"""
    OUT_HTML.write_text(html_doc, encoding="utf-8")

    print(f"MD written:   {OUT_MD} ({OUT_MD.stat().st_size:,} bytes)")
    print(f"HTML written: {OUT_HTML} ({OUT_HTML.stat().st_size:,} bytes)")
    print(f"Lessons indexed: {lesson_count}")


if __name__ == "__main__":
    main()
