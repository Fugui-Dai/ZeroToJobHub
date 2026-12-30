# Changelog

All notable changes to **ZeroToJobHub** are documented in this file.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and Semantic Versioning.

## [Unreleased]

### Added
- `LICENSE` (MIT License for portal code, runtime scripts, and tooling).
- `CHANGELOG.md` documenting project releases and verified milestones.
- `.github/workflows/verify.yml` CI workflow running `node --check`, `scripts/verify_hub.py`, and `scripts/release_check.py --check-only` on pushes and pull requests to `main`.
- `scripts/release_check.py` single-command build, content-hash cache-buster sync, and full verification runner.

### Changed
- **8-Theme Color Unification & WCAG AA Compliance**: Synced themes `g/a/b/c` (light) and `h/d/e/f` (dark) across `assets/styles.v4.css`, `assets/course-runtime/unified-theme.css`, and `assets/app.js` with every primary/secondary/muted/accent/button text pair verified ≥ `5.4:1` (`<4.5:1` failures = `0`).
- **Reader Visual Harmony**: Aligned `.code-head`, `.copy-btn`, `.callout`, and `.badge-*` styling inside `unified-theme.css`; removed italic comments in `code_highlight.js` to avoid jagged CJK italics on Windows.
- **UX & Accessibility Polish**:
  - Replaced `◐` theme glyphs with matching 2px stroke SVG icons in `index.html`.
  - Added inline `× 重置筛选` button and `aria-pressed` states on Shelf filter tabs.
  - Added sticky 8-domain jump bar at the top of the Roadmap mind-map view.
  - Added subtle reader iframe loading progress bar and fade-in transition.
  - Exposed card favorite button on touch devices via `@media (hover: none)`.
  - Fixed card cover focus-ring clipping and increased small hit targets / sub-10px labels.
- **Portability**: Made `scripts/build_catalog.py` resolve `HUB_ROOT / "courses"` automatically on Linux/macOS/Windows CI runners before falling back to `manifest["courses_root"]`.

### Fixed
- Fixed `lesson_order_badges.js` dark-mode selector leak that unintentionally overwrote the light-mode `深入` stage dot color.
- Fixed active favorite star (`#ff9f0a` / `#1d1d1f`, `8.19:1`) and completed mind-map badge (`#047857` / `#fff`, `5.48:1`) contrast failures.
- Removed mismatched background image preview from theme `a` (极简纯白) swatch card.

## [1.0.10] - 2026-12-30

### Highlights
- **Scale & Verified Baseline**: `360` courses (`IT=218`, `hobby=142`), `11,645` lessons, `43` flat single-level tracks across 8 domains, `71` roadmaps (`360/360` coverage, `71/71` starting from `零基础`), `678` HTML files, `97.18 MB` courses footprint.
- **Taxonomy Consolidation (Plan A)**: Merged `76 → 43` clean, short-titled single-level tracks (3–14 courses each, zero 1–2 course orphan tracks) and moved misgrouped tracks (`前沿科学`, `Web3`, desktop GUI) into their proper domains.
- **Course Pruning (26 Courses Removed Cleanly)**:
  - Removed `电脑与办公` (7 courses incl. `个人网络安全、隐私保护与防骗常识`), `土木与建筑` (5 courses), `前沿科学通识` (7 courses), and `机械·模具与数控` (7 courses; retained 3 electrician/PLC/new-energy courses under `强电与工控`).
  - Removed all associated covers, thumbnails, illustration folders, origin entries (`course-origins.json` `total=324`), cross-course prereq links, and updated affected roadmaps; repo-wide orphan/remnant scan = `0`.
- **Repeated Lesson-Top Deduplication**: Stripped `699` repeated template paragraphs/tables across 14 courses (9 product/business/UI + 5 mobile courses; kept once on Lesson 1 only, `-0.48 MB`) and restored `programming-zero-primer`'s inline illustration (`01-ipo-variable-box.webp`).
- **Verification**: `scripts/verify_hub.py` passed (`EXIT 0`, `678` HTML files, `360/360` unique `doneKey`s, `0` external scripts, `0` gstatic, `17/17` read-only mirrors intact).

## [1.0.9] - 2026-12-30

### Highlights
- **Scale & Verified Baseline**: `386` courses (`IT=237`, `hobby=149`), `12,425` lessons (`+16` expanded lessons in Java SE `24→34` & Kotlin `26→32`), `76` flat single-level categories, `72` roadmaps (`386/386` coverage, `72/72` starting from `零基础`), `726` HTML files, `103.67 MB` courses footprint.
- **UI & Reader Overhaul**: Precision Docs default themes (`G · 极光白纸` / `H · 曜石深空`), reader prev/next vs continuous scroll switch, detailed card layout, inline `.webp` illustration embedding across lessons (`340 / 340` disk-to-HTML parity, including recovered illustrations in `computer-basics-first-mile` & `java-core-se-course`), removal of redundant bottom galleries & gambling/card courses.
- **11-Notebook Textbook Benchmark & 40 Core Courses Upgrade (`T1–T12`)**:
  - Produced 11 independent non-overwriting benchmark plans covering Java SE, C++/Qt 6/LVGL, Kotlin, Mobile, Frontend/WeChat, Python, Go/Redis, Database/SQL, Git/SVN/GitLab, AI Agent/Local LLM, and Software Testing.
  - Upgraded 40 core benchmark courses with concise learning coordinates, standardized 4-column comparison tables, enclosed ASCII architecture/flow box diagrams, and modern API/security corrections while stripping all robotic boilerplate from the remaining 328 general courses (`-10.46 MB` noise removed).
- **Roadmap & Release Verification**: Prepended zero-base prerequisites (`cli-terminal-shell-foundation`, `html-css-js-foundation`) to `go-cloud-native-microservices` and `wechat-ecosystem-fullpath`; `scripts/release_check.py` & `scripts/verify_hub.py` passed `100%` (`0` external scripts, `0` gstatic, `386/386` unique `doneKey`s, `17/17` read-only mirrors intact).

## [1.0.3] - 2026-12-29

### Highlights
- **Scale**: `364` courses (`IT=226`, `hobby=138`), `11,458` lessons, `31` flat single-level tracks, `57` roadmaps (`364/364` coverage, `0` prerequisite inversions), `699` HTML files.
- **Deep Slimming & Repo Cleanup**: Removed obsolete draft plans, temp artifacts, and `__pycache__`; recompressed `443` WebP illustrations (`57.45 MB → 21.54 MB`); split lazy-loaded `data/course-details.js` (`586.6 KB`) from `data/catalog.js` (`596.1 KB`); trimmed redundant filler across all 31 tracks and removed all `今日(小)练习` sections.
- **Roadmap Upgrade**: Expanded `52 → 57` roadmaps and slimmed `zero-beginner-start` to a focused beginner path.
- **UI & Reader Stability**: Removed homepage footer; enabled embedded compact topbar inside reader iframe; fixed CJK italics in course prose; verified `640` Doubao placeholder slots (`6` fulfilled, `634` pending).
- **Verification**: `scripts/verify_hub.py` passed (`0` external `<script>`, `0` `gstatic` remnants, `364/364` unique `doneKey`s, `17/17` mirrored courses intact).

## Earlier History
- `a25d54b` — Expanded to `180` courses (Pilates, hiking, cooking, renting, car care, audit), replaced 72-lesson practical English, 55 sub-tracks / 36 roadmaps, Wave 1 security rewrites.
- `59493b7` — Expanded to `174` courses (finance, reverse-engineering lab, card game), v4 design system & Today view, offline code highlighter & dual-layer ordering badges.
- `db7ee86` — Expanded to `169` courses, split domestic & cross-border e-commerce, enriched thin courses, fixed sidebar & formula bugs, added brand logo & covers.
- `c32372f` — Initial commit.
