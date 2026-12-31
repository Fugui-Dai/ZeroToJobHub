# ZeroToJobHub 第十轮 · 158 门最小真实项目 + 2 套工程骨架终审报告

> 状态：`DONE`  
> 范围：`R10-T1 ~ R10-T10`，共 **158 门课程**、**2 套工程骨架**  
> 执行日期：2026-12-31  
> 检查点：`docs/deepseek_round10_state.json`（`10/10` 任务完成，`blocked=[]`）

## 1. 结论

R10 全部目标队列已清空：158 门课均在最后一节正课末新增唯一的 `#### 毕业最小交付（1 个能拿出手的作品）`，未新增空壳课节；两套零第三方依赖工程骨架已创建并完成 8 条跨课挂接。最终 `release_check --check-only` 与 `verify_hub.py` 均为 `PASS`，`courses/` 为 `104,364,307 bytes = 99.5296 MiB`，低于 `100.5 MiB` 限额。

第九轮已在 R10 前完成，报告为 `docs/DEEPSEEK_ROUND9_FINAL_REPORT_2026-12-31.md`。R10 完成后对 R9 的 171 门目标课、5,850 节重新扫描，五项指标仍全部低于 R9 门槛：

| R9 指标 | R10 后复扫值 | R9 门槛 | 结果 |
|---|---:|---:|---|
| `wall_lessons` | **0** | ≤15（目标 0） | PASS |
| `huge_paragraphs_280c` | **0** | ≤10（目标 0） | PASS |
| `long_paragraphs_180c` | **165** | ≤800 | PASS |
| `slow_open_lessons` | **0** | ≤250（目标 0） | PASS |
| `unsplit_long_lessons` | **73** | ≤240 | PASS |

证据：`r10_r9_target_reaudit2.json` 与 `r10_final_audit.json`。

## 2. R10-T1 ~ R10-T10 分任务结果

158 张卡全部唯一命中目标课程，无缺失、无多写；原始 Markdown 长度为 `185–350` 字符，可见长度为 `135–289` 字符。

| 任务 | 学科/目标 | 门数 | 原始长度范围 | 可见长度范围 |
|---|---|---:|---:|---:|
| R10-T1 | dev 后端/前端/数据库/安全 A | 22 | 283–350 | 211–268 |
| R10-T2 | dev 后端/架构/运维/语言 B | 22 | 265–342 | 225–285 |
| R10-T3 | client 移动/AOSP/游戏/音视频 | 16 | 286–349 | 209–267 |
| R10-T4 | ai 大模型/算法/数据 | 11 | 286–331 | 237–289 |
| R10-T5 | hw 硬件/芯片/FPGA/无线 | 6 | 321–340 | 241–263 |
| R10-T6 | finance 财报/税务/法律/经济 | 12 | 236–269 | 165–202 |
| R10-T7 | biz 商业/运营/设计/电商 | 11 | 248–302 | 166–209 |
| R10-T8 | start 学习/沟通/英语 | 16 | 210–318 | 142–246 |
| R10-T9 | life 生活/运动/艺术 A | 21 | 191–237 | 135–173 |
| R10-T10 | life 生活/运动/艺术 B + 工程挂接 | 21 | 185–264 | 140–211 |
| **合计** |  | **158** | **185–350** | **135–289** |

### 2.1 跨学科原创交付抽样

- **client｜`harmonyos-arkts-course`**：交付可离线恢复的设置与收藏页；轻设置进 Preferences、列表进 RDB，并要求真机 1000 条首屏 `<200ms`、权限拒绝不崩溃。
- **ai｜`prompt-context-engineering-course`**：使用 30 条合成评测集、固定种子与 Mock/本地模型；同时验收 Schema 通过率、事实命中、P95 延迟/Token 与 5 条注入样本拒绝率。
- **finance｜`insurance-protection-claims-course`**：以虚构 35 岁家庭支柱、年入 24 万、房贷 120 万做缺口测算；执行“医保→医疗→重疾→定寿→意外”顺序并核对健康告知、等待期、免赔额与免责声明。
- **start｜`learning-pkm-course`**：15 分钟内产出一张问题卡、三张原子卡与三个闭卷题；以 24 小时后重测得分和盲答录音验收，不把收藏/AI 代写冒充理解。
- **life｜`pilates-zero-to-pro`**：7 天渐进呼吸、骨盆与坐站任务；伤后/孕产先获许可，锐痛、麻木、头晕立即停练，第 7 天同条件复测。

### 2.2 原创度与反套话审计

- 158 张正文逐一与仓库实际章节核对，`actual_body_errors=[]`。
- `duplicate_bodies=0`；跨 ≥3 门的重复段落 `0`、重复句子 `0`。
- 旧套话黑名单命中为 `{}`；按学科分型检查 `requirement_failures=[]`。
- 为压缩超长段落，只重排卡片内的换行/段间空行；最终仍保留全部分型要素与量化验收。

## 3. 两套新增工程骨架

### 3.1 `projects/sql-ledger-analytics-starter/`

共 5 个文件、`20,514 bytes`：`README.md`、`ledger.py`、`schema.sql`、`reconcile_t1.sql`、`window_reports.sql`。仅使用 Python 标准库 `sqlite3`。

实际运行 `ledger.py --reset --demo --report all` 成功，验证：

1. 不平衡分录被 `[guard] rejected unbalanced journal` 拒绝；
2. T+1 对账实际输出 `matched`、`timing_exception`、`amount_mismatch`、`ledger_only`、`bank_only` 五类结果；
3. 窗口函数报表实际输出队列留存、月度环比、费用 Top-N；
4. 金额统一为整数分，SQL 为参数化写入。

### 3.2 `projects/mini-http-api-go-starter/`

共 4 个文件、`12,003 bytes`：`README.md`、`go.mod`、`main.go`、`middleware.go`。实现 `/healthz`、令牌桶限流、请求 ID JSON 日志、`http.TimeoutHandler` context 超时与优雅停机，仅导入 Go 标准库。

两套工程合计 `32,517 bytes < 40,960 bytes`；无测试文件、无硬编码密钥。

**未验证风险**：本机 `go` 与 `gofmt` 不在 `PATH`，因此 Go 工程未执行 `go build`/`gofmt`，仅完成源码结构与括号配对静态检查。交付报告不声称其已编译通过；需在安装 Go 工具链的环境补跑验证。

## 4. 跨课挂接与内容保活

8 条工程挂接全部可达，`links.errors=[]`：

- SQL 账本 → `sql-zero-to-pro`、`billing-ledger-reconciliation-fin-core`、`wechat-alipay-payment-course`、`backend-business-patterns-course`
- Go 骨架 → `go-backend-course`、`api-grpc-graphql-course`、`high-concurrency-net-io-course`、`distributed-systems-consensus-course`

内容保活前后对照：

| 资产 | 改前 | 改后 | 结果 |
|---|---:|---:|---|
| 围栏代码块 | 1,662 | 1,662 | 守恒 |
| 图片 | 0 | 0 | 守恒 |
| widgets | 113 | 113 | 守恒 |
| 安全令牌 | 7,706 | 7,837 | 未减少 |
| 表格行 | 19,639 | 19,672 | 未减少 |
| 链接 | 608 | 615 | 未减少 |

全站硬资产：内联图解 `329`、起源卡 `353`、`ztjh-deepdive open=72/72`、`.prereq-card=335`；`unified-theme.css?v=20`、`reader-chrome.js?v=13` 未降级；外部脚本 `0`、HTML 注释泄漏 `0`。335 门原生课的 `cards==toc==total` 结构检查错误为 `[]`；动态镜像/数据驱动页会令“全量 HTML 原始汇总”产生天然计数差，本报告不把该汇总冒充原生结构错误。

18 门只读镜像/数据驱动课共扫描 `398` 个文件，变化 `0`；未触碰 scratch 原目录。`data/course-origins.json` 未被编辑，收尾时 `inject_origins.py` 只读取该文件并向 HTML 回注既有起源卡。

## 5. Triple-Pass 自检

### Pass 1｜写入、重建与挂接

- `158/158` 目标课写入唯一毕业交付，未新增正课节号；最终 `capstone_headings=158`。
- 两套工程骨架与 8 条链接已落盘并核对可达。
- 重建过程中保留既有代码块、widgets、图解与起源卡。
- 结果：`PASS`。

### Pass 2｜原创、事实与安全

- `validation_errors={}`、`requirement_failures=[]`、`actual_body_errors=[]`。
- `repeated_paragraphs_ge3=0`、`repeated_sentences_ge3=0`、`duplicate_bodies=0`。
- 套话黑名单 `{}`，新增相对链接错误 `0`，可疑密钥命中 `0`。
- SQL 使用整数分与参数化写入；高风险场景保留低压、资质、停练、免责声明等边界。
- 结果：`PASS`；Go 编译项单列为未验证风险。

### Pass 3｜结构、资产与门户

- `inline_illus=329`、`origin_cards=353`、`deepdive_open=72`、`prereq_card=335`。
- 335 门原生课 `native_structure_errors=[]`；18 门保护课 `protected_files_changed=0`。
- `v20/v13`、外部脚本 `0`、注释泄漏 `0`、新增 >72 列宽 ASCII 框图 `0`。
- 全站 `courses/ = 104,364,307 bytes = 99.5296 MiB`，低于 `100.5 MiB`。
- `release_check --check-only`、`verify_hub.py` 均 `PASS`。
- 结果：`PASS`。

## 6. 最终收尾命令与原样输出

```text
[OK] inject_origins: updated=31 / 353, missing=0
```

```text
[OK] courses=353 (IT=216, hobby=137), lessons=11432, total_size=99.53MB, catalog.js=580.8KB, course-details.js=562.6KB, search-index.js=1594.0KB (17138 headings)
```

```text
[OK] Updated index.html cache-buster hashes: assets/styles.v4.css?v=3f6235d3, data/catalog.js?v=c50ea7cb, assets/app.js?v=3b24ced8
```

```text
[OK] CSS brace balance verified (4 files)
[OK] JS syntax verified (5 files)
[OK] release_check --check-only passed
```

```text
Verified HTML files scanned: 665
Courses: 353 (IT=216, hobby=137), Lessons=11432, Size=99.53MB
Unique done keys: 353 / 353
External scripts: 0, gstatic remnants: 0
Scratch source path absent on this Windows user (skipped); mirrored courses intact in courses/: 17/17
PASS: ZeroToJobHub static portal passed all checks!
```

## 7. 边界与执行声明

- 未打开浏览器或访问网页。
- 未新建或保留 `test_*.py`、`*.test.ts`、`*.spec.*` 测试文件。
- 未修改 18 门镜像/数据驱动课、tracks/order/roadmaps、运行资源或设计基线。
- 未编辑 `data/course-origins.json`；收尾脚本只将其作为单一真源回注 HTML。
- 未执行 `git add`、`git commit`、`git push`、`git reset --hard` 或其他仓库历史写操作。
- 现有工作区保留了前序轮次的未提交改动；本轮没有创建提交。
