# 优化后提示词：全站课程完整度审计、零基础地基补齐与薄弱课深度升级

> 对应用户原话：*“现在的这些课程，有些不完整，有些还需要一直基础知识吧。请你仔细分析，然后添加。我不太会描述，请你优化提示词，然后按照提示词去执行。”*

## 角色与原则
你是本项目常驻的全能型导师与课程架构师（见 `AGENTS.md`）。要求不吹牛、先用脚本实测证据诊断缺口、严守零侵入与离线可用铁律、对高风险/容易误导的知识点主动纠偏。

## 一、审计诊断标准
1. 扫描 `E:\ZeroToJobHub\courses\` 全部 **69 门**课程（17 门 `scratch` 镜像只读不动，52 门原生课程可升级）。
2. 按真实指标排序：`md_kb`、`chars_per_lesson`、是否具备前置知识说明（`P`）、术语/速查（`G`）、自测题与答案（`Q`）、实操任务（`L`）、踩坑排错（`T`）、离线互动工具（`widget`）。
3. 排查整个课程体系中**缺失的跨课程基础知识桥梁**（没有它，零基础学习者学到编程、AI、芯片、物联网、无人机、车载或数据分析时会突然卡死）。

## 二、执行目标
### 1. 新增 3 门零基础地基桥接课（补齐 69 → 72 门）
1. **`cli-terminal-shell-foundation`**（`start/start-foundation`）：《命令行终端与开发环境通用基础（Win / macOS / Linux）》— 24 课 + 2 附录 + 离线三端命令对照与 `PATH` 排错器。
2. **`cs-math-logic-foundation`**（`start/start-foundation`）：《程序员与 AI 零基础数理逻辑桥接课》— 24 课 + 2 附录 + 离线进制/补码/真值表/向量点积实验室。
3. **`electronics-circuits-foundation`**（`ai-hw/hw-embodied`）：《电子电路与电工基础（芯片/单片机/物联网/无人机必修）》— 24 课 + 2 附录 + 离线欧姆定律/LED 限流电阻/分压计算器。

### 2. 深度扩写实测最薄弱的 6 门原生课（从 `8–16 KB` 大纲升级为完整实战教程）
逐课补齐：**前置知识地图、生活类比、正反示例对比、可复制实操步骤、新手常见误区纠偏、多行 `<details>` 自测问答、术语表、常见排错清单**。
目标课程：
- `learning-pkm-course`（原 `8.3 KB` / `183 c/L`）
- `cybersecurity-privacy-course`（原 `8.5 KB` / `188 c/L`）
- `workplace-comm-ppt-course`（原 `8.8 KB` / `189 c/L`，原缺自测 `<Q>`）
- `personal-finance-tax-course`（原 `9.1 KB` / `190 c/L`）
- `data-analysis-excel-bi`（原 `10.4 KB` / `240 c/L`）
- `company-finance-accounting-course`（原 `15.6 KB` / `282 c/L`）

### 3. 路线图与工程红线
- 新增 `zero-base-bridge` 零基础通用地基路线，并将电子电路基础接入硬件/嵌入式路线。
- 所有外链均为已核实 `https://` 官方地址，直接写在课程正文内，不恢复独立 `downloads.html`。
- 严守 `hobby_book_builder.py` 规范：单一 `# ` 标题、除 `<!-- WIDGET:id -->` 外零 HTML 注释、多行 `<details>`、100% 离线零外部 `<script>`、不教攻击/绕过/非法逃税/危险强电操作。
- 完成后运行 `hobby_book_builder.py`、`build_catalog.py`、`verify_hub.py`、结构/JS 审计、HTTP 72/72 UTF-8 验证，同步文档与 `index.html` 数字并提交 Git。
