#!/usr/bin/env python3
"""
End-to-end verification for ZeroToJobHub static portal (all manifest courses).
Checks:
  1. All main HTML files and extra HTML/widget files exist.
  2. Zero external <script src="http..."> or gstatic Tailwind remnants in courses/ and portal.
  3. All localStorage done keys are unique and present inside each course HTML.
  4. Key internal cross-file links exist (e.g. c-zero-to-job/index.html <-> cheatsheet.html, agent_loop_demo.html).
  5. Patched widget stylesheet links resolve cleanly to assets/vendor/tw-offline.css.
  6. Scratch source directory remains intact (17 subdirectories).
  7. Native courses (source_dir == null) are accounted for separately from scratch mirror.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from urllib.parse import unquote
from collections import Counter
from pathlib import Path

HUB = Path(__file__).resolve().parent.parent
DATA = HUB / "data"
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
MANIFEST = json.loads((DATA / "courses.manifest.json").read_text(encoding="utf-8"))

ARCHIVED_HISTORICAL_LINKS = {
    (
        "springboot-zero-to-job",
        "../java-mybatis-handbook/Java_MyBatis_零基础到求职全套教程.html",
    ): HUB / "docs" / "_archive" / "java-mybatis-handbook" / "Java_MyBatis_零基础到求职全套教程.html",
}

errors: list[str] = []
def check_portal_files(errors: list[str]):
    # 1. Check portal files (pure static website, no local server required)
    for req in [
        "index.html", "assets/styles.v4.css", "assets/app.js", "assets/vendor/tw-offline.css",
        "assets/logo.svg", "assets/logo-192.png", "assets/logo-512.png", "assets/favicon-32.png", "assets/favicon.ico",
        "data/catalog.js", "data/search-index.js",
        "assets/course-runtime/course.css", "assets/course-runtime/course.js",
        "assets/course-runtime/unified-theme.css",
        "assets/course-runtime/illus.css", "assets/course-runtime/illus.js",
        "assets/course-runtime/code_highlight.js", "assets/course-runtime/lesson_order_badges.js",
    ]:
        if not (HUB / req).exists():
            errors.append(f"Missing portal file: {req}")
    if (HUB / "cover-generations").exists():
        errors.append("Unreferenced bloat directory cover-generations/ still exists")
    for js_rel in (
        "assets/app.js",
        "assets/course-runtime/course.js",
        "assets/course-runtime/illus.js",
        "assets/course-runtime/code_highlight.js",
        "assets/course-runtime/lesson_order_badges.js",
    ):
        js_chk = __import__("subprocess").run(["node", "--check", str(HUB / js_rel)], capture_output=True, text=True)
        if js_chk.returncode != 0:
            errors.append(f"{js_rel} syntax error: {js_chk.stderr.strip()}")


def check_course_files(errors: list[str], courses, ext_script_hits, gstatic_hits):
    # 2. Check all manifest courses & extras & keys
    courses = CATALOG["courses"]
    expected_count = len(MANIFEST["courses"])
    if len(courses) != expected_count:
        errors.append(f"Expected {expected_count} courses (from manifest), got {len(courses)}")

    done_keys = [c["doneKey"] for c in courses if c.get("doneKey")]
    dup_keys = [k for k, v in Counter(done_keys).items() if v > 1]
    if dup_keys:
        errors.append(f"Duplicate localStorage done keys: {dup_keys}")

    ext_script_hits = []
    gstatic_hits = []

    for c in courses:
        main_file = HUB / c["href"]
        if not main_file.exists():
            errors.append(f"Missing main HTML: {c['href']}")
            continue
        for ex in c.get("extras", []):
            ef = HUB / ex["href"]
            if not ef.exists():
                errors.append(f"Missing extra HTML: {ex['href']}")


def check_done_keys(errors: list[str], courses):
    # 2b. Verify catalog doneKey actually appears inside each course HTML
    key_drift = []
    for c in courses:
        main_file = HUB / c["href"]
        if not main_file.exists():
            continue
        ct = main_file.read_text(encoding="utf-8", errors="ignore")
        dk = c.get("doneKey")
        if dk:
            matched = dk in ct
            if not matched:
                cm = re.search(r"window\.ZTJH_COURSE\s*=\s*(\{[^}]+\});", ct)
                if cm:
                    try:
                        jcfg = json.loads(cm.group(1))
                        resolved_dk = jcfg.get("doneKey") or (f'{jcfg.get("prefix", "")}_done' if jcfg.get("prefix") else "")
                        matched = (resolved_dk == dk)
                    except Exception:
                        matched = False
            if not matched:
                key_drift.append(f"{c['slug']}: doneKey {dk!r} not found in HTML or ZTJH_COURSE")
    if key_drift:
        errors.append(f"Progress key drift detected: {key_drift}")


def check_external_and_offline_links(errors: list[str], ext_script_hits, gstatic_hits):
    # Scan ALL HTML files inside E:\ZeroToJobHub (excluding nothing) for external <script src=http...> / gstatic
    html_files = [HUB / "index.html"] + sorted((HUB / "courses").rglob("*.html"))
    for hf in html_files:
        t = hf.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r'<script[^>]+src=["\'](https?://[^"\']+)["\']', t, re.I):
            ext_script_hits.append((str(hf.relative_to(HUB)), m.group(1)))
        if "gstatic.com/antigravity" in t:
            gstatic_hits.append(str(hf.relative_to(HUB)))
        # Verify any local link to tw-offline.css resolves
        for m in re.finditer(r'<link[^>]+href=["\']([^"\']*tw-offline\.css)["\']', t, re.I):
            resolved = (hf.parent / m.group(1)).resolve()
            if not resolved.exists():
                errors.append(f"Broken tw-offline.css link in {hf.relative_to(HUB)} -> {m.group(1)}")

    if ext_script_hits:
        errors.append(f"External <script src> found: {ext_script_hits[:10]}")
    if gstatic_hits:
        errors.append(f"gstatic remnants found: {gstatic_hits}")


def check_sibling_links(errors: list[str]):
    # 3. Verify key sibling links inside copied courses
    sibling_checks = [
        ("courses/c-zero-to-job/index.html", "cheatsheet.html"),
        ("courses/c-zero-to-job/index.html", "examples/README.md"),
        ("courses/c-zero-to-job/index.html", "projects/http_server/README.md"),
        ("courses/c-zero-to-job/index.html", "projects/env_monitor/README.md"),
        ("courses/c-zero-to-job/index.html", "docs/board_quickstart_stm32_esp32.md"),
        ("courses/c-zero-to-job/cheatsheet.html", "index.html"),
        ("courses/ai-agent-course/agent_loop_demo.html", "./AI_Agent_零基础到就业全套教程.html"),
    ]
    for base_rel, target_rel in sibling_checks:
        bp = HUB / base_rel
        tp = (bp.parent / target_rel).resolve()
        if not tp.exists():
            errors.append(f"Broken sibling link: {base_rel} -> {target_rel}")


def check_index_html(errors: list[str], courses):
    # 4. Verify index.html has zero broken local assets & matches catalog stats
    idx_text = (HUB / "index.html").read_text(encoding="utf-8")
    for m in re.finditer(r'(?:src|href)=["\'](assets/[^"\']+|data/[^"\']+)["\']', idx_text):
        # 允许 ?v=NN 版本号（防 file:// 缓存），校验磁盘真实文件
        asset_rel = m.group(1).split("?", 1)[0].split("#", 1)[0]
        if not (HUB / asset_rel).exists():
            errors.append(f"index.html missing asset: {m.group(1)}")
    if f'id="statTotalCourses">{len(courses)}<' not in idx_text:
        errors.append("index.html static statTotalCourses does not match catalog")
    if f'id="statTotalLessons">{CATALOG["stats"]["totalLessons"]:,}<' not in idx_text:
        errors.append("index.html static statTotalLessons does not match catalog")
    expected_footer = f"{len(courses)} 门课 / {CATALOG['stats']['totalLessons']:,} 节"
    if '<footer class="footer">' in idx_text and expected_footer not in idx_text:
        errors.append(f"index.html footer count does not match catalog ({expected_footer})")


def check_deep_course_quality(errors: list[str], manifest_courses):
    # 5. Deep quality & closure checks (cross-course links, dup real IDs, leaks, widgets, roadmaps, prereq DAG)

    manifest_courses = {c["slug"]: c for c in MANIFEST["courses"]}
    broken_links = []
    bad_widget_tok = []
    comment_leaks = []
    dup_real_ids = []
    unbal_details = []
    missing_prereq_card = []
    bad_widgets = []

    for c in MANIFEST["courses"]:
        cdir = HUB / "courses" / c["slug"]
        mp = cdir / c["main_html"]
        if not mp.exists():
            continue
        ct = mp.read_text(encoding="utf-8", errors="ignore")
        for href in re.findall(r'href="(\.\./[^"#?]+)', ct):
            archive_target = ARCHIVED_HISTORICAL_LINKS.get((c["slug"], unquote(href)))
            if archive_target is not None:
                if not archive_target.exists():
                    broken_links.append((c["slug"], f"{href} (archive missing)"))
                continue
            if not (cdir / unquote(href)).resolve().exists():
                broken_links.append((c["slug"], href))
        for src_ref in re.findall(r'<script[^>]+src="(\.\./[^"#?]+)', ct):
            if not (cdir / unquote(src_ref)).resolve().exists():
                broken_links.append((c["slug"], src_ref))
        if not c.get("source_dir"):
            if c["slug"] != "practical-english-course" and 'class="prereq-card"' not in ct:
                missing_prereq_card.append(c["slug"])
            if re.search(r'<!--\s*WIDGET:|WIDGET:[a-z0-9_]+', ct):
                bad_widget_tok.append(c["slug"])
            ct_no_code = re.sub(r"(?is)<(?:pre|code)\b.*?</(?:pre|code)>", "", ct)
            if '&lt;!--' in ct_no_code:
                comment_leaks.append(c["slug"])
            ids = re.findall(r'(?<![a-zA-Z0-9_-])id="([^"]+)"', ct)
            if len(ids) != len(set(ids)):
                dup_real_ids.append(c["slug"])
            if len(re.findall(r'<details\b', ct)) != len(re.findall(r'</details>', ct)):
                unbal_details.append(c["slug"])
            wdir = cdir / "widgets"
            if wdir.exists():
                for wf in wdir.glob("*.html"):
                    wt = wf.read_text(encoding="utf-8", errors="ignore")
                    if re.search(r'(?:src|href|action|fetch\(|url\()\s*["\']?https?://', wt, re.I):
                        bad_widgets.append((c["slug"], wf.name, "external URL"))
                    for sm in re.findall(r"<script>(.*?)</script>", wt, re.S):
                        rn = subprocess.run(
                            ["node", "-e", "const fs=require('fs'); new Function(fs.readFileSync(0,'utf8'));"],
                            input=sm, capture_output=True, text=True, encoding="utf-8",
                        )
                        if rn.returncode != 0:
                            bad_widgets.append((c["slug"], wf.name, "JS syntax error"))
                        if "innerHTML" in sm and "&lt;" not in sm and re.search(r"<[^\x00-\x7f][^>\n]{1,30}>", sm):
                            bad_widgets.append((c["slug"], wf.name, "unescaped <non-ascii> in innerHTML script"))

    if broken_links:
        errors.append(f"Broken cross-course links ({len(broken_links)}): {broken_links[:8]}")
    if missing_prereq_card:
        errors.append(f"Native courses missing .prereq-card: {missing_prereq_card}")
    if bad_widget_tok:
        errors.append(f"Unresolved WIDGET tokens: {bad_widget_tok}")
    if comment_leaks:
        errors.append(f"HTML comment leaks (&lt;!--): {comment_leaks}")
    if dup_real_ids:
        errors.append(f"Duplicate real HTML ids: {dup_real_ids}")
    if unbal_details:
        errors.append(f"Unbalanced <details>: {unbal_details}")
    if bad_widgets:
        errors.append(f"Widget issues: {bad_widgets[:8]}")


def check_roadmap_and_prereqs(errors: list[str], manifest_courses):
    # Roadmap closure, prereq order inversions & prereq DAG cycles
    covered = {s for r in MANIFEST.get("roadmaps", []) for s in r.get("steps", [])}
    orphans = sorted(set(manifest_courses) - covered)
    unknown_rm = [(r["id"], s) for r in MANIFEST.get("roadmaps", []) for s in r.get("steps", []) if s not in manifest_courses]
    rm_inversions = []
    rm_non_zero_start = []
    for r in MANIFEST.get("roadmaps", []):
        steps = r.get("steps", [])
        if steps and steps[0] in manifest_courses and manifest_courses[steps[0]].get("prereq_level") != "零基础":
            rm_non_zero_start.append((r["id"], steps[0], manifest_courses[steps[0]].get("prereq_level")))
        pos = {s: i for i, s in enumerate(steps)}
        for i, s in enumerate(steps):
            if s not in manifest_courses:
                continue
            for pr in manifest_courses[s].get("prerequisites", []):
                ps = pr.get("slug")
                if ps in pos and pos[ps] > i:
                    rm_inversions.append((r["id"], s, ps))
    if orphans:
        errors.append(f"Roadmap orphan courses: {orphans}")
    if unknown_rm:
        errors.append(f"Unknown roadmap steps: {unknown_rm}")
    if rm_inversions:
        errors.append(f"Roadmap prerequisite order inversions: {rm_inversions}")
    if rm_non_zero_start:
        errors.append(f"Roadmaps not starting with 零基础 course: {rm_non_zero_start}")

    color: dict[str, int] = {}
    def _dfs(u: str) -> bool:
        color[u] = 1
        for pr in manifest_courses[u].get("prerequisites", []):
            v = pr.get("slug")
            if v not in manifest_courses:
                continue
            if color.get(v) == 1:
                return True
            if color.get(v, 0) == 0 and _dfs(v):
                return True
        color[u] = 2
        return False
    cycles = [s for s in manifest_courses if color.get(s, 0) == 0 and _dfs(s)]
    if cycles:
        errors.append(f"Prerequisite DAG cycles: {cycles}")


def check_master_handbook_and_regressions(errors: list[str], manifest_courses):
    # 5b. Verify ALL courses have complete v2 master-craftsman handbook visible inline + regression guards
    master_missing_manifest = []
    master_missing_inline = []
    master_bad_pos = []
    nested_doctype = []
    raw_bold_toc = []
    raw_bold_panel = []
    widgets_no_dark = []
    widget_css_bad = []
    meta_md_leak = []
    raw_latex_leaks = []
    missing_hl = []
    dup_injections = []
    notes_remnants = []
    appendix_drift: list[str] = []
    notes_re = re.compile(r'我的学习笔记|class=["\'][^"\']*note-box|id=["\'][^"\']*lessonNote')

    for c in MANIFEST["courses"]:
        slug = c["slug"]
        for mk in ("title", "short_title", "summary", "prereq_note"):
            mv = str(c.get(mk, ""))
            if "`" in mv or "**" in mv:
                meta_md_leak.append((slug, mk))
        if not (len(c.get("master_tips", [])) >= 3 and len(c.get("master_tools", [])) >= 3 and c.get("master_pitfall") and c.get("master_workflow")):
            master_missing_manifest.append(slug)
        mp = HUB / "courses" / slug / c["main_html"]
        if not mp.exists():
            continue
        ct = mp.read_text(encoding="utf-8", errors="ignore")
        # 4b. 源-产物附录漂移：原生课程 chapters/book.md 与主 HTML 的附录标题字母集合须一致
        if not c.get("source_dir"):
            bp = HUB / "courses" / slug / "chapters" / "book.md"
            if bp.exists():
                bt = bp.read_text(encoding="utf-8", errors="ignore")
                b_apps = set(re.findall(r"^#{2,3}\s*附录\s*([A-Z])", bt, re.M))
                h_apps: set[str] = set()
                for hm in re.finditer(r"<h[23]\b[^>]*>(.*?)</h[23]>", ct, re.S):
                    plain = re.sub(r"<[^>]+>", "", hm.group(1)).strip()
                    am = re.match(r"附录\s*([A-Z])\b", plain)
                    if am:
                        h_apps.add(am.group(1))
                if b_apps != h_apps:
                    appendix_drift.append(f"{slug}: book={sorted(b_apps)} html={sorted(h_apps)}")
        if c["slug"] != "practical-english-course":
            if ("window.__ZTJH_HL__" not in ct) and ('course-runtime/code_highlight.js' not in ct):
                missing_hl.append(slug)
            if ("window.__ZTJH_ORDER__" not in ct) and ('course-runtime/lesson_order_badges.js' not in ct):
                missing_hl.append(f"{slug}:order")
            if ct.count("ZTJH_HL_START") != 1:
                dup_injections.append((slug, "HL", ct.count("ZTJH_HL_START")))
            if ct.count("ZTJH_ORDER_START") != 1:
                dup_injections.append((slug, "ORDER", ct.count("ZTJH_ORDER_START")))
        if ct.count("ZTJH_THEME_START") != 1:
            dup_injections.append((slug, "THEME", ct.count("ZTJH_THEME_START")))
        if notes_re.search(ct):
            notes_remnants.append(slug)
        if c.get("source_dir"):
            if "ZTJH_META_PANEL_START" not in ct or "ZTJH_MASTER_END_START" not in ct:
                master_missing_inline.append(slug)
            if slug in ("embedded-course", "postgresql-course", "apple-dev-course"):
                p_end = ct.find("</main>")
                p_me = ct.find("ZTJH_MASTER_END_START")
                if p_end != -1 and p_me != -1 and p_me < p_end:
                    master_bad_pos.append(slug)
            for mk in ("ZTJH_META_PANEL", "ZTJH_MASTER_END"):
                mm = re.search(rf"{mk}_START(.*?){mk}_END", ct, re.S)
                if mm:
                    seg = re.sub(r"(?is)<(?:code|pre|style|script)\b.*?</(?:code|pre|style|script)>", "", mm.group(1))
                    if re.search(r"\*\*[^*\n<]{1,40}\*\*", seg):
                        raw_bold_panel.append((slug, mk))
        else:
            # Native courses keep master-craftsman tips in courses.manifest.json + reader drawer
            if ct.lower().count("<!doctype") != 1:
                nested_doctype.append((slug, ct.lower().count("<!doctype")))
            if re.search(r'class="(?:toc-text|toc-stage-head)"[^>]*>[^<]*\*\*', ct) or re.search(r'class="toc-stage-head"><span>[^<]*\*\*', ct) or re.search(r'data-title="[^"]*\*\*', ct):
                raw_bold_toc.append(slug)
            ct_plain_body = re.sub(r"(?is)<(script|style|pre|code)\b[^>]*>.*?</\1>", "", ct)
            if (
                "$$" in ct_plain_body
                or r"\text{" in ct_plain_body
                or r"\frac{" in ct_plain_body
                or re.search(r"(?<!\$)\$(?!\s)(?!\d)[^$\n\u4e00-\u9fff]{1,80}?(?<!\s)\$(?!\$)", ct_plain_body)
            ):
                raw_latex_leaks.append(slug)
            else:
                for fm in re.finditer(r'class="formula-(?:box|inline)"[^>]*>(.*?)</(?:div|span)>', ct, re.S):
                    if re.search(r"\\[a-zA-Z]{2,}", fm.group(1)):
                        raw_latex_leaks.append(slug)
                        break
            for wm in re.finditer(r'<div class="widget-embed" id="([^"]+)">\s*<style[^>]*>(.*?)</style>', ct, re.S):
                wid, sc = wm.group(1), wm.group(2)
                if sc.count("{") != sc.count("}"):
                    widget_css_bad.append((slug, wid, sc.count("{"), sc.count("}")))
                if re.search(r"(?m)(?:^|\})\s*body\s*\{", sc):
                    widget_css_bad.append((slug, wid, "bare_body"))
            wdir = HUB / "courses" / slug / "widgets"
            if wdir.exists():
                for wf in wdir.glob("*.html"):
                    wt = wf.read_text(encoding="utf-8", errors="ignore")
                    if "data-theme" not in wt and ".dark" not in wt and "prefers-color-scheme" not in wt and "var(--" not in wt:
                        widgets_no_dark.append(f"{slug}/{wf.name}")

    # Check expandedTracks IDs in assets/app.js
    appjs_text = (HUB / "assets" / "app.js").read_text(encoding="utf-8")
    reg_track_ids = {t["id"] for t in MANIFEST["tracks"]}
    exp_m = re.search(r"expandedTracks\s*=\s*new Set\(\[([^\]]+)\]\)", appjs_text)
    dead_exp = []
    if exp_m:
        for tid in re.findall(r'["\']([^"\']+)["\']', exp_m.group(1)):
            if tid not in reg_track_ids:
                dead_exp.append(tid)

    if master_missing_manifest:
        errors.append(f"Courses missing v2 master manifest fields: {master_missing_manifest[:10]}")
    if master_missing_inline:
        errors.append(f"Courses missing visible inline master section: {master_missing_inline[:10]}")
    if master_bad_pos:
        errors.append(f"Dynamic mirrors with ZTJH_MASTER_END inside wiped <main>: {master_bad_pos}")
    if nested_doctype:
        errors.append(f"Native courses with nested <!doctype>: {nested_doctype[:10]}")
    if raw_bold_toc:
        errors.append(f"Native courses with raw ** in TOC/data-title/stage-head: {raw_bold_toc[:10]}")
    if raw_bold_panel:
        errors.append(f"Mirror panels with raw ** leaks: {raw_bold_panel[:10]}")
    if widgets_no_dark:
        errors.append(f"Native widgets missing dark-mode/theme rules: {widgets_no_dark[:10]}")
    if widget_css_bad:
        errors.append(f"Embedded widget CSS errors (unbalanced braces / bare body): {widget_css_bad[:10]}")
    if meta_md_leak:
        errors.append(f"Manifest metadata fields containing raw markdown (` or **): {meta_md_leak[:10]}")
    if raw_latex_leaks:
        errors.append(f"Native HTML files containing raw unrendered LaTeX: {raw_latex_leaks[:10]}")
    if missing_hl:
        errors.append(f"Courses missing offline code highlighter: {missing_hl[:10]}")
    if dup_injections:
        errors.append(f"Courses with duplicate/missing ZTJH_HL or ZTJH_ORDER markers: {dup_injections[:10]}")
    if appendix_drift:
        errors.append(f"Appendix source/HTML drift (book.md vs main HTML): {appendix_drift[:10]}")
    if notes_remnants:
        errors.append(f"Courses with leftover notes box remnants: {notes_remnants[:10]}")
    if dead_exp:
        errors.append(f"Dead expandedTracks IDs in app.js: {dead_exp}")

def check_scratch_and_mirrors(errors: list[str]) -> str:
    # 6. Verify scratch untouched count (graceful when run under a different Windows user profile)
    scratch_root = Path(MANIFEST["scratch_root"])
    mirror_courses = [c for c in MANIFEST["courses"] if c.get("source_dir")]
    missing_mirrors = [c["slug"] for c in mirror_courses if not (HUB / "courses" / c["slug"] / c["main_html"]).exists()]
    if missing_mirrors:
        errors.append(f"Missing mirrored courses in courses/: {missing_mirrors}")
    if scratch_root.exists():
        scratch_dirs = [p for p in scratch_root.iterdir() if p.is_dir()]
        if len(scratch_dirs) != 17:
            errors.append(f"Expected 17 dirs in scratch, found {len(scratch_dirs)}")
        scratch_status = f"Scratch top-level dirs intact: {len(scratch_dirs)}"
    else:
        scratch_status = f"Scratch source path absent on this Windows user (skipped); mirrored courses intact in courses/: {len(mirror_courses)}/15"
    return scratch_status


def print_summary(errors: list[str], html_files, courses, done_keys, ext_script_hits, gstatic_hits, scratch_status) -> None:
    # Summary
    print(f"Verified HTML files scanned: {len(html_files)}")
    print(f"Courses: {len(courses)} (IT={CATALOG['stats']['itCourses']}, hobby={CATALOG['stats']['hobbyCourses']}), Lessons={CATALOG['stats']['totalLessons']}, Size={CATALOG['stats']['totalMB']}MB")
    print(f"Unique done keys: {len(done_keys)} / {len(courses)}")
    print(f"External scripts: {len(ext_script_hits)}, gstatic remnants: {len(gstatic_hits)}")
    print(scratch_status)

    if errors:
        print("FAIL:")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("PASS: ZeroToJobHub static portal passed all checks!")

def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError) as exc:
        print(f"[WARN] stdout/stderr UTF-8 reconfigure unavailable: {exc}", file=sys.__stderr__)
    errors: list[str] = []
    courses = CATALOG["courses"]
    check_portal_files(errors)
    ext_script_hits: list[tuple[str, str]] = []
    gstatic_hits: list[str] = []
    check_course_files(errors, courses, ext_script_hits, gstatic_hits)
    check_done_keys(errors, courses)
    check_external_and_offline_links(errors, ext_script_hits, gstatic_hits)
    check_sibling_links(errors)
    check_index_html(errors, courses)
    manifest_courses = {c["slug"]: c for c in MANIFEST["courses"]}
    check_deep_course_quality(errors, manifest_courses)
    check_roadmap_and_prereqs(errors, manifest_courses)
    check_master_handbook_and_regressions(errors, manifest_courses)
    scratch_status = check_scratch_and_mirrors(errors)
    html_files = [HUB / "index.html"] + sorted((HUB / "courses").rglob("*.html"))
    done_keys = [c["doneKey"] for c in courses if c.get("doneKey")]
    print_summary(errors, html_files, courses, done_keys, ext_script_hits, gstatic_hits, scratch_status)
    if errors:
        print("FAIL:")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("PASS: ZeroToJobHub static portal passed all checks!")


if __name__ == "__main__":
    main()
