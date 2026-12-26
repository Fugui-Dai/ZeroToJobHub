import json
import os
import re

ARTIFACT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRATCH_DIR = os.path.dirname(os.path.abspath(__file__))
MD_PATH = os.path.join(ARTIFACT_DIR, "android_framework_complete_course.md")


def read_utf8(p):
    with open(p, "r", encoding="utf-8") as f:
        return f.read()


def build_lc_code_appendix(md_text: str, code_map: dict) -> str:
    lc_start = md_text.index("## 附录二：")
    lc_end = md_text.index("## 附录三：")
    lc_md = md_text[lc_start:lc_end]

    lines = [
        "## 附录九：150 道高频 LeetCode Java 参考代码汇总",
        "",
        "> 全部 150 份参考代码均已通过本机 **JDK 17 `javac`** 编译及统一运行级边界用例测试（**150 / 150 全部通过**，并修复了 `#4/#23/#347/#743` 的 4 处溢出隐患）。建议先自己思考 10 分钟并手写，卡住时再点开对照！",
        "",
    ]

    t_matches = list(re.finditer(r"^###\s+(专题\s*\d+：[^\n]+)$", lc_md, flags=re.M))
    count = 0
    for idx, tm in enumerate(t_matches):
        t_title = tm.group(1).strip()
        s = tm.end()
        e = t_matches[idx + 1].start() if idx + 1 < len(t_matches) else len(lc_md)
        block = lc_md[s:e]
        lines.append(f"### {t_title}")
        lines.append("")
        for row_line in block.split("\n"):
            m = re.match(r"^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*(Easy|Medium|Hard)\s*\|\s*([^|]+?)\s*\|$", row_line.strip())
            if m:
                pid = int(m.group(1))
                ptitle = m.group(2).strip()
                diff = m.group(3).strip()
                code = code_map[str(pid)]
                lines.append(f"<details><summary><strong>#{pid} {ptitle}</strong>（{diff}）</summary>")
                lines.append("")
                lines.append("```java")
                lines.append(code)
                lines.append("```")
                lines.append("</details>")
                lines.append("")
                count += 1
    assert count == 150, f"Expected 150 solutions in appendix 9, got {count}"
    return "\n".join(lines).strip() + "\n"


def main():
    base_md = read_utf8(MD_PATH).replace("\r\n", "\n")

    # Strip previous Stage 0 if re-running
    if "\n## 阶段零：" in base_md and "\n## 阶段一：" in base_md:
        i0 = base_md.index("\n## 阶段零：")
        i1 = base_md.index("\n## 阶段一：")
        base_md = base_md[:i0].rstrip() + "\n\n" + base_md[i1 + 1:]

    # Strip previous Appendix 6..11 if re-running
    for marker in ["\n## 附录六：", "\n## 附录七：", "\n## 附录八：", "\n## 附录九：", "\n## 附录十：", "\n## 附录十一："]:
        if marker in base_md:
            base_md = base_md.split(marker, 1)[0].rstrip()

    # Update header cleanly
    base_md = re.sub(
        r"^# Android Framework 从零基础到找工作：[^\n]+$",
        "# Android 基础 + Android Framework 从零到找工作：全栈大满贯完全体（基础 20 课 + Framework 70 课 + 11 大附录）",
        base_md,
        count=1,
        flags=re.M,
    )
    base_md = re.sub(
        r"全部 70 课 \+ 附录一至[^\n]+",
        "阶段零 Android 基础 20 课（B1～B20）+ Framework 全部 70 课 + 附录一至十一（源码走读、150 实测算法、100 面试题、周计划、40 词字典、Win/Mac/Linux 三平台手册、代码包、简历模板、私有工具/冷门模块与 3 套模拟面试脚本）。",
        base_md,
        count=1,
    )
    base_md = base_md.replace("Win/Mac 双平台手册", "Win/Mac/Linux 三平台手册")
    base_md = base_md.replace("Win/Mac 双平台、", "Win/Mac/Linux 三平台、")

    basics = read_utf8(os.path.join(SCRATCH_DIR, "part_android_basics.md")).strip()
    assert "\n## 阶段一：" in base_md, "Missing Stage 1 marker!"
    p_s1 = base_md.index("\n## 阶段一：")
    base_md = base_md[:p_s1].rstrip() + "\n\n" + basics + "\n" + base_md[p_s1:]
    base_md = base_md.replace(
        "支持搜索、筛选、打卡进度、每课个人笔记、进度导入导出 JSON、150 道算法打卡与展开 Java 代码、100 道面试遮答案自测、Win/Mac 双平台手册、代码包、简历模板与深浅色切换。",
        "支持搜索、筛选、打卡进度、每课个人笔记、进度导入导出 JSON、150 道算法打卡与展开实测 Java 代码、100 道面试遮答案自测、Win/Mac 双平台、代码包、简历模板、私有工具/细分模块、模拟面试脚本与深浅色切换。",
    )

    win_mac = read_utf8(os.path.join(SCRATCH_DIR, "part_win_mac.md")).strip()
    demo_code = read_utf8(os.path.join(SCRATCH_DIR, "part_demo_code.md")).strip()
    resume = read_utf8(os.path.join(SCRATCH_DIR, "part_resume.md")).strip()
    app10 = read_utf8(os.path.join(SCRATCH_DIR, "part_appendix10.md")).strip()
    app11 = read_utf8(os.path.join(SCRATCH_DIR, "part_appendix11.md")).strip()

    lc_all_path = os.path.join(SCRATCH_DIR, "lc_code_all.json")
    assert os.path.exists(lc_all_path), "lc_code_all.json not ready yet!"
    with open(lc_all_path, "r", encoding="utf-8") as f:
        code_map = json.load(f)
    assert len(code_map) == 150, f"Expected 150 codes, got {len(code_map)}"

    app9 = build_lc_code_appendix(base_md, code_map).strip()

    full_md = "\n\n".join([base_md, win_mac, demo_code, resume, app9, app10, app11]) + "\n"

    # Strict audit
    basic_nums = [int(m) for m in re.findall(r"^###\s+第\s*B(\d+)\s*课：", full_md, flags=re.M)]
    assert basic_nums == list(range(1, 21)), f"Basic nums mismatch: {len(basic_nums)}"
    lesson_nums = [int(m) for m in re.findall(r"^###\s+第\s*(\d+)\s*课：", full_md, flags=re.M)]
    assert lesson_nums == list(range(1, 71)), f"Lesson nums mismatch: {len(lesson_nums)}"
    assert len(re.findall(r"^##\s+阶段零：", full_md, flags=re.M)) == 1
    assert len(re.findall(r"^##\s+阶段[一二三四五六七八九十]+：", full_md, flags=re.M)) == 11
    assert len(re.findall(r"^##\s+附录(?:一|二|三|四|五|六|七|八|九|十|十一)：", full_md, flags=re.M)) == 11
    iq_block = full_md[full_md.index("## 附录三："):full_md.index("## 附录四：")]
    assert [int(m) for m in re.findall(r"^- \*\*Q(\d+)\.", iq_block, flags=re.M)] == list(range(1, 101))
    assert len(re.findall(r"^- \*\*Q\d+\. 面试官\*\*", app11, flags=re.M)) == 15
    assert full_md.count("<details><summary><strong>#") == 150

    with open(MD_PATH, "w", encoding="utf-8") as f:
        f.write(full_md)

    print(f"ASSEMBLE V4 OK -> {os.path.getsize(MD_PATH):,} bytes")
    print("  Stage 0 (20 basics) + 11 stages (70 Framework) + 11 appendices + 150 runtime-tested Java + 100 interview Qs")


if __name__ == "__main__":
    main()
