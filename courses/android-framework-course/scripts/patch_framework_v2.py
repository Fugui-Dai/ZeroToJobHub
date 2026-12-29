#!/usr/bin/env python3
"""Idempotently deepen the Android Framework course without rebuilding its shell."""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
COURSE_DIR = SCRIPT_DIR.parent
HUB_DIR = COURSE_DIR.parents[1]
SOURCE_JSON = SCRIPT_DIR / "part_stage12_deep.json"
HTML_PATH = COURSE_DIR / "android_framework_course.html"
MD_PATH = COURSE_DIR / "android_framework_complete_course.md"

HTML_DEEPEN_START = "<!-- FV2_DEEPEN_START -->"
HTML_DEEPEN_END = "<!-- FV2_DEEPEN_END -->"
MD_DEEPEN_START = "<!-- FV2_DEEPEN_START:{num} -->"
MD_DEEPEN_END = "<!-- FV2_DEEPEN_END:{num} -->"
MD_STAGE_START = "<!-- FV2_STAGE12_START -->"
MD_STAGE_END = "<!-- FV2_STAGE12_END -->"
CSS_START = "/* FV2_NAV_START */"
CSS_END = "/* FV2_NAV_END */"
JS_START = "/* FV2_TOC_START */"
JS_END = "/* FV2_TOC_END */"

REQUIRED_KEYS = [
    "af_course_done_v1",
    "af_course_basics_v1",
    "af_course_notes_v2",
    "af_course_lc_v2",
    "af_course_iq_v2",
    "af_course_plan_v2",
    "af_course_last_v1",
    "af_course_theme_v1",
]

REQUIRED_INJECTIONS = [
    "../../assets/course-runtime/unified-theme.css",
    "../../assets/course-runtime/illus.css",
    "../../assets/course-runtime/illus.js",
    "ZTJH_MASTER_END_START",
    "ZTJH_MASTER_END_END",
    "../../assets/course-runtime/lesson_order_badges.js",
    "ZTJH_META_PANEL_START",
    "ZTJH_META_PANEL_END",
]


def fail(message: str) -> None:
    print(f"[FAIL] {message}", file=sys.stderr)
    raise SystemExit(1)


def inline_html(text: str) -> str:
    escaped = html.escape(text, quote=True)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)


def blocks_to_html(blocks: list[dict]) -> str:
    out: list[str] = []
    for block in blocks:
        kind = block["type"]
        if kind == "h4":
            out.append(f"<h4>{inline_html(block['text'])}</h4>")
        elif kind == "p":
            out.append(f"<p>{inline_html(block['text'])}</p>")
        elif kind in {"ul", "ol"}:
            items = "".join(f"<li>{inline_html(item)}</li>" for item in block["items"])
            out.append(f"<{kind}>{items}</{kind}>")
        elif kind == "code":
            lang = html.escape(block.get("lang", "text"), quote=True)
            code_text = "\n".join(block["lines"])
            escaped_code = html.escape(code_text, quote=False)
            out.append(
                "<div class=\"code-wrap\"><div class=\"code-bar\">"
                f"<span class=\"code-lang\">{lang}</span>"
                "<button type=\"button\" class=\"copy-btn\" onclick=\"copyCode(this)\">复制</button>"
                f"</div><pre><code>{escaped_code}</code></pre></div>"
            )
        elif kind == "table":
            head = "".join(f"<th>{inline_html(cell)}</th>" for cell in block["head"])
            rows = "".join(
                "<tr>" + "".join(f"<td>{inline_html(cell)}</td>" for cell in row) + "</tr>"
                for row in block["rows"]
            )
            out.append(
                "<div class=\"table-wrap\"><table>"
                f"<thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>"
            )
        elif kind == "callout":
            tone = "warning" if block.get("tone") == "warning" else "tip"
            out.append(
                f"<div class=\"callout callout-{tone}\"><p>"
                f"{inline_html(block['text'])}</p></div>"
            )
        else:
            fail(f"unsupported source block type: {kind}")
    return "\n".join(out)


def md_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def blocks_to_md(blocks: list[dict]) -> str:
    out: list[str] = []
    for block in blocks:
        kind = block["type"]
        if kind == "h4":
            out.append(f"#### {block['text']}")
        elif kind == "p":
            out.append(block["text"])
        elif kind == "ul":
            out.append("\n".join(f"- {item}" for item in block["items"]))
        elif kind == "ol":
            out.append("\n".join(f"{index}. {item}" for index, item in enumerate(block["items"], 1)))
        elif kind == "code":
            lang = block.get("lang", "text")
            out.append(f"```{lang}\n" + "\n".join(block["lines"]) + "\n```")
        elif kind == "table":
            header = "| " + " | ".join(md_cell(cell) for cell in block["head"]) + " |"
            separator = "| " + " | ".join("---" for _ in block["head"]) + " |"
            rows = [
                "| " + " | ".join(md_cell(cell) for cell in row) + " |"
                for row in block["rows"]
            ]
            out.append("\n".join([header, separator, *rows]))
        elif kind == "callout":
            marker = "[!WARNING]" if block.get("tone") == "warning" else "[!TIP]"
            out.append(f"> {marker}\n> {block['text']}")
        else:
            fail(f"unsupported source block type: {kind}")
    return "\n\n".join(out)


def plain_text_from_html(value: str) -> str:
    value = re.sub(r"<script\b.*?</script>|<style\b.*?</style>", " ", value, flags=re.I | re.S)
    value = re.sub(r"<[^>]+>", " ", value)
    return re.sub(r"\s+", " ", html.unescape(value)).strip()


def lesson_search(lesson: dict) -> str:
    title = lesson["title"]
    tags = " ".join(lesson.get("tags", []))
    body = plain_text_from_html(lesson.get("html", ""))
    return f"{title} {tags} {body}".lower()


def read_js_constant(document: str, name: str):
    match = re.search(rf"^const {re.escape(name)}\s*=\s*(.*?);\s*$", document, re.M | re.S)
    if not match:
        fail(f"cannot locate JS constant {name}")
    try:
        return json.loads(match.group(1))
    except json.JSONDecodeError as exc:
        fail(f"cannot parse JS constant {name}: {exc}")


def replace_js_constant(document: str, name: str, value) -> str:
    pattern = re.compile(rf"^const {re.escape(name)}\s*=\s*.*?;\s*$", re.M | re.S)
    serialized = json.dumps(value, ensure_ascii=False)
    replacement = f"const {name} = {serialized};"
    updated, count = pattern.subn(lambda _: replacement, document, count=1)
    if count != 1:
        fail(f"cannot replace JS constant {name}")
    return updated


def replace_marked(original: str, start: str, end: str, body: str) -> str:
    marked = f"{start}\n{body}\n{end}"
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
    if pattern.search(original):
        return pattern.sub(lambda _: marked, original, count=1)
    return original.rstrip() + "\n\n" + marked


def nav_css() -> str:
    return f"""{CSS_START}
  .v2-ladder {{
    display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 4px;
    margin: 0 0 9px; padding: 7px; border: 1px solid var(--border-c, #e2e8f0);
    border-radius: 10px; background: var(--surface-2, #f1f5f9);
  }}
  .v2-ladder-title {{
    grid-column: 1 / -1; font-size: 11px; font-weight: 800; letter-spacing: .04em;
    color: var(--muted, #64748b);
  }}
  .v2-step {{
    appearance: none; min-width: 0; padding: 6px 2px 5px; border: 0;
    border-top: 3px solid var(--v2-color, var(--accent, #2563eb)); border-radius: 6px;
    background: var(--surface, #ffffff); color: var(--text, #1e293b);
    font: inherit; font-size: 11.5px; font-weight: 800; cursor: pointer;
  }}
  .v2-step:hover, .v2-step.active {{
    background: var(--accent-soft, #eff6ff); outline: 1px solid var(--v2-color, #2563eb);
  }}
  .v2-step[data-layer="zero"] {{ --v2-color: #10b981; }}
  .v2-step[data-layer="begin"] {{ --v2-color: #0ea5e9; }}
  .v2-step[data-layer="advance"] {{ --v2-color: #2563eb; }}
  .v2-step[data-layer="deep"] {{ --v2-color: var(--v2-deep, #475569); }}
  .v2-step[data-layer="master"] {{ --v2-color: #d97706; }}
  .v2-layer {{ margin: 0 0 8px; }}
  .v2-layer-head {{
    appearance: none; width: 100%; display: flex; align-items: center;
    justify-content: space-between; gap: 8px; padding: 7px 8px 7px 9px;
    border: 0; border-left: 3px solid var(--v2-layer-color, #2563eb);
    border-radius: 7px; background: var(--surface-2, #f1f5f9);
    color: var(--text, #1e293b); font: inherit; font-size: 12px; font-weight: 800;
    text-align: left; cursor: pointer;
  }}
  .v2-layer-head:hover {{ background: var(--accent-soft, #eff6ff); }}
  .v2-layer-meta {{ color: var(--muted, #64748b); font-size: 11px; font-weight: 600; }}
  .v2-layer[data-layer="zero"] {{ --v2-layer-color: #10b981; }}
  .v2-layer[data-layer="begin"] {{ --v2-layer-color: #0ea5e9; }}
  .v2-layer[data-layer="advance"] {{ --v2-layer-color: #2563eb; }}
  .v2-layer[data-layer="deep"] {{ --v2-layer-color: var(--v2-deep, #475569); }}
  .v2-layer[data-layer="master"] {{ --v2-layer-color: #d97706; }}
  .v2-layer-body {{ padding-top: 5px; }}
  .v2-layer-body > .stage-group {{
    margin-left: 3px; padding-left: 5px;
    border-left: 3px solid var(--v2-layer-color, #2563eb);
  }}
  .v2-layer.collapsed .v2-layer-body {{ display: none; }}
  html[data-theme="light"], html.light, body.theme-light {{
    --v2-deep: #475569; --v2-band-bg: #f8fafc; --v2-band-text: #1e293b;
  }}
  html[data-theme="dark"], html.dark, body.theme-dark {{
    --v2-deep: #94a3b8; --v2-band-bg: #111a2d; --v2-band-text: #e2e8f0;
  }}
  @media (prefers-color-scheme: dark) {{
    html:not([data-theme]) {{ --v2-deep: #94a3b8; --v2-band-bg: #111a2d; --v2-band-text: #e2e8f0; }}
    html:not([data-theme]) body:not(.theme-light) {{ --v2-deep: #94a3b8; }}
  }}
  {CSS_END}"""


def nav_js() -> str:
    return f"""{JS_START}
function applyTocLayers() {{
  const toc = document.getElementById('toc');
  if (!toc || state.query || state.filter !== '全部') return;
  const defs = [
    {{ key: 'zero', label: '零基础', stages: ['stage-0', 'stage-1'] }},
    {{ key: 'begin', label: '入门', stages: ['stage-2'] }},
    {{ key: 'advance', label: '进阶', stages: ['stage-3', 'stage-4'] }},
    {{ key: 'deep', label: '深入', stages: ['stage-5', 'stage-6', 'stage-7', 'stage-8'] }},
    {{ key: 'master', label: '精通', stages: ['stage-9', 'stage-10', 'stage-11', 'stage-12'] }}
  ];
  const groups = Array.from(toc.children).filter(el => el.classList && el.classList.contains('stage-group'));
  if (!groups.length) return;
  const ladder = document.createElement('div');
  ladder.className = 'v2-ladder';
  const ladderTitle = document.createElement('div');
  ladderTitle.className = 'v2-ladder-title';
  ladderTitle.textContent = '五级进阶直达';
  ladder.appendChild(ladderTitle);
  defs.forEach(def => {{
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'v2-step';
    button.dataset.layer = def.key;
    button.textContent = def.label;
    button.addEventListener('click', () => {{
      ladder.querySelectorAll('.v2-step').forEach(item => item.classList.toggle('active', item === button));
      const layer = toc.querySelector(`.v2-layer[data-layer="${{def.key}}"]`);
      if (!layer) return;
      state.layerCollapsed.delete(def.key);
      layer.classList.remove('collapsed');
      layer.querySelectorAll('.stage-group').forEach(group => {{
        group.classList.add('open');
        state.openStages.add(group.dataset.stageId);
      }});
      layer.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
    }});
    ladder.appendChild(button);
  }});
  toc.appendChild(ladder);
  defs.forEach(def => {{
    const layerGroups = def.stages
      .map(stageId => groups.find(group => group.dataset.stageId === stageId))
      .filter(Boolean);
    if (!layerGroups.length) return;
    const layer = document.createElement('section');
    layer.className = 'v2-layer' + (state.layerCollapsed.has(def.key) ? ' collapsed' : '');
    layer.dataset.layer = def.key;
    const head = document.createElement('button');
    head.type = 'button';
    head.className = 'v2-layer-head';
    const label = document.createElement('span');
    label.textContent = def.label;
    const meta = document.createElement('span');
    meta.className = 'v2-layer-meta';
    meta.textContent = `${{layerGroups.length}} 个阶段 · 点击展开/收起`;
    head.appendChild(label);
    head.appendChild(meta);
    head.addEventListener('click', () => {{
      const collapsed = !layer.classList.contains('collapsed');
      layer.classList.toggle('collapsed', collapsed);
      if (collapsed) state.layerCollapsed.add(def.key);
      else state.layerCollapsed.delete(def.key);
      layer.querySelectorAll('.stage-group').forEach(group => {{
        group.classList.toggle('open', !collapsed);
        if (collapsed) state.openStages.delete(group.dataset.stageId);
        else state.openStages.add(group.dataset.stageId);
      }});
    }});
    const body = document.createElement('div');
    body.className = 'v2-layer-body';
    layerGroups.forEach(group => body.appendChild(group));
    layer.appendChild(head);
    layer.appendChild(body);
    toc.appendChild(layer);
  }});
}}
{JS_END}
"""


def guide_html() -> str:
    return (
        "<div class='callout callout-tip' id='fv2Guide'>"
        "<p><strong>五级路线：零基础 → 入门 → 进阶 → 深入 → 精通。</strong>"
        "若你已学完前置《Android 应用开发（80 课）》"
        "（<a href='../android-app-zero-to-pro/Android应用开发入门到JetpackCompose实战教程.html'>打开前置课程</a>），"
        "可直接跳过阶段零 B1～B20，从阶段一第 1 课切入 Framework 底层！"
        "需要动手验证 Binder 与帧时序，可打开"
        "<a href='binder_vsync_lab.html'>Binder 与 FrameTimeline 互动实验室</a>。</p></div>\n"
    )


def update_intro(intro: str) -> str:
    markers = ("<!-- FV2_GUIDE_START -->", "<!-- FV2_GUIDE_END -->")
    guide = f"{markers[0]}\n{guide_html()}{markers[1]}"
    marker_pattern = re.compile(re.escape(markers[0]) + r".*?" + re.escape(markers[1]), re.S)
    if marker_pattern.search(intro):
        intro = marker_pattern.sub(lambda _: guide, intro, count=1)
    else:
        intro = guide + "\n" + intro
    intro = re.sub(
        r"<strong>完整精通参考书</strong>：.*?</li></ul></li></ul>",
        "<strong>完整精通参考书</strong>：阶段零 Android 基础 20 课（B1～B20，可跳过）"
        " + Framework 全部 78 课（阶段一至十二）+ 附录一至十三"
        "（源码走读、150 实测算法、100 面试题、周计划、40 词字典、三平台手册、"
        "代码包、简历模板、私有工具/冷门模块、模拟面试脚本与构建脚本）。</li></ul></li></ul>",
        intro,
        count=1,
        flags=re.S,
    )
    intro = intro.replace(
        "阶段零 Android 基础 20 课（B1～B20）+ Framework 阶段零 Android 基础 20 课（B1～B20）+ ",
        "阶段零 Android 基础 20 课（B1～B20）+ ",
    )
    return intro


def patch_html(document: str, source: dict) -> tuple[str, dict]:
    for token in REQUIRED_INJECTIONS:
        if token not in document:
            fail(f"required portal injection is missing before patch: {token}")
    for key in REQUIRED_KEYS:
        if key not in document:
            fail(f"required progress key is missing before patch: {key}")

    basics = read_js_constant(document, "BASICS")
    stages = read_js_constant(document, "STAGES")
    lessons = read_js_constant(document, "LESSONS")
    lc_items = read_js_constant(document, "LC_ITEMS")
    iq_items = read_js_constant(document, "IQ_ITEMS")
    intro = read_js_constant(document, "INTRO_HTML")

    if len(basics) != 20:
        fail(f"expected 20 basics, found {len(basics)}")
    if len(lc_items) != 150 or len(iq_items) != 100:
        fail(f"expected 150 LC and 100 IQ, found {len(lc_items)}/{len(iq_items)}")
    if not any(lesson["num"] == 70 for lesson in lessons):
        fail("L70 anchor is missing; refusing to patch an unexpected course baseline")

    lesson_by_num = {lesson["num"]: lesson for lesson in lessons}
    for item in source["deepen"]:
        lesson = lesson_by_num.get(item["num"])
        if not lesson:
            fail(f"deepen target L{item['num']} does not exist")
        if lesson["title"] != item["titleMustMatch"]:
            fail(f"L{item['num']} title mismatch: {lesson['title']!r}")
        block = blocks_to_html(item["blocks"])
        lesson["html"] = replace_marked(
            lesson["html"], HTML_DEEPEN_START, HTML_DEEPEN_END, block
        )
        lesson["search"] = lesson_search(lesson)

    stage = json.loads(json.dumps(source["stage"], ensure_ascii=False))
    new_lessons: list[dict] = []
    for item in source["new_lessons"]:
        body = blocks_to_html(item["blocks"])
        record = {
            "num": item["num"],
            "title": item["title"],
            "stageId": stage["id"],
            "stageTitle": stage["title"],
            "tags": item["tags"],
            "html": body,
        }
        record["search"] = lesson_search(record)
        new_lessons.append(record)

    stages = [item for item in stages if item["id"] != stage["id"]]
    stages.append(stage)
    lessons = [
        item
        for item in lessons
        if not (item.get("stageId") == stage["id"] or 71 <= item["num"] <= 78)
    ]
    lessons.extend(new_lessons)
    lessons.sort(key=lambda item: item["num"])
    stages.sort(key=lambda item: int(item["id"].split("-")[1]))

    if any("`" in item["title"] for item in [*basics, *lessons]):
        fail("backtick found in a course/basic title")
    if [item["num"] for item in new_lessons] != list(range(71, 79)):
        fail("stage 12 must contain exactly L71-L78")

    document = replace_js_constant(document, "INTRO_HTML", update_intro(intro))
    document = replace_js_constant(document, "STAGES", stages)
    document = replace_js_constant(document, "LESSONS", lessons)

    document = document.replace(
        "<title>Android 基础 + Framework 大满贯离线完全体（20基础+70主修+13附录）</title>",
        "<title>Framework 完整教程（20基础+78主修+13附录 · 零基础到精通）</title>",
        1,
    )
    document = document.replace(
        "<h1>Android 基础 + Framework 大满贯离线完全体</h1>",
        "<h1>Framework 完整教程（零基础 → 精通）</h1>",
        1,
    )
    document = document.replace("Framework精读 (70)", "Framework精读 (78)")
    document = document.replace(
        "一路进阶到 Framework 70 课 + 13 大附录",
        "一路进阶到 Framework 78 课 + 13 大附录（含阶段十二源码深水区）",
    )
    document = document.replace(
        "全部阶段快速跳转（阶段零 + 阶段一～十一）",
        "全部阶段快速跳转（阶段零 + 阶段一～十二）",
    )
    document = document.replace(
        "Framework 70 课 + 附录一至十二",
        "Framework 78 课 + 附录一至十三",
    )

    css_pattern = re.compile(re.escape(CSS_START) + r".*?" + re.escape(CSS_END), re.S)
    if css_pattern.search(document):
        document = css_pattern.sub(lambda _: nav_css(), document, count=1)
    else:
        marker = "</style><!-- ZTJH_THEME_START -->"
        if marker not in document:
            fail("main style end marker is missing")
        document = document.replace(marker, nav_css() + "\n" + marker, 1)

    js_pattern = re.compile(re.escape(JS_START) + r".*?" + re.escape(JS_END), re.S)
    if js_pattern.search(document):
        document = js_pattern.sub(lambda _: nav_js(), document, count=1)
    else:
        anchor = "function lessonCardHtml(l, showNav, showNotes) {"
        if anchor not in document:
            fail("lessonCardHtml anchor is missing")
        document = document.replace(anchor, nav_js() + "\n" + anchor, 1)
    document = re.sub(
        r"(/\* FV2_TOC_END \*/)\n+function lessonCardHtml",
        r"\1\n\nfunction lessonCardHtml",
        document,
        count=1,
    )

    document = re.sub(
        r"(openStages: new Set\(\['stage-0', 'stage-1'\]\))(?:, layerCollapsed: new Set\(\))+",
        r"\1, layerCollapsed: new Set()",
        document,
        count=1,
    )
    document = document.replace(
        "grp.className = 'stage-group' + ((forceOpen || state.openStages.has('stage-0')) ? ' open' : '');",
        "grp.className = 'stage-group' + ((forceOpen || state.openStages.has('stage-0')) ? ' open' : '');\n"
        "    grp.dataset.stageId = 'stage-0';",
        1,
    )
    document = document.replace(
        "grp.className = 'stage-group' + ((forceOpen || state.openStages.has(stage.id)) ? ' open' : '');",
        "grp.className = 'stage-group' + ((forceOpen || state.openStages.has(stage.id)) ? ' open' : '');\n"
        "    grp.dataset.stageId = stage.id;",
        1,
    )
    document = re.sub(
        r"(    grp\.dataset\.stageId = 'stage-0';\n)+",
        "    grp.dataset.stageId = 'stage-0';\n",
        document,
        count=1,
    )
    document = re.sub(
        r"(    grp\.dataset\.stageId = stage\.id;\n)+",
        "    grp.dataset.stageId = stage.id;\n",
        document,
        count=1,
    )
    render_end = "  if (!totalShown) {\n    toc.innerHTML = '<div class=\"empty-tip\">没找到匹配课程，换个关键词或清空筛选试试～</div>';\n  }\n}"
    if render_end in document:
        document = document.replace(
            render_end,
            "  if (!totalShown) {\n"
            "    toc.innerHTML = '<div class=\"empty-tip\">没找到匹配课程，换个关键词或清空筛选试试～</div>';\n"
            "  }\n"
            "  applyTocLayers();\n"
            "}",
            1,
        )
    elif "  applyTocLayers();\n}" not in document:
        fail("renderToc end anchor is missing")

    for token in REQUIRED_INJECTIONS:
        if token not in document:
            fail(f"required portal injection was lost: {token}")
    for key in REQUIRED_KEYS:
        if key not in document:
            fail(f"required progress key was lost: {key}")

    final_lessons = read_js_constant(document, "LESSONS")
    final_stages = read_js_constant(document, "STAGES")
    final_lc = read_js_constant(document, "LC_ITEMS")
    final_iq = read_js_constant(document, "IQ_ITEMS")
    final_basics = read_js_constant(document, "BASICS")
    if len(final_basics) != 20 or len(final_lessons) != 78 or len(final_stages) != 12:
        fail("final structure must be 20 basics + 78 lessons + 12 stages")
    if len(final_lc) != 150 or len(final_iq) != 100:
        fail("LC/IQ count changed unexpectedly")
    return document, {
        "basics": len(final_basics),
        "lessons": len(final_lessons),
        "stages": len(final_stages),
        "lc": len(final_lc),
        "iq": len(final_iq),
    }


def patch_md(text: str, source: dict) -> str:
    text = text.replace(
        "# Android 基础 + Android Framework 从零到找工作：全栈大满贯完全体（基础 20 课 + Framework 70 课 + 12 大附录）",
        "# Android 基础 + Android Framework 从零到找工作：全栈大满贯完全体（基础 20 课 + Framework 78 课 + 13 大附录）",
        1,
    )
    text = re.sub(
        r"- \*\*完整精通参考书\*\*：.*",
        "- **完整精通参考书**：阶段零 Android 基础 20 课（B1～B20，可跳过）+ Framework 全部 78 课（阶段一至十二）+ 附录一至十三（源码走读、150 实测算法、100 面试题、周计划、40 词字典、三平台手册、代码包、简历模板、私有工具/冷门模块、模拟面试脚本与构建脚本）。",
        text,
        count=1,
    )
    guide = (
        "> [!TIP]\n"
        "> **五级路线：零基础 → 入门 → 进阶 → 深入 → 精通。** 若你已学完前置"
        "《Android 应用开发（80 课）》，可直接跳过阶段零 B1～B20，从阶段一第 1 课切入"
        " Framework 底层；动手验证可打开同目录 `binder_vsync_lab.html`。\n\n"
    )
    guide_start = "<!-- FV2_GUIDE_START -->"
    guide_end = "<!-- FV2_GUIDE_END -->"
    guide_marked = f"{guide_start}\n{guide}{guide_end}"
    guide_pattern = re.compile(re.escape(guide_start) + r".*?" + re.escape(guide_end), re.S)
    if guide_pattern.search(text):
        text = guide_pattern.sub(lambda _: guide_marked, text, count=1)
    else:
        first_break = text.find("\n\n")
        if first_break == -1:
            fail("markdown title break is missing")
        text = text[: first_break + 2] + guide_marked + "\n\n" + text[first_break + 2 :]

    headings = [f"### 第 {num} 课：" for num in (50, 55, 59, 61, 62)]
    for item in source["deepen"]:
        num = item["num"]
        start_marker = MD_DEEPEN_START.format(num=num)
        end_marker = MD_DEEPEN_END.format(num=num)
        block = f"{start_marker}\n{blocks_to_md(item['blocks'])}\n{end_marker}"
        pattern = re.compile(
            rf"(^### 第 {num} 课：.*?)(?=^### 第 {num + 1} 课：|^## 阶段|^## 附录|\Z)",
            re.M | re.S,
        )
        match = pattern.search(text)
        if not match:
            fail(f"markdown section for L{num} is missing")
        section = match.group(1)
        marker_pattern = re.compile(
            re.escape(start_marker) + r".*?" + re.escape(end_marker), re.S
        )
        section = marker_pattern.sub("", section)
        section = re.sub(r"\n{3,}", "\n\n", section).strip("\n")
        separator = "\n\n---"
        split_at = section.rfind(separator)
        if split_at >= 0:
            section = section[:split_at].rstrip("\n") + "\n\n" + block + section[split_at:]
        else:
            section = section + "\n\n" + block
        text = text[: match.start(1)] + section + "\n\n" + text[match.end(1) :]

    stage_parts = [
        f"## {source['stage']['title']}",
        "> 这一阶段聚焦可验证的调用链、时序与失败边界；源码路径请以官方 `cs.android.com` 对应分支为准。",
    ]
    for item in source["new_lessons"]:
        tags = " ".join(f"`[{tag}]`" for tag in item["tags"])
        stage_parts.append(
            f"### 第 {item['num']} 课：{item['title']}\n{tags}\n\n"
            + blocks_to_md(item["blocks"])
        )
    stage_block = f"{MD_STAGE_START}\n" + "\n\n---\n\n".join(stage_parts) + f"\n{MD_STAGE_END}"
    stage_pattern = re.compile(re.escape(MD_STAGE_START) + r".*?" + re.escape(MD_STAGE_END), re.S)
    if stage_pattern.search(text):
        text = stage_pattern.sub(lambda _: stage_block, text, count=1)
    else:
        anchor = "## 附录一：5 大核心主干"
        if anchor not in text:
            fail("markdown appendix anchor is missing")
        text = text.replace(anchor, stage_block + "\n\n---\n\n" + anchor, 1)
    return text


def main() -> None:
    try:
        source = json.loads(SOURCE_JSON.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"cannot read source JSON: {exc}")
    try:
        html_bytes = HTML_PATH.read_bytes()
        md_bytes = MD_PATH.read_bytes()
        html_document = html_bytes.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
        md_document = md_bytes.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
    except OSError as exc:
        fail(f"cannot read course output: {exc}")

    patched_html, stats = patch_html(html_document, source)
    patched_md = patch_md(md_document, source)
    html_newline = "\r\n" if b"\r\n" in html_bytes else "\n"
    md_newline = "\r\n" if b"\r\n" in md_bytes else "\n"
    HTML_PATH.write_bytes(patched_html.replace("\n", html_newline).encode("utf-8"))
    MD_PATH.write_bytes(patched_md.replace("\n", md_newline).encode("utf-8"))
    print(
        "[OK] Framework v2 patched: "
        f"{stats['basics']} basics + {stats['lessons']} lessons + {stats['stages']} stages, "
        f"{stats['lc']} LC, {stats['iq']} IQ, 6 portal injections preserved."
    )


if __name__ == "__main__":
    main()
