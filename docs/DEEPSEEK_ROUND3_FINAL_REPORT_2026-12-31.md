# ZeroToJobHub 第三轮深度自治轮询最终验收报告

- 日期：2026-12-31
- 任务：`R3-T1 ~ R3-T10` 缺口定向补强
- 状态：`DONE`
- 结果：328 / 328 门完成，`blocked = []`

## 1. 总量与任务对照

本轮只按 `deepseek_round3_gap_hints.json` 标出的真实缺口手写增量，共修复 **922 个课程缺口项**；完成后全部为 0。

| 任务 | 完成课程 | 修复缺口项 | 写入增量 |
|---|---:|---:|---:|
| R3-T1 Web 前端与小程序 | 13 | 21 | 21,152 B |
| R3-T2 Java / 多语言后端 / Rust | 14 | 25 | 21,954 B |
| R3-T3 移动 / 桌面 / 游戏 | 10 | 26 | 23,334 B |
| R3-T4 架构 / 支付 / 数据库 / 中间件 | 20 | 57 | 43,718 B |
| R3-T5 AI Agent / 大模型 / ESP32 | 14 | 32 | 22,412 B |
| R3-T6 其余开发 / 运维 / 安全 / 测试 | 50 | 140 | 103,363 B |
| R3-T7 其余客户端 / 底层 / 车载 / 图形 / 音视频 | 24 | 65 | 49,692 B |
| R3-T8 其余 AI / 数据 / 硬件 / 物联网 / 强电 | 43 | 109 | 79,988 B |
| R3-T9 通识 / 职场 / 英语 / 商业 / 财法 | 79 | 286 | 144,281 B |
| R3-T10 生活 / 运动 / 音乐 / 棋牌 / 宠植 | 61 | 161 | 122,534 B |
| **合计** | **328** | **922** | **632,428 B** |

缺口类型：`dontuse=252`、`method=118`、`project=254`、`quiz=74`、`tools=136`、`diagram0=88`。

## 2. 三次自检留痕

- **Pass 1 查证与施工：328 / 328 `ok`。** 每批先读课程正文、课程配置与精确 gap；按学科写可执行边界、工具、学习法、实践证据、自测和结构图。需要版本、规则或医疗阈值处不编造具体数值；无法在当前环境逐项确认的版本与规范明确指向官方最新文档、当地主管部门或合格专业人员。
- **Pass 2 反灌水与学科审查：328 / 328 `ok`。** 逐批拒绝跨域术语、模板套话、重复块、医疗/金融/法律/运动/儿童安全越界及不闭合或过宽框图。`state.blocked=[]`。
- **Pass 3 保活与结构：328 / 328 `ok`。** 每门核对图解数守恒、`cards == toc == total`、DOM ID 唯一、起源卡存在、四个运行时版本未降级、无外链脚本。

最终全仓扫描：

```text
R2_BLACKLIST_TOTAL_HITS 0
R3_BLOCKS 328
PROSE_SENTENCES 2742
EXACT_CROSS_COURSE_DUP 0
PREFIX20_MAX_COURSES 2
PREFIX20_FRAGMENTS_GE3 0
SUFFIX20_MAX_COURSES 1
SUFFIX20_FRAGMENTS_GE3 0
INLINE_ILLUS 329
ORIGIN_CARDS 358
COURSES_MB 98.69
```

扫描范围：`courses/*/*.html`、`courses/**/*.md` 与 `data/course-origins.json`；13 条 R2 固定黑名单合计 0。新增正文 Sentence 后缀/前缀统计排除结构标签和代码框图；正文片段达到 3 门重复的数量为 0。

## 3. 结构保活、保护范围与体积

- `inline_illus=329`，`origin_cards=358 / 358`，`cards == toc == total`。
- 四个版本保持：`unified-theme.css?v=17`、`reader-chrome.js?v=12`、`course.css?v=11`、`course.js?v=10`。
- 17 门 `source_dir` 镜像课与 `practical-english-course` 共 18 门未纳入 R3 修改；`course_checks` 与完成清单对受保护集合交集均为 0。`verify_hub.py` 实测镜像课 17/17 完整。
- 课程目录体积从基线 **97.52 MB** 增至 **98.69 MB**，增加 **1.17 MB**，低于 101.0 MB 上限。体积按 `build_catalog.py` / `verify_hub.py` 的课程目录口径统计。
- 最终目录哈希：`data/catalog.js?v=843bfd84`；`index.html` 已同步。`statTotalLessons=11,599`，课前总数未变化。

### 收尾时发现并修复的构建器兼容问题

首次最终 `verify_hub.py` 发现 65 门既有问答框不配对。根因是这些 Markdown 把 `<details>`、`<summary>`、正文与 `</details>` 写在同一行，而只读构建器只会识别独立成行的闭标签。处理方式是**纯格式归一化**：将 66 个 Markdown 文件中的 198 个同类问答框拆成多行，不改正文；随后重建 65 门课、恢复全部图解并重新注入起源卡。该问题已归零，最终门禁 PASS。

## 4. 最终构建与校验原样输出

```text
[OK] inject_origins: updated=65 / 358, missing=0
[OK] courses=358 (IT=215, hobby=143), lessons=11599, total_size=98.69MB, catalog.js=586.8KB, course-details.js=563.9KB, search-index.js=1609.7KB (17370 headings)
HASH=843bfd84
```

`python -B E:\ZeroToJobHub\scripts\verify_hub.py` 原样输出：

```text
Verified HTML files scanned: 674
Courses: 358 (IT=215, hobby=143), Lessons=11599, Size=98.69MB
Unique done keys: 358 / 358
External scripts: 0, gstatic remnants: 0
Scratch source path absent on this Windows user (skipped); mirrored courses intact in courses/: 17/17
PASS: ZeroToJobHub static portal passed all checks!
```

## 5. 五门跨组别新增原文抽样

### 5.1 dev｜`java-core-se-course`

> `BigDecimal` 用于金额并不表示可以默认 `equals` 比较，标度不同会得到 false；比较数值用 `compareTo`，除法必须给标度和舍入规则。虚拟线程适合大量阻塞等待的 I/O，不替 CPU 密集计算提速；CPU 核数仍是并行上限，限并发后才有价值。动态代理只能围绕接口生成代理，普通类需要字节码方案或直接重构，不能把反射代理当装饰器万能替代。

### 5.2 ai｜`transformer-huggingface-course`

> Transformer 不是所有表格/时间序列的默认选择；样本少、解释要求高或时延极低时改用树模型/线性模型/规则。换模型不能靠复制 pipeline 名称：tokenizer、max length、特殊 token、padding side、attention mask 与标签映射必须配套；截断掉结论再让分类器判断会错。生成任务里模型“流畅”不是事实，解码温度不解决知识错误；闭源权重和训练数据许可证要查，不能只看到 `open` 就商用。

### 5.3 client｜`android-app-zero-to-pro`

> 一个屏幕内能算出的按钮状态不要抬到全局仓库，也不要把所有对象都交给依赖注入容器；按生命周期、共享范围与测试隔离决定持有者。设置项和登录偏好应改用 DataStore，只有关系查询、迁移与观察大量记录才使用 Room；缓存整个非结构化大对象会绕过 schema 与迁移。协程适合界面发起的工作，但进程退出后仍必须完成的上传和同步改用 WorkManager，并声明幂等网络任务。

### 5.4 finance｜`personal-finance-tax-course`

> 高息信用卡债、基本食物住房或突发医疗费用应先保流动性并与债权人/专业人员沟通，不拿应急金买高风险理财。“历史年化”和回测不是承诺，杠杆、集中持股与税务复杂产品需要独立顾问，本课不提供个股、税务或法律结论。个人情况（收入、家庭、负债与法域）不同，退休/房贷/保险决策请持牌/合格专业人员核对；不要用 AI 生成假发票、隐匿收入或参与代投。

### 5.5 life｜`pilates-zero-to-pro`

> 为虚构零基础学员设计每周两次、每次 25–35 分钟的八周计划，先记录静坐、步行、弯腰取物和日常活动中的舒适度，不把某个“标准角度”当治疗目标。第一至二周只练呼吸、骨盆前后倾、臀桥和四足支撑，三至五周加入侧卧、坐姿伸髋与站立平衡，六至八周把次数和杠杆逐步增加，并安排一次减量周。每个动作写目的、起始位、呼气时机、允许出现的肌肉疲劳感、立即停止信号和三个退阶；不追求卷腹数量、疼痛忍耐或“骨盆必须贴死”。

## 6. 约束确认

- 未修改 `assets/app.js`、`styles.v4.css`、`course-runtime/*`、`scripts/*`。
- 未改动分类、路线顺序 `order`、17 门镜像课或 `practical-english-course`。
- 未执行 `git add`、`git commit`、`git push`、`git reset --hard`。
- 未打开浏览器、未执行网页访问、未新建或保留测试文件。
- 最终状态：`R3-T1 ~ R3-T10` 队列全空，328 门检查通过，0 blocked，`verify_hub.py` PASS。
