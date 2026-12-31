# 数据分析与办公自动化（12 课 + 2 附录）


> **前置知识与定位**：会基础电脑操作和四则运算即可从阶段一开始。阶段二覆盖日常表格分析；阶段三建议配合 [《MySQL》](../mysql-zero-to-job/MySQL零基础到精通完整教程.html) 或 [《PostgreSQL》](../postgresql-course/postgresql_complete_course.html)；阶段四建议先完成 [《Python 零基础》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html) 与 [《数理逻辑桥接课》](../cs-math-logic-foundation/程序员与AI零基础数理逻辑桥接课.html)。

## 阶段一：数据分析思维与脏数据清洗（第 1–3 课）

### 第 1 课 `【零基础必修】` 数据分析不是背函数，而是“问对业务问题”

数据分析的核心产出不是复杂公式，而是可执行的业务判断。**生活类比**：报表像体温计，只报“38.5℃”没有指导意义，关键是回答三件事——**为何波动（定位根因）、相比基准是升是降（判断趋势）、下一步执行什么动作（决策建议）**。

执行分析遵循四步闭环：**对齐业务目标与指标口径**（例如销售额是否剔除已退款、测试单）→ **取数与清洗脏数据** → **按核心维度拆解对比找根因** → **输出带负责人、时间节点和预期收益的建议**。

#### 核心术语速查（零基础先对齐）

| 术语 | 大白话定义 | 常见误区 |
| --- | --- | --- |
| **指标口径** | 某个数字到底怎么算、包含哪些数据、剔除哪些数据 | 同一个“GMV”，运营含退货、财务不含退货 |
| **维度** | 用来切分数字的标签（如日期、大区、渠道、品类） | 只看全国总数，不做地区与渠道拆分 |
| **度量** | 可汇总计算的数值（如金额、订单数、访问人数） | 把邮政编码、订单号误当作数字求和 |
| **UV / PV** | UV 为去重人数，PV 为累计访问/操作次数 | 用 UV 做分子、PV 做分母导致转化率失真 |
| **粒度** | 一行数据代表的最小业务单位（如“一笔订单”或“一件商品”） | 混淆订单级与商品明细级导致金额重复相加 |

#### 数据分析完整链路与工具分工

```text
业务问题与口径定义
        │
        ▼
数据采集 / 取数 (SQL / 导出 CSV·XLSX)
        │
        ▼
清洗与结构转换 (Power Query / Pandas)
        │
        ▼
指标计算与维度拆解 (透视表 / SQL 窗口 / Pandas)
        │
        ▼
可视化看板与结论汇报 (Excel / Power BI / Superset)
```

| 阶段 | 主流工具 | 适用数据量级 | 核心优势 |
| --- | --- | --- | --- |
| 桌面快速分析 | Excel / WPS（`XLOOKUP` / 透视表 / Power Query） | ≤ 几十万行 | 上手快、交付直观 |
| 数据库批量取数 | SQL（MySQL / PostgreSQL / DuckDB） | 百万至亿级行 | 性能稳定、脚本可复现 |
| 自动化批处理 | Python Pandas / Polars / Matplotlib | 多文件定时任务 | 规则固化、可版本管理 |
| 持续监控看板 | Power BI / Tableau / Metabase / Superset | 团队共享定期刷新 | 权限隔离、交互联动 |

> **主流开发工具 / IDE**：写 Python 或 SQL 推荐使用 **VS Code（Python / Jupyter / SQL 扩展）**、**PyCharm** 或 **DBeaver**，不要用系统记事本编写代码与查询。

### 第 2 课 好表格的 3 条铁律（根治合并单元格问题）等 2 个连续主题

#### 1. 好表格的 3 条铁律（根治合并单元格问题）

给机器计算的**明细源表**与给汇报阅读的**展示报表**必须拆成两张独立 Sheet。明细源表只遵循三条规则：

1. **零合并单元格**：合并后筛选、排序、数据透视表、`XLOOKUP` 全部无法正常工作。
2. **一列一种纯数据类型**：把 `"199元（满减）"` 拆为纯数字列 `199.00` 与文本备注列 `"满减"`；日期统一 `YYYY-MM-DD`（如 `2026-12-26`）。
3. **一行一条完整记录，首行唯一列名**：禁止多级表头、空行分隔或表尾插入“合计”行（合计应由透视表或公式动态生成）。

**标准明细表示例**：

| order_id | order_date | region | amount | status | note |
| --- | --- | --- | --- | --- | --- |
| `O001` | `2026-12-01` | 华东 | `199.00` | 已付款 | 满减 |
| `O002` | `2026-12-01` | 华南 | `89.50` | 已退款 | 七天无理由 |

**错误做法 vs 正确做法**：

| 错误做法 | 后果 | 正确做法 |
| --- | --- | --- |
| 在明细表内合并“华东”覆盖 10 行 | 透视表与 `SUMIFS` 将第 2–10 行视为空白 | 取消合并并向下填充每一行的“华东” |
| 在明细表底部手工加“总计”行 | 建透视表或导出 Pandas 时总额被算两遍 | 明细表保持纯流水，汇总另建透视表或新 Sheet |
| 把“数量+单位”写成 `5件` | 无法直接求和、求平均 | 拆分为数字列 `qty=5` 与单位列 `unit=件` |

#### 2. 识别并修复 5 种高频脏数据

| 脏数据类型 | 典型症状 | 排查方式 | 修复方案 |
| --- | --- | --- | --- |
| **前后隐藏空格/不可见字符** | 文字看似相同却匹配失败 | `=LEN(A2)` 长度异常 | `=TRIM(CLEAN(A2))` 清理空格与换行 |
| **文本型数字** | 左上角绿三角，`SUM` 结果为 `0` | `=ISNUMBER(A2)` 返回 `FALSE` | 数据 → 分列 → 直接完成，或 `=VALUE(A2)` |
| **重复记录** | 同一订单导出多次导致虚高 | 条件格式查重 / `COUNTIF > 1` | 备份原表后按 `order_id` + 时间戳去重 |
| **缺失值混杂** | 空白、`NA`、`null`、`--` 并存 | 筛选检查非标准空值 | 区分“业务为 0”与“漏采”，漏采不得随意填 0 |
| **异常离群值** | 年龄 `280`、金额 `-9999` | 排序查看极值或箱线图 | 核实是否为测试单/退货单/录入错位，打标隔离 |

**金额精度提示**：涉及财务或结算汇总，不要盲目把带小数点的浮点结果四舍五入后直接对外报数；跨系统对账时优先保留分（整数）或 `DECIMAL` 口径，确保明细加总与汇总表分毫不差。

### 第 3 课 均值陷阱、同比环比与辛普森悖论等 2 个连续主题

#### 1. 均值陷阱、同比环比与辛普森悖论

- **均值 vs 中位数**：9 名员工月薪 `5,000`，1 名高管 `500,000`，算术平均数为 `54,500`（严重偏离多数人），中位数 `5,000` 才反映典型水平。遇到右偏分布（薪资、客单价、停留时长），必须**同时报告中位数与分位数（P25/P75/P90）**。
- **同比（YoY）vs 环比（MoM）**：季节性行业（羽绒服、冷饮、旅游）12 月比 11 月的**环比**暴涨主要受季节驱动，需结合**去年同期（同比）**判断真实经营增减：
  - `环比增长率 = (本期值 - 上期值) / 上期值`
  - `同比增长率 = (本期值 - 去年同期值) / 去年同期值`
- **辛普森悖论**：合并整体时 B 渠道转化率高于 A，但拆分到“新客”与“老客”两组后却是 A 均高于 B。原因是 B 渠道中本身转化率更高的老客占比极大。**下结论前必须按关键混杂维度（新老客、设备、大区）分层切片验证。**

#### 2. 指标拆解：乘法树、漏斗与留存

遇到“销售额下降 20%”，先按**乘法公式树**拆解到可干预因子：

```text
总销售额 = 进店流量 (UV) × 下单转化率 × 客单价 (AOV)
                              │
                              ├─► 详情页到达率 = 详情 UV / 进店 UV
                              ├─► 加购率       = 加购 UV / 详情 UV
                              └─► 支付转化率   = 支付 UV / 加购 UV
```

**拆解排查示例**：销售额由 `100,000` 降至 `80,000`：
- 流量：`10,000 → 10,000`（稳定，排除渠道投放波动）
- 客单价：`200 → 200`（稳定，排除定价与促销变动）
- 转化率：`5.0% → 4.0%`（相对下降 `20%`，核心问题所在）→ 下钻漏斗后发现“加购 → 支付”环节下跌，定位为支付网关超时或运费规则变更。

**漏斗口径规则**：统一按去重用户（UV）计算，注明统计时间窗（如“进店后 24 小时内支付”），并区分“单步转化率（当前步/上一步）”与“整体转化率（当前步/第一步）”。

## 阶段二：Excel / 表格软件实战（第 4–6 课）

### 第 4 课 `【核心必学】` 高频多条件汇总函数与绝对引用

```excel
// 华东区且状态为“已付款”的总金额（所有范围行数必须一致，用 $ 锁定）
=SUMIFS($D$2:$D$1000, $C$2:$C$1000, "华东", $E$2:$E$1000, "已付款")

// 满足多条件的订单数量
=COUNTIFS($C$2:$C$1000, "华东", $E$2:$E$1000, "已付款")

// 多条件均值（无匹配时配合 IFERROR 防止 #DIV/0!）
=IFERROR(AVERAGEIFS($D$2:$D$1000, $C$2:$C$1000, "华东", $E$2:$E$1000, "已付款"), 0)

// 安全除法（避免分母为 0 报错扩散）
=IFERROR(B2 / C2, 0)

// 多条件逻辑判断（优于多层嵌套 IF）
=IFS(D2>=500, "高客单", D2>=200, "中客单", D2>0, "低客单", TRUE, "异常")
```

**错误做法 vs 正确做法**：下拉填充时写 `SUMIFS(D2:D1000, C2:C1000, G2)` 会导致引用区域逐行下移漏算顶部数据；按 `F4` 锁死数据区域为 `$D$2:$D$1000` 与 `$C$2:$C$1000`，仅让条件单元格 `G2` 相对变化。

**进阶动态数组与加权汇总公式（现代 Excel / WPS）**：

```excel
// 提取不重复的华东区订单品类并按字母升序排列
=SORT(UNIQUE(FILTER($F$2:$F$1000, ($C$2:$C$1000="华东")*($E$2:$E$1000="已付款"), "无记录")))

// 加权平均客单价 / 毛利率（替代“平均值的平均值”错误算法）
=IFERROR(SUMPRODUCT($D$2:$D$1000, $G$2:$G$1000) / SUM($D$2:$D$1000), 0)

// 按条件统计不重复下单客户数（Excel 365 / 新版 WPS）
=COUNTA(UNIQUE(FILTER($B$2:$B$1000, $E$2:$E$1000="已付款")))
```

**常用高频分析快捷键（Windows / macOS 对应 Ctrl↔Cmd）**：`Ctrl+Shift+↓/→` 秒选连续数据块；`Ctrl+T` 建超级表；`Ctrl+Shift+L` 开关筛选；`Alt+=` 自动求和；`Ctrl+;` 输入当前日期；`F4` 切换相对/绝对引用；`Ctrl+E` 快速填充（智能拆列合并）。

### 第 5 课 用 `XLOOKUP` 与 `INDEX/MATCH` 替代脆弱 `VLOOKUP等 3 个连续主题

#### 1. 用 `XLOOKUP` 与 `INDEX/MATCH` 替代脆弱 `VLOOKUP

`VLOOKUP` 依赖从左向右数固定列号，中间插入一列即错位，且忽略第 4 参数时默认做近似匹配。现代 Excel 与新版 WPS 优先使用 `XLOOKUP`：

```excel
// 在 A 列精确查找 G2 订单号，返回对应 D 列金额；找不到返回 "未匹配"
=XLOOKUP(G2, $A$2:$A$1000, $D$2:$D$1000, "未匹配", 0)

// 从右向左查找或一次返回多列（H 列为目标结果首列）
=XLOOKUP(G2, $D$2:$D$1000, $A$2:$C$1000, "未匹配")

// 兼容旧版 Excel（无 XLOOKUP 函数时使用）
=IFERROR(INDEX($D$2:$D$1000, MATCH(G2, $A$2:$A$1000, 0)), "未匹配")
```

**匹配失败排查顺序**：① 检查两侧类型（数字 `1001` 与文本 `"1001"` 不相等）；② 用 `=TRIM(CLEAN(A2))` 去不可见空格与换行符；③ 检查查找值是否含前导零被 Excel 自动吞掉。

#### 2. 文本与日期清洗高频公式

```excel
=TRIM(CLEAN(A2))                 // 移除首尾/多余空格与不可见控制字符
=TEXT(B2, "yyyy-mm")             // 日期聚合为补零年月（利于按字典序排序）
=LEFT(A2, 4)                     // 提取前 4 位（尾部 RIGHT，中间 MID）
=VALUE(SUBSTITUTE(C2, "元", "")) // 去除单位字符并转为真数字
=TEXTSPLIT(D2, "-")              // 新版 Excel 按分隔符拆分文本到多列
=IF(B2="", "", DATEVALUE(B2))    // 将“2026/12/26”文本日期转为真日期序列值
```

**固化结果步骤**：辅助列清洗完成后，若需删除原始列，先选中新列 `Ctrl+C`，右键「选择性粘贴 → 数值」覆盖为静态值，再删原始列，避免出现 `#REF!`。

#### 3. 数据透视表、超级表与切片器

数据透视表可在不写公式的前提下完成十万行级多维切片汇总：

1. 选中明细表任意单元格按 `Ctrl+T` 转换为**超级表（Table）**，新增行时引用范围自动扩展；
2. 点击 `插入 → 数据透视表`，选择放入新工作表；
3. 将 `大区` 拖入「行」、`年月` 拖入「列」、`金额` 拖入「值」（求和）；再次拖入 `金额`，右键「值显示方式 → 总计的百分比」得到结构占比；
4. 点击 `透视表分析 → 插入切片器`，勾选 `订单状态` 与 `渠道`，形成可交互筛选面板。

**实操注意**：透视表不会在源表改值后自动重算，交付前执行 `数据 → 全部刷新`；若值区默认显示为“计数”而非“求和”，说明该列混入了文本或空白值，需返回源表清理类型。

### 第 6 课 `【进阶精通】` 条件格式与 Power Query 自动化清洗

- **条件格式**：仅高亮真正需决策关注的信号——低于目标值标红、Top 5 浅底色、数据条对比大小。避免整张表铺满高饱和彩虹色。
- **Power Query（数据 → 获取和转换）**：将手工清洗步骤录制成可重放流水线。面对每月 10 个分公司的同构报表：
  1. 新建空白工作簿 → `数据 → 获取数据 → 来自文件 → 从文件夹`，选中存放 10 张月表的目录；
  2. 点击「转换数据」，在编辑器内删去多余前 3 行表头、提升第一行为标题、筛掉空行与退货汇总行、显式设置每列数据类型（整数/小数/日期/文本）；
  3. 点击「关闭并上载」，下月将新文件放入同一文件夹后点「全部刷新」，无需重新复制粘贴。

> **Power Query 关键规则**：每一步操作都会生成可读的 M 语言步骤（右栏「应用的步骤」），随时可回退某一步。导入前保留源文件夹只读，不在原始导出表里手动删改。

**Power Query M 语言清洗模板（示例：跳过前 2 行、去空、统一类型）**：

```powerquery
let
    Source = Excel.Workbook(File.Contents("C:\data\orders_202612.xlsx"), null, true),
    Sheet1 = Source{[Item="Sheet1", Kind="Sheet"]}[Data],
    SkippedTop = Table.Skip(Sheet1, 2),
    PromotedHeaders = Table.PromoteHeaders(SkippedTop, [PromoteAllScalars=true]),
    TrimmedRegion = Table.TransformColumns(PromotedHeaders, {{"region", Text.Trim, type text}}),
    TypedTable = Table.TransformColumnTypes(TrimmedRegion, {
        {"order_id", type text},
        {"order_date", type date},
        {"amount", type number},
        {"status", type text}
    }),
    FilteredValid = Table.SelectRows(TypedTable, each [order_id] <> null and [status] = "已付款")
in
    FilteredValid
```

**常见报错**：若合并文件夹时提示 `The column '金额' of the table wasn't found`，说明某分公司私自把表头改成了“实付金额”。在合并函数前加 `Table.RenameColumns(..., MissingField.Ignore)` 并反馈源头统一模板。

## 阶段三：用 SQL 做高效批量分析（第 7–8 课）

### 第 7 课 超 10 万行 Excel 卡顿：切换到 SQL 与 DuckDB等 2 个连续主题

#### 1. 超 10 万行 Excel 卡顿：切换到 SQL 与 DuckDB

Excel 单表上限约 104 万行，但实际超过 10 万行且含多组 `XLOOKUP` 或数组公式后，文件打开、保存和筛选会显著变慢。SQL 的核心价值在于两方面：**计算速度**（百万级聚合秒级返回）与**口径可复现**（查询逻辑固化在 `.sql` 文件中，可审阅、可比对差异）。

本地零服务端练习推荐使用 **DuckDB**（可直接用 SQL 查本地 CSV/Parquet 文件）：

```sql
-- 无需导入数据库，直接用 SQL 查本地 CSV
SELECT region, COUNT(*) AS order_cnt, SUM(amount) AS total_sales
FROM read_csv_auto('orders_2026.csv')
WHERE status = 'paid'
GROUP BY region
ORDER BY total_sales DESC;
```

（数据库语法进阶可衔接 [《MySQL》](../mysql-zero-to-job/MySQL零基础到精通完整教程.html) / [《PostgreSQL》](../postgresql-course/postgresql_complete_course.html)）

#### 2. SQL 分析 4 件套与逻辑执行顺序

SQL 编写顺序与数据库真实执行顺序不同，理解执行顺序才能定位别名报错和过滤问题：

```text
编写顺序：SELECT → FROM → JOIN → WHERE → GROUP BY → HAVING → ORDER BY → LIMIT
执行顺序：FROM/JOIN → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT
```

```sql
WITH valid_orders AS (
  SELECT
    order_id,
    region,
    amount,
    CASE WHEN amount >= 200 THEN '高客单' ELSE '常规单' END AS tier
  FROM orders
  WHERE status = 'paid'
    AND order_date >= DATE '2026-12-01'
    AND order_date <  DATE '2027-01-01'
)
SELECT
  region,
  tier,
  COUNT(DISTINCT order_id) AS order_cnt,
  SUM(amount) AS total_sales
FROM valid_orders
GROUP BY region, tier
HAVING SUM(amount) >= 1000
ORDER BY total_sales DESC;
```

**错误做法 vs 正确做法（`JOIN` 金额翻倍）**：订单主表 `orders` 与商品明细表 `order_items` 是一对多关系（1 单 3 件商品）。直接 `LEFT JOIN` 后 `SUM(orders.order_amount)` 会把整单金额算 3 遍。**正确做法**：先确认关联键唯一性；若仅需汇总订单金额，直接在 `orders` 表汇总，或先按 `order_id` 对 `order_items` 聚合到订单粒度后再关联。

### 第 8 课 窗口函数 `OVER()`：保留明细并算排名/环比/累计等 2 个连续主题

#### 1. 窗口函数 `OVER()`：保留明细并算排名/环比/累计

`GROUP BY` 会把多行折叠成一行；窗口函数在不折叠行的前提下计算组内指标。

```sql
-- 1) 月度环比与年度累计
SELECT
  month,
  sales,
  LAG(sales, 1) OVER (ORDER BY month) AS prev_month_sales,
  ROUND(
    (sales - LAG(sales, 1) OVER (ORDER BY month)) * 100.0
    / NULLIF(LAG(sales, 1) OVER (ORDER BY month), 0),
    2
  ) AS mom_pct,
  SUM(sales) OVER (ORDER BY month ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS ytd_cum_sales
FROM monthly_sales;

-- 2) 按用户去重取最新一条记录（ROW_NUMBER 常用写法）
SELECT user_id, city, updated_at
FROM (
  SELECT
    user_id,
    city,
    updated_at,
    ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY updated_at DESC) AS rn
  FROM user_profile_log
) t
WHERE rn = 1;
```

**三个排名函数差异**：面对并列值 `[100, 100, 90]`，`ROW_NUMBER()` 给出 `1, 2, 3`；`RANK()` 给出 `1, 1, 3`（跳过第 2 名）；`DENSE_RANK()` 给出 `1, 1, 2`（不跳名次）。

#### 2. 留存率与 RFM 客户分层 SQL 模板

```sql
-- 次日 / 7日 / 30日留存率（以 PostgreSQL/DuckDB 日期相减为例）
WITH first_seen AS (
  SELECT user_id, MIN(active_date) AS cohort_day
  FROM user_active_log
  GROUP BY user_id
),
diffs AS (
  SELECT
    f.cohort_day,
    l.user_id,
    CAST(l.active_date - f.cohort_day AS INT) AS day_diff
  FROM first_seen f
  JOIN user_active_log l ON f.user_id = l.user_id
  GROUP BY f.cohort_day, l.user_id, day_diff
)
SELECT
  cohort_day,
  COUNT(DISTINCT CASE WHEN day_diff = 0  THEN user_id END) AS d0_users,
  ROUND(COUNT(DISTINCT CASE WHEN day_diff = 1  THEN user_id END) * 100.0
        / NULLIF(COUNT(DISTINCT CASE WHEN day_diff = 0 THEN user_id END), 0), 2) AS d1_ret_pct,
  ROUND(COUNT(DISTINCT CASE WHEN day_diff = 7  THEN user_id END) * 100.0
        / NULLIF(COUNT(DISTINCT CASE WHEN day_diff = 0 THEN user_id END), 0), 2) AS d7_ret_pct,
  ROUND(COUNT(DISTINCT CASE WHEN day_diff = 30 THEN user_id END) * 100.0
        / NULLIF(COUNT(DISTINCT CASE WHEN day_diff = 0 THEN user_id END), 0), 2) AS d30_ret_pct
FROM diffs
GROUP BY cohort_day
ORDER BY cohort_day;
```

**RFM 分层口径与完整 SQL 模板**：计算前剔除全额退款单与测试单，按观察截止日计算每位客户三指标——`R`（距最近一次消费天数，越小越活跃）、`F`（消费频次）、`M`（累计实付金额）。利用 `NTILE(5)` 或业务阈值划分高/低档，将客户映射为高价值 VIP、重点挽留老客、潜力新客与沉睡客，支撑差异化触达策略。

```sql
WITH customer_rfm AS (
  SELECT
    user_id,
    CAST(DATE '2026-12-31' - MAX(order_date) AS INT) AS recency_days,
    COUNT(DISTINCT order_id) AS frequency_cnt,
    SUM(amount) AS monetary_sum
  FROM orders
  WHERE status = 'paid'
    AND user_type <> 'TEST'
    AND order_date BETWEEN DATE '2026-01-01' AND DATE '2026-12-31'
  GROUP BY user_id
),
scored AS (
  SELECT
    *,
    NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,   -- 越近分越高(5分最佳)
    NTILE(5) OVER (ORDER BY frequency_cnt ASC) AS f_score,   -- 越频分越高
    NTILE(5) OVER (ORDER BY monetary_sum ASC)  AS m_score    -- 越高分越高
  FROM customer_rfm
)
SELECT
  user_id,
  recency_days, frequency_cnt, monetary_sum,
  CASE
    WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN '高价值VIP'
    WHEN r_score <= 2 AND m_score >= 4 THEN '重点挽留老客'
    WHEN r_score >= 4 AND f_score <= 2 THEN '潜力新客'
    ELSE '常规/沉睡客'
  END AS segment
FROM scored;
```

**解读注意**：若某品类中 70% 客户一年仅买 1 次（如大家电），`NTILE(5)` 会把相同 `F=1` 的客户强行切到不同桶；此时改用业务固定阈值（如 `frequency_cnt >= 2` 视为复购）更合理。

## 阶段四：Python Pandas 与自动化报表（第 9–10 课）

### 第 9 课 Pandas 起步与数据体检 4 连等 2 个连续主题

#### 1. Pandas 起步与数据体检 4 连

`DataFrame` 是可编程的二维表格对象。在独立虚拟环境中安装依赖（具体版本以官方文档为准）：

```bash
python -m venv .venv
# Windows PowerShell 激活
.\.venv\Scripts\Activate.ps1
# 安装常用分析包
pip install pandas openpyxl matplotlib
```

读取陌生表格时先做结构检查，不直接做汇总：

```python
import pandas as pd

df = pd.read_excel(
    "orders.xlsx",
    dtype={"sku_code": str, "zip_code": str},  # 防止前导零被吞掉
)
print(df.shape)         # (行数, 列数)
print(df.dtypes)        # 检查金额是否为 float/Decimal，而非 object 字符串
print(df.isna().sum())  # 各列缺失值计数
print(df.head(5))       # 预览前 5 行
```

#### 2. Pandas 链式清洗、汇总与安全多表合并

```python
import pandas as pd

orders = pd.DataFrame({
    "order_id": ["O1", "O1", "O2", "O3"],
    "user_id": ["U1", "U1", "U2", "U3"],
    "region": ["华东", "华东", " 华南 ", "华东"],
    "amount": [199.0, 199.0, 89.5, 300.0],
    "status": ["paid", "paid", "paid", "refunded"],
})
users = pd.DataFrame({
    "user_id": ["U1", "U2", "U3"],
    "segment": ["VIP", "新客", "老客"],
})

clean = (
    orders.drop_duplicates(subset=["order_id"])
    .assign(region=lambda d: d["region"].str.strip())
    .query("status == 'paid'")
)

# validate="many_to_one"：右表 user_id 若出现重复键立即抛异常拦截金额翻倍
enriched = pd.merge(clean, users, on="user_id", how="left", validate="many_to_one")

summary = (
    enriched.groupby("region", as_index=False)["amount"]
    .agg(order_cnt="count", total_sales="sum", avg_order="mean")
    .sort_values("total_sales", ascending=False)
)
print(summary)
```

**Pandas 透视、日期重采样与金额分桶常用写法**：

```python
# 1) 像 Excel 数据透视表一样输出“大区 × 月份”二维汇总矩阵
pivot = pd.pivot_table(
    enriched,
    index="region",
    columns="segment",
    values="amount",
    aggfunc="sum",
    fill_value=0,
    margins=True,
    margins_name="合计",
)

# 2) 按金额区间分桶（统计各客单段订单分布）
enriched["price_band"] = pd.cut(
    enriched["amount"],
    bins=[0, 100, 300, 1000, float("inf")],
    labels=["0-100元", "100-300元", "300-1000元", "1000元以上"],
    right=True,
)

# 3) 日期列标准化后按月重采样汇总（df["order_date"] 先转 datetime）
# monthly = df.set_index("order_date").resample("ME")["amount"].sum()
```

**防踩坑**：在 Pandas 里对筛选后的切片直接赋值（如 `sub["x"] = 1`）可能触发 `SettingWithCopyWarning` 或未改到原表；需要修改时显式调用 `.copy()` 或 `.loc[mask, "x"] = 1`。

### 第 10 课 用 Matplotlib 生成可汇报图表等 2 个连续主题

#### 1. 用 Matplotlib 生成可汇报图表

绘制商业图表的四条基本规范：
1. **标题直接给出结论**：写 `Q3 销售额环比 +24%，华东贡献 52%`，不写 `Q3 销售额柱状图`；
2. **柱状图 Y 轴从 0 起步**：截断坐标轴会夸大细微差异，影响决策公信力；
3. **视觉降噪**：隐藏顶部与右侧边框、浅化网格线，仅高亮核心对比柱，其余用浅灰；
4. **中文与导出参数**：显式配置中文字体并关闭负号方块，`dpi=200`、`bbox_inches="tight"` 防切边。

```python
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "PingFang SC", "Noto Sans CJK SC"]
plt.rcParams["axes.unicode_minus"] = False

regions = ["华东", "华南", "华北", "西南"]
sales = [520, 210, 180, 90]
colors = ["#2563EB", "#CBD5E1", "#CBD5E1", "#CBD5E1"]

fig, ax = plt.subplots(figsize=(7, 4))
bars = ax.bar(regions, sales, color=colors, width=0.55)
ax.bar_label(bars, fmt="%d万", padding=4)
ax.set_ylim(0, 620)
ax.set_title("Q3 销售额华东贡献 52%，其余大区需补强", loc="left", fontsize=12, fontweight="bold")
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", linestyle="--", alpha=0.35)
fig.savefig("q3_region_sales.png", dpi=200, bbox_inches="tight")
```

#### 2. 办公自动化实战：一键合并 30 张分表并对账

自动化脚本必须遵循**只读原目录、另存新文件**原则，防止脚本异常覆盖原始台账。

```python
from pathlib import Path
import pandas as pd

raw_dir = Path("raw_reports")
out_file = Path("output/merged_report.xlsx")
out_file.parent.mkdir(parents=True, exist_ok=True)

frames = []
source_total = 0.0
for fp in sorted(raw_dir.glob("*.xlsx")):
    if fp.name.startswith("~$"):  # 跳过 Excel 临时锁文件
        continue
    df = pd.read_excel(fp, dtype={"order_id": str})
    df["source_file"] = fp.name
    source_total += df["amount"].sum()
    frames.append(df)

merged = pd.concat(frames, ignore_index=True)
assert abs(merged["amount"].sum() - source_total) < 1e-6, "合并总额与分表加总不一致！"
merged.to_excel(out_file, index=False)
print(f"已合并 {len(frames)} 个文件，共 {len(merged)} 行，总额 {merged['amount'].sum():,.2f}")
```

## 阶段五：BI 看板、统计常识与求职（第 11–12 课）

### 第 11 课 BI 看板 F 型视觉布局与 DAX 常用度量等 2 个连续主题

#### 1. BI 看板 F 型视觉布局与 DAX 常用度量

人眼浏览桌面看板呈 F 型路径（先顶行、再中左、最后向下看明细）。看板采用三层布局：

```text
┌──────────────────────────────────────────────────────────┐
│  [KPI 1: 总 GMV]   [KPI 2: 订单量]   [KPI 3: 客单价]     │  ← 顶层 3–5 个核心指标卡
├────────────────────────────────┬─────────────────────────┤
│  主趋势折线图 (近 30 日走势)    │  结构排行条形图 (Top N)  │  ← 中层 变化 + 贡献拆分
├────────────────────────────────┴─────────────────────────┤
│  可联动筛选、可导出 CSV 的异常订单 / 门店明细表            │  ← 底层 定位具体动作对象
└──────────────────────────────────────────────────────────┘
```

配色控制在 2–3 种低饱和色内，高亮红仅留给异常阈值。进阶可视化可衔接 [《UI/UX 设计》](../ui-ux-design-course/UI_UX与平面视觉设计零基础教程.html) 与 [《React + ECharts》](../react-nextjs-echarts-course/React19_Nextjs与ECharts全栈教程.html)。

**Power BI 常用 DAX 度量示例**（避免直接在明细表写死计算列，优先建度量值以动态响应筛选）：

```dax
Paid Sales = CALCULATE(SUM(orders[amount]), orders[status] = "paid")

MoM Growth % =
VAR PrevSales = CALCULATE([Paid Sales], DATEADD(dim_date[date], -1, MONTH))
RETURN DIVIDE([Paid Sales] - PrevSales, PrevSales)
```

#### 2. 相关 ≠ 因果：数据报告 4 大逻辑陷阱

| 逻辑陷阱 | 典型表现 | 纠偏动作 |
| --- | --- | --- |
| **混杂变量混淆因果** | 冰淇淋销量与溺水人数同步上升 | 识别第三方共同原因（气温），不把相关性写成因果 |
| **幸存者偏差** | 仅调研留存付费会员得出满意度 96% | 同步抽样流失/退款用户与未转化潜客 |
| **Y 轴截断误导** | 柱状图从 98% 起画使 99% 看似翻倍 | 柱状图归零；折线图如需截断须显著标注范围 |
| **小样本误判** | 8 个样本提升 50% 即宣称改版成功 | 计算样本量与置信区间，重要改版走随机分流 A/B 测试 |

**A/B 测试上线判断清单（最小严谨口径）**：

| 检查项 | 合格标准 | 常见错误 |
| --- | --- | --- |
| **分流均匀性（SRM）** | 实验组与对照组流量比例接近预设（如 50:50） | 比例偏差显著却继续读数（排查埋点丢包或分流 Bug） |
| **最小运行周期** | 覆盖完整 1–2 个业务自然周（消除工作日/周末差异） | 上线 2 小时看到上涨即宣布全量（偷看效应 Peeking） |
| **核心与护栏指标** | 主指标（如支付转化率）显著提升，且护栏指标（退款率、报错率、延迟）不恶化 | 只盯点击率上涨，忽略退货率翻倍 |
| **新奇效应剔除** | 观察留存与老客复购趋势是否平稳 | 把改版首日好奇点击当作长期收益 |

**业务周报标准五段模板（直接复用）**：

```markdown
1. 核心结论（1 句话）：本周 GMV 128 万（环比 +6.2%，同比 +18.4%），增长主要来自华东新客首单。
2. 异常预警：西南区退货率升至 11.4%（环比 +3.8pp），集中于某 SKU 尺码偏小差评。
3. 根因拆解：流量持平 → 加购率微升 → 支付转化率 +0.4pp（优惠券弹窗上线生效）。
4. 行动建议：[商品组] 本周五前更新西南高退 SKU 尺码表并置顶提醒；[运营组] 下周一复测。
5. 口径与局限：已剔除测试单与未付款取消单；周末物流延迟影响尚未完全出账，下周核销。
```

### 第 12 课 用 AI 辅助分析的安全工作流与隐私红线等 2 个连续主题

#### 1. 用 AI 辅助分析的安全工作流与隐私红线

**安全红线**：禁止将包含客户姓名、手机号、身份证、地址、员工薪资或未公开财报的原表直接上传公网免费 AI 对话框。

**四步脱敏协作流程**：
1. **抽样脱敏结构**：仅提供真实列名、数据类型及 3 行虚构假数据（例如 `order_id, region, amount, status`）；
2. **明确边界与口径**：写清“剔除退款单、防止分母为 0、保留两位小数、指定 Excel/SQL/Pandas 版本”；
3. **本地执行真实数据**：将生成公式或脚本粘回本地环境运行，数据不出本地设备；
4. **独立交叉验真**：人工随机抽 3 条核对逻辑，并用总额对账断言验证脚本输出与源明细汇总一致。

#### 2. 30 天数据分析作品集落地结构

使用公开脱敏数据集（如电商订单、共享单车、租房或交通数据），按五段式交付可复现作品集（可衔接 [《求职通关与 AI 作品集》](../career-interview-ai-portfolio/求职通关_简历重构与AI时代作品集教程.html)）：

1. **业务背景与核心问题**：限定具体对象与分析目标（如“定位近 3 个月退货率升高的核心品类”）；
2. **数据体检与清洗日志**：列明原始行数、缺失/重复/异常行数量、剔除口径与清洗前后总额对照；
3. **可复现分析代码**：提供含窗口函数或留存模型的 `.sql` 脚本与 Pandas 自动化笔记本；
4. **核心图表与 F 型看板**：3–5 张结论型标题图表 + 1 页结构清晰的看板截图/文件；
5. **可执行建议与数据局限**：列出 3 条带预期收益的动作建议，同时诚实注明数据缺失字段与结论适用边界。

##### Lv1｜零基础最小版

做什么：用一条 SQLite 报表算出品类销售额、订单数和客单价，并验证退货率异常口径。

最低版本：SQLite 3.25+。建文件：`python -c "from pathlib import Path; Path('sales_report.sql').write_text('', encoding='utf-8')"`。

```sql
DROP TABLE IF EXISTS orders;
CREATE TABLE orders (
  order_id TEXT PRIMARY KEY,
  category TEXT NOT NULL,
  paid_cents INTEGER NOT NULL CHECK (paid_cents >= 0),
  status TEXT NOT NULL CHECK (status IN ('paid', 'refunded')),
  paid_at TEXT NOT NULL
);
INSERT INTO orders VALUES
  ('O-1', '家居', 12800, 'paid', '2026-11-02'),
  ('O-2', '家居', 6400, 'refunded', '2026-11-03'),
  ('O-3', '数码', 52000, 'paid', '2026-11-03'),
  ('O-4', '家居', 9600, 'paid', '2026-12-01'),
  ('O-5', '数码', 41000, 'paid', '2026-12-02');

WITH monthly AS (
  SELECT category,
         substr(paid_at, 1, 7) AS month,
         COUNT(*) AS orders,
         SUM(paid_cents) AS gmv_cents,
         -- 退货单独计数，避免用净额反推时丢失订单结构
         SUM(status = 'refunded') AS refunds
  FROM orders
  GROUP BY category, substr(paid_at, 1, 7)
)
SELECT category, month, orders, refunds,
       gmv_cents,
       -- 客单价保留一位小数，统计口径与仪表盘一致
       ROUND(gmv_cents / 100.0 / orders, 1) AS aov_yuan
FROM monthly
ORDER BY month, gmv_cents DESC;
```

运行：`sqlite3 sales_report.sql`（或交给 DB Browser for SQLite 执行）。预期输出为 4 行：`数码|2026-11|1|0|52000|520.0`、`家居|2026-11|2|1|19200|96.0`、`数码|2026-12|1|0|41000|410.0`、`家居|2026-12|1|0|9600|96.0`。真实报错：把 `orders` 改成 `order` 会得到 `OperationalError: no such table: order`；原因是表名漂移，修法：统一使用 `orders` 并在 CI 执行 DDL/DML 回归。

##### Lv2｜进阶升级（正规大厂分层）

```text
analytics-portfolio/
├── data/{raw,staging,mart}/
├── sql/{stg_orders,fct_sales,agg_category}/
├── notebooks/{profile,eda,causal_check}/
├── dashboards/{exec,ops}/
├── tests/{schema,unique,range,freshness}/
├── reports/{data_quality,actions}/
└── ci/{sql_test,export,lint}/
```

增量层用 Pandas 实现发布前数据质量门禁，明确主键唯一、金额非负与退货状态合法。

```python
import pandas as pd

frame = pd.DataFrame([
    {"order_id": "O-1", "category": "家居", "paid_cents": 12800, "status": "paid"},
    {"order_id": "O-2", "category": "家居", "paid_cents": 6400, "status": "refunded"},
    {"order_id": "O-3", "category": "数码", "paid_cents": 52000, "status": "paid"},
])

def validate(df: pd.DataFrame) -> dict:
    # 主键重复会让销售额虚增，必须在聚合前阻断
    problems = []
    if df["order_id"].duplicated().any():
        problems.append("duplicate_order_id")
    if (df["paid_cents"] < 0).any():
        problems.append("negative_amount")
    if not df["status"].isin(["paid", "refunded"]).all():
        problems.append("invalid_status")
    # 返回行数与金额汇总，作为清洗前后可复核证据
    return {"ok": not problems, "rows": len(df),
            "gmv_yuan": round(float(df["paid_cents"].sum()) / 100, 2), "problems": problems}

print(validate(frame))
```

##### Lv3｜准上线加固清单

- 配置隔离：数据库 DSN 与分析密钥走环境变量；样例数据去掉姓名、手机号和真实订单号。
- 可观测：看板卡片记录口径、更新时间、过滤条件与数据血缘；任务日志展示行数、金额和失败阶段。
- 稳定性：SQL 设置超时与扫描分区限制，导出任务可重试且幂等；空数据与部分分区失败不能伪装成零销售。
- 安全：只读账号访问仓库，查询参数化；敏感列在 staging 脱敏，下载与分享设置权限和有效期。
- 门禁：主键、空值、金额范围、状态枚举、行数与金额环比阈值全部有测试结果，失败阻断发布。
- 回滚：SQL、数据快照和看板版本一起发布；指标异常切回上一快照并保留数据质量报告与修订记录。

验收：① 输入重复订单号或负数金额时门禁失败；② 报表金额能按订单逐笔加总复算一致。  
简历示例：搭建销售质量门禁与周报，将清洗与拼表时间从 8 小时降至 35 分钟，口径差错率降至 0。

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A Excel ↔ SQL ↔ Pandas 常用操作速查表

| 需求 | Excel | SQL | Pandas |
| --- | :--- | :--- | :--- |
| 去重 | 删除重复项 | `SELECT DISTINCT` | `df.drop_duplicates()` |
| 条件筛选 | 筛选 | `WHERE` | `df[df["a"] > 10]` |
| 分组汇总 | 数据透视表 | `GROUP BY` | `df.groupby("k")["v"].sum()` |
| 多表匹配 | `XLOOKUP` | `LEFT JOIN` | `pd.merge(a, b, how="left")` |
| 排序取前 10 | 排序筛选 | `ORDER BY ... LIMIT 10` | `df.sort_values(...).head(10)` |
| 缺失值填补 | 查找替换 / `IF` | `COALESCE(col, 0)` | `df.fillna(0)` |
| 条件分桶 | `IFS` | `CASE WHEN ... END` | `np.select` / `pd.cut` |
| 文本去空格 | `TRIM` | `TRIM(col)` | `df["c"].str.strip()` |

#### 附录 B 图表选型速查与高频排错表

**图表选型**：时间趋势 → **折线图**；对比排行 → **柱状/条形图（Y 轴归零）**；≤5 类占比 → **环形图/100% 堆叠柱**；双变量相关 → **散点图**；转化流失 → **漏斗图（标注每步分母）**；分布偏态 → **直方图/箱线图**。

| 症状 | 常见根因 | 排查动作 | 修复方案 |
| --- | --- | --- | --- |
| `SUM` 结果为 `0` | 文本型数字 | 用 `ISNUMBER()` 测单元格 | 数据 → 分列直接完成，或 `VALUE()` |
| `XLOOKUP` 匹配失败 | 隐藏空格或数字/文本混用 | 查 `LEN()` 与 `TYPE()` | `TRIM(CLEAN())` 并统一格式 |
| SQL `JOIN` 后总额翻倍 | 一对多/多对多关联 | 查右表主键 `COUNT(*) - COUNT(DISTINCT key)` | 先聚合至一致粒度再关联 |
| Pandas 读中文 CSV 乱码 | 文件编码为 GBK/带 BOM UTF-8 | 报错 `UnicodeDecodeError` | 显式传 `encoding="utf-8-sig"` 或 `"gbk"` |
| 前导零丢失（如邮编 `010010`） | 默认按数值解析 | 预览前 5 行检查 | Excel 先设文本再导入；Pandas 传 `dtype=str` |
| 透视表新增数据不出现 | 引用范围为静态区域 | 检查「更改数据源」 | 源表按 `Ctrl+T` 转超级表并刷新 |
| Matplotlib 中文显示方块 | 默认字体不含中文 | 检查 `rcParams` | 指定系统已装中文字体并设 `axes.unicode_minus=False` |
| 对账被质疑数字不一致 | 漏剔测试单/退款单或口径变更 | 回查清洗过滤行与总量守恒 | 固化口接口径字典，交付必附明细总额核对行 |

#### R3 定向补强 · data-analysis-excel-bi

##### 反适用边界：什么时候不要用
Excel 适合交互分析和小表，不是百万行并发数据库；超过可维护规模或需多人事务时改用数据库/数据仓库。公式区域中插删行、自动填充和误存文本数字会破坏模型，先改为 Excel Table 与显式类型；不要隐藏含敏感信息列或把“删除显示”当脱敏。透视表关联不等同数据库关系完整性，重复键会膨胀合计；图表截断坐标、双轴与漂亮配色也不修复数据质量。筛选后“总销售”变成筛选值很常见，改用明确的度量与全量校验。

##### 学习方法与最小实践闭环
先写每张表一行代表什么、主键和更新频率，再用最少两张原始表整理成分析表，关键指标同时用独立公式或 SQL 复核；假学习是调色直到图好看，却不知道空白代表零还是缺失。选一份公开/自制销售记录，建立清洗日志、表结构、透视表和仪表板，故意加入重复 ID、日期文本、负数退款与丢失类别；图只展示有可比尺度，结论写成范围/不确定。完成证据包括原始文件哈希、清洗规则和行数守恒、公式/透视引用、异常清单、PII 未入图、刷新步骤、别人替换一月份数据能复现；源数据不公开时不把隐藏 sheet 当保护。

##### 闭卷自测
<details class="qa-box">
<summary>1. 为什么平均值下降不一定是业务变差？</summary>
<p>产品/渠道构成变化会改变加权平均（辛普森）；应按关键分组比较并明确混合效应。</p>
</details>
<details class="qa-box">
<summary>2. 透视表总计为什么会大于原表金额？</summary>
<p>一对多未映射会重复行；先检查连接键唯一和粒度，再聚合。</p>
</details>
<details class="qa-box">
<summary>3. 空白值如何处理？</summary>
<p>先判定未采集、未知或零，不统一填 0。会影响分母与趋势，应在清洗日志按业务确认。</p>
</details>

## 工程要点与常用工具

### 一、核心工程要点
1. 拿到原始表格先备份只读副本，多表月度清洗优先用 **Power Query** 或 **Pandas** 固化流程，避免手工反复复制粘贴。
2. 用 `XLOOKUP` 或 `INDEX/MATCH` 替代固定列号的 `VLOOKUP`；汇总前先核验文本型数字、隐藏行、合并单元格与重复主键。
3. 商业结论须同时核查均值/中位数、同比/环比与分组切片（防辛普森悖论与幸存者偏差）。

### 二、常用工具组合
- **Power Query + 数据透视表**：桌面端常规自动化与交互汇总主力。
- **DuckDB**：单机笔记本直接用 SQL 查询 GB 级 CSV/Parquet 文件。
- **Metabase / Power BI / Superset**：团队共享与定期刷新看板交付。

> **执行顺序**：备份只读源表 → Power Query/Pandas 清洗并留存过滤记录 → SQL/透视表交叉核对总额一致 → 绘制结论明确的图表与看板。


### 精通级毕业验收项目与交付标准（数据分析与办公自动化：Excel / SQL / Pandas / BI 实战）

- **综合实战任务**：围绕一组真实/脱敏样本数据完成清洗、指标建模、可视化看板或实验检验报告。要求用大白话准确解释本课核心概念并能独立演示。
- **安全与边界红线**：严守用户隐私脱敏与数据最小可见原则。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 口径唯一明确、可一键重跑复现，并写清结论的适用边界与反例 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 直接拿均值下结论，忽略辛普森悖论、幸存者偏差与脏数据 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
