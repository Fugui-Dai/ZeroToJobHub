import html
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MD_PATH = BASE_DIR / "SpringBoot从零到求职完整教程.md"
OUT_HTML = BASE_DIR / "SpringBoot从零到求职完整教程.html"


def highlight_code(code: str, lang: str) -> str:
    """Single-pass safe regex tokenizer so HTML escaping and tokens never collide."""
    lang = (lang or "").strip().lower()
    if lang in ("text", "plain", ""):
        return html.escape(code)

    patterns = {
        "java": [
            ("com", r"//[^\n]*|/\*[\s\S]*?\*/"),
            ("str", r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\''),
            ("ann", r"@[A-Za-z_]\w*"),
            ("kw", r"\b(?:public|private|protected|class|interface|record|enum|extends|implements|static|final|void|return|new|if|else|for|while|try|catch|finally|throw|throws|package|import|this|super|true|false|null|var|default|switch|case|break|continue|boolean|int|long|double|float|byte|char|short)\b"),
            ("num", r"\b\d+(?:\.\d+)?[LlFfDd]?\b"),
        ],
        "sql": [
            ("com", r"--[^\n]*|/\*[\s\S]*?\*/"),
            ("str", r"'(?:''|[^'])*'"),
            ("kw", r"(?i:\b(?:CREATE|TABLE|PRIMARY|KEY|UNIQUE|NOT|NULL|DEFAULT|COMMENT|ENGINE|CHARSET|BIGINT|UNSIGNED|VARCHAR|TINYINT|INT|DECIMAL|DATETIME|TEXT|CURRENT_TIMESTAMP|ON|UPDATE|SELECT|FROM|WHERE|AND|OR|INSERT|INTO|VALUES|DELETE|SET|ORDER|BY|LIMIT|GROUP|HAVING|JOIN|LEFT|RIGHT|INNER|AS|IN|LIKE|BETWEEN|EXPLAIN|BEGIN|COMMIT|ROLLBACK|FOR|DROP|ALTER|PARTITION|DESC|ASC|INDEX|USING|SHOW|STATUS)\b)"),
            ("num", r"\b\d+(?:\.\d+)?\b"),
        ],
        "yaml": [
            ("com", r"#[^\n]*"),
            ("str", r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\''),
            ("kw", r"\b(?:true|false|null)\b"),
            ("num", r"(?<=[:\s])\d+(?:\.\d+)?(?=\s|$)"),
        ],
        "bash": [
            ("com", r"#[^\n]*"),
            ("str", r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\''),
            ("kw", r"\b(?:git|mvn|java|javac|jmeter|docker|buildx|compose|tail|grep|ps|ss|free|df|top|printf|jstack|jstat|jmap|netstat|findstr|ulimit|sudo|ufw|firewall-cmd|systemctl|journalctl|certbot|brew|apt|dnf|lsof|kill|which|where|export|source|echo|readlink|dirname|usermod|update-alternatives|mkdir|sh|cd|ls|rm|curl)\b"),
            ("num", r"(?<!\w)-\w+"),
        ],
        "powershell": [
            ("com", r"#[^\n]*"),
            ("str", r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\''),
            ("kw", r"\b(?:winget|install|where|java|netstat|findstr|taskkill|Get-Content|Select-String|Get-NetTCPConnection|Stop-Process|curl\.exe|mvn|docker)\b"),
            ("num", r"(?<!\w)-\w+"),
        ],
        "ini": [
            ("com", r"[;#][^\n]*"),
            ("kw", r"(?m:^\[[^\]]+\]$)"),
            ("key", r"(?m:^[A-Za-z0-9_.\-]+(?=\s*=))"),
            ("str", r'"(?:\\.|[^"\\])*"'),
        ],
        "markdown": [
            ("kw", r"(?m:^#{1,4}\s+[^\n]+$)"),
            ("key", r"\*\*[^*\n]+\*\*"),
            ("num", r"`[^`\n]+`"),
        ],
        "xml": [
            ("com", r"<!--[\s\S]*?-->"),
            ("str", r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\''),
            ("kw", r"</?[A-Za-z_][\w:.-]*|/?>"),
        ],
        "dockerfile": [
            ("com", r"#[^\n]*"),
            ("str", r'"(?:\\.|[^"\\])*"'),
            ("kw", r"(?m:^(?:FROM|WORKDIR|COPY|RUN|EXPOSE|ENTRYPOINT|ENV|ARG|CMD|AS|USER)\b)"),
        ],
        "nginx": [
            ("com", r"#[^\n]*"),
            ("str", r'"(?:\\.|[^"\\])*"'),
            ("kw", r"\b(?:upstream|server|listen|server_name|location|proxy_pass|proxy_set_header)\b"),
            ("num", r"\b\d+\b"),
        ],
        "lua": [
            ("com", r"--[^\n]*"),
            ("str", r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\''),
            ("kw", r"\b(?:if|then|else|elseif|end|return|local|function|and|or|not|true|false|nil)\b"),
            ("num", r"\b\d+\b"),
        ],
    }

    spec = patterns.get(lang)
    if not spec:
        return html.escape(code)

    # Special YAML key coloring safely before single-pass? Handle keys as token type.
    if lang == "yaml":
        spec = [("key", r"(?m:^(\s*-?\s*[A-Za-z0-9_.\-]+)(?=\s*:))")] + spec

    master = re.compile("|".join(f"(?P<{name}>{pat})" for name, pat in spec))
    out = []
    pos = 0
    for m in master.finditer(code):
        if m.start() > pos:
            out.append(html.escape(code[pos:m.start()]))
        kind = m.lastgroup
        text = html.escape(m.group(0))
        out.append(f'<span class="tok-{kind}">{text}</span>')
        pos = m.end()
    if pos < len(code):
        out.append(html.escape(code[pos:]))
    return "".join(out)


def render_inline(text: str) -> str:
    """Safely render inline markdown: code spans, links, bold, italic."""
    code_tokens = []

    def stash_code(m):
        idx = len(code_tokens)
        code_tokens.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00CODE{idx}\x00"

    text = re.sub(r"`([^`]+)`", stash_code, text)

    link_tokens = []

    def stash_link(m):
        idx = len(link_tokens)
        label = render_inline_no_links(m.group(1))
        url = html.escape(m.group(2), quote=True)
        link_tokens.append(f'<a href="{url}" target="_blank" rel="noopener">{label}</a>')
        return f"\x00LINK{idx}\x00"

    text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", stash_link, text)
    text = render_inline_no_links(text)

    for idx, val in enumerate(link_tokens):
        text = text.replace(f"\x00LINK{idx}\x00", val)
    for idx, val in enumerate(code_tokens):
        text = text.replace(f"\x00CODE{idx}\x00", val)
    return text


def render_inline_no_links(text: str) -> str:
    esc = html.escape(text)
    esc = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc)
    esc = re.sub(r"(?<!\*)\*([^*\n]+?)\*(?!\*)", r"<em>\1</em>", esc)
    return esc


def render_blocks(md_text: str, check_counter: list) -> str:
    """Convert a section's Markdown text into clean HTML blocks."""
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

        # Horizontal rule
        if re.fullmatch(r"-{3,}|\*{3,}", stripped):
            out.append("<hr>")
            i += 1
            continue

        # Fenced code block
        m_fence = re.match(r"^```([A-Za-z0-9_+-]*)\s*$", stripped)
        if m_fence:
            lang = m_fence.group(1) or "text"
            code_lines = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # consume closing ```
            code_raw = "\n".join(code_lines)
            highlighted = highlight_code(code_raw, lang)
            lang_label = html.escape(lang.upper())
            out.append(
                f'<div class="code-block">'
                f'<div class="code-head"><span class="code-lang">{lang_label}</span>'
                f'<button type="button" class="copy-btn" onclick="copyCode(this)">复制</button></div>'
                f'<pre><code class="lang-{html.escape(lang)}">{highlighted}</code></pre>'
                f'</div>'
            )
            continue

        # Headings inside section (### / ####)
        m_h = re.match(r"^(#{3,4})\s+(.*)$", stripped)
        if m_h:
            lvl = len(m_h.group(1))
            out.append(f"<h{lvl}>{render_inline(m_h.group(2))}</h{lvl}>")
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            bq_lines = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            inner = render_blocks("\n".join(bq_lines), check_counter)
            out.append(f'<blockquote class="callout">{inner}</blockquote>')
            continue

        # GFM table
        if (
            "|" in line
            and i + 1 < n
            and re.match(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?\s*$", lines[i + 1])
        ):
            def split_row(r: str):
                r = r.strip()
                if r.startswith("|"):
                    r = r[1:]
                if r.endswith("|") and not r.endswith(r"\|"):
                    r = r[:-1]
                return [c.strip().replace(r"\|", "|") for c in re.split(r"(?<!\\)\|", r)]

            headers = split_row(line)
            i += 2  # skip header & separator
            rows = []
            while i < n and lines[i].strip() and "|" in lines[i]:
                rows.append(split_row(lines[i]))
                i += 1
            thead = "".join(f"<th>{render_inline(h)}</th>" for h in headers)
            tbody_rows = []
            for r in rows:
                tds = "".join(f"<td>{render_inline(c)}</td>" for c in r)
                tbody_rows.append(f"<tr>{tds}</tr>")
            out.append(
                f'<div class="table-wrap"><table><thead><tr>{thead}</tr></thead>'
                f'<tbody>{"".join(tbody_rows)}</tbody></table></div>'
            )
            continue

        # Lists (ordered or unordered, supporting 1-level nesting and checkboxes)
        if re.match(r"^(\s*)(?:[-*]|\d+\.)\s+", line):
            list_html, i = parse_list(lines, i, check_counter)
            out.append(list_html)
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
                or re.fullmatch(r"-{3,}|\*{3,}", ns)
                or re.match(r"^(\s*)(?:[-*]|\d+\.)\s+", nxt)
                or (
                    "|" in nxt
                    and i + 1 < n
                    and re.match(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?\s*$", lines[i + 1])
                )
            ):
                break
            para_lines.append(ns)
            i += 1
        out.append(f"<p>{render_inline(' '.join(para_lines))}</p>")

    return "\n".join(out)


def parse_list(lines, start_idx, check_counter):
    n = len(lines)
    m0 = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", lines[start_idx])
    base_indent = len(m0.group(1))
    is_ordered = m0.group(2)[0].isdigit()
    start_attr = ""
    if is_ordered:
        start_num = int(m0.group(2)[:-1])
        if start_num != 1:
            start_attr = f' start="{start_num}"'
    tag = "ol" if is_ordered else "ul"
    items = []
    i = start_idx

    while i < n:
        line = lines[i]
        if not line.strip():
            # peek ahead: only stop if next non-empty line is not deeper/same list
            break
        m = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", line)
        if not m:
            break
        indent = len(m.group(1))
        if indent < base_indent:
            break
        if indent > base_indent:
            sub_html, i = parse_list(lines, i, check_counter)
            if items:
                items[-1] = items[-1][:-5] + sub_html + "</li>"
            continue
        cur_ordered = m.group(2)[0].isdigit()
        if cur_ordered != is_ordered:
            break
        content = m.group(3)
        i += 1

        # Collect continuation nested lines (code blocks, blockquotes, or deeper list items)
        sub_parts = []
        while i < n and lines[i].strip():
            nxt = lines[i]
            m_sub = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", nxt)
            if m_sub and len(m_sub.group(1)) > base_indent:
                sub_html, i = parse_list(lines, i, check_counter)
                sub_parts.append(sub_html)
            elif nxt.startswith(" " * (base_indent + 2)) and nxt.strip().startswith(">"):
                bq_lines = []
                while i < n and lines[i].startswith(" " * (base_indent + 2)) and lines[i].strip().startswith(">"):
                    bq_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                    i += 1
                sub_parts.append(f'<blockquote class="callout">{render_blocks(chr(10).join(bq_lines), check_counter)}</blockquote>')
            elif nxt.startswith(" " * (base_indent + 2)) and nxt.strip().startswith("```"):
                lang = nxt.strip()[3:].strip() or "text"
                i += 1
                cl = []
                while i < n and not lines[i].strip().startswith("```"):
                    cl.append(re.sub(rf"^ {{0,{base_indent + 2}}}", "", lines[i]))
                    i += 1
                i += 1
                raw = "\n".join(cl)
                sub_parts.append(
                    f'<div class="code-block"><div class="code-head">'
                    f'<span class="code-lang">{html.escape(lang.upper())}</span>'
                    f'<button type="button" class="copy-btn" onclick="copyCode(this)">复制</button></div>'
                    f'<pre><code class="lang-{html.escape(lang)}">{highlight_code(raw, lang)}</code></pre></div>'
                )
            elif nxt.startswith(" " * (base_indent + 2)) and not m_sub:
                content += " " + nxt.strip()
                i += 1
            else:
                break

        # Checkbox detection
        m_chk = re.match(r"^\[( |x|X)\]\s+(.*)$", content)
        if m_chk:
            check_counter[0] += 1
            cid = f"chk-{check_counter[0]}"
            checked = " checked" if m_chk.group(1).lower() == "x" else ""
            item_html = (
                f'<li class="task-item"><label class="task-label">'
                f'<input type="checkbox" class="job-chk" data-chk-id="{cid}"{checked}>'
                f'<span>{render_inline(m_chk.group(2))}</span></label>{"".join(sub_parts)}</li>'
            )
        else:
            item_html = f"<li>{render_inline(content)}{''.join(sub_parts)}</li>"
        items.append(item_html)

    return f"<{tag}{start_attr}>{''.join(items)}</{tag}>", i


def parse_document(md: str):
    """Split markdown into intro, stages (with lessons), and multiple appendices."""
    lines = md.splitlines()
    title = ""
    subtitle_lines = []
    intro_blocks = []
    stages = []
    appendices = []

    current_stage = None
    current_lesson = None
    current_appendix = None
    mode = "header"  # header | intro | stage | lesson | appendix

    i = 0
    in_fence = False
    while i < len(lines):
        line = lines[i]
        stripped_line = line.strip()
        if stripped_line.startswith("```"):
            in_fence = not in_fence
            if mode == "header":
                subtitle_lines.append(line)
            elif mode == "intro":
                intro_blocks.append(line)
            elif mode == "stage":
                current_stage["intro"].append(line)
            elif mode == "lesson":
                current_lesson["lines"].append(line)
            elif mode == "appendix":
                current_appendix["lines"].append(line)
            i += 1
            continue
        if in_fence:
            if mode == "header":
                subtitle_lines.append(line)
            elif mode == "intro":
                intro_blocks.append(line)
            elif mode == "stage":
                current_stage["intro"].append(line)
            elif mode == "lesson":
                current_lesson["lines"].append(line)
            elif mode == "appendix":
                current_appendix["lines"].append(line)
            i += 1
            continue
        if line.startswith("# ") and not line.startswith("## "):
            heading = line[2:].strip()
            if not title:
                title = heading
                mode = "header"
            elif heading.startswith("阶段"):
                if current_lesson:
                    current_stage["lessons"].append(current_lesson)
                    current_lesson = None
                if current_stage:
                    stages.append(current_stage)
                stage_idx = len(stages) + 1
                current_stage = {
                    "id": f"stage-{stage_idx}",
                    "num": stage_idx,
                    "title": heading,
                    "intro": [],
                    "lessons": [],
                }
                mode = "stage"
            else:
                mode = "intro"
                intro_blocks.append(line)
        elif line.startswith("## "):
            h2 = line[3:].strip()
            if mode == "header":
                mode = "intro"
                intro_blocks.append(line)
            elif h2.startswith("附录"):
                if current_lesson:
                    current_stage["lessons"].append(current_lesson)
                    current_lesson = None
                if current_stage:
                    stages.append(current_stage)
                    current_stage = None
                if current_appendix:
                    appendices.append(current_appendix)
                app_idx = len(appendices) + 1
                current_appendix = {
                    "id": f"appendix-{app_idx}",
                    "num": app_idx,
                    "heading": h2,
                    "lines": [],
                }
                mode = "appendix"
            elif h2.startswith("第 ") and " 课：" in h2:
                if current_lesson:
                    current_stage["lessons"].append(current_lesson)
                m_num = re.match(r"^第\s*(\d+)\s*课：(.*)$", h2)
                lnum = int(m_num.group(1))
                ltitle = m_num.group(2).strip()
                current_lesson = {
                    "num": lnum,
                    "id": f"lesson-{lnum}",
                    "title": ltitle,
                    "full_title": h2,
                    "lines": [],
                }
                mode = "lesson"
            else:
                if mode == "intro":
                    intro_blocks.append(line)
                elif mode == "appendix":
                    current_appendix["lines"].append(line)
                elif mode == "lesson":
                    current_lesson["lines"].append(line)
                elif mode == "stage":
                    current_stage["intro"].append(line)
        else:
            if mode == "header":
                subtitle_lines.append(line)
            elif mode == "intro":
                intro_blocks.append(line)
            elif mode == "stage":
                current_stage["intro"].append(line)
            elif mode == "lesson":
                current_lesson["lines"].append(line)
            elif mode == "appendix":
                current_appendix["lines"].append(line)
        i += 1

    if current_lesson and current_stage:
        current_stage["lessons"].append(current_lesson)
    if current_stage:
        stages.append(current_stage)
    if current_appendix:
        appendices.append(current_appendix)

    return title, "\n".join(subtitle_lines).strip(), "\n".join(intro_blocks).strip(), stages, appendices


def build():
    md = MD_PATH.read_text(encoding="utf-8")
    title, subtitle_md, intro_md, stages, appendices = parse_document(md)

    check_counter = [0]
    subtitle_html = render_blocks(subtitle_md, check_counter)
    intro_html = render_blocks(intro_md, check_counter)

    all_lessons = []
    for st in stages:
        for ls in st["lessons"]:
            all_lessons.append(ls)

    total_lessons = len(all_lessons)
    assert total_lessons == 49, f"Expected 49 lessons (0..48), got {total_lessons}"
    assert [l["num"] for l in all_lessons] == list(range(0, 49)), "Lesson numbering gap detected!"
    assert len(appendices) == 3, f"Expected 3 appendices, got {len(appendices)}"

    # Build sidebar TOC and main content
    toc_html = ['<a class="toc-top-link" href="#overview">📖 导读与名词一表通</a>']
    stages_html = []

    lesson_pos = 0
    for st in stages:
        st_id = st["id"]
        st_num = st["num"]
        short_title = st["title"].split("：")[0] + "：" + st["title"].split("：")[1].split("（")[0]
        range_label = f"第 {st['lessons'][0]['num']}～{st['lessons'][-1]['num']} 课"
        lesson_links = []
        lesson_cards = []

        for ls in st["lessons"]:
            lesson_pos += 1
            lnum = ls["num"]
            lid = ls["id"]
            lbody_md = "\n".join(ls["lines"])
            lbody_html = render_blocks(lbody_md, check_counter)
            badge = ""
            if lnum == 0:
                badge = '<span class="env-tag">环境起跑</span>'
            elif lnum in (30, 43):
                badge = '<span class="milestone-tag">里程碑项目</span>'
            elif lnum in (1, 3, 19, 26, 27, 39, 44, 46, 47, 48):
                badge = '<span class="supp-tag">求职补强</span>'

            prev_btn = (
                f'<a class="nav-link" href="#lesson-{lnum - 1}" onclick="openLesson({lnum - 1})">← 第 {lnum - 1} 课</a>'
                if lnum > 0
                else "<span></span>"
            )
            next_btn = (
                f'<a class="nav-link" href="#lesson-{lnum + 1}" onclick="openLesson({lnum + 1})">第 {lnum + 1} 课 →</a>'
                if lnum < total_lessons - 1
                else '<a class="nav-link" href="#appendix-1">附录速查 →</a>'
            )

            default_open = " open" if lnum <= 1 else ""
            search_blob = html.escape(re.sub(r"\s+", " ", f"{ls['full_title']} {lbody_md}").lower(), quote=True)

            lesson_cards.append(
                f'<article class="lesson-card{default_open}" id="{lid}" data-lesson="{lnum}" data-stage="{st_num}" data-search="{search_blob}">'
                f'<div class="lesson-head">'
                f'<label class="lesson-check" title="标记本课已学完" onclick="event.stopPropagation()">'
                f'<input type="checkbox" class="lesson-chk" data-lesson="{lnum}" onchange="toggleLesson({lnum}, this.checked)">'
                f'<span class="check-ui"></span></label>'
                f'<button type="button" class="lesson-toggle" onclick="toggleCard({lnum})">'
                f'<span class="lesson-num">第 {lnum} 课</span>'
                f'<span class="lesson-title">{render_inline(ls["title"])}</span>'
                f'{badge}'
                f'<span class="chevron" aria-hidden="true">▾</span>'
                f'</button></div>'
                f'<div class="lesson-body">{lbody_html}'
                f'<div class="lesson-foot">'
                f'{prev_btn}'
                f'<button type="button" class="done-btn" data-done-btn="{lnum}" onclick="toggleLesson({lnum})">标记为已学完</button>'
                f'{next_btn}'
                f'</div></div></article>'
            )

            lesson_links.append(
                f'<a class="toc-lesson" href="#lesson-{lnum}" data-toc-lesson="{lnum}" onclick="onTocClick({lnum})">'
                f'<span class="toc-dot"></span><span class="toc-lnum">{lnum:02d}</span>'
                f'<span class="toc-ltext">{html.escape(ls["title"])}</span></a>'
            )

        toc_html.append(
            f'<div class="toc-stage" data-toc-stage="{st_num}">'
            f'<button type="button" class="toc-stage-btn" onclick="toggleTocStage({st_num})">'
            f'<span>{html.escape(short_title)}</span>'
            f'<span class="toc-stage-count" data-stage-count="{st_num}">0/{len(st["lessons"])}</span>'
            f'</button>'
            f'<div class="toc-lessons">{"".join(lesson_links)}</div></div>'
        )

        st_intro_html = render_blocks("\n".join(st["intro"]), check_counter)
        stages_html.append(
            f'<section class="stage-section" id="{st_id}" data-stage-section="{st_num}">'
            f'<div class="stage-banner">'
            f'<div class="stage-meta">STAGE {st_num} · {range_label}</div>'
            f'<h2 class="stage-heading">{html.escape(st["title"])}</h2>'
            f'<div class="stage-intro">{st_intro_html}</div>'
            f'<div class="stage-progress-pill" data-stage-pill="{st_num}">已完成 0 / {len(st["lessons"])}</div>'
            f'</div>'
            f'{"".join(lesson_cards)}</section>'
        )

    app_icons = {1: "⚠️ ", 2: "🚑 ", 3: "🎤 "}
    appendices_html = []
    for app in appendices:
        aid = app["id"]
        anum = app["num"]
        aheading = app["heading"]
        abody_md = "\n".join(app["lines"]).strip()
        # Strip trailing horizontal rule separator before the next appendix
        abody_md = re.sub(r"\n+---\s*$", "", abody_md).strip()
        abody_html = render_blocks(abody_md, check_counter)
        extra_toolbar = ""
        if anum == 3:
            # Wrap only each Q&A blockquote directly inside <li> (never swallow the top "怎么练" callout)
            abody_html = re.sub(
                r'<blockquote class="callout">((?:(?!<blockquote class="callout">|</blockquote>)[\s\S])*)</blockquote>(?=</li>)',
                r'<details class="qa-ans"><summary>点击展开 60 秒示范答法（先试着自己说！）</summary><div class="qa-body">\1</div></details>',
                abody_html,
            )
            extra_toolbar = (
                '<div class="app-toolbar">'
                '<button type="button" class="tb-btn" onclick="toggleAllQa(true)">展开全部 30 题答案</button>'
                '<button type="button" class="tb-btn" onclick="toggleAllQa(false)">折叠全部答案（自测模式）</button>'
                '</div>'
            )
        icon = app_icons.get(anum, "📌 ")
        toc_html.append(f'<a class="toc-top-link" href="#{aid}" onclick="if(window.innerWidth<=960)toggleDrawer(false)">{icon}{html.escape(aheading)}</a>')
        appendices_html.append(
            f'<section class="card appendix-card" id="{aid}">'
            f'<h2>{icon}{html.escape(aheading)}</h2>'
            f'{extra_toolbar}'
            f'{abody_html}</section>'
        )

    html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(title)}</title>
<style>
:root {{
  --bg: #f6f8fa;
  --surface: #ffffff;
  --surface-2: #f1f5f9;
  --border: #e2e8f0;
  --text: #1e293b;
  --muted: #64748b;
  --accent: #0f766e;
  --accent-bright: #14b8a6;
  --accent-soft: #ccfbf1;
  --accent-tint: #f0fdfa;
  --warn: #b45309;
  --warn-bg: #fffbeb;
  --code-bg: #0f172a;
  --code-head: #1e293b;
  --code-text: #e2e8f0;
  --shadow: 0 1px 3px rgba(15,23,42,.06), 0 4px 12px rgba(15,23,42,.04);
  --radius: 14px;
  --font-size: 15.5px;
}}
[data-theme="dark"] {{
  --bg: #0b1120;
  --surface: #131c31;
  --surface-2: #1c2841;
  --border: #263553;
  --text: #e2e8f0;
  --muted: #94a3b8;
  --accent: #2dd4bf;
  --accent-bright: #14b8a6;
  --accent-soft: rgba(45,212,191,.16);
  --accent-tint: rgba(20,184,166,.08);
  --warn: #fbbf24;
  --warn-bg: rgba(245,158,11,.10);
  --code-bg: #090e1a;
  --code-head: #162033;
  --code-text: #e2e8f0;
  --shadow: 0 2px 10px rgba(0,0,0,.35);
}}
* {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; font-size: var(--font-size); }}
body {{
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
  line-height: 1.72;
  -webkit-font-smoothing: antialiased;
}}

/* Top bar */
.topbar {{
  position: sticky; top: 0; z-index: 40;
  height: 58px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  display: flex; align-items: center; gap: 10px;
  padding: 0 14px;
  backdrop-filter: blur(8px);
}}
.menu-btn {{
  display: none;
  border: 1px solid var(--border); background: var(--surface-2); color: var(--text);
  border-radius: 8px; padding: 6px 10px; cursor: pointer; font-size: 16px;
}}
.brand {{
  font-weight: 800; font-size: .96rem; white-space: nowrap;
  color: var(--accent); letter-spacing: -.01em;
  display: flex; align-items: center; gap: 6px;
}}
.brand-dot {{
  width: 10px; height: 10px; border-radius: 50%; background: var(--accent-bright);
  box-shadow: 0 0 0 3px var(--accent-soft);
}}
.search-wrap {{
  position: relative; flex: 1; max-width: 340px; margin-left: 8px;
}}
.search-input {{
  width: 100%; height: 34px; border-radius: 999px;
  border: 1px solid var(--border); background: var(--surface-2);
  color: var(--text); padding: 0 30px 0 14px; font-size: .85rem; outline: none;
}}
.search-input:focus {{ border-color: var(--accent); background: var(--surface); }}
.search-clear {{
  position: absolute; right: 8px; top: 50%; transform: translateY(-50%);
  border: none; background: none; color: var(--muted); cursor: pointer; font-size: 15px; display: none;
}}
.top-progress {{
  display: flex; align-items: center; gap: 8px; margin-left: auto;
  font-size: .8rem; color: var(--muted); white-space: nowrap;
}}
.pbar {{
  width: 100px; height: 8px; border-radius: 999px; background: var(--surface-2); overflow: hidden;
  border: 1px solid var(--border);
}}
.pbar-fill {{
  height: 100%; width: 0%; background: linear-gradient(90deg, #0d9488, #2dd4bf);
  transition: width .25s ease;
}}
.tb-btn {{
  border: 1px solid var(--border); background: var(--surface-2); color: var(--text);
  border-radius: 8px; padding: 5px 9px; font-size: .8rem; cursor: pointer; white-space: nowrap;
}}
.tb-btn:hover {{ border-color: var(--accent); color: var(--accent); }}

/* Layout */
.shell {{ display: flex; min-height: calc(100vh - 58px); }}
.sidebar {{
  width: 292px; flex-shrink: 0;
  position: sticky; top: 58px; height: calc(100vh - 58px);
  overflow-y: auto;
  background: var(--surface);
  border-right: 1px solid var(--border);
  padding: 12px 10px 32px;
}}
.toc-top-link {{
  display: block; padding: 7px 10px; border-radius: 8px; font-size: .84rem;
  font-weight: 600; color: var(--text); text-decoration: none; margin: 4px 0;
}}
.toc-top-link:hover {{ background: var(--accent-tint); color: var(--accent); }}
.toc-stage {{ margin-top: 8px; }}
.toc-stage-btn {{
  width: 100%; display: flex; justify-content: space-between; align-items: center; gap: 6px;
  border: none; background: var(--surface-2); color: var(--text);
  padding: 7px 10px; border-radius: 8px; font-size: .8rem; font-weight: 700;
  cursor: pointer; text-align: left;
}}
.toc-stage-btn:hover {{ color: var(--accent); }}
.toc-stage-count {{
  font-size: .72rem; color: var(--accent); background: var(--accent-soft);
  padding: 1px 6px; border-radius: 999px; flex-shrink: 0;
}}
.toc-lessons {{ padding: 4px 0 2px 4px; display: flex; flex-direction: column; gap: 2px; }}
.toc-stage.collapsed .toc-lessons {{ display: none; }}
.toc-lesson {{
  display: flex; align-items: flex-start; gap: 6px;
  padding: 4px 8px; border-radius: 6px; font-size: .79rem; line-height: 1.4;
  color: var(--muted); text-decoration: none;
}}
.toc-lesson:hover, .toc-lesson.active {{ background: var(--accent-tint); color: var(--accent); }}
.toc-dot {{
  width: 7px; height: 7px; border-radius: 50%; margin-top: 5px; flex-shrink: 0;
  background: var(--border);
}}
.toc-lesson.done .toc-dot {{ background: #10b981; }}
.toc-lesson.done {{ color: var(--text); }}
.toc-lnum {{ font-variant-numeric: tabular-nums; font-weight: 600; opacity: .75; flex-shrink: 0; }}
.toc-ltext {{ overflow: hidden; text-overflow: ellipsis; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; }}

.main {{
  flex: 1; min-width: 0;
  max-width: 960px; margin: 0 auto;
  padding: 24px 26px 80px;
}}

/* Hero & Intro */
.hero {{
  background: linear-gradient(135deg, #0f766e 0%, #115e59 55%, #1e293b 100%);
  color: #f8fafc;
  border-radius: 18px;
  padding: 28px 28px 24px;
  box-shadow: var(--shadow);
  margin-bottom: 18px;
}}
.hero h1 {{ margin: 0 0 12px; font-size: 1.58rem; line-height: 1.3; letter-spacing: -.02em; }}
.hero blockquote.callout {{
  background: rgba(255,255,255,.10); border-left: 3px solid #5eead4;
  color: #ecfeff; margin: 10px 0 0; padding: 10px 14px; border-radius: 8px;
}}
.hero blockquote.callout p {{ margin: 4px 0; font-size: .9rem; }}
.hero code {{ background: rgba(255,255,255,.18); color: #fff; }}
.hero-stats {{
  display: flex; flex-wrap: wrap; gap: 10px; margin-top: 16px;
}}
.stat-chip {{
  background: rgba(255,255,255,.14); border: 1px solid rgba(255,255,255,.20);
  padding: 4px 12px; border-radius: 999px; font-size: .78rem; font-weight: 600;
}}

/* Filter bar */
.filter-bar {{
  display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
  margin-bottom: 18px; padding: 10px 12px;
  background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
}}
.chip {{
  border: 1px solid var(--border); background: var(--surface-2); color: var(--text);
  padding: 4px 12px; border-radius: 999px; font-size: .8rem; cursor: pointer;
}}
.chip.active {{ background: var(--accent); color: #fff; border-color: var(--accent); }}
.filter-info {{ margin-left: auto; font-size: .79rem; color: var(--muted); }}
.filter-actions {{ display: flex; gap: 6px; }}

/* Intro Card */
.card {{
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--radius); padding: 20px 24px;
  box-shadow: var(--shadow); margin-bottom: 22px;
}}
.card h2 {{ margin: 18px 0 10px; font-size: 1.18rem; color: var(--accent); }}
.card h2:first-child {{ margin-top: 0; }}
.card h3 {{ margin: 18px 0 8px; font-size: 1rem; }}

/* Stage banner */
.stage-section {{ margin-top: 34px; }}
.stage-banner {{
  background: linear-gradient(135deg, var(--accent-tint), var(--surface));
  border: 1px solid var(--border);
  border-left: 5px solid var(--accent);
  border-radius: var(--radius);
  padding: 16px 20px;
  margin-bottom: 14px;
  position: relative;
}}
.stage-meta {{ font-size: .72rem; font-weight: 800; color: var(--accent); letter-spacing: .08em; }}
.stage-heading {{ margin: 4px 0 6px; font-size: 1.24rem; line-height: 1.35; }}
.stage-intro p {{ margin: 4px 0; font-size: .9rem; color: var(--muted); }}
.stage-progress-pill {{
  display: inline-block; margin-top: 8px; font-size: .76rem; font-weight: 700;
  color: var(--accent); background: var(--accent-soft); padding: 2px 10px; border-radius: 999px;
}}

/* Lesson card */
.lesson-card {{
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  margin-bottom: 12px;
  box-shadow: var(--shadow);
  scroll-margin-top: 72px;
  transition: border-color .15s ease;
}}
.lesson-card.done {{ border-left: 4px solid #10b981; }}
.lesson-card.hidden {{ display: none; }}
.lesson-head {{
  display: flex; align-items: center; gap: 6px; padding: 12px 14px;
}}
.lesson-check {{ display: flex; align-items: center; cursor: pointer; flex-shrink: 0; padding: 2px; }}
.lesson-chk {{ position: absolute; opacity: 0; width: 0; height: 0; }}
.check-ui {{
  width: 20px; height: 20px; border-radius: 6px;
  border: 2px solid var(--border); background: var(--surface);
  display: inline-flex; align-items: center; justify-content: center;
  transition: all .15s ease;
}}
.lesson-chk:checked + .check-ui {{
  background: #10b981; border-color: #10b981;
}}
.lesson-chk:checked + .check-ui::after {{
  content: "✓"; color: #fff; font-size: 13px; font-weight: 800; line-height: 1;
}}
.lesson-toggle {{
  flex: 1; min-width: 0;
  display: flex; align-items: center; flex-wrap: wrap; gap: 8px;
  border: none; background: none; color: var(--text);
  padding: 2px 4px; text-align: left; cursor: pointer; font-family: inherit;
}}
.lesson-num {{
  font-size: .75rem; font-weight: 800; color: var(--accent);
  background: var(--accent-soft); padding: 2px 8px; border-radius: 6px;
  white-space: nowrap; font-variant-numeric: tabular-nums;
}}
.lesson-title {{ font-size: 1.02rem; font-weight: 700; flex: 1; min-width: 160px; }}
.milestone-tag {{
  font-size: .7rem; font-weight: 700; color: #b45309; background: #fef3c7;
  padding: 2px 7px; border-radius: 999px; white-space: nowrap;
}}
.supp-tag {{
  font-size: .7rem; font-weight: 700; color: #4338ca; background: #e0e7ff;
  padding: 2px 7px; border-radius: 999px; white-space: nowrap;
}}
.env-tag {{
  font-size: .7rem; font-weight: 700; color: #047857; background: #d1fae5;
  padding: 2px 7px; border-radius: 999px; white-space: nowrap;
}}
[data-theme="dark"] .milestone-tag {{ background: rgba(245,158,11,.22); color: #fcd34d; }}
[data-theme="dark"] .supp-tag {{ background: rgba(99,102,241,.24); color: #c7d2fe; }}
[data-theme="dark"] .env-tag {{ background: rgba(16,185,129,.22); color: #6ee7b7; }}
.app-toolbar {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0 14px; }}
.appendix-card {{ scroll-margin-top: 72px; }}
.qa-ans {{
  margin: 6px 0 10px; border: 1px solid var(--border); border-left: 3px solid var(--accent);
  border-radius: 8px; background: var(--accent-tint); padding: 6px 12px;
}}
.qa-ans summary {{ cursor: pointer; font-size: .82rem; font-weight: 700; color: var(--accent); user-select: none; }}
.qa-ans[open] summary {{ margin-bottom: 6px; }}
.qa-body p {{ margin: 4px 0; font-size: .92rem; }}
tr.row-hidden, li.qa-hidden {{ display: none; }}
.chevron {{
  color: var(--muted); font-size: 1rem; margin-left: auto;
  transition: transform .2s ease;
}}
.lesson-card.open .chevron {{ transform: rotate(180deg); }}
.lesson-body {{
  display: none;
  padding: 4px 20px 16px;
  border-top: 1px solid var(--border);
}}
.lesson-card.open .lesson-body {{ display: block; }}
.lesson-body h3 {{ font-size: .96rem; margin: 16px 0 8px; color: var(--accent); }}
.lesson-body h4 {{ font-size: .9rem; margin: 12px 0 6px; }}
.lesson-body p {{ margin: 9px 0; }}
.lesson-body ul, .lesson-body ol {{ margin: 8px 0; padding-left: 22px; }}
.lesson-body li {{ margin: 5px 0; }}
.lesson-foot {{
  display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
  margin-top: 18px; padding-top: 12px; border-top: 1px dashed var(--border);
}}
.nav-link {{
  font-size: .82rem; color: var(--accent); text-decoration: none; font-weight: 600;
}}
.nav-link:hover {{ text-decoration: underline; }}
.done-btn {{
  border: 1px solid var(--accent); background: var(--accent-tint); color: var(--accent);
  border-radius: 999px; padding: 5px 14px; font-size: .8rem; font-weight: 700; cursor: pointer;
}}
.done-btn.is-done {{
  background: #10b981; border-color: #10b981; color: #fff;
}}

/* Typography & Markdown primitives */
code {{
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Cascadia Mono", monospace;
  font-size: .86em;
  background: var(--surface-2); color: var(--accent);
  padding: 1px 5px; border-radius: 5px;
}}
.code-block {{
  margin: 12px 0; border-radius: 10px; overflow: hidden;
  border: 1px solid #1e293b; background: var(--code-bg);
}}
.code-head {{
  display: flex; justify-content: space-between; align-items: center;
  background: var(--code-head); padding: 5px 12px;
}}
.code-lang {{ font-size: .7rem; font-weight: 700; color: #94a3b8; letter-spacing: .06em; }}
.copy-btn {{
  border: 1px solid #334155; background: #0f172a; color: #cbd5e1;
  border-radius: 6px; padding: 2px 9px; font-size: .72rem; cursor: pointer;
}}
.copy-btn:hover {{ border-color: #2dd4bf; color: #2dd4bf; }}
pre {{
  margin: 0; padding: 13px 14px; overflow-x: auto;
  font-size: .84rem; line-height: 1.58; color: var(--code-text);
}}
pre code {{ background: none; color: inherit; padding: 0; font-size: inherit; }}
.tok-kw {{ color: #c084fc; font-weight: 600; }}
.tok-str {{ color: #86efac; }}
.tok-com {{ color: #64748b; font-style: italic; }}
.tok-ann {{ color: #fbbf24; }}
.tok-num {{ color: #7dd3fc; }}
.tok-key {{ color: #5eead4; }}

blockquote.callout {{
  margin: 12px 0; padding: 10px 14px;
  border-left: 4px solid var(--warn);
  background: var(--warn-bg);
  border-radius: 8px;
  font-size: .92rem;
}}
blockquote.callout p {{ margin: 4px 0; }}
hr {{ border: none; border-top: 1px solid var(--border); margin: 18px 0; }}

.table-wrap {{
  overflow-x: auto; margin: 12px 0;
  border: 1px solid var(--border); border-radius: 10px;
}}
table {{ width: 100%; border-collapse: collapse; font-size: .86rem; min-width: 520px; }}
th, td {{ padding: 9px 12px; border-bottom: 1px solid var(--border); text-align: left; vertical-align: top; }}
th {{ background: var(--surface-2); font-weight: 700; white-space: nowrap; }}
tr:last-child td {{ border-bottom: none; }}

.task-item {{ list-style: none; margin-left: -18px; }}
.task-label {{ display: flex; align-items: flex-start; gap: 8px; cursor: pointer; }}
.task-label input {{ margin-top: 5px; accent-color: #10b981; width: 16px; height: 16px; flex-shrink: 0; }}
.task-label input:checked + span {{ text-decoration: line-through; color: var(--muted); }}

a {{ color: var(--accent); }}
.back-top {{
  position: fixed; right: 20px; bottom: 22px; z-index: 30;
  width: 42px; height: 42px; border-radius: 50%;
  border: 1px solid var(--border); background: var(--surface); color: var(--accent);
  box-shadow: var(--shadow); font-size: 18px; cursor: pointer; display: none;
}}
.back-top.show {{ display: inline-flex; align-items: center; justify-content: center; }}
.drawer-mask {{
  display: none; position: fixed; inset: 0; background: rgba(15,23,42,.45); z-index: 45;
}}
.drawer-mask.show {{ display: block; }}

/* Mobile */
@media (max-width: 960px) {{
  .menu-btn {{ display: inline-flex; align-items: center; }}
  .brand-text {{ display: none; }}
  .pbar {{ width: 62px; }}
  .hide-sm {{ display: none; }}
  .sidebar {{
    position: fixed; left: -305px; top: 0; height: 100vh; z-index: 50;
    transition: left .22s ease; box-shadow: 4px 0 24px rgba(0,0,0,.22);
    padding-top: 18px;
  }}
  .sidebar.open {{ left: 0; }}
  .main {{ padding: 16px 12px 72px; }}
  .hero {{ padding: 20px 18px; }}
  .hero h1 {{ font-size: 1.28rem; }}
  .card {{ padding: 16px; }}
  .lesson-body {{ padding: 4px 14px 14px; }}
}}

/* Print / Export PDF */
@media print {{
  .topbar, .sidebar, .filter-bar, .back-top, .copy-btn, .lesson-foot, .drawer-mask {{ display: none !important; }}
  body {{ background: #fff; color: #000; font-size: 12px; }}
  .main {{ max-width: none; padding: 0; }}
  .lesson-card {{ break-inside: avoid; box-shadow: none; border: 1px solid #ccc; }}
  .lesson-card .lesson-body {{ display: block !important; }}
  .hero {{ background: #0f766e !important; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  .code-block {{ break-inside: avoid; }}
}}
</style>
</head>
<body>
<header class="topbar">
  <button type="button" class="menu-btn" onclick="toggleDrawer()" aria-label="打开目录">☰</button>
  <div class="brand"><span class="brand-dot"></span><span class="brand-text">Spring Boot 49 课 · 2026-12 版</span></div>
  <div class="search-wrap">
    <input id="searchInput" class="search-input" type="search" placeholder="搜名词 / 报错 / 面试题（按 / 聚焦）" oninput="applyFilters()">
    <button type="button" id="searchClear" class="search-clear" onclick="clearSearch()" title="清空">×</button>
  </div>
  <div class="top-progress">
    <div class="pbar"><div class="pbar-fill" id="globalBar"></div></div>
    <span id="globalPct">0/{total_lessons}</span>
  </div>
  <button type="button" class="tb-btn hide-sm" onclick="changeFont(-1)" title="缩小字号">A-</button>
  <button type="button" class="tb-btn hide-sm" onclick="changeFont(1)" title="放大字号">A+</button>
  <button type="button" class="tb-btn" id="themeBtn" onclick="toggleTheme()" title="切换深浅色">🌙</button>
</header>

<div class="drawer-mask" id="drawerMask" onclick="toggleDrawer(false)"></div>

<div class="shell">
  <nav class="sidebar" id="sidebar" aria-label="课程目录">
    {"".join(toc_html)}
  </nav>

  <main class="main">
    <section class="hero" id="overview">
      <h1>{html.escape(title)}</h1>
      {subtitle_html}
      <div class="hero-stats">
        <span class="stat-chip">共 8 大阶段 · 49 课（Win / Mac / Linux 全适配）</span>
        <span class="stat-chip">完整模板 · 25 报错急救 · 30 面试答法</span>
        <span class="stat-chip">附配套可运行骨架工程 springboot-demo-app</span>
        <span class="stat-chip">进度自动保存 · 零外链离线看</span>
      </div>
    </section>

    <div class="filter-bar">
      <button type="button" class="chip active" data-filter="all" onclick="setFilter('all', this)">全部 ({total_lessons})</button>
      <button type="button" class="chip" data-filter="todo" onclick="setFilter('todo', this)">未学完</button>
      <button type="button" class="chip" data-filter="done" onclick="setFilter('done', this)">已学完</button>
      <button type="button" class="chip" data-filter="nodeA" onclick="setFilter('nodeA', this)">节点A（0-30课）</button>
      <button type="button" class="chip" data-filter="milestone" onclick="setFilter('milestone', this)">项目与求职重点</button>
      <div class="filter-actions">
        <button type="button" class="tb-btn" onclick="expandAll(true)">全部展开</button>
        <button type="button" class="tb-btn" onclick="expandAll(false)">全部折叠</button>
        <button type="button" class="tb-btn hide-sm" onclick="resetProgress()">重置进度</button>
      </div>
      <span class="filter-info" id="filterInfo">显示 {total_lessons} 课</span>
    </div>

    <section class="card" id="intro-card">
      {intro_html}
    </section>

    {"".join(stages_html)}

    {"".join(appendices_html)}
  </main>
</div>

<button type="button" class="back-top" id="backTop" onclick="window.scrollTo({{top:0,behavior:'smooth'}})" title="回到顶部">↑</button>

<script>
const STORAGE_KEY = "sb48_progress_v1";
const CHK_KEY = "sb48_checks_v1";
const THEME_KEY = "sb48_theme_v1";
const FONT_KEY = "sb48_font_v1";
const TOTAL = {total_lessons};
const STAGE_COUNTS = {{{", ".join(f"{st['num']}: {len(st['lessons'])}" for st in stages)}}};
const KEY_LESSONS = new Set([1, 3, 19, 26, 27, 30, 39, 43, 44, 46, 47, 48]);

let doneSet = new Set();
let chkMap = {{}};
let currentFilter = "all";
let fontSize = 15.5;

function loadState() {{
  try {{
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
    if (Array.isArray(saved)) doneSet = new Set(saved);
  }} catch (e) {{}}
  try {{
    chkMap = JSON.parse(localStorage.getItem(CHK_KEY) || "{{}}") || {{}};
  }} catch (e) {{ chkMap = {{}}; }}
  const savedTheme = localStorage.getItem(THEME_KEY);
  if (savedTheme === "dark" || (!savedTheme && window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches)) {{
    document.documentElement.setAttribute("data-theme", "dark");
    document.getElementById("themeBtn").textContent = "☀️";
  }}
  const savedFont = parseFloat(localStorage.getItem(FONT_KEY));
  if (savedFont >= 13 && savedFont <= 20) {{
    fontSize = savedFont;
    document.documentElement.style.setProperty("--font-size", fontSize + "px");
  }}
}}

function saveState() {{
  try {{
    localStorage.setItem(STORAGE_KEY, JSON.stringify([...doneSet]));
    localStorage.setItem(CHK_KEY, JSON.stringify(chkMap));
  }} catch (e) {{}}
}}

function syncProgressUI() {{
  const pct = Math.round((doneSet.size / TOTAL) * 100);
  document.getElementById("globalBar").style.width = pct + "%";
  document.getElementById("globalPct").textContent = doneSet.size + "/" + TOTAL;

  const perStage = {{}};
  document.querySelectorAll(".lesson-card").forEach(card => {{
    const num = Number(card.dataset.lesson);
    const st = Number(card.dataset.stage);
    const isDone = doneSet.has(num);
    card.classList.toggle("done", isDone);
    const cb = card.querySelector(".lesson-chk");
    if (cb) cb.checked = isDone;
    const btn = card.querySelector("[data-done-btn]");
    if (btn) {{
      btn.classList.toggle("is-done", isDone);
      btn.textContent = isDone ? "✓ 已学完（点击取消）" : "标记为已学完";
    }}
    const tocLink = document.querySelector(`[data-toc-lesson="${{num}}"]`);
    if (tocLink) tocLink.classList.toggle("done", isDone);
    if (isDone) perStage[st] = (perStage[st] || 0) + 1;
  }});

  Object.keys(STAGE_COUNTS).forEach(st => {{
    const d = perStage[st] || 0;
    const t = STAGE_COUNTS[st];
    const cEl = document.querySelector(`[data-stage-count="${{st}}"]`);
    if (cEl) cEl.textContent = `${{d}}/${{t}}`;
    const pEl = document.querySelector(`[data-stage-pill="${{st}}"]`);
    if (pEl) pEl.textContent = `已完成 ${{d}} / ${{t}}`;
  }});
}}

function toggleLesson(num, forceVal) {{
  const shouldDone = typeof forceVal === "boolean" ? forceVal : !doneSet.has(num);
  if (shouldDone) doneSet.add(num); else doneSet.delete(num);
  saveState();
  syncProgressUI();
  if (currentFilter === "todo" || currentFilter === "done") applyFilters();
}}

function toggleCard(num) {{
  const card = document.getElementById("lesson-" + num);
  if (card) card.classList.toggle("open");
}}

function openLesson(num) {{
  const card = document.getElementById("lesson-" + num);
  if (card) {{
    card.classList.remove("hidden");
    card.classList.add("open");
  }}
}}

function expandAll(open) {{
  document.querySelectorAll(".lesson-card").forEach(c => c.classList.toggle("open", open));
}}

function toggleTocStage(st) {{
  const el = document.querySelector(`[data-toc-stage="${{st}}"]`);
  if (el) el.classList.toggle("collapsed");
}}

function onTocClick(num) {{
  openLesson(num);
  if (window.innerWidth <= 960) toggleDrawer(false);
}}

function toggleDrawer(force) {{
  const sb = document.getElementById("sidebar");
  const mask = document.getElementById("drawerMask");
  const open = typeof force === "boolean" ? force : !sb.classList.contains("open");
  sb.classList.toggle("open", open);
  mask.classList.toggle("show", open);
}}

function setFilter(f, btn) {{
  currentFilter = f;
  document.querySelectorAll(".chip").forEach(c => c.classList.remove("active"));
  btn.classList.add("active");
  applyFilters();
}}

function clearSearch() {{
  document.getElementById("searchInput").value = "";
  applyFilters();
}}

function applyFilters() {{
  const q = document.getElementById("searchInput").value.trim().toLowerCase();
  document.getElementById("searchClear").style.display = q ? "block" : "none";
  let shown = 0;

  document.querySelectorAll(".lesson-card").forEach(card => {{
    const num = Number(card.dataset.lesson);
    const isDone = doneSet.has(num);
    let ok = true;
    if (currentFilter === "todo") ok = !isDone;
    else if (currentFilter === "done") ok = isDone;
    else if (currentFilter === "nodeA") ok = num <= 30;
    else if (currentFilter === "milestone") ok = KEY_LESSONS.has(num);

    if (ok && q) {{
      ok = (card.dataset.search || "").includes(q);
      if (ok) card.classList.add("open");
    }}
    card.classList.toggle("hidden", !ok);
    if (ok) shown++;
  }});

  document.querySelectorAll(".stage-section").forEach(sec => {{
    const anyVisible = sec.querySelector(".lesson-card:not(.hidden)") !== null;
    sec.style.display = anyVisible ? "" : "none";
  }});

  let errHits = 0;
  document.querySelectorAll("#appendix-2 tbody tr").forEach(tr => {{
    const match = !q || tr.textContent.toLowerCase().includes(q);
    tr.classList.toggle("row-hidden", !match);
    if (q && match) errHits++;
  }});

  let qaHits = 0;
  document.querySelectorAll("#appendix-3 ol > li").forEach(li => {{
    const match = !q || li.textContent.toLowerCase().includes(q);
    li.classList.toggle("qa-hidden", !match);
    if (q && match) {{
      qaHits++;
      const det = li.querySelector("details.qa-ans");
      if (det) det.open = true;
    }}
  }});

  if (q) {{
    const parts = [`${{shown}} 课`];
    if (errHits > 0) parts.push(`${{errHits}} 条报错`);
    if (qaHits > 0) parts.push(`${{qaHits}} 题面试`);
    document.getElementById("filterInfo").textContent = "匹配 " + parts.join(" · ");
  }} else {{
    document.getElementById("filterInfo").textContent = `显示 ${{shown}} 课`;
  }}
}}

function toggleAllQa(open) {{
  document.querySelectorAll("#appendix-3 details.qa-ans").forEach(d => (d.open = open));
}}

window.addEventListener("beforeprint", () => {{
  document.querySelectorAll("details.qa-ans").forEach(d => (d.open = true));
}});

function copyCode(btn) {{
  const code = btn.closest(".code-block").querySelector("code").textContent;
  const done = () => {{
    btn.textContent = "已复制";
    setTimeout(() => (btn.textContent = "复制"), 1200);
  }};
  if (navigator.clipboard && navigator.clipboard.writeText) {{
    navigator.clipboard.writeText(code).then(done).catch(() => fallbackCopy(code, done));
  }} else {{
    fallbackCopy(code, done);
  }}
}}

function fallbackCopy(text, cb) {{
  const ta = document.createElement("textarea");
  ta.value = text;
  document.body.appendChild(ta);
  ta.select();
  try {{ document.execCommand("copy"); }} catch (e) {{}}
  document.body.removeChild(ta);
  cb();
}}

function toggleTheme() {{
  const cur = document.documentElement.getAttribute("data-theme");
  const next = cur === "dark" ? "light" : "dark";
  document.documentElement.setAttribute("data-theme", next);
  document.getElementById("themeBtn").textContent = next === "dark" ? "☀️" : "🌙";
  try {{ localStorage.setItem(THEME_KEY, next); }} catch (e) {{}}
}}

function changeFont(delta) {{
  fontSize = Math.min(20, Math.max(13, fontSize + delta));
  document.documentElement.style.setProperty("--font-size", fontSize + "px");
  try {{ localStorage.setItem(FONT_KEY, String(fontSize)); }} catch (e) {{}}
}}

function resetProgress() {{
  if (!confirm("确定清空所有已学完课程和自检勾选记录吗？")) return;
  doneSet.clear();
  chkMap = {{}};
  document.querySelectorAll(".job-chk").forEach(cb => (cb.checked = false));
  saveState();
  syncProgressUI();
  applyFilters();
}}

function bindJobChecks() {{
  document.querySelectorAll(".job-chk").forEach(cb => {{
    const id = cb.dataset.chkId;
    if (chkMap[id]) cb.checked = true;
    cb.addEventListener("change", () => {{
      chkMap[id] = cb.checked;
      saveState();
    }});
  }});
}}

window.addEventListener("scroll", () => {{
  document.getElementById("backTop").classList.toggle("show", window.scrollY > 400);
}});

document.addEventListener("keydown", e => {{
  if (e.key === "/" && document.activeElement.tagName !== "INPUT") {{
    e.preventDefault();
    document.getElementById("searchInput").focus();
  }} else if (e.key === "Escape") {{
    toggleDrawer(false);
  }}
}});

loadState();
bindJobChecks();
syncProgressUI();
</script>
</body>
</html>
"""
    OUT_HTML.write_text(html_doc, encoding="utf-8")
    print(f"OK: {total_lessons} lessons built -> {OUT_HTML} ({len(html_doc):,} chars, {OUT_HTML.stat().st_size:,} bytes)")
    print(f"Checklist items bound: {check_counter[0]}")
    print(f"Markdown size: {MD_PATH.stat().st_size:,} bytes")


if __name__ == "__main__":
    build()
