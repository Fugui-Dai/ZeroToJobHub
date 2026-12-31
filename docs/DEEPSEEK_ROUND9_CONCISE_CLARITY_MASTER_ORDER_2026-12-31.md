# DeepSeek 第九轮主控总任务单：「长话短说 · 3 秒抓重点」全站速懂精炼与去文字墙大重构（R9-T1 ~ R9-T10）

> **状态**：`READY_FOR_DEEPSEEK`（**`R9-T1 ~ R9-T10` 全部清空并完成至少 3 次独立检查前，严禁中途停下找用户或 PM 确认！**）  
> **核心理念（本轮最高宪法）**：**不设最低字数，也不一刀切删字！唯一验收标准是「让读者懂得多快、懂得多透」—— 简单的长话短说，真正难懂的反直觉概念分步讲透！不懂技术的看得懂，懂技术的看得下去，一眼理顺重点！**  
> **基线版本**：`v1.0.13`（`353` 门 / `43` 分类 / `70` 路线 / `11,432` 节 / `98.60 MB` / `329` 张 WebP 图解 / `353/353` 起源卡 / `v20/v13`）

---

## 0. PM 全站实测体检（真实数据，非猜测）

对全站 `342` 门带 `<article id="lesson-N">` 结构的课程 / **`10,616` 节正课** 实测发现，真正拖慢阅读的**不是**缺字数、也**不是**缺知识点，而是以下 4 类阅读阻力：

| 指标 | 全站实测 | 定义 | 读者体感 |
|---|---:|---|---|
| **零结构纯文字墙** | **`430` 节** | 正文 `≥450` 字却无任何 `<pre>/<table>/<ul>/<ol>/<blockquote>/<details>` | 打开就是一整坨黑字，完全抓不住重点（`dev` 占 `301` 节！） |
| **超长自然段（`≥180` 字）** | **`4,036` 段** | 其中 **`202` 段 `≥280` 字** | 手机上满屏全是文字，读到第三行就跳读放弃 |
| **慢热开场** | **`1,268` 节** | 首段 `≥160` 字且无加粗锚点 | 读半分钟还不知道「这节解决什么疼」 |
| **长课无小标题切分** | **`974` 节** | 正文 `≥1400` 字但小标题 `≤1` 个 | 老手无法快速跳到自己想查的那一点 |

> **建筑决策（为何不推倒门户壳子）**：网站骨架（`43` 分类 / `70` 零基础路线 / `v20/v13` 统一样式 / `0` 断链 / `0` 孤课）已经稳固。**本轮只重塑「每节课内部的信息密度与阅读节奏」**，不拆分类、不删课程、不碰 `18` 门镜像课！

---

## 1. 「三秒抓重点 · 速懂五拍法」（本轮唯一写法标准）

每改一节，**不要往里塞废话凑字数**，也**不要删掉核心命令/数据/安全红线**，而是重排成这 5 个极易扫读的节拍：

1. **拍 1｜一句话靶心（加粗置顶，≤ 45 字）**  
   直接写：**「这东西解决什么麻烦 / 不学它会怎样」**。示例：  
   - **错（慢热铺垫）**：“把 Web 服务器想成餐厅门厅，把 Python 应用想成后厨。浏览器发来 HTTP 请求后，服务器不能直接执行任意 Python 函数，它需要一套共同遵守的接口约定。WSGI 是早期同步约定……”  
   - **对（一刀见血）**：**一句话：WSGI/ASGI 是 Web 服务器和 Python 代码之间的“接单协议”——想接 WebSocket/高并发异步就选 ASGI（FastAPI），老同步后台才用 WSGI（Django/Flask）。**
2. **拍 2｜大白话类比（可选，1 句封顶）**  
   只在抽象概念首次出现时给 1 句生活类比，老手 1 秒跳过不觉啰嗦。
3. **拍 3｜最短直给（图 / 表 / 列表 / 代码替代大段说明）**  
   **凡是对比、步骤、参数、层级，一律转成 `<table>` / 列表（每条 ≤ 45 字） / 竖向箭头图（`≤ 72` 列） / 最短可运行代码！**  
   - 每个普通自然段 `<p>` 硬上限：**目标 `≤ 120` 字（硬红线 `< 180` 字）**！  
   - 长课（`≥ 1,200` 字）每 `350–500` 字必须切 1 个清晰小标题（`### / ####`），让老手能瞬间跳读定位！
4. **拍 4｜最易踩的 1 个真坑（`错 → 对`）**  
   只写最真实、最高频卡住新手的那个坑，不凑数。
5. **拍 5｜边界与 10 秒自检（1–2 行）**  
   标明「什么时候别用」+ 一条可验证的现象/命令输出。

### 反面禁令（一票否决）
- **严禁为了精简把「真难点」砍成让人看不懂的黑话！**：遵循 **「简单从简，难点拆透」** 分层原则——
  - **常规/操作/工具步骤**：极简直给（1 句靶心 + 命令/表）；
  - **公认难懂、反直觉、易卡死的概念**（如：JS 闭包/原型链/事件循环、CSS BFC/层叠上下文、React 渲染与 Hook 闭包、TS 泛型协变、Java JVM/GC/内存可见性/`ThreadLocal`、MySQL MVCC/B+树/锁与 Redo・Binlog、Redis 持久化/一致性、TCP/TLS/HTTP2-3、高并发 `epoll`/死锁/CAS、分布式 CAP/Raft/幂等/事务、K8s 网络/调度、Rust 所有权/生命周期、C/C++ 指针/内存对齐/UB、MCU 中断/DMA/D-Cache/优先级反转/FOC/PID、Transformer 注意力/反向传播/梯度/LoRA/量化/KV Cache、财务三表勾稽/折现/复式记账/增值税链条等）：**允许适当多写！但必须用「大白话为什么难 → 生活类比 → 一步步小段推演（每段仍 `<180` 字）+ `≤72` 列图示 + 错→对误区纠偏」分层展开**（可选放进清晰 `#### 难点拆解` 小节，懂的人 1 秒跳过，不懂的人彻底学透！）。
- **严禁为了精简删掉**：真实代码/命令、安全红线（如 `220V`、`RDP L2`、`SQL 参数化`、`12356`、`不构成医疗/投资建议`）、已淘汰/替代标注、官方链接、`projects/` 工程挂接！
- **严禁机械切片灌水**：禁止只是把一段 `300` 字随意按句号硬拆成 3 个毫无逻辑的 `<p>` 却不提炼靶心或转表/列表！
- **严禁把课程越改越大**：本轮是**去水增密、难点讲透**，总仓 `courses/` 体积应 **≤ `99.5 MB`**！
- **严禁“术语炸弹”**：正文同一句话里禁止连续堆叠 `≥3` 个未解释的英文缩写（如 `Soong/AVB/GSI/APEX`、`VPC/IAM/FinOps`、`ISO-TP/UDS/DoIP` 等，全站实测有 **`54` 门**技术课存在此类密集缩写句！）——首次出现顺手带 **≤8 字大白话**，或直接拆成 1 张 3 列小词表（`缩写 | 人话 | 干嘛用`）。
- **报告必附 5 节真人可读性前后对照**：`DEEPSEEK_ROUND9_FINAL_REPORT_2026-12-31.md` 严禁只交统计表，必须贴出 **`dev` 文字墙 / `hw` 或 `client` 难点拆解 / `ai` / `finance` / `life` 各 1 节的「改前 vs 改后」实文对比**，供 PM 肉眼审可读性！

---

## 2. 绝对红线（Gate 0）

- **唯一输入清单**：`E:\ZeroToJobHub\docs\deepseek_round9_state.json`（精准锁定 **`171` 门**存在阅读阻力的原生课，`sample_wall_lids` / `sample_huge_lids` 已列出重灾节号）
- **绝对禁止修改**：
  - `18` 门镜像/数据驱动课（`17` 门 `source_dir != null` + `practical-english-course`）及 `C:\Users\11154\.gemini\antigravity\scratch`
  - `tracks`、`order`、`roadmaps`、`prereq_level`、`course-origins.json`、`verified_date`
  - `unified-theme.css?v=20`、`reader-chrome.js?v=13`、`course.css?v=11`、`course.js?v=10`
- **资产保活铁律**：
  - 用 `hobby_book_builder.py` 重建 HTML 前，必须备份该课全部 `<figure class="ztjh-inline-illus">`、`.prereq-card` 与挂件引用；重建后按 `<article id="lesson-N">` **100% 精准回注**！
  - 全局必须保持：`inline_illus = 329`、`origin_cards = 353`、`ztjh-deepdive open = 72`、`cards == toc == total`、`0 &lt;!--` 泄漏（代码内 XML 合法注释除外）、`0` 残留测试文件、`0` `git commit`/`push`/浏览器！
- **ASCII 宽图保持**：新增/修改的 `<pre>` 流程箭头图真实显示宽度一律 **`≤ 72` 列**。

---

## 3. 10 大具名任务清单（精确对应 `docs/deepseek_round9_state.json`，合计 `171` 门）

### 【R9-T1｜最严重“零结构纯文字墙”突击（dev 后端/全栈 7 门）】
- `backend-zero-to-first-api`（`30/30` 墙！）、`python-fastapi-django-prod`（`31/32` 墙！）、`nestjs-prisma-trpc-fullstack`（`29/30` 墙！）、`wasm-edge-computing-course`（`27/28` 墙！）、`php-laravel-modern-backend`（`27/28` 墙！）、`serverless-cloudflare-workers-edge`（`27/28` 墙！）、`go-backend-course`（`7/34` 墙）
- **硬指标**：**`wall` 归 `0`！** 每节改出「加粗靶心 + 对比表/列表/最短代码 + 1 个真坑」。

### 【R9-T2｜其余 “零结构纯文字墙” dev 云/运维/网络 7 门】
- `gitops-argocd-helm-k8s-delivery`（`20/28`）、`cloud-arch-iac-finops-course`（`21/62`）、`kubernetes-sre-course`（`17/36`）、`dns-cdn-tls-https-edge-network`（`16/28`）、`observability-prometheus-grafana-otel`（`15/32`）、`linux-server-ops-networking-tuning`（`14/28`）、`websocket-realtime-course`（`3/26`）
- **硬指标**：**`wall` 归 `0`！** 优先把网络/K8s/监控链路转成竖向箭头图（`≤72` 列）+ 命令速查表。

### 【R9-T3｜dev 其余长段/慢开场课程精炼（批 A · 25 门）】
- 按 `state.json` `R9-T3` 队列（含 `svn-zero-to-pro` 等）：消除 `≥280` 字巨段、将 `≥180` 字长段砍至每门 **`≤ 2` 段**、慢热开场补 1 句加粗靶心、长课切清晰小标题。

### 【R9-T4｜dev 其余长段/慢开场课程精炼（批 B · 24 门）】
- 按 `state.json` `R9-T4` 队列：同 `R9-T3` 硬指标。

### 【R9-T5｜client 移动/AOSP/音视频/图形精炼（27 门）】
- 重点攻克 `android-aosp-bsp-rk-allwinner`（`111` 长段 / `55` 慢开场！）、`av-ffmpeg-webrtc-course`（`102` 长段）、`jni-ndk-course`、`camera-isp-video-capture-course`、`video-codec-player-arch-course` 等：把冗长背景压成「一句话作用 + 分层框图 + 关键 API/参数表」。

### 【R9-T6｜hw 硬件/电工/PLC/ESP32/STM32 精炼（13 门）】
- 重点攻克 `electrician-strong-current-course`（`16` 巨段！）、`industrial-plc-newenergy`（`77` 长段 / `7` 巨段）、`bluetooth-wifi-wireless-course`、`esp32-*`、`stm32-*`：**严禁删除任何 `220V/380V`、`RDP L2`、`BKIN`、`3.3V 防烧` 安全红线！** 把安全规则改成醒目短清单。

### 【R9-T7｜ai 大模型/RAG/数据分析精炼（24 门）】
- 重点攻克大模型、RAG、Agent、统计/AB 测试、量化/推理课程：去掉冗长学术铺垫，改为「直觉结论 → 公式/表格 → 最小代码 → 适用边界」，易变版本号仍保持「以官网为准」。

### 【R9-T8｜finance 财报/税务/合同/经济精炼（9 门）】
- 重点攻克 `financial-statement-analysis-valuation-course`（`109` 长段 / `32` 慢开场！）、`corporate-tax-vat-golden-tax-course`（`103` 长段 / `30` 慢开场！）、`contract-drafting-dispute-evidence-course`（`67` 长段）：转成「判读口诀 + 红线清单 + 数字小算例表」，**严禁删除「不构成投资/税务/法律建议」免责声明**。

### 【R9-T9｜life 生活/徒手健身/宠物/减脂精炼（28 门）】
- 重点攻克 `calisthenics-hiit-conditioning`（`32/32` 墙！）、`pet-care-cat-dog-basics-course`（`105` 长段 / `8` 巨段！）、`abs-core-fatloss-course` 等：改成「动作要点短清单 + 常见错误 + 停练/就医红线」。

### 【R9-T10｜start/biz 收尾精炼（7 门）+ 全站复扫 + 三次自检报告】
- 处理 `internet-life-theories-decoded`（`14/24` 墙！）等 7 门 `start/biz` 课程，完成全站复扫与终审交付。

---

## 4. 强制「至少 3 次独立检查（Triple-Pass）」闭环与验收标准

### PM 终审量化验收门禁（达标线）
| 指标 | 改造前基线 | R9 验收目标 |
|---|---:|---:|
| 零结构纯文字墙 `wall_lessons` | **`430`** | **`≤ 15`（目标 `0`）** |
| 巨型长段 `huge_p (≥280c)` | **`202`** | **`≤ 10`（目标 `0`）** |
| 长自然段 `long_p (≥180c)` | **`4,036`** | **下降 `≥ 80%`（`≤ 800`）** |
| 慢热开场 `slow_open` | **`1,268`** | **下降 `≥ 80%`（`≤ 250`）** |
| 长课无小标题切分 `unsplit` | **`974`** | **下降 `≥ 75%`（`≤ 240`）** |
| `courses/` 总体积 | `98.60 MB` | **`≤ 99.5 MB`（严禁灌水膨胀！）** |
| 全站资产保活 | `329` 图 / `353` 起源 / `72` open | **100% 保持，`0` 损坏** |

### 执行回路（禁止中途停下来问用户！）
```text
FOR task_id IN [R9-T1 .. R9-T10]:
  Pass 1（读懂再重排，严禁瞎砍）:
    - 备份本批全部 <figure class="ztjh-inline-illus">、.prereq-card、挂件引用
    - 逐课按「速懂五拍法」重构：加粗靶心置顶 + 长段转表/列表/竖向图 + 长课补小标题
    - 重建 HTML -> 精准按 <article id="lesson-N"> 回注图解与前置卡
  Pass 2（独立质量抽查 + 红线复查）:
    - 重跑脚本核对本批 wall / huge_p / long_p / slow / unsplit 实降数据
    - 检查未误删任何代码、命令、安全红线、淘汰标注、projects/ 链接、官方链接
    - 检查无机械套话灌水、无 >72 列新增 ASCII 宽图、无 &lt;!-- 泄漏
  Pass 3（结构与体积保活复查）:
    - 校验 cards==toc==total、v20/v13 未降级、18 门镜像零改动、总仓 ≤ 99.5 MB
    - 更新 docs/deepseek_round9_state.json（移入 done + 记录前后 5 项实测指标）
    - 立刻推进下一任务，绝不中途停下汇报！

FINALIZE（全部 R9-T1 ~ R9-T10 清空后）:
  1. python -B E:\ZeroToJobHub\scripts\inject_origins.py
  2. python -B E:\ZeroToJobHub\scripts\build_catalog.py
  3. python -B E:\ZeroToJobHub\scripts\release_check.py --check-only
  4. python -B E:\ZeroToJobHub\scripts\verify_hub.py
  5. 写入 E:\ZeroToJobHub\docs\DEEPSEEK_ROUND9_FINAL_REPORT_2026-12-31.md
     （含：5 项阅读阻力前后全局对比表、171 门分任务结果、保留红线/未误删声明、
       总仓体积前后对比、18 门镜像零篡改确认、verify_hub.py 原样输出）
  6. 至此才一次性通知用户：「R9-T1 ~ R9-T10 全部完成并完成三次自检，请 PM 终审」。
```
