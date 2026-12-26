#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Build script: merges modular markdown chapters into ONE complete .md document
and compiles it into ONE standalone, offline, responsive, interactive .html book.
Uses Python standard library only.
"""
from __future__ import annotations

import html
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Tuple

BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "src"

PART_FILES = [
    "00_intro.md",
    "01_stages_1_2.md",
    "02_stages_3_4.md",
    "03_stages_5_6_part1.md",
    "04_stages_6_7.md",
    "05_stages_8_9.md",
    "06_stages_10_11_part1.md",
    "07_stages_11_12.md",
    "99_appendix.md",
]

OUTPUT_MD = BASE_DIR / "零基础到云原生运维与Docker全能实战教程.md"
OUTPUT_HTML = BASE_DIR / "零基础到云原生运维与Docker全能实战教程.html"

LESSON_RE = re.compile(r"^###\s+第\s*(\d+)\s*课[：:]\s*(.+?)\s*$")
STAGE_RE = re.compile(r"^##\s+(阶段[一二三四五六七八九十百]+)[：:]\s*(.+?)\s*$")
H2_RE = re.compile(r"^##\s+(.+?)\s*$")
META_RE = re.compile(
    r"^>\s*\*\*标签\*\*[：:]\s*([^|｜]+?)\s*[|｜]\s*\*\*里程碑\*\*[：:]\s*(.+?)\s*$"
)
FENCE_RE = re.compile(r"^(`{3,})\s*([^\s`]*)\s*$")
TABLE_SEP_RE = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?\s*$")


@dataclass
class LessonInfo:
    num: int
    title: str
    stage_idx: int
    stage_label: str
    tag: str
    milestones: List[str]
    char_count: int = 0


@dataclass
class StageInfo:
    idx: int
    label: str
    title: str
    anchor: str
    lessons: List[LessonInfo] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Inline Markdown renderer (zero external deps, safe escaping)
# ---------------------------------------------------------------------------
def render_inline(text: str) -> str:
    tokens: List[str] = []

    def stash(raw_html: str) -> str:
        idx = len(tokens)
        tokens.append(raw_html)
        return f"\x00T{idx}\x00"

    # Protect inline code first
    def repl_code(m: re.Match) -> str:
        return stash(f"<code>{html.escape(m.group(1))}</code>")

    text = re.sub(r"`([^`]+)`", repl_code, text)

    # Protect explicit <br> or <br/>
    text = re.sub(r"<br\s*/?>", lambda _: stash("<br>"), text, flags=re.I)

    # Escape remaining HTML
    text = html.escape(text, quote=False)

    # Links [label](url)
    def repl_link(m: re.Match) -> str:
        label = m.group(1)
        url = m.group(2).strip()
        if re.match(r"^(https?://|#|mailto:)", url, re.I):
            safe_url = html.escape(url, quote=True)
            ext = ' target="_blank" rel="noopener noreferrer"' if url.startswith(("http://", "https://")) else ""
            return stash(f'<a href="{safe_url}"{ext}>{label}</a>')
        return m.group(0)

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, text)

    # Bold+Italic, Bold, Italic, Strikethrough
    text = re.sub(r"\*\*\*([^*]+?)\*\*\*", r"<strong><em>\1</em></strong>", text)
    text = re.sub(r"\*\*([^*]+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*(?!\s)([^*\n]+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", text)
    text = re.sub(r"~~([^~]+?)~~", r"<del>\1</del>", text)

    # Restore tokens (handle nested tokens cleanly)
    for _ in range(3):
        if "\x00T" not in text:
            break
        text = re.sub(r"\x00T(\d+)\x00", lambda m: tokens[int(m.group(1))], text)
    return text


def split_table_row(line: str) -> List[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith(r"\|"):
        s = s[:-1]
    cells: List[str] = []
    buf: List[str] = []
    i = 0
    while i < len(s):
        if s[i] == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            buf.append("|")
            i += 2
        elif s[i] == "|":
            cells.append("".join(buf).strip())
            buf = []
            i += 1
        else:
            buf.append(s[i])
            i += 1
    cells.append("".join(buf).strip())
    return cells


def parse_alignments(sep_line: str) -> List[str]:
    aligns = []
    for cell in split_table_row(sep_line):
        c = cell.strip()
        if c.startswith(":") and c.endswith(":"):
            aligns.append("center")
        elif c.endswith(":"):
            aligns.append("right")
        else:
            aligns.append("left")
    return aligns


def render_code_block(code: str, lang: str) -> str:
    safe_lang = re.sub(r"[^a-zA-Z0-9_+#.-]", "", lang or "text").lower() or "text"
    display_lang = safe_lang.upper() if safe_lang in ("sql", "yaml", "yml", "json", "hcl", "html", "css", "ini", "sh") else safe_lang
    escaped = html.escape(code)
    return (
        f'<div class="code-block" data-lang="{safe_lang}">'
        f'<div class="code-header">'
        f'<span class="code-lang">{html.escape(display_lang)}</span>'
        f'<button type="button" class="copy-btn" onclick="copyCode(this)" aria-label="复制代码">复制</button>'
        f'</div>'
        f'<pre><code class="lang-{safe_lang}">{escaped}</code></pre>'
        f'</div>'
    )


def render_blocks(md_text: str) -> str:
    """Render a chunk of Markdown (without top-level stage/lesson routing) to HTML."""
    lines = md_text.splitlines()
    out: List[str] = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code block
        fm = FENCE_RE.match(stripped)
        if fm:
            fence_char_len = len(fm.group(1))
            lang = fm.group(2)
            code_lines: List[str] = []
            i += 1
            close_re = re.compile(r"^`{" + str(fence_char_len) + r",}\s*$")
            while i < n and not close_re.match(lines[i].strip()):
                code_lines.append(lines[i])
                i += 1
            if i < n:
                i += 1  # consume closing fence
            out.append(render_code_block("\n".join(code_lines), lang))
            continue

        # <details> block (supports both single-line and multi-line + nested markdown inside)
        if stripped.lower().startswith("<details"):
            buf: List[str] = [line]
            depth = len(re.findall(r"<details\b", line, re.I)) - len(re.findall(r"</details\s*>", line, re.I))
            i += 1
            while i < n and depth > 0:
                cur = lines[i]
                depth += len(re.findall(r"<details\b", cur, re.I)) - len(re.findall(r"</details\s*>", cur, re.I))
                buf.append(cur)
                i += 1
            raw = "\n".join(buf)
            sm = re.search(r"<summary[^>]*>(.*?)</summary>", raw, re.S | re.I)
            summary_html = render_inline(sm.group(1).strip()) if sm else "点击查看参考答案"
            if sm:
                inner_md = raw[sm.end():]
            else:
                inner_md = re.sub(r"^<details[^>]*>", "", raw, flags=re.I)
            inner_md = re.sub(r"</details>\s*$", "", inner_md.strip(), flags=re.I)
            inner_html = render_blocks(inner_md)
            out.append(
                f'<details class="answer-box">'
                f'<summary>{summary_html}</summary>'
                f'<div class="answer-body">{inner_html}</div>'
                f'</details>'
            )
            continue

        # Horizontal rule
        if re.match(r"^(-{3,}|\*{3,}|_{3,})\s*$", stripped):
            out.append("<hr>")
            i += 1
            continue

        # Headings (h4, h5, h6, or fallback h2/h3 inside appendix/intro)
        hm = re.match(r"^(#{1,6})\s+(.+?)\s*$", stripped)
        if hm:
            level = len(hm.group(1))
            text = hm.group(2)
            out.append(f"<h{level}>{render_inline(text)}</h{level}>")
            i += 1
            continue

        # Blockquote (supports nested lists/lines)
        if stripped.startswith(">"):
            q_lines: List[str] = []
            while i < n and (lines[i].strip().startswith(">") or (lines[i].strip() == "" and i + 1 < n and lines[i + 1].strip().startswith(">"))):
                l_s = lines[i].strip()
                if l_s.startswith(">"):
                    q_lines.append(re.sub(r"^>\s?", "", l_s))
                else:
                    q_lines.append("")
                i += 1
            q_raw = "\n".join(q_lines)
            q_cls = "callout"
            if any(k in q_raw for k in ("危险", "严禁", "红线", "警告", "血泪", "绝对不能", "防扣费", "防误删")):
                q_cls = "callout callout-warn"
            elif any(k in q_raw for k in ("提示", "建议", "小技巧", "口诀", "阶段目标")):
                q_cls = "callout callout-tip"
            out.append(f'<blockquote class="{q_cls}">{render_blocks(q_raw)}</blockquote>')
            continue

        # Table
        if "|" in stripped and i + 1 < n and TABLE_SEP_RE.match(lines[i + 1]):
            headers = split_table_row(lines[i])
            aligns = parse_alignments(lines[i + 1])
            i += 2
            rows: List[List[str]] = []
            while i < n and "|" in lines[i].strip() and lines[i].strip():
                rows.append(split_table_row(lines[i]))
                i += 1
            thead = "".join(
                f'<th style="text-align:{aligns[idx] if idx < len(aligns) else "left"}">{render_inline(h)}</th>'
                for idx, h in enumerate(headers)
            )
            tbody_rows = []
            for r in rows:
                tds = []
                for idx in range(len(headers)):
                    val = r[idx] if idx < len(r) else ""
                    al = aligns[idx] if idx < len(aligns) else "left"
                    tds.append(f'<td style="text-align:{al}">{render_inline(val)}</td>')
                tbody_rows.append(f"<tr>{''.join(tds)}</tr>")
            out.append(
                f'<div class="table-wrap"><table><thead><tr>{thead}</tr></thead>'
                f'<tbody>{"".join(tbody_rows)}</tbody></table></div>'
            )
            continue

        # Unordered or Ordered list (supports 1 level of indented nested lists or simple continuation)
        ul_m = re.match(r"^(\s*)[-*+]\s+(.*)$", line)
        ol_m = re.match(r"^(\s*)\d+[.)]\s+(.*)$", line)
        if ul_m or ol_m:
            list_html, i = parse_list(lines, i)
            out.append(list_html)
            continue

        # Paragraph
        p_lines: List[str] = [stripped]
        i += 1
        while i < n:
            nxt = lines[i]
            ns = nxt.strip()
            if (
                not ns
                or FENCE_RE.match(ns)
                or ns.lower().startswith("<details")
                or re.match(r"^(-{3,}|\*{3,}|_{3,})\s*$", ns)
                or re.match(r"^#{1,6}\s+", ns)
                or ns.startswith(">")
                or re.match(r"^\s*[-*+]\s+", nxt)
                or re.match(r"^\s*\d+[.)]\s+", nxt)
                or ("|" in ns and i + 1 < n and TABLE_SEP_RE.match(lines[i + 1]))
            ):
                break
            p_lines.append(ns)
            i += 1
        joined = "<br>".join(render_inline(pl) for pl in p_lines) if len(p_lines) > 1 and all(len(x) < 42 for x in p_lines) else " ".join(render_inline(pl) for pl in p_lines)
        out.append(f"<p>{joined}</p>")

    return "\n".join(out)


def parse_list(lines: List[str], start: int) -> Tuple[str, int]:
    n = len(lines)
    first_ul = re.match(r"^(\s*)[-*+]\s+(.*)$", lines[start])
    first_ol = re.match(r"^(\s*)\d+[.)]\s+(.*)$", lines[start])
    base_indent = len((first_ul or first_ol).group(1))
    is_ordered = first_ol is not None
    tag = "ol" if is_ordered else "ul"
    items: List[str] = []
    i = start

    while i < n:
        cur = lines[i]
        if not cur.strip():
            # peek ahead: continue list only if next non-empty line is same-indent item
            j = i + 1
            while j < n and not lines[j].strip():
                j += 1
            if j < n:
                jm = re.match(r"^(\s*)(?:[-*+]|\d+[.)])\s+", lines[j])
                if jm and len(jm.group(1)) == base_indent:
                    i = j
                    continue
            break

        m = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$", cur)
        if not m:
            break
        ind = len(m.group(1))
        if ind < base_indent:
            break
        if ind > base_indent:
            # unexpected orphan indent; attach to previous item
            sub_html, i = parse_list(lines, i)
            if items:
                items[-1] = items[-1] + "\n" + sub_html
            continue

        item_is_ol = m.group(2)[0].isdigit()
        if item_is_ol != is_ordered:
            break

        content = m.group(3)
        # Task checkbox support
        cb_m = re.match(r"^\[([ xX])\]\s+(.*)$", content)
        if cb_m:
            checked = " checked" if cb_m.group(1).lower() == "x" else ""
            item_html = f'<label class="inline-check"><input type="checkbox"{checked} disabled> {render_inline(cb_m.group(2))}</label>'
        else:
            item_html = render_inline(content)

        i += 1
        # Collect continuation lines or nested lists / fenced code blocks belonging to this item
        extra_blocks: List[str] = []
        while i < n:
            nxt = lines[i]
            ns = nxt.strip()
            if not ns:
                break
            fm = FENCE_RE.match(ns)
            nxt_ind = len(nxt) - len(nxt.lstrip(" "))
            if fm and nxt_ind > base_indent:
                f_len = len(fm.group(1))
                f_lang = fm.group(2)
                c_lines: List[str] = []
                i += 1
                c_re = re.compile(r"^`{" + str(f_len) + r",}\s*$")
                while i < n and not c_re.match(lines[i].strip()):
                    c_lines.append(lines[i][min(nxt_ind, len(lines[i]) - len(lines[i].lstrip(" "))):] if lines[i].startswith(" " * nxt_ind) else lines[i])
                    i += 1
                if i < n:
                    i += 1
                extra_blocks.append(render_code_block("\n".join(c_lines), f_lang))
                continue
            sub_m = re.match(r"^(\s*)(?:[-*+]|\d+[.)])\s+", nxt)
            if sub_m and len(sub_m.group(1)) > base_indent:
                sub_html, i = parse_list(lines, i)
                extra_blocks.append(sub_html)
                continue
            if sub_m and len(sub_m.group(1)) <= base_indent:
                break
            if re.match(r"^#{1,6}\s+", ns) or ns.startswith(">") or ns.lower().startswith("<details"):
                break
            if nxt_ind > base_indent:
                item_html += " " + render_inline(ns)
                i += 1
                continue
            break

        if extra_blocks:
            item_html += "\n" + "\n".join(extra_blocks)
        items.append(item_html)

    inner = "".join(f"<li>{it}</li>" for it in items)
    return f"<{tag}>{inner}</{tag}>", i


# ---------------------------------------------------------------------------
# Parse whole merged markdown into structured sections / stages / lessons
# ---------------------------------------------------------------------------
def tag_slug(tag: str) -> str:
    if "刚需" in tag or "必补" in tag:
        return "must"
    if "选修" in tag or "加分" in tag:
        return "bonus"
    return "core"


def build_svg_roadmap() -> str:
    return """
<div class="roadmap-wrap" aria-label="课程学习路线图">
  <svg viewBox="0 0 980 210" width="100%" height="auto" xmlns="http://www.w3.org/2000/svg" role="img">
    <defs>
      <linearGradient id="g1" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#3b82f6"/><stop offset="100%" stop-color="#2563eb"/></linearGradient>
      <linearGradient id="g2" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#0ea5e9"/><stop offset="100%" stop-color="#0284c7"/></linearGradient>
      <linearGradient id="g3" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#6366f1"/><stop offset="100%" stop-color="#4f46e5"/></linearGradient>
      <linearGradient id="g4" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#10b981"/><stop offset="100%" stop-color="#059669"/></linearGradient>
      <linearGradient id="g5" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#f59e0b"/><stop offset="100%" stop-color="#d97706"/></linearGradient>
      <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#64748b"/>
      </marker>
    </defs>
    <rect x="10" y="26" width="166" height="92" rx="14" fill="url(#g1)"/>
    <text x="93" y="54" text-anchor="middle" fill="#dbeafe" font-size="11" font-weight="700">阶段 1～3 · 第1～22课</text>
    <text x="93" y="77" text-anchor="middle" fill="#ffffff" font-size="14" font-weight="700">地基与脚本</text>
    <text x="93" y="99" text-anchor="middle" fill="#eff6ff" font-size="11">Linux·网络·Nginx·Git·Python</text>

    <line x1="176" y1="72" x2="205" y2="72" stroke="#64748b" stroke-width="2.5" marker-end="url(#arr)"/>

    <rect x="208" y="26" width="166" height="92" rx="14" fill="url(#g2)"/>
    <text x="291" y="54" text-anchor="middle" fill="#e0f2fe" font-size="11" font-weight="700">阶段 4～5 · 第23～31课</text>
    <text x="291" y="77" text-anchor="middle" fill="#ffffff" font-size="14" font-weight="700">体检与数据库</text>
    <text x="291" y="99" text-anchor="middle" fill="#f0f9ff" font-size="11">排障·防黑·MySQL·Redis</text>

    <line x1="374" y1="72" x2="403" y2="72" stroke="#64748b" stroke-width="2.5" marker-end="url(#arr)"/>

    <rect x="406" y="26" width="166" height="92" rx="14" fill="url(#g3)"/>
    <text x="489" y="54" text-anchor="middle" fill="#e0e7ff" font-size="11" font-weight="700">阶段 6～8 · 第32～53课</text>
    <text x="489" y="77" text-anchor="middle" fill="#ffffff" font-size="14" font-weight="700">Docker 精通</text>
    <text x="489" y="99" text-anchor="middle" fill="#eef2ff" font-size="11">打包·Compose·原理·安全</text>

    <line x1="572" y1="72" x2="601" y2="72" stroke="#64748b" stroke-width="2.5" marker-end="url(#arr)"/>

    <rect x="604" y="26" width="166" height="92" rx="14" fill="url(#g4)"/>
    <text x="687" y="54" text-anchor="middle" fill="#d1fae5" font-size="11" font-weight="700">阶段 9～10 · 第54～62课</text>
    <text x="687" y="77" text-anchor="middle" fill="#ffffff" font-size="14" font-weight="700">云平台与CI/CD</text>
    <text x="687" y="99" text-anchor="middle" fill="#ecfdf5" font-size="11">云·Ansible·Terraform·流水线</text>

    <line x1="770" y1="72" x2="799" y2="72" stroke="#64748b" stroke-width="2.5" marker-end="url(#arr)"/>

    <rect x="802" y="26" width="168" height="92" rx="14" fill="url(#g5)"/>
    <text x="886" y="54" text-anchor="middle" fill="#fef3c7" font-size="11" font-weight="700">阶段 11～12 · 第63～85课</text>
    <text x="886" y="77" text-anchor="middle" fill="#ffffff" font-size="14" font-weight="700">K8s 与就业</text>
    <text x="886" y="99" text-anchor="middle" fill="#fffbeb" font-size="11">编排·监控·AI·项目·面试</text>

    <line x1="93" y1="126" x2="93" y2="152" stroke="#94a3b8" stroke-dasharray="4 3"/>
    <line x1="489" y1="126" x2="489" y2="152" stroke="#94a3b8" stroke-dasharray="4 3"/>
    <line x1="886" y1="126" x2="886" y2="152" stroke="#94a3b8" stroke-dasharray="4 3"/>

    <rect x="20" y="152" width="170" height="36" rx="18" fill="#eff6ff" stroke="#3b82f6" stroke-width="1.5"/>
    <text x="105" y="175" text-anchor="middle" fill="#1d4ed8" font-size="11.5" font-weight="700">M1 入门出师 (约 2-3 个月)</text>

    <rect x="380" y="152" width="218" height="36" rx="18" fill="#ecfdf5" stroke="#10b981" stroke-width="1.5"/>
    <text x="489" y="175" text-anchor="middle" fill="#047857" font-size="11.5" font-weight="700">M2 初级运维可上岗 (约 4-6 个月)</text>

    <rect x="752" y="152" width="218" height="36" rx="18" fill="#fffbeb" stroke="#f59e0b" stroke-width="1.5"/>
    <text x="861" y="175" text-anchor="middle" fill="#b45309" font-size="11.5" font-weight="700">M3 云原生 DevOps (约 8-12 个月)</text>
  </svg>
</div>
"""


def parse_document(merged_md: str):
    lines = merged_md.splitlines()
    n = len(lines)
    i = 0

    intro_lines: List[str] = []
    appendix_lines: List[str] = []
    stages: List[StageInfo] = []
    lessons_map: dict[int, LessonInfo] = {}

    content_chunks: List[str] = []
    in_fence = False
    current_stage: Optional[StageInfo] = None
    in_appendix = False

    def flush_plain(buf: List[str], cls: str = "doc-section") -> None:
        raw = "\n".join(buf).strip()
        if raw:
            content_chunks.append(f'<section class="{cls}">{render_blocks(raw)}</section>')

    # Split into intro, stages/lessons, appendix respecting code fences
    raw_items = []  # tuples of ('intro'|'stage'|'stage_goal'|'lesson'|'appendix', payload)
    cur_type = "intro"
    cur_meta = None
    cur_buf: List[str] = []

    def push_current():
        nonlocal cur_buf
        if cur_type == "intro":
            intro_lines.extend(cur_buf)
        elif cur_type == "appendix":
            appendix_lines.extend(cur_buf)
        else:
            raw_items.append((cur_type, cur_meta, "\n".join(cur_buf)))
        cur_buf = []

    while i < n:
        line = lines[i]
        stripped = line.strip()
        if FENCE_RE.match(stripped):
            in_fence = not in_fence
            cur_buf.append(line)
            i += 1
            continue

        if not in_fence:
            sm = STAGE_RE.match(stripped)
            if sm:
                push_current()
                s_idx = len(stages) + 1
                s_label = sm.group(1)
                s_title = sm.group(2)
                st = StageInfo(idx=s_idx, label=s_label, title=s_title, anchor=f"stage-{s_idx}")
                stages.append(st)
                current_stage = st
                in_appendix = False
                cur_type = "stage_intro"
                cur_meta = st
                i += 1
                continue

            if current_stage is not None and not in_appendix:
                lm = LESSON_RE.match(stripped)
                if lm:
                    push_current()
                    l_num = int(lm.group(1))
                    l_title = lm.group(2).strip()
                    cur_type = "lesson"
                    cur_meta = (current_stage, l_num, l_title)
                    i += 1
                    continue

            hm = H2_RE.match(stripped)
            if hm and current_stage is not None and hm.group(1).startswith("附录"):
                push_current()
                in_appendix = True
                cur_type = "appendix"
                cur_meta = None
                cur_buf.append(line)
                i += 1
                continue

        cur_buf.append(line)
        i += 1

    push_current()

    # Build HTML chunks
    intro_html = render_blocks("\n".join(intro_lines))
    appendix_html = render_blocks("\n".join(appendix_lines))

    for kind, meta, body in raw_items:
        if kind == "stage_intro":
            st: StageInfo = meta
            goal_html = render_blocks(body.strip()) if body.strip() else ""
            content_chunks.append(
                f'<section class="stage-banner" id="{st.anchor}" data-stage="{st.idx}">'
                f'<div class="stage-badge">第 {st.idx} 阶段</div>'
                f'<h2 class="stage-title">{html.escape(st.label)}：{html.escape(st.title)}</h2>'
                f'<div class="stage-goal">{goal_html}</div>'
                f'<div class="stage-progress-mini" data-stage-progress="{st.idx}">本阶段进度：0 / 0</div>'
                f'</section>'
            )
        elif kind == "lesson":
            st, l_num, l_title = meta
            tag = "必学"
            milestones = ["M3"]
            body_lines = body.splitlines()
            # Check first non-empty lines for metadata blockquote
            cleaned_lines: List[str] = []
            meta_found = False
            for bl in body_lines:
                if not meta_found and bl.strip():
                    mm = META_RE.match(bl.strip())
                    if mm:
                        tag = mm.group(1).strip()
                        milestones = [x.strip() for x in re.split(r"[,，、/\s]+", mm.group(2)) if x.strip()]
                        meta_found = True
                        continue
                    meta_found = True
                cleaned_lines.append(bl)
            clean_body = "\n".join(cleaned_lines).strip()
            info = LessonInfo(
                num=l_num,
                title=l_title,
                stage_idx=st.idx,
                stage_label=st.label,
                tag=tag,
                milestones=milestones,
                char_count=len(clean_body),
            )
            st.lessons.append(info)
            if l_num in lessons_map:
                raise ValueError(f"Duplicate lesson number detected: {l_num} ({l_title})")
            lessons_map[l_num] = info

            t_slug = tag_slug(tag)
            ms_str = ",".join(milestones)
            ms_badges = "".join(f'<span class="pill pill-ms pill-{html.escape(m.lower())}">{html.escape(m)}</span>' for m in milestones)
            prev_link = f'<a class="lesson-nav-btn" href="#lesson-{l_num - 1}">← 第 {l_num - 1} 课</a>' if l_num > 1 else '<span class="lesson-nav-btn disabled">已是第一课</span>'
            next_link = f'<a class="lesson-nav-btn" href="#lesson-{l_num + 1}">第 {l_num + 1} 课 →</a>' if l_num < 85 else '<a class="lesson-nav-btn" href="#appendix">前往速查卡 →</a>'

            plain_title = re.sub(r"`([^`]+)`", r"\1", l_title)
            lesson_html = render_blocks(clean_body)
            content_chunks.append(
                f'<article class="lesson-card" id="lesson-{l_num}" data-lesson="{l_num}" data-stage="{st.idx}" '
                f'data-tag="{t_slug}" data-milestones="{html.escape(ms_str)}" data-title="{html.escape(plain_title)}">'
                f'<header class="lesson-header">'
                f'<div class="lesson-title-wrap">'
                f'<div class="lesson-meta-row">'
                f'<span class="lesson-num">第 {l_num} 课</span>'
                f'<span class="pill pill-tag-{t_slug}">{html.escape(tag)}</span>'
                f'{ms_badges}'
                f'</div>'
                f'<h3 class="lesson-title">{render_inline(l_title)}</h3>'
                f'</div>'
                f'<label class="done-toggle" title="勾选标记已完成（自动保存在本机浏览器）">'
                f'<input type="checkbox" class="lesson-check" data-lesson="{l_num}">'
                f'<span class="done-box"></span>'
                f'<span class="done-text">学完</span>'
                f'</label>'
                f'</header>'
                f'<div class="lesson-body">{lesson_html}</div>'
                f'<footer class="lesson-footer">'
                f'{prev_link}'
                f'<a class="lesson-nav-btn subtle" href="#top">↑ 回到顶部</a>'
                f'{next_link}'
                f'</footer>'
                f'</article>'
            )

    # Validation
    expected = set(range(1, 86))
    actual = set(lessons_map.keys())
    missing = sorted(expected - actual)
    extra = sorted(actual - expected)
    if missing or extra:
        raise ValueError(f"Lesson numbering mismatch! Missing: {missing}, Extra: {extra}")

    short_lessons = [l for l in lessons_map.values() if l.char_count < 400]
    bad_markers = []
    for kw in ("TODO", "待补充", "此处省略", "略过"):
        if kw in merged_md:
            # skip legitimate mentions inside quotes/explanations only report
            cnt = merged_md.count(kw)
            bad_markers.append(f"{kw}({cnt})")

    # Build sidebar TOC HTML
    toc_parts = [
        '<a class="toc-quick" href="#intro">📘 教程说明与小词典</a>',
        '<a class="toc-quick" href="#roadmap">🗺️ 总路线图</a>',
    ]
    for st in stages:
        items_html = "".join(
            f'<a class="toc-lesson" href="#lesson-{l.num}" data-toc-lesson="{l.num}" data-tag="{tag_slug(l.tag)}" data-milestones="{html.escape(",".join(l.milestones))}">'
            f'<span class="toc-dot" data-dot="{l.num}"></span>'
            f'<span class="toc-num">{l.num:02d}</span>'
            f'<span class="toc-text">{html.escape(re.sub(r"`([^`]+)`", r"\1", l.title))}</span>'
            f'</a>'
            for l in st.lessons
        )
        toc_parts.append(
            f'<details class="toc-stage" open data-toc-stage="{st.idx}">'
            f'<summary>'
            f'<span class="toc-stage-name">{html.escape(st.label)}：{html.escape(st.title)}</span>'
            f'<span class="toc-stage-cnt" data-toc-cnt="{st.idx}">0/{len(st.lessons)}</span>'
            f'</summary>'
            f'<div class="toc-lessons">{items_html}</div>'
            f'</details>'
        )
    toc_parts.append('<a class="toc-quick" href="#appendix">🧰 高频命令速查卡</a>')

    stats = {
        "stages": len(stages),
        "lessons": len(lessons_map),
        "total_chars": len(merged_md),
        "core": sum(1 for l in lessons_map.values() if tag_slug(l.tag) == "core"),
        "must": sum(1 for l in lessons_map.values() if tag_slug(l.tag) == "must"),
        "bonus": sum(1 for l in lessons_map.values() if tag_slug(l.tag) == "bonus"),
        "short": [(l.num, l.char_count) for l in short_lessons],
        "bad_markers": bad_markers,
        "stage_counts": [(st.idx, st.label, len(st.lessons)) for st in stages],
    }

    return intro_html, "\n".join(content_chunks), appendix_html, "\n".join(toc_parts), stats


def render_html_page(intro_html: str, lessons_html: str, appendix_html: str, toc_html: str, stats: dict) -> str:
    return f"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>从零基础到云原生运维与 Docker 全能实战教程（85 课完整版）</title>
<style>
:root {{
  --bg: #f4f6fb;
  --surface: #ffffff;
  --surface-2: #f8fafc;
  --border: #e2e8f0;
  --text: #1e293b;
  --muted: #64748b;
  --primary: #2563eb;
  --primary-soft: #eff6ff;
  --accent: #10b981;
  --accent-soft: #ecfdf5;
  --warn: #d97706;
  --warn-soft: #fffbeb;
  --danger: #dc2626;
  --code-bg: #0f172a;
  --code-head: #1e293b;
  --code-text: #e2e8f0;
  --inline-code-bg: #f1f5f9;
  --inline-code-text: #b91c1c;
  --shadow: 0 2px 12px rgba(15, 23, 42, 0.05);
  --font-size: 16px;
  --sidebar-w: 310px;
}}
[data-theme="dark"] {{
  --bg: #0b1120;
  --surface: #131c2e;
  --surface-2: #182338;
  --border: #26334d;
  --text: #e2e8f0;
  --muted: #94a3b8;
  --primary: #60a5fa;
  --primary-soft: rgba(59, 130, 246, 0.16);
  --accent: #34d399;
  --accent-soft: rgba(16, 185, 129, 0.15);
  --warn: #fbbf24;
  --warn-soft: rgba(245, 158, 11, 0.14);
  --danger: #f87171;
  --code-bg: #070b14;
  --code-head: #0f172a;
  --code-text: #e2e8f0;
  --inline-code-bg: #1e293b;
  --inline-code-text: #fda4af;
  --shadow: 0 4px 18px rgba(0, 0, 0, 0.35);
}}
* {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; font-size: var(--font-size); }}
body {{
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans SC", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  line-height: 1.78;
}}
a {{ color: var(--primary); text-decoration: none; }}
a:hover {{ text-decoration: underline; }}

/* Top bar */
.topbar {{
  position: sticky;
  top: 0;
  z-index: 50;
  height: 60px;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 18px;
  background: color-mix(in srgb, var(--surface) 88%, transparent);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--border);
}}
.icon-btn {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  padding: 6px 10px;
  border-radius: 9px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  font-size: 0.82rem;
  cursor: pointer;
  white-space: nowrap;
  transition: all 0.15s ease;
}}
.icon-btn:hover {{ border-color: var(--primary); color: var(--primary); }}
.menu-btn {{ display: none; font-size: 1.05rem; padding: 5px 10px; }}
.brand {{ font-weight: 800; font-size: 0.95rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.progress-pill {{
  font-size: 0.78rem;
  font-weight: 700;
  padding: 4px 10px;
  border-radius: 999px;
  background: var(--accent-soft);
  color: var(--accent);
  white-space: nowrap;
}}
.search-wrap {{
  position: relative;
  flex: 1;
  max-width: 340px;
  margin-left: auto;
}}
.search-wrap input {{
  width: 100%;
  padding: 7px 62px 7px 32px;
  border-radius: 10px;
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text);
  font-size: 0.85rem;
  outline: none;
}}
.search-wrap input:focus {{ border-color: var(--primary); box-shadow: 0 0 0 3px var(--primary-soft); }}
.search-ico {{ position: absolute; left: 10px; top: 50%; transform: translateY(-50%); font-size: 0.82rem; color: var(--muted); pointer-events: none; }}
.search-count {{ position: absolute; right: 10px; top: 50%; transform: translateY(-50%); font-size: 0.72rem; color: var(--muted); }}
.topbar-actions {{ display: flex; align-items: center; gap: 6px; }}

/* Layout */
.layout {{
  display: grid;
  grid-template-columns: var(--sidebar-w) minmax(0, 1fr);
  min-height: calc(100vh - 60px);
}}
.sidebar {{
  position: sticky;
  top: 60px;
  height: calc(100vh - 60px);
  overflow-y: auto;
  background: var(--surface);
  border-right: 1px solid var(--border);
  padding: 14px 12px 32px;
}}
.sidebar-progress {{
  padding: 10px 12px;
  border-radius: 12px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  margin-bottom: 12px;
}}
.prog-label {{ display: flex; justify-content: space-between; font-size: 0.78rem; font-weight: 700; margin-bottom: 6px; }}
.prog-bar {{ height: 7px; background: var(--border); border-radius: 999px; overflow: hidden; }}
.prog-fill {{ height: 100%; width: 0%; background: linear-gradient(90deg, #3b82f6, #10b981); border-radius: 999px; transition: width 0.25s ease; }}
.filters {{
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  margin-bottom: 12px;
}}
.filter-chip {{
  padding: 3px 8px;
  font-size: 0.73rem;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--muted);
  cursor: pointer;
  transition: all 0.15s;
}}
.filter-chip:hover {{ color: var(--primary); border-color: var(--primary); }}
.filter-chip.active {{ background: var(--primary); color: #fff; border-color: var(--primary); font-weight: 600; }}

.toc-quick {{
  display: block;
  padding: 7px 10px;
  margin: 4px 0;
  border-radius: 8px;
  font-size: 0.84rem;
  font-weight: 700;
  color: var(--text);
  background: var(--surface-2);
  border: 1px solid transparent;
}}
.toc-quick:hover {{ border-color: var(--primary); text-decoration: none; }}
.toc-stage {{ margin: 8px 0; border-radius: 10px; }}
.toc-stage summary {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 6px;
  padding: 6px 8px;
  font-size: 0.79rem;
  font-weight: 700;
  color: var(--text);
  cursor: pointer;
  border-radius: 8px;
  list-style: none;
  background: var(--surface-2);
}}
.toc-stage summary::-webkit-details-marker {{ display: none; }}
.toc-stage summary:hover {{ background: var(--primary-soft); }}
.toc-stage-name {{ overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
.toc-stage-cnt {{ font-size: 0.7rem; color: var(--muted); flex-shrink: 0; font-weight: 600; }}
.toc-lessons {{ padding: 4px 0 4px 4px; display: flex; flex-direction: column; gap: 1px; }}
.toc-lesson {{
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 5px 8px;
  border-radius: 7px;
  font-size: 0.78rem;
  color: var(--muted);
  line-height: 1.35;
  text-decoration: none;
}}
.toc-lesson:hover {{ background: var(--primary-soft); color: var(--primary); text-decoration: none; }}
.toc-lesson.active {{ background: var(--primary-soft); color: var(--primary); font-weight: 700; }}
.toc-lesson.hidden {{ display: none; }}
.toc-dot {{ width: 8px; height: 8px; border-radius: 50%; border: 1.5px solid var(--border); flex-shrink: 0; }}
.toc-dot.done {{ background: var(--accent); border-color: var(--accent); }}
.toc-num {{ font-family: ui-monospace, monospace; font-size: 0.72rem; opacity: 0.7; flex-shrink: 0; }}
.toc-text {{ overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}

/* Main content */
.main {{
  padding: 24px 28px 80px;
  max-width: 960px;
  width: 100%;
  margin: 0 auto;
}}
.hero {{
  background: linear-gradient(135deg, #1d4ed8 0%, #3730a3 55%, #0f766e 100%);
  color: #ffffff;
  border-radius: 20px;
  padding: 32px 30px;
  margin-bottom: 24px;
  box-shadow: var(--shadow);
}}
.hero h1 {{ margin: 0 0 10px; font-size: 1.75rem; line-height: 1.32; }}
.hero p {{ margin: 0 0 18px; color: rgba(255,255,255,0.9); font-size: 0.96rem; }}
.hero-stats {{ display: flex; flex-wrap: wrap; gap: 10px; }}
.hero-stat {{
  background: rgba(255,255,255,0.16);
  backdrop-filter: blur(6px);
  padding: 8px 14px;
  border-radius: 12px;
  font-size: 0.82rem;
}}
.hero-stat strong {{ font-size: 1.05rem; margin-right: 4px; }}

.panel {{
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 24px 28px;
  margin-bottom: 24px;
  box-shadow: var(--shadow);
}}
.panel h1:first-child {{ display: none; }}
.panel h2 {{
  margin-top: 1.4em;
  padding-bottom: 8px;
  border-bottom: 2px solid var(--primary-soft);
  font-size: 1.25rem;
}}
.panel h2:first-of-type {{ margin-top: 0; }}
.roadmap-wrap {{
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 18px;
  margin-bottom: 28px;
  box-shadow: var(--shadow);
  overflow-x: auto;
}}
.roadmap-wrap svg {{ min-width: 680px; display: block; }}

/* Stage Banner */
.stage-banner {{
  scroll-margin-top: 76px;
  background: linear-gradient(135deg, var(--primary-soft), var(--surface));
  border: 1px solid var(--border);
  border-left: 6px solid var(--primary);
  border-radius: 16px;
  padding: 22px 24px;
  margin: 34px 0 18px;
  box-shadow: var(--shadow);
}}
.stage-badge {{
  display: inline-block;
  font-size: 0.74rem;
  font-weight: 800;
  color: var(--primary);
  letter-spacing: 0.04em;
  margin-bottom: 4px;
}}
.stage-title {{ margin: 0 0 8px; font-size: 1.38rem; line-height: 1.35; }}
.stage-goal p {{ margin: 4px 0; font-size: 0.92rem; color: var(--muted); }}
.stage-goal blockquote {{ margin: 6px 0; padding: 8px 12px; background: var(--surface); border-radius: 10px; }}
.stage-progress-mini {{ margin-top: 8px; font-size: 0.78rem; font-weight: 700; color: var(--accent); }}

/* Lesson Card */
.lesson-card {{
  scroll-margin-top: 76px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 16px;
  margin-bottom: 20px;
  box-shadow: var(--shadow);
  overflow: hidden;
  transition: border-color 0.2s ease;
}}
.lesson-card.done {{ border-left: 5px solid var(--accent); }}
.lesson-card.hidden {{ display: none; }}
.lesson-header {{
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
  padding: 18px 24px 14px;
  border-bottom: 1px solid var(--border);
  background: var(--surface-2);
}}
.lesson-meta-row {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-bottom: 6px; }}
.lesson-num {{
  font-family: ui-monospace, monospace;
  font-size: 0.76rem;
  font-weight: 800;
  padding: 2px 9px;
  border-radius: 999px;
  background: var(--primary);
  color: #fff;
}}
.pill {{
  font-size: 0.72rem;
  font-weight: 700;
  padding: 2px 8px;
  border-radius: 999px;
}}
.pill-tag-core {{ background: var(--primary-soft); color: var(--primary); }}
.pill-tag-must {{ background: #fef2f2; color: #b91c1c; }}
[data-theme="dark"] .pill-tag-must {{ background: rgba(239, 68, 68, 0.2); color: #fca5a5; }}
.pill-tag-bonus {{ background: var(--warn-soft); color: var(--warn); }}
.pill-ms {{ border: 1px solid var(--border); color: var(--muted); background: var(--surface); }}
.lesson-title {{ margin: 0; font-size: 1.2rem; line-height: 1.38; }}

.done-toggle {{
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 6px 12px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--surface);
  font-size: 0.8rem;
  font-weight: 700;
  color: var(--muted);
  cursor: pointer;
  flex-shrink: 0;
  user-select: none;
  transition: all 0.15s;
}}
.done-toggle:hover {{ border-color: var(--accent); color: var(--accent); }}
.done-toggle input {{ display: none; }}
.done-box {{
  width: 16px;
  height: 16px;
  border-radius: 5px;
  border: 2px solid var(--border);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  transition: all 0.15s;
}}
.done-toggle input:checked + .done-box {{
  background: var(--accent);
  border-color: var(--accent);
}}
.done-toggle input:checked + .done-box::after {{
  content: "✓";
  color: #fff;
  font-size: 11px;
  font-weight: 900;
}}
.done-toggle input:checked ~ .done-text {{ color: var(--accent); }}

.lesson-body {{ padding: 20px 26px 10px; font-size: 0.96rem; }}
.lesson-body h4 {{
  margin: 1.25em 0 0.5em;
  font-size: 1.02rem;
  color: var(--primary);
  display: flex;
  align-items: center;
  gap: 6px;
}}
.lesson-body h4::before {{
  content: "";
  display: inline-block;
  width: 4px;
  height: 1em;
  background: var(--primary);
  border-radius: 4px;
}}
.lesson-body p {{ margin: 0.55em 0; }}
.lesson-body ul, .lesson-body ol {{ padding-left: 1.45em; margin: 0.55em 0; }}
.lesson-body li {{ margin: 0.28em 0; }}
.lesson-body code {{
  background: var(--inline-code-bg);
  color: var(--inline-code-text);
  padding: 1px 6px;
  border-radius: 5px;
  font-family: "JetBrains Mono", "Cascadia Code", Consolas, Menlo, monospace;
  font-size: 0.86em;
  word-break: break-word;
}}
.lesson-body hr, .panel hr {{ border: none; border-top: 1px solid var(--border); margin: 1.4em 0; }}

/* Code block */
.code-block {{
  margin: 12px 0;
  border-radius: 12px;
  overflow: hidden;
  background: var(--code-bg);
  border: 1px solid rgba(148, 163, 184, 0.2);
}}
.code-header {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 6px 12px;
  background: var(--code-head);
  border-bottom: 1px solid rgba(148, 163, 184, 0.14);
}}
.code-lang {{ font-family: ui-monospace, monospace; font-size: 0.72rem; color: #94a3b8; font-weight: 700; }}
.copy-btn {{
  padding: 3px 9px;
  font-size: 0.72rem;
  border-radius: 6px;
  border: 1px solid rgba(148, 163, 184, 0.35);
  background: transparent;
  color: #cbd5e1;
  cursor: pointer;
}}
.copy-btn:hover {{ background: rgba(255,255,255,0.1); color: #fff; }}
.copy-btn.copied {{ background: #10b981; border-color: #10b981; color: #fff; }}
.code-block pre {{
  margin: 0;
  padding: 14px 16px;
  overflow-x: auto;
  line-height: 1.55;
}}
.code-block pre code {{
  background: transparent !important;
  color: var(--code-text) !important;
  padding: 0 !important;
  font-size: 0.84rem;
  word-break: normal;
  white-space: pre;
}}

/* Callouts */
.callout {{
  margin: 12px 0;
  padding: 10px 16px;
  border-left: 4px solid var(--primary);
  background: var(--primary-soft);
  border-radius: 0 10px 10px 0;
  font-size: 0.92rem;
}}
.callout p {{ margin: 4px 0; }}
.callout-warn {{ border-left-color: var(--danger); background: #fef2f2; }}
[data-theme="dark"] .callout-warn {{ background: rgba(239, 68, 68, 0.12); }}
.callout-tip {{ border-left-color: var(--accent); background: var(--accent-soft); }}

/* Tables */
.table-wrap {{ overflow-x: auto; margin: 12px 0; border-radius: 10px; border: 1px solid var(--border); }}
table {{ width: 100%; border-collapse: collapse; font-size: 0.88rem; }}
th, td {{ padding: 9px 12px; border-bottom: 1px solid var(--border); vertical-align: top; }}
th {{ background: var(--surface-2); font-weight: 700; white-space: nowrap; }}
tr:last-child td {{ border-bottom: none; }}
tr:hover td {{ background: var(--surface-2); }}

/* Answer spoiler box */
.answer-box {{
  margin: 12px 0;
  border: 1px dashed var(--primary);
  border-radius: 12px;
  background: var(--surface-2);
  overflow: hidden;
}}
.answer-box summary {{
  padding: 10px 14px;
  font-size: 0.88rem;
  font-weight: 700;
  color: var(--primary);
  cursor: pointer;
  list-style: none;
  user-select: none;
}}
.answer-box summary::before {{ content: "▶ "; font-size: 0.72rem; }}
.answer-box[open] summary::before {{ content: "▼ "; }}
.answer-box summary::-webkit-details-marker {{ display: none; }}
.answer-body {{ padding: 4px 16px 14px; border-top: 1px dashed var(--border); font-size: 0.91rem; }}

.lesson-footer {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  padding: 12px 24px 16px;
  border-top: 1px solid var(--border);
  background: var(--surface-2);
}}
.lesson-nav-btn {{
  font-size: 0.8rem;
  font-weight: 600;
  padding: 5px 12px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  text-decoration: none;
}}
.lesson-nav-btn:hover {{ border-color: var(--primary); color: var(--primary); text-decoration: none; }}
.lesson-nav-btn.subtle {{ color: var(--muted); }}
.lesson-nav-btn.disabled {{ opacity: 0.45; pointer-events: none; }}

.empty-state {{
  display: none;
  text-align: center;
  padding: 48px 20px;
  background: var(--surface);
  border: 1px dashed var(--border);
  border-radius: 16px;
  color: var(--muted);
  margin: 20px 0;
}}
.empty-state.show {{ display: block; }}

/* Progress tools bar */
.data-tools {{
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 8px;
}}
.data-tools button, .data-tools label {{
  font-size: 0.72rem;
  padding: 4px 8px;
  border-radius: 7px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--muted);
  cursor: pointer;
}}
.data-tools button:hover, .data-tools label:hover {{ color: var(--primary); border-color: var(--primary); }}

/* Mobile */
.overlay {{ display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.45); z-index: 40; }}
@media (max-width: 900px) {{
  .menu-btn {{ display: inline-flex; }}
  .brand {{ font-size: 0.86rem; max-width: 145px; }}
  .hide-sm {{ display: none; }}
  .layout {{ grid-template-columns: 1fr; }}
  .sidebar {{
    position: fixed;
    left: 0;
    top: 60px;
    width: 85vw;
    max-width: 320px;
    z-index: 45;
    transform: translateX(-105%);
    transition: transform 0.22s ease;
    box-shadow: 0 8px 30px rgba(0,0,0,0.25);
  }}
  .sidebar.open {{ transform: translateX(0); }}
  .overlay.open {{ display: block; }}
  .main {{ padding: 14px 12px 60px; }}
  .hero {{ padding: 22px 18px; }}
  .hero h1 {{ font-size: 1.35rem; }}
  .panel {{ padding: 16px 16px; }}
  .lesson-header {{ flex-direction: column; padding: 14px 16px; }}
  .lesson-body {{ padding: 14px 16px 6px; }}
  .lesson-footer {{ padding: 10px 14px; flex-wrap: wrap; }}
}}

/* Print / PDF export */
@media print {{
  .topbar, .sidebar, .overlay, .done-toggle, .copy-btn, .lesson-footer, .data-tools {{ display: none !important; }}
  .layout {{ display: block; }}
  .main {{ max-width: none; padding: 0; }}
  body {{ background: #fff; color: #000; font-size: 11pt; }}
  .lesson-card, .panel, .stage-banner {{ box-shadow: none; break-inside: auto; border-color: #cbd5e1; }}
  .code-block {{ break-inside: avoid; }}
  .lesson-header {{ break-after: avoid; }}
  details.answer-box > .answer-body {{ display: block !important; }}
}}
</style>
</head>
<body id="top">
<header class="topbar">
  <button type="button" class="icon-btn menu-btn" id="menuBtn" aria-label="打开目录">☰</button>
  <div class="brand">Docker 与云原生全能实战</div>
  <span class="progress-pill" id="topProgress">0 / {stats['lessons']} · 0%</span>
  <div class="search-wrap">
    <span class="search-ico">🔍</span>
    <input type="search" id="searchInput" placeholder="搜索课名或关键词（按 / 聚焦）" autocomplete="off">
    <span class="search-count" id="searchCount"></span>
  </div>
  <div class="topbar-actions">
    <button type="button" class="icon-btn hide-sm" id="fontDown" title="缩小字号">A-</button>
    <button type="button" class="icon-btn hide-sm" id="fontUp" title="放大字号">A+</button>
    <button type="button" class="icon-btn hide-sm" id="toggleAnswers" title="展开/收起全部参考答案">答案</button>
    <button type="button" class="icon-btn" id="themeBtn" title="切换浅色/深色模式">🌙</button>
  </div>
</header>

<div class="overlay" id="overlay"></div>

<div class="layout">
  <aside class="sidebar" id="sidebar">
    <div class="sidebar-progress">
      <div class="prog-label">
        <span>总学习进度</span>
        <span id="sideProgressText">0 / {stats['lessons']}</span>
      </div>
      <div class="prog-bar"><div class="prog-fill" id="sideProgressBar"></div></div>
      <div class="data-tools">
        <button type="button" id="exportBtn" title="导出进度文件以便换设备恢复">导出进度</button>
        <label title="导入之前导出的进度 JSON">导入进度<input type="file" id="importInput" accept=".json" hidden></label>
        <button type="button" id="resetBtn" title="清空所有已完成标记">重置</button>
      </div>
    </div>
    <div class="filters" id="filterBar">
      <button type="button" class="filter-chip active" data-filter="all">全部({stats['lessons']})</button>
      <button type="button" class="filter-chip" data-filter="m1">M1 入门</button>
      <button type="button" class="filter-chip" data-filter="m2">M2 上岗</button>
      <button type="button" class="filter-chip" data-filter="m3">M3 全能</button>
      <button type="button" class="filter-chip" data-filter="must">刚需补课({stats['must']})</button>
      <button type="button" class="filter-chip" data-filter="bonus">选修({stats['bonus']})</button>
      <button type="button" class="filter-chip" data-filter="todo">未完成</button>
      <button type="button" class="filter-chip" data-filter="done">已完成</button>
    </div>
    <nav id="tocNav">{toc_html}</nav>
  </aside>

  <main class="main">
    <section class="hero">
      <h1>从零基础到云原生运维与 Docker 全能实战教程</h1>
      <p>真正面向零基础的完整离线手册：把吓人的运维、网络、Docker、云平台、CI/CD、K8s 名词全部翻译成人话。手机/电脑双击打开即可学习，进度自动保存。</p>
      <div class="hero-stats">
        <div class="hero-stat"><strong>{stats['stages']}</strong>个阶段</div>
        <div class="hero-stat"><strong>{stats['lessons']}</strong>节完整教程</div>
        <div class="hero-stat"><strong>3</strong>个就业里程碑</div>
        <div class="hero-stat"><strong>100%</strong>离线可用</div>
      </div>
    </section>

    <section class="panel" id="intro">
      {intro_html}
    </section>

    <div id="roadmap">
      {build_svg_roadmap()}
    </div>

    <div id="emptyState" class="empty-state">
      没有找到匹配的课程 😅 试试清空搜索词或把筛选切回「全部」。
    </div>

    <div id="lessonsContainer">
      {lessons_html}
    </div>

    <section class="panel" id="appendix">
      {appendix_html}
    </section>

    <footer style="text-align:center;color:var(--muted);font-size:0.82rem;margin-top:24px;">
      从零基础到云原生运维与 Docker 全能实战教程 · 完整终版（共 {stats['stages']} 阶段 {stats['lessons']} 课 · 支持 Ctrl+P / ⌘+P 打印为 PDF）
    </footer>
  </main>
</div>

<script>
(function() {{
  const TOTAL = {stats['lessons']};
  const KEY_DONE = "docker_devops_done_v1";
  const KEY_THEME = "docker_devops_theme_v1";
  const KEY_FONT = "docker_devops_font_v1";

  const safeGet = (k, fallback) => {{ try {{ const v = localStorage.getItem(k); return v !== null ? v : fallback; }} catch {{ return fallback; }} }};
  const safeSet = (k, v) => {{ try {{ localStorage.setItem(k, v); }} catch {{}} }};

  let doneSet = new Set();
  try {{
    const saved = JSON.parse(safeGet(KEY_DONE, "[]"));
    if (Array.isArray(saved)) doneSet = new Set(saved.map(Number).filter(n => n >= 1 && n <= TOTAL));
  }} catch {{}}

  let currentFilter = "all";
  let currentQuery = "";
  let answersExpanded = false;

  const cards = Array.from(document.querySelectorAll(".lesson-card"));
  const tocLinks = Array.from(document.querySelectorAll(".toc-lesson"));
  const stageBanners = Array.from(document.querySelectorAll(".stage-banner"));
  const searchInput = document.getElementById("searchInput");
  const searchCount = document.getElementById("searchCount");
  const emptyState = document.getElementById("emptyState");

  // Cache searchable text lazily
  const searchIndex = cards.map(c => ({{
    el: c,
    num: Number(c.dataset.lesson),
    text: (c.dataset.title + " " + c.innerText).toLowerCase()
  }}));

  function saveDone() {{
    safeSet(KEY_DONE, JSON.stringify(Array.from(doneSet).sort((a,b) => a-b)));
  }}

  function updateProgressUI() {{
    const cnt = doneSet.size;
    const pct = Math.round((cnt / TOTAL) * 100);
    document.getElementById("topProgress").textContent = `${{cnt}} / ${{TOTAL}} · ${{pct}}%`;
    document.getElementById("sideProgressText").textContent = `${{cnt}} / ${{TOTAL}} (${{pct}}%)`;
    document.getElementById("sideProgressBar").style.width = `${{pct}}%`;

    const stageTotals = {{}};
    const stageDone = {{}};
    cards.forEach(c => {{
      const num = Number(c.dataset.lesson);
      const st = c.dataset.stage;
      const isDone = doneSet.has(num);
      c.classList.toggle("done", isDone);
      const cb = c.querySelector(".lesson-check");
      if (cb) cb.checked = isDone;
      stageTotals[st] = (stageTotals[st] || 0) + 1;
      if (isDone) stageDone[st] = (stageDone[st] || 0) + 1;
    }});

    document.querySelectorAll("[data-dot]").forEach(dot => {{
      dot.classList.toggle("done", doneSet.has(Number(dot.dataset.dot)));
    }});
    document.querySelectorAll("[data-toc-cnt]").forEach(el => {{
      const st = el.dataset.tocCnt;
      el.textContent = `${{stageDone[st] || 0}}/${{stageTotals[st] || 0}}`;
    }});
    document.querySelectorAll("[data-stage-progress]").forEach(el => {{
      const st = el.dataset.stageProgress;
      const d = stageDone[st] || 0;
      const t = stageTotals[st] || 0;
      el.textContent = `本阶段进度：${{d}} / ${{t}}${{d === t && t > 0 ? " 🎉 已通关！" : ""}}`;
    }});
  }}

  function matchesFilter(card, num) {{
    if (currentFilter === "all") return true;
    const ms = (card.dataset.milestones || "").toLowerCase().split(",");
    if (currentFilter === "m1" || currentFilter === "m2" || currentFilter === "m3") return ms.includes(currentFilter);
    if (currentFilter === "must" || currentFilter === "bonus") return card.dataset.tag === currentFilter;
    if (currentFilter === "done") return doneSet.has(num);
    if (currentFilter === "todo") return !doneSet.has(num);
    return true;
  }}

  function applyVisibility() {{
    const q = currentQuery.trim().toLowerCase();
    const visibleStage = new Set();
    let visibleCount = 0;

    searchIndex.forEach((item, idx) => {{
      const okFilter = matchesFilter(item.el, item.num);
      const okQuery = !q || item.text.includes(q);
      const show = okFilter && okQuery;
      item.el.classList.toggle("hidden", !show);
      if (tocLinks[idx]) tocLinks[idx].classList.toggle("hidden", !show);
      if (show) {{
        visibleCount++;
        visibleStage.add(item.el.dataset.stage);
      }}
    }});

    stageBanners.forEach(b => {{
      b.style.display = visibleStage.has(b.dataset.stage) ? "" : "none";
    }});
    document.querySelectorAll("[data-toc-stage]").forEach(det => {{
      det.style.display = visibleStage.has(det.dataset.tocStage) ? "" : "none";
    }});

    searchCount.textContent = (q || currentFilter !== "all") ? `${{visibleCount}} 课` : "";
    emptyState.classList.toggle("show", visibleCount === 0);
  }}

  // Events: checkboxes
  document.addEventListener("change", (e) => {{
    const cb = e.target.closest(".lesson-check");
    if (!cb) return;
    const num = Number(cb.dataset.lesson);
    if (cb.checked) doneSet.add(num);
    else doneSet.delete(num);
    saveDone();
    updateProgressUI();
    if (currentFilter === "done" || currentFilter === "todo") applyVisibility();
  }});

  // Filters
  document.getElementById("filterBar").addEventListener("click", (e) => {{
    const btn = e.target.closest(".filter-chip");
    if (!btn) return;
    document.querySelectorAll(".filter-chip").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    currentFilter = btn.dataset.filter;
    applyVisibility();
  }});

  // Search debounce
  let searchTimer = null;
  searchInput.addEventListener("input", () => {{
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => {{
      currentQuery = searchInput.value;
      applyVisibility();
    }}, 140);
  }});

  // Theme
  const applyTheme = (t) => {{
    document.documentElement.dataset.theme = t;
    document.getElementById("themeBtn").textContent = t === "dark" ? "☀️" : "🌙";
    safeSet(KEY_THEME, t);
  }};
  applyTheme(safeGet(KEY_THEME, "light"));
  document.getElementById("themeBtn").addEventListener("click", () => {{
    applyTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark");
  }});

  // Font size
  let fontSize = Number(safeGet(KEY_FONT, 16)) || 16;
  const applyFont = (sz) => {{
    fontSize = Math.max(13, Math.min(21, sz));
    document.documentElement.style.setProperty("--font-size", fontSize + "px");
    safeSet(KEY_FONT, String(fontSize));
  }};
  applyFont(fontSize);
  document.getElementById("fontDown").addEventListener("click", () => applyFont(fontSize - 1));
  document.getElementById("fontUp").addEventListener("click", () => applyFont(fontSize + 1));

  // Toggle all answers
  document.getElementById("toggleAnswers").addEventListener("click", () => {{
    answersExpanded = !answersExpanded;
    document.querySelectorAll("details.answer-box").forEach(d => d.open = answersExpanded);
    document.getElementById("toggleAnswers").textContent = answersExpanded ? "收起" : "答案";
  }});

  // Mobile drawer
  const sidebar = document.getElementById("sidebar");
  const overlay = document.getElementById("overlay");
  const closeDrawer = () => {{ sidebar.classList.remove("open"); overlay.classList.remove("open"); }};
  document.getElementById("menuBtn").addEventListener("click", () => {{
    sidebar.classList.toggle("open");
    overlay.classList.toggle("open");
  }});
  overlay.addEventListener("click", closeDrawer);
  document.getElementById("tocNav").addEventListener("click", (e) => {{
    if (e.target.closest("a") && window.innerWidth <= 900) closeDrawer();
  }});

  // Keyboard shortcuts
  document.addEventListener("keydown", (e) => {{
    if (e.key === "/" && document.activeElement !== searchInput && !e.ctrlKey && !e.metaKey) {{
      e.preventDefault();
      searchInput.focus();
    }} else if (e.key === "Escape") {{
      closeDrawer();
      if (document.activeElement === searchInput) {{
        searchInput.value = "";
        currentQuery = "";
        applyVisibility();
        searchInput.blur();
      }}
    }}
  }});

  // Export / Import / Reset progress
  document.getElementById("exportBtn").addEventListener("click", () => {{
    const blob = new Blob([JSON.stringify({{ completed: Array.from(doneSet).sort((a,b)=>a-b), exportedAt: new Date().toISOString() }}, null, 2)], {{ type: "application/json" }});
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "docker-devops-progress.json";
    a.click();
    URL.revokeObjectURL(url);
  }});
  document.getElementById("importInput").addEventListener("change", (e) => {{
    const f = e.target.files[0];
    if (!f) return;
    const reader = new FileReader();
    reader.onload = () => {{
      try {{
        const data = JSON.parse(reader.result);
        const arr = Array.isArray(data) ? data : data.completed;
        if (!Array.isArray(arr)) throw new Error("格式无效");
        doneSet = new Set(arr.map(Number).filter(n => n >= 1 && n <= TOTAL));
        saveDone();
        updateProgressUI();
        applyVisibility();
        alert("进度导入成功！当前已完成 " + doneSet.size + " 课。");
      }} catch (err) {{
        alert("导入失败：请选择之前导出的 JSON 进度文件。");
      }}
    }};
    reader.readAsText(f);
    e.target.value = "";
  }});
  document.getElementById("resetBtn").addEventListener("click", () => {{
    if (!confirm("确定要清空全部已完成标记吗？建议先点「导出进度」备份。")) return;
    doneSet.clear();
    saveDone();
    updateProgressUI();
    applyVisibility();
  }});

  // Active section highlight
  if ("IntersectionObserver" in window) {{
    const tocMap = new Map(tocLinks.map(a => [a.dataset.tocLesson, a]));
    let activeLink = null;
    const io = new IntersectionObserver((entries) => {{
      const visible = entries.filter(e => e.isIntersecting).sort((a,b) => a.boundingClientRect.top - b.boundingClientRect.top);
      if (!visible.length) return;
      const num = visible[0].target.dataset.lesson;
      const link = tocMap.get(num);
      if (link && link !== activeLink) {{
        if (activeLink) activeLink.classList.remove("active");
        link.classList.add("active");
        activeLink = link;
      }}
    }}, {{ rootMargin: "-70px 0px -70% 0px", threshold: 0 }});
    cards.forEach(c => io.observe(c));
  }}

  // Global copy helper
  window.copyCode = function(btn) {{
    const code = btn.closest(".code-block").querySelector("code").innerText;
    const done = () => {{
      btn.textContent = "已复制 ✓";
      btn.classList.add("copied");
      setTimeout(() => {{ btn.textContent = "复制"; btn.classList.remove("copied"); }}, 1600);
    }};
    if (navigator.clipboard && navigator.clipboard.writeText) {{
      navigator.clipboard.writeText(code).then(done).catch(() => fallbackCopy(code, done));
    }} else {{
      fallbackCopy(code, done);
    }}
  }};
  function fallbackCopy(text, cb) {{
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    try {{ document.execCommand("copy"); }} catch {{}}
    document.body.removeChild(ta);
    cb();
  }}

  updateProgressUI();
  applyVisibility();
}})();
</script>
</body>
</html>
"""


def main() -> None:
    parts: List[str] = []
    for name in PART_FILES:
        path = SRC_DIR / name
        if not path.exists():
            raise FileNotFoundError(f"Missing part file: {path}")
        parts.append(path.read_text(encoding="utf-8").strip())

    merged_md = "\n\n---\n\n".join(parts) + "\n"
    OUTPUT_MD.write_text(merged_md, encoding="utf-8")

    intro_html, lessons_html, appendix_html, toc_html, stats = parse_document(merged_md)
    page_html = render_html_page(intro_html, lessons_html, appendix_html, toc_html, stats)
    OUTPUT_HTML.write_text(page_html, encoding="utf-8")

    print("=== BUILD SUCCEEDED ===")
    print(f"Markdown : {OUTPUT_MD} ({OUTPUT_MD.stat().st_size:,} bytes)")
    print(f"HTML     : {OUTPUT_HTML} ({OUTPUT_HTML.stat().st_size:,} bytes)")
    print(f"Stages   : {stats['stages']} | Lessons: {stats['lessons']} | Total chars: {stats['total_chars']:,}")
    print(f"Tags     : 必学={stats['core']} | 刚需补课={stats['must']} | 选修加分={stats['bonus']}")
    print(f"Stage cnt: {stats['stage_counts']}")
    if stats["short"]:
        print(f"WARNING short lessons (<400 chars): {stats['short']}")
    if stats["bad_markers"]:
        print(f"CHECK markers found: {stats['bad_markers']}")


if __name__ == "__main__":
    main()
