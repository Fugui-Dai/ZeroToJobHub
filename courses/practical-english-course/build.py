#!/usr/bin/env python3
"""Compile modular English course markdown files (Lessons 1-72) into:
1. A single complete Markdown handbook (.md)
2. A fully offline, self-contained interactive HTML handbook (.html)
"""

import html
import json
import os
import re
from pathlib import Path

ROOT = Path("/home/antigravity/english_course")
SRC = ROOT / "src"
OUT_MD = ROOT / "英语零基础到职场精通完整教程_1至72课.md"
OUT_HTML = ROOT / "英语零基础到职场精通完整教程_1至72课.html"

STAGES = [
    ("stage0_overview.md", 0, "导读与目录", "总览", "Pre-A1 ~ C1"),
    ("stage1_lessons_01_08.md", 1, "阶段一：声音与拼读", "发音破冰", "Pre-A1"),
    ("stage2_lessons_09_16.md", 2, "阶段二：核心短句", "A1 入门", "A1"),
    ("stage3_lessons_17_24.md", 3, "阶段三：日常时间线", "A2 初级", "A2"),
    ("stage4_lessons_25_32.md", 4, "阶段四：长句与逻辑", "B1 中级", "B1"),
    ("stage5_lessons_33_40.md", 5, "阶段五：准职业级表达", "B2 职场", "B2"),
    ("stage6_lessons_41_50.md", 6, "阶段六：求职与职场实战", "C1 精通", "C1"),
    ("stage7_lessons_51_58.md", 7, "阶段七：补漏加餐必修", "加餐补漏", "全阶段"),
    ("stage8_lessons_59_66.md", 8, "阶段八：高阶实战手册", "查表神器", "B2–C1"),
    ("stage9_lessons_67_70.md", 9, "阶段九：阅读与 2026 升级", "阅读实战", "A1–C1"),
    ("stage10_lessons_71_72.md", 10, "阶段十：美英对照与音标词库", "词汇音标", "全阶段"),
]


def detect_tags(num: int, title: str, body: str) -> list[str]:
    tags = []
    if num == 0:
        return ["总览"]
    if 1 <= num <= 8 or num in (61, 71, 72):
        tags.append("发音")
    if (9 <= num <= 23) or (25 <= num <= 31) or (51 <= num <= 53) or num in (40, 59, 60):
        tags.append("语法")
    if num in (33, 49, 67, 68, 69):
        tags.append("阅读")
    if num in (34, 35, 49, 54, 57, 61, 71, 72):
        tags.append("词汇")
    if 51 <= num <= 72:
        tags.append("补漏")
    if any(k in title + body for k in ["软件", "代码", "API", "HTTP", "LLM", "Bug", "bug", "Git", "PR", "服务器", "server"]):
        tags.append("软件")
    if any(k in title + body for k in ["外贸", "报价", "发票", "invoice", "quote", "FOB", "FCA", "MOQ", "B/L", "客户"]):
        tags.append("外贸")
    if any(k in title + body for k in ["出国", "机场", "护照", "酒店", "海关", "航班", "小费", "华氏度", "租房", "911", "SSN"]):
        tags.append("出国")
    if (34 <= num <= 48) or num in (50, 56, 57, 58, 62, 63, 64, 65, 70):
        tags.append("职场")
    return tags


def parse_stage_lessons(md_text: str, stage_id: int, stage_name: str, badge: str, level: str):
    if stage_id == 0:
        return [{
            "id": "overview",
            "num": 0,
            "stage": 0,
            "stageName": stage_name,
            "level": level,
            "title": "导读、学习方法与 72 课总目录",
            "shortTitle": "导读与 72 课总目录",
            "markdown": md_text.strip(),
            "tags": ["总览"],
        }]

    parts = re.split(r"(?=^# 第\s*\d+\s*课[：:])", md_text.strip(), flags=re.M)
    items = []
    for part in parts:
        part = part.strip()
        if not part:
            continue
        m = re.match(r"^# (第\s*(\d+)\s*课[：:]\s*([^\n]+))", part)
        if not m:
            continue
        full_title = m.group(1).strip()
        num = int(m.group(2))
        short_title = m.group(3).strip()
        body = part[m.end():].strip()
        # Strip trailing horizontal divider used between lessons
        body = re.sub(r"\n+---\s*$", "", body).strip()
        items.append({
            "id": f"lesson-{num:02d}",
            "num": num,
            "stage": stage_id,
            "stageName": stage_name,
            "level": level,
            "title": full_title,
            "shortTitle": short_title,
            "markdown": body,
            "tags": detect_tags(num, full_title, body),
        })
    return items


# ---- Clean, accurate Markdown -> HTML converter (zero external deps) ----

def format_code_inner(text: str) -> str:
    """Format inline code content, turning **bold** markers inside English examples into clean highlights."""
    # Escape HTML first
    escaped = html.escape(text.replace(r"\$", "$"))
    # Turn **...** inside example code into highlighted bold spans
    escaped = re.sub(r"\*\*([^*]+)\*\*", r'<strong class="code-hl">\1</strong>', escaped)
    return escaped


def format_inline(text: str) -> str:
    """Format inline markdown: code, bold, italic, links, escaped dollar/pipe."""
    text = text.replace(r"\|", "|")
    # Protect inline code spans first using unique placeholders
    code_tokens = []

    def stash_code(m):
        idx = len(code_tokens)
        raw = m.group(1)
        plain = raw.replace("**", "").replace(r"\$", "$")
        has_cn = bool(re.search(r"[\u4e00-\u9fff【】]", plain))
        has_en = bool(re.search(r"[A-Za-z]{2,}", plain)) and not plain.startswith("/") and not re.search(r"[→←≥≤]|^[\(\)\{\}\[\]/\\_\-@#\*&\|~\.\$=!<>]+$", plain)
        cls = "ex-code speakable" if (has_en and not has_cn and len(plain) <= 120 and "___" not in plain) else "ex-code"
        data_attr = f' data-speak="{html.escape(plain, quote=True)}"' if "speakable" in cls else ""
        code_tokens.append(f'<code class="{cls}"{data_attr}>{format_code_inner(raw)}</code>')
        return f"\x00CODE{idx}\x00"

    text = re.sub(r"`([^`]+)`", stash_code, text)
    # Replace escaped \$ -> $
    text = text.replace(r"\$", "$")
    # Escape HTML
    text = html.escape(text)
    # Markdown bold + italic
    text = re.sub(r"\*\*\*([^*]+)\*\*\*", r"<strong><em>\1</em></strong>", text)
    text = re.sub(r"\*\*([^*]+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*\n]+?)\*(?!\*)", r"<em>\1</em>", text)
    # Clean <br> tags that were intentionally used inside markdown tables
    text = text.replace("&lt;br&gt;", "<br>").replace("&lt;br/&gt;", "<br>")
    # Restore code tokens
    for i, tok in enumerate(code_tokens):
        text = text.replace(f"\x00CODE{i}\x00", tok)
    return text


def split_table_row(line: str) -> list[str]:
    # Split on unescaped |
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
    return len(cells) >= 1 and all(re.match(r"^:?-{2,}:?$", c) for c in cells if c != "")


def parse_alignments(line: str) -> list[str]:
    aligns = []
    for c in split_table_row(line):
        if c.startswith(":") and c.endswith(":"):
            aligns.append("center")
        elif c.endswith(":"):
            aligns.append("right")
        else:
            aligns.append("left")
    return aligns


def md_to_html(md_text: str, is_overview: bool = False) -> str:
    lines = md_text.splitlines()
    out = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            code_lines = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            if i < n:
                i += 1
            lang_label = f'<span class="code-lang">{html.escape(lang)}</span>' if lang else ""
            out.append(
                f'<div class="pre-wrap">{lang_label}<pre><code>{html.escape(chr(10).join(code_lines))}</code></pre></div>'
            )
            continue

        # Horizontal rule
        if re.match(r"^-{3,}$", stripped):
            out.append("<hr>")
            i += 1
            continue

        # Headings
        hm = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if hm:
            level = len(hm.group(1))
            if is_overview and level == 1:
                # Overview H1 is rendered in lesson header
                i += 1
                continue
            tag = f"h{min(level + 1, 4)}" if level >= 2 else "h2"
            out.append(f"<{tag}>{format_inline(hm.group(2).strip())}</{tag}>")
            i += 1
            continue

        # Blockquote / callout
        if stripped.startswith(">"):
            q_lines = []
            while i < n and lines[i].strip().startswith(">"):
                q_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            joined = "\n".join(q_lines)
            if any(k in joined for k in ["防坑", "大坑", "铁律", "避坑", "警报", "血泪", "防诈", "绝不"]):
                cls = "callout callout-warn"
            elif any(k in joined for k in ["里程碑", "完结", "毕业", "恭喜"]):
                cls = "callout callout-milestone"
            else:
                cls = "callout callout-tip"
            inner_html = md_to_html(joined, is_overview=False)
            out.append(f'<div class="{cls}">{inner_html}</div>')
            continue

        # Table
        if "|" in line and i + 1 < n and is_table_sep(lines[i + 1]):
            headers = split_table_row(line)
            aligns = parse_alignments(lines[i + 1])
            i += 2
            rows = []
            while i < n and lines[i].strip() and "|" in lines[i]:
                rows.append(split_table_row(lines[i]))
                i += 1
            thead = "".join(
                f'<th style="text-align:{aligns[c] if c < len(aligns) else "left"}">{format_inline(h)}</th>'
                for c, h in enumerate(headers)
            )
            tbody_rows = []
            for r in rows:
                tds = "".join(
                    f'<td style="text-align:{aligns[c] if c < len(aligns) else "left"}">{format_inline(cell)}</td>'
                    for c, cell in enumerate(r)
                )
                tbody_rows.append(f"<tr>{tds}</tr>")
            out.append(
                f'<div class="table-wrap"><table><thead><tr>{thead}</tr></thead><tbody>{"".join(tbody_rows)}</tbody></table></div>'
            )
            continue

        # List (unordered or ordered, supports simple 1-level nesting)
        ul_m = re.match(r"^(\s*)[-*]\s+(.+)$", line)
        ol_m = re.match(r"^(\s*)\d+\.\s+(.+)$", line)
        if ul_m or ol_m:
            is_ol = bool(ol_m)
            base_indent = len((ul_m or ol_m).group(1))
            tag = "ol" if is_ol else "ul"
            items_html = []
            while i < n:
                cur = lines[i]
                cm_u = re.match(r"^(\s*)[-*]\s+(.+)$", cur)
                cm_o = re.match(r"^(\s*)\d+\.\s+(.+)$", cur)
                if not (cm_u or cm_o):
                    break
                cur_m = cm_u or cm_o
                cur_indent = len(cur_m.group(1))
                if cur_indent > base_indent:
                    # Collect nested sublist
                    sub_lines = []
                    while i < n:
                        sm_u = re.match(r"^(\s*)[-*]\s+(.+)$", lines[i])
                        sm_o = re.match(r"^(\s*)\d+\.\s+(.+)$", lines[i])
                        if (sm_u or sm_o) and len((sm_u or sm_o).group(1)) > base_indent:
                            sub_lines.append(lines[i][base_indent + 2:] if len(lines[i]) > base_indent + 2 else lines[i].lstrip())
                            i += 1
                        else:
                            break
                    sub_html = md_to_html("\n".join(sub_lines), is_overview=is_overview)
                    if items_html:
                        items_html[-1] = items_html[-1][:-5] + sub_html + "</li>"
                    else:
                        items_html.append(f"<li>{sub_html}</li>")
                    continue
                if bool(cm_o) != is_ol and cur_indent == base_indent:
                    break
                item_text = cur_m.group(2).strip()
                # Overview lesson jump links
                if is_overview:
                    lm = re.match(r"^第\s*(\d+)\s*课[：:]", item_text)
                    if lm:
                        lnum = int(lm.group(1))
                        item_text_html = f'<a href="#lesson-{lnum:02d}" class="toc-link" data-jump="lesson-{lnum:02d}">{format_inline(item_text)}</a>'
                        items_html.append(f"<li>{item_text_html}</li>")
                        i += 1
                        continue
                # Task checkbox
                chk = re.match(r"^\[([ xX])\]\s+(.+)$", item_text)
                if chk:
                    checked = ' checked' if chk.group(1).lower() == 'x' else ''
                    items_html.append(
                        f'<li class="task-item"><label><input type="checkbox"{checked}> <span>{format_inline(chk.group(2))}</span></label></li>'
                    )
                else:
                    items_html.append(f"<li>{format_inline(item_text)}</li>")
                i += 1
            out.append(f"<{tag}>{''.join(items_html)}</{tag}>")
            continue

        # Paragraph
        p_lines = []
        while i < n:
            cl = lines[i]
            cs = cl.strip()
            if (
                not cs
                or cs.startswith("```")
                or cs.startswith(">")
                or re.match(r"^#{1,4}\s+", cs)
                or re.match(r"^-{3,}$", cs)
                or re.match(r"^(\s*)[-*]\s+", cl)
                or re.match(r"^(\s*)\d+\.\s+", cl)
                or ("|" in cl and i + 1 < n and is_table_sep(lines[i + 1]))
            ):
                break
            p_lines.append(cs)
            i += 1
        para_html = "<br>".join(format_inline(pl) for pl in p_lines)
        out.append(f"<p>{para_html}</p>")

    return "\n".join(out)


def build_combined_markdown(stage_data):
    chunks = []
    for fname, sid, sname, badge, level in STAGES:
        text = (SRC / fname).read_text(encoding="utf-8").strip()
        if sid > 0:
            chunks.append(f"\n\n---\n\n# {sname}（{level}）\n\n{text}")
        else:
            chunks.append(text)
    full_md = "\n".join(chunks).strip() + "\n"
    OUT_MD.write_text(full_md, encoding="utf-8")
    return full_md


def strip_md_title(s: str) -> str:
    return re.sub(r"[`*]", "", s).strip()


def build_html(all_lessons, stages_meta):
    lessons_payload = []
    for item in all_lessons:
        plain_text = re.sub(r"[#*`|>_]", " ", item["markdown"])
        plain_text = re.sub(r"\s+", " ", plain_text).strip()
        clean_title = strip_md_title(item["title"])
        clean_short = strip_md_title(item["shortTitle"])
        lessons_payload.append({
            "id": item["id"],
            "num": item["num"],
            "stage": item["stage"],
            "stageName": item["stageName"],
            "level": item["level"],
            "title": clean_title,
            "titleHtml": format_inline(item["title"]),
            "shortTitle": clean_short,
            "tags": item["tags"],
            "html": md_to_html(item["markdown"], is_overview=(item["num"] == 0)),
            "search": (clean_title + " " + plain_text).lower(),
        })

    data_json = json.dumps(lessons_payload, ensure_ascii=False).replace("</", "<\\/")
    stages_json = json.dumps(stages_meta, ensure_ascii=False).replace("</", "<\\/")

    html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>英语零基础到职场精通完整教程（第 1–72 课 · 美式英语版）</title>
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%230E6B73'/%3E%3Ctext x='16' y='22' text-anchor='middle' font-family='sans-serif' font-size='16' font-weight='700' fill='%23FFFFFF'%3EEn%3C/text%3E%3C/svg%3E" />
<meta name="description" content="默认美式英语（US）并附英式对照：涵盖日常沟通、外贸、出国、软件开发、分级阅读与 120 词美音音标词汇表的 72 课全离线英语学习手册。" />
<style>
  :root {{
    --bg: #F6F4EE;
    --surface: #FFFFFF;
    --surface-soft: #F0EDE5;
    --border: #E2DDD2;
    --ink: #1C2329;
    --ink-soft: #59636E;
    --ink-muted: #7C8590;
    --accent: #0E6B73;
    --accent-soft: #E5F1F2;
    --accent-ink: #FFFFFF;
    --warn-bg: #FDF5E8;
    --warn-border: #D98A1C;
    --warn-ink: #7A4600;
    --ok-bg: #EAF5EE;
    --ok-border: #2B8254;
    --ok-ink: #195636;
    --tip-bg: #EFF6F7;
    --tip-border: #0E6B73;
    --code-bg: #F2F0EA;
    --code-ink: #173F45;
    --hl-bg: #FDEAA8;
    --hl-ink: #1C2329;
    --shadow: 0 2px 14px rgba(28, 35, 41, 0.05);
    --sidebar-w: 300px;
    --font-size: 15.5px;
    --radius: 12px;
  }}

  html[data-theme="dark"] {{
    --bg: #0F1419;
    --surface: #171E26;
    --surface-soft: #202933;
    --border: #2B3642;
    --ink: #E6EDF3;
    --ink-soft: #A6B2BE;
    --ink-muted: #7F8C99;
    --accent: #4BB2BE;
    --accent-soft: #1B3338;
    --accent-ink: #0C1518;
    --warn-bg: #2A2112;
    --warn-border: #D99B38;
    --warn-ink: #F2CE8A;
    --ok-bg: #15261D;
    --ok-border: #46A672;
    --ok-ink: #A2DFBC;
    --tip-bg: #152529;
    --tip-border: #4BB2BE;
    --code-bg: #222C36;
    --code-ink: #9DE0E8;
    --hl-bg: #4A3E14;
    --hl-ink: #FFE9A3;
    --shadow: 0 2px 16px rgba(0, 0, 0, 0.35);
  }}

  * {{ box-sizing: border-box; }}
  html {{ scroll-behavior: smooth; }}
  body {{
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", "Segoe UI", sans-serif;
    font-size: var(--font-size);
    line-height: 1.75;
    -webkit-font-smoothing: antialiased;
  }}

  /* Top Bar */
  .topbar {{
    position: sticky;
    top: 0;
    z-index: 40;
    height: 58px;
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    padding: 0 16px;
  }}
  .topbar-left {{
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
  }}
  .brand {{
    display: flex;
    align-items: center;
    gap: 8px;
    font-weight: 700;
    font-size: 15px;
    letter-spacing: -0.01em;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    cursor: pointer;
    border: none;
    background: transparent;
    color: var(--ink);
    padding: 0;
  }}
  .brand-dot {{
    width: 10px;
    height: 10px;
    border-radius: 3px;
    background: var(--accent);
    flex-shrink: 0;
  }}
  .topbar-right {{
    display: flex;
    align-items: center;
    gap: 6px;
    flex-shrink: 0;
  }}
  .icon-btn {{
    appearance: none;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--ink-soft);
    border-radius: 8px;
    padding: 6px 10px;
    font-size: 13px;
    font-weight: 500;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 5px;
    transition: background .15s, border-color .15s, color .15s;
    white-space: nowrap;
  }}
  .icon-btn:hover {{ background: var(--surface-soft); color: var(--ink); border-color: var(--accent); }}
  .icon-btn.active {{ background: var(--accent-soft); color: var(--accent); border-color: var(--accent); }}
  .menu-btn {{ display: none; }}

  /* Layout */
  .layout {{
    display: flex;
    min-height: calc(100vh - 58px);
  }}

  /* Sidebar */
  .sidebar {{
    width: var(--sidebar-w);
    flex-shrink: 0;
    background: var(--surface);
    border-right: 1px solid var(--border);
    position: sticky;
    top: 58px;
    height: calc(100vh - 58px);
    display: flex;
    flex-direction: column;
    overflow: hidden;
    z-index: 35;
  }}
  .side-head {{
    padding: 14px 14px 10px;
    border-bottom: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    gap: 10px;
  }}
  .progress-box {{
    display: flex;
    flex-direction: column;
    gap: 5px;
  }}
  .progress-row {{
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    color: var(--ink-soft);
    font-weight: 600;
  }}
  .progress-track {{
    height: 7px;
    background: var(--surface-soft);
    border-radius: 99px;
    overflow: hidden;
  }}
  .progress-fill {{
    height: 100%;
    background: var(--accent);
    width: 0%;
    border-radius: 99px;
    transition: width .25s ease;
  }}
  .search-input {{
    width: 100%;
    padding: 8px 11px;
    border: 1px solid var(--border);
    border-radius: 8px;
    background: var(--bg);
    color: var(--ink);
    font-size: 13px;
    outline: none;
  }}
  .search-input:focus {{ border-color: var(--accent); background: var(--surface); }}
  .filter-strip {{
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
    padding-bottom: 2px;
  }}
  .pill {{
    appearance: none;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--ink-soft);
    font-size: 12px;
    padding: 3px 9px;
    border-radius: 99px;
    cursor: pointer;
    white-space: nowrap;
    flex-shrink: 0;
  }}
  .pill.active {{
    background: var(--accent);
    color: var(--accent-ink);
    border-color: var(--accent);
  }}
  .side-list {{
    flex: 1;
    overflow-y: auto;
    padding: 8px 10px 24px;
  }}
  .stage-group {{ margin-bottom: 6px; }}
  .stage-toggle {{
    width: 100%;
    border: none;
    background: transparent;
    color: var(--ink-soft);
    font-size: 12px;
    font-weight: 700;
    padding: 8px 6px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    cursor: pointer;
    border-radius: 6px;
    text-align: left;
  }}
  .stage-toggle:hover {{ background: var(--surface-soft); color: var(--ink); }}
  .stage-count {{
    font-weight: 600;
    font-size: 11.5px;
    color: var(--ink-muted);
    background: var(--surface-soft);
    padding: 1px 6px;
    border-radius: 99px;
  }}
  .stage-items {{ display: flex; flex-direction: column; gap: 1px; margin-top: 2px; }}
  .stage-items.collapsed {{ display: none; }}
  .nav-item {{
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 6px 8px;
    border-radius: 7px;
    cursor: pointer;
    font-size: 13px;
    line-height: 1.35;
    color: var(--ink-soft);
    transition: background .12s, color .12s;
  }}
  .nav-item:hover {{ background: var(--surface-soft); color: var(--ink); }}
  .nav-item.active {{
    background: var(--accent-soft);
    color: var(--accent);
    font-weight: 600;
  }}
  .nav-chk {{
    width: 15px;
    height: 15px;
    flex-shrink: 0;
    accent-color: var(--accent);
    cursor: pointer;
  }}
  .nav-label {{
    flex: 1;
    min-width: 0;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }}
  .nav-star {{ font-size: 12px; color: #D98A1C; flex-shrink: 0; }}
  .side-foot {{
    padding: 10px 12px;
    border-top: 1px solid var(--border);
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
    background: var(--surface);
  }}
  .mini-btn {{
    flex: 1;
    min-width: 72px;
    font-size: 11.5px;
    padding: 5px 6px;
    border-radius: 6px;
    border: 1px solid var(--border);
    background: var(--bg);
    color: var(--ink-soft);
    cursor: pointer;
  }}
  .mini-btn:hover {{ border-color: var(--accent); color: var(--accent); }}

  /* Main content */
  .main {{
    flex: 1;
    min-width: 0;
    padding: 26px 28px 80px;
  }}
  .sheet {{
    max-width: 900px;
    margin: 0 auto 28px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
    padding: 32px 34px 36px;
  }}
  .lesson-meta {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    margin-bottom: 10px;
  }}
  .badge {{
    font-size: 12px;
    font-weight: 600;
    padding: 2px 9px;
    border-radius: 99px;
    background: var(--accent-soft);
    color: var(--accent);
  }}
  .tag-chip {{
    font-size: 11.5px;
    padding: 2px 8px;
    border-radius: 99px;
    border: 1px solid var(--border);
    color: var(--ink-soft);
  }}
  .lesson-title {{
    font-size: 1.7em;
    line-height: 1.3;
    letter-spacing: -0.02em;
    margin: 4px 0 18px;
    padding-bottom: 14px;
    border-bottom: 1px solid var(--border);
    color: var(--ink);
  }}

  /* Prose styles */
  .prose h2 {{
    font-size: 1.24em;
    margin: 26px 0 10px;
    padding-left: 10px;
    border-left: 3px solid var(--accent);
    line-height: 1.35;
  }}
  .prose h3 {{
    font-size: 1.07em;
    margin: 20px 0 8px;
    color: var(--ink);
  }}
  .prose h4 {{
    font-size: 0.98em;
    margin: 14px 0 6px;
    color: var(--ink-soft);
  }}
  .prose p {{ margin: 8px 0 12px; }}
  .prose ul, .prose ol {{
    margin: 6px 0 14px;
    padding-left: 22px;
  }}
  .prose li {{ margin: 5px 0; }}
  .prose li.task-item {{ list-style: none; margin-left: -20px; }}
  .prose li.task-item label {{ display: flex; align-items: flex-start; gap: 8px; cursor: pointer; }}
  .prose li.task-item input {{ margin-top: 6px; accent-color: var(--accent); }}
  .prose hr {{
    border: none;
    border-top: 1px dashed var(--border);
    margin: 24px 0;
  }}
  .prose strong {{ color: var(--ink); font-weight: 700; }}
  .prose em {{ color: var(--ink-soft); font-style: italic; }}
  .prose a.toc-link {{
    color: var(--accent);
    text-decoration: none;
    border-bottom: 1px solid transparent;
  }}
  .prose a.toc-link:hover {{ border-bottom-color: var(--accent); }}

  /* Inline code & optional speakable highlight */
  code.ex-code {{
    font-family: "SF Mono", ui-monospace, Consolas, Menlo, "PingFang SC", monospace;
    font-size: 0.9em;
    background: var(--code-bg);
    color: var(--code-ink);
    padding: 1.5px 6px;
    border-radius: 5px;
    word-break: normal;
    overflow-wrap: break-word;
  }}
  code.ex-code strong.code-hl {{
    background: var(--hl-bg);
    color: var(--hl-ink);
    padding: 0 3px;
    border-radius: 3px;
    font-weight: 700;
  }}
  html[data-speak="on"] code.speakable {{
    cursor: pointer;
    position: relative;
    transition: box-shadow .15s, background .15s;
  }}
  html[data-speak="on"] code.speakable:hover {{
    box-shadow: 0 0 0 1.5px var(--accent);
    background: var(--accent-soft);
  }}
  html[data-speak="on"] code.speakable::after {{
    content: "🔊";
    font-size: 10px;
    margin-left: 3px;
    opacity: 0.45;
  }}
  .speaking {{
    box-shadow: 0 0 0 2px var(--accent) !important;
    background: var(--accent-soft) !important;
  }}

  /* Code blocks */
  .pre-wrap {{
    position: relative;
    margin: 12px 0 16px;
  }}
  .code-lang {{
    position: absolute;
    top: 7px;
    right: 10px;
    font-size: 11px;
    color: var(--ink-muted);
    text-transform: uppercase;
    letter-spacing: 0.04em;
  }}
  .pre-wrap pre {{
    margin: 0;
    padding: 14px 16px;
    border-radius: 9px;
    background: var(--code-bg);
    border: 1px solid var(--border);
    overflow-x: auto;
    font-size: 0.87em;
    line-height: 1.6;
    color: var(--ink);
  }}
  .pre-wrap pre code {{ font-family: "SF Mono", ui-monospace, Consolas, Menlo, monospace; }}

  /* Tables */
  .table-wrap {{
    width: 100%;
    overflow-x: auto;
    margin: 12px 0 18px;
    border: 1px solid var(--border);
    border-radius: 9px;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 0.91em;
    line-height: 1.55;
  }}
  th {{
    background: var(--surface-soft);
    color: var(--ink);
    font-weight: 700;
    padding: 8px 10px;
    border-bottom: 1px solid var(--border);
    white-space: normal;
  }}
  td {{
    padding: 8px 10px;
    border-bottom: 1px solid var(--border);
    vertical-align: top;
  }}
  tr:last-child td {{ border-bottom: none; }}
  tr:nth-child(even) td {{ background: rgba(127, 140, 153, 0.04); }}

  /* Callouts */
  .callout {{
    border-left: 3.5px solid var(--tip-border);
    background: var(--tip-bg);
    padding: 11px 16px;
    border-radius: 0 9px 9px 0;
    margin: 14px 0 16px;
  }}
  .callout > *:first-child {{ margin-top: 0; }}
  .callout > *:last-child {{ margin-bottom: 0; }}
  .callout-warn {{
    border-left-color: var(--warn-border);
    background: var(--warn-bg);
    color: var(--warn-ink);
  }}
  .callout-warn strong {{ color: var(--warn-ink); }}
  .callout-milestone {{
    border-left-color: var(--ok-border);
    background: var(--ok-bg);
    color: var(--ok-ink);
  }}
  .callout-milestone strong {{ color: var(--ok-ink); }}

  /* Lesson Footer Actions */
  .lesson-actions {{
    margin-top: 28px;
    padding-top: 18px;
    border-top: 1px solid var(--border);
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
  }}
  .act-group {{ display: flex; flex-wrap: wrap; gap: 8px; }}
  .primary-btn {{
    appearance: none;
    border: 1px solid var(--accent);
    background: var(--accent);
    color: var(--accent-ink);
    font-weight: 600;
    font-size: 13.5px;
    padding: 8px 16px;
    border-radius: 8px;
    cursor: pointer;
    transition: opacity .15s;
  }}
  .primary-btn:hover {{ opacity: 0.9; }}
  .primary-btn.done {{
    background: var(--ok-bg);
    color: var(--ok-ink);
    border-color: var(--ok-border);
  }}
  .ghost-btn {{
    appearance: none;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--ink);
    font-size: 13.5px;
    font-weight: 500;
    padding: 8px 14px;
    border-radius: 8px;
    cursor: pointer;
  }}
  .ghost-btn:hover:not(:disabled) {{ border-color: var(--accent); color: var(--accent); }}
  .ghost-btn:disabled {{ opacity: 0.4; cursor: not-allowed; }}

  .empty-state {{
    max-width: 520px;
    margin: 60px auto;
    text-align: center;
    color: var(--ink-soft);
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 36px 24px;
  }}
  .toast {{
    position: fixed;
    bottom: 22px;
    right: 22px;
    z-index: 60;
    background: var(--ink);
    color: var(--surface);
    padding: 9px 16px;
    border-radius: 8px;
    font-size: 13px;
    opacity: 0;
    transform: translateY(10px);
    transition: opacity .2s, transform .2s;
    pointer-events: none;
  }}
  .toast.show {{ opacity: 1; transform: translateY(0); }}

  /* Backdrop for mobile sidebar */
  .backdrop {{
    display: none;
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.35);
    z-index: 30;
  }}
  .backdrop.show {{ display: block; }}

  /* Search banner */
  .search-banner {{
    max-width: 820px;
    margin: 0 auto 14px;
    font-size: 13px;
    color: var(--ink-soft);
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 14px;
    background: var(--accent-soft);
    border-radius: 8px;
  }}

  @media (max-width: 900px) {{
    .menu-btn {{ display: inline-flex; }}
    .sidebar {{
      position: fixed;
      top: 58px;
      left: 0;
      transform: translateX(-100%);
      transition: transform .22s ease;
      box-shadow: var(--shadow);
      max-width: 86vw;
    }}
    .sidebar.open {{ transform: translateX(0); }}
    .main {{ padding: 14px 12px 72px; }}
    .sheet {{ padding: 20px 18px 26px; border-radius: 10px; }}
    .lesson-title {{ font-size: 1.38em; }}
    .hide-sm {{ display: none; }}
  }}

  @media print {{
    @page {{ margin: 14mm; }}
    body {{ background: #fff !important; color: #111 !important; font-size: 10.5pt !important; }}
    .topbar, .sidebar, .backdrop, .lesson-actions, .toast, .search-banner {{ display: none !important; }}
    .layout {{ display: block; }}
    .main {{ padding: 0 !important; }}
    .sheet {{
      max-width: 100% !important;
      border: none !important;
      box-shadow: none !important;
      padding: 0 !important;
      margin: 0 0 18pt !important;
      page-break-after: always;
    }}
    .sheet:last-child {{ page-break-after: auto; }}
    .table-wrap {{ overflow: visible !important; }}
    code.ex-code::after {{ display: none !important; }}
  }}
</style>
</head>
<body>

<header class="topbar">
  <div class="topbar-left">
    <button class="icon-btn menu-btn" id="menuBtn" aria-label="打开目录">☰ 目录</button>
    <button class="brand" id="homeBtn" title="返回导读与总目录">
      <span class="brand-dot"></span>
      <span>英语零基础到职场精通 · 1–72 课（美式）</span>
    </button>
  </div>
  <div class="topbar-right">
    <button class="icon-btn" id="modeBtn" title="切换单课模式或全文连续浏览">全文模式</button>
    <button class="icon-btn hide-sm" id="speakToggleBtn" title="开启后点击英文例句可朗读（需浏览器自带语音）">🔊 朗读</button>
    <button class="icon-btn hide-sm" id="fontDownBtn" title="缩小字号">A-</button>
    <button class="icon-btn hide-sm" id="fontUpBtn" title="放大字号">A+</button>
    <button class="icon-btn hide-sm" id="printBtn" title="打印或另存为 PDF">🖨 PDF</button>
    <button class="icon-btn" id="themeBtn" title="切换亮色 / 暗色模式">🌙</button>
  </div>
</header>

<div class="backdrop" id="backdrop"></div>

<div class="layout">
  <aside class="sidebar" id="sidebar">
    <div class="side-head">
      <div class="progress-box">
        <div class="progress-row">
          <span>学习进度</span>
          <span id="progressText">0 / 72 课 (0%)</span>
        </div>
        <div class="progress-track"><div class="progress-fill" id="progressFill"></div></div>
      </div>
      <input type="search" class="search-input" id="searchInput" placeholder="搜索全部 72 课（如 cache / 音标 / 阅读 / FCA）" />
      <div class="filter-strip" id="filterStrip">
        <button class="pill active" data-filter="all">全部</button>
        <button class="pill" data-filter="todo">未学</button>
        <button class="pill" data-filter="fav">收藏</button>
        <button class="pill" data-filter="发音">发音</button>
        <button class="pill" data-filter="语法">语法</button>
        <button class="pill" data-filter="阅读">阅读</button>
        <button class="pill" data-filter="词汇">词汇</button>
        <button class="pill" data-filter="软件">软件</button>
        <button class="pill" data-filter="外贸">外贸</button>
        <button class="pill" data-filter="出国">出国</button>
        <button class="pill" data-filter="职场">职场</button>
        <button class="pill" data-filter="补漏">补漏</button>
      </div>
    </div>
    <nav class="side-list" id="sideList" aria-label="课程目录"></nav>
    <div class="side-foot">
      <button class="mini-btn" id="exportBtn" title="导出学习进度 JSON 备份">导出进度</button>
      <button class="mini-btn" id="importBtn" title="从 JSON 文件恢复学习进度">导入进度</button>
      <button class="mini-btn" id="resetBtn" title="清空已学与收藏记录">重置</button>
      <input type="file" id="importFile" accept=".json" hidden />
    </div>
  </aside>

  <main class="main" id="main"></main>
</div>

<div class="toast" id="toast"></div>

<script>
const LESSONS = {data_json};
const STAGES = {stages_json};
const TOTAL_LESSONS = LESSONS.filter(x => x.num > 0).length;
const STORE_KEY = "eng_course_72_state_v1";

const defaultState = {{
  done: {{}},
  fav: {{}},
  current: "overview",
  mode: "single",
  theme: "light",
  fontSize: 15.5,
  speak: false,
  collapsed: {{}},
}};

function loadState() {{
  try {{
    const raw = localStorage.getItem(STORE_KEY) || localStorage.getItem("eng_course_70_state_v1") || localStorage.getItem("eng_course_66_state_v1") || localStorage.getItem("eng_course_58_state_v1");
    if (!raw) return {{ ...defaultState }};
    return {{ ...defaultState, ...JSON.parse(raw) }};
  }} catch (e) {{
    return {{ ...defaultState }};
  }}
}}

const state = loadState();
let activeFilter = "all";
let searchQuery = "";

function saveState() {{
  try {{ localStorage.setItem(STORE_KEY, JSON.stringify(state)); }} catch (e) {{}}
}}

function toast(msg) {{
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.add("show");
  clearTimeout(toast._t);
  toast._t = setTimeout(() => el.classList.remove("show"), 2000);
}}

function applyThemeAndPrefs() {{
  document.documentElement.setAttribute("data-theme", state.theme);
  document.documentElement.style.setProperty("--font-size", state.fontSize + "px");
  document.documentElement.setAttribute("data-speak", state.speak ? "on" : "off");
  document.getElementById("themeBtn").textContent = state.theme === "dark" ? "☀️" : "🌙";
  document.getElementById("modeBtn").textContent = state.mode === "single" ? "全文模式" : "单课模式";
  document.getElementById("modeBtn").classList.toggle("active", state.mode === "all");
  const sb = document.getElementById("speakToggleBtn");
  if (!("speechSynthesis" in window)) {{
    sb.style.display = "none";
  }} else {{
    sb.classList.toggle("active", state.speak);
    sb.textContent = state.speak ? "🔊 朗读开" : "🔊 朗读";
  }}
}}

function filteredLessons() {{
  const q = searchQuery.trim().toLowerCase();
  return LESSONS.filter(item => {{
    if (q && !item.search.includes(q)) return false;
    if (activeFilter === "all") return true;
    if (activeFilter === "todo") return item.num > 0 && !state.done[item.id];
    if (activeFilter === "fav") return !!state.fav[item.id];
    return item.tags.includes(activeFilter);
  }});
}}

function updateProgress() {{
  const count = LESSONS.filter(x => x.num > 0 && state.done[x.id]).length;
  const pct = Math.round((count / TOTAL_LESSONS) * 100);
  document.getElementById("progressText").textContent = `${{count}} / ${{TOTAL_LESSONS}} 课 (${{pct}}%)`;
  document.getElementById("progressFill").style.width = pct + "%";
}}

function renderSidebar() {{
  const listEl = document.getElementById("sideList");
  const visible = filteredLessons();
  const visibleIds = new Set(visible.map(x => x.id));
  const isFiltering = !!(searchQuery.trim() || activeFilter !== "all");

  if (!visible.length) {{
    listEl.innerHTML = '<div style="padding:18px 8px;text-align:center;font-size:13px;color:var(--ink-muted)">没有匹配的课程</div>';
    return;
  }}

  const parts = [];
  for (const st of STAGES) {{
    const stageItems = LESSONS.filter(x => x.stage === st.id && visibleIds.has(x.id));
    if (!stageItems.length) continue;
    const totalInStage = LESSONS.filter(x => x.stage === st.id && x.num > 0).length;
    const doneInStage = LESSONS.filter(x => x.stage === st.id && x.num > 0 && state.done[x.id]).length;
    const isCollapsed = !isFiltering && !!state.collapsed[st.id];
    const badge = st.id === 0 ? "总览" : `${{doneInStage}}/${{totalInStage}}`;

    parts.push(`<div class="stage-group">
      <button class="stage-toggle" data-stage="${{st.id}}">
        <span>${{isCollapsed ? "▸" : "▾"}} ${{st.name}}</span>
        <span class="stage-count">${{badge}}</span>
      </button>
      <div class="stage-items${{isCollapsed ? " collapsed" : ""}}">
        ${{stageItems.map(item => `
          <div class="nav-item${{state.mode === "single" && state.current === item.id ? " active" : ""}}" data-id="${{item.id}}">
            ${{item.num > 0 ? `<input type="checkbox" class="nav-chk" data-chk="${{item.id}}" ${{state.done[item.id] ? "checked" : ""}} aria-label="标记已完成" />` : `<span style="width:15px;text-align:center;font-size:12px">📘</span>`}}
            <span class="nav-label" title="${{item.title}}">${{item.num === 0 ? item.shortTitle : `第 ${{item.num}} 课 · ${{item.shortTitle}}`}}</span>
            ${{state.fav[item.id] ? `<span class="nav-star">★</span>` : ""}}
          </div>
        `).join("")}}
      </div>
    </div>`);
  }}
  listEl.innerHTML = parts.join("");
}}

function renderLessonCard(item, showNavButtons) {{
  const idx = LESSONS.findIndex(x => x.id === item.id);
  const prev = idx > 0 ? LESSONS[idx - 1] : null;
  const next = idx < LESSONS.length - 1 ? LESSONS[idx + 1] : null;
  const isDone = !!state.done[item.id];
  const isFav = !!state.fav[item.id];
  const tagsHtml = item.tags.map(t => `<span class="tag-chip">${{t}}</span>`).join("");

  return `<article class="sheet" id="card-${{item.id}}">
    <div class="lesson-meta">
      <span class="badge">${{item.stageName}}</span>
      <span class="badge" style="background:var(--surface-soft);color:var(--ink-soft)">${{item.level}}</span>
      ${{tagsHtml}}
    </div>
    <h1 class="lesson-title">${{item.titleHtml}}</h1>
    <div class="prose">${{item.html}}</div>
    <div class="lesson-actions">
      <div class="act-group">
        ${{item.num > 0 ? `<button class="primary-btn${{isDone ? " done" : ""}}" data-toggle-done="${{item.id}}">${{isDone ? "✓ 已完成本课" : "标记本课已完成"}}</button>` : ""}}
        <button class="ghost-btn" data-toggle-fav="${{item.id}}">${{isFav ? "★ 已收藏" : "☆ 收藏"}}</button>
      </div>
      ${{showNavButtons ? `<div class="act-group">
        <button class="ghost-btn" data-go="${{prev ? prev.id : ""}}" ${{prev ? "" : "disabled"}}>← 上一课</button>
        <button class="ghost-btn" data-go="${{next ? next.id : ""}}" ${{next ? "" : "disabled"}}>下一课 →</button>
      </div>` : ""}}
    </div>
  </article>`;
}}

function renderMain(scrollTop = false) {{
  const main = document.getElementById("main");
  const visible = filteredLessons();

  let banner = "";
  if (searchQuery.trim() || activeFilter !== "all") {{
    banner = `<div class="search-banner">
      <span>筛选结果：共找到 <strong>${{visible.length}}</strong> 条${{searchQuery.trim() ? `（关键词：“${{searchQuery.replace(/[<>&]/g, "")}}”）` : ""}}</span>
      <button class="pill" id="clearFilterBtn">清除筛选</button>
    </div>`;
  }}

  if (!visible.length) {{
    main.innerHTML = banner + '<div class="empty-state"><h3>没有找到相关内容</h3><p>试试换个关键词，例如 <code>FOB</code>、<code>bug</code>、<code>时区</code>、<code>there is</code>。</p></div>';
    return;
  }}

  if (state.mode === "all") {{
    main.innerHTML = banner + visible.map(item => renderLessonCard(item, false)).join("");
    if (scrollTop) window.scrollTo({{ top: 0 }});
  }} else {{
    let target = LESSONS.find(x => x.id === state.current) || LESSONS[0];
    if (!visible.some(x => x.id === target.id)) {{
      target = visible[0];
      state.current = target.id;
    }}
    main.innerHTML = banner + renderLessonCard(target, true);
    if (scrollTop) window.scrollTo({{ top: 0, behavior: "smooth" }});
  }}
}}

function jumpTo(id) {{
  state.current = id;
  if (state.mode === "all") {{
    const el = document.getElementById("card-" + id);
    if (el) el.scrollIntoView({{ behavior: "smooth", block: "start" }});
  }} else {{
    const item = LESSONS.find(x => x.id === id);
    if (item) state.collapsed[item.stage] = false;
    renderMain(true);
  }}
  saveState();
  renderSidebar();
  closeDrawer();
  history.replaceState(null, "", "#" + id);
}}

function openDrawer() {{
  document.getElementById("sidebar").classList.add("open");
  document.getElementById("backdrop").classList.add("show");
}}
function closeDrawer() {{
  document.getElementById("sidebar").classList.remove("open");
  document.getElementById("backdrop").classList.remove("show");
}}

function speakText(text, el) {{
  if (!state.speak || !("speechSynthesis" in window)) return;
  try {{
    window.speechSynthesis.cancel();
    document.querySelectorAll(".speaking").forEach(x => x.classList.remove("speaking"));
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = "en-US";
    utter.rate = 0.92;
    el.classList.add("speaking");
    utter.onend = () => el.classList.remove("speaking");
    utter.onerror = () => el.classList.remove("speaking");
    window.speechSynthesis.speak(utter);
  }} catch (e) {{}}
}}

// Events
document.getElementById("menuBtn").addEventListener("click", openDrawer);
document.getElementById("backdrop").addEventListener("click", closeDrawer);
document.getElementById("homeBtn").addEventListener("click", () => {{
  activeFilter = "all"; searchQuery = "";
  document.getElementById("searchInput").value = "";
  document.querySelectorAll("#filterStrip .pill").forEach(p => p.classList.toggle("active", p.dataset.filter === "all"));
  state.mode = "single";
  jumpTo("overview");
}});

document.getElementById("modeBtn").addEventListener("click", () => {{
  state.mode = state.mode === "single" ? "all" : "single";
  saveState(); applyThemeAndPrefs(); renderSidebar(); renderMain(true);
  toast(state.mode === "all" ? "已切换至全文连续浏览（方便搜索与打印）" : "已切换至单课专注模式");
}});

document.getElementById("themeBtn").addEventListener("click", () => {{
  state.theme = state.theme === "dark" ? "light" : "dark";
  saveState(); applyThemeAndPrefs();
}});

document.getElementById("speakToggleBtn").addEventListener("click", () => {{
  state.speak = !state.speak;
  if (!state.speak && "speechSynthesis" in window) window.speechSynthesis.cancel();
  saveState(); applyThemeAndPrefs();
  toast(state.speak ? "已开启点击英文朗读" : "已关闭点击朗读");
}});

document.getElementById("fontDownBtn").addEventListener("click", () => {{
  state.fontSize = Math.max(13, state.fontSize - 1);
  saveState(); applyThemeAndPrefs();
}});
document.getElementById("fontUpBtn").addEventListener("click", () => {{
  state.fontSize = Math.min(20, state.fontSize + 1);
  saveState(); applyThemeAndPrefs();
}});
document.getElementById("printBtn").addEventListener("click", () => {{
  const prevMode = state.mode;
  state.mode = "all";
  renderMain(false);
  setTimeout(() => {{
    window.print();
    state.mode = prevMode;
    renderMain(false);
    applyThemeAndPrefs();
  }}, 120);
}});

document.getElementById("searchInput").addEventListener("input", e => {{
  searchQuery = e.target.value;
  renderSidebar();
  renderMain(false);
}});

document.getElementById("filterStrip").addEventListener("click", e => {{
  const btn = e.target.closest(".pill");
  if (!btn) return;
  activeFilter = btn.dataset.filter;
  document.querySelectorAll("#filterStrip .pill").forEach(p => p.classList.toggle("active", p === btn));
  renderSidebar();
  renderMain(true);
}});

document.getElementById("sideList").addEventListener("click", e => {{
  const stBtn = e.target.closest(".stage-toggle");
  if (stBtn) {{
    const sid = stBtn.dataset.stage;
    state.collapsed[sid] = !state.collapsed[sid];
    saveState(); renderSidebar();
    return;
  }}
  const chk = e.target.closest(".nav-chk");
  if (chk) {{
    e.stopPropagation();
    const id = chk.dataset.chk;
    state.done[id] = chk.checked;
    saveState(); updateProgress(); renderSidebar();
    if (state.current === id) renderMain(false);
    return;
  }}
  const nav = e.target.closest(".nav-item");
  if (nav) jumpTo(nav.dataset.id);
}});

document.getElementById("main").addEventListener("click", e => {{
  const clearBtn = e.target.closest("#clearFilterBtn");
  if (clearBtn) {{
    activeFilter = "all"; searchQuery = "";
    document.getElementById("searchInput").value = "";
    document.querySelectorAll("#filterStrip .pill").forEach(p => p.classList.toggle("active", p.dataset.filter === "all"));
    renderSidebar(); renderMain(true);
    return;
  }}
  const jump = e.target.closest("[data-jump]");
  if (jump) {{
    e.preventDefault();
    jumpTo(jump.dataset.jump);
    return;
  }}
  const doneBtn = e.target.closest("[data-toggle-done]");
  if (doneBtn) {{
    const id = doneBtn.dataset.toggleDone;
    state.done[id] = !state.done[id];
    saveState(); updateProgress(); renderSidebar(); renderMain(false);
    toast(state.done[id] ? "棒！本课已打卡完成" : "已取消完成标记");
    return;
  }}
  const favBtn = e.target.closest("[data-toggle-fav]");
  if (favBtn) {{
    const id = favBtn.dataset.toggleFav;
    state.fav[id] = !state.fav[id];
    saveState(); renderSidebar(); renderMain(false);
    toast(state.fav[id] ? "已加入收藏" : "已取消收藏");
    return;
  }}
  const goBtn = e.target.closest("[data-go]");
  if (goBtn && goBtn.dataset.go) {{
    jumpTo(goBtn.dataset.go);
    return;
  }}
  const speakEl = e.target.closest("code.speakable");
  if (speakEl && state.speak) {{
    speakText(speakEl.dataset.speak, speakEl);
  }}
}});

// Export / Import / Reset progress
document.getElementById("exportBtn").addEventListener("click", () => {{
  const blob = new Blob([JSON.stringify({{ done: state.done, fav: state.fav }}, null, 2)], {{ type: "application/json" }});
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "english_course_progress.json";
  a.click();
  URL.revokeObjectURL(a.href);
  toast("进度已导出为 JSON 备份");
}});
document.getElementById("importBtn").addEventListener("click", () => document.getElementById("importFile").click());
document.getElementById("importFile").addEventListener("change", e => {{
  const file = e.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {{
    try {{
      const obj = JSON.parse(reader.result);
      if (obj.done) state.done = obj.done;
      if (obj.fav) state.fav = obj.fav;
      saveState(); updateProgress(); renderSidebar(); renderMain(false);
      toast("进度导入成功！");
    }} catch (err) {{
      toast("JSON 文件格式不对");
    }}
  }};
  reader.readAsText(file);
  e.target.value = "";
}});
document.getElementById("resetBtn").addEventListener("click", () => {{
  if (confirm("确定清空所有已学打卡与收藏记录吗？")) {{
    state.done = {{}};
    state.fav = {{}};
    saveState(); updateProgress(); renderSidebar(); renderMain(false);
    toast("已重置全部进度");
  }}
}});

// Keyboard navigation in single-lesson mode
document.addEventListener("keydown", e => {{
  if (state.mode !== "single") return;
  if (["INPUT", "TEXTAREA"].includes(document.activeElement.tagName)) return;
  const idx = LESSONS.findIndex(x => x.id === state.current);
  if (e.key === "ArrowLeft" && idx > 0) jumpTo(LESSONS[idx - 1].id);
  if (e.key === "ArrowRight" && idx < LESSONS.length - 1) jumpTo(LESSONS[idx + 1].id);
}});

// Init
const hashId = location.hash.replace("#", "");
if (hashId && LESSONS.some(x => x.id === hashId)) {{
  state.current = hashId;
}}
applyThemeAndPrefs();
updateProgress();
renderSidebar();
renderMain(false);
</script>
</body>
</html>
"""
    OUT_HTML.write_text(html_doc, encoding="utf-8")


def main():
    all_lessons = []
    stages_meta = []
    for fname, sid, sname, badge, level in STAGES:
        text = (SRC / fname).read_text(encoding="utf-8")
        stages_meta.append({"id": sid, "name": sname, "badge": badge, "level": level})
        all_lessons.extend(parse_stage_lessons(text, sid, sname, badge, level))

    # Sanity check: exactly 1 overview + 72 lessons
    lesson_nums = [x["num"] for x in all_lessons if x["num"] > 0]
    assert lesson_nums == list(range(1, 73)), f"Expected lessons 1..72, got {lesson_nums}"

    build_combined_markdown(STAGES)
    build_html(all_lessons, stages_meta)

    print(f"OK! Total items: {len(all_lessons)} (overview + {len(lesson_nums)} lessons)")
    print(f"MD  : {OUT_MD} ({OUT_MD.stat().st_size:,} bytes)")
    print(f"HTML: {OUT_HTML} ({OUT_HTML.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
