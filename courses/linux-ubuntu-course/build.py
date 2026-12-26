# -*- coding: utf-8 -*-
"""Build unified Markdown and 100% offline interactive HTML book."""

import html
import re
from pathlib import Path

BASE_DIR = Path(__file__).parent
SRC_DIR = BASE_DIR / "src"
OUT_MD = BASE_DIR / "Linux_Ubuntu_零基础到求职完整教程.md"
OUT_HTML = BASE_DIR / "Linux_Ubuntu_零基础到求职完整教程.html"

SOURCE_FILES = [
    "00_intro.md",
    "01_stage1_L01_L06.md",
    "02_stage2_L07_L15.md",
    "03_stage3_L16_L23.md",
    "04_stage4_L24_L32.md",
    "05_stage5_L33_L41.md",
    "06_stage6_L42_L45.md",
    "07_stage7_L46_L50.md",
    "08_tracks_L51_L68.md",
    "09_appendices.md",
]


def render_inline(text: str) -> str:
    """Render inline markdown: code spans, bold, italic, links, escaped pipes."""
    # Preserve inline code spans first so inner chars aren't parsed
    tokens = []

    def save_code(m):
        code_inner = m.group(2).strip().replace(r"\|", "|")
        idx = len(tokens)
        tokens.append(f"<code>{html.escape(code_inner)}</code>")
        return f"\x00CODE{idx}\x00"

    # Match matching backtick fences of any length (e.g. ```` ```bash ```` or `ls`)
    text = re.sub(r"(?<!`)(`+)(?!`)([\s\S]+?)(?<!`)\1(?!`)", save_code, text)
    text = text.replace(r"\|", "|")
    text = html.escape(text)
    # Bold **...**
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    # Italic *...* (avoid matching inside words or multiplication)
    text = re.sub(r"(?<!\*)\*([^\s*](?:.*?[^\s*])?)\*(?!\*)", r"<em>\1</em>", text)
    # Links [label](url)
    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
        r'<a href="\2" target="_blank" rel="noopener noreferrer">\1</a>',
        text,
    )
    for idx, val in enumerate(tokens):
        text = text.replace(f"\x00CODE{idx}\x00", val)
    return text


def split_table_row(line: str):
    """Split a GFM table row respecting escaped \\|."""
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith(r"\|"):
        s = s[:-1]
    cells = re.split(r"(?<!\\)\|", s)
    return [c.strip() for c in cells]


def is_table_sep(line: str) -> bool:
    s = line.strip()
    if "|" not in s:
        return False
    cells = split_table_row(s)
    return bool(cells) and all(re.match(r"^:?-{2,}:?$", c) for c in cells)


def parse_markdown(md: str):
    lines = md.splitlines()
    n = len(lines)
    i = 0
    out = []
    toc = []
    lesson_numbers = set()
    heading_counter = 0

    def next_id(prefix="sec"):
        nonlocal heading_counter
        heading_counter += 1
        return f"{prefix}-{heading_counter}"

    def extract_lesson_num(title: str):
        m = re.match(r"^第\s*(\d+)\s*课[：:\s]", title.strip())
        return int(m.group(1)) if m else None

    def flush_para(buf):
        if buf:
            text = " ".join(s.strip() for s in buf if s.strip())
            if text:
                out.append(f"<p>{render_inline(text)}</p>")
            buf.clear()

    para_buf = []

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # Blank line
        if not stripped:
            flush_para(para_buf)
            i += 1
            continue

        # Fenced code block (3 or 4+ backticks)
        fence_m = re.match(r"^(`{3,})\s*([a-zA-Z0-9_+-]*)\s*$", stripped)
        if fence_m:
            flush_para(para_buf)
            fence = fence_m.group(1)
            lang = fence_m.group(2) or "text"
            code_lines = []
            i += 1
            while i < n and not re.match(rf"^{re.escape(fence)}\s*$", lines[i].strip()):
                code_lines.append(lines[i])
                i += 1
            if i < n:
                i += 1
            code_html = html.escape("\n".join(code_lines))
            lang_label = html.escape(lang)
            out.append(
                f'<div class="code-wrap">'
                f'<div class="code-head"><span class="code-lang">{lang_label}</span>'
                f'<button type="button" class="copy-btn" onclick="copyCode(this)">复制</button></div>'
                f'<pre><code class="lang-{lang_label}">{code_html}</code></pre>'
                f'</div>'
            )
            continue

        # Horizontal rule
        if re.match(r"^-{3,}\s*$", stripped):
            flush_para(para_buf)
            out.append("<hr />")
            i += 1
            continue

        # Heading
        h_m = re.match(r"^(#{1,4})\s+(.+?)\s*$", stripped)
        if h_m:
            flush_para(para_buf)
            level = len(h_m.group(1))
            raw_title = h_m.group(2).strip()
            lnum = extract_lesson_num(raw_title)
            if lnum is not None:
                hid = f"lesson-{lnum}"
                lesson_numbers.add(lnum)
                toc.append({"level": level, "title": raw_title, "id": hid, "lesson": lnum})
                out.append(
                    f'<h{level} id="{hid}" class="lesson-heading" data-lesson="{lnum}">'
                    f'<label class="lesson-check-wrap" title="标记本课已完成">'
                    f'<input type="checkbox" class="lesson-cb" data-lesson="{lnum}" onchange="toggleLesson({lnum}, this.checked)" />'
                    f'<span class="cb-box"></span>'
                    f'</label>'
                    f'<span class="lesson-title-text">{render_inline(raw_title)}</span>'
                    f'</h{level}>'
                )
            else:
                hid = next_id(f"h{level}")
                if level <= 2 or (level == 3 and ("附录" in raw_title or "方向" in raw_title)):
                    toc.append({"level": level, "title": raw_title, "id": hid, "lesson": None})
                out.append(f'<h{level} id="{hid}">{render_inline(raw_title)}</h{level}>')
            i += 1
            continue

        # GFM Table
        if "|" in stripped and i + 1 < n and is_table_sep(lines[i + 1]):
            flush_para(para_buf)
            headers = split_table_row(line)
            i += 2
            rows = []
            while i < n and lines[i].strip() and "|" in lines[i]:
                rows.append(split_table_row(lines[i]))
                i += 1
            thead = "".join(f"<th>{render_inline(h)}</th>" for h in headers)
            tbody_rows = []
            for r in rows:
                # Pad or trim gracefully
                while len(r) < len(headers):
                    r.append("")
                tds = "".join(f"<td>{render_inline(c)}</td>" for c in r[:len(headers)])
                tbody_rows.append(f"<tr>{tds}</tr>")
            out.append(
                f'<div class="table-wrap"><table><thead><tr>{thead}</tr></thead>'
                f'<tbody>{"".join(tbody_rows)}</tbody></table></div>'
            )
            continue

        # Blockquote (special collapsible style for 参考答案!)
        if stripped.startswith(">"):
            flush_para(para_buf)
            bq_lines = []
            while i < n and lines[i].strip().startswith(">"):
                content = re.sub(r"^\s*>\s?", "", lines[i])
                bq_lines.append(content)
                i += 1
            bq_joined = "\n".join(bq_lines).strip()
            if bq_joined.startswith("**参考答案**") or bq_joined.startswith("**参考答案：**"):
                ans_text = re.sub(r"^\*\*参考答案[：:]?\*\*[：:]?\s*", "", bq_joined)
                out.append(
                    f'<details class="answer-box">'
                    f'<summary>点击查看参考答案</summary>'
                    f'<div class="answer-body">{render_inline(ans_text)}</div>'
                    f'</details>'
                )
            else:
                bq_paras = []
                cur = []
                for bl in bq_lines:
                    bs = bl.strip()
                    if not bs:
                        if cur:
                            bq_paras.append(f"<p>{render_inline(' '.join(cur))}</p>")
                            cur.clear()
                    elif bs.startswith("- "):
                        if cur:
                            bq_paras.append(f"<p>{render_inline(' '.join(cur))}</p>")
                            cur.clear()
                        bq_paras.append(f'<p class="bq-li">• {render_inline(bs[2:])}</p>')
                    else:
                        cur.append(bs)
                if cur:
                    bq_paras.append(f"<p>{render_inline(' '.join(cur))}</p>")
                cls = "callout warn" if ("法律红线" in bq_joined or "⚠" in bq_joined) else "callout"
                out.append(f'<blockquote class="{cls}">{"".join(bq_paras)}</blockquote>')
            continue

        # Unordered or Ordered list (with nested items + nested blockquotes for quiz answers!)
        list_m = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", line)
        if list_m:
            flush_para(para_buf)
            is_ordered = list_m.group(2).endswith(".")
            tag = "ol" if is_ordered else "ul"
            items = []

            while i < n:
                cur_line = lines[i]
                cur_stripped = cur_line.strip()
                if not cur_stripped:
                    # Peek ahead: continue list only if next non-empty line is a list item or indented
                    j = i + 1
                    while j < n and not lines[j].strip():
                        j += 1
                    if j < n and (
                        re.match(r"^(\s*)([-*]|\d+\.)\s+", lines[j])
                        or (lines[j].startswith("  ") and not lines[j].strip().startswith("#"))
                    ):
                        # Only break if top-level marker switches between ul/ol
                        m_next = re.match(r"^(\s*)([-*]|\d+\.)\s+", lines[j])
                        if m_next and len(m_next.group(1)) == 0:
                            next_ord = m_next.group(2).endswith(".")
                            if next_ord != is_ordered:
                                break
                        i = j
                        continue
                    break

                # Indented fenced code block inside list item
                ind_fence = re.match(r"^(\s+)(`{3,})\s*([a-zA-Z0-9_+-]*)\s*$", cur_line)
                if ind_fence and items:
                    fence = ind_fence.group(2)
                    lang = ind_fence.group(3) or "text"
                    indent_len = len(ind_fence.group(1))
                    code_lines = []
                    i += 1
                    while i < n and not re.match(rf"^\s*{re.escape(fence)}\s*$", lines[i]):
                        cl = lines[i]
                        code_lines.append(cl[indent_len:] if len(cl) >= indent_len and cl[:indent_len].isspace() else cl)
                        i += 1
                    if i < n:
                        i += 1
                    code_html = html.escape("\n".join(code_lines))
                    lang_label = html.escape(lang)
                    items[-1]["extras"].append(
                        f'<div class="code-wrap">'
                        f'<div class="code-head"><span class="code-lang">{lang_label}</span>'
                        f'<button type="button" class="copy-btn" onclick="copyCode(this)">复制</button></div>'
                        f'<pre><code class="lang-{lang_label}">{code_html}</code></pre>'
                        f'</div>'
                    )
                    continue

                # Indented blockquote inside list item (usually quiz answer!)
                if cur_stripped.startswith(">") and items and (cur_line.startswith(" ") or cur_line.startswith("\t")):
                    bq_text = re.sub(r"^\s*>\s?", "", cur_line).strip()
                    i += 1
                    while i < n and lines[i].strip().startswith(">"):
                        bq_text += " " + re.sub(r"^\s*>\s?", "", lines[i]).strip()
                        i += 1
                    if bq_text.startswith("**参考答案"):
                        ans = re.sub(r"^\*\*参考答案[：:]?\*\*[：:]?\s*", "", bq_text)
                        items[-1]["extras"].append(
                            f'<details class="answer-box">'
                            f'<summary>点击查看参考答案</summary>'
                            f'<div class="answer-body">{render_inline(ans)}</div>'
                            f'</details>'
                        )
                    else:
                        items[-1]["extras"].append(
                            f'<blockquote class="callout"><p>{render_inline(bq_text)}</p></blockquote>'
                        )
                    continue

                m_item = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", cur_line)
                if m_item:
                    indent = len(m_item.group(1))
                    item_ord = m_item.group(2).endswith(".")
                    if indent == 0:
                        if item_ord != is_ordered:
                            break
                        items.append({"text": m_item.group(3), "sub": [], "extras": []})
                    else:
                        if items:
                            items[-1]["sub"].append(m_item.group(3))
                        else:
                            items.append({"text": m_item.group(3), "sub": [], "extras": []})
                    i += 1
                    continue

                # Indented continuation text
                if (cur_line.startswith("  ") or cur_line.startswith("\t")) and items:
                    items[-1]["text"] += " " + cur_stripped
                    i += 1
                    continue

                break

            li_html = []
            for it in items:
                inner = render_inline(it["text"])
                if it["sub"]:
                    subs = "".join(f"<li>{render_inline(s)}</li>" for s in it["sub"])
                    inner += f"<ul>{subs}</ul>"
                if it["extras"]:
                    inner += "".join(it["extras"])
                li_html.append(f"<li>{inner}</li>")
            out.append(f"<{tag}>{''.join(li_html)}</{tag}>")
            continue

        # Regular paragraph line
        para_buf.append(line)
        i += 1

    flush_para(para_buf)
    return "\n".join(out), toc, sorted(lesson_numbers)


def build_toc_html(toc):
    items = []
    for entry in toc:
        lvl = entry["level"]
        title = html.escape(entry["title"])
        eid = entry["id"]
        lnum = entry["lesson"]
        if lvl == 1:
            items.append(f'<a class="toc-h1" href="#{eid}" data-target="{eid}" onclick="closeMobileNav()">{title}</a>')
        elif lnum is not None:
            items.append(
                f'<div class="toc-lesson-row" data-toc-lesson="{lnum}">'
                f'<input type="checkbox" class="toc-cb" data-lesson="{lnum}" onchange="toggleLesson({lnum}, this.checked)" title="标记第 {lnum} 课已完成" />'
                f'<a class="toc-lesson" href="#{eid}" data-target="{eid}" onclick="closeMobileNav()">{title}</a>'
                f'</div>'
            )
        else:
            cls = "toc-h2" if lvl == 2 else "toc-h3"
            items.append(f'<a class="{cls}" href="#{eid}" data-target="{eid}" onclick="closeMobileNav()">{title}</a>')
    return "\n".join(items)


def build_html(body_html: str, toc_html: str, total_lessons: int) -> str:
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Linux 与 Ubuntu 零基础到求职完整教程（{total_lessons} 课 v3.0 终极封版）</title>
<style>
  :root {{
    --bg: #f8fafc;
    --surface: #ffffff;
    --surface-2: #f1f5f9;
    --border: #e2e8f0;
    --text: #0f172a;
    --muted: #475569;
    --primary: #2563eb;
    --primary-soft: #eff6ff;
    --accent: #0f766e;
    --accent-soft: #f0fdfa;
    --warn-bg: #fffbeb;
    --warn-border: #d97706;
    --code-bg: #0f172a;
    --code-head: #1e293b;
    --code-text: #e2e8f0;
    --inline-code-bg: #e2e8f0;
    --inline-code-text: #be123c;
    --mark-bg: #fef08a;
    --mark-text: #0f172a;
    --shadow: 0 1px 3px rgba(15, 23, 42, 0.08);
    --sidebar-w: 310px;
    --font-size: 16px;
  }}
  [data-theme="dark"] {{
    --bg: #0b1120;
    --surface: #111827;
    --surface-2: #1e293b;
    --border: #334155;
    --text: #e5e7eb;
    --muted: #94a3b8;
    --primary: #60a5fa;
    --primary-soft: rgba(59, 130, 246, 0.16);
    --accent: #2dd4bf;
    --accent-soft: rgba(20, 184, 166, 0.14);
    --warn-bg: rgba(217, 119, 6, 0.14);
    --warn-border: #f59e0b;
    --code-bg: #020617;
    --code-head: #0f172a;
    --code-text: #e2e8f0;
    --inline-code-bg: #1e293b;
    --inline-code-text: #fda4af;
    --mark-bg: #854d0e;
    --mark-text: #fef9c3;
    --shadow: 0 1px 3px rgba(0, 0, 0, 0.4);
  }}
  * {{ box-sizing: border-box; }}
  html {{ scroll-behavior: smooth; font-size: var(--font-size); }}
  body {{
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif;
    line-height: 1.75;
    -webkit-font-smoothing: antialiased;
  }}
  /* Top toolbar */
  .topbar {{
    position: sticky;
    top: 0;
    z-index: 40;
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 16px;
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    box-shadow: var(--shadow);
  }}
  .topbar-title {{
    font-weight: 700;
    font-size: 0.95rem;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .topbar-spacer {{ flex: 1; }}
  .search-box {{
    display: flex;
    align-items: center;
    gap: 6px;
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 4px 10px;
    max-width: 280px;
    width: 100%;
  }}
  .search-box input {{
    border: none;
    background: transparent;
    color: var(--text);
    font-size: 0.85rem;
    outline: none;
    width: 100%;
  }}
  .search-count {{
    font-size: 0.72rem;
    color: var(--muted);
    white-space: nowrap;
  }}
  .btn {{
    appearance: none;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    padding: 5px 10px;
    border-radius: 7px;
    font-size: 0.8rem;
    cursor: pointer;
    white-space: nowrap;
    transition: background 0.15s, border-color 0.15s;
  }}
  .btn:hover {{ background: var(--surface-2); border-color: var(--primary); }}
  .menu-btn {{ display: none; }}

  /* Layout */
  .layout {{
    display: flex;
    min-height: calc(100vh - 54px);
  }}
  .sidebar {{
    width: var(--sidebar-w);
    flex-shrink: 0;
    background: var(--surface);
    border-right: 1px solid var(--border);
    position: sticky;
    top: 54px;
    height: calc(100vh - 54px);
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }}
  .progress-card {{
    padding: 12px 14px;
    border-bottom: 1px solid var(--border);
    background: var(--surface-2);
  }}
  .progress-row {{
    display: flex;
    justify-content: space-between;
    font-size: 0.8rem;
    font-weight: 600;
    margin-bottom: 6px;
  }}
  .progress-track {{
    height: 8px;
    background: var(--border);
    border-radius: 99px;
    overflow: hidden;
  }}
  .progress-fill {{
    height: 100%;
    width: 0%;
    background: var(--primary);
    border-radius: 99px;
    transition: width 0.25s ease;
  }}
  .progress-actions {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 6px;
    font-size: 0.72rem;
    color: var(--muted);
  }}
  .link-btn {{
    background: none;
    border: none;
    color: var(--primary);
    font-size: 0.72rem;
    cursor: pointer;
    padding: 0;
  }}
  .toc-filter {{
    padding: 8px 12px;
    border-bottom: 1px solid var(--border);
  }}
  .toc-filter input {{
    width: 100%;
    padding: 6px 10px;
    border: 1px solid var(--border);
    border-radius: 6px;
    background: var(--bg);
    color: var(--text);
    font-size: 0.8rem;
    outline: none;
  }}
  .toc-list {{
    flex: 1;
    overflow-y: auto;
    padding: 10px 10px 28px;
    font-size: 0.8rem;
  }}
  .toc-h1 {{
    display: block;
    font-weight: 700;
    color: var(--text);
    text-decoration: none;
    padding: 8px 8px 4px;
    margin-top: 8px;
    border-top: 1px solid var(--border);
    line-height: 1.4;
  }}
  .toc-h1:first-child {{ border-top: none; margin-top: 0; }}
  .toc-h2, .toc-h3 {{
    display: block;
    color: var(--muted);
    text-decoration: none;
    padding: 4px 8px 4px 12px;
    border-radius: 6px;
    font-weight: 600;
    margin-top: 4px;
    line-height: 1.35;
  }}
  .toc-lesson-row {{
    display: flex;
    align-items: flex-start;
    gap: 7px;
    padding: 3px 6px 3px 10px;
    border-radius: 6px;
    line-height: 1.35;
  }}
  .toc-lesson-row:hover {{ background: var(--surface-2); }}
  .toc-lesson-row.active {{ background: var(--primary-soft); }}
  .toc-lesson-row.active .toc-lesson {{ color: var(--primary); font-weight: 600; }}
  .toc-lesson-row.done .toc-lesson {{ color: var(--muted); text-decoration: line-through; opacity: 0.8; }}
  .toc-cb {{ margin-top: 3px; accent-color: var(--primary); cursor: pointer; flex-shrink: 0; }}
  .toc-lesson {{ color: var(--text); text-decoration: none; flex: 1; }}
  .toc-h1:hover, .toc-h2:hover, .toc-h3:hover {{ color: var(--primary); }}

  /* Main article */
  .main {{
    flex: 1;
    min-width: 0;
    padding: 28px 36px 90px;
  }}
  article {{
    max-width: 860px;
    margin: 0 auto;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 34px 42px;
    box-shadow: var(--shadow);
  }}
  h1 {{
    font-size: 1.75rem;
    line-height: 1.3;
    margin: 2.2rem 0 1rem;
    padding-bottom: 0.5rem;
    border-bottom: 2px solid var(--primary);
    scroll-margin-top: 72px;
  }}
  article > h1:first-child {{ margin-top: 0; }}
  h2 {{
    font-size: 1.32rem;
    line-height: 1.35;
    margin: 2.2rem 0 0.8rem;
    padding-bottom: 0.35rem;
    border-bottom: 1px solid var(--border);
    scroll-margin-top: 72px;
  }}
  h3 {{
    font-size: 1.08rem;
    margin: 1.5rem 0 0.6rem;
    color: var(--primary);
    scroll-margin-top: 72px;
  }}
  h4 {{
    font-size: 0.98rem;
    margin: 1.1rem 0 0.4rem;
    scroll-margin-top: 72px;
  }}
  .lesson-heading {{
    display: flex;
    align-items: flex-start;
    gap: 10px;
    padding: 10px 14px;
    background: var(--surface-2);
    border-left: 4px solid var(--primary);
    border-radius: 0 8px 8px 0;
    border-bottom: none;
  }}
  .lesson-heading.done {{
    border-left-color: var(--accent);
    background: var(--accent-soft);
  }}
  .lesson-check-wrap {{
    display: inline-flex;
    align-items: center;
    cursor: pointer;
    margin-top: 3px;
    flex-shrink: 0;
  }}
  .lesson-cb {{ width: 18px; height: 18px; accent-color: var(--accent); cursor: pointer; }}
  .lesson-title-text {{ flex: 1; }}

  p {{ margin: 0.65rem 0; }}
  ul, ol {{ padding-left: 1.5rem; margin: 0.5rem 0; }}
  li {{ margin: 0.32rem 0; }}
  hr {{ border: none; border-top: 1px solid var(--border); margin: 1.8rem 0; }}
  a {{ color: var(--primary); }}

  /* Inline code */
  code {{
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace;
    font-size: 0.88em;
    background: var(--inline-code-bg);
    color: var(--inline-code-text);
    padding: 1px 5px;
    border-radius: 4px;
    word-break: break-word;
  }}

  /* Code blocks */
  .code-wrap {{
    margin: 0.9rem 0;
    border-radius: 10px;
    overflow: hidden;
    border: 1px solid #334155;
    background: var(--code-bg);
    break-inside: avoid;
  }}
  .code-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 5px 12px;
    background: var(--code-head);
    color: #94a3b8;
    font-size: 0.72rem;
    font-family: ui-monospace, monospace;
  }}
  .copy-btn {{
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.16);
    color: #e2e8f0;
    padding: 2px 9px;
    border-radius: 5px;
    font-size: 0.72rem;
    cursor: pointer;
  }}
  .copy-btn:hover {{ background: rgba(255,255,255,0.18); }}
  pre {{
    margin: 0;
    padding: 12px 14px;
    overflow-x: auto;
    line-height: 1.55;
  }}
  pre code {{
    background: transparent;
    color: var(--code-text);
    padding: 0;
    font-size: 0.84rem;
    word-break: normal;
  }}

  /* Tables */
  .table-wrap {{
    overflow-x: auto;
    margin: 0.9rem 0;
    border: 1px solid var(--border);
    border-radius: 9px;
    break-inside: avoid;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 0.88rem;
  }}
  th, td {{
    padding: 8px 12px;
    border-bottom: 1px solid var(--border);
    text-align: left;
    vertical-align: top;
  }}
  th {{
    background: var(--surface-2);
    font-weight: 700;
    white-space: nowrap;
  }}
  tr:last-child td {{ border-bottom: none; }}
  tbody tr:hover {{ background: var(--surface-2); }}

  /* Callouts & collapsible answers */
  .callout {{
    margin: 0.9rem 0;
    padding: 10px 14px;
    border-left: 4px solid var(--primary);
    background: var(--primary-soft);
    border-radius: 0 8px 8px 0;
    font-size: 0.94rem;
  }}
  .callout.warn {{
    border-left-color: var(--warn-border);
    background: var(--warn-bg);
  }}
  .callout p {{ margin: 0.25rem 0; }}
  .bq-li {{ padding-left: 0.6rem; }}

  .answer-box {{
    margin: 0.45rem 0 0.7rem;
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent);
    background: var(--accent-soft);
    border-radius: 0 8px 8px 0;
    padding: 6px 12px;
    font-size: 0.9rem;
  }}
  .answer-box summary {{
    cursor: pointer;
    font-weight: 600;
    color: var(--accent);
    user-select: none;
  }}
  .answer-body {{
    margin-top: 6px;
    padding-top: 6px;
    border-top: 1px dashed var(--border);
    color: var(--text);
  }}

  mark.hit {{
    background: var(--mark-bg);
    color: var(--mark-text);
    padding: 0 2px;
    border-radius: 3px;
  }}

  .overlay {{
    display: none;
    position: fixed;
    inset: 0;
    background: rgba(15, 23, 42, 0.45);
    z-index: 45;
  }}
  .top-fab {{
    position: fixed;
    right: 20px;
    bottom: 22px;
    width: 40px;
    height: 40px;
    border-radius: 50%;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    box-shadow: var(--shadow);
    cursor: pointer;
    font-size: 1rem;
    display: none;
    align-items: center;
    justify-content: center;
    z-index: 30;
  }}

  /* Responsive mobile */
  @media (max-width: 900px) {{
    .menu-btn {{ display: inline-flex; }}
    .topbar-title {{ display: none; }}
    .sidebar {{
      position: fixed;
      top: 0;
      left: 0;
      height: 100vh;
      z-index: 50;
      transform: translateX(-105%);
      transition: transform 0.22s ease;
    }}
    .sidebar.open {{ transform: translateX(0); }}
    .overlay.open {{ display: block; }}
    .main {{ padding: 14px 10px 70px; }}
    article {{ padding: 20px 16px; border-radius: 10px; }}
    .search-box {{ max-width: none; flex: 1; }}
    .hide-sm {{ display: none; }}
  }}

  /* Print / Export PDF */
  @media print {{
    .topbar, .sidebar, .overlay, .top-fab, .copy-btn, .lesson-check-wrap {{ display: none !important; }}
    .main {{ padding: 0; }}
    article {{ border: none; box-shadow: none; max-width: none; padding: 0; }}
    body {{ background: #fff; color: #000; }}
    h1, h2, h3 {{ page-break-after: avoid; }}
    .code-wrap, .table-wrap, .callout, .answer-box {{ break-inside: avoid; }}
    .code-wrap {{ background: #f8fafc; border-color: #cbd5e1; }}
    .code-head {{ background: #e2e8f0; color: #334155; }}
    pre code {{ color: #0f172a; }}
  }}
</style>
</head>
<body>
<header class="topbar">
  <button type="button" class="btn menu-btn" onclick="toggleMobileNav()">☰ 目录</button>
  <span class="topbar-title">Linux &amp; Ubuntu 零基础到求职完整教程（{total_lessons} 课 v3.0）</span>
  <div class="topbar-spacer"></div>
  <div class="search-box">
    <input id="globalSearch" type="search" placeholder="搜索命令 / 名词 / 课程..." oninput="runSearch()" onkeydown="searchKey(event)" />
    <span id="searchCount" class="search-count"></span>
  </div>
  <button type="button" class="btn hide-sm" onclick="toggleAnswers()" id="ansToggleBtn" title="一键展开或收起所有自测答案">展开答案</button>
  <button type="button" class="btn hide-sm" onclick="adjustFont(-1)" title="缩小字号">A-</button>
  <button type="button" class="btn hide-sm" onclick="adjustFont(1)" title="放大字号">A+</button>
  <button type="button" class="btn" onclick="toggleTheme()" id="themeBtn" title="切换浅色/深色模式">🌙</button>
  <button type="button" class="btn hide-sm" onclick="printBook()" title="打印或另存为 PDF">PDF</button>
</header>

<div class="overlay" id="overlay" onclick="closeMobileNav()"></div>

<div class="layout">
  <aside class="sidebar" id="sidebar">
    <div class="progress-card">
      <div class="progress-row">
        <span>学习进度</span>
        <span id="progressText">0 / {total_lessons} 课 (0%)</span>
      </div>
      <div class="progress-track"><div class="progress-fill" id="progressFill"></div></div>
      <div class="progress-actions">
        <span>进度自动保存在本机浏览器</span>
        <button type="button" class="link-btn" onclick="resetProgress()">重置</button>
      </div>
    </div>
    <div class="toc-filter">
      <input id="tocFilter" type="search" placeholder="筛选左侧目录..." oninput="filterToc()" />
    </div>
    <nav class="toc-list" id="tocList">
      {toc_html}
    </nav>
  </aside>

  <main class="main">
    <article id="article">
      {body_html}
    </article>
  </main>
</div>

<button type="button" class="top-fab" id="topFab" onclick="window.scrollTo({{top:0,behavior:'smooth'}})" title="回到顶部">↑</button>

<script>
  const TOTAL_LESSONS = {total_lessons};
  const LS_PROG = "linux_ubuntu_68_progress_v1";
  const LS_THEME = "linux_ubuntu_68_theme_v1";
  const LS_FONT = "linux_ubuntu_68_font_v1";

  let progress = {{}};
  try {{ progress = JSON.parse(localStorage.getItem(LS_PROG) || "{{}}") || {{}}; }} catch (e) {{ progress = {{}}; }}

  function saveProgress() {{
    try {{ localStorage.setItem(LS_PROG, JSON.stringify(progress)); }} catch (e) {{}}
  }}

  function renderProgress() {{
    let doneCount = 0;
    for (let k = 1; k <= TOTAL_LESSONS; k++) {{
      const isDone = !!progress[String(k)];
      if (isDone) doneCount++;
      document.querySelectorAll(`.lesson-cb[data-lesson="${{k}}"], .toc-cb[data-lesson="${{k}}"]`).forEach(cb => cb.checked = isDone);
      const h = document.getElementById(`lesson-${{k}}`);
      if (h) h.classList.toggle("done", isDone);
      const row = document.querySelector(`.toc-lesson-row[data-toc-lesson="${{k}}"]`);
      if (row) row.classList.toggle("done", isDone);
    }}
    const pct = Math.round((doneCount / TOTAL_LESSONS) * 100);
    document.getElementById("progressText").textContent = `${{doneCount}} / ${{TOTAL_LESSONS}} 课 (${{pct}}%)`;
    document.getElementById("progressFill").style.width = pct + "%";
  }}

  function toggleLesson(num, checked) {{
    if (checked) progress[String(num)] = 1;
    else delete progress[String(num)];
    saveProgress();
    renderProgress();
  }}

  function resetProgress() {{
    if (!confirm("确定清空所有已勾选的课程进度吗？")) return;
    progress = {{}};
    saveProgress();
    renderProgress();
  }}

  // Theme
  function applyTheme(theme) {{
    document.documentElement.setAttribute("data-theme", theme);
    document.getElementById("themeBtn").textContent = theme === "dark" ? "☀️" : "🌙";
  }}
  function toggleTheme() {{
    const cur = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    applyTheme(cur);
    try {{ localStorage.setItem(LS_THEME, cur); }} catch (e) {{}}
  }}
  (function initTheme() {{
    let saved = null;
    try {{ saved = localStorage.getItem(LS_THEME); }} catch (e) {{}}
    if (!saved) saved = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
    applyTheme(saved);
  }})();

  // Font size
  let fontSize = 16;
  try {{ fontSize = Number(localStorage.getItem(LS_FONT)) || 16; }} catch (e) {{}}
  function applyFont() {{ document.documentElement.style.setProperty("--font-size", fontSize + "px"); }}
  function adjustFont(delta) {{
    fontSize = Math.min(22, Math.max(13, fontSize + delta));
    applyFont();
    try {{ localStorage.setItem(LS_FONT, String(fontSize)); }} catch (e) {{}}
  }}
  applyFont();

  // Mobile nav
  function toggleMobileNav() {{
    document.getElementById("sidebar").classList.toggle("open");
    document.getElementById("overlay").classList.toggle("open");
  }}
  function closeMobileNav() {{
    document.getElementById("sidebar").classList.remove("open");
    document.getElementById("overlay").classList.remove("open");
  }}

  // Copy code button (with file:// fallback)
  function copyCode(btn) {{
    const code = btn.closest(".code-wrap").querySelector("pre code").textContent;
    const ok = () => {{
      const old = btn.textContent;
      btn.textContent = "已复制 ✓";
      setTimeout(() => btn.textContent = old, 1400);
    }};
    if (navigator.clipboard && window.isSecureContext) {{
      navigator.clipboard.writeText(code).then(ok).catch(() => fallbackCopy(code, ok));
    }} else {{
      fallbackCopy(code, ok);
    }}
  }}
  function fallbackCopy(text, cb) {{
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    try {{ document.execCommand("copy"); cb(); }} catch (e) {{}}
    document.body.removeChild(ta);
  }}

  // Expand / collapse answers
  let answersExpanded = false;
  function toggleAnswers() {{
    answersExpanded = !answersExpanded;
    document.querySelectorAll("details.answer-box").forEach(d => d.open = answersExpanded);
    document.getElementById("ansToggleBtn").textContent = answersExpanded ? "收起答案" : "展开答案";
  }}
  function printBook() {{
    window.print();
  }}

  // Filter TOC
  function filterToc() {{
    const q = document.getElementById("tocFilter").value.trim().toLowerCase();
    document.querySelectorAll("#tocList > *").forEach(el => {{
      const show = !q || el.textContent.toLowerCase().includes(q);
      el.style.display = show ? "" : "none";
    }});
  }}

  // Full-text offline search with highlight & Enter-to-jump
  let searchHits = [];
  let hitIdx = -1;
  let searchTimer = null;

  function clearHighlights() {{
    document.querySelectorAll("mark.hit").forEach(m => {{
      const parent = m.parentNode;
      parent.replaceChild(document.createTextNode(m.textContent), m);
      parent.normalize();
    }});
    searchHits = [];
    hitIdx = -1;
  }}

  function runSearch() {{
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => {{
      clearHighlights();
      const q = document.getElementById("globalSearch").value.trim();
      const countEl = document.getElementById("searchCount");
      if (!q || q.length < 2) {{
        countEl.textContent = "";
        return;
      }}
      const article = document.getElementById("article");
      const walker = document.createTreeWalker(article, NodeFilter.SHOW_TEXT, {{
        acceptNode(node) {{
          if (!node.nodeValue || !node.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
          const p = node.parentNode;
          if (!p) return NodeFilter.FILTER_REJECT;
          const tag = p.nodeName;
          if (tag === "SCRIPT" || tag === "STYLE" || tag === "BUTTON") return NodeFilter.FILTER_REJECT;
          return NodeFilter.FILTER_ACCEPT;
        }}
      }});
      const qLower = q.toLowerCase();
      const nodes = [];
      let cur;
      while ((cur = walker.nextNode())) {{
        if (cur.nodeValue.toLowerCase().includes(qLower)) nodes.push(cur);
      }}
      const maxHits = 200;
      for (const node of nodes) {{
        if (searchHits.length >= maxHits) break;
        const text = node.nodeValue;
        const lower = text.toLowerCase();
        let start = 0;
        let idx = lower.indexOf(qLower, start);
        if (idx === -1) continue;
        const frag = document.createDocumentFragment();
        while (idx !== -1 && searchHits.length < maxHits) {{
          if (idx > start) frag.appendChild(document.createTextNode(text.slice(start, idx)));
          const mk = document.createElement("mark");
          mk.className = "hit";
          mk.textContent = text.slice(idx, idx + q.length);
          frag.appendChild(mk);
          searchHits.push(mk);
          start = idx + q.length;
          idx = lower.indexOf(qLower, start);
        }}
        if (start < text.length) frag.appendChild(document.createTextNode(text.slice(start)));
        node.parentNode.replaceChild(frag, node);
      }}
      countEl.textContent = searchHits.length ? `1/${{searchHits.length}}` : "0 结果";
      if (searchHits.length) {{
        hitIdx = 0;
        jumpHit(searchHits[0]);
      }}
    }}, 180);
  }}

  function jumpHit(el) {{
    const det = el.closest("details");
    if (det) det.open = true;
    el.scrollIntoView({{ behavior: "smooth", block: "center" }});
  }}

  function searchKey(e) {{
    if (e.key === "Enter" && searchHits.length) {{
      e.preventDefault();
      hitIdx = e.shiftKey ? (hitIdx - 1 + searchHits.length) % searchHits.length : (hitIdx + 1) % searchHits.length;
      document.getElementById("searchCount").textContent = `${{hitIdx + 1}}/${{searchHits.length}}`;
      jumpHit(searchHits[hitIdx]);
    }}
  }}

  // Active TOC highlight & back-to-top
  const fab = document.getElementById("topFab");
  window.addEventListener("scroll", () => {{
    fab.style.display = window.scrollY > 400 ? "flex" : "none";
  }});

  if ("IntersectionObserver" in window) {{
    const obs = new IntersectionObserver(entries => {{
      const visible = entries.filter(e => e.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
      if (!visible.length) return;
      const id = visible[0].target.id;
      document.querySelectorAll(".toc-lesson-row.active").forEach(r => r.classList.remove("active"));
      const a = document.querySelector(`#tocList a[data-target="${{id}}"]`);
      if (a && a.parentElement && a.parentElement.classList.contains("toc-lesson-row")) {{
        a.parentElement.classList.add("active");
      }}
    }}, {{ rootMargin: "-64px 0px -70% 0px" }});
    document.querySelectorAll(".lesson-heading").forEach(h => obs.observe(h));
  }}

  renderProgress();
</script>
</body>
</html>
"""


def main():
    parts = []
    for fname in SOURCE_FILES:
        fpath = SRC_DIR / fname
        parts.append(fpath.read_text(encoding="utf-8").strip())
    full_md = "\n\n---\n\n".join(parts) + "\n"
    OUT_MD.write_text(full_md, encoding="utf-8")

    body_html, toc, lessons = parse_markdown(full_md)
    toc_html = build_toc_html(toc)
    html_out = build_html(body_html, toc_html, len(lessons))
    OUT_HTML.write_text(html_out, encoding="utf-8")

    expected = list(range(1, 69))
    missing = sorted(set(expected) - set(lessons))
    print(f"Markdown written: {OUT_MD} ({OUT_MD.stat().st_size:,} bytes)")
    print(f"HTML written:     {OUT_HTML} ({OUT_HTML.stat().st_size:,} bytes)")
    print(f"Lessons detected: {len(lessons)} (missing: {missing})")
    print(f"TOC entries:      {len(toc)}")


if __name__ == "__main__":
    main()
