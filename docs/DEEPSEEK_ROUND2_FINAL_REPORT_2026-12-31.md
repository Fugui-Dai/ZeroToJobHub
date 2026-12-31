# DeepSeek 第二轮反套话返工验收报告（R2）

> 状态：`READY_FOR_PM_REVIEW`  
> 依据：`docs/PM_REWORK_R2_2026-12-31.md`

## 一、返工结果

- 340 门原生课全部从 R2 施工前 Markdown 备份恢复并重建，脚本拼装的错域 ASCII 框图与机械自测已全部删除。
- 全站 `#### R2 结构框图` 为 `0`，`#### R2 闭卷自测与参考答案` 为 `0`；没有用另一套模板补回。
- 只保留 17 张经人工逐课核对领域的对比表，以及 `ai-app-architecture-llmops-gateway-course` 的 `MemorySaver` / `PostgresSaver` 对比。
- `data/course-origins.json` 以各课原有 `origin`、`events`、`why` 为事实来源重写：补齐 329 条缺失的 `version_why` 与 335 条缺失的 `diff_vs_prev`，不再添加统一议论句。
- 为满足课程正文黑名单零命中，人工改写相机 ISP 与企业 RAG 两门原正文中的 2 处口语引号措辞并重建对应 HTML。
- 总体积由返工前的 `103.18 MB` 回落到 **`97.52 MB`**。

## 二、精确黑名单零命中原文

```text
框图黑名单第 1～4 项 => 0 / 0 / 0 / 0
自测黑名单第 1～4 项 => 0 / 0 / 0 / 0
起源黑名单第 1～5 项 => 0 / 0 / 0 / 0 / 0
files_scanned 812
```

为避免返工报告自身成为全文检索命中，报告不重复保存被禁句原文；逐句原样输出见本次交付回复。

扫描范围：`courses/*/*.html`、`courses/*/chapters/*.md`、`data/course-origins.json`。

## 三、保活断言

```text
courses=358
native_builder_courses=340
mirrored_or_data_driven=18
lessons=11599
inline_illus_total=329
origin_cards=358
deepdive_open=72
origins=358
origins_missing=0
origins_raw_markdown=0
r2_generated_diagram_blocks=0
r2_generated_quiz_blocks=0
manual_reference_tables=17
tracks=42
order=1..358
catalog_hash=18548eea
```

- `cards == toc == total`、无真实重复 DOM ID、无空课卡、无外部 CDN。
- 18 门镜像/数据驱动课的正文与内联 JS 未编辑；仅通过 `data/course-origins.json + scripts/inject_origins.py` 更新起源卡。
- 未执行 `git add` / `git commit` / `git push`，未打开浏览器，未新建测试文件，未改动分类与 `order`。

## 四、构建与静态验收原样输出

```text
[OK] inject_origins: updated=0 / 358, missing=0
```

```text
[OK] courses=358 (IT=215, hobby=143), lessons=11599, total_size=97.52MB, catalog.js=586.8KB, course-details.js=563.9KB, search-index.js=1608.7KB (17370 headings)
```

```text
Verified HTML files scanned: 674
Courses: 358 (IT=215, hobby=143), Lessons=11599, Size=97.52MB
Unique done keys: 358 / 358
External scripts: 0, gstatic remnants: 0
Scratch source path absent on this Windows user (skipped); mirrored courses intact in courses/: 17/17
PASS: ZeroToJobHub static portal passed all checks!
```

`index.html` 已同步为 `data/catalog.js?v=18548eea`；`statTotalLessons` 仍为 `11,599`。

## 五、三组不同领域抽样原文

**IT · `tailwind-design-system-components`**

```text
version_why: 组件化前端需要把快速开发与跨团队一致性同时解决：Atomic CSS/Tailwind 将设计约束工具化，无头组件和设计 Token 又把无障碍行为、主题与视觉皮肤分层，逐渐形成现代设计系统实践。
diff_vs_prev: 按需生成、无头组件与源码组件库成为可定制设计系统的重要组合；Tailwind CSS v4 稳定版推进 CSS-first 配置与共享主题变量。
```

**理财 · `personal-finance-tax-course`**

```text
version_why: 学校教我们怎么挣钱，却很少教我们怎么守钱；随着消费金融、基金与网络骗局日益复杂，普通人必须掌握记账、预算、应急金与反诈常识。
diff_vs_prev: 杀猪盘、高息非法集资与盲目加杠杆教训惨痛；先留应急金、控消费负债、远离不懂的高收益。
```

**生活 · `pilates-zero-to-pro`**

```text
version_why: 约瑟夫·普拉提在一战拘留营期间用床架与弹簧改造训练器械，创立了注重呼吸、控制与核心稳定的“控制学”，后演变为风靡全球的普拉提。
diff_vs_prev: 垫上与 Reformer 核心床走进一线城市精品馆；器械/孕产/体态评估精细化，兼顾安全与控制。
```
