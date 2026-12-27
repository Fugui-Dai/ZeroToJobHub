# ZeroToJobHub 全课程五级阶梯全量审计报告（合集 v2 · 2026-12-27）

> **本版 = 按外部复核意见修好的干净合集（v2）**。唯一数据源：`docs/curriculum-ladder-audit.csv`（175 行，本版重算）。
> **当前实测：** 175 门 / 5,030 课 / 48.87 MB / 304 个 HTML，`python scripts/verify_hub.py` PASS。
> **总体结论：** 不是「基本都是五级达标」；零基础→入门有真材料，进阶/深入/精通只有少数方向够格；**不能写「学会保证找到工作」**。

---

## 0. v2 修订：对 Gemini 复核意见逐条回应

| # | Gemini 指出的问题 | 是否同意 | 本版怎么改 |
|---|---|---|---|
| 1 | 第一篇大表 P0/P1/P2 与第五篇矛盾（表里 P0 21/P1 48/P2 60，文里 P0 7/P1 4/P2 20/P3 38） | **同意，属实** | CSV 新增 `priority` 唯一列（P0/P1/P2/P3/已补样板/安全关键优先复核/源-产物漂移·先复核/保持抽检/平铺稿·不筛字数），全表与所有汇总只从该列 `Counter` 出数：**P0 0 / P1 0 / P2 0 / P3 25 / 安全关键优先复核 5 / 源-产物漂移 0 / 已补样板 42 / 保持抽检 76 / 平铺稿 27 = 175** |
| 2 | 只扫 book.md 不扫实际 HTML/widgets，漏源-产物漂移（android-app 6,846→实际 HTML 24,481；maven-gradle 18,404→24,305） | **同意，属实** | CSV 新增 `html_visible_chars`、`widget_count`、`md_html_gap`（+`md_html_ratio`、`source_drift`）；本轮已把两门 HTML-only 附录 C/D 回填进 `book.md` 并重编，`source_drift` 转 `no`、回到保持抽检；27 门平铺 md 标「平铺稿·不筛字数」不混尺 |
| 3 | 用字/课<300 给 `需先修/进阶` 课贴「零基础→入门（薄）」 | **同意，属实** | 删除所有把字数带写成「零基础→入门」的文案；统一改 `text_band`：极薄<250 / 薄 250-300 / 偏薄 300-400 / 待实证 400-700 / 较厚...；`prereq_level` 单独列出，不被字数覆盖 |
| 4 | 五级标准用纯后端工程标准硬套全部 174 门；安全关键课与兴趣课混在 P3 | **同意，属实** | 五级标准拆 4 套模板（① 编程/工程/AI ② 硬件/制造/强电/急救 ③ 创作/商业/金融法务 ④ 生活/运动/艺术/棋牌）；新增 `安全关键优先复核` 5 门（electrician、cnc、mold、hardware-fastener、first-aid），不进 P3 |
| 5 | 旧数字/补前补后混用（data-engineering 384 vs 418.4；<250:9 vs 8；<300:24 vs 21；1,528,491 vs 1,534,757；围栏619 vs 626） | **同意，属实** | 现状全部从新 CSV 重算：`data-engineering-warehouse` **744.2**（16,373÷22，Batch6 补后）；book 层 148 门非空白 **1,749,130**、中位 **482.55**、`<250 0 / <300 2 / <400 41`、围栏 **768 对（行首三个反引号口径：line.startswith 计）/ 772 对（全文任意三反引号口径：s.count 计）**；旧值只允许标「补前（Phase 68 前）」且已删除误用的 384 |
| 6 | 引用了已归档/不存在的旧分篇路径、残留本机私有绝对路径 | **同意，属实**（旧分篇已归档） | v2 只引用真实存在的 `docs/curriculum-ladder-audit.csv` 与本文锚点；全文无本机绝对路径；旧分篇归档在 `docs/_ladder_parts_archive/` 仅在必要处提及 |
| 7 | 4 门已补附录 D 的复评不能只看字数过 400，要看证据层级 | **同意，属实** | 4 门标 `已补样板` 不是 `达标`；其 python 标准库脚本（SLA 预算/cProfile/SQLite/selectors）只算**入门级概念模拟**，不顶「云架构 IaC / 分布式 Raft / eBPF·GC 线上排障 / 高并发 epoll·Netty」的**真实依赖/真实压测/真实故障**证据 |

**一条补充（不是反驳）：** Gemini 文中引用的总账 `174 门 / 5,006 课 / 47.60 MB / 303 HTML` 是 v1 时点，当前磁盘已因 Phase 69 新增《审计零基础到精通》变成 **175 门 / 5,030 课 / 48.87 MB / 304 HTML**；本 v2 全部按 175 门重算。其余 7 条全部同意并已改。

---

## 1. 现状总账与脚注（全部来自 175 行 CSV 重算）

- 总课程 **175**（IT 125 + 兴趣 50）：起步与通识 9 · 编程与工程 71 · 移动·图形·游戏 18 · AI 与数据 19 · 硬件与前沿科技 17 · 商业·产品·创作 18 · 金融、财税与法务 6 · 生活与艺术 17。
- 总正课 **5,030**；8 域 × 49 子类；35 条路线（175/175 全闭环，35/35 零基础起步）；48.87 MB；304 HTML PASS；175/175 进度键唯一。
- `prereqLevel`（**先修门槛，不是评级**）：零基础 76 · 需先修 55 · 进阶 44（=175）。
- **book.md 层（148 门，含 Phase69 新审计课）**：非空白字 **1,749,130**、每课中位 **482.55**、代码围栏 **768 对（行首三个反引号口径：line.startswith 计）/ 772 对（全文任意三反引号口径：s.count 计）**、`<250 0 · 250–300 2 · 300–400 39 · 400–700 89 · ≥700 18`（`<400` 共 **41**）。**全站 book 层 `<250 字/课` 正式清零（0 门）。**
- **平铺 md 层（27 门：17 镜像 + 10 其他，另一个量尺，不参与字/课横比）**：`priority=平铺稿·不筛字数`，逐门不排名。
- **全 175 门主 Markdown 非空白** 4,765,625；全 175 中位 513.4（含平铺稿只作参考，不当同一把尺）。
- **widget_count 合计 118**；`md_html_gap` 已无 YES 高危；原 css 1 门 watch 经复核为内嵌互动工具所致，`source_drift` 改 `no`，见 §3。

### 1.1 `priority` 唯一分派表（与 CSV `priority` 精确一致）

| priority | 门数 | 说明 |
|---|---:|---|
| `已补样板` | 42 | Phase68 4 门 + Batch3 4 门 + Batch4 4 门 + Batch5 4 门 + Batch7 4 门 + Batch8 4 门 + Batch9 5 门 + Batch10 5 门 + Batch11 5 门 + Batch12 3 门（已补 Template④ 生活娱乐附录，待复核），不是达标，复评看§7 |
| `源-产物漂移·先复核` | 0 | book.md 比 HTML 少 24%+；本轮已回填两门，桶内已清空 |
| `安全关键优先复核` | 5 | 强电/CNC/模具/五金/急救：生命安全相关，不混入 P3；**已补附录 C 安全复核，待线下/专业复审**（纯文档≠持证安全评审通过） |
| `P0` | 0 | 已清零（原 P0 六门均已补附录样板） |
| `P1` | 0 | 已清零（最后 2 门 P1 已补附录样板） |
| `P2` | 0 | 已清零（最后 5 门 P2 已补附录样板） |
| `P3` | 25 | 非技术核心 <400（非安全关键） |
| `保持抽检` | 76 | 文本量≥400，抽检 |
| `平铺稿·不筛字数` | 27 | 27 门平铺 md，不参与同尺比较 |

**核对式：** 0+0+0+25+5+0+42+76+27 = **175 = 行数 = catalog.totalCourses**。

---

## 2. 五级阶梯标准 · 4 类模板（不再用纯后端尺子硬套全站）

通用四条硬门槛：① 可观察产出（不是“知道”）② 可运行/可验证的证据 ③ 自测/练习 ④ 诚实写清未实现、先修、版本日期。“精通”只在能独立设计/实施/评审/复盘的完整证据时有资格。

### 模板 ① 编程 / 工程 / AI（软件）
| 级别 | 可观察产出 |
|---|---|
| 零基础 | 首次能照步骤运行程序，能用大白话解释变量/循环/函数 |
| 入门 | 独立写 50–150 行小练习：文件、HTTP、SQL |
| 进阶 | 小项目：API + DB + 鉴权 + 错误处理 + 测试 |
| 深入 | 真实依赖下的并发/事务/一致性/性能/故障；测过/压过/复盘过 |
| 精通 | 能独立设计、评审、排障生产级系统，有端到端证据与取舍复盘 |

### 模板 ② 硬件 / 制造 / 强电 / 急救
| 级别 | 可观察产出 |
|---|---|
| 零基础 | 认全工具、术语与**安全红线**（220V/380V 无特种作业证严禁带电；机床禁戴手套；急救先呼救）|
| 入门 | 在断电/安全电压下照图接线、照单操作，能说清每一步为什么 |
| 进阶 | 按规范完成带验收的实操：图纸/量具/记录/自检表 |
| 深入 | 能读图纸、排故障、做方案与风险评估（有证、在合规场景）|
| 精通 | 能独立负责合规工程/培训/评审，有真实案例、记录与复盘 |

### 模板 ③ 创作 / 商业 / 金融法务
| 级别 | 可观察产出 |
|---|---|
| 零基础 | 看懂概念、法律/合规边界与常见骗局 |
| 入门 | 做出一个小作品/一份报表：可展示、有模板 |
| 进阶 | 达到可交客户的完整交付物（定位/预算/合规）|
| 深入 | 有数据、有复盘、有工具的端到端项目（真实投放/合同/报表）|
| 精通 | 能独立负责项目线与团队、结果可度量且可复验 |

### 模板 ④ 生活 / 运动 / 艺术 / 棋牌
| 级别 | 可观察产出 |
|---|---|
| 零基础 | 规则/动作/乐理入门，能安全完成第一次练习 |
| 入门 | 按标准动作/曲目/规则完成一段 |
| 进阶 | 做计划、自评与纠错，完成一项小目标 |
| 深入 | 能带初学者/上台/参赛；有记录 |
| 精通 | 能教学、评审、长期稳定输出（纯娱乐棋牌不涉赌）|

**安全关键优先复核（5 门，不属 P3）：** `electrician-strong-current-course`、`cnc-machining-cad-cam-course`、`mold-injection-stamping-course`、`hardware-fasteners-metal-course`、`first-aid-cpr-sleep-health`。**已补附录 C 安全复核，待线下/专业复审**（纯文档≠持证安全评审通过）。

---

## 3. 审计盲区修正：HTML 可见字 / widget / 源-产物漂移

`html_visible_chars` = 读主 HTML → 去 `<script>`/`<style>` → 去标签 → HTML unescape → 计非空白字符。`md_html_gap = html_visible_chars - non_whitespace_chars`；`md_html_ratio = html_visible_chars / non_whitespace_chars`。

| slug | book.md 非空白 | html_visible_chars | md_html_gap | 比值 | source_drift |
|---|---:|---:|---:|---:|---|
| `css-modern-layout-course` | 6606 | 7456 | 850 | 1.13 | no |

- **高危 0 门**（比值≥1.2）：原 `android-app-zero-to-pro`（6,846→24,481，3.58×）与 `maven-gradle-build-course`（18,404→24,305，1.32×）的 HTML-only 附录 C/D 已回填进 `book.md` 并重编；现 book.md 非空白 25,043 / 25,232，HTML 可见 24,501 / 24,279，比值 **0.98 / 0.96**，`source_drift=no`，回到保持抽检。
- **原 watch 1 门已核实为 `no`**：`css-modern-layout-course` 1.13（差 850）。拆解：内嵌演练台 widget `css_layout_lab.html` 贡献 **265** 可见字，其余 **585** 为目录 / 徽标 / 前置卡等页面框架噪声；逐课比对附录 A/B 完全一致、无正文漂移 → `source_drift=no`（该课已补附录 C，已移入 `已补样板`）。其余 book 层比值中位约 0.98，属正常模板噪声。
- `widget_count`（`catalog.widgets` 数组长度直算，合计 118）列已进 CSV（好多课不用 widget 不等于差）。
- **漂移已清零**：`source_drift=YES` 无残留，watch 也归 0；`css-modern-layout-course` 的 +850 已确认是内嵌互动工具 `css_layout_lab.html` + 页面框架所致，改 `no`。

---

## 4. 全 175 门逐门全量记录（排序：priority → 字/课）

列：`# | 课程 | slug | 域 | 先修 | 课 | 文本层 | 字/课 | 文本量带 | HTML可见 | md_html_gap | 控件 | priority`。文本层 `book` = chapters/book.md（148 门）；`flat` = 平铺 md（27 门，不参与字/课横比）。**先修等级来自 catalog，不由字数改写。**

| # | 课程 | slug | 域 | 先修 | 课 | 文本层 | 字/课 | 文本量带 | HTML可见 | md_html_gap | 控件 | priority |
|---|---|---|---|---|---:|---|---:|---|---:|---:|---:|---|
| 1 | 云架构 IaC 与灾备（24 课） | `cloud-arch-iac-finops-course` | dev | 需先修 | 24 | book | 301.9 | 偏薄300-400 | 7336 | 91 | 1 | 已补样板 |
| 2 | 分布式系统深入（24 课） | `distributed-systems-consensus-course` | dev | 进阶 | 24 | book | 342.0 | 偏薄300-400 | 8230 | 23 | 1 | 已补样板 |
| 3 | 性能调优与线上排障（24 课） | `backend-perf-troubleshooting-course` | dev | 进阶 | 24 | book | 353.9 | 偏薄300-400 | 8539 | 45 | 1 | 已补样板 |
| 4 | 高并发网络 IO 深入（24 课） | `high-concurrency-net-io-course` | dev | 进阶 | 24 | book | 372.1 | 偏薄300-400 | 9180 | 250 | 1 | 已补样板 |
| 5 | CNC 数控与现代智造（24 课） | `cnc-machining-cad-cam-course` | hw | 需先修 | 24 | book | 306.2 | 偏薄300-400 | 7345 | -4 | 1 | 安全关键优先复核 |
| 6 | 实用强电电工控制（26 课） | `electrician-strong-current-course` | hw | 零基础 | 26 | book | 310.5 | 偏薄300-400 | 7842 | -230 | 1 | 安全关键优先复核 |
| 7 | 五金制图与表面处理（24 课） | `hardware-fasteners-metal-course` | hw | 零基础 | 24 | book | 328.2 | 偏薄300-400 | 7625 | -253 | 1 | 安全关键优先复核 |
| 8 | 模具设计与制造（24 课） | `mold-injection-stamping-course` | hw | 零基础 | 24 | book | 330.8 | 偏薄300-400 | 7563 | -375 | 1 | 安全关键优先复核 |
| 9 | 急救常识与科学睡眠（20 课） | `first-aid-cpr-sleep-health` | life | 零基础 | 20 | book | 502.3 | 待实证400-700 | 9458 | -588 | 0 | 安全关键优先复核 |
| 10 | OpenGL / ES 图形开发（22 课） | `opengl-es-graphics-course` | client | 进阶 | 22 | book | 469.4 | 待实证400-700 | 10141 | -186 | 1 | 已补样板 |
| 11 | AI 视频一致性与换装（22 课） | `ai-video-consistency-course` | ai | 零基础 | 22 | book | 445.8 | 待实证400-700 | 9150 | -657 | 1 | 已补样板 |
| 12 | CSS 现代布局精通（24 课） | `css-modern-layout-course` | dev | 零基础 | 24 | book | 475.7 | 待实证400-700 | 11901 | 485 | 1 | 已补样板 |
| 13 | HarmonyOS 鸿蒙 ArkTS（24 课） | `harmonyos-arkts-course` | client | 需先修 | 24 | book | 487.1 | 待实证400-700 | 11611 | -79 | 1 | 已补样板 |
| 14 | 业务后端核心实战（24 课） | `backend-business-patterns-course` | dev | 需先修 | 24 | book | 486.8 | 待实证400-700 | 11401 | -281 | 1 | 已补样板 |
| 15 | NoSQL 与海量存储（24 课） | `nosql-storage-sharding-course` | dev | 需先修 | 24 | book | 498.1 | 待实证400-700 | 11617 | -337 | 1 | 已补样板 |
| 16 | Oracle 数据库（24 课） | `oracle-database-course` | dev | 需先修 | 24 | book | 499.7 | 待实证400-700 | 11696 | -297 | 1 | 已补样板 |
| 17 | ComfyUI 节点工作流（24 课） | `comfyui-workflow-mastery` | ai | 零基础 | 24 | book | 493.5 | 待实证400-700 | 11371 | -474 | 1 | 已补样板 |
| 18 | AI 图像生成与扩散模型（20 课） | `diffusion-image-ai-course` | ai | 需先修 | 20 | book | 502.4 | 待实证400-700 | 9577 | -470 | 0 | 已补样板 |
| 19 | 蓝牙与 Wi-Fi 开发·含 Android（24 课） | `bluetooth-wifi-wireless-course` | client | 需先修 | 24 | book | 492.2 | 待实证400-700 | 11392 | -422 | 1 | 已补样板 |
| 20 | 认证授权与身份安全（24 课） | `auth-security-iam-course` | dev | 需先修 | 24 | book | 552.1 | 待实证400-700 | 12725 | -526 | 1 | 已补样板 |
| 21 | SQL 查询零基础到精通（24 课） | `sql-zero-to-pro` | dev | 零基础 | 24 | book | 571.2 | 待实证400-700 | 13611 | -99 | 1 | 已补样板 |
| 22 | 计算机视觉与具身智能（20 课） | `cv-embodied-ai-course` | ai | 进阶 | 20 | book | 528.2 | 待实证400-700 | 10062 | -502 | 0 | 已补样板 |
| 23 | 3D 建模与 XR 空间计算（20 课） | `spatial-3d-blender-xr` | client | 零基础 | 20 | book | 522.4 | 待实证400-700 | 9943 | -505 | 0 | 已补样板 |
| 24 | AI 与机器学习零基础启蒙（22 课） | `ai-ml-zero-foundation` | ai | 零基础 | 22 | book | 513.0 | 待实证400-700 | 10708 | -577 | 1 | 已补样板 |
| 25 | Webpack 5 工程化（24 课） | `webpack-build-course` | dev | 需先修 | 24 | book | 562.7 | 待实证400-700 | 13488 | -16 | 1 | 已补样板 |
| 26 | Git 零基础到精通（24 课） | `git-zero-to-pro` | dev | 零基础 | 24 | book | 558.0 | 待实证400-700 | 12958 | -435 | 1 | 已补样板 |
| 27 | 音视频 FFmpeg/WebRTC（24 课） | `av-ffmpeg-webrtc-course` | client | 进阶 | 24 | book | 535.1 | 待实证400-700 | 11980 | -863 | 1 | 已补样板 |
| 28 | n8n/Dify/Coze 工作流（22 课） | `n8n-dify-coze-workflow-course` | ai | 零基础 | 22 | book | 556.0 | 待实证400-700 | 12107 | -126 | 1 | 已补样板 |
| 29 | 经典机器学习 XGBoost（22 课） | `classic-ml-xgboost-course` | ai | 进阶 | 22 | book | 561.5 | 待实证400-700 | 11949 | -405 | 0 | 已补样板 |
| 30 | 强化学习与大模型对齐（20 课） | `rl-llm-alignment-course` | ai | 进阶 | 20 | book | 578.2 | 待实证400-700 | 11010 | -555 | 0 | 已补样板 |
| 31 | 车载投屏：Auto/CarPlay/HiCar（22 课） | `car-projection-dev-course` | client | 进阶 | 22 | book | 529.0 | 待实证400-700 | 11054 | -583 | 1 | 已补样板 |
| 32 | 正则与编译原理 AST（22 课） | `regex-compiler-ast-course` | dev | 需先修 | 22 | book | 603.4 | 待实证400-700 | 12671 | -604 | 1 | 已补样板 |
| 33 | 移动端 H5 与微信 H5（20 课） | `mobile-h5-course` | dev | 需先修 | 20 | book | 589.0 | 待实证400-700 | 11427 | -352 | 1 | 已补样板 |
| 34 | 图形渲染与 Shader（20 课） | `graphics-shader-webgl-course` | client | 需先修 | 20 | book | 594.0 | 待实证400-700 | 11434 | -445 | 1 | 已补样板 |
| 35 | 企业安全工程 SecOps（24 课） | `enterprise-secops-course` | dev | 进阶 | 24 | book | 571.7 | 待实证400-700 | 13075 | -645 | 1 | 已补样板 |
| 36 | Rust 系统开发（24 课） | `rust-systems-course` | dev | 需先修 | 24 | book | 562.9 | 待实证400-700 | 12705 | -805 | 1 | 已补样板 |
| 37 | PyTorch 与 AI 工程化（24 课） | `pytorch-ai-engineering-course` | ai | 进阶 | 24 | book | 592.7 | 待实证400-700 | 13914 | -311 | 1 | 已补样板 |
| 38 | Kotlin 零基础到精通（26 课） | `kotlin-zero-to-job` | dev | 零基础 | 26 | book | 562.5 | 待实证400-700 | 13664 | -960 | 1 | 已补样板 |
| 39 | 游戏客户端跨平台开发（22 课） | `game-client-platforms-course` | client | 进阶 | 22 | book | 579.0 | 待实证400-700 | 11559 | -1180 | 0 | 已补样板 |
| 40 | 剪映短视频剪辑（24 课） | `jianying-capcut-course` | biz | 零基础 | 24 | book | 302.0 | 偏薄300-400 | 7031 | -217 | 1 | 已补样板 |
| 41 | Adobe AE 动效包装（24 课） | `adobe-after-effects-course` | biz | 需先修 | 24 | book | 336.7 | 偏薄300-400 | 7928 | -153 | 1 | 已补样板 |
| 42 | Adobe PR 专业剪辑（26 课） | `adobe-premiere-pro-course` | biz | 零基础 | 26 | book | 322.5 | 偏薄300-400 | 8345 | -41 | 1 | 已补样板 |
| 43 | 字牌/跑胡子教程（22 课） | `zipai-paohuzi-zero-to-pro` | life | 零基础 | 22 | book | 343.4 | 偏薄300-400 | 7093 | -461 | 1 | 已补样板 |
| 44 | Adobe PS 零基础精通（26 课） | `adobe-photoshop-course` | biz | 零基础 | 26 | book | 314.7 | 偏薄300-400 | 8011 | -172 | 1 | 已补样板 |
| 45 | 扑克打牌教程（22 课） | `poker-cards-zero-to-pro` | life | 零基础 | 22 | book | 376.8 | 偏薄300-400 | 7989 | -300 | 1 | 已补样板 |
| 46 | 中国麻将教程（24 课） | `mahjong-zero-to-pro` | life | 零基础 | 24 | book | 389.2 | 偏薄300-400 | 8937 | -403 | 1 | 已补样板 |
| 47 | BTC/ETH/波场原理科普（18 课） | `btc-eth-tron-principles-course` | hw | 零基础 | 18 | book | 280.6 | 薄250-300 | 5434 | 384 | 1 | P3 |
| 48 | Adobe AI 矢量设计（24 课） | `adobe-illustrator-course` | biz | 零基础 | 24 | book | 362.4 | 偏薄300-400 | 8337 | -360 | 1 | 已补样板 |
| 49 | 职场表达、PPT 与写作（20 课） | `workplace-comm-ppt-course` | start | 零基础 | 20 | book | 299.4 | 薄250-300 | 5940 | -48 | 0 | P3 |
| 50 | 写作、选题与独立出海 IP（20 课） | `writing-ip-indie-global` | biz | 零基础 | 20 | book | 300.6 | 偏薄300-400 | 6041 | 29 | 0 | P3 |
| 51 | AutoCAD 与 SolidWorks（24 课） | `autocad-solidworks-course` | hw | 零基础 | 24 | book | 304.5 | 偏薄300-400 | 7300 | -8 | 1 | P3 |
| 52 | 项目管理与技术售前（22 课） | `pmp-agile-presales-course` | biz | 零基础 | 22 | book | 307.4 | 偏薄300-400 | 6935 | 172 | 0 | P3 |
| 53 | 个人财务、个税与防骗（20 课） | `personal-finance-tax-course` | finance | 零基础 | 20 | book | 309.9 | 偏薄300-400 | 6257 | 58 | 1 | P3 |
| 54 | 公司财务与创业财税（24 课） | `company-finance-accounting-course` | finance | 零基础 | 24 | book | 314.9 | 偏薄300-400 | 7492 | -65 | 1 | P3 |
| 55 | 数理与逻辑基础（24 课） | `cs-math-logic-foundation` | start | 零基础 | 24 | book | 320.8 | 偏薄300-400 | 7231 | -468 | 1 | P3 |
| 56 | 低压电子电路基础（24 课） | `electronics-circuits-foundation` | hw | 零基础 | 24 | book | 323.2 | 偏薄300-400 | 7116 | -641 | 1 | P3 |
| 57 | 量子计算去泡沫通识（20 课） | `quantum-computing-intro` | hw | 进阶 | 20 | book | 324.4 | 偏薄300-400 | 6351 | -136 | 0 | P3 |
| 58 | 谈判、非暴力沟通与识局（20 课） | `negotiation-nvc-comm` | start | 零基础 | 20 | book | 330.9 | 偏薄300-400 | 6669 | 51 | 0 | P3 |
| 59 | 汽车电子与智驾基础（22 课） | `automotive-electronics-adas` | hw | 进阶 | 22 | book | 331.8 | 偏薄300-400 | 7058 | -241 | 0 | P3 |
| 60 | 学习法与个人知识管理（20 课） | `learning-pkm-course` | start | 零基础 | 20 | book | 343.6 | 偏薄300-400 | 6799 | -72 | 0 | P3 |
| 61 | 合同、知识产权与合规（22 课） | `business-law-ip-compliance` | finance | 零基础 | 22 | book | 346.3 | 偏薄300-400 | 7444 | -175 | 0 | P3 |
| 62 | 跑得快教程（20 课） | `paodekuai-zero-to-pro` | life | 零基础 | 20 | book | 349.9 | 偏薄300-400 | 6652 | -345 | 1 | P3 |
| 63 | 网络安全与防骗常识（20 课） | `cybersecurity-privacy-course` | start | 零基础 | 20 | book | 355.4 | 偏薄300-400 | 6935 | -173 | 0 | P3 |
| 64 | 摄影曝光调色与剪辑（22 课） | `photo-video-editing-course` | biz | 零基础 | 22 | book | 363.6 | 偏薄300-400 | 7441 | -558 | 1 | P3 |
| 65 | AI 直播与数字人（22 课） | `ai-livestreaming-course` | biz | 需先修 | 22 | book | 368.0 | 偏薄300-400 | 8376 | 280 | 1 | P3 |
| 66 | 半导体芯片开发与开发板（24 课） | `semiconductor-chip-dev-course` | hw | 进阶 | 24 | book | 374.2 | 偏薄300-400 | 8371 | -611 | 1 | P3 |
| 67 | AI 生成视频实战（22 课） | `ai-video-generation-course` | biz | 零基础 | 22 | book | 375.0 | 偏薄300-400 | 7544 | -705 | 0 | P3 |
| 68 | 供应链与精益质量（20 课） | `supply-chain-lean-qa` | biz | 零基础 | 20 | book | 381.6 | 偏薄300-400 | 7734 | 103 | 0 | P3 |
| 69 | 资产配置与金融工具科普（24 课） | `asset-allocation-investing-basics` | finance | 零基础 | 24 | book | 388.7 | 偏薄300-400 | 9022 | -306 | 1 | P3 |
| 70 | 电脑与数字素养先导课（20 课） | `computer-basics-first-mile` | start | 零基础 | 20 | book | 396.8 | 偏薄300-400 | 7316 | -619 | 1 | P3 |
| 71 | 金融通识与宏观经济（24 课） | `finance-macro-economics-course` | finance | 零基础 | 24 | book | 398.2 | 偏薄300-400 | 9321 | -236 | 1 | P3 |
| 72 | 直播实操与 OBS 推流（22 课） | `livestreaming-zero-to-pro` | biz | 零基础 | 22 | book | 398.5 | 偏薄300-400 | 8118 | -648 | 1 | P3 |
| 73 | HTML5 与 CSS3 排版（26 课） | `html-css-js-foundation` | dev | 零基础 | 26 | book | 400.4 | 待实证400-700 | 9418 | -992 | 1 | 保持抽检 |
| 74 | Vue 3 工程化实战（24 课） | `typescript-vue3-course` | dev | 需先修 | 24 | book | 404.1 | 待实证400-700 | 8658 | -1041 | 0 | 保持抽检 |
| 75 | UI / UX 与视觉设计（24 课） | `ui-ux-design-course` | biz | 零基础 | 24 | book | 405.8 | 待实证400-700 | 8928 | -812 | 1 | 保持抽检 |
| 76 | 个人穿搭与胶囊衣橱（22 课） | `wardrobe-style-course` | life | 零基础 | 22 | book | 408.8 | 待实证400-700 | 8923 | -70 | 1 | 保持抽检 |
| 77 | 设计模式、重构与 DDD（22 课） | `design-patterns-ddd-course` | dev | 进阶 | 22 | book | 410.8 | 待实证400-700 | 8960 | -78 | 0 | 保持抽检 |
| 78 | 互联网产品经理（24 课） | `product-manager-course` | biz | 零基础 | 24 | book | 416.0 | 待实证400-700 | 9174 | -810 | 1 | 保持抽检 |
| 79 | GPU/CUDA 与 AI Infra（20 课） | `gpu-cuda-triton-infra` | ai | 进阶 | 20 | book | 416.4 | 待实证400-700 | 8099 | -228 | 0 | 保持抽检 |
| 80 | 数据工程与数仓（22 课） | `data-engineering-warehouse` | ai | 进阶 | 22 | book | 744.2 | 较厚700-1200 | 15741 | -632 | 0 | 保持抽检 |
| 81 | 生物信息/医疗AI与双碳（20 课） | `bioinfo-health-ai-carbon` | hw | 零基础 | 20 | book | 421.4 | 待实证400-700 | 8513 | 85 | 0 | 保持抽检 |
| 82 | 工业 PLC 与新能源全景（22 课） | `industrial-plc-newenergy` | hw | 需先修 | 22 | book | 422.7 | 待实证400-700 | 9170 | -130 | 0 | 保持抽检 |
| 83 | 区块链与 Web3（22 课） | `blockchain-web3-course` | hw | 进阶 | 22 | book | 422.8 | 待实证400-700 | 8487 | -815 | 0 | 保持抽检 |
| 84 | 语音 AI（ASR/TTS 对话 · 20 课） | `speech-ai-asr-tts-course` | ai | 进阶 | 20 | book | 425.1 | 待实证400-700 | 8460 | -41 | 0 | 保持抽检 |
| 85 | K8s 与 SRE 可观测性（24 课） | `kubernetes-sre-course` | dev | 进阶 | 24 | book | 427.9 | 待实证400-700 | 10457 | 188 | 1 | 保持抽检 |
| 86 | 实用英语：26 字母到三场景（30 课） | `practical-english-course` | start | 零基础 | 30 | book | 430.1 | 待实证400-700 | 11630 | -1272 | 2 | 保持抽检 |
| 87 | 物联网 IoT 全链路（22 课） | `iot-internet-of-things-course` | hw | 进阶 | 22 | book | 431.3 | 待实证400-700 | 8421 | -1068 | 0 | 保持抽检 |
| 88 | 无人机与开源飞控（22 课） | `drone-uav-course` | hw | 需先修 | 22 | book | 433.7 | 待实证400-700 | 8607 | -935 | 0 | 保持抽检 |
| 89 | 编程零基础启蒙（22 课） | `programming-zero-primer` | start | 零基础 | 22 | book | 435.4 | 待实证400-700 | 8682 | -896 | 1 | 保持抽检 |
| 90 | Go 语言后端（24 课 · 三端） | `go-backend-course` | dev | 需先修 | 24 | book | 437.3 | 待实证400-700 | 9276 | -1219 | 0 | 保持抽检 |
| 91 | 命令行与环境基础（24 课） | `cli-terminal-shell-foundation` | start | 零基础 | 24 | book | 441.0 | 待实证400-700 | 9875 | -709 | 1 | 保持抽检 |
| 92 | 电商全链路与跨境运营（24 课） | `ecommerce-zero-to-pro` | biz | 零基础 | 24 | book | 443.3 | 待实证400-700 | 9260 | -1380 | 1 | 保持抽检 |
| 93 | 服务端零基础导论（23 课） | `backend-zero-to-first-api` | dev | 零基础 | 23 | book | 449.0 | 待实证400-700 | 9056 | -1270 | 1 | 保持抽检 |
| 94 | 求职通关与面试实战（20 课） | `career-interview-ai-portfolio` | dev | 需先修 | 20 | book | 451.3 | 待实证400-700 | 8514 | -512 | 1 | 保持抽检 |
| 95 | 微信小程序与云开发（22 课） | `wechat-miniprogram-cloud` | dev | 需先修 | 22 | book | 451.5 | 待实证400-700 | 8756 | -1177 | 0 | 保持抽检 |
| 96 | 核心肌群、腹肌与减脂（22 课） | `abs-core-fatloss-course` | life | 零基础 | 22 | book | 451.7 | 待实证400-700 | 9567 | -371 | 1 | 保持抽检 |
| 97 | MQ 与搜索全景速览（22 课） | `mq-search-distributed` | dev | 进阶 | 22 | book | 455.3 | 待实证400-700 | 9817 | -199 | 0 | 保持抽检 |
| 98 | WebAssembly 与边缘计算（20 课） | `wasm-edge-computing-course` | dev | 进阶 | 20 | book | 456.7 | 待实证400-700 | 9186 | 52 | 0 | 保持抽检 |
| 99 | 机器人与 ROS 2（22 课） | `robotics-ros2-course` | hw | 进阶 | 22 | book | 460.0 | 待实证400-700 | 9231 | -888 | 0 | 保持抽检 |
| 100 | Git 版本控制实战（22 课） | `git-maven-gradle-course` | dev | 需先修 | 22 | book | 462.4 | 待实证400-700 | 9175 | -997 | 0 | 保持抽检 |
| 101 | 软件测试与自动化压测（22 课） | `software-testing-automation-course` | dev | 需先修 | 22 | book | 463.5 | 待实证400-700 | 9310 | -888 | 0 | 保持抽检 |
| 102 | React 19 + Next.js + ECharts（24 课） | `react-nextjs-echarts-course` | dev | 需先修 | 24 | book | 472.6 | 待实证400-700 | 10284 | -1058 | 0 | 保持抽检 |
| 103 | Qt 6 跨平台桌面 GUI（24 课） | `qt-cpp-gui-course` | dev | 进阶 | 24 | book | 481.5 | 待实证400-700 | 10513 | -1042 | 0 | 保持抽检 |
| 104 | JNI 与 Android NDK（24 课） | `jni-ndk-course` | client | 进阶 | 24 | book | 483.6 | 待实证400-700 | 11226 | -381 | 1 | 保持抽检 |
| 105 | 体态优化与社交仪态（22 课） | `posture-presence-course` | life | 零基础 | 22 | book | 501.0 | 待实证400-700 | 10323 | -699 | 0 | 保持抽检 |
| 106 | Python 安全分析自动化（24 课） | `python-sec-automation-course` | dev | 需先修 | 24 | book | 507.9 | 待实证400-700 | 12632 | 442 | 1 | 保持抽检 |
| 107 | 审计零基础到精通（24 课） | `audit-zero-to-pro` | finance | 零基础 | 24 | book | 511.7 | 待实证400-700 | 11010 | -1270 | 0 | 保持抽检 |
| 108 | 网络 / OS / 系统设计（24 课） | `network-os-sysdesign-course` | dev | 进阶 | 24 | book | 513.4 | 待实证400-700 | 11459 | -863 | 1 | 保持抽检 |
| 109 | GitHub 开源效率工具（20 课） | `github-tools-mastery` | dev | 需先修 | 20 | book | 514.4 | 待实证400-700 | 9414 | -874 | 0 | 保持抽检 |
| 110 | JavaWeb（Tomcat / Servlet · 22 课） | `java-web-servlet-course` | dev | 需先修 | 22 | book | 519.2 | 待实证400-700 | 10187 | -1236 | 0 | 保持抽检 |
| 111 | Spring Cloud Alibaba 微服务（24 课） | `spring-cloud-alibaba-course` | dev | 进阶 | 24 | book | 757.2 | 较厚700-1200 | 16732 | -1442 | 0 | 保持抽检 |
| 112 | Windows 桌面逆向实战实验课（24 课） | `desktop-reverse-engineering-lab` | dev | 需先修 | 24 | book | 535.7 | 待实证400-700 | 12975 | 118 | 0 | 保持抽检 |
| 113 | 数据分析 Excel/SQL/BI（22 课） | `data-analysis-excel-bi` | ai | 零基础 | 22 | book | 541.4 | 待实证400-700 | 11138 | -772 | 0 | 保持抽检 |
| 114 | Python 零基础到就业（26 课 · 三端） | `python-zero-to-job` | dev | 零基础 | 26 | book | 542.3 | 待实证400-700 | 12845 | -1256 | 1 | 保持抽检 |
| 115 | C# 与 .NET（24 课 · 三端） | `csharp-dotnet-course` | dev | 需先修 | 24 | book | 549.6 | 待实证400-700 | 11943 | -1248 | 1 | 保持抽检 |
| 116 | 本地 LLM 部署与 vLLM（24 课） | `local-llm-vllm-sglang-course` | ai | 进阶 | 24 | book | 551.9 | 待实证400-700 | 12812 | -434 | 1 | 保持抽检 |
| 117 | MCP/A2A 与 Agent 测评（24 课） | `mcp-a2a-agent-evals-course` | ai | 需先修 | 24 | book | 565.8 | 待实证400-700 | 13137 | -442 | 1 | 保持抽检 |
| 118 | 数据结构与算法思维（24 课） | `dsa-algorithms-course` | dev | 进阶 | 24 | book | 568.5 | 待实证400-700 | 12313 | -1332 | 1 | 保持抽检 |
| 119 | Wireshark 抓包与流量取证（24 课） | `wireshark-network-forensics-course` | dev | 零基础 | 24 | book | 568.9 | 待实证400-700 | 13674 | 20 | 1 | 保持抽检 |
| 120 | Vibe Coding 实战（22 课） | `vibe-coding-course` | ai | 零基础 | 22 | book | 573.8 | 待实证400-700 | 11763 | -861 | 1 | 保持抽检 |
| 121 | 实用密码学与编码识别（24 课） | `applied-cryptography-encoding-course` | dev | 零基础 | 24 | book | 581.5 | 待实证400-700 | 13890 | -66 | 1 | 保持抽检 |
| 122 | Web 安全与 OWASP 防护（22 课） | `web-security-owasp-lab-course` | dev | 需先修 | 22 | book | 602.7 | 待实证400-700 | 12993 | -266 | 1 | 保持抽检 |
| 123 | API 架构：REST/gRPC/GraphQL（22 课） | `api-grpc-graphql-course` | dev | 需先修 | 22 | book | 619.1 | 待实证400-700 | 13106 | -514 | 1 | 保持抽检 |
| 124 | 鸿蒙 ArkTS 开发（24 课） | `harmonyos-flutter-course` | client | 需先修 | 24 | book | 632.2 | 待实证400-700 | 14370 | -803 | 1 | 保持抽检 |
| 125 | 现代多形态分析与 REA 工作流（24 课） | `modern-re-ecosystem-rea-course` | dev | 进阶 | 24 | book | 813.8 | 较厚700-1200 | 19185 | -345 | 1 | 保持抽检 |
| 126 | 电脑端软件分析与恶意取证（24 课） | `desktop-binary-analysis-defense-course` | dev | 需先修 | 24 | book | 637.1 | 待实证400-700 | 15148 | -143 | 1 | 保持抽检 |
| 127 | Windows 底层与应急取证（24 课） | `windows-internals-dfir-course` | dev | 零基础 | 24 | book | 638.0 | 待实证400-700 | 15167 | -144 | 1 | 保持抽检 |
| 128 | Transformer 与 HF 框架（24 课） | `transformer-huggingface-course` | ai | 进阶 | 24 | book | 655.3 | 待实证400-700 | 15376 | -352 | 1 | 保持抽检 |
| 129 | 国内电商全平台实战（26 课） | `domestic-ecommerce-course` | biz | 零基础 | 26 | book | 661.9 | 待实证400-700 | 15209 | -2001 | 1 | 保持抽检 |
| 130 | React 19 核心（26 课） | `react-core-course` | dev | 需先修 | 26 | book | 681.4 | 待实证400-700 | 17339 | -377 | 1 | 保持抽检 |
| 131 | Android App 逆向实战实验课（24 课） | `android-reverse-engineering-lab` | dev | 需先修 | 24 | book | 689.0 | 待实证400-700 | 16783 | 246 | 0 | 保持抽检 |
| 132 | 移动 App 分析与安全加固（26 课） | `mobile-app-analysis-hardening-course` | dev | 进阶 | 26 | book | 698.1 | 待实证400-700 | 17975 | -175 | 1 | 保持抽检 |
| 133 | 达芬奇与 LR 专业调色（24 课） | `davinci-lightroom-color-course` | biz | 零基础 | 24 | book | 699.3 | 待实证400-700 | 15479 | -1305 | 1 | 保持抽检 |
| 134 | 逆向工程与二进制零基础启蒙（22 课） | `reverse-engineering-zero-foundation` | dev | 零基础 | 22 | book | 700.0 | 较厚700-1200 | 14888 | -513 | 1 | 保持抽检 |
| 135 | 跨境电商出海实战（26 课） | `cross-border-ecommerce-course` | biz | 零基础 | 26 | book | 712.3 | 较厚700-1200 | 16942 | -1577 | 1 | 保持抽检 |
| 136 | ES / OpenSearch 深入（24 课） | `elasticsearch-opensearch-course` | dev | 需先修 | 24 | book | 781.4 | 较厚700-1200 | 18506 | -248 | 1 | 保持抽检 |
| 137 | Kafka 深度实战（24 课） | `kafka-deep-dive-course` | dev | 进阶 | 24 | book | 823.8 | 较厚700-1200 | 19677 | -95 | 1 | 保持抽检 |
| 138 | SQLite 与本地优先（22 课） | `sqlite-local-first-course` | dev | 零基础 | 22 | book | 831.4 | 较厚700-1200 | 18245 | -45 | 1 | 保持抽检 |
| 139 | CI/CD 与 Ansible（24 课） | `cicd-github-actions-ansible-course` | dev | 需先修 | 24 | book | 847.1 | 较厚700-1200 | 20066 | -264 | 1 | 保持抽检 |
| 140 | JavaScript 核心编程（24 课） | `javascript-core-course` | dev | 需先修 | 24 | book | 853.0 | 较厚700-1200 | 19711 | -761 | 0 | 保持抽检 |
| 141 | TypeScript 核心语言（22 课） | `typescript-language-course` | dev | 需先修 | 22 | book | 885.3 | 较厚700-1200 | 18522 | -955 | 0 | 保持抽检 |
| 142 | MyBatis / MyBatis-Plus（22 课） | `mybatis-plus-orm-course` | dev | 需先修 | 22 | book | 890.7 | 较厚700-1200 | 18831 | -765 | 0 | 保持抽检 |
| 143 | Flutter 与 Dart 3（22 课） | `flutter-dart-course` | client | 需先修 | 22 | book | 979.4 | 较厚700-1200 | 20717 | -830 | 0 | 保持抽检 |
| 144 | Android 自定义 View（26 课） | `android-custom-view-course` | client | 进阶 | 26 | book | 982.7 | 较厚700-1200 | 24614 | -935 | 1 | 保持抽检 |
| 145 | iOS 自定义 View（26 课） | `ios-custom-view-course` | client | 进阶 | 26 | book | 998.5 | 较厚700-1200 | 25483 | -478 | 1 | 保持抽检 |
| 146 | Java SE 核心语言（24 课） | `java-core-se-course` | dev | 零基础 | 24 | book | 1021.5 | 较厚700-1200 | 23767 | -749 | 0 | 保持抽检 |
| 147 | Android 应用开发实战（24 课） | `android-app-zero-to-pro` | client | 需先修 | 24 | book | 1043.5 | 较厚700-1200 | 24501 | -542 | 1 | 保持抽检 |
| 148 | Maven 与 Gradle 构建（20 课） | `maven-gradle-build-course` | dev | 需先修 | 20 | book | 1261.6 | 厚1200-2000 | 24279 | -953 | 0 | 保持抽检 |
| 149 | AI Agent 开发（72 课） | `ai-agent-course` | ai | 进阶 | 72 | flat | 3386.6 | 不适用（平铺稿） |  |  | 0 | 平铺稿·不筛字数 |
| 150 | AI Agent 工具使用实战（36 课） | `ai-agent-usage-guide` | ai | 零基础 | 36 | flat | 1292.2 | 不适用（平铺稿） |  |  | 2 | 平铺稿·不筛字数 |
| 151 | Android 与 Framework（90 课） | `android-framework-course` | client | 进阶 | 90 | flat | 2246.4 | 不适用（平铺稿） |  |  | 0 | 平铺稿·不筛字数 |
| 152 | Apple / iOS 开发（66 课） | `apple-dev-course` | client | 需先修 | 66 | flat | 1633.7 | 不适用（平铺稿） |  |  | 0 | 平铺稿·不筛字数 |
| 153 | C 语言零基础到就业（113 课） | `c-zero-to-job` | dev | 需先修 | 113 | flat | 759.0 | 不适用（平铺稿） |  |  | 0 | 平铺稿·不筛字数 |
| 154 | Cocos Creator 3.8（38 课） | `cocos-creator-38` | client | 需先修 | 38 | flat | 5193.6 | 不适用（平铺稿） |  |  | 0 | 平铺稿·不筛字数 |
| 155 | C++ 入门到求职（108 课） | `cpp-zero-to-job` | dev | 需先修 | 108 | flat | 1372.1 | 不适用（平铺稿） |  |  | 0 | 平铺稿·不筛字数 |
| 156 | 零基础舞蹈与团课教学（38 课） | `dance-zero-to-instructor` | life | 零基础 | 38 | flat | 1908.8 | 不适用（平铺稿） |  |  | 2 | 平铺稿·不筛字数 |
| 157 | Docker 与云原生（85 课） | `docker-devops-course` | dev | 进阶 | 85 | flat | 2465.1 | 不适用（平铺稿） |  |  | 0 | 平铺稿·不筛字数 |
| 158 | 嵌入式开发全套（100 课） | `embedded-course` | hw | 进阶 | 100 | flat | 1600.7 | 不适用（平铺稿） |  |  | 0 | 平铺稿·不筛字数 |
| 159 | 健身与力量训练（44 课） | `fitness-zero-to-coach` | life | 零基础 | 44 | flat | 2074.2 | 不适用（平铺稿） |  |  | 2 | 平铺稿·不筛字数 |
| 160 | 吉他弹唱、指弹与教学（42 课） | `guitar-zero-to-pro` | life | 零基础 | 42 | flat | 1684.8 | 不适用（平铺稿） |  |  | 2 | 平铺稿·不筛字数 |
| 161 | Java/MyBatis 老合集（100 课） | `java-mybatis-handbook` | dev | 需先修 | 100 | flat | 1210.3 | 不适用（平铺稿） |  |  | 0 | 平铺稿·不筛字数 |
| 162 | 跳绳到花样与教练（36 课） | `jump-rope-zero-to-pro` | life | 零基础 | 36 | flat | 2032.5 | 不适用（平铺稿） |  |  | 2 | 平铺稿·不筛字数 |
| 163 | Linux 与 Ubuntu（68 课） | `linux-ubuntu-course` | dev | 需先修 | 68 | flat | 1452.0 | 不适用（平铺稿） |  |  | 0 | 平铺稿·不筛字数 |
| 164 | 通用乐理·节奏与录混（38 课） | `music-theory-rhythm-audio` | life | 零基础 | 38 | flat | 2129.8 | 不适用（平铺稿） |  |  | 2 | 平铺稿·不筛字数 |
| 165 | MySQL 8.4/9.7 LTS（42 课） | `mysql-zero-to-job` | dev | 需先修 | 42 | flat | 1738.9 | 不适用（平铺稿） |  |  | 0 | 平铺稿·不筛字数 |
| 166 | Nginx 与运维（48 课） | `nginx-zero-to-job` | dev | 进阶 | 48 | flat | 1841.5 | 不适用（平铺稿） |  |  | 0 | 平铺稿·不筛字数 |
| 167 | Node.js 全栈就业（74 课） | `nodejs-fullstack-handbook` | dev | 需先修 | 74 | flat | 1565.9 | 不适用（平铺稿） |  |  | 0 | 平铺稿·不筛字数 |
| 168 | 钢琴即兴伴奏与教学（42 课） | `piano-zero-to-pro` | life | 零基础 | 42 | flat | 1672.0 | 不适用（平铺稿） |  |  | 2 | 平铺稿·不筛字数 |
| 169 | PostgreSQL 实战（70 课） | `postgresql-course` | dev | 需先修 | 70 | flat | 1572.2 | 不适用（平铺稿） |  |  | 0 | 平铺稿·不筛字数 |
| 170 | Redis 与后端（68 课） | `redis-zero-to-job` | dev | 进阶 | 68 | flat | 2304.8 | 不适用（平铺稿） |  |  | 0 | 平铺稿·不筛字数 |
| 171 | 跑步到马拉松与教练（40 课） | `running-zero-to-pro` | life | 零基础 | 40 | flat | 2191.6 | 不适用（平铺稿） |  |  | 2 | 平铺稿·不筛字数 |
| 172 | 运动科学·防伤与营养（36 课） | `sports-science-rehab` | life | 零基础 | 36 | flat | 2197.2 | 不适用（平铺稿） |  |  | 2 | 平铺稿·不筛字数 |
| 173 | Spring Boot 实战（49 课） | `springboot-zero-to-job` | dev | 进阶 | 49 | flat | 1667.8 | 不适用（平铺稿） |  |  | 0 | 平铺稿·不筛字数 |
| 174 | Unity 3D 游戏开发（52 课） | `unity-3d-course` | client | 需先修 | 52 | flat | 1459.1 | 不适用（平铺稿） |  |  | 0 | 平铺稿·不筛字数 |
| 175 | 声乐与流行演唱（40 课） | `vocal-singing-zero-to-pro` | life | 零基础 | 40 | flat | 1703.8 | 不适用（平铺稿） |  |  | 2 | 平铺稿·不筛字数 |


## 5. 已做的修改（Phase 66–69，简记）

- **Phase66**：修 5 个硬伤：TS `isTodo` 只验 id→补 title+有限数；Python 附录C 补 `test_notes.py`(3/3 OK)；数据工程第14课 5→6 维度；C HTTP server `gen` 代际号；reverse labs lessons 26→24（5,009→5,005）。
- **Phase67**：加花生壳（`backend-zero-to-first-api` 第23课）、扩写 Apifox（`software-testing-automation-course` 第8课）→ 5,006。
- **Phase68**：立标准、CSV；4 门最薄核心课各加 附录D：cloud-arch / backend-perf / distributed / high-concurrency（见§7）。
- **Phase69**：新增第 175 门 `audit-zero-to-pro`（24 课+2 附录）与 `audit-career-path` 路线 → 175 门 / 5,030 课 / 48.87 MB / 304 HTML。

---

## 6. 待补充（全部来自 priority 列，不另起口径）

**P0（0 门）**：全站 P0 已清零。**P1（0 门）**：全站 P1 已清零（最后 2 门 P1 已补附录样板）。**已补样板（42 门）**：Phase68 4 门 + Batch3 4 门 + Batch4 4 门 + Batch5 4 门 + Batch7 4 门 + Batch8 4 门 + Batch9 5 门 + Batch10 5 门 + Batch11 5 门 + Batch12 3 门（zipai-paohuzi-zero-to-pro、poker-cards-zero-to-pro、mahjong-zero-to-pro）（**已补 Template ④ 生活娱乐附录，待复核**；不是达标）。

**P2（0 门）**：全站 P2 已清零（最后 5 门 P2 已补附录样板）。

**安全关键优先复核（5 门）**：`electrician-strong-current-course`、`cnc-machining-cad-cam-course`、`mold-injection-stamping-course`、`hardware-fasteners-metal-course`、`first-aid-cpr-sleep-health`（**已补附录 C 安全复核，待线下/专业复审**）。**源-产物漂移·先复核（0 门）**：本轮已全部回填清零。**已补样板（42）**：见§7（Phase68 4 门 + Batch3 4 门 + Batch4 4 门 + Batch5 4 门 + Batch7 4 门 + Batch8 4 门 + Batch9 5 门 + Batch10 5 门 + Batch11 5 门 + Batch12 3 门，均不是达标）。**P3（25 门）**与**保持抽检（76 门）**、**平铺稿（27）**见§4全表。

**非字数旧账（Batch6 已补）：** 3 门 `data-engineering-warehouse`、`spring-cloud-alibaba-course`、`modern-re-ecosystem-rea-course` 原为「承诺>成品」旧账，本轮已各补可实跑附录：`data-engineering-warehouse` 现 **744.2 字/课（16,373 字）**——**已补可实跑附录样板：21 行脏数据 ODS→DWD→DWS→ADS（SQLite）+ 幂等重跑 + 3 条 DQ；待真实集群/样本复评**（原旧值 384 作废）；`spring-cloud-alibaba-course` **757.2 字/课（18,174 字）** 已补限流/熔断/Outbox 附录 D（待真实 Nacos/Sentinel/Seata 集群复评）；`modern-re-ecosystem-rea-course` **813.8 字/课（19,530 字）** 已补魔数/熵/Zip-Slip/证据报告附录 C（待真实样本复评）。**已补可实跑附录样板，待真实集群/样本复评；全站 175 门仍要逐门核「可运行证据+测试+验收」，不能拿字数当评级。**

---

## 7. 对 42 门「已补样板」课的复评（按证据层级，不看 400 字线）

4 门（`cloud-arch-iac-finops-course` / `backend-perf-troubleshooting-course` / `distributed-systems-consensus-course` / `high-concurrency-net-io-course`）只标 `已补样板`，**不是达标**。其附录 D 的 Python 标准库小脚本是**入门级概念模拟**：`sla_budget.py` 只是算数、`cProfile` 只是单函数、`SQLite` 只是内存表索引、`selectors` 只是 echo；**没有接触真实云 IaC/terraform 部署、真实 Raft 网络分区/故障注入、eBPF/GC 线上排障、epoll/Netty 真实压测**。

**Batch3 的 4 门**（`backend-business-patterns-course` / `nosql-storage-sharding-course` / `css-modern-layout-course` / `harmonyos-arkts-course`）新补的附录 C 是**本机 Python 3 标准库可实跑**的阶梯实验（backend 4 个 / nosql 4 个 / css HTML 单文件页 / HarmonyOS 静态示例 + Node 状态演示）——只能算 **`已补附录实验样板（概念/本地验证），待真实依赖复评`**。没有真实支付网关、MongoDB 分片集群、DevEco Studio 编译/鸿蒙真机；CSS 页未开浏览器。其 priority 从 `P0` 统一移入 `已补样板` 桶（共 8 门），是否正式从 P0 移出由 PM 验收确认。

**Batch4 的 4 门**（`opengl-es-graphics-course` / `ai-video-consistency-course` / `comfyui-workflow-mastery` / `diffusion-image-ai-course`）：新增附录 C 的 Python 标准库数值/逻辑实验（MVP 矩阵、VRAM 粗算、linear/cosine 噪声日程、latent 48×）本机实跑；GLSL 未 glCompileShader 实编、AI 视频无 GPU 未出片、ComfyUI 未启动推理、diffusion 未跑 GPU —— 只能标 **`已补附录实验样板（概念/模板验证），待真实 GPU/真机复评`**。其 priority 从 P0/P1 移入 `已补样板`（共 12 门）；不写已达达标/精通。

**Batch5 的 4 门**（`oracle-database-course` / `bluetooth-wifi-wireless-course` / `auth-security-iam-course` / `sql-zero-to-pro`）：新增附录 D/C 的 Python 标准库实验本机实跑（Oracle/SQLite 对照、BLE MTU 分包、PKCE/JWT/IDOR、SQLite 业务迷你库）；**未在真实 Oracle 实例/Android 真机/BLE 芯片上执行**，SQLite 输出≠Oracle。只能标 **`已补附录实验样板（概念/本地验证），待真实依赖复评`**。其 priority 从 P1/P2 移入 `已补样板`（共 16 门）。

**Batch7 的 4 门**（`ai-ml-zero-foundation` / `cv-embodied-ai-course` / `classic-ml-xgboost-course` / `n8n-dify-coze-workflow-course`）：新增附录 C 的 Python 标准库手算/模拟实验本机实跑（梯度下降/混淆矩阵、IoU/NMS/卷积/针孔、Gini/泄漏/时序、Prompt 注入/退避/JSON 校验）；**未在本机安装 scikit-learn / XGBoost / PyTorch / OpenCV / ROS 2，n8n/Dify/Coze 未启动，无 GPU/真机**。只能标 **`已补附录实验样板（概念/标准库验证），待真实库/GPU/服务复评`**；其 priority 从 P2 移入 `已补样板`（共 20 门）。

**Batch8 的 4 门**（`rl-llm-alignment-course` / `pytorch-ai-engineering-course` / `git-zero-to-pro` / `webpack-build-course`）：新增附录 D/C 的 Python 标准库与 Node stdlib 实验本机实跑（DPO 数值/奖励黑客/JSONL、VRAM 估算/广播/zero_grad、真实 git 临时仓库、微型 bundler）；**未安装 PyTorch/GPU、无 npm/webpack 实测、git 只在已删临时仓库执行**。只能标 **`已补附录实验样板（概念/本地验证），待真实依赖复评`**；其 priority 从 P2 移入 `已补样板`（共 24 门）。

**Batch9 的 5 门**（`kotlin-zero-to-job` / `rust-systems-course` / `regex-compiler-ast-course` / `mobile-h5-course` / `enterprise-secops-course`）：新增附录 C/D 的 Python/Node 标准库手算+模拟实验本机实跑（Kotlin 空安全、Rust 所有权、ReDoS/Lexer/Parser、H5 viewport、SecOps 脱敏/门禁）；**本机无 kotlinc/rustc 未编译，无浏览器/真机，无真实 SIEM—以官方文档为准**。只能标 **`已补附录实验样板（概念/本地验证），待真实依赖复评`**；其 priority 从 P2 移入 `已补样板`（共 29 门）。

**Batch10 的 5 门**（`spatial-3d-blender-xr` / `av-ffmpeg-webrtc-course` / `car-projection-dev-course` / `graphics-shader-webgl-course` / `game-client-platforms-course`）：新增附录 C/D 的 Python 标准库数值/状态机实验本机实跑（XR 预算/坐标/帧率、码率/GOP/ICE/PTS、车机焦点状态机、Gamma/smoothstep、包体/帧预算）；**本机无 Blender、无 WebGL GPU/浏览器、无车机/真机，未启动 FFmpeg 实测**（本机有 ffmpeg 8.1 仅 `-version`），只能标 **`已补附录实验样板（概念/本地验证），待真实依赖复评`**；其 priority 从 P2 移入 `已补样板`（共 34 门）。

**Batch11 的 5 门**（`jianying-capcut-course` / `adobe-photoshop-course` / `adobe-illustrator-course` / `adobe-premiere-pro-course` / `adobe-after-effects-course`）：补 **Template ③ 创作工作流** 附录 C（商业交付工作流、导出自检、版权红线）；离线参数清单/图文流程，**未在 Adobe/剪映桌面软件实导**（仅 PR 的 Python 码率估算脚本本机实跑），**按 `已补 Template ③ 创作工作流附录，待桌面软件实操复核` 处理**。其 priority 从 P3 移入 `已补样板`（共 39 门）。

**Batch12 的 3 门**（`zipai-paohuzi-zero-to-pro` / `poker-cards-zero-to-pro` / `mahjong-zero-to-pro`）：补 **Template ④ 生活/娱乐** 附录 C（纯规则速查+牌局自测+概率直觉+零涉赌红线）；3 门 Python 概率/胡息/听牌小脚本本机实跑；**全站 `<250 字/课` 正式清零（0 门）**。其 priority 从 P3 移入 `已补样板`（共 42 门）。

复评口径：**证据层级**（是否真实依赖、是否实跑/压测/故障、能否复现、有无原始输出与复盘），不是「字数过 400」。在补齐前最高评定「`已补样板`（入门级概念模拟）」，不得写「达标/精通」。

---

## 8. 全站课程质量审计（摘要）

- 规模对得上：175 门 / 5,030 课 / 8 域×49 类 / 35 路线 / 304 HTML / verify PASS。
- 是否适合零基础：有真入口（`computer-basics-first-mile`→`cli-terminal-shell-foundation`→`programming-zero-primer`），不是 175 门都适合首学。
- 逐级：零基础→入门部分达标；入门→进阶 72/148 <400 字/课（book层）偏薄；进阶→深入少数有实；深入→精通 0 门可判「精通」。
- 藏着掖着：未发现付费墙/加微信领资料/藏核心的明确证据；主要是「承诺 > 交付」的落差。
- 就业：不能凭课程目录/打卡保证；只能给“就业闸门”：选一条主线 + 可演示作品 + 测试证据 + 能讲取舍 + 对照真实 JD。

---

## 9. CSV 字段说明与复算

| 列 | 含义 |
|---|---|
| slug,group,track,prereq_level,lessons | catalog 原值，未改 |
| md_layer | `chapters_book`（book.md 层，148 门）或 `flat_md`（平铺稿，27 门）|
| md_source,non_whitespace_chars,chars_per_lesson | 主 Markdown 的去空白字数；只对 book 层同尺比较 |
| text_band | 文本量带：极薄<250/薄250-300/偏薄300-400/待实证400-700/较厚700-1200/厚1200-2000/很厚≥2000；**不是 prereq 也不是评级** |
| html_visible_chars,md_html_gap,md_html_ratio,source_drift | 主 HTML 去 script/style/标签后的非空白字符；gap=html-md；ratio=html/md；YES≥1.2（已无）；1.1–1.2 原为 watch（css-modern-layout-course 已复核为 widget 所致，改 no） |
| widget_count | catalog.widgets 数组长度（全站合计 118）|
| note | 空：普通课；5 门 `安全关键优先复核` = `已补附录 C 安全复核，待线下/专业复审`（不是“已达标”）|
| priority | 唯一优先级：`已补样板`→`源-产物漂移·先复核`→`安全关键优先复核`→`P0`(技术核心<300)→`P1`(300–330)→`P2`(330–400)→`P3`(非核心<400)→`保持抽检`；平铺稿→`平铺稿·不筛字数` |

**复算命令：** `python scripts/build_catalog.py`；`python scripts/verify_hub.py` → 304 HTML / 175 门 / 5,030 课 / 48.87 MB / 175/175 / PASS。
**本版文件位置：** `docs/ZeroToJobHub-五级阶梯全量审计报告-合集-2026-12-27.md`、`docs/curriculum-ladder-audit.csv`。旧分篇在 `docs/_ladder_parts_archive/`（归档，非依据）。

*本报告是文本量筛查+审计汇总，不是逐门实跑认证或就业保证。*
