# ZeroToJobHub 全课程「零基础 → 入门 → 进阶 → 深入 → 精通」达标与啰嗦治理计划

**日期：** 2026-12-27
**依据：** `E:\ZeroToJobHub\AGENTS.md` 的常驻身份（教授级学术严谨 × 20 年一线老师傅）与工程铁律
**优化后的提示词：** [ZeroToJobHub-五级阶梯达标治理-优化提示词.md](<C:/Users/Administrator/Documents/deepseek-harness/default-workspace/ZeroToJobHub-五级阶梯达标治理-优化提示词.md>)（同文已入 `E:\ZeroToJobHub\prompts\curriculum_ladder_governance_prompt.md`）
**对象：** `E:\ZeroToJobHub` 174 门 · 5,006 课 · 47.56 MB（git 基线 59493b7 + 本轮工作区改动）

---

## 0. 四个问题的直答

| 问题 | 回答 |
|---|---|
| **五级有标准吗** | 原来没有成文标准：只有 `prereqLevel`（**先修门槛** 零基础 75 / 需先修 55 / 进阶 44），那不是「学完等级」。本轮先补了 [docs/curriculum-ladder-standard.md](E:/ZeroToJobHub/docs/curriculum-ladder-standard.md) 的五级可观察标准。 |
| **是否达到了** | **没有「基本都是」。** 零基础→入门有真材料；进阶、深入、精通只有少数方向够格。多数「24 课」只有 5–7 千字，是地图级讲解。 |
| **是否啰嗦了** | **总体不啰嗦**：147 份 book 非空白 1,528,491 字（审计基线）、每课中位 400 字；重复 ≥5 次的整行只占 2.6%。真问题是**薄**（<400 字/课 73/147 门）而不是长。少数长段落最长达 2,438 字，建议分节。 |
| **是否要修改** | **要，但改法不是加水/凑字**：先立标准，按最薄的核心 4 门做「五级阶梯通关实验」样板，再逐步推广；不删课程、不改兴趣课、不假称全站精通。 |

**一句话：** 不是「都达到了」，也不是「啰嗦」；是**「少数很厚、多数偏薄、没有等级证据标准」**。

---

## 1. 怎样查的（可复算）

- `data/catalog.json`：174 门（IT 125 / 兴趣 49）、5,006 课、8 域 × 49 子类、34 条路线；`prereqLevel` 计数：零基础 75 · 需先修 55 · 进阶 44；`officialLinks` 174/174。`python scripts/verify_hub.py` → 303 个 HTML、174 门、5,006 课、47.56 MB、PASS。
- **全量字数（审计基线）**：147 份 `chapters/book.md`，非空白汉字/字符 1,528,491；每课（按 `catalog.lessons` 除数）中位 400 字。分布：<250 字 **9** 门、<300 字 **24** 门、<400 字 **73** 门（约 50%）、<500 字 **105** 门、<700 字 **133** 门。代码围栏 619 个。
- **逐门底账**：[docs/curriculum-ladder-audit.csv](E:/ZeroToJobHub/docs/curriculum-ladder-audit.csv)（slug / group / prereq_level / lessons / non_whitespace_chars / chars_per_lesson / screen_flag），174 行，可复算。
- **啰嗦体检**：全 147 份 book 共 27,611 非空行；同句出现 ≥5 次的整行篇幅占总字符 **2.6%**（几乎全是 `</details>`、`<details>`、章标题这类结构行）。结构语高频：`<details>` 1015、`5 分钟练习` 659、`大白话类比` 462、`核心必学` 2471、`新手最容易踩的坑` 90、`老师傅压箱底` 148。最长单段 2,438 字（`bluetooth-wifi-wireless-course` 阶段四一大段）——**结构上偶有堆在一起，是可读性小问题，不是水字数**。
- **抽样精读**：最薄的 4 门核心：`cloud-arch-iac-finops-course`（5,872 / 245 → 7,245 / 302）、`backend-perf-troubleshooting-course`（6,468 / 270 → 8,494 / 354）、`distributed-systems-consensus-course`（6,966 / 290 → 8,207 / 342）、`high-concurrency-net-io-course`（7,304 / 304 → 8,930 / 372）；以及 `software-testing-automation-course`、`backend-zero-to-first-api` 等上轮已修课。
- **证据边界**：字数是筛查线索，不当评级证据；未跑全站 174 门所有代码，未做就业率调查。所有「实测」均指本机跑 `verify_hub.py`、`build_catalog.py`、临时目录的 Python/Node 小实验。

---

## 2. 五级逐级判定（按 [docs/curriculum-ladder-standard.md](E:/ZeroToJobHub/docs/curriculum-ladder-standard.md)）

| 阶梯 | 判定 | 依据 |
|---|---|---|
| 零基础 | **较好（有真实入口）** | `zero-beginner-start` 9 步：`computer-basics-first-mile` 20 课 → `cli-terminal-shell-foundation` 24 → `programming-zero-primer` 22 → 数理逻辑；大白话类比、自测、首课可跑。 |
| 入门 | **部分达标** | 语言入门课有独立例子；但不少「毕业作业」只给清单没有成品。 |
| 进阶 | **普遍不达标（偏薄）** | 73/147 门 <400 字/课，24 门 <300；多数是「名词+一句原理」。 |
| 深入 | **少数方向达标** | 4 套参考工程、2 门逆向实验课有真实验；其余缺真实依赖联调、测试、压测、故障演练。 |
| 精通 | **不能统一认定** | 没有独立评级/证据字段；真正的精通需独立设计/实现/排障的完整证据，多数方向没有。 |

**最薄的 5 门**（非空白字 / 标称课数）：`cloud-arch-iac-finops-course` 245、`backend-perf-troubleshooting-course` 270、`distributed-systems-consensus-course` 290、`high-concurrency-net-io-course` 304、`data-engineering-warehouse` 384。这 4 门高需求核心课是 P0 样板。

---

## 3. 本轮「执行」的 P0 清单（按顺序，全部当场做）

| 编号 | 做什么 | 交付物 | 验收 |
|---|---|---|---|
| P0-1 | 定五级可观察标准（不再是口头） | `docs/curriculum-ladder-standard.md` | 有 5 级定义、门槛、反例；写清 `prereqLevel` 不是评级 |
| P0-2 | 给最薄 4 门核心课各补 **附录 D「五级阶梯通关实验（可跑·可验）」** | 4 门 `chapters/book.md` + 重编 md/html | 每个附录有：阶梯 1→4 的 4 个实验、可运行代码、预期输出、验收；`verify_hub` PASS |
| P0-3 | 174 门字数额底账落盘 | `docs/curriculum-ladder-audit.csv` | 174 行、与 catalog 一致、可复算 |
| P1 | 修任何新发现的计数不一致并同步文档 | README/DESIGN/PLAN/index.html 计数 | build→verify 全绿 |
| 不做 | 不新增凑数课程；不改 174 门原意；不把「精通」乱封 | — | 报告写「未达标」 |

---

## 4. 明确不做 / 仍不达标

- 不新增课程（174 门已够多）、不删课、不改名。
- P0-2 只做 4 门样板；未改的 69 门薄课仍在报告里保留「未达标」结论；不写「全站五级已通」。
- 不把字数当质量：`docs/curriculum-ladder-audit.csv` 的 `screen_flag` 只是筛查，不是评级。

---

*配套：[优化提示词](<C:/Users/Administrator/Documents/deepseek-harness/default-workspace/ZeroToJobHub-五级阶梯达标治理-优化提示词.md>) · [执行报告](<C:/Users/Administrator/Documents/deepseek-harness/default-workspace/ZeroToJobHub-五级阶梯达标治理执行报告.md>)*
