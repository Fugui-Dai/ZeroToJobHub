"""Build a single-file, zero-dependency, offline interactive HTML handbook
from cpp_full_course.md (with 10 inline SVG diagrams, collapsible 108 answers,
searchable 125-term glossary, collapsible 50-QA interview bank, interactive
weekly study plan checklists, dark/light theme, and cross-platform guides).

Usage:
    python build_html.py
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

from svg_diagrams import DIAGRAMS

BASE_DIR = Path(__file__).resolve().parent
MD_PATH = BASE_DIR / "cpp_full_course.md"
HTML_PATH = BASE_DIR / "cpp_full_course.html"

MATH_MAP = {
    r"O(1)": "<i>O</i>(1)",
    r"O(10)": "<i>O</i>(10)",
    r"O(\log n)": "<i>O</i>(log <i>n</i>)",
    r"O(n)": "<i>O</i>(<i>n</i>)",
    r"O(n \log n)": "<i>O</i>(<i>n</i> log <i>n</i>)",
    r"O(n \log 10)": "<i>O</i>(<i>n</i> log 10)",
    r"O(n^2)": "<i>O</i>(<i>n</i><sup>2</sup>)",
    r"10^7 \sim 10^8": "10<sup>7</sup> ~ 10<sup>8</sup>",
    r"10^9": "10<sup>9</sup>",
    r"2^{30} \approx 10^9": "2<sup>30</sup> ≈ 10<sup>9</sup>",
    r"2^{30} \approx 1.07 \times 10^9": "2<sup>30</sup> ≈ 1.07 × 10<sup>9</sup>",
    r"n <= 10^5": "<i>n</i> ≤ 10<sup>5</sup>",
    r"\sqrt{2}": "√2",
}


def convert_math(expr: str) -> str:
    expr = expr.strip()
    if expr in MATH_MAP:
        return MATH_MAP[expr]
    out = expr
    out = out.replace(r"\log", "log").replace(r"\sim", "~").replace(r"\approx", "≈")
    out = out.replace(r"\times", "×").replace(r"\le", "≤").replace(r"<=", "≤").replace(r"\ge", "≥")
    out = re.sub(r"\\sqrt\{([^}]+)\}", r"√(\1)", out)
    out = re.sub(r"\^\{([^}]+)\}", r"<sup>\1</sup>", out)
    out = re.sub(r"\^([A-Za-z0-9]+)", r"<sup>\1</sup>", out)
    return out


def escape_html(text: str) -> str:
    return html.escape(text, quote=False)


def plain_text(text: str) -> str:
    return re.sub(r"`([^`]+)`", r"\1", text)


def format_inline(raw: str) -> str:
    """Format inline Markdown while safely protecting code spans and math."""
    placeholders: list[str] = []

    def stash(html_fragment: str) -> str:
        idx = len(placeholders)
        placeholders.append(html_fragment)
        return f"\x00PH{idx}\x00"

    def code_repl(m: re.Match[str]) -> str:
        return stash(f'<code class="inline-code">{escape_html(m.group(1))}</code>')

    s = re.sub(r"`([^`]+)`", code_repl, raw)

    def math_repl(m: re.Match[str]) -> str:
        return stash(f'<span class="math">{convert_math(m.group(1))}</span>')

    s = re.sub(r"\$([^$\n]+)\$", math_repl, s)
    s = escape_html(s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", s)

    for idx, frag in enumerate(placeholders):
        s = s.replace(f"\x00PH{idx}\x00", frag)
    return s


CPP_KEYWORDS = {
    "alignas", "alignof", "auto", "bool", "break", "case", "catch", "char",
    "class", "co_await", "co_return", "co_yield", "const", "constexpr",
    "continue", "default", "delete", "do", "double", "else", "enum",
    "explicit", "extern", "false", "float", "for", "if", "inline", "int",
    "long", "namespace", "new", "noexcept", "nullptr", "operator", "override",
    "private", "protected", "public", "requires", "return", "short", "signed",
    "sizeof", "static", "static_assert", "static_cast", "reinterpret_cast",
    "struct", "switch", "template", "this", "throw", "true", "try", "typename",
    "unsigned", "using", "virtual", "void", "volatile", "while",
}

PY_KEYWORDS = {
    "import", "from", "with", "as", "for", "in", "assert", "print", "def",
    "return", "if", "else", "True", "False", "None",
}

SQL_KEYWORDS = {
    "CREATE", "TABLE", "PRIMARY", "KEY", "INSERT", "INTO", "VALUES",
    "SELECT", "FROM", "WHERE", "UPDATE", "SET", "DELETE", "BIGINT",
    "VARCHAR", "INT", "INTEGER", "TEXT", "NOT", "NULL", "AUTOINCREMENT",
    "ORDER", "BY", "BEGIN", "COMMIT", "AND", "OR", "BETWEEN", "IF", "EXISTS",
}

TOKEN_RE = re.compile(
    r"(?P<comment>//[^\n]*|/\*[\s\S]*?\*/)"
    r"|(?P<preproc>^\s*#[^\n]*)"
    r'|(?P<string>"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')'
    r"|(?P<number>\b0x[0-9A-Fa-f]+[uUlL]*\b|\b0b[01]+\b|\b\d+(?:'\d+)*(?:\.\d+)?[uUlLfF]*\b)"
    r"|(?P<word>\b[A-Za-z_][A-Za-z0-9_]*\b)",
    re.MULTILINE,
)

HASH_COMMENT_LANGS = {"bash", "powershell", "python", "cmake", "dockerfile"}

LANG_LABELS = {
    "cpp": "C++", "c++": "C++", "c": "C", "bash": "Bash / 终端",
    "powershell": "PowerShell", "python": "Python", "cmake": "CMake",
    "sql": "SQL", "dockerfile": "Dockerfile", "text": "Text",
}


def highlight_code(code: str, lang: str) -> str:
    lang = (lang or "").lower().strip()
    if lang not in {"cpp", "c++", "c", "python", "py", "bash", "sh", "powershell", "cmake", "sql", "dockerfile"}:
        return escape_html(code)

    if lang in HASH_COMMENT_LANGS:
        out_lines: list[str] = []
        for line in code.splitlines():
            comment_idx = -1
            in_sq = in_dq = esc = False
            for i, ch in enumerate(line):
                if esc:
                    esc = False
                    continue
                if ch == "\\":
                    esc = True
                    continue
                if ch == "'" and not in_dq:
                    in_sq = not in_sq
                elif ch == '"' and not in_sq:
                    in_dq = not in_dq
                elif ch == "#" and not in_sq and not in_dq:
                    comment_idx = i
                    break
            head = line if comment_idx < 0 else line[:comment_idx]
            tail = "" if comment_idx < 0 else line[comment_idx:]
            if lang == "python":
                parts: list[str] = []
                last = 0
                for m in re.finditer(
                    r'(?P<string>"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')|(?P<number>\b\d+(?:_\d+)*\b)|(?P<word>\b[A-Za-z_][A-Za-z0-9_]*\b)',
                    head,
                ):
                    parts.append(escape_html(head[last:m.start()]))
                    if m.group("string"):
                        parts.append(f'<span class="tok-str">{escape_html(m.group("string"))}</span>')
                    elif m.group("number"):
                        parts.append(f'<span class="tok-num">{escape_html(m.group("number"))}</span>')
                    else:
                        w = m.group("word")
                        parts.append(f'<span class="tok-kw">{escape_html(w)}</span>' if w in PY_KEYWORDS else escape_html(w))
                    last = m.end()
                parts.append(escape_html(head[last:]))
                rendered = "".join(parts)
            else:
                parts = []
                last = 0
                for m in re.finditer(r'("(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')', head):
                    parts.append(escape_html(head[last:m.start()]))
                    parts.append(f'<span class="tok-str">{escape_html(m.group(1))}</span>')
                    last = m.end()
                parts.append(escape_html(head[last:]))
                rendered = "".join(parts)
            if tail:
                rendered += f'<span class="tok-com">{escape_html(tail)}</span>'
            out_lines.append(rendered)
        return "\n".join(out_lines)

    if lang == "sql":
        parts = []
        last = 0
        for m in re.finditer(r"('(?:''|[^'])*'|\b[A-Za-z_]+\b|\b\d+\b)", code):
            parts.append(escape_html(code[last:m.start()]))
            tok = m.group(0)
            if tok.startswith("'"):
                parts.append(f'<span class="tok-str">{escape_html(tok)}</span>')
            elif tok.isdigit():
                parts.append(f'<span class="tok-num">{escape_html(tok)}</span>')
            elif tok.upper() in SQL_KEYWORDS:
                parts.append(f'<span class="tok-kw">{escape_html(tok)}</span>')
            else:
                parts.append(escape_html(tok))
            last = m.end()
        parts.append(escape_html(code[last:]))
        return "".join(parts)

    parts = []
    last = 0
    for m in TOKEN_RE.finditer(code):
        parts.append(escape_html(code[last:m.start()]))
        if m.group("comment"):
            parts.append(f'<span class="tok-com">{escape_html(m.group("comment"))}</span>')
        elif m.group("preproc"):
            parts.append(f'<span class="tok-pp">{escape_html(m.group("preproc"))}</span>')
        elif m.group("string"):
            parts.append(f'<span class="tok-str">{escape_html(m.group("string"))}</span>')
        elif m.group("number"):
            parts.append(f'<span class="tok-num">{escape_html(m.group("number"))}</span>')
        elif m.group("word"):
            w = m.group("word")
            if w in CPP_KEYWORDS:
                parts.append(f'<span class="tok-kw">{escape_html(w)}</span>')
            elif w == "std":
                parts.append(f'<span class="tok-ns">{escape_html(w)}</span>')
            else:
                parts.append(escape_html(w))
        last = m.end()
    parts.append(escape_html(code[last:]))
    return "".join(parts)


def render_code_block(code_lines: list[str], lang: str) -> str:
    non_empty = [l for l in code_lines if l.strip()]
    if non_empty:
        min_indent = min(len(l) - len(l.lstrip(" ")) for l in non_empty)
        if min_indent > 0:
            code_lines = [l[min_indent:] if len(l) >= min_indent else l for l in code_lines]
    code_text = "\n".join(code_lines)
    label = LANG_LABELS.get(lang.lower(), lang.upper() or "Code")
    highlighted = highlight_code(code_text, lang)
    return (
        f'<div class="code-wrap">'
        f'<div class="code-head"><span class="code-lang">{escape_html(label)}</span>'
        f'<button class="copy-btn" type="button" onclick="copyCode(this)">复制代码</button></div>'
        f'<pre><code class="lang-{escape_html(lang.lower())}">{highlighted}</code></pre>'
        f'</div>'
    )


def render_blocks(lines: list[str], lesson_num: int | None = None, table_class: str = "") -> str:
    out: list[str] = []
    i = 0
    n = len(lines)

    while i < n:
        prev_i = i
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Inline SVG marker
        msvg = re.match(r"^<!--\s*SVG_DIAGRAM:(\w+)\s*-->$", stripped)
        if msvg:
            key = msvg.group(1)
            if key in DIAGRAMS:
                out.append(f'<div class="svg-wrap">{DIAGRAMS[key]}</div>')
            i += 1
            continue

        # Horizontal rule
        if re.match(r"^-{3,}$", stripped):
            out.append("<hr>")
            i += 1
            continue

        # Fenced code block
        fm = re.match(r"^```([^\s`]*)\s*$", stripped)
        if fm:
            lang = fm.group(1) or "text"
            code_lines: list[str] = []
            i += 1
            while i < n and not re.match(r"^```\s*$", lines[i].strip()):
                code_lines.append(lines[i])
                i += 1
            if i < n:
                i += 1
            out.append(render_code_block(code_lines, lang))
            continue

        # Table
        if "|" in stripped and i + 1 < n and re.match(r"^\|?[\s:\-|]+\|[\s:\-|]*$", lines[i + 1].strip()):
            def split_row(r: str) -> list[str]:
                r = r.strip()
                if r.startswith("|"):
                    r = r[1:]
                if r.endswith("|"):
                    r = r[:-1]
                return [c.strip() for c in r.split("|")]

            headers = split_row(lines[i])
            i += 2
            rows: list[list[str]] = []
            while i < n and "|" in lines[i].strip() and lines[i].strip():
                rows.append(split_row(lines[i]))
                i += 1
            thead = "".join(f"<th>{format_inline(h)}</th>" for h in headers)
            tbody_rows = [
                "<tr>" + "".join(f"<td>{format_inline(c)}</td>" for c in r) + "</tr>"
                for r in rows
            ]
            tcls = f' class="{table_class}"' if table_class else ""
            out.append(
                f'<div class="table-wrap"><table{tcls}><thead><tr>{thead}</tr></thead>'
                f'<tbody>{"".join(tbody_rows)}</tbody></table></div>'
            )
            continue

        # Blockquote
        if stripped.startswith(">"):
            bq_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            out.append(f"<blockquote>{render_blocks(bq_lines)}</blockquote>")
            continue

        # Unordered list
        if re.match(r"^[-*]\s+", stripped):
            base_indent = len(line) - len(line.lstrip(" "))
            items_html: list[str] = []
            while i < n:
                cur = lines[i]
                if not cur.strip():
                    break
                cur_indent = len(cur) - len(cur.lstrip(" "))
                m_top = re.match(r"^(\s*)[-*]\s+(.*)$", cur)
                if m_top and cur_indent <= base_indent:
                    content = format_inline(m_top.group(2))
                    i += 1
                    sub_items: list[str] = []
                    extra_blocks: list[str] = []
                    while i < n:
                        nxt = lines[i]
                        if not nxt.strip():
                            break
                        nxt_indent = len(nxt) - len(nxt.lstrip(" "))
                        m_sub = re.match(r"^\s+[-*]\s+(.*)$", nxt)
                        if m_sub and nxt_indent > cur_indent:
                            sub_items.append(f"<li>{format_inline(m_sub.group(1))}</li>")
                            i += 1
                        elif nxt_indent > cur_indent and re.match(r"^```([^\s`]*)\s*$", nxt.strip()):
                            if sub_items:
                                content += "<ul>" + "".join(sub_items) + "</ul>"
                                sub_items = []
                            fm_sub = re.match(r"^```([^\s`]*)\s*$", nxt.strip())
                            lang_sub = fm_sub.group(1) or "text"
                            sub_code: list[str] = []
                            i += 1
                            while i < n and not re.match(r"^```\s*$", lines[i].strip()):
                                sub_code.append(lines[i])
                                i += 1
                            if i < n:
                                i += 1
                            extra_blocks.append(render_code_block(sub_code, lang_sub))
                        else:
                            break
                    if sub_items:
                        content += "<ul>" + "".join(sub_items) + "</ul>"
                    if extra_blocks:
                        content += "".join(extra_blocks)
                    items_html.append(f"<li>{content}</li>")
                else:
                    break
            out.append("<ul>" + "".join(items_html) + "</ul>")
            if i == prev_i:
                i += 1
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            base_indent = len(line) - len(line.lstrip(" "))
            items_html = []
            while i < n:
                cur = lines[i]
                if not cur.strip():
                    break
                cur_indent = len(cur) - len(cur.lstrip(" "))
                m_num = re.match(r"^\s*\d+\.\s+(.*)$", cur)
                if m_num and cur_indent <= base_indent:
                    content = format_inline(m_num.group(1))
                    i += 1
                    sub_items = []
                    extra_blocks = []
                    while i < n:
                        nxt = lines[i]
                        if not nxt.strip():
                            break
                        nxt_indent = len(nxt) - len(nxt.lstrip(" "))
                        m_sub = re.match(r"^\s+[-*]\s+(.*)$", nxt)
                        if m_sub and nxt_indent > cur_indent:
                            sub_items.append(f"<li>{format_inline(m_sub.group(1))}</li>")
                            i += 1
                        elif nxt_indent > cur_indent and re.match(r"^```([^\s`]*)\s*$", nxt.strip()):
                            if sub_items:
                                content += "<ul>" + "".join(sub_items) + "</ul>"
                                sub_items = []
                            fm_sub = re.match(r"^```([^\s`]*)\s*$", nxt.strip())
                            lang_sub = fm_sub.group(1) or "text"
                            sub_code = []
                            i += 1
                            while i < n and not re.match(r"^```\s*$", lines[i].strip()):
                                sub_code.append(lines[i])
                                i += 1
                            if i < n:
                                i += 1
                            extra_blocks.append(render_code_block(sub_code, lang_sub))
                        else:
                            break
                    if sub_items:
                        content += "<ul>" + "".join(sub_items) + "</ul>"
                    if extra_blocks:
                        content += "".join(extra_blocks)
                    items_html.append(f"<li>{content}</li>")
                else:
                    break
            out.append("<ol>" + "".join(items_html) + "</ol>")
            if i == prev_i:
                i += 1
            continue

        # Headings inside rendered chunks
        hm = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if hm:
            lvl = len(hm.group(1))
            out.append(f"<h{lvl}>{format_inline(hm.group(2))}</h{lvl}>")
            i += 1
            continue

        # Paragraph
        para_lines: list[str] = []
        while i < n:
            cur_s = lines[i].strip()
            if (
                not cur_s
                or cur_s.startswith(("#", ">", "```", "<!--"))
                or re.match(r"^-{3,}$", cur_s)
                or re.match(r"^[-*]\s+", cur_s)
                or re.match(r"^\d+\.\s+", cur_s)
                or ("|" in cur_s and i + 1 < n and re.match(r"^\|?[\s:\-|]+\|[\s:\-|]*$", lines[i + 1].strip()))
            ):
                break
            para_lines.append(lines[i].rstrip())
            i += 1

        joined = " ".join(x.strip() for x in para_lines)
        if joined.startswith("**一句话看懂**："):
            out.append(f'<div class="callout callout-gist">{format_inline(joined)}</div>')
        elif joined.startswith("**新手常见坑**："):
            out.append(f'<div class="callout callout-pit">{format_inline(joined)}</div>')
        elif joined.startswith("**1 分钟小练习**："):
            ans_link = (
                f' <a class="ans-jump" href="#ans-{lesson_num}" onclick="openAnswer({lesson_num})">查看参考答案 →</a>'
                if lesson_num is not None else ""
            )
            out.append(f'<div class="callout callout-try">{format_inline(joined)}{ans_link}</div>')
        else:
            out.append(f"<p>{format_inline(joined)}</p>")

        if i == prev_i:
            i += 1

    return "\n".join(out)


def render_appendix_c(lines: list[str]) -> str:
    """Render 108 collapsible exercise solution cards."""
    intro: list[str] = []
    cards: list[str] = []
    for line in lines:
        m = re.match(r"^- \*\*第 (\d+) 课\*\*：(.*)$", line.strip())
        if m:
            num = int(m.group(1))
            ans = m.group(2).strip()
            cards.append(
                f'<details class="ans-card" id="ans-{num}">'
                f'<summary><span class="ans-num">第 {num} 课</span><span class="ans-hint">点击展开参考答案</span>'
                f'<a class="ans-back" href="#lesson-{num}" onclick="event.stopPropagation()">回原课</a></summary>'
                f'<div class="ans-body">{format_inline(ans)}</div>'
                f'</details>'
            )
        else:
            intro.append(line)
    toolbar = (
        '<div class="mini-toolbar">'
        '<button class="tool-btn" type="button" onclick="toggleGroup(\'.ans-card\', true)">全部展开答案</button>'
        '<button class="tool-btn" type="button" onclick="toggleGroup(\'.ans-card\', false)">全部收起</button>'
        '</div>'
    )
    return render_blocks(intro) + toolbar + '<div class="ans-grid">' + "".join(cards) + "</div>"


def render_appendix_d(lines: list[str]) -> str:
    """Render glossary with an independent live filter box."""
    search_box = (
        '<div class="dict-search-wrap">'
        '<input id="dictSearch" class="search-input" type="search" '
        'placeholder="🔍 在 100+ 行（150+ 术语与报错）词典中筛选（例如：pointer、LNK2019、epoll、ABI）..." '
        'oninput="filterGlossary()">'
        '<span id="dictCount" class="dict-count"></span>'
        '</div>'
    )
    return search_box + render_blocks(lines, table_class="glossary-table")


def render_appendix_e(lines: list[str]) -> str:
    """Render 50 collapsible interview Q&A cards."""
    out: list[str] = []
    i = 0
    n = len(lines)
    toolbar = (
        '<div class="mini-toolbar">'
        '<button class="tool-btn" type="button" onclick="toggleGroup(\'.qa-card\', true)">全部展开答案</button>'
        '<button class="tool-btn" type="button" onclick="toggleGroup(\'.qa-card\', false)">全部收起</button>'
        '</div>'
    )
    buf: list[str] = []

    def flush_buf():
        if buf:
            out.append(render_blocks(buf))
            buf.clear()

    first_heading_seen = False
    while i < n:
        s = lines[i].strip()
        mq = re.match(r"^\*\*Q(\d+)\.\s*(.*?)\*\*$", s)
        if mq:
            flush_buf()
            if not first_heading_seen:
                out.append(toolbar)
                first_heading_seen = True
            qnum = int(mq.group(1))
            qtitle = mq.group(2).strip()
            i += 1
            ans_lines: list[str] = []
            while i < n and not re.match(r"^\*\*Q\d+\.", lines[i].strip()) and not re.match(r"^#{2,3}\s", lines[i].strip()) and not re.match(r"^-{3,}$", lines[i].strip()):
                ans_lines.append(lines[i])
                i += 1
            out.append(
                f'<details class="qa-card" id="qa-{qnum}">'
                f'<summary><span class="qa-num">Q{qnum}</span><span class="qa-q">{format_inline(qtitle)}</span></summary>'
                f'<div class="qa-body">{render_blocks(ans_lines)}</div>'
                f'</details>'
            )
            continue
        if re.match(r"^###\s", s) and not first_heading_seen:
            flush_buf()
            out.append(toolbar)
            first_heading_seen = True
        buf.append(lines[i])
        i += 1
    flush_buf()
    return "\n".join(out)


def render_appendix_f(lines: list[str]) -> str:
    """Render weekly study plans with persistent checkboxes."""
    out: list[str] = []
    cur_plan = "f0"
    week_idx = 0
    for line in lines:
        s = line.strip()
        if s.startswith("### F1"):
            cur_plan = "fast"
            week_idx = 0
            out.append(render_blocks([line]))
            continue
        if s.startswith("### F2"):
            cur_plan = "steady"
            week_idx = 0
            out.append(render_blocks([line]))
            continue
        if s.startswith("### F3"):
            cur_plan = "other"
            out.append(render_blocks([line]))
            continue
        if cur_plan in {"fast", "steady"} and s.startswith("- **第 "):
            week_idx += 1
            wid = f"{cur_plan}_{week_idx}"
            text = re.sub(r"^-\s+", "", s)
            out.append(
                f'<label class="plan-item">'
                f'<input type="checkbox" class="plan-check" data-plan="{wid}" onchange="togglePlan(\'{wid}\', this.checked)">'
                f'<span>{format_inline(text)}</span>'
                f'</label>'
            )
        else:
            out.append(render_blocks([line]))
    return "\n".join(out)


def strip_trailing_hr(lines: list[str]) -> list[str]:
    out = list(lines)
    while out and (not out[-1].strip() or re.match(r"^-{3,}$", out[-1].strip())):
        out.pop()
    return out


def parse_document(md_text: str):
    lines = md_text.splitlines()
    stages: list[dict] = []
    appendices: list[dict] = []
    lessons_meta: list[dict] = []
    intro_lines: list[str] = []

    current_stage: dict | None = None
    current_appendix: dict | None = None
    current_track: str | None = None
    current_lesson: dict | None = None

    def flush_lesson():
        nonlocal current_lesson
        if current_lesson is not None and current_stage is not None:
            current_stage["items"].append({"kind": "lesson", **current_lesson})
            current_lesson = None

    i = 0
    in_fence = False
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if re.match(r"^```", stripped):
            in_fence = not in_fence
            if current_lesson is not None:
                current_lesson["lines"].append(line)
            elif current_appendix is not None:
                current_appendix["lines"].append(line)
            elif current_stage is not None:
                current_stage["intro_lines"].append(line)
            else:
                intro_lines.append(line)
            i += 1
            continue

        m_h2 = re.match(r"^##\s+(.*)$", stripped) if not in_fence else None
        if m_h2:
            flush_lesson()
            title = m_h2.group(1).strip()
            if title.startswith("阶段 "):
                sm = re.match(r"阶段\s*(\d+)：(.*)", title)
                snum = int(sm.group(1)) if sm else len(stages) + 1
                current_stage = {"id": f"stage-{snum}", "num": snum, "title": title, "intro_lines": [], "items": []}
                stages.append(current_stage)
                current_appendix = None
                current_track = None
                i += 1
                continue
            elif title.startswith("附录 "):
                am = re.match(r"附录\s*([A-H])：(.*)", title)
                letter = am.group(1).lower() if am else str(len(appendices) + 1)
                current_appendix = {"id": f"appendix-{letter}", "letter": letter.upper(), "title": title, "lines": []}
                appendices.append(current_appendix)
                current_stage = None
                current_track = None
                i += 1
                continue
            elif current_stage is None and current_appendix is None:
                intro_lines.append(line)
                i += 1
                continue

        if current_appendix is not None:
            current_appendix["lines"].append(line)
            i += 1
            continue

        if current_stage is None:
            intro_lines.append(line)
            i += 1
            continue

        m_track = re.match(r"^###\s+(方向\s+[A-E].*)$", stripped) if not in_fence else None
        if m_track:
            flush_lesson()
            current_track = m_track.group(1).strip()
            track_id = f"track-{current_track[3].lower()}" if len(current_track) > 3 else "track"
            current_stage["items"].append({"kind": "track", "id": track_id, "title": current_track})
            i += 1
            continue

        m_lesson = re.match(r"^#{3,4}\s+第\s*(\d+)\s*课：(.*)$", stripped) if not in_fence else None
        if m_lesson:
            flush_lesson()
            lnum = int(m_lesson.group(1))
            ltitle = m_lesson.group(2).strip()
            current_lesson = {
                "num": lnum,
                "title": ltitle,
                "stage_id": current_stage["id"],
                "stage_num": current_stage["num"],
                "track": current_track,
                "lines": [],
            }
            lessons_meta.append({
                "num": lnum,
                "title": plain_text(ltitle),
                "stage": current_stage["num"],
                "track": current_track or "",
            })
            i += 1
            continue

        if current_lesson is not None:
            current_lesson["lines"].append(line)
        else:
            current_stage["intro_lines"].append(line)
        i += 1

    flush_lesson()
    return intro_lines, stages, appendices, lessons_meta


def build_html() -> None:
    md_text = MD_PATH.read_text(encoding="utf-8")
    intro_lines, stages, appendices, lessons_meta = parse_document(md_text)

    # Sidebar TOC
    sidebar_parts: list[str] = ['<a class="nav-home" href="#top">总览与学习地图</a>']
    for st in stages:
        short_title = re.sub(r"（第.*）$", "", st["title"])
        sidebar_parts.append(f'<details class="stage-group" data-stage="{st["num"]}" {"open" if st["num"] == 1 else ""}>')
        sidebar_parts.append(f'<summary><span class="st-title">{escape_html(short_title)}</span><span class="st-count" id="st-count-{st["num"]}">0/0</span></summary>')
        sidebar_parts.append('<div class="stage-links">')
        for item in st["items"]:
            if item["kind"] == "track":
                sidebar_parts.append(f'<a class="track-link" href="#{item["id"]}">{escape_html(plain_text(item["title"]))}</a>')
            else:
                num = item["num"]
                sidebar_parts.append(
                    f'<a class="lesson-link" href="#lesson-{num}" data-lesson="{num}" data-stage="{st["num"]}">'
                    f'<span class="done-dot" aria-hidden="true"></span>'
                    f'<span class="ll-num">{num:03d}</span>'
                    f'<span class="ll-title">{escape_html(plain_text(item["title"]))}</span>'
                    f'</a>'
                )
        sidebar_parts.append("</div></details>")

    sidebar_parts.append('<div class="nav-divider">实战附录（A–H）</div>')
    for ap in appendices:
        short_ap = re.sub(r"（.*）$", "", ap["title"])
        sidebar_parts.append(f'<a class="nav-appendix" href="#{ap["id"]}">{escape_html(short_ap)}</a>')

    # Main content
    body_parts: list[str] = []
    intro_filtered = [l for l in intro_lines if not l.startswith("# 零基础 C++")]
    body_parts.append(
        '<section id="top" class="hero">'
        '<div class="hero-badge">108 课全本 · Windows / macOS / Linux · 纯离线单文件</div>'
        '<h1>零基础 C++ 从入门到精通及求职完整教程</h1>'
        '<p class="hero-sub">涵盖现代 C++、三平台工具链、算法与 ACM、四大件、安全与监控、五大就业方向（五选一），附 10 张高清 SVG 图解、6 份手写源码、108 课练习答案、150+ 术语词典、50 题面试答案库、双轨周计划与速查小抄。</p>'
        '<div class="hero-stats">'
        f'<div><strong>{len(lessons_meta)}</strong><span>节正课</span></div>'
        '<div><strong>10</strong><span>张 SVG 图解</span></div>'
        '<div><strong>108</strong><span>道练习答案</span></div>'
        '<div><strong>50</strong><span>题面试答案</span></div>'
        '<div><strong>3</strong><span>大平台全覆盖</span></div>'
        '</div>'
        '<div class="hero-actions">'
        '<a class="btn-primary" href="#lesson-1">从第 1 课开始</a>'
        '<button class="btn-ghost" type="button" onclick="jumpToNextUnfinished()">继续未学课程</button>'
        '<a class="btn-ghost" href="#appendix-h">先装 Win/Mac/Linux 环境</a>'
        '<a class="btn-ghost" href="#appendix-g">一页速查小抄</a>'
        '</div>'
        '</section>'
    )
    body_parts.append(f'<section class="intro-card">{render_blocks(strip_trailing_hr(intro_filtered))}</section>')

    for st in stages:
        body_parts.append(f'<section class="stage-section" id="{st["id"]}">')
        body_parts.append(f'<div class="stage-banner"><span class="stage-pill">阶段 {st["num"]}</span><h2>{format_inline(st["title"])}</h2></div>')
        intro_html = render_blocks(strip_trailing_hr(st["intro_lines"]))
        if intro_html.strip():
            body_parts.append(f'<div class="stage-intro">{intro_html}</div>')
        for item in st["items"]:
            if item["kind"] == "track":
                body_parts.append(f'<h3 class="track-heading" id="{item["id"]}">{format_inline(item["title"])}</h3>')
            else:
                num = item["num"]
                title = item["title"]
                lesson_html = render_blocks(strip_trailing_hr(item["lines"]), lesson_num=num)
                prev_btn = f'<a class="pager-btn" href="#lesson-{num - 1}">← 第 {num - 1} 课</a>' if num > 1 else '<span></span>'
                next_btn = f'<a class="pager-btn" href="#lesson-{num + 1}">第 {num + 1} 课 →</a>' if num < len(lessons_meta) else '<a class="pager-btn" href="#appendix-a">附录 A：高清图解 →</a>'
                track_badge = f'<span class="track-badge">{escape_html(item["track"].split("：")[0])}</span>' if item["track"] else ""
                body_parts.append(
                    f'<article class="lesson-card" id="lesson-{num}" data-lesson="{num}" data-stage="{st["num"]}">'
                    f'<header class="lesson-head">'
                    f'<div class="lesson-title-wrap">'
                    f'<span class="lesson-num">第 {num} 课</span>{track_badge}'
                    f'<h3>{format_inline(title)}</h3>'
                    f'</div>'
                    f'<label class="check-label">'
                    f'<input type="checkbox" class="lesson-check" data-lesson="{num}" onchange="toggleLesson({num}, this.checked)">'
                    f'<span>已学完</span>'
                    f'</label>'
                    f'</header>'
                    f'<div class="lesson-body">{lesson_html}</div>'
                    f'<footer class="lesson-foot">{prev_btn}{next_btn}</footer>'
                    f'</article>'
                )
        body_parts.append("</section>")

    # Appendices A-H
    for ap in appendices:
        letter = ap["letter"]
        clean_lines = strip_trailing_hr(ap["lines"])
        if letter == "C":
            inner = render_appendix_c(clean_lines)
        elif letter == "D":
            inner = render_appendix_d(clean_lines)
        elif letter == "E":
            inner = render_appendix_e(clean_lines)
        elif letter == "F":
            inner = render_appendix_f(clean_lines)
        else:
            inner = render_blocks(clean_lines)
        body_parts.append(
            f'<section id="{ap["id"]}" class="appendix-card">'
            f'<div class="stage-banner appendix-banner"><span class="stage-pill appendix-pill">附录 {letter}</span>'
            f'<h2>{format_inline(ap["title"])}</h2></div>'
            f'{inner}'
            f'</section>'
        )

    meta_json = json.dumps(lessons_meta, ensure_ascii=False)

    page = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>零基础 C++ 从入门到精通及求职完整教程（108 课 + 8 大实战附录）</title>
<style>
:root {{
  --bg: #f6f7fb;
  --surface: #ffffff;
  --surface-2: #f0f2f8;
  --text: #1b2130;
  --muted: #5a647a;
  --border: #e1e5ef;
  --accent: #2563eb;
  --accent-soft: #e8f0fe;
  --ok: #16a34a;
  --ok-soft: #e8f8ee;
  --warn-bg: #fff8e6;
  --warn-border: #eab308;
  --try-bg: #ecfdf3;
  --try-border: #22c55e;
  --gist-bg: #eef4ff;
  --gist-border: #3b82f6;
  --code-bg: #0f172a;
  --code-head: #1e293b;
  --code-text: #e2e8f0;
  --svg-bg: #f8fafc;
  --svg-box: #ffffff;
  --svg-box2: #f1f5f9;
  --svg-accent: #2563eb;
  --svg-ok: #16a34a;
  --svg-warn: #d97706;
  --svg-text: #1e293b;
  --svg-muted: #64748b;
  --sidebar-w: 305px;
  --font-size: 16px;
  --shadow: 0 2px 12px rgba(15, 23, 42, 0.05);
}}
html[data-theme="dark"] {{
  --bg: #0c111d;
  --surface: #131b2c;
  --surface-2: #1b253b;
  --text: #e6ecf8;
  --muted: #98a6c2;
  --border: #26324d;
  --accent: #60a5fa;
  --accent-soft: #1a2d4d;
  --ok: #4ade80;
  --ok-soft: #132c1f;
  --warn-bg: #2a2210;
  --warn-border: #d97706;
  --try-bg: #10261c;
  --try-border: #16a34a;
  --gist-bg: #12233d;
  --gist-border: #3b82f6;
  --code-bg: #080d17;
  --code-head: #111827;
  --code-text: #e2e8f0;
  --svg-bg: #0f172a;
  --svg-box: #1e293b;
  --svg-box2: #172133;
  --svg-accent: #60a5fa;
  --svg-ok: #4ade80;
  --svg-warn: #fbbf24;
  --svg-text: #e2e8f0;
  --svg-muted: #94a3b8;
  --shadow: 0 4px 18px rgba(0, 0, 0, 0.35);
}}
* {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; font-size: var(--font-size); }}
body {{
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", "Noto Sans SC", "Segoe UI", sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.72;
}}
a {{ color: var(--accent); text-decoration: none; }}
a:hover {{ text-decoration: underline; }}

/* Topbar */
.topbar {{
  position: fixed; top: 0; left: 0; right: 0; height: 58px; z-index: 40;
  background: var(--surface); border-bottom: 1px solid var(--border);
  display: flex; align-items: center; gap: 10px; padding: 0 16px;
  box-shadow: var(--shadow);
}}
.menu-btn {{
  display: none; border: 1px solid var(--border); background: var(--surface-2);
  color: var(--text); border-radius: 8px; padding: 6px 10px; font-size: 16px; cursor: pointer;
}}
.brand {{ font-weight: 700; font-size: 15px; white-space: nowrap; color: var(--text); }}
.brand span {{ color: var(--accent); }}
.search-wrap {{ flex: 1; max-width: 420px; position: relative; }}
.search-input {{
  width: 100%; border: 1px solid var(--border); background: var(--surface-2);
  color: var(--text); border-radius: 999px; padding: 7px 14px; font-size: 14px; outline: none;
}}
.search-input:focus {{ border-color: var(--accent); background: var(--surface); }}
.progress-pill {{
  display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--muted); white-space: nowrap;
}}
.progress-track {{
  width: 90px; height: 8px; background: var(--surface-2); border-radius: 999px; overflow: hidden;
}}
.progress-fill {{ height: 100%; width: 0%; background: var(--ok); transition: width 0.25s ease; }}
.tool-btn {{
  border: 1px solid var(--border); background: var(--surface-2); color: var(--text);
  border-radius: 8px; padding: 5px 10px; font-size: 13px; cursor: pointer; white-space: nowrap;
}}
.tool-btn:hover {{ border-color: var(--accent); }}

/* Sidebar */
.sidebar {{
  position: fixed; top: 58px; left: 0; bottom: 0; width: var(--sidebar-w);
  background: var(--surface); border-right: 1px solid var(--border);
  overflow-y: auto; padding: 12px 10px 40px; z-index: 30;
  transition: transform 0.25s ease;
}}
.nav-home, .nav-appendix {{
  display: block; padding: 7px 10px; border-radius: 8px; font-size: 13.5px;
  color: var(--text); margin-bottom: 3px;
}}
.nav-home {{ font-weight: 700; }}
.nav-appendix {{ font-weight: 600; color: var(--muted); }}
.nav-home:hover, .nav-appendix:hover {{ background: var(--surface-2); color: var(--text); text-decoration: none; }}
.nav-divider {{
  font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em;
  color: var(--accent); padding: 12px 10px 4px; margin-top: 8px; border-top: 1px solid var(--border);
}}
.sidebar-filter {{
  display: flex; align-items: center; justify-content: space-between;
  font-size: 12px; color: var(--muted); padding: 4px 10px 10px;
}}
.sidebar-filter label {{ display: flex; align-items: center; gap: 5px; cursor: pointer; }}
.stage-group {{ margin-bottom: 6px; border-radius: 8px; }}
.stage-group summary {{
  list-style: none; cursor: pointer; padding: 7px 10px; border-radius: 8px;
  font-size: 13px; font-weight: 700; display: flex; justify-content: space-between;
  align-items: center; gap: 6px; color: var(--text); background: var(--surface-2);
}}
.stage-group summary::-webkit-details-marker {{ display: none; }}
.st-count {{ font-size: 11px; font-weight: 600; color: var(--muted); white-space: nowrap; }}
.stage-links {{ padding: 4px 0 4px 4px; }}
.track-link {{
  display: block; font-size: 12px; font-weight: 700; color: var(--accent);
  padding: 6px 8px 2px; text-decoration: none;
}}
.lesson-link {{
  display: flex; align-items: flex-start; gap: 6px; padding: 5px 8px;
  border-radius: 6px; font-size: 13px; line-height: 1.4; color: var(--muted); text-decoration: none;
}}
.lesson-link:hover {{ background: var(--surface-2); color: var(--text); text-decoration: none; }}
.lesson-link.active {{ background: var(--accent-soft); color: var(--accent); font-weight: 600; }}
.lesson-link.done .done-dot {{ background: var(--ok); border-color: var(--ok); }}
.lesson-link.done .ll-title {{ color: var(--text); opacity: 0.85; }}
.lesson-link.hidden {{ display: none; }}
.done-dot {{
  width: 9px; height: 9px; border-radius: 50%; border: 1.5px solid var(--border);
  margin-top: 5px; flex-shrink: 0;
}}
.ll-num {{ font-family: ui-monospace, SFMono-Regular, Consolas, monospace; font-size: 11px; opacity: 0.7; margin-top: 2px; flex-shrink: 0; }}

.main {{
  margin-left: var(--sidebar-w); margin-top: 58px;
  padding: 28px 32px 90px; max-width: 1020px;
}}
.overlay {{ display: none; position: fixed; inset: 0; background: rgba(0, 0, 0, 0.45); z-index: 25; }}

/* Hero */
.hero {{
  background: linear-gradient(135deg, #1d4ed8 0%, #2563eb 55%, #0284c7 100%);
  color: #fff; border-radius: 18px; padding: 34px 32px; box-shadow: var(--shadow); margin-bottom: 24px;
}}
.hero-badge {{
  display: inline-block; background: rgba(255,255,255,0.2); padding: 4px 12px;
  border-radius: 999px; font-size: 12px; font-weight: 600; margin-bottom: 12px;
}}
.hero h1 {{ margin: 0 0 10px; font-size: 1.72rem; line-height: 1.3; }}
.hero-sub {{ margin: 0 0 22px; opacity: 0.94; font-size: 0.96rem; }}
.hero-stats {{ display: flex; flex-wrap: wrap; gap: 22px; margin-bottom: 22px; }}
.hero-stats strong {{ display: block; font-size: 1.42rem; line-height: 1.1; }}
.hero-stats span {{ font-size: 12px; opacity: 0.88; }}
.hero-actions {{ display: flex; flex-wrap: wrap; gap: 10px; }}
.btn-primary, .btn-ghost {{
  display: inline-block; padding: 8px 16px; border-radius: 10px; font-size: 13.5px;
  font-weight: 600; cursor: pointer; text-decoration: none;
}}
.btn-primary {{ background: #fff; color: #1d4ed8; }}
.btn-primary:hover {{ opacity: 0.95; text-decoration: none; }}
.btn-ghost {{ background: rgba(255,255,255,0.16); color: #fff; border: 1px solid rgba(255,255,255,0.4); }}
.btn-ghost:hover {{ background: rgba(255,255,255,0.25); text-decoration: none; }}

.intro-card, .appendix-card {{
  background: var(--surface); border: 1px solid var(--border); border-radius: 14px;
  padding: 24px 28px; margin-bottom: 28px; box-shadow: var(--shadow); scroll-margin-top: 74px;
}}
.appendix-card.hidden {{ display: none; }}
.stage-section {{ margin-bottom: 36px; scroll-margin-top: 76px; }}
.stage-banner {{
  display: flex; align-items: center; gap: 12px; margin: 28px 0 12px;
  padding-bottom: 8px; border-bottom: 2px solid var(--accent);
}}
.appendix-banner {{ margin-top: 0; border-bottom-color: var(--ok); }}
.stage-pill {{
  background: var(--accent); color: #fff; font-size: 12px; font-weight: 700;
  padding: 3px 10px; border-radius: 999px; white-space: nowrap;
}}
.appendix-pill {{ background: var(--ok); }}
.stage-banner h2 {{ margin: 0; font-size: 1.3rem; }}
.track-heading {{
  margin: 26px 0 12px; padding: 10px 14px; background: var(--accent-soft);
  border-left: 4px solid var(--accent); border-radius: 8px; font-size: 1.06rem; scroll-margin-top: 76px;
}}

/* Lesson Cards */
.lesson-card {{
  background: var(--surface); border: 1px solid var(--border); border-radius: 14px;
  padding: 22px 24px; margin-bottom: 20px; box-shadow: var(--shadow);
  scroll-margin-top: 74px; transition: border-color 0.2s ease;
}}
.lesson-card.done {{ border-left: 4px solid var(--ok); }}
.lesson-card.hidden {{ display: none; }}
.lesson-head {{
  display: flex; justify-content: space-between; align-items: flex-start; gap: 14px;
  padding-bottom: 12px; margin-bottom: 14px; border-bottom: 1px solid var(--border);
}}
.lesson-title-wrap {{ flex: 1; }}
.lesson-num {{
  display: inline-block; font-size: 12px; font-weight: 700; color: var(--accent);
  background: var(--accent-soft); padding: 2px 9px; border-radius: 999px; margin-right: 6px;
}}
.track-badge {{
  display: inline-block; font-size: 12px; font-weight: 600; color: var(--muted);
  background: var(--surface-2); padding: 2px 8px; border-radius: 999px;
}}
.lesson-head h3 {{ margin: 6px 0 0; font-size: 1.16rem; line-height: 1.35; }}
.check-label {{
  display: flex; align-items: center; gap: 6px; font-size: 13px; color: var(--muted);
  background: var(--surface-2); padding: 5px 10px; border-radius: 8px; cursor: pointer;
  white-space: nowrap; flex-shrink: 0; user-select: none;
}}
.lesson-card.done .check-label {{ background: var(--ok-soft); color: var(--ok); font-weight: 600; }}
.check-label input {{ accent-color: var(--ok); width: 15px; height: 15px; cursor: pointer; }}
.lesson-body p, .appendix-card p {{ margin: 0 0 12px; }}
.lesson-body ul, .lesson-body ol, .appendix-card ul, .appendix-card ol {{ margin: 6px 0 14px; padding-left: 22px; }}
.lesson-body li, .appendix-card li {{ margin-bottom: 5px; }}
.lesson-foot {{
  display: flex; justify-content: space-between; gap: 10px; margin-top: 16px;
  padding-top: 12px; border-top: 1px dashed var(--border); font-size: 13px;
}}
.pager-btn {{ padding: 4px 10px; border-radius: 6px; background: var(--surface-2); color: var(--text); }}
.pager-btn:hover {{ background: var(--accent-soft); color: var(--accent); text-decoration: none; }}

/* Callouts & Blockquotes */
.callout {{
  padding: 11px 14px; border-radius: 10px; margin: 10px 0 14px; border-left: 4px solid; font-size: 0.95rem;
}}
.callout-gist {{ background: var(--gist-bg); border-color: var(--gist-border); }}
.callout-pit {{ background: var(--warn-bg); border-color: var(--warn-border); }}
.callout-try {{ background: var(--try-bg); border-color: var(--try-border); }}
.ans-jump {{ font-weight: 700; font-size: 0.88rem; margin-left: 6px; white-space: nowrap; }}
blockquote {{
  margin: 12px 0; padding: 10px 14px; border-left: 4px solid var(--accent);
  background: var(--surface-2); border-radius: 8px; color: var(--text);
}}
blockquote p:last-child {{ margin-bottom: 0; }}
hr {{ border: none; border-top: 1px solid var(--border); margin: 18px 0; }}

/* SVG Diagrams */
.svg-wrap {{ margin: 10px 0 22px; overflow-x: auto; }}
.svg-fig {{ width: 100%; max-width: 820px; height: auto; display: block; border-radius: 12px; }}

/* Interactive Appendix Widgets */
.mini-toolbar {{ display: flex; gap: 8px; flex-wrap: wrap; margin: 10px 0 14px; }}
.ans-grid {{ display: grid; grid-template-columns: 1fr; gap: 7px; }}
.ans-card, .qa-card {{
  border: 1px solid var(--border); border-radius: 10px; background: var(--surface-2);
  overflow: hidden; scroll-margin-top: 76px;
}}
.ans-card[open], .qa-card[open] {{ background: var(--surface); border-color: var(--accent); }}
.ans-card summary, .qa-card summary {{
  list-style: none; cursor: pointer; padding: 9px 14px; display: flex;
  align-items: center; gap: 10px; font-weight: 600; font-size: 0.94rem;
}}
.ans-card summary::-webkit-details-marker, .qa-card summary::-webkit-details-marker {{ display: none; }}
.ans-num, .qa-num {{
  background: var(--accent-soft); color: var(--accent); font-size: 12px; font-weight: 700;
  padding: 2px 8px; border-radius: 999px; flex-shrink: 0;
}}
.ans-hint {{ font-size: 12px; color: var(--muted); font-weight: 400; flex: 1; }}
.ans-back {{ font-size: 12px; font-weight: 600; }}
.ans-body, .qa-body {{ padding: 10px 14px 12px; border-top: 1px dashed var(--border); font-size: 0.94rem; }}
.qa-card {{ margin-bottom: 8px; }}
.qa-q {{ flex: 1; }}

.dict-search-wrap {{ display: flex; align-items: center; gap: 10px; margin: 10px 0 16px; flex-wrap: wrap; }}
.dict-search-wrap .search-input {{ flex: 1; min-width: 240px; }}
.dict-count {{ font-size: 13px; color: var(--muted); white-space: nowrap; }}
.glossary-table tr.hidden {{ display: none; }}

.plan-item {{
  display: flex; align-items: flex-start; gap: 10px; padding: 8px 12px;
  border: 1px solid var(--border); border-radius: 8px; margin-bottom: 6px;
  background: var(--surface-2); cursor: pointer; font-size: 0.94rem;
}}
.plan-item.done {{ background: var(--ok-soft); border-color: var(--ok); text-decoration: none; opacity: 0.9; }}
.plan-item input {{ margin-top: 4px; width: 16px; height: 16px; accent-color: var(--ok); flex-shrink: 0; }}

/* Code */
.inline-code {{
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 0.88em; background: var(--surface-2); padding: 1px 6px;
  border-radius: 5px; border: 1px solid var(--border); color: var(--accent);
}}
.code-wrap {{
  margin: 12px 0 16px; border-radius: 10px; overflow: hidden;
  border: 1px solid #26324d; background: var(--code-bg);
}}
.code-head {{
  display: flex; justify-content: space-between; align-items: center;
  padding: 6px 12px; background: var(--code-head); font-size: 12px; color: #cbd5e1;
}}
.copy-btn {{
  background: rgba(255,255,255,0.1); color: #f8fafc; border: 1px solid rgba(255,255,255,0.2);
  border-radius: 6px; padding: 2px 9px; font-size: 12px; cursor: pointer;
}}
.copy-btn:hover {{ background: rgba(255,255,255,0.2); }}
.code-wrap pre {{
  margin: 0; padding: 14px 16px; overflow-x: auto; font-size: 0.85rem; line-height: 1.55;
  color: var(--code-text); font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
}}
.tok-kw {{ color: #93c5fd; font-weight: 600; }}
.tok-str {{ color: #86efac; }}
.tok-com {{ color: #94a3b8; font-style: italic; }}
.tok-num {{ color: #fcd34d; }}
.tok-pp {{ color: #f9a8d4; }}
.tok-ns {{ color: #67e8f9; }}

/* Tables */
.table-wrap {{ overflow-x: auto; margin: 12px 0 16px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 0.91rem; }}
th, td {{ border: 1px solid var(--border); padding: 8px 11px; text-align: left; vertical-align: top; }}
th {{ background: var(--surface-2); font-weight: 700; }}
.math {{ font-family: Georgia, "Times New Roman", serif; padding: 0 2px; }}

.search-banner {{
  display: none; background: var(--accent-soft); color: var(--text); border: 1px solid var(--accent);
  border-radius: 10px; padding: 10px 14px; margin-bottom: 16px; font-size: 14px;
}}
.top-fab {{
  position: fixed; right: 20px; bottom: 20px; width: 42px; height: 42px; border-radius: 50%;
  border: 1px solid var(--border); background: var(--surface); color: var(--text);
  box-shadow: var(--shadow); cursor: pointer; font-size: 18px; z-index: 20;
}}

@media (max-width: 900px) {{
  .menu-btn {{ display: inline-flex; }}
  .brand, .progress-track {{ display: none; }}
  .sidebar {{ transform: translateX(-100%); box-shadow: var(--shadow); }}
  .sidebar.open {{ transform: translateX(0); }}
  .overlay.show {{ display: block; }}
  .main {{ margin-left: 0; padding: 18px 14px 70px; }}
  .lesson-card, .appendix-card {{ padding: 16px; }}
  .lesson-head {{ flex-direction: column; }}
}}

@media print {{
  .topbar, .sidebar, .top-fab, .check-label, .lesson-foot, .copy-btn, .hero-actions, .mini-toolbar, .dict-search-wrap, .ans-jump, .ans-back {{ display: none !important; }}
  .main {{ margin: 0; padding: 0; max-width: none; }}
  .lesson-card, .svg-wrap, .code-wrap {{ break-inside: avoid; box-shadow: none; border-color: #ccc; }}
  body {{ background: #fff; color: #000; }}
  .hero {{ background: #1d4ed8 !important; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
}}
</style>
</head>
<body>
<header class="topbar">
  <button class="menu-btn" type="button" onclick="toggleSidebar()" aria-label="菜单">☰</button>
  <div class="brand">C++ <span>108 课 + 8 大附录</span></div>
  <div class="search-wrap">
    <input id="searchInput" class="search-input" type="search" placeholder="全书搜索（如：指针、epoll、kqueue、macOS、LRU）..." oninput="applyFilters()">
  </div>
  <div class="progress-pill">
    <div class="progress-track"><div class="progress-fill" id="progressFill"></div></div>
    <span id="progressText">0 / {len(lessons_meta)}</span>
  </div>
  <button class="tool-btn" type="button" onclick="changeFont(-1)" title="缩小字号">A-</button>
  <button class="tool-btn" type="button" onclick="changeFont(1)" title="放大字号">A+</button>
  <button class="tool-btn" type="button" id="themeBtn" onclick="toggleTheme()">🌙 深色</button>
</header>

<div class="overlay" id="overlay" onclick="toggleSidebar(false)"></div>

<nav class="sidebar" id="sidebar" aria-label="课程目录">
  <div class="sidebar-filter">
    <label><input type="checkbox" id="onlyTodo" onchange="applyFilters()"> 仅看未学</label>
    <a href="javascript:void(0)" onclick="resetProgress()" title="清空本地勾选记录">重置进度</a>
  </div>
  {"".join(sidebar_parts)}
</nav>

<main class="main" id="mainContent">
  <div class="search-banner" id="searchBanner"></div>
  {"".join(body_parts)}
</main>

<button class="top-fab" type="button" onclick="window.scrollTo({{top:0,behavior:'smooth'}})" title="回到顶部">↑</button>

<script>
const LESSONS = {meta_json};
const STORE_DONE = "cpp108_done_v1";
const STORE_PLAN = "cpp108_plan_v1";
const STORE_THEME = "cpp108_theme_v1";
const STORE_FONT = "cpp108_font_v1";

let doneSet = new Set();
let planSet = new Set();
try {{
  const s1 = JSON.parse(localStorage.getItem(STORE_DONE) || "[]");
  if (Array.isArray(s1)) doneSet = new Set(s1.map(Number));
  const s2 = JSON.parse(localStorage.getItem(STORE_PLAN) || "[]");
  if (Array.isArray(s2)) planSet = new Set(s2.map(String));
}} catch (e) {{}}

function saveDone() {{ try {{ localStorage.setItem(STORE_DONE, JSON.stringify(Array.from(doneSet))); }} catch (e) {{}} }}
function savePlan() {{ try {{ localStorage.setItem(STORE_PLAN, JSON.stringify(Array.from(planSet))); }} catch (e) {{}} }}

function toggleLesson(num, checked) {{
  if (checked) doneSet.add(num); else doneSet.delete(num);
  saveDone();
  syncUI();
}}

function togglePlan(id, checked) {{
  if (checked) planSet.add(id); else planSet.delete(id);
  savePlan();
  syncPlans();
}}

function resetProgress() {{
  if (!confirm("确定清空所有课程与周计划勾选记录吗？")) return;
  doneSet.clear(); planSet.clear();
  saveDone(); savePlan();
  syncUI(); syncPlans(); applyFilters();
}}

function syncUI() {{
  const total = LESSONS.length;
  const count = doneSet.size;
  document.getElementById("progressText").textContent = `${{count}} / ${{total}}`;
  document.getElementById("progressFill").style.width = `${{total ? (count / total * 100) : 0}}%`;

  const stageTotals = {{}};
  const stageDone = {{}};
  LESSONS.forEach(l => {{
    stageTotals[l.stage] = (stageTotals[l.stage] || 0) + 1;
    if (doneSet.has(l.num)) stageDone[l.stage] = (stageDone[l.stage] || 0) + 1;
    const card = document.getElementById(`lesson-${{l.num}}`);
    if (card) {{
      card.classList.toggle("done", doneSet.has(l.num));
      const cb = card.querySelector(".lesson-check");
      if (cb) cb.checked = doneSet.has(l.num);
    }}
    const link = document.querySelector(`.lesson-link[data-lesson="${{l.num}}"]`);
    if (link) link.classList.toggle("done", doneSet.has(l.num));
  }});
  Object.keys(stageTotals).forEach(st => {{
    const el = document.getElementById(`st-count-${{st}}`);
    if (el) el.textContent = `${{stageDone[st] || 0}}/${{stageTotals[st]}}`;
  }});
}}

function syncPlans() {{
  document.querySelectorAll(".plan-check").forEach(cb => {{
    const id = cb.getAttribute("data-plan");
    cb.checked = planSet.has(id);
    const lbl = cb.closest(".plan-item");
    if (lbl) lbl.classList.toggle("done", cb.checked);
  }});
}}

function applyFilters() {{
  const q = (document.getElementById("searchInput").value || "").trim().toLowerCase();
  const onlyTodo = document.getElementById("onlyTodo").checked;
  let visible = 0;

  LESSONS.forEach(l => {{
    const card = document.getElementById(`lesson-${{l.num}}`);
    const link = document.querySelector(`.lesson-link[data-lesson="${{l.num}}"]`);
    const isDone = doneSet.has(l.num);
    let match = true;
    if (onlyTodo && isDone) match = false;
    if (match && q) {{
      const hay = (card ? card.textContent : l.title).toLowerCase();
      match = hay.includes(q);
    }}
    if (card) card.classList.toggle("hidden", !match);
    if (link) link.classList.toggle("hidden", !match);
    if (match) visible++;
  }});

  let appMatches = 0;
  document.querySelectorAll(".appendix-card").forEach(ap => {{
    if (!q) {{ ap.classList.remove("hidden"); return; }}
    const ok = ap.textContent.toLowerCase().includes(q);
    ap.classList.toggle("hidden", !ok);
    if (ok) appMatches++;
  }});

  document.querySelectorAll(".stage-group").forEach(grp => {{
    const hasMatch = grp.querySelector(".lesson-link:not(.hidden)") !== null;
    if (q) grp.open = hasMatch;
  }});

  const banner = document.getElementById("searchBanner");
  if (q || onlyTodo) {{
    banner.style.display = "block";
    banner.textContent = `显示 ${{visible}} / ${{LESSONS.length}} 节正课`
      + (q ? ` · 匹配 ${{appMatches}} 个附录` : "")
      + (q ? `（关键词：“${{q}}”）` : "");
  }} else {{
    banner.style.display = "none";
  }}
}}

function filterGlossary() {{
  const q = (document.getElementById("dictSearch").value || "").trim().toLowerCase();
  const rows = document.querySelectorAll(".glossary-table tbody tr");
  let shown = 0;
  rows.forEach(tr => {{
    const ok = !q || tr.textContent.toLowerCase().includes(q);
    tr.classList.toggle("hidden", !ok);
    if (ok) shown++;
  }});
  const cnt = document.getElementById("dictCount");
  if (cnt) cnt.textContent = `显示 ${{shown}} / ${{rows.length}} 条`;
}}

function toggleGroup(sel, open) {{
  document.querySelectorAll(sel).forEach(el => {{ el.open = open; }});
}}

function openAnswer(num) {{
  const el = document.getElementById(`ans-${{num}}`);
  if (el) el.open = true;
}}

function jumpToNextUnfinished() {{
  const next = LESSONS.find(l => !doneSet.has(l.num));
  if (!next) {{ alert("恭喜！108 课你已经全部勾选完成啦！"); return; }}
  const el = document.getElementById(`lesson-${{next.num}}`);
  const grp = document.querySelector(`.stage-group[data-stage="${{next.stage}}"]`);
  if (grp) grp.open = true;
  if (el) el.scrollIntoView({{ behavior: "smooth", block: "start" }});
}}

function copyCode(btn) {{
  const code = btn.closest(".code-wrap").querySelector("code").textContent;
  const done = () => {{
    btn.textContent = "已复制!";
    setTimeout(() => btn.textContent = "复制代码", 1400);
  }};
  if (navigator.clipboard && navigator.clipboard.writeText) {{
    navigator.clipboard.writeText(code).then(done).catch(() => fallbackCopy(code, done));
  }} else {{
    fallbackCopy(code, done);
  }}
}}

function fallbackCopy(text, done) {{
  const ta = document.createElement("textarea");
  ta.value = text;
  document.body.appendChild(ta);
  ta.select();
  try {{ document.execCommand("copy"); }} catch (e) {{}}
  document.body.removeChild(ta);
  done();
}}

function toggleTheme() {{
  const cur = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
  document.documentElement.setAttribute("data-theme", cur);
  document.getElementById("themeBtn").textContent = cur === "dark" ? "☀️ 浅色" : "🌙 深色";
  try {{ localStorage.setItem(STORE_THEME, cur); }} catch (e) {{}}
}}

function changeFont(delta) {{
  let sz = 16;
  try {{ sz = parseInt(localStorage.getItem(STORE_FONT) || "16", 10); }} catch (e) {{}}
  sz = Math.min(20, Math.max(13, sz + delta));
  document.documentElement.style.setProperty("--font-size", `${{sz}}px`);
  try {{ localStorage.setItem(STORE_FONT, String(sz)); }} catch (e) {{}}
}}

function toggleSidebar(force) {{
  const sb = document.getElementById("sidebar");
  const ov = document.getElementById("overlay");
  const open = typeof force === "boolean" ? force : !sb.classList.contains("open");
  sb.classList.toggle("open", open);
  ov.classList.toggle("show", open);
}}

document.querySelectorAll(".sidebar a").forEach(a => {{
  a.addEventListener("click", () => {{ if (window.innerWidth <= 900) toggleSidebar(false); }});
}});

const observer = new IntersectionObserver(entries => {{
  entries.forEach(entry => {{
    if (entry.isIntersecting) {{
      const num = entry.target.getAttribute("data-lesson");
      document.querySelectorAll(".lesson-link.active").forEach(x => x.classList.remove("active"));
      const active = document.querySelector(`.lesson-link[data-lesson="${{num}}"]`);
      if (active) {{
        active.classList.add("active");
        const grp = active.closest(".stage-group");
        if (grp && !grp.open && !document.getElementById("searchInput").value.trim()) grp.open = true;
      }}
    }}
  }});
}}, {{ rootMargin: "-70px 0px -75% 0px", threshold: 0 }});

window.addEventListener("beforeprint", () => {{
  document.querySelectorAll("details.ans-card, details.qa-card").forEach(d => {{ d.open = true; }});
}});

(function init() {{
  let theme = null;
  try {{ theme = localStorage.getItem(STORE_THEME); }} catch (e) {{}}
  if (!theme) theme = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  document.documentElement.setAttribute("data-theme", theme);
  document.getElementById("themeBtn").textContent = theme === "dark" ? "☀️ 浅色" : "🌙 深色";

  try {{
    const sz = parseInt(localStorage.getItem(STORE_FONT) || "16", 10);
    if (sz >= 13 && sz <= 20) document.documentElement.style.setProperty("--font-size", `${{sz}}px`);
  }} catch (e) {{}}

  syncUI();
  syncPlans();
  filterGlossary();
  document.querySelectorAll(".lesson-card").forEach(c => observer.observe(c));
}})();
</script>
</body>
</html>
"""
    HTML_PATH.write_text(page, encoding="utf-8")
    print(
        f"Built {HTML_PATH} ({HTML_PATH.stat().st_size:,} bytes), "
        f"{len(stages)} stages, {len(lessons_meta)} lessons, {len(appendices)} appendices."
    )


if __name__ == "__main__":
    build_html()
