#!/usr/bin/env python3
"""
Builds data/catalog.js, data/catalog.json, and data/search-index.js
from data/courses.manifest.json + mirrored courses in E:\\ZeroToJobHub\\courses\\.
Works cleanly under both file:// (script globals) and http://localhost.
"""

from __future__ import annotations

import html
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

HUB_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = HUB_ROOT / "data"
MANIFEST_PATH = DATA_DIR / "courses.manifest.json"


def strip_tags(s: str) -> str:
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def extract_headings(course_html_path: Path, slug: str) -> list[str]:
    text = course_html_path.read_text(encoding="utf-8", errors="ignore")
    found: list[str] = []
    seen: set[str] = set()

    def push(raw: str) -> None:
        clean = strip_tags(raw)
        clean = re.sub(r"`([^`]+)`", r"\1", clean)
        clean = clean.replace("已学完", "").strip(" -·|")
        if not clean or len(clean) < 3 or len(clean) > 90:
            return
        if clean.lower() in {"目录", "搜索", "附录", "本课目标", "核心原理"}:
            return
        if re.search(r"待补图解占位|可交由豆包生成|豆包配图|占位图解|^\s*P-\d{3,4}\b", clean):
            return
        if clean not in seen:
            seen.add(clean)
            found.append(clean)

    # Special case: apple-dev-course embeds Markdown JSON inside <script id="course-data">
    if slug == "apple-dev-course":
        m = re.search(r'<script[^>]+id=["\']course-data["\'][^>]*>(.*?)</script>', text, re.S)
        if m:
            try:
                md_str = json.loads(m.group(1).strip())
                for line in md_str.splitlines():
                    hm = re.match(r"^#{2,3}\s+(.+)$", line.strip())
                    if hm:
                        push(hm.group(1))
            except (ValueError, TypeError) as exc:
                print(f"[WARN] apple-dev-course embedded course-data fallback skipped: {exc}", file=sys.stderr)

    # Extract standard h2/h3 headings (excluding scripts/styles)
    cleaned = re.sub(r"(?is)<(script|style)\b.*?</\1>", "", text)
    for m in re.finditer(r"(?is)<h[23]\b[^>]*>(.*?)</h[23]>", cleaned):
        push(m.group(1))

    # Fallback: TOC links if HTML renders lessons dynamically from JS data
    if len(found) < 8:
        for m in re.finditer(r'["\']title["\']\s*:\s*["\']([^"\']{4,80})["\']', text):
            push(m.group(1))

    # Keep index compact & snappy (up to 130 distinct titles per course)
    return found[:130]


def extract_terms(course_html_path: Path, slug: str) -> str:
    """Extract compact high-signal body terms (inline code, protocols, error codes, steel grades) for deep search."""
    text = course_html_path.read_text(encoding="utf-8", errors="ignore")
    body = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", text)
    # Strip image placeholder / illustration card markup so search index stays clean
    body = re.sub(r"(?is)<figure\b[^>]*class=[\"'][^\"']*ztjh-(?:illus|ph)[^\"']*[\"'][^>]*>.*?</figure>", " ", body)
    body = re.sub(r"(?is)<div\b[^>]*class=[\"'][^\"']*ztjh-ph[^\"']*[\"'][^>]*>.*?</div>", " ", body)
    body = re.sub(r"assets/illustrations/[^\s\"'<>]+", " ", body)
    body = re.sub(r"\bP-\d{3,4}\b", " ", body)
    tokens: list[str] = []
    seen: set[str] = set()
    skip = {
        "true", "false", "null", "none", "http", "https", "html", "css", "div", "span",
        "class", "code", "utf-8", "px", "rem", "em", "br", "hr",
        "assets", "illustrations", "doubao", "webp", "placeholder", "ztjh",
    }

    def add(tok: str) -> None:
        t = tok.strip(".,;:()[]{}\"'`/\\")
        if len(t) < 2 or len(t) > 36:
            return
        low = t.lower()
        if low in skip or low in seen or low.isdigit():
            return
        if "assets/illustrations" in low or low.endswith(".webp") or re.fullmatch(r"p-\d{3,4}", low):
            return
        seen.add(low)
        tokens.append(t)

    for m in re.finditer(r"(?is)<code\b[^>]*>(.*?)</code>", body):
        raw = strip_tags(m.group(1))
        for part in re.findall(r"[A-Za-z][A-Za-z0-9_./:+=-]{1,28}", raw):
            add(part)
        if len(tokens) >= 120:
            break
    # Also grab prominent technical tokens (ALL_CAPS, mixed case like Argon2id/FluxGuidance, H7/g6, S136)
    if len(tokens) < 120:
        plain = strip_tags(body)
        plain = re.sub(r"assets/illustrations/[^\s\"'<>]+|\bP-\d{3,4}\b|豆包[^\s，。、）)]*", " ", plain)
        for part in re.findall(r"\b(?:[A-Z]{2,}[0-9A-Z_/-]*|[A-Z][a-z]+[A-Z][A-Za-z0-9]*|[A-Z]\d+[A-Za-z0-9/]*)\b", plain):
            add(part)
            if len(tokens) >= 120:
                break
    return " ".join(tokens[:120])


def dir_size_bytes(path: Path) -> int:
    total = 0
    for f in path.rglob("*"):
        if f.is_file():
            total += f.stat().st_size
    return total


def write_text_atomic(path: Path, text: str) -> None:
    """Write UTF-8 text atomically so a crash never leaves a half-written data file."""
    tmp_path = path.with_name(path.name + ".tmp")
    with tmp_path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp_path, path)


def compact_catalog_entry(entry: dict) -> dict:
    """Omit repeated default scalars while preserving every field's runtime semantics."""
    defaults = {
        "themeAdapter": "data-theme",
        "isStateObj": False,
        "isBundle": False,
        "illustrationCount": 0,
        "prereqLevel": "零基础",
        "prereqNote": "无需先修基础",
        "accent": "#0f766e",
        "officialLinksCount": 0,
        "versionBaseline": "",
        "verifiedDate": "",
    }
    result = dict(entry)
    for key, default in defaults.items():
        if result.get(key) == default:
            result.pop(key, None)
    for key in ("extras", "prerequisites", "widgets", "tags", "allKeys"):
        if result.get(key) == []:
            result.pop(key, None)
    result.pop("updatedAt", None)
    return result


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError) as exc:
        print(f"[WARN] stdout/stderr UTF-8 reconfigure unavailable: {exc}", file=sys.__stderr__)
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    local_courses = HUB_ROOT / "courses"
    courses_root = local_courses.resolve() if local_courses.is_dir() else Path(manifest["courses_root"]).resolve()

    catalog_courses = []
    course_details = {}
    search_index = []
    total_lessons = 0
    it_count = 0
    hobby_count = 0
    domain_counts: dict[str, int] = {}
    total_bytes = 0

    for c in sorted(manifest["courses"], key=lambda x: x.get("order", 999)):
        cdir = courses_root / c["slug"]
        main_path = cdir / c["main_html"]
        if not main_path.exists():
            raise FileNotFoundError(f"Main HTML missing: {main_path}")

        # Verify extras exist
        valid_extras = []
        for ex in c.get("extras", []):
            ep = cdir / ex["path"]
            if not ep.exists():
                raise FileNotFoundError(f"Extra HTML missing: {ep}")
            valid_extras.append({
                "label": ex["label"],
                "href": f"courses/{c['slug']}/{ex['path']}",
            })

        # Verify hobby widgets listed in course.json (for display tags)
        widgets_meta = []
        cfg_file = cdir / "course.json"
        if cfg_file.exists():
            ccfg = json.loads(cfg_file.read_text(encoding="utf-8"))
            for w in ccfg.get("widgets", []):
                widgets_meta.append(w["label"])

        c_bytes = dir_size_bytes(cdir)
        main_kb = round(main_path.stat().st_size / 1024, 1)
        total_bytes += c_bytes
        total_lessons += int(c["lessons"])
        g = c["group"]
        domain_counts[g] = domain_counts.get(g, 0) + 1
        if g in ("dev", "client", "ai", "hw"):
            it_count += 1
        else:
            hobby_count += 1

        cover_by_group = {
            "start": "cover-start", "dev": "cover-dev", "client": "cover-client", "ai": "cover-ai",
            "hw": "cover-hw", "biz": "cover-biz", "finance": "cover-finance", "life": "cover-life",
        }
        custom_cover = HUB_ROOT / "assets" / "covers" / "by-course" / f"cover-{c['slug']}.jpg"
        resolved_cover = (
            f"assets/covers/by-course/cover-{c['slug']}.jpg"
            if custom_cover.exists()
            else f"assets/covers/{cover_by_group.get(g, 'cover-dev')}.jpg"
        )

        # Count offline WebP illustrations available for this course
        ill_dir = HUB_ROOT / "assets" / "illustrations" / c["slug"]
        ill_count = len(list(ill_dir.glob("*.webp"))) if ill_dir.is_dir() else 0

        entry = {
            "slug": c["slug"],
            "group": c["group"],
            "track": c["track"],
            "title": c["title"],
            "shortTitle": c["short_title"],
            "summary": c["summary"],
            "lessons": int(c["lessons"]),
            "metaTag": c["meta_tag"],
            "tags": c.get("tags", []),
            "isBundle": bool(c.get("is_bundle", False)),
            "illustrationCount": ill_count,
            "href": f"courses/{c['slug']}/{c['main_html']}",
            "cover": resolved_cover,
            "mainFile": c["main_html"],
            "mainKB": main_kb,
            "dirMB": round(c_bytes / (1024 * 1024), 2),
            "extras": valid_extras,
            "officialLinksCount": len(c.get("official_links", [])),
            "versionBaseline": c.get("version_baseline", ""),
            "verifiedDate": c.get("verified_date", ""),
            "prereqLevel": c.get("prereq_level", "零基础"),
            "prereqNote": c.get("prereq_note", "无需先修基础"),
            "prerequisites": c.get("prerequisites", []),
            "widgets": widgets_meta,
            "accent": c.get("accent", "#0f766e"),
            "doneKey": c.get("done_key"),
            "allKeys": c.get("all_keys", []),
            "themeAdapter": c.get("theme_adapter", "data-theme"),
            "updatedAt": datetime.fromtimestamp(main_path.stat().st_mtime).strftime("%Y-%m-%d %H:%M"),
            "isStateObj": c["slug"] == "apple-dev-course",
        }
        catalog_courses.append(compact_catalog_entry(entry))
        course_details[c["slug"]] = {
            "officialLinks": c.get("official_links", []),
            "masterTips": c.get("master_tips", []),
            "masterTools": c.get("master_tools", []),
            "masterPitfall": c.get("master_pitfall", ""),
            "masterWorkflow": c.get("master_workflow", ""),
        }

        headings = extract_headings(main_path, c["slug"])
        search_index.append([
            c["slug"],
            headings,
            extract_terms(main_path, c["slug"]),
        ])

    catalog_obj = {
        "generatedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "stats": {
            "totalCourses": len(catalog_courses),
            "itCourses": it_count,
            "hobbyCourses": hobby_count,
            "domainCounts": domain_counts,
            "totalLessons": total_lessons,
            "totalMB": round(total_bytes / (1024 * 1024), 2),
        },
        "domains": manifest.get("domains", []),
        "tracks": manifest["tracks"],
        "roadmaps": manifest["roadmaps"],
        "courses": catalog_courses,
    }

    catalog_json_courses = []
    for entry in catalog_courses:
        det = course_details.get(entry["slug"], {})
        catalog_json_courses.append({**entry, **det})

    catalog_json_obj = {**catalog_obj, "courses": catalog_json_courses}
    write_text_atomic(
        DATA_DIR / "catalog.json",
        json.dumps(catalog_json_obj, ensure_ascii=False, indent=2),
    )
    write_text_atomic(
        DATA_DIR / "catalog.js",
        "window.HUB_CATALOG = " + json.dumps(catalog_obj, ensure_ascii=False, separators=(",", ":")) + ";\n",
    )
    write_text_atomic(
        DATA_DIR / "course-details.js",
        "window.HUB_COURSE_DETAILS = " + json.dumps(course_details, ensure_ascii=False, separators=(",", ":")) + ";\n",
    )
    write_text_atomic(
        DATA_DIR / "search-index.js",
        "window.HUB_SEARCH_INDEX = " + json.dumps(search_index, ensure_ascii=False, separators=(",", ":")) + ";\n",
    )

    total_headings = sum(len(x[1]) for x in search_index)
    idx_kb = (DATA_DIR / "search-index.js").stat().st_size / 1024
    cat_kb = (DATA_DIR / "catalog.js").stat().st_size / 1024
    det_kb = (DATA_DIR / "course-details.js").stat().st_size / 1024
    print(
        f"[OK] courses={len(catalog_courses)} (IT={it_count}, hobby={hobby_count}), "
        f"lessons={total_lessons}, total_size={catalog_obj['stats']['totalMB']}MB, "
        f"catalog.js={cat_kb:.1f}KB, course-details.js={det_kb:.1f}KB, "
        f"search-index.js={idx_kb:.1f}KB ({total_headings} headings)"
    )


if __name__ == "__main__":
    main()
