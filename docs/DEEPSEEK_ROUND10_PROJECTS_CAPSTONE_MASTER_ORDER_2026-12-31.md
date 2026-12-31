# DeepSeek 第十轮主控总任务单：全站 `158` 门课补齐「最小真实可交付项目」+ 2 套高频工程骨架（R10-T1 ~ R10-T10）

> **状态**：`READY_FOR_DEEPSEEK`（建议在 **Round 9 验收后执行**，禁止与 Round 9 两个窗口同时写仓库！）  
> **核心目标**：解决全站 `335` 门原生课中 **`151` 门无独立综合实战课 + `7` 门项目偏弱** 的缺口，做到**「学完每一门课，手里都有 1 个拿得出手、可验收的最小成果」**——同时严守 Round 9 的**「长话短说、零口水话」**原则！

---

## 0. 项目形式分型（严禁生硬套模板！）

**不同学科的“项目”完全不同，绝不能给做饭课或英语课硬塞假代码！**

| 学科大类 | 正确“项目/成果”形式 | 必填 5 要素（紧凑卡片，≤ 350 字/门，直给！） |
|---|---|---|
| **`dev` / `client` / `ai` / `hw`**（`77` 门） | **可运行代码 / 固件 / 压测报告 / 排查单** | **① 目标**（1 句）· **② 目录/接线骨架**（≤10 行）· **③ 核心验收指标**（3 条可测）· **④ 最易踩的 1 个真坑** · **⑤ 写进简历的 1 句量化模板** |
| **`finance` / `biz`**（`23` 门） | **真实分析文档 / 算例表 / 作品集交付件** | **① 模拟场景**（含真实量级数字）· **② 1 张交付表/骨架** · **③ 3 条避坑红线** · **④ 验收判据**（附免责声明） |
| **`start`**（`16` 门） | **1 页纸即用产出**（PKM 库/PPT 大纲/口语录音脚本/谈判底稿） | **① 15 分钟产出任务** · **② 直接照抄的模板** · **③ 合格标准（3 条打勾）** |
| **`life`**（`42` 门） | **7 天实操打卡挑战**（动作清单/牌型复盘/安全自查） | **① 每日 10 分钟任务** · **② 第 7 天可感知验收** · **③ 安全/停练红线** |

> **放进哪里？**：优先增强每门课**最后一节正课末尾**（作为紧凑的 `#### 毕业最小交付（1 个能拿出手的作品）` 模块），**不强行增加空壳新课程节号**（避免破坏书签、TOC、`lesson_count` 与膨胀体积！）。

---

## 1. 另补 2 套高频可运行参考工程骨架（`projects/`，总体积 ≤ `40 KB`）

现有 `projects/` 已有 `6` 套工程（`taskhub-fullstack`、`backend-auth-outbox-starter`、`ai-rag-eval-starter`、`binary-app-auditor`、`esp32-springboot-mysql-starter`、`stm32-freertos-cmake-starter`）+ `reverse-engineering-lab`。本轮补充最缺的两大 `dev` 刚需：

1. **`projects/sql-ledger-analytics-starter/`**（纯 SQL + Python 标准库 `sqlite3`，零第三方依赖）：
   - 复式记账表（借贷平衡约束）+ 银行 T+1 对账 SQL + 3 条高频窗口函数报表（留存/环比/Top-N）+ `README.md`
   - 挂接到：`sql-zero-to-pro`、`billing-ledger-reconciliation-fin-core`、`wechat-alipay-payment-course`、`backend-business-patterns-course`
2. **`projects/mini-http-api-go-starter/`**（纯 Go 标准库 `net/http`，零外部依赖）：
   - `/healthz` + 令牌桶限流中间件 + 请求 ID 日志 + `context` 超时 + `Graceful Shutdown` + `README.md`
   - 挂接到：`go-backend-course`、`api-grpc-graphql-course`、`high-concurrency-net-io-course`、`distributed-systems-consensus-course`

---

## 2. 10 大具名任务清单（对应 `docs/deepseek_round10_state.json`，精确 `158` 门）

- **【R10-T1｜`dev` 后端/前端/数据库/安全“实战项目卡”补齐（批 A · 22 门）】**
- **【R10-T2｜`dev` 后端/架构/运维/语言“实战项目卡”补齐（批 B · 22 门）】**
- **【R10-T3｜`client` 移动/AOSP/游戏/音视频项目补齐（16 门）】**
- **【R10-T4｜`ai` 大模型/算法/数据可评测项目补齐（11 门）】**
- **【R10-T5｜`hw` 硬件/芯片/FPGA/无线动手项目补齐（6 门）】**
- **【R10-T6｜`finance` 财报/税务/法律/经济实操案例交付补齐（12 门）】**
- **【R10-T7｜`biz` 商业/运营/设计/电商可交付作品补齐（11 门）】**
- **【R10-T8｜`start` 学习/沟通/英语“1 页纸可交付挑战”补齐（16 门）】**
- **【R10-T9｜`life` 生活/运动/艺术“7 天实操打卡挑战”补齐（批 A · 21 门）】**
- **【R10-T10｜`life` 生活/运动/艺术“7 天实操打卡挑战”补齐（批 B · 21 门）+ 2 套高频工程骨架创建与挂接】**

---

## 3. 绝对红线与强制三次自检（Triple-Pass）

1. **严禁套话/Mad-Libs 灌水**：每门课的毕业最小交付必须**紧扣该课专属技术/场景**（如 `wechat-alipay-payment-course` 必须涉及验签/幂等/退款对账；`sql-zero-to-pro` 必须涉及窗口函数/防慢查；严禁复用通用段落！）。
2. **严禁破坏结构与红线**：不改 `18` 门镜像课、不改 `tracks`/`order`/`roadmaps`/`course-origins.json`、不降级 `v20/v13`、重建 HTML 后必精准回注 **`329` 图解 / `353` 起源卡 / `1` `.prereq-card` / 挂件**、`72/72` `ztjh-deepdive open`、`0 &lt;!--` 泄漏、`courses/` 总体积 **≤ `100.5 MB`**。
3. **无多余测试/提交**：禁止 `git commit`/`push`/开浏览器/新建 `test_*.py` 测试文件。
4. **Triple-Pass**：
   - **Pass 1**：按学科分型写入紧凑项目卡（≤350 字，长话短说），重建回注 + 创建 2 套 `projects/` 骨架并挂接。
   - **Pass 2**：跨课查重（≥3 门重复段落 = `0`！）、旧套话黑名单 = `0`、安全/免责红线齐全、SQL 参数化 & 零硬编码密码、新相对链接 100% 可达。
   - **Pass 3**：`cards==toc==total`、`inline_illus=329`、`origin_cards=353`、`courses/` `≤ 100.5 MB`、`18` 门镜像零改动、`inject_origins.py` → `build_catalog.py` → `release_check.py --check-only` → `verify_hub.py`（`PASS`）。
5. 写入 `E:\ZeroToJobHub\docs\DEEPSEEK_ROUND10_FINAL_REPORT_2026-12-31.md`，一次性通知用户「R10-T1 ~ R10-T10 全部完成并完成三次自检，请 PM 终审」。
