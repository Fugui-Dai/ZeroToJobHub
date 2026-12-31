# Python 现代数据分析栈精通：Pandas 2.x、Polars、DuckDB、Arrow 与 Parquet 大文件实战（32 课 + 3 附录）

> **一分钟学习坐标**
> - **现行基线**：Pandas 2.x 与 Python 3.11+ 组合处理单机表格，Polars/DuckDB 用于需要更高吞吐或 SQL 的本地分析；PySpark 3.x/4.x 生产主线使用 SparkSession 与 DataFrame/Spark SQL，RDD 作为底层基础与教学视角。Notebook 结果必须能固化为可重复脚本和依赖锁。
> - **主线范围**：Notebook 到可复现脚本 → Pandas 清洗流水线 → 分组聚合到指标
> - **完成证据**：numSlices 与分区符合设置，Action 只调用一次，结果与本地基线一致。
> - **边界提醒**：分析数据必须合法授权并最小化身份字段；上传云端或 Notebook 分享前脱敏。数据结论注明样本、口径与不确定性，不用于医疗、金融等高风险决策的自动裁决；外部图表资源遵守许可证并固定版本。

> **数据安全与工程规范**：
> 1. **PII 脱敏先于探索**：严禁在 Jupyter / Marimo 笔记本或分享截图中直接打印未脱敏的手机号、身份证号、邮箱、银行卡号或精确住址；导出调试样本时一律执行哈希加盐（SHA-256）或掩码截断。
> 2. **原始数据与凭据绝不入 Git**：在 `.gitignore` 中明确拦截 `*.csv`、`*.parquet`、`*.duckdb`、`*.xlsx`、`.env`、`*.pem` 与 S3/OSS 密钥文件；仓库只保留代码、锁文件、Schema 契约与脱敏合成的小样本 Fixture。
> 3. **可复现环境铁律**：所有课程项目统一使用 `uv` + `pyproject.toml` + `uv.lock` 锁定依赖版本，核心清洗逻辑沉淀为 `.py` 脚本模块，避免“只在某个打乱执行顺序的 Notebook 里跑通过”。


> **主流开发工具 / IDE**：VS Code（Python / Jupyter 插件）或 PyCharm（勿用系统记事本编写代码）。

## 阶段一：零基础——现代环境与列式存储基石（第 1–6 课）

### 第 1 课 `【零基础必修】` 全景导览：单机 GB 级分析的现代三剑客

**① 先看一个生活痛点**：周一早上你拿到一份 8 GB 的电商订单 CSV，刚敲下 `pd.read_csv()`，笔记本风扇就疯狂起飞，几分钟后程序直接报错或被系统强杀（**OOM，内存溢出**）。问题往往不是电脑太旧，而是十年前的行式单核工具扛不住今天的体量了。

现代笔记本早已拥有 8–16 核 CPU、16–64 GB 内存和高速 NVMe 固态硬盘，只要换上 **Pandas 2.x + Polars + DuckDB** 这套“单机三剑客”（底层共享 Parquet 与 Arrow），一台普通电脑就能稳稳吞下千万行数据。

**② 最小可动手步骤（1-2-3）**

1. 在下方交互实验室把预设切到“5 千万行日志”，直观对比传统 Pandas `object` 字符串和现代 Arrow 列存的内存差距。
2. 用本机任意 Python 环境（无需装任何新包）跑一行心算，验证“1,000 万行 × 10 列字符串光外壳就要吃多少内存”：

```bash
python -c "n=10_000_000; print('Pandas外壳(GB):', round(n*10*64/1024**3, 2), 'Arrow偏移(GB):', round(n*10*4.125/1024**3, 2))"
```

3. 扫一眼三剑客分工，心里先留个印象：**存盘用 Parquet、内存交换用 Arrow、兼容生态用 Pandas 2.x、多核清洗用 Polars、SQL 大查询用 DuckDB**。

<!-- WIDGET:py_analytics_lab -->

**③ 预期输出 / 你会看到什么**

```text
Pandas外壳(GB): 5.96 Arrow偏移(GB): 0.38
```

还没算字符串里真正的字符内容，传统 Pandas 的对象外壳与指针就已经吃掉了 **5.96 GB** 内存，而 Arrow 的连续偏移数组只要 **0.38 GB**。

**④ 新手常见 1–2 个报错现场**

- **报错 1**：`MemoryError` 或进程突然退出码 `137`（OOM Killer 强杀）→ 原因：一次性把大 CSV 全量读进 Pandas `object` 列。解决：改用 Parquet 惰性扫描（`pl.scan_parquet`）或 DuckDB SQL 直查。
- **报错 2**：`ModuleNotFoundError: No module named 'polars'` → 原因：没在项目虚拟环境里运行或忘了装包。下一课用 `uv` 一次性锁死全部依赖。

**⑤ 想深入了解原理 / 进阶规范（选读）**

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 进阶规范（选读）</summary>

#### 现代单机分析五层架构表

| 层次 | 代表组件 | 核心职责 | 解决的问题 |
| --- | --- | --- | --- |
| 磁盘列存层 | Parquet（ZSTD / 字典 / RLE） | 分列压缩、统计信息裁剪、Hive 分区 | 替代慢而臃肿的 CSV，缩小 5×–10× 磁盘体积 |
| 内存交换层 | Apache Arrow | 跨语言零拷贝列式内存格式 | 消除 Pandas / Polars / DuckDB 互转时的序列化复制 |
| 兼容生态层 | Pandas 2.x（PyArrow + CoW） | 衔接 sklearn、statsmodels 与存量报表 | 告别 `SettingWithCopyWarning` 并大幅降低字符串内存 |
| 多核计算层 | Polars（Rust + LazyFrame） | 表达力强、严格 Schema、多核与流式引擎 | 比传统 Pandas 快 5×–30×，无隐式 Index 对齐陷阱 |
| 单机 OLAP 层 | DuckDB（SQL-on-Files） | 零服务进程、直查多文件、自动落盘防 OOM | 用现代 SQL 吞下大于本机 RAM 的本地或对象存储文件 |

*(名词秒懂：**OLAP**＝分析型查询，扫海量历史数据做汇总；**PII**＝手机号/身份证等个人敏感信息，严禁明文打印或入 Git。)*

#### 本课实验目录与学习路线

建议建立统一工作目录 `py-analytics-lab/`：原始或合成数据放 `data/`，分析模块放 `src/`，导出报表放 `reports/`。

1. **阶段一（第 1–6 课）**：搭建 `uv` 环境，掌握行存与列存、Arrow、Parquet 与选型边界。
2. **阶段二（第 7–13 课）**：把存量最广的 Pandas 2.x 用对、用快、写得干净。
3. **阶段三（第 14–20 课）**：掌握 Polars 表达式、`LazyFrame` 计划优化与超内存流式落盘。
4. **阶段四（第 21–26 课）**：用 DuckDB 直查文件、写现代 SQL、零拷贝联通 Python 与云存储。
5. **阶段五（第 27–32 课）**：数据质量契约、内存剖析、自动 Excel/HTML/PDF 报表、交互可视化与 5,000 万行毕业实战。

</details>

> **衔接下一课**：知道了要换这套现代装备，第 2 课用 `uv` 三分钟搭出一个“同事拿过去就能原样跑通”的可复现工作台。

### 第 2 课 `【零基础必修】` 现代工程环境：`uv` 锁文件、Jupyter 与 Marimo 可复现工作流

**① 先看一个生活痛点**：同事把 `.ipynb` 分析笔记发给你，你兴冲冲点“全部运行”，第一格就炸 `ImportError`；好不容易装完库，又因为对方删掉过某格变量导致下面跑出一堆神秘 `NaN`。

现代 Python 工程推荐用 **`uv`**（Rust 写的极速包与虚拟环境管家），自动维护跨平台可复现的 `uv.lock`，彻底告别“在我电脑上明明能跑”。

**② 最小可动手步骤（1-2-3）**

1. 在终端初始化项目并一次性装好核心栈：

```bash
uv --version
mkdir py-analytics-lab
cd py-analytics-lab
uv init --python 3.12
uv add pandas pyarrow polars duckdb pandera plotly altair openpyxl xlsxwriter
uv add --dev jupyterlab marimo ruff ipython memray
```

2. 创建 `.gitignore`，第一天就挡住大文件与密钥误提交：

```text
.venv/
__pycache__/
data/
reports/
*.csv
*.parquet
*.duckdb
*.duckdb.wal
*.xlsx
.env
```

3. 把下面折叠区里的 `src/make_sample_data.py` 保存到本地，运行 `uv run python src/make_sample_data.py` 生成 100 万行脱敏合成订单（零 PII 风险）。

**③ 预期输出 / 你会看到什么**

- `uv --version` 会打印 `uv 0.x.x`；执行 `src/make_sample_data.py` 后，`data/` 目录下会新增 `orders_1m.csv` 与 `orders_1m.parquet` 两个文件，并打印各自的 MB 体积——同一份 100 万行数据，ZSTD 压缩的 Parquet 会明显小于 CSV。
- *(说明：本环境未预装 `polars`/`duckdb`，不伪造具体字节数或生成耗时。)*

**④ 新手常见 1–2 个报错现场**

- **报错 1**：直接敲 `python src/make_sample_data.py` 报 `ModuleNotFoundError: No module named 'polars'` → 原因：跑到了系统全局 Python 里。解决：一律加前缀 **`uv run python ...`**。
- **报错 2**：`git add .` 不小心把几 GB CSV 或 `.env` 密钥暂存进仓库 → 解决：先确认根目录已配置上方 `.gitignore` 再执行 Git 操作。

**⑤ 想深入了解原理 / 进阶规范（选读）**

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 进阶规范（选读）</summary>

#### Jupyter vs Marimo：探索与交付如何分工

| 维度 | Jupyter Lab（`.ipynb`） | Marimo（`.py` 响应式笔记本） | 生产 `.py` 脚本模块 |
| --- | --- | --- | --- |
| 文件格式 | JSON（Git diff 噪音大，常带大输出） | 纯 Python 文件（Git diff 清晰） | 纯 Python 文件（易测试、易调度） |
| 执行顺序 | 任意乱序点击，极易产生隐式状态 | 有向无环图（DAG）自动按依赖重算 | 从入口函数线性执行，完全确定 |
| 适用阶段 | 一次性探索、教学演示、临时画图 | 可交互数据应用、团队共享分析仪表板 | 定时 ETL、自动日报、数据质量闸门 |
| 常见陷阱 | 删除旧单元格后残留变量继续影响结果 | 不能在不同单元格重复定义同名变量 | 缺少日志和参数化时难以排查失败日期 |

启动命令如下：

```bash
# 方式一：经典 Jupyter Lab
uv run jupyter lab

# 方式二：响应式 Marimo 编辑与运行
uv run marimo edit notebooks/explore.py
uv run marimo run notebooks/explore.py
```

#### 生成可复现的 100 万行脱敏测试集

```python
# src/make_sample_data.py
from pathlib import Path
import numpy as np
import polars as pl

out_dir = Path("data")
out_dir.mkdir(exist_ok=True)

rng = np.random.default_rng(42)
n = 1_000_000
regions = np.array(["华东", "华南", "华北", "西南", "海外"])
channels = np.array(["app", "mini_prog", "web", "offline"])
categories = np.array(["数码", "服饰", "家居", "食品", "美妆"])

df = pl.DataFrame({
    "order_id": np.arange(1, n + 1, dtype=np.int64),
    "user_id": rng.integers(1, 200_000, size=n, dtype=np.int64),
    "region": rng.choice(regions, size=n, p=[0.35, 0.25, 0.20, 0.12, 0.08]),
    "channel": rng.choice(channels, size=n),
    "category": rng.choice(categories, size=n),
    "amount": np.round(rng.lognormal(mean=4.6, sigma=0.8, size=n), 2),
    "qty": rng.integers(1, 6, size=n, dtype=np.int16),
    "ts": pl.datetime_range(
        pl.datetime(2025, 1, 1),
        pl.datetime(2025, 12, 31, 23, 59),
        interval="31s",
        eager=True,
    ).head(n),
})

df.write_csv(out_dir / "orders_1m.csv")
df.write_parquet(out_dir / "orders_1m.parquet", compression="zstd")
csv_mb = (out_dir / "orders_1m.csv").stat().st_size / 1024**2
pq_mb = (out_dir / "orders_1m.parquet").stat().st_size / 1024**2
print("CSV 大小(MB):", round(csv_mb, 1))
print("Parquet 大小(MB):", round(pq_mb, 1))
```

</details>

> **衔接下一课**：样本 CSV 和 Parquet 都躺在 `data/` 里了，为什么同样的数据存成 CSV 会同时拖垮速度和内存？下一课亲眼看它的“三重税”与前导零事故。

### 第 3 课 `【零基础必修】` 行存 vs 列存：为什么 CSV 会同时拖垮速度与内存

**① 先看一个生活痛点**：一张 50 列的订单 CSV，业务只问“各地区卖了多少钱”（只用 2 列），脚本却老老实实把 50 列全读进内存、把数字和日期重新当文字拆解一遍，还顺手把邮编 `"00823"` 悄悄吞成了 `823`！

CSV 虽好打开，却是大文件分析最昂贵的格式，因为它收**三重税**：① 全列字节扫描税（跳过无关列也要读）；② 文本反序列化税（每次重解析日期和数字）；③ 无 Schema 类型歧义税（易吞前导零或退化成 `object`）。

> 🖼️ **配图占位（P-461）**：`assets/illustrations/python-pandas-polars-duckdb-analytics-course/01-row-vs-columnar-arrow-parquet.webp`（16:9）—— 行存逐条扫描与列存压缩读取及跨引擎零拷贝内存表对比图。

**② 最小可动手步骤（1-2-3）**

1. 在已装 `pandas` + `pyarrow` 的环境里，跑下面 6 行最小实验，亲眼看 CSV 如何吃掉邮编前导零：

```python
import io
import pandas as pd

csv_txt = "zip_code,amount\n00823,120.5\n00120,99.0\n"
df_bad = pd.read_csv(io.StringIO(csv_txt))
df_good = pd.read_csv(
    io.StringIO(csv_txt), dtype={"zip_code": "string[pyarrow]"}
)
print("默认读入:", df_bad["zip_code"].tolist(), df_bad["zip_code"].dtype)
print("指定类型:", df_good["zip_code"].tolist(), df_good["zip_code"].dtype)
```

2. 养成工程铁律：**CSV 只做外部交付或入库过渡，进入本地分析流程第一步立刻转成 Parquet**。
3. 想要实测“只读 2 列聚合”的差距，可展开下方折叠区运行 `bench()` 对比脚本。

**③ 预期输出 / 你会看到什么（本机 Python + Pandas 2.3.3 实测）**

```text
默认读入: [823, 120] int64
指定类型: ['00823', '00120'] string
```

如果不显式指定 `string[pyarrow]`，`"00823"` 会安静地变成整数 `823`，且没有任何报错提醒。

**④ 新手常见 1–2 个报错现场**

- **报错/警告 1**：`DtypeWarning: Columns (x) have mixed types` → 原因：前 10 万行某 SKU 全是数字，第 100,001 行突然冒出 `"0012A"`，Pandas 只能退回最吃内存的 `object` 列。解决：显式传 `dtype` 并使用 `dtype_backend="pyarrow"`。
- **报错 2**：运行 `bench()` 报 `FileNotFoundError: data/orders_1m.csv` → 原因：终端当前不在 `py-analytics-lab` 根目录，或忘了先跑第 2 课的数据生成脚本。

**⑤ 想深入了解原理 / 进阶规范（选读）**

<details class="ztjh-deepdive" open>
<summary>想深入了解原理 / 进阶规范（选读）</summary>

#### 内存膨胀公式直觉

用纯 Unicode 估算一张 `N` 行、`C_num` 个数值列、`C_str` 个平均长度 `L` 字节的字符串列的表格：

- **CSV 磁盘估算字节** ≈ N × (C_num × 10.5 + C_str × (L + 1.5) + 总列数)
- **Pandas 传统 `object` 字符串内存字节** ≈ N × (C_num × 8 + C_str × (56 + L + 8))
  （每个 Python `str` 对象自身带约 49–56 字节对象头 + 8 字节指针槽位；重复枚举值未转 `category` 时还会被重复分配）
- **Arrow / Polars 连续列存内存字节** ≈ N × (C_num × 8.125 + C_str × (L + 4.125))
  （每列额外带 1 bit 有效性位图标记 Null，字符串用连续字节缓冲 + 偏移量数组，CPU 缓存命中率极高）

用 1,000 万行、10 个平均 20 字节字符串列心算：Pandas `object` 仅对象头与指针就需约 6.4 GB（另加 2 GB 字符数据）；而 Arrow 连续缓冲总计只要约 2.4 GB，字典编码后低基数列还能再缩小 5×–20×。

#### 实测对比：读 2 列聚合的耗时差距

```python
import time
import polars as pl

def bench(name, fn):
    t0 = time.perf_counter()
    res = fn()
    dt = time.perf_counter() - t0
    print(f"{name:24s} -> {dt:.3f}s | rows={len(res)}")

bench("CSV 全量读取再聚合", lambda: (
    pl.read_csv("data/orders_1m.csv")
    .group_by("region").agg(pl.col("amount").sum())
))
bench("Parquet 惰性裁剪 2 列", lambda: (
    pl.scan_parquet("data/orders_1m.parquet")
    .group_by("region").agg(pl.col("amount").sum())
    .collect()
))
```

*(典型现象：在普通 SSD 上，后者通常比前者快出数倍至十余倍，峰值内存大幅降低；具体秒数随硬件不同而异。)*

</details>

> **衔接下一课**：磁盘上我们选定了 Parquet 列存，那数据读进内存后，Pandas、Polars、DuckDB 之间怎么才能不互相“搬砖复制”？下一课认识统一标准 Apache Arrow。

### 第 4 课 `【零基础必修】` Apache Arrow：跨引擎零拷贝的列式内存标准
#### 核心内容

**一句话：Apache Arrow：跨引擎零拷贝的列式内存标准。**

在 Apache Arrow 诞生之前，各数据分析工具各用各的内存排布：Pandas 基于 NumPy 与对象指针，Spark 用 JVM 行存，DuckDB 用自己的向量块。

每次把数据从 DuckDB 交给 Pandas 或从 Spark 拉回本地，都要反复“序列化 → 传输 → 反序列化”，经常占掉一半以上耗时。

**Apache Arrow** 定义了一套跨语言、语言无关的**列式内存布局规范（Columnar In-Memory Format）**：

1. **连续定长缓冲 + 有效性位图（Validity Bitmap）**：每个数值列是按 64 字节对齐的连续内存块，天然适配 CPU **SIMD（单指令多数据，一条指令同时算多个数）**；Null 不再用 `NaN` 强行把整数转浮点，而是用独立的 1 bit/行位图标记。
2. **偏移量数组存变长字符串与嵌套类型**：字符串列由 `offsets` 数组和一块连续 `data` 字节池组成，彻底消灭数百万个分散的 Python 对象指针与垃圾回收（GC）压力。
3. **Arrow Flight 与 C Data Interface**：在同一进程内，Polars、DuckDB、PyArrow 和 Pandas 2.x 只要交换几个 C 结构体指针（描述缓冲区地址、长度、类型和释放回调），就能完成**零拷贝（Zero-Copy）**共享，10 GB 的表切换引擎只需微秒级。

```python
import duckdb
import polars as pl
import pyarrow as pa
import pandas as pd

# 1. PyArrow 作为统一内存格式读取 Parquet
tbl: pa.Table = pl.read_parquet("data/orders_1m.parquet").to_arrow()
print("Arrow schema:\n", tbl.schema)
print("Arrow nbytes(MB):", round(tbl.nbytes / 1024**2, 1))

# 2. 零拷贝移交给 DuckDB 执行 SQL（不复制数据字节）
con = duckdb.connect()
agg_arrow = con.sql("""
    SELECT region, SUM(amount) AS gmv, COUNT(*) AS cnt
    FROM tbl
    GROUP BY region
    ORDER BY gmv DESC
""").arrow()

# 3. 零拷贝转为 Polars 或 Pandas PyArrow 后端
df_pl = pl.from_arrow(agg_arrow)
df_pd = agg_arrow.to_pandas(types_mapper=pd.ArrowDtype)
print(df_pl)
print(df_pd.dtypes)
```

| 互操作路径 | 是否零拷贝 | 常见隐性开销与注意事项 |
| --- | --- | --- |
| Polars ↔ PyArrow Table | 是（绝大多数类型） | 若存在字符串 Chunk 合并或 `StringView` 与 `large_string` 转换可能触发轻量拷贝 |
| DuckDB ↔ PyArrow / Polars | 是（流式 RecordBatch） | 直接 `SELECT FROM df_pl` 即可；`fetchall()` 会退化成 Python 元组列表导致暴慢 |
| PyArrow → Pandas（默认） | 否（字符串会变 `object`） | 务必传 `types_mapper=pd.ArrowDtype` 才能避免退回 Python 对象字符串 |
#### 核查与边界

| PyArrow IPC / Feather | 内存映射零拷贝 | 适合同一台机器多个脚本间高速传递临时表，不用于长期归档（长期归档用 Parquet） |

记住一句架构口诀：**磁盘归档用 Parquet，内存交换用 Arrow，Feather/IPC 只做本机高速中转。**
### 第 5 课 `【零基础必修】` Parquet 深度解剖：Row Group、字典/RLE/ZSTD 与 Hive 分区

Parquet 不只是“压扁的 CSV”，它是一种为分析查询量身打造的**混合行列存储格式（PAX 模型）**。理解它的四个物理概念，有助于写出更高效的查询。

#### Parquet 文件内部四层结构

1. **Row Group（行组）**：把一张大表按行切分成若干大块（常见默认 128 MB–512 MB 或 50 万–100 万行）。并发读取时，不同 CPU 线程各自认领不同的 Row Group 并行解码。
2. **Column Chunk（列块）**：每个 Row Group 内部按列存放，读取某几列时只需按 Footer 偏移量跳转读取对应列块，实现**投影裁剪（Projection Pushdown）**。
3. **Page（页）**：列块进一步切成 1 MB 左右的页，是压缩和编码的基本单位。
4. **Footer 元数据与统计信息**：文件末尾集中记录 Schema、每列每个 Row Group 的 `min`、`max`、`null_count`。如果查询带 `WHERE dt = '2025-12-01'`，而某个 Row Group 的 `max(dt)` 是 `'2025-06-30'`，引擎连这个块都不用读磁盘，直接跳过——这就是**谓词下推与统计信息裁剪（Statistics Pruning）**。

#### 三大黄金编码与压缩算法

| 技术 | 原理 | 最适合的数据形态 | 效果直觉 |
| --- | --- | --- | --- |
| 字典编码（Dictionary） | 把重复字符串映射成小整数 ID（如 `"华东"→0`） | 地区、渠道、状态、类目等低基数列 | 省 80%–95% 空间，过滤可直接比整数 |
| 游程编码（RLE） | 连续相同值存成 `(值, 重复次数)` | 排序后的日期、布尔标记、字典 ID | 对排序列压缩比极高 |
| ZSTD 压缩 | 现代无损块压缩算法（level 1–22，默认常用 3） | 通用归档与本地分析湖 | 比 Snappy 体积小 30%–50%，解压依然极快 |

#### Hive 分区与“小文件地狱”防范

按日期或地区拆分成目录结构，例如：

```text
data/orders_lake/
  region=华东/dt=2025-01-01/part-0.parquet
  region=华东/dt=2025-01-02/part-0.parquet
  region=华南/dt=2025-01-01/part-0.parquet
```

查 `WHERE region = '华东' AND dt >= '2025-06-01'` 时，引擎无需打开无关目录的文件，直接**分区裁剪**。但必须牢记三条分区铁律：

- **绝对禁止按高基数字段分区**（如 `user_id`、`order_id`），否则会产生数万个几 KB 的小文件，文件系统打开文件描述符的耗时远大于扫描数据本身。
- **单文件目标大小控制在 64 MB–512 MB**（压缩后）：小数据（< 500 MB）甚至根本不需要分区，单个按时间排序的 ZSTD Parquet 更快。
- **写前按常用过滤列排序**（如先按 `dt, region` 排序再写出 Parquet）：让每个 Row Group 的 `min/max` 区间尽可能窄且互不重叠，统计裁剪效率才能拉满。

```python
import pyarrow.parquet as pq

pf = pq.ParquetFile("data/orders_1m.parquet")
print("Row Groups:", pf.num_row_groups, "总行数:", pf.metadata.num_rows)
for i in range(pf.num_row_groups):
    rg = pf.metadata.row_group(i)
    col_amt = rg.column(pf.schema_arrow.get_field_index("amount"))
    print(
        f"RG{i}: rows={rg.num_rows}, "
        f"compressed={col_amt.total_compressed_size // 1024}KB, "
        f"min={col_amt.statistics.min}, max={col_amt.statistics.max}"
    )
```

### 第 6 课 `【零基础必修】` 引擎理性选型：Pandas、Polars、DuckDB 还是 Spark（别为 20GB 起集群）

行业里最常见的过度设计，就是数据量明明只有 15 GB Parquet（或 50 GB 原始 CSV），却急忙申请 Spark 集群、配 EMR、调 Executor OOM，每天花 15 分钟等冷启动和 Shuffle。

事实上，在现代多核工作站或 64 GB 内存云主机上，**DuckDB 与 Polars 处理 10–100 GB Parquet 往往远胜小规模 Spark 集群**（消除了网络传输、JVM 序列化和调度开销）。

| 决策维度 | Pandas 2.x（PyArrow + CoW） | Polars（LazyFrame） | DuckDB（单机 OLAP） | Spark / Trino 集群 |
| --- | --- | --- | --- | --- |
| 最佳数据规模（压缩后） | < 1–3 GB | 0.1–50 GB（流式可达更高） | 0.1–200 GB（自动落盘） | 500 GB–PB 级 |
| 主要语言 | Python API | Python / Rust 表达式 | SQL（及 Python 关系 API） | SQL / PySpark |
| 执行模型 | 单核为主、急切执行 | 多核向量化、惰性/流式 | 多核向量化、自动溢出磁盘 | 分布式多节点 Shuffle |
| 上手与生态 | 最广，直连 ML/统计库 | API 整洁，无 Index 坑 | 零服务，BI/SQL 团队零门槛 | 运维复杂、集群成本高 |
| 典型弱项 | 字符串吃内存、易 OOM | 少数复杂全局操作需物化 | 不适合高并发 OLTP 点查 | 小数据冷启动慢且昂贵 |

#### 工程团队最舒服的“三明治组合”

不要陷入非此即彼的宗教争论。真实业务里最高效的架构往往是三者各司其职：

1. **接入与大表裁剪层 → DuckDB 或 Polars `scan_parquet`**：直连本地/S3 几十个 GB 的 Parquet，先过滤日期、裁剪必要列、完成初筛和预聚合，把体量从 30 GB 压到几百 MB。
2. **复杂特征与多步清洗层 → Polars 表达式**：利用 `with_columns`、`when/then/otherwise`、`List/Struct` 和严格 Schema 完成高可读性、高性能转换。
3. **建模与最终兼容交付层 → Pandas 2.x / scikit-learn / openpyxl**：在最后一步通过 `.to_pandas(use_pyarrow_extension_array=True)` 输出给仅支持 Pandas 的统计模型、绘图或 Excel 导出模块。

**自检经验法则**：如果数据压缩后不超过本机内存的 2–5 倍，且单机任务能在 5 分钟内跑完，优先考虑单机 Polars/DuckDB 解决；只有当数据需要跨多台机器持续写入、供数十人并发 BI 查询、或单盘确实装不下时，才值得引入分布式集群。

## 阶段二：核心——Pandas 2.x 向量化、防坑与工程化（第 7–13 课）

### 第 7 课 `【核心必学】` Pandas 2.x 核心进化：PyArrow 后端与 Copy-on-Write 彻底终结 SettingWithCopyWarning
**一句话：Pandas 2.x 核心进化。**

Pandas 1.x 存在三项典型限制：整数列一出现缺失值就强制变 `float64`（大 ID 甚至丢精度）、字符串全靠 Python `object` 吃爆内存、链式赋值动不动抛出 `SettingWithCopyWarning`。

Pandas 2.x 带来了两项里程碑升级：**PyArrow 类型后端**与 **Copy-on-Write（写时复制，CoW——读取时共享，真改写时才拷贝）**。

```python
import pandas as pd

# 1. 全局开启 Copy-on-Write（Pandas 3.0 将成为唯一默认行为）
pd.options.mode.copy_on_write = True
# 2. 全局指定字符串等读取默认走 PyArrow 后端
pd.options.future.infer_string = True

# 读入数据时显式启用 dtype_backend="pyarrow" 与 engine="pyarrow"
df_np = pd.read_csv("data/orders_1m.csv")
df_pa = pd.read_csv(
    "data/orders_1m.csv",
    engine="pyarrow",
    dtype_backend="pyarrow",
)

print("NumPy/object 内存(MB):", round(df_np.memory_usage(deep=True).sum() / 1024**2, 1))
print("PyArrow 后端内存(MB):", round(df_pa.memory_usage(deep=True).sum() / 1024**2, 1))
print(df_pa.dtypes)
```

#### Copy-on-Write 到底解决了什么？

- 在旧版 Pandas 中，`sub = df[df["region"] == "华东"]` 到底返回的是**视图（View）**还是**副本（Copy）**，很难直接判断。 于是当你执行 `sub["amount"] = 0` 时，有时悄悄改了原表 `df`，有时毫无反应，Pandas 只能抛出 `SettingWithCopyWarning`。

开启 `pd.options.mode.copy_on_write = True` 后，规则变得绝对确定、可预测：

- **任何切片或子集变量在逻辑上都表现得像独立副本**——修改 `sub` 永远不会污染 `df`。
- **底层只在真正写入时才触发内存拷贝**（Lazy Copy）——如果只是读 `sub` 做聚合，零额外内存开销。
- **链式赋值 `df["col"][mask] = val` 直接失效（会报 ChainedAssignmentError）**：所有原地修改必须统一写成 `df.loc[mask, "col"] = val`。

```python
# 正确：用 .loc 一次定位修改原表
df_pa.loc[df_pa["amount"] < 0, "amount"] = 0.0

# 安全：子集修改绝不会意外篡改 df_pa
east = df_pa.loc[df_pa["region"] == "华东"]
east = east.assign(vip_flag=east["amount"] >= 500)
```

#### 升级清单

- 在每个遗留 Pandas 项目的入口处补上 `pd.options.mode.copy_on_write = True`，把 `read_csv` / `read_parquet` 切换为 `dtype_backend="pyarrow"`，再全量跑一遍业务脚本修掉极少数隐式依赖视图修改的旧代码，你会立刻收获更低内存和零警告的清晰语义。
### 第 8 课 `【核心必学】` 向量化计算 vs iterrows/apply：100 倍加速的底层直觉
#### 核心内容

**一句话：向量化计算 vs iterrows/apply：100 倍加速的底层直觉。**

在 Pandas 中，性能悬崖往往只在一念之间：**写 Python 循环（`iterrows()` / `itertuples()` / `df.apply(..., axis=1)`）与写底层 C/Arrow 向量化表达式，耗时可能相差 50× 到 200×**。

- 原因是 `iterrows()` 每遍历一行，都要构造一个完整的 Python `Series` 对象并做类型装箱；`apply(axis=1)` 本质上仍是在 Python 解释器里逐行回调你的函数。
- 而向量化运算把整列连续内存一次性交给 NumPy / PyArrow 的 C/C++ 循环与 CPU SIMD 寄存器处理，几乎没有解释器调度开销。

| 写法 | 底层执行路径 | 100 万行典型耗时直觉 | 适用场景 |
| --- | --- | --- | --- |
| `for _, r in df.iterrows():` | 逐行装箱为 Series + Python 循环 | 20–60 秒 | **几乎禁用** |
| `df.apply(fn, axis=1)` | Python 逐行回调 | 5–20 秒 | **尽量禁用**（仅限无法表达的外部 API） |
| `df.itertuples(index=False)` | 轻量 namedtuple 遍历 | 0.5–1.5 秒 | 确实需要逐行发事件/写复杂状态机 |
| `np.where` / `np.select` / `.str` / `.dt` | C/Arrow 连续数组向量化 | 0.01–0.1 秒 | **99% 的业务计算首选** |

#### 把“看似必须写 if/else 的逻辑”改写成向量化

```python
import time
import numpy as np
import pandas as pd

df = pd.read_parquet("data/orders_1m.parquet", engine="pyarrow", dtype_backend="pyarrow")

# 反模式：逐行 apply（仅在 5 万行切片演示避免等待过久）
sample = df.head(50_000).copy()
t0 = time.perf_counter()
_ = sample.apply(
    lambda r: r["amount"] * 0.8 if (r["region"] == "华东" and r["qty"] >= 3)
    else (r["amount"] * 0.9 if r["amount"] >= 300 else r["amount"]),
    axis=1,
)
print(f"apply(5万行): {time.perf_counter() - t0:.3f}s")

# 正模式：np.select 对全量 100 万行向量化
t0 = time.perf_counter()
conds = [
    (df["region"] == "华东") & (df["qty"] >= 3),
    df["amount"] >= 300,
]
choices = [
    df["amount"] * 0.8,
    df["amount"] * 0.9,
]
df["net_amount"] = np.select(conds, choices, default=df["amount"])
print(f"np.select(100万行): {time.perf_counter() - t0:.3f}s")
```

另一类高频慢操作是**字符串正则清洗**和**日期解析**。永远使用 `df["col"].str.contains(..., regex=False)`（纯子串匹配比默认正则快数倍），解析日期时显式传 `format="%Y-%m-%d %H:%M:%S"`，避免 Pandas 对一百万行逐行猜测日期格式。
### 第 9 课 `【核心必学】` 索引陷阱、MultiIndex 拆解与 Tidy Data（melt / pivot / explode）

Pandas 最独特的概念是无处不在的 `Index`，它也是最易出错的设计：**两个 Series 相加时，Pandas 默认按 Index 标签对齐，而不是按行位置对齐！** 如果之前过滤或排序过却没 `reset_index(drop=True)`，结果就会悄无声息地产生大量 `NaN`。

#### 三条使用准则

1. **只把真正需要语义标签/时间切片的列放进 Index**：普通明细表保持干净的 `RangeIndex(0, n)`；一旦做完 `groupby()`，尽快 `.reset_index()` 或直接传 `as_index=False`。
2. **MultiIndex 只作展示，不作中间存储**：多层表头在导出报表时好看，但在代码里继续关联、筛选极易出错。用 `df.columns = ["_".join(map(str, c)).strip("_") for c in df.columns]` 拍平列名。
3. **坚持 Tidy Data（整洁数据）三原则**：每列是一个变量、每行是一条观测、每种观测单元单独成表。

#### 宽表 ↔ 长表 ↔ 嵌套列表展开

```python
import pandas as pd

# 1. 宽表转长表（melt）：适合把 1 月..12 月列名收成 month + revenue 两列
wide = pd.DataFrame({
    "region": ["华东", "华南"],
    "2025-01": [120, 95],
    "2025-02": [135, 110],
})
long_df = wide.melt(id_vars="region", var_name="month", value_name="revenue")

# 2. 长表转宽表（pivot_table）：有重复键时用 aggfunc 聚合，pivot 无聚合会报错
matrix = long_df.pivot_table(
    index="region", columns="month", values="revenue", aggfunc="sum", fill_value=0
).reset_index()
matrix.columns.name = None

# 3. 嵌套列表展开（explode）：例如一单含多个标签
tagged = pd.DataFrame({
    "order_id": [1, 2],
    "tags": [["大促", "满减"], ["复购"]],
})
exploded = tagged.explode("tags", ignore_index=True)
print(long_df, "\n", matrix, "\n", exploded)
```

当你发现“某个聚合或画图怎么写都很别扭”时，十有八九不是函数不会用，而是数据形状还停留在适合人类看的宽表，先 `melt()` 成整洁长表，后面所有操作都会豁然开朗。

### 第 10 课 `【核心必学】` GroupBy、Agg、Transform 与 Rolling / Expanding 滚动窗口
#### 核心内容

**一句话：GroupBy、Agg、Transform 与 Rolling。**

分组与窗口是商业分析的核心语言。Pandas 容易让人混淆的是 `.agg()` 与 `.transform()` 的返回行数区别：

| 方法 | 输出行数 | 典型用途 |
| --- | --- | --- |
| `groupby().agg(...)` | 每组 1 行（折叠） | 区域 GMV 汇总、订单数、去重用户数 |
| `groupby().transform(...)` | 与原表等长（广播回每行） | 计算每单占所在区域金额占比、组内均值填充缺失值 |
| `groupby().filter(...)` | 保留满足整组条件的行 | 仅保留历史下单 ≥ 5 次的活跃用户明细 |
| `rolling("7D")` / `expanding()` | 与原表等长（滑动/累计） | 7 日移动平均、截至当日累计 GMV |

```python
import pandas as pd

df = pd.read_parquet("data/orders_1m.parquet", engine="pyarrow", dtype_backend="pyarrow")

# 1. 命名聚合（Named Aggregation）：一次扫描产出干净的单层列名
summary = (
    df.groupby(["region", "category"], observed=True)
    .agg(
        gmv=("amount", "sum"),
        orders=("order_id", "nunique"),
        avg_amt=("amount", "mean"),
        p95_amt=("amount", lambda s: s.quantile(0.95)),
    )
    .reset_index()
)

# 2. transform：把组内合计贴回原表行，避免多写一次 merge
df["region_gmv"] = df.groupby("region", observed=True)["amount"].transform("sum")
df["share_in_region"] = df["amount"] / df["region_gmv"]

# 3. 时间窗口滚动 7 日 GMV（必须先按时间升序聚合到日粒度）
daily = (
    df.assign(dt=df["ts"].dt.floor("D"))
    .groupby(["region", "dt"], observed=True)["amount"]
    .sum()
    .reset_index()
    .sort_values(["region", "dt"])
)
daily["gmv_7d_ma"] = (
    daily.groupby("region", observed=True)
    .rolling("7D", on="dt")["amount"]
    .mean()
    .reset_index(level=0, drop=True)
    .to_numpy()
)
daily["gmv_cum"] = daily.groupby("region", observed=True)["amount"].cumsum()
print(daily.head(10))
```

#### 性能提醒

- `observed=True` 是给 `category` 分组的必填好习惯，否则 Pandas 会对未出现的组合也生成空行导致内存飙升。 另外，尽量用内置字符串聚合名（`"sum"`, `"mean"`, `"nunique"`）而少用 Python `lambda` 自定义函数，后者无法走 Cython/Arrow 快路径。
### 第 11 课 `【核心必学】` 缺失值语义、可空类型（Int64 / string[pyarrow]）、分类与时区时间戳
**一句话：缺失值语义、可空类型（Int64 / string[pyarrow]）。**

数据质量事故里最隐蔽的一类是**类型悄悄变异**：`user_id` 本是 64 位整数，关联后出现一个空值，旧 Pandas 自动把它变成 `float64`，超过 2 的 53 次方精度（16 位长订单号/雪花 ID）后，末尾几位数字就被无声四舍五入，导致两个不同订单被误判成同一单。

#### 现代 Pandas 必备可空类型与优化类型

| 业务字段 | 易错旧类型 | 推荐现代类型 | 收益 |
| --- | --- | --- | --- |
| 订单号 / 用户 ID | `float64`（遇 NaN 后） | `Int64` 或 `int64[pyarrow]` | 保留精确整数 + 原生 `<NA>` |
| 布尔标记 | `object`（含 None） | `boolean` 或 `bool[pyarrow]` | 避免 `if col:` 歧义，支持三值逻辑 |
| 低基数枚举（地区/状态） | `object` 字符串 | `category` 或 Arrow Dictionary | 内存骤降 80%+，groupby 提速明显 |
| 自由文本 | `object` | `string[pyarrow]` | 内存减半以上，空值统一为 `<NA>` |
#### 核查与边界

| 跨国/跨端时间戳 | 无时区 naive datetime | `datetime64[ns, UTC]`（tz-aware） | 避免夏令时与东八区/UTC 混算错 8 小时 |

```python
import pandas as pd

raw = pd.DataFrame({
    "order_id": pd.Series(["1844674407370955160", "1844674407370955161", None], dtype="string[pyarrow]"),
    "region": pd.Series(["华东", "华东", "华南"], dtype="category"),
    "is_vip": pd.Series([True, False, None], dtype="boolean"),
    "paid_at_utc": pd.to_datetime(
        ["2025-05-01 00:30:00", "2025-05-01 16:00:00", "2025-05-02 02:15:00"],
        utc=True,
    ),
})

# 精确可空整数（字符串先保留再转可空 Int64，不经过 float64）
raw["order_id_num"] = raw["order_id"].astype("Int64")

# 时区转换：先确保 UTC，再转业务时区 Asia/Shanghai 取自然日
raw["paid_at_bj"] = raw["paid_at_utc"].dt.tz_convert("Asia/Shanghai")
raw["biz_date_bj"] = raw["paid_at_bj"].dt.date

print(raw.dtypes)
print(raw[["paid_at_utc", "paid_at_bj", "biz_date_bj"]])
```

**缺失值三板斧**：
1. 先用 `df.isna().mean().sort_values(ascending=False)` 审查各列缺失率；
2. 区分“真缺失（未发生）”“异常脏值（如 `-999`/`""`）”与“关联未命中”；
3. 建模或报表前明确采用删除、业务默认填充或加 `is_missing` 指示列，切忌盲目 `fillna(0)` 拉偏均值。
### 第 12 课 `【核心必学】` Merge 与 Join 校验：validate="many_to_one" 与重复键爆炸审计

如果只选一个会导致商业报表金额虚增翻倍、事后最难察觉的 Bug，那就是**多对多 Join 键重复爆炸（Fan-out Explosion）**。

例如订单表 100 万行左关联用户维表，若拉链表漏过滤当前有效行导致 2 万用户重复出现 2 次——关联后会变成 110 万行，总 GMV 虚增 10%，且代码完全不报错！

#### 把校验参数写死在每一条 `merge()` 里

```python
import pandas as pd

orders = pd.DataFrame({
    "order_id": [1, 2, 3],
    "user_id": [101, 102, 101],
    "amount": [100.0, 200.0, 150.0],
})
users_dim = pd.DataFrame({
    "user_id": [101, 102, 103],
    "tier": ["gold", "silver", "bronze"],
})

# 防御式 merge：强制校验右表键唯一 + 标记来源覆盖率
merged = orders.merge(
    users_dim,
    on="user_id",
    how="left",
    validate="many_to_one",   # 一旦 users_dim 出现重复 user_id，立刻抛 MergeError！
    indicator=True,           # 生成 _merge 列用于审计未命中率
)

assert len(merged) == len(orders), f"行数异常膨胀: {len(orders)} -> {len(merged)}"
print("关联覆盖分布:\n", merged["_merge"].value_counts(normalize=True))
```

| `validate` 取值 | 含义 | 常见业务场景 |
| --- | --- | --- |
| `"one_to_one"` | 左右键都必须唯一 | 订单主表 ↔ 订单扩展风控表 |
| `"many_to_one"` | 左可重复，右必须唯一 | 订单明细表 ↔ 用户/商品维表（最常用） |
| `"one_to_many"` | 左必须唯一，右可重复 | 订单主表 ↔ 订单商品明细行 |
| `"many_to_many"` | 允许两边都重复 | 仅在明确确认的映射表关系中使用，且必须打印前后行数比 |

#### 键类型与空白字符隐形陷阱

合并前还应做两项 1 秒快检：

1. **键类型一致**：`"00101"`（字符串）和 `101`（整数）永远关联不上，还会直接报错或全空。统一先 `strip()` 去首尾空格、统一大小写并显式转型。
2. **排查前导空键（Null Key）**：SQL 中 `NULL = NULL` 为未知不会匹配，但在 Pandas 某些版本 `merge` 会把两个 `NaN` 当作相等键直接配对！**关联前必须先剔除或单独处理关联键为空的记录**。

### 第 13 课 `【核心必学】` 方法链工程化：用 .pipe() 与 .assign() 写出可读的生产分析管道
#### 核心内容

**一句话：用 .pipe() 与 .assign() 写出可读的生产分析管道。**

混乱的 Notebook 里最常见的是 `df1`, `df2`, `df_tmp`, `df_final`, `df_final_v2`——谁也看不清哪一行悄悄改了过滤口径。

现代 Pandas 推荐**函数式方法链（Method Chaining）**：把每步清洗写成纯函数，用 `.pipe()`、`.assign()`、`.loc[]` 串联成自上而下的流水线。

```python
import pandas as pd

def filter_valid_orders(df: pd.DataFrame, min_amount: float = 0.0) -> pd.DataFrame:
    return df.loc[(df["amount"] > min_amount) & df["user_id"].notna()].copy()

def enrich_features(df: pd.DataFrame) -> pd.DataFrame:
    return df.assign(
        dt=lambda x: x["ts"].dt.floor("D"),
        is_weekend=lambda x: x["ts"].dt.dayofweek >= 5,
        unit_price=lambda x: x["amount"] / x["qty"],
        amount_band=lambda x: pd.cut(
            x["amount"],
            bins=[0, 50, 200, 500, float("inf")],
            labels=["小额", "中额", "大额", "超高额"],
        ),
    )

def audit_rowcount(df: pd.DataFrame, stage: str) -> pd.DataFrame:
    print(f"[AUDIT] {stage}: rows={len(df):,}, cols={df.shape[1]}, nulls={int(df.isna().sum().sum()):,}")
    return df

report = (
    pd.read_parquet("data/orders_1m.parquet", engine="pyarrow", dtype_backend="pyarrow")
    .pipe(audit_rowcount, stage="原始读入")
    .pipe(filter_valid_orders, min_amount=1.0)
    .pipe(audit_rowcount, stage="有效订单过滤")
    .pipe(enrich_features)
    .groupby(["region", "amount_band"], observed=True)
    .agg(
        gmv=("amount", "sum"),
        orders=("order_id", "nunique"),
        weekend_ratio=("is_weekend", "mean"),
    )
    .reset_index()
    .sort_values(["region", "gmv"], ascending=[True, False])
)
print(report.head(12))
```

这种写法的三大工程优势：
1. **无中间垃圾变量**：不会留下十几个占据数 GB 内存的 `df_tmp` 残留变量。
2. **随时插拔审计钩子**：`.pipe(audit_rowcount, ...)` 既打印行数与空值变化，又原样返回 DataFrame，调试完一行注释即可下线。
3. **极易单元测试与复用**：每个纯函数可以独立放到 `src/transforms.py`，既能被 Notebook 调用，也能被定时脚本和 CLI 复用。

#### 核查与边界

## 阶段三：进阶——Polars 表达式、LazyFrame 与超内存流式（第 14–20 课）

### 第 14 课 `【核心必学】` Polars 设计哲学：表达式、严格 Schema、无隐藏索引与 Rust 多核

**Polars** 不是“用 Rust 重写一遍 Pandas”，而是从零设计的新一代列式 DataFrame 引擎。它直接建立在 Arrow 内存模型之上，围绕四条铁律重构了数据分析心智：

1. **彻底移除隐藏 Index**：所有列都是平等的字段，按位置与显式键运算，永远不会再发生“两个 Series 相加因 Index 不对齐变成 NaN”的灵异事件。
2. **严格强类型 Schema**：没有含糊的 `object` 万能桶！一列要么是 `Int64`、要么是 `Utf8/String`、要么是 `Categorical`、要么是 `Struct`/`List`。任何类型错误在规划阶段就能早早暴露。
3. **表达式（Expression）为一等公民**：在 Polars 里，`pl.col("amount").sum().alias("gmv")` 不是一个立刻算出来的数字，而是一棵**可组合、可并行、可优化的计算描述树**。当你写 `[expr1, expr2, expr3]` 时，Polars 会自动用 Rust 线程池并行计算多列表达式。
4. **原生多线程与 SIMD**：不需要装 Dask、不需要开 `multiprocessing`，单机 16 核会自动全部跑满，且不受 Python GIL（全局解释器锁）限制。

| 概念对比 | Pandas 2.x | Polars |
| --- | --- | --- |
| 索引（Index） | 核心概念（单层/多层 Index） | **无 Index**（始终按列操作） |
| 字符串/任意类型 | 历史默认 `object`，需显式开 PyArrow | 原生 Arrow 连续字符串（无 `object` 退化） |
| 多列并行 | 基本单线程串行执行 | Rust 线程池自动并行执行多个表达式 |
| 查询优化器 | 急切执行（写什么算什么） | `LazyFrame` 自带逻辑优化器（下推、裁剪、公共子表达式消除） |
| 缺失值区分 | 混用 `NaN` / `None` / `NaT` / `<NA>` | 严格区分 `null`（缺失）与浮点 `NaN`（非数） |

```python
import polars as pl

df = pl.read_parquet("data/orders_1m.parquet")
print("Schema:", df.schema)
print("Estimated size(MB):", round(df.estimated_size("mb"), 1))

# 表达式可复用、可组合、可批量作用于多列（选择器 cs）
import polars.selectors as cs

num_summary = df.select(
    cs.numeric().mean().name.suffix("_mean"),
    cs.numeric().max().name.suffix("_max"),
)
print(num_summary)
```

- 初学者从 Pandas 转来只需要适应一个小习惯：**不要写 `df["a"] = ...`，改写 `df = df.with_columns((...).alias("a"))`；不要在 `select()` 外面先算中间列再塞回来，把所有独立表达式放进同一个 `.with_columns([...])` 里让 Polars 自动并行！**

### 第 15 课 `【核心必学】` DataFrame vs LazyFrame：读懂 .explain() 查询计划与谓词/投影下推
#### 核心内容

**一句话：读懂 .explain() 查询计划与谓词/投影下推。**

如果只用 `pl.read_parquet()`（急切模式 `DataFrame`），就只发挥了 Polars 一半威力；真正提速省内存的是 **`LazyFrame`（惰性执行）**。

用 `pl.scan_parquet()` 打开文件时，Polars **一行数据都不读**，而是先把 `filter`、`with_columns`、`group_by`、`select` 拼成查询计划树；最后调 `.collect()` 时再由优化器统一改写执行。

> 🖼️ **配图占位（P-462）**：`assets/illustrations/python-pandas-polars-duckdb-analytics-course/02-polars-lazy-plan-pushdown.webp`（16:9）—— 惰性执行计划经谓词下推与投影裁剪后多线程并行流水线图。

#### 三大核心自动优化

1. **投影下推（Projection Pushdown）**：就算你的 `.select("region", "amount")` 写在管道最末尾，优化器也会把它推到最底层的 `Parquet SCAN` 算子里，只从磁盘解码这 2 列，跳过其余几十列。
2. **谓词下推（Predicate Pushdown）**：就算 `.filter(pl.col("amount") > 500)` 写在特征计算之后，优化器也会把过滤推到读盘阶段，直接利用 Parquet Row Group `min/max` 统计信息跳过无关数据块。
3. **公共子表达式消除与切片下推（CSE & Slice Pushdown）**：重复出现的计算只算一次；末尾带 `.head(100)` 时，扫描阶段凑够所需行数就提前停止。

```python
import polars as pl

lf = (
    pl.scan_parquet("data/orders_1m.parquet")
    .with_columns(
        (pl.col("amount") / pl.col("qty")).alias("unit_price"),
        pl.col("ts").dt.date().alias("dt"),
    )
    .filter(pl.col("region").is_in(["华东", "华南"]) & (pl.col("amount") >= 200))
    .group_by("dt", "region")
    .agg(
        pl.col("amount").sum().alias("gmv"),
        pl.col("unit_price").mean().alias("avg_unit_price"),
    )
    .sort("dt", "region")
    .select("dt", "region", "gmv")  # 注意：最终不需要 avg_unit_price！
)

print("=== 优化前计划 (optimized=False) ===")
print(lf.explain(optimized=False))
print("\n=== 优化后计划 (optimized=True) ===")
print(lf.explain(optimized=True))

result = lf.collect()
print(result.head(6))
```

学会读 `.explain(optimized=True)` 是区分普通用户与高手的分水岭：盯紧 `PARQUET SCAN` 行里的 **`PROJECT x/y COLUMNS`**（是否裁剪列）与 **`SELECTION: ...`**（是否下推过滤）。

如果 `SELECTION` 停在 `FILTER` 上方没下推，通常是前面插了无法下推的 Python **UDF（自定义函数 `map_elements`）** 挡住了优化器。
### 第 16 课 `【进阶精通】` 表达式四件套：with_columns、group_by、over() 窗口与 when/then/otherwise
#### 核心内容

**一句话：表达式四件套：with_columns、group_by、over()。**

Polars 的表达力强到你用四个核心积木就能拼出 90% 的复杂商业分析指标：

1. **`with_columns()`**：保留原表所有列，并新增/覆盖列（多个表达式自动并行）。
2. **`group_by().agg()`**：折叠聚合，一个列表里可以同时放过滤聚合、分位数、去重、甚至收集列表。
3. **`.over(...)`**：SQL `OVER (PARTITION BY ...)` 的 Python 原生化身——**无需先 group_by 再 join 回原表**，直接在表达式里算组内占比、组内排名、组内滞后值。
4. **`pl.when(...).then(...).otherwise(...)`**：向量化多分支条件，彻底替代 `np.select` 与 `apply(axis=1)`。

```python
import polars as pl

df = pl.read_parquet("data/orders_1m.parquet")

# 1. 一次 with_columns 同时完成条件打标 + 组内窗口占比 + 组内排名
enriched = (
    df.with_columns(
        pl.when((pl.col("region") == "华东") & (pl.col("qty") >= 3))
        .then(pl.lit("华东大单"))
        .when(pl.col("amount") >= 500)
        .then(pl.lit("高客单"))
        .otherwise(pl.lit("常规"))
        .alias("order_tag"),

        # over() 窗口：组内占比 & 组内金额降序排名
        (pl.col("amount") / pl.col("amount").sum().over("region")).alias("share_in_region"),
        pl.col("amount").rank("ordinal", descending=True).over("region").alias("amt_rank"),
    )
)

# 2. group_by 配合条件过滤聚合（类似 SQL FILTER (WHERE ...)）
summary = (
    enriched.group_by("region", "channel")
    .agg(
        pl.len().alias("total_orders"),
        pl.col("amount").sum().alias("gmv"),
        pl.col("amount").filter(pl.col("order_tag") == "高客单").sum().alias("high_ticket_gmv"),
        pl.col("user_id").n_unique().alias("uv"),
        pl.col("amount").quantile(0.95).alias("p95_amt"),
        pl.col("category").mode().first().alias("top_category"),
    )
    .sort("gmv", descending=True)
)
print(summary.head(8))
```

**窗口函数小窍门**：`.over("region", order_by="ts")`（或先 `.sort("ts")` 再 `.shift(1).over("user_id")`）可以一行算出用户“距离上次下单间隔了多少天”，写法简洁且无需 Python 循环。

#### 核查与边界

### 第 17 课 `【进阶精通】` 嵌套类型（List / Struct / Array）与高速字符串正则清洗
#### 核心内容

**一句话：嵌套类型（List / Struct / Array）与高速字符串正则清洗。**

现实里的埋点日志、API 返回 JSON 常不是扁平二维表：订单带多标签（`List`）、事件带嵌套对象（`Struct`）、向量固定 128 维（`Array`）。

传统 Pandas 只能把它们塞进 `object` 列里用慢吞吞的 `apply(lambda d: d["city"])`，而 Polars 提供了**一等原生列式嵌套类型**。

```python
import polars as pl

logs = pl.DataFrame({
    "event_id": [1, 2, 3],
    "raw_msg": [
        "  ORDER=1001; sku=AB-2025; phone=13800138000  ",
        "order=1002; sku=CD-2025; phone=13900139000",
        "order=1003; sku=EF-2025; phone=invalid",
    ],
    "tags": [["大促", "新客", "满减"], ["复购", "大促"], []],
    "ctx": [
        {"city": "上海", "level": 3},
        {"city": "深圳", "level": 5},
        {"city": "成都", "level": 1},
    ],
})

cleaned = logs.with_columns(
    # 1. 高速链式字符串清洗 + 正则捕获组（基于 Rust regex 引擎）
    pl.col("raw_msg").str.strip_chars().str.to_lowercase()
    .str.extract(r"order=(\d+)", 1).cast(pl.Int64).alias("order_id"),
    pl.col("raw_msg").str.extract(r"sku=([A-Z]+-\d+)", 1).alias("sku"),
    # PII 脱敏掩码：保留前 3 后 4，绝不在日志输出完整手机号
    pl.col("raw_msg").str.extract(r"phone=(1\d{10})", 1)
    .str.replace(r"(\d{3})\d{4}(\d{4})", "${1}****${2}")
    .alias("phone_masked"),

    # 2. List 原生列表运算：不需要先 explode 再 groupby！
    pl.col("tags").list.len().alias("tag_count"),
    pl.col("tags").list.contains("大促").alias("has_promo"),
    pl.col("tags").list.join("|").alias("tags_joined"),

    # 3. Struct 零拷贝字段解包
    pl.col("ctx").struct.field("city").alias("city"),
    pl.col("ctx").struct.field("level").alias("vip_level"),
).drop("raw_msg", "ctx")

print(cleaned)

# 需要扁平化做标签维统计时，再 explode()
print(cleaned.select("order_id", "tags").explode("tags"))
```

#### 注意事项

`pl.col("col").str.extract_groups(pattern)` 可以一次性从一条日志正则里提取多个字段成 `Struct`，再 `.unnest()` 展开成多列，比连续跑 5 次 `str.extract()` 快得多。
### 第 18 课 `【进阶精通】` 高级关联：asof 时序对齐、anti / semi 过滤与连接策略调优
#### 核心内容

**一句话：高级关联：asof 时序对齐、anti / semi 过滤与连接策略调优。**

除了常规 `inner` / `left` / `full` 连接，数据分析里有三类关联在 Polars 中表达简洁、性能又远超子查询：

1. **`anti` join（反连接）**：保留左表中**没有**出现在右表里的行——最适合找“注册但从未下单的用户”“昨日有今日流失的 SKU”“维表缺失的脏外键”。
2. **`semi` join（半连接）**：保留左表中**至少匹配一次**的行，且**绝不会像 left/inner join 那样因为右表有重复键而把左表行数放大！**
3. **`join_asof`（最近邻时序连接）**：为每一条成交/埋点，精确匹配时间 ≤ 当前时刻的最近一条报价、汇率或用户当时会员等级。

```python
import polars as pl
from datetime import datetime

# 1. semi / anti join：天然防重复键膨胀！
orders = pl.DataFrame({"order_id": [1, 2, 3, 4], "user_id": [10, 20, 30, 10]})
vip_events = pl.DataFrame({"user_id": [10, 10, 30], "event": ["升金", "续费", "升银"]})

vip_orders = orders.join(vip_events, on="user_id", how="semi")   # 仍是 3 行，不会变 5 行
non_vip_orders = orders.join(vip_events, on="user_id", how="anti")
print("VIP 订单(semi):", vip_orders)
print("非 VIP 订单(anti):", non_vip_orders)

# 2. join_asof：交易匹配最近 5 秒内的报价（务必先按 on 列排序！）
trades = pl.DataFrame({
    "symbol": ["AAPL", "AAPL", "MSFT"],
    "ts": [datetime(2025, 5, 1, 9, 30, 5), datetime(2025, 5, 1, 9, 30, 20), datetime(2025, 5, 1, 9, 30, 8)],
    "qty": [100, 50, 200],
}).sort("ts")

quotes = pl.DataFrame({
    "symbol": ["AAPL", "AAPL", "MSFT"],
    "ts": [datetime(2025, 5, 1, 9, 30, 2), datetime(2025, 5, 1, 9, 30, 10), datetime(2025, 5, 1, 9, 30, 6)],
    "bid": [180.1, 180.4, 410.2],
}).sort("ts")

matched = trades.join_asof(
    quotes,
    on="ts",
    by="symbol",
    strategy="backward",   # 只看成交前最近报价，杜绝未来函数泄露！
    tolerance="5s",
)
print("ASOF 匹配结果:\n", matched)
```

**防未来函数铁律**：量化回测、风控特征与归因中使用 `join_asof` 时，默认锁定 `strategy="backward"`，切忌误用 `"nearest"` 把未来信息泄露到过去（**Look-ahead Bias**）。

Polars 1.x 起 `join(..., validate="m:1")` 同样支持键唯一断言，养成习惯每条维表关联都写上。

#### 核查与边界

### 第 19 课 `【进阶精通】` 超内存流式引擎：streaming=True 与 sink_parquet 落盘实战
#### 核心内容

**一句话：streaming=True 与 sink_parquet 落盘实战。**

用 16 GB 内存笔记本清洗 50 GB 原始 CSV/Parquet 时，普通 `.collect()` 仍可能 OOM。这时轮到 Polars 的**流式执行引擎（Streaming）**出场。

它把大表切成一批批小块（**Morsel，数据分片**）逐批处理，并用 **`sink_parquet()`** 直接落盘，峰值内存可稳压在几百 MB 到 1–2 GB。

```python
import polars as pl

# 示例：把超大原始多文件 CSV/Parquet 清洗过滤后流式直接落盘为 ZSTD Parquet
# 关键点：全程不调用 .collect() 把全表拉回内存！
(
    pl.scan_parquet("data/raw_events_*.parquet")
    .filter(
        (pl.col("amount") > 0)
        & pl.col("event_date").is_between(pl.date(2025, 1, 1), pl.date(2025, 12, 31))
    )
    .with_columns(
        pl.col("region").cast(pl.Categorical),
        (pl.col("amount") * 100).round(0).cast(pl.Int64).alias("amount_cents"),
    )
    .select("event_date", "region", "user_id", "amount_cents")
    .sink_parquet(
        "data/clean_events_2025.parquet",
        compression="zstd",
        row_group_size=500_000,
    )
)
```

对于结果集很小但输入很大的汇总任务，可以在 `.collect(engine="streaming")`（旧版为 `collect(streaming=True)`）中启用流式引擎：

```python
agg_small = (
    pl.scan_parquet("data/clean_events_2025.parquet")
    .group_by("event_date", "region")
    .agg(
        pl.col("amount_cents").sum().alias("gmv_cents"),
        pl.len().alias("orders"),
    )
    .collect(engine="streaming")
)
```

| 操作类型 | 是否适合流式执行 | 注意事项 |
| --- | --- | --- |
| `filter` / `select` / `with_columns` | 极佳（纯逐批流水线） | 峰值内存几乎恒定 |
| 低基数 `group_by` 聚合 | 极佳（流式分片聚合） | 分组键基数极高（如千万级 `user_id`）时仍需大量哈希表内存 |
| `join`（小右表） | 良好 | 右表能放进内存即可高速流式探测 |
| 全局 `sort` / 复杂 `over()` / Python UDF | 易退回内存物化 | 建议先用 `explain(engine="streaming")` 确认计划中是否出现 `STREAMING` |

#### 核查与边界

- **工程建议**：处理 50 GB 原始 CSV 时，用 `pl.scan_csv(...).sink_parquet(...)` 一次流式转码成 Parquet，之后所有分析、关联与重算都会进入秒级体验；如果机器内存极紧且需要海量高基数 `GROUP BY / JOIN`，可以直接切换下一阶段的 **DuckDB（自动磁盘溢出）**。
### 第 20 课 `【进阶精通】` 平滑迁移指南：遗留 Pandas 管道迁往 Polars 与 Arrow 零拷贝互操作

现实项目不可能一夜推翻重写。最稳妥的迁移路线是**“外围不动、热点先行、Arrow 零拷贝桥接、逐段替换”**。

#### 迁移动作四步法

1. **先抓瓶颈（Profile）**：不要盲目改写 0.1 秒的报表拼接脚本；只迁移耗时超过 5 秒或内存吃紧的 `read_csv`、大 `groupby`、多表 `merge` 与复杂正则清洗。
2. **用 Parquet 切开读写边界**：上游吐出 Parquet，Polars 读入清洗计算后再吐出 Parquet 或 Arrow Table。
3. **保留接口契约与数值对账**：迁移前后对同一份脱敏样本运行对比断言——行数、主键集合、数值列总和误差 < `1e-9`、空值数量完全一致。
4. **注意三处最易忽略的语义差异**：

| 语义细节 | Pandas 习惯 | Polars 默认行为 | 迁移对账要点 |
| --- | --- | --- | --- |
| 空值参与比较/求和 | `NaN` 传播或忽略 | `null` 与 `NaN` 严格区分 | 检查上游是否有浮点 `NaN`，必要时先 `.fill_nan(None)` |
| 排序时缺失值位置 | 默认排最后（`na_position="last"`） | 默认排最前（可传 `nulls_last=True`） | Top-N / 排名对账时务必显式指定 `nulls_last=True` |
| 字符串与数字拼接 | 常隐式转 `object` | 严格报错禁止混拼 | 显式 `.cast(pl.String)` |
| `groupby` 键顺序 | 默认 `sort=True` | 默认无序（并行更快） | 需要确定顺序时显式 `.sort(...)` |

#### 零拷贝桥接代码模板

```python
import pandas as pd
import polars as pl

def heavy_transform_via_polars(pdf: pd.DataFrame) -> pd.DataFrame:
    # 1. Pandas -> Polars（若 pdf 使用 PyArrow 后端，近似零拷贝）
    pl_df = pl.from_pandas(pdf)

    # 2. Polars 多核完成重计算
    res = (
        pl_df.lazy()
        .filter(pl.col("amount") > 0)
        .group_by("region", "category")
        .agg(
            pl.col("amount").sum().alias("gmv"),
            pl.col("order_id").n_unique().alias("orders"),
        )
        .sort(["region", "gmv"], descending=[False, True])
        .collect()
    )

    # 3. 零拷贝转回 Pandas PyArrow 后端，兼容下游 sklearn / matplotlib
    return res.to_pandas(use_pyarrow_extension_array=True)
```

把这段模式封装成一个适配器后，哪怕团队里还有老同事坚持用 Pandas 画图建模，核心计算瓶颈也已经悄悄提速了 10 倍。

> **衔接下一阶段**：Polars 用 Python 表达式跑满了多核；如果你想直接用 **SQL** 对着几十个 GB 的文件开查、并获得超内存自动落盘能力，阶段四请出 DuckDB。

## 阶段四：深入——DuckDB 单机 OLAP 与 SQL-on-Files（第 21–26 课）

### 第 21 课 `【核心必学】` DuckDB 架构：“分析领域的 SQLite”与向量化无服务执行引擎
**一句话：DuckDB 架构：“分析领域的 SQLite”与向量化无服务执行引擎。**

- 如果说 SQLite 用一个单文件干掉了轻量级 OLTP 业务对独立数据库服务的依赖，那么 **DuckDB** 就是**分析型（OLAP）世界里的 SQLite**：`pip/uv install duckdb` 即可运行，**零服务端进程、零端口、零配置文件**，直接嵌入在你的 Python 脚本、Jupyter 笔记本或命令行里。

> 🖼️ **配图占位（P-463）**：`assets/illustrations/python-pandas-polars-duckdb-analytics-course/03-duckdb-local-analytics-stack.webp`（16:9）—— 单机分析引擎直连本地文件、数据湖与笔记本输出自动化报表架构图。

#### 为什么 DuckDB 单机分析如此强悍？

1. **列式存储 + 向量化执行（Vectorized Execution）**：不同于 Postgres/SQLite 每次处理“一行”（Volcano 逐行模型，虚函数调用开销大），DuckDB 一次处理 **2048 行一列的数据向量**，紧密契合 CPU L1/L2 缓存并充分触发 SIMD 指令。
2. **多核并行 Morsel 调度**：查询自动拆成小任务块跑满所有 CPU 核，同时动态负载均衡。
3. **优雅的磁盘溢出（Out-of-Core Spilling）**：遇到大于物理内存的 `GROUP BY`、`JOIN` 或 `ORDER BY`，DuckDB 会把中间哈希表与排序段平滑落盘到临时目录，**慢一点但绝不轻易 OOM 崩溃**——这是它相比纯内存工具最关键的可靠性优势。
4. **单文件便携数据库（`.duckdb`）**：既可以直接查外部 Parquet/CSV 不建表，也可以把清洗后的维度表与聚合视图持久化成一个可拷走的 `.duckdb` 文件。

```python
import duckdb

# 内存模式：适合临时分析外部 Parquet / CSV 文件
con_mem = duckdb.connect()
print("DuckDB 版本:", duckdb.__version__)

# 持久化单文件模式：适合沉淀本地小数据仓库 / 多次复用中间层
con_db = duckdb.connect("data/local_mart.duckdb")
con_db.sql("""
    CREATE OR REPLACE TABLE orders_mart AS
    SELECT
        DATE_TRUNC('day', ts) AS dt,
        region,
        category,
        COUNT(*) AS orders,
        SUM(amount) AS gmv
    FROM read_parquet('data/orders_1m.parquet')
    GROUP BY ALL
""")
print(con_db.sql("SELECT region, SUM(gmv) AS gmv FROM orders_mart GROUP BY region ORDER BY gmv DESC"))
con_db.close()
```

#### 边界提醒

DuckDB 天生为**批量读多写少、大扫描聚合**设计。不要把它用作每秒几百并发小事务插入/点更新的 Web 后端主库（那是 SQLite WAL 或 PostgreSQL 的领地）；但也正因如此，把单机分析报表、数据湖探索和 Parquet ETL 交给 DuckDB 再合适不过。
### 第 22 课 `【核心必学】` SQL-on-Files：零加载直查 CSV / JSON / Parquet / Excel 与通配符 Glob
#### 核心内容

**一句话：SQL-on-Files。**

DuckDB 最让数据分析师惊艳的功能是 **SQL-on-Files**：你根本不需要先 `CREATE TABLE` 导入数据，也不用先把文件全量塞进 RAM，直接把文件路径、甚至**通配符 Glob 与 Hive 分区目录**写进 `FROM` 子句就能开查。

```python
import duckdb

con = duckdb.connect()

# 1. 直查单个或多个 Parquet 文件（自动谓词与投影下推）
print(con.sql("""
    SELECT region, COUNT(*) AS cnt, ROUND(SUM(amount), 2) AS gmv
    FROM 'data/orders_1m.parquet'
    WHERE amount >= 100
    GROUP BY ALL
"""))

# 2. 通配符 Glob 直查一整个目录 + 读取 Hive 分区虚拟列 + 文件名溯源
# 假设存在 data/orders_lake/region=*/dt=*/*.parquet
hive_sql = """
    SELECT
        region,
        dt,
        filename,
        COUNT(*) AS rows_cnt
    FROM read_parquet(
        'data/orders_lake/region=*/dt=*/*.parquet',
        hive_partitioning = true,
        union_by_name = true,     -- 自动对齐多天文件偶发的新增列！
        filename = true
    )
    WHERE dt >= '2025-06-01'
    GROUP BY ALL
"""

# 3. 直查 CSV 与 JSON Lines（NDJSON）并自动推断编码与类型
csv_res = con.sql("""
    SELECT
        region,
        SUM(amount) AS gmv
    FROM read_csv('data/orders_1m.csv', auto_detect = true, sample_size = 50000)
    GROUP BY region
    ORDER BY gmv DESC
""")
print(csv_res)

# 4. 直查 Excel（spatial 或 excel 扩展，按需安装）
# con.sql("INSTALL excel; LOAD excel; SELECT * FROM read_xlsx('reports/plan.xlsx', sheet='Sheet1');")
```

#### 零代码命令行也能用 DuckDB

安装独立 `duckdb` CLI 后，日常在终端查一个 5 GB 的 CSV 文件只需要一行，连 Python 都不用启动：

```bash
# 快速窥探前 10 行并做格式转换（CSV -> ZSTD Parquet）
duckdb -c "COPY (SELECT * FROM read_csv('data/orders_1m.csv')) TO 'data/out.parquet' (FORMAT PARQUET, COMPRESSION ZSTD);"

# 交互式查看表结构与汇总统计（SUMMARIZE 神器）
duckdb -c "SUMMARIZE SELECT * FROM 'data/orders_1m.parquet';"
```

`SUMMARIZE` 一行语句就能输出每一列的最小/最大值、近似去重基数、均值、分位数（q25/q50/q75）与空值比例，拿到任何陌生大文件时，第一句先跑它。
### 第 23 课 `【核心必学】` DuckDB 现代 SQL 语法：EXCLUDE、REPLACE、QUALIFY、ASOF、PIVOT 与 FILTER
#### 核心内容

**一句话：DuckDB 现代 SQL 语法。**

如果你习惯了传统 MySQL / Hive SQL 里又臭又长的子查询嵌套和手写 40 个列名，DuckDB 的“友好的现代 SQL（Friendly SQL）”可大幅简化分析 SQL。

| 现代语法 | 解决的问题 | 传统 SQL 的痛苦写法 |
| --- | --- | --- |
| `SELECT * EXCLUDE (col)` | 去掉敏感列或临时辅助列 | 手动敲出剩余 48 个列名 |
| `SELECT * REPLACE (expr AS col)` | 原地清洗/转换某一列类型或脱敏 | 同样要手写全部列名 |
| `GROUP BY ALL` / `ORDER BY ALL` | 免去在 GROUP BY 里复制粘贴长表达式 | 每次改 SELECT 都要同步改 GROUP BY |
| `QUALIFY` | 直接按窗口函数结果过滤 Top-N | 必须再套一层 `WITH cte AS (...) SELECT * FROM cte WHERE rn <= 3` |
| `FILTER (WHERE ...)` | 一次扫描做多口径条件聚合 | 写满屏 `SUM(CASE WHEN ... THEN ... ELSE 0 END)` |
| `PIVOT / UNPIVOT` | 行列透视互转 | 十几行 `MAX(CASE WHEN ...)` |
#### 核查与边界

| `ASOF JOIN` | 时序最近邻匹配 | 低效的相关子查询或不等值笛卡尔积 |

```python
import duckdb

con = duckdb.connect()

# 综合演示：EXCLUDE/REPLACE + FILTER + QUALIFY + GROUP BY ALL
top_sql = """
WITH daily_region AS (
    SELECT
        DATE_TRUNC('day', ts)::DATE AS dt,
        region,
        COUNT(*) AS orders,
        SUM(amount) AS gmv,
        SUM(amount) FILTER (WHERE channel = 'app') AS app_gmv,
        SUM(amount) FILTER (WHERE amount >= 500) AS big_order_gmv,
        APPROX_COUNT_DISTINCT(user_id) AS approx_uv
    FROM 'data/orders_1m.parquet'
    GROUP BY ALL
)
SELECT
    * REPLACE (ROUND(gmv, 2) AS gmv, ROUND(app_gmv / NULLIF(gmv, 0), 4) AS app_share),
    ROW_NUMBER() OVER (PARTITION BY region ORDER BY gmv DESC) AS day_rank
FROM daily_region
QUALIFY day_rank <= 3
ORDER BY region, day_rank
"""
print(con.sql(top_sql))

# 原生 PIVOT 一键生成区域 × 类目透视宽表
pivot_sql = """
PIVOT (
    SELECT region, category, amount
    FROM 'data/orders_1m.parquet'
)
ON category
USING ROUND(SUM(amount), 0) AS gmv
GROUP BY region
ORDER BY region
"""
print(con.sql(pivot_sql))
```

这些语法不仅大幅缩短代码行数，而且完全是 SQL 声明式优化器原生执行的——例如 `APPROX_COUNT_DISTINCT` 基于 HyperLogLog 算法，在亿级日志上估算 UV 误差仅 ~1% 左右，内存却只需要几 KB。
### 第 24 课 `【进阶精通】` Python 无缝集成：零拷贝查询 Pandas / Polars / Arrow 并双向写回
**一句话：零拷贝查询 Pandas / Polars / Arrow 并双向写回。**

DuckDB 与 Python 生态的融合几乎无感：**只要作用域里有 Pandas、Polars 或 PyArrow 变量名，DuckDB SQL 就能直接 `FROM 变量名` 查询它**。

背后走的是 **Arrow / C Data Interface**（跨语言直接传内存指针的零拷贝协议），不会先把表导出成 CSV 再读回来。

```python
import duckdb
import pandas as pd
import polars as pl

# 准备两张内存表：一张 Polars，一张 Pandas PyArrow 后端
orders_pl = pl.read_parquet("data/orders_1m.parquet")
region_budget_pd = pd.DataFrame({
    "region": pd.Series(["华东", "华南", "华北", "西南", "海外"], dtype="string[pyarrow]"),
    "target_gmv": pd.Series([60_000_000.0, 42_000_000.0, 34_000_000.0, 20_000_000.0, 14_000_000.0], dtype="float64[pyarrow]"),
})

con = duckdb.connect()

# 直接在一条 SQL 里跨引擎关联 Polars 表与 Pandas 表！
rel = con.sql("""
    WITH actual AS (
        SELECT region, SUM(amount) AS actual_gmv, COUNT(*) AS orders
        FROM orders_pl
        GROUP BY region
    )
    SELECT
        a.region,
        ROUND(a.actual_gmv, 2) AS actual_gmv,
        b.target_gmv,
        ROUND(a.actual_gmv / b.target_gmv * 100, 1) AS finish_pct
    FROM actual a
    LEFT JOIN region_budget_pd b USING (region)
    ORDER BY finish_pct DESC
""")

# 双向无损写回：选择最适合下游的格式
res_pl = rel.pl()        # 推荐：零拷贝返回 Polars DataFrame
res_arrow = rel.arrow()  # 推荐：零拷贝返回 PyArrow Table
res_pd = rel.df()        # 返回 Pandas DataFrame（大数据请优先 .arrow().to_pandas(types_mapper=pd.ArrowDtype)）
print(res_pl)
```

#### 参数化查询防注入与批量输出

当你在自动化报表脚本里传入动态日期或地区参数时，**永远使用参数化占位符 `$param` 或 `?`**，不要用 f-string 拼 SQL 字符串（既防 SQL 注入，也避免特殊字符如单引号导致报错）：

```python
min_amt = 200.0
target_region = "华东"
filtered = con.execute(
    "SELECT region, COUNT(*) AS cnt FROM 'data/orders_1m.parquet' WHERE region = ? AND amount >= ? GROUP BY region",
    [target_region, min_amt],
).pl()
print(filtered)
```

#### 性能优化提醒

在结果集很大时，永远不要调用 `.fetchall()`（会把数百万行装箱成 Python `list[tuple]` 迅速耗尽内存）；一律用 `.pl()`、`.arrow()` 或 `COPY (...) TO 'out.parquet'` 直接落盘。
### 第 25 课 `【进阶精通】` 连接外部生态：S3 / MinIO / R2、MotherDuck、Iceberg 与 Postgres Attach
#### 核心内容

**一句话：连接外部生态：S3 / MinIO / R2、MotherDuck。**

- 现代分析很少只面对本地一个硬盘。 DuckDB 的**扩展机制（Extensions）与 `ATTACH` 语法**让它化身为万能“分析联邦网关”：你可以从自己的笔记本直接用 SQL 关联本地 Parquet、云端 S3 对象存储里的 Iceberg/Delta 表，以及只读库里的 PostgreSQL 业务维表！

```sql
-- 1. 访问 S3 / MinIO / Cloudflare R2（开启 httpfs 与安全 Secret 管理，勿硬编码密钥）
INSTALL httpfs;
LOAD httpfs;

CREATE SECRET r2_prod (
    TYPE S3,
    KEY_ID 'from_env_var',
    SECRET 'from_env_var',
    REGION 'auto',
    ENDPOINT 'your-account.r2.cloudflarestorage.com'
);
-- 更推荐直接在 Python 里从 os.environ 读取后注入 SECRET，绝不写入 Git！

-- 直接远程读取 S3/R2 上的 Parquet（只拉取所需列与命中的 Row Group 字节区间！）
SELECT region, SUM(amount)
FROM 's3://analytics-bucket/orders/dt=2025-05-*/part-*.parquet'
GROUP BY ALL;
```

#### 联邦查询：Attach PostgreSQL / SQLite / Iceberg

```sql
-- 2. 直接挂载只读 PostgreSQL 业务维表，与本地大文件 Parquet 做关联
INSTALL postgres;
LOAD postgres;

ATTACH 'dbname=biz user=readonly host=127.0.0.1' AS pg_db (TYPE POSTGRES, READ_ONLY);

SELECT
    p.region,
    u.tier,
    SUM(p.amount) AS gmv
FROM 'data/orders_1m.parquet' p
JOIN pg_db.public.users_dim u ON p.user_id = u.user_id
GROUP BY ALL;

-- 3. 直读 Apache Iceberg 开放表格式
INSTALL iceberg;
LOAD iceberg;
SELECT COUNT(*) FROM iceberg_scan('s3://lake/warehouse/events');
```

| 外部连接方式 | 典型用途 | 安全与生产注意 |
| --- | --- | --- |
| `httpfs` (S3/MinIO/R2) | 按需远程裁剪分析冷归档 Parquet | 只拉取 HTTP Range 请求，但高频重复查同一批文件建议先缓存到本地 NVMe |
| `ATTACH ... (TYPE POSTGRES, READ_ONLY)` | 本地日志直接关联线上只读维表 | 务必使用最小权限只读账号并加 `READ_ONLY`，大事实表勿直接跨网全拉 |
| `iceberg` / `delta` | 直读数据湖开放表快照与时间旅行 | 确认表元数据版本兼容，避免写入正在被 Spark 并发修改的生产表 |
| MotherDuck (`md:`) | 把 DuckDB 数据库无缝同步/弹性扩到云端 | 涉密/PII 数据需先按公司合规要求审批或脱敏 |
### 第 26 课 `【进阶精通】` DuckDB 性能调优：memory_limit、temp_directory 落盘、线程数与排序压缩

DuckDB 默认开箱即用性能已经极佳，但遇到 50 GB+ 大表关联或跑在 Docker 限额容器里时，掌握以下 5 个调优旋钮就能把“偶发 OOM / 慢查询”变成“稳如磐石的流水线”。

```python
import duckdb

con = duckdb.connect()

# 1. 显式限制内存上限（容器内务必低于 cgroup 限制，留 20%-30% 给 OS 与 Python）
con.sql("SET memory_limit = '8GB';")

# 2. 配置高速 NVMe 临时溢出目录（超内存 JOIN/SORT 自动落盘不崩溃）
con.sql("SET temp_directory = 'data/.duckdb_tmp';")
con.sql("SET max_temp_directory_size = '60GB';")

# 3. 线程数控制（默认全核；多任务并发调度时按比例限制避免互相抢核）
con.sql("SET threads = 8;")

# 4. 保留插入顺序开关：无需按原文件行序输出时关闭，可明显省内存提速！
con.sql("SET preserve_insertion_order = false;")

# 5. 开启进度条与执行计划分析
con.sql("SET enable_progress_bar = true;")
print(con.sql("EXPLAIN ANALYZE SELECT region, SUM(amount) FROM 'data/orders_1m.parquet' GROUP BY region"))
```

#### 写出高性能 Parquet 文件的黄金参数

分析查询一半的速度取决于**写数据时怎么排布**：

```sql
-- 先按高频过滤列 (dt, region) 排序，再以 ZSTD 与合理 Row Group 大小写出
COPY (
    SELECT * FROM 'data/orders_1m.parquet'
    ORDER BY ts, region
) TO 'data/orders_sorted_zstd.parquet' (
    FORMAT PARQUET,
    COMPRESSION ZSTD,
    COMPRESSION_LEVEL 3,
    ROW_GROUP_SIZE 500000
);
```

| 常见慢查询症状 | 首选排查动作 | 常见根因与解法 |
| --- | --- | --- |
| 容器直接被 `SIGKILL` (Exit 137) | 检查 `memory_limit` 是否高于容器限额 | DuckDB 按宿主机物理 RAM 估算默认上限；显式设为容器限额的 70% |
| 大 `JOIN` 内存暴涨 | 用 `EXPLAIN ANALYZE` 看哪张表进了哈希表 Build 端 | 先过滤小维表、只选必要列，或确保大表不触发重复键扇出爆炸 |
| `COPY` 导出文件过大且查询慢 | 检查 `COMPRESSION` 与是否排序 | 默认可能用 Snappy 或无序；改用 `ZSTD` 并按时间/区域 `ORDER BY` |
| 查询上千个小 Parquet 极慢 | `ls -lh` 检查平均文件大小 | 小文件合并（Compaction）到单文件 128 MB–512 MB |

## 阶段五：实战——质量治理、自动化交付与毕业项目（第 27–32 课）

### 第 27 课 `【核心必学】` 数据质量与 Schema 契约：Pandera 与 DuckDB 断言防漂移

数据分析最可怕的不是脚本崩溃报错——崩溃了你立刻会去修；最可怕的是**上游悄悄改了口径（单位从元变分、地区 `"华东"` 变 `"East"`、某天漏推了 40% 数据），而你的自动化脚本安静无声地跑完了，将错误报表发出！**

防范静默污染的唯一工程手段，是在清洗入口和报表出口设置**自动化数据质量闸门（Data Quality Gate）**。

#### 方案 A：Pandera 定义声明式 Schema 契约（同时支持 Pandas 与 Polars）

```python
import polars as pl
import pandera.polars as pa_pl

OrdersSchema = pa_pl.DataFrameSchema(
    {
        "order_id": pa_pl.Column(pl.Int64, unique=True, nullable=False),
        "user_id": pa_pl.Column(pl.Int64, pa_pl.Check.gt(0), nullable=False),
        "region": pa_pl.Column(
            pl.String,
            pa_pl.Check.isin(["华东", "华南", "华北", "西南", "海外"]),
            nullable=False,
        ),
        "amount": pa_pl.Column(
            pl.Float64,
            [pa_pl.Check.gt(0), pa_pl.Check.lt(1_000_000)],
            nullable=False,
        ),
        "qty": pa_pl.Column(pl.Int16, pa_pl.Check.in_range(1, 500), nullable=False),
    },
    strict=False,   # 若禁止上游新增未知列，改为 strict=True
)

df = pl.read_parquet("data/orders_1m.parquet")
validated = OrdersSchema.validate(df)
print("Pandera Schema 校验通过:", validated.height, "行")
```

#### 方案 B：DuckDB 超大表零加载 SQL 断言（含行数漂移监控）

当数据有几千万行不想全量拉进 Python 时，直接用 DuckDB SQL 做 1 秒钟全表质量扫描：

```python
import duckdb

def assert_parquet_quality(path: str, prev_day_rows: int | None = None) -> None:
    con = duckdb.connect()
    row = con.execute("""
        SELECT
            COUNT(*) AS total_rows,
            COUNT(*) - COUNT(DISTINCT order_id) AS dup_order_ids,
            SUM(CASE WHEN amount IS NULL OR amount <= 0 THEN 1 ELSE 0 END) AS bad_amounts,
            SUM(CASE WHEN region NOT IN ('华东','华南','华北','西南','海外') THEN 1 ELSE 0 END) AS bad_regions
        FROM read_parquet(?)
    """, [path]).fetchone()

    total_rows, dup_ids, bad_amt, bad_reg = row
    errors = []
    if total_rows == 0:
        errors.append("空表异常：total_rows == 0")
    if dup_ids > 0:
        errors.append(f"主键重复：{dup_ids} 条重复 order_id")
    if bad_amt > 0:
        errors.append(f"金额异常：{bad_amt} 条 <= 0 或空值")
    if bad_reg > 0:
        errors.append(f"枚举漂移：{bad_reg} 条非法 region")
    if prev_day_rows and abs(total_rows - prev_day_rows) / prev_day_rows > 0.30:
        errors.append(f"行数漂移超 30%：{prev_day_rows} -> {total_rows}")

    if errors:
        raise ValueError("数据质量闸门拦截:\n- " + "\n- ".join(errors))
    print(f"[DQ PASS] {path}: rows={total_rows:,}")

assert_parquet_quality("data/orders_1m.parquet")
```

记住四维必查清单：**唯一性（主键无重）、完整性（关键列无空）、值域有效性（范围/枚举合法）、体量稳定性（行数与均值环比不骤降骤增）**。

### 第 28 课 `【进阶精通】` 内存剖析与分块 ETL：tracemalloc、memray 与 out-of-core 稳健模式
#### 核心内容

**一句话：tracemalloc、memray 与 out-of-core 稳健模式。**

写大文件脚本时，光看“现在占多少内存”远远不够，往往是在某个 `merge` 或 `sort` 时**峰值内存飙升到平时 3–5 倍**，触发系统 OOM Killer。学会科学测量内存峰值，才能精准瘦身。

```python
import tracemalloc
import pandas as pd

def profile_fn(label: str, fn):
    tracemalloc.start()
    result = fn()
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"[{label}] 结束常驻={current/1024**2:.1f}MB | 峰值={peak/1024**2:.1f}MB")
    return result

# 对比 Pandas object vs PyArrow 后端内存峰值
profile_fn("CSV->Pandas object", lambda: pd.read_csv("data/orders_1m.csv", usecols=["order_id", "region", "amount"]))
profile_fn("Parquet->Pandas Arrow", lambda: pd.read_parquet("data/orders_1m.parquet", columns=["order_id", "region", "amount"], engine="pyarrow", dtype_backend="pyarrow"))
```

> 提示：`tracemalloc` 主要追踪 Python 堆分配；想同时看到 Rust（Polars）、C++（PyArrow/DuckDB）的原生内存分配，在 Linux/macOS 下推荐运行 **`uv run memray run script.py && uv run memray flamegraph memray-*.bin`** 生成交互式内存火焰图（Windows 下可直接观察 `psutil.Process().memory_info().rss` 采样）。

#### PyArrow 分批流式（Out-of-Core RecordBatch）ETL 模板

如果你必须用自定义 Python 逻辑（比如调用某老牌脱敏库）处理 100 GB Parquet，可以按 `iter_batches` 逐块消费，峰值内存始终锁定在一个 Batch 大小：

```python
import pyarrow.parquet as pq

pf = pq.ParquetFile("data/orders_1m.parquet")
total_gmv = 0.0
total_rows = 0

for batch in pf.iter_batches(batch_size=100_000, columns=["region", "amount"]):
    tbl_chunk = batch.to_pandas(types_mapper=None)
    east = tbl_chunk.loc[tbl_chunk["region"] == "华东", "amount"]
    total_gmv += float(east.sum())
    total_rows += len(east)

print(f"华东分块累计订单={total_rows:,}, GMV={total_gmv:,.2f}")
```

**稳健分块原则**：
- 每块目标大小控制在 5 万–50 万行（约 30 MB–200 MB 未压缩内存），过小则调度开销高，过大则失去分块省内存效果。
- 写盘时用 `pq.ParquetWriter` 统一固定 Schema 逐块 `write_table()`，并在 `finally` 中安全关闭句柄（最好先写到 `.tmp` 临时文件，全部成功后再 `os.replace()` 原子改名，防止中途崩溃留下损坏半成品）。
### 第 29 课 `【核心必学】` 自动化报表交付：openpyxl / xlsxwriter 多表精排 Excel 与样式模板
#### 核心内容

**一句话：无论数据技术多先进，业务方每天打开的依然很可能是 Excel 工作簿。**

- **。 用 `df.to_excel()` 直接裸导出的表格没有列宽、没有千分位、表头丑陋、长数字变科学计数法——而用 **`xlsxwriter`**（写入速度快、支持原生图表与条件格式）只需多写 30 行辅助函数，就能交付媲美咨询公司的精排多 Sheet 报表。


```python
from pathlib import Path
import pandas as pd
import polars as pl

out_xlsx = Path("reports/executive_sales_report.xlsx")
out_xlsx.parent.mkdir(exist_ok=True)

lf = pl.scan_parquet("data/orders_1m.parquet")

by_region = (
    lf.group_by("region")
    .agg(
        pl.len().alias("订单数"),
        pl.col("amount").sum().round(2).alias("GMV_元"),
        pl.col("amount").mean().round(2).alias("客单价_元"),
        pl.col("user_id").n_unique().alias("下单UV"),
    )
    .sort("GMV_元", descending=True)
    .collect()
    .to_pandas()
)

by_cat = (
    lf.group_by("category")
    .agg(
        pl.len().alias("订单数"),
        pl.col("amount").sum().round(2).alias("GMV_元"),
    )
    .sort("GMV_元", descending=True)
    .collect()
    .to_pandas()
)

with pd.ExcelWriter(out_xlsx, engine="xlsxwriter") as writer:
    wb = writer.book
    hdr_fmt = wb.add_format({"bold": True, "bg_color": "#0284c7", "font_color": "#ffffff", "border": 1, "align": "center"})
    money_fmt = wb.add_format({"num_format": "#,##0.00", "border": 1})
    int_fmt = wb.add_format({"num_format": "#,##0", "border": 1})
    txt_fmt = wb.add_format({"border": 1})

    for sheet_name, df_sheet in [("区域总览", by_region), ("类目拆解", by_cat)]:
        df_sheet.to_excel(writer, sheet_name=sheet_name, index=False, startrow=1, header=False)
        ws = writer.sheets[sheet_name]
        ws.freeze_panes(1, 0)
        ws.autofilter(0, 0, len(df_sheet), len(df_sheet.columns) - 1)

        for col_idx, col_name in enumerate(df_sheet.columns):
            ws.write(0, col_idx, col_name, hdr_fmt)
            if "元" in col_name:
                ws.set_column(col_idx, col_idx, 16, money_fmt)
            elif col_name in ("订单数", "下单UV"):
                ws.set_column(col_idx, col_idx, 13, int_fmt)
            else:
                ws.set_column(col_idx, col_idx, 14, txt_fmt)

    # 在区域总览表右侧嵌入原生 Excel 柱状图
    chart = wb.add_chart({"type": "column"})
    chart.add_series({
        "name": "区域 GMV (元)",
        "categories": ["区域总览", 1, 0, len(by_region), 0],
        "values": ["区域总览", 1, 2, len(by_region), 2],
        "fill": {"color": "#0284c7"},
    })
    chart.set_title({"name": "各区域 GMV 对比"})
    writer.sheets["区域总览"].insert_chart("G2", chart)

print("已生成精排 Excel:", out_xlsx)
```

| 库选型 | 读写能力 | 大文件速度 | 最佳用途 |
| --- | --- | --- | --- |
| `xlsxwriter` | 仅写（不支持修改已有文件） | 快（支持 `constant_memory` 模式） | 自动化新生成多 Sheet 精美报表 + 内嵌图表 |
| `openpyxl` | 读 + 改 + 写 | 中等 | 基于公司既有美观 `.xlsx` 模板填数并保留原有格式 |
#### 核查与边界

| `fastexcel` / `calamine` | 仅读（Rust 编写） | **极快（快 10×）** | Polars / Pandas 快速读入大型历史 Excel 报表 |
### 第 30 课 `【核心必学】` HTML / PDF 简报生成、定时 CLI 任务与无头自动化调度
#### 核心内容

**一句话：HTML / PDF 简报生成、定时 CLI 任务与无头自动化调度。**

Excel 适合让同事自己再筛选透视，而面向管理层的晨报/周报更适合**零门槛打开的 HTML 单页简报或 PDF**，并由命令行 CLI 定时自动产出，彻底告别每天早上 9 点手滑复制粘贴。

```python
# src/daily_brief_cli.py
import argparse
import html
from datetime import date
from pathlib import Path
import duckdb

def build_brief(parquet_path: str, out_html: str) -> None:
    con = duckdb.connect()
    rows = con.execute("""
        SELECT region, COUNT(*) AS orders, ROUND(SUM(amount), 2) AS gmv,
               ROUND(AVG(amount), 2) AS aov
        FROM read_parquet(?)
        GROUP BY region
        ORDER BY gmv DESC
    """, [parquet_path]).fetchall()

    total_gmv = sum(r[2] for r in rows)
    tr_html = "\n".join(
        f"<tr><td>{html.escape(str(r[0]))}</td><td>{r[1]:,}</td>"
        f"<td>{r[2]:,.2f}</td><td>{r[3]:,.2f}</td></tr>"
        for r in rows
    )
    doc = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>经营日报 {date.today()}</title>
<style>
body{{font-family:system-ui,sans-serif;max-width:780px;margin:2rem auto;padding:0 1rem;color:#0f172a;}}
h1{{color:#0284c7;border-bottom:2px solid #bae6fd;padding-bottom:.4rem;}}
table{{width:100%;border-collapse:collapse;margin-top:1rem;}}
th,td{{padding:.55rem .7rem;border:1px solid #cbd5e1;text-align:right;}}
th:first-child,td:first-child{{text-align:left;}}
th{{background:#e0f2fe;}}
</style></head><body>
<h1>区域经营简报（{date.today()}）</h1>
<p>累计 GMV：<strong>{total_gmv:,.2f} 元</strong>（数据来源：{html.escape(parquet_path)}）</p>
<table><thead><tr><th>区域</th><th>订单数</th><th>GMV(元)</th><th>客单价(元)</th></tr></thead>
<tbody>{tr_html}</tbody></table></body></html>"""
    Path(out_html).parent.mkdir(parents=True, exist_ok=True)
    Path(out_html).write_text(doc, encoding="utf-8")
    print("简报已生成:", out_html)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", default="reports/daily_brief.html")
    args = parser.parse_args()
    build_brief(args.input, args.output)
```

> 提示：上例对所有外部字符串严格调用 `html.escape()` 防止 **XSS（跨站脚本注入）**；若需要 PDF，可结合 `weasyprint`（HTML → PDF）直出可打印文档。

#### 三种常见零运维调度方式

- **Linux / macOS Cron**：`0 8 * * 1-5 cd /opt/py-analytics-lab && uv run python src/daily_brief_cli.py --input data/orders_1m.parquet >> logs/brief.log 2>&1`
- **Windows 任务计划程序**：执行 `uv.exe run python src/daily_brief_cli.py --input data/orders_1m.parquet`，记得勾选“起始于”项目根目录。
- **GitHub Actions / CI 定时**：使用 `schedule: cron` 配合 Secrets 注入对象存储只读凭据，跑完直接把脱敏汇总报告推送到企业微信/飞书机器人 Webhook（严禁把含 PII 明细发往公网群！）。
### 第 31 课 `【进阶精通】` 交互式探索可视化：Plotly 与 Altair 衔接 DuckDB / Polars 大结果集聚合
#### 核心内容

**一句话：交互式探索可视化。**

一个高频新手错误是：**把 1,000 万行原始明细直接塞进 Plotly / Matplotlib / Altair 画散点图**——会导致浏览器卡死白屏、生成的 HTML 文件高达 500 MB，而且几百万个点叠在一起根本看不出分布。

正确的“现代大表可视化范式”只有一条铁律：**永远让 DuckDB / Polars 先在后端把千万行聚合成几百到几千个统计点（时间桶、分箱直方图、Top-N 汇总），再把轻量结果集交给 Plotly / Altair 交互渲染。**

```python
import duckdb
import plotly.express as px
import altair as alt

con = duckdb.connect()

# 1. 由 DuckDB 先完成千万级数据的日粒度聚合（只返回几百行！）
daily_df = con.sql("""
    SELECT
        DATE_TRUNC('day', ts)::DATE AS dt,
        region,
        SUM(amount) AS gmv,
        COUNT(*) AS orders
    FROM 'data/orders_1m.parquet'
    GROUP BY ALL
    ORDER BY dt, region
""").pl()

# 2. Plotly：一键生成可缩放/悬停交互的独立 HTML 趋势图
fig = px.line(
    daily_df.to_pandas(),
    x="dt",
    y="gmv",
    color="region",
    title="各区域每日 GMV 趋势（DuckDB 后端聚合）",
    template="plotly_white",
)
fig.write_html("reports/gmv_trend.html", include_plotlyjs="cdn")

# 3. Altair（Vega-Lite 语法）：适合探索分布、分面与联动筛选
hist_df = con.sql("""
    SELECT
        FLOOR(LEAST(amount, 1000) / 50) * 50 AS amt_bin,
        COUNT(*) AS cnt
    FROM 'data/orders_1m.parquet'
    GROUP BY ALL
    ORDER BY amt_bin
""").pl()

chart = (
    alt.Chart(hist_df)
    .mark_bar(color="#0284c7")
    .encode(
        x=alt.X("amt_bin:Q", title="订单金额分箱（元，上限截断 1000）"),
        y=alt.Y("cnt:Q", title="订单数量"),
        tooltip=["amt_bin", "cnt"],
    )
    .properties(title="订单金额分布直方图（DuckDB 服务端分箱）", width=640, height=320)
)
chart.save("reports/amount_hist.html")
print("已导出交互图：reports/gmv_trend.html 与 reports/amount_hist.html")
```

| 绘图库 | 核心优势 | 离线注意 |
| --- | --- | --- |
| Plotly Express | 交互体验好、图型全（折线/热力/漏斗/地图） | 需完全离线交付时传 `include_plotlyjs=True`（HTML 会多 ~3 MB） |
| Altair (Vega-Lite) | 声明式语法极简洁，与 Polars 原生兼容 | 同样支持导出 JSON 规范嵌进前端应用或 Marimo |
#### 核查与边界

| Matplotlib / Seaborn | 出版级静态矢量图（PDF/SVG/论文报告） | 大量点建议改用 `hexbin` / `hist2d` 密度图避免重叠 |
### 第 32 课 `【求职考证】` 毕业实战（5,000 万行电商日志本地数据湖）与资深数据分析师面试 10 题

#### 毕业综合实战：单机扛下 5,000 万行多文件电商日志湖

把前面 31 课串成一条生产级单机分析管道——模拟按月拆分的 5,000 万行事件日志（约 4–6 GB 未压缩 CSV 或 ~500 MB–1 GB ZSTD Parquet），走完 3 步闭环：

1. **Step 1 分片建湖（`step1_generate_sharded_parquet`）**：按月生成 12 个 ZSTD Parquet 分片（首次体验可把 `rows_per_month` 改为 `500_000` 试跑，再拉满到 `4_200_000` ≈ 5,040 万行）。
2. **Step 2 质量闸门与漏斗聚合（`step2_duckdb_quality_and_funnel`）**：DuckDB 配置 `memory_limit='8GB'` 与 `temp_directory` 自动落盘，先拦截负数/空值，再一次扫描算出月度 × 区域 `view/click/cart/pay` 漏斗与 GMV。
3. **Step 3 指标衍生与导出（`step3_polars_kpis`）**：Polars 零拷贝接手漏斗宽表，用 `.over("event_month")` 算出 `ctr`、`cvr`、`aov` 与月度 `gmv_share`，落盘 Parquet 与 CSV 供日报使用。

- **预期输出形态（需本地安装 `polars`、`duckdb`）**：终端依次打印各分片生成行数、`[DQ PASS] 扫描总量=... 行，异常金额=0` 与前 5 行 KPI 预览表（本机未预装 `polars`/`duckdb`，不伪造具体运行耗时与随机金额）。

<details class="ztjh-deepdive" open>
<summary>展开查看完整可运行毕业脚本 src/capstone_lakehouse.py</summary>

```python
# src/capstone_lakehouse.py
from pathlib import Path
import duckdb
import numpy as np
import polars as pl

LAKE_RAW = Path("data/capstone_raw")
LAKE_CURATED = Path("data/capstone_curated")
REPORTS = Path("reports")
for p in (LAKE_RAW, LAKE_CURATED, REPORTS):
    p.mkdir(parents=True, exist_ok=True)

def step1_generate_sharded_parquet(months: int = 12, rows_per_month: int = 4_200_000) -> None:
    """生成约 5,040 万行分片 Parquet（可按机器磁盘空间先用较小 rows_per_month 试跑）"""
    rng = np.random.default_rng(2025)
    regions = np.array(["华东", "华南", "华北", "西南", "海外"])
    events = np.array(["view", "click", "cart", "pay"])
    for m in range(1, months + 1):
        out = LAKE_RAW / f"events_2025_{m:02d}.parquet"
        if out.exists():
            continue
        ev = rng.choice(events, size=rows_per_month, p=[0.65, 0.20, 0.10, 0.05])
        amt = np.where(ev == "pay", np.round(rng.lognormal(4.7, 0.75, rows_per_month), 2), 0.0)
        df = pl.DataFrame({
            "event_month": np.full(rows_per_month, f"2025-{m:02d}"),
            "user_id": rng.integers(1, 2_000_000, size=rows_per_month, dtype=np.int64),
            "region": rng.choice(regions, size=rows_per_month, p=[0.35, 0.25, 0.20, 0.12, 0.08]),
            "event_type": ev,
            "amount": amt,
        })
        df.write_parquet(out, compression="zstd", row_group_size=500_000)
        print(f"已生成分片 {out.name}: {rows_per_month:,} 行")

def step2_duckdb_quality_and_funnel() -> pl.DataFrame:
    con = duckdb.connect()
    con.sql("SET memory_limit = '8GB';")
    con.sql("SET temp_directory = 'data/.duckdb_tmp';")
    con.sql("SET preserve_insertion_order = false;")

    # 质量闸门：全量 5,000 万行空值与负数检查
    total, bad_amt = con.sql("""
        SELECT
            COUNT(*),
            SUM(CASE WHEN amount < 0 OR event_type IS NULL THEN 1 ELSE 0 END)
        FROM read_parquet('data/capstone_raw/events_*.parquet')
    """).fetchone()
    assert total > 0 and bad_amt == 0, f"质量异常: total={total}, bad_amt={bad_amt}"
    print(f"[DQ PASS] 扫描总量={total:,} 行，异常金额=0")

    # 一次全表扫描产出月度 × 区域漏斗转化与 GMV（自动落盘稳健聚合）
    funnel = con.sql("""
        SELECT
            event_month,
            region,
            COUNT(*) FILTER (WHERE event_type = 'view') AS views,
            COUNT(*) FILTER (WHERE event_type = 'click') AS clicks,
            COUNT(*) FILTER (WHERE event_type = 'cart') AS carts,
            COUNT(*) FILTER (WHERE event_type = 'pay') AS pays,
            ROUND(SUM(amount), 2) AS gmv,
            APPROX_COUNT_DISTINCT(user_id) FILTER (WHERE event_type = 'pay') AS approx_buyers
        FROM read_parquet('data/capstone_raw/events_*.parquet')
        GROUP BY ALL
        ORDER BY event_month, region
    """).pl()

    out_mart = LAKE_CURATED / "monthly_region_funnel.parquet"
    funnel.write_parquet(out_mart, compression="zstd")
    return funnel

def step3_polars_kpis(funnel: pl.DataFrame) -> None:
    kpi = (
        funnel.with_columns(
            (pl.col("clicks") / pl.col("views")).round(4).alias("ctr"),
            (pl.col("pays") / pl.col("views")).round(4).alias("cvr"),
            (pl.col("gmv") / pl.col("pays")).round(2).alias("aov"),
            (pl.col("gmv") / pl.col("gmv").sum().over("event_month")).round(4).alias("gmv_share"),
        )
        .sort(["event_month", "gmv"], descending=[False, True])
    )
    kpi.write_parquet(LAKE_CURATED / "monthly_region_kpi.parquet", compression="zstd")
    kpi.write_csv(REPORTS / "capstone_kpi.csv")
    print("毕业项目完成！前 5 行 KPI：\n", kpi.head(5))

if __name__ == "__main__":
    # 首次体验可改为 rows_per_month=500_000（共 600 万行）快速验通后再拉满至 5,000 万行
    step1_generate_sharded_parquet(months=12, rows_per_month=4_200_000)
    funnel_df = step2_duckdb_quality_and_funnel()
    step3_polars_kpis(funnel_df)
```

</details>


#### 资深数据分析师 Python 栈面试 10 题

<details>
<summary>1. 为什么同样 1,000 万行含字符串的数据，CSV 转 Parquet 后体积小 5–10 倍，且 Pandas 读入后内存反而比磁盘 CSV 还大？</summary>

Parquet 是列式存储，结合字典编码、RLE 与 ZSTD 压缩，低基数重复字符串和排序时间列压缩比极高；且元数据存有 Row Group `min/max` 支持裁剪。

传统 Pandas 读入 CSV 时，每格字符串都会分配独立的 Python `str` 对象（约 49–56 字节对象头 + 8 字节指针），常膨胀成原 CSV 的 2–4 倍。

启用 `dtype_backend="pyarrow"` 或切到 Polars 连续缓冲可立降 60%–85% 内存。

</details>

<details>
<summary>2. Apache Arrow 相比 Pickle、CSV 和 JSON 在跨引擎传递数据时到底强在哪里？</summary>

Arrow 是语言无关的列式内存布局规范：连续定长缓冲区 + 独立 1 bit 有效性位图 + 字符串偏移数组，天然对齐 CPU SIMD 缓存。

通过 C Data Interface，DuckDB、Polars、PyArrow 与 Pandas 2.x 只需交换指针即可零拷贝共享；Pickle 慢、不跨语言，且有任意代码执行风险。

</details>

<details>
<summary>3. Pandas 2.x 开启 Copy-on-Write（CoW）后，性能会变慢吗？它彻底消灭了什么 Bug？</summary>

绝大多数读多写少场景不会变慢甚至更快，因为 CoW 采用“惰性复制”：切片时只共享引用，只有真写且引用计数 > 1 时才拷贝对应列块。

它消灭了“有时改原表、有时改副本”的模糊语义与 `SettingWithCopyWarning`，让链式赋值确定报错，统一改用 `df.loc[mask, "a"] = v`。

</details>

<details>
<summary>4. 什么情况下绝不能用 `df.iterrows()` 或 `df.apply(axis=1)`？如何重构？</summary>

行数超过数万行时都应避免，因为它们在 Python 解释器里逐行装箱/回调，比 C/Arrow 向量化慢 50×–200×。

- 条件分支改用 `np.where` / `np.select`（Polars 用 `when/then/otherwise`）；
- 字符串与日期改用 `.str` / `.dt` 向量化方法；组内计算改用 `transform()` 或 `.over()`；
- 无法向量化的纯数值循环才考虑 Numba 或 DuckDB SQL。

</details>

<details>
<summary>5. 为什么 19 位雪花 ID 或订单号在 Pandas `merge` 后有时会末尾变零导致匹配错乱？</summary>

旧版 Pandas 的 `int64` 不支持空值，左连接未命中产生 `NaN` 后，整列会隐式强转成 `float64`。

IEEE 754 双精度只有 53 位有效尾数（约 15–17 位十进制精度），超过 2 的 53 次方就会丢末位精度。解决：ID 统一用 `string[pyarrow]` 或可空 `Int64` / `int64[pyarrow]`。

</details>

<details>
<summary>6. 讲讲一次真实的 `merge` 重复键扇出爆炸排查思路，以及如何事前防御？</summary>

- **事前防御**：每条维表关联显式声明 `validate="many_to_one"`（Polars 为 `validate="m:1"`），并加 `assert len(after) == len(before)` 与 `indicator=True`。
- **事后排查**：对比关联前后行数与核心指标之和，再对右表键跑 `groupby(key).size() > 1`。常见根因是 **SCD 拉链表**（记录历史变更的维表）漏了 `is_current = true`。

</details>

<details>
<summary>7. Polars `LazyFrame` 的 Predicate Pushdown 和 Projection Pushdown 分别是什么？什么操作会阻断下推？</summary>

- **投影下推**：把末尾 `select` 列裁剪推到扫描层，只读磁盘所需列；
- **谓词下推**：把 `filter` 推到扫描层，利用 Row Group `min/max` 跳过无关块。

阻断下推的元凶包括过滤前插入 `map_elements` Python UDF、对过滤列做不可逆计算或提前 `.collect()`。用 `lf.explain(optimized=True)` 一眼可查。

</details>

<details>
<summary>8. 同样是单机分析 30 GB Parquet（本机 16 GB RAM），你会怎么在 Polars 和 DuckDB 之间选择？</summary>

- **优先 DuckDB**：偏 SQL 团队或涉及大基数多表 `JOIN` / 全局 `ORDER BY`，它的 `memory_limit` + `temp_directory` 自动落盘极稳。
- **优先 Polars**：偏 Python 链式表达式清洗、嵌套 `List`/`Struct` 与简单过滤投影，直接 `scan_parquet(...).sink_parquet(...)` 流式落盘。

两者可通过 Arrow 零拷贝混用：DuckDB 重度聚合后直接 `.pl()` 交给 Polars 加工。

</details>

<details>
<summary>9. 做 Hive 分区存储 Parquet 时，如果按 `user_id` 分区会发生什么？最佳实践是什么？</summary>

按高基数列（如 `user_id`）分区会产生数十万个几 KB 小文件，引发“小文件地狱”——元数据打开与 HTTP 请求开销远超扫描本身，且极难压缩。

最佳实践：只按低基数高频过滤键（如 `dt` 或 `year/month` + `region`）分区，单文件 64–512 MB，写前排序并启 ZSTD。

</details>

<details>
<summary>10. 在设计面向业务方的自动化日报管道时，除了代码跑通，你还会加哪三道防线？</summary>

1. **数据质量闸门**：Pandera/DuckDB 校验主键唯一、空值率、枚举值域与行数环比漂移（如 > 30% 即阻断告警）；
2. **幂等与原子写入**：先写 `.tmp` 成功后再 `os.replace`，失败重试不留双倍或半截文件；
3. **安全与脱敏**：密钥走环境变量不入 Git，报告与日志中 PII 强制掩码或仅输出聚合指标。

</details>

#### Lv1｜零基础最小版

做什么：用 Pandas 清洗电商订单日志，去重、校验金额并生成分区级质量摘要。

最低版本：Python 3.11+、Pandas 2.x。建文件：`python -c "from pathlib import Path; Path('order_quality.py').write_text('', encoding='utf-8')"`。

```python
import pandas as pd

raw = pd.DataFrame([
    {"event_id": "E1", "user_id": "U1", "amount_cents": 12900, "event_time": "2026-12-01T10:00:00Z"},
    {"event_id": "E1", "user_id": "U1", "amount_cents": 12900, "event_time": "2026-12-01T10:00:00Z"},
    {"event_id": "E2", "user_id": "U2", "amount_cents": -100, "event_time": "2026-12-01T10:01:00Z"},
    {"event_id": "E3", "user_id": "U3", "amount_cents": 8800, "event_time": "2026-12-01T10:02:00Z"},
])

def clean_orders(frame: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    out = frame.copy()
    # 先复制再修改，避免链式赋值告警并保护原始快照
    before = len(out)
    out["event_time"] = pd.to_datetime(out["event_time"], utc=True)
    duplicate = int(out["event_id"].duplicated().sum())
    out = out.drop_duplicates("event_id", keep="first")
    bad = out["amount_cents"] < 0
    rejected = int(bad.sum())
    # 负数金额隔离而不是改成 0，便于下游核对退款协议
    out = out.loc[~bad].copy()
    out["day"] = out["event_time"].dt.strftime("%Y-%m-%d")
    summary = {"input": before, "duplicate": duplicate, "negative": rejected,
               "output": len(out), "gmv_cents": int(out["amount_cents"].sum())}
    assert summary["input"] == summary["output"] + duplicate + rejected
    return out, summary

clean, report = clean_orders(raw)
print(report)
```

运行：`python order_quality.py`。预期输出：`{'input': 4, 'duplicate': 1, 'negative': 1, 'output': 2, 'gmv_cents': 21700}`。

真实报错：把负金额直接替换成 0 会让退款协议金额消失，且对账不闭合；修法：原样隔离到拒绝表并保留原因码，再输出行数守恒摘要。

#### Lv2｜进阶升级（正规大厂分层）

```text
lakehouse-analytics/
├── ingestion/{landing,staging,dedupe}/
├── transforms/{clean,enrich,aggregate}/
├── formats/{parquet,arrow,iceberg}/
├── engines/{pandas,polars,duckdb}/
├── quality/{schema,reconcile,freshness}/
├── reports/{daily_gmv,cohort,exceptions}/
└── configs/{datasets,partitions,retention}/
```

增量层使用 PyArrow 流式扫描 Parquet 批次，检查空值、重复主键与分区日期范围，避免把整表装入内存。

```python
import tempfile
from pathlib import Path
import pyarrow as pa
import pyarrow.dataset as ds

def scan_quality(path: str) -> dict:
    table = ds.dataset(path, format="parquet")
    rows = bad_amount = 0
    seen = set()
    duplicates = 0
    # 分小批次流式读取，5,000 万行也不会一次性撑爆内存
    for batch in table.to_batches(batch_size=2):
        ids = batch.column("event_id").to_pylist()
        amounts = batch.column("amount_cents").to_pylist()
        # 跨批次维护主键集合，防止重复记录落在不同批次时漏检
        for event_id, amount in zip(ids, amounts):
            rows += 1
            if event_id in seen:
                duplicates += 1
            seen.add(event_id)
            if amount is None or amount < 0:
                bad_amount += 1
    return {"rows": rows, "duplicates": duplicates, "bad_amount": bad_amount}

with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp) / "orders"
    out.mkdir()
    table = pa.table({"event_id": ["E1", "E1", "E2", "E3"],
                      "amount_cents": [12900, 12900, -100, 8800]})
    # 写成 Parquet 分区后走与生产相同的 dataset 扫描路径
    ds.write_dataset(table, out, format="parquet")
    print(scan_quality(str(out)))
```

运行：把 Lv2 片段存为 `scan_quality.py` 后执行 `python scan_quality.py`。预期输出：`{'rows': 4, 'duplicates': 1, 'bad_amount': 1}`。

#### Lv3｜准上线加固清单

- 配置隔离：对象存储密钥和查询令牌用环境变量；删除用户标识或映射到不可逆代理键，临时目录按任务隔离。
- 可观测：每个转换记录输入/输出行数、字节数、分区、耗时和拒绝原因；数据血缘包含代码与 schema 版本。
- 稳定性：按 Parquet 批次流式处理并限制内存，超时/重试有幂等任务键；输出先写临时目录再原子替换。
- 安全：SQL 只读授权与参数化，日志禁止打印原始行；共享报告只展示聚合值，PII 映射表单独加密。
- 质量门禁：主键唯一、金额非负、枚举、空值、新鲜度和行数环比阈值全部通过；失败保留拒绝样本并阻断下游。
- 回滚：分区采用 CoW 新快照而非原地覆盖，发布保留时间旅行点；口径错误可回退，删除请求覆盖历史快照。

验收：① 行数守恒满足输入=输出+重复+拒绝；② 批次扫描不会因单分区损坏而静默输出部分成功。  
简历示例：搭建 5,000 万行 Parquet 本地数据湖，流式质量门禁吞吐提升 3.2 倍，重复订单落入结果的比例降至 0。
## 附录

### 附录 A 引擎速查矩阵与语法对照表（Pandas 2.x / Polars / DuckDB）

| 常见操作 | Pandas 2.x（PyArrow + CoW） | Polars（Expression / Lazy） | DuckDB SQL |
| --- | --- | --- | --- |
| 惰性读 Parquet | `pd.read_parquet(p, columns=..., filters=..., dtype_backend="pyarrow")` | `pl.scan_parquet(p).select(...).filter(...)` | `SELECT ... FROM read_parquet(p) WHERE ...` |
| 筛选行 | `df.loc[df["amt"] > 100]` | `df.filter(pl.col("amt") > 100)` | `WHERE amt > 100` |
| 新增/修改列 | `df.assign(a=lambda x: x["b"]*2)` | `df.with_columns((pl.col("b")*2).alias("a"))` | `SELECT *, b*2 AS a` |
| 条件分支 | `np.select([c1, c2], [v1, v2], default=v3)` | `pl.when(c1).then(v1).when(c2).then(v2).otherwise(v3)` | `CASE WHEN c1 THEN v1 WHEN c2 THEN v2 ELSE v3 END` |
| 分组聚合 | `df.groupby("k", observed=True).agg(s=("v","sum"))` | `df.group_by("k").agg(pl.col("v").sum().alias("s"))` | `SELECT k, SUM(v) AS s GROUP BY k` |
| 组内窗口排名 | `df.groupby("k")["v"].rank(method="first", ascending=False)` | `pl.col("v").rank("ordinal", descending=True).over("k")` | `ROW_NUMBER() OVER (PARTITION BY k ORDER BY v DESC)` |
| 窗口结果直接过滤 | 先赋列再 `df.loc[df["rn"] <= 3]` | 先 `with_columns` 再 `.filter(pl.col("rn") <= 3)` | `QUALIFY ROW_NUMBER() OVER (...) <= 3` |
| 防膨胀维表关联 | `df.merge(dim, on="id", how="left", validate="m:1")` | `df.join(dim, on="id", how="left", validate="m:1")` | `LEFT JOIN dim USING (id)`（前置唯一性检查） |
| 过滤未命中行 | `df.loc[~df["id"].isin(dim["id"])]` | `df.join(dim, on="id", how="anti")` | `ANTI JOIN dim USING (id)` |
| 时序最近邻 | `pd.merge_asof(a, b, on="ts", direction="backward")` | `a.join_asof(b, on="ts", strategy="backward")` | `ASOF LEFT JOIN b ON a.ts >= b.ts` |
| 写分区 Parquet | `df.to_parquet(dir, partition_cols=["dt"], compression="zstd")` | `df.write_parquet(dir, partition_by=["dt"], compression="zstd")` | `COPY t TO 'dir' (FORMAT PARQUET, PARTITION_BY (dt), COMPRESSION ZSTD)` |

### 附录 B 常用数据类型、压缩编码与内存估算速算表

| 数据类型 / 场景 | 每格原始未压缩估算字节 | 推荐列类型 | 推荐压缩 / 编码策略 |
| --- | --- | --- | --- |
| 常规整数计数 / 金额（分） | 4–8 字节 | `Int32` / `Int64`（可空） | RLE / Bit-packing + ZSTD |
| 订单号 / 雪花 ID（≥ 17 位） | 8 字节（禁转浮点） | `Int64` 或 `String` | Delta + ZSTD |
| 浮点金额 / 比率 | 4–8 字节（报表精度要求高用 Decimal） | `Float64` / `Decimal(18, 2)` | Byte-stream split + ZSTD |
| 低基数枚举（< 1,000 种取值） | 1–2 字节（字典编码后） | `Categorical` / Dictionary | Dictionary + RLE |
| 高基数文本（平均长度 L 字节） | Arrow：L + 4.125；Pandas object：56 + L + 8 | `String` / `string[pyarrow]` | ZSTD（压缩比通常 2×–4×） |
| 时间戳（带时区） | 8 字节（UTC 纳秒/微秒） | `Datetime[us, UTC]` | Delta-binary-packed + ZSTD |

#### 单机容量速算口诀（纯 Unicode）

- **CSV 磁盘估算** ≈ 行数 × (数值列数 × 10.5 + 字符串列数 × (均长 + 1.5) + 总列数)
- **Pandas object 内存估算** ≈ 行数 × (数值列数 × 8 + 字符串列数 × (64 + 均长))
- **Arrow / Polars 内存估算** ≈ 行数 × (数值列数 × 8.125 + 字符串列数 × (均长 + 4.125))
- **ZSTD Parquet 体积经验值** ≈ 原始 CSV 体积 × 0.11（高重复）至 0.42（高基数日志），通常中位数在 0.20–0.25 区间。

### 附录 C 12 道综合自测题（含折叠解析）

<details>
<summary>1. 一张 50 列的 CSV 表只取其中 2 列做求和，为什么改用 Parquet 能提速 10 倍以上？</summary>

CSV 是行存文本，必须逐字节扫描全部 50 列并反复做字符串解析；Parquet 是列存二进制，查询优化器执行投影下推后只读取那 2 列的列块，同时跳过文本反序列化。

</details>

<details>
<summary>2. 为什么 Pandas 读入 CSV 时，邮编 `"00120"` 经常变成 `120`？怎么根治？</summary>

Pandas 默认自动推断列类型，把全数字文本猜成整数从而丢弃前导零。根治方式是在 `read_csv` 时显式传 `dtype={"zip_code": "string[pyarrow]"}`（Polars 用 `schema_overrides={"zip_code": pl.String}`）。

</details>

<details>
<summary>3. 在 `pyarrow` Table 转 Pandas DataFrame 时，漏传 `types_mapper=pd.ArrowDtype` 会有什么后果？</summary>

字符串等列会退化成传统的 Python `object` 数组，不仅触发整列内存拷贝，还会让内存开销重新膨胀 3–5 倍。

</details>

<details>
<summary>4. 开启 `pd.options.mode.copy_on_write = True` 后，怎么正确修改满足条件的子集行？</summary>

禁止写 `df[mask]["col"] = val`（会触发 ChainedAssignmentError）；统一改写为 `df.loc[mask, "col"] = val`，或者用 `.assign()` 生成新列。

</details>

<details>
<summary>5. 两个过滤排序后的 Pandas Series 直接相加却冒出一堆 `NaN`，最常见原因是什么？</summary>

Pandas 默认按 **Index 标签** 对齐相加，而非按行位置对齐。先 `reset_index(drop=True)` 或使用 `.to_numpy()`，或者干脆改用没有隐藏 Index 的 Polars。

</details>

<details>
<summary>6. Polars 的 `.over()` 相比 `group_by().join()` 有什么优势？</summary>

代码更短、不需要二次显式关联、天然保持原表行数与顺序，且绝不会因为关联键不唯一而意外产生重复键膨胀。

</details>

<details>
<summary>7. 为什么 `pl.scan_parquet().with_columns(map_elements(...)).filter(...)` 会变慢很多？</summary>

自定义 Python UDF `map_elements` 是不透明黑盒，既要抢 Python GIL 逐行回调，又可能阻断谓词下推与流式执行。应优先改用原生 Polars 表达式或向量化字符串/数学函数。

</details>

<details>
<summary>8. 在 DuckDB 中，`QUALIFY ROW_NUMBER() OVER (...) = 1` 的作用是什么？</summary>

直接在窗口函数计算后过滤出每个分组排名第 1 的行，无需再包一层 CTE 或子查询，是去重取最新记录的利器。

</details>

<details>
<summary>9. 为什么在 Docker 容器里跑 DuckDB 处理大表，有时会莫名被 Exit 137 杀掉？</summary>

容器限额（如 4 GB）小于宿主机物理内存（如 64 GB），旧版本/默认配置若未正确感知限额或同时占用了 Python 内存，就会触发容器 OOM Killer。解决：显式 `SET memory_limit = '2.8GB';` 并配置 `temp_directory`。

</details>

<details>
<summary>10. 用 `union_by_name=true` 读取一整个目录的历史 Parquet 文件解决什么问题？</summary>

当上个月的文件有 15 列、这个月业务新增了 2 个字段变成 17 列时，普通按位置合并会报错或错列；`union_by_name=true` 按列名自动对齐并把缺失历史列填 `NULL`。

</details>

<details>
<summary>11. 为什么在量化或归因场景用 `join_asof` 必须小心选择 `strategy` 参数？</summary>

如果误选 `"nearest"` 或 `"forward"`，会把成交时刻**之后**才出现的报价或标签匹配给当前事件，造成严重的未来函数（Look-ahead Bias）数据泄露；必须锁定 `"backward"`。

</details>

<details>
<summary>12. 把 2,000 万行数据画趋势图时，正确架构应该怎么做？</summary>

先用 DuckDB / Polars 在后端按时间桶或分箱完成聚合（压成几百到几千行），再把小结果集交给 Plotly / Altair 渲染交互图，切忌直接把千万行明细塞进前端浏览器。

</details>

## 工程要点与常用工具

1. **拿到陌生大文件三秒体检术**：别急着 `pd.read_csv()` 硬扛。先用终端跑一句 `duckdb -c "SUMMARIZE SELECT * FROM 'file.parquet';"`，一秒摸清总行数、每列类型、空值率、基数与异常极值。
2. **CSV 一次性入湖铁律**：只要某个 CSV 会被读取超过 2 次，立刻用 DuckDB 一行转成按时间排序的 ZSTD Parquet，后面所有探索、复盘和报表全部提速 10 倍以上。
3. **写盘永远用“原子替换”**：定时产出 `mart.parquet` 或 `report.xlsx` 时，先写到 `mart.parquet.tmp`，校验行数 > 0 且 Schema 合格后，再 `os.replace("mart.parquet.tmp", "mart.parquet")`——杜绝脚本中途被杀留下半截损坏文件污染下游。
4. **给 `groupby` 和 `merge` 装“安全带”**：Pandas `groupby` 加 `observed=True`，维表 `merge` 加 `validate="many_to_one"`；DuckDB 关联前跑一句 `SELECT COUNT(*), COUNT(DISTINCT k) FROM dim`。
5. **警惕 `preserve_insertion_order` 偷吃内存**：在 DuckDB 做不需要保持原文件行序的大表聚合或 `COPY` 转码时，加上 `SET preserve_insertion_order = false;`，内存峰值经常直降 30%–50%。
6. **把 `uv.lock` 提交 Git，把 `data/` 挡在门外**：永远在项目启动第一分钟写好 `.gitignore`，并在 README 里留下“一条 `uv run python src/make_sample_data.py` 即可跑通全链路”的脱敏合成数据入口。

### 常见故障复盘

<details>
<summary>案例 1：月度营收突然“暴涨 18%”，全员开会找增长原因，结果是维表拉链表漏了过滤</summary>

**现场还原**：某电商分析脚本把订单明细表（1,200 万行）左关联商品价格维表，脚本没加 `validate="many_to_one"` 也没有比对关联前后行数。上周数仓上线了商品改价历史记录，维表里 15% 的 SKU 出现了 2 条以上记录，导致订单金额被无声重复计入。

**根因与修复**：给所有维表 `merge/join` 强制加 `validate="many_to_one"`，并在 DuckDB / Polars 质量闸门增加 `assert after_rows == before_rows`。

对 SCD 拉链表显式限定 `WHERE is_current = true` 或用 `QUALIFY ROW_NUMBER() ... = 1` 去重后再关联。

</details>

<details>
<summary>案例 2：按 `user_id` 做 Hive 分区写出一百万个小文件，磁盘没满 inode 先爆了</summary>

**现场还原**：同事觉得“以后按用户查订单方便”，用 `partition_by=["user_id"]` 导出了一批 20 GB 的历史订单 Parquet。半小时后不仅写入卡死，连 `ls` 与目录清理都非常缓慢，服务器报 `No space left on device`（实则是 inode 耗尽）。

- **根因与修复**：Hive 分区只适用于低基数、高频过滤列（如 `dt` 或 `year_month` + `region`），绝对禁止对高基数 ID 分区；单文件目标大小控制在 64 MB–512 MB。 对已产生的小文件碎片，用 DuckDB 批量 `read_parquet` 读取后再按 `dt` 重写压缩（Compaction）。

</details>

<details>
<summary>案例 3：把未脱敏客户 CSV 直接塞进 Notebook 并误推到团队 Git 仓库</summary>

**现场还原**：一位分析新人为排查某批退款异常，把含明文手机号和收货地址的 `refund_debug.csv` 导出到项目根目录，并在 Jupyter 里打印了前 20 行输出，随后执行 `git add .` 推到了协作仓库，引发数据合规事故。

**根因与修复**：
1. 第一天就在 `.gitignore` 拦截 `*.csv` / `*.parquet` / `*.xlsx` / `data/`，提交前用 `pre-commit` 钩子拦大文件与敏感字段；
2. Notebook 里对 PII 强制掩码或加盐哈希，提交前用 `nbstripout` 清空输出或迁至 Marimo / `.py`。

</details>

<details>
<summary>案例 4：跨国订单日结少算了凌晨 0–8 点的成交，只因混用了 UTC 与东八区 naive 时间</summary>

**现场还原**：APP 后端日志按 UTC 写入 Parquet，旧报表脚本直接用 `.dt.date` 截取自然日，而业务方以为看到的是北京时间（UTC+8）。结果每天北京时间 00:00–07:59 的订单全部被错划到前一天，与财务银行对账天天差出一截。

**根因与修复**：所有时间戳字段入湖时强制带明确时区（`UTC`），输出业务自然日指标时显式 `.dt.tz_convert("Asia/Shanghai").dt.date`。

DuckDB 写法为 `ts AT TIME ZONE 'UTC' AT TIME ZONE 'Asia/Shanghai'`，并在字段名体现口径（如 `paid_at_utc` vs `biz_date_bj`）。

</details>


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`CSV`** | Comma-Separated Values | 逗号分隔纯文本表格，Excel 和代码都能直接读写 |
| **`OOM`** | Out Of Memory | 内存溢出：程序吃光内存被系统强杀 |
| **`RAM`** | Random Access Memory | 运行内存（内存条）：程序干活时的临时桌面，断电数据清空 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`S3`** | Simple Storage Service | 对象存储协议标准，用来存图片、视频和备份 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`OLAP`** | Online Analytical Processing | 分析型查询：扫海量历史数据做汇总报表 |
| **`ETL`** | Extract, Transform, Load | 数据搬运三步：抽取 → 清洗加工 → 装入数仓 |
| **`CLI`** | Command Line Interface | 命令行界面：在黑框/终端里敲指令操作电脑或工具 |
| **`SKU`** | Stock Keeping Unit | 最小库存单位（如“红色 L 码”算一个 SKU） |
| **`GMV`** | Gross Merchandise Volume | 成交总额流水，不等于真正到手的净利润 |
| **`OLTP`** | Online Transaction Processing | 交易型数据库：扛下单/扣款等高频小事务 |
| **`NVMe`** | Non-Volatile Memory Express | 固态硬盘高速通信协议，比老式 SATA 快数倍 |
| **`JVM`** | Java Virtual Machine | Java 虚拟机：把字节码翻译给不同系统运行 |


### 精通级毕业验收项目与交付标准（Python 现代数据分析栈精通：Pandas 2.x、Polars、DuckDB、Arrow 与 Parquet 大文件实战（32 课 + 3 附录））

- **综合实战任务**：围绕一组真实/脱敏样本数据完成清洗、指标建模、可视化看板或实验检验报告。核心检验术语：`CSV`、`OOM`、`RAM`、`JSON`。
- **安全与边界红线**：严守用户隐私脱敏与数据最小可见原则。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 口径唯一明确、可一键重跑复现，并写清结论的适用边界与反例 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 直接拿均值下结论，忽略辛普森悖论、幸存者偏差与脏数据 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |

## 专题精修：Python 数据分析的关键判据与可复现验收

### 现行基线

- Pandas 2.x 与 Python 3.11+ 组合处理单机表格，Polars/DuckDB 用于需要更高吞吐或 SQL 的本地分析；PySpark 3.x/4.x 生产主线使用 SparkSession 与 DataFrame/Spark SQL，RDD 作为底层基础与教学视角。Notebook 结果必须能固化为可重复脚本和依赖锁。

### 版本与高风险纠偏

- Pandas 去重用 drop_duplicates，不是 drop_duplicated；日期标准化首选 pd.to_datetime(errors="coerce") 后显式检查缺失。
- plt.plot 绘制折线，plt.hist 才绘制直方图；多子图用 fig, axes 管理并调用 tight_layout。
- Matplotlib 设置中文字体后同时设置 axes.unicode_minus=False，避免负号显示方框。
- JSON 对象用 {}、数组用 []；已为字符串的数据不再重复 json.dumps；pyecharts 区间配置键是 label，不是拼写错误键。
- 不要以 map 作为变量名覆盖内置函数；pyecharts 离线部署要配置本地 ECharts 资源并核验版本。
- RDD 的 reduce/take/count 已是 Action，返回值不能再 .collect()；parallelize 的参数为 numSlices。现代 Spark 优先 DataFrame/Spark SQL。

### 易混概念对照

| 易混概念 A | 易混概念 B | 核心区别 | 实战取舍 |
| :--- | :--- | :--- | :--- |
| Pandas | Polars | Pandas 生态广并支持大量交互接口 | Polars 提供列式表达式与查询优化，应按数据规模和团队依赖选择。 |
| drop_duplicates | 错误拼写 drop_duplicated | 只有 drop_duplicates 是 Pandas 方法 | 应指定 subset 与 keep 并核对重复行数量。 |
| plt.plot | plt.hist | plot 展示有序点之间的趋势 | hist 对连续数值分箱统计频数，坐标轴语义不同。 |
| DataFrame | RDD | DataFrame 带 schema 并经 Catalyst 优化 | RDD 是更底层对象与函数 API，新生产作业优先 DataFrame。 |
| Action | Transformation | 转换构造惰性计划，Action 才触发计算 | Action 已返回结果时不能继续调用 collect。 |

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| DataFrame | Two-dimensional Labeled Data Structure | 带行列标签的二维数据表 |
| Series | Labeled One-dimensional Array | 带索引的一维数据列 |
| PySpark | Python API for Apache Spark | 通过 Python 驱动 Spark 分布式计算的接口 |
| RDD | Resilient Distributed Dataset | Spark 的底层容错分布式数据集抽象 |
| DAG | Directed Acyclic Graph | Catalyst/Spark 将计算计划组织成有向无环图 |
| ETL | Extract Transform Load | 抽取、转换、加载的数据处理流程 |

### 最小验证命令

```bash
python -m pip install pandas matplotlib pyecharts pyspark
# 预期：依赖安装完成，pip check 无冲突
jupyter lab
# 预期：浏览器本地启用 Notebook，服务端口按终端输出
python analytics.py --input data/orders.csv --output dist/report.json
# 预期：清洗与指标脚本退出码 0 并产生报告
python -m unittest -q
# 预期：清洗规则、日期转换和聚合结果测试通过
```

### 操作顺序与通过证据

1. **隔离数据与依赖**：创建项目环境，固定输入文件哈希与随机种子，安装 Pandas、Matplotlib 与可选 Spark。 通过证据：`pip check` 通过，输入版本与输出目录可追溯。
2. **复核清洗规则**：构造含重复订单、非法日期与缺失值的样本，运行去重与 pd.to_datetime。 通过证据：重复数与非法日期数能解释，异常值不被静默改成伪造日期。
3. **复核图表与页面**：对同一样本分别输出直方图和折线图，再生成 pyecharts HTML 并断网打开。 通过证据：图表类型与问题匹配，中文和负号正常，标签键正确，离线资源可见。
4. **验证 Spark 计算**：用小数据运行 SparkSession DataFrame 聚合，再对照纯 Python 结果。 通过证据：numSlices 与分区符合设置，Action 只调用一次，结果与本地基线一致。

### 工具链选择

| 工具链 | 验证动作 | 通过证据 |
| :--- | :--- | :--- |
| JupyterLab | 逐单元运行并 Restart & Run All | 从空内核重跑结果一致 |
| Pandas + Matplotlib | `python analytics.py --input ...` | 清洗后指标与非交互图片生成 |
| pyecharts | 断网打开生成 HTML | 本地资源加载，label 配置生效 |
| Spark local / 集群 | `spark-submit` 或本地 Python 脚本 | 任务成功，DataFrame 结果与本机样本一致 |

### 结构、内存与执行链图解

#### Notebook 到可复现脚本

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Notebook 到可复现脚本                                                          │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Notebook 探索假设与图表                                                 │
│                                       ▼                                        │
│ [处理] 抽取清洗函数到模块                                                      │
│                                       ▼                                        │
│ [处理] 参数化输入输出与随机种子                                                │
│                                       ▼                                        │
│ [输出] 脚本测试后生成固定产物                                                  │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Pandas 清洗流水线

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Pandas 清洗流水线                                                              │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 读取 CSV 并固定 dtype                                                   │
│                                       ▼                                        │
│ [处理] 去重与字段校验                                                          │
│                                       ▼                                        │
│ [处理] pd.to_datetime(errors=coerce)                                           │
│                                       ▼                                        │
│ [输出] 处理缺失/异常值并保存质量表                                             │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 分组聚合到指标

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 分组聚合到指标                                                                 │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 明确维度、度量与去重粒                                                  │
│                                       ▼                                        │
│ [处理] groupby/agg 计算指标                                                    │
│                                       ▼                                        │
│ [处理] 交叉表回查异常分组                                                      │
│                                       ▼                                        │
│ [输出] 导出 JSON/CSV 并版本化                                                  │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Matplotlib 图表选择

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Matplotlib 图表选择                                                            │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 先确认问题与变量类型                                                    │
│                                       ▼                                        │
│ [处理] 趋势用 plot，分布用 hist                                                │
│                                       ▼                                        │
│ [处理] 设置标题、单位、图例与负号                                              │
│                                       ▼                                        │
│ [输出] 保存 PNG/SVG 并检查标签                                                 │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### pyecharts 数据到页面

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ pyecharts 数据到页面                                                           │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Python 数据转换为合法 JSON 结构                                         │
│                                       ▼                                        │
│ [处理] 配置 option 与 label 区间                                               │
│                                       ▼                                        │
│ [处理] 选择本地资源或官方支持方式                                              │
│                                       ▼                                        │
│ [输出] 输出 HTML 并离线打开验收                                                │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### SparkSession 与 DataFrame

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ SparkSession 与 DataFrame                                                      │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 创建 SparkSession                                                       │
│                                       ▼                                        │
│ [处理] 读取数据形成 DataFrame                                                  │
│                                       ▼                                        │
│ [处理] Catalyst 优化执行计划                                                   │
│                                       ▼                                        │
│ [输出] Action 触发计算并收集受限结果                                           │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### RDD 与分区

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ RDD 与分区                                                                     │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] parallelize 或文本输入形成 RDD                                          │
│                                       ▼                                        │
│ [处理] map/flatMap/filter 定义转换                                             │
│                                       ▼                                        │
│ [处理] reduceByKey 按 key 汇聚                                                 │
│                                       ▼                                        │
│ [输出] numSlices 控制分区并观察任务                                            │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 本地到分布式取舍

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 本地到分布式取舍                                                               │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 单机数据规模与延迟预算                                                  │
│                                       ▼                                        │
│ [处理] Pandas/Polars/DuckDB 对照                                               │
│                                       ▼                                        │
│ [处理] 需要跨节点时选择 Spark                                                  │
│                                       ▼                                        │
│ [输出] 测量 shuffle、内存与输出正确性                                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

### 可运行案例：Pandas 清洗与 Spark DataFrame 对照

```python
import pandas as pd

raw = pd.DataFrame({
    "order_id": ["A1", "A1", "A2"],
    "order_date": ["2026-01-02", "2026-01-02", "bad-date"],
    "amount": [10.0, 10.0, 5.0],
})
clean = raw.drop_duplicates(subset=["order_id"]).copy()
clean["order_date"] = pd.to_datetime(clean["order_date"], errors="coerce")
summary = clean.groupby("order_date", dropna=False)["amount"].sum()
print(clean.to_dict("records"))
print(summary.to_dict())
```

**预期结果**：重复 A1 只保留一行；bad-date 转为 NaT 并进入缺失检查；聚合按日期汇总金额。上线前需把解析失败行写入质量表并决定拒绝或修正规则。

### 真实报错与修复

- **AttributeError: 'DataFrame' object has no attribute 'drop_duplicated'**：改为 drop_duplicates(subset=...)，并回归重复计数。
- **KeyError: 'date'**：检查原始列名、去空白与 schema；使用映射而非盲改列名，缺失列显式报错。
- **TypeError: reduce() takes 2 positional arguments**：检查 Spark Action 返回值；reduce 已是 Action，不再链式 collect。
- **AnalyticsError: local ECharts asset missing**：核对离线资产路径与许可证，不依赖远程 CDN；页面加载失败时查看浏览器控制台与 Network。

### 老工程师的边界提醒

- 先定义事实粒度和去重主键，再计算比率；避免把不同粒度的表直接连接造成指标膨胀。
- Notebook 是实验记录，不是部署单元；生产任务入口应是可测试脚本或调度作业。
- 图表必须有单位、样本数量与时间范围；截断坐标轴和不标口径会误导结论。
- Spark 调试先在小样本本地模式验证 schema 与聚合，再观察 shuffle、分区倾斜和失败任务日志。

> [!WARNING]
> **安全与合规边界**：分析数据必须合法授权并最小化身份字段；上传云端或 Notebook 分享前脱敏。数据结论注明样本、口径与不确定性，不用于医疗、金融等高风险决策的自动裁决；外部图表资源遵守许可证并固定版本。
