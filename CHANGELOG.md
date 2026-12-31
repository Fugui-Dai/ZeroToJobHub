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

## [1.0.14] - 2026-12-31

### Added
- **2 Zero-Dependency Starter Projects** (`projects/`):
  - `projects/sql-ledger-analytics-starter/` (`5` files, `20.5 KB`): SQLite double-entry ledger, T+1 reconciliation SQL, and window-function reports; cross-linked into `sql-zero-to-pro`, `billing-ledger-reconciliation-fin-core`, `wechat-alipay-payment-course`, and `backend-business-patterns-course`.
  - `projects/mini-http-api-go-starter/` (`4` files, `12.0 KB`): pure Go stdlib `net/http` with `/healthz`, token-bucket rate limit, request ID JSON logs, timeout, and graceful shutdown; cross-linked into `go-backend-course`, `api-grpc-graphql-course`, `high-concurrency-net-io-course`, and `distributed-systems-consensus-course`.
- **Round 10 Capstone Deliverables (`158 / 158`, PM `PASS`)**: appended compact discipline-typed `#### 毕业最小交付` cards across all `158` missing/weak native courses (`0` cross-course duplicate paragraphs across `>=3` courses).
- **Round 11 + Round 12 Full `199 / 199` Native Tech Course 3-Tier Code Walkthroughs (PM `PASS`)**:
  - Upgraded `R11` (`77` courses) and `R12` (`122` courses) so **all `199 / 199` native tech courses** now feature **`Lv1` runnable beginner code (with Chinese comments, exact run commands, expected output & real error/fix) → `Lv2` industry-standard layered directory tree + incremental engineering code → `Lv3` production readiness gate + STAR resume metric**.
  - Verified `0` real `TODO`/omission placeholders, `0` hardcoded secrets, `0` cross-course duplicate code blocks (`>=3` courses), `0` broken `../` links, `0` mirror tampering, `329` exact `<figure class="ztjh-inline-illus">`, `353` origin cards, and `72` open `ztjh-deepdive` blocks.
- **Permanent Authoring Standard Updated**: added Section 10 ("速懂五拍法 + 难点拆解 + 防术语炸弹 + 毕业最小交付") to `docs/COURSE_AUTHORING_STANDARD.md`.

### Changed
- **Round 9 Concise Clarity & De-Walling Overhaul (`171` courses, PM `PASS`)**: restructured dense prose walls into scannable bullets/tables/subheadings while preserving all code, safety redlines (`220V/380V`, `RDP Level 2`, `BKIN`, `3.3V`, `12356`, disclaimers): full-hub native `wall_lessons` **`430 → 25` (-94.2%)**, `huge_p (≥280c)` **`202 → 17` (-91.6%)**, `long_p (≥180c)` **`4,036 → 380` (-90.6%)**, `slow_open` **`1,268 → 59` (-95.3%)**, `unsplit` **`974 → 187` (-80.8%)**.
- **Baseline Docs Sync**: updated `README.md`, `AGENTS.md`, and `CHANGELOG.md` to verified live baseline (`353` courses, `43` tracks, `70` roadmaps, `11,432` lessons, `8` runnable starter projects, `102.11 MB`, `catalog.js?v=784c35ab`).

### Fixed
- **ESP32-IDF `panel_budget.cpp` Bandwidth Formula Bug**: fixed `frame_ms` in `esp32-idf-lvgl-iot-firmware-course` (`chapters/book.md` + HTML) from multiplying by `protocol_efficiency` to dividing by effective bytes/sec (`bus_mhz * 1e6 * protocol_efficiency`), clarifying 8-bit parallel byte-clock units (`1-bit SPI` ÷ 8) and updating expected outputs (`9.79ms → 13.55ms PASS`, `32.64ms → 45.18ms FAIL`).

## [1.0.13] - 2026-12-31

### Added
- **2 Hardware Starter Projects** (`projects/`):
  - `projects/esp32-springboot-mysql-starter/` (`12` files): MySQL 8.4 LTS schema (`iot_device`, `iot_telemetry`, `uk_device_sample`, `idx_device_time`), JDK 21 + Spring Boot `3.5.16` backend (`JdbcTemplate` parameterized SQL, constant-time SHA-256 `X-Device-Token` check, `INSERT IGNORE` idempotency, env-only credentials), and Arduino-ESP32 `3.x` client (`secrets.h.example` + LAN IP warning). Cross-linked from `esp32-arduino-micropython-zero-to-master-course` Lesson 33.
  - `projects/stm32-freertos-cmake-starter/` (`9` files): modern CMake (`>=3.22`, C11, `-Wall -Wextra -Werror`) + `arm-none-eabi-gcc` toolchain, `FreeRTOSConfig.h`, linker template, zero-malloc ring buffer (`app_ringbuf.c/h`), and `main.c` skeleton. Cross-linked from `stm32-hal-rtos-baremetal-course` Lesson 6.
  - Added `projects/reverse-engineering-lab/README.md` (defense-only teaching note).
- **JavaGuide Note Benchmark & Round 4 (`R4-T1 ~ R4-T10`, PM `PASS`)**: closed `105/105` gaps across `15` native backend/JVM/DB courses with `8/8` accuracy redlines (`JDK 15+` biased locking deprecated, `JDK 14` CMS removed, `-Xlog:gc*`, Redlock controversy, MCP/FC authz, Redo+Binlog 2PC, `VarHandle`, `rewriteBatchedStatements`); added `docs/JAVAGUIDE_NOTE_BENCHMARK_2026-12-31.md`.
- **ESP32 9-Step Closure (`Round 7`, PM `PASS`)**: enriched `esp32-arduino-micropython-zero-to-master-course` (`32 → 33` lessons + appendix) with 9-step beginner roadmap, Arduino IDE 2.x step-by-step & 6-error matrix, MCU C/C++ 8-unit primer, Classic BT vs BLE matrix (`nRF Connect`), HTTP POST + Token, valid Home Assistant MQTT Auto-Discovery JSON, **new Lesson 33 (`ESP32 → Spring Boot 3.x → MySQL 8.x`)**, and linked `smarthome-ha-esphome-nodered-course` into `esp32-ai-voice-maker-pro` roadmap.
- **STM32/MCU 8-Topic Expansion & Deprecation Reference (`Round 8`, PM `PASS`)**: expanded `stm32-hal-rtos-baremetal-course` (`32+3 → 40+4` = `44` articles) covering `GD32/AT32/APM32/CH32/RP2040/RP2350`, `SEGGER RTT`/`CmBacktrace`/`PulseView`/`Keil AC6`, `W25Q64`/`LittleFS`/`FlashDB`, `FreeRTOS vs RT-Thread vs Zephyr`, `nRF52/53/54` (`nRF Connect SDK`), `FOC`/`SVPWM`/`BKIN`, `RDP` & `CubeProgrammer CLI`, `MISRA-C` 10 redlines, and **`Appendix D`** (`14` deprecated/superseded MCU technologies & modern replacements).

### Changed
- **H5 Responsive & Full-Site Layout Unification (`unified-theme.css?v=20`, `reader-chrome.js?v=13`)**: fixed mobile horizontal overflow, topbar scrolling, and `code` wrapping; moved live `.search-box` into sidebar top on fixed-sidebar mirrors, unified `.progress-card` & `button.toc-filter` selectors (fixing `linux-ubuntu-course` pill bug), and aligned desktop sidebar & reading sheet spacing across all `353` courses.
- **Taxonomy Streamlining**: deleted `cat-ball-sports` (`球类运动`, `6` courses / `196` lessons, `359 → 353` courses, `71 → 70` roadmaps); split `cat-embedded` (`嵌入式开发`, `5` courses) out of `cat-circuits-embedded` (`电路与芯片`, `4` courses); renamed `cat-git-qa` to `Git / SVN`.
- **2026 Freshness Sync (`Round 5`, PM `PASS`)**: aligned `27` courses + `version_baseline` (`.NET 10 LTS`, `JDK 21/25 LTS`, `Android 16 / API 36`, `Next.js 16`, `Tailwind v4`, `PHP 8.4/8.5`, `Laravel 12/13`, `Rust 2024 Edition`, `ESP-IDF v5→v6`), added 2026 AI Agent framework matrix, synced `353/353` `verified_date = 2026-12`.
- **Full-Hub Closure (`Round 6`, PM `PASS`)**: expanded all `609` thin core lessons (`<260` chars → `0` remaining, `0` R2 blacklist / cross-course dupes), linked `projects/` into `52` core job courses, appended `career-interview-ai-portfolio` to `39` career roadmaps (`41` total), filled all `27` missing `official_links`, and shrunk wide ASCII flowcharts (`0` lines `>96` real display width in `R6-T9` queue).
- **Release Docs Sync**: updated `README.md`, `AGENTS.md`, and `CHANGELOG.md` to verified live baseline (`353` courses, `43` tracks, `70` roadmaps, `11,432` lessons, `98.60 MB`); removed `scripts/__pycache__`.

## [1.0.12] - 2026-12-31

### Added
- **Standalone Course**: added `led-matrix-marquee-rgb-course` (`LED 变色灯带与街边门头跑马灯/广告屏实战`, `20 课 + 2 附录`) inside `cat-iot` and attached to `esp32-ai-voice-maker-pro` roadmap — covering RGB/WS2812B/SK6812/WS2815/**COB RGBIC**, `FastLED 3.10.x` (`RMT5` & S3 16-way parallel), **`WLED`** zero-code web flashing, **Huidu `HD-WF2 / HD-WF4`** ESP32-S3 controller boards, `MAX7219` + `16×16` CJK fonts, `P10/P5/P4/P2.5/P1.8`, `HUB75 / HUB75E` (`LCD_CAM + GDMA`, `ICN2038S/FM6126A/ICN2053`, `3840Hz` PWM), safe `ESP32-S3 N16R8` pinout avoiding `GPIO 35/36/37`, 2 Wi-Fi projects, `5V` high-current wiring safety, and `220V` electrician redlines.
- **6-Layer Semantic Emphasis & Callout System** (`unified-theme.css?v=17`, `reader-chrome.js?v=12`, `prompts/semantic_emphasis_color_system_prompt.md`): keeps `~93.7%` bold text crisp ink bold while highlighting `danger` (red), `warn` (amber), `tip` (green), `concept` (blue), and `meta` (violet) across Light / Dark / Sepia / Print modes — including idempotent `MutationObserver` support for all `18` dynamic mirror/data-driven courses and unified callout styling.
- **Permanent Authoring Standards & Templates**: added `docs/COURSE_AUTHORING_STANDARD.md` (9 Golden Rules incl. anti-use boundary, architecture evolution `MVC/MVP/MVVM/MVI`, `DAO/Mapper/Repository` & `Entity/DTO/VO`), `docs/YOUDAO_NOTE_TEMPLATE.md` (1-page template + Java before/after sample + CLI ledger project), and synced `AGENTS.md` to live baseline.
- **Standalone Track `软件测试` (`cat-qa-testing`)**: split software testing out of `cat-git-qa` (`Git 与协作`, `5` courses) and grouped all `4` QA/testing courses (`software-testing-automation-course`, `api-load-testing-k6-jmeter-pytest`, `mobile-app-qa-appium-maestro-perf`, `frontend-testing-playwright-vitest`) together (`42 → 43` tracks).

### Changed
- **Beginner-First Taxonomy & Ordering Cleanup**:
  - Removed `programming-zero-primer` (`①编程入门与程序思维`) and dissolved `cat-cs-foundation` (`入门与计基` / `计基与面试`), routing all `8` courses to natural domain tracks so `dev` now opens directly on **`Web 前端`**.
  - Reordered `11` tracks strictly from `零基础 → 入门 → 主线进阶 → 压轴/专项` (`cat-english`, `cat-java-jvm`, `cat-backend-arch`, `cat-olap-mq`, `cat-linux-cloud`, `cat-git-qa`, `cat-mobile-desktop`, `cat-ai-model`, `cat-circuits-embedded`, `cat-iot`, `cat-pilates-posture`), reassigned global `order` `1..359`, and fixed `prereq_level` badges on `c-zero-to-job` (`零基础`) and `mobile-app-qa-appium-maestro-perf` (`入门`).
- **Round 2 & Round 3 Full-Hub Content Polish (PM Audited `PASS`)**:
  - Populated `version_why` & `diff_vs_prev` across `359/359` courses in `data/course-origins.json` (`0` markdown leaks, `0` Mad-Libs template phrases after R2 rework).
  - Closed `922` mentor-standard gaps across `328` native courses (`dontuse`, `method`, `tools`, `project`, `quiz`, `diagram0`), keeping `329/329` inline WebP illustrations, `72/72` open `ztjh-deepdive` blocks, `18/18` mirrors/data-driven courses untouched, and total size at **`98.78 MB`**.

## [1.0.11] - 2026-12-31

### Added
- **Universal Reader Chrome Bridge** (`assets/course-runtime/reader-chrome.js?v=11`): zero-dependency idempotent enhancer unifying `html.ztjh-embedded` iframe detection, `hub_prefs_v1` / `ztjh:theme` `postMessage` sync, `2px` top scroll-progress hairline, back-to-top button, `Esc` drawer close, and responsive table scroll wrappers across all `359` courses (bridging 17 mirror courses + `practical-english-course`).
- **Reusable Origin & Version History Prompt**: `prompts/origin_version_history_upgrade_prompt.md`.

### Changed
- **Unified Reader v9.0 (`unified-theme.css?v=16` & `course.css?v=11`)**: unified `52px` (`44px` embedded) frosted single-line topbar, `32px` control geometry, `296px` quiet sidebar, editorial card rhythm, and **exact homepage-matched container spacing** (`max-width: 1280px; margin: 0 auto`, `36px` desktop / `28px` tablet / `14px` mobile padding).
- **100% Course Origin & Version History Coverage (`359 / 359`)**: populated `36` missing entries in `data/course-origins.json` (`323 → 359`), deeply enriched `20` flagship versioned courses (incl. `html-css-js-foundation` explaining `HTML`, `HTML5`, why no `HTML6`, and `HTML5 vs HTML 4/XHTML`) with `version_why` and `diff_vs_prev`, cleaned `6` markdown leaks, and re-injected cards across all `359` courses (`0` missing, `0` duplicates).
- **Content-Driven Lesson Merging & Appendix Cleanup**:
  - Merged `7` courses' explicit `上/中/下` & `一/二` split lessons (`-9` cards), `122` courses' tiny contiguous appendices (`-175` cards), and `128` orphan extra appendix stage banners (synced `book.md` levels across `189` courses).
  - Applied semantic content-driven merges across `8` fragmented/duplicate-heavy courses (`-98` cards, incl. `spatial-3d-blender-xr` & `game-client-platforms-course` internal duplicates) with rebuilt matching TOCs (`341/341` native `cards == toc == total`).
- **Optional Reading Blocks Expanded by Default**: set all `75` `details.ztjh-deepdive` ("选读") blocks across `23` courses to `open` (HTML + `book.md`), keeping quiz/answer boxes collapsed.
- **Course Removed**: cleanly deleted `cli-terminal-shell-foundation` (`命令行与环境基础`, `360 → 359` courses, `11,645 → 11,621` lessons, `course-origins.json` `324 → 323`), updated `25` course prereqs, `8` roadmaps (all `71/71` start from `零基础`), `32` external files, and `assets/app.js` fallback.
- **Illustration Hygiene**: removed `2` empty placeholder sections (`6` cards in `apple-dev-course` & `android-framework-course`), removed `1` duplicate anatomy image in `abs-core-fatloss-course` (HTML + disk), translated `4` English captions to Chinese, cleaned `2` stale bottom-gallery notes in `pilates-zero-to-pro`, and relocated `25` misplaced `lesson-1` diagrams into their exact matching topic lessons.

### Fixed
- **Focus Mode Preamble & Postamble Leak (`341` native courses)**: tagged leading blocks (`一分钟学习坐标`, `三课分工`, `环境清单`, `origin-card`, etc.) as `.ztjh-preamble` (shown only on Lesson 1) and trailing blocks (`实战要点与随身工具箱`, etc.) as `.ztjh-postamble` (shown only on the last lesson) in `course.js?v=10` & `unified-theme.css?v=16`.
- **`embedded-course` iframe Menu Button**: changed `html.ztjh-embedded .topbar .brand` to `:not(:has(.menu-btn))` so the `☰ 目录` button remains accessible inside the portal iframe.
- **Empty Lesson Cards (`34 → 0`)**: moved spilled `附录 D` content inside `javascript-core-course #lesson-53` (`###` → `####`, keeping all 3 inline illustrations) and removed `33` empty `附录 B/C` placeholder stubs across HTML & `book.md`.
- **Duplicate SVG Marker IDs**: namespaced `arr`/`arr-ok`/`arr-warn` across 10 inline SVGs in `cpp-zero-to-job` (`0` real duplicate DOM IDs repo-wide).
- **Index Stats & Cache Hashes**: synced `index.html` static counters (`359` courses, `11,621` lessons) and SHA-256 `?v=` cache-buster hashes.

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
