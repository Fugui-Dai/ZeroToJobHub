import os
import re

ARTIFACT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRATCH_DIR = os.path.dirname(os.path.abspath(__file__))
MD_PATH = os.path.join(ARTIFACT_DIR, "android_framework_complete_course.md")


def read_utf8(p):
    with open(p, "r", encoding="utf-8") as f:
        return f.read()


def assemble():
    base_md = read_utf8(MD_PATH).replace("\r\n", "\n")

    # Strip old glossary (and anything after previous stage 11 if re-run)
    for marker in ["\n## 阶段十一：", "\n## 附录一：", "\n## 附录："]:
        if marker in base_md:
            base_md = base_md.split(marker, 1)[0].rstrip()

    # Update header title and count references cleanly
    base_md = base_md.replace(
        "# Android Framework 从零基础到找工作：完整教程（全 10 阶段 · 66 课）",
        "# Android Framework 从零基础到找工作：终极完整版教程（全 11 阶段 · 70 课 + 5 大源码走读 + 150 算法题 + 100 面试题 + 周计划）",
    )
    base_md = base_md.replace(
        "全部 66 课，入职后遇到陌生模块随时回来查。",
        "全部 70 课 + 附录一至五，入职后遇到陌生模块随时回来查。",
    )
    base_md = base_md.replace(
        "支持搜索、筛选、打卡进度和深浅色切换。",
        "支持搜索、筛选、打卡进度、每课个人笔记、进度导入导出 JSON、150 道算法打卡、100 道面试遮答案自测与深浅色切换。",
    )

    stage11 = read_utf8(os.path.join(SCRATCH_DIR, "part_stage11.md")).strip()
    walkthroughs = read_utf8(os.path.join(SCRATCH_DIR, "part_walkthroughs.md")).strip()
    lc150 = read_utf8(os.path.join(SCRATCH_DIR, "part_leetcode150.md")).strip()
    iq100 = read_utf8(os.path.join(SCRATCH_DIR, "part_interview100.md")).strip()
    plans_gloss = read_utf8(os.path.join(SCRATCH_DIR, "part_plans_glossary.md")).strip()

    full_md = "\n\n".join([base_md, stage11, walkthroughs, lc150, iq100, plans_gloss]) + "\n"

    # Strict audits BEFORE saving
    lesson_nums = [int(m) for m in re.findall(r"^###\s+第\s*(\d+)\s*课：", full_md, flags=re.M)]
    assert lesson_nums == list(range(1, 71)), f"Lesson nums mismatch ({len(lesson_nums)}): {lesson_nums}"

    stage_titles = re.findall(r"^##\s+阶段[一二三四五六七八九十]+：[^\n]+", full_md, flags=re.M)
    assert len(stage_titles) == 11, f"Expected 11 stages, got {len(stage_titles)}: {stage_titles}"

    wt_titles = re.findall(r"^###\s+走读\s*\d+：", walkthroughs, flags=re.M)
    assert len(wt_titles) == 5, f"Expected 5 walkthroughs, got {len(wt_titles)}"

    lc_ids = [int(m) for m in re.findall(r"^\|\s*(\d+)\s*\|", lc150, flags=re.M)]
    dups = sorted({x for x in lc_ids if lc_ids.count(x) > 1})
    assert not dups, f"Duplicate LeetCode IDs: {dups}"
    assert len(lc_ids) == 150, f"Expected 150 LeetCode problems, got {len(lc_ids)}"

    iq_nums = [int(m) for m in re.findall(r"^- \*\*Q(\d+)\.", iq100, flags=re.M)]
    assert iq_nums == list(range(1, 101)), f"Interview Q mismatch ({len(iq_nums)}): {iq_nums}"

    gloss_part = plans_gloss.split("## 附录五：", 1)[1]
    gloss_rows = [
        line for line in gloss_part.split("\n")
        if line.strip().startswith("| **")
    ]
    assert len(gloss_rows) == 40, f"Expected 40 glossary terms, got {len(gloss_rows)}"

    with open(MD_PATH, "w", encoding="utf-8") as f:
        f.write(full_md)

    print(f"ASSEMBLED OK -> {os.path.getsize(MD_PATH):,} bytes")
    print(f"  Stages: {len(stage_titles)}, Lessons: {len(lesson_nums)}, Walkthroughs: {len(wt_titles)}")
    print(f"  LeetCode unique: {len(lc_ids)}, Interview Qs: {len(iq_nums)}, Glossary: {len(gloss_rows)}")


if __name__ == "__main__":
    assemble()
