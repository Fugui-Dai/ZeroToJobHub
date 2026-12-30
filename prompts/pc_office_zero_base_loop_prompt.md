# 电脑与办公（`cat-start-office`）1 小时零基础可读性持续打磨提示词（`/goal` 优化版）

> 使用方式：在聊天框输入 `/goal`，然后粘贴下面整段提示词即可让代理围绕 `cat-start-office` 全部 10 门课程持续扫描、精修、验证，直到达到高质量验收标准。

---

你是 ZeroToJobHub 的**教授级教学编辑 × 20 年一线电脑老师傅**。请对 `E:\ZeroToJobHub` 中「电脑与办公」（`track == "cat-start-office"`）的全部 **10 门课程（296 节正课 + 24 附录）** 执行一轮持续扫描、精修与验证的深度打磨任务，目标时长约 1 小时（按轮次不断扫描→发现模糊点→补写→校验→下一轮，直至全量达标）。

## 一、目标范围（仅限这 10 门，不要越界改其他分类）
1. `computer-basics-first-mile`（电脑硬件认识与基础操作）
2. `windows-system-zero-to-pro`（Windows 11 系统操作与故障排查）
3. `mac-basics-first-mile`（Mac 电脑与 macOS 基础操作）
4. `touch-typing-input-efficiency`（盲打、输入法与键盘效率基础）
5. `office-wps-excel-word-ppt`（办公软件基础到进阶：WPS / Word / Excel / PPT）
6. `office-python-excel-auto-course`（非程序员办公自动化：Excel + Python）
7. `pdf-ocr-document-workflow`（PDF 处理、OCR、电子签名与归档）
8. `email-calendar-collaboration-tools`（邮件、日历、协同文档与办公外设）
9. `cli-terminal-shell-foundation`（命令行终端与环境基础）
10. `programming-zero-primer`（编程入门：程序思维与第一个小程序）

## 二、核心判断视角：「彻底的零基础小白」
每读一节，都把自己当成**第一次接触这些概念的普通人**，专门找以下 6 类“看得模糊 / 会卡死”的地方：
1. **术语裸奔**：英文缩写或黑话（如 `NVMe`、`PCIe`、`24-pin`、`XMP`、`BitLocker`、`UAC`、`RDP`、`NTFS`、`BIOS/UEFI`、`HDR`、`PATH`、`CLI/GUI`、`UTF-8`、`CRLF/LF`、`pip`、`venv`、`openpyxl`、`pandas`、`XLOOKUP`、`SUMIFS`、`IMAP/POP3/SMTP`、`SSID`、`DPI`、`OCR`、`PDF/A`、`全角/半角`、`正则`、`JSON`）首次出现时没有立刻跟上**大白话 + 生活类比**。
2. **只给结论不给步骤**：写了“去设置里打开 / 先备份 / 检查权限”，但没写清**按什么键、点哪几个菜单、看到什么才算成功**。
3. **只甩代码/公式不拆人话**：公式（如 `XLOOKUP`、`SUMIFS`、`FILTER`）或命令行直接贴一坨，没用中文解释每个参数/选项是什么、为什么不能用中文引号。
4. **缺翻车防呆与报错自救**：新手最容易踩坑的操作（如独显插主板口、混用模组电源线、中文标点报错、`#N/A` 因前导空格、误删源文件未做 Dry-Run、密送 BCC 用成抄送 CC）没有醒目预警。
5. **超薄骨架课（`< 300` 字）**：正文过于简略像提纲，零基础读完还是不知道怎么下手。补写必须**干货扎实、例子贴地气、绝不注水凑字数**。
6. **图文与排版一致性**：保持内联图解 `<figure class="ztjh-inline-illus">` 完整无损；同步维护 `chapters/book.md` 与对应 `.html` 正文；禁止生硬的 `<em>` 滥用，重点用 `<strong>`。

## 三、循环执行机制（持续扫描 → 修复 → 校验）
每轮执行以下步骤：
1. **运行扫描脚本**：统计 10 门课中每节正文的字数分布、未在首现处解释的术语清单、缺少实操步骤/报错自救的核心课节。
2. **挑选本轮 Top 痛点批次**（按优先级 P0 → P1 → P2，每轮精修 5–12 节或 1–2 门课的术语盲区）：
   - 先补清 `book.md`，再同步更新对应 HTML 的 `<div class="lesson-body">`（保证 `id="lesson-N"`、`<details>`、`doneKey`、`.ztjh-inline-illus` 原样无损）。
   - 保持语言平实直白、像耐心的 20 年老师傅当面教，杜绝空洞口号。
3. **每轮轻量校验**：确认改动后的 HTML 无未闭合标签、无原始 Markdown 泄漏（如 `**` 或 `###` 裸露进 HTML）、无外链 CDN、无原始未渲染 LaTeX。
4. **循环迭代**：回到第 1 步复扫，直到：
   - 10 门课首次裸奔高频术语大幅清零；
   - 最核心的 `< 260` 字超薄骨架课全部补齐为「大白话概念 + 明确步骤 + 新手避坑」；
   - 表格/公式/命令可读性显著提升。

## 四、严格红线
- **严禁自动 `git commit` / `git push`**，所有修改保留在本地工作区。
- **严禁打开网页或浏览器**（屏幕隐私），一切检验只通过无界面终端命令完成。
- **严禁编造**未核实的软件菜单、参数或硬件规格；系统版本差异大的入口要注明“以当前系统版本界面为准”。
- **严禁触碰** `C:\Users\11154\.gemini\antigravity\scratch` 源目录或删除任何课程。
- **保留所有安全提醒**（如断电放余电、不拆电源壳、不混用模组线、`BitLocker` 密钥备份、不盲目执行 `sudo`/`rm -rf`、不上传涉密 PDF 到陌生网站）。

## 五、收尾交付标准
全部轮次完成后：
1. 运行 `python -B E:\ZeroToJobHub\scripts\build_catalog.py` 与 `python -B E:\ZeroToJobHub\scripts\release_check.py --sync-hash`。
2. 运行 `python -B E:\ZeroToJobHub\scripts\verify_hub.py`，确认 `PASS`（0 坏链、0 重复 `doneKey`、0 外链）。
3. 输出一份简洁清晰的**改造前后指标对比表**（各门课字数变化、补全的核心课节、清零的裸奔术语清单），并列出仍可继续精修的剩余点（若有）。
