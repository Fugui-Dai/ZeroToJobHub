# -*- coding: utf-8 -*-
import html
import importlib.util
import json
import os
import re
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "course_data")
OUT_MD = os.path.join(BASE_DIR, "embedded_curriculum.md")
OUT_HTML = os.path.join(BASE_DIR, "embedded_course.html")

STAGE_FILES = [f"s{i:02d}.py" for i in range(12)]


def load_stages():
    stages = []
    seen_nums = []
    for fname in STAGE_FILES:
        path = os.path.join(DATA_DIR, fname)
        spec = importlib.util.spec_from_file_location(fname[:-3], path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        stages.append(mod.STAGE)
        for lesson in mod.STAGE["lessons"]:
            seen_nums.append(lesson["num"])
    assert seen_nums == list(range(1, 101)), f"Lesson numbering mismatch! Got {len(seen_nums)} lessons: {seen_nums[:10]}...{seen_nums[-10:]}"
    return stages


def load_appendices():
    path = os.path.join(DATA_DIR, "appendices.py")
    spec = importlib.util.spec_from_file_location("appendices", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.APPENDICES


def md_inline(text):
    """Escape HTML and render inline **bold**, `code`, *italic*."""
    code_tokens = []

    def save_code(m):
        code_tokens.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00CODE{len(code_tokens)-1}\x00"

    text = re.sub(r"`([^`]+)`", save_code, text)
    text = html.escape(text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)
    for idx, tok in enumerate(code_tokens):
        text = text.replace(f"\x00CODE{idx}\x00", tok)
    return text


def md_to_html(md):
    """Clean zero-dependency Markdown -> HTML converter tailored for course tutorials."""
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

        # Horizontal rule
        if re.match(r"^-{3,}$", stripped):
            out.append('<hr style="border:none;border-top:1px solid var(--border);margin:18px 0;"/>')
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
            i += 1  # skip closing ```
            code_text = html.escape("\n".join(code_lines))
            lang_label = html.escape(lang.upper() if lang else "TEXT")
            out.append(
                f'<div class="code-wrap"><div class="code-head">'
                f'<span class="code-lang">{lang_label}</span>'
                f'<button type="button" class="copy-btn" onclick="copyCode(this)">复制</button>'
                f'</div><pre><code>{code_text}</code></pre></div>'
            )
            continue

        # Headings
        if stripped.startswith("#### "):
            out.append(f"<h4>{md_inline(stripped[5:])}</h4>")
            i += 1
            continue
        if stripped.startswith("### "):
            out.append(f"<h3>{md_inline(stripped[4:])}</h3>")
            i += 1
            continue

        # Blockquote
        if stripped.startswith("> "):
            bq_lines = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            out.append(f'<blockquote>{md_inline(" ".join(bq_lines))}</blockquote>')
            continue

        # Markdown Table
        if "|" in stripped and i + 1 < n and re.match(r"^\s*\|?[\s:\-|]+\|[\s:\-|]*$", lines[i + 1]):
            def split_row(r):
                r = r.strip()
                if r.startswith("|"):
                    r = r[1:]
                if r.endswith("|"):
                    r = r[:-1]
                cells, cur, in_code = [], [], False
                for ch in r:
                    if ch == "`":
                        in_code = not in_code
                        cur.append(ch)
                    elif ch == "|" and not in_code:
                        cells.append("".join(cur).strip())
                        cur = []
                    else:
                        cur.append(ch)
                cells.append("".join(cur).strip())
                return cells

            headers = split_row(lines[i])
            aligns_raw = split_row(lines[i + 1])
            aligns = []
            for a in aligns_raw:
                if a.startswith(":") and a.endswith(":"):
                    aligns.append("center")
                elif a.endswith(":"):
                    aligns.append("right")
                else:
                    aligns.append("left")
            i += 2
            rows = []
            while i < n and "|" in lines[i].strip() and lines[i].strip():
                rows.append(split_row(lines[i]))
                i += 1
            thead = "<tr>" + "".join(
                f'<th style="text-align:{aligns[idx] if idx < len(aligns) else "left"}">{md_inline(h)}</th>'
                for idx, h in enumerate(headers)
            ) + "</tr>"
            tbody_rows = []
            for row in rows:
                tds = "".join(
                    f'<td style="text-align:{aligns[idx] if idx < len(aligns) else "left"}">{md_inline(c)}</td>'
                    for idx, c in enumerate(row)
                )
                tbody_rows.append(f"<tr>{tds}</tr>")
            out.append(f'<div class="table-wrap"><table><thead>{thead}</thead><tbody>{"".join(tbody_rows)}</tbody></table></div>')
            continue

        # Unordered list
        if re.match(r"^[-*]\s+", stripped):
            items = []
            while i < n and re.match(r"^\s*[-*]\s+", lines[i]):
                item_text = re.sub(r"^\s*[-*]\s+", "", lines[i]).strip()
                items.append(f"<li>{md_inline(item_text)}</li>")
                i += 1
            out.append(f'<ul>{"".join(items)}</ul>')
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n and re.match(r"^\s*\d+\.\s+", lines[i]):
                item_text = re.sub(r"^\s*\d+\.\s+", "", lines[i]).strip()
                items.append(f"<li>{md_inline(item_text)}</li>")
                i += 1
            out.append(f'<ol>{"".join(items)}</ol>')
            continue

        # Paragraph
        para_lines = []
        while i < n and lines[i].strip() and not lines[i].strip().startswith(("```", "### ", "#### ", "> ")) and not re.match(r"^[-*]\s+", lines[i].strip()) and not re.match(r"^\d+\.\s+", lines[i].strip()):
            if "|" in lines[i] and i + 1 < n and re.match(r"^\s*\|?[\s:\-|]+\|[\s:\-|]*$", lines[i + 1]):
                break
            para_lines.append(lines[i].strip())
            i += 1
        out.append(f"<p>{md_inline(' '.join(para_lines))}</p>")

    return "\n".join(out)


def build_markdown(stages, appendices):
    total = sum(len(s["lessons"]) for s in stages)
    tag_counts = {}
    for s in stages:
        for l in s["lessons"]:
            tag_counts[l["tag"]] = tag_counts.get(l["tag"], 0) + 1

    lines = [
        "# 嵌入式系统全套课程教程（零基础 → 入门 → 找工作 → 精通 · 100 课 + 5 大实战附录）",
        "",
        "> [!NOTE]",
        "> 这是一份**封版完整、离线可读、专为零基础新手打造**的嵌入式系统教材与求职宝典。所有专业名词随见随翻，正文含 100 课（**生活类比 + 名词翻译 + 核心精讲 + 新手避坑 + 课后小题/面试真题**），文末附 **5 大实战附录（环境搭建、速查小抄、20 道带答案 C 阶梯题、边角补充、90 天打卡计划）**。",
        "",
        "## 学习路线与标签说明",
        "",
        f"- **总计**：12 个阶段 · **{total} 课**",
        f"- **【必学主干】**：{tag_counts.get('必学主干', 0)} 课 — 初级单片机/MCU/RTOS 嵌入式软件工程师求职必学，先集中精力拿下！",
        f"- **【高薪进阶】**：{tag_counts.get('高薪进阶', 0)} 课 — 阶段 8 嵌入式 Linux 与网络编程，冲刺中大厂/网关/车机/机器人岗位必看！",
        f"- **【加分选修】**：{tag_counts.get('加分选修', 0)} 课 — 垂直赛道与提分扩展（C++、定点数、立创 EDA、USB、RT-Thread/lwIP、Python、CI/CD、物联网/车载/电机/LVGL/边缘 AI/安全、科班内功），按兴趣或目标岗位挑学！",
        "",
        "### 求职节奏参考（每天专注 2 小时）",
        "",
        "| 进度里程碑 | 覆盖课程 | 大约周期 | 对应能力 |",
        "| :--- | :--- | :--- | :--- |",
        "| 入门点灯做小作品 | 第 1～37 课（跳过选修） | 2～3 个月 | 看懂电路与 C 代码，独立完成温控风扇 |",
        "| **里程碑 1：初级 MCU 求职线** | 第 1～70 课主干 + 第 93～100 课 | 7～10 个月 | 胜任初级单片机 / RTOS 软件工程师岗位 |",
        "| **里程碑 2：嵌入式 Linux 跃迁** | 加学第 71～80 课 + 项目二 | 12～18 个月 | 胜任中初级嵌入式 Linux / 物联网工程师 |",
        "| 垂直行业与长期精通 | 第 81～92 课 + 职场量产实战 | 2～5 年 | 融会贯通、能独当一面带产品 |",
        "",
        "### 零基础分阶段硬件投入参考（不用一次全买！）",
        "",
        "| 阶段 | 建议装备 | 预估花费 |",
        "| :--- | :--- | :--- |",
        "| 阶段 0～1（第 1～21 课） | 一台电脑 + 免费 VS Code/GCC 或在线编译器 | **0 元** |",
        "| 阶段 2～7（第 22～70 课） | STM32 核心板 + DAP-Link/ST-Link + 面包板/杜邦线/LED/按键/OLED/温湿度 + 万用表 + 24MHz USB 逻辑分析仪 | **约 150～300 元** |",
        "| 阶段 8～9（第 71～87 课） | ESP32-S3 开发板（20～40 元）+ 入门 Linux 开发板（150～350 元，学到再买） | **按需购买** |",
        "",
        "---",
        "",
        "## 总目录（点击跳转）",
        "",
    ]

    for s in stages:
        lines.append(f"### {s['code']}：{s['title']}")
        for l in s["lessons"]:
            chk = "x" if l.get("done") else " "
            lines.append(f"- [{chk}] [第 {l['num']} 课：{l['title']}](#第-{l['num']}-课) `[{l['tag']}]`")
        lines.append("")

    lines.append("### 实战附录工具箱（附录 A～E）")
    for app in appendices:
        lines.append(f"- [{app['code']}：{app['title']}](#{app['id']}) `[{app['tag']}]`")
    lines.append("")
    lines.append("---")
    lines.append("")

    # Full tutorial content
    for s in stages:
        lines.append(f"## {s['code']}：{s['title']}")
        lines.append(f"*{s['subtitle']}*")
        lines.append("")
        lines.append(f"> **本阶段目标**：{s['goal']}")
        lines.append("")
        for l in s["lessons"]:
            chk = "x" if l.get("done") else " "
            lines.append(f'<a id="第-{l["num"]}-课"></a>')
            lines.append(f"### [{chk}] 第 {l['num']} 课：{l['title']}")
            lines.append(f"**标签**：`{l['tag']}` ｜ **建议用时**：约 {l['minutes']} 分钟")
            lines.append("")
            lines.append(f"💡 **一句话大白话**：{l['analogy']}")
            lines.append("")
            if l.get("glossary"):
                lines.append("#### 名词随见随翻")
                lines.append("| 名词 | 英文 / 缩写 | 大白话解释 |")
                lines.append("| :--- | :--- | :--- |")
                for term, eng, desc in l["glossary"]:
                    lines.append(f"| **{term}** | {eng} | {desc} |")
                lines.append("")
            lines.append(l["body"].strip())
            lines.append("")
            if l.get("pitfall"):
                lines.append(f"> ⚠️ **新手避坑**：{l['pitfall']}")
                lines.append("")
            if l.get("quiz"):
                lines.append(f"**🎯 课后小题 / 面试真题**：{l['quiz']['q']}")
                lines.append("")
                lines.append("<details><summary>点击查看参考答案</summary>")
                lines.append("")
                lines.append(l["quiz"]["a"])
                lines.append("")
                lines.append("</details>")
                lines.append("")
            lines.append("---")
            lines.append("")

    # Appendices
    lines.append("## 实战附录工具箱（附录 A～E）")
    lines.append("")
    for app in appendices:
        lines.append(f'<a id="{app["id"]}"></a>')
        lines.append(f"### {app['code']}：{app['title']}")
        lines.append(f"**分类**：`{app['tag']}` ｜ {app['desc']}")
        lines.append("")
        lines.append(app["body"].strip())
        lines.append("")
        if app.get("exercises"):
            for ex in app["exercises"]:
                lines.append(f"#### 练习 {ex['num']}（{ex['level']}）：{ex['title']}")
                lines.append(ex["desc"])
                lines.append("")
                lines.append("<details><summary>点击查看完整 C 参考答案</summary>")
                lines.append("")
                lines.append("```c")
                lines.append(ex["code"].strip())
                lines.append("```")
                lines.append("")
                lines.append("</details>")
                lines.append("")
        lines.append("---")
        lines.append("")

    lines.extend([
        "## 附：找工作终极避坑与行动提醒",
        "",
        "1. **不要等 100 课全学完才投简历**：拿下第 1～70 课里的【必学主干】+ 做透第 61 课实物项目 + 练熟第 93～98 课即可出发投简历！",
        "2. **脱开视频做实物作品集**：Gitee/GitHub 仓库 + 30 秒运行 GIF/视频 + 系统框图 + 3 个真实 Bug 破案记录，比听 100 小时网课更有说服力。",
        "3. **现实路径**：纯零基础转行建议先凭扎实基础进入中小电子/工控/物联网/智能硬件企业攒 1～2 年量产经验，再向大厂、Linux、车载或机器人高薪岗位跃迁。",
        "4. **交互式离线网页版**：打开同目录下的 `embedded_course.html`（手机、平板、电脑浏览器离线均可直接打开），支持实时搜索、标签筛选、学习进度本地打卡、代码一键复制以及 6 个可交互硬件小实验！",
        "",
    ])

    return "\n".join(lines)


HTML_TEMPLATE = r'''<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>嵌入式全套课程（100 课 + 5 大实战附录 · 封版离线全集）</title>
<style>
  :root {
    --bg: #f6f8fb;
    --surface: #ffffff;
    --surface-2: #f1f5f9;
    --text: #1e293b;
    --muted: #52627a;
    --border: #e2e8f0;
    --primary: #2563eb;
    --primary-soft: #eff6ff;
    --primary-text: #ffffff;
    --code-bg: #0f172a;
    --code-text: #e2e8f0;
    --code-head: #1e293b;
    --must-bg: #dbeafe; --must-fg: #1d4ed8;
    --adv-bg: #fef3c7;  --adv-fg: #b45309;
    --opt-bg: #dcfce7;  --opt-fg: #15803d;
    --warn-bg: #fff7ed; --warn-border: #fb923c; --warn-fg: #9a3412;
    --tip-bg: #eff6ff;  --tip-border: #60a5fa;
    --ok: #16a34a;
    --shadow: 0 2px 10px rgba(15, 23, 42, 0.05);
  }
  [data-theme="dark"] {
    --bg: #0b1120;
    --surface: #111827;
    --surface-2: #1e293b;
    --text: #e5e7eb;
    --muted: #94a3b8;
    --border: #273449;
    --primary: #60a5fa;
    --primary-soft: rgba(96, 165, 250, 0.14);
    --primary-text: #0b1120;
    --code-bg: #020617;
    --code-text: #e2e8f0;
    --code-head: #0f172a;
    --must-bg: rgba(59, 130, 246, 0.22); --must-fg: #93c5fd;
    --adv-bg: rgba(245, 158, 11, 0.22);  --adv-fg: #fcd34d;
    --opt-bg: rgba(34, 197, 94, 0.2);    --opt-fg: #86efac;
    --warn-bg: rgba(251, 146, 60, 0.12); --warn-border: #f97316; --warn-fg: #fdba74;
    --tip-bg: rgba(59, 130, 246, 0.12);  --tip-border: #3b82f6;
    --ok: #4ade80;
    --shadow: 0 4px 16px rgba(0, 0, 0, 0.35);
  }
  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; background: var(--bg); color: var(--text); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif; font-size: 15px; line-height: 1.72; }
  a { color: var(--primary); text-decoration: none; }
  button, input { font-family: inherit; }

  /* Layout */
  .topbar {
    position: sticky; top: 0; z-index: 40;
    height: 56px; padding: 0 16px;
    background: var(--surface); border-bottom: 1px solid var(--border);
    display: flex; align-items: center; justify-content: space-between; gap: 10px;
  }
  .brand { display: flex; align-items: center; gap: 10px; font-weight: 700; font-size: 15px; min-width: 0; }
  .brand-title { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .topbar-actions { display: flex; align-items: center; gap: 8px; flex-shrink: 0; }
  .icon-btn {
    border: 1px solid var(--border); background: var(--surface); color: var(--text);
    padding: 6px 10px; border-radius: 8px; font-size: 13px; cursor: pointer; display: inline-flex; align-items: center; gap: 4px;
    transition: background 0.15s, border-color 0.15s;
  }
  .icon-btn:hover { background: var(--surface-2); border-color: var(--primary); }
  .menu-btn { display: none; }

  .shell { display: flex; min-height: calc(100vh - 56px); }
  .sidebar {
    width: 310px; flex-shrink: 0;
    background: var(--surface); border-right: 1px solid var(--border);
    display: flex; flex-direction: column;
    position: sticky; top: 56px; height: calc(100vh - 56px);
  }
  .side-controls { padding: 12px; border-bottom: 1px solid var(--border); display: flex; flex-direction: column; gap: 8px; }
  .search-input {
    width: 100%; padding: 8px 11px; border-radius: 8px;
    border: 1px solid var(--border); background: var(--bg); color: var(--text); font-size: 13px; outline: none;
  }
  .search-input:focus { border-color: var(--primary); }
  .filter-row { display: flex; flex-wrap: wrap; gap: 5px; }
  .pill {
    font-size: 12px; padding: 3px 8px; border-radius: 999px;
    border: 1px solid var(--border); background: var(--bg); color: var(--muted); cursor: pointer;
  }
  .pill.active { background: var(--primary); color: var(--primary-text); border-color: var(--primary); font-weight: 600; }

  .progress-mini { font-size: 12px; color: var(--muted); display: flex; flex-direction: column; gap: 4px; }
  .pbar { height: 7px; border-radius: 99px; background: var(--surface-2); overflow: hidden; }
  .pbar > div { height: 100%; background: var(--ok); width: 0%; transition: width 0.25s ease; }

  .toc { flex: 1; overflow-y: auto; padding: 8px 8px 24px; }
  .stage-group { margin-bottom: 6px; }
  .stage-hd {
    width: 100%; text-align: left; background: transparent; border: none; color: var(--text);
    padding: 7px 8px; border-radius: 8px; cursor: pointer; font-weight: 700; font-size: 13px;
    display: flex; align-items: center; justify-content: space-between; gap: 6px;
  }
  .stage-hd:hover { background: var(--surface-2); }
  .stage-count { font-size: 11px; color: var(--muted); font-weight: 500; white-space: nowrap; }
  .stage-items { padding-left: 4px; }
  .stage-group.collapsed .stage-items { display: none; }
  .nav-item {
    width: 100%; text-align: left; border: none; background: transparent; color: var(--text);
    padding: 6px 8px; border-radius: 7px; cursor: pointer; font-size: 12.5px; line-height: 1.4;
    display: flex; align-items: flex-start; gap: 7px; margin: 1px 0;
  }
  .nav-item:hover { background: var(--surface-2); }
  .nav-item.active { background: var(--primary-soft); color: var(--primary); font-weight: 600; }
  .nav-dot { width: 14px; height: 14px; border-radius: 4px; border: 1.5px solid var(--border); flex-shrink: 0; margin-top: 2px; display: inline-flex; align-items: center; justify-content: center; font-size: 10px; }
  .nav-item.done .nav-dot { background: var(--ok); border-color: var(--ok); color: #fff; }
  .nav-num { color: var(--muted); font-variant-numeric: tabular-nums; flex-shrink: 0; }
  .nav-title { flex: 1; min-width: 0; }

  .main { flex: 1; min-width: 0; padding: 24px 28px 64px; max-width: 960px; margin: 0 auto; width: 100%; }

  /* Cards & content */
  .card {
    background: var(--surface); border: 1px solid var(--border); border-radius: 14px;
    padding: 24px 26px; margin-bottom: 20px; box-shadow: var(--shadow);
  }
  .badge { display: inline-flex; align-items: center; font-size: 12px; font-weight: 600; padding: 2px 9px; border-radius: 999px; white-space: nowrap; }
  .badge-app  { background: var(--surface-2); color: var(--primary); border: 1px solid var(--border); }
  .ex-card { border: 1px solid var(--border); background: var(--bg); border-radius: 10px; padding: 12px 14px; margin: 12px 0; }
  .ex-head { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-bottom: 4px; font-weight: 700; font-size: 14.5px; }
  .ex-desc { font-size: 13.5px; color: var(--muted); margin-bottom: 4px; }
  .ex-card details summary { cursor: pointer; font-weight: 600; color: var(--primary); font-size: 13.5px; margin-top: 4px; }
  .badge-must { background: var(--must-bg); color: var(--must-fg); }
  .badge-adv  { background: var(--adv-bg);  color: var(--adv-fg); }
  .badge-opt  { background: var(--opt-bg);  color: var(--opt-fg); }

  .hero h1 { margin: 0 0 8px; font-size: 24px; line-height: 1.35; }
  .hero p { margin: 0 0 14px; color: var(--muted); }
  .stat-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px; margin-top: 12px; }
  .stat-box { background: var(--bg); border: 1px solid var(--border); border-radius: 10px; padding: 12px; }
  .stat-val { font-size: 22px; font-weight: 800; font-variant-numeric: tabular-nums; }
  .stat-lbl { font-size: 12px; color: var(--muted); }

  .lesson-meta { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-bottom: 10px; font-size: 12.5px; color: var(--muted); }
  .lesson-title { margin: 0 0 14px; font-size: 23px; line-height: 1.35; }
  .analogy-box {
    background: var(--tip-bg); border-left: 4px solid var(--tip-border);
    padding: 12px 15px; border-radius: 8px; margin-bottom: 16px; font-size: 14.5px;
  }
  .pitfall-box {
    background: var(--warn-bg); border-left: 4px solid var(--warn-border); color: var(--warn-fg);
    padding: 12px 15px; border-radius: 8px; margin: 18px 0; font-size: 14px;
  }
  .quiz-box {
    border: 1px solid var(--border); background: var(--bg); border-radius: 10px; padding: 14px 16px; margin-top: 18px;
  }
  .quiz-box summary { cursor: pointer; font-weight: 600; color: var(--primary); margin-top: 8px; font-size: 14px; }
  .quiz-ans { margin-top: 8px; padding-top: 8px; border-top: 1px dashed var(--border); font-size: 14px; }

  .done-toggle {
    display: inline-flex; align-items: center; gap: 6px; padding: 6px 12px; border-radius: 8px;
    border: 1px solid var(--border); background: var(--bg); color: var(--text); font-size: 13px; font-weight: 600; cursor: pointer;
    margin-left: auto;
  }
  .done-toggle.checked { background: var(--ok); color: #fff; border-color: var(--ok); }

  /* Rich body typography */
  .lesson-body h3 { font-size: 17px; margin: 22px 0 8px; padding-bottom: 4px; border-bottom: 1px solid var(--border); }
  .lesson-body h4 { font-size: 15px; margin: 16px 0 6px; }
  .lesson-body p { margin: 8px 0; }
  .lesson-body ul, .lesson-body ol { margin: 8px 0; padding-left: 22px; }
  .lesson-body li { margin: 4px 0; }
  .lesson-body code, .analogy-box code, .pitfall-box code, .quiz-box code, .glossary-table code { background: var(--surface-2); padding: 1px 5px; border-radius: 4px; font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 0.9em; }
  .lesson-body blockquote { margin: 10px 0; padding: 8px 14px; border-left: 3px solid var(--primary); background: var(--surface-2); border-radius: 6px; color: var(--text); }

  .code-wrap { margin: 12px 0; border-radius: 10px; overflow: hidden; border: 1px solid var(--border); }
  .code-head {
    background: var(--code-head); color: #cbd5e1; padding: 5px 12px;
    display: flex; align-items: center; justify-content: space-between; font-size: 12px;
  }
  .code-lang { font-family: ui-monospace, monospace; letter-spacing: 0.5px; }
  .copy-btn {
    background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.2); color: #f8fafc;
    border-radius: 5px; padding: 2px 8px; font-size: 12px; cursor: pointer;
  }
  .copy-btn:hover { background: rgba(255,255,255,0.24); }
  .code-wrap pre {
    margin: 0; padding: 13px 14px; background: var(--code-bg); color: var(--code-text);
    overflow-x: auto; font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 13px; line-height: 1.55;
  }
  .code-wrap pre code { background: transparent; padding: 0; color: inherit; font-size: inherit; }

  .table-wrap { overflow-x: auto; margin: 12px 0; border: 1px solid var(--border); border-radius: 10px; }
  table { width: 100%; border-collapse: collapse; font-size: 13.5px; }
  th, td { padding: 8px 12px; border-bottom: 1px solid var(--border); vertical-align: top; }
  th { background: var(--surface-2); font-weight: 700; white-space: nowrap; }
  tr:last-child td { border-bottom: none; }

  /* Interactive Labs */
  .lab-box {
    border: 1.5px solid var(--primary); background: var(--primary-soft);
    border-radius: 12px; padding: 14px 16px; margin: 16px 0;
  }
  .lab-title { font-weight: 700; font-size: 14px; color: var(--primary); margin-bottom: 10px; display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 6px; }
  .lab-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 10px; align-items: center; }
  .lab-field label { display: block; font-size: 12px; color: var(--muted); margin-bottom: 3px; }
  .lab-field input[type=number], .lab-field input[type=text] {
    width: 100%; padding: 6px 8px; border-radius: 7px; border: 1px solid var(--border); background: var(--surface); color: var(--text); font-size: 13px;
  }
  .lab-field input[type=range] { width: 100%; accent-color: var(--primary); }
  .lab-out { margin-top: 10px; padding: 10px 12px; border-radius: 8px; background: var(--surface); border: 1px solid var(--border); font-family: ui-monospace, monospace; font-size: 13px; }
  .bit-row { display: grid; grid-template-columns: repeat(8, 1fr); gap: 6px; margin: 8px 0; }
  .bit-btn {
    border: 1.5px solid var(--border); background: var(--surface); color: var(--text);
    border-radius: 8px; padding: 8px 2px; cursor: pointer; font-family: ui-monospace, monospace; font-weight: 700; font-size: 15px; text-align: center;
  }
  .bit-btn.on { background: var(--primary); color: var(--primary-text); border-color: var(--primary); }
  .bit-btn small { display: block; font-size: 10px; font-weight: 400; opacity: 0.75; }
  .gpio-stage { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; align-items: center; text-align: center; }
  .gpio-node { background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 12px 8px; }
  .led-orb { width: 34px; height: 34px; border-radius: 50%; margin: 0 auto 6px; border: 2px solid var(--muted); background: var(--surface-2); transition: all 0.2s; }
  .led-orb.on { background: #fde047; border-color: #d97706; box-shadow: 0 0 18px 4px rgba(250, 204, 21, 0.7); }

  .lesson-pager { display: flex; justify-content: space-between; gap: 10px; margin-top: 22px; flex-wrap: wrap; }
  .pager-btn {
    flex: 1; min-width: 150px; padding: 10px 14px; border-radius: 10px;
    border: 1px solid var(--border); background: var(--surface); color: var(--text); cursor: pointer; text-align: left; font-size: 13px;
  }
  .pager-btn:hover:not(:disabled) { border-color: var(--primary); background: var(--primary-soft); }
  .pager-btn:disabled { opacity: 0.45; cursor: not-allowed; }
  .pager-btn.next { text-align: right; }

  .backdrop { display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.45); z-index: 45; }

  /* Mobile responsive */
  @media (max-width: 860px) {
    .menu-btn { display: inline-flex; }
    .sidebar {
      position: fixed; left: 0; top: 0; height: 100vh; z-index: 50;
      transform: translateX(-100%); transition: transform 0.22s ease; box-shadow: var(--shadow);
    }
    .sidebar.open { transform: translateX(0); }
    .backdrop.open { display: block; }
    .main { padding: 14px 12px 48px; }
    .card { padding: 16px 14px; border-radius: 12px; }
    .lesson-title { font-size: 19px; }
    .gpio-stage { grid-template-columns: 1fr; }
    .bit-row { grid-template-columns: repeat(4, 1fr); }
    .hide-sm { display: none; }
  }

  /* Print mode */
  @media print {
    .topbar, .sidebar, .backdrop, .lesson-pager, .done-toggle, .copy-btn, .lab-box { display: none !important; }
    .main { max-width: 100%; padding: 0; }
    .card { box-shadow: none; break-inside: avoid; border: 1px solid #cbd5e1; }
    body { background: #fff; color: #000; font-size: 12px; }
  }
</style>
</head>
<body>

<div class="topbar">
  <div class="brand">
    <button type="button" class="icon-btn menu-btn" id="menuBtn" aria-label="打开目录">☰ 目录</button>
    <span class="brand-title">嵌入式全套课程 · 100 课 + 5 附录</span>
  </div>
  <div class="topbar-actions">
    <button type="button" class="icon-btn" id="homeBtn">🏠 <span class="hide-sm">总览</span></button>
    <button type="button" class="icon-btn" id="appQuickBtn">🧰 <span class="hide-sm">附录</span></button>
    <button type="button" class="icon-btn" id="allModeBtn">📖 <span class="hide-sm">全部展开</span></button>
    <button type="button" class="icon-btn" id="themeBtn" aria-label="切换深浅主题">🌙</button>
  </div>
</div>

<div class="backdrop" id="backdrop"></div>

<div class="shell">
  <aside class="sidebar" id="sidebar">
    <div class="side-controls">
      <input type="search" class="search-input" id="searchInput" placeholder="搜索课程、名词（如 指针 / I2C / OTA）..." />
      <div class="filter-row" id="filterRow">
        <button type="button" class="pill active" data-filter="all">全部 (100)</button>
        <button type="button" class="pill" data-filter="必学主干">必学主干</button>
        <button type="button" class="pill" data-filter="高薪进阶">高薪进阶</button>
        <button type="button" class="pill" data-filter="加分选修">加分选修</button>
        <button type="button" class="pill" data-filter="todo">未学</button>
      </div>
      <div class="progress-mini">
        <div style="display:flex;justify-content:space-between;">
          <span>总学习进度</span>
          <span id="progText">0 / 100</span>
        </div>
        <div class="pbar"><div id="progBar"></div></div>
      </div>
    </div>
    <nav class="toc" id="toc" aria-label="课程目录"></nav>
  </aside>

  <main class="main" id="main"></main>
</div>

<script id="course-data" type="application/json">__COURSE_JSON__</script>
<script id="appendix-data" type="application/json">__APPENDIX_JSON__</script>
<script>
(() => {
  const STAGES = JSON.parse(document.getElementById('course-data').textContent);
  const APPENDICES = JSON.parse(document.getElementById('appendix-data').textContent);
  const ALL_LESSONS = [];
  STAGES.forEach(s => s.lessons.forEach(l => { l._stage = s; ALL_LESSONS.push(l); }));

  const STORAGE_DONE = 'emb100_done_v1';
  const STORAGE_THEME = 'emb100_theme_v1';
  const STORAGE_LAST = 'emb100_last_v1';

  let doneSet = new Set();
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_DONE) || 'null');
    if (Array.isArray(saved)) doneSet = new Set(saved);
    else { ALL_LESSONS.forEach(l => { if (l.done) doneSet.add(l.num); }); }
  } catch (e) {
    ALL_LESSONS.forEach(l => { if (l.done) doneSet.add(l.num); });
  }

  let currentFilter = 'all';
  let searchQuery = '';
  let viewMode = 'home'; // 'home' | 'lesson' | 'appendix' | 'all'
  let activeLessonNum = 1;
  let activeAppId = '';

  // Theme init
  const savedTheme = localStorage.getItem(STORAGE_THEME) || (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  function applyTheme(t) {
    document.documentElement.setAttribute('data-theme', t);
    document.getElementById('themeBtn').textContent = t === 'dark' ? '☀️' : '🌙';
    localStorage.setItem(STORAGE_THEME, t);
  }
  applyTheme(savedTheme);

  const badgeClass = tag => tag === '必学主干' ? 'badge-must' : tag === '高薪进阶' ? 'badge-adv' : 'badge-opt';

  function saveDone() {
    try { localStorage.setItem(STORAGE_DONE, JSON.stringify([...doneSet])); } catch (e) {}
  }

  function updateProgressUI() {
    const total = ALL_LESSONS.length;
    const done = doneSet.size;
    document.getElementById('progText').textContent = `${done} / ${total} (${Math.round(done * 100 / total)}%)`;
    document.getElementById('progBar').style.width = `${(done * 100 / total).toFixed(1)}%`;
  }

  function lessonMatches(l) {
    if (currentFilter === 'todo' && doneSet.has(l.num)) return false;
    if (['必学主干', '高薪进阶', '加分选修'].includes(currentFilter) && l.tag !== currentFilter) return false;
    if (searchQuery) {
      const q = searchQuery.toLowerCase();
      const hay = (
        `第${l.num}课 ${l.title} ${l.analogy} ${l.tag} ` +
        (l.glossary || []).map(g => g.join(' ')).join(' ') + ' ' +
        l.bodyPlain
      ).toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  }

  function renderTOC() {
    const toc = document.getElementById('toc');
    toc.innerHTML = '';
    const autoOpen = Boolean(searchQuery || currentFilter !== 'all');
    STAGES.forEach(s => {
      const matched = s.lessons.filter(lessonMatches);
      if (matched.length === 0) return;
      const doneInStage = s.lessons.filter(l => doneSet.has(l.num)).length;
      const group = document.createElement('div');
      group.className = 'stage-group';
      const activeHere = viewMode === 'lesson' && s.lessons.some(l => l.num === activeLessonNum);
      if (!autoOpen && !activeHere && s.id !== 's0') group.classList.add('collapsed');

      const hd = document.createElement('button');
      hd.type = 'button';
      hd.className = 'stage-hd';
      hd.innerHTML = `<span>${s.code} · ${escapeHtml(s.title.split('——')[0])}</span><span class="stage-count">${doneInStage}/${s.lessons.length}</span>`;
      hd.onclick = () => group.classList.toggle('collapsed');

      const list = document.createElement('div');
      list.className = 'stage-items';
      matched.forEach(l => {
        const btn = document.createElement('button');
        btn.type = 'button';
        const isDone = doneSet.has(l.num);
        btn.className = 'nav-item' + (isDone ? ' done' : '') + (viewMode === 'lesson' && l.num === activeLessonNum ? ' active' : '');
        btn.innerHTML = `<span class="nav-dot">${isDone ? '✓' : ''}</span><span class="nav-num">${String(l.num).padStart(2,'0')}</span><span class="nav-title">${escapeHtml(l.title)}</span>`;
        btn.onclick = () => openLesson(l.num, true);
        list.appendChild(btn);
      });
      group.appendChild(hd);
      group.appendChild(list);
      toc.appendChild(group);
    });
    // Appendices section in sidebar
    const matchedApps = APPENDICES.filter(a => {
      if (!searchQuery) return true;
      const q = searchQuery.toLowerCase();
      return (`${a.code} ${a.title} ${a.desc} ${a.plain}`).toLowerCase().includes(q);
    });
    if (matchedApps.length > 0 && currentFilter === 'all') {
      const ag = document.createElement('div');
      ag.className = 'stage-group';
      const ahd = document.createElement('button');
      ahd.type = 'button';
      ahd.className = 'stage-hd';
      ahd.innerHTML = `<span>🧰 实战附录工具箱</span><span class="stage-count">${matchedApps.length}</span>`;
      ahd.onclick = () => ag.classList.toggle('collapsed');
      const alist = document.createElement('div');
      alist.className = 'stage-items';
      matchedApps.forEach(a => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'nav-item' + (viewMode === 'appendix' && activeAppId === a.id ? ' active' : '');
        btn.innerHTML = `<span class="nav-num">${a.code.replace('附录 ','')}</span><span class="nav-title">${escapeHtml(a.title)}</span>`;
        btn.onclick = () => openAppendix(a.id, true);
        alist.appendChild(btn);
      });
      ag.appendChild(ahd);
      ag.appendChild(alist);
      toc.appendChild(ag);
    }
    if (!toc.innerHTML) {
      toc.innerHTML = '<div style="padding:18px;font-size:13px;color:var(--muted);text-align:center;">没有匹配的课程，换个关键词试试～</div>';
    }
    updateProgressUI();
  }

  function escapeHtml(s) {
    return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
  }

  function buildLabHTML(kind, uid) {
    if (!kind) return '';
    if (kind === 'gpio') {
      return `<div class="lab-box" data-lab="gpio">
        <div class="lab-title"><span>🧪 可交互实验：代码怎么控制真实灯泡 & 读按键</span>
          <span>
            <button type="button" class="pill active" data-gmode="out">输出·点灯</button>
            <button type="button" class="pill" data-gmode="in">输入·按键</button>
          </span>
        </div>
        <div class="gpio-stage">
          <div class="gpio-node">
            <div style="font-size:12px;color:var(--muted)" data-regtitle>寄存器 ODR[5]</div>
            <button type="button" class="bit-btn" style="width:64px;margin:6px auto;display:block" data-gbit>0</button>
            <div style="font-size:12px;font-family:monospace" data-gcode>ODR[5] = 0;</div>
          </div>
          <div class="gpio-node">
            <div style="font-size:12px;color:var(--muted)">MCU 引脚</div>
            <div style="font-size:18px;font-weight:800;margin:6px 0" data-gpin>PA5</div>
            <div style="font-size:12px;font-family:monospace" data-gvolt>0.0V (LOW)</div>
          </div>
          <div class="gpio-node">
            <div data-gled-wrap><div class="led-orb" data-gorb></div><div style="font-size:12px;font-weight:600" data-gled-txt>LED 熄灭</div></div>
            <div data-gbtn-wrap style="display:none"><button type="button" class="icon-btn" data-gpress>按下模拟按键</button><div style="font-size:12px;margin-top:6px;color:var(--muted)" data-gbtn-txt>松开 · 0V</div></div>
          </div>
        </div>
      </div>`;
    }
    if (kind === 'ohm') {
      return `<div class="lab-box" data-lab="ohm">
        <div class="lab-title"><span>🧪 可交互计算器：LED 限流电阻 & 欧姆定律</span></div>
        <div class="lab-grid">
          <div class="lab-field"><label>电源电压 VCC (V)</label><input type="number" step="0.1" value="3.3" data-ov /></div>
          <div class="lab-field"><label>LED 压降 Vf (V)</label><input type="number" step="0.1" value="2.0" data-of /></div>
          <div class="lab-field"><label>目标电流 I (mA)</label><input type="number" step="1" value="5" data-oi /></div>
        </div>
        <div class="lab-out" data-oout></div>
      </div>`;
    }
    if (kind === 'bits') {
      return `<div class="lab-box" data-lab="bits">
        <div class="lab-title"><span>🧪 可交互实验：8 位开关 ↔ 二进制 / 十六进制 / 负数补码</span></div>
        <div class="bit-row">${[7,6,5,4,3,2,1,0].map(b => `<button type="button" class="bit-btn" data-bit="${b}">0<small>bit${b}</small></button>`).join('')}</div>
        <div class="lab-out" data-bout></div>
      </div>`;
    }
    if (kind === 'pwm') {
      return `<div class="lab-box" data-lab="pwm">
        <div class="lab-title"><span>🧪 可交互实验：PWM 占空比与呼吸灯亮度</span><span data-pval style="font-family:monospace">50%</span></div>
        <div class="lab-field"><input type="range" min="0" max="100" value="50" data-prange /></div>
        <div style="display:flex;align-items:center;gap:14px;margin-top:8px;flex-wrap:wrap">
          <svg viewBox="0 0 360 70" style="flex:1;min-width:220px;max-width:520px;background:var(--surface);border:1px solid var(--border);border-radius:8px" data-psvg></svg>
          <div style="text-align:center"><div class="led-orb" data-porb></div><div style="font-size:11px;color:var(--muted)" data-ptxt>亮度 50%</div></div>
        </div>
      </div>`;
    }
    if (kind === 'adc') {
      return `<div class="lab-box" data-lab="adc">
        <div class="lab-title"><span>🧪 可交互实验：12 位 ADC 电压 → 数字换算器</span><span data-aval style="font-family:monospace">1.65V</span></div>
        <div class="lab-field"><label>引脚模拟电压 (0 ~ 3.30V)</label><input type="range" min="0" max="330" value="165" data-arange /></div>
        <div class="lab-out" data-aout></div>
      </div>`;
    }
    if (kind === 'uart') {
      return `<div class="lab-box" data-lab="uart">
        <div class="lab-title"><span>🧪 可交互实验：UART 8N1 帧波形生成器（LSB 在前！）</span></div>
        <div class="lab-grid" style="grid-template-columns:160px 1fr">
          <div class="lab-field"><label>输入 1 个字符（如 A）</label><input type="text" maxlength="1" value="A" data-uchar /></div>
          <div class="lab-out" style="margin-top:0" data-uinfo></div>
        </div>
        <svg viewBox="0 0 560 88" style="width:100%;margin-top:10px;background:var(--surface);border:1px solid var(--border);border-radius:8px" data-usvg></svg>
      </div>`;
    }
    return '';
  }

  function wireLabs(container) {
    // GPIO lab
    container.querySelectorAll('[data-lab="gpio"]').forEach(box => {
      let mode = 'out', v = 0;
      const draw = () => {
        box.querySelectorAll('[data-gmode]').forEach(b => b.classList.toggle('active', b.dataset.gmode === mode));
        const bit = box.querySelector('[data-gbit]');
        bit.textContent = v; bit.classList.toggle('on', v === 1);
        box.querySelector('[data-gvolt]').textContent = v ? '3.3V (HIGH)' : '0.0V (LOW)';
        if (mode === 'out') {
          box.querySelector('[data-regtitle]').textContent = '寄存器 ODR[5] (可写)';
          box.querySelector('[data-gcode]').textContent = `ODR[5] = ${v};`;
          box.querySelector('[data-gpin]').textContent = 'PA5 · OUT';
          box.querySelector('[data-gled-wrap]').style.display = 'block';
          box.querySelector('[data-gbtn-wrap]').style.display = 'none';
          box.querySelector('[data-gorb]').classList.toggle('on', v === 1);
          box.querySelector('[data-gled-txt]').textContent = v ? 'LED 已点亮!' : 'LED 熄灭';
        } else {
          box.querySelector('[data-regtitle]').textContent = '寄存器 IDR[0] (只读)';
          box.querySelector('[data-gcode]').textContent = `if (IDR[0] == ${v})`;
          box.querySelector('[data-gpin]').textContent = 'PA0 · IN';
          box.querySelector('[data-gled-wrap]').style.display = 'none';
          box.querySelector('[data-gbtn-wrap]').style.display = 'block';
          box.querySelector('[data-gpress]').textContent = v ? '已按下 · 点我松开' : '按下模拟按键';
          box.querySelector('[data-gbtn-txt]').textContent = v ? '已接通 3.3V (1)' : '松开 · 0V (0)';
        }
      };
      box.querySelectorAll('[data-gmode]').forEach(b => b.onclick = () => { mode = b.dataset.gmode; v = 0; draw(); });
      box.querySelector('[data-gbit]').onclick = () => { if (mode === 'out') { v ^= 1; draw(); } };
      box.querySelector('[data-gpress]').onclick = () => { if (mode === 'in') { v ^= 1; draw(); } };
      draw();
    });

    // Ohm lab
    container.querySelectorAll('[data-lab="ohm"]').forEach(box => {
      const iv = box.querySelector('[data-ov]'), inf = box.querySelector('[data-of]'), ii = box.querySelector('[data-oi]'), out = box.querySelector('[data-oout]');
      const std = [10,22,47,100,150,220,330,470,510,680,1000,2200,4700,10000];
      const draw = () => {
        const vcc = parseFloat(iv.value)||0, vf = parseFloat(inf.value)||0, ma = Math.max(0.1, parseFloat(ii.value)||0);
        const dv = vcc - vf;
        if (dv <= 0) { out.textContent = '电源电压必须大于 LED 压降才能点亮！'; return; }
        const r = dv / (ma / 1000);
        const near = std.reduce((a,b) => Math.abs(b-r)<Math.abs(a-r)?b:a);
        const p = dv * (ma / 1000);
        out.innerHTML = `电阻分压 = ${dv.toFixed(2)}V ｜ 理论阻值 R = <b>${Math.round(r)} Ω</b> ｜ 常见标准值建议：<b>${near} Ω</b> ｜ 功率 P = ${p.toFixed(3)} W (${p<0.125?'1/8W 普通贴片安全':'建议换大功率电阻!'})`;
      };
      [iv, inf, ii].forEach(el => el.oninput = draw);
      draw();
    });

    // Bits lab
    container.querySelectorAll('[data-lab="bits"]').forEach(box => {
      let val = 0xA5;
      const draw = () => {
        box.querySelectorAll('[data-bit]').forEach(btn => {
          const b = Number(btn.dataset.bit);
          const on = (val >> b) & 1;
          btn.classList.toggle('on', on === 1);
          btn.innerHTML = `${on}<small>bit${b}</small>`;
        });
        const bin = val.toString(2).padStart(8,'0');
        const hex = val.toString(16).toUpperCase().padStart(2,'0');
        const s8 = val > 127 ? val - 256 : val;
        box.querySelector('[data-bout]').innerHTML =
          `二进制: <b>0b${bin.slice(0,4)}_${bin.slice(4)}</b> ｜ 十六进制: <b>0x${hex}</b> ｜ 无符号 uint8: <b>${val}</b> ｜ 补码 int8: <b>${s8}</b>`;
      };
      box.querySelectorAll('[data-bit]').forEach(btn => btn.onclick = () => {
        val ^= (1 << Number(btn.dataset.bit)); draw();
      });
      draw();
    });

    // PWM lab
    container.querySelectorAll('[data-lab="pwm"]').forEach(box => {
      const range = box.querySelector('[data-prange]'), svg = box.querySelector('[data-psvg]');
      const draw = () => {
        const d = Number(range.value);
        box.querySelector('[data-pval]').textContent = `${d}%`;
        box.querySelector('[data-ptxt]').textContent = `亮度 ${d}% · 均值 ${(3.3*d/100).toFixed(2)}V`;
        const orb = box.querySelector('[data-porb]');
        orb.style.background = d > 0 ? `rgba(250,204,21,${Math.max(0.12, d/100)})` : 'var(--surface-2)';
        orb.style.boxShadow = d > 0 ? `0 0 ${Math.round(d*0.24)}px ${Math.round(d*0.05)}px rgba(250,204,21,${d/110})` : 'none';
        let path = '';
        const cycles = 3, cw = 110, x0 = 15, yH = 14, yL = 56;
        for (let c = 0; c < cycles; c++) {
          const sx = x0 + c * cw, hw = cw * d / 100;
          if (d === 0) path += `${c===0?'M':'L'}${sx},${yL} L${sx+cw},${yL} `;
          else if (d === 100) path += `${c===0?'M':'L'}${sx},${yH} L${sx+cw},${yH} `;
          else path += `${c===0?'M':'L'}${sx},${yL} L${sx},${yH} L${sx+hw},${yH} L${sx+hw},${yL} L${sx+cw},${yL} `;
        }
        svg.innerHTML = `<line x1="15" y1="56" x2="345" y2="56" stroke="var(--border)" stroke-dasharray="4 4"/>` +
          `<text x="6" y="18" font-size="10" fill="var(--muted)">1</text><text x="6" y="59" font-size="10" fill="var(--muted)">0</text>` +
          `<path d="${path}" fill="none" stroke="var(--primary)" stroke-width="2.5" stroke-linejoin="round"/>`;
      };
      range.oninput = draw; draw();
    });

    // ADC lab
    container.querySelectorAll('[data-lab="adc"]').forEach(box => {
      const range = box.querySelector('[data-arange]');
      const draw = () => {
        const v = Number(range.value) / 100;
        const raw = Math.round(v / 3.3 * 4095);
        const backMv = Math.round(raw * 3300 / 4095);
        box.querySelector('[data-aval]').textContent = `${v.toFixed(2)}V`;
        box.querySelector('[data-aout]').innerHTML =
          `ADC 原始值 (12位): <b>${raw}</b> / 4095 (0x${raw.toString(16).toUpperCase().padStart(3,'0')}) ｜ 反算电压: <b>${backMv} mV</b>`;
      };
      range.oninput = draw; draw();
    });

    // UART lab
    container.querySelectorAll('[data-lab="uart"]').forEach(box => {
      const inp = box.querySelector('[data-uchar]'), info = box.querySelector('[data-uinfo]'), svg = box.querySelector('[data-usvg]');
      const draw = () => {
        const ch = (inp.value || 'A')[0];
        const code = ch.charCodeAt(0) & 0xFF;
        const bits = [1, 0]; // idle, start
        for (let i = 0; i < 8; i++) bits.push((code >> i) & 1);
        bits.push(1); // stop
        const labels = ['空闲','起始','b0','b1','b2','b3','b4','b5','b6','b7','停止'];
        info.innerHTML = `字符 <b>'${escapeHtml(ch)}'</b> = <b>0x${code.toString(16).toUpperCase().padStart(2,'0')}</b> = 0b${code.toString(2).padStart(8,'0')} (先发低位 b0)`;
        const bw = 48, x0 = 16, yH = 22, yL = 58;
        let d = '', lbls = '';
        bits.forEach((b, idx) => {
          const x = x0 + idx * bw, y = b ? yH : yL;
          d += (idx === 0 ? `M${x},${y}` : `L${x},${y}`) + ` L${x+bw},${y} `;
          const color = idx === 1 ? '#ea580c' : (idx === 10 ? '#16a34a' : 'var(--muted)');
          lbls += `<line x1="${x}" y1="12" x2="${x}" y2="66" stroke="var(--border)" stroke-dasharray="2 3"/>`;
          lbls += `<text x="${x+bw/2}" y="79" font-size="11" text-anchor="middle" fill="${color}">${labels[idx]}(${b})</text>`;
        });
        svg.innerHTML = lbls + `<path d="${d}" fill="none" stroke="var(--primary)" stroke-width="2.5"/>`;
      };
      inp.oninput = draw; draw();
    });
  }

  function renderLessonCard(l, includePager) {
    const isDone = doneSet.has(l.num);
    const glossaryHtml = (l.glossary && l.glossary.length) ? `
      <h3 style="margin-top:8px;font-size:16px;border-bottom:1px solid var(--border);padding-bottom:4px">📖 名词随见随翻</h3>
      <div class="table-wrap glossary-table"><table><thead><tr><th>名词</th><th>英文 / 缩写</th><th>大白话解释</th></tr></thead><tbody>
      ${l.glossaryHtml.map(g => `<tr><td><strong>${g[0]}</strong></td><td>${g[1]}</td><td>${g[2]}</td></tr>`).join('')}
      </tbody></table></div>` : '';

    const prev = ALL_LESSONS.find(x => x.num === l.num - 1);
    const next = ALL_LESSONS.find(x => x.num === l.num + 1);
    const pager = includePager ? `
      <div class="lesson-pager">
        <button type="button" class="pager-btn" ${prev ? `onclick="window.__openLesson(${prev.num})"` : 'disabled'}>
          ← 上一课<br/><strong>${prev ? `第 ${prev.num} 课：${escapeHtml(prev.title)}` : '已经是第 1 课'}</strong>
        </button>
        <button type="button" class="pager-btn next" ${next ? `onclick="window.__openLesson(${next.num})"` : 'disabled'}>
          下一课 →<br/><strong>${next ? `第 ${next.num} 课：${escapeHtml(next.title)}` : '恭喜完成全部 100 课!'}</strong>
        </button>
      </div>` : '';

    return `<article class="card" id="lesson-${l.num}">
      <div class="lesson-meta">
        <span>${l._stage.code}</span>
        <span class="badge ${badgeClass(l.tag)}">${l.tag}</span>
        <span>约 ${l.minutes} 分钟</span>
        <button type="button" class="done-toggle ${isDone ? 'checked' : ''}" data-done-btn="${l.num}">
          ${isDone ? '✓ 已学会' : '○ 标记已学'}
        </button>
      </div>
      <h2 class="lesson-title">第 ${l.num} 课：${escapeHtml(l.title)}</h2>
      <div class="analogy-box">💡 <strong>一句话大白话：</strong>${l.analogyHtml}</div>
      ${glossaryHtml}
      ${buildLabHTML(l.lab, l.num)}
      <div class="lesson-body">${l.bodyHtml}</div>
      ${l.pitfallHtml ? `<div class="pitfall-box">⚠️ <strong>新手避坑：</strong>${l.pitfallHtml}</div>` : ''}
      ${l.quizHtml ? `<div class="quiz-box"><div>🎯 <strong>课后小题 / 面试真题：</strong>${l.quizHtml.q}</div><details><summary>点击查看参考答案</summary><div class="quiz-ans">${l.quizHtml.a}</div></details></div>` : ''}
      ${pager}
    </article>`;
  }

  function bindDoneButtons(container) {
    container.querySelectorAll('[data-done-btn]').forEach(btn => {
      btn.onclick = () => {
        const n = Number(btn.dataset.doneBtn);
        if (doneSet.has(n)) doneSet.delete(n); else doneSet.add(n);
        saveDone();
        const checked = doneSet.has(n);
        btn.classList.toggle('checked', checked);
        btn.textContent = checked ? '✓ 已学会' : '○ 标记已学';
        renderTOC();
      };
    });
  }

  function renderHome() {
    viewMode = 'home';
    const main = document.getElementById('main');
    const cntMust = ALL_LESSONS.filter(l => l.tag === '必学主干').length;
    const cntAdv  = ALL_LESSONS.filter(l => l.tag === '高薪进阶').length;
    const cntOpt  = ALL_LESSONS.filter(l => l.tag === '加分选修').length;
    const last = Number(localStorage.getItem(STORAGE_LAST) || '1');
    const lastLesson = ALL_LESSONS.find(l => l.num === last) || ALL_LESSONS[0];

    main.innerHTML = `
      <section class="card hero">
        <h1>嵌入式系统全套课程（零基础 → 入门 → 找工作 → 精通）</h1>
        <p>共 <strong>12 个阶段 · 100 课完整教程 + 5 大实战附录</strong>（环境搭建 / 速查小抄 / 20 道带答案 C 阶梯题 / 边角补充 / 90 天打卡计划）。完全离线可用，手机/平板/电脑浏览器随时打开学习。</p>
        <div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:8px">
          <button type="button" class="icon-btn" style="background:var(--primary);color:var(--primary-text);border-color:var(--primary);font-weight:700" onclick="window.__openLesson(${lastLesson.num})">▶ 继续学习：第 ${lastLesson.num} 课</button>
          <button type="button" class="icon-btn" onclick="window.__openLesson(1)">🚀 从第 1 课开始</button>
          <button type="button" class="icon-btn" onclick="window.print()">🖨️ 打印 / 存 PDF</button>
        </div>
        <div class="stat-grid">
          <div class="stat-box"><div class="stat-val">${doneSet.size} / 100</div><div class="stat-lbl">当前已学课程</div></div>
          <div class="stat-box"><div class="stat-val" style="color:var(--must-fg)">${cntMust} 课</div><div class="stat-lbl">必学主干（初级 MCU 求职）</div></div>
          <div class="stat-box"><div class="stat-val" style="color:var(--adv-fg)">${cntAdv} 课</div><div class="stat-lbl">高薪进阶（嵌入式 Linux）</div></div>
          <div class="stat-box"><div class="stat-val" style="color:var(--opt-fg)">${cntOpt} 课</div><div class="stat-lbl">加分选修（垂直赛道/内功）</div></div>
        </div>
      </section>

      <section class="card">
        <h3 style="margin-top:0">🗺️ 怎么学最稳、最快找到工作？</h3>
        <div class="table-wrap"><table>
          <thead><tr><th>里程碑</th><th>学习范围</th><th>大概周期（每天 2 小时）</th><th>对应目标</th></tr></thead>
          <tbody>
            <tr><td>入门做小作品</td><td>阶段 0～3 必学（第 1～37 课）</td><td>2～3 个月</td><td>看懂电路、会写 C、做出温控风扇</td></tr>
            <tr><td><span class="badge badge-must">里程碑 1</span></td><td>第 1～70 课主干 + 第 93～100 课</td><td>7～10 个月</td><td><strong>可投初级单片机 / MCU / RTOS 工程师</strong></td></tr>
            <tr><td><span class="badge badge-adv">里程碑 2</span></td><td>加学阶段 8（第 71～80 课）+ 项目二</td><td>12～18 个月</td><td><strong>可冲刺嵌入式 Linux / 物联网 / 中大厂</strong></td></tr>
            <tr><td><span class="badge badge-opt">长期精通</span></td><td>阶段 9～10 按兴趣选 + 职场量产实战</td><td>2～5 年</td><td>行业专家、能独立定方案带产品</td></tr>
          </tbody>
        </table></div>
        <div class="analogy-box" style="margin-bottom:0">
          <strong>新手硬件投入：</strong>前 21 课（阶段 0 和整个 C 语言）<strong>0 元</strong>，只要一台电脑！第 22 课再花 <strong>150～300 元</strong>买一套 STM32 + DAP-Link + 配件 + 万用表 + 30 元逻辑分析仪即可一路学完到求职。
        </div>
      </section>

      <section class="card">
        <h3 style="margin-top:0">🧰 5 大实战附录工具箱（装环境 / 查小抄 / 刷练习 / 补边角）</h3>
        <div class="stat-grid" style="grid-template-columns:repeat(auto-fit,minmax(230px,1fr))">
          ${APPENDICES.map(a => `<div class="stat-box" style="cursor:pointer" onclick="window.__openApp('${a.id}')">
            <div style="display:flex;justify-content:space-between;align-items:center;font-size:12px;color:var(--muted)"><span>${a.code}</span><span class="badge badge-app">${a.tag}</span></div>
            <div style="font-weight:700;margin:4px 0">${escapeHtml(a.title)}</div>
            <div style="font-size:12px;color:var(--muted)">${escapeHtml(a.desc)}</div>
          </div>`).join('')}
        </div>
      </section>

      <section class="card">
        <h3 style="margin-top:0">📚 12 阶段课程地图（点任意阶段直达）</h3>
        <div class="stat-grid" style="grid-template-columns:repeat(auto-fit,minmax(250px,1fr))">
          ${STAGES.map(s => {
            const d = s.lessons.filter(l => doneSet.has(l.num)).length;
            return `<div class="stat-box" style="cursor:pointer" onclick="window.__openLesson(${s.lessons[0].num})">
              <div style="display:flex;justify-content:space-between;font-size:12px;color:var(--muted)"><span>${s.code} · 第 ${s.lessons[0].num}～${s.lessons[s.lessons.length-1].num} 课</span><span>${d}/${s.lessons.length}</span></div>
              <div style="font-weight:700;margin:4px 0">${escapeHtml(s.title)}</div>
              <div style="font-size:12px;color:var(--muted)">${escapeHtml(s.goal)}</div>
            </div>`;
          }).join('')}
        </div>
      </section>

      <section class="card">
        <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px">
          <span style="font-size:13px;color:var(--muted)">你的打卡进度保存在当前浏览器本地，换手机/电脑前可导出备份：</span>
          <div style="display:flex;gap:8px">
            <button type="button" class="icon-btn" id="exportProgBtn">导出进度</button>
            <button type="button" class="icon-btn" id="resetProgBtn">重置进度</button>
          </div>
        </div>
      </section>
    `;

    document.getElementById('exportProgBtn').onclick = () => {
      const txt = JSON.stringify({ done: [...doneSet].sort((a,b)=>a-b) });
      navigator.clipboard?.writeText(txt).catch(()=>{});
      prompt('已尝试复制，你也可以手动保存这串进度备份：', txt);
    };
    document.getElementById('resetProgBtn').onclick = () => {
      if (confirm('确定清空所有打卡记录吗？')) {
        doneSet = new Set([1]); saveDone(); renderTOC(); renderHome();
      }
    };
    renderTOC();
    window.scrollTo({ top: 0 });
  }

  function openLesson(num, closeDrawer = false) {
    const l = ALL_LESSONS.find(x => x.num === num);
    if (!l) return;
    viewMode = 'lesson';
    activeLessonNum = num;
    try { localStorage.setItem(STORAGE_LAST, String(num)); } catch (e) {}
    const main = document.getElementById('main');
    main.innerHTML = renderLessonCard(l, true);
    bindDoneButtons(main);
    wireLabs(main);
    renderTOC();
    window.scrollTo({ top: 0, behavior: 'instant' });
    if (closeDrawer) toggleDrawer(false);
  }
  window.__openLesson = n => openLesson(n, true);

  function renderAppendixCard(a, includePager) {
    const idx = APPENDICES.findIndex(x => x.id === a.id);
    const prev = APPENDICES[idx - 1];
    const next = APPENDICES[idx + 1];
    const exHtml = (a.exercises && a.exercises.length) ? a.exercises.map(ex => `
      <div class="ex-card">
        <div class="ex-head"><span class="badge badge-app">${escapeHtml(ex.level)}</span><span>练习 ${ex.num}：${escapeHtml(ex.title)}</span></div>
        <div class="ex-desc">${ex.descHtml}</div>
        <details><summary>点击查看完整 C 参考答案（可一键复制运行）</summary>
          <div class="code-wrap" style="margin-top:8px"><div class="code-head"><span class="code-lang">C</span><button type="button" class="copy-btn" onclick="copyCode(this)">复制</button></div><pre><code>${escapeHtml(ex.code)}</code></pre></div>
        </details>
      </div>`).join('') : '';
    const pager = includePager ? `<div class="lesson-pager">
      <button type="button" class="pager-btn" ${prev ? `onclick="window.__openApp('${prev.id}')"` : 'onclick="window.__openLesson(100)"'}>
        ← 上一篇<br/><strong>${prev ? `${prev.code}：${escapeHtml(prev.title)}` : '第 100 课'}</strong>
      </button>
      <button type="button" class="pager-btn next" ${next ? `onclick="window.__openApp('${next.id}')"` : 'disabled'}>
        下一篇 →<br/><strong>${next ? `${next.code}：${escapeHtml(next.title)}` : '已是最后一篇附录!'}</strong>
      </button>
    </div>` : '';
    return `<article class="card" id="${a.id}">
      <div class="lesson-meta"><span>${a.code}</span><span class="badge badge-app">${a.tag}</span></div>
      <h2 class="lesson-title">${escapeHtml(a.title)}</h2>
      <div class="analogy-box">📌 ${escapeHtml(a.desc)}</div>
      <div class="lesson-body">${a.bodyHtml}</div>
      ${exHtml}
      ${pager}
    </article>`;
  }

  function openAppendix(id, closeDrawer = false) {
    const a = APPENDICES.find(x => x.id === id);
    if (!a) return;
    viewMode = 'appendix';
    activeAppId = id;
    const main = document.getElementById('main');
    main.innerHTML = renderAppendixCard(a, true);
    renderTOC();
    window.scrollTo({ top: 0, behavior: 'instant' });
    if (closeDrawer) toggleDrawer(false);
  }
  window.__openApp = id => openAppendix(id, true);

  function renderAllMode() {
    viewMode = 'all';
    const matched = ALL_LESSONS.filter(lessonMatches);
    const appsHtml = (currentFilter === 'all' && !searchQuery) ? APPENDICES.map(a => renderAppendixCard(a, false)).join('') : '';
    const main = document.getElementById('main');
    main.innerHTML = `<div class="card"><strong>全部展开模式</strong>：当前显示 <strong>${matched.length}</strong> 课${appsHtml ? ` + <strong>${APPENDICES.length}</strong> 篇实战附录` : ''}（可通过左侧筛选框切换，或直接 Ctrl+F / 打印 PDF）。</div>` +
      matched.map(l => renderLessonCard(l, false)).join('') + appsHtml;
    bindDoneButtons(main);
    wireLabs(main);
    renderTOC();
    window.scrollTo({ top: 0 });
  }

  // Copy code helper
  window.copyCode = btn => {
    const code = btn.closest('.code-wrap').querySelector('pre code').innerText;
    const done = () => { btn.textContent = '已复制 ✓'; setTimeout(() => btn.textContent = '复制', 1400); };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(code).then(done).catch(() => fallbackCopy(code, done));
    } else fallbackCopy(code, done);
  };
  function fallbackCopy(text, cb) {
    const ta = document.createElement('textarea');
    ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select();
    try { document.execCommand('copy'); } catch (e) {}
    ta.remove(); cb();
  }

  // Drawer
  const sidebar = document.getElementById('sidebar'), backdrop = document.getElementById('backdrop');
  function toggleDrawer(open) {
    sidebar.classList.toggle('open', open);
    backdrop.classList.toggle('open', open);
  }
  document.getElementById('menuBtn').onclick = () => toggleDrawer(!sidebar.classList.contains('open'));
  backdrop.onclick = () => toggleDrawer(false);

  document.getElementById('homeBtn').onclick = () => { renderHome(); toggleDrawer(false); };
  document.getElementById('appQuickBtn').onclick = () => { openAppendix(APPENDICES[0].id, true); };
  document.getElementById('allModeBtn').onclick = () => { renderAllMode(); toggleDrawer(false); };
  document.getElementById('themeBtn').onclick = () => applyTheme(document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark');

  document.getElementById('searchInput').oninput = e => {
    searchQuery = e.target.value.trim();
    renderTOC();
    if (viewMode === 'all') renderAllMode();
  };
  document.querySelectorAll('#filterRow .pill').forEach(p => {
    p.onclick = () => {
      document.querySelectorAll('#filterRow .pill').forEach(x => x.classList.remove('active'));
      p.classList.add('active');
      currentFilter = p.dataset.filter;
      renderTOC();
      if (viewMode === 'all') renderAllMode();
    };
  });

  // Start at home overview
  renderHome();
})();
</script>
</body>
</html>
'''


def build_html(stages, appendices):
    payload_stages = []
    for s in stages:
        ps = {
            "id": s["id"],
            "code": s["code"],
            "title": s["title"],
            "subtitle": s["subtitle"],
            "goal": s["goal"],
            "lessons": [],
        }
        for l in s["lessons"]:
            plain = re.sub(r"```[\s\S]*?```", " ", l["body"])
            plain = re.sub(r"[#*_`|>-]", " ", plain)
            plain = re.sub(r"\s+", " ", plain).strip()
            ps["lessons"].append({
                "num": l["num"],
                "title": l["title"],
                "tag": l["tag"],
                "minutes": l["minutes"],
                "done": bool(l.get("done", False)),
                "analogy": l["analogy"],
                "analogyHtml": md_inline(l["analogy"]),
                "glossary": l.get("glossary", []),
                "glossaryHtml": [[md_inline(g[0]), md_inline(g[1]), md_inline(g[2])] for g in l.get("glossary", [])],
                "bodyHtml": md_to_html(l["body"]),
                "bodyPlain": plain,
                "pitfall": l.get("pitfall", ""),
                "pitfallHtml": md_inline(l.get("pitfall", "")) if l.get("pitfall") else "",
                "quiz": l.get("quiz"),
                "quizHtml": {"q": md_inline(l["quiz"]["q"]), "a": md_inline(l["quiz"]["a"])} if l.get("quiz") else None,
                "lab": l.get("lab", ""),
            })
        payload_stages.append(ps)

    payload_apps = []
    for a in appendices:
        ex_list = []
        for ex in a.get("exercises", []):
            ex_list.append({
                "num": ex["num"],
                "level": ex["level"],
                "title": ex["title"],
                "descHtml": md_inline(ex["desc"]),
                "code": ex["code"].strip(),
            })
        plain = re.sub(r"```[\s\S]*?```", " ", a["body"]) + " " + " ".join(
            ex["title"] + " " + ex["desc"] for ex in a.get("exercises", [])
        )
        plain = re.sub(r"[#*_`|>-]", " ", plain)
        plain = re.sub(r"\s+", " ", plain).strip()
        payload_apps.append({
            "id": a["id"],
            "code": a["code"],
            "title": a["title"],
            "tag": a["tag"],
            "desc": a["desc"],
            "bodyHtml": md_to_html(a["body"]),
            "exercises": ex_list,
            "plain": plain,
        })

    json_str = json.dumps(payload_stages, ensure_ascii=False).replace("</script>", "<\\/script>").replace("</SCRIPT>", "<\\/SCRIPT>")
    app_str = json.dumps(payload_apps, ensure_ascii=False).replace("</script>", "<\\/script>").replace("</SCRIPT>", "<\\/SCRIPT>")
    return HTML_TEMPLATE.replace("__COURSE_JSON__", json_str).replace("__APPENDIX_JSON__", app_str)


def main():
    stages = load_stages()
    appendices = load_appendices()
    md_content = build_markdown(stages, appendices)
    html_content = build_html(stages, appendices)

    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write(md_content)
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(html_content)

    # Stats
    tag_counts = {}
    labs = []
    for s in stages:
        for l in s["lessons"]:
            tag_counts[l["tag"]] = tag_counts.get(l["tag"], 0) + 1
            if l.get("lab"):
                labs.append((l["num"], l["lab"]))
    ex_count = sum(len(a.get("exercises", [])) for a in appendices)

    print(f"SUCCESS: {len(stages)} stages, {sum(len(s['lessons']) for s in stages)} lessons, {len(appendices)} appendices, {ex_count} exercises")
    print("Tags:", tag_counts)
    print("Labs:", labs)
    print(f"MD  : {OUT_MD} ({len(md_content.encode('utf-8')):,} bytes)")
    print(f"HTML: {OUT_HTML} ({len(html_content.encode('utf-8')):,} bytes)")


if __name__ == "__main__":
    main()
