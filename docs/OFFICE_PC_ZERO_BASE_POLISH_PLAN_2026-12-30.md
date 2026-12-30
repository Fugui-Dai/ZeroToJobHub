# 电脑与办公（`cat-start-office`）零基础可读性与深度打磨计划（2026-12-30）

## 一、目标与范围

让**完全没碰过电脑硬件、没写过代码、没系统用过 Office / 终端的零基础读者**，读完 `cat-start-office` 全部 **10 门核心课程（296 节正课 + 24 附录）** 时做到：
- **每个英文/专业术语首次出现就能秒懂**（大白话 + 生活类比，不靠百度）；
- **每一步实操都能照着点出来、敲出来**（明确写清入口路径、快捷键、预期看到的结果）；
- **每次踩坑都知道怎么自救**（写清新手最常遇到的 1–2 个翻车现象和恢复动作）；
- **零注水、零废话、零凑字数**——只补真痛点，不写“多练习、多总结”。

## 二、覆盖课程与实测诊断基线

| 优先级 | 课程 slug | 正课 / 附录 | 现状 `< 380` 字偏薄课 | 潜在裸奔术语 | 核心诊断痛点 |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **P0** | `office-python-excel-auto-course` | 28 / 3 | **26** | 6 | 多课仅 87–150 字（偏代码提纲）；`pip`/`venv`/`openpyxl`/`pandas`/`数据透视表` 首次裸奔 |
| **P0** | `programming-zero-primer` | 22 / 2 | **19** | — | 变量（151 字）、条件判断（182 字）等核心入门课太薄，缺生活类比与「运行后会发生什么」 |
| **P0** | `cli-terminal-shell-foundation` | 24 / 2 | **20** | 8 | 语法公式（208 字）、环境变量（186 字）、`UTF-8`/`CRLF`（219 字）直接甩表格，缺人话导入 |
| **P0** | `computer-basics-first-mile` | 36 / 3 | **26** | 6 | 硬盘（240 字）、显卡（299 字）、音频口（291 字）、机箱线材（299 字）细节略紧；`sRGB`/`sudo` 缺随文说明 |
| **P1** | `windows-system-zero-to-pro` | 34 / 3 | 2 | **18** | 篇幅扎实，但 `BitLocker`/`RDP`/`UAC`/`NTFS`/`BIOS`/`HDR`/`VPN`/`IP` 首次出现缺括号人话 |
| **P1** | `office-wps-excel-word-ppt` | 40 / 3 | 13 | 1 | `SUMIFS`/`XLOOKUP`/`FILTER`/`INDEX+MATCH` 缺逐参数拆解与常见报错（`#N/A`、`#VALUE!`） |
| **P1** | `email-calendar-collaboration-tools` | 28 / 2 | **21** | 3 | `IMAP`/`POP3`/`SSID`/`缓存` 缺人话；单课偏短，缺真实邮件模板与操作核对点 |
| **P1** | `touch-typing-input-efficiency` | 26 / 2 | **19** | 3 | `全角`/`半角`/`JSON`/`正则` 首次裸奔；盲打练习课缺「每天 10 分钟怎么练才不卡壳」 |
| **P2** | `mac-basics-first-mile` | 32 / 3 | 15 | 2 | 触控板/窗口管理/OCR 等课可补更清晰的点击入口与 Windows→Mac 思维对照 |
| **P2** | `pdf-ocr-document-workflow` | 26 / 2 | 8 | 1 | `缓存`/`PDF/A`/`DPI` 场景可补实操参数选择标准（什么时候 150dpi，什么时候 300dpi） |

## 三、六维「零基础看得懂」验收标准

每节正课扫描与打磨时，必须同时检查：
1. **术语随文翻译**：首次出现的英文缩写或行话（如 `PATH`、`venv`、`BitLocker`、`UAC`、`DPI`、`XLOOKUP`、`CRLF`、`IMAP`）旁必须有「一句大白话 + 类比」。
2. **明确操作入口**：涉及软件操作必须写清「怎么点进去 / 按哪个键」，不能只说「打开系统设置调整一下」。
3. **直观预期结果**：关键命令或公式后面说明「执行完正常应该看到什么」。
4. **新手避坑提示**：点破 1 个最容易抓狂或弄坏东西的误区（如中文引号报错、`6+2` 与 `4+4` 插反、`#N/A` 常见原因是空格/文本数字）。
5. **双端严格同步**：每次改动必须同步更新 `chapters/book.md` 与对应课程 `.html` 正文（保持 HTML 结构、`<details>`、`doneKey`、内联图解 `.ztjh-inline-illus` 零损坏）。
6. **格式与安全红线**：保留所有合规/安全提醒；禁止生造未核实参数；禁止引入外链 CDN；禁止使用未渲染 LaTeX。

## 四、1 小时滚动迭代执行节奏（Cycle 1 → Cycle 5）

- **Round 1（0–12 min）· 术语裸奔清零**：扫描并补全 10 门课所有首次裸奔的高频术语（优先 `windows-system-zero-to-pro` 18 项、`cli-terminal-shell-foundation`、`office-python-excel-auto-course`、`computer-basics-first-mile`、`email`、`touch-typing`）。
- **Round 2（12–28 min）· P0 骨架课扩写精修**：重点补厚 `< 260` 字的超薄核心课（`programming-zero-primer` 变量/条件/循环/函数、`cli-terminal-shell-foundation` 语法公式/PATH/环境变量/UTF-8+CRLF、`office-python-excel-auto-course` 目录规范/pathlib/Dry-Run/venv+pip、`computer-basics-first-mile` 硬盘/显卡/线材/音频口）。
- **Round 3（28–42 min）· P1 实操公式与防呆补全**：补全 `office-wps-excel-word-ppt` 核心函数参数拆解与报错表、`email`/`touch-typing` 高频混淆点（全半角、IMAP vs POP3、抄送 vs 密送）与实操清单。
- **Round 4（42–52 min）· P2 Mac 与 PDF 细节扫尾**：补全 `mac-basics-first-mile` Windows 迁移痛点与 `pdf-ocr-document-workflow` 分辨率/压缩/脱敏选择表。
- **Round 5（52–60 min）· 全量复扫 + 索引重建 + 终端验证**：重跑零基础可读性扫描脚本对比改善前后指标；运行 `build_catalog.py`、`release_check.py --sync-hash` 与 `verify_hub.py`，确认 0 错误后收尾汇报。
