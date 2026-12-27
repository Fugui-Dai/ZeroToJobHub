# ZeroToJobHub 待补充事项清单（外部 AI 复核用）

**日期：** 2026-12-27　　**仓库：** `E:\ZeroToJobHub`　　**依据：** `docs/curriculum-ladder-audit.csv`（174 行全量）、`docs/curriculum-ladder-standard.md`、`docs/curriculum-ladder-all-courses-2026-12-27.md`

> 这份文档是「还差什么」的清单，交给别的 AI 扫。数字都能从 `docs/curriculum-ladder-audit.csv` 复算；做完 4 门附录 D 样板（Phase 68）后的现状。

## 0. 一句话

全站 174 门 / 5,006 课 / 47.60 MB / 303 HTML / verify PASS。**仍有 69 门 <400 字/课需要补**（73 门 <400 减去已补 4 门样板）；其中求职核心 31 门（P0 7 / P1 4 / P2 20），非核心 38 门。另有「不是字数」的旧账和证据/验证/就业缺口。**不能写「学会保证找到工作」。**

## 1. 前提与读法

- `字/课` = 主 Markdown 非空白字符 ÷ `catalog.lessons`。**是筛查线索，不是评级**；真正的五级标准见 `docs/curriculum-ladder-standard.md`（可观察产出 + 可运行证据 + 自测 + 诚实边界）。
- `prereqLevel` 是先修门槛（零基础 75 / 需先修 55 / 进阶 44），不是「学完等级」。
- 174/174 逐门记录已在 `docs/curriculum-ladder-all-courses-2026-12-27.md`；完整 174 行数据在 `docs/curriculum-ladder-audit.csv`。

## 2. 已做过、不要重复的（Phase 66–68）

- Phase 66：修 5 个硬伤：TS `isTodo` 只验 id→加 title；Python 附录 C 补 `test_notes.py`（3/3 OK）；数据工程第14课 6 维度拆 6；C HTTP `gen` 代际号；两门逆向课 lessons 26→24（全站 5,009→5,005）。
- Phase 67：加花生壳（`backend-zero-to-first-api` 第 23 课）、扩写 Apifox（`software-testing-automation-course` 第 8 课）；5,005→5,006。
- Phase 68：立 `docs/curriculum-ladder-standard.md`、`docs/curriculum-ladder-audit.csv`；给 4 门最薄核心课各加「附录 D：五级阶梯通关实验」：`cloud-arch-iac-finops-course` 301.9、`backend-perf-troubleshooting-course` 353.9、`distributed-systems-consensus-course` 342.0、`high-concurrency-net-io-course` 372.1（仍 <400，只算样板）。

## 3. 待补充 · P0（求职核心、<300 字/课、7 门）

| # | slug | group | 课 | 先修 | 字/课 |
|---|---|---|---:|---|---:|
| 1 | `opengl-es-graphics-course` | client | 22 | 进阶 | 262.5 |
| 2 | `ai-video-consistency-course` | ai | 22 | 零基础 | 264.8 |
| 3 | `css-modern-layout-course` | dev | 24 | 零基础 | 275.2 |
| 4 | `harmonyos-arkts-course` | client | 24 | 需先修 | 276.6 |
| 5 | `backend-business-patterns-course` | dev | 24 | 需先修 | 285.0 |
| 6 | `android-app-zero-to-pro` | client | 24 | 需先修 | 285.2 |
| 7 | `nosql-storage-sharding-course` | dev | 24 | 需先修 | 291.6 |

## 4. 待补充 · P1（求职核心、300–330 字/课、4 门）

| # | slug | group | 课 | 先修 | 字/课 |
|---|---|---|---:|---|---:|
| 1 | `oracle-database-course` | dev | 24 | 需先修 | 315.1 |
| 2 | `comfyui-workflow-mastery` | ai | 24 | 零基础 | 315.4 |
| 3 | `diffusion-image-ai-course` | ai | 20 | 需先修 | 316.2 |
| 4 | `bluetooth-wifi-wireless-course` | client | 24 | 需先修 | 325.4 |

## 5. 待补充 · P2（求职核心、330–400 字/课、20 门）

| # | slug | group | 课 | 先修 | 字/课 |
|---|---|---|---:|---|---:|
| 1 | `auth-security-iam-course` | dev | 24 | 需先修 | 330.8 |
| 2 | `sql-zero-to-pro` | dev | 24 | 零基础 | 342.6 |
| 3 | `cv-embodied-ai-course` | ai | 20 | 进阶 | 343.2 |
| 4 | `spatial-3d-blender-xr` | client | 20 | 零基础 | 345.1 |
| 5 | `ai-ml-zero-foundation` | ai | 22 | 零基础 | 350.4 |
| 6 | `webpack-build-course` | dev | 24 | 需先修 | 355.2 |
| 7 | `git-zero-to-pro` | dev | 24 | 零基础 | 359.2 |
| 8 | `av-ffmpeg-webrtc-course` | client | 24 | 进阶 | 361.4 |
| 9 | `n8n-dify-coze-workflow-course` | ai | 22 | 零基础 | 361.5 |
| 10 | `classic-ml-xgboost-course` | ai | 22 | 进阶 | 366.4 |
| 11 | `rl-llm-alignment-course` | ai | 20 | 进阶 | 368.2 |
| 12 | `car-projection-dev-course` | client | 22 | 进阶 | 369.1 |
| 13 | `regex-compiler-ast-course` | dev | 22 | 需先修 | 374.6 |
| 14 | `mobile-h5-course` | dev | 20 | 需先修 | 382.9 |
| 15 | `graphics-shader-webgl-course` | client | 20 | 需先修 | 388.1 |
| 16 | `enterprise-secops-course` | dev | 24 | 进阶 | 393.2 |
| 17 | `rust-systems-course` | dev | 24 | 需先修 | 393.8 |
| 18 | `pytorch-ai-engineering-course` | ai | 24 | 进阶 | 394.0 |
| 19 | `kotlin-zero-to-job` | dev | 26 | 零基础 | 397.7 |
| 20 | `game-client-platforms-course` | client | 22 | 进阶 | 398.4 |

## 6. 待补充 · P3（非求职核心、<400 字/课、38 门；按需、最低优先）

| # | slug | group | 课 | 先修 | 字/课 |
|---|---|---|---:|---|---:|
| 1 | `jianying-capcut-course` | biz | 24 | 零基础 | 217.0 |
| 2 | `cnc-machining-cad-cam-course` | hw | 24 | 需先修 | 220.1 |
| 3 | `electrician-strong-current-course` | hw | 26 | 零基础 | 224.0 |
| 4 | `adobe-after-effects-course` | biz | 24 | 需先修 | 224.7 |
| 5 | `adobe-premiere-pro-course` | biz | 26 | 零基础 | 225.4 |
| 6 | `zipai-paohuzi-zero-to-pro` | life | 22 | 零基础 | 230.5 |
| 7 | `hardware-fasteners-metal-course` | hw | 24 | 零基础 | 241.7 |
| 8 | `adobe-photoshop-course` | biz | 26 | 零基础 | 243.2 |
| 9 | `mold-injection-stamping-course` | hw | 24 | 零基础 | 250.9 |
| 10 | `poker-cards-zero-to-pro` | life | 22 | 零基础 | 271.3 |
| 11 | `mahjong-zero-to-pro` | life | 24 | 零基础 | 279.0 |
| 12 | `btc-eth-tron-principles-course` | hw | 18 | 零基础 | 280.6 |
| 13 | `adobe-illustrator-course` | biz | 24 | 零基础 | 287.5 |
| 14 | `workplace-comm-ppt-course` | start | 20 | 零基础 | 299.4 |
| 15 | `writing-ip-indie-global` | biz | 20 | 零基础 | 300.6 |
| 16 | `autocad-solidworks-course` | hw | 24 | 零基础 | 304.5 |
| 17 | `pmp-agile-presales-course` | biz | 22 | 零基础 | 307.4 |
| 18 | `personal-finance-tax-course` | finance | 20 | 零基础 | 309.9 |
| 19 | `company-finance-accounting-course` | finance | 24 | 零基础 | 314.9 |
| 20 | `cs-math-logic-foundation` | start | 24 | 零基础 | 320.8 |
| 21 | `electronics-circuits-foundation` | hw | 24 | 零基础 | 323.2 |
| 22 | `quantum-computing-intro` | hw | 20 | 进阶 | 324.4 |
| 23 | `negotiation-nvc-comm` | start | 20 | 零基础 | 330.9 |
| 24 | `automotive-electronics-adas` | hw | 22 | 进阶 | 331.8 |
| 25 | `learning-pkm-course` | start | 20 | 零基础 | 343.6 |
| 26 | `business-law-ip-compliance` | finance | 22 | 零基础 | 346.3 |
| 27 | `paodekuai-zero-to-pro` | life | 20 | 零基础 | 349.9 |
| 28 | `cybersecurity-privacy-course` | start | 20 | 零基础 | 355.4 |
| 29 | `photo-video-editing-course` | biz | 22 | 零基础 | 363.6 |
| 30 | `ai-livestreaming-course` | biz | 22 | 需先修 | 368.0 |
| 31 | `semiconductor-chip-dev-course` | hw | 24 | 进阶 | 374.2 |
| 32 | `ai-video-generation-course` | biz | 22 | 零基础 | 375.0 |
| 33 | `supply-chain-lean-qa` | biz | 20 | 零基础 | 381.6 |
| 34 | `first-aid-cpr-sleep-health` | life | 20 | 零基础 | 387.6 |
| 35 | `asset-allocation-investing-basics` | finance | 24 | 零基础 | 388.7 |
| 36 | `computer-basics-first-mile` | start | 20 | 零基础 | 396.8 |
| 37 | `finance-macro-economics-course` | finance | 24 | 零基础 | 398.2 |
| 38 | `livestreaming-zero-to-pro` | biz | 22 | 零基础 | 398.5 |

## 7. 不是字数的旧账（必须补）

- `data-engineering-warehouse`（384）：数字已修；仍缺带数据集的完整 ODS→DWD→DWS→ADS 实验。
- `spring-cloud-alibaba-course`（526）、`modern-re-ecosystem-rea-course`（636）：字数够但上轮审计点「承诺 > 成品」，要改内容深度（真可跑）。
- 147 门逐门都要核：「是否有可运行例子 + 测试命令 + 预期输出 + 失败路径」。字数补上≠达标。
- 4 门已补附录 D 的（302/354/342/372）仍 <400，只算样板，需复评。

## 8. 目录之外还缺（证据 / 验证 / 就业）

1. **逐门证据底账**：尚无 `data/course-evidence.json`（`evidence_tier / job_targets / artifacts / last_verified / known_gaps`），也无 `scripts/check_evidence.py`。现在的 `docs/curriculum-ladder-audit.csv` 只是字数筛查，非「学完证据」。
2. **可运行验证**：`verify_hub.py` 只是静态（303 HTML、链接、计数、JS 语法）。没有 174 门实跑记录：需要抽样或逐门跑小实验并留输出。
3. **就业证据**：没有真实 JD 抽样、没有 3 位零基础读者试读、没有外部评审。只能写「就业闸门」，不能写「保证就业」。
4. **文档小项（已顺手改）**：`PLAN.md` 顶部旧 171门/4,937课/45.33MB/33条 → 已改为 174门/5,006课/47.60MB/34条、152→157 原生。
5. **未提交**：`git status` 有一批工作区改动（上轮+本轮）未 commit；按规则用户未要求，不 commit。

## 9. 验收命令（复算）

```
cd E:\ZeroToJobHub
python scripts/build_catalog.py   # [OK] courses=174 ... lessons=5006 ...
python scripts/verify_hub.py      # 303 HTML / 174 / 5006 / 47.6MB / PASS
```

复算：`docs/curriculum-ladder-audit.csv` 里 `chars_per_lesson<400` 的行 = 73（含已补4门）；排除 4门=69；P0=7 P1=4 P2=20 P3=38（=69）。

*供外部 AI 审阅 · 2026-12-27*
