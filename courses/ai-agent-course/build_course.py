#!/usr/bin/env python3
"""Merge chapter Markdown files into one textbook .md and one offline self-contained .html."""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CHAPTERS_DIR = BASE_DIR / "chapters"
OUT_MD = BASE_DIR / "AI_Agent_零基础到就业全套教程.md"
OUT_HTML = BASE_DIR / "AI_Agent_零基础到就业全套教程.html"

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
    "09_stage9.md",
    "10_stage10.md",
    "11_appendices.md",
]


def format_inline(raw: str) -> str:
    """Convert inline Markdown safely to HTML with placeholders for code spans."""
    placeholders: list[str] = []

    def stash(snippet: str) -> str:
        idx = len(placeholders)
        placeholders.append(snippet)
        return f"\x00PH{idx}\x00"

    # 1. Inline code spans first
    def repl_code(m: re.Match[str]) -> str:
        code = m.group(1)
        esc = html.escape(code)
        # Style lesson badges cleanly
        if code in ("【首份工作必学】", "【加分进阶】", "【看方向选学】"):
            cls_map = {
                "【首份工作必学】": "badge badge-core",
                "【加分进阶】": "badge badge-plus",
                "【看方向选学】": "badge badge-opt",
            }
            return stash(f'<span class="{cls_map[code]}">{esc}</span>')
        return stash(f"<code>{esc}</code>")

    text = re.sub(r"`([^`]+)`", repl_code, raw)

    # 2. Escape everything else
    text = html.escape(text, quote=False)

    # 3. Safe links [label](url)
    def repl_link(m: re.Match[str]) -> str:
        label, url = m.group(1), m.group(2).strip()
        if url.startswith(("https://", "http://", "#")):
            safe_url = html.escape(url, quote=True)
            ext = ' target="_blank" rel="noopener noreferrer"' if url.startswith("http") else ""
            return f'<a href="{safe_url}"{ext}>{label}</a>'
        return m.group(0)

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, text)

    # 4. Bold and italic
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", text)

    # 5. Restore placeholders
    for idx, snippet in enumerate(placeholders):
        text = text.replace(f"\x00PH{idx}\x00", snippet)

    return text


def detect_tag(title: str) -> str:
    if "【首份工作必学】" in title:
        return "core"
    if "【加分进阶】" in title:
        return "plus"
    if "【看方向选学】" in title:
        return "opt"
    return "core"


def strip_md_ticks(title: str) -> str:
    return re.sub(r"`([^`]+)`", r"\1", title).strip()


def split_table_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith(r"\|"):
        s = s[:-1]
    return [cell.strip().replace(r"\|", "|") for cell in re.split(r"(?<!\\)\|", s)]


def is_table_sep(line: str) -> bool:
    s = line.strip()
    if "|" not in s:
        return False
    cells = split_table_row(s)
    if not cells:
        return False
    return all(bool(re.fullmatch(r":?-{2,}:?", c)) for c in cells)


def parse_markdown(md_text: str) -> tuple[str, list[dict], int]:
    """Parse book Markdown into body HTML and structured TOC."""
    lines = md_text.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    toc: list[dict] = []
    current_stage: dict | None = None
    lesson_count = 0
    in_lesson = False

    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()

        # Blank line
        if not stripped:
            i += 1
            continue

        # Fenced code block
        fence_m = re.match(r"^(`{3,})\s*([A-Za-z0-9_+-]*)\s*$", stripped)
        if fence_m:
            fence = fence_m.group(1)
            lang = fence_m.group(2) or "text"
            code_lines: list[str] = []
            i += 1
            closed = False
            while i < n:
                if lines[i].strip().startswith(fence) and lines[i].strip().strip("`") == "":
                    closed = True
                    i += 1
                    break
                code_lines.append(lines[i])
                i += 1
            if not closed:
                print(f"WARNING: Unclosed code fence near line {i}", file=sys.stderr)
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
            plain_title = strip_md_ticks(raw_title)

            if level == 1:
                out.append(f'<h1 id="top" class="book-title">{format_inline(raw_title)}</h1>')
            elif level == 2:
                if in_lesson:
                    out.append("</article>")
                    in_lesson = False
                stage_m = re.match(r"^阶段([一二三四五六七八九十]+)[：:]", plain_title)
                if stage_m:
                    sid = f"stage-{len([t for t in toc if t['type'] == 'stage']) + 1}"
                    current_stage = {"type": "stage", "id": sid, "title": plain_title, "lessons": []}
                    toc.append(current_stage)
                    out.append(f'<h2 id="{sid}" class="stage-heading">{format_inline(raw_title)}</h2>')
                elif plain_title.startswith("附录"):
                    sid = "appendices"
                    current_stage = {"type": "appendix", "id": sid, "title": plain_title, "lessons": []}
                    toc.append(current_stage)
                    out.append(f'<h2 id="{sid}" class="stage-heading appendix-heading">{format_inline(raw_title)}</h2>')
                else:
                    sid = f"intro-{len(toc) + 1}"
                    current_stage = None
                    toc.append({"type": "intro", "id": sid, "title": plain_title, "lessons": []})
                    out.append(f'<h2 id="{sid}" class="intro-heading">{format_inline(raw_title)}</h2>')
            elif level == 3:
                lm = re.match(r"^第\s*(\d+)\s*课", plain_title)
                am = re.match(r"^附录\s*([A-Z])[：:]", plain_title)
                if lm:
                    if in_lesson:
                        out.append("</article>")
                    lnum = int(lm.group(1))
                    lid = f"lesson-{lnum}"
                    tag = detect_tag(plain_title)
                    lesson_count += 1
                    clean_label = re.sub(r"\s*【(?:首份工作必学|加分进阶|看方向选学)】\s*", "", plain_title).strip()
                    if current_stage is not None:
                        current_stage["lessons"].append(
                            {"num": lnum, "id": lid, "title": clean_label, "tag": tag}
                        )
                    out.append(f'<article class="lesson-card" id="{lid}" data-lesson="{lnum}" data-tag="{tag}">')
                    out.append(
                        f'<div class="lesson-header">'
                        f'<h3 class="lesson-title">{format_inline(raw_title)}</h3>'
                        f'<label class="done-toggle" title="标记本课已学完">'
                        f'<input type="checkbox" class="lesson-check" data-lesson-id="{lnum}" />'
                        f'<span>已学完</span></label>'
                        f'</div>'
                    )
                    in_lesson = True
                elif am:
                    if in_lesson:
                        out.append("</article>")
                    aletter = am.group(1).lower()
                    aid = f"appendix-{aletter}"
                    if current_stage is not None:
                        current_stage["lessons"].append(
                            {"num": f"A-{aletter}", "id": aid, "title": plain_title, "tag": "appendix"}
                        )
                    out.append(f'<article class="lesson-card appendix-card" id="{aid}" data-appendix="{aletter}" data-tag="appendix">')
                    out.append(
                        f'<div class="lesson-header">'
                        f'<h3 class="lesson-title">{format_inline(raw_title)}</h3>'
                        f'<span class="badge badge-app">附录</span>'
                        f'</div>'
                    )
                    in_lesson = True
                else:
                    out.append(f"<h3>{format_inline(raw_title)}</h3>")
            elif level == 4:
                if plain_title.startswith(("本阶段过关自检清单", "写在最后")):
                    if in_lesson:
                        out.append("</article>")
                        in_lesson = False
                    out.append(f'<div class="stage-check-head"><h4>{format_inline(raw_title)}</h4></div>')
                else:
                    out.append(f"<h4>{format_inline(raw_title)}</h4>")
            else:
                out.append(f"<h5>{format_inline(raw_title)}</h5>")
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            bq_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                content = re.sub(r"^\s*>\s?", "", lines[i])
                bq_lines.append(content)
                i += 1
            bq_html = "<br />".join(format_inline(bl) for bl in bq_lines if bl.strip())
            out.append(f"<blockquote>{bq_html}</blockquote>")
            continue

        # Table
        if "|" in line and i + 1 < n and is_table_sep(lines[i + 1]):
            headers = split_table_row(line)
            i += 2
            rows: list[list[str]] = []
            while i < n and "|" in lines[i] and lines[i].strip():
                rows.append(split_table_row(lines[i]))
                i += 1
            th = "".join(f"<th>{format_inline(c)}</th>" for c in headers)
            trs = []
            for r in rows:
                # Pad/trim to header length
                padded = r + [""] * max(0, len(headers) - len(r))
                tds = "".join(f"<td>{format_inline(c)}</td>" for c in padded[: len(headers)])
                trs.append(f"<tr>{tds}</tr>")
            out.append(
                f'<div class="table-wrap"><table><thead><tr>{th}</tr></thead>'
                f'<tbody>{"".join(trs)}</tbody></table></div>'
            )
            continue

        # Unordered list (supports simple nesting & task checkboxes)
        if re.match(r"^\s*[-*+]\s+", line):
            items: list[tuple[int, str]] = []
            while i < n:
                lm = re.match(r"^(\s*)[-*+]\s+(.*)$", lines[i])
                if lm:
                    indent = len(lm.group(1).expandtabs(4))
                    items.append((indent, lm.group(2).strip()))
                    i += 1
                elif lines[i].strip() and re.match(r"^\s{2,}\S", lines[i]) and items:
                    # Continuation line
                    prev_ind, prev_txt = items[-1]
                    items[-1] = (prev_ind, prev_txt + " " + lines[i].strip())
                    i += 1
                else:
                    break
            li_html: list[str] = []
            for idx_item, (ind, txt) in enumerate(items):
                cls = ' class="nested-li"' if ind >= 2 else ""
                tm = re.match(r"^\[([ xX])\]\s+(.*)$", txt)
                if tm:
                    checked = " checked" if tm.group(1).lower() == "x" else ""
                    li_html.append(
                        f'<li class="task-li"><label>'
                        f'<input type="checkbox" class="stage-task" data-task-key="{len(out)}-{idx_item}"{checked} />'
                        f'<span>{format_inline(tm.group(2))}</span></label></li>'
                    )
                else:
                    li_html.append(f"<li{cls}>{format_inline(txt)}</li>")
            out.append(f'<ul>{"".join(li_html)}</ul>')
            continue

        # Ordered list
        if re.match(r"^\s*\d+[.)]\s+", line):
            oitems: list[str] = []
            while i < n:
                om = re.match(r"^\s*\d+[.)]\s+(.*)$", lines[i])
                if om:
                    oitems.append(om.group(1).strip())
                    i += 1
                elif lines[i].strip() and re.match(r"^\s{2,}\S", lines[i]) and oitems:
                    oitems[-1] = oitems[-1] + " " + lines[i].strip()
                    i += 1
                else:
                    break
            li_html = "".join(f"<li>{format_inline(txt)}</li>" for txt in oitems)
            out.append(f"<ol>{li_html}</ol>")
            continue

        # Paragraph
        para_lines = [stripped]
        i += 1
        while i < n:
            nxt = lines[i]
            ns = nxt.strip()
            if (
                not ns
                or ns.startswith(("#", ">", "```"))
                or re.fullmatch(r"(?:-{3,}|\*{3,}|_{3,})", ns)
                or re.match(r"^\s*[-*+]\s+", nxt)
                or re.match(r"^\s*\d+[.)]\s+", nxt)
                or ("|" in nxt and i + 1 < n and is_table_sep(lines[i + 1]))
            ):
                break
            para_lines.append(ns)
            i += 1
        out.append(f"<p>{format_inline(' '.join(para_lines))}</p>")

    if in_lesson:
        out.append("</article>")

    return "\n".join(out), toc, lesson_count


def build_toc_html(toc: list[dict]) -> str:
    parts: list[str] = []
    for entry in toc:
        eid = html.escape(entry["id"])
        etitle = html.escape(entry["title"])
        if entry["type"] == "intro":
            parts.append(f'<a class="toc-intro-link" href="#{eid}">{etitle}</a>')
        else:
            short_title = etitle.split("：", 1)
            label_main = f"<strong>{short_title[0]}</strong>" + (f"：{short_title[1]}" if len(short_title) > 1 else "")
            links = []
            for l in entry["lessons"]:
                lid = html.escape(l["id"])
                lt = html.escape(l["title"])
                tag = l["tag"]
                if tag == "appendix":
                    links.append(
                        f'<a class="toc-lesson toc-appendix" href="#{lid}" data-appendix="{l["num"]}" data-tag="appendix">'
                        f'<span class="toc-check">·</span>'
                        f'<span class="toc-text">{lt}</span>'
                        f'</a>'
                    )
                else:
                    dot_cls = {"core": "dot-core", "plus": "dot-plus", "opt": "dot-opt"}.get(tag, "dot-core")
                    tag_label = {"core": "必学", "plus": "进阶", "opt": "选学"}.get(tag, "必学")
                    links.append(
                        f'<a class="toc-lesson" href="#{lid}" data-lesson="{l["num"]}" data-tag="{tag}">'
                        f'<span class="toc-check" data-toc-check="{l["num"]}">○</span>'
                        f'<span class="toc-text">{lt}</span>'
                        f'<span class="toc-dot {dot_cls}" title="{tag_label}"></span>'
                        f'</a>'
                    )
            parts.append(
                f'<details class="toc-stage" open>'
                f'<summary>{label_main}</summary>'
                f'<div class="toc-lessons">{"".join(links)}</div>'
                f'</details>'
            )
    return "\n".join(parts)


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>AI Agent 开发：零基础到就业精通全套教程（72 课完整版）</title>
<style>
  :root {
    --bg: #f8f9fb;
    --surface: #ffffff;
    --surface-2: #f1f5f9;
    --text: #1e293b;
    --muted: #64748b;
    --border: #e2e8f0;
    --accent: #2563eb;
    --accent-soft: #eff6ff;
    --core-bg: #dbeafe; --core-fg: #1d4ed8;
    --plus-bg: #fef3c7; --plus-fg: #b45309;
    --opt-bg: #e2e8f0;  --opt-fg: #475569;
    --success: #16a34a;
    --code-bg: #0f172a; --code-fg: #e2e8f0; --code-bar: #1e293b;
    --quote-bg: #f0f9ff; --quote-border: #38bdf8;
    --font-size: 16px;
    --sidebar-w: 310px;
  }
  [data-theme="dark"] {
    --bg: #0b1120;
    --surface: #111827;
    --surface-2: #1f2937;
    --text: #e5e7eb;
    --muted: #9ca3af;
    --border: #283548;
    --accent: #60a5fa;
    --accent-soft: #172554;
    --core-bg: #1e3a8a; --core-fg: #bfdbfe;
    --plus-bg: #78350f; --plus-fg: #fde68a;
    --opt-bg: #334155;  --opt-fg: #cbd5e1;
    --success: #4ade80;
    --code-bg: #020617; --code-fg: #e2e8f0; --code-bar: #0f172a;
    --quote-bg: #0c2238; --quote-border: #38bdf8;
  }
  * { box-sizing: border-box; }
  html { scroll-behavior: smooth; }
  body {
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
    font-size: var(--font-size);
    line-height: 1.78;
  }
  #read-progress {
    position: fixed; top: 0; left: 0; height: 3px; width: 0%;
    background: var(--accent); z-index: 100; transition: width 0.1s linear;
  }
  .layout { display: flex; min-height: 100vh; }

  /* Sidebar */
  .sidebar {
    position: fixed; top: 0; left: 0; bottom: 0; width: var(--sidebar-w);
    background: var(--surface); border-right: 1px solid var(--border);
    display: flex; flex-direction: column; z-index: 50;
    transition: transform 0.22s ease;
  }
  .sidebar-head { padding: 16px 16px 12px; border-bottom: 1px solid var(--border); }
  .brand { font-size: 15px; font-weight: 700; color: var(--text); margin-bottom: 10px; display: flex; align-items: center; justify-content: space-between; gap: 8px; }
  .brand small { font-weight: 500; color: var(--muted); font-size: 12px; }
  .progress-wrap { background: var(--surface-2); border-radius: 999px; height: 8px; overflow: hidden; margin-bottom: 6px; }
  .progress-fill { height: 100%; width: 0%; background: var(--success); transition: width 0.2s ease; }
  .progress-meta { display: flex; justify-content: space-between; font-size: 12px; color: var(--muted); }
  .reset-link { background: none; border: none; color: var(--muted); cursor: pointer; font-size: 12px; padding: 0; text-decoration: underline; }
  .reset-link:hover { color: var(--text); }
  .search-box {
    width: 100%; margin-top: 10px; padding: 8px 10px;
    border-radius: 8px; border: 1px solid var(--border);
    background: var(--bg); color: var(--text); font-size: 13px; outline: none;
  }
  .search-box:focus { border-color: var(--accent); }
  .filter-row { display: flex; gap: 6px; margin-top: 8px; flex-wrap: wrap; }
  .filter-btn {
    flex: 1; min-width: 52px; padding: 4px 6px; font-size: 12px;
    border-radius: 6px; border: 1px solid var(--border);
    background: var(--surface); color: var(--muted); cursor: pointer;
  }
  .filter-btn.active { background: var(--accent); color: #fff; border-color: var(--accent); }
  .toc-scroll { flex: 1; overflow-y: auto; padding: 10px 10px 28px; }
  .toc-intro-link {
    display: block; padding: 6px 10px; border-radius: 6px;
    color: var(--muted); text-decoration: none; font-size: 13px; margin-bottom: 2px;
  }
  .toc-intro-link:hover { background: var(--surface-2); color: var(--text); }
  .toc-stage { margin-top: 8px; border-top: 1px solid var(--border); padding-top: 6px; }
  .toc-stage summary {
    cursor: pointer; font-size: 13px; padding: 5px 6px; border-radius: 6px;
    color: var(--text); list-style: none; user-select: none;
  }
  .toc-stage summary:hover { background: var(--surface-2); }
  .toc-lessons { display: flex; flex-direction: column; gap: 2px; padding: 4px 0 4px 4px; }
  .toc-lesson {
    display: flex; align-items: flex-start; gap: 6px; padding: 5px 8px;
    border-radius: 6px; text-decoration: none; color: var(--muted);
    font-size: 12.5px; line-height: 1.45;
  }
  .toc-lesson:hover { background: var(--surface-2); color: var(--text); }
  .toc-lesson.active { background: var(--accent-soft); color: var(--accent); font-weight: 600; }
  .toc-lesson.is-done .toc-check { color: var(--success); }
  .toc-lesson.is-done .toc-text { text-decoration: line-through; opacity: 0.72; }
  .toc-check { flex-shrink: 0; font-size: 12px; width: 14px; text-align: center; }
  .toc-text { flex: 1; }
  .toc-dot { width: 6px; height: 6px; border-radius: 50%; margin-top: 6px; flex-shrink: 0; }
  .dot-core { background: var(--core-fg); }
  .dot-plus { background: var(--plus-fg); }
  .dot-opt  { background: var(--muted); }

  /* Top mobile/utility bar */
  .topbar {
    position: sticky; top: 0; z-index: 30;
    background: color-mix(in srgb, var(--surface) 92%, transparent);
    backdrop-filter: blur(8px);
    border-bottom: 1px solid var(--border);
    padding: 8px 20px; display: flex; align-items: center; justify-content: space-between; gap: 10px;
  }
  .topbar-left { display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--muted); min-width: 0; }
  .topbar-title { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .topbar-actions { display: flex; align-items: center; gap: 6px; flex-shrink: 0; }
  .icon-btn {
    border: 1px solid var(--border); background: var(--surface); color: var(--text);
    border-radius: 7px; padding: 5px 10px; font-size: 12.5px; cursor: pointer;
  }
  .icon-btn:hover { background: var(--surface-2); }
  .menu-btn { display: none; }
  .backdrop { display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.45); z-index: 40; }

  /* Main content */
  .main { flex: 1; margin-left: var(--sidebar-w); min-width: 0; }
  .content { max-width: 860px; margin: 0 auto; padding: 28px 28px 80px; }
  .book-title { font-size: 28px; line-height: 1.3; margin: 8px 0 18px; letter-spacing: -0.02em; }
  .intro-heading { font-size: 20px; margin-top: 32px; padding-bottom: 6px; border-bottom: 2px solid var(--border); }
  .stage-heading {
    font-size: 22px; margin: 52px 0 20px; padding: 14px 18px;
    background: var(--accent-soft); border-left: 5px solid var(--accent);
    border-radius: 0 10px 10px 0; line-height: 1.4;
  }
  .stage-check-head {
    margin: 22px 0 8px; padding: 10px 16px;
    background: var(--surface); border: 1px solid var(--border);
    border-left: 4px solid var(--success); border-radius: 0 10px 10px 0;
  }
  .stage-check-head h4 { margin: 0; color: var(--success); }
  .lesson-card {
    background: var(--surface); border: 1px solid var(--border); border-radius: 14px;
    padding: 24px 26px; margin-bottom: 26px; scroll-margin-top: 64px;
    box-shadow: 0 1px 2px rgba(0,0,0,0.03);
  }
  .lesson-header {
    display: flex; align-items: flex-start; justify-content: space-between; gap: 14px;
    padding-bottom: 12px; border-bottom: 1px solid var(--border); margin-bottom: 14px;
  }
  .lesson-title { margin: 0; font-size: 19px; line-height: 1.45; flex: 1; }
  .done-toggle {
    display: inline-flex; align-items: center; gap: 5px; font-size: 12.5px;
    color: var(--muted); cursor: pointer; user-select: none; white-space: nowrap;
    padding: 4px 10px; border: 1px solid var(--border); border-radius: 999px; background: var(--bg);
    flex-shrink: 0; margin-top: 2px;
  }
  .done-toggle input { accent-color: var(--success); cursor: pointer; }
  .lesson-card.is-done { border-color: color-mix(in srgb, var(--success) 45%, var(--border)); }
  .lesson-card.is-done .done-toggle { color: var(--success); border-color: var(--success); }

  h4 { font-size: 15.5px; margin: 22px 0 8px; color: var(--accent); }
  h5 { font-size: 14.5px; margin: 16px 0 6px; }
  p { margin: 10px 0; }
  ul, ol { margin: 8px 0 12px; padding-left: 24px; }
  li { margin: 5px 0; }
  li.nested-li { margin-left: 20px; list-style-type: circle; }
  li.task-li { list-style: none; margin-left: -18px; }
  li.task-li label { display: flex; align-items: flex-start; gap: 8px; cursor: pointer; }
  li.task-li input { margin-top: 6px; accent-color: var(--success); flex-shrink: 0; }
  blockquote {
    margin: 14px 0; padding: 12px 16px;
    background: var(--quote-bg); border-left: 4px solid var(--quote-border);
    border-radius: 0 8px 8px 0; font-size: 0.96em;
  }
  code {
    font-family: "Cascadia Code", "JetBrains Mono", Consolas, Menlo, Monaco, monospace;
    font-size: 0.88em; background: var(--surface-2); padding: 1px 6px; border-radius: 5px;
    word-break: break-word;
  }
  .badge {
    display: inline-block; font-size: 11.5px; font-weight: 600; padding: 1px 7px;
    border-radius: 999px; vertical-align: middle; margin-left: 4px; letter-spacing: 0.01em;
    font-family: inherit;
  }
  .badge-core { background: var(--core-bg); color: var(--core-fg); }
  .badge-plus { background: var(--plus-bg); color: var(--plus-fg); }
  .badge-opt  { background: var(--opt-bg);  color: var(--opt-fg); }
  .badge-app  { background: var(--accent-soft); color: var(--accent); border: 1px solid var(--border); flex-shrink: 0; margin-top: 4px; }
  .appendix-heading { border-left-color: var(--success); }
  .appendix-card { border-left: 3px solid var(--success); }

  .code-block { margin: 14px 0; border-radius: 10px; overflow: hidden; border: 1px solid var(--border); }
  .code-head {
    background: var(--code-bar); color: #94a3b8; padding: 6px 12px;
    display: flex; justify-content: space-between; align-items: center; font-size: 12px;
  }
  .code-lang { font-family: monospace; text-transform: lowercase; }
  .copy-btn {
    background: rgba(255,255,255,0.08); color: #e2e8f0; border: 1px solid rgba(255,255,255,0.16);
    border-radius: 5px; padding: 2px 9px; font-size: 12px; cursor: pointer;
  }
  .copy-btn:hover { background: rgba(255,255,255,0.18); }
  pre {
    margin: 0; padding: 14px 16px; background: var(--code-bg); color: var(--code-fg);
    overflow-x: auto; line-height: 1.55; font-size: 13.5px;
  }
  pre code { background: none; padding: 0; color: inherit; font-size: inherit; word-break: normal; }

  .table-wrap { overflow-x: auto; margin: 14px 0; border: 1px solid var(--border); border-radius: 10px; }
  table { width: 100%; border-collapse: collapse; font-size: 0.92em; background: var(--surface); }
  th, td { padding: 9px 12px; border-bottom: 1px solid var(--border); text-align: left; vertical-align: top; }
  th { background: var(--surface-2); font-weight: 600; white-space: nowrap; }
  tr:last-child td { border-bottom: none; }
  hr { border: none; border-top: 1px solid var(--border); margin: 28px 0; }
  a { color: var(--accent); }
  .hidden { display: none !important; }
  #back-to-top {
    position: fixed; right: 20px; bottom: 20px; width: 42px; height: 42px;
    border-radius: 50%; border: 1px solid var(--border); background: var(--surface);
    color: var(--text); font-size: 18px; cursor: pointer; box-shadow: 0 4px 14px rgba(0,0,0,0.12);
    display: none; z-index: 35;
  }
  #empty-state { text-align: center; color: var(--muted); padding: 48px 16px; display: none; }
  .legend { display: flex; gap: 10px; font-size: 11.5px; color: var(--muted); margin-top: 6px; }
  .legend span { display: inline-flex; align-items: center; gap: 4px; }
  .legend i { display: inline-block; width: 7px; height: 7px; border-radius: 50%; }

  @media (max-width: 960px) {
    .sidebar { transform: translateX(-100%); }
    .sidebar.open { transform: translateX(0); }
    .backdrop.open { display: block; }
    .main { margin-left: 0; }
    .menu-btn { display: inline-block; }
    .content { padding: 18px 14px 72px; }
    .lesson-card { padding: 18px 16px; }
    .lesson-header { flex-direction: column; gap: 8px; }
    .book-title { font-size: 22px; }
  }
  @media print {
    .sidebar, .topbar, #read-progress, #back-to-top, .copy-btn, .done-toggle { display: none !important; }
    .main { margin-left: 0 !important; }
    .content { max-width: none; padding: 0; }
    .lesson-card { break-inside: avoid-page; box-shadow: none; border-color: #cbd5e1; }
    pre { white-space: pre-wrap; word-break: break-word; }
  }
</style>
</head>
<body>
<div id="read-progress"></div>
<div class="backdrop" id="backdrop"></div>
<div class="layout">
  <aside class="sidebar" id="sidebar" aria-label="课程目录">
    <div class="sidebar-head">
      <div class="brand">
        <span>AI Agent 72 课</span>
        <small>离线完整版</small>
      </div>
      <div class="progress-wrap"><div class="progress-fill" id="progress-fill"></div></div>
      <div class="progress-meta">
        <span id="progress-text">已学 0 / __TOTAL_LESSONS__ 课 (0%)</span>
        <button type="button" class="reset-link" id="reset-progress">重置</button>
      </div>
      <input type="search" id="search-box" class="search-box" placeholder="搜索课名或关键词（如 RAG、MCP）..." />
      <div class="filter-row" role="group" aria-label="按标签筛选">
        <button type="button" class="filter-btn active" data-filter="all">全部</button>
        <button type="button" class="filter-btn" data-filter="core">必学</button>
        <button type="button" class="filter-btn" data-filter="plus">进阶</button>
        <button type="button" class="filter-btn" data-filter="opt">选学</button>
      </div>
      <div class="legend">
        <span><i class="dot-core"></i>必学</span>
        <span><i class="dot-plus"></i>进阶</span>
        <span><i class="dot-opt"></i>选学</span>
      </div>
    </div>
    <nav class="toc-scroll" id="toc">
      __TOC_HTML__
    </nav>
  </aside>

  <div class="main">
    <header class="topbar">
      <div class="topbar-left">
        <button type="button" class="icon-btn menu-btn" id="menu-btn">目录</button>
        <span class="topbar-title" id="topbar-current">AI Agent 开发：零基础到就业精通全套教程</span>
      </div>
      <div class="topbar-actions">
        <button type="button" class="icon-btn" id="font-dec" title="缩小字号">A-</button>
        <button type="button" class="icon-btn" id="font-inc" title="放大字号">A+</button>
        <button type="button" class="icon-btn" id="theme-btn" title="切换深浅色">深色</button>
        <button type="button" class="icon-btn" id="print-btn" title="打印或另存为 PDF">打印/PDF</button>
      </div>
    </header>

    <main class="content" id="content">
      __BODY_HTML__
      <div id="empty-state">没有找到匹配的课程，试试换个关键词或点“全部”。</div>
    </main>
  </div>
</div>
<button type="button" id="back-to-top" title="回到顶部">↑</button>

<script>
(function () {
  const TOTAL = __TOTAL_LESSONS__;
  const STORAGE_DONE = "ai_agent_course_done_v1";
  const STORAGE_TASKS = "ai_agent_course_tasks_v1";
  const STORAGE_THEME = "ai_agent_course_theme_v1";
  const STORAGE_FONT = "ai_agent_course_font_v1";

  const sidebar = document.getElementById("sidebar");
  const backdrop = document.getElementById("backdrop");
  const menuBtn = document.getElementById("menu-btn");
  const themeBtn = document.getElementById("theme-btn");
  const fontDec = document.getElementById("font-dec");
  const fontInc = document.getElementById("font-inc");
  const printBtn = document.getElementById("print-btn");
  const searchBox = document.getElementById("search-box");
  const filterBtns = document.querySelectorAll(".filter-btn");
  const progressFill = document.getElementById("progress-fill");
  const progressText = document.getElementById("progress-text");
  const resetBtn = document.getElementById("reset-progress");
  const readBar = document.getElementById("read-progress");
  const backTop = document.getElementById("back-to-top");
  const emptyState = document.getElementById("empty-state");
  const topbarCurrent = document.getElementById("topbar-current");

  // Load/save JSON helper
  function loadMap(key) {
    try { return JSON.parse(localStorage.getItem(key) || "{}") || {}; }
    catch (_) { return {}; }
  }
  function saveMap(key, obj) {
    try { localStorage.setItem(key, JSON.stringify(obj)); } catch (_) {}
  }

  // Theme
  function applyTheme(t) {
    document.documentElement.setAttribute("data-theme", t);
    themeBtn.textContent = t === "dark" ? "浅色" : "深色";
  }
  const savedTheme = (() => { try { return localStorage.getItem(STORAGE_THEME); } catch (_) { return null; } })();
  applyTheme(savedTheme || (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"));
  themeBtn.addEventListener("click", () => {
    const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    applyTheme(next);
    try { localStorage.setItem(STORAGE_THEME, next); } catch (_) {}
  });

  // Font size
  let fontSize = parseInt((() => { try { return localStorage.getItem(STORAGE_FONT); } catch (_) { return ""; } })() || "16", 10);
  if (isNaN(fontSize) || fontSize < 13 || fontSize > 22) fontSize = 16;
  function applyFont() {
    document.documentElement.style.setProperty("--font-size", fontSize + "px");
    try { localStorage.setItem(STORAGE_FONT, String(fontSize)); } catch (_) {}
  }
  applyFont();
  fontDec.addEventListener("click", () => { fontSize = Math.max(13, fontSize - 1); applyFont(); });
  fontInc.addEventListener("click", () => { fontSize = Math.min(22, fontSize + 1); applyFont(); });
  printBtn.addEventListener("click", () => window.print());

  // Mobile drawer
  function closeDrawer() { sidebar.classList.remove("open"); backdrop.classList.remove("open"); }
  menuBtn.addEventListener("click", () => { sidebar.classList.toggle("open"); backdrop.classList.toggle("open"); });
  backdrop.addEventListener("click", closeDrawer);
  document.getElementById("toc").addEventListener("click", (e) => {
    if (e.target.closest("a") && window.innerWidth <= 960) closeDrawer();
  });

  // Lesson completion tracking
  const doneMap = loadMap(STORAGE_DONE);
  function syncProgress() {
    let count = 0;
    document.querySelectorAll(".lesson-check").forEach(cb => {
      const id = cb.getAttribute("data-lesson-id");
      const isDone = !!doneMap[id];
      cb.checked = isDone;
      if (isDone) count++;
      const card = document.getElementById("lesson-" + id);
      if (card) card.classList.toggle("is-done", isDone);
      const tocLink = document.querySelector('.toc-lesson[data-lesson="' + id + '"]');
      if (tocLink) tocLink.classList.toggle("is-done", isDone);
      const tocCheck = document.querySelector('[data-toc-check="' + id + '"]');
      if (tocCheck) tocCheck.textContent = isDone ? "✓" : "○";
    });
    const pct = TOTAL > 0 ? Math.round((count / TOTAL) * 100) : 0;
    progressFill.style.width = pct + "%";
    progressText.textContent = "已学 " + count + " / " + TOTAL + " 课 (" + pct + "%)";
  }
  document.querySelectorAll(".lesson-check").forEach(cb => {
    cb.addEventListener("change", () => {
      const id = cb.getAttribute("data-lesson-id");
      if (cb.checked) doneMap[id] = true; else delete doneMap[id];
      saveMap(STORAGE_DONE, doneMap);
      syncProgress();
    });
  });
  resetBtn.addEventListener("click", () => {
    if (confirm("确定要清空所有学习进度勾选吗？")) {
      Object.keys(doneMap).forEach(k => delete doneMap[k]);
      saveMap(STORAGE_DONE, doneMap);
      syncProgress();
    }
  });
  syncProgress();

  // Stage self-check checkboxes
  const taskMap = loadMap(STORAGE_TASKS);
  document.querySelectorAll(".stage-task").forEach(cb => {
    const key = cb.getAttribute("data-task-key");
    if (taskMap[key] !== undefined) cb.checked = !!taskMap[key];
    cb.addEventListener("change", () => {
      taskMap[key] = cb.checked;
      saveMap(STORAGE_TASKS, taskMap);
    });
  });

  // Search & tag filter
  let activeFilter = "all";
  function applyFilters() {
    const q = searchBox.value.trim().toLowerCase();
    let visibleCount = 0;
    document.querySelectorAll(".lesson-card").forEach(card => {
      const id = card.getAttribute("data-lesson");
      const appId = card.getAttribute("data-appendix");
      const tag = card.getAttribute("data-tag");
      const tagOk = activeFilter === "all" || tag === activeFilter;
      const textOk = !q || card.textContent.toLowerCase().includes(q);
      const show = tagOk && textOk;
      card.classList.toggle("hidden", !show);
      const tocLink = id
        ? document.querySelector('.toc-lesson[data-lesson="' + id + '"]')
        : document.querySelector('.toc-lesson[data-appendix="A-' + appId + '"]');
      if (tocLink) tocLink.classList.toggle("hidden", !show);
      if (show) visibleCount++;
    });
    // Hide empty stage accordions in TOC
    document.querySelectorAll(".toc-stage").forEach(det => {
      const hasVisible = det.querySelectorAll(".toc-lesson:not(.hidden)").length > 0;
      det.classList.toggle("hidden", !hasVisible);
      if (hasVisible && (q || activeFilter !== "all")) det.open = true;
    });
    // Hide stage headings with no visible cards if filtering
    document.querySelectorAll(".stage-heading").forEach(h => {
      if (!q && activeFilter === "all") { h.classList.remove("hidden"); return; }
      let el = h.nextElementSibling;
      let any = false;
      while (el && !el.classList.contains("stage-heading")) {
        if (el.classList.contains("lesson-card") && !el.classList.contains("hidden")) { any = true; break; }
        el = el.nextElementSibling;
      }
      h.classList.toggle("hidden", !any);
    });
    emptyState.style.display = visibleCount === 0 ? "block" : "none";
  }
  searchBox.addEventListener("input", applyFilters);
  filterBtns.forEach(btn => {
    btn.addEventListener("click", () => {
      filterBtns.forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      activeFilter = btn.getAttribute("data-filter");
      applyFilters();
    });
  });

  // Copy code buttons
  document.addEventListener("click", async (e) => {
    const btn = e.target.closest("[data-copy]");
    if (!btn) return;
    const codeEl = btn.closest(".code-block").querySelector("pre code");
    const txt = codeEl ? codeEl.textContent : "";
    try {
      await navigator.clipboard.writeText(txt);
      btn.textContent = "已复制";
    } catch (_) {
      const ta = document.createElement("textarea");
      ta.value = txt; document.body.appendChild(ta); ta.select();
      try { document.execCommand("copy"); btn.textContent = "已复制"; } catch (__) { btn.textContent = "复制失败"; }
      document.body.removeChild(ta);
    }
    setTimeout(() => { btn.textContent = "复制"; }, 1400);
  });

  // Reading progress & active lesson indicator
  function onScroll() {
    const doc = document.documentElement;
    const max = doc.scrollHeight - window.innerHeight;
    const pct = max > 0 ? Math.min(100, (window.scrollY / max) * 100) : 0;
    readBar.style.width = pct + "%";
    backTop.style.display = window.scrollY > 500 ? "block" : "none";
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  backTop.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));

  if ("IntersectionObserver" in window) {
    const obs = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (!entry.isIntersecting) return;
        const id = entry.target.getAttribute("data-lesson");
        document.querySelectorAll(".toc-lesson.active").forEach(a => a.classList.remove("active"));
        const link = document.querySelector('.toc-lesson[data-lesson="' + id + '"]');
        if (link) {
          link.classList.add("active");
          topbarCurrent.textContent = link.querySelector(".toc-text").textContent;
        }
      });
    }, { rootMargin: "-15% 0px -75% 0px" });
    document.querySelectorAll(".lesson-card").forEach(c => obs.observe(c));
  }
})();
</script>
</body>
</html>
"""


def main() -> int:
    missing = [f for f in CHAPTER_FILES if not (CHAPTERS_DIR / f).exists()]
    if missing:
        print(f"ERROR: Missing chapter files: {missing}", file=sys.stderr)
        return 1

    chunks = [(CHAPTERS_DIR / f).read_text(encoding="utf-8").strip() for f in CHAPTER_FILES]
    full_md = "\n\n---\n\n".join(chunks) + "\n"
    OUT_MD.write_text(full_md, encoding="utf-8")

    body_html, toc, lesson_count = parse_markdown(full_md)
    toc_html = build_toc_html(toc)

    final_html = (
        HTML_TEMPLATE
        .replace("__TOTAL_LESSONS__", str(lesson_count))
        .replace("__TOC_HTML__", toc_html)
        .replace("__BODY_HTML__", body_html)
    )
    OUT_HTML.write_text(final_html, encoding="utf-8")

    # Audit sequential lessons 1..72
    found_nums = sorted(l["num"] for s in toc if s["type"] == "stage" for l in s["lessons"])
    stage_count = len([s for s in toc if s["type"] == "stage"])
    expected = list(range(1, 73))
    print(f"Merged Markdown: {OUT_MD} ({OUT_MD.stat().st_size:,} bytes, {len(full_md.splitlines()):,} lines)")
    print(f"Offline HTML:    {OUT_HTML} ({OUT_HTML.stat().st_size:,} bytes)")
    print(f"Stages: {stage_count} | Lessons parsed: {lesson_count} | In TOC: {len(found_nums)}")
    if found_nums != expected:
        print(f"WARNING: Lesson mismatch! Missing={set(expected) - set(found_nums)}, Extra={set(found_nums) - set(expected)}", file=sys.stderr)
        return 2
    print("OK: All 72 lessons (1..72) verified in sequence with zero gaps.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
