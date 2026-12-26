# -*- coding: utf-8 -*-
"""
Zero-dependency compiler:
1. Merges modules/*.md in order into one complete Markdown document.
2. Validates all 68 lessons exist in exact sequence (1..68).
3. Compiles into one self-contained, offline-ready, mobile-friendly interactive HTML.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MODULES_DIR = BASE_DIR / "modules"
OUT_MD = BASE_DIR / "Redis与后端开发零基础到精通完整教程（全68课）.md"
OUT_HTML = BASE_DIR / "Redis与后端开发零基础到精通完整教程（全68课）.html"

MODULE_ORDER = [
    "00_frontmatter.md",
    "01_stage0_foundations.md",
    "02_stage1_mysql_docker.md",
    "03_stage2_lang_web_sec.md",
    "04_stage3_redis_intro.md",
    "05_stage4_redis_structures.md",
    "06_stage5_redis_code.md",
    "07_stage6_redis_internals.md",
    "08_stage7_redis_ops.md",
    "09_stage8_distributed.md",
    "10_stage9_deploy_ai.md",
    "11_stage10_algo.md",
    "12_stage11_project_job.md",
    "13_appendices.md",
]


def merge_modules() -> str:
    parts = []
    for name in MODULE_ORDER:
        p = MODULES_DIR / name
        if not p.exists():
            raise FileNotFoundError(f"Missing module: {p}")
        parts.append(p.read_text(encoding="utf-8").strip())
    merged = "\n\n---\n\n".join(parts) + "\n"
    OUT_MD.write_text(merged, encoding="utf-8")
    return merged


def validate_lessons(md_text: str) -> list[int]:
    nums = [int(m.group(1)) for m in re.finditer(r"^### 第\s*(\d+)\s*课[：:]", md_text, flags=re.M)]
    expected = list(range(1, 69))
    if nums != expected:
        missing = sorted(set(expected) - set(nums))
        dupes = sorted({n for n in nums if nums.count(n) > 1})
        raise ValueError(f"Lesson sequence error! found={len(nums)}, missing={missing}, dupes={dupes}")
    return nums


# ---------------------------------------------------------------------------
# Single-pass syntax highlighter (no external CDN, no double-matching bugs)
# ---------------------------------------------------------------------------
LANG_KEYWORDS = {
    "java": r"\b(?:public|private|protected|static|final|class|interface|extends|implements|new|return|if|else|for|while|do|try|catch|finally|throw|throws|import|package|void|int|long|double|boolean|byte|char|short|float|true|false|null|this|super|var)\b",
    "go": r"\b(?:package|import|func|type|struct|interface|map|chan|var|const|return|if|else|for|range|switch|case|default|defer|go|select|break|continue|true|false|nil|error|int|int64|uint64|string|bool|byte)\b",
    "python": r"\b(?:def|class|return|if|elif|else|for|while|in|not|and|or|is|None|True|False|try|except|finally|raise|with|as|import|from|async|await|lambda|pass|break|continue|self|dict|list|str|int|float|bool)\b",
    "sql": r"\b(?:CREATE|DATABASE|IF|NOT|EXISTS|DEFAULT|CHARACTER|SET|USE|TABLE|AUTO_INCREMENT|PRIMARY|KEY|UNIQUE|COMMENT|ENGINE|CHARSET|NULL|UNSIGNED|BIGINT|INT|TINYINT|VARCHAR|TEXT|DECIMAL|DOUBLE|DATETIME|CURRENT_TIMESTAMP|INSERT|INTO|VALUES|SELECT|FROM|WHERE|AND|OR|BETWEEN|LIKE|ORDER|BY|ASC|DESC|LIMIT|GROUP|HAVING|COUNT|SUM|AS|UPDATE|DELETE|JOIN|LEFT|INNER|ON|EXPLAIN|START|TRANSACTION|COMMIT|ROLLBACK|FOR)\b",
    "lua": r"\b(?:local|if|then|elseif|else|end|return|not|and|or|nil|true|false|for|do|while|function|tonumber|tostring|redis|call|KEYS|ARGV)\b",
    "bash": r"\b(?:sudo|docker|compose|exec|run|logs|ps|stop|down|up|git|init|add|commit|checkout|merge|push|pull|log|status|config|cd|ls|mkdir|cp|mv|rm|cat|less|tail|head|grep|echo|free|df|top|htop|ss|lsof|curl|ping|nslookup|dig|chmod|ssh|ssh-keygen|redis-cli|redis-server|redis-benchmark|k6|go|test|pwd|mysql|mysqldump|brew|apt|systemctl|crontab|nohup|tmux|newgrp|usermod|find|python3|python|pip|mvn|java|vm_stat|sysctl|source|export|locale)\b",
    "powershell": r"\b(?:Get-ChildItem|Get-Content|Select-String|Select-Object|Get-Process|Stop-Process|Get-PSDrive|Set-Content|Set-Location|Start-Job|Get-Job|Stop-Job|Remove-Job|Resolve-DnsName|Set-ExecutionPolicy|Out-Null|Remove-Item|New-Item|Where|mkdir|cd|docker|compose|exec|run|ping|nslookup|curl\.exe|netstat|findstr|winget|schtasks|chcp|wsl|redis-cli|redis-server|git|python|pip)\b",
    "yaml": r"^\s*[A-Za-z0-9_.-]+(?=\s*:)",
    "nginx": r"\b(?:upstream|server|listen|server_name|location|alias|expires|proxy_pass|proxy_set_header|proxy_connect_timeout|proxy_read_timeout|weight|max_fails|fail_timeout|reverse_proxy)\b",
    "javascript": r"\b(?:import|export|from|const|let|var|function|return|if|else|for|while|new|true|false|null|undefined|async|await)\b",
    "dockerfile": r"\b(?:FROM|AS|WORKDIR|COPY|RUN|ENV|EXPOSE|CMD|ENTRYPOINT)\b",
    "conf": r"\b(?:min-replicas-to-write|min-replicas-max-lag|appendfsync|appendonly|requirepass|maxmemory|maxmemory-policy|slowlog-log-slower-than|io-threads|aof-use-rdb-preamble|repl-diskless-sync)\b",
}

COMMENT_PATTERNS = {
    "java": r"//[^\n]*|/\*[\s\S]*?\*/",
    "go": r"//[^\n]*|/\*[\s\S]*?\*/",
    "javascript": r"//[^\n]*|/\*[\s\S]*?\*/",
    "python": r"#[^\n]*",
    "bash": r"#[^\n]*",
    "powershell": r"#[^\n]*",
    "yaml": r"#[^\n]*",
    "dockerfile": r"#[^\n]*",
    "nginx": r"#[^\n]*",
    "conf": r"#[^\n]*",
    "text": r"#[^\n]*",
    "sql": r"--[^\n]*|/\*[\s\S]*?\*/",
    "lua": r"--[^\n]*",
}

STRING_PAT = r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\''
NUMBER_PAT = r"\b\d+(?:\.\d+)?\b"


def highlight_code(code: str, lang: str) -> str:
    norm = (lang or "text").lower().strip()
    if norm in ("redis", "sh", "shell", "zsh"):
        dict_key = "bash" if norm != "redis" else "text"
    elif norm in ("ps1", "pwsh", "powershell"):
        dict_key = "powershell"
    elif norm in ("js",):
        dict_key = "javascript"
    elif norm in ("yml",):
        dict_key = "yaml"
    else:
        dict_key = norm

    if dict_key == "json":
        pat = re.compile(
            r'(?P<key>"(?:\\.|[^"\\])*"(?=\s*:))|(?P<str>"(?:\\.|[^"\\])*")|(?P<kw>\b(?:true|false|null)\b)|(?P<num>-?\b\d+(?:\.\d+)?\b)'
        )
        def repl_json(m: re.Match) -> str:
            for g, cls in (("key", "tok-key"), ("str", "tok-str"), ("kw", "tok-kw"), ("num", "tok-num")):
                val = m.group(g)
                if val is not None:
                    return f'<span class="{cls}">{html.escape(val)}</span>'
            return html.escape(m.group(0))
        out, pos = [], 0
        for m in pat.finditer(code):
            if m.start() > pos:
                out.append(html.escape(code[pos:m.start()]))
            out.append(repl_json(m))
            pos = m.end()
        if pos < len(code):
            out.append(html.escape(code[pos:]))
        return "".join(out)

    parts = []
    if dict_key in COMMENT_PATTERNS:
        parts.append(f"(?P<cmt>{COMMENT_PATTERNS[dict_key]})")
    if dict_key == "yaml":
        parts.append(f"(?P<key>{LANG_KEYWORDS['yaml']})")
        parts.append(f"(?P<str>{STRING_PAT})")
        parts.append(f"(?P<kw>\\b(?:true|false|yes|no|null)\\b)")
    else:
        parts.append(f"(?P<str>{STRING_PAT})")
        if dict_key in LANG_KEYWORDS:
            flags_hint = ""
            parts.append(f"(?P<kw>{LANG_KEYWORDS[dict_key]})")
    parts.append(f"(?P<num>{NUMBER_PAT})")

    flags = re.M if dict_key == "yaml" else (re.I if dict_key == "sql" else 0)
    pat = re.compile("|".join(parts), flags)

    out, pos = [], 0
    for m in pat.finditer(code):
        if m.start() > pos:
            out.append(html.escape(code[pos:m.start()]))
        matched = False
        for g, cls in (("cmt", "tok-cmt"), ("key", "tok-key"), ("str", "tok-str"), ("kw", "tok-kw"), ("num", "tok-num")):
            if g in m.groupdict() and m.group(g) is not None:
                out.append(f'<span class="{cls}">{html.escape(m.group(g))}</span>')
                matched = True
                break
        if not matched:
            out.append(html.escape(m.group(0)))
        pos = m.end()
    if pos < len(code):
        out.append(html.escape(code[pos:]))
    return "".join(out)


# ---------------------------------------------------------------------------
# Inline Markdown parser (protects inline code first)
# ---------------------------------------------------------------------------
def render_inline(text: str) -> str:
    tokens: list[str] = []

    def stash(html_snip: str) -> str:
        idx = len(tokens)
        tokens.append(html_snip)
        return f"\x00T{idx}\x00"

    # 1. Inline code (double-backtick CommonMark form first, then single-backtick)
    def code_repl(m: re.Match) -> str:
        return stash(f"<code>{html.escape(m.group(1))}</code>")
    text = re.sub(r"``\s*(`)\s*``", code_repl, text)
    text = re.sub(r"``\s*(.+?)\s*``", code_repl, text)
    text = re.sub(r"`([^`]+)`", code_repl, text)

    # 2. Markdown links [label](url)
    def link_repl(m: re.Match) -> str:
        label = html.escape(m.group(1))
        url = html.escape(m.group(2), quote=True)
        return stash(f'<a href="{url}" target="_blank" rel="noopener">{label}</a>')
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link_repl, text)

    # 3. Allow simple <br> tags used inside markdown table cells
    text = re.sub(r"<br\s*/?>", lambda _: stash("<br>"), text, flags=re.I)

    # 4. Escape remaining HTML safely
    text = html.escape(text)

    # 5. Bold and italic
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", text)

    # 6. Restore stashed inline tokens
    for i, tok in enumerate(tokens):
        text = text.replace(f"\x00T{i}\x00", tok)
    return text


def detect_lang_filter_tag(lang: str) -> str:
    l = (lang or "").lower().strip()
    if l in ("java", "go", "python"):
        return l
    return "all"


def render_code_block(code: str, lang: str) -> str:
    raw_lang = (lang or "text").strip()
    lower = raw_lang.lower()
    if lower == "diagram":
        return (
            '<div class="diagram-wrap">'
            '<div class="diagram-label">示意图</div>'
            f'<pre class="diagram-box">{html.escape(code.rstrip())}</pre>'
            "</div>"
        )
    filter_lang = detect_lang_filter_tag(lower)
    display_label = {
        "java": "Java",
        "go": "Go",
        "python": "Python",
        "sql": "SQL",
        "bash": "Shell (macOS / Linux)",
        "powershell": "PowerShell (Windows)",
        "lua": "Lua (Redis)",
        "yaml": "YAML",
        "nginx": "Nginx",
        "javascript": "JavaScript (k6)",
        "json": "JSON",
        "conf": "redis.conf",
        "dockerfile": "Dockerfile",
        "text": "Redis CLI / 文本",
    }.get(lower, raw_lang.upper())

    highlighted = highlight_code(code.rstrip("\n"), lower)
    return (
        f'<div class="code-card lang-{filter_lang}" data-lang="{filter_lang}">'
        '<div class="code-header">'
        f'<span class="code-lang"><span class="lang-dot dot-{html.escape(lower)}"></span>{html.escape(display_label)}</span>'
        '<button type="button" class="copy-btn" onclick="copyCode(this)" aria-label="复制代码">复制</button>'
        "</div>"
        f'<pre class="code-pre"><code>{highlighted}</code></pre>'
        "</div>"
    )


def render_table(lines: list[str]) -> str:
    if len(lines) < 2:
        return ""
    def split_row(row: str) -> list[str]:
        row = row.strip()
        if row.startswith("|"):
            row = row[1:]
        if row.endswith("|"):
            row = row[:-1]
        # Handle escaped pipe \| inside markdown cells
        cells = re.split(r"(?<!\\)\|", row)
        return [c.replace(r"\|", "|").strip() for c in cells]

    headers = split_row(lines[0])
    align_cells = split_row(lines[1])
    aligns = []
    for ac in align_cells:
        ac = ac.strip()
        if ac.startswith(":") and ac.endswith(":"):
            aligns.append("center")
        elif ac.endswith(":"):
            aligns.append("right")
        else:
            aligns.append("left")

    thead = "".join(
        f'<th style="text-align:{aligns[i] if i < len(aligns) else "left"}">{render_inline(h)}</th>'
        for i, h in enumerate(headers)
    )
    rows_html = []
    for rline in lines[2:]:
        cells = split_row(rline)
        tds = "".join(
            f'<td style="text-align:{aligns[i] if i < len(aligns) else "left"}">{render_inline(c)}</td>'
            for i, c in enumerate(cells)
        )
        rows_html.append(f"<tr>{tds}</tr>")
    return f'<div class="table-wrap"><table><thead><tr>{thead}</tr></thead><tbody>{"".join(rows_html)}</tbody></table></div>'


def render_blockquote(lines: list[str]) -> str:
    joined = "\n".join(lines).strip()
    kind = "note"
    if "⚠" in joined or "红线" in joined or "禁忌" in joined or "致命" in joined:
        kind = "warn"
    elif "🎯" in joined or "本课目标" in joined:
        kind = "goal"
    elif "🎉" in joined:
        kind = "celebrate"
    elif "💡" in joined or "💼" in joined or "口诀" in joined:
        kind = "tip"

    inner_html = render_blocks(lines)
    return f'<div class="callout callout-{kind}">{inner_html}</div>'


def parse_list(lines: list[str], start: int) -> tuple[str, int]:
    """Parse nested unordered/ordered lists by indentation."""
    def item_info(line: str):
        m_ul = re.match(r"^(\s*)[-*+]\s+(.*)$", line)
        if m_ul:
            return len(m_ul.group(1)), "ul", m_ul.group(2)
        m_ol = re.match(r"^(\s*)\d+\.\s+(.*)$", line)
        if m_ol:
            return len(m_ol.group(1)), "ol", m_ol.group(2)
        return None

    first = item_info(lines[start])
    assert first is not None
    base_indent, list_tag, _ = first
    out = [f"<{list_tag}>"]
    i = start
    n = len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            # peek next non-empty line
            j = i + 1
            while j < n and not lines[j].strip():
                j += 1
            if j < n:
                nxt = item_info(lines[j])
                if nxt is not None and nxt[0] >= base_indent:
                    i = j
                    continue
            break
        info = item_info(line)
        if info is None:
            break
        ind, tag, content = info
        if ind < base_indent:
            break
        if ind == base_indent and tag != list_tag:
            break
        if ind > base_indent:
            # shouldn't normally happen at top of loop without preceding li
            break
        item_parts = [render_inline(content)]
        i += 1
        # Collect sub-blocks: deeper list items or indented code/continuation
        while i < n:
            if not lines[i].strip():
                j = i + 1
                while j < n and not lines[j].strip():
                    j += 1
                if j < n:
                    nxt = item_info(lines[j])
                    if nxt is not None and nxt[0] > base_indent:
                        i = j
                        continue
                    if lines[j].startswith(" " * (base_indent + 2)) and lines[j].lstrip().startswith("```"):
                        i = j
                        continue
                break
            sub_info = item_info(lines[i])
            if sub_info is not None and sub_info[0] > base_indent:
                sub_html, i = parse_list(lines, i)
                item_parts.append(sub_html)
                continue
            # Indented fenced code block inside list item
            stripped = lines[i].lstrip()
            lead = len(lines[i]) - len(stripped)
            if lead >= base_indent + 2 and stripped.startswith("```"):
                lang = stripped[3:].strip()
                i += 1
                code_lines = []
                while i < n and not lines[i].lstrip().startswith("```"):
                    code_lines.append(lines[i][min(lead, len(lines[i]) - len(lines[i].lstrip())):] if lines[i].strip() else "")
                    i += 1
                if i < n:
                    i += 1
                item_parts.append(render_code_block("\n".join(code_lines), lang))
                continue
            if lead >= base_indent + 2 and sub_info is None:
                item_parts.append("<br>" + render_inline(stripped))
                i += 1
                continue
            break
        out.append(f"<li>{''.join(item_parts)}</li>")
    out.append(f"</{list_tag}>")
    return "".join(out), i


def render_blocks(lines: list[str]) -> str:
    out: list[str] = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Horizontal rule
        if re.match(r"^-{3,}$", stripped):
            out.append('<hr class="sep">')
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            i += 1
            code_lines = []
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            if i < n:
                i += 1
            out.append(render_code_block("\n".join(code_lines), lang))
            continue

        # <details> collapsible block
        if stripped.lower().startswith("<details"):
            summary_text = "点击展开查看解析"
            inner_lines = []
            i += 1
            while i < n and not lines[i].strip().lower().startswith("</details"):
                s = lines[i].strip()
                m_sum = re.match(r"<summary>(.*?)</summary>", s, flags=re.I)
                if m_sum:
                    summary_text = m_sum.group(1).strip()
                else:
                    inner_lines.append(lines[i])
                i += 1
            if i < n:
                i += 1
            inner_html = render_blocks(inner_lines)
            out.append(
                '<details class="answer-drawer">'
                f'<summary>{render_inline(summary_text)}</summary>'
                f'<div class="answer-body">{inner_html}</div>'
                "</details>"
            )
            continue

        # Headings (subheadings inside lessons/frontmatter)
        m_h = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if m_h:
            lvl = len(m_h.group(1))
            htxt = m_h.group(2).strip()
            if lvl == 4:
                out.append(f'<h4 class="sub-h4">{render_inline(htxt)}</h4>')
            elif lvl == 5:
                out.append(f'<h5 class="sub-h5">{render_inline(htxt)}</h5>')
            else:
                out.append(f'<h{lvl} class="doc-h{lvl}">{render_inline(htxt)}</h{lvl}>')
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            bq_lines = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            out.append(render_blockquote(bq_lines))
            continue

        # Markdown Table
        if "|" in line and i + 1 < n and re.match(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?\s*$", lines[i + 1]):
            tlines = [line, lines[i + 1]]
            i += 2
            while i < n and "|" in lines[i] and lines[i].strip():
                tlines.append(lines[i])
                i += 1
            out.append(render_table(tlines))
            continue

        # Lists
        if re.match(r"^\s*(?:[-*+]|\d+\.)\s+", line):
            lhtml, i = parse_list(lines, i)
            out.append(lhtml)
            continue

        # Paragraph
        para = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith("```")
                or nxt.startswith(">")
                or nxt.startswith("#")
                or nxt.lower().startswith("<details")
                or re.match(r"^-{3,}$", nxt)
                or re.match(r"^\s*(?:[-*+]|\d+\.)\s+", lines[i])
                or ("|" in lines[i] and i + 1 < n and re.match(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?\s*$", lines[i + 1]))
            ):
                break
            para.append(nxt)
            i += 1
        out.append(f'<p>{render_inline(" ".join(para))}</p>')

    return "\n".join(out)


def parse_document(md_text: str):
    """Split merged Markdown into frontmatter, 12 stages (68 lessons), and appendices."""
    lines = md_text.splitlines()
    stages = []
    appendices = []
    frontmatter_lines = []
    current_stage = None
    current_lesson = None
    current_app = None
    current_sub = None

    def flush_lesson():
        nonlocal current_lesson
        if current_lesson is not None and current_stage is not None:
            current_stage["lessons"].append(current_lesson)
            current_lesson = None

    def flush_stage():
        nonlocal current_stage
        flush_lesson()
        if current_stage is not None:
            stages.append(current_stage)
            current_stage = None

    def flush_sub():
        nonlocal current_sub
        if current_sub is not None and current_app is not None:
            current_app["subs"].append(current_sub)
            current_sub = None

    def flush_app():
        nonlocal current_app
        flush_sub()
        if current_app is not None:
            appendices.append(current_app)
            current_app = None

    for line in lines:
        sline = line.strip()
        m_stage = re.match(r"^##\s+(阶段\s*\d+[：:].*)$", sline)
        if m_stage:
            flush_app()
            flush_stage()
            st_title = m_stage.group(1).strip()
            st_num_m = re.match(r"阶段\s*(\d+)", st_title)
            st_num = int(st_num_m.group(1)) if st_num_m else len(stages)
            current_stage = {
                "num": st_num,
                "id": f"stage-{st_num}",
                "title": st_title,
                "intro_lines": [],
                "lessons": [],
            }
            continue

        m_app = re.match(r"^##\s+(附录\s*([A-Z])[：:].*)$", sline)
        if m_app:
            flush_stage()
            flush_app()
            letter = m_app.group(2)
            current_app = {
                "letter": letter,
                "id": f"appendix-{letter.lower()}",
                "title": m_app.group(1).strip(),
                "intro_lines": [],
                "subs": [],
            }
            continue

        if current_app is not None:
            m_sub = re.match(r"^###\s+(.*)$", sline)
            if m_sub:
                flush_sub()
                idx = len(current_app["subs"]) + 1
                current_sub = {
                    "id": f"appendix-{current_app['letter'].lower()}-{idx}",
                    "title": m_sub.group(1).strip(),
                    "lines": [],
                }
            elif current_sub is None:
                current_app["intro_lines"].append(line)
            else:
                current_sub["lines"].append(line)
            continue

        m_les = re.match(r"^###\s+第\s*(\d+)\s*课[：:]\s*(.*)$", sline)
        if m_les and current_stage is not None:
            flush_lesson()
            lnum = int(m_les.group(1))
            ltitle = m_les.group(2).strip()
            current_lesson = {
                "num": lnum,
                "id": f"lesson-{lnum}",
                "title": ltitle,
                "stage_num": current_stage["num"],
                "stage_title": current_stage["title"],
                "lines": [],
            }
            continue

        if current_stage is None:
            frontmatter_lines.append(line)
        elif current_lesson is None:
            current_stage["intro_lines"].append(line)
        else:
            current_lesson["lines"].append(line)

    flush_stage()
    flush_app()
    return frontmatter_lines, stages, appendices


def build_html(md_text: str) -> str:
    front_lines, stages, appendices = parse_document(md_text)
    all_lessons = [les for st in stages for les in st["lessons"]]
    total_lessons = len(all_lessons)

    # Render frontmatter HTML
    front_html = render_blocks(front_lines)

    # Build sidebar TOC and search index
    toc_parts = [
        '<div class="toc-group">',
        '  <a class="toc-front-link" href="#frontmatter" onclick="closeMobileToc()">📘 导读、路线图与黑话速查表</a>',
        "</div>",
    ]
    search_index = []
    main_parts = [
        f'<section id="frontmatter" class="front-card">{front_html}</section>'
    ]

    flat_idx = 0
    for st in stages:
        st_id = st["id"]
        st_title_esc = html.escape(st["title"])
        toc_lessons_html = []
        for les in st["lessons"]:
            lnum = les["num"]
            lid = les["id"]
            ltitle_esc = html.escape(les["title"])
            toc_lessons_html.append(
                f'<a class="toc-item" data-lesson="{lnum}" href="#{lid}" onclick="closeMobileToc()">'
                f'<span class="toc-check" onclick="event.preventDefault();event.stopPropagation();toggleDone({lnum})" title="标记完成"></span>'
                f'<span class="toc-num">{lnum:02d}</span>'
                f'<span class="toc-text">{ltitle_esc}</span>'
                "</a>"
            )
        toc_parts.append(
            f'<details class="toc-group" data-stage="{st["num"]}" open>'
            f'<summary class="toc-stage-head"><span>{st_title_esc}</span><span class="stage-count" id="stage-cnt-{st["num"]}">0/{len(st["lessons"])}</span></summary>'
            f'<div class="toc-list">{"".join(toc_lessons_html)}</div>'
            "</details>"
        )

        # Stage banner + intro
        intro_clean = [ln for ln in st["intro_lines"] if ln.strip() != "---"]
        intro_html = render_blocks(intro_clean) if intro_clean else ""
        main_parts.append(
            f'<div id="{st_id}" class="stage-banner">'
            f'<div class="stage-kicker">STAGE {st["num"]} · 共 {len(st["lessons"])} 课</div>'
            f'<h2>{st_title_esc}</h2>'
            f'<div class="stage-intro">{intro_html}</div>'
            "</div>"
        )

        for les in st["lessons"]:
            lnum = les["num"]
            lid = les["id"]
            ltitle = les["title"]
            body_clean = list(les["lines"])
            # Trim trailing horizontal rule separators
            while body_clean and (not body_clean[-1].strip() or body_clean[-1].strip() == "---"):
                body_clean.pop()

            # Extract time estimate & keywords for header badges
            joined_raw = "\n".join(body_clean)
            time_m = re.search(r"预计耗时\*\*[：:]\s*([^\s｜|]+(?:\s*[^\s｜|]+)?)", joined_raw)
            time_badge = time_m.group(1).strip() if time_m else "30 分钟"
            kw_m = re.search(r"核心词\*\*[：:]\s*([^\n]+)", joined_raw)
            kw_text = kw_m.group(1).strip() if kw_m else ""

            prev_btn = (
                f'<a class="nav-pill" href="#lesson-{all_lessons[flat_idx - 1]["num"]}">← 第 {all_lessons[flat_idx - 1]["num"]} 课</a>'
                if flat_idx > 0
                else '<a class="nav-pill" href="#frontmatter">← 返回导读</a>'
            )
            next_btn = (
                f'<a class="nav-pill nav-next" href="#lesson-{all_lessons[flat_idx + 1]["num"]}">第 {all_lessons[flat_idx + 1]["num"]} 课 →</a>'
                if flat_idx < total_lessons - 1
                else '<a class="nav-pill nav-next" href="#frontmatter">↑ 回到顶部总览</a>'
            )

            body_html = render_blocks(body_clean)
            main_parts.append(
                f'<article id="{lid}" class="lesson-card" data-lesson="{lnum}" data-stage="{st["num"]}">'
                '<header class="lesson-head">'
                '<div class="lesson-meta-row">'
                f'<span class="lesson-badge">第 {lnum} 课</span>'
                f'<span class="lesson-stage-pill">阶段 {st["num"]}</span>'
                f'<span class="lesson-time">⏱ {html.escape(time_badge)}</span>'
                f'<button type="button" class="done-btn" data-lesson="{lnum}" onclick="toggleDone({lnum})">○ 标记已学</button>'
                "</div>"
                f'<h3 class="lesson-title">{html.escape(ltitle)}</h3>'
                "</header>"
                f'<div class="lesson-body">{body_html}</div>'
                f'<footer class="lesson-foot">{prev_btn}{next_btn}</footer>'
                "</article>"
            )

            # Plain-text snippet for instant offline search (strip HTML tags FIRST before stripping '>')
            plain = re.sub(r"<details[^>]*>[\s\S]*?</details>", " ", joined_raw, flags=re.I)
            plain = re.sub(r"<[^>]+>", " ", plain)
            plain = re.sub(r"```[a-zA-Z0-9_-]*", " ", plain)
            plain = re.sub(r"[`*_#>\[\]|]", " ", plain)
            plain = re.sub(r"\s+", " ", plain).strip()[:1600]
            search_index.append({
                "n": f"第 {lnum} 课",
                "id": lid,
                "s": st["num"],
                "t": ltitle,
                "k": kw_text,
                "p": plain,
            })
            flat_idx += 1

    # Render Appendices A..F in sidebar TOC, main content, and search index
    if appendices:
        app_toc_items = []
        for app in appendices:
            clean_app_title = re.sub(r"^附录\s*[A-Z][：:]\s*", "", app["title"])
            app_toc_items.append(
                f'<a class="toc-app-link" href="#{app["id"]}" onclick="closeMobileToc()">'
                f'<span class="toc-app-badge">{app["letter"]}</span>'
                f'<span class="toc-text">{html.escape(clean_app_title)}</span>'
                "</a>"
            )
            intro_clean = [ln for ln in app["intro_lines"] if ln.strip() != "---"]
            intro_html = render_blocks(intro_clean) if intro_clean else ""
            main_parts.append(
                f'<div id="{app["id"]}" class="stage-banner appendix-banner">'
                f'<div class="stage-kicker">APPENDIX {app["letter"]} · 随身实战速查</div>'
                f'<h2>{html.escape(app["title"])}</h2>'
                f'<div class="stage-intro">{intro_html}</div>'
                "</div>"
            )
            for sub in app["subs"]:
                sub_clean = list(sub["lines"])
                while sub_clean and (not sub_clean[-1].strip() or sub_clean[-1].strip() == "---"):
                    sub_clean.pop()
                sub_html = render_blocks(sub_clean)
                sub_title_plain = sub["title"].replace("`", "")
                main_parts.append(
                    f'<article id="{sub["id"]}" class="lesson-card appendix-card">'
                    '<header class="lesson-head">'
                    '<div class="lesson-meta-row">'
                    f'<span class="lesson-badge appendix-badge">附录 {app["letter"]}</span>'
                    '<span class="lesson-stage-pill">实战速查工具</span>'
                    "</div>"
                    f'<h3 class="lesson-title">{render_inline(sub["title"])}</h3>'
                    "</header>"
                    f'<div class="lesson-body">{sub_html}</div>'
                    "</article>"
                )
                sub_raw = "\n".join(sub_clean)
                sub_plain = re.sub(r"<[^>]+>", " ", sub_raw)
                sub_plain = re.sub(r"```[a-zA-Z0-9_-]*", " ", sub_plain)
                sub_plain = re.sub(r"[`*_#>\[\]|]", " ", sub_plain)
                sub_plain = re.sub(r"\s+", " ", sub_plain).strip()[:1600]
                search_index.append({
                    "n": f"附录 {app['letter']}",
                    "id": sub["id"],
                    "s": "app",
                    "t": sub_title_plain,
                    "k": app["title"],
                    "p": sub_plain,
                })
        toc_parts.append(
            '<details class="toc-group" open>'
            f'<summary class="toc-stage-head"><span>🧰 实战速查附录（A～{appendices[-1]["letter"]}）</span><span class="stage-count">{len(appendices)} 篇</span></summary>'
            f'<div class="toc-list">{"".join(app_toc_items)}</div>'
            "</details>"
        )

    search_json = json.dumps(search_index, ensure_ascii=False).replace("</", "<\\/")
    stage_totals = {st["num"]: len(st["lessons"]) for st in stages}
    stage_totals_json = json.dumps(stage_totals)

    page = f"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>Redis 与后端开发零基础到精通完整教程（全 68 课 + 7 大实战附录）</title>
<style>
:root {{
  --bg: #f4f6f9;
  --surface: #ffffff;
  --surface-2: #f8fafc;
  --border: #e2e8f0;
  --text: #1e293b;
  --text-muted: #64748b;
  --accent: #dc2626;
  --accent-soft: #fef2f2;
  --accent-hover: #b91c1c;
  --ok: #059669;
  --ok-soft: #ecfdf5;
  --code-bg: #111827;
  --code-head: #1f2937;
  --code-text: #e5e7eb;
  --shadow: 0 4px 20px rgba(15, 23, 42, 0.06);
  --font-size: 15.5px;
  --sidebar-w: 310px;
  --topbar-h: 60px;
}}
html[data-theme="sepia"] {{
  --bg: #efe8d8;
  --surface: #f8f3e8;
  --surface-2: #f1eadb;
  --border: #d9cfb8;
  --text: #3b2f24;
  --text-muted: #705e4c;
  --accent: #b45309;
  --accent-soft: #fef3c7;
  --accent-hover: #92400e;
  --ok: #15803d;
  --ok-soft: #e6f4ea;
  --code-bg: #26201a;
  --code-head: #362d24;
  --code-text: #f3eadc;
  --shadow: 0 4px 18px rgba(59, 47, 36, 0.08);
}}
html[data-theme="dark"] {{
  --bg: #0b1120;
  --surface: #111827;
  --surface-2: #172033;
  --border: #253249;
  --text: #e2e8f0;
  --text-muted: #94a3b8;
  --accent: #f87171;
  --accent-soft: rgba(248, 113, 113, 0.14);
  --accent-hover: #ef4444;
  --ok: #34d399;
  --ok-soft: rgba(52, 211, 153, 0.14);
  --code-bg: #070b14;
  --code-head: #151e30;
  --code-text: #e2e8f0;
  --shadow: 0 6px 24px rgba(0, 0, 0, 0.4);
}}

*, *::before, *::after {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; scroll-padding-top: calc(var(--topbar-h) + 18px); }}
body {{
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", system-ui, sans-serif;
  font-size: var(--font-size);
  line-height: 1.75;
  color: var(--text);
  background: var(--bg);
  -webkit-font-smoothing: antialiased;
}}

/* Reading progress bar */
#read-bar {{
  position: fixed; top: 0; left: 0; height: 3px; width: 0%;
  background: linear-gradient(90deg, var(--accent), #f97316);
  z-index: 1200; transition: width 0.08s linear;
}}

/* Top bar */
.topbar {{
  position: fixed; top: 0; left: 0; right: 0; height: var(--topbar-h);
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  display: flex; align-items: center; gap: 10px;
  padding: 0 16px; z-index: 1000;
  box-shadow: 0 1px 8px rgba(0,0,0,0.04);
}}
.menu-btn {{
  display: none; align-items: center; justify-content: center;
  width: 36px; height: 36px; border-radius: 8px;
  border: 1px solid var(--border); background: var(--surface-2);
  color: var(--text); font-size: 18px; cursor: pointer; flex-shrink: 0;
}}
.brand {{
  display: flex; align-items: center; gap: 8px; font-weight: 800;
  font-size: 15px; color: var(--text); text-decoration: none; white-space: nowrap;
  flex-shrink: 0;
}}
.brand-mark {{
  width: 28px; height: 28px; border-radius: 8px;
  background: linear-gradient(135deg, #dc2626, #ea580c);
  color: #fff; display: grid; place-items: center; font-size: 14px; font-weight: 900;
}}
.brand-sub {{ color: var(--text-muted); font-weight: 500; font-size: 12.5px; margin-left: 2px; }}

/* Search box */
.search-wrap {{
  position: relative; flex: 1; max-width: 360px; margin: 0 6px;
}}
.search-input {{
  width: 100%; height: 36px; padding: 0 32px 0 34px;
  border: 1px solid var(--border); border-radius: 10px;
  background: var(--surface-2); color: var(--text); font-size: 13.5px;
  outline: none; transition: border-color .15s, box-shadow .15s;
}}
.search-input:focus {{
  border-color: var(--accent);
  box-shadow: 0 0 0 3px var(--accent-soft);
}}
.search-ico {{
  position: absolute; left: 10px; top: 50%; transform: translateY(-50%);
  color: var(--text-muted); font-size: 13px; pointer-events: none;
}}
.search-clear {{
  position: absolute; right: 8px; top: 50%; transform: translateY(-50%);
  border: none; background: none; color: var(--text-muted);
  cursor: pointer; font-size: 15px; display: none; padding: 2px 4px;
}}
.search-results {{
  position: absolute; top: 42px; left: 0; right: 0; max-height: 62vh; overflow-y: auto;
  background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
  box-shadow: 0 12px 32px rgba(0,0,0,0.16); display: none; z-index: 1100; padding: 6px;
}}
.search-results.open {{ display: block; }}
.sr-item {{
  display: block; padding: 9px 11px; border-radius: 8px;
  text-decoration: none; color: var(--text); font-size: 13px;
  border-bottom: 1px solid var(--border);
}}
.sr-item:last-child {{ border-bottom: none; }}
.sr-item:hover {{ background: var(--accent-soft); }}
.sr-title {{ font-weight: 700; color: var(--accent); }}
.sr-snip {{ color: var(--text-muted); font-size: 12px; margin-top: 2px; line-height: 1.45; }}
.sr-empty {{ padding: 14px; text-align: center; color: var(--text-muted); font-size: 13px; }}

/* Toolbar controls */
.controls {{ display: flex; align-items: center; gap: 6px; margin-left: auto; flex-shrink: 0; }}
.lang-pills {{
  display: inline-flex; background: var(--surface-2); border: 1px solid var(--border);
  border-radius: 9px; padding: 2px; gap: 2px;
}}
.lang-pill {{
  border: none; background: transparent; color: var(--text-muted);
  font-size: 12px; font-weight: 600; padding: 4px 8px; border-radius: 6px; cursor: pointer;
}}
.lang-pill.active {{ background: var(--accent); color: #fff; }}
.icon-btn {{
  height: 32px; min-width: 32px; padding: 0 8px; border-radius: 8px;
  border: 1px solid var(--border); background: var(--surface-2);
  color: var(--text); font-size: 12.5px; font-weight: 600; cursor: pointer;
  white-space: nowrap;
}}
.icon-btn:hover {{ border-color: var(--accent); color: var(--accent); }}
.progress-pill {{
  display: inline-flex; align-items: center; gap: 6px; height: 32px; padding: 0 10px;
  border-radius: 999px; background: var(--ok-soft); color: var(--ok);
  border: 1px solid transparent; font-size: 12.5px; font-weight: 700; cursor: pointer;
  white-space: nowrap;
}}

/* Sidebar TOC */
.sidebar {{
  position: fixed; top: var(--topbar-h); left: 0; bottom: 0; width: var(--sidebar-w);
  background: var(--surface); border-right: 1px solid var(--border);
  overflow-y: auto; padding: 12px 10px 40px; z-index: 950;
  transition: transform .22s ease;
}}
.toc-tools {{
  display: flex; flex-direction: column; gap: 8px; padding: 4px 4px 12px;
  border-bottom: 1px solid var(--border); margin-bottom: 10px;
}}
.toc-prog-bar {{
  height: 7px; border-radius: 999px; background: var(--surface-2);
  border: 1px solid var(--border); overflow: hidden;
}}
.toc-prog-fill {{
  height: 100%; width: 0%; background: linear-gradient(90deg, var(--ok), #10b981);
  transition: width .25s ease;
}}
.toc-prog-label {{ display: flex; justify-content: space-between; font-size: 12px; color: var(--text-muted); font-weight: 600; }}
.toc-btn-row {{ display: flex; gap: 6px; }}
.toc-mini-btn {{
  flex: 1; font-size: 11.5px; padding: 5px 6px; border-radius: 7px;
  border: 1px solid var(--border); background: var(--surface-2); color: var(--text-muted);
  cursor: pointer; font-weight: 600;
}}
.toc-mini-btn.active, .toc-mini-btn:hover {{ color: var(--accent); border-color: var(--accent); background: var(--accent-soft); }}

.toc-group {{ margin-bottom: 6px; }}
.toc-front-link {{
  display: block; padding: 8px 10px; border-radius: 8px; font-size: 13px; font-weight: 700;
  color: var(--text); text-decoration: none; background: var(--surface-2);
  border: 1px solid var(--border);
}}
.toc-front-link:hover {{ border-color: var(--accent); color: var(--accent); }}
.toc-stage-head {{
  list-style: none; cursor: pointer; display: flex; align-items: center; justify-content: space-between;
  padding: 7px 8px; border-radius: 8px; font-size: 12.5px; font-weight: 700;
  color: var(--text); user-select: none;
}}
.toc-stage-head::-webkit-details-marker {{ display: none; }}
.toc-stage-head:hover {{ background: var(--surface-2); }}
.stage-count {{
  font-size: 11px; color: var(--text-muted); background: var(--surface-2);
  border: 1px solid var(--border); border-radius: 999px; padding: 1px 6px; flex-shrink: 0; margin-left: 6px;
}}
.toc-list {{ padding: 2px 0 4px 2px; }}
.toc-item {{
  display: flex; align-items: flex-start; gap: 7px; padding: 5px 8px;
  border-radius: 7px; text-decoration: none; color: var(--text-muted);
  font-size: 12.5px; line-height: 1.4; margin: 1px 0; transition: background .12s;
}}
.toc-item:hover {{ background: var(--surface-2); color: var(--text); }}
.toc-item.active {{ background: var(--accent-soft); color: var(--accent); font-weight: 700; }}
.toc-item.done .toc-text {{ color: var(--text-muted); }}
.toc-item.hidden-by-filter {{ display: none; }}
.toc-check {{
  width: 15px; height: 15px; margin-top: 1px; border-radius: 4px; flex-shrink: 0;
  border: 1.5px solid var(--border); background: var(--surface);
  display: inline-grid; place-items: center; font-size: 10px; color: #fff;
}}
.toc-item.done .toc-check {{ background: var(--ok); border-color: var(--ok); }}
.toc-item.done .toc-check::after {{ content: "✓"; font-weight: 900; }}
.toc-num {{
  font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
  font-size: 11px; opacity: .7; margin-top: 1px; flex-shrink: 0;
}}
.toc-text {{ flex: 1; }}
.backdrop {{
  position: fixed; inset: 0; background: rgba(15,23,42,0.45);
  z-index: 940; display: none;
}}
.backdrop.open {{ display: block; }}

/* Main content */
.main {{
  margin-left: var(--sidebar-w);
  padding: calc(var(--topbar-h) + 22px) 28px 80px;
  max-width: calc(var(--sidebar-w) + 980px);
}}
.front-card, .lesson-card {{
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 16px;
  box-shadow: var(--shadow);
  padding: 28px 32px;
  margin-bottom: 24px;
}}
.front-card h1 {{
  margin: 0 0 14px; font-size: 1.85em; line-height: 1.3;
  background: linear-gradient(120deg, var(--accent), #ea580c);
  -webkit-background-clip: text; background-clip: text; color: transparent;
}}
.doc-h2 {{
  margin: 26px 0 12px; font-size: 1.32em; padding-bottom: 6px;
  border-bottom: 2px solid var(--border);
}}
.doc-h3 {{ margin: 18px 0 8px; font-size: 1.1em; color: var(--accent); }}

/* Stage Banner */
.stage-banner {{
  margin: 34px 0 16px; padding: 20px 26px; border-radius: 16px;
  background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
  color: #f8fafc; box-shadow: var(--shadow);
}}
html[data-theme="sepia"] .stage-banner {{
  background: linear-gradient(135deg, #5c4033 0%, #7c5844 100%);
}}
html[data-theme="dark"] .stage-banner {{
  background: linear-gradient(135deg, #1e293b 0%, #3b1d2e 100%);
  border: 1px solid var(--border);
}}
.stage-kicker {{
  font-size: 11.5px; font-weight: 800; letter-spacing: .12em;
  color: #fca5a5; margin-bottom: 4px;
}}
.stage-banner h2 {{ margin: 0 0 8px; font-size: 1.4em; line-height: 1.3; }}
.stage-intro .callout {{
  background: rgba(255,255,255,0.1); border-color: rgba(255,255,255,0.22);
  border-left-color: #fbbf24; color: #f1f5f9; margin: 10px 0 0;
}}
.stage-intro strong {{ color: #fef08a; }}

/* Lesson Card */
.lesson-card.done-card {{ border-left: 4px solid var(--ok); }}
.lesson-head {{ padding-bottom: 14px; border-bottom: 1px solid var(--border); margin-bottom: 18px; }}
.lesson-meta-row {{ display: flex; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 8px; }}
.lesson-badge {{
  background: var(--accent); color: #fff; font-size: 12px; font-weight: 800;
  padding: 2px 10px; border-radius: 999px;
}}
.lesson-stage-pill, .lesson-time {{
  background: var(--surface-2); color: var(--text-muted); border: 1px solid var(--border);
  font-size: 12px; font-weight: 600; padding: 2px 9px; border-radius: 999px;
}}
.done-btn {{
  margin-left: auto; border: 1px solid var(--border); background: var(--surface-2);
  color: var(--text-muted); font-size: 12.5px; font-weight: 700; padding: 4px 12px;
  border-radius: 999px; cursor: pointer; transition: all .15s;
}}
.done-btn:hover {{ border-color: var(--ok); color: var(--ok); }}
.done-btn.is-done {{ background: var(--ok); border-color: var(--ok); color: #fff; }}
.lesson-title {{ margin: 0; font-size: 1.42em; line-height: 1.35; color: var(--text); }}

.sub-h4 {{
  margin: 22px 0 10px; font-size: 1.08em; color: var(--accent);
  display: flex; align-items: center; gap: 6px;
}}
.sub-h4::before {{
  content: ""; width: 4px; height: 15px; border-radius: 2px; background: var(--accent); display: inline-block;
}}
.sub-h5 {{ margin: 16px 0 8px; font-size: 1em; color: var(--text); }}

p {{ margin: 10px 0; }}
ul, ol {{ margin: 8px 0 12px; padding-left: 24px; }}
li {{ margin: 4px 0; }}
hr.sep {{ border: none; border-top: 1px dashed var(--border); margin: 20px 0; }}
a {{ color: var(--accent); text-decoration: none; }}
a:hover {{ text-decoration: underline; }}

/* Inline code */
code {{
  font-family: ui-monospace, SFMono-Regular, "JetBrains Mono", Menlo, Consolas, monospace;
  font-size: 0.89em; padding: 2px 6px; border-radius: 5px;
  background: var(--surface-2); border: 1px solid var(--border); color: var(--accent);
  word-break: break-word;
}}

/* Callouts */
.callout {{
  margin: 14px 0; padding: 13px 16px; border-radius: 10px;
  border: 1px solid var(--border); border-left: 4px solid var(--accent);
  background: var(--surface-2); font-size: 0.96em;
}}
.callout p {{ margin: 4px 0; }}
.callout-goal {{ border-left-color: #2563eb; background: rgba(37,99,235,0.06); }}
.callout-warn {{ border-left-color: #d97706; background: rgba(217,119,6,0.08); }}
.callout-tip {{ border-left-color: #059669; background: rgba(5,150,105,0.07); }}
.callout-celebrate {{ border-left-color: #dc2626; background: var(--accent-soft); }}

/* Code cards */
.code-card {{
  margin: 14px 0; border-radius: 12px; overflow: hidden;
  background: var(--code-bg); border: 1px solid rgba(148,163,184,0.2);
}}
.code-card.lang-hidden {{ display: none; }}
.code-header {{
  display: flex; align-items: center; justify-content: space-between;
  padding: 7px 14px; background: var(--code-head);
  border-bottom: 1px solid rgba(148,163,184,0.15);
}}
.code-lang {{
  display: inline-flex; align-items: center; gap: 7px;
  font-size: 12px; font-weight: 700; color: #cbd5e1;
}}
.lang-dot {{ width: 8px; height: 8px; border-radius: 50%; background: #94a3b8; }}
.dot-java {{ background: #f97316; }}
.dot-go {{ background: #22d3ee; }}
.dot-python {{ background: #facc15; }}
.dot-bash, .dot-sh, .dot-shell, .dot-zsh {{ background: #34d399; }}
.dot-powershell, .dot-pwsh, .dot-ps1 {{ background: #60a5fa; }}
.dot-sql {{ background: #a78bfa; }}
.dot-lua {{ background: #f472b6; }}
.dot-yaml, .dot-yml {{ background: #fb7185; }}
.dot-dockerfile {{ background: #38bdf8; }}
.copy-btn {{
  border: 1px solid rgba(203,213,225,0.28); background: rgba(255,255,255,0.06);
  color: #e2e8f0; font-size: 11.5px; font-weight: 600; padding: 3px 10px;
  border-radius: 6px; cursor: pointer;
}}
.copy-btn:hover {{ background: rgba(255,255,255,0.16); }}
.copy-btn.copied {{ background: #059669; border-color: #059669; color: #fff; }}
.code-pre {{
  margin: 0; padding: 14px 16px; overflow-x: auto;
  font-family: ui-monospace, SFMono-Regular, "JetBrains Mono", Menlo, Consolas, monospace;
  font-size: 13.2px; line-height: 1.6; color: var(--code-text);
  tab-size: 4;
}}
.code-pre code {{ background: none; border: none; padding: 0; color: inherit; font-size: inherit; word-break: normal; }}
.tok-cmt {{ color: #7c8aa5; font-style: italic; }}
.tok-str {{ color: #86efac; }}
.tok-kw {{ color: #93c5fd; font-weight: 600; }}
.tok-num {{ color: #fcd34d; }}
.tok-key {{ color: #f9a8d4; }}

/* Diagram box */
.diagram-wrap {{
  margin: 14px 0; border-radius: 12px; border: 1px solid var(--border);
  background: var(--surface-2); padding: 12px 16px 14px; overflow-x: auto;
  background-image: radial-gradient(rgba(148,163,184,0.22) 1px, transparent 1px);
  background-size: 18px 18px;
}}
.diagram-label {{
  font-size: 11px; font-weight: 800; letter-spacing: .08em; color: var(--text-muted);
  margin-bottom: 6px;
}}
.diagram-box {{
  margin: 0; font-family: ui-monospace, SFMono-Regular, "Cascadia Mono", Consolas, monospace;
  font-size: 12.8px; line-height: 1.55; color: var(--text); white-space: pre;
}}

/* Tables */
.table-wrap {{
  margin: 14px 0; overflow-x: auto; border-radius: 10px;
  border: 1px solid var(--border);
}}
table {{ width: 100%; border-collapse: collapse; font-size: 0.92em; min-width: 520px; }}
thead th {{
  background: var(--surface-2); padding: 10px 12px; font-weight: 700;
  border-bottom: 2px solid var(--border); color: var(--text);
}}
tbody td {{ padding: 9px 12px; border-bottom: 1px solid var(--border); vertical-align: top; }}
tbody tr:last-child td {{ border-bottom: none; }}
tbody tr:nth-child(even) td {{ background: rgba(148,163,184,0.045); }}

/* Collapsible self-check answers */
.answer-drawer {{
  margin: 14px 0 4px; border: 1px solid var(--border); border-radius: 10px;
  background: var(--surface-2); overflow: hidden;
}}
.answer-drawer summary {{
  cursor: pointer; padding: 10px 14px; font-weight: 700; font-size: 0.94em;
  color: var(--accent); list-style: none; user-select: none;
  display: flex; align-items: center; gap: 8px;
}}
.answer-drawer summary::-webkit-details-marker {{ display: none; }}
.answer-drawer summary::before {{ content: "▸"; transition: transform .15s; }}
.answer-drawer[open] summary::before {{ transform: rotate(90deg); }}
.answer-body {{ padding: 4px 16px 12px; border-top: 1px dashed var(--border); font-size: 0.95em; }}

/* Lesson footer nav */
.lesson-foot {{
  margin-top: 22px; padding-top: 14px; border-top: 1px dashed var(--border);
  display: flex; justify-content: space-between; gap: 10px; flex-wrap: wrap;
}}
.nav-pill {{
  display: inline-flex; align-items: center; padding: 7px 14px; border-radius: 9px;
  border: 1px solid var(--border); background: var(--surface-2); color: var(--text);
  font-size: 13px; font-weight: 700; text-decoration: none;
}}
.nav-pill:hover {{ border-color: var(--accent); color: var(--accent); text-decoration: none; }}
.nav-next {{ background: var(--accent-soft); border-color: transparent; color: var(--accent); }}

/* Floating back to top + toast */
#back-top {{
  position: fixed; right: 20px; bottom: 22px; width: 42px; height: 42px;
  border-radius: 50%; border: 1px solid var(--border); background: var(--surface);
  color: var(--text); font-size: 18px; box-shadow: var(--shadow); cursor: pointer;
  display: none; z-index: 900;
}}
#back-top.show {{ display: grid; place-items: center; }}
#toast {{
  position: fixed; left: 50%; bottom: 24px; transform: translateX(-50%);
  background: #0f172a; color: #f8fafc; padding: 10px 18px; border-radius: 999px;
  font-size: 13px; box-shadow: 0 8px 24px rgba(0,0,0,0.3); z-index: 1300;
  display: none; align-items: center; gap: 10px;
}}
#toast.show {{ display: flex; }}
#toast button {{
  border: none; background: var(--accent); color: #fff; font-weight: 700;
  padding: 4px 10px; border-radius: 999px; cursor: pointer; font-size: 12px;
}}

.toc-app-link {{
  display: flex; align-items: flex-start; gap: 7px; padding: 6px 8px;
  border-radius: 7px; text-decoration: none; color: var(--text);
  font-size: 12.5px; line-height: 1.4; margin: 2px 0;
}}
.toc-app-link:hover {{ background: rgba(13,148,136,0.1); color: #0f766e; }}
.toc-app-badge {{
  width: 18px; height: 18px; border-radius: 5px; flex-shrink: 0;
  background: #0d9488; color: #fff; font-size: 11px; font-weight: 800;
  display: inline-grid; place-items: center; margin-top: 1px;
}}
.appendix-banner {{
  background: linear-gradient(135deg, #0f766e 0%, #115e59 100%) !important;
}}
.appendix-banner .stage-kicker {{ color: #99f6e4; }}
.appendix-card {{ border-left: 4px solid #0d9488; }}
.appendix-badge {{ background: #0d9488 !important; }}

/* Mobile responsive */
@media (max-width: 960px) {{
  .menu-btn {{ display: inline-flex; }}
  .brand-sub, .lang-pills {{ display: none; }}
  .sidebar {{ transform: translateX(-100%); width: 82vw; max-width: 320px; box-shadow: 6px 0 28px rgba(0,0,0,0.22); }}
  .sidebar.open {{ transform: translateX(0); }}
  .main {{ margin-left: 0; padding: calc(var(--topbar-h) + 14px) 12px 72px; }}
  .front-card, .lesson-card {{ padding: 18px 16px; border-radius: 13px; }}
  .stage-banner {{ padding: 16px 18px; }}
  .search-wrap {{ max-width: none; }}
  .progress-pill {{ display: none; }}
}}
@media (max-width: 600px) {{
  .brand-name {{ display: none; }}
  .done-btn {{ margin-left: 0; }}
}}

/* Print / Export PDF */
@media print {{
  .topbar, .sidebar, #back-top, #read-bar, #toast, .lesson-foot, .done-btn, .copy-btn {{ display: none !important; }}
  .main {{ margin-left: 0; max-width: 100%; padding: 0; }}
  .front-card, .lesson-card {{ box-shadow: none; border: 1px solid #cbd5e1; break-inside: auto; page-break-inside: auto; }}
  .stage-banner {{ background: #1e293b !important; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  .code-card {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  .answer-drawer {{ border: 1px solid #cbd5e1; }}
  .answer-drawer .answer-body {{ display: block !important; }}
}}
</style>
</head>
<body>
<div id="read-bar"></div>

<header class="topbar">
  <button class="menu-btn" type="button" onclick="toggleMobileToc()" aria-label="打开目录">☰</button>
  <a class="brand" href="#frontmatter">
    <span class="brand-mark">R</span>
    <span class="brand-name">Redis 到就业 · 68 课 + 7 附录</span>
    <span class="brand-sub">离线随身教程</span>
  </a>

  <div class="search-wrap">
    <span class="search-ico">🔍</span>
    <input id="search-input" class="search-input" type="search" placeholder="搜索课名 / 名词（如 跳表、分布式锁、MVCC）..." autocomplete="off">
    <button id="search-clear" class="search-clear" type="button" onclick="clearSearch()" aria-label="清除搜索">×</button>
    <div id="search-results" class="search-results"></div>
  </div>

  <div class="controls">
    <div class="lang-pills" role="group" aria-label="代码语言筛选">
      <button class="lang-pill active" data-filter="all" onclick="setLangFilter('all')">全部</button>
      <button class="lang-pill" data-filter="java" onclick="setLangFilter('java')">Java</button>
      <button class="lang-pill" data-filter="go" onclick="setLangFilter('go')">Go</button>
      <button class="lang-pill" data-filter="python" onclick="setLangFilter('python')">Python</button>
    </div>
    <button class="icon-btn" type="button" onclick="adjustFont(-1)" title="缩小字号">A-</button>
    <button class="icon-btn" type="button" onclick="adjustFont(1)" title="放大字号">A+</button>
    <button class="icon-btn" id="theme-btn" type="button" onclick="cycleTheme()" title="切换主题">☀ 浅色</button>
    <button class="progress-pill" id="top-prog" type="button" onclick="jumpNextUnread()" title="跳到下一课未学">✓ 0/{total_lessons}</button>
  </div>
</header>

<div class="backdrop" id="backdrop" onclick="closeMobileToc()"></div>

<aside class="sidebar" id="sidebar" aria-label="课程目录">
  <div class="toc-tools">
    <div class="toc-prog-label">
      <span>学习进度</span>
      <span id="side-prog-text">0 / {total_lessons}（0%）</span>
    </div>
    <div class="toc-prog-bar"><div class="toc-prog-fill" id="side-prog-fill"></div></div>
    <div class="toc-btn-row">
      <button class="toc-mini-btn" id="filter-unread-btn" type="button" onclick="toggleUnreadFilter()">只看未学</button>
      <button class="toc-mini-btn" type="button" onclick="jumpNextUnread()">继续学习</button>
      <button class="toc-mini-btn" type="button" onclick="exportProgress()" title="复制进度 JSON 备份">导出</button>
      <button class="toc-mini-btn" type="button" onclick="importProgress()" title="粘贴导入进度">导入</button>
    </div>
  </div>
  {"".join(toc_parts)}
</aside>

<main class="main" id="main">
  {"".join(main_parts)}
</main>

<button id="back-top" type="button" onclick="window.scrollTo({{top:0,behavior:'smooth'}})" title="回到顶部">↑</button>
<div id="toast"><span id="toast-msg"></span><button type="button" id="toast-act" style="display:none"></button></div>

<script>
const TOTAL = {total_lessons};
const STAGE_TOTALS = {stage_totals_json};
const SEARCH_IDX = {search_json};

const LS_DONE = 'redis68_done_v1';
const LS_THEME = 'redis68_theme_v1';
const LS_FONT = 'redis68_font_v1';
const LS_LANG = 'redis68_lang_v1';
const LS_LAST = 'redis68_last_lesson_v1';

let doneSet = new Set();
let unreadOnly = false;
let toastTimer = null;

function loadState() {{
  try {{
    const arr = JSON.parse(localStorage.getItem(LS_DONE) || '[]');
    if (Array.isArray(arr)) doneSet = new Set(arr.map(Number));
  }} catch (e) {{}}
  const savedTheme = localStorage.getItem(LS_THEME) || 'light';
  applyTheme(savedTheme);
  const savedFont = parseFloat(localStorage.getItem(LS_FONT) || '15.5');
  if (!isNaN(savedFont)) document.documentElement.style.setProperty('--font-size', savedFont + 'px');
  setLangFilter(localStorage.getItem(LS_LANG) || 'all');
  refreshProgressUI();
}}

function saveDone() {{
  try {{ localStorage.setItem(LS_DONE, JSON.stringify([...doneSet].sort((a,b)=>a-b))); }} catch(e) {{}}
}}

function toggleDone(num) {{
  if (doneSet.has(num)) doneSet.delete(num);
  else doneSet.add(num);
  saveDone();
  refreshProgressUI();
}}

function refreshProgressUI() {{
  const count = doneSet.size;
  const pct = Math.round((count / TOTAL) * 100);
  document.getElementById('top-prog').textContent = `✓ ${{count}}/${{TOTAL}}`;
  document.getElementById('side-prog-text').textContent = `${{count}} / ${{TOTAL}}（${{pct}}%）`;
  document.getElementById('side-prog-fill').style.width = pct + '%';

  document.querySelectorAll('.toc-item').forEach(el => {{
    const n = Number(el.dataset.lesson);
    const isDone = doneSet.has(n);
    el.classList.toggle('done', isDone);
    el.classList.toggle('hidden-by-filter', unreadOnly && isDone);
  }});
  document.querySelectorAll('.done-btn').forEach(btn => {{
    const n = Number(btn.dataset.lesson);
    const isDone = doneSet.has(n);
    btn.classList.toggle('is-done', isDone);
    btn.textContent = isDone ? '✓ 已学完' : '○ 标记已学';
  }});
  document.querySelectorAll('.lesson-card[data-lesson]').forEach(card => {{
    card.classList.toggle('done-card', doneSet.has(Number(card.dataset.lesson)));
  }});

  // Update per-stage counters
  Object.keys(STAGE_TOTALS).forEach(st => {{
    let sc = 0;
    document.querySelectorAll(`.lesson-card[data-stage="${{st}}"]`).forEach(c => {{
      if (doneSet.has(Number(c.dataset.lesson))) sc++;
    }});
    const el = document.getElementById('stage-cnt-' + st);
    if (el) el.textContent = `${{sc}}/${{STAGE_TOTALS[st]}}`;
  }});
}}

function toggleUnreadFilter() {{
  unreadOnly = !unreadOnly;
  document.getElementById('filter-unread-btn').classList.toggle('active', unreadOnly);
  refreshProgressUI();
}}

function jumpNextUnread() {{
  for (let i = 1; i <= TOTAL; i++) {{
    if (!doneSet.has(i)) {{
      const target = document.getElementById('lesson-' + i);
      if (target) {{
        target.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
        closeMobileToc();
      }}
      return;
    }}
  }}
  showToast('太强了！全部 68 课都已标记学完！');
}}

function exportProgress() {{
  const data = JSON.stringify([...doneSet].sort((a,b)=>a-b));
  copyText(data).then(() => showToast('已复制学习进度（共 ' + doneSet.size + ' 课），可粘贴到另一台设备导入'));
}}

function importProgress() {{
  const raw = prompt('请粘贴之前导出的进度 JSON 数组（例如 [1,2,3]）：');
  if (!raw) return;
  try {{
    const arr = JSON.parse(raw);
    if (!Array.isArray(arr)) throw new Error('bad');
    doneSet = new Set(arr.map(Number).filter(n => n >= 1 && n <= TOTAL));
    saveDone();
    refreshProgressUI();
    showToast('已成功导入 ' + doneSet.size + ' 课进度！');
  }} catch (e) {{
    showToast('导入失败：格式不是有效的 JSON 数组');
  }}
}}

/* Theme & Font */
const THEMES = ['light', 'sepia', 'dark'];
const THEME_LABELS = {{ light: '☀ 浅色', sepia: '📜 护眼', dark: '🌙 深色' }};
function applyTheme(t) {{
  if (!THEMES.includes(t)) t = 'light';
  document.documentElement.setAttribute('data-theme', t);
  document.getElementById('theme-btn').textContent = THEME_LABELS[t];
  try {{ localStorage.setItem(LS_THEME, t); }} catch(e) {{}}
}}
function cycleTheme() {{
  const cur = document.documentElement.getAttribute('data-theme') || 'light';
  const nxt = THEMES[(THEMES.indexOf(cur) + 1) % THEMES.length];
  applyTheme(nxt);
}}

function adjustFont(delta) {{
  const cur = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--font-size')) || 15.5;
  const nxt = Math.min(20, Math.max(13, cur + delta));
  document.documentElement.style.setProperty('--font-size', nxt + 'px');
  try {{ localStorage.setItem(LS_FONT, String(nxt)); }} catch(e) {{}}
}}

/* Language filter for Java / Go / Python code blocks */
function setLangFilter(lang) {{
  try {{ localStorage.setItem(LS_LANG, lang); }} catch(e) {{}}
  document.querySelectorAll('.lang-pill').forEach(p => p.classList.toggle('active', p.dataset.filter === lang));
  document.querySelectorAll('.code-card').forEach(card => {{
    const cl = card.dataset.lang;
    const hide = lang !== 'all' && cl !== 'all' && cl !== lang;
    card.classList.toggle('lang-hidden', hide);
  }});
}}

/* Copy button (works on file:// too!) */
function copyText(txt) {{
  if (navigator.clipboard && window.isSecureContext) {{
    return navigator.clipboard.writeText(txt).catch(() => fallbackCopy(txt));
  }}
  return fallbackCopy(txt);
}}
function fallbackCopy(txt) {{
  return new Promise(resolve => {{
    const ta = document.createElement('textarea');
    ta.value = txt;
    ta.style.position = 'fixed';
    ta.style.left = '-9999px';
    document.body.appendChild(ta);
    ta.select();
    try {{ document.execCommand('copy'); }} catch(e) {{}}
    document.body.removeChild(ta);
    resolve();
  }});
}}
function copyCode(btn) {{
  const code = btn.closest('.code-card').querySelector('pre code').textContent;
  copyText(code).then(() => {{
    btn.classList.add('copied');
    btn.textContent = '已复制 ✓';
    setTimeout(() => {{
      btn.classList.remove('copied');
      btn.textContent = '复制';
    }}, 1400);
  }});
}}

/* Search */
const sInput = document.getElementById('search-input');
const sClear = document.getElementById('search-clear');
const sRes = document.getElementById('search-results');

sInput.addEventListener('input', () => {{
  const q = sInput.value.trim().toLowerCase();
  sClear.style.display = q ? 'block' : 'none';
  if (!q) {{ sRes.classList.remove('open'); sRes.innerHTML = ''; return; }}
  const hits = [];
  for (const item of SEARCH_IDX) {{
    const inT = item.t.toLowerCase().includes(q);
    const inK = item.k.toLowerCase().includes(q);
    const idxP = item.p.toLowerCase().indexOf(q);
    if (inT || inK || idxP >= 0) {{
      const score = (inT ? 10 : 0) + (inK ? 5 : 0) + (idxP >= 0 ? 1 : 0);
      let snip = item.k ? ('核心词：' + item.k) : item.p.slice(0, 68);
      if (!inT && idxP >= 0) {{
        const st = Math.max(0, idxP - 18);
        snip = (st > 0 ? '…' : '') + item.p.slice(st, idxP + q.length + 34) + '…';
      }}
      hits.push({{ item, score, snip }});
    }}
  }}
  hits.sort((a,b) => b.score - a.score || String(a.item.n).localeCompare(String(b.item.n), 'zh-CN', {{numeric:true}}));
  if (!hits.length) {{
    sRes.innerHTML = '<div class="sr-empty">未找到匹配内容，换个关键词试试？</div>';
  }} else {{
    sRes.innerHTML = hits.slice(0, 18).map(h =>
      `<a class="sr-item" href="#${{h.item.id}}" onclick="clearSearch();closeMobileToc()">` +
      `<div class="sr-title">${{esc(h.item.n)}}：${{esc(h.item.t)}}</div>` +
      `<div class="sr-snip">${{esc(h.snip)}}</div></a>`
    ).join('');
  }}
  sRes.classList.add('open');
}});

function clearSearch() {{
  sInput.value = '';
  sClear.style.display = 'none';
  sRes.classList.remove('open');
  sRes.innerHTML = '';
}}
function esc(s) {{
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}}
document.addEventListener('click', e => {{
  if (!e.target.closest('.search-wrap')) sRes.classList.remove('open');
}});

/* Mobile drawer */
function toggleMobileToc() {{
  document.getElementById('sidebar').classList.toggle('open');
  document.getElementById('backdrop').classList.toggle('open');
}}
function closeMobileToc() {{
  document.getElementById('sidebar').classList.remove('open');
  document.getElementById('backdrop').classList.remove('open');
}}

/* Toast */
function showToast(msg, btnLabel, btnFn) {{
  const t = document.getElementById('toast');
  const b = document.getElementById('toast-act');
  document.getElementById('toast-msg').textContent = msg;
  if (btnLabel && btnFn) {{
    b.style.display = 'inline-block';
    b.textContent = btnLabel;
    b.onclick = () => {{ t.classList.remove('show'); btnFn(); }};
  }} else {{
    b.style.display = 'none';
  }}
  t.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('show'), btnLabel ? 6500 : 2800);
}}

/* Scroll progress + Scroll-spy + Remember last lesson */
let activeLesson = 0;
const lessonEls = [...document.querySelectorAll('.lesson-card[data-lesson]')];
const readBar = document.getElementById('read-bar');
const backTop = document.getElementById('back-top');

window.addEventListener('scroll', () => {{
  const docH = document.documentElement.scrollHeight - window.innerHeight;
  const pct = docH > 0 ? Math.min(100, (window.scrollY / docH) * 100) : 0;
  readBar.style.width = pct.toFixed(1) + '%';
  backTop.classList.toggle('show', window.scrollY > 500);

  let cur = 0;
  const anchorY = 120;
  for (const el of lessonEls) {{
    const rect = el.getBoundingClientRect();
    if (rect.top <= anchorY) cur = Number(el.dataset.lesson);
    else break;
  }}
  if (cur && cur !== activeLesson) {{
    activeLesson = cur;
    document.querySelectorAll('.toc-item.active').forEach(a => a.classList.remove('active'));
    const tocA = document.querySelector(`.toc-item[data-lesson="${{cur}}"]`);
    if (tocA) {{
      tocA.classList.add('active');
      const grp = tocA.closest('details');
      if (grp) grp.open = true;
    }}
    try {{ localStorage.setItem(LS_LAST, String(cur)); }} catch(e) {{}}
  }}
}}, {{ passive: true }});

/* Expand all answer drawers cleanly when printing / saving as PDF */
window.addEventListener('beforeprint', () => {{
  document.querySelectorAll('.answer-drawer').forEach(d => d.setAttribute('open', ''));
}});

/* Init */
loadState();
const lastSaved = Number(localStorage.getItem(LS_LAST) || '0');
if (lastSaved > 1 && lastSaved <= TOTAL && !location.hash) {{
  showToast(`上次读到第 ${{lastSaved}} 课`, '跳过去继续', () => {{
    const el = document.getElementById('lesson-' + lastSaved);
    if (el) el.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
  }});
}}
</script>
</body>
</html>
"""
    OUT_HTML.write_text(page, encoding="utf-8")
    return page


def main():
    md_text = merge_modules()
    nums = validate_lessons(md_text)
    _, _, appendices = parse_document(md_text)
    build_html(md_text)
    print(f"OK! Verified {len(nums)} lessons (Lesson {nums[0]}..{nums[-1]}) + {len(appendices)} appendices.")
    print(f"MD  : {OUT_MD} ({OUT_MD.stat().st_size:,} bytes)")
    print(f"HTML: {OUT_HTML} ({OUT_HTML.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
