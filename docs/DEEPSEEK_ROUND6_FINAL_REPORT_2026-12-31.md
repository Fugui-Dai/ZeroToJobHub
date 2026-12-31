# ZeroToJobHub 第六轮完工报告（R6-T1～R6-T10）

> 生成时间：2026-12-31 03:38:49 UTC  
> 状态：`DONE`  
> 结论：`R6-T1 ~ R6-T10` 全部清空，三次独立自检完成，最终门禁 PASS。

## 1. 最终结论

- 全站：353 门课程（IT 216 / hobby 137）、335 门原生 builder 课、43 个分类、70 条路线、11,423 节正课、98.36 MB。
- 结构保活：内联 WebP 图解 329 张、起源卡 353 张、原生课 `cards == toc == total` 335/335、`ztjh-deepdive open` 72/72、外部脚本 0。
- 薄课闭环：78 门 609 节全部完成三遍复核；当前纯文本最小 381、最大 887 字符，越界 0，套话/机械模板黑名单 0 命中。
- 闭环资源：4 套工程挂接 49 门目标课，全站检出工程链接课程 50 门；41 条职业向路线收尾；27/27 门官方链接已补齐。
- 红线：总仓体积 98.36 MB ≤ 100.5 MB；18 门镜像/数据驱动受保护课程本轮未触碰；未执行 Git 写入、未开浏览器、未新建测试文件。

## 2. 最终门禁原样输出

### 2.1 `inject_origins.py`

```text
[OK] inject_origins: updated=0 / 353, missing=0
```

### 2.2 `build_catalog.py`

```text
[OK] courses=353 (IT=216, hobby=137), lessons=11423, total_size=98.36MB, catalog.js=580.4KB, course-details.js=562.6KB, search-index.js=1592.2KB (17126 headings)
```

- `data/catalog.js` MD5：`6004dcd9b23e2d276e186796a8966be2`；前 8 位：`6004dcd9`。
- `index.html` 已同步 `data/catalog.js?v=6004dcd9` 与 `statTotalLessons=11,423`。

### 2.3 `release_check.py --check-only`

```text
[OK] CSS brace balance verified (4 files)
[OK] JS syntax verified (5 files)
[OK] release_check --check-only passed
```

### 2.4 `verify_hub.py` 末尾 5 行原样输出

```text
Courses: 353 (IT=216, hobby=137), Lessons=11423, Size=98.36MB
Unique done keys: 353 / 353
External scripts: 0, gstatic remnants: 0
Scratch source path absent on this Windows user (skipped); mirrored courses intact in courses/: 17/17
PASS: ZeroToJobHub static portal passed all checks!
```

## 3. 三次独立自检

### Pass 1｜精写、重建与精准回注

- 78 门 609 节均按 `thin_lesson_map` 逐节施工，重建后按 lesson 精确回注 `.prereq-card`、既有图解，并执行起源卡注入。
- 逐节长度对照见本报告第 4 节；所有课程最终 `pass1=ok`。

### Pass 2｜反灌水、事实与链接复核

```text
thin_lessons=609
thin_plain_min=381
thin_plain_max=887
thin_out_of_range=[]
banned_hits=[]
diagram_over96=0
remaining_code_or_config_over96=54
official_link_unique_urls=45
official_link_network_errors=0
```

- 黑名单扫描模式（12 项，均 0 命中）：`结合本节主题`；`对照本课核心目标`；`从输入到输出的完整闭环`；`最小可验证闭环`；`把本节拆成可复用模块`；`核对权限、授权与不可逆边界`；`留证：权限清单`；`设置正常、边界与失败用例`；`完成最小闭环并保留可复现产物`；`闭卷复盘「`；`遇到「`；`请给出判断步骤，并说明最容易误用的地方`。
- T9 余下 54 个超宽 fenced block 经逐块识别为代码/配置，不是 ASCII 框图；折行会破坏代码语义，因此保留。

### Pass 3｜结构、体积与红线

```text
courses=353
native_builder_courses=335
lessons=11423
inline_illustrations=329
origin_cards=353
cards_eq_toc_eq_total=335/335
deepdive_open=72/72
external_scripts=0
unified-theme.css=v20
reader-chrome.js=v13
course.css=v11
course.js=v10
mirrored_courses_intact=17/17
required_passed=true
```

## 4. 609 节薄课修复前后对照

> 说明：修正前取工单扫描快照 `work/r6_titles.json` 的 `plain` 值；修正后取当前 Markdown 严格纯文本字符数（排除代码围栏、HTML 标记、Markdown 标记与空白）。

### 4.1 78 门课程汇总

| 任务 | 课程 | 节数 | 修正前区间 | 修正后区间 | 结果 |
|---|---|---:|---:|---:|---|
| R6-T1 | `software-testing-automation-course` | 28 | 117–238 | 582–729 | 达标 |
| R6-T1 | `api-load-testing-k6-jmeter-pytest` | 21 | 131–243 | 557–800 | 达标 |
| R6-T1 | `mobile-app-qa-appium-maestro-perf` | 24 | 135–240 | 574–775 | 达标 |
| R6-T1 | `career-interview-ai-portfolio` | 23 | 131–231 | 663–887 | 达标 |
| R6-T2 | `github-tools-mastery` | 22 | 148–240 | 696–815 | 达标 |
| R6-T2 | `frontend-perf-core-web-vitals` | 13 | 130–231 | 539–680 | 达标 |
| R6-T2 | `kubernetes-sre-course` | 9 | 105–222 | 567–675 | 达标 |
| R6-T2 | `gitlab-bitbucket-gitea-selfhost` | 9 | 125–297 | 551–700 | 达标 |
| R6-T2 | `frontend-testing-playwright-vitest` | 6 | 159–212 | 564–667 | 达标 |
| R6-T2 | `auth-security-iam-course` | 5 | 72–248 | 614–752 | 达标 |
| R6-T2 | `enterprise-secops-course` | 5 | 62–261 | 475–689 | 达标 |
| R6-T2 | `blockchain-web3-course` | 5 | 208–236 | 644–663 | 达标 |
| R6-T2 | `uniapp-taro-cross-platform-course` | 4 | 162–267 | 596–804 | 达标 |
| R6-T2 | `backend-business-patterns-course` | 4 | 143–252 | 557–742 | 达标 |
| R6-T2 | `code-review-engineering-collaboration` | 4 | 172–237 | 572–699 | 达标 |
| R6-T2 | `webpack-build-course` | 3 | 204–226 | 639–695 | 达标 |
| R6-T3 | `backend-perf-troubleshooting-course` | 2 | 173–186 | 576–602 | 达标 |
| R6-T3 | `kotlin-zero-to-job` | 1 | 121–121 | 822–822 | 达标 |
| R6-T3 | `web-scraping-compliance-course` | 1 | 76–76 | 570–570 | 达标 |
| R6-T3 | `rust-systems-course` | 1 | 210–210 | 736–736 | 达标 |
| R6-T3 | `high-concurrency-net-io-course` | 1 | 97–97 | 646–646 | 达标 |
| R6-T3 | `distributed-systems-consensus-course` | 1 | 178–178 | 697–697 | 达标 |
| R6-T3 | `zero-trust-wireguard-ipv6-networking-course` | 1 | 186–186 | 710–710 | 达标 |
| R6-T3 | `applied-cryptography-encoding-course` | 1 | 235–235 | 754–754 | 达标 |
| R6-T3 | `reverse-engineering-zero-foundation` | 1 | 126–126 | 662–662 | 达标 |
| R6-T3 | `windows-internals-dfir-course` | 1 | 109–109 | 700–700 | 达标 |
| R6-T3 | `desktop-binary-analysis-defense-course` | 1 | 121–121 | 639–639 | 达标 |
| R6-T3 | `android-reverse-engineering-lab` | 1 | 228–228 | 778–778 | 达标 |
| R6-T4 | `game-server-netcode-sync-anticheat` | 24 | 194–242 | 574–673 | 达标 |
| R6-T4 | `game-design-economy-level-math` | 23 | 202–241 | 575–654 | 达标 |
| R6-T4 | `vulkan-metal-dx12-modern-gpu` | 20 | 184–239 | 596–761 | 达标 |
| R6-T4 | `spatial-3d-blender-xr` | 18 | 122–240 | 515–651 | 达标 |
| R6-T4 | `game-client-platforms-course` | 18 | 120–235 | 512–622 | 达标 |
| R6-T4 | `godot-4-indie-game-dev` | 17 | 196–242 | 576–654 | 达标 |
| R6-T4 | `unreal-engine-5-blueprint-cpp` | 12 | 216–244 | 603–667 | 达标 |
| R6-T4 | `graphics-shader-webgl-course` | 11 | 96–237 | 496–634 | 达标 |
| R6-T4 | `autosar-qnx-hypervisor-course` | 1 | 236–236 | 635–635 | 达标 |
| R6-T4 | `automotive-electronics-adas` | 1 | 177–177 | 583–583 | 达标 |
| R6-T5 | `ai-video-consistency-course` | 5 | 143–227 | 514–640 | 达标 |
| R6-T5 | `vibe-coding-course` | 4 | 177–235 | 562–605 | 达标 |
| R6-T5 | `comfyui-workflow-mastery` | 4 | 33–230 | 481–646 | 达标 |
| R6-T5 | `data-engineering-warehouse` | 4 | 144–226 | 519–627 | 达标 |
| R6-T5 | `ai-ml-zero-foundation` | 3 | 189–197 | 562–587 | 达标 |
| R6-T5 | `classic-ml-xgboost-course` | 3 | 146–183 | 506–549 | 达标 |
| R6-T5 | `n8n-dify-coze-workflow-course` | 2 | 62–202 | 441–595 | 达标 |
| R6-T5 | `mcp-a2a-agent-evals-course` | 2 | 156–260 | 643–756 | 达标 |
| R6-T5 | `cs-math-logic-foundation` | 2 | 134–223 | 504–600 | 达标 |
| R6-T5 | `dsa-algorithms-course` | 2 | 164–171 | 548–549 | 达标 |
| R6-T5 | `pytorch-ai-engineering-course` | 1 | 234–234 | 642–642 | 达标 |
| R6-T5 | `transformer-huggingface-course` | 1 | 213–213 | 588–588 | 达标 |
| R6-T5 | `rl-llm-alignment-course` | 1 | 234–234 | 701–701 | 达标 |
| R6-T6 | `drone-uav-course` | 3 | 159–171 | 538–556 | 达标 |
| R6-T6 | `electronics-circuits-foundation` | 2 | 177–221 | 564–597 | 达标 |
| R6-T6 | `semiconductor-chip-dev-course` | 2 | 163–207 | 577–597 | 达标 |
| R6-T6 | `led-matrix-marquee-rgb-course` | 2 | 210–224 | 599–649 | 达标 |
| R6-T7 | `adult-socialization-maturity-course` | 29 | 154–239 | 381–463 | 达标 |
| R6-T7 | `reverse-thinking-inversion-course` | 19 | 112–255 | 448–595 | 达标 |
| R6-T7 | `audit-zero-to-pro` | 18 | 175–256 | 382–462 | 达标 |
| R6-T7 | `relationship-marriage-boundaries-course` | 14 | 178–254 | 381–442 | 达标 |
| R6-T7 | `business-model-zero-to-master-course` | 13 | 116–269 | 386–447 | 达标 |
| R6-T7 | `workplace-upward-mgmt-course` | 11 | 162–238 | 398–506 | 达标 |
| R6-T7 | `sales-zero-to-master-course` | 11 | 69–229 | 382–414 | 达标 |
| R6-T7 | `systems-thinking-structured-course` | 10 | 210–238 | 509–538 | 达标 |
| R6-T7 | `public-speaking-impromptu-course` | 7 | 148–238 | 409–511 | 达标 |
| R6-T7 | `eq-expression-eye-voice-course` | 6 | 200–275 | 456–557 | 达标 |
| R6-T7 | `ai-product-manager-course` | 4 | 216–265 | 414–478 | 达标 |
| R6-T7 | `finance-macro-economics-course` | 4 | 181–255 | 395–461 | 达标 |
| R6-T7 | `workplace-comm-ppt-course` | 2 | 197–232 | 455–465 | 达标 |
| R6-T7 | `negotiation-nvc-comm` | 2 | 179–247 | 450–518 | 达标 |
| R6-T7 | `entrepreneurship-readiness-course` | 1 | 247–247 | 451–451 | 达标 |
| R6-T7 | `org-structure-roles-raci-course` | 1 | 227–227 | 418–418 | 达标 |
| R6-T8 | `scientific-parenting-family-edu-course` | 18 | 132–225 | 381–466 | 达标 |
| R6-T8 | `zipai-paohuzi-zero-to-pro` | 16 | 69–225 | 387–426 | 达标 |
| R6-T8 | `mahjong-zero-to-pro` | 14 | 106–214 | 383–426 | 达标 |
| R6-T8 | `travel-planning-safety-course` | 10 | 165–266 | 405–477 | 达标 |
| R6-T8 | `wardrobe-style-course` | 9 | 136–253 | 396–442 | 达标 |
| R6-T8 | `hiking-zero-to-pro` | 2 | 232–255 | 461–476 | 达标 |
| R6-T8 | `first-aid-cpr-sleep-health` | 2 | 207–241 | 406–464 | 达标 |

### 4.2 逐节对照表

#### R6-T1（96 节）

| 节 | 课程 | 标题 | 修正前 | 修正后 | 判定 |
|---|---|---|---:|---:|---|
| `lesson-2` | `software-testing-automation-course` | 第 2 课：错误、缺陷与失败：为什么要追到根因而不是互相甩锅 【零基础必修】 | 120 | 645 | 达标 |
| `lesson-3` | `software-testing-automation-course` | 第 3 课：测试级别与测试奖杯：单元、集成、端到端各承担什么 【零基础必修】 | 126 | 614 | 达标 |
| `lesson-4` | `software-testing-automation-course` | 第 4 课：黑盒、白盒与灰盒：观察位置决定能看见哪类问题 【零基础必修】 | 127 | 582 | 达标 |
| `lesson-5` | `software-testing-automation-course` | 第 5 课：需求可测性：在写用例前发现模糊、冲突和不可验证 【零基础必修】 | 117 | 590 | 达标 |
| `lesson-6` | `software-testing-automation-course` | 第 6 课：缺陷单黄金五要素：标题、环境、步骤、期望与实际 【零基础必修】 | 133 | 593 | 达标 |
| `lesson-7` | `software-testing-automation-course` | 第 7 课：等价类划分：用有限代表输入覆盖无限取值空间 【核心必学】 | 206 | 642 | 达标 |
| `lesson-10` | `software-testing-automation-course` | 第 10 课：状态迁移测试：订单、审批与支付不能只测某个静态页面 【核心必学】 | 210 | 661 | 达标 |
| `lesson-11` | `software-testing-automation-course` | 第 11 课：因果图与正交试验：控制组合爆炸而不是碰运气抽样 【核心必学】 | 210 | 655 | 达标 |
| `lesson-12` | `software-testing-automation-course` | 第 12 课：探索性测试：用学习、设计和执行同步发现未知问题 【核心必学】 | 207 | 641 | 达标 |
| `lesson-13` | `software-testing-automation-course` | 第 13 课：高质量测试用例：独立、可判定、可维护并能追踪需求 【核心必学】 | 215 | 648 | 达标 |
| `lesson-14` | `software-testing-automation-course` | 第 14 课：测试数据管理：唯一性、可回滚、最小化与隐私保护 【核心必学】 | 221 | 654 | 达标 |
| `lesson-15` | `software-testing-automation-course` | 第 15 课：测试环境与配置：环境差异本身就是一类缺陷来源 【核心必学】 | 210 | 656 | 达标 |
| `lesson-16` | `software-testing-automation-course` | 第 16 课：自动化的投入产出：先自动化稳定高频和高价值判断 【核心必学】 | 222 | 686 | 达标 |
| `lesson-17` | `software-testing-automation-course` | 第 17 课：Mock、Stub 与 Fake：隔离依赖时别把现实也隔离掉 【核心必学】 | 226 | 697 | 达标 |
| `lesson-18` | `software-testing-automation-course` | 第 18 课：Flaky 测试治理：先分类，再隔离，最后修根因 【核心必学】 | 213 | 659 | 达标 |
| `lesson-19` | `software-testing-automation-course` | 第 19 课：测试左移：从需求与设计阶段消除昂贵缺陷 【进阶精通】 | 212 | 642 | 达标 |
| `lesson-20` | `software-testing-automation-course` | 第 20 课：静态分析与代码评审中的质量视角 【进阶精通】 | 202 | 658 | 达标 |
| `lesson-21` | `software-testing-automation-course` | 第 21 课：CI 分层质量门禁：快速反馈在前，昂贵验证在后 【进阶精通】 | 213 | 666 | 达标 |
| `lesson-23` | `software-testing-automation-course` | 第 23 课：可观测性与告警测试：监控本身也会漏报和误报 【进阶精通】 | 215 | 703 | 达标 |
| `lesson-24` | `software-testing-automation-course` | 第 24 课：缺陷生命周期：从新建到关闭每一步都要有判断依据 【进阶精通】 | 205 | 649 | 达标 |
| `lesson-25` | `software-testing-automation-course` | 第 25 课：严重度与优先级：技术影响和业务处理顺序不是一回事 【进阶精通】 | 202 | 621 | 达标 |
| `lesson-26` | `software-testing-automation-course` | 第 26 课：质量度量：漏测率、逃逸率、返工率与波动率怎样定义 【进阶精通】 | 218 | 643 | 达标 |
| `lesson-27` | `software-testing-automation-course` | 第 27 课：反 Goodhart：为什么 Bug 数、用例数和自动化率会毒化团队 【进阶精通】 | 238 | 675 | 达标 |
| `lesson-28` | `software-testing-automation-course` | 第 28 课：风险驱动测试策略：把有限时间花在最大不确定性和影响上 【进阶精通】 | 217 | 652 | 达标 |
| `lesson-29` | `software-testing-automation-course` | 第 29 课：AI 辅助生成边界用例：把模型当灵感源，不当事实裁判 【进阶精通】 | 219 | 678 | 达标 |
| `lesson-30` | `software-testing-automation-course` | 第 30 课：可访问性与本地化质量：功能正确也不一定人人可用 【进阶精通】 | 213 | 664 | 达标 |
| `lesson-31` | `software-testing-automation-course` | 第 31 课：结课实战：电商大促变更的完整测试方案与发布签字 【进阶精通】 | 216 | 675 | 达标 |
| `lesson-32` | `software-testing-automation-course` | 第 32 课：QA 成长路径：从执行用例到质量工程与组织影响力 【进阶精通】 | 222 | 729 | 达标 |
| `lesson-2` | `api-load-testing-k6-jmeter-pytest` | 第 2 课：状态码、鉴权与幂等断言：从快乐路径走向真实边界 【零基础必修】 | 135 | 612 | 达标 |
| `lesson-3` | `api-load-testing-k6-jmeter-pytest` | 第 3 课：Postman 与 Bruno 协作集合：环境变量、示例和可版本化资产 【零基础必修】 | 151 | 655 | 达标 |
| `lesson-4` | `api-load-testing-k6-jmeter-pytest` | 第 4 课：测试数据与破坏性操作：先证明生产隔离再发请求 【零基础必修】 | 140 | 612 | 达标 |
| `lesson-5` | `api-load-testing-k6-jmeter-pytest` | 第 5 课：第一条接口冒烟链路：登录、查询、创建、清理与证据包 【零基础必修】 | 131 | 557 | 达标 |
| `lesson-6` | `api-load-testing-k6-jmeter-pytest` | 第 6 课：搭建 pytest + httpx 工程：配置、会话、日志与目录边界 【核心必学】 | 233 | 800 | 达标 |
| `lesson-7` | `api-load-testing-k6-jmeter-pytest` | 第 7 课：参数化用例与数据表：一份逻辑覆盖多组等价输入 【核心必学】 | 218 | 673 | 达标 |
| `lesson-8` | `api-load-testing-k6-jmeter-pytest` | 第 8 课：Fixture 生命周期：准备、依赖与 try/finally 自动清理 【核心必学】 | 239 | 719 | 达标 |
| `lesson-9` | `api-load-testing-k6-jmeter-pytest` | 第 9 课：Token 自动刷新与多角色夹具：让认证不再复制粘贴 【核心必学】 | 224 | 691 | 达标 |
| `lesson-10` | `api-load-testing-k6-jmeter-pytest` | 第 10 课：越权与水平隔离测试：换账号访问同一资源必须具备明确结果 【核心必学】 | 227 | 715 | 达标 |
| `lesson-11` | `api-load-testing-k6-jmeter-pytest` | 第 11 课：Allure 报告与 CI 质量门禁：失败必须能回答谁、在哪、为何 【核心必学】 | 228 | 711 | 达标 |
| `lesson-12` | `api-load-testing-k6-jmeter-pytest` | 第 12 课：OpenAPI 契约测试：路径、字段和必填项要与发布说明一致 【核心必学】 | 227 | 728 | 达标 |
| `lesson-16` | `api-load-testing-k6-jmeter-pytest` | 第 16 课：数据库断言与事务隔离：接口返回值正确不等于数据最终正确 【核心必学】 | 234 | 717 | 达标 |
| `lesson-20` | `api-load-testing-k6-jmeter-pytest` | 第 20 课：k6 阈值、场景与中止：用代码定义通过线和止损线 【进阶精通】 | 227 | 753 | 达标 |
| `lesson-21` | `api-load-testing-k6-jmeter-pytest` | 第 21 课：JMeter 梯度压测：线程组、CSV 数据、断言与结果后端 【进阶精通】 | 236 | 731 | 达标 |
| `lesson-22` | `api-load-testing-k6-jmeter-pytest` | 第 22 课：Locust 分布式压测：Python 任务、用户行为和 Worker 协调 【进阶精通】 | 243 | 765 | 达标 |
| `lesson-23` | `api-load-testing-k6-jmeter-pytest` | 第 23 课：拐点定位：把 TPS 平台期与 CPU、锁、连接池和 GC 曲线对齐 【进阶精通】 | 234 | 711 | 达标 |
| `lesson-24` | `api-load-testing-k6-jmeter-pytest` | 第 24 课：生产隔离与数据脱敏：只读上限、挡板和第三方费用闸门 【进阶精通】 | 234 | 685 | 达标 |
| `lesson-25` | `api-load-testing-k6-jmeter-pytest` | 第 25 课：容量模型与负载画像：用真实到达率而不是拍脑袋并发做规划 【进阶精通】 | 228 | 717 | 达标 |
| `lesson-26` | `api-load-testing-k6-jmeter-pytest` | 第 26 课：性能回归报告与验收签字：结论必须带环境、曲线和未测边界 【进阶精通】 | 236 | 722 | 达标 |
| `lesson-27` | `api-load-testing-k6-jmeter-pytest` | 第 27 课：大模型与 RAG 接口压测：首 Token、总时长、并发和费用一起算 【进阶精通】 | 232 | 738 | 达标 |
| `lesson-28` | `api-load-testing-k6-jmeter-pytest` | 第 28 课：结课实战：把接口门禁、容器依赖和压测流水线接成一条闭环 【进阶精通】 | 237 | 774 | 达标 |
| `lesson-3` | `mobile-app-qa-appium-maestro-perf` | 第 3 课：刘海、安全区、折叠屏与旋转：布局不能靠固定像素碰运气 【零基础必修】 | 135 | 574 | 达标 |
| `lesson-4` | `mobile-app-qa-appium-maestro-perf` | 第 4 课：深色模式、大字体与无障碍：系统设置改变时内容仍应可读可操作 【零基础必修】 | 137 | 604 | 达标 |
| `lesson-5` | `mobile-app-qa-appium-maestro-perf` | 第 5 课：首次启动与权限拒绝：定位、相机、通知被拒后仍要给出可恢复路径 【零基础必修】 | 135 | 588 | 达标 |
| `lesson-6` | `mobile-app-qa-appium-maestro-perf` | 第 6 课：弱网模型：延迟、抖动、丢包、限速与断网不是同一个问题 【核心必学】 | 214 | 669 | 达标 |
| `lesson-7` | `mobile-app-qa-appium-maestro-perf` | 第 7 课：断网重连、后台切前台与进程被杀：恢复必须依赖持久状态 【核心必学】 | 221 | 698 | 达标 |
| `lesson-9` | `mobile-app-qa-appium-maestro-perf` | 第 9 课：合规抓包：Charles、Proxyman 与 mitmproxy 的授权和边界 【核心必学】 | 235 | 748 | 达标 |
| `lesson-10` | `mobile-app-qa-appium-maestro-perf` | 第 10 课：边界响应 Mock：超时、空列表、重复数据、错误码与畸形字段 【核心必学】 | 226 | 723 | 达标 |
| `lesson-11` | `mobile-app-qa-appium-maestro-perf` | 第 11 课：测试账号、设备数据与隐私：截图和日志同样属于敏感资产 【核心必学】 | 221 | 686 | 达标 |
| `lesson-12` | `mobile-app-qa-appium-maestro-perf` | 第 12 课：Appium 架构与 Capabilities：理解会话如何驱动真实设备 【核心必学】 | 240 | 775 | 达标 |
| `lesson-13` | `mobile-app-qa-appium-maestro-perf` | 第 13 课：稳定定位与显式等待：少用层级 XPath，先找用户可见合同 【核心必学】 | 231 | 721 | 达标 |
| `lesson-14` | `mobile-app-qa-appium-maestro-perf` | 第 14 课：Maestro 声明式流程：用接近用户语言的 YAML 覆盖关键路径 【核心必学】 | 230 | 721 | 达标 |
| `lesson-15` | `mobile-app-qa-appium-maestro-perf` | 第 15 课：小程序与 H5 自动化边界：WebView、原生壳、深链和支付不能混为一谈 【核心必学】 | 236 | 755 | 达标 |
| `lesson-16` | `mobile-app-qa-appium-maestro-perf` | 第 16 课：云测真机农场与本地设备池：并行、隔离和结果可信度 【核心必学】 | 225 | 685 | 达标 |
| `lesson-18` | `mobile-app-qa-appium-maestro-perf` | 第 18 课：FPS、掉帧与卡顿：平均帧率会隐藏用户感知到的尖刺 【进阶精通】 | 218 | 712 | 达标 |
| `lesson-19` | `mobile-app-qa-appium-maestro-perf` | 第 19 课：内存泄漏排查：堆、常驻集、对象和页面生命周期要对齐 【进阶精通】 | 228 | 755 | 达标 |
| `lesson-20` | `mobile-app-qa-appium-maestro-perf` | 第 20 课：耗电、发热、流量与包体：体验成本也是质量指标 【进阶精通】 | 217 | 684 | 达标 |
| `lesson-21` | `mobile-app-qa-appium-maestro-perf` | 第 21 课：Crash 与 ANR：从用户现象到符号化栈和根因证据 【进阶精通】 | 227 | 737 | 达标 |
| `lesson-22` | `mobile-app-qa-appium-maestro-perf` | 第 22 课：低电量、低存储与低内存：资源紧张时才暴露的故障路径 【进阶精通】 | 227 | 717 | 达标 |
| `lesson-23` | `mobile-app-qa-appium-maestro-perf` | 第 23 课：灰度发布与回滚：监控指标、版本边界和用户分组要提前约定 【进阶精通】 | 230 | 676 | 达标 |
| `lesson-24` | `mobile-app-qa-appium-maestro-perf` | 第 24 课：Hybrid 与深链闭环：WebView、原生登录、分享跳转的上下文要连续 【进阶精通】 | 235 | 734 | 达标 |
| `lesson-25` | `mobile-app-qa-appium-maestro-perf` | 第 25 课：升级与数据迁移：老版本用户不能被新缓存和数据库结构卡死 【进阶精通】 | 231 | 681 | 达标 |
| `lesson-26` | `mobile-app-qa-appium-maestro-perf` | 第 26 课：移动安全专项：敏感存储、证书固定、备份与越权组件边界 【进阶精通】 | 228 | 775 | 达标 |
| `lesson-27` | `mobile-app-qa-appium-maestro-perf` | 第 27 课：专项测试报告与波动治理：每一条结论都绑定设备、版本和证据 【进阶精通】 | 229 | 712 | 达标 |
| `lesson-28` | `mobile-app-qa-appium-maestro-perf` | 第 28 课：结课实战：从设备矩阵到灰度门禁的一体化移动质量方案 【进阶精通】 | 226 | 773 | 达标 |
| `lesson-3` | `career-interview-ai-portfolio` | 第 3 课：ATS 简历结构：机器能读、人能扫、事实能核对 【零基础必修】 | 131 | 663 | 达标 |
| `lesson-6` | `career-interview-ai-portfolio` | 第 6 课：选择非玩具项目：真实痛点、真实约束和可验证用户 【核心必学】 | 215 | 800 | 达标 |
| `lesson-7` | `career-interview-ai-portfolio` | 第 7 课：项目架构图与取舍记录：让面试官看见思考而非框架名 【核心必学】 | 213 | 736 | 达标 |
| `lesson-8` | `career-interview-ai-portfolio` | 第 8 课：部署、在线演示与安全边界：可访问不等于可交付 【核心必学】 | 227 | 724 | 达标 |
| `lesson-9` | `career-interview-ai-portfolio` | 第 9 课：测试、压测与踩坑复盘：用证据证明系统不是只能跑通 【核心必学】 | 208 | 713 | 达标 |
| `lesson-10` | `career-interview-ai-portfolio` | 第 10 课：GitHub 与 README：让陌生人十分钟内判断代码质量 【核心必学】 | 216 | 772 | 达标 |
| `lesson-14` | `career-interview-ai-portfolio` | 第 14 课：初级系统设计面试：从需求、估算到接口和故障边界 【核心必学】 | 226 | 731 | 达标 |
| `lesson-15` | `career-interview-ai-portfolio` | 第 15 课：代码评审、在线编程与 Take-home：过程比炫技更重要 【核心必学】 | 231 | 739 | 达标 |
| `lesson-16` | `career-interview-ai-portfolio` | 第 16 课：行为面不是软技能附加题：合作、冲突与成长都要有事实 【核心必学】 | 209 | 730 | 达标 |
| `lesson-17` | `career-interview-ai-portfolio` | 第 17 课：失败、线上事故与职业空档：诚实结构比完美人设更可信 【核心必学】 | 218 | 722 | 达标 |
| `lesson-18` | `career-interview-ai-portfolio` | 第 18 课：AI 辅助模拟面试：生成追问、暴露空白、保留个人表达 【进阶精通】 | 218 | 712 | 达标 |
| `lesson-19` | `career-interview-ai-portfolio` | 第 19 课：AI 项目防线：数据流、模型边界、评测与成本要经得起追问 【进阶精通】 | 228 | 763 | 达标 |
| `lesson-20` | `career-interview-ai-portfolio` | 第 20 课：作品集站点与链接卫生：让证据稳定、快速、可访问 【进阶精通】 | 224 | 716 | 达标 |
| `lesson-21` | `career-interview-ai-portfolio` | 第 21 课：笔试群面与压力面：保持节奏、证据和边界感 【进阶精通】 | 210 | 700 | 达标 |
| `lesson-22` | `career-interview-ai-portfolio` | 第 22 课：反问面试官：判断岗位真实工作、团队健康与成长条件 【进阶精通】 | 214 | 712 | 达标 |
| `lesson-23` | `career-interview-ai-portfolio` | 第 23 课：薪资谈判基础：用岗位范围、能力和总包做理性沟通 【进阶精通】 | 217 | 729 | 达标 |
| `lesson-24` | `career-interview-ai-portfolio` | 第 24 课：期权、奖金与五险一金：纸面数字要换成可兑现价值 【求职考证】 | 221 | 757 | 达标 |
| `lesson-25` | `career-interview-ai-portfolio` | 第 25 课：劳动合同、试用期与竞业：签字前核对主体、期限和解除条件 【求职考证】 | 222 | 753 | 达标 |
| `lesson-26` | `career-interview-ai-portfolio` | 第 26 课：背调、Offer 风险与求职诈骗：保护证件、账号和证据 【求职考证】 | 230 | 743 | 达标 |
| `lesson-27` | `career-interview-ai-portfolio` | 第 27 课：职业空档与转行叙事：把时间线变成可信的能力积累 【求职考证】 | 218 | 728 | 达标 |
| `lesson-28` | `career-interview-ai-portfolio` | 第 28 课：Offer 比较与决策：从总包、成长、健康和地点做加权判断 【求职考证】 | 220 | 722 | 达标 |
| `lesson-29` | `career-interview-ai-portfolio` | 第 29 课：入职后三十天与长期证据库：让下一次求职更轻松 【求职考证】 | 219 | 682 | 达标 |
| `lesson-30` | `career-interview-ai-portfolio` | 第 30 课：结课实战：完成目标岗位简历、作品集与一场全流程模拟面试 【求职考证】 | 226 | 887 | 达标 |

#### R6-T2（89 节）

| 节 | 课程 | 标题 | 修正前 | 修正后 | 判定 |
|---|---|---|---:|---:|---|
| `lesson-2` | `github-tools-mastery` | 第 2 课：安全下载防李鬼五步铁律：官方仓库、发布页、校验与权限 【零基础必修】 | 154 | 749 | 达标 |
| `lesson-3` | `github-tools-mastery` | 第 3 课：开源许可证：MIT、Apache 2.0、GPL 与无许可证的区别 【零基础必修】 | 208 | 730 | 达标 |
| `lesson-4` | `github-tools-mastery` | 第 4 课：Issue、Watch 与 Release 订阅：把信息流变成可处理队列 【零基础必修】 | 148 | 696 | 达标 |
| `lesson-5` | `github-tools-mastery` | 第 5 课：访问与下载故障排查：代理、DNS、证书、Git 协议和限速 【零基础必修】 | 213 | 791 | 达标 |
| `lesson-8` | `github-tools-mastery` | 第 8 课：Projects v2 看板：字段、视图、自动化与迭代节奏 【核心必学】 | 217 | 741 | 达标 |
| `lesson-9` | `github-tools-mastery` | 第 9 课：CC Switch 与 AI 供应商配置：统一切换也要保护密钥 【核心必学】 | 230 | 740 | 达标 |
| `lesson-10` | `github-tools-mastery` | 第 10 课：Magpie 与 Windows 窗口放大：图形增强的兼容、性能与来源风险 【核心必学】 | 237 | 712 | 达标 |
| `lesson-11` | `github-tools-mastery` | 第 11 课：Orca 多 Agent 与 Git Worktree：并行协作前先隔离目录和权限 【核心必学】 | 236 | 783 | 达标 |
| `lesson-12` | `github-tools-mastery` | 第 12 课：GitHub Releases 自动化：标签、制品、说明与可重复发布 【核心必学】 | 237 | 722 | 达标 |
| `lesson-13` | `github-tools-mastery` | 第 13 课：GPG 提交签名：用本地私钥证明是谁创建并认可了提交 【核心必学】 | 227 | 755 | 达标 |
| `lesson-14` | `github-tools-mastery` | 第 14 课：SSH 提交签名：复用硬件或系统密钥的另一种信任链 【核心必学】 | 225 | 726 | 达标 |
| `lesson-15` | `github-tools-mastery` | 第 15 课：GitHub Packages：容器、npm、Maven 与通用包的权限和版本 【核心必学】 | 236 | 780 | 达标 |
| `lesson-18` | `github-tools-mastery` | 第 18 课：Dependabot：版本更新、安全更新与依赖升级噪声治理 【进阶精通】 | 227 | 732 | 达标 |
| `lesson-19` | `github-tools-mastery` | 第 19 课：Secret Scanning 与 Push Protection：泄露拦截和事后处置 【进阶精通】 | 232 | 762 | 达标 |
| `lesson-20` | `github-tools-mastery` | 第 20 课：CodeQL：用语义查询发现数据流与注入类风险 【进阶精通】 | 225 | 744 | 达标 |
| `lesson-21` | `github-tools-mastery` | 第 21 课：分支保护与 Rulesets：合并队列、必需检查与受控绕过 【进阶精通】 | 240 | 725 | 达标 |
| `lesson-22` | `github-tools-mastery` | 第 22 课：CODEOWNERS 与团队评审：责任目录、替补和所有权漂移 【进阶精通】 | 228 | 777 | 达标 |
| `lesson-25` | `github-tools-mastery` | 第 25 课：高效读懂陌生大项目：五分钟建地图，一天追清一条主链 【进阶精通】 | 228 | 724 | 达标 |
| `lesson-26` | `github-tools-mastery` | 第 26 课：本地构建与测试开源项目：隔离环境、最小改动和安全失败 【进阶精通】 | 226 | 740 | 达标 |
| `lesson-27` | `github-tools-mastery` | 第 27 课：提交第一个开源 PR：从复现 Issue 到可评审改动 【进阶精通】 | 219 | 717 | 达标 |
| `lesson-28` | `github-tools-mastery` | 第 28 课：维护者视角：Issue 分诊、标签、优先级与社区边界 【进阶精通】 | 223 | 746 | 达标 |
| `lesson-30` | `github-tools-mastery` | 第 30 课：结课实战：完成一个可信开源工具的选型、试用、审计与贡献包 【进阶精通】 | 238 | 815 | 达标 |
| `lesson-7` | `frontend-perf-core-web-vitals` | 第 7 课：关键渲染路径与阻塞资源`【核心必学】` | 187 | 621 | 达标 |
| `lesson-10` | `frontend-perf-core-web-vitals` | 第 10 课：懒加载、占位与避免 CLS`【核心必学】` | 169 | 573 | 达标 |
| `lesson-12` | `frontend-perf-core-web-vitals` | 第 12 课：代码分割、Tree Shaking 与首屏入口`【核心必学】` | 200 | 622 | 达标 |
| `lesson-16` | `frontend-perf-core-web-vitals` | 第 16 课：React 与 Vue 重复渲染精准定位`【核心必学】` | 231 | 656 | 达标 |
| `lesson-17` | `frontend-perf-core-web-vitals` | 第 17 课：请求瀑布、数据缓存与交互预取`【核心必学】` | 197 | 603 | 达标 |
| `lesson-18` | `frontend-perf-core-web-vitals` | 第 18 课：输入响应、乐观更新与反馈节奏`【核心必学】` | 175 | 588 | 达标 |
| `lesson-20` | `frontend-perf-core-web-vitals` | 第 20 课：CDN、压缩、边缘缓存与缓存键`【核心必学】` | 190 | 621 | 达标 |
| `lesson-22` | `frontend-perf-core-web-vitals` | 第 22 课：PWA 离线、安装与更新防白屏`【核心必学】` | 200 | 663 | 达标 |
| `lesson-25` | `frontend-perf-core-web-vitals` | 第 25 课：内存、GC 与性能长尾`【核心必学】` | 204 | 604 | 达标 |
| `lesson-26` | `frontend-perf-core-web-vitals` | 第 26 课：高性能动画与帧预算`【核心必学】` | 207 | 680 | 达标 |
| `lesson-27` | `frontend-perf-core-web-vitals` | 第 27 课：第三方脚本、标签管理与供应链预算`【核心必学】` | 169 | 581 | 达标 |
| `lesson-28` | `frontend-perf-core-web-vitals` | 第 28 课：A/B 实验、灰度与真实用户指标`【核心必学】` | 171 | 578 | 达标 |
| `lesson-29` | `frontend-perf-core-web-vitals` | 第 29 课：性能文化、容量评审与知识沉淀`【核心必学】` | 130 | 539 | 达标 |
| `lesson-12` | `kubernetes-sre-course` | 第 12 课 `【核心必学】` 互动工具——K8s Pod 异常状态秒查与救火路径器 | 105 | 675 | 达标 |
| `lesson-15` | `kubernetes-sre-course` | 第 15 课 `【核心必学】` GitHub Actions 自动化 CI/CD 流水线闭环 | 184 | 592 | 达标 |
| `lesson-16` | `kubernetes-sre-course` | 第 16 课 `【进阶精通】` GitOps 理念（Argo CD）：Git 是线上唯一真相。 | 184 | 614 | 达标 |
| `lesson-17` | `kubernetes-sre-course` | 第 17 课 `【进阶精通】` 基础设施即代码（Terraform / OpenTofu） | 173 | 632 | 达标 |
| `lesson-18` | `kubernetes-sre-course` | 第 18 课 `【核心必学】` 蓝绿发布与金丝雀灰度发布（把发版风险锁在 5%。） | 178 | 581 | 达标 |
| `lesson-19` | `kubernetes-sre-course` | 第 19 课 `【进阶精通】` 镜像瘦身与供应链安全（多阶段构建 + Trivy） | 170 | 578 | 达标 |
| `lesson-21` | `kubernetes-sre-course` | 第 21 课 `【核心必学】` SLI / SLO / Error Budget 错误预算（告别盲目追求 100%。） | 222 | 640 | 达标 |
| `lesson-22` | `kubernetes-sre-course` | 第 22 课 `【核心必学】` 高质量告警设计：终结“狼来了”告警疲劳 | 163 | 567 | 达标 |
| `lesson-23` | `kubernetes-sre-course` | 第 23 课 `【核心必学】` 线上 P0 应急指挥与无指责复盘（Blameless Postmortem） | 209 | 619 | 达标 |
| `lesson-5` | `gitlab-bitbucket-gitea-selfhost` | 第 5 课 `【零基础必修】` 受保护分支与标签：防止主干被强推覆盖 | 187 | 589 | 达标 |
| `lesson-6` | `gitlab-bitbucket-gitea-selfhost` | 第 6 课 `【核心必学】` GitLab Merge Request：小批量评审与合并队列 | 151 | 567 | 达标 |
| `lesson-11` | `gitlab-bitbucket-gitea-selfhost` | 第 11 课 `【核心必学】` Gitea 与 Forgejo 架构：轻量单二进制的边界 | 225 | 682 | 达标 |
| `lesson-17` | `gitlab-bitbucket-gitea-selfhost` | 第 17 课 `【进阶精通】` 角色模型：最小权限矩阵 | 297 | 700 | 达标 |
| `lesson-18` | `gitlab-bitbucket-gitea-selfhost` | 第 18 课 `【进阶精通】` 受保护分支与受控紧急通道 | 125 | 551 | 达标 |
| `lesson-21` | `gitlab-bitbucket-gitea-selfhost` | 第 21 课 `【进阶精通】` 私有制品与包仓库治理 | 143 | 559 | 达标 |
| `lesson-23` | `gitlab-bitbucket-gitea-selfhost` | 第 23 课 `【进阶精通】` 高可用、容量与灾难恢复目标（RPO/RTO） | 242 | 655 | 达标 |
| `lesson-24` | `gitlab-bitbucket-gitea-selfhost` | 第 24 课 `【进阶精通】` 内网 SSO / LDAP 统一认证与例外管理 | 191 | 594 | 达标 |
| `lesson-26` | `gitlab-bitbucket-gitea-selfhost` | 第 26 课 `【进阶精通】` 结课实战：旧平台迁移到可审计自建平台与退役 | 197 | 659 | 达标 |
| `lesson-10` | `frontend-testing-playwright-vitest` | 第 10 课：状态、表单、路由与持久化测试`【核心必学】` | 173 | 620 | 达标 |
| `lesson-11` | `frontend-testing-playwright-vitest` | 第 11 课：快照、视觉回归与覆盖盲区`【核心必学】` | 169 | 577 | 达标 |
| `lesson-17` | `frontend-testing-playwright-vitest` | 第 17 课：Trace Viewer、视频与失败资料`【核心必学】` | 212 | 619 | 达标 |
| `lesson-20` | `frontend-testing-playwright-vitest` | 第 20 课：E2E 数据合同、测试环境与清理`【核心必学】` | 159 | 564 | 达标 |
| `lesson-23` | `frontend-testing-playwright-vitest` | 第 23 课：减少动态、表单错误与辅助技术测试`【核心必学】` | 201 | 640 | 达标 |
| `lesson-24` | `frontend-testing-playwright-vitest` | 第 24 课：i18n 架构：文案抽取、键、fallback 与上下文`【核心必学】` | 193 | 667 | 达标 |
| `lesson-4` | `auth-security-iam-course` | 第 4 课 `【核心必学】` 交互式选型器：Session vs JWT vs OAuth 2.1 怎么选？ | 72 | 632 | 达标 |
| `lesson-15` | `auth-security-iam-course` | 第 15 课 `【核心必学】` 服务间调用认证（M2M）：Client Credentials、API Key 与 mTLS | 248 | 752 | 达标 |
| `lesson-20` | `auth-security-iam-course` | 第 20 课 `【核心必学】` SaaS 多租户数据隔离 3 方案对比 | 217 | 664 | 达标 |
| `lesson-21` | `auth-security-iam-course` | 第 21 课 `【核心必学】` 权限变更实时生效与前端按钮隐藏的真相 | 174 | 614 | 达标 |
| `lesson-22` | `auth-security-iam-course` | 第 22 课 `【核心必学】` MFA（TOTP 动态码 / 恢复码）与防钓鱼 | 230 | 706 | 达标 |
| `lesson-5` | `enterprise-secops-course` | 第 5 课 `【核心必学】` 合法授权边界：蓝队演练与违法的界线 | 186 | 617 | 达标 |
| `lesson-7` | `enterprise-secops-course` | 第 7 课 `【核心必学】` 零信任（Zero Trust）：“永不默认信任，持续验证” | 222 | 659 | 达标 |
| `lesson-10` | `enterprise-secops-course` | 第 10 课 `【核心必学】` 密码存储与密钥全生命周期管理 | 175 | 637 | 达标 |
| `lesson-14` | `enterprise-secops-course` | 第 14 课 `【核心必学】` 互动工具——上线前企业级安全防守自检打分器 | 62 | 475 | 达标 |
| `lesson-23` | `enterprise-secops-course` | 第 23 课 `【求职考证】` 安全工程岗位地图 | 261 | 689 | 达标 |
| `lesson-6` | `blockchain-web3-course` | 第 6 课 `【零基础必修】` 技术 ≠ 资产：本课只讲工程与合规 | 208 | 658 | 达标 |
| `lesson-17` | `blockchain-web3-course` | 第 17 课 `【进阶精通】` 分叉、重组与确认数 | 236 | 658 | 达标 |
| `lesson-23` | `blockchain-web3-course` | 第 23 课 `【进阶精通】` 预言机与外部数据：链上为何不能直接信网页 | 229 | 663 | 达标 |
| `lesson-26` | `blockchain-web3-course` | 第 26 课 `【进阶精通】` 联盟链溯源：商品流转与权限审计 | 235 | 657 | 达标 |
| `lesson-30` | `blockchain-web3-course` | 第 30 课 `【进阶精通】` 链上数据分析：地址标签、Gas 与异常监测 | 233 | 644 | 达标 |
| `lesson-11` | `uniapp-taro-cross-platform-course` | 第 11 课 `【进阶精通】` 跨端样式与 UI 组件库选型体检 | 162 | 609 | 达标 |
| `lesson-14` | `uniapp-taro-cross-platform-course` | 第 14 课 `【进阶精通】` 长列表、图片懒加载与首屏加载优化 | 222 | 635 | 达标 |
| `lesson-16` | `uniapp-taro-cross-platform-course` | 第 16 课 `【进阶精通】` 异常监控、版本更新与灰度回滚 | 170 | 596 | 达标 |
| `lesson-22` | `uniapp-taro-cross-platform-course` | 第 22 课 `【核心必学】` 跨端小程序工程师五级进阶总表 | 267 | 804 | 达标 |
| `lesson-10` | `backend-business-patterns-course` | 第 10 课 `【核心必学】` 延迟任务 4 种落地姿势（如“15 分钟未支付自动关单”） | 252 | 742 | 达标 |
| `lesson-11` | `backend-business-patterns-course` | 第 11 课 `【核心必学】` 外部依赖超时、限流与短信验证码防刷 | 164 | 593 | 达标 |
| `lesson-15` | `backend-business-patterns-course` | 第 15 课 `【核心必学】` 对接第三方 API 的抗脆弱封装（适配器 + 沙箱 + 录制回放） | 149 | 605 | 达标 |
| `lesson-23` | `backend-business-patterns-course` | 第 23 课 `【核心必学】` API 版本演进与灰度发布兼容原则 | 143 | 557 | 达标 |
| `lesson-18` | `code-review-engineering-collaboration` | 第 18 课 `【进阶精通】` 架构评审边界：分级触发避免“全会或无会” | 175 | 588 | 达标 |
| `lesson-19` | `code-review-engineering-collaboration` | 第 19 课 `【进阶精通】` 技术债登记与偿还：量化风险排优先级 | 233 | 645 | 达标 |
| `lesson-21` | `code-review-engineering-collaboration` | 第 21 课 `【进阶精通】` 异步与远程评审礼仪 | 172 | 572 | 达标 |
| `lesson-26` | `code-review-engineering-collaboration` | 第 26 课 `【进阶精通】` 质量度量与反指标（避免数字表演） | 237 | 699 | 达标 |
| `lesson-41` | `webpack-build-course` | 第 41 课：远程缓存与 CI 产物治理`【核心必学】` | 226 | 658 | 达标 |
| `lesson-43` | `webpack-build-course` | 第 43 课：Prettier、Biome 与格式化边界`【核心必学】` | 218 | 695 | 达标 |
| `lesson-48` | `webpack-build-course` | 第 48 课：何时不该上微前端`【核心必学】` | 204 | 639 | 达标 |

#### R6-T3（13 节）

| 节 | 课程 | 标题 | 修正前 | 修正后 | 判定 |
|---|---|---|---:|---:|---|
| `lesson-18` | `backend-perf-troubleshooting-course` | 第 18 课 `【核心必学】` 不要过早优化：阿姆达尔定律与定量压测 | 186 | 602 | 达标 |
| `lesson-21` | `backend-perf-troubleshooting-course` | 第 21 课 `【核心必学】` 防止“优化引入更隐蔽的 Bug” | 173 | 576 | 达标 |
| `lesson-4` | `kotlin-zero-to-job` | 第 4 课 `【核心必学】` 一眼看懂 Kotlin vs Java（离线对照器） | 121 | 822 | 达标 |
| `lesson-21` | `web-scraping-compliance-course` | 第 21 课 `【进阶精通】` 断点续传（`JOBDIR`）与任务分片 | 76 | 570 | 达标 |
| `lesson-15` | `rust-systems-course` | 第 15 课 `【核心必学】` 内置单元/集成测试与基准测试 | 210 | 736 | 达标 |
| `lesson-12` | `high-concurrency-net-io-course` | 第 12 课 `【核心必学】` 互动对比器：BIO / NIO / `epoll` / Reactor / `io_uring` 与内存估算 | 97 | 646 | 达标 |
| `lesson-5` | `distributed-systems-consensus-course` | 第 5 课 `【核心必学】` 交互式选型器：本地事务 / Outbox / Saga / TCC / 2PC | 178 | 697 | 达标 |
| `lesson-12` | `zero-trust-wireguard-ipv6-networking-course` | 第 12 课 `【零基础必修】` IPv6 为什么来了？再也不缺公网地址，但也更危险 | 186 | 710 | 达标 |
| `lesson-13` | `applied-cryptography-encoding-course` | 第 13 课 非对称加密原理：公钥与私钥如何解决“千里送钥匙”难题？ `【核心必学】` | 235 | 754 | 达标 |
| `lesson-12` | `reverse-engineering-zero-foundation` | 第 12 课 交互实验台：一站式速查逆向名词、魔数与进制大小端 `【零基础必修】` | 126 | 662 | 达标 |
| `lesson-18` | `windows-internals-dfir-course` | 第 18 课 交互实验室：高频 Event ID 速查与单机应急排查 8 步向导 `【核心必学】` | 109 | 700 | 达标 |
| `lesson-18` | `desktop-binary-analysis-defense-course` | 第 18 课 交互实验室：桌面端二进制结构对照、防护核对与 YARA 规则生成 `【核心必学】` | 121 | 639 | 达标 |
| `lesson-22` | `android-reverse-engineering-lab` | 第 22 课 加固 App 的分析路线图：先判断，再决定要不要啃 `【进阶精通】` | 228 | 778 | 达标 |

#### R6-T4（145 节）

| 节 | 课程 | 标题 | 修正前 | 修正后 | 判定 |
|---|---|---|---:|---:|---|
| `lesson-2` | `game-server-netcode-sync-anticheat` | 第 2 课 `【零基础必修】` TCP：可靠有序的代价与游戏适配边界 | 242 | 666 | 达标 |
| `lesson-3` | `game-server-netcode-sync-anticheat` | 第 3 课 `【零基础必修】` UDP：不可靠数据报如何承载实时状态 | 205 | 633 | 达标 |
| `lesson-6` | `game-server-netcode-sync-anticheat` | 第 6 课 `【核心必学】` 消息协议、序列化与带宽预算 | 221 | 667 | 达标 |
| `lesson-7` | `game-server-netcode-sync-anticheat` | 第 7 课 `【核心必学】` 状态同步：服务器快照与权威裁决 | 225 | 653 | 达标 |
| `lesson-8` | `game-server-netcode-sync-anticheat` | 第 8 课 `【核心必学】` 帧同步 Lockstep：只广播输入并确定性演算 | 238 | 673 | 达标 |
| `lesson-10` | `game-server-netcode-sync-anticheat` | 第 10 课 `【核心必学】` Tick、时间戳、RTT 与抖动的基本计算 | 225 | 640 | 达标 |
| `lesson-11` | `game-server-netcode-sync-anticheat` | 第 11 课 `【核心必学】` 客户端预测：本地立即响应但不拥有最终结果 | 224 | 623 | 达标 |
| `lesson-12` | `game-server-netcode-sync-anticheat` | 第 12 课 `【核心必学】` 服务端纠偏与重放：从旧快照恢复正确状态 | 222 | 624 | 达标 |
| `lesson-13` | `game-server-netcode-sync-anticheat` | 第 13 课 `【核心必学】` 实体插值与外推：让远端角色移动顺滑 | 200 | 587 | 达标 |
| `lesson-14` | `game-server-netcode-sync-anticheat` | 第 14 课 `【核心必学】` 延迟补偿：用历史状态还原射击当时的世界 | 215 | 622 | 达标 |
| `lesson-15` | `game-server-netcode-sync-anticheat` | 第 15 课 `【核心必学】` 命中判定、射速与冷却的服务端校验 | 203 | 620 | 达标 |
| `lesson-16` | `game-server-netcode-sync-anticheat` | 第 16 课 `【核心必学】` 兴趣管理与 AOI：只同步玩家需要知道的世界 | 233 | 643 | 达标 |
| `lesson-17` | `game-server-netcode-sync-anticheat` | 第 17 课 `【核心必学】` 四叉树、空间哈希与视野裁剪 | 215 | 608 | 达标 |
| `lesson-18` | `game-server-netcode-sync-anticheat` | 第 18 课 `【核心必学】` 增量快照、确认与差异压缩 | 224 | 649 | 达标 |
| `lesson-19` | `game-server-netcode-sync-anticheat` | 第 19 课 `【核心必学】` 拥塞控制、分片与弱网下的消息优先级 | 204 | 585 | 达标 |
| `lesson-20` | `game-server-netcode-sync-anticheat` | 第 20 课 `【核心必学】` 断线重连、会话恢复与幂等确认 | 203 | 589 | 达标 |
| `lesson-21` | `game-server-netcode-sync-anticheat` | 第 21 课 `【核心必学】` 观战、回放与确定性审计 | 194 | 574 | 达标 |
| `lesson-22` | `game-server-netcode-sync-anticheat` | 第 22 课 `【核心必学】` 反外挂信任边界：永不信任客户端 | 239 | 631 | 达标 |
| `lesson-23` | `game-server-netcode-sync-anticheat` | 第 23 课 `【核心必学】` 移动校验：速度、路径、碰撞与传送合法性 | 227 | 643 | 达标 |
| `lesson-24` | `game-server-netcode-sync-anticheat` | 第 24 课 `【核心必学】` 伤害、掉落、背包与货币的权威事务 | 212 | 602 | 达标 |
| `lesson-25` | `game-server-netcode-sync-anticheat` | 第 25 课 `【核心必学】` 随机数、概率与奖励防篡改 | 207 | 596 | 达标 |
| `lesson-27` | `game-server-netcode-sync-anticheat` | 第 27 课 `【核心必学】` 可观测性：用事件串起一条可疑对局 | 242 | 620 | 达标 |
| `lesson-28` | `game-server-netcode-sync-anticheat` | 第 28 课 `【进阶精通】` 项目架构：从 Input 到 Snapshot 的可测试分层 | 235 | 638 | 达标 |
| `lesson-29` | `game-server-netcode-sync-anticheat` | 第 29 课 `【求职考证】` 从局域网原型到上线：发布与运维清单 | 228 | 634 | 达标 |
| `lesson-1` | `game-design-economy-level-math` | 第 1 课 `【零基础必修】` Core Loop：玩家每 30 秒在重复什么、学到什么、获得什么 | 235 | 638 | 达标 |
| `lesson-2` | `game-design-economy-level-math` | 第 2 课 `【零基础必修】` 体验目标、目标玩家与可观察设计假设 | 216 | 627 | 达标 |
| `lesson-3` | `game-design-economy-level-math` | 第 3 课 `【零基础必修】` 3C：Character、Camera、Control 各自负责什么 | 241 | 654 | 达标 |
| `lesson-4` | `game-design-economy-level-math` | 第 4 课 `【零基础必修】` 反馈与“游戏汁水”：让输入有因果、重量和节奏 | 224 | 628 | 达标 |
| `lesson-5` | `game-design-economy-level-math` | 第 5 课 `【零基础必修】` 土狼时间与跳跃容错：让操作跟随直觉 | 213 | 641 | 达标 |
| `lesson-6` | `game-design-economy-level-math` | 第 6 课 `【零基础必修】` 输入缓冲：玩家提前按键为什么应该被接住 | 225 | 634 | 达标 |
| `lesson-7` | `game-design-economy-level-math` | 第 7 课 `【零基础必修】` 顿帧 Hitstop 与屏幕震动：重量不等于晃屏 | 220 | 626 | 达标 |
| `lesson-8` | `game-design-economy-level-math` | 第 8 课 `【核心必学】` 关卡第一课：用空间教规则而不是长篇教程 | 208 | 588 | 达标 |
| `lesson-9` | `game-design-economy-level-math` | 第 9 课 `【核心必学】` 灰盒 Blockout：先验证尺度、视线与路径 | 229 | 620 | 达标 |
| `lesson-10` | `game-design-economy-level-math` | 第 10 课 `【核心必学】` 关卡节奏：紧张、释放、学习与奖励的交替 | 226 | 596 | 达标 |
| `lesson-11` | `game-design-economy-level-math` | 第 11 课 `【核心必学】` 战斗遭遇设计：敌人组合、空间和玩家选择 | 202 | 580 | 达标 |
| `lesson-12` | `game-design-economy-level-math` | 第 12 课 `【核心必学】` 难度曲线与动态难度：挑战要匹配能力增长 | 220 | 603 | 达标 |
| `lesson-14` | `game-design-economy-level-math` | 第 14 课 `【核心必学】` 生命、DPS 与 TTK：一张表看清战斗时长 | 228 | 628 | 达标 |
| `lesson-15` | `game-design-economy-level-math` | 第 15 课 `【核心必学】` 成长曲线：线性、指数与边际收益 | 224 | 618 | 达标 |
| `lesson-16` | `game-design-economy-level-math` | 第 16 课 `【核心必学】` 经济水龙头与排水口：产出、消耗和库存 | 228 | 618 | 达标 |
| `lesson-17` | `game-design-economy-level-math` | 第 17 课 `【核心必学】` 通胀、稀缺与价格锚点 | 210 | 604 | 达标 |
| `lesson-18` | `game-design-economy-level-math` | 第 18 课 `【核心必学】` 掉落概率、期望值与保底边界 | 223 | 603 | 达标 |
| `lesson-20` | `game-design-economy-level-math` | 第 20 课 `【核心必学】` 奖励节奏与可变比率：让人受挫还是保持动力 | 220 | 599 | 达标 |
| `lesson-21` | `game-design-economy-level-math` | 第 21 课 `【核心必学】` 坐标系、位置与位移：游戏世界的共同语言 | 212 | 575 | 达标 |
| `lesson-22` | `game-design-economy-level-math` | 第 22 课 `【核心必学】` 向量长度、归一化与距离判断 | 221 | 606 | 达标 |
| `lesson-25` | `game-design-economy-level-math` | 第 25 课 `【核心必学】` 矩阵：平移、旋转、缩放为什么必须注意顺序 | 237 | 620 | 达标 |
| `lesson-26` | `game-design-economy-level-math` | 第 26 课 `【核心必学】` 四元数：为什么 3D 旋转不用三轴欧拉角硬凑 | 227 | 616 | 达标 |
| `lesson-27` | `game-design-economy-level-math` | 第 27 课 `【核心必学】` 数值表与自动仿真：用数据发现边界，不靠手猜 | 224 | 624 | 达标 |
| `lesson-3` | `vulkan-metal-dx12-modern-gpu` | 第 3 课 `【零基础必修】` GPU 工作类型与队列：图形、计算与传输为什么分开 | 239 | 712 | 达标 |
| `lesson-4` | `vulkan-metal-dx12-modern-gpu` | 第 4 课 `【零基础必修】` Instance、PhysicalDevice、Device 与能力查询 | 226 | 671 | 达标 |
| `lesson-5` | `vulkan-metal-dx12-modern-gpu` | 第 5 课 `【零基础必修】` 交换链与呈现：帧不是直接画到屏幕 | 208 | 706 | 达标 |
| `lesson-6` | `vulkan-metal-dx12-modern-gpu` | 第 6 课 `【核心必学】` CommandBuffer：录制与提交是两件事 | 218 | 730 | 达标 |
| `lesson-7` | `vulkan-metal-dx12-modern-gpu` | 第 7 课 `【核心必学】` Pipeline State Object 与着色器预编译 | 225 | 686 | 达标 |
| `lesson-11` | `vulkan-metal-dx12-modern-gpu` | 第 11 课 `【核心必学】` Pipeline Barrier 与资源状态转换 | 239 | 761 | 达标 |
| `lesson-12` | `vulkan-metal-dx12-modern-gpu` | 第 12 课 `【核心必学】` 内存分配、子分配与资源生命周期 | 204 | 712 | 达标 |
| `lesson-13` | `vulkan-metal-dx12-modern-gpu` | 第 13 课 `【核心必学】` 上传、回读与暂存缓冲 | 184 | 604 | 达标 |
| `lesson-14` | `vulkan-metal-dx12-modern-gpu` | 第 14 课 `【核心必学】` 双缓冲、三缓冲与 CPU/GPU 并行 | 214 | 598 | 达标 |
| `lesson-15` | `vulkan-metal-dx12-modern-gpu` | 第 15 课 `【进阶精通】` Render Graph：把资源依赖变成可调度帧图 | 230 | 641 | 达标 |
| `lesson-16` | `vulkan-metal-dx12-modern-gpu` | 第 16 课 `【进阶精通】` 多线程命令录制与队列提交 | 214 | 648 | 达标 |
| `lesson-17` | `vulkan-metal-dx12-modern-gpu` | 第 17 课 `【进阶精通】` Shader 编译卡顿与离线管线缓存 | 212 | 600 | 达标 |
| `lesson-18` | `vulkan-metal-dx12-modern-gpu` | 第 18 课 `【进阶精通】` 资源状态、帧分析与屏障调试 | 212 | 596 | 达标 |
| `lesson-20` | `vulkan-metal-dx12-modern-gpu` | 第 20 课 `【进阶精通】` 过度 Barrier、状态切换与 Draw Call 提交成本 | 224 | 702 | 达标 |
| `lesson-21` | `vulkan-metal-dx12-modern-gpu` | 第 21 课 `【进阶精通】` Bindless、动态索引与 Descriptor 管理进阶 | 209 | 628 | 达标 |
| `lesson-22` | `vulkan-metal-dx12-modern-gpu` | 第 22 课 `【进阶精通】` 交换链重建、设备丢失与恢复路径 | 214 | 625 | 达标 |
| `lesson-24` | `vulkan-metal-dx12-modern-gpu` | 第 24 课 `【进阶精通】` RenderDoc 抓帧与验证层排障流程 | 211 | 628 | 达标 |
| `lesson-25` | `vulkan-metal-dx12-modern-gpu` | 第 25 课 `【进阶精通】` GPU 时间、带宽与占用率的指标边界 | 234 | 671 | 达标 |
| `lesson-26` | `vulkan-metal-dx12-modern-gpu` | 第 26 课 `【进阶精通】` 多后端项目结构与着色器变体治理 | 215 | 631 | 达标 |
| `lesson-27` | `vulkan-metal-dx12-modern-gpu` | 第 27 课 `【进阶精通】` 帧预算、加载期预编译与发布包检查 | 214 | 604 | 达标 |
| `lesson-2` | `spatial-3d-blender-xr` | 第 2 课 `【零基础必修】` 什么是法线（Normal）与为什么模型导进引擎“破洞变透明了”？ | 238 | 651 | 达标 |
| `lesson-3` | `spatial-3d-blender-xr` | 第 3 课 `【核心必学】` UV 展开与贴图：像剥橘子皮一样把 3D 摊成平面 | 196 | 583 | 达标 |
| `lesson-5` | `spatial-3d-blender-xr` | 第 5 课 `【核心必学】` 灯光、三点布光与实时帧率预算 | 199 | 600 | 达标 |
| `lesson-7` | `spatial-3d-blender-xr` | 第 7 课 `【核心必学】` 硬表面建模：挤出（`E`）、内插（`I`）、环切（`Ctrl+R`）与倒角（`Ctrl+B`） | 199 | 563 | 达标 |
| `lesson-8` | `spatial-3d-blender-xr` | 第 8 课 `【核心必学】` 修改器（Modifiers）无损建模思维 | 211 | 580 | 达标 |
| `lesson-9` | `spatial-3d-blender-xr` | 第 9 课 `【核心必学】` 渲染引擎对比：`EEVEE`（实时秒出）vs `Cycles`（物理光追） | 177 | 580 | 达标 |
| `lesson-10` | `spatial-3d-blender-xr` | 第 10 课 `【核心必学】` 关键帧动画、骨骼绑定与贴图烘焙直觉 | 180 | 566 | 达标 |
| `lesson-11` | `spatial-3d-blender-xr` | 第 11 课 `【核心必学】` 网页与游戏通用导出王者：`glTF / .glb` 瘦身实战 | 201 | 578 | 达标 |
| `lesson-12` | `spatial-3d-blender-xr` | 第 12 课 `【核心必学】` VR / AR / MR 与空间计算一眼分清 | 174 | 565 | 达标 |
| `lesson-13` | `spatial-3d-blender-xr` | 第 13 课 `【核心必学】` `OpenXR` 开放标准：告别每换一台头显重写一套 SDK | 122 | 515 | 达标 |
| `lesson-14` | `spatial-3d-blender-xr` | 第 14 课 `【核心必学】` 防晕动症（Motion Sickness）3 条 UX 铁律 | 186 | 553 | 达标 |
| `lesson-15` | `spatial-3d-blender-xr` | 第 15 课 `【核心必学】` Three.js 网页 3D 展示起步思路（零插件浏览器直跑） | 194 | 607 | 达标 |
| `lesson-16` | `spatial-3d-blender-xr` | 第 16 课 `【核心必学】` 数字孪生（Digital Twin）去泡沫真相 | 212 | 612 | 达标 |
| `lesson-17` | `spatial-3d-blender-xr` | 第 17 课 `【核心必学】` 3D 高斯泼溅（3DGS）与神经实景重建直觉 | 154 | 516 | 达标 |
| `lesson-18` | `spatial-3d-blender-xr` | 第 18 课 `【核心必学】` AI 生成 3D 资产的真实工程边界 | 176 | 556 | 达标 |
| `lesson-19` | `spatial-3d-blender-xr` | 第 19 课 `【求职考证】` 岗位地图（3D 美术 / TA 技术美术 / Web3D / XR 研发） | 194 | 565 | 达标 |
| `lesson-23` | `spatial-3d-blender-xr` | 第 23 课 `【进阶精通】` UV 展开、缝合边与纹素密度：写实与像素风都不能拉伸 | 231 | 626 | 达标 |
| `lesson-27` | `spatial-3d-blender-xr` | 第 27 课 `【进阶精通】` 骨骼绑定与蒙皮权重：关节弯曲不塌陷的基本功 | 240 | 645 | 达标 |
| `lesson-2` | `game-client-platforms-course` | 第 2 课：跨端引擎怎么选（Cocos / Unity / Godot / Unreal）`【零基础必修】` | 168 | 534 | 达标 |
| `lesson-3` | `game-client-platforms-course` | 第 3 课：输入抽象层（一套代码通吃触控 / 键鼠 / 手柄）`【核心必学】` | 158 | 542 | 达标 |
| `lesson-4` | `game-client-platforms-course` | 第 4 课：分辨率、全面屏刘海与多端 UI 适配`【核心必学】` | 133 | 530 | 达标 |
| `lesson-5` | `game-client-platforms-course` | 第 5 课：帧率、固定逻辑步长（Fixed Timestep）与手感一致性`【核心必学】` | 148 | 518 | 达标 |
| `lesson-6` | `game-client-platforms-course` | 第 6 课：手机发热降频、DrawCall 与内存预算`【核心必学】` | 151 | 512 | 达标 |
| `lesson-11` | `game-client-platforms-course` | 第 11 课：首屏加载优化（启动漏斗控制）`【核心必学】` | 179 | 584 | 达标 |
| `lesson-13` | `game-client-platforms-course` | 第 13 课：微信/抖音小游戏平台适配要点`【核心必学】` | 192 | 557 | 达标 |
| `lesson-14` | `game-client-platforms-course` | 第 14 课：Web 版性能优化与跨浏览器兼容`【核心必学】` | 226 | 595 | 达标 |
| `lesson-15` | `game-client-platforms-course` | 第 15 课：PC 画质档位矩阵与窗口模式`【核心必学】` | 220 | 622 | 达标 |
| `lesson-16` | `game-client-platforms-course` | 第 16 课：PC 启动器、自动补丁与崩溃日志（Crash Dump）`【进阶精通】` | 218 | 587 | 达标 |
| `lesson-17` | `game-client-platforms-course` | 第 17 课：联机同步两大家族：状态同步 vs 帧同步`【进阶精通】` | 235 | 614 | 达标 |
| `lesson-18` | `game-client-platforms-course` | 第 18 课：防外挂与存档防篡改底线`【核心必学】` | 201 | 595 | 达标 |
| `lesson-19` | `game-client-platforms-course` | 第 19 课：本地化（i18n）、多语言字体与 Steam 上架概览`【进阶精通】` | 232 | 615 | 达标 |
| `lesson-21` | `game-client-platforms-course` | 第 21 课：游戏客户端求职方向与面试高频点`【求职考证】` | 120 | 527 | 达标 |
| `lesson-25` | `game-client-platforms-course` | 第 25 课 `【核心必学】` 首包裁剪与按需下载预算 | 223 | 589 | 达标 |
| `lesson-27` | `game-client-platforms-course` | 第 27 课 `【核心必学】` 跨分辨率与安全区 UI 工程规范 | 164 | 551 | 达标 |
| `lesson-28` | `game-client-platforms-course` | 第 28 课 `【核心必学】` 小游戏主包/分包与按需加载预算 | 190 | 551 | 达标 |
| `lesson-29` | `game-client-platforms-course` | 第 29 课 `【核心必学】` WebAssembly / JavaScript GC 与启动性能 | 161 | 531 | 达标 |
| `lesson-2` | `godot-4-indie-game-dev` | 第 2 课 `【零基础必修】` 编辑器、项目设置与 Node/Scene 组合哲学 | 222 | 609 | 达标 |
| `lesson-3` | `godot-4-indie-game-dev` | 第 3 课 `【零基础必修】` 场景实例化、可复用组件与 Autoload 边界 | 238 | 599 | 达标 |
| `lesson-4` | `godot-4-indie-game-dev` | 第 4 课 `【零基础必修】` 输入映射与语义动作：不要到处判断按键码 | 239 | 638 | 达标 |
| `lesson-5` | `godot-4-indie-game-dev` | 第 5 课 `【核心必学】` GDScript 2 变量、函数、类型与空值边界 | 242 | 642 | 达标 |
| `lesson-7` | `godot-4-indie-game-dev` | 第 7 课 `【核心必学】` 碰撞层与掩码：Layer 说我是谁，Mask 说我想碰谁 | 232 | 654 | 达标 |
| `lesson-12` | `godot-4-indie-game-dev` | 第 12 课 `【核心必学】` 美术、音频资源导入与 AudioBus | 230 | 594 | 达标 |
| `lesson-14` | `godot-4-indie-game-dev` | 第 14 课 `【核心必学】` Node3D、Camera3D 与 3D 场景的最小闭环 | 219 | 608 | 达标 |
| `lesson-17` | `godot-4-indie-game-dev` | 第 17 课 `【核心必学】` 灯光、环境、阴影与材质可读性 | 200 | 576 | 达标 |
| `lesson-19` | `godot-4-indie-game-dev` | 第 19 课 `【核心必学】` Web 导出的 COOP/COEP、线程与首屏加载 | 238 | 631 | 达标 |
| `lesson-20` | `godot-4-indie-game-dev` | 第 20 课 `【核心必学】` Android 与移动端导出：触控、安全区与资源预算 | 223 | 612 | 达标 |
| `lesson-21` | `godot-4-indie-game-dev` | 第 21 课 `【核心必学】` 性能监测、远程调试与告警 | 234 | 613 | 达标 |
| `lesson-22` | `godot-4-indie-game-dev` | 第 22 课 `【核心必学】` 对象池、实例化与每帧分配 | 196 | 604 | 达标 |
| `lesson-23` | `godot-4-indie-game-dev` | 第 23 课 `【核心必学】` 资源加载、引用与内存释放 | 214 | 579 | 达标 |
| `lesson-24` | `godot-4-indie-game-dev` | 第 24 课 `【核心必学】` 架构演进：从原型节点树到可维护模块 | 239 | 640 | 达标 |
| `lesson-25` | `godot-4-indie-game-dev` | 第 25 课 `【进阶精通】` 发布前安全、隐私、许可证与合规 | 222 | 624 | 达标 |
| `lesson-26` | `godot-4-indie-game-dev` | 第 26 课 `【进阶精通】` 跨平台输入与 UI 回归清单 | 207 | 590 | 达标 |
| `lesson-27` | `godot-4-indie-game-dev` | 第 27 课 `【求职考证】` 独立游戏发布页面与商店素材授权 | 218 | 622 | 达标 |
| `lesson-4` | `unreal-engine-5-blueprint-cpp` | 第 4 课 `【零基础必修】` 掌握 UE5 坐标、单位、变换与枢轴 | 242 | 625 | 达标 |
| `lesson-10` | `unreal-engine-5-blueprint-cpp` | 第 10 课 `【核心必学】` UMG：控件树、数据绑定与输入模式 | 244 | 667 | 达标 |
| `lesson-11` | `unreal-engine-5-blueprint-cpp` | 第 11 课 `【核心必学】` 动画蓝图与状态机的基本职责 | 237 | 631 | 达标 |
| `lesson-14` | `unreal-engine-5-blueprint-cpp` | 第 14 课 `【核心必学】` 灯光、曝光、雾与可读性优先 | 236 | 635 | 达标 |
| `lesson-18` | `unreal-engine-5-blueprint-cpp` | 第 18 课 `【核心必学】` EQS 环境查询：用数据选择行为位置 | 237 | 603 | 达标 |
| `lesson-19` | `unreal-engine-5-blueprint-cpp` | 第 19 课 `【核心必学】` 导航网格、寻路与动态障碍边界 | 226 | 614 | 达标 |
| `lesson-22` | `unreal-engine-5-blueprint-cpp` | 第 22 课 `【核心必学】` 音频、震动与反馈节奏 | 226 | 612 | 达标 |
| `lesson-26` | `unreal-engine-5-blueprint-cpp` | 第 26 课 `【进阶精通】` CPU 与 GPU 性能预算：差帧、内存和包体一起看 | 233 | 609 | 达标 |
| `lesson-28` | `unreal-engine-5-blueprint-cpp` | 第 28 课 `【进阶精通】` 关卡、流送、加载与稳定性排查 | 224 | 615 | 达标 |
| `lesson-29` | `unreal-engine-5-blueprint-cpp` | 第 29 课 `【进阶精通】` 蓝图/C++ 重构：把原型变成可维护系统 | 225 | 631 | 达标 |
| `lesson-30` | `unreal-engine-5-blueprint-cpp` | 第 30 课 `【进阶精通】` 项目架构、数据驱动与版本控制 | 216 | 612 | 达标 |
| `lesson-31` | `unreal-engine-5-blueprint-cpp` | 第 31 课 `【进阶精通】` 发布前安全、权限、遥测与合规检查 | 226 | 627 | 达标 |
| `lesson-2` | `graphics-shader-webgl-course` | 第 2 课 `【核心必学】` 像素着色器实时实验台（UV / SDF / 波纹） | 96 | 496 | 达标 |
| `lesson-7` | `graphics-shader-webgl-course` | 第 7 课 `【核心必学】` 深度测试（Z-Buffer）、透明混合与渲染顺序 | 237 | 601 | 达标 |
| `lesson-8` | `graphics-shader-webgl-course` | 第 8 课 `【核心必学】` 点积算明暗（Lambert 漫反射） | 202 | 601 | 达标 |
| `lesson-12` | `graphics-shader-webgl-course` | 第 12 课 `【核心必学】` `Overdraw` 过度绘制与移动端发热杀手 | 205 | 611 | 达标 |
| `lesson-15` | `graphics-shader-webgl-course` | 第 15 课 `【核心必学】` 2D UI 滤镜与“液态玻璃 / 极光背景”原理 | 191 | 561 | 达标 |
| `lesson-16` | `graphics-shader-webgl-course` | 第 16 课 `【核心必学】` 噪声函数（Value / Perlin / Simplex / fBm） | 214 | 589 | 达标 |
| `lesson-18` | `graphics-shader-webgl-course` | 第 18 课 `【核心必学】` Compute Shader（通用 GPU 计算直觉） | 179 | 603 | 达标 |
| `lesson-19` | `graphics-shader-webgl-course` | 第 19 课 `【求职考证】` 技术美术（TA）与图形开发面试核心 | 191 | 564 | 达标 |
| `lesson-22` | `graphics-shader-webgl-course` | 第 22 课 `【进阶精通】` 梯度噪声、Perlin/Simplex 思路与 FBM 八度叠加 | 233 | 634 | 达标 |
| `lesson-23` | `graphics-shader-webgl-course` | 第 23 课 `【进阶精通】` Cel Shading 卡通渲染：连续光照如何变成可控色阶 | 220 | 612 | 达标 |
| `lesson-25` | `graphics-shader-webgl-course` | 第 25 课 `【进阶精通】` 溶解、扫光与命中闪光：经典 VFX Shader 的组合方法 | 218 | 626 | 达标 |
| `lesson-16` | `autosar-qnx-hypervisor-course` | 第 16 课 `【核心必学】` `DDS` vs `SOME/IP` 选型对比 | 236 | 635 | 达标 |
| `lesson-19` | `automotive-electronics-adas` | 第 19 课 `【核心必学】` 汽车数据隐私与合规边界 | 177 | 583 | 达标 |

#### R6-T5（34 节）

| 节 | 课程 | 标题 | 修正前 | 修正后 | 判定 |
|---|---|---|---:|---:|---|
| `lesson-11` | `ai-video-consistency-course` | 第 11 课 `【核心必学】` 图生视频（I2V）首帧质量检查 5 项清单 | 227 | 615 | 达标 |
| `lesson-16` | `ai-video-consistency-course` | 第 16 课 `【核心必学】` 如果我就想“不固定”（抽盲盒找灵感）怎么做？ | 143 | 514 | 达标 |
| `lesson-17` | `ai-video-consistency-course` | 第 17 课 `【核心必学】` 废片率真相：把 `3–5 抽 1` 当正常成本 | 174 | 561 | 达标 |
| `lesson-20` | `ai-video-consistency-course` | 第 20 课 `【核心必学】` 商业交付前自查 6 条线 | 224 | 607 | 达标 |
| `lesson-22` | `ai-video-consistency-course` | 第 22 课 `【核心必学】` 毕业实战：做出一条 10–15 秒、3 个镜头完全不穿帮的成片 | 211 | 640 | 达标 |
| `lesson-4` | `vibe-coding-course` | 第 4 课 `【零基础必修】` Vibe Coding 黄金心态：你永远是“验收官”，不是“打字机旁观者” | 197 | 570 | 达标 |
| `lesson-14` | `vibe-coding-course` | 第 14 课 `【进阶精通】` 防“缝合怪代码”：定期让 AI 做健康体检与瘦身 | 228 | 592 | 达标 |
| `lesson-21` | `vibe-coding-course` | 第 21 课 `【进阶精通】` 什么时候该“停掉 Vibe”，回归手写与硬核基础 | 235 | 605 | 达标 |
| `lesson-22` | `vibe-coding-course` | 第 22 课 `【核心必学】` AI 时代的长期竞争力：品味、拆解、验证与交付 | 177 | 562 | 达标 |
| `lesson-6` | `comfyui-workflow-mastery` | 第 6 课 `【核心必学】` 交互模拟器：点透 ComfyUI 颜色端口与显存估算 | 33 | 481 | 达标 |
| `lesson-13` | `comfyui-workflow-mastery` | 第 13 课 `【核心必学】` IP-Adapter / Redux 风格与参考图迁移 | 230 | 615 | 达标 |
| `lesson-21` | `comfyui-workflow-mastery` | 第 21 课 `【核心必学】` ComfyUI ↔ PS / 剪映 / PR 无缝协同 | 208 | 603 | 达标 |
| `lesson-24` | `comfyui-workflow-mastery` | 第 24 课 `【核心必学】` 毕业实战：搭建 2 套可复用资产工作流 | 199 | 646 | 达标 |
| `lesson-15` | `data-engineering-warehouse` | 第 15 课 `【核心必学】` 数据血缘与元数据治理 | 144 | 519 | 达标 |
| `lesson-16` | `data-engineering-warehouse` | 第 16 课 `【核心必学】` 数据安全与脱敏合规 | 197 | 569 | 达标 |
| `lesson-20` | `data-engineering-warehouse` | 第 20 课 `【核心必学】` 批流架构演进：Lambda vs Kappa | 194 | 563 | 达标 |
| `lesson-22` | `data-engineering-warehouse` | 第 22 课 `【进阶精通】` 用 DuckDB + Python 搭建迷你分层数仓 | 226 | 627 | 达标 |
| `lesson-14` | `ai-ml-zero-foundation` | 第 14 课 `【核心必学】` 神经元与深度神经网络：为什么加了“激活函数（ReLU）”才变聪明？ | 197 | 587 | 达标 |
| `lesson-17` | `ai-ml-zero-foundation` | 第 17 课 `【核心必学】` 大模型（LLM）本质是什么？极致的“下一个词接龙大师” | 192 | 573 | 达标 |
| `lesson-19` | `ai-ml-zero-foundation` | 第 19 课 `【进阶精通】` 一分钟听懂 Transformer 的灵魂：自注意力机制（Self-Attention） | 189 | 562 | 达标 |
| `lesson-7` | `classic-ml-xgboost-course` | 第 7 课 `【核心必学】` 线性回归与逻辑回归（Baseline 基准试金石） | 163 | 526 | 达标 |
| `lesson-8` | `classic-ml-xgboost-course` | 第 8 课 `【核心必学】` 决策树与随机森林（Bagging 并行降方差） | 146 | 506 | 达标 |
| `lesson-20` | `classic-ml-xgboost-course` | 第 20 课 `【核心必学】` 公平性、隐私合规与模型制品安全 | 183 | 549 | 达标 |
| `lesson-4` | `n8n-dify-coze-workflow-course` | 第 4 课 选型实操：使用交互工具评估你的业务需求 `【零基础必修】` | 62 | 441 | 达标 |
| `lesson-21` | `n8n-dify-coze-workflow-course` | 第 21 课 数据隐私、肖像版权与合规红线 `【核心必学】` | 202 | 595 | 达标 |
| `lesson-12` | `mcp-a2a-agent-evals-course` | 第 12 课 `【核心必学】` 为什么人工试聊不能代替线上评测？ | 156 | 756 | 达标 |
| `lesson-19` | `mcp-a2a-agent-evals-course` | 第 19 课 `【核心必学】` 输入/输出双向护栏设计 | 260 | 643 | 达标 |
| `lesson-14` | `cs-math-logic-foundation` | 第 14 课 `【进阶精通】` 蒙特卡洛思想：算不出来就让电脑模拟 10 万次 | 223 | 600 | 达标 |
| `lesson-22` | `cs-math-logic-foundation` | 第 22 课 `【核心必学】` 相关性不等于因果性 | 134 | 504 | 达标 |
| `lesson-23` | `dsa-algorithms-course` | 第 23 课：高效刷题路线（专题化三遍法）`【求职考证】` | 171 | 549 | 达标 |
| `lesson-24` | `dsa-algorithms-course` | 第 24 课：手撕白板 5 步沟通模板`【求职考证】` | 164 | 548 | 达标 |
| `lesson-14` | `pytorch-ai-engineering-course` | 第 14 课 `【核心必学】` 强制引用出处与拒答机制 | 234 | 642 | 达标 |
| `lesson-13` | `transformer-huggingface-course` | 第 13 课 `【核心必学】` 上下文窗与“大海捞针”衰减现象 | 213 | 588 | 达标 |
| `lesson-20` | `rl-llm-alignment-course` | 第 20 课 `【进阶精通】` 亲手写一份“10 对偏好数据集（chosen vs rejected）” | 234 | 701 | 达标 |

#### R6-T6（9 节）

| 节 | 课程 | 标题 | 修正前 | 修正后 | 判定 |
|---|---|---|---:|---:|---|
| `lesson-9` | `drone-uav-course` | 第 9 课：航拍构图与俯拍上帝视角`【核心必学】` | 161 | 556 | 达标 |
| `lesson-12` | `drone-uav-course` | 第 12 课：航拍后期与隐私打码合规`【核心必学】` | 159 | 538 | 达标 |
| `lesson-20` | `drone-uav-course` | 第 20 课：低空经济趋势清醒认知（反盲目跟风）`【零基础必修】` | 171 | 547 | 达标 |
| `lesson-12` | `electronics-circuits-foundation` | 第 12 课 `【核心必学】` 上拉电阻、下拉电阻与“浮空乱跳” | 221 | 597 | 达标 |
| `lesson-22` | `electronics-circuits-foundation` | 第 22 课 `【核心必学】` 锂电池（LiPo / 18650）安全铁律 | 177 | 564 | 达标 |
| `lesson-16` | `semiconductor-chip-dev-course` | 第 16 课 `【零基础必修】` 新手买开发板 3 大误区 | 163 | 577 | 达标 |
| `lesson-22` | `semiconductor-chip-dev-course` | 第 22 课 `【进阶精通】` 必备排错仪器：万用表、逻辑分析仪与示波器 | 207 | 597 | 达标 |
| `lesson-16` | `led-matrix-marquee-rgb-course` | 第 16 课 `【实战项目 2】` 桌面 Mini 全彩信息时钟与公告屏 | 210 | 599 | 达标 |
| `lesson-18` | `led-matrix-marquee-rgb-course` | 第 18 课 `【实用进阶】` 户外防水、防雷与长时间满白老化测试 | 224 | 649 | 达标 |

#### R6-T7（152 节）

| 节 | 课程 | 标题 | 修正前 | 修正后 | 判定 |
|---|---|---|---:|---:|---|
| `lesson-2` | `adult-socialization-maturity-course` | 第 2 课 `【零基础必修】` 社会运转的底层密码：价值交换与激励机制 | 239 | 412 | 达标 |
| `lesson-3` | `adult-socialization-maturity-course` | 第 3 课 `【零基础必修】` 区分三件事：事实、情绪与立场 | 208 | 388 | 达标 |
| `lesson-4` | `adult-socialization-maturity-course` | 第 4 课 `【零基础必修】` 规则意识：看懂明规则、默认习惯与合法底线 | 215 | 391 | 达标 |
| `lesson-5` | `adult-socialization-maturity-course` | 第 5 课 `【零基础必修】` 主体责任：“没有人会来替你兜底” | 195 | 406 | 达标 |
| `lesson-6` | `adult-socialization-maturity-course` | 第 6 课 `【零基础必修】` 戒掉“我只是个孩子 / 我天生就这样”的心理免责牌 | 180 | 405 | 达标 |
| `lesson-7` | `adult-socialization-maturity-course` | 第 7 课 `【核心必学】` 时间视野拉长：普通家庭看今天，成熟教育看 5–10 年 | 214 | 406 | 达标 |
| `lesson-9` | `adult-socialization-maturity-course` | 第 9 课 `【核心必学】` 时间定价：别用宝贵精力换廉价的“看似省钱” | 179 | 414 | 达标 |
| `lesson-10` | `adult-socialization-maturity-course` | 第 10 课 `【核心必学】` 风险教育：先保不死，再谈赢面 | 198 | 390 | 达标 |
| `lesson-11` | `adult-socialization-maturity-course` | 第 11 课 `【核心必学】` “见世面”的真相：不是炫耀打卡，是去魅与建立参照系 | 204 | 400 | 达标 |
| `lesson-12` | `adult-socialization-maturity-course` | 第 12 课 `【核心必学】` 信息源与独立判断：少吃二手情绪粮 | 202 | 399 | 达标 |
| `lesson-13` | `adult-socialization-maturity-course` | 第 13 课 `【核心必学】` 筛选圈层与环境：靠近“稳定、有信用、能做事”的人 | 204 | 409 | 达标 |
| `lesson-14` | `adult-socialization-maturity-course` | 第 14 课 `【核心必学】` 识人铁律：看长期行为、利益冲突和低谷反应，不听漂亮话 | 212 | 381 | 达标 |
| `lesson-15` | `adult-socialization-maturity-course` | 第 15 课 `【核心必学】` 社会化最稀缺的硬通货：靠谱（事事有回音） | 193 | 395 | 达标 |
| `lesson-16` | `adult-socialization-maturity-course` | 第 16 课 `【核心必学】` 体面与分寸：不卑不亢、不讨好、不炫耀 | 165 | 390 | 达标 |
| `lesson-17` | `adult-socialization-maturity-course` | 第 17 课 `【核心必学】` 互惠思维：平时存人情，不临时抱佛脚 | 200 | 403 | 达标 |
| `lesson-18` | `adult-socialization-maturity-course` | 第 18 课 `【核心必学】` 看懂“局”和利益关系，但不变成阴暗的算计人 | 169 | 403 | 达标 |
| `lesson-19` | `adult-socialization-maturity-course` | 第 19 课 `【核心必学】` 管住倾诉欲与隐私边界：哪些话绝不能随便说 | 180 | 399 | 达标 |
| `lesson-20` | `adult-socialization-maturity-course` | 第 20 课 `【核心必学】` 低内耗处理冲突：只争关键利益，不争口舌输赢 | 194 | 398 | 达标 |
| `lesson-21` | `adult-socialization-maturity-course` | 第 21 课 `【核心必学】` 情绪稳态：把“反应”拉开 10 秒，改成“回应” | 195 | 406 | 达标 |
| `lesson-22` | `adult-socialization-maturity-course` | 第 22 课 `【核心必学】` 在信息不对称的世界防割韭菜：四问过滤器 | 200 | 408 | 达标 |
| `lesson-23` | `adult-socialization-maturity-course` | 第 23 课 `【核心必学】` 谈钱、谈合作、谈条件不心虚的表达骨架 | 203 | 407 | 达标 |
| `lesson-24` | `adult-socialization-maturity-course` | 第 24 课 `【核心必学】` 把失败拆成数据，不拿一次挫败否定整个人格 | 164 | 423 | 达标 |
| `lesson-25` | `adult-socialization-maturity-course` | 第 25 课 `【核心必学】` 小步实验替代空想：先做最小闭环再放大 | 181 | 401 | 达标 |
| `lesson-26` | `adult-socialization-maturity-course` | 第 26 课 `【核心必学】` 重大人生选择：城市、行业、工作与伴侣的现实权重 | 181 | 395 | 达标 |
| `lesson-27` | `adult-socialization-maturity-course` | 第 27 课 `【核心必学】` 打造个人“信用资产”：比人脉更值钱的护城河 | 154 | 411 | 达标 |
| `lesson-28` | `adult-socialization-maturity-course` | 第 28 课 `【进阶精通】` 戒掉四种消耗人生的“巨婴习惯” | 215 | 463 | 达标 |
| `lesson-29` | `adult-socialization-maturity-course` | 第 29 课 `【进阶精通】` 重构个人底层四件套：身体、账本、日程、环境 | 185 | 430 | 达标 |
| `lesson-30` | `adult-socialization-maturity-course` | 第 30 课 `【进阶精通】` 在职场与家庭里落地社会化（角色切换） | 173 | 415 | 达标 |
| `lesson-31` | `adult-socialization-maturity-course` | 第 31 课 `【进阶精通】` 每月一次的“个人董事会”复盘 | 166 | 415 | 达标 |
| `lesson-8` | `reverse-thinking-inversion-course` | 第 8 课 `【核心必学】` 减法思维：别再只靠“多做一点”解决问题 | 255 | 595 | 达标 |
| `lesson-10` | `reverse-thinking-inversion-course` | 第 10 课 `【核心必学】` 第一性 + 逆向联用：拆穿“一直都是这样” | 147 | 481 | 达标 |
| `lesson-11` | `reverse-thinking-inversion-course` | 第 11 课 `【核心必学】` 考证、考试与学技能的逆向备考法 | 155 | 486 | 达标 |
| `lesson-12` | `reverse-thinking-inversion-course` | 第 12 课 `【核心必学】` 求职与面试的“面试官逆推法” | 236 | 572 | 达标 |
| `lesson-13` | `reverse-thinking-inversion-course` | 第 13 课 `【核心必学】` 复杂排障与逆向 Debug：二分缩小范围 | 112 | 450 | 达标 |
| `lesson-14` | `reverse-thinking-inversion-course` | 第 14 课 `【核心必学】` 写作、PPT 与汇报的“结论倒写” | 217 | 538 | 达标 |
| `lesson-15` | `reverse-thinking-inversion-course` | 第 15 课 `【核心必学】` 谈判与合作：先算“对方最怕失去什么” | 139 | 468 | 达标 |
| `lesson-16` | `reverse-thinking-inversion-course` | 第 16 课 `【核心必学】` 拖延与习惯改造：给坏习惯加阻力，给好习惯减阻力 | 139 | 452 | 达标 |
| `lesson-17` | `reverse-thinking-inversion-course` | 第 17 课 `【核心必学】` 个人理财与投资：先问“怎么会把本金亏光” | 254 | 584 | 达标 |
| `lesson-19` | `reverse-thinking-inversion-course` | 第 19 课 `【核心必学】` 产品与服务设计：体验走查先找“用户卡点” | 140 | 448 | 达标 |
| `lesson-20` | `reverse-thinking-inversion-course` | 第 20 课 `【核心必学】` 反诈骗与识局：只看“对方最急着催你做什么” | 166 | 486 | 达标 |
| `lesson-21` | `reverse-thinking-inversion-course` | 第 21 课 `【核心必学】` 亲密关系与沟通：先别做那 4 件最毁关系的事 | 215 | 551 | 达标 |
| `lesson-22` | `reverse-thinking-inversion-course` | 第 22 课 `【核心必学】` 时间与精力：先保住“绝对不能透支的底线” | 147 | 469 | 达标 |
| `lesson-23` | `reverse-thinking-inversion-course` | 第 23 课 `【进阶精通】` 单向门 vs 双向门：决定你该花多久做逆向 | 156 | 459 | 达标 |
| `lesson-24` | `reverse-thinking-inversion-course` | 第 24 课 `【进阶精通】` 逆向思维与二阶效应：多问一句“然后呢” | 188 | 483 | 达标 |
| `lesson-25` | `reverse-thinking-inversion-course` | 第 25 课 `【进阶精通】` 防止逆向走偏：警惕三个常见副作用 | 231 | 554 | 达标 |
| `lesson-26` | `reverse-thinking-inversion-course` | 第 26 课 `【进阶精通】` 团队复盘中的安全逆向：对事不对人 | 164 | 475 | 达标 |
| `lesson-27` | `reverse-thinking-inversion-course` | 第 27 课 `【进阶精通】` 逆向决策日志：把避过的坑变成可复用资产 | 233 | 546 | 达标 |
| `lesson-28` | `reverse-thinking-inversion-course` | 第 28 课 `【进阶精通】` 21 天每天 5 分钟逆向思维训练计划 | 203 | 519 | 达标 |
| `lesson-3` | `audit-zero-to-pro` | 第 3 课：审计全流程鸟瞰：8 个标准站点`【核心必学】` | 222 | 415 | 达标 |
| `lesson-5` | `audit-zero-to-pro` | 第 5 课：审计风险模型：风险导向的核心公式`【核心必学】` | 233 | 419 | 达标 |
| `lesson-6` | `audit-zero-to-pro` | 第 6 课：接受业务与审计业务约定书`【核心必学】` | 219 | 411 | 达标 |
| `lesson-7` | `audit-zero-to-pro` | 第 7 课：了解被审计单位及环境（含内控五要素）`【核心必学】` | 199 | 389 | 达标 |
| `lesson-8` | `audit-zero-to-pro` | 第 8 课：重大错报风险评估：哪里最容易炸？`【核心必学】` | 189 | 403 | 达标 |
| `lesson-9` | `audit-zero-to-pro` | 第 9 课：重要性——审计师的“放大镜倍数”`【核心必学】` | 223 | 420 | 达标 |
| `lesson-10` | `audit-zero-to-pro` | 第 10 课：审计证据与 8 大审计程序（最核心）`【核心必学】` | 200 | 405 | 达标 |
| `lesson-11` | `audit-zero-to-pro` | 第 11 课：函证与监盘：两个高频的真实动手活`【核心必学】` | 225 | 406 | 达标 |
| `lesson-13` | `audit-zero-to-pro` | 第 13 课：销售与收款循环：收入造假第一现场`【核心必学】` | 226 | 428 | 达标 |
| `lesson-14` | `audit-zero-to-pro` | 第 14 课：采购与付款循环：找“漏记的负债”`【核心必学】` | 198 | 382 | 达标 |
| `lesson-15` | `audit-zero-to-pro` | 第 15 课：生产与存货循环：监盘 + 计价双保险`【核心必学】` | 175 | 444 | 达标 |
| `lesson-16` | `audit-zero-to-pro` | 第 16 课：货币资金：存款、现金与小金库`【核心必学】` | 182 | 384 | 达标 |
| `lesson-17` | `audit-zero-to-pro` | 第 17 课：薪酬、费用、税费：容易被忽视的科目`【核心必学】` | 181 | 407 | 达标 |
| `lesson-18` | `audit-zero-to-pro` | 第 18 课：期后事项、关联方、持续经营：报表日之后的雷`【核心必学】` | 212 | 420 | 达标 |
| `lesson-19` | `audit-zero-to-pro` | 第 19 课：内部控制与企业风险管理：制度能不能信？`【核心必学】` | 209 | 398 | 达标 |
| `lesson-20` | `audit-zero-to-pro` | 第 20 课：舞弊审计：三角、收入假定与管理层凌驾`【核心必学】` | 239 | 434 | 达标 |
| `lesson-21` | `audit-zero-to-pro` | 第 21 课：完成审计：汇总错报、调整与沟通`【核心必学】` | 206 | 387 | 达标 |
| `lesson-22` | `audit-zero-to-pro` | 第 22 课：审计报告与四种意见决策矩阵`【核心必学】` | 256 | 462 | 达标 |
| `lesson-4` | `relationship-marriage-boundaries-course` | 第 4 课 `【零基础必修】` 区分“普通摩擦”与“消耗型关系”：看冲突后的修复力 | 254 | 442 | 达标 |
| `lesson-6` | `relationship-marriage-boundaries-course` | 第 6 课 `【核心必学】` 价值观对齐与筛选节奏：从“聊得来”升级到“一起经历事” | 188 | 414 | 达标 |
| `lesson-8` | `relationship-marriage-boundaries-course` | 第 8 课 `【核心必学】` 婚前必聊清单（中）：生育意愿、养育分工与教育投入 | 178 | 397 | 达标 |
| `lesson-9` | `relationship-marriage-boundaries-course` | 第 9 课 `【核心必学】` 婚前必聊清单（下）：家务、居住、职业变动与危机兜底 | 186 | 405 | 达标 |
| `lesson-11` | `relationship-marriage-boundaries-course` | 第 11 课 `【核心必学】` 亲密关系里的信任与隐私边界：手机、社交与独处空间 | 247 | 440 | 达标 |
| `lesson-12` | `relationship-marriage-boundaries-course` | 第 12 课 `【核心必学】` 识别吵架升级的四匹骑士：指责、鄙视、辩护与筑墙 | 231 | 408 | 达标 |
| `lesson-14` | `relationship-marriage-boundaries-course` | 第 14 课 `【核心必学】` 用“事实 + 感受 + 需要 + 请求”替代翻旧账 | 212 | 381 | 达标 |
| `lesson-15` | `relationship-marriage-boundaries-course` | 第 15 课 `【核心必学】` 修复协议：吵完后的 24 小时复盘三问与有效道歉四要素 | 230 | 423 | 达标 |
| `lesson-16` | `relationship-marriage-boundaries-course` | 第 16 课 `【核心必学】` 性、身体边界与知情同意：日常亲密与疲惫期的尊重沟通 | 239 | 417 | 达标 |
| `lesson-17` | `relationship-marriage-boundaries-course` | 第 17 课 `【核心必学】` 长期关系保鲜：情绪账户存款与高频微互动 | 226 | 410 | 达标 |
| `lesson-20` | `relationship-marriage-boundaries-course` | 第 20 课 `【进阶精通】` 识别与分配隐形劳动：告别“丧偶式协作” | 225 | 413 | 达标 |
| `lesson-21` | `relationship-marriage-boundaries-course` | 第 21 课 `【进阶精通】` 原生家庭“课题分离”：区分孝顺与愚孝 | 198 | 406 | 达标 |
| `lesson-26` | `relationship-marriage-boundaries-course` | 第 26 课 `【进阶精通】` 什么时候该咨询婚姻家庭咨询师或律师 | 193 | 409 | 达标 |
| `lesson-28` | `relationship-marriage-boundaries-course` | 第 28 课 `【进阶精通】` 分手复盘与重建生活节奏：避免重复掉坑 | 214 | 420 | 达标 |
| `lesson-4` | `business-model-zero-to-master-course` | 第 4 课 `【零基础必修】` 交易结构：谁使用、谁决策、谁付费 | 269 | 447 | 达标 |
| `lesson-5` | `business-model-zero-to-master-course` | 第 5 课 `【零基础必修】` 生意的四种常见死法 | 229 | 396 | 达标 |
| `lesson-17` | `business-model-zero-to-master-course` | 第 17 课 `【核心必学】` 广告模式与流量变现 | 164 | 403 | 达标 |
| `lesson-18` | `business-model-zero-to-master-course` | 第 18 课 `【核心必学】` 免费增值（Freemium） | 215 | 407 | 达标 |
| `lesson-19` | `business-model-zero-to-master-course` | 第 19 课 `【核心必学】` 刀架 + 刀片（硬件入口 + 持续耗材/服务） | 174 | 411 | 达标 |
| `lesson-20` | `business-model-zero-to-master-course` | 第 20 课 `【核心必学】` 授权许可（IP / 技术 / 加盟特许经营） | 175 | 386 | 达标 |
| `lesson-23` | `business-model-zero-to-master-course` | 第 23 课 `【核心必学】` 识别“假护城河” | 124 | 407 | 达标 |
| `lesson-24` | `business-model-zero-to-master-course` | 第 24 课 `【进阶精通】` 飞轮效应：找到能自我强化的正向循环 | 116 | 399 | 达标 |
| `lesson-25` | `business-model-zero-to-master-course` | 第 25 课 `【进阶精通】` B2B / ToC / 平台 / 本地生活四种模型横评 | 246 | 438 | 达标 |
| `lesson-27` | `business-model-zero-to-master-course` | 第 27 课 `【核心必学】` 精益验证：用最小成本先证明“有人愿付钱” | 177 | 390 | 达标 |
| `lesson-29` | `business-model-zero-to-master-course` | 第 29 课 `【核心必学】` 商业模式迭代与转型信号 | 220 | 395 | 达标 |
| `lesson-30` | `business-model-zero-to-master-course` | 第 30 课 `【核心必学】` 规模化扩张的前提检查 | 168 | 387 | 达标 |
| `lesson-31` | `business-model-zero-to-master-course` | 第 31 课 `【核心必学】` 商业模式合规红线与风险自查 | 218 | 402 | 达标 |
| `lesson-6` | `workplace-upward-mgmt-course` | 第 6 课 `【核心必学】` 向上管理的本质：不是拍马屁，是降低领导的管理成本 | 162 | 398 | 达标 |
| `lesson-11` | `workplace-upward-mgmt-course` | 第 11 课 `【核心必学】` 向上争取资源与优先级：用业务代价说话，不靠诉苦 | 184 | 427 | 达标 |
| `lesson-12` | `workplace-upward-mgmt-course` | 第 12 课 `【核心必学】` 借力共同目标：把“帮我做”改写成“帮我们达成” | 192 | 437 | 达标 |
| `lesson-14` | `workplace-upward-mgmt-course` | 第 14 课 `【核心必学】` 接口确认清单：输入物、格式、时间、验收标准一次对齐 | 162 | 409 | 达标 |
| `lesson-16` | `workplace-upward-mgmt-course` | 第 16 课 `【核心必学】` 书面留痕五件套：纪要、邮件、排期、变更、验收怎么留 | 228 | 501 | 达标 |
| `lesson-18` | `workplace-upward-mgmt-course` | 第 18 课 `【核心必学】` 优雅拒绝不合理要求：不伤和气也不硬扛的三步法 | 224 | 459 | 达标 |
| `lesson-19` | `workplace-upward-mgmt-course` | 第 19 课 `【核心必学】` 面对临时加塞：用“优先级置换”而不是简单说“不行” | 174 | 429 | 达标 |
| `lesson-21` | `workplace-upward-mgmt-course` | 第 21 课 `【核心必学】` 被抢功或被误解时：冷静取证、对事澄清与防再犯机制 | 213 | 474 | 达标 |
| `lesson-22` | `workplace-upward-mgmt-course` | 第 22 课 `【核心必学】` 职场饭局、称呼与基本礼节：得体、有度、不勉强 | 208 | 450 | 达标 |
| `lesson-23` | `workplace-upward-mgmt-course` | 第 23 课 `【核心必学】` 送礼与请客的合规红线：严禁行贿受贿与利益输送 | 238 | 475 | 达标 |
| `lesson-27` | `workplace-upward-mgmt-course` | 第 27 课 `【进阶精通】` 离职交接与体面退场：把最后一张名片留干净 | 221 | 506 | 达标 |
| `lesson-7` | `sales-zero-to-master-course` | 第 7 课 `【核心必学】` 明确目标客户画像（ICP） | 225 | 403 | 达标 |
| `lesson-12` | `sales-zero-to-master-course` | 第 12 课 `【核心必学】` 深度倾听与复述确认（3:7 原则） | 69 | 414 | 达标 |
| `lesson-13` | `sales-zero-to-master-course` | 第 13 课 `【核心必学】` 识别真实需求与伪需求 | 221 | 414 | 达标 |
| `lesson-14` | `sales-zero-to-master-course` | 第 14 课 `【核心必学】` 价值呈现：先讲方案，再讲产品功能 | 216 | 412 | 达标 |
| `lesson-19` | `sales-zero-to-master-course` | 第 19 课 `【核心必学】` 谈判与让步纪律 | 229 | 407 | 达标 |
| `lesson-20` | `sales-zero-to-master-course` | 第 20 课 `【核心必学】` 合同、收款与交付交接 | 191 | 399 | 达标 |
| `lesson-22` | `sales-zero-to-master-course` | 第 22 课 `【核心必学】` 微信 / 企业微信私域跟进 | 218 | 408 | 达标 |
| `lesson-23` | `sales-zero-to-master-course` | 第 23 课 `【核心必学】` 线下面销与拜访流程 | 177 | 403 | 达标 |
| `lesson-24` | `sales-zero-to-master-course` | 第 24 课 `【核心必学】` 门店与零售场景成交 | 201 | 382 | 达标 |
| `lesson-26` | `sales-zero-to-master-course` | 第 26 课 `【进阶精通】` 远程视频演示（Zoom / 腾讯会议） | 147 | 412 | 达标 |
| `lesson-31` | `sales-zero-to-master-course` | 第 31 课 `【核心必学】` 销售合规、反欺诈与个人信息保护红线 | 214 | 407 | 达标 |
| `lesson-5` | `systems-thinking-structured-course` | 第 5 课 `【零基础必修】` 结构化思考全景图：拆、连、找、验四步闭环 | 210 | 534 | 达标 |
| `lesson-7` | `systems-thinking-structured-course` | 第 7 课 `【核心必学】` 金字塔原理（下）：归类分组与逻辑递进 | 238 | 530 | 达标 |
| `lesson-10` | `systems-thinking-structured-course` | 第 10 课 `【核心必学】` 议题树与假设驱动：别再把所有分支都查一遍 | 230 | 538 | 达标 |
| `lesson-16` | `systems-thinking-structured-course` | 第 16 课 `【核心必学】` 非线性与临界点：量变如何突然引发质变 | 212 | 524 | 达标 |
| `lesson-17` | `systems-thinking-structured-course` | 第 17 课 `【核心必学】` 一张纸画因果回路图（CLD）：把嘴上说的关系画出来 | 218 | 531 | 达标 |
| `lesson-19` | `systems-thinking-structured-course` | 第 19 课 `【核心必学】` 木桶短板与约束转移：为什么补完旧短板马上有新短板 | 230 | 514 | 达标 |
| `lesson-22` | `systems-thinking-structured-course` | 第 22 课 `【核心必学】` 常见系统陷阱（下）：目标漂移与舍本逐末 | 225 | 520 | 达标 |
| `lesson-24` | `systems-thinking-structured-course` | 第 24 课 `【进阶精通】` 与《逆向思维》正反配合：先建系统图，再做反推避坑 | 224 | 509 | 达标 |
| `lesson-26` | `systems-thinking-structured-course` | 第 26 课 `【进阶精通】` 个人生活与成长系统：把睡眠、精力和技能当水箱管 | 224 | 536 | 达标 |
| `lesson-27` | `systems-thinking-structured-course` | 第 27 课 `【进阶精通】` 结构化复盘与跨领域建模：提炼可迁移的底层结构 | 219 | 525 | 达标 |
| `lesson-15` | `public-speaking-impromptu-course` | 第 15 课 `【核心必学】` 金句的四种造法：对比、反转、比喻与数字归拢 | 238 | 482 | 达标 |
| `lesson-18` | `public-speaking-impromptu-course` | 第 18 课 `【核心必学】` 即兴急救框架一：点-理-例-收（万能表达模板） | 196 | 447 | 达标 |
| `lesson-19` | `public-speaking-impromptu-course` | 第 19 课 `【核心必学】` 即兴急救框架二：过去-现在-未来（汇报与展望专用） | 148 | 409 | 达标 |
| `lesson-20` | `public-speaking-impromptu-course` | 第 20 课 `【核心必学】` 即兴急救框架三：对比法与视角切换（快速拉升层次） | 209 | 475 | 达标 |
| `lesson-21` | `public-speaking-impromptu-course` | 第 21 课 `【核心必学】` 即兴急救框架四：借题法与关键词接龙（完全没准备时） | 178 | 467 | 达标 |
| `lesson-24` | `public-speaking-impromptu-course` | 第 24 课 `【进阶精通】` 主持与串场专项：开场破冰、过渡接梗与时间兜底 | 226 | 495 | 达标 |
| `lesson-26` | `public-speaking-impromptu-course` | 第 26 课 `【进阶精通】` 论文答辩与技术评审专项：先亮贡献、预埋追问与坦诚局限 | 222 | 511 | 达标 |
| `lesson-6` | `eq-expression-eye-voice-course` | 第 6 课 `【核心必学】` 基础定焦练习（每练 30 秒必休息） | 200 | 456 | 达标 |
| `lesson-10` | `eq-expression-eye-voice-course` | 第 10 课 `【核心必学】` 不同场景的眼神与文化边界 | 215 | 513 | 达标 |
| `lesson-12` | `eq-expression-eye-voice-course` | 第 12 课 `【核心必学】` 松弛的“默认静止表情” | 209 | 475 | 达标 |
| `lesson-15` | `eq-expression-eye-voice-course` | 第 15 课 `【核心必学】` 镜头前与短视频拍摄的表情自然度 | 234 | 507 | 达标 |
| `lesson-20` | `eq-expression-eye-voice-course` | 第 20 课 `【核心必学】` 四种场景的语气温度调节 | 275 | 557 | 达标 |
| `lesson-21` | `eq-expression-eye-voice-course` | 第 21 课 `【核心必学】` 声音的“微笑感”与护嗓底线 | 217 | 496 | 达标 |
| `lesson-13` | `ai-product-manager-course` | 第 13 课 `【核心必学】` AI 产品 4 层北极星指标体系 | 233 | 431 | 达标 |
| `lesson-16` | `ai-product-manager-course` | 第 16 课 `【进阶精通】` B 端项目制破局：避免沦为驻场外包 | 231 | 422 | 达标 |
| `lesson-17` | `ai-product-manager-course` | 第 17 课 `【进阶精通】` 冷启动增长与数据飞轮 | 216 | 414 | 达标 |
| `lesson-19` | `ai-product-manager-course` | 第 19 课 `【进阶精通】` 四大垂直行业 AI 落地拆解 | 265 | 478 | 达标 |
| `lesson-15` | `finance-macro-economics-course` | 第 15 课：财政政策 vs 货币政策（对比表） `【核心必学】` | 255 | 461 | 达标 |
| `lesson-19` | `finance-macro-economics-course` | 第 19 课：贸易顺差、外汇储备与国际收支 `【核心必学】` | 193 | 401 | 达标 |
| `lesson-20` | `finance-macro-economics-course` | 第 20 课：绝对禁止碰的汇率与跨境资金红线 `【零基础必修】` | 181 | 404 | 达标 |
| `lesson-23` | `finance-macro-economics-course` | 第 23 课：为什么“稳健现金流”比“一夜暴富的故事”更抗周期？ `【核心必学】` | 198 | 395 | 达标 |
| `lesson-14` | `workplace-comm-ppt-course` | 第 14 课 `【核心必学】` 慎用动画与花哨免费模板 | 197 | 455 | 达标 |
| `lesson-17` | `workplace-comm-ppt-course` | 第 17 课 `【核心必学】` 向上管理：管理预期、减少意外惊喜 | 232 | 465 | 达标 |
| `lesson-17` | `negotiation-nvc-comm` | 第 17 课 `【核心必学】` 区分“建设性批评”与“人身攻击” | 247 | 518 | 达标 |
| `lesson-18` | `negotiation-nvc-comm` | 第 18 课 `【核心必学】` 专业道歉的干净 3 句话 | 179 | 450 | 达标 |
| `lesson-6` | `entrepreneurship-readiness-course` | 第 6 课 `【核心必学】` 4 条绝不能碰的融资/借钱高压红线 | 247 | 451 | 达标 |
| `lesson-21` | `org-structure-roles-raci-course` | 第 21 课 `【进阶精通】` 组织架构怎么配绩效与激励？（关键配套） | 227 | 418 | 达标 |

#### R6-T8（71 节）

| 节 | 课程 | 标题 | 修正前 | 修正后 | 判定 |
|---|---|---|---:|---:|---|
| `lesson-2` | `scientific-parenting-family-edu-course` | 第 2 课 `【零基础必修】` 接纳气质差异：用观察替代贴标签 | 157 | 390 | 达标 |
| `lesson-4` | `scientific-parenting-family-edu-course` | 第 4 课 `【零基础必修】` 温和而坚定：分清严厉控制、溺爱放任与权威型养育 | 225 | 420 | 达标 |
| `lesson-6` | `scientific-parenting-family-edu-course` | 第 6 课 `【核心必学】` 安全依恋的建立：及时回应不等于溺爱 | 214 | 426 | 达标 |
| `lesson-7` | `scientific-parenting-family-edu-course` | 第 7 课 `【核心必学】` 睡眠安全与作息规律：防窒息卧姿与同屋不同床 | 214 | 429 | 达标 |
| `lesson-8` | `scientific-parenting-family-edu-course` | 第 8 课 `【核心必学】` 喂养、辅食与成长监测：不盲目对比体重曲线 | 198 | 454 | 达标 |
| `lesson-10` | `scientific-parenting-family-edu-course` | 第 10 课 `【核心必学】` 早期语言与感官启蒙：高质量互动胜过早教课和屏幕 | 178 | 404 | 达标 |
| `lesson-11` | `scientific-parenting-family-edu-course` | 第 11 课 `【核心必学】` 情绪命名与接纳：“你可以生气，但不能打人” | 171 | 381 | 达标 |
| `lesson-12` | `scientific-parenting-family-edu-course` | 第 12 课 `【核心必学】` 规则建立与有限选择：把“不许”换成“两个选项” | 172 | 403 | 达标 |
| `lesson-14` | `scientific-parenting-family-edu-course` | 第 14 课 `【核心必学】` 有效夸奖公式：夸过程与策略，不夸笼统天赋 | 189 | 383 | 达标 |
| `lesson-15` | `scientific-parenting-family-edu-course` | 第 15 课 `【核心必学】` 分离焦虑与入园适应：建立可预期的告别仪式 | 134 | 408 | 达标 |
| `lesson-17` | `scientific-parenting-family-edu-course` | 第 17 课 `【核心必学】` 从“外控催促”转向“自主管理”：把学习责任还给孩子 | 194 | 419 | 达标 |
| `lesson-18` | `scientific-parenting-family-edu-course` | 第 18 课 `【核心必学】` 专注力保护与环境设计：清理干扰与尊重心流 | 196 | 410 | 达标 |
| `lesson-20` | `scientific-parenting-family-edu-course` | 第 20 课 `【核心必学】` 抗挫力复盘：四类错题归因表 | 219 | 419 | 达标 |
| `lesson-21` | `scientific-parenting-family-edu-course` | 第 21 课 `【核心必学】` 电子屏幕与防沉迷家庭契约 | 132 | 403 | 达标 |
| `lesson-22` | `scientific-parenting-family-edu-course` | 第 22 课 `【核心必学】` 同伴矛盾与校园欺凌识别表 | 185 | 443 | 达标 |
| `lesson-24` | `scientific-parenting-family-edu-course` | 第 24 课 `【进阶精通】` 青春期隐私尊重与底线谈判：敲门、日记与手机边界 | 210 | 462 | 达标 |
| `lesson-25` | `scientific-parenting-family-edu-course` | 第 25 课 `【进阶精通】` 同伴压力、早恋萌动、反霸凌与防性侵/网络风险教育 | 205 | 466 | 达标 |
| `lesson-27` | `scientific-parenting-family-edu-course` | 第 27 课 `【进阶精通】` 二孩/多孩家庭的公平感：不强迫“大的让着小的” | 194 | 420 | 达标 |
| `lesson-1` | `zipai-paohuzi-zero-to-pro` | 第 1 课 什么是字牌？它和扑克、麻将有啥区别？ `【零基础必修】` | 190 | 409 | 达标 |
| `lesson-3` | `zipai-paohuzi-zero-to-pro` | 第 3 课 新手理牌三区法：拿稳 20 张不漏组合 `【零基础必修】` | 114 | 418 | 达标 |
| `lesson-5` | `zipai-paohuzi-zero-to-pro` | 第 5 课 人数与发牌：3 人局 20 张起步 + 19 张底牌 `【零基础必修】` | 190 | 404 | 达标 |
| `lesson-7` | `zipai-paohuzi-zero-to-pro` | 第 7 课 暗刻三张（坎）与抓第 4 张（提） `【核心必学】` | 137 | 418 | 达标 |
| `lesson-8` | `zipai-paohuzi-zero-to-pro` | 第 8 课 偎（暗碰/扫）：摸到第 3 张的秘密 `【核心必学】` | 164 | 405 | 达标 |
| `lesson-9` | `zipai-paohuzi-zero-to-pro` | 第 9 课 碰 与 跑（大/小分值差一倍多） `【核心必学】` | 184 | 404 | 达标 |
| `lesson-11` | `zipai-paohuzi-zero-to-pro` | 第 11 课 铁律：“过水（臭牌）”不吃不碰规则 `【核心必学】` | 145 | 414 | 达标 |
| `lesson-12` | `zipai-paohuzi-zero-to-pro` | 第 12 课 互动工具：胡息实时计算器实战练习 `【核心必学】` | 69 | 399 | 达标 |
| `lesson-13` | `zipai-paohuzi-zero-to-pro` | 第 13 课 胡息分值总表（背熟这一张就够上桌） `【核心必学】` | 209 | 404 | 达标 |
| `lesson-14` | `zipai-paohuzi-zero-to-pro` | 第 14 课 怎么才算“胡了”？（两组门子 + 胡息达标） `【核心必学】` | 205 | 407 | 达标 |
| `lesson-16` | `zipai-paohuzi-zero-to-pro` | 第 16 课 字牌 4 个高发“犯规变成相公”动作对照表 `【核心必学】` | 207 | 392 | 达标 |
| `lesson-18` | `zipai-paohuzi-zero-to-pro` | 第 18 课 防守与看牌桌：少给别人点炮（放胡） `【进阶精通】` | 161 | 426 | 达标 |
| `lesson-19` | `zipai-paohuzi-zero-to-pro` | 第 19 课 各地字牌叫法与规则差异速查（防吵架表） `【看方向选学】` | 225 | 417 | 达标 |
| `lesson-20` | `zipai-paohuzi-zero-to-pro` | 第 20 课 常见趣味名堂科普（纯记分乐趣） `【看方向选学】` | 165 | 387 | 达标 |
| `lesson-21` | `zipai-paohuzi-zero-to-pro` | 第 21 课 新手第一次上桌的“慢半拍”礼仪与自保 `【零基础必修】` | 123 | 401 | 达标 |
| `lesson-22` | `zipai-paohuzi-zero-to-pro` | 第 22 课 毕业自检：独立理完一手 20 张牌并算出胡息 `【求职考证】` | 129 | 401 | 达标 |
| `lesson-7` | `mahjong-zero-to-pro` | 第 7 课 理牌黄金习惯：按花色 + 从小到大 `【零基础必修】` | 106 | 387 | 达标 |
| `lesson-8` | `mahjong-zero-to-pro` | 第 8 课 牌效率核心：第一手先切哪张牌？ `【核心必学】` | 158 | 401 | 达标 |
| `lesson-10` | `mahjong-zero-to-pro` | 第 10 课 什么时候该碰，什么时候“不碰更快”？ `【核心必学】` | 171 | 402 | 达标 |
| `lesson-11` | `mahjong-zero-to-pro` | 第 11 课 经典“复合牌型”一眼看清多听口 `【进阶精通】` | 214 | 426 | 达标 |
| `lesson-12` | `mahjong-zero-to-pro` | 第 12 课 过水/漏胡、相公、诈胡怎么防？ `【核心必学】` | 205 | 392 | 达标 |
| `lesson-13` | `mahjong-zero-to-pro` | 第 13 课 什么是“看牌海”（舍牌河）？ `【核心必学】` | 163 | 423 | 达标 |
| `lesson-15` | `mahjong-zero-to-pro` | 第 15 课 进退判断：什么时候冲、什么时候拆牌防守？ `【进阶精通】` | 133 | 409 | 达标 |
| `lesson-16` | `mahjong-zero-to-pro` | 第 16 课 筋牌常识科普（三条顺子线） `【进阶精通】` | 138 | 410 | 达标 |
| `lesson-17` | `mahjong-zero-to-pro` | 第 17 课 为什么新手输在“贪心拆对子”和“舍不得定缺”？ `【核心必学】` | 153 | 406 | 达标 |
| `lesson-19` | `mahjong-zero-to-pro` | 第 19 课 广东麻将（推倒胡 / 鸡平胡）入门 `【核心必学】` | 155 | 383 | 达标 |
| `lesson-20` | `mahjong-zero-to-pro` | 第 20 课 长沙麻将 & 红中赖子麻将 `【看方向选学】` | 189 | 405 | 达标 |
| `lesson-21` | `mahjong-zero-to-pro` | 第 21 课 国标 / 北方常见麻将与经典番种认知 `【看方向选学】` | 207 | 387 | 达标 |
| `lesson-22` | `mahjong-zero-to-pro` | 第 22 课 开局 30 秒统一“防争议 5 条” `【零基础必修】` | 162 | 400 | 达标 |
| `lesson-23` | `mahjong-zero-to-pro` | 第 23 课 上桌礼仪与久坐护腰健康提示 `【零基础必修】` | 158 | 388 | 达标 |
| `lesson-3` | `travel-planning-safety-course` | 第 3 课 `【零基础必修】` 避开“照骗”与网红陷阱：交叉核验交通、闭馆日与施工 | 165 | 405 | 达标 |
| `lesson-7` | `travel-planning-safety-course` | 第 7 课 `【核心必学】` 住宿筛选避坑：选址三角原则与真实评分拆解 | 212 | 411 | 达标 |
| `lesson-9` | `travel-planning-safety-course` | 第 9 课 `【核心必学】` 行程密度设计公式：1 主线 + 1–2 备选 + 30% 留白 | 200 | 414 | 达标 |
| `lesson-11` | `travel-planning-safety-course` | 第 11 课 `【核心必学】` 国内游常见黑坑防线：黑车、低价团与景区天价消费 | 266 | 476 | 达标 |
| `lesson-13` | `travel-planning-safety-course` | 第 13 课 `【核心必学】` 出境证件核心检查：护照 6 个月原则、空白页与签证 | 216 | 437 | 达标 |
| `lesson-16` | `travel-planning-safety-course` | 第 16 课 `【核心必学】` 汇率换汇与退税基础：避开机场高汇差坑 | 204 | 409 | 达标 |
| `lesson-17` | `travel-planning-safety-course` | 第 17 课 `【进阶精通】` 饮食卫生与防肠胃翻车：生冷饮水与过敏防护 | 210 | 431 | 达标 |
| `lesson-19` | `travel-planning-safety-course` | 第 19 课 `【进阶精通】` 独自旅行与女性安全防护：低调试探与定位报备 | 207 | 413 | 达标 |
| `lesson-20` | `travel-planning-safety-course` | 第 20 课 `【进阶精通】` 带老人与带娃出行专项方案：降速与走失预案 | 238 | 477 | 达标 |
| `lesson-24` | `travel-planning-safety-course` | 第 24 课 `【进阶精通】` 旅行记账与回程复盘：沉淀你的个人攻略库 | 208 | 410 | 达标 |
| `lesson-8` | `wardrobe-style-course` | 第 8 课 `【进阶精通】` 基础款显质感 2 招：呼应与材质碰撞 | 196 | 400 | 达标 |
| `lesson-12` | `wardrobe-style-course` | 第 12 课 `【核心必学】` 聪明分配预算：“贵一点值得” vs “平价就好” | 253 | 442 | 达标 |
| `lesson-13` | `wardrobe-style-course` | 第 13 课 `【进阶精通】` 洗护除皱与收纳保养（延长 3 年穿着寿命） | 251 | 442 | 达标 |
| `lesson-15` | `wardrobe-style-course` | 第 15 课 `【核心必学】` 面试与重要汇报：高一级半格原则 | 183 | 405 | 达标 |
| `lesson-16` | `wardrobe-style-course` | 第 16 课 `【核心必学】` 约会与周末松弛感 | 160 | 396 | 达标 |
| `lesson-17` | `wardrobe-style-course` | 第 17 课 `【核心必学】` 运动休闲风（Athleisure）避邋遢 2 招 | 136 | 411 | 达标 |
| `lesson-20` | `wardrobe-style-course` | 第 20 课 `【核心必学】` 5 分钟提取你的 3 个风格关键词 | 182 | 399 | 达标 |
| `lesson-21` | `wardrobe-style-course` | 第 21 课 `【进阶精通】` 穿搭与体态、卫生、发型的乘数效应 | 144 | 411 | 达标 |
| `lesson-22` | `wardrobe-style-course` | 第 22 课 `【核心必学】` 个人“免思考穿搭相册”与换季复盘 | 189 | 405 | 达标 |
| `lesson-5` | `hiking-zero-to-pro` | 第 5 课 `【零基础必修】` 补水、电解质与高能量路餐清单 | 232 | 476 | 达标 |
| `lesson-12` | `hiking-zero-to-pro` | 第 12 课 `【核心必学】` 五种常见地形安全通过技巧 | 255 | 461 | 达标 |
| `lesson-17` | `first-aid-cpr-sleep-health` | 第 17 课 `【核心必学】` 警惕“打鼾憋气”杀手：阻塞性睡眠呼吸暂停（OSA） | 241 | 464 | 达标 |
| `lesson-20` | `first-aid-cpr-sleep-health` | 第 20 课 `【进阶精通】` 连续 7 天“睡眠与精力小日记”自我排障 | 207 | 406 | 达标 |

## 5. R6-T9｜25 门超宽 ASCII 框图瘦身

- 扫描 25 门队列课程；47 个超宽 ASCII 框图分布 24 门课，已重排为窄屏分段格式并重建。
- `webpack-build-course` 的命中项均为可执行代码块，不含 ASCII 框图，未折行。
- 最终复审：`diagram_over96=0`；剩余 54 个超宽 fenced block 全部是代码或配置。

| 课程 | 处理结果 |
|---|---|
| `english-speaking-business-course` | 已完成框图重排并重建回注 |
| `mobile-h5-course` | 已完成框图重排并重建回注 |
| `webpack-build-course` | 无 ASCII 框图，仅长代码块；保留可执行格式 |
| `api-grpc-graphql-course` | 已完成框图重排并重建回注 |
| `auth-security-iam-course` | 已完成框图重排并重建回注 |
| `wechat-alipay-payment-course` | 已完成框图重排并重建回注 |
| `mongodb-document-db-course` | 已完成框图重排并重建回注 |
| `elasticsearch-opensearch-course` | 已完成框图重排并重建回注 |
| `reverse-engineering-zero-foundation` | 已完成框图重排并重建回注 |
| `linux-internals-dfir-memory-forensics` | 已完成框图重排并重建回注 |
| `opengl-es-graphics-course` | 已完成框图重排并重建回注 |
| `ai-app-architecture-llmops-gateway-course` | 已完成框图重排并重建回注 |
| `transformer-huggingface-course` | 已完成框图重排并重建回注 |
| `cv-embodied-ai-course` | 已完成框图重排并重建回注 |
| `embedded-linux-yocto-uboot-bringup-course` | 已完成框图重排并重建回注 |
| `robotics-ros2-course` | 已完成框图重排并重建回注 |
| `iot-internet-of-things-course` | 已完成框图重排并重建回注 |
| `mqtt-protocol-zero-to-master-course` | 已完成框图重排并重建回注 |
| `iiot-modbus-rs485-opcua-gateway-course` | 已完成框图重排并重建回注 |
| `electrician-strong-current-course` | 已完成框图重排并重建回注 |
| `davinci-lightroom-color-course` | 已完成框图重排并重建回注 |
| `industry-cycles-business-history-course` | 已完成框图重排并重建回注 |
| `pilates-teaching-class-design-cueing` | 已完成框图重排并重建回注 |
| `piano-zero-to-pro` | 已完成框图重排并重建回注 |
| `scientific-parenting-family-edu-course` | 已完成框图重排并重建回注 |

## 6. R6-T10｜求职闭环收口

### 6.1 四套实战工程挂接

- 目标挂接 49 门；加既有 `spring-cloud-alibaba-course`，全站共检出 50 门含 `projects/` 链接的课程。

- **`taskhub-fullstack`（17 门）**：`career-interview-ai-portfolio`、`code-review-engineering-collaboration`、`css-modern-layout-course`、`frontend-perf-core-web-vitals`、`frontend-testing-playwright-vitest`、`github-tools-mastery`、`gitlab-bitbucket-gitea-selfhost`、`html-css-js-foundation`、`mobile-app-qa-appium-maestro-perf`、`mobile-h5-course`、`react-core-course`、`react-nextjs-echarts-course`、`software-testing-automation-course`、`typescript-vue3-course`、`uniapp-taro-cross-platform-course`、`webpack-build-course`、`wechat-miniprogram-cloud`。
- **`backend-auth-outbox-starter`（14 门）**：`api-load-testing-k6-jmeter-pytest`、`applied-cryptography-encoding-course`、`auth-security-iam-course`、`backend-business-patterns-course`、`backend-perf-troubleshooting-course`、`distributed-systems-consensus-course`、`go-backend-course`、`high-concurrency-net-io-course`、`java-core-se-course`、`kotlin-zero-to-job`、`python-zero-to-job`、`rust-systems-course`、`web-scraping-compliance-course`、`zero-trust-wireguard-ipv6-networking-course`。
- **`ai-rag-eval-starter`（11 门）**：`ai-app-architecture-llmops-gateway-course`、`ai-video-consistency-course`、`classic-ml-xgboost-course`、`comfyui-workflow-mastery`、`data-engineering-warehouse`、`mcp-a2a-agent-evals-course`、`n8n-dify-coze-workflow-course`、`pytorch-ai-engineering-course`、`rl-llm-alignment-course`、`transformer-huggingface-course`、`vibe-coding-course`。
- **`binary-app-auditor`（7 门）**：`android-reverse-engineering-lab`、`blockchain-web3-course`、`desktop-binary-analysis-defense-course`、`enterprise-secops-course`、`linux-internals-dfir-memory-forensics`、`reverse-engineering-zero-foundation`、`windows-internals-dfir-course`。
- 防御教学说明：`projects/reverse-engineering-lab/README.md` 已补齐，限定为自有资产、授权范围内的静态分析与防御加固。

### 6.2 41 条职业向路线收尾

- 本次向 39 条指定路线末尾追加 `career-interview-ai-portfolio`；加上既有 `job-prep-core`、`qa-testing-route`，共 41 条。
- 所有追加只发生在末尾，未修改任何路线起点、既有顺序、分类或课程 order。

| # | 路线 ID |
|---:|---|
| 1 | `job-prep-core` |
| 2 | `server-backend-mastery` |
| 3 | `modern-backend-frameworks` |
| 4 | `server-backend-advanced` |
| 5 | `java-backend` |
| 6 | `java-web-fullstack` |
| 7 | `java-backend-cloud` |
| 8 | `frontend-miniprogram` |
| 9 | `qa-testing-route` |
| 10 | `product-design` |
| 11 | `python-go-cloud` |
| 12 | `desktop-cross-platform` |
| 13 | `node-ai` |
| 14 | `ai-power-user` |
| 15 | `embedded-sys` |
| 16 | `embodied-iot-drone` |
| 17 | `mobile-client` |
| 18 | `mobile-cross-av` |
| 19 | `game-dev` |
| 20 | `cloud-native-rust` |
| 21 | `data-eng-ai-infra` |
| 22 | `ai-deep-stack` |
| 23 | `engineering-mastery` |
| 24 | `graphics-3d-xr` |
| 25 | `reverse-binary-defense` |
| 26 | `reverse-engineering-five-steps` |
| 27 | `audit-career-path` |
| 28 | `android-aosp-bsp-path` |
| 29 | `esp32-ai-voice-maker-pro` |
| 30 | `indie-hacker-global-fullstack` |
| 31 | `ai-enterprise-security-compliance` |
| 32 | `iot-zero-to-architect-fullpath` |
| 33 | `node-ts-fullstack` |
| 34 | `python-web-fullstack` |
| 35 | `go-cloud-native-microservices` |
| 36 | `ai-app-fullstack` |
| 37 | `android-app-to-bsp` |
| 38 | `cpp-qt-embedded-path` |
| 39 | `wechat-ecosystem-fullpath` |
| 40 | `php-indie-site-overseas` |
| 41 | `smart-hardware-mass-production` |

### 6.3 27 门官方链接补齐

| 课程 | 官方/权威链接 |
|---|---|
| `adult-socialization-maturity-course` | [Stanford Encyclopedia of Philosophy](https://plato.stanford.edu/entries/social-norms/)<br>[American Psychological Association](https://www.apa.org/) |
| `behavioral-economics-course` | [Nobel Prize Economic Sciences](https://www.nobelprize.org/prizes/economic-sciences/)<br>[The Behavioural Insights Team](https://www.bi.team/) |
| `calisthenics-hiit-conditioning` | [World Health Organization](https://www.who.int/)<br>[American College of Sports Medicine](https://www.acsm.org/) |
| `electron-tauri-desktop-course` | [Electron Docs](https://www.electronjs.org/docs/latest/)<br>[Tauri Docs](https://v2.tauri.app/) |
| `english-grammar-sentence-rebuild-course` | [Cambridge Dictionary](https://dictionary.cambridge.org/)<br>[Cambridge English](https://www.cambridgeenglish.org/) |
| `english-listening-shadowing-course` | [BBC Learning English](https://www.bbc.co.uk/learningenglish/)<br>[Cambridge English](https://www.cambridgeenglish.org/) |
| `english-speaking-business-course` | [Cambridge English](https://www.cambridgeenglish.org/)<br>[BBC Learning English](https://www.bbc.co.uk/learningenglish/) |
| `english-tech-docs-reading-course` | [MDN Web Docs](https://developer.mozilla.org/)<br>[W3C](https://www.w3.org/) |
| `english-travel-daily-speaking-course` | [Cambridge English](https://www.cambridgeenglish.org/)<br>[Cambridge Dictionary](https://dictionary.cambridge.org/) |
| `eq-expression-eye-voice-course` | [American Psychological Association](https://www.apa.org/)<br>[NIDCD](https://www.nidcd.nih.gov/) |
| `everyday-law-rights-defense-course` | [国家法律法规数据库](https://flk.npc.gov.cn/)<br>[最高人民法院](https://www.court.gov.cn/) |
| `feishu-dingtalk-wecom-dev-course` | [飞书开放平台](https://open.feishu.cn/)<br>[钉钉开放平台](https://open.dingtalk.com/)<br>[企业微信开发者中心](https://developer.work.weixin.qq.com/) |
| `figma-ui-design-delivery-course` | [Figma Help Center](https://help.figma.com/)<br>[Figma Developers](https://www.figma.com/developers) |
| `health-checkup-medical-guide-course` | [World Health Organization](https://www.who.int/)<br>[NHS](https://www.nhs.uk/)<br>[国家卫生健康委员会](https://www.nhc.gov.cn/) |
| `industry-cycles-business-history-course` | [U.S. Bureau of Economic Analysis](https://www.bea.gov/)<br>[OECD](https://www.oecd.org/) |
| `mobility-stretching-myofascial` | [American College of Sports Medicine](https://www.acsm.org/)<br>[American Physical Therapy Association](https://www.apta.org/) |
| `public-speaking-impromptu-course` | [Toastmasters International](https://www.toastmasters.org/) |
| `relationship-marriage-boundaries-course` | [APA Relationships](https://www.apa.org/topics/relationships) |
| `reverse-thinking-inversion-course` | [Stanford Encyclopedia of Philosophy](https://plato.stanford.edu/)<br>[Farnam Street](https://fs.blog/) |
| `scientific-parenting-family-edu-course` | [Centers for Disease Control and Prevention](https://www.cdc.gov/)<br>[HealthyChildren.org](https://www.healthychildren.org/)<br>[UNICEF](https://www.unicef.org/) |
| `senior-balance-fall-prevention` | [CDC STEADI](https://www.cdc.gov/steadi/)<br>[World Health Organization](https://www.who.int/) |
| `swimming-zero-to-pro` | [American Red Cross](https://www.redcross.org/)<br>[Centers for Disease Control and Prevention](https://www.cdc.gov/) |
| `systems-thinking-structured-course` | [System Dynamics Society](https://systemdynamics.org/)<br>[The Systems Thinker](https://thesystemsthinker.com/) |
| `travel-planning-safety-course` | [U.S. Department of State Travel](https://travel.state.gov/)<br>[UK Foreign travel advice](https://www.gov.uk/foreign-travel-advice)<br>[中华人民共和国外交部](https://www.mfa.gov.cn/) |
| `web-scraping-compliance-course` | [UK Information Commissioner's Office](https://www.gov.uk/government/organisations/information-commissioner-s-office)<br>[European Commission Data Protection](https://commission.europa.eu/law/law-topic/data-protection_en) |
| `workplace-upward-mgmt-course` | [SHRM](https://www.shrm.org/) |
| `yoga-zero-to-pro` | [NIH NCCIH](https://www.nccih.nih.gov/)<br>[Yoga Alliance](https://www.yogaalliance.org/) |

### 6.4 URL 只读联网复核

```text
{
  "urls": 45,
  "http_reachable": 45,
  "network_errors": []
}
```

- 45 个唯一 URL 均完成 DNS、TLS 与 HTTP 请求，无网络异常/超时。
- 审计器响应分布：HTTP 200：37、HTTP 403：6、HTTP 404：1、HTTP 412：1。
- 403/412 为部分机构站点的 WAF/反爬策略；飞书开放平台对通用审计 UA 返回 404，改用常规浏览器 UA 单独复核为 200。未编造深层路径。

## 7. 体积、受保护课程与操作边界

| 项目 | 最终值 | 上限/要求 | 结果 |
|---|---:|---:|---|
| 全站总体积 | 98.36 MB | ≤ 100.5 MB | PASS |
| 课程 / 正课 | 353 / 11,423 | 基线 353 / 11,423 | PASS |
| 内联 WebP 图解 | 329 | 329 | PASS |
| 起源卡 | 353 | 353 | PASS |
| `ztjh-deepdive open` | 72 | 72 | PASS |
| 外部脚本 | 0 | 0 | PASS |
| 镜像课完整性 | 17 / 17 | 17 / 17 | PASS |
| 运行资源最低版本 | v20 / v13 / v11 / v10 | 不得降级 | PASS |

- 受保护范围：`practical-english-course` 与 17 门 `source_dir != null` 镜像/数据驱动课均未列入本轮写队列，未触碰。
- 操作边界：未执行 `git add` / `git commit` / `git push` / `git reset --hard`；未打开浏览器；未新建或保留测试文件。

## 8. 检查点与交付文件

- 检查点：`docs/deepseek_round6_state.json`，`status=DONE`、`triple_check_required=false`、`blocked=[]`。
- 78 门薄课在 `course_checks[slug]` 中均已写入 `pass1/pass2/pass3=ok`、609 节最终字数、黑名单空数组与越界空数组。
- 最终汇报：`docs/DEEPSEEK_ROUND6_FINAL_REPORT_2026-12-31.md`（本文件）。

R6-T1 ~ R6-T10 全部完成并完成三次自检，请 PM 终审
