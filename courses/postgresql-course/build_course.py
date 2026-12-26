# -*- coding: utf-8 -*-
"""
Merge course Markdown parts into a single complete Markdown document and a
100% offline, self-contained, mobile-friendly interactive HTML textbook.
Uses only Python standard library.
"""
import html
import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PARTS_DIR = BASE_DIR / "parts"
OUT_MD = BASE_DIR / "postgresql_complete_course.md"
OUT_HTML = BASE_DIR / "postgresql_complete_course.html"


def render_inline(text: str) -> str:
    """Convert inline markdown (code, bold, italic) safely to HTML."""
    codes = []

    def stash_code(m):
        idx = len(codes)
        codes.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00CODE{idx}\x00"

    text = re.sub(r"`([^`]+)`", stash_code, text)
    text = html.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)
    for idx, c_html in enumerate(codes):
        text = text.replace(f"\x00CODE{idx}\x00", c_html)
    return text


def md_to_html(md: str) -> str:
    """Markdown -> HTML converter supporting variable-length code fences, :::answer spoilers, tables, lists, blockquotes, headings, hr."""
    lines = md.splitlines()
    out = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]

        if not line.strip():
            i += 1
            continue

        # Collapsible spoiler block: :::answer 标题 ... :::
        m_sp = re.match(r"^:::answer\s+(.*)$", line)
        if m_sp:
            sp_title = m_sp.group(1).strip()
            sp_lines = []
            i += 1
            while i < n and not re.match(r"^:::\s*$", lines[i]):
                sp_lines.append(lines[i])
                i += 1
            if i < n:
                i += 1  # consume closing :::
            inner_html = md_to_html("\n".join(sp_lines))
            out.append(
                f'<details class="spoiler">'
                f'<summary>{render_inline(sp_title)}</summary>'
                f'<div class="spoiler-body">{inner_html}</div>'
                f'</details>'
            )
            continue

        # Fenced code block (3+ backticks, supports nested fences like ````markdown ... ``` ... ````)
        m_fence = re.match(r"^(`{3,})(\w*)\s*$", line)
        if m_fence:
            ticks = m_fence.group(1)
            lang = m_fence.group(2).lower() or "text"
            code_lines = []
            i += 1
            close_re = re.compile(rf"^`{{{len(ticks)},}}\s*$")
            while i < n and not close_re.match(lines[i]):
                code_lines.append(lines[i])
                i += 1
            if i < n:
                i += 1
            code_text = html.escape("\n".join(code_lines))
            lang_label = {
                "sql": "SQL",
                "python": "Python",
                "powershell": "PowerShell (Windows)",
                "bash": "终端 (Win/Mac/Linux)",
                "yaml": "YAML",
                "json": "JSON",
                "csv": "CSV",
                "http": "HTTP",
                "markdown": "Markdown 模板",
                "text": "结构图 / 文本",
            }.get(lang, lang.upper())
            out.append(
                f'<div class="code-wrap" data-lang="{html.escape(lang)}">'
                f'<div class="code-bar"><span class="code-lang">{html.escape(lang_label)}</span>'
                f'<button type="button" class="copy-btn" onclick="copyCode(this)">复制</button></div>'
                f'<pre><code class="lang-{html.escape(lang)}">{code_text}</code></pre>'
                f'</div>'
            )
            continue

        # Horizontal rule
        if re.match(r"^-{3,}\s*$", line):
            out.append("<hr>")
            i += 1
            continue

        # Headings
        m_h = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m_h:
            level = len(m_h.group(1))
            out.append(f"<h{level}>{render_inline(m_h.group(2).strip())}</h{level}>")
            i += 1
            continue

        # Blockquote
        if line.startswith(">"):
            bq_lines = []
            while i < n and lines[i].startswith(">"):
                bq_lines.append(re.sub(r"^>\s?", "", lines[i]))
                i += 1
            out.append(f"<blockquote>{md_to_html(chr(10).join(bq_lines))}</blockquote>")
            continue

        # Pipe table
        if "|" in line and i + 1 < n and re.match(r"^\s*\|?[\s:\-]+\|[\s:\-\|]+\s*$", lines[i + 1]):
            def split_row(r):
                r = r.strip()
                if r.startswith("|"):
                    r = r[1:]
                if r.endswith("|"):
                    r = r[:-1]
                cells = re.split(r"(?<!\\)\|", r)
                return [c.replace(r"\|", "|").strip() for c in cells]

            headers = split_row(line)
            i += 2
            rows = []
            while i < n and "|" in lines[i] and lines[i].strip():
                rows.append(split_row(lines[i]))
                i += 1
            t = ['<div class="table-wrap"><table><thead><tr>']
            for h in headers:
                t.append(f"<th>{render_inline(h)}</th>")
            t.append("</tr></thead><tbody>")
            for row in rows:
                t.append("<tr>")
                for c in row:
                    t.append(f"<td>{render_inline(c)}</td>")
                t.append("</tr>")
            t.append("</tbody></table></div>")
            out.append("".join(t))
            continue

        # Lists
        if re.match(r"^(\s*)(?:[-*]|\d+\.)\s+", line):
            list_lines = []
            while i < n and lines[i].strip() and (
                re.match(r"^(\s*)(?:[-*]|\d+\.)\s+", lines[i])
                or (re.match(r"^\s{2,}\S", lines[i]) and list_lines)
            ):
                list_lines.append(lines[i])
                i += 1
            out.append(render_list(list_lines))
            continue

        # Paragraph
        para_lines = []
        while i < n and lines[i].strip() and not (
            lines[i].startswith(("#", ">", "`", ":::"))
            or re.match(r"^-{3,}\s*$", lines[i])
            or re.match(r"^(\s*)(?:[-*]|\d+\.)\s+", lines[i])
            or ("|" in lines[i] and i + 1 < n and re.match(r"^\s*\|?[\s:\-]+\|[\s:\-\|]+\s*$", lines[i + 1]))
        ):
            para_lines.append(lines[i].strip())
            i += 1
        if para_lines:
            out.append(f"<p>{'<br>'.join(render_inline(p) for p in para_lines)}</p>")
        else:
            # Safety fallback for a line starting with inline `code`
            out.append(f"<p>{render_inline(lines[i].strip())}</p>")
            i += 1

    return "\n".join(out)


def render_list(lines):
    items = []
    for raw in lines:
        m = re.match(r"^(\s*)(?:([-*])|(\d+)\.)\s+(.*)$", raw)
        if m:
            indent = len(m.group(1))
            is_ordered = m.group(3) is not None
            body = m.group(4)
            items.append({"indent": indent, "ordered": is_ordered, "body": body, "children": []})
        elif items:
            items[-1]["body"] += " " + raw.strip()

    root_ordered = items[0]["ordered"]
    base_indent = items[0]["indent"]
    top = []
    stack = []

    for it in items:
        while stack and it["indent"] <= stack[-1]["indent"]:
            stack.pop()
        if not stack or it["indent"] == base_indent:
            top.append(it)
            stack = [it]
        else:
            stack[-1]["children"].append(it)
            stack.append(it)

    def render_node(node):
        body = node["body"]
        cls = ""
        m_chk = re.match(r"^\[([ xX])\]\s+(.*)$", body)
        if m_chk:
            checked = " checked" if m_chk.group(1).lower() == "x" else ""
            body_html = f'<label class="md-check"><input type="checkbox"{checked}> <span>{render_inline(m_chk.group(2))}</span></label>'
            cls = ' class="task-item"'
        else:
            body_html = render_inline(body)
        sub = ""
        if node["children"]:
            tag = "ol" if node["children"][0]["ordered"] else "ul"
            sub = f"<{tag}>" + "".join(render_node(c) for c in node["children"]) + f"</{tag}>"
        return f"<li{cls}>{body_html}{sub}</li>"

    tag = "ol" if root_ordered else "ul"
    return f"<{tag}>" + "".join(render_node(x) for x in top) + f"</{tag}>"


def convert_spoilers_for_md(full_md: str) -> str:
    """Convert :::answer ... ::: into standard GitHub/Obsidian <details> blocks for the single Markdown output."""
    def repl(m):
        title = m.group(1).strip()
        body = m.group(2).strip()
        return f"<details>\n<summary>{title}</summary>\n\n{body}\n\n</details>"
    return re.sub(r"^:::answer\s+(.+?)\r?\n(.*?)\r?\n:::\s*$", repl, full_md, flags=re.MULTILINE | re.DOTALL)


def detect_tracks(stage_num: int, title: str, body: str):
    tracks = []
    first_lines = "\n".join(body.splitlines()[:5])
    if stage_num in (1, 2, 3, 4, 5):
        tracks.append("core")
    if stage_num == 6 or "数据分析" in first_lines or "数分" in first_lines:
        tracks.append("data")
    if stage_num == 7 or "后端" in first_lines:
        tracks.append("backend")
    if stage_num == 8 or "运维" in first_lines or "DBA" in first_lines:
        tracks.append("ops")
    if stage_num in (9, 10, 11):
        tracks.append("career")
    if "全员" in first_lines and "core" not in tracks:
        tracks.append("core")
    return sorted(set(tracks))


def extract_lesson_answers(appendices_raw):
    """Extract per-lesson reference answers from Appendix G for inline display inside each lesson card."""
    answers = {}
    for title, body in appendices_raw:
        if "附录 G" not in title:
            continue
        for m in re.finditer(r"^:::answer\s+第\s*(\d+)\s*课[^\r\n]*\r?\n(.*?)\r?\n:::\s*$", body, re.MULTILINE | re.DOTALL):
            num = int(m.group(1))
            answers[str(num)] = md_to_html(m.group(2).strip())
    return answers


def parse_course(full_md: str):
    m_app = re.search(r"^## 附录 A：", full_md, re.MULTILINE)
    if m_app:
        main_md = full_md[: m_app.start()].strip()
        appendix_md = full_md[m_app.start() :].strip()
    else:
        main_md = full_md.strip()
        appendix_md = ""

    stage_splits = list(re.finditer(r"^## (第.+?阶段：.+)$", main_md, re.MULTILINE))
    intro_md = main_md[: stage_splits[0].start()].strip()

    stages = []
    lessons = []

    for s_idx, sm in enumerate(stage_splits):
        stage_num = s_idx + 1
        stage_title = sm.group(1).strip()
        start = sm.end()
        end = stage_splits[s_idx + 1].start() if s_idx + 1 < len(stage_splits) else len(main_md)
        stage_chunk = main_md[start:end].strip()

        lesson_splits = list(re.finditer(r"^### 第\s*(\d+)\s*课：(.+)$", stage_chunk, re.MULTILINE))
        stage_note_md = stage_chunk[: lesson_splits[0].start()].strip() if lesson_splits else stage_chunk
        stage_lessons = []

        for l_idx, lm in enumerate(lesson_splits):
            num = int(lm.group(1))
            title = lm.group(2).strip()
            l_start = lm.end()
            l_end = lesson_splits[l_idx + 1].start() if l_idx + 1 < len(lesson_splits) else len(stage_chunk)
            body_md = re.sub(r"\n+---\s*$", "", stage_chunk[l_start:l_end].strip()).strip()
            tracks = detect_tracks(stage_num, title, body_md)
            lessons.append({
                "num": num,
                "id": f"lesson-{num}",
                "stage": stage_num,
                "stageTitle": stage_title,
                "title": title,
                "tracks": tracks,
                "html": md_to_html(body_md),
                "searchText": (f"第{num}课 {title} {stage_title} " + re.sub(r"[#*`>|_]", " ", body_md)).lower(),
            })
            stage_lessons.append(num)

        stages.append({
            "num": stage_num,
            "title": stage_title,
            "noteHtml": md_to_html(stage_note_md) if stage_note_md else "",
            "lessons": stage_lessons,
        })

    app_splits = list(re.finditer(r"^## (附录 [A-Z]：.+)$", appendix_md, re.MULTILINE))
    appendices = []
    appendices_raw = []
    for a_idx, am in enumerate(app_splits):
        a_title = am.group(1).strip()
        a_start = am.end()
        a_end = app_splits[a_idx + 1].start() if a_idx + 1 < len(app_splits) else len(appendix_md)
        a_body = re.sub(r"\n+---\s*$", "", appendix_md[a_start:a_end].strip()).strip()
        appendices_raw.append((a_title, a_body))
        has_spoilers = ":::answer " in a_body
        appendices.append({
            "id": f"appendix-{a_idx + 1}",
            "title": a_title,
            "hasSpoilers": has_spoilers,
            "html": md_to_html(a_body),
        })

    lesson_answers = extract_lesson_answers(appendices_raw)
    return md_to_html(intro_md), stages, lessons, appendices, lesson_answers


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>PostgreSQL 零基础到精通 · 全栈就业 70 课（完整实操版）</title>
<style>
:root {
  --bg: #f6f7fb;
  --surface: #ffffff;
  --surface-alt: #f0f3fa;
  --text: #1c2434;
  --text-muted: #5a667d;
  --border: #e1e6f0;
  --accent: #2f5fb3;
  --accent-soft: #e9f0fc;
  --accent-strong: #1e4282;
  --success: #16a34a;
  --warn-bg: #fff8e6;
  --warn-border: #eab308;
  --code-bg: #1e2433;
  --code-bar: #151a26;
  --code-text: #e6ecf5;
  --shadow: 0 2px 10px rgba(20, 32, 60, 0.05);
  --sidebar-w: 320px;
}
html.dark {
  --bg: #0f141f;
  --surface: #171e2e;
  --surface-alt: #1f283c;
  --text: #e5ebf5;
  --text-muted: #98a6bf;
  --border: #2b354c;
  --accent: #6ea0ff;
  --accent-soft: rgba(110, 160, 255, 0.14);
  --accent-strong: #9cc0ff;
  --success: #34d399;
  --warn-bg: rgba(234, 179, 8, 0.1);
  --warn-border: #ca8a04;
  --code-bg: #0c1019;
  --code-bar: #080b12;
  --code-text: #e6ecf5;
  --shadow: 0 2px 14px rgba(0, 0, 0, 0.35);
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.72;
  font-size: 15.5px;
}
.topbar {
  position: sticky;
  top: 0;
  z-index: 40;
  height: 58px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 16px;
  gap: 10px;
  box-shadow: var(--shadow);
}
.topbar-left { display: flex; align-items: center; gap: 10px; min-width: 0; }
.brand {
  display: flex;
  align-items: center;
  gap: 9px;
  font-weight: 700;
  font-size: 15px;
  color: var(--accent-strong);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.brand-badge {
  background: var(--accent);
  color: #fff;
  font-size: 12px;
  padding: 2px 7px;
  border-radius: 6px;
  font-weight: 700;
}
.topbar-actions { display: flex; align-items: center; gap: 6px; flex-shrink: 0; }
.icon-btn {
  border: 1px solid var(--border);
  background: var(--surface-alt);
  color: var(--text);
  padding: 6px 10px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 12.8px;
  transition: all .15s;
  white-space: nowrap;
}
.icon-btn:hover { border-color: var(--accent); color: var(--accent); }
.icon-btn.active { background: var(--accent); color: #fff; border-color: var(--accent); }
.menu-btn { display: none; font-size: 17px; padding: 4px 9px; }

.layout { display: flex; min-height: calc(100vh - 58px); }
.sidebar {
  width: var(--sidebar-w);
  flex-shrink: 0;
  background: var(--surface);
  border-right: 1px solid var(--border);
  position: sticky;
  top: 58px;
  height: calc(100vh - 58px);
  overflow-y: auto;
  display: flex;
  flex-direction: column;
}
.sidebar-head {
  padding: 13px 13px 10px;
  border-bottom: 1px solid var(--border);
  position: sticky;
  top: 0;
  background: var(--surface);
  z-index: 5;
}
.search-box {
  width: 100%;
  padding: 8px 11px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--surface-alt);
  color: var(--text);
  font-size: 13.5px;
  outline: none;
}
.search-box:focus { border-color: var(--accent); background: var(--surface); }
.progress-wrap { margin-top: 9px; }
.progress-meta {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: var(--text-muted);
  margin-bottom: 4px;
}
.progress-bar { height: 7px; border-radius: 99px; background: var(--surface-alt); overflow: hidden; }
.progress-fill {
  height: 100%;
  width: 0%;
  background: linear-gradient(90deg, var(--accent), var(--success));
  transition: width .25s ease;
}
.backup-row { display: flex; gap: 6px; margin-top: 8px; }
.backup-row button {
  flex: 1;
  font-size: 11.5px;
  padding: 4px 6px;
  border-radius: 6px;
  border: 1px solid var(--border);
  background: var(--surface-alt);
  color: var(--text-muted);
  cursor: pointer;
}
.backup-row button:hover { border-color: var(--accent); color: var(--accent); }
.filter-pills { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 9px; }
.pill {
  font-size: 11.5px;
  padding: 3px 8px;
  border-radius: 99px;
  border: 1px solid var(--border);
  background: var(--surface-alt);
  color: var(--text-muted);
  cursor: pointer;
  transition: all .15s;
}
.pill:hover { border-color: var(--accent); color: var(--accent); }
.pill.active { background: var(--accent); color: #fff; border-color: var(--accent); }

.nav-list { padding: 8px 10px 30px; flex: 1; }
.stage-group { margin-bottom: 5px; }
.stage-toggle {
  width: 100%;
  border: none;
  background: transparent;
  color: var(--text);
  font-weight: 700;
  font-size: 12.8px;
  text-align: left;
  padding: 7px 6px;
  border-radius: 7px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
}
.stage-toggle:hover { background: var(--surface-alt); }
.stage-toggle .arrow { font-size: 10px; color: var(--text-muted); transition: transform .15s; }
.stage-group.collapsed .arrow { transform: rotate(-90deg); }
.stage-group.collapsed .stage-items { display: none; }
.stage-count { font-size: 11px; color: var(--text-muted); font-weight: 500; flex-shrink: 0; }
.nav-item {
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 5.5px 8px;
  margin: 1px 0;
  border-radius: 7px;
  font-size: 12.9px;
  color: var(--text-muted);
  cursor: pointer;
  text-decoration: none;
  line-height: 1.38;
}
.nav-item:hover { background: var(--surface-alt); color: var(--text); }
.nav-item.active { background: var(--accent-soft); color: var(--accent-strong); font-weight: 600; }
.nav-item.done .nav-dot { background: var(--success); border-color: var(--success); }
.nav-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  border: 1.5px solid var(--border);
  flex-shrink: 0;
}
.nav-appendix-sep {
  margin: 10px 6px 6px;
  padding-top: 8px;
  border-top: 1px dashed var(--border);
  font-size: 11.5px;
  color: var(--text-muted);
  font-weight: 700;
}

.main {
  flex: 1;
  min-width: 0;
  padding: 24px 30px 72px;
  max-width: 970px;
  margin: 0 auto;
  width: 100%;
}
.intro-card, .stage-banner, .lesson-card, .appendix-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 24px 28px;
  margin-bottom: 22px;
  box-shadow: var(--shadow);
}
.intro-card h1 { margin-top: 0; font-size: 25px; line-height: 1.3; color: var(--accent-strong); }
.intro-quick { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }
.stage-banner {
  background: linear-gradient(135deg, var(--accent-soft), var(--surface));
  border-left: 5px solid var(--accent);
  padding: 18px 24px;
}
.stage-banner h2 { margin: 0 0 6px; font-size: 20px; color: var(--accent-strong); }
.stage-banner p { margin: 4px 0 0; font-size: 14.5px; color: var(--text-muted); }

.appendix-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding-bottom: 12px;
  margin-bottom: 14px;
  border-bottom: 1px solid var(--border);
}
.appendix-header h2 { margin: 0; font-size: 21px; color: var(--accent-strong); }
.appendix-tools { display: flex; gap: 6px; }

.lesson-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 14px;
  padding-bottom: 14px;
  margin-bottom: 14px;
  border-bottom: 1px solid var(--border);
}
.lesson-title-wrap { min-width: 0; }
.lesson-eyebrow { font-size: 12px; color: var(--accent); font-weight: 700; margin-bottom: 3px; }
.lesson-header h3 { margin: 0; font-size: 20.5px; line-height: 1.35; }
.done-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 99px;
  border: 1.5px solid var(--border);
  background: var(--surface-alt);
  color: var(--text-muted);
  font-size: 12.5px;
  font-weight: 600;
  cursor: pointer;
  flex-shrink: 0;
  transition: all .15s;
}
.done-btn:hover { border-color: var(--success); color: var(--success); }
.done-btn.is-done { background: var(--success); border-color: var(--success); color: #fff; }
.lesson-body p, .appendix-card p { margin: 10px 0; }
.lesson-body ul, .lesson-body ol, .appendix-card ul, .appendix-card ol { padding-left: 22px; margin: 8px 0 12px; }
.lesson-body li, .appendix-card li { margin: 5px 0; }
.lesson-body blockquote, .intro-card blockquote, .stage-banner blockquote, .appendix-card blockquote {
  margin: 12px 0;
  padding: 11px 16px;
  border-left: 4px solid var(--accent);
  background: var(--accent-soft);
  border-radius: 0 8px 8px 0;
  font-size: 14.5px;
}
blockquote p { margin: 4px 0; }
.lesson-body hr, .appendix-card hr { border: none; border-top: 1px dashed var(--border); margin: 18px 0; }
code {
  font-family: "Cascadia Code", "JetBrains Mono", Consolas, "SFMono-Regular", Menlo, monospace;
  font-size: 0.89em;
  background: var(--surface-alt);
  color: var(--accent-strong);
  padding: 2px 6px;
  border-radius: 5px;
}

/* Inline offline SVG diagrams */
.diagram-box {
  margin: 14px 0 18px;
  padding: 14px 14px 10px;
  border: 1px solid var(--border);
  border-radius: 11px;
  background: var(--surface-alt);
  overflow-x: auto;
}
.diagram-title {
  font-size: 12.5px;
  font-weight: 700;
  color: var(--accent-strong);
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  gap: 6px;
}
.diagram-box svg {
  display: block;
  width: 100%;
  max-width: 760px;
  height: auto;
  margin: 0 auto;
}
.diagram-box text { font-family: inherit; }

/* Collapsible answers */
details.spoiler {
  margin: 14px 0 12px;
  border: 1px solid var(--border);
  border-left: 4px solid var(--warn-border);
  border-radius: 9px;
  background: var(--warn-bg);
  overflow: hidden;
}
details.spoiler summary {
  cursor: pointer;
  padding: 10px 14px;
  font-weight: 700;
  font-size: 14px;
  color: var(--text);
  list-style: none;
  display: flex;
  align-items: center;
  gap: 8px;
  user-select: none;
}
details.spoiler summary::-webkit-details-marker { display: none; }
details.spoiler summary::before {
  content: "▸";
  font-size: 12px;
  color: var(--warn-border);
  transition: transform .15s;
}
details.spoiler[open] summary::before { transform: rotate(90deg); }
details.spoiler .spoiler-body {
  padding: 4px 16px 14px;
  border-top: 1px dashed var(--border);
  background: var(--surface);
}

/* Personal notes box */
.notes-box {
  margin-top: 16px;
  padding: 12px 14px;
  border-radius: 10px;
  border: 1px solid var(--border);
  background: var(--surface-alt);
}
.notes-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12.8px;
  font-weight: 700;
  color: var(--text-muted);
  margin-bottom: 6px;
}
.notes-saved { font-weight: 500; font-size: 11.5px; color: var(--success); opacity: 0; transition: opacity .25s; }
.notes-saved.show { opacity: 1; }
.notes-box textarea {
  width: 100%;
  min-height: 70px;
  resize: vertical;
  border: 1px solid var(--border);
  border-radius: 7px;
  padding: 8px 10px;
  font-family: inherit;
  font-size: 13.8px;
  line-height: 1.55;
  background: var(--surface);
  color: var(--text);
  outline: none;
}
.notes-box textarea:focus { border-color: var(--accent); }

/* Code blocks */
.code-wrap {
  margin: 12px 0 14px;
  border-radius: 10px;
  overflow: hidden;
  background: var(--code-bg);
  border: 1px solid rgba(255,255,255,.06);
}
.code-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 6px 12px;
  background: var(--code-bar);
  font-size: 11.5px;
  color: #9fb0cc;
}
.code-lang { font-weight: 700; letter-spacing: .5px; }
.copy-btn {
  border: 1px solid #35415c;
  background: #232c41;
  color: #d7e1f2;
  padding: 2px 9px;
  border-radius: 5px;
  font-size: 11.5px;
  cursor: pointer;
}
.copy-btn:hover { background: #32405e; }
.code-wrap pre {
  margin: 0;
  padding: 13px 15px;
  overflow-x: auto;
  font-size: 13.4px;
  line-height: 1.6;
}
.code-wrap pre code { background: transparent; color: var(--code-text); padding: 0; font-size: inherit; }
.tok-kw { color: #7cb7ff; font-weight: 600; }
.tok-str { color: #9be09e; }
.tok-com { color: #7d8ca8; font-style: italic; }
.tok-num { color: #f6bd78; }

/* Tables */
.table-wrap { overflow-x: auto; margin: 12px 0 14px; border-radius: 9px; border: 1px solid var(--border); }
table { width: 100%; border-collapse: collapse; font-size: 14px; }
th, td { padding: 9px 12px; text-align: left; border-bottom: 1px solid var(--border); vertical-align: top; }
th { background: var(--surface-alt); font-weight: 700; white-space: nowrap; }
tr:last-child td { border-bottom: none; }

/* Task list inside appendix */
.task-item { list-style: none; margin-left: -20px; }
.md-check { display: inline-flex; align-items: flex-start; gap: 8px; cursor: pointer; }
.md-check input { margin-top: 5px; accent-color: var(--success); }

/* Prev / Next nav */
.pager { display: flex; justify-content: space-between; gap: 12px; margin-top: 18px; }
.pager button {
  flex: 1;
  text-align: left;
  padding: 12px 16px;
  border-radius: 10px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  cursor: pointer;
  font-size: 14px;
  transition: all .15s;
}
.pager button.next { text-align: right; }
.pager button:hover { border-color: var(--accent); color: var(--accent); }
.pager button:disabled { opacity: .4; cursor: default; }
.pager small { display: block; font-size: 11.5px; color: var(--text-muted); margin-bottom: 2px; }

.empty-state {
  text-align: center;
  padding: 46px 20px;
  color: var(--text-muted);
  background: var(--surface);
  border: 1px dashed var(--border);
  border-radius: 12px;
}
.toast {
  position: fixed;
  left: 50%;
  bottom: 24px;
  transform: translateX(-50%);
  background: #1c2434;
  color: #fff;
  padding: 8px 16px;
  border-radius: 99px;
  font-size: 13px;
  box-shadow: 0 4px 16px rgba(0,0,0,.25);
  z-index: 60;
  opacity: 0;
  pointer-events: none;
  transition: opacity .2s;
}
.toast.show { opacity: 1; }
.backdrop { display: none; position: fixed; inset: 0; background: rgba(0,0,0,.45); z-index: 35; }
.back-top {
  position: fixed;
  right: 20px;
  bottom: 20px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  width: 40px;
  height: 40px;
  border-radius: 50%;
  cursor: pointer;
  box-shadow: var(--shadow);
  font-size: 16px;
  display: none;
  z-index: 25;
}
.back-top.show { display: block; }

@media (max-width: 900px) {
  .menu-btn { display: inline-block; }
  .sidebar {
    position: fixed;
    left: 0;
    top: 58px;
    z-index: 45;
    transform: translateX(-105%);
    transition: transform .2s ease;
    width: min(320px, 86vw);
  }
  .sidebar.open { transform: translateX(0); }
  .backdrop.open { display: block; }
  .main { padding: 16px 12px 64px; }
  .intro-card, .stage-banner, .lesson-card, .appendix-card { padding: 18px 16px; }
  .lesson-header { flex-direction: column; gap: 10px; }
  .topbar-actions .hide-sm { display: none; }
}

@media print {
  .topbar, .sidebar, .pager, .done-btn, .copy-btn, .back-top, .backdrop, .intro-quick, .notes-box, .appendix-tools, .toast { display: none !important; }
  .layout { display: block; }
  .main { max-width: none; padding: 0; margin: 0; }
  .intro-card, .stage-banner, .lesson-card, .appendix-card {
    box-shadow: none; border: 1px solid #ccc; break-inside: avoid; page-break-inside: avoid;
  }
  .code-wrap, details.spoiler { break-inside: avoid; }
}
</style>
</head>
<body>
<header class="topbar">
  <div class="topbar-left">
    <button class="icon-btn menu-btn" id="menuBtn" aria-label="打开目录">☰</button>
    <div class="brand">
      <span class="brand-badge">PG</span>
      <span>PostgreSQL 零基础到精通（70 课）</span>
    </div>
  </div>
  <div class="topbar-actions">
    <button class="icon-btn active" id="modeSingleBtn" title="一次专注学一课">单课模式</button>
    <button class="icon-btn" id="modeAllBtn" title="展开全部课程连续阅读或打印">全文模式</button>
    <button class="icon-btn hide-sm" onclick="window.print()" title="打印或另存为 PDF">打印/PDF</button>
    <button class="icon-btn" id="themeBtn" title="切换深浅色">🌙</button>
  </div>
</header>

<div class="backdrop" id="backdrop"></div>
<div class="layout">
  <aside class="sidebar" id="sidebar">
    <div class="sidebar-head">
      <input type="search" id="searchInput" class="search-box" placeholder="搜索课程或关键词（如 JOIN、索引、JWT）">
      <div class="progress-wrap">
        <div class="progress-meta">
          <span id="progressText">已完成 0 / 70 课</span>
          <span id="progressPct">0%</span>
        </div>
        <div class="progress-bar"><div class="progress-fill" id="progressFill"></div></div>
      </div>
      <div class="backup-row">
        <button type="button" id="exportBtn" title="导出已学进度、清单勾选与个人笔记">⬇ 导出进度</button>
        <button type="button" id="importBtn" title="从 JSON 备份文件恢复进度与笔记">⬆ 导入进度</button>
        <input type="file" id="importFile" accept=".json,application/json" style="display:none">
      </div>
      <div class="filter-pills" id="filterPills">
        <button class="pill active" data-track="all">全部</button>
        <button class="pill" data-track="core">地基/PG核心</button>
        <button class="pill" data-track="data">数据分析</button>
        <button class="pill" data-track="backend">后端开发</button>
        <button class="pill" data-track="ops">运维/DBA</button>
        <button class="pill" data-track="career">项目/求职</button>
      </div>
    </div>
    <nav class="nav-list" id="navList"></nav>
  </aside>

  <main class="main" id="main"></main>
</div>
<button class="back-top" id="backTop" title="回到顶部">↑</button>
<div class="toast" id="toast"></div>

<script id="courseData" type="application/json">__COURSE_DATA__</script>
<script>
const DATA = JSON.parse(document.getElementById("courseData").textContent);
const LESSON_MAP = new Map(DATA.lessons.map(l => [l.num, l]));

const STORAGE_KEY = "pg70_done_v1";
const THEME_KEY   = "pg70_theme_v1";
const STATE_KEY   = "pg70_state_v1";
const NOTES_KEY   = "pg70_notes_v1";
const CHECK_KEY   = "pg70_checklist_v1";

function loadJSON(key, fallback) {
  try {
    const v = JSON.parse(localStorage.getItem(key) || "null");
    return v === null ? fallback : v;
  } catch (e) { return fallback; }
}
function saveJSON(key, val) {
  try { localStorage.setItem(key, JSON.stringify(val)); } catch (e) {}
}

let doneSet = new Set(Array.isArray(loadJSON(STORAGE_KEY, null)) ? loadJSON(STORAGE_KEY, []) : []);
if (doneSet.size === 0) doneSet.add(1); // 第 1 课默认标为已学完
let notesMap = loadJSON(NOTES_KEY, {}) || {};
let checklistMap = loadJSON(CHECK_KEY, {}) || {};

const savedState = loadJSON(STATE_KEY, {}) || {};
let state = {
  mode: savedState.mode === "all" ? "all" : "single",
  activeType: ["intro", "lesson", "appendix"].includes(savedState.activeType) ? savedState.activeType : "lesson",
  activeId: savedState.activeId !== undefined ? savedState.activeId : 2,
  track: "all",
  query: "",
  collapsedStages: new Set(),
};

function persistState() {
  saveJSON(STATE_KEY, {
    mode: state.mode,
    activeType: state.activeType,
    activeId: state.activeId,
  });
}

let toastTimer;
function showToast(msg) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("show"), 2000);
}

function saveDone() { saveJSON(STORAGE_KEY, [...doneSet]); }

function toggleDone(num) {
  if (doneSet.has(num)) doneSet.delete(num);
  else doneSet.add(num);
  saveDone();
  updateProgress();
  renderSidebar();
  const btn = document.querySelector(`[data-done-btn="${num}"]`);
  if (btn) {
    const isDone = doneSet.has(num);
    btn.classList.toggle("is-done", isDone);
    btn.textContent = isDone ? "✓ 已学完" : "○ 标记为已学完";
  }
}

function updateProgress() {
  const total = DATA.lessons.length;
  const done = doneSet.size;
  const pct = Math.round((done / total) * 100);
  document.getElementById("progressText").textContent = `已完成 ${done} / ${total} 课`;
  document.getElementById("progressPct").textContent = `${pct}%`;
  document.getElementById("progressFill").style.width = `${pct}%`;
}

function matchesFilter(lesson) {
  if (state.track !== "all" && !lesson.tracks.includes(state.track)) return false;
  if (state.query && !lesson.searchText.includes(state.query)) return false;
  return true;
}

function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}

function highlightCodeBlocks(root) {
  const SQL_KW = /\b(SELECT|FROM|WHERE|JOIN|LEFT|RIGHT|INNER|OUTER|FULL|CROSS|ON|AND|OR|NOT|IN|IS|NULL|AS|GROUP|BY|HAVING|ORDER|ASC|DESC|LIMIT|OFFSET|DISTINCT|UNION|ALL|INTERSECT|EXCEPT|WITH|RECURSIVE|INSERT|INTO|VALUES|UPDATE|SET|DELETE|TRUNCATE|CREATE|ALTER|DROP|TABLE|DATABASE|VIEW|MATERIALIZED|INDEX|CONCURRENTLY|UNIQUE|PRIMARY|KEY|FOREIGN|REFERENCES|CHECK|DEFAULT|GENERATED|ALWAYS|IDENTITY|SERIAL|BEGIN|COMMIT|ROLLBACK|SAVEPOINT|TRANSACTION|ISOLATION|LEVEL|REPEATABLE|READ|COMMITTED|SERIALIZABLE|FOR|SKIP|LOCKED|CASE|WHEN|THEN|ELSE|END|EXISTS|BETWEEN|LIKE|ILIKE|RETURNING|CONFLICT|DO|EXCLUDED|OVER|PARTITION|ROWS|PRECEDING|CURRENT|ROW|GRANT|REVOKE|ROLE|LOGIN|PASSWORD|USAGE|SCHEMA|PRIVILEGES|EXPLAIN|ANALYZE|BUFFERS|SHOW|EXTENSION|IF|USING|CASCADE|FILTER|NULLS|LAST|FIRST|INTERVAL|NUMERIC|INTEGER|BIGINT|INT|TEXT|VARCHAR|BOOLEAN|DATE|TIMESTAMPTZ|TIMESTAMP|UUID|UUIDV7|JSONB|JSON|FLOAT|REAL|TRUE|FALSE|RANGE|LIST|HASH|OF|TO|VALID|VALIDATE|CONSTRAINT|ADD|COLUMN|REPLACE|REFRESH|NOW|COUNT|SUM|AVG|MAX|MIN|ROUND|COALESCE|NULLIF|DATE_TRUNC|EXTRACT|ROW_NUMBER|RANK|DENSE_RANK|LAG|LEAD|LOWER|UPPER|TRIM|LENGTH|AT|TIME|ZONE|WITHIN|PERCENTILE_CONT|NOTHING|ARRAY|HNSW|REPACK|VIRTUAL|STORED)\b/gi;
  const PY_KW = /\b(def|return|class|import|from|as|if|elif|else|for|in|while|with|try|except|raise|pass|True|False|None|and|or|not|assert|lambda|yield|async|await)\b/g;

  root.querySelectorAll(".code-wrap pre code").forEach(el => {
    if (el.dataset.hl) return;
    el.dataset.hl = "1";
    const lang = (el.className || "").replace("lang-", "");
    if (!["sql", "python", "bash", "powershell", "yaml"].includes(lang)) return;

    const raw = el.textContent;
    const tokens = [];
    const stash = (m, type) => {
      const idx = tokens.length;
      tokens.push(`<span class="tok-${type}">${escapeHtml(m)}</span>`);
      return `\u0000T${idx}\u0000`;
    };

    let s = raw;
    if (lang === "sql") {
      s = s.replace(/(--[^\n]*)|('(?:''|[^'])*')/g, (m, com) => stash(m, com ? "com" : "str"));
      s = escapeHtml(s);
      s = s.replace(SQL_KW, '<span class="tok-kw">$&</span>');
      s = s.replace(/(&#\d+;)|(\b\d+(?:\.\d+)?\b)/g, (m, ent, num) => ent ? ent : `<span class="tok-num">${num}</span>`);
    } else if (lang === "python") {
      s = s.replace(/(#[^\n]*)|(\x22{3}[\s\S]*?\x22{3}|'{3}[\s\S]*?'{3}|\x22(?:\\.|[^\x22\\])*\x22|'(?:\\.|[^'\\])*')/g, (m, com) => stash(m, com ? "com" : "str"));
      s = escapeHtml(s);
      s = s.replace(PY_KW, '<span class="tok-kw">$&</span>');
      s = s.replace(/(&#\d+;)|(\b\d+(?:\.\d+)?\b)/g, (m, ent, num) => ent ? ent : `<span class="tok-num">${num}</span>`);
    } else {
      s = s.replace(/(#[^\n]*)|(\x22(?:\\.|[^\x22\\])*\x22|'(?:\\.|[^'\\])*')/g, (m, com) => stash(m, com ? "com" : "str"));
      s = escapeHtml(s);
    }

    s = s.replace(/\u0000T(\d+)\u0000/g, (_, idx) => tokens[Number(idx)]);
    el.innerHTML = s;
  });
}

function copyCode(btn) {
  const code = btn.closest(".code-wrap").querySelector("pre code").textContent;
  const done = () => {
    btn.textContent = "已复制 ✓";
    setTimeout(() => btn.textContent = "复制", 1400);
  };
  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(code).then(done).catch(() => fallbackCopy(code, done));
  } else {
    fallbackCopy(code, done);
  }
}
function fallbackCopy(text, cb) {
  const ta = document.createElement("textarea");
  ta.value = text;
  ta.style.position = "fixed";
  ta.style.opacity = "0";
  document.body.appendChild(ta);
  ta.select();
  try { document.execCommand("copy"); cb(); } catch (e) {}
  document.body.removeChild(ta);
}

function toggleAllSpoilers(btn, openState) {
  const card = btn.closest(".appendix-card");
  if (!card) return;
  card.querySelectorAll("details.spoiler").forEach(d => { d.open = openState; });
}

function renderSidebar() {
  const nav = document.getElementById("navList");
  const parts = [];

  parts.push(
    `<a class="nav-item ${state.activeType==='intro' ? 'active' : ''}" data-go-intro="1">` +
    `<span class="nav-dot"></span><span>📖 教程导读与学习法</span></a>`
  );

  for (const st of DATA.stages) {
    const visibleLessons = st.lessons.map(n => LESSON_MAP.get(n)).filter(matchesFilter);
    if (visibleLessons.length === 0) continue;
    const doneInStage = st.lessons.filter(n => doneSet.has(n)).length;
    const collapsed = !state.query && state.collapsedStages.has(st.num);
    parts.push(`<div class="stage-group ${collapsed ? 'collapsed' : ''}" data-stage="${st.num}">`);
    parts.push(
      `<button type="button" class="stage-toggle" data-toggle-stage="${st.num}">` +
      `<span><span class="arrow">▼</span> ${escapeHtml(st.title.replace(/（.+?）$/, ""))}</span>` +
      `<span class="stage-count">${doneInStage}/${st.lessons.length}</span></button>`
    );
    parts.push(`<div class="stage-items">`);
    for (const l of visibleLessons) {
      const active = state.activeType === "lesson" && Number(state.activeId) === l.num && state.mode === "single";
      const isDone = doneSet.has(l.num);
      const hasNote = Boolean((notesMap[String(l.num)] || "").trim());
      parts.push(
        `<a class="nav-item ${active ? 'active' : ''} ${isDone ? 'done' : ''}" data-lesson="${l.num}">` +
        `<span class="nav-dot"></span><span>第 ${l.num} 课：${escapeHtml(l.title)}${hasNote ? " 📝" : ""}</span></a>`
      );
    }
    parts.push(`</div></div>`);
  }

  if (DATA.appendices.length) {
    parts.push(`<div class="nav-appendix-sep">随身附录 / 题库 / 答案 / 模板</div>`);
    for (const a of DATA.appendices) {
      const active = state.activeType === "appendix" && state.activeId === a.id && state.mode === "single";
      parts.push(
        `<a class="nav-item ${active ? 'active' : ''}" data-appendix="${a.id}">` +
        `<span class="nav-dot"></span><span>${escapeHtml(a.title)}</span></a>`
      );
    }
  }

  nav.innerHTML = parts.join("");

  nav.querySelectorAll("[data-toggle-stage]").forEach(btn => {
    btn.onclick = () => {
      const num = Number(btn.dataset.toggleStage);
      if (state.collapsedStages.has(num)) state.collapsedStages.delete(num);
      else state.collapsedStages.add(num);
      renderSidebar();
    };
  });
  nav.querySelectorAll("[data-go-intro]").forEach(el => {
    el.onclick = () => {
      state.activeType = "intro";
      state.mode = "single";
      persistState();
      syncModeButtons();
      renderMain();
      renderSidebar();
      closeDrawer();
      window.scrollTo({top: 0, behavior: "smooth"});
    };
  });
  nav.querySelectorAll("[data-lesson]").forEach(el => {
    el.onclick = () => {
      const num = Number(el.dataset.lesson);
      state.activeType = "lesson";
      state.activeId = num;
      persistState();
      if (state.mode === "all") {
        const target = document.getElementById(`lesson-${num}`);
        if (target) target.scrollIntoView({behavior: "smooth", block: "start"});
      } else {
        renderMain();
        window.scrollTo({top: 0, behavior: "smooth"});
      }
      renderSidebar();
      closeDrawer();
    };
  });
  nav.querySelectorAll("[data-appendix]").forEach(el => {
    el.onclick = () => {
      const id = el.dataset.appendix;
      state.activeType = "appendix";
      state.activeId = id;
      persistState();
      if (state.mode === "all") {
        const target = document.getElementById(id);
        if (target) target.scrollIntoView({behavior: "smooth", block: "start"});
      } else {
        renderMain();
        window.scrollTo({top: 0, behavior: "smooth"});
      }
      renderSidebar();
      closeDrawer();
    };
  });
}

function renderLessonCard(l) {
  const isDone = doneSet.has(l.num);
  const diagHtml = (DATA.diagrams && DATA.diagrams[String(l.num)]) || "";
  const ansHtml = DATA.lessonAnswers && DATA.lessonAnswers[String(l.num)];
  const answerBlock = ansHtml
    ? `<details class="spoiler"><summary>💡 本课练习参考答案（先自己想，再点开看）</summary><div class="spoiler-body">${ansHtml}</div></details>`
    : "";
  const noteVal = escapeHtml(notesMap[String(l.num)] || "");
  const notesBlock =
    `<div class="notes-box">` +
    `<div class="notes-head"><span>📝 我的本地学习笔记（仅保存在当前浏览器）</span><span class="notes-saved" data-saved="${l.num}">已自动保存 ✓</span></div>` +
    `<textarea data-note="${l.num}" placeholder="在这里记下本课的踩坑、心得或自己的 SQL 变形……">${noteVal}</textarea>` +
    `</div>`;

  return (
    `<article class="lesson-card" id="lesson-${l.num}">` +
    `<div class="lesson-header">` +
    `<div class="lesson-title-wrap">` +
    `<div class="lesson-eyebrow">${escapeHtml(l.stageTitle)}</div>` +
    `<h3>第 ${l.num} 课：${escapeHtml(l.title)}</h3>` +
    `</div>` +
    `<button type="button" class="done-btn ${isDone ? 'is-done' : ''}" data-done-btn="${l.num}" onclick="toggleDone(${l.num})">` +
    `${isDone ? "✓ 已学完" : "○ 标记为已学完"}</button>` +
    `</div>` +
    `<div class="lesson-body">${diagHtml}${l.html}${answerBlock}${notesBlock}</div>` +
    `</article>`
  );
}

function renderAppendixCard(a) {
  const tools = a.hasSpoilers
    ? `<div class="appendix-tools">` +
      `<button type="button" class="icon-btn" onclick="toggleAllSpoilers(this, true)">展开全部答案</button>` +
      `<button type="button" class="icon-btn" onclick="toggleAllSpoilers(this, false)">收起全部</button>` +
      `</div>`
    : "";
  return (
    `<section class="appendix-card" id="${a.id}">` +
    `<div class="appendix-header"><h2>${escapeHtml(a.title)}</h2>${tools}</div>` +
    `${a.html}</section>`
  );
}

function goNextUnfinished() {
  const next = DATA.lessons.find(l => !doneSet.has(l.num));
  if (!next) { showToast("恭喜！全部 70 课都已学完 🎉"); return; }
  openLesson(next.num);
}

function renderMain() {
  const main = document.getElementById("main");
  const html = [];

  if (state.mode === "all") {
    html.push(`<section class="intro-card">${DATA.introHtml}</section>`);
    let count = 0;
    for (const st of DATA.stages) {
      const visible = st.lessons.map(n => LESSON_MAP.get(n)).filter(matchesFilter);
      if (!visible.length) continue;
      html.push(`<section class="stage-banner"><h2>${escapeHtml(st.title)}</h2>${st.noteHtml}</section>`);
      for (const l of visible) {
        html.push(renderLessonCard(l));
        count++;
      }
    }
    if (count === 0) {
      html.push(`<div class="empty-state">没有找到匹配的课程，换个关键词或点“全部”试试～</div>`);
    }
    for (const a of DATA.appendices) {
      html.push(renderAppendixCard(a));
    }
  } else {
    if (state.activeType === "intro") {
      html.push(
        `<section class="intro-card">${DATA.introHtml}` +
        `<div class="intro-quick">` +
        `<button class="icon-btn active" onclick="goNextUnfinished()">▶ 继续下一节未学课程</button>` +
        `<button class="icon-btn" onclick="switchMode('all')">📚 展开全部 70 课浏览</button>` +
        `<button class="icon-btn" onclick="exportProgress()">⬇ 导出学习进度</button>` +
        `<button class="icon-btn" onclick="if(confirm('确定清空已学进度吗？（不会删除个人笔记）')){doneSet=new Set();saveDone();updateProgress();renderSidebar();renderMain();}">↺ 重置进度</button>` +
        `</div></section>`
      );
    } else if (state.activeType === "appendix") {
      const a = DATA.appendices.find(x => x.id === state.activeId) || DATA.appendices[0];
      html.push(renderAppendixCard(a));
    } else {
      const num = Number(state.activeId);
      const l = LESSON_MAP.get(num) || DATA.lessons[0];
      html.push(renderLessonCard(l));
      const prev = LESSON_MAP.get(l.num - 1);
      const next = LESSON_MAP.get(l.num + 1);
      html.push(
        `<div class="pager">` +
        `<button ${prev ? `onclick="openLesson(${prev.num})"` : "disabled"}><small>← 上一课</small>${prev ? `第 ${prev.num} 课：${escapeHtml(prev.title)}` : "已经是第一课"}</button>` +
        `<button class="next" ${next ? `onclick="openLesson(${next.num})"` : "disabled"}><small>下一课 →</small>${next ? `第 ${next.num} 课：${escapeHtml(next.title)}` : "恭喜全部通关！"}</button>` +
        `</div>`
      );
    }
  }

  main.innerHTML = html.join("");
  highlightCodeBlocks(main);
  bindChecklistPersistence(main);
  bindNotesPersistence(main);
}

function bindChecklistPersistence(root) {
  root.querySelectorAll(".appendix-card .md-check input[type='checkbox']").forEach((chk, idx) => {
    const key = (chk.closest(".appendix-card").id || "app") + ":" + idx;
    chk.checked = Boolean(checklistMap[key]);
    chk.addEventListener("change", () => {
      checklistMap[key] = chk.checked;
      saveJSON(CHECK_KEY, checklistMap);
    });
  });
}

function bindNotesPersistence(root) {
  root.querySelectorAll("textarea[data-note]").forEach(ta => {
    let t;
    ta.addEventListener("input", () => {
      const num = ta.dataset.note;
      clearTimeout(t);
      t = setTimeout(() => {
        const had = Boolean((notesMap[num] || "").trim());
        notesMap[num] = ta.value;
        saveJSON(NOTES_KEY, notesMap);
        const nowHas = Boolean(ta.value.trim());
        const badge = root.querySelector(`[data-saved="${num}"]`);
        if (badge) {
          badge.classList.add("show");
          setTimeout(() => badge.classList.remove("show"), 1300);
        }
        if (had !== nowHas) renderSidebar();
      }, 280);
    });
  });
}

function exportProgress() {
  const payload = {
    version: 1,
    exportedAt: new Date().toISOString(),
    done: [...doneSet].sort((a, b) => a - b),
    checklist: checklistMap,
    notes: notesMap,
    lastState: { mode: state.mode, activeType: state.activeType, activeId: state.activeId },
  };
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `pg70_progress_${new Date().toISOString().slice(0,10)}.json`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1500);
  showToast("已导出进度备份 JSON ✓");
}

function importProgress(file) {
  const reader = new FileReader();
  reader.onload = () => {
    try {
      const data = JSON.parse(String(reader.result));
      if (Array.isArray(data.done)) {
        doneSet = new Set(data.done.filter(n => LESSON_MAP.has(Number(n))).map(Number));
        saveDone();
      }
      if (data.checklist && typeof data.checklist === "object") {
        checklistMap = data.checklist;
        saveJSON(CHECK_KEY, checklistMap);
      }
      if (data.notes && typeof data.notes === "object") {
        notesMap = data.notes;
        saveJSON(NOTES_KEY, notesMap);
      }
      if (data.lastState && typeof data.lastState === "object") {
        state.mode = data.lastState.mode === "all" ? "all" : "single";
        state.activeType = data.lastState.activeType || "lesson";
        state.activeId = data.lastState.activeId !== undefined ? data.lastState.activeId : 2;
        persistState();
      }
      syncModeButtons();
      updateProgress();
      renderSidebar();
      renderMain();
      showToast("进度与笔记已成功恢复 ✓");
    } catch (e) {
      alert("导入失败：请选择本页面导出的 .json 备份文件。");
    }
  };
  reader.readAsText(file, "utf-8");
}

function openLesson(num) {
  state.activeType = "lesson";
  state.activeId = num;
  state.mode = "single";
  persistState();
  syncModeButtons();
  renderMain();
  renderSidebar();
  window.scrollTo({top: 0, behavior: "smooth"});
}

function switchMode(mode) {
  state.mode = mode;
  persistState();
  syncModeButtons();
  renderMain();
  renderSidebar();
  window.scrollTo({top: 0});
}

function syncModeButtons() {
  document.getElementById("modeSingleBtn").classList.toggle("active", state.mode === "single");
  document.getElementById("modeAllBtn").classList.toggle("active", state.mode === "all");
}

function closeDrawer() {
  document.getElementById("sidebar").classList.remove("open");
  document.getElementById("backdrop").classList.remove("open");
}

// Theme
let savedTheme = null;
try { savedTheme = localStorage.getItem(THEME_KEY); } catch (e) {}
if (savedTheme === "dark") {
  document.documentElement.classList.add("dark");
  document.getElementById("themeBtn").textContent = "☀️";
}
document.getElementById("themeBtn").onclick = () => {
  const isDark = document.documentElement.classList.toggle("dark");
  document.getElementById("themeBtn").textContent = isDark ? "☀️" : "🌙";
  try { localStorage.setItem(THEME_KEY, isDark ? "dark" : "light"); } catch (e) {}
};

// Mode, drawer, backup
document.getElementById("modeSingleBtn").onclick = () => switchMode("single");
document.getElementById("modeAllBtn").onclick = () => switchMode("all");
document.getElementById("exportBtn").onclick = exportProgress;
document.getElementById("importBtn").onclick = () => document.getElementById("importFile").click();
document.getElementById("importFile").addEventListener("change", e => {
  const f = e.target.files && e.target.files[0];
  if (f) importProgress(f);
  e.target.value = "";
});

document.getElementById("menuBtn").onclick = () => {
  document.getElementById("sidebar").classList.toggle("open");
  document.getElementById("backdrop").classList.toggle("open");
};
document.getElementById("backdrop").onclick = closeDrawer;

// Search
let searchTimer;
document.getElementById("searchInput").addEventListener("input", e => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => {
    state.query = e.target.value.trim().toLowerCase();
    renderSidebar();
    if (state.mode === "all") renderMain();
  }, 150);
});

// Track filters
document.getElementById("filterPills").addEventListener("click", e => {
  const pill = e.target.closest(".pill");
  if (!pill) return;
  document.querySelectorAll(".pill").forEach(p => p.classList.remove("active"));
  pill.classList.add("active");
  state.track = pill.dataset.track;
  renderSidebar();
  if (state.mode === "all") renderMain();
});

// Expand spoilers temporarily while printing to PDF so answers appear in exported PDF
let printClosedSpoilers = [];
window.addEventListener("beforeprint", () => {
  printClosedSpoilers = [];
  document.querySelectorAll("details.spoiler:not([open])").forEach(d => {
    d.open = true;
    printClosedSpoilers.push(d);
  });
});
window.addEventListener("afterprint", () => {
  printClosedSpoilers.forEach(d => { d.open = false; });
  printClosedSpoilers = [];
});

// Back to top + keyboard shortcuts
window.addEventListener("scroll", () => {
  document.getElementById("backTop").classList.toggle("show", window.scrollY > 400);
});
document.getElementById("backTop").onclick = () => window.scrollTo({top: 0, behavior: "smooth"});

document.addEventListener("keydown", e => {
  if (["INPUT", "TEXTAREA"].includes(document.activeElement.tagName)) return;
  if (e.key === "/") {
    e.preventDefault();
    document.getElementById("searchInput").focus();
  } else if (state.mode === "single" && state.activeType === "lesson") {
    const cur = Number(state.activeId);
    if (e.key === "ArrowLeft" && cur > 1) openLesson(cur - 1);
    if (e.key === "ArrowRight" && cur < DATA.lessons.length) openLesson(cur + 1);
  }
});

// Init
syncModeButtons();
updateProgress();
renderSidebar();
renderMain();
</script>
</body>
</html>
"""


DIAGRAMS = {
    "1": """<div class="diagram-box"><div class="diagram-title">🖼️ 图解：PostgreSQL 五层包含关系（档案大楼类比）</div>
<svg viewBox="0 0 760 220" role="img" aria-label="PostgreSQL五层层级图">
  <rect x="10" y="10" width="740" height="200" rx="12" fill="var(--surface)" stroke="var(--accent)" stroke-width="2"/>
  <text x="28" y="34" font-size="13.5" font-weight="700" fill="var(--accent-strong)">1. PostgreSQL 服务（Server / Instance）— 整栋档案大楼</text>
  <rect x="28" y="46" width="704" height="148" rx="10" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5" stroke-dasharray="5,3"/>
  <text x="46" y="70" font-size="13" font-weight="700" fill="var(--accent-strong)">2. 数据库（Database）：bookstore — 书店主题档案室</text>
  <rect x="46" y="82" width="668" height="96" rx="9" fill="var(--surface)" stroke="var(--border)" stroke-width="1.5"/>
  <text x="64" y="104" font-size="12.5" font-weight="700" fill="var(--text)">3. 模式（Schema）：public — 档案室里的分类文件夹</text>
  <rect x="64" y="116" width="205" height="48" rx="7" fill="var(--accent)" />
  <text x="166" y="137" text-anchor="middle" font-size="12.5" font-weight="700" fill="#ffffff">4. 表（Table）：books</text>
  <text x="166" y="155" text-anchor="middle" font-size="11" fill="#e6eeff">5. 列(表头) × 行(每本书)</text>
  <rect x="288" y="116" width="195" height="48" rx="7" fill="var(--surface-alt)" stroke="var(--accent)" stroke-width="1.2"/>
  <text x="385" y="137" text-anchor="middle" font-size="12.5" font-weight="700" fill="var(--text)">表：customers</text>
  <text x="385" y="155" text-anchor="middle" font-size="11" fill="var(--text-muted)">顾客信息</text>
  <rect x="502" y="116" width="195" height="48" rx="7" fill="var(--surface-alt)" stroke="var(--accent)" stroke-width="1.2"/>
  <text x="600" y="137" text-anchor="middle" font-size="12.5" font-weight="700" fill="var(--text)">表：orders</text>
  <text x="600" y="155" text-anchor="middle" font-size="11" fill="var(--text-muted)">通过外键关联顾客</text>
</svg></div>""",
    "12": """<div class="diagram-box"><div class="diagram-title">🖼️ 图解：SQL 真正的逻辑执行顺序（为什么 WHERE 里不能用 SELECT 别名）</div>
<svg viewBox="0 0 760 155" role="img" aria-label="SQL逻辑执行顺序图">
  <defs><marker id="arr12" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="var(--accent)"/></marker></defs>
  <text x="14" y="24" font-size="11.5" fill="var(--text-muted)">写法顺序：SELECT → FROM → WHERE → GROUP BY → HAVING → ORDER BY → LIMIT</text>
  <g font-size="12" font-weight="700" text-anchor="middle">
    <rect x="14" y="42" width="110" height="42" rx="8" fill="var(--accent)"/><text x="69" y="67" fill="#fff">1. FROM/JOIN</text>
    <line x1="126" y1="63" x2="146" y2="63" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr12)"/>
    <rect x="150" y="42" width="90" height="42" rx="8" fill="var(--accent)"/><text x="195" y="67" fill="#fff">2. WHERE</text>
    <line x1="242" y1="63" x2="262" y2="63" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr12)"/>
    <rect x="266" y="42" width="102" height="42" rx="8" fill="var(--accent)"/><text x="317" y="67" fill="#fff">3. GROUP BY</text>
    <line x1="370" y1="63" x2="390" y2="63" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr12)"/>
    <rect x="394" y="42" width="94" height="42" rx="8" fill="var(--accent)"/><text x="441" y="67" fill="#fff">4. HAVING</text>
    <line x1="490" y1="63" x2="510" y2="63" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr12)"/>
    <rect x="514" y="42" width="102" height="42" rx="8" fill="var(--success)"/><text x="565" y="67" fill="#fff">5. SELECT</text>
    <line x1="618" y1="63" x2="638" y2="63" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr12)"/>
    <rect x="642" y="42" width="104" height="42" rx="8" fill="var(--surface)" stroke="var(--accent)" stroke-width="1.6"/><text x="694" y="60" font-size="11" fill="var(--text)">6. DISTINCT</text><text x="694" y="75" font-size="11" fill="var(--accent-strong)">7. ORDER 8. LIMIT</text>
  </g>
  <text x="69" y="108" text-anchor="middle" font-size="11" fill="var(--text-muted)">先找表拼接</text>
  <text x="195" y="108" text-anchor="middle" font-size="11" fill="var(--text-muted)">过滤原始行</text>
  <text x="317" y="108" text-anchor="middle" font-size="11" fill="var(--text-muted)">按组折叠</text>
  <text x="441" y="108" text-anchor="middle" font-size="11" fill="var(--text-muted)">过滤分组汇总</text>
  <text x="565" y="108" text-anchor="middle" font-size="11" fill="var(--text-muted)">此时才起别名！</text>
  <text x="694" y="108" text-anchor="middle" font-size="11" fill="var(--text-muted)">可用别名排序</text>
  <rect x="14" y="124" width="732" height="22" rx="5" fill="var(--accent-soft)"/>
  <text x="380" y="139" text-anchor="middle" font-size="11.5" fill="var(--accent-strong)">提示：窗口函数也在第 5 步 SELECT 阶段执行，所以不能直接写在 WHERE 里，需外包一层 CTE 再筛！</text>
</svg></div>""",
    "14": """<div class="diagram-box"><div class="diagram-title">🖼️ 图解：4 种最常见 JOIN 韦恩图（蓝色为最终保留的结果）</div>
<svg viewBox="0 0 760 175" role="img" aria-label="JOIN韦恩图">
  <g transform="translate(0,0)">
    <defs><clipPath id="clipL"><circle cx="72" cy="78" r="40"/></clipPath></defs>
    <circle cx="72" cy="78" r="40" fill="var(--surface)" stroke="var(--text-muted)" stroke-width="1.6"/>
    <circle cx="116" cy="78" r="40" fill="var(--surface)" stroke="var(--text-muted)" stroke-width="1.6"/>
    <circle cx="116" cy="78" r="40" fill="var(--accent)" opacity="0.82" clip-path="url(#clipL)"/>
    <text x="62" y="82" font-size="12" font-weight="700" fill="var(--text-muted)">A</text>
    <text x="122" y="82" font-size="12" font-weight="700" fill="var(--text-muted)">B</text>
    <text x="94" y="142" text-anchor="middle" font-size="13" font-weight="700" fill="var(--accent-strong)">INNER JOIN</text>
    <text x="94" y="160" text-anchor="middle" font-size="11" fill="var(--text-muted)">只留两边都对得上的</text>
  </g>
  <g transform="translate(190,0)">
    <circle cx="116" cy="78" r="40" fill="var(--surface)" stroke="var(--text-muted)" stroke-width="1.6"/>
    <circle cx="72" cy="78" r="40" fill="var(--accent)" opacity="0.82" stroke="var(--accent)" stroke-width="1.6"/>
    <text x="62" y="82" font-size="12" font-weight="700" fill="#fff">A</text>
    <text x="122" y="82" font-size="12" font-weight="700" fill="var(--text-muted)">B</text>
    <text x="94" y="142" text-anchor="middle" font-size="13" font-weight="700" fill="var(--accent-strong)">LEFT JOIN（最常用）</text>
    <text x="94" y="160" text-anchor="middle" font-size="11" fill="var(--text-muted)">全留 A，B 缺则填 NULL</text>
  </g>
  <g transform="translate(380,0)">
    <circle cx="72" cy="78" r="40" fill="var(--surface)" stroke="var(--text-muted)" stroke-width="1.6"/>
    <circle cx="116" cy="78" r="40" fill="var(--accent)" opacity="0.82" stroke="var(--accent)" stroke-width="1.6"/>
    <text x="62" y="82" font-size="12" font-weight="700" fill="var(--text-muted)">A</text>
    <text x="122" y="82" font-size="12" font-weight="700" fill="#fff">B</text>
    <text x="94" y="142" text-anchor="middle" font-size="13" font-weight="700" fill="var(--accent-strong)">RIGHT JOIN</text>
    <text x="94" y="160" text-anchor="middle" font-size="11" fill="var(--text-muted)">全留 B，A 缺则填 NULL</text>
  </g>
  <g transform="translate(570,0)">
    <circle cx="72" cy="78" r="40" fill="var(--accent)" opacity="0.82" stroke="var(--accent)" stroke-width="1.6"/>
    <circle cx="116" cy="78" r="40" fill="var(--accent)" opacity="0.82" stroke="var(--accent)" stroke-width="1.6"/>
    <text x="62" y="82" font-size="12" font-weight="700" fill="#fff">A</text>
    <text x="122" y="82" font-size="12" font-weight="700" fill="#fff">B</text>
    <text x="94" y="142" text-anchor="middle" font-size="13" font-weight="700" fill="var(--accent-strong)">FULL OUTER JOIN</text>
    <text x="94" y="160" text-anchor="middle" font-size="11" fill="var(--text-muted)">两边全留，缺则填 NULL</text>
  </g>
</svg></div>""",
    "25": """<div class="diagram-box"><div class="diagram-title">🖼️ 图解：MVCC 多版本原理与 VACUUM 扫地流程</div>
<svg viewBox="0 0 760 190" role="img" aria-label="MVCC与VACUUM原理图">
  <defs><marker id="arr25" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="var(--accent)"/></marker></defs>
  <rect x="16" y="20" width="215" height="92" rx="9" fill="var(--surface)" stroke="var(--border)" stroke-width="1.6"/>
  <text x="123" y="42" text-anchor="middle" font-size="12.5" font-weight="700" fill="var(--text)">版本 v1（旧行 · 死元组）</text>
  <text x="123" y="64" text-anchor="middle" font-size="11.5" fill="var(--text-muted)">price = 59 ｜ ctid = (0,1)</text>
  <text x="123" y="84" text-anchor="middle" font-size="11.5" fill="var(--text-muted)">xmin = 100 ｜ xmax = 105</text>
  <text x="123" y="102" text-anchor="middle" font-size="10.8" fill="var(--warn-border)">← 旧快照读事务仍在看它</text>

  <line x1="234" y1="66" x2="274" y2="66" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr25)"/>
  <text x="254" y="55" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--accent)">UPDATE</text>

  <rect x="278" y="20" width="215" height="92" rx="9" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.8"/>
  <text x="385" y="42" text-anchor="middle" font-size="12.5" font-weight="700" fill="var(--accent-strong)">版本 v2（新行 · 活元组）</text>
  <text x="385" y="64" text-anchor="middle" font-size="11.5" fill="var(--text)">price = 60 ｜ ctid = (0,2)</text>
  <text x="385" y="84" text-anchor="middle" font-size="11.5" fill="var(--text)">xmin = 105 ｜ xmax = 0</text>
  <text x="385" y="102" text-anchor="middle" font-size="10.8" fill="var(--success)">← 新事务读取这一版（不冲突！）</text>

  <line x1="496" y1="66" x2="536" y2="66" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr25)"/>
  <text x="516" y="55" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--accent)">VACUUM</text>

  <rect x="540" y="20" width="204" height="92" rx="9" fill="var(--surface)" stroke="var(--success)" stroke-width="1.6"/>
  <text x="642" y="42" text-anchor="middle" font-size="12.5" font-weight="700" fill="var(--success)">AUTOVACUUM 清理</text>
  <text x="642" y="66" text-anchor="middle" font-size="11.2" fill="var(--text)">等旧事务结束后</text>
  <text x="642" y="84" text-anchor="middle" font-size="11.2" fill="var(--text)">把 v1 坑位标为“可覆盖复用”</text>
  <text x="642" y="102" text-anchor="middle" font-size="10.5" fill="var(--text-muted)">(不锁表，不缩文件给 OS)</text>

  <rect x="16" y="130" width="728" height="44" rx="8" fill="var(--surface)" stroke="var(--border)" stroke-dasharray="4,3"/>
  <text x="380" y="149" text-anchor="middle" font-size="12" font-weight="700" fill="var(--accent-strong)">核心结论：修改 = 标记旧行作废 + 追加新行</text>
  <text x="380" y="166" text-anchor="middle" font-size="11.2" fill="var(--text-muted)">这就是为什么“读不挡写、写不挡读”，也是“删了 90% 数据硬盘却没变小（表膨胀）”的根本原因！</text>
</svg></div>""",
    "26": """<div class="diagram-box"><div class="diagram-title">🖼️ 图解：B-Tree 索引为什么从 100 万行里找 1 条只要几步？</div>
<svg viewBox="0 0 760 205" role="img" aria-label="B-Tree索引查找示意图">
  <defs><marker id="arr26" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 z" fill="var(--accent)"/></marker></defs>
  <rect x="275" y="12" width="210" height="36" rx="8" fill="var(--accent)"/>
  <text x="380" y="34" text-anchor="middle" font-size="12.5" font-weight="700" fill="#fff">根节点： [ 100  |  500  |  900 ]</text>

  <line x1="330" y1="48" x2="150" y2="76" stroke="var(--text-muted)" stroke-width="1.3"/>
  <line x1="380" y1="48" x2="380" y2="76" stroke="var(--accent)" stroke-width="2.2" marker-end="url(#arr26)"/>
  <line x1="430" y1="48" x2="610" y2="76" stroke="var(--text-muted)" stroke-width="1.3"/>

  <rect x="55" y="80" width="190" height="34" rx="7" fill="var(--surface)" stroke="var(--border)" stroke-width="1.4"/>
  <text x="150" y="101" text-anchor="middle" font-size="11.5" fill="var(--text-muted)">&lt; 100（直接跳过）</text>

  <rect x="275" y="80" width="210" height="34" rx="7" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.8"/>
  <text x="380" y="101" text-anchor="middle" font-size="12" font-weight="700" fill="var(--accent-strong)">100 ~ 500（命中！如找 320）</text>

  <rect x="515" y="80" width="190" height="34" rx="7" fill="var(--surface)" stroke="var(--border)" stroke-width="1.4"/>
  <text x="610" y="101" text-anchor="middle" font-size="11.5" fill="var(--text-muted)">&gt; 500（直接跳过）</text>

  <line x1="380" y1="114" x2="380" y2="140" stroke="var(--accent)" stroke-width="2.2" marker-end="url(#arr26)"/>

  <rect x="215" y="144" width="330" height="44" rx="8" fill="var(--surface)" stroke="var(--success)" stroke-width="1.8"/>
  <text x="380" y="164" text-anchor="middle" font-size="12.2" font-weight="700" fill="var(--success)">叶子节点：[ 310 | 320 → 堆表第4页第7行 | 335 ]</text>
  <text x="380" y="180" text-anchor="middle" font-size="10.8" fill="var(--text-muted)">只需 3 次跳转直达物理位置（O(log n)），不用一页页翻完 100 万行！</text>
</svg></div>""",
    "67": """<div class="diagram-box"><div class="diagram-title">🖼️ 图解：数据仓库经典 4 层流水线（从脏业务数据 → 老板看板）</div>
<svg viewBox="0 0 760 155" role="img" aria-label="数仓四层架构图">
  <defs><marker id="arr67" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="var(--accent)"/></marker></defs>
  <rect x="12" y="30" width="120" height="74" rx="9" fill="var(--surface)" stroke="var(--text-muted)" stroke-width="1.5"/>
  <text x="72" y="58" text-anchor="middle" font-size="12.5" font-weight="700" fill="var(--text)">业务库</text>
  <text x="72" y="76" text-anchor="middle" font-size="10.8" fill="var(--text-muted)">PostgreSQL</text>
  <text x="72" y="92" text-anchor="middle" font-size="10.5" fill="var(--text-muted)">(含测试/脏数据)</text>
  <line x1="134" y1="67" x2="154" y2="67" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr67)"/>

  <rect x="158" y="30" width="125" height="74" rx="9" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="220" y="58" text-anchor="middle" font-size="13" font-weight="700" fill="var(--accent-strong)">ODS 原始层</text>
  <text x="220" y="77" text-anchor="middle" font-size="10.8" fill="var(--text)">原封不动抄底稿</text>
  <text x="220" y="93" text-anchor="middle" font-size="10.5" fill="var(--text-muted)">便于出事重算</text>
  <line x1="285" y1="67" x2="305" y2="67" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr67)"/>

  <rect x="309" y="30" width="125" height="74" rx="9" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="371" y="58" text-anchor="middle" font-size="13" font-weight="700" fill="var(--accent-strong)">DWD 明细层</text>
  <text x="371" y="77" text-anchor="middle" font-size="10.8" fill="var(--text)">去重/去测试/补空</text>
  <text x="371" y="93" text-anchor="middle" font-size="10.5" fill="var(--text-muted)">统一北京时间口径</text>
  <line x1="436" y1="67" x2="456" y2="67" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr67)"/>

  <rect x="460" y="30" width="125" height="74" rx="9" fill="var(--accent)" />
  <text x="522" y="58" text-anchor="middle" font-size="13" font-weight="700" fill="#fff">DWS 汇总层</text>
  <text x="522" y="77" text-anchor="middle" font-size="10.8" fill="#e6eeff">按天/用户/商品</text>
  <text x="522" y="93" text-anchor="middle" font-size="10.5" fill="#e6eeff">预聚合宽表</text>
  <line x1="587" y1="67" x2="607" y2="67" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr67)"/>

  <rect x="611" y="30" width="136" height="74" rx="9" fill="var(--success)" />
  <text x="679" y="58" text-anchor="middle" font-size="13" font-weight="700" fill="#fff">ADS 应用层</text>
  <text x="679" y="77" text-anchor="middle" font-size="10.8" fill="#e7ffef">直接喂 Metabase</text>
  <text x="679" y="93" text-anchor="middle" font-size="10.5" fill="#e7ffef">看板与经营日报</text>

  <text x="380" y="132" text-anchor="middle" font-size="11.5" fill="var(--text-muted)">核心理念：别在业务库直接跑大报表；每一层口径统一、可复用、查得出问题出在哪一步！</text>
</svg></div>""",
}


def main():
    part_files = sorted(PARTS_DIR.glob("part*.md"))
    if not part_files:
        raise SystemExit("No part*.md files found!")
    raw_md = "\n\n".join(p.read_text(encoding="utf-8").strip() for p in part_files) + "\n"
    OUT_MD.write_text(convert_spoilers_for_md(raw_md), encoding="utf-8")

    intro_html, stages, lessons, appendices, lesson_answers = parse_course(raw_md)
    nums = [l["num"] for l in lessons]
    expected = list(range(1, 71))
    assert nums == expected, f"Expected lessons 1..70, got {len(nums)} items"
    ans_nums = sorted(int(k) for k in lesson_answers.keys())
    assert ans_nums == expected, f"Expected answers 1..70, missing={set(expected)-set(ans_nums)}"

    payload = {
        "introHtml": intro_html,
        "stages": stages,
        "lessons": lessons,
        "appendices": appendices,
        "lessonAnswers": lesson_answers,
        "diagrams": DIAGRAMS,
    }
    json_str = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    final_html = HTML_TEMPLATE.replace("__COURSE_DATA__", json_str)
    OUT_HTML.write_text(final_html, encoding="utf-8")

    print(f"OK! Merged {len(part_files)} parts -> {OUT_MD.name} ({OUT_MD.stat().st_size:,} bytes)")
    print(f"OK! Built {OUT_HTML.name} ({OUT_HTML.stat().st_size:,} bytes)")
    print(f"Stages: {len(stages)}, Lessons: {len(lessons)}, LessonAnswers: {len(lesson_answers)} (1..70 verified), Appendices: {len(appendices)}")


if __name__ == "__main__":
    main()
