# 非程序员办公自动化：Excel 公式 + Python 批处理表格、PDF 与邮件（28 课 + 3 附录）


> **边界与合规/安全提示**：所有批量重命名、修改、覆盖或删除脚本执行前，**必须先完整备份原始文件目录**；严禁把邮箱密码、SMTP 授权码或 API Key 硬编码进脚本或发到群聊（统一放入 `.env` 并使用邮箱独立授权码）；严禁双击打开或启用来源不明的带宏表格（`.xlsm`）及陌生脚本；严守公司数据保密红线，**不得把薪资表、客户名单、身份证号或未公开财报上传到公网在线转换/AI 网站**。
> **主流开发工具 / IDE**：VS Code（搭配 Python / Excel Viewer 插件）或 PyCharm（勿用系统记事本编写代码）。

## 阶段一：工具选型与 Excel 核心提效（第 1–6 课）

### 第 1 课 `【零基础必修】` 什么时候用 Excel 公式 / Power Query、什么时候该上 Python

不要拿大炮打蚊子，也不要用勺子挖隧道。先把日常办公需求按“数据量 + 重复频率 + 跨文件/跨格式”分流：

| 场景 | 首选工具 | 理由 |
| --- | --- | --- |
| 单表几千行、偶尔算一次汇总/透视 | **Excel 公式 + 数据透视表** | 改数实时重算，发给老板同事零门槛打开 |
| 固定格式多表合并、去空行/逆透视、每周点一下刷新 | **Power Query（内置）** | 免写代码，保留清洗步骤，换文件点“全部刷新”即可 |
| 几十上百个文件批量重命名、拆表、合并、套 Word/PDF 模板、群发邮件、跨天定时任务 | **Python 自动化** | Excel 公式做不到批量改文件名、解析 PDF 和带附件发信；数据超 10 万行时 `pandas`（Python 里专门处理大表格的“超级 Excel 引擎”）比公式快几十倍 |

> **零基础名词先读一遍**：**数据透视表**＝不用写公式、靠鼠标拖拽就能自动分组汇总的看板工具；**Power Query**＝Excel/WPS 内置的“自动清洗流水线”，录一次步骤以后换表点刷新就重做；**脚本（`.py`）**＝写给电脑按顺序执行的自动化操作清单。
| 对接飞书/钉钉/企微群通知与审批流 | Python + Webhook / API | 可衔接 [《飞书/钉钉/企微二次开发》](../feishu-dingtalk-wecom-dev-course/飞书钉钉企业微信二次开发与办公自动化实战教程.html) |

> **实操口诀**：先用 Excel 跑通逻辑并人工核对 10 条样本结果，确定口径稳定、每月重复且超过 15 分钟的手工活，再交给 Python 固化成脚本。

### 第 2 课 `【零基础必修】` 查表双雄：`XLOOKUP` 替代 `VLOOKUP` 与 `IFERROR` 防报错

`VLOOKUP` 只能向右查、插一列就错位、还得数第几列。现代 Excel / WPS 新版首选 **`XLOOKUP`**，并用 `IFERROR` 兜底“查无此人”：

```excel
=XLOOKUP(A2, 员工表!$B$2:$B$500, 员工表!$E$2:$E$500, "未找到部门")
```

如果公司电脑还是老版本 Excel 不支持 `XLOOKUP`，才退回 `INDEX + MATCH` + `IFERROR`：

```excel
=IFERROR(INDEX(员工表!$E$2:$E$500, MATCH(A2, 员工表!$B$2:$B$500, 0)), "未找到部门")
```

**三个最容易算错的坑**：
1. **锁死查找区域**：向下拖拽公式前务必按 `F4` 加上 `$` 绝对引用（`$B$2:$B$500`），否则第 20 行会漏掉前 19 条员工记录。
2. **数据类型不一致**：左表工号是文本 `"0012"`，右表是数字 `12`，肉眼一样却永远匹配不上。统一用 `TRIM()` 去首尾空格、`TEXT(A2,"0")` 或分列统一为文本。
3. **第 4 参数不要漏**：`XLOOKUP` 默认精确匹配，但第 4 参数直接写友好提示比满屏 `#N/A` 清晰得多。

### 第 3 课 `【零基础必修】` 条件聚合三剑客：`SUMIFS`、`COUNTIFS` 与 `UNIQUE`

做月度业绩汇总表别再手动筛选复制粘贴，直接写多条件公式：

```excel
// 统计华东区 2026 年 3 月“已付款”订单总金额
=SUMIFS(订单!$F:$F, 订单!$B:$B, "华东", 订单!$D:$D, "已付款", 订单!$A:$A, ">=2026-03-01", 订单!$A:$A, "<2026-04-01")

// 统计满足同样条件的订单笔数
=COUNTIFS(订单!$B:$B, "华东", 订单!$D:$D, "已付款", 订单!$A:$A, ">=2026-03-01", 订单!$A:$A, "<2026-04-01")

// 自动抽出所有不重复的区域清单（溢出动态数组，结果会自动向下铺开）
=UNIQUE(订单!B2:B5000)
```

> **避坑**：`SUMIFS` 的**第一个参数是求和列**（与 `SUMIF` 的最后一个参数刚好相反）；整列引用如 `F:F` 在老电脑上百万行会卡顿，建议转成“超级表”（`Ctrl + T`）用结构化引用 `订单表[金额]`。日期区间上限习惯写 `"<2026-04-01"` 而不是 `"<=2026-03-31"`，防止含时分秒的 `2026-03-31 18:30:00` 被漏算。

### 第 4 课 `【核心必学】` 动态数组实用工具：`FILTER` 多条件筛选与 `TEXT` 日期编号格式化

以往“从总表里把所有逾期订单自动抽到另一张表”必须靠筛选或透视表，`FILTER` 一条公式就能实时联动：

```excel
// 筛选出“金额 > 5000 且 状态 = 逾期”的全部行（* 表示且，+ 表示或）
=FILTER(A2:F500, (D2:D500="逾期")*(E2:E500>5000), "当前无逾期大单")

// 配合 TEXT 生成标准月份标签与定长单号（防止前导零丢失）
=TEXT(A2, "yyyy-mm")
=TEXT(B2, "000000")
="INV-" & TEXT(A2, "yyyymmdd") & "-" & TEXT(C2, "000")
```

**避坑**：`FILTER` 溢出区域的下方单元格必须保持空白，否则会报 **`#SPILL!`**（溢出被阻挡）。同时记住 `TEXT()` 返回的是**文本字符串**，格式化后的 `"5,200.00"` 不能直接拿去做 `SUM` 求和，显示格式化请优先用“设置单元格格式”，只有需要拼接单号或生成分组标签时才用 `TEXT`。

### 第 5 课 `【核心必学】` 数据透视表 5 分钟做交叉汇总与切片器联动

拿到一张 5 万行的流水表，别急着写 20 个 `SUMIFS`：

1. 光标点进数据区 → **`Ctrl + T`** 转为超级表（以后新增行透视表自动覆盖）。
2. 插入 → **数据透视表** → 新建工作表。
3. 常用摆放：区域/部门拖到 **行**，月份拖到 **列**，金额拖到 **值**（右键数值格式设千分位），订单状态拖到 **筛选**。
4. 插入 → **切片器（Slicer）**：把“大区 / 产品线”变成可点击大按钮，右键切片器选“报表连接”可同时联动多张透视表和透视图。
5. **两大高频动作**：① 双击透视表里任意汇总数字，会自动弹出组成该数字的明细行；② 源数据更新后务必右键透视表点 **“刷新”**（透视表默认不会自动重算）。

### 第 6 课 `【核心必学】` 基础清洗避坑：去重、分列、前导零丢失与真假日期格式

90% 的财务核对对不上，根源都在下面四个“看不见的脏数据”：

| 脏数据症状 | 常见危害 | 快速修复动作 |
| --- | --- | --- |
| 身份证号 / 银行卡号变科学计数 `1.10E+17` | 超过 15 位数字后几位被永久抹成 `0` | **导入前**就用 CSV 导入向导设为“文本”，已损毁的只能找源头重导 |
| 邮编/工号前导零丢失（`0012` → `12`） | 匹配失败、发邮件打印出错 | 设置自定义格式 `0000` 或导入时强制 `dtype=str` |
| 左对齐“假日期” `"2026.3.5"` / `"20260305"` | 无法按月汇总、排序乱序 | 选中整列 → 数据 → **分列** → 直接第 3 步选“日期 YMD”完成 |
| 肉眼一样的客户名匹配不上 | 首尾夹杂空格或不可见换行符 | 辅助列用 `=CLEAN(TRIM(A2))` 清洗后再粘贴为值 |

> **铁律**：去重（数据 → 删除重复项）前先复制一份原表或新增一列保留原始行号，一旦误删关键明细没有“按哪条记录保留”的证据。

---

## 阶段二：VS Code 环境搭建与文件批处理（第 7–11 课）

### 第 7 课 `【零基础必修】` 用 VS Code 配好 Python 环境与 `venv` 虚拟环境隔离

系统全局装一堆包很容易版本冲突。每个办公自动化项目都建独立文件夹与 `venv` 隔离环境。更多跨平台 Python 基础语法可衔接 [《Python 零基础到就业》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html)。

```bash
# Windows (PowerShell)
mkdir E:\office-auto
cd E:\office-auto
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install openpyxl pandas python-docx pypdf pdfplumber matplotlib python-dotenv

# macOS / Linux
mkdir -p ~/office-auto && cd ~/office-auto
python3 -m venv .venv
source .venv/bin/activate
pip install openpyxl pandas python-docx pypdf pdfplumber matplotlib python-dotenv
```


**新手名词秒懂**：
- **`venv`（虚拟环境）**：给每个项目单独准备一个“独立工具箱”，避免装新包把旧项目弄坏。
- **`pip`（包管理器）**：Python 的“应用商店”，敲 `pip install 包名` 就会自动联网下载现成功能块。
- **常用包各干什么**：`openpyxl` 读写 `.xlsx`（能保留样式和公式）；`pandas` 批量分析大表格；`python-docx` 套 Word 模板；`pypdf`/`pdfplumber` 拆合和提取 PDF 文字；`matplotlib` 画统计图；`python-dotenv` 安全读取 `.env` 里的配置/密码。
- **激活成功标志**：运行激活命令后，终端提示符最前面会出现绿色的 `(.venv)` 字样。
- **Windows 报错「在此系统上禁止运行脚本」怎么办？** 这是 PowerShell 默认安全策略拦住了 `Activate.ps1`，在终端执行一次 `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`（只对当前用户生效），输入 `Y` 回车后重新激活即可。

**VS Code 必做设置**：安装 `Python` 与 `Excel Viewer` 插件；打开项目文件夹后按 `Ctrl + Shift + P` → 输入 `Python: Select Interpreter` → 选中带 `.venv` 的解释器。这样每次点右上角“运行”都不会报错 `ModuleNotFoundError`（找不到刚装的包）。

### 第 8 课 `【零基础必修】` 给办公自动化立规矩：项目目录结构、原始备份与 `.env` 保密

不要把脚本、原始报表、生成结果和密钥全丢在桌面上：

```text
office-auto/
├── data_raw/        # 原始文件只读存放（脚本绝不原地覆盖这里！）
├── data_backup/     # 批处理前自动备份的时间戳副本
├── output/          # 脚本生成的汇总表、PDF、图表、日志
├── templates/       # Word 合同模板、Excel 样式模板
├── logs/            # 运行日志（run_202604.log）
├── .env             # 存放邮箱账号、SMTP 授权码（严禁外传/提交）
├── .env.example     # 只写键名不写密码的示例模板
└── main.py          # 业务脚本
```


> **两个零基础最常卡壳的细节**：
> 1. **怎么新建 `.env` 文件？** Windows 资源管理器直接右键新建可能不让留空文件名，建议在 **VS Code 左侧文件栏**点“新建文件”，直接输入 `.env` 回车即可；若在文件夹里看不到它，在资源管理器「查看 → 显示 → 隐藏的项目」里勾选即可。
> 2. **什么是 `SMTP 授权码`？** 它**不是你的邮箱登录密码**，而是邮箱网页版「设置 → 安全/POP3/SMTP」里单独生成的一串 16 位随机码，专门给脚本发邮件用，随时可作废，更安全。

`.env` 示例（绝不要把真实密码写进 `.py` 文件）：

```ini
SMTP_HOST=smtp.example.com
SMTP_PORT=465
SMTP_USER=report_bot@example.com
SMTP_AUTH_CODE=YOUR_APP_AUTH_CODE_HERE
TEST_RECEIVER=my_test_inbox@example.com
```


### 第 9 课 `【核心必学】` `pathlib` 批量扫描文件夹、按后缀分类与安全归档

用 Python 自带的 **`pathlib`（管文件夹和路径的现代化小工具）** 代替容易写错斜杠的字符串拼接，Windows 的 `\` 和 macOS 的 `/` 会自动适配；下面代码里的 `shutil.copy2` 含义是**“复制文件并保留原修改时间”**（初学阶段只复制、不移动/不删原文件，心里最踏实）。

```python
from pathlib import Path
import shutil

src_dir = Path("data_raw/混合收件箱")
dst_root = Path("output/按类型归档")

CATEGORY_MAP = {
    ".xlsx": "表格", ".xls": "表格", ".csv": "表格",
    ".pdf": "PDF文档", ".docx": "Word文档",
    ".png": "图片", ".jpg": "图片", ".jpeg": "图片",
}

for file in src_dir.iterdir():
    if not file.is_file() or file.name.startswith("~$"):
        continue  # 跳过文件夹与 Excel 临时锁文件 ~$xxx.xlsx
    folder = CATEGORY_MAP.get(file.suffix.lower(), "其他")
    target_dir = dst_root / folder
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / file.name
    if not target.exists():  # 防覆盖同名文件
        shutil.copy2(file, target)  # 初学阶段优先 copy2 保留原文件，不直接 move
        print(f"已归档: {file.name} -> {target}")
```


> **安全细节**：`~$` 开头的隐藏文件是 Word/Excel 打开时产生的临时锁文件，批处理脚本**必须跳过它**，否则后续 `openpyxl` 读取会直接崩溃。

### 第 10 课 `【核心必学】` 批量重命名铁律：先 Dry-Run 干跑预览映射表，再一键执行

批量改 300 个发票文件名一旦规则写错，人工恢复能哭半天。铁律：**先做一次 Dry-Run（干跑预演：只打印“旧名 → 新名”预览表，绝不真正动你的文件）**，肉眼确认前几条没毛病后，再把脚本最后一行里的 `apply=False` 改成 `apply=True` 重新运行，才会真正执行改名。

```python
import csv
import json
from datetime import datetime
from pathlib import Path

def batch_rename(folder: Path, prefix: str, apply: bool = False) -> None:
    files = sorted(p for p in folder.iterdir() if p.is_file() and not p.name.startswith("~$"))
    plan = []
    for idx, src in enumerate(files, start=1):
        new_name = f"{prefix}_{idx:03d}{src.suffix.lower()}"
        plan.append({"old": str(src), "new": str(src.with_name(new_name))})

    # 检测目标重名冲突
    new_paths = [item["new"] for item in plan]
    if len(new_paths) != len(set(new_paths)):
        raise ValueError("发现目标文件名冲突，已中止！")

    print(f"预览前 5 条（共 {len(plan)} 条）：")
    for item in plan[:5]:
        print(f"  {Path(item['old']).name}  -->  {Path(item['new']).name}")

    if not apply:
        print("当前为 Dry-Run 干跑模式，未修改任何文件。核对无误后设 apply=True 执行。")
        return

    # 执行前写撤销日志
    log_path = Path("logs") / f"rename_undo_{datetime.now():%Y%m%d_%H%M%S}.json"
    log_path.parent.mkdir(exist_ok=True)
    log_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")

    for item in plan:
        Path(item["old"]).rename(item["new"])
    print(f"执行完成！撤销清单已保存：{log_path}")

batch_rename(Path("data_backup/发票原件"), prefix="2026Q1_报销发票", apply=False)
```


### 第 11 课 `【核心必学】` 写一份撤销脚本（Rollback JSON）：改错文件名 1 秒还原

只要上一课保存了 `rename_undo_xxxx.json`，改错名就能安全倒序还原：

```python
import json
from pathlib import Path

def rollback(undo_json: Path) -> None:
    plan = json.loads(undo_json.read_text(encoding="utf-8"))
    # 倒序还原，降低链表式重命名冲突风险
    for item in reversed(plan):
        cur, orig = Path(item["new"]), Path(item["old"])
        if cur.exists() and not orig.exists():
            cur.rename(orig)
            print(f"已还原: {cur.name} -> {orig.name}")
        else:
            print(f"跳过（不存在或原名被占用）: {cur} -> {orig}")

# rollback(Path("logs/rename_undo_20260401_103000.json"))
```


> **提示**：同样思路也适用于批量移动和归档——永远留下 `(src, dst)` 的 JSON 清单，这比事后找 IT 恢复回收站靠谱一百倍。

---

## 阶段三：openpyxl 与 pandas 表格批处理与对账（第 12–17 课）

### 第 12 课 `【核心必学】` `openpyxl` 基础：读写单元格、区分 `data_only=True` 与公式保留

`openpyxl` 适合**精确修改已有模板、保留边框字体样式与公式**（仅支持 `.xlsx`，老 `.xls` 需先另存为 `.xlsx`）：

```python
from openpyxl import load_workbook

# 1. 只读结果值（例如读取 Excel 已经算好的公式结果）
wb_val = load_workbook("data_raw/月报模板.xlsx", data_only=True)
print("B10 缓存计算结果:", wb_val["汇总"]["B10"].value)

# 2. 需要修改并回存时，绝不要开 data_only=True，否则所有公式会被覆盖成死数字！
wb = load_workbook("data_raw/月报模板.xlsx")
ws = wb["汇总"]
ws["B2"] = "2026年04月"
ws["C5"] = 128500.50
ws["C5"].number_format = '#,##0.00'
wb.save("output/2026年04月_月报.xlsx")
```


> **新手速懂**：`data_only=True` ＝只看 Excel 算好的“最终答案”，**绝对不要用这个模式保存文件**，否则原本的 `=SUM(...)` 公式会被永久覆盖成死数字！所以上面代码老老实实读两遍：第一遍只读值、第二遍改模板并保存新文件。
> **经典大坑**：用 `openpyxl` 写入新公式（如 `ws["D2"] = "=B2*C2"`）后保存，它**不会**替你计算公式值；下次别人若直接用 `data_only=True` 读取会拿到 `None`，除非先用 Excel 打开保存一次缓存值。

### 第 13 课 `【核心必学】` 多 Sheet 与多工作簿合并：统一表头并打上来源标签

分公司发来 12 张格式一致的销售表，合并时一定要多加一列 **`来源文件`** 和 **`来源Sheet`**（工作表标签名），出问题 10 秒追溯到责任人。下面三个关键参数先看懂：① `sheet_name=None` ＝一次性把这个文件里的**全部工作表**都读进来；② `dtype={"工号": str}` ＝强制把工号当文字读，**保住前导零 `0012` 不丢**；③ `ignore_index=True` ＝合并后重新从 `0` 排好行号。

```python
from pathlib import Path
import pandas as pd

def merge_excels(folder: Path, out_file: Path) -> pd.DataFrame:
    frames = []
    for path in sorted(folder.glob("*.xlsx")):
        if path.name.startswith("~$"):
            continue
        sheets = pd.read_excel(path, sheet_name=None, dtype={"工号": str, "订单号": str})
        for sheet_name, df in sheets.items():
            if df.empty:
                continue
            df.columns = [str(c).strip() for c in df.columns]  # 去表头隐藏空格
            df["来源文件"] = path.name
            df["来源Sheet"] = sheet_name
            frames.append(df)

    merged = pd.concat(frames, ignore_index=True)
    merged.to_excel(out_file, index=False)
    print(f"合并完成：{len(frames)} 个工作表，总计 {len(merged)} 行 -> {out_file}")
    return merged

merge_excels(Path("data_raw/门店月报"), Path("output/全国月报合并.xlsx"))
```


### 第 14 课 `【核心必学】` 按部门/门店一键拆表，保留样式、数字格式与自动列宽

按“门店/部门”一键拆成多个独立 `.xlsx` 文件，并自动美化表头、估算中英文混合列宽（中文比英文胖，按 2 格算）。代码中 `ws.freeze_panes = "A2"` ＝**冻结第 1 行表头**（往下翻滚动条时表头始终固定可见）；`ws.auto_filter.ref` ＝**给第 1 行自动加上筛选下拉小箭头**。运行完去 `output/按门店拆分/` 文件夹查看成果！

```python
from pathlib import Path
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment

def auto_fit_width(ws) -> None:
    for col in ws.columns:
        max_len = 0
        col_letter = col[0].column_letter
        for cell in col:
            val = "" if cell.value is None else str(cell.value)
            # 简单估算中文字符占 2 宽度
            width = sum(2 if ord(ch) > 127 else 1 for ch in val)
            max_len = max(max_len, width)
        ws.column_dimensions[col_letter].width = min(max_len + 4, 48)

df = pd.read_excel("output/全国月报合并.xlsx", dtype={"工号": str, "订单号": str})
out_dir = Path("output/按门店拆分")
out_dir.mkdir(parents=True, exist_ok=True)

for store, group in df.groupby("门店", dropna=False):
    safe_name = str(store).strip().replace("/", "_").replace("\\", "_") or "未填写门店"
    fp = out_dir / f"{safe_name}_月报.xlsx"
    group.to_excel(fp, index=False)

    wb = load_workbook(fp)
    ws = wb.active
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="15803D")
        cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.freeze_panes = "A2"          # 冻结表头
    ws.auto_filter.ref = ws.dimensions  # 自动打开筛选箭头
    auto_fit_width(ws)
    wb.save(fp)
```


### 第 15 课 `【核心必学】` `pandas` 入门：读大表、清洗空值/空格/重复行与类型转换

把 `pandas.DataFrame` 想象成“放在内存里的超快 Excel 表格”，没有卡顿的滚动条，10 万行清洗不到 1 秒。代码里的 `errors="coerce"` 非常贴心：遇到填错的“假日期”（比如写成 `2026/13/45` 或 `待定`）**不会直接崩溃报错**，而是悄悄变成空白标记 `NaT`，方便下一步单独挑出存进 `异常日期明细.xlsx` 交回业务员核对。

```python
import pandas as pd

df = pd.read_excel("data_raw/客户订单.xlsx", dtype={"手机号": str, "订单号": str})

# 1. 清洗列名与文本首尾空格
df.columns = df.columns.str.strip()
for col in ["客户名", "大区", "状态"]:
    if col in df.columns:
        df[col] = df[col].astype("string").str.strip()

# 2. 日期与金额强转（errors="coerce" 把非法值变成 NaT/NaN 便于排查，不直接报错中断）
df["下单日期"] = pd.to_datetime(df["下单日期"], errors="coerce")
df["金额"] = pd.to_numeric(df["金额"], errors="coerce").fillna(0.0)

# 3. 检查脏数据行并单独留痕
bad_dates = df[df["下单日期"].isna()]
if not bad_dates.empty:
    bad_dates.to_excel("output/异常日期明细.xlsx", index=False)

# 4. 去重（按订单号保留最新一条）
df = df.sort_values("下单日期").drop_duplicates(subset=["订单号"], keep="last")
print("清洗后行数:", len(df), "总金额:", round(df["金额"].sum(), 2))
```


### 第 16 课 `【核心必学】` 多表 `merge` 汇总对账：比 `VLOOKUP` 快百倍的差异定位

财务月底最痛的“系统导出的订单金额 vs 银行实际到账金额”核对，用 **`how="outer"`（全外连接：左边有右边没有、右边有左边没有、两边都有的单号全都不漏留下来）** 搭配 **`indicator=True`（自动新增 `_merge` 列标明这单是“两边都有 `both`”“只在 ERP `left_only`”还是“只在银行 `right_only`”）**，一次抓出全部三种差异：

```python
import pandas as pd

erp = pd.read_excel("data_raw/ERP订单.xlsx", dtype={"订单号": str})
bank = pd.read_excel("data_raw/银行流水.xlsx", dtype={"订单号": str})

# 聚合防一对多重复放大金额
erp_g = erp.groupby("订单号", as_index=False)["ERP金额"].sum()
bank_g = bank.groupby("订单号", as_index=False)["银行到账"].sum()

check = erp_g.merge(bank_g, on="订单号", how="outer", indicator=True)
check["ERP金额"] = check["ERP金额"].fillna(0.0)
check["银行到账"] = check["银行到账"].fillna(0.0)
check["差额"] = (check["ERP金额"] - check["银行到账"]).round(2)

# 只筛出异常：任一边缺失或差额超过 0.01 元
diff = check[(check["_merge"] != "both") | (check["差额"].abs() > 0.01)]
diff.to_excel("output/月度对账差异清单.xlsx", index=False)
print(f"核对总数 {len(check)}，异常 {len(diff)} 笔。")
```


> **对账铁律**：`merge` 前**必须**先检查主键是否唯一或先 `groupby` 汇总！否则一边有 2 条同单号、另一边有 3 条，连接后会炸出 `2 × 3 = 6` 条，金额翻倍翻到怀疑人生。

### 第 17 课 `【进阶精通】` openpyxl 与 pandas 协作模式：pandas 算数据，openpyxl 美化交付

单用 `pandas.to_excel` 出来的表只有黑白裸数据；单用 `openpyxl` 写复杂聚合又很啰嗦。**强强联合的标准写法**是：用 `pandas` 做清洗/对账/透视，再把结果写入预先设计好字体、Logo、表头颜色和公式的 `openpyxl` 模板中：

```python
import pandas as pd
from openpyxl import load_workbook

summary = pd.DataFrame([
    {"大区": "华东", "销售额": 582000, "同比": 0.145},
    {"大区": "华南", "销售额": 419000, "同比": 0.082},
    {"大区": "华北", "销售额": 310500, "同比": -0.023},
])

wb = load_workbook("templates/高层周报模板.xlsx")
ws = wb["大区汇总"]

start_row = 4  # 模板第 1-3 行留给标题、说明和美化表头
for offset, row in summary.iterrows():
    r = start_row + offset
    ws.cell(r, 1, row["大区"])
    ws.cell(r, 2, row["销售额"]).number_format = "#,##0"
    ws.cell(r, 3, row["同比"]).number_format = "0.0%"

wb.save("output/本周高层周报_已美化.xlsx")
```


---

## 阶段四：Word、PDF 与可视化周报自动生成（第 18–22 课）

### 第 18 课 `【核心必学】` `python-docx` 套模板批量生成合同、通知书与在职证明

核心技巧：在 Word 模板里放英文占位符（如 `{{NAME}}`、`{{SALARY}}`），**注意在 Word 里整段一次性输入占位符**，别输一半改字体颜色——Word 底层会把同一个词拆成多个 `run`（文字碎片），导致 `replace` 匹配不到。**保险写法**：先在记事本敲好 `{{NAME}}` 再复制粘贴进 Word，然后统一调字号加粗。

```python
from pathlib import Path
import pandas as pd
from docx import Document

def fill_docx(template_path: Path, out_path: Path, mapping: dict[str, str]) -> None:
    doc = Document(template_path)
    def replace_in_para(para):
        if any(k in para.text for k in mapping):
            text = para.text
            for k, v in mapping.items():
                text = text.replace(k, v)
            # 简单版保留段落样式；如需段内混排粗细体，改用 run 级替换或 docxtpl 库
            if para.runs:
                para.runs[0].text = text
                for r in para.runs[1:]:
                    r.text = ""
    for p in doc.paragraphs:
        replace_in_para(p)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    replace_in_para(p)
    doc.save(out_path)

roster = pd.read_excel("data_raw/入职名单.xlsx", dtype={"身份证号": str})
out_dir = Path("output/批量录用通知书")
out_dir.mkdir(parents=True, exist_ok=True)
for _, r in roster.iterrows():
    fill_docx(
        Path("templates/录用通知书模板.docx"),
        out_dir / f"录用通知书_{r['姓名']}.docx",
        {"{{NAME}}": str(r["姓名"]), "{{DEPT}}": str(r["部门"]), "{{DATE}}": str(r["入职日期"])},
    )
```


### 第 19 课 `【核心必学】` `pypdf` 批量合并、拆分、提取页面与加防伪文字水印

处理合同扫描包和归档附件时，`pypdf` 能省掉大量付费 PDF 工具开销。**小细节**：代码里的 `"wb"` 表示“按**二进制原样写入**（Write Binary）”，PDF、图片、Excel 都不是纯文本，必须带 `b` 才不会损坏文件；若遇到带打开密码的加密 PDF，需先调用 `reader.decrypt("密码")`。

```python
from pathlib import Path
from pypdf import PdfReader, PdfWriter

# 1. 合并指定目录下全部 PDF
writer = PdfWriter()
for pdf in sorted(Path("data_raw/待合并附件").glob("*.pdf")):
    writer.append(str(pdf))
with open("output/年度归档合并包.pdf", "wb") as f:
    writer.write(f)

# 2. 按单页拆分成独立文件
reader = PdfReader("output/年度归档合并包.pdf")
split_dir = Path("output/单页拆分")
split_dir.mkdir(parents=True, exist_ok=True)
for i, page in enumerate(reader.pages, start=1):
    w = PdfWriter()
    w.add_page(page)
    with open(split_dir / f"page_{i:03d}.pdf", "wb") as f:
        w.write(f)

# 3. 批量叠加单页透明水印（提前准备一张透明底 watermark.pdf）
wm_page = PdfReader("templates/watermark.pdf").pages[0]
watermarked = PdfWriter()
for page in reader.pages:
    page.merge_page(wm_page)
    watermarked.add_page(page)
with open("output/已加水印归档包.pdf", "wb") as f:
    watermarked.write(f)
```


### 第 20 课 `【核心必学】` `pdfplumber` 提取电子版 PDF 中的表格与关键字段

**3 秒区分真假电子 PDF**：打开 PDF 用鼠标拖一下文字——**能拖出蓝色选区并复制**的叫“电子版 PDF”，`pdfplumber` 可直接无损抽表；**拖不动、只能整张画个框**的是“图片型扫描件”，抽出来是空的，必须先走本地离线 OCR（文字识别，切勿把敏感合同扔到公网 OCR 网站！）。

```python
import pdfplumber
import pandas as pd

rows = []
with pdfplumber.open("data_raw/电子版对账单.pdf") as pdf:
    for page_no, page in enumerate(pdf.pages, start=1):
        tables = page.extract_tables()
        for t in tables:
            if not t:
                continue
            for row in t:
                cleaned = [(c or "").replace("\n", " ").strip() for c in row]
                rows.append([page_no] + cleaned)

if rows:
    df = pd.DataFrame(rows)
    df.to_excel("output/PDF提取明细.xlsx", index=False)
    print(f"成功提取 {len(rows)} 行表格数据。")
else:
    print("未提取到表格，可能是无边框表格或纯图片扫描件。")
```


> **进阶小技巧**：若 PDF 表格没有竖线边框，在 `extract_tables(table_settings={"vertical_strategy": "text", "horizontal_strategy": "text"})` 中切到文本对齐策略，准确率会大幅上升。

### 第 21 课 `【核心必学】` `matplotlib` 自动生成中文周报折线/柱状图并嵌入 Excel

解决 `matplotlib` 中文变方框（`□□□`）和负号消失，只需加两行 `rcParams`：

```python
import matplotlib.pyplot as plt
from openpyxl import load_workbook
from openpyxl.drawing.image import Image as XLImage

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC"]
plt.rcParams["axes.unicode_minus"] = False

regions = ["华东", "华南", "华北", "西南"]
sales = [58.2, 41.9, 31.1, 22.4]

fig, ax = plt.subplots(figsize=(6.4, 3.6), dpi=160)
bars = ax.bar(regions, sales, color="#15803D", width=0.55)
ax.set_title("各区域月度销售额（万元）", fontsize=12, fontweight="bold")
ax.bar_label(bars, fmt="%.1f", padding=3)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
fig.tight_layout()
chart_path = "output/sales_bar.png"
fig.savefig(chart_path)
plt.close(fig)

wb = load_workbook("output/本周高层周报_已美化.xlsx")
ws = wb["大区汇总"]
ws.add_image(XLImage(chart_path), "E3")
wb.save("output/本周高层周报_含图版.xlsx")
```


### 第 22 课 `【进阶精通】` `openpyxl` 原生图表与条件格式：导出可继续交互编辑的报表

嵌入 PNG 图片适合发邮件和微信，但如果老板想在 Excel 里改一个数、柱子立刻跟着动，就改用 `openpyxl` **原生图表 + 条件格式（红绿标色）**：

```python
from openpyxl import load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Font

wb = load_workbook("output/本周高层周报_已美化.xlsx")
ws = wb["大区汇总"]

# 条件格式：同比 < 0 标红
ws.conditional_formatting.add(
    "C4:C6",
    CellIsRule(operator="lessThan", formula=["0"], font=Font(color="DC2626", bold=True)),
)

# 添加原生柱状图
chart = BarChart()
chart.title = "各区域销售额"
chart.y_axis.title = "元"
data = Reference(ws, min_col=2, min_row=3, max_row=6)
cats = Reference(ws, min_col=1, min_row=4, max_row=6)
chart.add_data(data, titles_from_data=True)
chart.set_categories(cats)
ws.add_chart(chart, "E18")
wb.save("output/本周高层周报_原生图表.xlsx")
```


---

## 阶段五：安全邮件、定时运行与端到端实战闭环（第 23–28 课）

### 第 23 课 `【核心必学】` `smtplib` + `email` 安全发信：授权码、SSL 端口与附件封装

三大安全规则：**用邮箱客户端独立授权码（不是登录密码）**、**走 SSL/TLS 加密端口（常用 `465` 直接加密，部分邮箱用 `587` 搭配 `starttls`）**、**凭据全走 `.env`**。

> **高频报错 `535 Authentication failed` 怎么办？** 99% 是你把“邮箱网页登录密码”填进了 `SMTP_AUTH_CODE`——去邮箱网页设置里重新生成一个独立授权码（无空格）粘贴进 `.env` 保存再跑即可。

```python
import mimetypes
import os
import smtplib
from email.message import EmailMessage
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

def build_email(to_addr: str, subject: str, body: str, attachment: Path | None = None) -> EmailMessage:
    msg = EmailMessage()
    msg["From"] = os.environ["SMTP_USER"]
    msg["To"] = to_addr
    msg["Subject"] = subject
    msg.set_content(body)
    if attachment and attachment.exists():
        ctype, _ = mimetypes.guess_type(attachment.name)
        maintype, subtype = (ctype or "application/octet-stream").split("/", 1)
        msg.add_attachment(
            attachment.read_bytes(),
            maintype=maintype,
            subtype=subtype,
            filename=attachment.name,
        )
    return msg

def send_email(msg: EmailMessage) -> None:
    with smtplib.SMTP_SSL(os.environ["SMTP_HOST"], int(os.environ.get("SMTP_PORT", 465))) as smtp:
        smtp.login(os.environ["SMTP_USER"], os.environ["SMTP_AUTH_CODE"])
        smtp.send_message(msg)
```


### 第 24 课 `【核心必学】` 个性化批量发邮件：限速退避、测试收件箱预览与防群发事故

工资条或客户账单发错一次就是严重事故！群发脚本必须内置三道保险栓：**`DRY_RUN` 只生成 `.eml` 草稿供双击预览** → **`TEST_MODE` 全部重定向发到自己测试邮箱** → **真实发送加 `time.sleep(2–5)` 限速防封号**。

```python
import os
import time
from pathlib import Path
import pandas as pd

MODE = "DRY_RUN"  # 第一次必用 DRY_RUN 看 .eml 草稿 -> 改 TEST 发给自己 -> 确认无误再改 PROD 真发
test_addr = os.environ["TEST_RECEIVER"]
draft_dir = Path("output/邮件草稿")
draft_dir.mkdir(parents=True, exist_ok=True)

recipients = pd.read_excel("data_raw/发送名单.xlsx")
for idx, row in recipients.iterrows():
    real_to = str(row["邮箱"]).strip()
    target_to = test_addr if MODE == "TEST" else real_to
    subject = f"【{row['月份']}】{row['门店']} 月度经营汇总"
    body = f"{row['负责人']} 您好：\n附件为 {row['门店']} {row['月份']} 汇总报表，请查收并核对。"
    att = Path(f"output/按门店拆分/{row['门店']}_月报.xlsx")

    if not att.exists():
        print(f"跳过（附件缺失）: {row['门店']} -> {att}")
        continue

    msg = build_email(target_to, subject, body, att)
    if MODE == "DRY_RUN":
        (draft_dir / f"{idx+1:03d}_{row['门店']}.eml").write_bytes(bytes(msg))
    else:
        send_email(msg)
        print(f"已发送 [{MODE}]: {target_to} | {att.name}")
        time.sleep(3)  # 限速，避免触发 SMTP 频控封禁
```


### 第 25 课 `【进阶精通】` 跨平台定时任务：Windows 任务计划程序与 macOS `cron` 自动跑脚本

脚本写好了还要人每天早上 9 点去点运行，就不算全自动：

**Windows 任务计划程序（Task Scheduler）**：
1. 打开“任务计划程序” → 右侧 **创建基本任务** → 触发器选“每周一 08:30”。
2. 操作选“启动程序”：
   - **程序或脚本**：填 `.venv` 里的解释器绝对路径（例如 `E:\office-auto\.venv\Scripts\python.exe`）。
   - **添加参数**：`main.py`
   - **起始于（必填）**：`E:\office-auto`（不填工作目录会导致所有相对路径 `data_raw/` 找不到）。
3. 勾选“不管用户是否登录都要运行”（按公司安全策略决定），并先手动右键“运行”验证一次日志输出。

**macOS / Linux `cron`**：终端执行 `crontab -e`，加入下面一行（每周一 08:30 执行并记录输出）：

> **`cron` 5 个时间格大白话翻译**：`分(30)  时(8)  日(*)  月(*)  周几(1)` —— `*` 代表“每次都执行”，`1` 代表周一，合起来就是**“每周一早上 8:30 准时运行”**。

```cron
30 8 * * 1 cd /Users/you/office-auto && /Users/you/office-auto/.venv/bin/python main.py >> logs/cron.log 2>&1
```


### 第 26 课 `【进阶精通】` 工程化护栏：异常日志 `logging`、失败重试与断点续跑清单

无人值守跑脚本最怕“报错静默吞掉”和“跑到第 48 封断网，重跑导致前 47 个人收了两封邮件”。**大白话理解**：`logging` 相当于给脚本装个“行车记录仪”，每跑一步都在 `logs/run.log` 里记一行类似 `2026-04-01 08:30:02 [INFO] 已发送给 3/50` 的记录；`sent_done.json` 就是“已完成花名册”（断点续跑），重跑时自动跳过名单里已发过的人。

```python
import json
import logging
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("logs/run.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

DONE_FILE = Path("logs/sent_done.json")
sent_done = set(json.loads(DONE_FILE.read_text(encoding="utf-8"))) if DONE_FILE.exists() else set()

def mark_done(task_id: str) -> None:
    sent_done.add(task_id)
    DONE_FILE.write_text(json.dumps(sorted(sent_done), ensure_ascii=False, indent=2), encoding="utf-8")

# 在循环内判断：
# if task_id in sent_done: logging.info("已处理跳过: %s", task_id); continue
# try: ... mark_done(task_id) except Exception as e: logging.exception("失败 %s", task_id)
```


> **提示**：如果需要把“脚本完成/异常告警”主动推到团队聊天群，可对接 [《飞书/钉钉/企微二次开发》](../feishu-dingtalk-wecom-dev-course/飞书钉钉企业微信二次开发与办公自动化实战教程.html)；如需合法合规地自动拉取公开网页报表数据，务必先阅读 [《合法数据采集与自动化》](../web-scraping-compliance-course/合法数据采集与自动化_Playwright_Scrapy与合规红线教程.html)。

### 第 27 课 `【进阶精通】` 交付给不懂代码的同事：双击 `.bat` / `.command` 启动器与参数配置表

同事没有 VS Code，也不懂终端命令。把可变参数（月份、税率、阈值、模式）抽成一张简单的 `配置表.xlsx`，再提供一个双击即跑的启动脚本：

> **脚本里两个看不懂的暗码翻译**：`chcp 65001` ＝切换终端为 `UTF-8` 防止中文变乱码；`cd /d "%~dp0"` ＝**自动把工作目录切到这个 `.bat` 文件所在的文件夹**（不加这一行，双击运行经常会找不到 `data_raw/` 文件夹！）。

Windows `一键生成月报.bat`（放项目根目录，编码选 UTF-8 / ANSI 无乱码）：

```bat
@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo [错误] 未找到虚拟环境，请联系维护人检查安装。
    pause
    exit /b 1
)
".venv\Scripts\python.exe" main.py
echo.
echo 运行结束，请查看 output 文件夹和 logs\run.log。
pause
```


macOS `一键生成月报.command`（赋予可执行权限 `chmod +x`）：

```bash
#!/bin/bash
cd "$(dirname "$0")"
./.venv/bin/python main.py
echo "运行结束，请查看 output 文件夹。"
```


> **交付习惯**：配一页 5 行《使用说明》：① 把新表丢进 `data_raw/`；② 确认没有用 Excel 打开目标文件；③ 双击启动脚本；④ 打开 `output/` 抽查 3 条数字；⑤ 异常发 `logs/run.log` 截图。

### 第 28 课 `【核心必学】` 综合实战闭环：月度销售多表合并 → 清洗核对 → 报表图表 → PDF → 邮件草稿

把前面 27 课串成一条标准化的端到端月报流水线。**第一次跑通验收建议**：先新建 2 个各含 3 行假数据的测试门店表，把整个流程跑通并逐个双击检查生成的 Excel、图表、PDF 和 `.eml` 草稿，确认无误后再换进真实业务数据。

```text
data_raw/门店销售/*.xlsx  +  data_raw/财务回款.xlsx
         │
         ▼ [1. 自动备份] copytree -> data_backup/202604_run/
         │
         ▼ [2. 合并清洗] pandas 读取全门店(dtype=str) -> 去空格/去重/异常日期落盘
         │
         ▼ [3. 对账汇总] merge(outer, indicator=True) 导出差异表 + 大区透视汇总
         │
         ▼ [4. 图表美化] openpyxl 填模板 + matplotlib 生成高清对比图嵌入
         │
         ▼ [5. 分表/PDF] 按门店拆分独立报告 + pypdf 合并附带说明文档并加水印
         │
         ▼ [6. 安全发信] 默认 DRY_RUN 输出 .eml 草稿 -> 人工抽查 -> 切 PROD + 限速 + 断点续跑
```


**上线前核对骨架代码（`pipeline.py`）**：

```python
import logging
import shutil
from datetime import datetime
from pathlib import Path

def run_monthly_pipeline(month_tag: str, send_mode: str = "DRY_RUN") -> None:
    raw_dir = Path("data_raw")
    backup_dir = Path("data_backup") / f"{month_tag}_{datetime.now():%Y%m%d_%H%M%S}"
    out_dir = Path("output") / month_tag
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. 强制备份，不留后患
    shutil.copytree(raw_dir, backup_dir)
    logging.info("已完成原始文件备份: %s", backup_dir)

    # 2-6. 依次调用前面课程封装好的模块函数（每一步单独 try/except 并落盘摘要）
    # merged = merge_excels(raw_dir / "门店销售", out_dir / "01_全国合并明细.xlsx")
    # diff = reconcile(merged, raw_dir / "财务回款.xlsx", out_dir / "02_对账差异.xlsx")
    # build_beautified_report(merged, out_dir / "03_高层月报含图.xlsx")
    # split_by_store(merged, out_dir / "04_门店分表")
    # merge_and_watermark_pdfs(raw_dir / "合同附件", out_dir / "05_归档水印包.pdf")
    # dispatch_emails(send_mode=send_mode, report_dir=out_dir / "04_门店分表")
    logging.info("流水线执行完毕 [mode=%s]，请复核 %s", send_mode, out_dir)
```


---

## 附录

### 附录 A：办公自动化常用库速查与安装命令表

| 库名 | 核心用途 | 安装命令 | 是否内置 |
| --- | --- | --- | --- |
| `pathlib` / `shutil` | 路径管理、文件遍历、备份、归档、重命名 | 无需安装 | 内置 |
| `logging` / `json` / `csv` | 日志留痕、撤销清单、断点续跑 | 无需安装 | 内置 |
| `smtplib` / `email` | 封装附件并通过 SSL 安全发送邮件 | 无需安装 | 内置 |
| `python-dotenv` | 从 `.env` 读取邮箱授权码等私密配置 | `pip install python-dotenv` | 第三方 |
| `openpyxl` | 精确读写 `.xlsx`、保留公式与样式、原生图表 | `pip install openpyxl` | 第三方 |
| `pandas` | 大表清洗、去重、分组汇总、多表 `merge` 对账 | `pip install pandas` | 第三方 |
| `python-docx` | 套模板批量生成 `.docx` 合同/通知书/证明 | `pip install python-docx` | 第三方 |
| `pypdf` | PDF 合并、拆分、提取页、叠加水印 | `pip install pypdf` | 第三方 |
| `pdfplumber` | 提取电子版 PDF 中的表格与坐标文本 | `pip install pdfplumber` | 第三方 |
| `matplotlib` | 自动生成高清中文统计图并存为 PNG | `pip install matplotlib` | 第三方 |

### 附录 B：高频报错（编码 / 权限 / 文件被占用 / 乱码）排查表

| 报错关键词 | 真实原因 | 一招解决 |
| --- | --- | --- |
| `PermissionError: [Errno 13]` | 目标 Excel/PDF 正被 Office 或 WPS 打开占锁 | 关闭对应软件后再跑；写入新文件名加时间戳避开占用 |
| `UnicodeDecodeError: 'gbk' codec` | Windows 默认按 GBK 读 UTF-8 CSV | 统一显式传 `encoding="utf-8-sig"`（Excel 双击不乱码） |
| `ModuleNotFoundError` | VS Code 选错系统 Python 没进 `.venv` | 重新 `Select Interpreter` 选择 `.venv` 里的解释器 |
| `BadZipFile: File is not a zip file` | 文件其实是老格式 `.xls` 或伪装成 `.xlsx` 的网页/CSV | 用 Excel 另存为真正 `.xlsx` 或用 `read_csv` 检查 |
| 中文图表显示 `□□□` | `matplotlib` 未指定中文字体 | 设置 `plt.rcParams["font.sans-serif"]` 为本机已装中文字体 |
| `openpyxl` 读出公式结果是 `None` | 写入公式后 Excel 从未打开缓存计算结果 | 在 Excel 中打开保存一次，或直接在 Python 里用 `pandas` 计算好再填值 |
| `SMTPAuthenticationError (535)` | 用了邮箱登录密码而不是客户端独立授权码 | 去邮箱设置开启 SMTP 并生成专用授权码更新 `.env` |
| `openpyxl` 写回后原表公式全变死值 | 加载时误用了 `data_only=True` 后再 `save()` | 只要涉及回存，务必去掉 `data_only=True` |

### 附录 C：敏感办公数据安全与上线前检查单

- [ ] 执行任何批量重命名、修改、归档或邮件发送前，`data_raw/` 已完整备份到 `data_backup/` 且脚本永不原地覆盖原文件。
- [ ] 批量重命名已通过 Dry-Run 预览并生成 `rename_undo_*.json` 撤销清单。
- [ ] `.env` 中的邮箱授权码、账号与 API Key 均未硬编码进 `.py` 或随代码包发给他人。
- [ ] 未把含薪资、身份证号、银行卡号、客户名单或未公开财报的文件上传至公网在线转换/OCR/AI 网站。
- [ ] 未双击运行来历不明的 `.xlsm` 宏文件或陌生脚本。
- [ ] 涉及前导零的编号（工号、邮编、身份证、订单号、手机号）在读取时全部强制指定 `dtype=str`。
- [ ] 对账前已核对主键唯一性或先 `groupby` 汇总，防止一对多连接导致金额翻倍。
- [ ] 群发邮件前已完成 `DRY_RUN`（抽查 `.eml`）→ `TEST`（发自己测试箱）两轮验证，且 `PROD` 开启限速与断点续跑。
- [ ] 定时任务已配置正确的工作目录（“起始于”）并完成至少一次手动试跑与日志检查。

### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`CSV`** | Comma-Separated Values | 逗号分隔纯文本表格，Excel 和代码都能直接读写 |
| **`SSL`** | Secure Sockets Layer | 旧版加密协议名称，现实际都用更安全的 TLS 1.2/1.3 |
| **`OCR`** | Optical Character Recognition | 光学字符识别：把图片/扫描 PDF 文字转成可复制文本 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`UTF-8`** | Unicode Transformation Format 8-bit | 全球通用文字编码，保存文本和代码默认选它防中文乱码 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
