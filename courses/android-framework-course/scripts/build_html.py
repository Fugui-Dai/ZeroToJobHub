import html
import json
import os
import re

ARTIFACT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRATCH_DIR = os.path.dirname(os.path.abspath(__file__))
MD_PATH = os.path.join(ARTIFACT_DIR, "android_framework_complete_course.md")
HTML_PATH = os.path.join(ARTIFACT_DIR, "android_framework_course.html")
LC_CODE_PATH = os.path.join(SCRATCH_DIR, "lc_code_all.json")


def inline_md(text: str) -> str:
    placeholders = []

    def save(val):
        idx = len(placeholders)
        placeholders.append(val)
        return f"\x00PH{idx}\x00"

    text = re.sub(r"`([^`]+)`", lambda m: save(f"<code>{html.escape(m.group(1))}</code>"), text)
    text = html.escape(text)
    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
        lambda m: save(f'<a href="{m.group(2)}" target="_blank" rel="noopener">{m.group(1)}</a>'),
        text,
    )
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)
    for idx, val in enumerate(placeholders):
        text = text.replace(f"\x00PH{idx}\x00", val)
    return text


def split_md_table_row(r: str):
    """Split a GFM table row on unescaped '|' characters."""
    r = r.strip()
    if r.startswith("|"):
        r = r[1:]
    if r.endswith("|") and not r.endswith(r"\|"):
        r = r[:-1]
    parts = re.split(r"(?<!\\)\|", r)
    return [c.replace(r"\|", "|").strip() for c in parts]


def md_to_html(md: str) -> str:
    lines = md.replace("\r\n", "\n").split("\n")
    out = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
            continue

        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            code_lines = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            code_str = html.escape("\n".join(code_lines))
            lang_label = html.escape(lang if lang else "text")
            out.append(
                f'<div class="code-wrap">'
                f'<div class="code-bar"><span class="code-lang">{lang_label}</span>'
                f'<button type="button" class="copy-btn" onclick="copyCode(this)">复制</button></div>'
                f'<pre><code>{code_str}</code></pre></div>'
            )
            continue

        if re.match(r"^-{3,}$", stripped):
            out.append("<hr>")
            i += 1
            continue

        hm = re.match(r"^(#{1,6})\s+(.*)$", line)
        if hm:
            lvl = len(hm.group(1))
            out.append(f"<h{lvl}>{inline_md(hm.group(2).strip())}</h{lvl}>")
            i += 1
            continue

        if stripped.startswith(">"):
            bq_lines = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            alert_type = ""
            if bq_lines:
                am = re.match(r"^\[!(TIP|NOTE|WARNING|IMPORTANT|CAUTION)\]\s*(.*)$", bq_lines[0].strip())
                if am:
                    alert_type = am.group(1).lower()
                    labels = {"tip": "实用小贴士", "note": "说明", "warning": "避坑提醒", "important": "重点", "caution": "注意"}
                    rest = am.group(2).strip()
                    bq_lines[0] = f"**{labels.get(alert_type, am.group(1))}**" + (f"：{rest}" if rest else "")
            inner_html = md_to_html("\n".join(bq_lines))
            cls = f"callout callout-{alert_type}" if alert_type else "callout"
            out.append(f'<div class="{cls}">{inner_html}</div>')
            continue

        if "|" in stripped and i + 1 < n and re.match(r"^\s*\|?\s*:?-{2,}", lines[i + 1].strip()):
            headers = split_md_table_row(lines[i])
            i += 2
            rows = []
            while i < n and "|" in lines[i].strip() and not lines[i].strip().startswith("#"):
                if not lines[i].strip():
                    break
                rows.append(split_md_table_row(lines[i]))
                i += 1
            thead = "".join(f"<th>{inline_md(h)}</th>" for h in headers)
            tbody_rows = [f"<tr>{''.join(f'<td>{inline_md(c)}</td>' for c in row)}</tr>" for row in rows]
            out.append(f'<div class="table-wrap"><table><thead><tr>{thead}</tr></thead><tbody>{"".join(tbody_rows)}</tbody></table></div>')
            continue

        if re.match(r"^\s*[-*]\s+", line):
            items = []
            while i < n:
                if re.match(r"^\s*[-*]\s+", lines[i]):
                    indent = len(lines[i]) - len(lines[i].lstrip())
                    text = re.sub(r"^\s*[-*]\s+", "", lines[i])
                    items.append((indent, text))
                    i += 1
                elif lines[i].startswith("  ") and items and lines[i].strip():
                    if lines[i].strip().startswith("```") or re.match(r"^\s*[-*]\s+", lines[i]):
                        break
                    items[-1] = (items[-1][0], items[-1][1] + " " + lines[i].strip())
                    i += 1
                else:
                    break
            html_items = []
            open_sub = False
            for idx, (ind, txt) in enumerate(items):
                if ind >= 2:
                    if not open_sub:
                        html_items.append("<ul>")
                        open_sub = True
                    html_items.append(f"<li>{inline_md(txt)}</li>")
                else:
                    if open_sub:
                        html_items.append("</ul></li>")
                        open_sub = False
                    next_is_sub = idx + 1 < len(items) and items[idx + 1][0] >= 2
                    html_items.append(f"<li>{inline_md(txt)}" if next_is_sub else f"<li>{inline_md(txt)}</li>")
            if open_sub:
                html_items.append("</ul></li>")
            out.append(f"<ul>{''.join(html_items)}</ul>")
            continue

        if re.match(r"^\s*\d+\.\s+", line):
            items = []
            while i < n:
                if re.match(r"^\s*\d+\.\s+", lines[i]):
                    items.append(re.sub(r"^\s*\d+\.\s+", "", lines[i]))
                    i += 1
                elif re.match(r"^\s*[-*]\s+", lines[i]):
                    sub_items = []
                    while i < n and re.match(r"^\s*[-*]\s+", lines[i]):
                        sub_items.append(re.sub(r"^\s*[-*]\s+", "", lines[i]))
                        i += 1
                    items[-1] += "\n<ul>" + "".join(f"<li>{inline_md(s)}</li>" for s in sub_items) + "</ul>"
                elif lines[i].strip().startswith("```") and items:
                    lang = lines[i].strip()[3:].strip()
                    code_lines = []
                    i += 1
                    while i < n and not lines[i].strip().startswith("```"):
                        code_lines.append(lines[i])
                        i += 1
                    i += 1
                    code_str = html.escape("\n".join(code_lines))
                    lang_label = html.escape(lang if lang else "text")
                    items[-1] += (
                        f'\n<div class="code-wrap">'
                        f'<div class="code-bar"><span class="code-lang">{lang_label}</span>'
                        f'<button type="button" class="copy-btn" onclick="copyCode(this)">复制</button></div>'
                        f'<pre><code>{code_str}</code></pre></div>'
                    )
                elif lines[i].startswith("  ") and lines[i].strip() and items:
                    items[-1] += " " + lines[i].strip()
                    i += 1
                else:
                    break
            lis = []
            for item in items:
                if "\n<ul>" in item or '\n<div class="code-wrap">' in item:
                    p0, p1 = item.split("\n", 1)
                    lis.append(f"<li>{inline_md(p0)}{p1}</li>")
                else:
                    lis.append(f"<li>{inline_md(item)}</li>")
            out.append(f"<ol>{''.join(lis)}</ol>")
            continue

        para_lines = []
        while i < n:
            cur = lines[i]
            cs = cur.strip()
            if (
                not cs
                or cs.startswith("#")
                or cs.startswith("```")
                or cs.startswith(">")
                or re.match(r"^-{3,}$", cs)
                or re.match(r"^\s*[-*]\s+", cur)
                or re.match(r"^\s*\d+\.\s+", cur)
            ):
                break
            if "|" in cs and i + 1 < n and re.match(r"^\s*\|?\s*:?-{2,}", lines[i + 1].strip()):
                break
            para_lines.append(cs)
            i += 1
        out.append(f"<p>{inline_md('<br>'.join(para_lines)).replace('&lt;br&gt;', '<br>')}</p>")

    return "\n".join(out)


def split_section(text: str, marker: str, next_markers):
    if marker not in text:
        return ""
    start = text.index(marker) + len(marker)
    end = len(text)
    for nm in next_markers:
        if nm in text[start:]:
            end = min(end, start + text[start:].index(nm))
    return text[start:end].strip()


def parse_all(md_text: str, lc_code_map: dict):
    md_text = md_text.replace("\r\n", "\n")

    app_idx = md_text.index("\n## 附录一：")
    main_md = md_text[:app_idx].strip()
    wt_md = split_section(md_text, "## 附录一：", ["\n## 附录二："])
    lc_md = split_section(md_text, "## 附录二：", ["\n## 附录三："])
    iq_md = split_section(md_text, "## 附录三：", ["\n## 附录四："])
    plan_md = split_section(md_text, "## 附录四：", ["\n## 附录五："])
    gloss_md = split_section(md_text, "## 附录五：", ["\n## 附录六："])
    winmac_md = split_section(md_text, "## 附录六：", ["\n## 附录七："])
    demos_md = split_section(md_text, "## 附录七：", ["\n## 附录八："])
    resume_md = split_section(md_text, "## 附录八：", ["\n## 附录九："])
    vendor_md = split_section(md_text, "## 附录十：", ["\n## 附录十一："])
    mock_md = split_section(md_text, "## 附录十一：", ["\n## 附录十二："])
    build_md = split_section(md_text, "## 附录十二：", [])

    # Intro + Stage 0 (Android Basics B1..B20) + Stages 1..11 (Framework 1..70)
    basics_start = main_md.index("## 阶段零：")
    s1_start = main_md.index("## 阶段一：")
    intro_md = main_md[:basics_start].strip()
    basics_block = main_md[basics_start:s1_start].strip()
    fw_main_md = main_md[s1_start:].strip()

    b_matches = list(re.finditer(r"^###\s+第\s*B(\d+)\s*课：([^\n]+)$", basics_block, flags=re.M))
    basics = []
    for b_idx, bm in enumerate(b_matches):
        num = int(bm.group(1))
        title = bm.group(2).strip()
        b_s = bm.end()
        b_e = b_matches[b_idx + 1].start() if b_idx + 1 < len(b_matches) else len(basics_block)
        body_md = basics_block[b_s:b_e].strip()
        tags = []
        blines = body_md.split("\n")
        if blines and re.match(r"^\s*`\[[^\]]+\]`", blines[0]):
            tags = re.findall(r"`\[([^\]]+)\]`", blines[0])
            body_md = "\n".join(blines[1:]).strip()
        body_md = re.sub(r"\n-{3,}\s*$", "", body_md).strip()
        plain = re.sub(r"`|\*\*|\*|#|>|\|", " ", body_md)
        plain = re.sub(r"\s+", " ", f"B{num} {title} {' '.join(tags)} {plain}").strip().lower()
        basics.append({
            "num": num, "title": title, "tags": tags,
            "html": md_to_html(body_md), "search": plain
        })

    stage_matches = list(re.finditer(r"^##\s+(阶段[一二三四五六七八九十]+：[^\n]+)$", fw_main_md, flags=re.M))

    stages, lessons = [], []
    for s_idx, sm in enumerate(stage_matches):
        stage_title = sm.group(1).strip()
        start = sm.end()
        end = stage_matches[s_idx + 1].start() if s_idx + 1 < len(stage_matches) else len(fw_main_md)
        stage_block = fw_main_md[start:end].strip()

        l_matches = list(re.finditer(r"^###\s+第\s*(\d+)\s*课：([^\n]+)$", stage_block, flags=re.M))
        stage_note_md = stage_block[: l_matches[0].start()].strip() if l_matches else ""
        stage_id = f"stage-{s_idx + 1}"
        stage_nums = []

        for l_idx, lm in enumerate(l_matches):
            num = int(lm.group(1))
            title = lm.group(2).strip()
            l_start = lm.end()
            l_end = l_matches[l_idx + 1].start() if l_idx + 1 < len(l_matches) else len(stage_block)
            body_md = stage_block[l_start:l_end].strip()

            tags = []
            blines = body_md.split("\n")
            if blines and re.match(r"^\s*`\[[^\]]+\]`", blines[0]):
                tags = re.findall(r"`\[([^\]]+)\]`", blines[0])
                body_md = "\n".join(blines[1:]).strip()
            body_md = re.sub(r"\n-{3,}\s*$", "", body_md).strip()
            plain = re.sub(r"`|\*\*|\*|#|>|\|", " ", body_md)
            plain = re.sub(r"\s+", " ", f"{title} {' '.join(tags)} {plain}").strip().lower()

            lessons.append({
                "num": num, "title": title, "stageId": stage_id,
                "stageTitle": stage_title, "tags": tags,
                "html": md_to_html(body_md), "search": plain
            })
            stage_nums.append(num)

        stages.append({
            "id": stage_id, "title": stage_title,
            "noteHtml": md_to_html(stage_note_md) if stage_note_md else "",
            "lessonNums": stage_nums
        })

    # Walkthroughs
    wt_matches = list(re.finditer(r"^###\s+走读\s*(\d+)：([^\n]+)$", wt_md, flags=re.M))
    walkthroughs = []
    for idx, wm in enumerate(wt_matches):
        w_start = wm.end()
        w_end = wt_matches[idx + 1].start() if idx + 1 < len(wt_matches) else len(wt_md)
        w_body = re.sub(r"\n-{3,}\s*$", "", wt_md[w_start:w_end].strip()).strip()
        walkthroughs.append({
            "id": int(wm.group(1)),
            "title": wm.group(2).strip(),
            "html": md_to_html(w_body)
        })

    # LeetCode 150 + verified Java reference code
    lc_topics = []
    lc_items = []
    t_matches = list(re.finditer(r"^###\s+专题\s*\d+：([^\n]+)$", lc_md, flags=re.M))
    for idx, tm in enumerate(t_matches):
        t_raw = tm.group(1).strip()
        t_name = re.sub(r"（\d+\s*题）", "", t_raw).strip()
        lc_topics.append(t_name)
        s = tm.end()
        e = t_matches[idx + 1].start() if idx + 1 < len(t_matches) else len(lc_md)
        block = lc_md[s:e]
        for line in block.split("\n"):
            m = re.match(r"^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*(Easy|Medium|Hard)\s*\|\s*([^|]+?)\s*\|$", line.strip())
            if m:
                pid = int(m.group(1))
                code_src = lc_code_map.get(str(pid), "")
                assert code_src, f"Missing Java code for LeetCode #{pid}"
                lc_items.append({
                    "id": pid,
                    "title": m.group(2).strip(),
                    "diff": m.group(3).strip(),
                    "tipHtml": inline_md(m.group(4).strip()),
                    "tipText": re.sub(r"`|\*\*", "", m.group(4).strip()),
                    "topic": t_name,
                    "code": code_src,
                })

    # Interview 100
    iq_modules = []
    iq_items = []
    m_matches = list(re.finditer(r"^###\s+(模块\s*\d+：[^\n]+)$", iq_md, flags=re.M))
    for idx, mm in enumerate(m_matches):
        m_title = re.sub(r"（\d+\s*题）", "", mm.group(1).strip()).strip()
        iq_modules.append(m_title)
        s = mm.end()
        e = m_matches[idx + 1].start() if idx + 1 < len(m_matches) else len(iq_md)
        block = iq_md[s:e]
        q_matches = list(re.finditer(r"^- \*\*Q(\d+)\.\s*(.+?)\*\*\s*\n\s*A：([^\n]+)", block, flags=re.M))
        for qm in q_matches:
            iq_items.append({
                "id": int(qm.group(1)),
                "module": m_title,
                "qHtml": inline_md(qm.group(2).strip()),
                "aHtml": inline_md(qm.group(3).strip()),
                "search": re.sub(r"`|\*\*", "", (qm.group(2) + " " + qm.group(3))).lower(),
            })

    # Study Plans
    plan_sections = []
    p_matches = list(re.finditer(r"^###\s+(方案\s*[AB]：[^\n]+)$", plan_md, flags=re.M))
    for idx, pm in enumerate(p_matches):
        p_title = pm.group(1).strip()
        s = pm.end()
        e = p_matches[idx + 1].start() if idx + 1 < len(p_matches) else len(plan_md)
        block = plan_md[s:e]
        rows = []
        for line in block.split("\n"):
            st = line.strip()
            if st.startswith("| 第 "):
                parts = split_md_table_row(st)
                if len(parts) >= 4:
                    rows.append({
                        "key": f"p{idx}_r{len(rows)}",
                        "week": parts[0],
                        "lessons": inline_md(parts[1]),
                        "algo": inline_md(parts[2]),
                        "output": inline_md(parts[3]),
                    })
        plan_sections.append({"id": f"plan-{idx}", "title": p_title, "rows": rows})

    # Glossary 40
    glossary = []
    for line in gloss_md.split("\n"):
        st = line.strip()
        if st.startswith("| **"):
            parts = split_md_table_row(st)
            if len(parts) >= 3:
                term = re.sub(r"\*\*|`", "", parts[0]).strip()
                desc = re.sub(r"`", "", parts[1]).strip()
                ref = parts[2].strip()
                mr = re.search(r"(\d+)", ref)
                glossary.append({"term": term, "desc": desc, "ref": ref, "lessonNum": int(mr.group(1)) if mr else None})

    intro_html = md_to_html(intro_md)
    intro_html = re.sub(r"^<h1>.*?</h1>\s*", "", intro_html, count=1, flags=re.S)

    winmac_html = md_to_html(winmac_md)
    demos_html = md_to_html(demos_md)
    resume_html = md_to_html(resume_md)
    vendor_html = md_to_html(vendor_md)
    mock_html = md_to_html(mock_md)
    build_md_html = md_to_html(build_md)

    # 附录十三：老师傅压箱底（统一内容标准：绝招 / 一招验真 / 翻车复盘）
    master_md_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_master_md.txt")
    with open(master_md_path, "r", encoding="utf-8") as mf:
        master_html = md_to_html(mf.read())

    return (
        intro_html, basics, stages, lessons, walkthroughs,
        lc_topics, lc_items, iq_modules, iq_items,
        plan_sections, glossary, winmac_html, demos_html, resume_html,
        vendor_html, mock_html, build_md_html, master_html
    )


def build():
    with open(MD_PATH, "r", encoding="utf-8") as f:
        md_text = f.read()
    with open(LC_CODE_PATH, "r", encoding="utf-8") as f:
        lc_code_map = json.load(f)

    (
        intro_html, basics, stages, lessons, walkthroughs,
        lc_topics, lc_items, iq_modules, iq_items,
        plan_sections, glossary, winmac_html, demos_html, resume_html,
        vendor_html, mock_html, build_md_html, master_html
    ) = parse_all(md_text, lc_code_map)

    assert [b["num"] for b in basics] == list(range(1, 21)), f"Basics count {len(basics)}"
    assert [l["num"] for l in lessons] == list(range(1, 71))
    assert len(stages) == 11
    assert len(walkthroughs) == 5
    assert len(lc_items) == 150
    assert len({x["id"] for x in lc_items}) == 150
    assert [q["id"] for q in iq_items] == list(range(1, 101))
    assert len(plan_sections) == 2 and len(plan_sections[0]["rows"]) == 12 and len(plan_sections[1]["rows"]) == 12
    assert len(glossary) == 40
    assert len(winmac_html) > 500 and len(demos_html) > 500 and len(resume_html) > 500
    assert len(vendor_html) > 500 and len(mock_html) > 500
    assert len(build_md_html) > 500
    assert len(master_html) > 2000

    def sj(obj):
        return json.dumps(obj, ensure_ascii=False).replace("</script>", "<\\/script>")

    html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Android 基础 + Framework 大满贯离线完全体（20基础+70主修+13附录）</title>
<style>
  *, *::before, *::after {{ box-sizing: border-box; }}
  html, body {{
    margin: 0; padding: 0;
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", "Segoe UI", sans-serif;
    font-size: 15px; line-height: 1.72;
    background: var(--background, #f6f7fb);
    color: var(--foreground, #1e293b);
    -webkit-font-smoothing: antialiased;
  }}

  body.theme-light {{
    --bg: #f6f7fb; --surface: #ffffff; --surface-2: #f1f5f9; --border-c: #e2e8f0;
    --text: #1e293b; --muted: #64748b; --accent: #2563eb; --accent-soft: #eff6ff; --accent-text: #ffffff;
    --code-bg: #0f172a; --code-fg: #e2e8f0; --inline-code-bg: #e2e8f0; --inline-code-fg: #0f172a;
    --ok: #16a34a; --ok-soft: #dcfce7; --warn: #d97706; --warn-soft: #fef3c7; --warn-bg: #fffbeb;
    --danger: #dc2626; --danger-soft: #fee2e2; --tip-bg: #f0fdf4; --note-bg: #eff6ff;
    background: var(--bg); color: var(--text);
  }}
  body.theme-dark {{
    --bg: #0b1120; --surface: #131c31; --surface-2: #1e293b; --border-c: #26334d;
    --text: #e2e8f0; --muted: #94a3b8; --accent: #60a5fa; --accent-soft: rgba(59,130,246,0.16); --accent-text: #0b1120;
    --code-bg: #070b14; --code-fg: #e2e8f0; --inline-code-bg: #1e293b; --inline-code-fg: #93c5fd;
    --ok: #4ade80; --ok-soft: rgba(74,222,128,0.16); --warn: #fbbf24; --warn-soft: rgba(251,191,36,0.16); --warn-bg: rgba(217,119,6,0.14);
    --danger: #f87171; --danger-soft: rgba(248,113,113,0.16); --tip-bg: rgba(22,163,74,0.14); --note-bg: rgba(59,130,246,0.14);
    background: var(--bg); color: var(--text);
  }}

  a {{ color: var(--accent, var(--link, #2563eb)); text-decoration: none; }}
  a:hover {{ text-decoration: underline; }}

  .topbar {{
    position: sticky; top: 0; z-index: 40; height: 54px;
    background: var(--surface, var(--card, #ffffff));
    border-bottom: 1px solid var(--border-c, var(--border, #e2e8f0));
    display: flex; align-items: center; gap: 8px; padding: 0 12px;
  }}
  .topbar-title {{
    font-weight: 800; font-size: 14.5px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
    cursor: pointer; color: var(--text, var(--foreground, #1e293b));
  }}
  .topbar-spacer {{ flex: 1; }}
  .progress-pill {{
    display: inline-flex; align-items: center; gap: 6px; font-size: 12px;
    color: var(--muted, var(--muted-foreground, #64748b)); white-space: nowrap;
  }}
  .progress-track {{
    width: 68px; height: 6px; border-radius: 99px;
    background: var(--surface-2, var(--secondary, #e2e8f0)); overflow: hidden;
  }}
  .progress-fill {{ height: 100%; background: var(--ok, var(--success, #16a34a)); width: 0%; transition: width .25s; }}

  .subnav {{
    position: sticky; top: 54px; z-index: 38;
    background: var(--surface, var(--card, #ffffff));
    border-bottom: 1px solid var(--border-c, var(--border, #e2e8f0));
    display: flex; align-items: center; gap: 5px; padding: 6px 12px;
    overflow-x: auto; white-space: nowrap;
  }}
  .nav-tab {{
    padding: 5px 10px; border-radius: 99px; font-size: 12.2px; font-weight: 600;
    border: 1px solid transparent; background: transparent;
    color: var(--muted, var(--muted-foreground, #64748b)); cursor: pointer;
    flex-shrink: 0; transition: all .15s;
  }}
  .nav-tab:hover {{ background: var(--surface-2, var(--secondary, #f1f5f9)); color: var(--text, var(--foreground, #1e293b)); }}
  .nav-tab.active {{
    background: var(--accent, var(--primary, #2563eb));
    color: var(--accent-text, var(--primary-foreground, #ffffff));
  }}

  .btn {{
    display: inline-flex; align-items: center; justify-content: center; gap: 4px;
    padding: 5px 10px; font-size: 12.5px; font-weight: 500; border-radius: 8px;
    border: 1px solid var(--border-c, var(--border, #e2e8f0));
    background: var(--surface, var(--card, #ffffff));
    color: var(--text, var(--foreground, #1e293b));
    cursor: pointer; white-space: nowrap; transition: background .15s, border-color .15s;
  }}
  .btn:hover {{ background: var(--surface-2, var(--secondary, #f1f5f9)); }}
  .btn-sm {{ padding: 2px 8px; font-size: 11.5px; border-radius: 6px; }}
  .btn-primary {{
    background: var(--accent, var(--primary, #2563eb));
    border-color: var(--accent, var(--primary, #2563eb));
    color: var(--accent-text, var(--primary-foreground, #ffffff));
  }}
  .btn-primary:hover {{ opacity: .92; background: var(--accent, var(--primary, #2563eb)); }}
  .btn-done {{ background: var(--ok, var(--success, #16a34a)); border-color: var(--ok, var(--success, #16a34a)); color: #fff; }}
  .btn-danger {{ border-color: var(--danger, #dc2626); color: var(--danger, #dc2626); }}
  .btn-icon {{ padding: 5px 8px; font-size: 14px; }}
  .mobile-only {{ display: none; }}

  .app {{ display: flex; min-height: calc(100vh - 96px); }}

  .sidebar {{
    width: 300px; flex-shrink: 0;
    background: var(--surface, var(--card, #ffffff));
    border-right: 1px solid var(--border-c, var(--border, #e2e8f0));
    position: sticky; top: 96px; height: calc(100vh - 96px);
    display: flex; flex-direction: column; overflow: hidden;
  }}
  .sidebar-head {{
    padding: 10px 12px; border-bottom: 1px solid var(--border-c, var(--border, #e2e8f0));
    display: flex; flex-direction: column; gap: 8px;
  }}
  .search-input, .notes-area, .json-area {{
    width: 100%; padding: 7px 10px; font-size: 13px; border-radius: 8px;
    border: 1px solid var(--border-c, var(--border, #e2e8f0));
    background: var(--bg, var(--background, #f6f7fb));
    color: var(--text, var(--foreground, #1e293b));
    outline: none; font-family: inherit;
  }}
  .search-input:focus, .notes-area:focus, .json-area:focus {{ border-color: var(--accent, var(--primary, #2563eb)); }}
  .notes-area {{ min-height: 92px; resize: vertical; line-height: 1.6; }}
  .json-area {{ min-height: 100px; font-family: ui-monospace, monospace; font-size: 12px; }}

  .filter-row {{ display: flex; flex-wrap: wrap; gap: 5px; }}
  .chip {{
    font-size: 11.5px; padding: 2px 8px; border-radius: 99px;
    border: 1px solid var(--border-c, var(--border, #e2e8f0));
    background: transparent; color: var(--muted, var(--muted-foreground, #64748b)); cursor: pointer;
  }}
  .chip.active {{
    background: var(--accent, var(--primary, #2563eb));
    border-color: var(--accent, var(--primary, #2563eb));
    color: var(--accent-text, var(--primary-foreground, #ffffff));
  }}
  .toc-scroll {{ flex: 1; overflow-y: auto; padding: 8px; }}
  .stage-group {{ margin-bottom: 6px; }}
  .stage-btn {{
    width: 100%; text-align: left; padding: 7px 8px; border: none; border-radius: 8px;
    background: var(--surface-2, var(--secondary, #f1f5f9));
    color: var(--text, var(--foreground, #1e293b));
    font-size: 12.5px; font-weight: 700; display: flex; align-items: center; justify-content: space-between;
    gap: 6px; cursor: pointer;
  }}
  .stage-count {{ font-size: 11px; font-weight: 500; color: var(--muted, var(--muted-foreground, #64748b)); white-space: nowrap; }}
  .stage-items {{ padding: 4px 0 2px 2px; display: none; }}
  .stage-group.open .stage-items {{ display: block; }}
  .toc-item {{
    display: flex; align-items: flex-start; gap: 6px; padding: 6px 8px; border-radius: 7px;
    cursor: pointer; font-size: 12.5px; line-height: 1.4; color: var(--text, var(--foreground, #1e293b));
  }}
  .toc-item:hover {{ background: var(--surface-2, var(--secondary, #f1f5f9)); }}
  .toc-item.active {{
    background: var(--accent-soft, rgba(37,99,235,0.12));
    color: var(--accent, var(--primary, #2563eb)); font-weight: 600;
  }}
  .toc-item input[type="checkbox"] {{ margin-top: 2px; flex-shrink: 0; accent-color: var(--ok, var(--success, #16a34a)); cursor: pointer; }}
  .toc-num {{ color: var(--muted, var(--muted-foreground, #64748b)); font-variant-numeric: tabular-nums; font-size: 11.5px; margin-right: 2px; }}
  .toc-item.done .toc-label {{ text-decoration: line-through; opacity: .72; }}
  .note-dot {{ font-size: 10px; margin-left: 3px; opacity: .8; }}
  .empty-tip {{ padding: 22px 10px; text-align: center; font-size: 13px; color: var(--muted, var(--muted-foreground, #64748b)); }}

  .main {{ flex: 1; min-width: 0; padding: 20px 26px 64px; }}
  .container {{ max-width: 900px; margin: 0 auto; }}
  .hero, .lesson-card {{
    background: var(--surface, var(--card, #ffffff));
    border: 1px solid var(--border-c, var(--border, #e2e8f0));
    border-radius: 14px; padding: 22px 26px; margin-bottom: 18px;
  }}
  .hero h1 {{ margin: 0 0 8px; font-size: 23px; line-height: 1.3; }}
  .hero-sub {{ margin: 0 0 12px; color: var(--muted, var(--muted-foreground, #64748b)); font-size: 13.8px; }}
  .hero-actions {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }}
  .stats-grid {{ display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 8px; margin-top: 14px; }}
  .stat-card {{
    background: var(--bg, var(--background, #f6f7fb));
    border: 1px solid var(--border-c, var(--border, #e2e8f0));
    border-radius: 10px; padding: 10px 10px; cursor: pointer; transition: border-color .15s;
  }}
  .stat-card:hover {{ border-color: var(--accent, var(--primary, #2563eb)); }}
  .stat-val {{ font-size: 18px; font-weight: 800; color: var(--accent, var(--primary, #2563eb)); font-variant-numeric: tabular-nums; }}
  .stat-lbl {{ font-size: 11.5px; color: var(--muted, var(--muted-foreground, #64748b)); }}

  .lesson-kicker {{ font-size: 12.5px; font-weight: 600; color: var(--accent, var(--primary, #2563eb)); margin-bottom: 6px; }}
  .lesson-title {{ margin: 0 0 10px; font-size: 21px; line-height: 1.35; }}
  .tag-row {{
    display: flex; flex-wrap: wrap; align-items: center; gap: 6px;
    margin-bottom: 16px; padding-bottom: 12px;
    border-bottom: 1px solid var(--border-c, var(--border, #e2e8f0));
  }}
  .tag {{
    font-size: 11.5px; font-weight: 600; padding: 2px 8px; border-radius: 99px;
    background: var(--accent-soft, rgba(37,99,235,0.12));
    color: var(--accent, var(--primary, #2563eb));
  }}
  .badge-Easy {{ background: var(--ok-soft, #dcfce7); color: var(--ok, #16a34a); }}
  .badge-Medium {{ background: var(--warn-soft, #fef3c7); color: var(--warn, #d97706); }}
  .badge-Hard {{ background: var(--danger-soft, #fee2e2); color: var(--danger, #dc2626); }}

  .lesson-body h2 {{ margin: 22px 0 10px; font-size: 19px; }}
  .lesson-body h3 {{ margin: 20px 0 8px; font-size: 16.5px; color: var(--accent, var(--primary, #2563eb)); }}
  .lesson-body h4 {{
    margin: 18px 0 8px; font-size: 15px; padding-left: 10px;
    border-left: 3px solid var(--accent, var(--primary, #2563eb));
  }}
  .lesson-body h5 {{ margin: 14px 0 6px; font-size: 14px; }}
  .lesson-body p {{ margin: 8px 0; }}
  .lesson-body ul, .lesson-body ol {{ margin: 8px 0; padding-left: 22px; }}
  .lesson-body li {{ margin: 4px 0; }}
  .lesson-body hr {{ border: none; border-top: 1px solid var(--border-c, var(--border, #e2e8f0)); margin: 18px 0; }}
  .lesson-body code {{
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: .88em; padding: 1px 5px; border-radius: 5px;
    background: var(--inline-code-bg, var(--secondary, #e2e8f0));
    color: var(--inline-code-fg, var(--code-foreground, #0f172a)); word-break: break-word;
  }}

  .code-wrap {{
    margin: 10px 0; border-radius: 10px; overflow: hidden;
    border: 1px solid var(--border-c, var(--border, #26334d));
    background: var(--code-bg, #0f172a);
  }}
  .code-bar {{
    display: flex; align-items: center; justify-content: space-between;
    padding: 5px 10px; background: rgba(255,255,255,0.06);
    border-bottom: 1px solid rgba(255,255,255,0.08); font-size: 11.5px; color: #94a3b8;
  }}
  .code-lang {{ font-family: ui-monospace, monospace; text-transform: lowercase; }}
  .copy-btn {{
    font-size: 11.5px; padding: 2px 8px; border-radius: 5px;
    border: 1px solid rgba(255,255,255,0.18); background: transparent; color: #e2e8f0; cursor: pointer;
  }}
  .copy-btn:hover {{ background: rgba(255,255,255,0.12); }}
  .code-wrap pre {{
    margin: 0; padding: 12px 14px; overflow-x: auto;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 12.5px; line-height: 1.55; color: var(--code-fg, #e2e8f0);
  }}
  .code-wrap pre code {{ background: transparent; color: inherit; padding: 0; font-size: inherit; word-break: normal; }}

  .table-wrap {{
    margin: 12px 0; overflow-x: auto; border-radius: 10px;
    border: 1px solid var(--border-c, var(--border, #e2e8f0));
  }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13.2px; min-width: 460px; }}
  th, td {{
    padding: 8px 10px; text-align: left;
    border-bottom: 1px solid var(--border-c, var(--border, #e2e8f0)); vertical-align: top;
  }}
  th {{ background: var(--surface-2, var(--secondary, #f1f5f9)); font-weight: 700; white-space: nowrap; }}
  tr:last-child td {{ border-bottom: none; }}
  tr.row-done td {{ opacity: .62; }}
  tr.lc-code-row td {{ background: var(--bg, var(--background, #f6f7fb)); padding: 8px 12px 12px; }}

  .callout {{
    margin: 12px 0; padding: 10px 14px; border-radius: 8px;
    border-left: 4px solid var(--accent, var(--primary, #2563eb));
    background: var(--note-bg, var(--surface-2, #eff6ff)); font-size: 13.6px;
  }}
  .callout-tip {{ border-left-color: var(--ok, var(--success, #16a34a)); background: var(--tip-bg, var(--surface-2, #f0fdf4)); }}
  .callout-warning {{ border-left-color: var(--warn, var(--warning, #d97706)); background: var(--warn-bg, var(--surface-2, #fffbeb)); }}
  .callout p {{ margin: 4px 0; }}

  .notes-box {{
    margin-top: 20px; padding: 12px 14px; border-radius: 10px;
    background: var(--bg, var(--background, #f6f7fb));
    border: 1px solid var(--border-c, var(--border, #e2e8f0));
  }}
  .notes-head {{
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    margin-bottom: 8px; font-size: 13px; font-weight: 700;
  }}
  .notes-status {{ font-size: 11.5px; font-weight: 500; color: var(--muted, var(--muted-foreground, #64748b)); }}

  .lesson-foot {{
    margin-top: 18px; padding-top: 14px;
    border-top: 1px solid var(--border-c, var(--border, #e2e8f0));
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
  }}
  .stage-banner {{
    margin: 26px 0 12px; padding: 12px 16px; border-radius: 10px;
    background: var(--accent-soft, rgba(37,99,235,0.1));
    border-left: 4px solid var(--accent, var(--primary, #2563eb));
    font-size: 16.5px; font-weight: 800;
  }}
  .stage-note {{ font-size: 13.5px; color: var(--muted, var(--muted-foreground, #64748b)); margin: -4px 0 14px; }}

  .qa-card {{
    border: 1px solid var(--border-c, var(--border, #e2e8f0));
    border-radius: 10px; padding: 12px 14px; margin-bottom: 10px;
    background: var(--surface, var(--card, #ffffff));
  }}
  .qa-card.mastered {{ border-color: var(--ok, #16a34a); opacity: .82; }}
  .qa-top {{ display: flex; align-items: flex-start; gap: 10px; cursor: pointer; }}
  .qa-q {{ flex: 1; font-weight: 600; font-size: 14px; line-height: 1.5; }}
  .qa-meta {{ font-size: 11.5px; color: var(--muted, var(--muted-foreground, #64748b)); margin-top: 2px; }}
  .qa-ans {{
    margin-top: 10px; padding: 10px 12px; border-radius: 8px;
    background: var(--bg, var(--background, #f6f7fb));
    border-left: 3px solid var(--ok, var(--success, #16a34a));
    font-size: 13.5px; line-height: 1.65;
  }}
  .qa-ans.hidden {{ display: none; }}

  .toolbar {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-bottom: 12px; }}
  .select-input {{
    padding: 6px 10px; font-size: 12.5px; border-radius: 8px;
    border: 1px solid var(--border-c, var(--border, #e2e8f0));
    background: var(--bg, var(--background, #f6f7fb));
    color: var(--text, var(--foreground, #1e293b));
  }}

  details.lc-det {{
    border: 1px solid var(--border-c, var(--border, #e2e8f0));
    border-radius: 8px; padding: 6px 10px; margin-bottom: 6px;
    background: var(--surface, var(--card, #ffffff));
  }}
  details.lc-det summary {{ cursor: pointer; font-size: 13.3px; font-weight: 600; }}

  .modal-backdrop {{
    position: fixed; inset: 0; z-index: 60; background: rgba(0,0,0,0.48);
    display: none; align-items: center; justify-content: center; padding: 14px;
  }}
  .modal-backdrop.open {{ display: flex; }}
  .modal {{
    width: 100%; max-width: 720px; max-height: 86vh;
    background: var(--surface, var(--card, #ffffff));
    border: 1px solid var(--border-c, var(--border, #e2e8f0));
    border-radius: 14px; display: flex; flex-direction: column; overflow: hidden;
  }}
  .modal-head {{
    padding: 13px 16px; border-bottom: 1px solid var(--border-c, var(--border, #e2e8f0));
    display: flex; align-items: center; justify-content: space-between; gap: 10px;
  }}
  .modal-head h3 {{ margin: 0; font-size: 16px; }}
  .modal-body {{ padding: 14px 16px; overflow-y: auto; display: flex; flex-direction: column; gap: 10px; }}
  .gloss-item {{
    padding: 10px 12px; border-radius: 10px;
    border: 1px solid var(--border-c, var(--border, #e2e8f0));
    background: var(--bg, var(--background, #f6f7fb));
  }}
  .gloss-top {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 4px; }}
  .gloss-term {{ font-weight: 700; color: var(--accent, var(--primary, #2563eb)); }}
  .gloss-desc {{ font-size: 13.5px; color: var(--text, var(--foreground, #1e293b)); }}
  .overlay-mask {{ display: none; position: fixed; inset: 0; z-index: 35; background: rgba(0,0,0,0.4); }}
  .overlay-mask.open {{ display: block; }}
  .toast {{
    position: fixed; bottom: 20px; left: 50%; transform: translateX(-50%);
    z-index: 80; padding: 8px 16px; border-radius: 99px; font-size: 13px;
    background: #0f172a; color: #f8fafc; box-shadow: 0 6px 20px rgba(0,0,0,0.28);
    display: none;
  }}
  .toast.show {{ display: block; }}

  @media (max-width: 960px) {{
    .stats-grid {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}
  }}
  @media (max-width: 920px) {{
    .mobile-only {{ display: inline-flex; }}
    .sidebar {{
      position: fixed; left: 0; top: 96px; height: calc(100vh - 96px); z-index: 50;
      transform: translateX(-100%); transition: transform .22s ease;
      box-shadow: 0 10px 30px rgba(0,0,0,0.24);
    }}
    .sidebar.open {{ transform: translateX(0); }}
    .main {{ padding: 14px 12px 56px; }}
    .lesson-card, .hero {{ padding: 16px 14px; border-radius: 12px; }}
    .lesson-title {{ font-size: 18.5px; }}
    .stats-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    .hide-sm {{ display: none; }}
    .progress-track {{ width: 42px; }}
  }}

  @media print {{
    .topbar, .subnav, .sidebar, .overlay-mask, .copy-btn, .lesson-foot, .hero-actions, .modal-backdrop, .notes-box, .toolbar, .toast {{
      display: none !important;
    }}
    body, html {{ background: #fff !important; color: #111 !important; font-size: 10.5pt; }}
    .main {{ padding: 0 !important; }}
    .container {{ max-width: 100% !important; }}
    .lesson-card, .hero, .qa-card {{
      border: 1px solid #ddd !important; background: #fff !important;
      break-inside: avoid-page; box-shadow: none !important; margin-bottom: 12px !important;
    }}
    .qa-ans.hidden {{ display: block !important; }}
    .code-wrap pre {{ white-space: pre-wrap; word-break: break-all; background: #f3f4f6 !important; color: #111 !important; }}
    .code-bar {{ background: #e5e7eb !important; color: #111 !important; }}
  }}
</style>
</head>
<body>

<header class="topbar">
  <button type="button" class="btn btn-icon mobile-only" id="menuBtn" title="课程目录">☰</button>
  <div class="topbar-title" id="homeBtn">Android Framework 终极封版</div>
  <div class="topbar-spacer"></div>
  <div class="progress-pill" title="主修课程完成进度（自动保存在本地浏览器）">
    <div class="progress-track"><div class="progress-fill" id="progressFill"></div></div>
    <span id="progressText">0/70</span>
  </div>
  <button type="button" class="btn" id="syncBtn" title="导入/导出学习进度与笔记 JSON">同步</button>
  <button type="button" class="btn hide-sm" id="printBtn" title="打印或另存为 PDF">PDF</button>
  <button type="button" class="btn btn-icon" id="themeBtn" title="切换深浅色主题">◐</button>
</header>

<nav class="subnav" id="subnav">
  <button class="nav-tab active" data-view="home">总览</button>
  <button class="nav-tab" data-view="basics">Android基础 (20)</button>
  <button class="nav-tab" data-view="lesson">Framework精读 (70)</button>
  <button class="nav-tab" data-view="walkthrough">源码走读 (5)</button>
  <button class="nav-tab" data-view="leetcode">算法+代码 (150)</button>
  <button class="nav-tab" data-view="interview">面试自测 (100)</button>
  <button class="nav-tab" data-view="plan">周计划</button>
  <button class="nav-tab" data-view="winmac">Win/Mac/Linux</button>
  <button class="nav-tab" data-view="demos">实战代码包</button>
  <button class="nav-tab" data-view="resume">简历模板</button>
  <button class="nav-tab" data-view="vendor">私有工具/模块</button>
  <button class="nav-tab" data-view="mock">模拟演练/版本</button>
<button class="nav-tab" data-view="master">老师傅绝招</button>
  <button class="nav-tab" data-view="all">全书连读</button>
  <button class="nav-tab" id="glossTab">字典 (40)</button>
</nav>

<div class="overlay-mask" id="overlayMask"></div>

<div class="app">
  <aside class="sidebar" id="sidebar">
    <div class="sidebar-head">
      <input id="searchInput" class="search-input" type="search" placeholder="搜索课程、名词（按 / 聚焦）…" />
      <div class="filter-row" id="filterRow">
        <button class="chip active" data-filter="全部">全部</button>
        <button class="chip" data-filter="基础">基础</button>
        <button class="chip" data-filter="零基础">零基础</button>
        <button class="chip" data-filter="核心">核心</button>
        <button class="chip" data-filter="高频">高频</button>
        <button class="chip" data-filter="实战">实战</button>
        <button class="chip" data-filter="进阶">进阶</button>
        <button class="chip" data-filter="选修">选修</button>
        <button class="chip" data-filter="未学">未学</button>
      </div>
    </div>
    <nav class="toc-scroll" id="toc"></nav>
  </aside>

  <main class="main">
    <div class="container" id="content"></div>
  </main>
</div>

<div class="modal-backdrop" id="glossModal">
  <div class="modal">
    <div class="modal-head">
      <h3>黑话速查字典（共 {len(glossary)} 词）</h3>
      <button type="button" class="btn" id="glossClose">关闭</button>
    </div>
    <div class="modal-body">
      <input id="glossSearch" class="search-input" type="search" placeholder="输入缩写或中文意思筛选，如 Binder / Token / Thermal…" />
      <div id="glossList" style="display:flex;flex-direction:column;gap:8px;"></div>
    </div>
  </div>
</div>

<div class="modal-backdrop" id="syncModal">
  <div class="modal">
    <div class="modal-head">
      <h3>跨设备进度同步 / 备份（离线 JSON）</h3>
      <button type="button" class="btn" id="syncClose">关闭</button>
    </div>
    <div class="modal-body">
      <p style="margin:0;font-size:13px;color:var(--muted,var(--muted-foreground,#64748b));">
        你的打卡和笔记默认保存在当前设备的浏览器里。导出 JSON 发到 Windows / macOS / Linux / 手机 / 平板，再导入即可无缝同步！
      </p>
      <div id="syncSummary" class="callout"></div>
      <div style="display:flex;flex-wrap:wrap;gap:8px;">
        <button type="button" class="btn btn-primary" id="exportFileBtn">下载 JSON 文件</button>
        <button type="button" class="btn" id="copyJsonBtn">复制 JSON 文本</button>
        <label class="btn" style="cursor:pointer;">
          选择 JSON 文件导入
          <input type="file" id="importFileInput" accept=".json,application/json" style="display:none;" />
        </label>
      </div>
      <div style="font-size:12.5px;font-weight:700;margin-top:4px;">或者把复制的 JSON 粘贴到这里导入：</div>
      <textarea id="jsonBox" class="json-area" placeholder="粘贴导出的 JSON 内容后点击下方「从文本框导入」…"></textarea>
      <div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;">
        <button type="button" class="btn btn-primary" id="importTextBtn">从文本框导入（合并/覆盖）</button>
        <button type="button" class="btn btn-danger" id="resetAllBtn">清空全部进度</button>
      </div>
    </div>
  </div>
</div>

<div class="toast" id="toast"></div>

<script>
const INTRO_HTML = {sj(intro_html)};
const BASICS = {sj(basics)};
const STAGES = {sj(stages)};
const LESSONS = {sj(lessons)};
const WALKTHROUGHS = {sj(walkthroughs)};
const LC_TOPICS = {sj(lc_topics)};
const LC_ITEMS = {sj(lc_items)};
const IQ_MODULES = {sj(iq_modules)};
const IQ_ITEMS = {sj(iq_items)};
const PLANS = {sj(plan_sections)};
const GLOSSARY = {sj(glossary)};
const WINMAC_HTML = {sj(winmac_html)};
const DEMOS_HTML = {sj(demos_html)};
const RESUME_HTML = {sj(resume_html)};
const VENDOR_HTML = {sj(vendor_html)};
const MOCK_HTML = {sj(mock_html)};
const BUILD_MD_HTML = {sj(build_md_html)};
const MASTER_HTML = {sj(master_html)};

const KEYS = {{
  done: 'af_course_done_v1',
  basicsDone: 'af_course_basics_v1',
  notes: 'af_course_notes_v2',
  lc: 'af_course_lc_v2',
  iq: 'af_course_iq_v2',
  plan: 'af_course_plan_v2',
  last: 'af_course_last_v1',
  theme: 'af_course_theme_v1'
}};

function loadJson(key, fallback) {{
  try {{
    const v = JSON.parse(localStorage.getItem(key) || 'null');
    return v === null ? fallback : v;
  }} catch {{ return fallback; }}
}}

let state = {{
  view: 'home',
  currentNum: parseInt(localStorage.getItem(KEYS.last) || '1', 10) || 1,
  basicNum: 1,
  wtId: 1,
  planIdx: 0,
  filter: '全部',
  query: '',
  lcQuery: '', lcTopic: '全部', lcDiff: '全部', lcShowAllCode: false,
  lcOpenCode: new Set(),
  iqQuery: '', iqModule: '全部', iqUnmastered: false, iqShowAll: false,
  iqRevealed: new Set(),
  done: new Set(loadJson(KEYS.done, [])),
  basicsDone: new Set(loadJson(KEYS.basicsDone, [])),
  notes: loadJson(KEYS.notes, {{}}),
  lcDone: new Set(loadJson(KEYS.lc, [])),
  iqDone: new Set(loadJson(KEYS.iq, [])),
  planDone: new Set(loadJson(KEYS.plan, [])),
  openStages: new Set(['stage-0', 'stage-1'])
}};

const lessonMap = new Map(LESSONS.map(l => [l.num, l]));
const basicMap = new Map(BASICS.map(b => [b.num, b]));

function escHtml(s) {{
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}}

function toast(msg) {{
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.classList.add('show');
  clearTimeout(toast._t);
  toast._t = setTimeout(() => el.classList.remove('show'), 2200);
}}

function initTheme() {{
  const hostBg = getComputedStyle(document.documentElement).getPropertyValue('--background').trim();
  const saved = localStorage.getItem(KEYS.theme);
  if (saved === 'dark' || saved === 'light') {{
    document.body.classList.add('theme-' + saved);
    return;
  }}
  if (!hostBg) {{
    const prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
    document.body.classList.add(prefersDark ? 'theme-dark' : 'theme-light');
  }}
}}

function toggleTheme() {{
  if (document.body.classList.contains('theme-dark')) {{
    document.body.classList.replace('theme-dark', 'theme-light');
    localStorage.setItem(KEYS.theme, 'light');
  }} else if (document.body.classList.contains('theme-light')) {{
    document.body.classList.replace('theme-light', 'theme-dark');
    localStorage.setItem(KEYS.theme, 'dark');
  }} else {{
    const next = document.documentElement.classList.contains('light') ? 'dark' : 'light';
    document.body.classList.add('theme-' + next);
    localStorage.setItem(KEYS.theme, next);
  }}
}}

function saveAll() {{
  try {{
    localStorage.setItem(KEYS.done, JSON.stringify([...state.done]));
    localStorage.setItem(KEYS.basicsDone, JSON.stringify([...state.basicsDone]));
    localStorage.setItem(KEYS.notes, JSON.stringify(state.notes));
    localStorage.setItem(KEYS.lc, JSON.stringify([...state.lcDone]));
    localStorage.setItem(KEYS.iq, JSON.stringify([...state.iqDone]));
    localStorage.setItem(KEYS.plan, JSON.stringify([...state.planDone]));
  }} catch {{}}
  updateProgress();
}}

function updateProgress() {{
  const total = LESSONS.length;
  const count = state.done.size;
  const pct = total ? Math.round((count / total) * 100) : 0;
  document.getElementById('progressFill').style.width = pct + '%';
  document.getElementById('progressText').textContent = `${{count}}/${{total}}`;
}}

function updateSubnav() {{
  document.querySelectorAll('#subnav .nav-tab[data-view]').forEach(t => {{
    t.classList.toggle('active', t.dataset.view === state.view);
  }});
}}

function matchesFilter(lesson) {{
  if (state.filter === '未学' && state.done.has(lesson.num)) return false;
  if (state.filter !== '全部' && state.filter !== '未学' && !lesson.tags.includes(state.filter)) return false;
  if (state.query) {{
    const q = state.query.toLowerCase();
    return lesson.search.includes(q) || (`第${{lesson.num}}课`).includes(q) || (`第 ${{lesson.num}} 课`).includes(q);
  }}
  return true;
}}

function renderToc() {{
  const toc = document.getElementById('toc');
  toc.innerHTML = '';
  let totalShown = 0;

  // Stage 0: Android Basics (B1..B20)
  const bFiltered = BASICS.filter(b => {{
    if (state.filter === '未学' && state.basicsDone.has(b.num)) return false;
    if (state.filter !== '全部' && state.filter !== '未学' && !b.tags.includes(state.filter)) return false;
    if (state.query) {{
      const q = state.query.toLowerCase();
      return b.search.includes(q) || (`b${{b.num}}`).includes(q) || (`第b${{b.num}}课`).includes(q);
    }}
    return true;
  }});
  if (bFiltered.length) {{
    totalShown += bFiltered.length;
    const grp = document.createElement('div');
    const forceOpen = Boolean(state.query) || state.filter !== '全部' || state.view === 'basics';
    grp.className = 'stage-group' + ((forceOpen || state.openStages.has('stage-0')) ? ' open' : '');
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'stage-btn';
    btn.innerHTML = `<span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">阶段零：Android 基础必修</span><span class="stage-count">${{state.basicsDone.size}}/${{BASICS.length}}</span>`;
    btn.addEventListener('click', () => {{
      if (state.openStages.has('stage-0')) state.openStages.delete('stage-0');
      else state.openStages.add('stage-0');
      grp.classList.toggle('open');
    }});
    const itemsDiv = document.createElement('div');
    itemsDiv.className = 'stage-items';
    bFiltered.forEach(b => {{
      const row = document.createElement('div');
      const isDone = state.basicsDone.has(b.num);
      const isActive = state.view === 'basics' && state.basicNum === b.num;
      const hasNote = Boolean((state.notes['B' + b.num] || '').trim());
      row.className = 'toc-item' + (isDone ? ' done' : '') + (isActive ? ' active' : '');
      const cb = document.createElement('input');
      cb.type = 'checkbox'; cb.checked = isDone;
      cb.addEventListener('click', e => {{
        e.stopPropagation();
        cb.checked ? state.basicsDone.add(b.num) : state.basicsDone.delete(b.num);
        saveAll(); renderToc();
        if (state.view === 'basics' && state.basicNum === b.num) renderContent();
      }});
      const label = document.createElement('div');
      label.className = 'toc-label';
      label.innerHTML = `<span class="toc-num">B${{String(b.num).padStart(2,'0')}}.</span>${{escHtml(b.title)}}`;
      row.appendChild(cb); row.appendChild(label);
      row.addEventListener('click', () => openBasic(b.num));
      itemsDiv.appendChild(row);
    }});
    grp.appendChild(btn); grp.appendChild(itemsDiv);
    toc.appendChild(grp);
  }}

  STAGES.forEach(stage => {{
    const stageLessons = stage.lessonNums.map(n => lessonMap.get(n)).filter(Boolean);
    const filtered = stageLessons.filter(matchesFilter);
    if (!filtered.length) return;
    totalShown += filtered.length;

    const doneInStage = stageLessons.filter(l => state.done.has(l.num)).length;
    const grp = document.createElement('div');
    const forceOpen = Boolean(state.query) || state.filter !== '全部';
    grp.className = 'stage-group' + ((forceOpen || state.openStages.has(stage.id)) ? ' open' : '');

    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'stage-btn';
    btn.innerHTML = `<span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${{stage.title.replace(/（.*?）/, '')}}</span><span class="stage-count">${{doneInStage}}/${{stageLessons.length}}</span>`;
    btn.addEventListener('click', () => {{
      if (state.openStages.has(stage.id)) state.openStages.delete(stage.id);
      else state.openStages.add(stage.id);
      grp.classList.toggle('open');
    }});

    const itemsDiv = document.createElement('div');
    itemsDiv.className = 'stage-items';
    filtered.forEach(l => {{
      const row = document.createElement('div');
      const isDone = state.done.has(l.num);
      const isActive = state.view === 'lesson' && state.currentNum === l.num;
      const hasNote = Boolean((state.notes[l.num] || '').trim());
      row.className = 'toc-item' + (isDone ? ' done' : '') + (isActive ? ' active' : '');

      const cb = document.createElement('input');
      cb.type = 'checkbox';
      cb.checked = isDone;
      cb.addEventListener('click', e => {{
        e.stopPropagation();
        if (cb.checked) state.done.add(l.num);
        else state.done.delete(l.num);
        saveAll();
        renderToc();
        if (state.view === 'lesson' && state.currentNum === l.num) renderContent();
      }});

      const label = document.createElement('div');
      label.className = 'toc-label';
      label.innerHTML = `<span class="toc-num">${{String(l.num).padStart(2,'0')}}.</span>${{escHtml(l.title)}}`;
      row.appendChild(cb);
      row.appendChild(label);
      row.addEventListener('click', () => openLesson(l.num));
      itemsDiv.appendChild(row);
    }});

    grp.appendChild(btn);
    grp.appendChild(itemsDiv);
    toc.appendChild(grp);
  }});

  if (!totalShown) {{
    toc.innerHTML = '<div class="empty-tip">没找到匹配课程，换个关键词或清空筛选试试～</div>';
  }}
}}

function lessonCardHtml(l, showNav, showNotes) {{
  const isDone = state.done.has(l.num);
  const tagsHtml = l.tags.map(t => `<span class="tag">${{t}}</span>`).join('');
  const noteVal = state.notes[l.num] || '';
  const prevBtn = l.num > 1
    ? `<button type="button" class="btn" onclick="openLesson(${{l.num - 1}})">← 第 ${{l.num - 1}} 课</button>`
    : `<button type="button" class="btn" onclick="setView('home')">← 回总览</button>`;
  const nextBtn = l.num < LESSONS.length
    ? `<button type="button" class="btn btn-primary" onclick="openLesson(${{l.num + 1}})">第 ${{l.num + 1}} 课 →</button>`
    : `<button type="button" class="btn btn-primary" onclick="setView('walkthrough')">看 5 大源码走读 →</button>`;

  const notesHtml = '';

  return `
    <article class="lesson-card" id="lesson-${{l.num}}">
      <div class="lesson-kicker">${{l.stageTitle}}</div>
      <h2 class="lesson-title">第 ${{l.num}} 课：${{escHtml(l.title)}}</h2>
      <div class="tag-row">
        ${{tagsHtml}}
        <span style="flex:1"></span>
        <button type="button" class="btn ${{isDone ? 'btn-done' : ''}}" onclick="toggleLessonDone(${{l.num}})">
          ${{isDone ? '✓ 已学完' : '○ 标记学完'}}
        </button>
      </div>
      <div class="lesson-body">${{l.html}}</div>
      ${{notesHtml}}
      ${{showNav ? `<div class="lesson-foot">${{prevBtn}}${{nextBtn}}</div>` : ''}}
    </article>
  `;
}}

function renderHome() {{
  const noteCnt = Object.values(state.notes).filter(v => (v || '').trim()).length;
  const stageCards = STAGES.map(s => {{
    const dc = s.lessonNums.filter(n => state.done.has(n)).length;
    return `<div class="gloss-item" style="cursor:pointer;" onclick="openLesson(${{s.lessonNums[0]}})">
      <div class="gloss-top">
        <span class="gloss-term">${{s.title}}</span>
        <span style="font-size:12px;color:var(--muted,var(--muted-foreground,#64748b));">第 ${{s.lessonNums[0]}}-${{s.lessonNums[s.lessonNums.length-1]}} 课 · ${{dc}}/${{s.lessonNums.length}}</span>
      </div>
    </div>`;
  }}).join('');

  return `
    <section class="hero">
      <h1>Android 基础 + Framework 大满贯离线完全体</h1>
      <p class="hero-sub">从纯零基础写第一个 App（B1～B20，含 AGP 9 / Nav3），一路进阶到 Framework 70 课 + 13 大附录 · 2026 年 12 月最新（含 Android 16/17 QPR2 SDK 37.2）</p>
      <div class="stats-grid">
        <div class="stat-card" onclick="openBasic(${{state.basicNum}})"><div class="stat-val">${{state.basicsDone.size}}/${{BASICS.length}}</div><div class="stat-lbl">Android基础课</div></div>
        <div class="stat-card" onclick="openLesson(${{state.currentNum}})"><div class="stat-val">${{state.done.size}}/${{LESSONS.length}}</div><div class="stat-lbl">Framework主修</div></div>
        <div class="stat-card" onclick="setView('leetcode')"><div class="stat-val">${{state.lcDone.size}}/${{LC_ITEMS.length}}</div><div class="stat-lbl">算法+实测代码</div></div>
        <div class="stat-card" onclick="setView('interview')"><div class="stat-val">${{state.iqDone.size}}/${{IQ_ITEMS.length}}</div><div class="stat-lbl">面试自测题</div></div>
        <div class="stat-card" onclick="setView('demos')"><div class="stat-val">2 套</div><div class="stat-lbl">可跑实战代码包</div></div>
        <div class="stat-card" onclick="setView('resume')"><div class="stat-val">2 份</div><div class="stat-lbl">校招/社招简历</div></div>
      </div>
      <div class="hero-actions">
        <button type="button" class="btn btn-primary" onclick="openBasic(${{state.basicNum}})">零基础：开始第 B${{state.basicNum}} 课</button>
        <button type="button" class="btn" onclick="openLesson(${{state.currentNum}})">有基础：继续第 ${{state.currentNum}} 课</button>
        <button type="button" class="btn" onclick="setView('winmac')">Win / Mac / Linux 手册</button>
        <button type="button" class="btn" onclick="setView('demos')">实战代码包</button>
        <button type="button" class="btn" onclick="setView('leetcode')">刷 150 题+代码</button>
        <button type="button" class="btn" onclick="setView('interview')">100 题遮答案</button>
        <button type="button" class="btn" onclick="setView('vendor')">私有工具/模块</button>
        <button type="button" class="btn" onclick="setView('mock')">模拟演练/版本</button>
        <button type="button" class="btn" onclick="setView('buildscripts')">构建/启动脚本</button>
        <button type="button" class="btn" onclick="setView('master')">老师傅绝招/翻车复盘</button>
      </div>
    </section>
    <section class="lesson-card"><div class="lesson-body">${{INTRO_HTML}}</div></section>
    <section class="lesson-card">
      <h2 class="lesson-title" style="font-size:18px;margin-bottom:12px;">全部阶段快速跳转（阶段零 + 阶段一～十一）</h2>
      <div style="display:flex;flex-direction:column;gap:8px;">
        <div class="gloss-item" style="cursor:pointer;" onclick="openBasic(1)">
          <div class="gloss-top">
            <span class="gloss-term">阶段零：Android 应用开发零基础必修（Kotlin + Compose + View + MVVM）</span>
            <span style="font-size:12px;color:var(--muted,var(--muted-foreground,#64748b));">第 B1-B20 课 · ${{state.basicsDone.size}}/${{BASICS.length}}</span>
          </div>
        </div>
        ${{stageCards}}
      </div>
    </section>
  `;
}}

function renderWalkthrough() {{
  const cur = WALKTHROUGHS.find(w => w.id === state.wtId) || WALKTHROUGHS[0];
  const tabs = WALKTHROUGHS.map(w => `
    <button type="button" class="btn ${{w.id === cur.id ? 'btn-primary' : ''}}" onclick="selectWt(${{w.id}})">
      走读 ${{w.id}}：${{w.title.split('（')[0]}}
    </button>
  `).join('');
  return `
    <section class="hero">
      <h1>附录一：5 大核心主干「源码级逐行走读 + 时序图」</h1>
      <p class="hero-sub">精简真实 AOSP 骨架 + 逐行中文注释 + 精确文件路径，配合 <code>cs.android.com</code> 看透最核心的 5 条命脉。</p>
      <div class="hero-actions">${{tabs}}</div>
    </section>
    <article class="lesson-card">
      <div class="lesson-kicker">核心主干走读 ${{cur.id}} / ${{WALKTHROUGHS.length}}</div>
      <h2 class="lesson-title">走读 ${{cur.id}}：${{escHtml(cur.title)}}</h2>
      <div class="lesson-body">${{cur.html}}</div>
    </article>
  `;
}}

function renderLeetCode() {{
  const pct = Math.round((state.lcDone.size / LC_ITEMS.length) * 100);
  const topicOpts = ['全部', ...LC_TOPICS].map(t => `<option value="${{escHtml(t)}}" ${{state.lcTopic === t ? 'selected' : ''}}>${{escHtml(t)}}</option>`).join('');
  const filtered = LC_ITEMS.filter(it => {{
    if (state.lcTopic !== '全部' && it.topic !== state.lcTopic) return false;
    if (state.lcDiff === '未刷' && state.lcDone.has(it.id)) return false;
    if (state.lcDiff !== '全部' && state.lcDiff !== '未刷' && it.diff !== state.lcDiff) return false;
    if (state.lcQuery) {{
      const q = state.lcQuery.toLowerCase();
      return String(it.id).includes(q) || it.title.toLowerCase().includes(q) || it.tipText.toLowerCase().includes(q) || it.topic.toLowerCase().includes(q);
    }}
    return true;
  }});

  const rows = filtered.map(it => {{
    const done = state.lcDone.has(it.id);
    const codeOpen = state.lcShowAllCode || state.lcOpenCode.has(it.id);
    const mainRow = `<tr class="${{done ? 'row-done' : ''}}">
      <td style="width:36px;text-align:center;"><input type="checkbox" ${{done ? 'checked' : ''}} onchange="toggleLc(${{it.id}}, this.checked)" style="accent-color:var(--ok,#16a34a);cursor:pointer;" /></td>
      <td style="width:54px;font-variant-numeric:tabular-nums;"><strong>#${{it.id}}</strong></td>
      <td><strong>${{escHtml(it.title)}}</strong><div style="font-size:11.5px;color:var(--muted,#64748b);">${{escHtml(it.topic)}}</div></td>
      <td style="width:72px;"><span class="tag badge-${{it.diff}}">${{it.diff}}</span></td>
      <td>${{it.tipHtml}}</td>
      <td style="width:70px;text-align:center;"><button type="button" class="btn btn-sm ${{codeOpen ? 'btn-primary' : ''}}" onclick="toggleLcCode(${{it.id}})">${{codeOpen ? '收起' : '代码'}}</button></td>
    </tr>`;
    const codeRow = codeOpen ? `<tr class="lc-code-row"><td colspan="6">
      <div class="code-wrap" style="margin:0;">
        <div class="code-bar"><span class="code-lang">java · #${{it.id}} ${{escHtml(it.title)}}（JDK 17 实测通过）</span><button type="button" class="copy-btn" onclick="copyCode(this)">复制</button></div>
        <pre><code>${{escHtml(it.code)}}</code></pre>
      </div>
    </td></tr>` : '';
    return mainRow + codeRow;
  }}).join('');

  return `
    <section class="hero">
      <h1>附录二 &amp; 九：150 道高频 LeetCode（打卡表 + JDK 17 参考代码）</h1>
      <p class="hero-sub">已刷 <strong>${{state.lcDone.size}} / ${{LC_ITEMS.length}}</strong>（${{pct}}%）。建议先自己想 10 分钟并手敲，卡住再点右侧 <strong>「代码」</strong> 展开 Java 参考实现！</p>
      <div class="progress-track" style="width:100%;height:8px;"><div class="progress-fill" style="width:${{pct}}%;"></div></div>
    </section>
    <section class="lesson-card">
      <div class="toolbar">
        <input id="lcSearch" class="search-input" style="max-width:220px;" type="search" value="${{escHtml(state.lcQuery)}}" placeholder="搜题号 / 题名 / 思路…" />
        <select id="lcTopicSel" class="select-input">${{topicOpts}}</select>
        ${{['全部','Easy','Medium','Hard','未刷'].map(d => `<button type="button" class="chip ${{state.lcDiff===d?'active':''}}" onclick="setLcDiff('${{d}}')">${{d}}</button>`).join('')}}
        <button type="button" class="btn btn-sm" onclick="toggleAllLcCode()">${{state.lcShowAllCode ? '收起全部代码' : '展开全部代码'}}</button>
        <span style="margin-left:auto;font-size:12px;color:var(--muted,#64748b);">当前 ${{filtered.length}} 题</span>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>完成</th><th>题号</th><th>题目 / 专题</th><th>难度</th><th>一句话核心思路</th><th>Java</th></tr></thead>
          <tbody>${{rows || '<tr><td colspan="6" style="text-align:center;padding:20px;">没有匹配题目</td></tr>'}}</tbody>
        </table>
      </div>
    </section>
  `;
}}

function renderInterview() {{
  const pct = Math.round((state.iqDone.size / IQ_ITEMS.length) * 100);
  const modOpts = ['全部', ...IQ_MODULES].map(m => `<option value="${{escHtml(m)}}" ${{state.iqModule === m ? 'selected' : ''}}>${{escHtml(m)}}</option>`).join('');
  const filtered = IQ_ITEMS.filter(q => {{
    if (state.iqModule !== '全部' && q.module !== state.iqModule) return false;
    if (state.iqUnmastered && state.iqDone.has(q.id)) return false;
    if (state.iqQuery) {{
      const s = state.iqQuery.toLowerCase();
      return q.search.includes(s) || (`q${{q.id}}`).includes(s);
    }}
    return true;
  }});

  const cards = filtered.map(q => {{
    const mastered = state.iqDone.has(q.id);
    const show = state.iqShowAll || state.iqRevealed.has(q.id);
    return `
      <div class="qa-card ${{mastered ? 'mastered' : ''}}" id="iq-${{q.id}}">
        <div class="qa-top" onclick="toggleIqReveal(${{q.id}})">
          <input type="checkbox" ${{mastered ? 'checked' : ''}} title="标记已掌握" onclick="event.stopPropagation();toggleIqDone(${{q.id}}, this.checked)" style="margin-top:4px;accent-color:var(--ok,#16a34a);cursor:pointer;" />
          <div style="flex:1;min-width:0;">
            <div class="qa-q">Q${{q.id}}. ${{q.qHtml}}</div>
            <div class="qa-meta">${{escHtml(q.module)}} · 点击题目${{show ? '收起' : '展开'}}参考答案</div>
          </div>
        </div>
        <div class="qa-ans ${{show ? '' : 'hidden'}}"><strong>参考答案：</strong>${{q.aHtml}}</div>
      </div>
    `;
  }}).join('');

  return `
    <section class="hero">
      <h1>附录三：面试高频 100 题自测题库（遮住答案背题模式）</h1>
      <p class="hero-sub">已掌握 <strong>${{state.iqDone.size}} / ${{IQ_ITEMS.length}}</strong>（${{pct}}%）。默认遮住答案，先开口答一遍再点开核对！</p>
      <div class="progress-track" style="width:100%;height:8px;"><div class="progress-fill" style="width:${{pct}}%;"></div></div>
    </section>
    <section class="lesson-card">
      <div class="toolbar">
        <input id="iqSearch" class="search-input" style="max-width:210px;" type="search" value="${{escHtml(state.iqQuery)}}" placeholder="搜关键字，如 Binder…" />
        <select id="iqModSel" class="select-input">${{modOpts}}</select>
        <button type="button" class="chip ${{state.iqUnmastered?'active':''}}" onclick="toggleIqUnmastered()">只看未掌握</button>
        <button type="button" class="btn" onclick="toggleIqAll()">${{state.iqShowAll ? '全部遮住答案' : '全部展开答案'}}</button>
        <button type="button" class="btn btn-primary" onclick="randomIq()">随机抽 1 题</button>
      </div>
      <div>${{cards || '<div class="empty-tip">没有匹配题目～</div>'}}</div>
    </section>
  `;
}}

function renderPlan() {{
  const plan = PLANS[state.planIdx] || PLANS[0];
  const doneCnt = plan.rows.filter(r => state.planDone.has(r.key)).length;
  const pct = plan.rows.length ? Math.round((doneCnt / plan.rows.length) * 100) : 0;
  const tabs = PLANS.map((p, i) => `<button type="button" class="btn ${{i === state.planIdx ? 'btn-primary' : ''}}" onclick="selectPlan(${{i}})">${{p.title.split('（')[0]}}</button>`).join('');
  const rows = plan.rows.map(r => {{
    const done = state.planDone.has(r.key);
    return `<tr class="${{done ? 'row-done' : ''}}">
      <td style="width:40px;text-align:center;"><input type="checkbox" ${{done ? 'checked' : ''}} onchange="togglePlan('${{r.key}}', this.checked)" style="accent-color:var(--ok,#16a34a);cursor:pointer;" /></td>
      <td style="white-space:nowrap;"><strong>${{escHtml(r.week)}}</strong></td>
      <td>${{r.lessons}}</td>
      <td>${{r.algo}}</td>
      <td>${{r.output}}</td>
    </tr>`;
  }}).join('');

  return `
    <section class="hero">
      <h1>附录四：可执行周学习计划表</h1>
      <p class="hero-sub">${{escHtml(plan.title)}} · 本计划完成 <strong>${{doneCnt}} / ${{plan.rows.length}}</strong>（${{pct}}%）。</p>
      <div class="hero-actions">${{tabs}}</div>
    </section>
    <section class="lesson-card">
      <div class="table-wrap">
        <table>
          <thead><tr><th>打卡</th><th>周次</th><th>课程内容</th><th>算法节奏</th><th>硬核产出 / 验收</th></tr></thead>
          <tbody>${{rows}}</tbody>
        </table>
      </div>
    </section>
  `;
}}

function renderSimpleDoc(kicker, title, sub, bodyHtml) {{
  return `
    <section class="hero">
      <div class="lesson-kicker">${{kicker}}</div>
      <h1>${{title}}</h1>
      <p class="hero-sub">${{sub}}</p>
    </section>
    <section class="lesson-card">
      <div class="lesson-body">${{bodyHtml}}</div>
    </section>
  `;
}}

function basicCardHtml(b, showNav, showNotes) {{
  const isDone = state.basicsDone.has(b.num);
  const tagsHtml = b.tags.map(t => `<span class="tag">${{t}}</span>`).join('');
  const noteKey = 'B' + b.num;
  const noteVal = state.notes[noteKey] || '';
  const prevBtn = b.num > 1
    ? `<button type="button" class="btn" onclick="openBasic(${{b.num - 1}})">← 第 B${{b.num - 1}} 课</button>`
    : `<button type="button" class="btn" onclick="setView('home')">← 回总览</button>`;
  const nextBtn = b.num < BASICS.length
    ? `<button type="button" class="btn btn-primary" onclick="openBasic(${{b.num + 1}})">第 B${{b.num + 1}} 课 →</button>`
    : `<button type="button" class="btn btn-primary" onclick="openLesson(1)">🎓 进入 Framework 第 1 课 →</button>`;
  const notesHtml = '';
  return `
    <article class="lesson-card" id="basic-${{b.num}}">
      <div class="lesson-kicker">阶段零：Android 应用开发零基础必修（前置第 B1～B20 课）</div>
      <h2 class="lesson-title">第 B${{b.num}} 课：${{escHtml(b.title)}}</h2>
      <div class="tag-row">
        ${{tagsHtml}}
        <span style="flex:1"></span>
        <button type="button" class="btn ${{isDone ? 'btn-done' : ''}}" onclick="toggleBasicDone(${{b.num}})">
          ${{isDone ? '✓ 已学完' : '○ 标记学完'}}
        </button>
      </div>
      <div class="lesson-body">${{b.html}}</div>
      ${{notesHtml}}
      ${{showNav ? `<div class="lesson-foot">${{prevBtn}}${{nextBtn}}</div>` : ''}}
    </article>
  `;
}}

function renderFullBook() {{
  let h = `<section class="hero"><h1>Android 基础 + Framework 大满贯完全体全书连读</h1><p class="hero-sub">包含阶段零 Android 基础 20 课（B1～B20）+ Framework 70 课 + 附录一至十二（2026 最新版）。</p><div class="hero-actions"><button type="button" class="btn" onclick="setView('basics')">切回基础精读</button><button type="button" class="btn" onclick="setView('lesson')">切回 Framework 精读</button></div></section>`;
  h += `<div class="stage-banner">阶段零：Android 应用开发零基础必修（第 B1～B20 课）</div>`;
  BASICS.forEach(b => {{ h += basicCardHtml(b, false, false); }});
  STAGES.forEach(s => {{
    h += `<div class="stage-banner">${{s.title}}</div>`;
    if (s.noteHtml) h += `<div class="stage-note">${{s.noteHtml}}</div>`;
    s.lessonNums.forEach(n => {{ h += lessonCardHtml(lessonMap.get(n), false, false); }});
  }});
  h += `<div class="stage-banner">附录一：5 大核心主干源码逐行走读</div>`;
  WALKTHROUGHS.forEach(w => {{ h += `<article class="lesson-card"><h2 class="lesson-title">走读 ${{w.id}}：${{escHtml(w.title)}}</h2><div class="lesson-body">${{w.html}}</div></article>`; }});
  h += `<div class="stage-banner">附录二：150 道高频 LeetCode 算法完整表</div><section class="lesson-card"><div class="table-wrap"><table><thead><tr><th>题号</th><th>题目</th><th>专题</th><th>难度</th><th>思路</th></tr></thead><tbody>${{LC_ITEMS.map(x=>`<tr><td>#${{x.id}}</td><td>${{escHtml(x.title)}}</td><td>${{escHtml(x.topic)}}</td><td>${{x.diff}}</td><td>${{x.tipHtml}}</td></tr>`).join('')}}</tbody></table></div></section>`;
  h += `<div class="stage-banner">附录三：面试高频 100 题自测题库</div><section class="lesson-card">${{IQ_ITEMS.map(q=>`<div class="qa-card"><div class="qa-q">Q${{q.id}}. ${{q.qHtml}}</div><div class="qa-ans"><strong>A：</strong>${{q.aHtml}}</div></div>`).join('')}}</section>`;
  h += `<div class="stage-banner">附录五：40 个核心黑话速查字典</div><section class="lesson-card"><div class="table-wrap"><table><thead><tr><th>名词</th><th>大白话解释</th><th>课程</th></tr></thead><tbody>${{GLOSSARY.map(g=>`<tr><td><strong>${{escHtml(g.term)}}</strong></td><td>${{escHtml(g.desc)}}</td><td>${{escHtml(g.ref)}}</td></tr>`).join('')}}</tbody></table></div></section>`;
  h += `<div class="stage-banner">附录六：Windows &amp; macOS &amp; Linux 三平台实战环境与命令对照手册</div><section class="lesson-card"><div class="lesson-body">${{WINMAC_HTML}}</div></section>`;
  h += `<div class="stage-banner">附录七：拿来就能跑的实战 Demo 代码包</div><section class="lesson-card"><div class="lesson-body">${{DEMOS_HTML}}</div></section>`;
  h += `<div class="stage-banner">附录八：可直接填空的 1 页纸简历模板</div><section class="lesson-card"><div class="lesson-body">${{RESUME_HTML}}</div></section>`;
  h += `<div class="stage-banner">附录九：150 道高频 LeetCode Java 参考代码汇总（点击展开）</div><section class="lesson-card">${{LC_ITEMS.map(x=>`<details class="lc-det"><summary>#${{x.id}} ${{escHtml(x.title)}}（${{x.diff}} · ${{escHtml(x.topic)}}）</summary><div class="code-wrap"><div class="code-bar"><span class="code-lang">java</span><button type="button" class="copy-btn" onclick="copyCode(this)">复制</button></div><pre><code>${{escHtml(x.code)}}</code></pre></div></details>`).join('')}}</section>`;
  h += `<div class="stage-banner">附录十：芯片厂私有工具与细分模块速查手册</div><section class="lesson-card"><div class="lesson-body">${{VENDOR_HTML}}</div></section>`;
  h += `<div class="stage-banner">附录十一：开口模拟面试脚本、AOSP 版本差异表与 OJ 边界坑点清单</div><section class="lesson-card"><div class="lesson-body">${{MOCK_HTML}}</div></section>`;
  h += `<div class="stage-banner">附录十二：AOSP 构建与启动脚本三件套（Android.mk / Android.bp / init.rc）</div><section class="lesson-card"><div class="lesson-body">${{BUILD_MD_HTML}}</div></section>`;
  return h;
}}

function renderContent() {{
  const el = document.getElementById('content');
  updateSubnav();
  if (state.view === 'home') el.innerHTML = renderHome();
  else if (state.view === 'basics') {{
    const b = basicMap.get(state.basicNum) || BASICS[0];
    el.innerHTML = basicCardHtml(b, true, true);
    const ta = el.querySelector('.notes-area');
    if (ta) {{
      ta.addEventListener('input', () => {{
        const key = ta.dataset.noteKey;
        state.notes[key] = ta.value;
        saveAll();
        const st = document.getElementById('noteStatus-' + key);
        if (st) st.textContent = ta.value.trim() ? '已自动保存 ✓' : '随手记，自动存本地';
        renderToc();
      }});
    }}
  }} else if (state.view === 'lesson') {{
    const l = lessonMap.get(state.currentNum) || LESSONS[0];
    el.innerHTML = lessonCardHtml(l, true, true);
    const ta = el.querySelector('.notes-area');
    if (ta) {{
      ta.addEventListener('input', () => {{
        const num = ta.dataset.noteNum;
        state.notes[num] = ta.value;
        saveAll();
        const st = document.getElementById('noteStatus-' + num);
        if (st) st.textContent = ta.value.trim() ? '已自动保存 ✓' : '随手记，自动存本地';
        renderToc();
      }});
    }}
  }} else if (state.view === 'walkthrough') el.innerHTML = renderWalkthrough();
  else if (state.view === 'leetcode') {{
    el.innerHTML = renderLeetCode();
    document.getElementById('lcSearch').addEventListener('input', e => {{ state.lcQuery = e.target.value; renderContentPreserveFocus('lcSearch'); }});
    document.getElementById('lcTopicSel').addEventListener('change', e => {{ state.lcTopic = e.target.value; renderContent(); }});
  }} else if (state.view === 'interview') {{
    el.innerHTML = renderInterview();
    document.getElementById('iqSearch').addEventListener('input', e => {{ state.iqQuery = e.target.value; renderContentPreserveFocus('iqSearch'); }});
    document.getElementById('iqModSel').addEventListener('change', e => {{ state.iqModule = e.target.value; renderContent(); }});
  }} else if (state.view === 'plan') el.innerHTML = renderPlan();
  else if (state.view === 'winmac') el.innerHTML = renderSimpleDoc('附录六', 'Windows & macOS & Linux 三平台实战环境与命令对照手册', '覆盖 Windows（PowerShell / WSL2）、macOS（Apple Silicon / Intel zsh）与 Linux（Ubuntu apt / udev / 原生整编 AOSP）的完整安装与命令对照。', WINMAC_HTML);
  else if (state.view === 'demos') el.innerHTML = renderSimpleDoc('附录七', '拿来就能跑的实战 Demo 代码包', '第 46 课 BugLab（3 个经典故障复现）+ 第 64 课 PerfOverlayService（完整 AOSP 系统服务、SELinux 与 atest 模板）。', DEMOS_HTML);
  else if (state.view === 'resume') el.innerHTML = renderSimpleDoc('附录八', '可直接填空的 1 页纸简历模板', '校招应届版 + App 转 Framework 社招版，全部按 STAR + 量化数据设计，直接复制修改即可投递！', RESUME_HTML);
  else if (state.view === 'vendor') el.innerHTML = renderSimpleDoc('附录十', '芯片厂私有工具与细分模块速查手册', '高通 QXDM / QPST、联发科 MobileLog / GAT、展锐 ylog，以及 NFC / Biometric (TEE) / Widevine DRM / SOME/IP / DoIP。', VENDOR_HTML);
  else if (state.view === 'buildscripts') el.innerHTML = renderSimpleDoc('附录十二', 'AOSP 构建与启动脚本三件套：Android.mk / Android.bp / init.rc', '老构建系统 Android.mk、新构建系统 Android.bp（Soong）、开机启动脚本 init.rc，以及新服务必配的 .te 与 file_contexts，含 15 条现场坑。', BUILD_MD_HTML);
  else if (state.view === 'mock') el.innerHTML = renderSimpleDoc('附录十一', '开口模拟面试脚本、AOSP 版本差异与 OJ 边界清单', '3 套 5 层连环追问口述对话 + Android 8→17 QPR2（2026-12 最新）演进对照表 + 150 题实测验证说明与 8 大边界坑点。', MOCK_HTML);
  else if (state.view === 'master') el.innerHTML = renderSimpleDoc('附录十三', '老师傅压箱底：实战绝招与随身工具箱', '5 个上机就能用的排障绝招 + 随身工具箱清单 + 3 个「一招验真」+ 6 条真实翻车复盘，全部 AOSP / SystemServer / SELinux 现场动作。', MASTER_HTML);
  else el.innerHTML = renderFullBook();
}}

function renderContentPreserveFocus(inputId) {{
  const inp = document.getElementById(inputId);
  const pos = inp ? inp.selectionStart : 0;
  renderContent();
  const next = document.getElementById(inputId);
  if (next) {{ next.focus(); try {{ next.setSelectionRange(pos, pos); }} catch {{}} }}
}}

function setView(v) {{
  state.view = v;
  closeDrawer();
  renderToc();
  renderContent();
  window.scrollTo({{ top: 0, behavior: 'instant' }});
}}

function openBasic(num) {{
  const b = basicMap.get(num);
  if (!b) return;
  state.view = 'basics';
  state.basicNum = num;
  state.openStages.add('stage-0');
  closeDrawer();
  renderToc();
  renderContent();
  window.scrollTo({{ top: 0, behavior: 'instant' }});
}}

function toggleBasicDone(num) {{
  if (state.basicsDone.has(num)) state.basicsDone.delete(num);
  else state.basicsDone.add(num);
  saveAll();
  renderToc();
  renderContent();
}}

function openLesson(num) {{
  const l = lessonMap.get(num);
  if (!l) return;
  state.view = 'lesson';
  state.currentNum = num;
  state.openStages.add(l.stageId);
  try {{ localStorage.setItem(KEYS.last, String(num)); }} catch {{}}
  closeDrawer();
  renderToc();
  renderContent();
  window.scrollTo({{ top: 0, behavior: 'instant' }});
}}

function toggleLessonDone(num) {{
  if (state.done.has(num)) state.done.delete(num);
  else state.done.add(num);
  saveAll();
  renderToc();
  renderContent();
}}

function selectWt(id) {{ state.wtId = id; renderContent(); window.scrollTo({{ top: 0, behavior: 'instant' }}); }}
function selectPlan(i) {{ state.planIdx = i; renderContent(); }}
function toggleLc(id, checked) {{ checked ? state.lcDone.add(id) : state.lcDone.delete(id); saveAll(); renderContent(); }}
function setLcDiff(d) {{ state.lcDiff = d; renderContent(); }}
function toggleLcCode(id) {{ state.lcOpenCode.has(id) ? state.lcOpenCode.delete(id) : state.lcOpenCode.add(id); renderContent(); }}
function toggleAllLcCode() {{ state.lcShowAllCode = !state.lcShowAllCode; if (!state.lcShowAllCode) state.lcOpenCode.clear(); renderContent(); }}
function toggleIqReveal(id) {{ state.iqRevealed.has(id) ? state.iqRevealed.delete(id) : state.iqRevealed.add(id); renderContent(); }}
function toggleIqDone(id, checked) {{ checked ? state.iqDone.add(id) : state.iqDone.delete(id); saveAll(); renderContent(); }}
function toggleIqUnmastered() {{ state.iqUnmastered = !state.iqUnmastered; renderContent(); }}
function toggleIqAll() {{ state.iqShowAll = !state.iqShowAll; renderContent(); }}
function randomIq() {{
  const pool = IQ_ITEMS.filter(q => !state.iqDone.has(q.id));
  const pick = (pool.length ? pool : IQ_ITEMS)[Math.floor(Math.random() * (pool.length ? pool.length : IQ_ITEMS.length))];
  state.iqModule = '全部'; state.iqQuery = ''; state.iqUnmastered = false; state.iqShowAll = false;
  state.iqRevealed.delete(pick.id);
  renderContent();
  setTimeout(() => {{
    const el = document.getElementById('iq-' + pick.id);
    if (el) {{ el.scrollIntoView({{ behavior: 'smooth', block: 'center' }}); el.style.outline = '2px solid var(--accent, #2563eb)'; setTimeout(() => el.style.outline = '', 1600); }}
  }}, 60);
}}
function togglePlan(key, checked) {{ checked ? state.planDone.add(key) : state.planDone.delete(key); saveAll(); renderContent(); }}

function copyCode(btn) {{
  const code = btn.closest('.code-wrap').querySelector('pre code').innerText;
  const done = () => {{ const old = btn.textContent; btn.textContent = '已复制'; setTimeout(() => btn.textContent = old, 1400); }};
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(code).then(done).catch(() => fallbackCopy(code, done));
  else fallbackCopy(code, done);
}}
function fallbackCopy(text, cb) {{
  const ta = document.createElement('textarea'); ta.value = text; document.body.appendChild(ta); ta.select();
  try {{ document.execCommand('copy'); cb(); }} catch {{}}
  document.body.removeChild(ta);
}}

function renderGlossary(q) {{
  const list = document.getElementById('glossList');
  const query = (q || '').trim().toLowerCase();
  const rows = GLOSSARY.filter(g => !query || g.term.toLowerCase().includes(query) || g.desc.toLowerCase().includes(query) || g.ref.toLowerCase().includes(query));
  list.innerHTML = rows.length ? rows.map(g => `
    <div class="gloss-item">
      <div class="gloss-top">
        <span class="gloss-term">${{escHtml(g.term)}}</span>
        ${{g.lessonNum ? `<button type="button" class="btn btn-sm" onclick="closeGlossary();openLesson(${{g.lessonNum}})">${{escHtml(g.ref)}}</button>` : `<span style="font-size:12px;">${{escHtml(g.ref)}}</span>`}}
      </div>
      <div class="gloss-desc">${{escHtml(g.desc)}}</div>
    </div>`).join('') : '<div class="empty-tip">没搜到这个词～</div>';
}}
function openGlossary() {{ document.getElementById('glossModal').classList.add('open'); renderGlossary(document.getElementById('glossSearch').value); }}
function closeGlossary() {{ document.getElementById('glossModal').classList.remove('open'); }}

function buildBackupObj() {{
  return {{
    version: 4,
    exportedAt: new Date().toISOString(),
    currentNum: state.currentNum,
    basicsDone: [...state.basicsDone].sort((a,b)=>a-b),
    done: [...state.done].sort((a,b)=>a-b),
    notes: state.notes,
    lcDone: [...state.lcDone].sort((a,b)=>a-b),
    iqDone: [...state.iqDone].sort((a,b)=>a-b),
    planDone: [...state.planDone]
  }};
}}
function openSync() {{
  const noteCnt = Object.values(state.notes).filter(v => (v || '').trim()).length;
  document.getElementById('syncSummary').innerHTML = `<strong>当前本地记录：</strong>基础 <strong>${{state.basicsDone.size}}/${{BASICS.length}}</strong> · Framework <strong>${{state.done.size}}/${{LESSONS.length}}</strong> · 笔记 <strong>${{noteCnt}}</strong> 课 · 算法 <strong>${{state.lcDone.size}}/${{LC_ITEMS.length}}</strong> · 面试题 <strong>${{state.iqDone.size}}/${{IQ_ITEMS.length}}</strong> · 周计划 <strong>${{state.planDone.size}}</strong> 项`;
  document.getElementById('syncModal').classList.add('open');
}}
function closeSync() {{ document.getElementById('syncModal').classList.remove('open'); }}

function applyImport(rawText) {{
  try {{
    const data = JSON.parse(rawText);
    if (!data || typeof data !== 'object') throw new Error('格式无效');
    if (Array.isArray(data.basicsDone)) state.basicsDone = new Set([...state.basicsDone, ...data.basicsDone.filter(n => n >= 1 && n <= BASICS.length)]);
    if (Array.isArray(data.done)) state.done = new Set([...state.done, ...data.done.filter(n => n >= 1 && n <= LESSONS.length)]);
    if (Array.isArray(data.lcDone)) state.lcDone = new Set([...state.lcDone, ...data.lcDone]);
    if (Array.isArray(data.iqDone)) state.iqDone = new Set([...state.iqDone, ...data.iqDone]);
    if (Array.isArray(data.planDone)) state.planDone = new Set([...state.planDone, ...data.planDone]);
    if (data.notes && typeof data.notes === 'object') {{
      Object.entries(data.notes).forEach(([k, v]) => {{
        if (typeof v === 'string' && v.trim()) state.notes[k] = v;
      }});
    }}
    if (data.currentNum >= 1 && data.currentNum <= LESSONS.length) {{
      state.currentNum = data.currentNum;
      try {{ localStorage.setItem(KEYS.last, String(data.currentNum)); }} catch {{}}
    }}
    saveAll();
    renderToc();
    renderContent();
    openSync();
    toast('进度与笔记已合并导入 ✓');
  }} catch (err) {{
    toast('导入失败：JSON 格式不正确');
  }}
}}

function openDrawer() {{ document.getElementById('sidebar').classList.add('open'); document.getElementById('overlayMask').classList.add('open'); }}
function closeDrawer() {{ document.getElementById('sidebar').classList.remove('open'); document.getElementById('overlayMask').classList.remove('open'); }}

document.getElementById('homeBtn').addEventListener('click', () => setView('home'));
document.getElementById('menuBtn').addEventListener('click', openDrawer);
document.getElementById('overlayMask').addEventListener('click', closeDrawer);
document.getElementById('themeBtn').addEventListener('click', toggleTheme);
document.getElementById('syncBtn').addEventListener('click', openSync);
document.getElementById('syncClose').addEventListener('click', closeSync);
document.getElementById('syncModal').addEventListener('click', e => {{ if (e.target.id === 'syncModal') closeSync(); }});
document.getElementById('glossTab').addEventListener('click', openGlossary);
document.getElementById('glossClose').addEventListener('click', closeGlossary);
document.getElementById('glossModal').addEventListener('click', e => {{ if (e.target.id === 'glossModal') closeGlossary(); }});
document.getElementById('glossSearch').addEventListener('input', e => renderGlossary(e.target.value));

document.getElementById('exportFileBtn').addEventListener('click', () => {{
  const blob = new Blob([JSON.stringify(buildBackupObj(), null, 2)], {{ type: 'application/json' }});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'android_framework_progress.json';
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  toast('已导出 android_framework_progress.json');
}});
document.getElementById('copyJsonBtn').addEventListener('click', () => {{
  const txt = JSON.stringify(buildBackupObj());
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt).then(() => toast('已复制 JSON，发到另一台设备即可导入'));
  else fallbackCopy(txt, () => toast('已复制 JSON'));
}});
document.getElementById('importFileInput').addEventListener('change', e => {{
  const f = e.target.files[0];
  if (!f) return;
  const reader = new FileReader();
  reader.onload = () => applyImport(String(reader.result));
  reader.readAsText(f);
  e.target.value = '';
}});
document.getElementById('importTextBtn').addEventListener('click', () => {{
  const val = document.getElementById('jsonBox').value.trim();
  if (!val) return toast('请先粘贴 JSON 内容');
  applyImport(val);
}});
document.getElementById('resetAllBtn').addEventListener('click', () => {{
  if (!confirm('确定要清空所有打卡进度、算法记录、面试题掌握和个人笔记吗？（建议先导出 JSON 备份）')) return;
  state.basicsDone.clear(); state.done.clear(); state.notes = {{}}; state.lcDone.clear(); state.iqDone.clear(); state.planDone.clear();
  saveAll(); renderToc(); renderContent(); openSync(); toast('已清空全部本地记录');
}});

document.getElementById('subnav').addEventListener('click', e => {{
  const t = e.target.closest('.nav-tab[data-view]');
  if (t) setView(t.dataset.view);
}});
document.getElementById('printBtn').addEventListener('click', () => {{
  const prev = state.view;
  if (prev !== 'all') {{ state.view = 'all'; renderContent(); }}
  setTimeout(() => {{ window.print(); if (prev !== 'all') {{ state.view = prev; renderContent(); }} }}, 150);
}});
document.getElementById('searchInput').addEventListener('input', e => {{ state.query = e.target.value.trim(); renderToc(); }});
document.getElementById('filterRow').addEventListener('click', e => {{
  if (!e.target.matches('.chip')) return;
  document.querySelectorAll('#filterRow .chip').forEach(c => c.classList.remove('active'));
  e.target.classList.add('active');
  state.filter = e.target.dataset.filter;
  renderToc();
}});
document.addEventListener('keydown', e => {{
  if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA' || e.target.tagName === 'SELECT') {{
    if (e.key === 'Escape') e.target.blur();
    return;
  }}
  if (e.key === '/') {{ e.preventDefault(); document.getElementById('searchInput').focus(); openDrawer(); }}
  else if (e.key === 'Escape') {{ closeGlossary(); closeSync(); closeDrawer(); }}
  else if (state.view === 'basics') {{
    if (e.key === 'ArrowRight') {{
      if (state.basicNum < BASICS.length) openBasic(state.basicNum + 1);
      else openLesson(1);
    }}
    if (e.key === 'ArrowLeft' && state.basicNum > 1) openBasic(state.basicNum - 1);
  }} else if (state.view === 'lesson') {{
    if (e.key === 'ArrowRight' && state.currentNum < LESSONS.length) openLesson(state.currentNum + 1);
    if (e.key === 'ArrowLeft' && state.currentNum > 1) openLesson(state.currentNum - 1);
  }}
}});

initTheme();
updateProgress();
renderToc();
renderContent();
</script>
</body>
</html>
"""

    # --- 统一注入：离线代码高亮脚本（与其余原生课一致的 ZTJH_HL 块）---
    hl_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_hl_block.txt")
    if os.path.exists(hl_path):
        with open(hl_path, encoding="utf-8") as hf:
            hl_block = hf.read().strip()
        if hl_block and "window.__ZTJH_HL__" not in html_doc:
            html_doc = html_doc.replace("</body>", "\n" + hl_block + "\n</body>", 1)

    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(html_doc)

    print(f"HTML V5 BUILD SUCCESS -> {os.path.getsize(HTML_PATH):,} bytes")
    print(f"  Basics={len(basics)} Stages={len(stages)} Lessons={len(lessons)} Walkthroughs={len(walkthroughs)} LC={len(lc_items)} IQ={len(iq_items)} Plans={len(plan_sections)} Glossary={len(glossary)}")
    print(f"  WinMac={len(winmac_html):,}c Demos={len(demos_html):,}c Resume={len(resume_html):,}c Vendor={len(vendor_html):,}c Mock={len(mock_html):,}c")


if __name__ == "__main__":
    build()
