# -*- coding: utf-8 -*-
"""Generate complete Node.js Zero-to-Job Full-Stack Handbook in Markdown & standalone HTML."""

import html
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from lessons_part1 import STAGES_PART1, LESSONS_PART1
from lessons_part2 import STAGES_PART2, LESSONS_PART2, GLOSSARY, ROADMAP_TABLE
from appendix_data import APPENDIX_SECTIONS, FREE_RESOURCES, CHECKLIST_GROUPS
from practice_pack import ERROR_RESCUE, ENV_SETUP, MILESTONE_PROJECTS, INTERVIEW_QA

STAGES = STAGES_PART1 + STAGES_PART2
LESSONS = LESSONS_PART1 + LESSONS_PART2

assert len(STAGES) == 11, f"Expected 11 stages, got {len(STAGES)}"
assert len(LESSONS) == 74, f"Expected 74 lessons, got {len(LESSONS)}"
ids = [l["id"] for l in LESSONS]
assert ids == list(range(1, 75)), "Lesson IDs must be strictly 1..74"

MD_PATH = os.path.join(OUT_DIR, "nodejs_fullstack_complete_handbook.md")
HTML_PATH = os.path.join(OUT_DIR, "nodejs_fullstack_complete_handbook.html")
OUTLINE_PATH = os.path.join(OUT_DIR, "nodejs_fullstack_curriculum.md")


def build_markdown() -> str:
    lines = []
    lines.append(f"# Node.js 零基础到全栈就业与进阶：完整教程手册（{len(LESSONS)} 课全收录）")
    lines.append("")
    lines.append("> **使用说明**：这是一份专为**完全没写过代码的新手**准备的一站式教程手册，已把找工作所需的**全部核心、补充与高阶拓展知识**（前端、TypeScript、UI 组件库、Monorepo、数据库深度、Redis、NestJS、消息队列、第三方登录与支付回调、云存储、AI 应用/RAG/MCP、读老代码、自动化测试、Linux/Nginx/Docker/CI/CD、压测量化、性能调优、架构进阶、算法刷题与职场求职，以及选修的 K8s/分布式事务/Kafka/高可用容灾）全部收录。")
    lines.append(">")
    lines.append("> 同目录下还附带离线互动网页版 `nodejs_fullstack_complete_handbook.html`，可传到手机/平板/电脑任意浏览器打开，支持**搜索、分类筛选、进度打卡、自测答案折叠、暗黑模式与进度导入导出**。")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 一、全局学习路线与里程碑（每天 2~3 小时动手学）")
    lines.append("")
    lines.append("```text")
    lines.append("阶段零(1-6)  电脑与网络启蒙  ──>  阶段一(7-15)  JS 核心母语")
    lines.append("                                         │")
    lines.append("阶段三(24-27) TypeScript 防错  <── 阶段二(16-23) Node.js 核心原理")
    lines.append("     │")
    lines.append("     ▼")
    lines.append("阶段四(28-34) 前端 + UI/Monorepo  ──>  阶段五(35-47) 后端/DB深度/Redis/NestJS/大项目")
    lines.append("                                              │")
    lines.append("阶段七(53-59) 工程化/读老代码/部署  <── 阶段六(48-52) AI 应用/SSE/RAG/MCP")
    lines.append("     │")
    lines.append("     ▼")
    lines.append("阶段八(60-64) 多核/压测/架构进阶  ──>  阶段九(65-70) 算法/职场/简历/模拟面试")
    lines.append("                                              │")
    lines.append("阶段十(71-74, 选修) K8s / 分布式事务 / Kafka / 高可用容灾  <──┘")
    lines.append("```")
    lines.append("")
    lines.append("| 里程碑 | 对应阶段 | 你大概能做到什么 | 预计耗时 |")
    lines.append("| :--- | :--- | :--- | :--- |")
    for m, s, cap, eta in ROADMAP_TABLE:
        lines.append(f"| **{m}** | {s} | {cap} | {eta} |")
    lines.append("")
    lines.append("### 标签说明（帮你抓重点、不陷进完美大纲陷阱）")
    lines.append("")
    lines.append("- **`必学`**：找 Node.js 后端或全栈工作的核心基本盘，必须亲手敲通。")
    lines.append("- **`全栈必学`**：走全栈工程师路线必学；只投纯后端岗可做到“看懂并能配合联调”。")
    lines.append("- **`进阶加分`**：大幅提升简历含金量与薪资上限，建议主干跑通后逐个攻克。")
    lines.append("- **`工作后选修`**：零基础找第一份工作阶段只需混个脸熟，入职 1~3 年后再深入。")
    lines.append("")
    lines.append("### 求职避坑 3 条大实话")
    lines.append("")
    lines.append("1. **先上车再求完美**：零基础转行第一份工作优先瞄准 **中小厂全栈 / AI 应用开发 / 实习岗位**，拿到 1 年真实线上经验后跳槽会轻松得多。")
    lines.append("2. **动手大于一切**：每节课哪怕只有 5 行代码，也请自己敲一遍、故意改错看报错；切忌只看不敲的“假会”。")
    lines.append("3. **用真实证据说话**：上线公网网址 + 清晰 README + GIF 动图 + k6/autocannon 压测前后对比数据，是击败大量同质化简历的杀手锏。")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"## 二、课程快速目录（共 {len(STAGES)} 阶段 · {len(LESSONS)} 课）")
    lines.append("")
    for stage in STAGES:
        lines.append(f"### {stage['name']}")
        stage_lessons = [l for l in LESSONS if l["stage"] == stage["id"]]
        for l in stage_lessons:
            lines.append(f"- [ ] 第 {l['id']} 课：{l['title']}（`{l['tag']}` · {l['time']}） — [跳到本课](#lesson-{l['id']})")
        lines.append("")
    lines.append(f"- [四、零基础高频名词大白话速查表（{len(GLOSSARY)} 词）](#glossary)")
    lines.append("- [五、附篇 A~D：避坑指南、JS 面试小题、工程暗坑与 AI 守则](#appendix)")
    lines.append("- [六、附篇 E：免费权威学习资源清单](#resources)")
    lines.append(f"- [七、附篇 F：零基础到拿 Offer 通关自检表](#checklists)")
    lines.append(f"- [八、附篇 G：新手常见报错急救卡（{len(ERROR_RESCUE)} 条）](#errors)")
    lines.append(f"- [九、附篇 H：Windows / macOS / Linux 实操环境配置避坑](#env)")
    lines.append(f"- [十、附篇 I：里程碑完整可运行参考代码（{len(MILESTONE_PROJECTS)} 个）](#projects)")
    lines.append(f"- [十一、附篇 J：面试高频真题与追问速背库（{len(INTERVIEW_QA)} 题）](#interview)")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"## 三、完整 {len(LESSONS)} 课详细教程")
    lines.append("")

    for stage in STAGES:
        lines.append(f"## {stage['name']}")
        lines.append("")
        lines.append(f"> **{stage['subtitle']}**  ")
        lines.append(f"> 阶段目标：{stage['goal']}")
        lines.append("")
        for l in [x for x in LESSONS if x["stage"] == stage["id"]]:
            lines.append(f'<a id="lesson-{l["id"]}"></a>')
            lines.append("")
            lines.append(f"### 第 {l['id']} 课：{l['title']}")
            lines.append("")
            lines.append(f"**标签**：`{l['tag']}` ｜ **建议用时**：{l['time']} ｜ **关键词**：{l['sub']}")
            lines.append("")
            lines.append(f"> **生活比喻**：{l['analogy']}")
            lines.append("")
            lines.append(f"**人话精讲**：{l['explain']}")
            lines.append("")
            if l.get("terms"):
                lines.append("**本课新名词：**")
                lines.append("")
                lines.append("| 名词 | 大白话解释 |")
                lines.append("| :--- | :--- |")
                for k, v in l["terms"]:
                    lines.append(f"| **{k}** | {v} |")
                lines.append("")
            if l.get("code"):
                lines.append(f"**{l['code_title']}：**")
                lines.append("")
                lines.append(f"```{l['code_lang']}")
                lines.append(l["code"])
                lines.append("```")
                lines.append("")
            lines.append(f"**动手小任务**：{l['task']}")
            lines.append("")
            q, a = l["quiz"]
            lines.append(f"**2 分钟自测**：{q}")
            lines.append("")
            lines.append("<details>")
            lines.append("<summary>点击查看参考答案</summary>")
            lines.append("")
            lines.append(f"{a}")
            lines.append("")
            lines.append("</details>")
            lines.append("")
            lines.append("---")
            lines.append("")

    lines.append('<a id="glossary"></a>')
    lines.append("")
    lines.append(f"## 四、零基础高频名词大白话速查表（{len(GLOSSARY)} 词）")
    lines.append("")
    lines.append("| 英文 / 术语 | 中文常称 | 一句话人话 |")
    lines.append("| :--- | :--- | :--- |")
    for en, zh, desc in GLOSSARY:
        lines.append(f"| **`{en}`** | {zh} | {desc} |")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append('<a id="appendix"></a>')
    lines.append("")
    lines.append("## 五、附篇 A~D：面试与上线高频避坑指南（封版增补）")
    lines.append("")
    for sec in APPENDIX_SECTIONS:
        lines.append(f"### {sec['badge']}：{sec['title']}")
        lines.append("")
        lines.append(f"> {sec['summary']}")
        lines.append("")
        for item in sec["items"]:
            lines.append(f"#### {item['name']}")
            lines.append("")
            lines.append(f"- **生活比喻**：{item['analogy']}")
            lines.append(f"- **核心要点**：{item['detail']}")
            lines.append("")
            if item.get("code"):
                lines.append(f"**{item['code_title']}：**")
                lines.append("")
                lines.append(f"```{item['code_lang']}")
                lines.append(item["code"])
                lines.append("```")
                lines.append("")
        lines.append("---")
        lines.append("")
    lines.append('<a id="resources"></a>')
    lines.append("")
    lines.append("## 六、附篇 E：免费权威学习资源与练习平台清单")
    lines.append("")
    lines.append("| 资源名称 | 官网链接 | 适合干嘛 |")
    lines.append("| :--- | :--- | :--- |")
    for name, url, desc in FREE_RESOURCES:
        lines.append(f"| **{name}** | [{url}]({url}) | {desc} |")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append('<a id="checklists"></a>')
    lines.append("")
    lines.append("## 七、附篇 F：从零到拿 Offer 通关自检表")
    lines.append("")
    for grp in CHECKLIST_GROUPS:
        lines.append(f"### {grp['title']}")
        lines.append("")
        for it in grp["items"]:
            lines.append(f"- [ ] {it}")
        lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"## 八、附篇 G：新手常见报错急救卡（{len(ERROR_RESCUE)} 条）")
    lines.append("")
    lines.append("> 遇到红字报错别慌，按报错关键字搜索这里，照着 3 步修法走。")
    lines.append("")
    for idx, er in enumerate(ERROR_RESCUE, 1):
        lines.append(f"### {idx}. `{er['code']}`")
        lines.append("")
        lines.append(f"- **常见场景**：{er['scene']}")
        lines.append(f"- **核心原因**：{er['cause']}")
        lines.append("- **3 步修法**：")
        for s_i, step in enumerate(er["fix"], 1):
            lines.append(f"  {s_i}. {step}")
        lines.append("")
    lines.append("---")
    lines.append("")
    lines.append('<a id="env"></a>')
    lines.append("")
    lines.append("## 九、附篇 H：Windows / macOS / Linux 实操环境配置避坑")
    lines.append("")
    for sec in ENV_SETUP:
        lines.append(f"### {sec['title']}")
        lines.append("")
        lines.append(f"> {sec['desc']}")
        lines.append("")
        for st in sec["steps"]:
            lines.append(f"- {st}")
        lines.append("")
        if sec.get("code"):
            lines.append(f"**{sec['code_title']}：**")
            lines.append("")
            lines.append(f"```{sec['code_lang']}")
            lines.append(sec["code"])
            lines.append("```")
            lines.append("")
    lines.append("---")
    lines.append("")
    lines.append('<a id="projects"></a>')
    lines.append("")
    lines.append(f"## 十、附篇 I：里程碑完整可运行参考代码（{len(MILESTONE_PROJECTS)} 个）")
    lines.append("")
    lines.append("> 学到对应课程时先自己动手写一遍，卡住了再对照下面完整可跑的参考实现！")
    lines.append("")
    for proj in MILESTONE_PROJECTS:
        lines.append(f"### {proj['title']}（{proj['lesson_ref']}）")
        lines.append("")
        lines.append(f"- **练习目标**：{proj['goal']}")
        lines.append(f"- **运行方式**：`{proj['run_cmd']}`")
        lines.append("")
        lines.append(f"```{proj['lang']}")
        lines.append(proj["code"])
        lines.append("```")
        lines.append("")
    lines.append("---")
    lines.append("")
    lines.append('<a id="interview"></a>')
    lines.append("")
    lines.append(f"## 十一、附篇 J：面试高频真题与追问速背库（{len(INTERVIEW_QA)} 题）")
    lines.append("")
    for cat, q, a, follow in INTERVIEW_QA:
        lines.append(f"### [{cat}] {q}")
        lines.append("")
        lines.append("<details>")
        lines.append("<summary>点击查看口述答法与面试官追问</summary>")
        lines.append("")
        lines.append(f"**核心答法**：{a}")
        lines.append("")
        lines.append(f"**{follow}**")
        lines.append("")
        lines.append("</details>")
        lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 十二、终极封版寄语：现在就停止囤资料，开始敲第一行代码！")
    lines.append("")
    lines.append(f"这份手册已经包含 **{len(STAGES)} 阶段 · {len(LESSONS)} 课 + {len(GLOSSARY)} 词速查 + 附篇 A~F（避坑/资源/自检） + {len(ERROR_RESCUE)} 条报错急救 + 环境指南 + {len(MILESTONE_PROJECTS)} 个完整可运行参考代码 + {len(INTERVIEW_QA)} 道面试真题与追问**。第 71~74 课留作工作后选修拓展——现在就可以打开你的终端，跑起第一个 `.js` 文件了！")
    lines.append("")
    return "\n".join(lines)


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Node.js 零基础到全栈就业完整教程手册（74 课全收录）</title>
<style>
  :root {
    --bg: #f6f7f9;
    --surface: #ffffff;
    --surface-2: #f0f2f6;
    --text: #1c2431;
    --muted: #5a6679;
    --border: #e2e7ef;
    --accent: #0f766e;
    --accent-soft: #e6f4f1;
    --accent-hover: #0d625c;
    --code-bg: #1e2430;
    --code-text: #e6edf3;
    --warn-bg: #fff8e6;
    --warn-border: #f0c14b;
    --warn-text: #6a4d00;
    --tag-core-bg: #e6f4f1;
    --tag-core-fg: #0f766e;
    --tag-fs-bg: #e8f0fe;
    --tag-fs-fg: #1d4ed8;
    --tag-adv-bg: #f3e8ff;
    --tag-adv-fg: #7e22ce;
    --tag-opt-bg: #eef1f5;
    --tag-opt-fg: #4b5563;
    --shadow: 0 2px 10px rgba(15, 23, 42, 0.05);
    --sidebar-w: 300px;
    --topbar-h: 60px;
  }
  [data-theme="dark"] {
    --bg: #0f141c;
    --surface: #171e2a;
    --surface-2: #1f2837;
    --text: #e6ebf2;
    --muted: #98a6b9;
    --border: #2a3446;
    --accent: #2dd4bf;
    --accent-soft: rgba(45, 212, 191, 0.14);
    --accent-hover: #5eead4;
    --code-bg: #0b0f16;
    --code-text: #e6edf3;
    --warn-bg: rgba(245, 180, 60, 0.12);
    --warn-border: #d99b26;
    --warn-text: #f7d992;
    --tag-core-bg: rgba(45, 212, 191, 0.14);
    --tag-core-fg: #5eead4;
    --tag-fs-bg: rgba(96, 165, 250, 0.16);
    --tag-fs-fg: #93c5fd;
    --tag-adv-bg: rgba(192, 132, 252, 0.16);
    --tag-adv-fg: #d8b4fe;
    --tag-opt-bg: rgba(148, 163, 184, 0.18);
    --tag-opt-fg: #cbd5e1;
    --shadow: 0 4px 16px rgba(0, 0, 0, 0.35);
  }
  * { box-sizing: border-box; }
  html, body {
    margin: 0;
    padding: 0;
    background: var(--bg);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", "Hiragino Sans GB", sans-serif;
    line-height: 1.7;
    -webkit-font-smoothing: antialiased;
  }
  a { color: var(--accent); text-decoration: none; }
  a:hover { text-decoration: underline; }
  button {
    font-family: inherit;
    cursor: pointer;
    border: none;
    background: none;
    color: inherit;
  }

  /* Topbar */
  .topbar {
    position: fixed;
    top: 0; left: 0; right: 0;
    height: var(--topbar-h);
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 0 16px;
    z-index: 40;
    box-shadow: var(--shadow);
  }
  .menu-btn {
    width: 38px; height: 38px;
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    background: var(--surface-2);
    font-size: 18px;
    flex-shrink: 0;
  }
  .brand {
    display: flex;
    align-items: center;
    gap: 8px;
    font-weight: 700;
    font-size: 15px;
    white-space: nowrap;
  }
  .brand-dot {
    width: 10px; height: 10px;
    border-radius: 50%;
    background: var(--accent);
    display: inline-block;
  }
  .search-wrap {
    flex: 1;
    max-width: 440px;
    position: relative;
  }
  .search-wrap input {
    width: 100%;
    height: 36px;
    padding: 0 12px 0 34px;
    border-radius: 10px;
    border: 1px solid var(--border);
    background: var(--surface-2);
    color: var(--text);
    font-size: 14px;
    outline: none;
    transition: border-color .15s;
  }
  .search-wrap input:focus { border-color: var(--accent); background: var(--surface); }
  .search-icon {
    position: absolute;
    left: 11px; top: 50%;
    transform: translateY(-50%);
    color: var(--muted);
    font-size: 13px;
    pointer-events: none;
  }
  .top-actions {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-left: auto;
  }
  .progress-pill {
    display: flex;
    align-items: center;
    gap: 8px;
    background: var(--accent-soft);
    color: var(--accent);
    padding: 5px 12px;
    border-radius: 999px;
    font-size: 13px;
    font-weight: 600;
    white-space: nowrap;
  }
  .progress-mini-bar {
    width: 56px; height: 6px;
    border-radius: 999px;
    background: rgba(15, 118, 110, 0.2);
    overflow: hidden;
  }
  [data-theme="dark"] .progress-mini-bar { background: rgba(45, 212, 191, 0.22); }
  .progress-mini-fill {
    height: 100%;
    width: 0%;
    background: var(--accent);
    transition: width .25s ease;
  }
  .icon-btn {
    height: 36px;
    padding: 0 10px;
    border-radius: 10px;
    background: var(--surface-2);
    font-size: 13px;
    font-weight: 600;
    display: flex; align-items: center; gap: 4px;
    white-space: nowrap;
  }
  .icon-btn:hover { border-color: var(--accent); filter: brightness(0.97); }

  /* Layout */
  .sidebar {
    position: fixed;
    top: var(--topbar-h);
    left: 0;
    bottom: 0;
    width: var(--sidebar-w);
    background: var(--surface);
    border-right: 1px solid var(--border);
    overflow-y: auto;
    padding: 12px 10px 40px;
    z-index: 30;
    transition: transform .22s ease;
  }
  .sidebar.collapsed { transform: translateX(-100%); }
  .backdrop {
    display: none;
    position: fixed;
    inset: var(--topbar-h) 0 0 0;
    background: rgba(0,0,0,0.4);
    z-index: 25;
  }
  .nav-tabs {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 4px;
    margin-bottom: 12px;
  }
  .nav-tab {
    padding: 7px 3px;
    border-radius: 8px;
    font-size: 12px;
    font-weight: 600;
    background: var(--surface-2);
    color: var(--muted);
    text-align: center;
  }
  .nav-tab.active {
    background: var(--accent);
    color: #fff;
  }
  [data-theme="dark"] .nav-tab.active { color: #0b1615; }
  .filter-row {
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
    margin-bottom: 12px;
    padding: 0 2px;
  }
  .chip {
    font-size: 12px;
    padding: 3px 9px;
    border-radius: 999px;
    background: var(--surface-2);
    color: var(--muted);
    border: 1px solid transparent;
  }
  .chip.active {
    background: var(--accent-soft);
    color: var(--accent);
    border-color: var(--accent);
    font-weight: 600;
  }
  .stage-group { margin-bottom: 10px; }
  .stage-header {
    width: 100%;
    text-align: left;
    padding: 7px 8px;
    border-radius: 8px;
    font-size: 12.5px;
    font-weight: 700;
    color: var(--text);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
  }
  .stage-header:hover { background: var(--surface-2); }
  .stage-count {
    font-size: 11px;
    color: var(--muted);
    font-weight: 600;
    flex-shrink: 0;
  }
  .lesson-list { padding-left: 4px; margin-top: 2px; }
  .lesson-link {
    display: flex;
    align-items: center;
    gap: 7px;
    width: 100%;
    text-align: left;
    padding: 5px 8px;
    border-radius: 7px;
    font-size: 12.5px;
    color: var(--muted);
    line-height: 1.35;
    margin-bottom: 2px;
  }
  .lesson-link:hover { background: var(--surface-2); color: var(--text); }
  .lesson-link.active {
    background: var(--accent-soft);
    color: var(--accent);
    font-weight: 600;
  }
  .check-dot {
    width: 14px; height: 14px;
    border-radius: 4px;
    border: 1.5px solid var(--border);
    flex-shrink: 0;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 10px;
    color: #fff;
  }
  .lesson-link.done .check-dot {
    background: var(--accent);
    border-color: var(--accent);
  }
  .lesson-link.done .lesson-link-title {
    text-decoration: line-through;
    opacity: 0.72;
  }
  .lesson-num {
    font-size: 11px;
    color: var(--muted);
    min-width: 22px;
    font-variant-numeric: tabular-nums;
  }

  /* Main */
  .main {
    margin-top: var(--topbar-h);
    margin-left: var(--sidebar-w);
    padding: 28px 28px 80px;
    transition: margin-left .22s ease;
    min-height: calc(100vh - var(--topbar-h));
  }
  .main.expanded { margin-left: 0; }
  .container {
    max-width: 880px;
    margin: 0 auto;
  }

  /* Cards */
  .hero {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 26px 28px;
    margin-bottom: 20px;
    box-shadow: var(--shadow);
  }
  .hero h1 {
    margin: 0 0 10px;
    font-size: 26px;
    line-height: 1.3;
  }
  .hero p { margin: 0 0 14px; color: var(--muted); font-size: 15px; }
  .hero-stats {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 10px;
    margin-top: 14px;
  }
  .stat-box {
    background: var(--surface-2);
    border-radius: 12px;
    padding: 12px 14px;
  }
  .stat-box .num { font-size: 22px; font-weight: 800; color: var(--accent); }
  .stat-box .lbl { font-size: 12.5px; color: var(--muted); }

  .card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 24px 26px;
    margin-bottom: 18px;
    box-shadow: var(--shadow);
  }
  .card h2 { margin: 0 0 12px; font-size: 19px; }

  /* Roadmap table */
  .table-wrap { overflow-x: auto; }
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 14px;
  }
  th, td {
    text-align: left;
    padding: 10px 12px;
    border-bottom: 1px solid var(--border);
    vertical-align: top;
  }
  th {
    background: var(--surface-2);
    font-weight: 700;
    font-size: 13px;
    white-space: nowrap;
  }
  tr:last-child td { border-bottom: none; }

  /* Tags */
  .tag {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 700;
  }
  .tag-core { background: var(--tag-core-bg); color: var(--tag-core-fg); }
  .tag-fs { background: var(--tag-fs-bg); color: var(--tag-fs-fg); }
  .tag-adv { background: var(--tag-adv-bg); color: var(--tag-adv-fg); }
  .tag-opt { background: var(--tag-opt-bg); color: var(--tag-opt-fg); }

  /* Lesson detail */
  .lesson-meta {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    font-size: 13px;
    color: var(--muted);
    margin-bottom: 8px;
  }
  .lesson-title {
    margin: 4px 0 6px;
    font-size: 26px;
    line-height: 1.3;
  }
  .lesson-sub {
    color: var(--muted);
    font-size: 14px;
    margin: 0 0 18px;
  }
  .callout-analogy {
    background: var(--warn-bg);
    border-left: 4px solid var(--warn-border);
    color: var(--warn-text);
    padding: 14px 16px;
    border-radius: 10px;
    margin: 14px 0 18px;
    font-size: 15px;
  }
  .section-label {
    font-size: 13px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    color: var(--accent);
    margin: 22px 0 8px;
  }
  .explain-text {
    font-size: 15.5px;
    margin: 0;
  }
  .terms-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 10px;
  }
  .term-item {
    background: var(--surface-2);
    border-radius: 10px;
    padding: 11px 13px;
  }
  .term-item strong {
    display: block;
    font-size: 13.5px;
    color: var(--text);
    margin-bottom: 3px;
  }
  .term-item span { font-size: 13px; color: var(--muted); }

  /* Code block */
  .code-box {
    background: var(--code-bg);
    color: var(--code-text);
    border-radius: 12px;
    overflow: hidden;
    margin-top: 8px;
  }
  .code-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 14px;
    background: rgba(255,255,255,0.06);
    font-size: 12.5px;
    color: #9fb0c7;
  }
  .copy-btn {
    background: rgba(255,255,255,0.1);
    color: #e6edf3;
    padding: 3px 10px;
    border-radius: 6px;
    font-size: 12px;
  }
  .copy-btn:hover { background: rgba(255,255,255,0.2); }
  pre {
    margin: 0;
    padding: 14px 16px;
    overflow-x: auto;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace;
    font-size: 13.5px;
    line-height: 1.6;
  }

  .task-box {
    background: var(--accent-soft);
    border-radius: 12px;
    padding: 13px 16px;
    font-size: 14.5px;
  }
  .quiz-box {
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 14px 16px;
    background: var(--surface-2);
  }
  .quiz-q { font-weight: 600; font-size: 14.5px; margin: 0 0 10px; }
  .quiz-toggle {
    background: var(--surface);
    border: 1px solid var(--border);
    padding: 6px 12px;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 600;
  }
  .quiz-toggle:hover { border-color: var(--accent); color: var(--accent); }
  .quiz-a {
    margin-top: 10px;
    padding-top: 10px;
    border-top: 1px dashed var(--border);
    font-size: 14.5px;
    display: none;
  }
  .quiz-a.open { display: block; }

  .lesson-footer {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    margin-top: 24px;
    padding-top: 18px;
    border-top: 1px solid var(--border);
  }
  .btn-primary {
    background: var(--accent);
    color: #fff;
    padding: 10px 18px;
    border-radius: 10px;
    font-size: 14px;
    font-weight: 700;
  }
  [data-theme="dark"] .btn-primary { color: #091716; }
  .btn-primary:hover { background: var(--accent-hover); }
  .btn-primary.done {
    background: var(--surface-2);
    color: var(--accent);
    border: 1.5px solid var(--accent);
  }
  .btn-secondary {
    background: var(--surface-2);
    color: var(--text);
    padding: 9px 14px;
    border-radius: 10px;
    font-size: 13.5px;
    font-weight: 600;
  }
  .btn-secondary:hover { filter: brightness(0.95); }
  .btn-secondary:disabled { opacity: 0.4; cursor: not-allowed; }

  .stage-list-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
    gap: 12px;
  }
  .stage-mini-card {
    background: var(--surface-2);
    border-radius: 12px;
    padding: 14px 16px;
    cursor: pointer;
    border: 1px solid transparent;
    transition: border-color .15s, transform .15s;
    text-align: left;
  }
  .stage-mini-card:hover { border-color: var(--accent); transform: translateY(-1px); }
  .stage-mini-card h4 { margin: 0 0 6px; font-size: 14.5px; color: var(--text); }
  .stage-mini-card p { margin: 0; font-size: 12.5px; color: var(--muted); }
  .stage-mini-meta { margin-top: 8px; font-size: 12px; color: var(--accent); font-weight: 600; }

  .search-hit {
    display: block;
    width: 100%;
    text-align: left;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 10px;
  }
  .search-hit:hover { border-color: var(--accent); }
  .search-hit h4 { margin: 4px 0; font-size: 15.5px; }
  .search-hit p { margin: 0; font-size: 13.5px; color: var(--muted); }

  .glossary-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: 12px;
  }
  .gloss-card {
    background: var(--surface-2);
    border-radius: 12px;
    padding: 13px 15px;
  }
  .gloss-en { font-weight: 800; color: var(--accent); font-size: 14.5px; }
  .gloss-zh { font-size: 12.5px; color: var(--muted); margin-left: 6px; }
  .gloss-desc { font-size: 13.5px; margin-top: 5px; }

  .toast {
    position: fixed;
    bottom: 22px;
    left: 50%;
    transform: translateX(-50%) translateY(20px);
    background: #1c2431;
    color: #fff;
    padding: 9px 18px;
    border-radius: 999px;
    font-size: 13.5px;
    opacity: 0;
    pointer-events: none;
    transition: opacity .2s, transform .2s;
    z-index: 60;
  }
  .toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }

  .tools-row {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 12px;
  }
  .inline-code {
    background: var(--surface-2);
    border: 1px solid var(--border);
    padding: 1px 5px;
    border-radius: 5px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 0.9em;
  }
  .pitfall-item {
    border-top: 1px solid var(--border);
    padding-top: 16px;
    margin-top: 16px;
  }
  .pitfall-item:first-of-type { border-top: none; padding-top: 4px; margin-top: 8px; }
  .pitfall-item h3 { margin: 0 0 8px; font-size: 16.5px; }
  .pitfall-meta {
    background: var(--warn-bg);
    border-left: 3px solid var(--warn-border);
    color: var(--warn-text);
    padding: 9px 12px;
    border-radius: 8px;
    font-size: 14px;
    margin-bottom: 8px;
  }
  .check-item {
    display: flex;
    align-items: flex-start;
    gap: 10px;
    padding: 8px 10px;
    border-radius: 9px;
    cursor: pointer;
    font-size: 14.5px;
  }
  .check-item:hover { background: var(--surface-2); }
  .check-item input {
    margin-top: 5px;
    width: 16px; height: 16px;
    accent-color: var(--accent);
    flex-shrink: 0;
  }
  .check-item.checked span {
    text-decoration: line-through;
    color: var(--muted);
  }
  .sub-tabs {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 10px;
  }
  .sub-tab {
    padding: 7px 14px;
    border-radius: 999px;
    background: var(--surface-2);
    color: var(--muted);
    font-size: 13.5px;
    font-weight: 600;
    border: 1px solid var(--border);
  }
  .sub-tab.active {
    background: var(--accent);
    color: #fff;
    border-color: var(--accent);
  }
  [data-theme="dark"] .sub-tab.active { color: #091716; }
  .error-title {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 13.5px;
    background: rgba(220, 38, 38, 0.1);
    color: #b91c1c;
    padding: 7px 11px;
    border-radius: 8px;
    border-left: 3px solid #dc2626;
    word-break: break-word;
    margin-bottom: 10px;
  }
  [data-theme="dark"] .error-title {
    background: rgba(248, 113, 113, 0.14);
    color: #fca5a5;
    border-left-color: #f87171;
  }
  .fix-list { margin: 6px 0 0; padding-left: 20px; font-size: 14.5px; }
  .fix-list li { margin-bottom: 4px; }
  .qa-card {
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 12px;
    background: var(--surface);
  }
  .qa-follow {
    margin-top: 8px;
    padding: 8px 11px;
    background: var(--accent-soft);
    border-radius: 8px;
    font-size: 13.5px;
  }

  /* Responsive */
  @media (max-width: 900px) {
    .sidebar { transform: translateX(-100%); box-shadow: 4px 0 24px rgba(0,0,0,0.2); }
    .sidebar.open { transform: translateX(0); }
    .backdrop.show { display: block; }
    .main { margin-left: 0; padding: 18px 14px 70px; }
    .brand-text { display: none; }
    .progress-mini-bar { display: none; }
    .lesson-title { font-size: 22px; }
    .card, .hero { padding: 18px 16px; }
  }

  /* Print */
  @media print {
    .topbar, .sidebar, .backdrop, .lesson-footer, .quiz-toggle, .copy-btn, .toast { display: none !important; }
    .main { margin: 0 !important; padding: 0 !important; }
    .quiz-a { display: block !important; }
    .card, .hero { box-shadow: none; break-inside: avoid; }
  }
</style>
</head>
<body>

<header class="topbar">
  <button class="menu-btn" id="menuBtn" title="展开/收起目录" aria-label="目录">☰</button>
  <div class="brand">
    <span class="brand-dot"></span>
    <span class="brand-text">Node.js 零基础手册</span>
  </div>
  <div class="search-wrap">
    <span class="search-icon">🔍</span>
    <input type="text" id="searchInput" placeholder="搜索课程、名词或代码（如 Redis、跨域、async）..." autocomplete="off" />
  </div>
  <div class="top-actions">
    <div class="progress-pill" title="已学完进度">
      <div class="progress-mini-bar"><div class="progress-mini-fill" id="progressMiniFill"></div></div>
      <span id="progressText">0/74</span>
    </div>
    <button class="icon-btn" id="themeBtn" title="切换明暗主题">🌙</button>
  </div>
</header>

<div class="backdrop" id="backdrop"></div>

<aside class="sidebar" id="sidebar">
  <div class="nav-tabs">
    <button class="nav-tab active" data-tab="overview">总览</button>
    <button class="nav-tab" data-tab="lessons">74课</button>
    <button class="nav-tab" data-tab="appendix">避坑</button>
    <button class="nav-tab" data-tab="practice">实操</button>
    <button class="nav-tab" data-tab="glossary">词典</button>
  </div>
  <div class="filter-row" id="filterRow">
    <button class="chip active" data-tag="all">全部</button>
    <button class="chip" data-tag="必学">必学</button>
    <button class="chip" data-tag="全栈必学">全栈必学</button>
    <button class="chip" data-tag="进阶加分">进阶加分</button>
    <button class="chip" data-tag="工作后选修">选修</button>
    <button class="chip" data-tag="undone">未学</button>
  </div>
  <div id="sidebarContent"></div>
</aside>

<main class="main" id="main">
  <div class="container" id="content"></div>
</main>

<div class="toast" id="toast"></div>
<input type="file" id="importFile" accept=".json" style="display:none" />

<script>
const STAGES = __STAGES_JSON__;
const LESSONS = __LESSONS_JSON__;
const GLOSSARY = __GLOSSARY_JSON__;
const ROADMAP = __ROADMAP_JSON__;
const APPENDIX = __APPENDIX_JSON__;
const RESOURCES = __RESOURCES_JSON__;
const CHECKLISTS = __CHECKLISTS_JSON__;
const ERRORS = __ERRORS_JSON__;
const ENV_SETUP = __ENV_JSON__;
const PROJECTS = __PROJECTS_JSON__;
const INTERVIEWS = __INTERVIEWS_JSON__;

const STORAGE_KEY = "nodejs_handbook_done_v1";
const CHECK_KEY = "nodejs_handbook_checks_v1";
const THEME_KEY = "nodejs_handbook_theme_v1";

let doneSet = new Set();
try {
  const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
  if (Array.isArray(saved)) doneSet = new Set(saved);
} catch {}

let checkSet = new Set();
try {
  const savedC = JSON.parse(localStorage.getItem(CHECK_KEY) || "[]");
  if (Array.isArray(savedC)) checkSet = new Set(savedC);
} catch {}

function saveChecks() {
  localStorage.setItem(CHECK_KEY, JSON.stringify([...checkSet]));
}
function fmtInline(s) {
  return esc(s)
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/`([^`]+)`/g, '<code class="inline-code">$1</code>');
}
function copyText(text) {
  if (navigator.clipboard) {
    navigator.clipboard.writeText(text).then(() => toast("已复制到剪贴板！"));
  } else {
    const ta = document.createElement("textarea");
    ta.value = text; document.body.appendChild(ta); ta.select();
    document.execCommand("copy"); ta.remove();
    toast("已复制到剪贴板！");
  }
}

let state = {
  view: "overview", // overview | lesson | appendix | practice | glossary | search
  activeLessonId: 1,
  practiceTab: "errors", // errors | env | projects | interview
  qaCat: "全部",
  tagFilter: "all",
  search: "",
  openStages: new Set(STAGES.map(s => s.id)),
};

function saveDone() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify([...doneSet]));
  updateProgressUI();
}
function esc(s) {
  return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
}
function tagClass(tag) {
  if (tag === "必学") return "tag-core";
  if (tag === "全栈必学") return "tag-fs";
  if (tag === "进阶加分") return "tag-adv";
  return "tag-opt";
}
function toast(msg) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.add("show");
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => el.classList.remove("show"), 2000);
}
function updateProgressUI() {
  const count = doneSet.size;
  const total = LESSONS.length;
  document.getElementById("progressText").textContent = `${count}/${total}`;
  document.getElementById("progressMiniFill").style.width = `${Math.round((count / total) * 100)}%`;
}

function isMobile() { return window.innerWidth <= 900; }
function closeMobileSidebar() {
  document.getElementById("sidebar").classList.remove("open");
  document.getElementById("backdrop").classList.remove("show");
}

function matchesFilter(l) {
  if (state.tagFilter === "undone") return !doneSet.has(l.id);
  if (state.tagFilter !== "all" && l.tag !== state.tagFilter) return false;
  return true;
}

function renderSidebar() {
  document.querySelectorAll(".nav-tab").forEach(btn => {
    const t = btn.dataset.tab;
    btn.classList.toggle("active", (t === "lessons" && state.view === "lesson") || t === state.view);
  });
  document.querySelectorAll(".chip").forEach(ch => {
    ch.classList.toggle("active", ch.dataset.tag === state.tagFilter);
  });

  const wrap = document.getElementById("sidebarContent");
  const filterRow = document.getElementById("filterRow");
  filterRow.style.display = "flex";

  let html = "";
  for (const stage of STAGES) {
    const allStageLessons = LESSONS.filter(l => l.stage === stage.id);
    const visible = allStageLessons.filter(matchesFilter);
    if (!visible.length) continue;
    const doneInStage = allStageLessons.filter(l => doneSet.has(l.id)).length;
    const isOpen = state.openStages.has(stage.id);
    html += `<div class="stage-group">
      <button class="stage-header" data-stage="${stage.id}">
        <span>${isOpen ? "▾" : "▸"} 阶段 ${stage.id}：${esc(stage.name.split("：")[1])}</span>
        <span class="stage-count">${doneInStage}/${allStageLessons.length}</span>
      </button>`;
    if (isOpen) {
      html += `<div class="lesson-list">`;
      for (const l of visible) {
        const isDone = doneSet.has(l.id);
        const isActive = state.view === "lesson" && state.activeLessonId === l.id;
        html += `<button class="lesson-link ${isDone ? "done" : ""} ${isActive ? "active" : ""}" data-lesson="${l.id}">
          <span class="check-dot">${isDone ? "✓" : ""}</span>
          <span class="lesson-num">${String(l.id).padStart(2, "0")}</span>
          <span class="lesson-link-title">${esc(l.title)}</span>
        </button>`;
      }
      html += `</div>`;
    }
    html += `</div>`;
  }
  wrap.innerHTML = html || `<p style="padding:12px;color:var(--muted);font-size:13px;">当前筛选下没有课程啦 🎉</p>`;

  wrap.querySelectorAll(".stage-header").forEach(btn => {
    btn.addEventListener("click", () => {
      const id = Number(btn.dataset.stage);
      if (state.openStages.has(id)) state.openStages.delete(id);
      else state.openStages.add(id);
      renderSidebar();
    });
  });
  wrap.querySelectorAll(".lesson-link").forEach(btn => {
    btn.addEventListener("click", () => {
      openLesson(Number(btn.dataset.lesson));
      if (isMobile()) closeMobileSidebar();
    });
  });
}

function renderOverview() {
  const doneCount = doneSet.size;
  const pct = Math.round((doneCount / LESSONS.length) * 100);
  const nextUndone = LESSONS.find(l => !doneSet.has(l.id)) || LESSONS[0];
  const coreCount = LESSONS.filter(l => l.tag === "必学").length;
  const fsCount = LESSONS.filter(l => l.tag === "全栈必学").length;
  const advCount = LESSONS.filter(l => l.tag === "进阶加分").length;
  const optCount = LESSONS.filter(l => l.tag === "工作后选修").length;

  let stagesHtml = STAGES.map(s => {
    const ls = LESSONS.filter(l => l.stage === s.id);
    const d = ls.filter(l => doneSet.has(l.id)).length;
    return `<button class="stage-mini-card" data-jump-stage="${s.id}">
      <h4>${esc(s.name)}</h4>
      <p>${esc(s.goal)}</p>
      <div class="stage-mini-meta">第 ${ls[0].id}~${ls[ls.length-1].id} 课 · 已完成 ${d}/${ls.length}</div>
    </button>`;
  }).join("");

  let roadRows = ROADMAP.map(r => `<tr>
    <td><strong>${esc(r[0])}</strong></td>
    <td>${esc(r[1])}</td>
    <td>${esc(r[2])}</td>
    <td style="white-space:nowrap">${esc(r[3])}</td>
  </tr>`).join("");

  document.getElementById("content").innerHTML = `
    <div class="hero">
      <h1>Node.js 零基础到全栈就业与进阶</h1>
      <p>一份真正给<strong>完全没写过代码的新手</strong>看的离线互动手册。已完整收录前端、TypeScript、数据库深度、Redis、NestJS、消息队列、第三方登录/支付回调、云存储、AI/RAG/MCP、读老代码、自动化测试、Linux/Docker 部署、压测量化、架构进阶、算法求职，以及选修的 K8s/分布式事务/Kafka/高可用容灾。</p>
      <div class="tools-row">
        <button class="btn-primary" id="continueBtn">▶ ${doneCount === 0 ? "从第 1 课开始学习" : `继续第 ${nextUndone.id} 课：${esc(nextUndone.title)}`}</button>
        <button class="btn-secondary" id="goErrorsBtn">🚨 报错急救卡</button>
        <button class="btn-secondary" id="goEnvBtn">💻 环境配置</button>
        <button class="btn-secondary" id="goProjectsBtn">🧩 完整参考代码</button>
        <button class="btn-secondary" id="goInterviewBtn">🎯 面试 30 题</button>
        <button class="btn-secondary" id="goAppendixBtn">🧯 避坑附篇</button>
        <button class="btn-secondary" id="goGlossaryBtn">📖 名词词典</button>
        <button class="btn-secondary" id="exportBtn">💾 导出进度</button>
        <button class="btn-secondary" id="importBtn">📂 导入进度</button>
      </div>
      <div class="hero-stats">
        <div class="stat-box"><div class="num">${doneCount} / ${LESSONS.length}</div><div class="lbl">学习进度（${pct}%）</div></div>
        <div class="stat-box"><div class="num">${coreCount}</div><div class="lbl">核心必学课</div></div>
        <div class="stat-box"><div class="num">${fsCount}</div><div class="lbl">全栈必学课</div></div>
        <div class="stat-box"><div class="num">${advCount}</div><div class="lbl">进阶加分课</div></div>
        <div class="stat-box"><div class="num">${optCount}</div><div class="lbl">工作后选修</div></div>
      </div>
    </div>

    <div class="card">
      <h2>学习里程碑与求职参考时间（每天 2~3 小时动手学）</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>里程碑</th><th>对应阶段</th><th>你能做到什么</th><th>预计耗时</th></tr></thead>
          <tbody>${roadRows}</tbody>
        </table>
      </div>
    </div>

    <div class="card">
      <h2>${STAGES.length} 个学习阶段地图（点击进入）</h2>
      <div class="stage-list-grid">${stagesHtml}</div>
    </div>

    <div class="card">
      <h2>零基础防踩坑 3 句大实话</h2>
      <ul style="margin:0;padding-left:20px;font-size:14.5px;">
        <li><strong>先上车再求完美</strong>：零基础转行第一份工作优先瞄准 <strong>中小厂全栈 / AI 应用开发 / 实习岗位</strong>，先攒 1 年真实项目经验。</li>
        <li><strong>动手大于一切</strong>：每课代码哪怕只有 5 行，也请亲手敲一遍、故意改错看报错，别陷入“只看不敲的假会”。</li>
        <li><strong>随时随地查看</strong>：这份 HTML 文件<strong>零外部依赖、完全离线可用</strong>，直接发到微信收藏/网盘/手机浏览器就能看，进度自动保存在当前设备浏览器里（换设备可用上方导出/导入）。</li>
      </ul>
    </div>
  `;

  document.getElementById("continueBtn").addEventListener("click", () => openLesson(nextUndone.id));
  document.getElementById("goErrorsBtn").addEventListener("click", () => openPractice("errors"));
  document.getElementById("goEnvBtn").addEventListener("click", () => openPractice("env"));
  document.getElementById("goProjectsBtn").addEventListener("click", () => openPractice("projects"));
  document.getElementById("goInterviewBtn").addEventListener("click", () => openPractice("interview"));
  document.getElementById("goAppendixBtn").addEventListener("click", () => { state.view = "appendix"; location.hash = "appendix"; render(); window.scrollTo({ top: 0 }); });
  document.getElementById("goGlossaryBtn").addEventListener("click", () => { state.view = "glossary"; location.hash = "glossary"; render(); window.scrollTo({ top: 0 }); });
  document.getElementById("exportBtn").addEventListener("click", exportProgress);
  document.getElementById("importBtn").addEventListener("click", () => document.getElementById("importFile").click());
  document.querySelectorAll("[data-jump-stage]").forEach(el => {
    el.addEventListener("click", () => {
      const sid = Number(el.dataset.jumpStage);
      state.openStages.add(sid);
      const first = LESSONS.find(l => l.stage === sid);
      if (first) openLesson(first.id);
    });
  });
}

function renderLesson(id) {
  const l = LESSONS.find(x => x.id === id);
  if (!l) return;
  const stage = STAGES.find(s => s.id === l.stage);
  const isDone = doneSet.has(l.id);
  const prev = LESSONS.find(x => x.id === l.id - 1);
  const next = LESSONS.find(x => x.id === l.id + 1);

  const termsHtml = (l.terms || []).map(t =>
    `<div class="term-item"><strong>${esc(t[0])}</strong><span>${esc(t[1])}</span></div>`
  ).join("");

  document.getElementById("content").innerHTML = `
    <article class="card">
      <div class="lesson-meta">
        <span>${esc(stage.name)}</span>
        <span>·</span>
        <span class="tag ${tagClass(l.tag)}">${esc(l.tag)}</span>
        <span>⏱ 建议用时：${esc(l.time)}</span>
      </div>
      <h1 class="lesson-title">第 ${l.id} 课：${esc(l.title)}</h1>
      <p class="lesson-sub">关键词：${esc(l.sub)}</p>

      <div class="callout-analogy">
        <strong>💡 生活比喻（秒懂版）：</strong>${esc(l.analogy)}
      </div>

      <div class="section-label">人话精讲</div>
      <p class="explain-text">${esc(l.explain)}</p>

      ${termsHtml ? `<div class="section-label">本课新名词</div><div class="terms-grid">${termsHtml}</div>` : ""}

      <div class="section-label">最小示例 / 示意图</div>
      <div class="code-box">
        <div class="code-head">
          <span>${esc(l.code_title)}（${esc(l.code_lang)}）</span>
          <button class="copy-btn" id="copyCodeBtn">复制代码</button>
        </div>
        <pre><code id="codeBlock">${esc(l.code)}</code></pre>
      </div>

      <div class="section-label">动手小任务</div>
      <div class="task-box">${esc(l.task)}</div>

      <div class="section-label">2 分钟自测</div>
      <div class="quiz-box">
        <p class="quiz-q">❓ ${esc(l.quiz[0])}</p>
        <button class="quiz-toggle" id="quizToggle">点击查看参考答案</button>
        <div class="quiz-a" id="quizAnswer"><strong>✅ 参考答案：</strong>${esc(l.quiz[1])}</div>
      </div>

      <div class="lesson-footer">
        <button class="btn-secondary" id="prevBtn" ${prev ? "" : "disabled"}>← 上一课</button>
        <button class="btn-primary ${isDone ? "done" : ""}" id="toggleDoneBtn">${isDone ? "✓ 已学完（点击取消）" : "标记本课已学完"}</button>
        <button class="btn-secondary" id="nextBtn" ${next ? "" : "disabled"}>下一课 →</button>
      </div>
    </article>
  `;

  document.getElementById("copyCodeBtn").addEventListener("click", () => {
    const text = l.code;
    if (navigator.clipboard) {
      navigator.clipboard.writeText(text).then(() => toast("已复制到剪贴板！"));
    } else {
      const ta = document.createElement("textarea");
      ta.value = text; document.body.appendChild(ta); ta.select();
      document.execCommand("copy"); ta.remove();
      toast("已复制到剪贴板！");
    }
  });
  document.getElementById("quizToggle").addEventListener("click", (e) => {
    const ans = document.getElementById("quizAnswer");
    const open = ans.classList.toggle("open");
    e.target.textContent = open ? "隐藏答案" : "点击查看参考答案";
  });
  document.getElementById("toggleDoneBtn").addEventListener("click", () => {
    if (doneSet.has(l.id)) {
      doneSet.delete(l.id);
      toast(`已取消第 ${l.id} 课完成标记`);
    } else {
      doneSet.add(l.id);
      toast(`棒！第 ${l.id} 课已打卡完成 🎉`);
    }
    saveDone();
    render();
  });
  if (prev) document.getElementById("prevBtn").addEventListener("click", () => openLesson(prev.id));
  if (next) document.getElementById("nextBtn").addEventListener("click", () => openLesson(next.id));
}

function renderAppendix() {
  const secHtml = APPENDIX.map((sec, si) => {
    const itemsHtml = sec.items.map((it, ii) => `
      <div class="pitfall-item">
        <h3>${esc(it.name)}</h3>
        <div class="pitfall-meta"><strong>💡 比喻：</strong>${fmtInline(it.analogy)}</div>
        <p style="margin:0 0 10px;font-size:14.5px;">${fmtInline(it.detail)}</p>
        ${it.code ? `<div class="code-box">
          <div class="code-head">
            <span>${esc(it.code_title)}（${esc(it.code_lang)}）</span>
            <button class="copy-btn" data-copy-sec="${si}" data-copy-item="${ii}">复制代码</button>
          </div>
          <pre><code>${esc(it.code)}</code></pre>
        </div>` : ""}
      </div>`).join("");
    return `<section class="card" id="${esc(sec.id)}">
      <div class="lesson-meta"><span class="tag tag-core">${esc(sec.badge)}</span><span>${esc(sec.summary)}</span></div>
      <h2 style="margin-top:4px;">${esc(sec.title)}</h2>
      ${itemsHtml}
    </section>`;
  }).join("");

  const resRows = RESOURCES.map(r => `<tr>
    <td><strong>${esc(r[0])}</strong></td>
    <td><a href="${esc(r[1])}" target="_blank" rel="noopener noreferrer">${esc(r[1])}</a></td>
    <td>${esc(r[2])}</td>
  </tr>`).join("");

  let totalChecks = 0;
  const checkHtml = CHECKLISTS.map((grp, gi) => {
    const lis = grp.items.map((text, ci) => {
      totalChecks++;
      const key = `${gi}-${ci}`;
      const checked = checkSet.has(key);
      return `<label class="check-item ${checked ? "checked" : ""}">
        <input type="checkbox" data-check="${key}" ${checked ? "checked" : ""} />
        <span>${fmtInline(text)}</span>
      </label>`;
    }).join("");
    return `<div style="margin-bottom:14px;"><h3 style="margin:0 0 6px;font-size:15.5px;color:var(--accent);">${esc(grp.title)}</h3>${lis}</div>`;
  }).join("");

  document.getElementById("content").innerHTML = `
    <div class="card">
      <div class="lesson-meta"><span class="tag tag-adv">封版增补</span><span>面试避坑 · 现代工具 · 权威资源 · 通关自检</span></div>
      <h1 class="lesson-title" style="font-size:23px;">附篇 A~F：真实开发与找工作避坑全集</h1>
      <p style="color:var(--muted);margin:6px 0 12px;font-size:14.5px;">不硬凑新课号，把最容易踩的暗坑、高频开胃面试题、Node 24 原生能力、AI 协同编程守则、免费学习网站和通关自检表全部收在这里。</p>
      <div class="tools-row">
        ${APPENDIX.map(s => `<button class="btn-secondary" data-scroll="${esc(s.id)}">${esc(s.badge)}：${esc(s.title.slice(0, 6))}…</button>`).join("")}
        <button class="btn-secondary" data-scroll="sec-resources">附篇 E：免费资源</button>
        <button class="btn-secondary" id="checkJumpBtn" data-scroll="sec-checklist">附篇 F：通关自检（${checkSet.size}/${totalChecks}）</button>
      </div>
    </div>
    ${secHtml}
    <section class="card" id="sec-resources">
      <div class="lesson-meta"><span class="tag tag-fs">附篇 E</span></div>
      <h2>免费权威学习资源与练习平台清单</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>资源名称</th><th>官网地址</th><th>用途</th></tr></thead>
          <tbody>${resRows}</tbody>
        </table>
      </div>
    </section>
    <section class="card" id="sec-checklist">
      <div class="lesson-meta"><span class="tag tag-core">附篇 F</span><span id="checkCountBadge">已勾选 ${checkSet.size} / ${totalChecks} 项（自动保存在当前浏览器）</span></div>
      <h2>从零到拿 Offer 通关自检表</h2>
      ${checkHtml}
    </section>
  `;

  document.querySelectorAll("[data-scroll]").forEach(btn => {
    btn.addEventListener("click", () => {
      const el = document.getElementById(btn.dataset.scroll);
      if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  });
  document.querySelectorAll("[data-copy-sec]").forEach(btn => {
    btn.addEventListener("click", () => {
      const it = APPENDIX[Number(btn.dataset.copySec)].items[Number(btn.dataset.copyItem)];
      if (it && it.code) copyText(it.code);
    });
  });
  document.querySelectorAll("[data-check]").forEach(inp => {
    inp.addEventListener("change", () => {
      const k = inp.dataset.check;
      if (inp.checked) checkSet.add(k);
      else checkSet.delete(k);
      saveChecks();
      inp.closest(".check-item").classList.toggle("checked", inp.checked);
      const badge = document.getElementById("checkCountBadge");
      const jbtn = document.getElementById("checkJumpBtn");
      if (badge) badge.textContent = `已勾选 ${checkSet.size} / ${totalChecks} 项（自动保存在当前浏览器）`;
      if (jbtn) jbtn.textContent = `附篇 F：通关自检（${checkSet.size}/${totalChecks}）`;
    });
  });
}

function openPractice(tab) {
  state.view = "practice";
  state.practiceTab = tab || "errors";
  location.hash = `practice-${state.practiceTab}`;
  render();
  window.scrollTo({ top: 0, behavior: "instant" });
}

function renderPractice() {
  const pt = state.practiceTab;
  const header = `
    <div class="card">
      <div class="lesson-meta"><span class="tag tag-adv">实操配套包</span><span>附篇 G ~ J · 零基础直接照着练</span></div>
      <h1 class="lesson-title" style="font-size:23px;">报错急救 · 环境配置 · 完整参考代码 · 面试 30 题</h1>
      <div class="sub-tabs">
        <button class="sub-tab ${pt === "errors" ? "active" : ""}" data-pt="errors">🚨 报错急救卡 (${ERRORS.length})</button>
        <button class="sub-tab ${pt === "env" ? "active" : ""}" data-pt="env">💻 环境配置避坑 (${ENV_SETUP.length})</button>
        <button class="sub-tab ${pt === "projects" ? "active" : ""}" data-pt="projects">🧩 完整参考代码 (${PROJECTS.length})</button>
        <button class="sub-tab ${pt === "interview" ? "active" : ""}" data-pt="interview">🎯 面试真题问答 (${INTERVIEWS.length})</button>
      </div>
    </div>
  `;

  let body = "";
  if (pt === "errors") {
    body = ERRORS.map((e, i) => `
      <div class="card">
        <div class="lesson-meta"><span class="tag tag-core">报错 #${i + 1}</span><span>常见场景：${fmtInline(e.scene)}</span></div>
        <div class="error-title">${esc(e.code)}</div>
        <p style="margin:0 0 8px;font-size:14.5px;"><strong>为什么发生：</strong>${fmtInline(e.cause)}</p>
        <strong style="font-size:14px;">3 步修法：</strong>
        <ol class="fix-list">${e.fix.map(f => `<li>${fmtInline(f)}</li>`).join("")}</ol>
      </div>
    `).join("");
  } else if (pt === "env") {
    body = ENV_SETUP.map((s, si) => `
      <div class="card">
        <h2>${esc(s.title)}</h2>
        <p style="color:var(--muted);margin-top:0;font-size:14.5px;">${fmtInline(s.desc)}</p>
        <ul style="padding-left:20px;font-size:14.5px;">${s.steps.map(x => `<li style="margin-bottom:5px;">${fmtInline(x)}</li>`).join("")}</ul>
        ${s.code ? `<div class="code-box">
          <div class="code-head">
            <span>${esc(s.code_title)}（${esc(s.code_lang)}）</span>
            <button class="copy-btn" data-copy-env="${si}">复制命令</button>
          </div>
          <pre><code>${esc(s.code)}</code></pre>
        </div>` : ""}
      </div>
    `).join("");
  } else if (pt === "projects") {
    body = PROJECTS.map((p, pi) => `
      <div class="card">
        <div class="lesson-meta"><span class="tag tag-fs">${esc(p.lesson_ref)}</span><span>运行：${fmtInline(p.run_cmd)}</span></div>
        <h2 style="margin-top:4px;">${esc(p.title)}</h2>
        <p style="color:var(--muted);margin-top:0;font-size:14.5px;">${fmtInline(p.goal)}</p>
        <div class="code-box">
          <div class="code-head">
            <span>完整参考代码（${esc(p.lang)}）</span>
            <button class="copy-btn" data-copy-proj="${pi}">复制完整代码</button>
          </div>
          <pre><code>${esc(p.code)}</code></pre>
        </div>
      </div>
    `).join("");
  } else if (pt === "interview") {
    const cats = ["全部", ...new Set(INTERVIEWS.map(q => q[0]))];
    const filtered = state.qaCat === "全部" ? INTERVIEWS : INTERVIEWS.filter(q => q[0] === state.qaCat);
    body = `
      <div class="card">
        <div class="filter-row" style="margin-bottom:0;">
          ${cats.map(c => `<button class="chip ${state.qaCat === c ? "active" : ""}" data-qacat="${esc(c)}">${esc(c)}</button>`).join("")}
          <button class="btn-secondary" id="expandAllQaBtn" style="margin-left:auto;padding:4px 12px;font-size:12.5px;">全部展开/收起</button>
        </div>
      </div>
    ` + filtered.map((q, qi) => `
      <div class="qa-card">
        <div class="lesson-meta" style="margin-bottom:4px;"><span class="tag tag-adv">${esc(q[0])}</span></div>
        <p class="quiz-q" style="margin-bottom:8px;">${fmtInline(q[1])}</p>
        <button class="quiz-toggle" data-qa-toggle="${qi}">查看口述答法与面试官追问</button>
        <div class="quiz-a" id="qa-ans-${qi}">
          <div><strong>✅ 核心答法：</strong>${fmtInline(q[2])}</div>
          <div class="qa-follow"><strong>🔥 ${fmtInline(q[3])}</strong></div>
        </div>
      </div>
    `).join("");
  }

  document.getElementById("content").innerHTML = header + body;

  document.querySelectorAll("[data-pt]").forEach(btn => {
    btn.addEventListener("click", () => openPractice(btn.dataset.pt));
  });
  document.querySelectorAll("[data-copy-env]").forEach(btn => {
    btn.addEventListener("click", () => copyText(ENV_SETUP[Number(btn.dataset.copyEnv)].code));
  });
  document.querySelectorAll("[data-copy-proj]").forEach(btn => {
    btn.addEventListener("click", () => copyText(PROJECTS[Number(btn.dataset.copyProj)].code));
  });
  document.querySelectorAll("[data-qacat]").forEach(btn => {
    btn.addEventListener("click", () => { state.qaCat = btn.dataset.qacat; renderPractice(); });
  });
  document.querySelectorAll("[data-qa-toggle]").forEach(btn => {
    btn.addEventListener("click", () => {
      const ans = document.getElementById(`qa-ans-${btn.dataset.qaToggle}`);
      const open = ans.classList.toggle("open");
      btn.textContent = open ? "收起答案" : "查看口述答法与面试官追问";
    });
  });
  const expBtn = document.getElementById("expandAllQaBtn");
  if (expBtn) {
    expBtn.addEventListener("click", () => {
      const all = [...document.querySelectorAll("[id^='qa-ans-']")];
      const anyClosed = all.some(el => !el.classList.contains("open"));
      all.forEach(el => el.classList.toggle("open", anyClosed));
      document.querySelectorAll("[data-qa-toggle]").forEach(b => {
        b.textContent = anyClosed ? "收起答案" : "查看口述答法与面试官追问";
      });
    });
  }
}

function renderGlossary() {
  const q = state.search.trim().toLowerCase();
  const list = q
    ? GLOSSARY.filter(g => (g[0] + " " + g[1] + " " + g[2]).toLowerCase().includes(q))
    : GLOSSARY;
  const cards = list.map(g => `<div class="gloss-card">
    <div><span class="gloss-en">${esc(g[0])}</span><span class="gloss-zh">${esc(g[1])}</span></div>
    <div class="gloss-desc">${esc(g[2])}</div>
  </div>`).join("");

  document.getElementById("content").innerHTML = `
    <div class="card">
      <h2>零基础高频名词大白话速查表（${list.length} / ${GLOSSARY.length} 词）</h2>
      <p style="color:var(--muted);margin-top:0;font-size:14px;">忘了哪个词是什么意思？直接用顶部搜索框过滤，秒懂不卡壳。</p>
      <div class="glossary-grid">${cards || "<p>没有找到匹配的名词。</p>"}</div>
    </div>
  `;
}

function renderSearch() {
  const q = state.search.trim().toLowerCase();
  const hits = LESSONS.filter(l => {
    const hay = [
      l.id, l.title, l.sub, l.analogy, l.explain, l.code, l.task,
      l.quiz[0], l.quiz[1], ...(l.terms || []).flat()
    ].join(" ").toLowerCase();
    return hay.includes(q);
  });
  const glossHits = GLOSSARY.filter(g => (g[0] + " " + g[1] + " " + g[2]).toLowerCase().includes(q));
  const appendixHits = [];
  for (const sec of APPENDIX) {
    for (const it of sec.items) {
      const hay = [sec.badge, sec.title, it.name, it.analogy, it.detail, it.code || ""].join(" ").toLowerCase();
      if (hay.includes(q)) appendixHits.push({ sec, it });
    }
  }
  const errorHits = ERRORS.filter(e => [e.code, e.scene, e.cause, ...e.fix].join(" ").toLowerCase().includes(q));
  const envHits = ENV_SETUP.filter(s => [s.title, s.desc, ...s.steps, s.code || ""].join(" ").toLowerCase().includes(q));
  const projHits = PROJECTS.filter(p => [p.lesson_ref, p.title, p.goal, p.code].join(" ").toLowerCase().includes(q));
  const qaHits = INTERVIEWS.filter(it => it.join(" ").toLowerCase().includes(q));

  let html = `<div class="card"><h2>搜索 “${esc(state.search)}”：找到 ${hits.length} 节课、${errorHits.length} 条报错、${qaHits.length} 道面试题、${projHits.length} 个参考代码、${appendixHits.length + envHits.length} 条避坑/环境、${glossHits.length} 个名词</h2>`;
  if (errorHits.length) {
    html += `<div class="section-label">匹配报错急救</div>`;
    for (const e of errorHits) {
      html += `<button class="search-hit" data-open-practice="errors">
        <span class="tag tag-core">🚨 报错急救</span>
        <h4>${esc(e.code)}</h4>
        <p>${esc(e.cause)}</p>
      </button>`;
    }
  }
  if (qaHits.length) {
    html += `<div class="section-label">匹配面试真题</div>`;
    for (const it of qaHits) {
      html += `<button class="search-hit" data-open-practice="interview">
        <span class="tag tag-adv">🎯 ${esc(it[0])}</span>
        <h4>${esc(it[1].replace(/`/g, ""))}</h4>
        <p>${esc(it[2].replace(/\*\*/g, "").slice(0, 88))}...</p>
      </button>`;
    }
  }
  if (projHits.length) {
    html += `<div class="section-label">匹配里程碑参考代码</div>`;
    for (const p of projHits) {
      html += `<button class="search-hit" data-open-practice="projects">
        <span class="tag tag-fs">🧩 ${esc(p.lesson_ref)}</span>
        <h4>${esc(p.title)}</h4>
        <p>${esc(p.goal)}</p>
      </button>`;
    }
  }
  if (envHits.length) {
    html += `<div class="section-label">匹配环境配置</div>`;
    for (const s of envHits) {
      html += `<button class="search-hit" data-open-practice="env">
        <span class="tag tag-core">💻 环境配置</span>
        <h4>${esc(s.title)}</h4>
        <p>${esc(s.desc)}</p>
      </button>`;
    }
  }
  if (appendixHits.length) {
    html += `<div class="section-label">匹配避坑附篇</div>`;
    for (const h of appendixHits) {
      html += `<button class="search-hit" data-open-appendix="${esc(h.sec.id)}">
        <span class="tag tag-adv">${esc(h.sec.badge)}</span>
        <h4>${esc(h.it.name)}</h4>
        <p>${esc(h.it.analogy.replace(/\*\*/g, "").slice(0, 88))}${h.it.analogy.length > 88 ? "..." : ""}</p>
      </button>`;
    }
  }
  if (glossHits.length) {
    html += `<div class="section-label">匹配名词</div><div class="glossary-grid" style="margin-bottom:14px;">` +
      glossHits.map(g => `<div class="gloss-card"><div><span class="gloss-en">${esc(g[0])}</span><span class="gloss-zh">${esc(g[1])}</span></div><div class="gloss-desc">${esc(g[2])}</div></div>`).join("") +
      `</div>`;
  }
  if (hits.length) {
    html += `<div class="section-label">匹配课程</div>`;
    for (const l of hits) {
      html += `<button class="search-hit" data-open="${l.id}">
        <span class="tag ${tagClass(l.tag)}">${esc(l.tag)}</span>
        <span style="font-size:12.5px;color:var(--muted);margin-left:6px;">第 ${l.id} 课</span>
        <h4>${esc(l.title)}</h4>
        <p>${esc(l.analogy.slice(0, 88))}${l.analogy.length > 88 ? "..." : ""}</p>
      </button>`;
    }
  }
  if (!hits.length && !glossHits.length && !appendixHits.length && !errorHits.length && !qaHits.length && !projHits.length && !envHits.length) {
    html += `<p style="color:var(--muted);">换个关键词试试，例如：EADDRINUSE、EACCES、CORS、Redis、防抖、Homebrew、zsh、SSH、RAG。</p>`;
  }
  html += `</div>`;
  document.getElementById("content").innerHTML = html;
  document.querySelectorAll("[data-open-practice]").forEach(b => {
    b.addEventListener("click", () => {
      const pt = b.dataset.openPractice;
      state.search = "";
      document.getElementById("searchInput").value = "";
      openPractice(pt);
    });
  });
  document.querySelectorAll("[data-open-appendix]").forEach(b => {
    b.addEventListener("click", () => {
      const targetId = b.dataset.openAppendix;
      state.search = "";
      document.getElementById("searchInput").value = "";
      state.view = "appendix";
      location.hash = "appendix";
      render();
      setTimeout(() => {
        const el = document.getElementById(targetId);
        if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
      }, 30);
    });
  });
  document.querySelectorAll("[data-open]").forEach(b => {
    b.addEventListener("click", () => {
      state.search = "";
      document.getElementById("searchInput").value = "";
      openLesson(Number(b.dataset.open));
    });
  });
}

function openLesson(id) {
  state.view = "lesson";
  state.activeLessonId = id;
  const l = LESSONS.find(x => x.id === id);
  if (l) state.openStages.add(l.stage);
  location.hash = `lesson-${id}`;
  render();
  window.scrollTo({ top: 0, behavior: "instant" });
}

function exportProgress() {
  const blob = new Blob([JSON.stringify({ done: [...doneSet], checks: [...checkSet], exportedAt: new Date().toISOString() }, null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "nodejs-handbook-progress.json";
  a.click();
  URL.revokeObjectURL(a.href);
  toast("进度与自检清单已导出！");
}

function render() {
  updateProgressUI();
  renderSidebar();
  if (state.search.trim() && state.view !== "glossary") {
    renderSearch();
  } else if (state.view === "overview") {
    renderOverview();
  } else if (state.view === "lesson") {
    renderLesson(state.activeLessonId);
  } else if (state.view === "appendix") {
    renderAppendix();
  } else if (state.view === "practice") {
    renderPractice();
  } else if (state.view === "glossary") {
    renderGlossary();
  }
}

// Theme init
const savedTheme = localStorage.getItem(THEME_KEY) || (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
function applyTheme(t) {
  document.documentElement.setAttribute("data-theme", t);
  document.getElementById("themeBtn").textContent = t === "dark" ? "☀️" : "🌙";
  localStorage.setItem(THEME_KEY, t);
}
applyTheme(savedTheme);

// Events
document.getElementById("themeBtn").addEventListener("click", () => {
  applyTheme(document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark");
});
document.getElementById("menuBtn").addEventListener("click", () => {
  if (isMobile()) {
    document.getElementById("sidebar").classList.toggle("open");
    document.getElementById("backdrop").classList.toggle("show");
  } else {
    document.getElementById("sidebar").classList.toggle("collapsed");
    document.getElementById("main").classList.toggle("expanded");
  }
});
document.getElementById("backdrop").addEventListener("click", closeMobileSidebar);

document.querySelectorAll(".nav-tab").forEach(btn => {
  btn.addEventListener("click", () => {
    const t = btn.dataset.tab;
    if (t === "overview") { state.view = "overview"; location.hash = ""; }
    else if (t === "lessons") { state.view = "lesson"; location.hash = `lesson-${state.activeLessonId}`; }
    else if (t === "appendix") { state.view = "appendix"; location.hash = "appendix"; }
    else if (t === "practice") { state.view = "practice"; location.hash = `practice-${state.practiceTab}`; }
    else if (t === "glossary") { state.view = "glossary"; location.hash = "glossary"; }
    render();
    if (isMobile() && t !== "lessons") closeMobileSidebar();
    window.scrollTo({ top: 0 });
  });
});

document.querySelectorAll(".chip").forEach(ch => {
  ch.addEventListener("click", () => {
    state.tagFilter = ch.dataset.tag;
    renderSidebar();
  });
});

document.getElementById("searchInput").addEventListener("input", (e) => {
  state.search = e.target.value;
  render();
});

document.getElementById("importFile").addEventListener("change", (e) => {
  const file = e.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    try {
      const obj = JSON.parse(String(reader.result));
      if (Array.isArray(obj.done)) {
        doneSet = new Set(obj.done.filter(n => Number.isInteger(n) && n >= 1 && n <= LESSONS.length));
        saveDone();
      }
      if (Array.isArray(obj.checks)) {
        checkSet = new Set(obj.checks.filter(k => typeof k === "string"));
        saveChecks();
      }
      render();
      toast(`成功导入 ${doneSet.size} 课进度 + ${checkSet.size} 项自检！`);
    } catch {
      toast("文件格式不正确");
    }
  };
  reader.readAsText(file);
  e.target.value = "";
});

// Keyboard shortcuts: Left/Right arrows on lesson view
window.addEventListener("keydown", (e) => {
  if (document.activeElement.tagName === "INPUT") return;
  if (state.view === "lesson" && !state.search.trim()) {
    if (e.key === "ArrowLeft" && state.activeLessonId > 1) openLesson(state.activeLessonId - 1);
    if (e.key === "ArrowRight" && state.activeLessonId < LESSONS.length) openLesson(state.activeLessonId + 1);
  }
});

// Deep link support
const h = location.hash;
if (h === "#glossary") state.view = "glossary";
else if (h === "#appendix") state.view = "appendix";
else if (/^#practice-(errors|env|projects|interview)$/.test(h)) {
  state.view = "practice";
  state.practiceTab = RegExp.$1;
}
else if (/^#lesson-(\d+)$/.test(h)) {
  const id = Number(RegExp.$1);
  if (id >= 1 && id <= LESSONS.length) {
    state.view = "lesson";
    state.activeLessonId = id;
  }
}

render();
</script>
</body>
</html>
"""


def safe_json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def build_outline() -> str:
    lines = []
    lines.append(f"# Node.js 从零基础到全栈就业与进阶：完整课程大纲（{len(LESSONS)} 课定稿版）")
    lines.append("")
    lines.append("> **全部内容已同步至完整教程手册与互动 HTML**：")
    lines.append("> - 完整 Markdown 教程：`nodejs_fullstack_complete_handbook.md`")
    lines.append("> - 离线互动网页版：`nodejs_fullstack_complete_handbook.html`")
    lines.append("")
    lines.append("| 里程碑 | 对应阶段 | 你大概能做到什么 | 预计耗时 |")
    lines.append("| :--- | :--- | :--- | :--- |")
    for m, s, cap, eta in ROADMAP_TABLE:
        lines.append(f"| **{m}** | {s} | {cap} | {eta} |")
    lines.append("")
    for stage in STAGES:
        lines.append(f"## {stage['name']}")
        lines.append(f"*{stage['subtitle']}*")
        lines.append("")
        for l in [x for x in LESSONS if x["stage"] == stage["id"]]:
            lines.append(f"- [ ] **第 {l['id']} 课：{l['title']}**（`{l['tag']}` · {l['time']}）— {l['sub']}")
        lines.append("")
    lines.append("## 封版附篇（全部已收录进完整手册与互动 HTML）")
    for sec in APPENDIX_SECTIONS:
        lines.append(f"- **{sec['badge']}：{sec['title']}** — {sec['summary']}")
    lines.append(f"- **附篇 E：免费权威学习资源清单**（{len(FREE_RESOURCES)} 个精选站点）")
    lines.append(f"- **附篇 F：从零到拿 Offer 通关自检表**（{sum(len(g['items']) for g in CHECKLIST_GROUPS)} 项可勾选清单）")
    lines.append(f"- **附篇 G：新手常见报错急救卡**（{len(ERROR_RESCUE)} 条常见红字报错与 3 步修法）")
    lines.append(f"- **附篇 H：Windows / macOS / Linux 实操环境配置避坑**（{len(ENV_SETUP)} 块手把手配置）")
    lines.append(f"- **附篇 I：里程碑完整可运行参考代码**（{len(MILESTONE_PROJECTS)} 个骨架与答案）")
    lines.append(f"- **附篇 J：面试高频真题与追问速背库**（{len(INTERVIEW_QA)} 道精选真题）")
    lines.append("")
    return "\n".join(lines)


def main():
    md = build_markdown()
    with open(MD_PATH, "w", encoding="utf-8") as f:
        f.write(md)

    outline = build_outline()
    with open(OUTLINE_PATH, "w", encoding="utf-8") as f:
        f.write(outline)

    out_html = (
        HTML_TEMPLATE
        .replace("__STAGES_JSON__", safe_json(STAGES))
        .replace("__LESSONS_JSON__", safe_json(LESSONS))
        .replace("__GLOSSARY_JSON__", safe_json(GLOSSARY))
        .replace("__ROADMAP_JSON__", safe_json(ROADMAP_TABLE))
        .replace("__APPENDIX_JSON__", safe_json(APPENDIX_SECTIONS))
        .replace("__RESOURCES_JSON__", safe_json(FREE_RESOURCES))
        .replace("__CHECKLISTS_JSON__", safe_json(CHECKLIST_GROUPS))
        .replace("__ERRORS_JSON__", safe_json(ERROR_RESCUE))
        .replace("__ENV_JSON__", safe_json(ENV_SETUP))
        .replace("__PROJECTS_JSON__", safe_json(MILESTONE_PROJECTS))
        .replace("__INTERVIEWS_JSON__", safe_json(INTERVIEW_QA))
    )
    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(out_html)

    print(f"Generated Outline: {OUTLINE_PATH} ({os.path.getsize(OUTLINE_PATH):,} bytes)")
    print(f"Generated MD:      {MD_PATH} ({os.path.getsize(MD_PATH):,} bytes)")
    print(f"Generated HTML:    {HTML_PATH} ({os.path.getsize(HTML_PATH):,} bytes)")


if __name__ == "__main__":
    main()
