# 计量经济学、实证研究设计与产业/公共政策评估实战（32 课 + 3 附录）


> **研究诚信与政策中立边界**：实证计量是检验假说的证据工具，而非为预设结论“跑出星号”的修饰术。本课程恪守三大研究伦理底线：（1）**杜绝规格搜索（Specification Search）与 P-hacking**：严禁悄悄更换控制变量、样本区间、缩尾阈值或工具变量只汇报显著结果，必须如实报告基准回归与稳健性全貌；（2）**可复现与局限透明**：所有实证报告均应保留数据清洗日志、变量字典与复现脚本，坦诚披露外推范围、未观测混杂风险与标准误假设边界；（3）**政策中立与零投资建议声明**：课程案例（最低工资、碳税、高铁开通、产业补贴、宏观序列等）仅用于方法教学与政策评估框架训练，不构成任何证券、汇率、商品或房地产的投资与交易建议。

---

## 阶段一：回归直觉、数据结构与 OLS 经典假设（第 1–6 课）

### 第 1 课 `【零基础必修】` 课程全景与计量实证研究工作台
#### 核心内容

**一句话：课程全景与计量实证研究工作台。**

- 在经济学和公共政策研究里，我们几乎不可能像物理学家那样把国家经济放进实验室，也不总是能像互联网平台那样随机把一半城市切成 A 组、一半切成 B 组。 面对真实的统计年鉴、企业财务报表、劳动力调查和宏观月度指标，**我们手上的数据绝大多数都是“已经发生的历史观测值”**。
- 计量经济学的使命，就是在没有完美随机化的世界里，用透明的统计假定和严谨的数学工具，把混杂在一起的相关性拆解为可量化、可检验、可证伪的因果参数或预测关系。

整套课程分为五个递进阶段，形成一条完整的实证研究生产线：

| 阶段 | 课程范围 | 核心问题 | 关键方法与工具 | 典型应用 |
| --- | --- | --- | --- | --- |
| 阶段一 | 第 1–6 课 | 回归线在拟合什么？系数什么时候可信？ | 数据结构、OLS、弹性对数变换、BLUE | 明瑟工资方程、需求弹性估算 |
| 阶段二 | 第 7–13 课 | 回归表的星号会不会是假象？ | FWL 偏出定理、VIF、HC3、Cluster SE、RESET | 横截面调研、公司金融面板诊断 |
| 阶段三 | 第 14–20 课 | 遗漏变量与反向因果怎么破？ | OVB、IV/2SLS、FE/RE/TWFE、交错 DID、Logit/Heckman | 最低工资、产业补贴、教育回报 |
| 阶段四 | 第 21–26 课 | 宏观与金融序列如何防伪回归与预测？ | ADF、ARIMA、VAR/IRF、协整 ECM、GARCH、滚动 CV | 通胀预测、利率传导、汇率波动 |
#### 核查与边界

| 阶段五 | 第 27–32 课 | 如何把论文变成站得住脚的政策建议？ | 结构 vs 简约式、CBA、Oster 边界、复现工作流 | 碳税评估、高铁评估、审稿与面试 |

为了让你从第一课开始就把“公式”和“图形直觉”焊在一起，下面内置了纯前端计量互动实验室，涵盖 OLS 回归即时计算与异方差/异常值报警、遗漏变量偏倚与识别向导、以及 12 项实证论文审稿体检清单。

<!-- WIDGET:econometrics_lab -->

**互动实验室 3 分钟上手路径**：
1. 打开 **「1. OLS 回归 · 残差与 t 值计算」**，依次切换「干净线性」「异方差喇叭口」「高杠杆异常值」三组预设样本，重点对比经典 `SE` 与 `HC1 稳健 SE` 的差异，以及单个极端点如何显著拉偏斜率估计。
2. 打开 **「2. 内生性偏倚与识别策略向导」**，把 `γ` 设为正向、`δ` 设为正向，体会为什么遗漏“先天能力”会系统性高估教育回报率；再切换右侧“多期面板 + 交错试点”，查看现代计量推荐的 `csdid` 写法。
3. 打开 **「3. 实证论文 12 项审稿体检」**，先点击「载入：缺聚类与安慰剂（7/12）」，看看为何只漏掉关键门槛项就足以让一篇论文退回大修。

> **学习建议**：第 1–13 课是地基，请务必亲手运行每课给出的 Python（`statsmodels` / `linearmodels`）代码并对照等价 Stata 命令理解输出表每一列的含义；进入第 14–26 课后，学会把精力从“怎么调参提高 R²”转移到“我的识别假设到底站不站得住脚”。

---
### 第 2 课 `【零基础必修】` 计量经济学到底在做什么：观察数据、经济理论与识别策略

很多初学者把计量经济学误解成“拿 Excel 或 Python 给一堆指标拉条直线”。事实上，计量经济学是**经济理论、数理统计与现实制度背景的三方交叉**：

1. **经济理论负责提出可检验的机制（Model）**：例如消费函数 `C = β₀ + β₁Y` 来自凯恩斯边际消费倾向理论，明瑟方程 `ln(Wage) = β₀ + β₁Edu + β₂Exp + β₃Exp² + u` 来自人力资本理论。理论告诉你应该关心哪个核心参数（如教育回报率 `β₁`），以及符号大致该是正是负。
2. **观察数据提供现实变异（Data）**：经济数据不是受控实验产生的，而是企业决策、居民选择和政府博弈共同留下的足迹。你看到的“高学历者工资高”，同时包含了教育训练本身的作用，也混杂了家庭背景、聪明程度、城市机遇等不可观测因素。
3. **识别策略（Identification）负责把“相关性”翻译成“结构参数”**：计量经济学家常说一句名言——**“先有识别，再有估计”（Identification comes before estimation）**。如果参数在总体层面都无法被唯一识别，就算把样本量扩大到一亿条、用最复杂的神经网络，也只会用极高的精度算出一个错误的数字。

把“预测导向的机器学习”与“识别导向的计量经济学”放在一张表里对比，你会立刻看清两者的边界：

| 维度 | 机器学习预测 | 计量经济学实证识别 |
| --- | --- | --- |
| 核心目标 | 最小化样本外预测误差 `Ŷ` | 无偏、一致地估计结构参数 `β̂` |
| 评价指标 | RMSE、AUC、样本外 R² | 识别假设可信度、稳健 SE、安慰剂检验 |
| 对共线性的态度 | 正则化（Ridge/Lasso）压缩即可 | 关心核心解释变量的精确方差与机制解释 |
| 对残差的要求 | 预测误差小就行 | 误差项 `u` 必须与 `X` 满足外生性条件 |
| 典型政策误用 | 用“高相关特征”直接推导出干预建议 | 未做稳健性验证就宣布“因果效应确定” |

**实证研究的标准五步闭环**：
- 第一步：**明确研究问题与因果对象**（如“某省最低工资上调 10%，对餐饮业就业人数的影响是多少？”）。
- 第二步：**构建理论模型与误差项清单**（列出哪些未观测因素可能同时影响最低工资上调和餐饮就业，比如地方财政景气度）。
- 第三步：**数据采集与描述统计**（核查极端值、单位换算、缺失机制与处理组/对照组基期差异）。
- 第四步：**参数估计与标准误推断**（选择 OLS / FE / IV / DID / RDD，并匹配正确的稳健或聚类标准误）。
- 第五步：**诊断检验与经济意义解读**（不仅汇报 `P < 0.05`，更要说清“上涨 10% 对应就业变化约 -0.8% 还是 -12%”，以及对政策成本收益意味着什么）。

当你开始读一篇实证论文时，先别急着翻回归表格里的三颗星，先问自己三个问题：**作者用了什么变异来识别因果？为什么这种变异对误差项是近似外生的？如果假设稍微松动一点，结论会反转吗？** 这三个问题，就是贯穿全书的计量思维主线。

---

### 第 3 课 `【零基础必修】` 三大经济数据结构：截面、时间序列与面板数据
#### 核心内容

**一句话：选择错误的数据结构视角，往往会导致模型设定和标准误从根源上报错。**

选择错误的数据结构视角，往往会导致模型设定和标准误从根源上报错。计量经济学围绕三大基础数据结构展开，它们各自的独立性假设、变异来源和常见陷阱截然不同：

| 数据结构 | 索引符号 | 典型示例 | 核心变异来源 | 头号统计陷阱 |
| --- | --- | --- | --- | --- |
| 横截面数据（Cross-Sectional） | `i = 1,…,N` | 2024 年全国 10,000 名居民收入与学历问卷 | 不同个体之间的横向差异 | 异方差、遗漏个体能力/禀赋 |
| 时间序列数据（Time-Series） | `t = 1,…,T` | 1995–2025 年月度 CPI（居民消费价格指数）、M2、工业增加值 | 同一经济体随时间的纵向演进 | 非平稳单位根、伪回归、自相关 |
| 面板数据（Panel / Longitudinal） | `(i, t)` | 300 个地级市 2010–2024 年 GDP 与环保投资 | 既有横向个体差异，又有纵向时间演进 | 序列相关、未聚类 SE、交错政策负权重 |

此外，在微观政策评估中还会遇到**混合截面（Pooled Cross-Sections）**：例如每年都随机抽 5,000 户家庭做消费调查，但今年抽到的不是去年同一批家庭。它比单期截面多了一层时间维度，可用于基础 DID，但不能对个体做差分或加个体固定效应 `αᵢ`。

下面用 Python 分别构造并检查这三类数据的索引规范，同时对比等价 Stata 声明命令：

```python
import numpy as np
import pandas as pd

# 1. 横截面：主键为个体 id
cs = pd.DataFrame({"id": [101, 102, 103], "edu": [12, 16, 9], "wage": [6800, 13200, 4900]})

# 2. 时间序列：主键为时间索引 period，务必按时间排序且检查频率缺口
ts = pd.DataFrame({
    "month": pd.date_range("2024-01-01", periods=4, freq="MS"),
    "cpi_yoy": [0.2, 0.7, 0.1, 0.3],
    "pmi": [49.2, 49.1, 50.8, 50.4],
}).sort_values("month").set_index("month")

# 3. 面板数据：双重索引 (entity, time)，检查是否平衡面板
panel = pd.DataFrame({
    "city": ["A", "A", "B", "B", "C"],
    "year": [2021, 2022, 2021, 2022, 2022],
    "gdp_pc": [8.1, 8.6, 5.4, 5.9, 6.2],
}).set_index(["city", "year"])

counts = panel.groupby(level=0).size()
is_balanced = counts.nunique() == 1
print("是否平衡面板:", is_balanced, " | 各城市期数:", counts.to_dict())
```

等价 Stata 数据声明习惯：
```stata
* 时间序列声明（若存在跳期会在 tsset 后暴露）
tsset month_id, monthly
* 面板声明（会检查 (city_id, year) 是否重复并汇报 strongly balanced / unbalanced）
xtset city_id year
```

- **实务注意：非平衡面板与幸存者偏差**。 上面示例中城市 `C` 缺少 2021 年数据，这就是典型的**非平衡面板（Unbalanced Panel）**。 在企业面板里，非平衡往往不是随机的——经营失败的企业退市消失了（幸存者偏差），或者高增长新创企业后期才进入样本。
#### 核查与边界

- 做回归前必须统计各年样本量变动，判断缺口是否与被解释变量相关（即是否存在选择性流失 Attrition）。 而在时间序列里，一旦忘了按时间严格排序，滞后算子 `lag(1)` 会直接把未来期的值塞进当期，造成灾难性的前瞻泄漏。

---
### 第 4 课 `【零基础必修】` 一元线性回归与 OLS 最小二乘几何直觉：`β₀`、`β₁`、SST = SSE + SSR 与 `R²`
#### 核心内容

**一句话：β₀、β₁、SST = SSE + SSR 与 R²。**

一元线性回归写成总体模型：

`Yᵢ = β₀ + β₁Xᵢ + uᵢ`

- 其中 `β₀ + β₁Xᵢ` 是模型捕捉到的系统性部分，`uᵢ` 是未被观测的扰动项（Error Term，包含所有除 `X` 外影响 `Y` 的因素）。
- 根据样本数据 `(Xᵢ, Yᵢ)`（`i = 1,…,n`），普通最小二乘法（OLS, Ordinary Least Squares）通过**最小化残差平方和（SSR）**来确定拟合直线 `Ŷᵢ = β̂₀ + β̂₁Xᵢ`：

`min Σ (Yᵢ − β̂₀ − β̂₁Xᵢ)²`

对 `β̂₀` 和 `β̂₁` 求偏导并令其为 0，得到两个极简的正规方程（也是 OLS 的两条几何铁律）：
1. `Σ eᵢ = 0`：所有残差之和（均值）恒等于 0，因此拟合直线必定穿过样本重心 `(x̄, ȳ)`。
2. `Σ Xᵢ eᵢ = 0`：解释变量 `X` 与拟合残差 `e` 在样本中正交（协方差为 0），模型把能用线性 `X` 解释的变异全部“榨干”了。

由此解出闭式估计公式：

- 斜率：`β̂₁ = Cov(X, Y) / Var(X) = Σ(Xᵢ − x̄)(Yᵢ − ȳ) / Σ(Xᵢ − x̄)²`
- 截距：`β̂₀ = ȳ − β̂₁ x̄`

**总变异的三方分解（ANOVA 恒等式）**：

`SST = SSE + SSR`

- `SST = Σ(Yᵢ − ȳ)²`：总平方和（Total Sum of Squares），衡量 `Y` 本身围绕均值的总波动。
- `SSE = Σ(Ŷᵢ − ȳ)²`：解释平方和（Explained Sum of Squares），衡量拟合直线捕捉到的波动。
- `SSR = Σ(Yᵢ − Ŷᵢ)² = Σ eᵢ²`：残差平方和（Residual Sum of Squares），衡量直线没解释掉的噪声。

决定系数定义为 **`R² = SSE / SST = 1 − SSR / SST`**，取值介于 0 和 1 之间，表示“`X` 的线性变动解释了 `Y` 总方差的百分之多少”。

下面用 Python 手写 OLS 分解，并与 `statsmodels` 官方输出交叉核对：

```python
import numpy as np
import statsmodels.api as sm

# 示例：10 个城市研发投入强度(%) x 与新产品产值占比(%) y
x = np.array([1.2, 1.5, 1.9, 2.2, 2.6, 2.8, 3.1, 3.5, 3.9, 4.3])
y = np.array([11.0, 12.6, 13.8, 15.1, 16.0, 17.5, 18.2, 19.8, 21.1, 22.9])

mx, my = x.mean(), y.mean()
b1 = np.sum((x - mx) * (y - my)) / np.sum((x - mx) ** 2)
b0 = my - b1 * mx
yhat = b0 + b1 * x
e = y - yhat
sst = np.sum((y - my) ** 2)
sse = np.sum((yhat - my) ** 2)
ssr = np.sum(e ** 2)
r2 = 1 - ssr / sst

print(f"b0={b0:.4f}, b1={b1:.4f}, SST={sst:.3f}, SSE={sse:.3f}, SSR={ssr:.3f}, R2={r2:.4f}")
print("残差和 Σe =", round(e.sum(), 10), " | 正交性 Σxe =", round(np.sum(x * e), 10))

# 与 statsmodels 对比（默认经典 SE，下一阶段会默认切换为 HC1/HC3）
res = sm.OLS(y, sm.add_constant(x)).fit()
print(res.params.round(4), "R2 =", round(res.rsquared, 4))
```

等价 Stata 命令：`reg y x`（默认同时打印 `SS` 分解表的 `Model = SSE`、`Residual = SSR`、`Total = SST` 与 `R-squared`）。

- **关于 `R²` 的一大执念破除**：在微观计量经济学中（如个人工资、企业创新、居民幸福感问卷），`R² = 0.15` 到 `0.30` 再正常不过！ 因为决定个体收入的偶然因素和不可观测天赋成千上万。
#### 核查与边界

- 相反，如果有人在截面个体回归里跑出 `R² = 0.96`，第一反应不是鼓掌，而是立刻怀疑**是否把因变量的变形体或未来信息塞进了右侧（机械恒等式或泄漏）**，或者是不是时间序列伪回归。 高 `R²` 既不是因果识别的必要条件，也不是充分条件。

---
### 第 5 课 `【核心必学】` 对数变换与经济弹性：Level-Level、Log-Level、Level-Log 与 Log-Log 四象限
#### 核心内容

**一句话：对数变换与经济弹性。**

- 经济变量（工资、GDP、房价、销售额、碳排放量）绝大多数呈**强右偏分布**，且政策问题天然喜欢用“百分比变动”对话（例如“学费涨 1%，入学率降多少？”“多读一年书，工资涨百分之几？”）。 此时自然对数 `ln(·)` 就是计量经济学里最强大的函数变换之一：既能压缩极端右尾、缓解异方差，又能直接赋予斜率清晰的**经济弹性**含义。

务必把下表“对数四象限”烂熟于心：

| 模型形式 | 回归方程 | `β₁` 的精确经济解释 | 常见应用场景 |
| --- | --- | --- | --- |
| **Level-Level**（水平-水平） | `Y = β₀ + β₁X + u` | `X` 增加 **1 单位**，`Y` 变动 `β₁` **单位** | 温度对用电量、工龄对绝对加薪额 |
| **Log-Level**（半弹性） | `ln(Y) = β₀ + β₁X + u` | `X` 增加 **1 单位**，`Y` 约变动 `(100 × β₁)%` | 明瑟方程：多读 1 年书工资约涨 `100·β₁%` |
| **Level-Log**（水平-对数） | `Y = β₀ + β₁ ln(X) + u` | `X` 增加 **1%**，`Y` 约变动 `(β₁ / 100)` **单位** | 城市人口规模对平均通勤分钟数 |
| **Log-Log**（双对数弹性） | `ln(Y) = β₀ + β₁ ln(X) + u` | `X` 增加 **1%**，`Y` 约变动 `β₁%` | **价格弹性、GDP 增长弹性、Cobb-Douglas** |

**两个极易踩中的精确度陷阱**：
1. **大系数近似失真**：在 Log-Level 模型中，当 `|β₁| > 0.15` 时（尤其是虚拟变量 `D ∈ {0, 1}` 从 0 跳到 1），直接写“变动 `100·β₁%`”会产生明显误差！例如 `β̂₁ = 0.40`，精确百分比变化应为 **`exp(β̂₁) − 1 = exp(0.40) − 1 ≈ 49.2%`**，而不是 `40%`。
2. **零值与负值处理**：`ln(0)` 没有定义。若变量存在大量零值（如企业研发支出、出口额、居民捐赠），粗暴加 1 取 `ln(1 + Y)` 虽然常见，但会让弹性系数依赖于货币单位（用“元”还是“万元”算出来的 `β₁` 不一样）。更严谨的替代方案是报告单位不变性检验、反双曲正弦变换 `asinh(Y)`，或改用 Poisson 伪极大似然（PPML）估计 `E[Y|X] = exp(Xβ)`。

```python
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

# 模拟商品价格 p 与销量 q（真实价格弹性 = -1.40）
rng = np.random.default_rng(7)
n = 300
price = rng.uniform(10, 50, size=n)
log_q = 8.5 - 1.40 * np.log(price) + rng.normal(0, 0.18, size=n)
df = pd.DataFrame({"price": price, "q": np.exp(log_q), "ln_p": np.log(price), "ln_q": log_q})

mod = smf.ols("ln_q ~ ln_p", data=df).fit(cov_type="HC1")
print(f"价格弹性 β1 = {mod.params['ln_p']:.3f} (HC1 SE = {mod.bse['ln_p']:.3f})")
print("价格上涨 10% 时销量的近似变动 ≈", f"{mod.params['ln_p'] * 10:.1f}%")
print("价格上涨 10% 时销量的精确变动 =", f"{(1.10 ** mod.params['ln_p'] - 1) * 100:.1f}%")
```

等价 Stata 命令：
```stata
gen ln_q = ln(q)
gen ln_p = ln(price)
reg ln_q ln_p, vce(robust)
* 若需精确转换虚拟变量系数 d：di (exp(_b[d]) - 1) * 100
```

#### 注意 `R²` 跨形态不可直接比

- 千万不能比较一个以 `Y` 为因变量的模型（`R² = 0.45`）和一个以 `ln(Y)` 为因变量的模型（`R² = 0.52`），然后宣称后者拟合得更好——两者衡量的是完全不同的 `SST` 分母！ 如果要比较，必须把 `exp(Ŷ_log)` 乘以 smearing 校正因子 `E[exp(u)]` 还原回水平量纲再算残差。

---
### 第 6 课 `【核心必学】` 高斯-马尔可夫定理（BLUE）与 MLR.1–MLR.5 经典假设
#### 核心内容

**一句话：高斯-马尔可夫定理（BLUE）与 MLR.1–MLR.5 经典假设。**

- 为什么几代经济学家如此钟爱结构简单的 OLS，而不是随手换个绝对值最小回归或别的加权法？
- 答案由**高斯-马尔可夫定理（Gauss-Markov Theorem）**给出：在满足经典线性模型前五条假设（MLR.1–MLR.5）时，OLS 估计量是**最佳线性无偏估计量（BLUE: Best Linear Unbiased Estimator）**——即在所有线性且无偏的估计量中，它的抽样方差最小。

逐条拆解 MLR.1–MLR.5（以及推断所需的 MLR.6），并标注每一条被打破时的“后果严重程度”：

| 假设编号 | 名称与数学表达 | 白话直觉 | 一旦违背的后果 |
| --- | --- | --- | --- |
| **MLR.1** | 参数线性：`Y = β₀ + β₁X₁ + … + βₖXₖ + u` | 模型对未知参数 `β` 线性（允许 `X²`、`ln(X)`） | 设定偏误，估计错误关系 |
| **MLR.2** | 随机抽样 | 观测值从总体独立同分布抽得 | 截面聚类/时序自相关破坏 SE |
| **MLR.3** | 无完全多重共线性 | 没有任何解释变量是其余变量的精确线性组合 | 矩阵 `X'X` 不可逆，无法唯一求解 |
| **MLR.4** | **零条件均值：`E[u \| X₁,…,Xₖ] = 0`** | **给定 X 后误差项期望为 0（无遗漏/反向/测误）** | **致命！β̂ 有偏且不一致** |
| **MLR.5** | 同方差性：`Var(u \| X) = σ²`（常数） | 误差波动不随 X 大小而变 | β̂ 仍无偏，但 **SE 错、失去 BLUE** |
#### 核查与边界

| *MLR.6* | *误差项正态性：`u ~ N(0, σ²)`* | *误差服从正态分布（仅小样本精确 t/F 需要）* | *大样本下靠 CLT 渐近依然有效* |

把上面这张表压缩成一句实战口诀：**MLR.1–MLR.4 决定“你瞄得准不准（无偏/一致性）”，MLR.5 决定“你量尺稳不稳（标准误与效率）”，MLR.6 在大样本下几乎可以靠中心极限定理放宽**！

很多初学者把“检查残差正态性”当成 OLS 头等大事，却放任严重的遗漏变量（打破 MLR.4）和异方差（打破 MLR.5）不管——这是彻头彻尾的本末倒置。实证诊断的优先级顺序为：
1. **第一优先级**：死守 **MLR.4（外生性）**——如果 `Cov(X, u) ≠ 0`，算再多小数点也是系统性偏倚。
2. **第二优先级**：保卫 **MLR.2 & MLR.5（标准误有效性）**——通过稳健 SE（HC1/HC3）与聚类 SE 确保 t 值与置信区间诚实。
3. **第三优先级**：检查 **MLR.1 & MLR.3（函数形式与完全共线）**——加平方项、对数、去除重复虚拟基准组。

下面用一段蒙特卡洛模拟亲眼验证：当 MLR.1–MLR.4 成立时，即使误差项严重非正态（偏态卡方噪声），只要样本量足够大，OLS 斜率的抽样均值仍牢牢钉死在真实参数 `β₁ = 2.0` 上；一旦引入一个与 `X` 相关的遗漏变量破坏 MLR.4，样本量开到多大都无济于事：

```python
import numpy as np

rng = np.random.default_rng(2026)
n, reps, true_b1 = 300, 1000, 2.0

b1_nonnormal, b1_endog = [], []
for _ in range(reps):
    x = rng.normal(0, 1, size=n)
    # 场景 A：严重偏态但零条件均值成立（MLR.4 成立，MLR.6 违背）
    u_skew = rng.chisquare(df=2, size=n) - 2.0
    y_a = 1.0 + true_b1 * x + u_skew
    b1_nonnormal.append(np.cov(x, y_a, ddof=1)[0, 1] / np.var(x, ddof=1))

    # 场景 B：遗漏变量 z 与 x 相关（MLR.4 违背）
    z = 0.7 * x + rng.normal(0, 1, size=n)
    y_b = 1.0 + true_b1 * x + 1.5 * z + rng.normal(0, 1, size=n)
    b1_endog.append(np.cov(x, y_b, ddof=1)[0, 1] / np.var(x, ddof=1))

print(f"偏态但外生：E[b1] = {np.mean(b1_nonnormal):.3f}（真实=2.000），SD = {np.std(b1_nonnormal):.3f}")
print(f"遗漏变量内生：E[b1] = {np.mean(b1_endog):.3f}（理论偏倚=+1.050，严重失真！）")
```

记住这个实验结果：**偏态噪声不会杀死大样本无偏性，但 `E[u|X] ≠ 0` 会一击毙命。** 在接下来的阶段二中，我们会先解决多元回归、函数形式与标准误修正，随后在阶段三正面迎战内生性危机。

---
## 阶段二：多元回归、函数形式与标准误排雷（第 7–13 课）

### 第 7 课 `【核心必学】` 多元线性回归与 Frisch-Waugh-Lovell（FWL）偏出定理
#### 核心内容

**一句话：在实际经济问题里，影响结果变量 Y 的因素从来不止一个。**

在实际经济问题里，影响结果变量 `Y` 的因素从来不止一个。多元线性回归写作：

`Yᵢ = β₀ + β₁X₁ᵢ + β₂X₂ᵢ + … + βₖXₖᵢ + uᵢ`

教科书上说 `β₁` 代表“保持 `X₂, …, Xₖ` 不变时，`X₁` 每增加 1 单位导致 `Y` 的变动量（ceteris paribus）”。但这句口诀背后到底发生了什么数学手术？**Frisch-Waugh-Lovell（FWL）偏出定理**给出了最通透的几何直觉。

假设模型为 `Y = β₁X₁ + β₂X₂ + u`（已去均值），要精确算出 `β₁`，等价于严格执行三步“净化”操作：
1. 用控制变量 `X₂` 回归解释变量 `X₁`，取残差 **`X̃₁ = X₁ − X̂₁(X₂)`**——这代表把 `X₁` 中能被 `X₂` 解释的共同成分彻底剥离，只留下 `X₁` 的“纯净独立变异”。
2. 用控制变量 `X₂` 回归结果变量 `Y`，取残差 **`Ỹ = Y − Ŷ(X₂)`**——这代表剥离了 `X₂` 对 `Y` 的直接影响后剩下的部分。
3. 直接用 **`Ỹ` 对 `X̃₁` 做一元回归**：得到的斜率与多元回归里的 `β̂₁` **在小数点后十位也完全一模一样**，连残差都分毫不差。

FWL 定理在现代实证中价值连城：
- **理解固定效应**：吸收成千上万个城市、企业或年份虚拟变量，本质上就是把 `Y` 和 `X` 分别对这些固定效应做偏出（去组内均值）。
- **理解坏控制与变异消失**：如果控制变量 `X₂` 几乎把 `X₁` 的全部变异都吸收光了，`X̃₁` 接近于 0，此时 `Var(β̂₁)` 会急剧膨胀，系数极不稳定。
#### 核查与边界

- **高维数据提速**：Stata 的 `reghdfe` 和 Python 的 `linearmodels` 之所以能秒跑百万行面板，底层正是 FWL 迭代投影。

```python
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

rng = np.random.default_rng(11)
n = 500
ability_proxy = rng.normal(0, 1, size=n)
edu = 12 + 1.4 * ability_proxy + rng.normal(0, 2.0, size=n)
ln_wage = 1.1 + 0.08 * edu + 0.25 * ability_proxy + rng.normal(0, 0.25, size=n)
df = pd.DataFrame({"ln_wage": ln_wage, "edu": edu, "abil": ability_proxy})

# 多元回归直接估计
m_full = smf.ols("ln_wage ~ edu + abil", data=df).fit()

# FWL 三步手算偏出
edu_resid = smf.ols("edu ~ abil", data=df).fit().resid
wage_resid = smf.ols("ln_wage ~ abil", data=df).fit().resid
m_fwl = smf.ols("w_r ~ e_r - 1", data=pd.DataFrame({"w_r": wage_resid, "e_r": edu_resid})).fit()

print(f"多元 OLS β_edu = {m_full.params['edu']:.6f}")
print(f"FWL 偏出 β_edu = {m_fwl.params['e_r']:.6f}")
```

等价 Stata 命令：
```stata
reg ln_wage edu abil
* FWL 验证：
reg edu abil
predict edu_r, resid
reg ln_wage abil
predict wage_r, resid
reg wage_r edu_r, noconstant
```

> **实战提示**：不要再把控制变量写成“丢进回归炉子里祈祷好运的配料”。每放进一个 `Xⱼ`，问自己一句：**从 `X₁` 里减去 `Xⱼ` 能够预测的部分之后，剩下的残差变异 `X̃₁` 在现实制度里到底代表什么？** 这个问题往往比跑十张回归表更能揭示识别真伪。

---
### 第 8 课 `【核心必学】` 调整后 `R²`、t 检验、F 检验与精读真实回归表
#### 核心内容

**一句话：调整后 R²、t 检验、F 检验与精读真实回归表。**

当你往模型里硬塞进一个毫无用处的随机数（比如受访者身份证后四位），普通 `R²` 永远不会下降，甚至还会微微上涨，因为多一个自由参数总会多贴合一点样本噪声。为此，我们需要**调整后 `R²`（Adjusted R²）**：

`Adj R² = 1 − (SSR / (n − k − 1)) / (SST / (n − 1))`

只有当新加入变量的 **`|t| > 1`** 时，`Adj R²` 才会上升。但即便如此，`Adj R²` 仍只是样本内拟合参考，绝不能作为因果变量筛选的唯一标准。

**学会同时使用两种假设检验**：
- **单系数 t 检验**：检验某个单独参数 `H₀: βⱼ = 0`，统计量 `t = (β̂ⱼ − 0) / SE(β̂ⱼ)`。大样本下 `|t| ≥ 1.96` 对应双侧 5% 显著性，`≥ 2.58` 对应 1%，`≥ 1.645` 对应 10%。
- **联合 F 检验**：检验**一组系数同时为零**，例如 `H₀: β₂ = β₃ = 0`（受限模型 vs 非受限模型）：
  `F = [(SSR_r − SSR_ur) / q] / [SSR_ur / (n − k − 1)]`
  其中 `q` 是约束个数。当两个变量高度相关时，可能出现**单个 t 值都不显著、但联合 F 检验高度显著**的经典现象——说明这两个变量联合起来非常重要，只是样本难以拆清各自功劳。

下面是一张符合学术期刊规范的回归表范例（模拟中国家庭收入调研风格的简明展示），请养成逐行核对的习惯：

| 解释变量 / 诊断项 | (1) 基准 OLS | (2) 加控制变量 | (3) 加行业与地区 FE |
| --- | --- | --- | --- |
| 受教育年限 (`edu`) | `0.104***` (`0.008`) | `0.086***` (`0.007`) | `0.071***` (`0.007`) |
| 工作经验 (`exp`) | — | `0.032***` (`0.005`) | `0.028***` (`0.004`) |
| 经验平方 / 100 (`exp2`) | — | `−0.058***` (`0.011`) | `−0.051***` (`0.010`) |
| 地区与行业固定效应 | 否 | 否 | 是 |
| 观测值 `N` | 2,400 | 2,400 | 2,400 |
| `Adj R²` | 0.168 | 0.241 | 0.319 |
#### 核查与边界

| 标准误类型 | HC1 稳健 | HC1 稳健 | HC1 稳健 |

*注：括号内为稳健标准误；`* p<0.10, ** p<0.05, *** p<0.01`。*

**精读回归表的四条老手动作**：
1. 先看表注：**括号里到底是标准误 SE 还是 t 值？** 行业与经济学期刊多报 SE，部分金融期刊报 t 值，看错会直接误判显著性。
2. 再看样本量 `N`：**加完控制变量后 `N` 变少了吗？** 若从 2,400 掉到 1,700，系数变化可能不是来自“控制了混杂”，而是来自“样本流失偏倚”（缺失值把低收入群体踢出去了）。
3. 算经济量级（Economic Significance）：大样本（如 N = 500,000）下，即便 `β̂₁ = 0.0002`（效应几乎为零）也可能稳拿三颗星！必须把 `β̂₁ × SD(X)` 或 `β̂₁ × 政策典型变动幅` 与 `Y` 的均值对比。
4. 核对固定效应与常数项：同一列内若提示 `Yes`，要明白它吸收了哪些层面的差异，此时跨省不随时间变的变量自然会被共线剔除。

```python
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

rng = np.random.default_rng(18)
n = 600
df = pd.DataFrame({
    "edu": rng.normal(13, 3, n),
    "exp": rng.uniform(0, 35, n),
    "region": rng.choice(["East", "Central", "West"], n),
})
df["exp2"] = df["exp"] ** 2 / 100.0
reg_eff = df["region"].map({"East": 0.25, "Central": 0.05, "West": 0.0})
df["ln_wage"] = 1.4 + 0.072 * df["edu"] + 0.029 * df["exp"] - 0.052 * df["exp2"] + reg_eff + rng.normal(0, 0.35, n)

m = smf.ols("ln_wage ~ edu + exp + exp2 + C(region)", data=df).fit(cov_type="HC1")
print(m.summary2().tables[1][["Coef.", "Std.Err.", "z", "P>|z|"]].round(4))
# 联合 F/Wald 检验：检验 exp 与 exp2 是否联合为零
print("exp & exp2 联合检验:", m.wald_test("exp = 0, exp2 = 0", scalar=True))
```

等价 Stata 命令：
```stata
reg ln_wage edu exp exp2 i.region, vce(robust)
test exp exp2
* 学术导出常用 esttab m1 m2 m3, se r2 ar2 star(* 0.10 ** 0.05 *** 0.01)
```

---
### 第 9 课 `【核心必学】` 虚拟变量、基准组陷阱与交互项斜率解释
#### 核心内容

**一句话：虚拟变量、基准组陷阱与交互项斜率解释。**

在政策评估和产业分析中，很多核心特征是分类变量（是否国有、是否享受补贴、性别、区域、季度）。把分类变量纳入线性回归需要构造**虚拟变量（Dummy Variable，取值 0 或 1）**。

- **第一大陷阱：虚拟变量陷阱（Dummy Variable Trap）**。 如果一个个体恰好属于 `M` 个互斥类别（如东、中、西三个地区），且方程里已经包含常数项 `β₀`，那么你**只能放入 `M − 1` 个虚拟变量**！ 若同时放入三个地区虚拟变量与截距项，三者之和恒等于 1（与截距列完全共线），直接违背 MLR.3。
- 被留空的类别叫做**基准组（Reference Group）**，其余系数全部是“相对于基准组的平均差值”。

**第二大实战利器：交互项（Interaction Terms）**。当一个政策对不同群体的效应不同（异质性效应，例如“高技能与低技能工人受最低工资冲击不同”），就必须引入乘积项：

`ln(Wage) = β₀ + β₁ Edu + β₂ Female + β₃ (Edu × Female) + u`

此时不要笼统地解释 `β₁` 或 `β₂`：
- 男性（`Female = 0`）的教育回报率为 **`β₁`**。
- 女性（`Female = 1`）的教育回报率为 **`β₁ + β₃`**。
- **`β₃`** 衡量的是“女性与男性教育回报率之差”（即斜率差）。
#### 核查与边界

- **`β₂`** 仅代表 `Edu = 0` 时男女的截距差——如果样本里根本没有零年学历的人，`β₂` 单独看几乎没有现实意义！实战中常把连续变量先**中心化**（`Edu − Edū`），这样 `β₂` 就变成“平均受教育水平处的性别工资差”，解释瞬间清晰。

```python
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

rng = np.random.default_rng(23)
n = 800
edu = rng.normal(13.5, 2.8, n)
female = rng.binomial(1, 0.5, n)
ln_wage = 1.6 + 0.068 * edu - 0.12 * female + 0.015 * (edu - 13.5) * female + rng.normal(0, 0.30, n)
df = pd.DataFrame({"ln_wage": ln_wage, "edu": edu, "edu_c": edu - edu.mean(), "female": female})

# 未中心化 vs 中心化交互项对比
m_raw = smf.ols("ln_wage ~ edu * female", data=df).fit(cov_type="HC1")
m_ctr = smf.ols("ln_wage ~ edu_c * female", data=df).fit(cov_type="HC1")
print("未中心化 female 主效应 (Edu=0处):", round(m_raw.params["female"], 4))
print("中心化后 female 主效应 (均值处):", round(m_ctr.params["female"], 4))
print("交互项斜率差（两者完全相同）:", round(m_raw.params["edu:female"], 4), "vs", round(m_ctr.params["edu_c:female"], 4))
```

等价 Stata 命令：
```stata
* 因子变量写法自动避免虚拟变量陷阱，并支持 margins 算边际斜率
reg ln_wage c.edu##i.female, vce(robust)
margins female, dydx(edu)
```

> **注意事项**：当你放入交互项 `X × D` 时，**务必同时保留两个低阶主效应 `X` 和 `D`**！随意删掉主效应相当于强行假设基准组截距或斜率差过原点，极易制造虚假交互显著。

---
### 第 10 课 `【核心必学】` 函数形式误设陷阱：二次项拐点、遗漏非线性与 Ramsey RESET 检验
#### 核心内容

**一句话：现实世界里的经济关系极少是无限延伸的直线。**

- 工龄对工资的拉动会随年龄增长先升后降（倒 U 型）；环保监管强度对企业利润的影响可能初期是成本冲击、后期倒逼创新（U 型，即“波特假说”）；城市密度对通勤效率也存在拥堵拐点。

- 如果硬用直线拟合一条明显的曲线，不仅预测荒唐，还会把非线性曲率全部塞进残差 `u`，导致 **MLR.1 与 MLR.4 同时失守**。

**1. 二次项模型与拐点计算**：

`Y = β₀ + β₁X + β₂X² + u`

偏效应不再是常数，而取决于当前 `X` 的位置：`∂E[Y|X] / ∂X = β₁ + 2β₂X`。
令导数为 0，得到极值拐点：**`X* = −β₁ / (2β₂)`**。
- 当 `β₁ > 0, β₂ < 0` 时呈倒 U 型（极大值）。
- 当 `β₁ < 0, β₂ > 0` 时呈 U 型（极小值）。
- **必须检验拐点是否落在样本观测区间内部！** 如果样本经验年限只有 0–35 年，算出的拐点是 62 年，那它只是边界上微弱的凹性衰减，**绝不能吹嘘“存在先升后降的倒 U 关系”**。更严谨的论文还会做 Lind & Mehlum (2010) U-test，检验两端斜率是否分别显著为正和为负。

#### 核查与边界

- **2. Ramsey RESET 检验（通用函数形式误设报警器）**：思想非常巧妙：如果线性模型已经正确捕捉了 `E[Y|X]` 的形状，那么把拟合值的二次方 `Ŷ²` 和三次方 `Ŷ³` 加回原回归方程，它们的联合系数应当不显著。 一旦联合 F 检验拒绝原假设（`P < 0.05`），说明你**漏掉了重要的非线性项或交互项**。

```python
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.diagnostic import linear_reset

rng = np.random.default_rng(31)
n = 500
exp = rng.uniform(0, 40, n)
ln_wage = 1.8 + 0.055 * exp - 0.00105 * (exp ** 2) + rng.normal(0, 0.25, n)
df = pd.DataFrame({"ln_wage": ln_wage, "exp": exp, "exp2": exp ** 2})

m_lin = smf.ols("ln_wage ~ exp", data=df).fit()
m_quad = smf.ols("ln_wage ~ exp + exp2", data=df).fit(cov_type="HC1")

print("误设直线 RESET p =", round(float(linear_reset(m_lin, power=3, use_f=True).pvalue), 6))
print("二次项模型 RESET p =", round(float(linear_reset(m_quad, power=3, use_f=True).pvalue), 4))
tp = -m_quad.params["exp"] / (2 * m_quad.params["exp2"])
print(f"拐点 exp* = {tp:.2f} 年（落在样本 [0, 40] 内部）")
```

等价 Stata 命令：
```stata
reg ln_wage exp
estat ovtest   /* Ramsey RESET 检验 */
gen exp2 = exp^2
reg ln_wage exp exp2, vce(robust)
nlcom -_b[exp]/(2*_b[exp2])
```

**补充诊断**：除了二次项与 RESET，画一张**残差 vs 拟合值散点图（Residuals vs Fitted）**是低成本的有效诊断工具。若散点像一条明显的香蕉弧线，先别急着调标准误，立刻把该取对数、加平方项或做分段样条（Spline）的地方修好。

---
### 第 11 课 `【核心必学】` 多重共线性与 VIF：症状识别与“大样本下何时无害”
#### 核心内容

**一句话：多重共线性与 VIF：症状识别与“大样本下何时无害”。**

常见误操作是看到 `VIF = 12` 就立即删除变量，这往往会引入更严重的遗漏变量偏误。

方差膨胀因子定义为：

`VIFⱼ = 1 / (1 − Rⱼ²)`

其中 `Rⱼ²` 是把第 `j` 个解释变量对**其他所有解释变量**回归得到的决定系数。`β̂ⱼ` 的方差正比于 `VIFⱼ`：如果 `VIFⱼ = 10`，说明该变量 90% 的变异都能被其余控制变量线性解释，其参数估计方差被放大了 10 倍，标准误放大了 `√10 ≈ 3.16` 倍。

**但请冷静记住以下四条反直觉真相**：
1. **不完全多重共线性绝不违背 MLR.1–MLR.5！** OLS 估计量依然**无偏、一致且仍是 BLUE**。它只是一种“样本信息重叠导致精确度不足（Micronumerosity）”的症状，而不是偏倚疾病。
2. **盲目删变量反而酿成大祸！** 如果你因为 `X₂` 和 `X₁` 高度相关就把 `X₂` 删掉，而 `X₂` 确实在真实模型里影响 `Y`，你立刻亲手制造了致命的**遗漏变量偏倚（OVB）**——从“方差偏大但无偏”堕落成“方差小但算错了”。
3. **控制变量的高 VIF 通常根本无所谓！** 例如同时放入 `age`、`age²` 和 `exp`，或者放入 `X` 与 `X × D`，它们的 `VIF` 动辄 30–100，只要你的**核心处理变量 `X₁`** 没有被其余变量吸收光、且 `X₁` 的标准误足够小，控制变量之间的高共线性完全不会污染 `β̂₁` 的推断。
4. **只有核心变量本身被共线“吞噬”时才需要处理**：解决办法包括扩大样本量、合并高度相似指标（如主成分 PCA）、用联合 F 检验代替单个 t 检验，或如实承认当前数据无法区分两个机制的独立贡献。

```python
import numpy as np
import pandas as pd
from statsmodels.stats.outliers_influence import variance_inflation_factor
import statsmodels.api as sm

rng = np.random.default_rng(44)
n = 400
x_core = rng.normal(0, 1, n)
z1 = rng.normal(0, 1, n)
z2 = 0.94 * z1 + rng.normal(0, 0.34, n)  # 仅控制变量之间高度共线
df = pd.DataFrame({"const": 1.0, "x_core": x_core, "z1": z1, "z2": z2})

vifs = {col: round(variance_inflation_factor(df.values, i), 2)
        for i, col in enumerate(df.columns) if col != "const"}
print("VIF 检查:", vifs)  # x_core ≈ 1.0，z1/z2 ≈ 8+，完全不影响核心变量 x_core 精度
```

等价 Stata 命令：
```stata
reg y x_core z1 z2, vce(robust)
estat vif
```

> **经验法则**：`VIF > 10` 只是一盏黄色提示灯，**不是红色删除令**。看到高 VIF 先问：高的是不是我的核心解释变量？如果是控制变量（如平方项、交互项、年份虚拟），直接忽略它继续看稳健标准误和联合 F 检验。

---

#### 核查与边界

### 第 12 课 `【核心必学】` 异方差诊断与 HC1/HC3 稳健标准误：告别经典同方差 SE
#### 核心内容

**一句话：异方差诊断与 HC1/HC3 稳健标准误：告别经典同方差 SE。**

- 假设我们在调研 1,000 户家庭的“月收入 vs 月消费”关系：低收入家庭的月消费高度集中在生存刚需附近，波动范围很窄；而高收入家庭有的高度节俭、有的豪掷千金，消费残差的离散程度随收入呈**“喇叭口（Fan Shape）”**急剧张开。 这就是违背 MLR.5 的**异方差性（Heteroskedasticity）**。

> 🖼️ **配图占位（P-548）**：`assets/illustrations/econometrics-applied-economics-policy-course/01-ols-regression-residuals.webp`（16:9）—— 散点拟合回归线、残差分布诊断与异方差喇叭口警示图。

**异方差的后果非常明确**：
- **好消息**：只要 MLR.4（零条件均值）仍成立，OLS 估计值 **`β̂` 依然无偏且一致**。
- **坏消息**：经典公式计算出的标准误 `SE(β̂)` 是**错的**（往往偏小，但也可能偏大），从而导致 `t` 值、`F` 值、P 值和 95% 置信区间全部失真！你以为显著的三颗星，换上稳健标准误后可能瞬间跌破显著门槛。

**常用正式检验**：
- **Breusch-Pagan (BP) 检验**：把残差平方 `e²` 对所有解释变量 `X` 回归，检验联合 F / LM 统计量；`P < 0.05` 拒绝同方差原假设。
- **White 检验**：把 `e²` 对 `X`、所有 `Xⱼ²` 和交叉项回归，能捕捉更复杂的非线性喇叭口。

- **现代实证计量铁律：默认报告异方差稳健标准误（HC1 / HC3）！**与其先跑 BP 检验再纠结“P = 0.07 要不要开稳健”，不如像系安全带一样**无论检验结果如何都默认开启稳健标准误**（Stata 的 `, vce(robust)` 对应 HC1）。
- 在中小样本（`N < 250`）或存在高杠杆点时，**`HC3`** 凭借杠杆值校正 `(1 − hᵢ)²` 表现出比 HC1 更可靠的覆盖率。

| 标准误类型 | Python (`statsmodels`) | Stata | 适用建议 |
| --- | --- | --- | --- |
| 经典同方差 SE | 默认（不传 `cov_type`） | `reg y x` | 仅作教学对照，实战禁用 |
| White (HC0) | `cov_type="HC0"` | — | 大样本渐近，小样本略偏乐观 |
| **HC1（Stata 默认）** | `cov_type="HC1"` | `reg y x, vce(robust)` | 大多数横截面大样本标准写法 |
#### 核查与边界

| **HC3（小样本稳健）** | `cov_type="HC3"` | `reg y x, vce(hc3)` | **中小样本/高杠杆点强烈推荐** |

```python
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.diagnostic import het_breuschpagan

rng = np.random.default_rng(52)
n = 350
x = rng.uniform(1, 20, n)
# 故意制造强烈喇叭口：误差标准差随 x 线性扩大
y = 2.0 + 0.55 * x + rng.normal(0, 0.45 * x, n)
df = pd.DataFrame({"x": x, "y": y})

m_cls = smf.ols("y ~ x", data=df).fit()
m_hc1 = smf.ols("y ~ x", data=df).fit(cov_type="HC1")
m_hc3 = smf.ols("y ~ x", data=df).fit(cov_type="HC3")

lm, lm_p, fval, fp = het_breuschpagan(m_cls.resid, m_cls.model.exog)
print(f"BP 异方差检验: LM={lm:.2f}, p={lm_p:.6f}")
print(f"经典 SE={m_cls.bse['x']:.4f} | HC1 SE={m_hc1.bse['x']:.4f} | HC3 SE={m_hc3.bse['x']:.4f}")
```

等价 Stata 命令：
```stata
reg y x
estat hettest   /* Breusch-Pagan */
reg y x, vce(robust)   /* HC1 */
reg y x, vce(hc3)      /* HC3 */
```

---
### 第 13 课 `【核心必学】` 序列相关与聚类稳健标准误：为什么漏掉聚类会让 SE 缩水一半
#### 核心内容

**一句话：序列相关与聚类稳健标准误：为什么漏掉聚类会让 SE 缩水一半。**

如果说异方差是横截面数据的常见病，那么**序列相关（Serial Correlation）与组内聚类相关（Intra-cluster Correlation）**就是面板数据与微观调查里最隐蔽的“假阳性制造机”。

- 想象一个经典场景：你研究某项“省级产业补贴”对地级市企业利润的影响，手上有 30 个省份、每省 100 家企业、连续 5 年的数据，总行数高达 `30 × 100 × 5 = 15,000`。
- 但补贴是在**省份层面**统一颁布的，同一省份内的所有企业共享相同的宏观气候、财政能力和政策执行力度——误差项 `uᵢₜ` 在**同一省份内跨企业、跨年份高度正相关**。

此时如果只用普通的 `HC1` 稳健标准误，软件会天真地以为你拥有 15,000 个彼此独立的随机实验样本。**Moulton 因子（Moulton Factor）**揭示了忽略聚类的惨痛代价：

`SE_cluster / SE_naive ≈ √[1 + (m − 1) · ρ_x · ρ_u]`

#### 核查与边界

- 其中 `m` 是平均每组样本数，`ρ_x` 和 `ρ_u` 分别是解释变量与误差项的组内相关系数。 只要 `ρ_u = 0.05`、组内政策变量 `ρ_x = 1.0`、每组 `m = 100` 人，真实标准误就是普通 SE 的 **`√(1 + 99 × 0.05) ≈ 2.44` 倍**！ 漏掉聚类会让你的 t 值虚高两倍多，满屏都是伪造的三颗星。

Bertrand, Duflo & Mullainathan (2004) 的经典模拟表明：在状态层面 DID 回归中若不按州聚类，名义 5% 检验的真实误报率会飙升至 **45%**。

**黄金实践准则**：
1. **聚类层级对齐处理分配层级（Abadie et al., 2023）**：政策在哪个层级分配（省份、城市、学校、行业），标准误就至少聚类到哪一层。
2. **聚类数量要足够多**：聚类稳健渐近理论依赖聚类个数 **`G ≥ 30–50`**。若只有 8 个试点省份，常规聚类 SE 仍可能偏小，须改用 **Wild Cluster Bootstrap**（如 Stata `boottest`）。
3. **纯时间序列自相关**：若数据只有单个经济体的长序列（如月度 CPI），不能按个体聚类，须检验 **Durbin-Watson / Breusch-Godfrey**，并使用 **Newey-West（HAC）** 异方差自相关稳健标准误。

```python
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

rng = np.random.default_rng(66)
G, m = 40, 25  # 40 个城市，每城 25 家企业
city_id = np.repeat(np.arange(G), m)
treat_city = rng.binomial(1, 0.5, G)
treat = treat_city[city_id]
city_shock = rng.normal(0, 1.2, G)[city_id]  # 城市共同随机冲击
y = 2.0 + 0.0 * treat + city_shock + rng.normal(0, 1.0, G * m)  # 真实效应 = 0！
df = pd.DataFrame({"y": y, "treat": treat, "city": city_id})

m_hc1 = smf.ols("y ~ treat", data=df).fit(cov_type="HC1")
m_clu = smf.ols("y ~ treat", data=df).fit(cov_type="cluster", cov_kwds={"groups": df["city"]})

print(f"HC1（未聚类）: SE={m_hc1.bse['treat']:.3f}, t={m_hc1.tvalues['treat']:.2f}, p={m_hc1.pvalues['treat']:.4f}")
print(f"City 聚类稳健: SE={m_clu.bse['treat']:.3f}, t={m_clu.tvalues['treat']:.2f}, p={m_clu.pvalues['treat']:.4f}")
```

等价 Stata 命令：
```stata
reg y treat, vce(cluster city_id)
* 纯时间序列 Newey-West（HAC）：
newey y x1 x2, lag(4)
```

---
## 阶段三：内生性危机、准实验识别与面板/受限因变量模型（第 14–20 课）

### 第 14 课 `【核心必学】` 内生性危机三大源头：OVB 符号公式、反向因果与测量误差衰减
#### 核心内容

**一句话：内生性危机三大源头：OVB 符号公式、反向因果与测量误差衰减。**

一旦解释变量 `X` 与误差项 `u` 存在相关（`Cov(X, u) ≠ 0`），我们就说 `X` 是**内生的（Endogenous）**——MLR.4 正式崩塌，OLS 估计值即便拥有一亿条样本也是**不一致的（收敛于错误参数）**。

计量经济学把内生性归纳为三大源头，每一种都有清晰的偏倚方向直觉：

**源头 1：遗漏变量偏倚（Omitted Variable Bias, OVB）**设真实数据生成过程为 `Y = β₀ + β₁X + γZ + u`，但我们在回归中漏掉了不可观测的 `Z`。如果定义辅助回归 `Z = δ₀ + δ₁X + v`，那么短回归算出的 `β̃₁` 满足著名的 **OVB 精确公式**：

`plim(β̃₁) = β₁ + γ × δ₁`

| `γ`（Z 对 Y 影响） | `δ₁`（Cov(X, Z) 符号） | 偏倚 `γ × δ₁` | 典型经济学案例 |
| --- | --- | --- | --- |
| `+` | `+` | **向上偏倚（高估）** | 工资方程遗漏“先天能力”→ 高估教育回报率 |
| `−` | `−` | **向上偏倚（高估）** | 负向冲击同时压低两者（如管理差→亏损且裁员） |
| `+` | `−` | **向下偏倚（低估）** | 培训补贴优先给技能薄弱者→ 低估培训收益 |
| `−` | `+` | **向下偏倚（低估）** | 环保督查瞄准高污染厂→ 误算督查降低产值 |

- **源头 2：反向因果 / 联立性（Reverse Causality / Simultaneity）**不仅 `X` 影响 `Y`，`Y` 也在实时反作用于 `X`！
- 最著名的例子是供需市场价格 `P` 与成交量 `Q`——观测到的每一个 `(P, Q)` 点都是供给曲线与需求曲线交点的瞬时均衡，直接把 `Q` 对 `P` 做 OLS 既得不到需求弹性，也得不到供给弹性。 同理，“警力配置”与“犯罪率”、“广告支出”与“当期销售额”、“政府救助”与“企业破产”都存在严重的联立偏倚。

**源头 3：经典测量误差与衰减偏倚（Measurement Error Attenuation）**假设真实解释变量是 `X*`，但问卷或财报里记录的是带噪声的 `X = X* + e`（`e` 与 `X*`、`u` 独立）。此时 OLS 斜率不再无偏，而是向 0 收缩：

`plim(β̂₁) = β₁ × [ Var(X*) / (Var(X*) + Var(e)) ]`

- 方括号里的比值叫做**信噪比（Reliability Ratio）**，恒小于 1，因此被称为**衰减偏倚（Attenuation Bias）**。
#### 核查与边界

- 特别提醒：**如果是因变量 `Y` 存在随机测量误差**，只要它与 `X` 无关，斜率依然无偏（只是增大残差方差）；而**解释变量 `X` 存在随机测量误差则会系统性把真实系数拉向零**——这在引入个体固定效应（剥离大量真实变异后噪声占比飙升）时尤为凶险。

```python
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

rng = np.random.default_rng(77)
n = 4000
true_b1 = 2.0
x_star = rng.normal(0, 1.0, n)
u = rng.normal(0, 1.0, n)
y = 1.0 + true_b1 * x_star + u
# 给 x_star 加上方差为 0.64 (sd=0.8) 的随机测量误差
x_obs = x_star + rng.normal(0, 0.8, n)

b_true = smf.ols("y ~ x_star", data=pd.DataFrame({"y": y, "x_star": x_star})).fit().params["x_star"]
b_noisy = smf.ols("y ~ x_obs", data=pd.DataFrame({"y": y, "x_obs": x_obs})).fit().params["x_obs"]
theory = true_b1 * (1.0 / (1.0 + 0.64))
print(f"真实无误差 β1 = {b_true:.3f} | 含噪衰减 β1 = {b_noisy:.3f} | 理论衰减值 = {theory:.3f}")
```

---
### 第 15 课 `【进阶精通】` 工具变量（IV）与两阶段最小二乘（2SLS）：相关性、排他性与弱工具陷阱
#### 核心内容

**一句话：工具变量（IV）与两阶段最小二乘（2SLS）：相关性、排他性与弱工具陷阱。**

- 当核心变量 `X` 遭遇严重的遗漏变量、反向因果或测量误差，而我们又无法直接观测并控制混杂因子时，**工具变量法（Instrumental Variables, IV / 2SLS）**提供了一种极其巧妙的“曲线救国”路径：寻找一个外部冲击变量 **`Z`**，只借助 `Z` 推动 `X` 变动的那一部分外生能量来识别 `X → Y`。

> 🖼️ **配图占位（P-549）**：`assets/illustrations/econometrics-applied-economics-policy-course/02-iv-endogeneity-exclusion.webp`（16:9）—— 内生性遗漏变量混杂警示与外生工具变量识别因果路径图。

一个合格的工具变量 `Z` 必须同时满足两大铁律：
1. **相关性（Relevance）**：`Cov(Z, X) ≠ 0`——`Z` 必须足够有力地预测内生变量 `X`。这一条**可以用数据直接检验**，即一阶段回归 `X = π₀ + π₁Z + γW + v` 的联合 F 统计量。
2. **排他性约束（Exclusion Restriction）**：`Cov(Z, u) = 0`——`Z` **只能通过 `X` 间接影响 `Y`**，不能走任何直接通道或与遗漏变量相关。这一条**永远无法用统计检验直接证实**，必须依赖严密的制度背景与经济学论证（即使过度识别检验 Sargan/Hansen J 通过，也只是假设“至少其他工具是对的”时的辅助自洽检验）。

**两阶段最小二乘（2SLS）操作逻辑**：
- 第一阶段：`X̂ = π̂₀ + π̂₁Z + γ̂W`（只留外生投影部分）。
- 第二阶段：`Y = β₀ + β₁X̂ + δW + ε`（**注意**：严禁手动两步 OLS 直接看标准误！因为第二步没把第一步的抽样不确定性算进去，必须使用专用 2SLS 命令输出正确稳健 SE）。

#### 弱工具变量陷阱（Weak IV Trap）

- 如果 `Z` 和 `X` 的相关性太弱（例如一阶段 `F = 3`），哪怕 `Cov(Z, u)` 只有一丁点儿偏离零，分母极小也会把偏倚放大几十倍，并且 2SLS 的标准误和 P 值彻底失效。
- 传统经验门槛是 **`F > 10`**（Stock & Yogo），现代计量（Lee et al., 2022）更建议**单个工具时关注有效 `F > 23` 或 `tF` 临界值调整**，并同步汇报对弱工具免疫的 **Anderson-Rubin（AR）置信区间**。

- **别忘了局部平均处理效应（LATE）**：在异质性效应世界中，IV 估计量识别的不是全体人口的 ATE，而是**顺从者（Compliers）**——即那些“因为 `Z` 改变才跟着改变 `X` 的人群”的平均因果效应。
- 用“义务教育法出生季度”当工具估计出的教育回报率，反映的是被法律多留在学校那一小群人的回报，外推到顶尖大学博士生身上必须格外谨慎。

```python
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
# 安装：pip install linearmodels
from linearmodels.iv import IV2SLS

rng = np.random.default_rng(101)
n = 2000
u = rng.normal(0, 1.0, n)              # 未观测能力
z = rng.normal(0, 1.0, n)              # 外生工具（如大学扩招/距离冲击）
x_endog = 0.65 * z + 0.8 * u + rng.normal(0, 0.7, n)
y = 1.5 + 1.2 * x_endog + 1.1 * u + rng.normal(0, 0.5, n)  # 真实 β1 = 1.2
df = pd.DataFrame({"y": y, "x_endog": x_endog, "z": z})

ols = smf.ols("y ~ x_endog", data=df).fit(cov_type="HC1")
fs = smf.ols("x_endog ~ z", data=df).fit(cov_type="HC1")
iv = IV2SLS.from_formula("y ~ 1 + [x_endog ~ z]", data=df).fit(cov_type="robust")

print(f"有偏 OLS β1 = {ols.params['x_endog']:.3f}（被能力 u 严重高估！）")
print(f"一阶段 F 统计量 = {fs.tvalues['z'] ** 2:.1f}（远超 10 / 23 门槛）")
print(f"2SLS 估计 β1 = {iv.params['x_endog']:.3f}, SE = {iv.std_errors['x_endog']:.3f}（逼近真实 1.200）")
```

等价 Stata 命令：
```stata
ivregress 2sls y (x_endog = z), vce(robust) first
estat firststage
* 或使用更强大的 ivreghdfe y (x_endog = z), absorb(city year) cluster(city)
```

---
### 第 16 课 `【核心必学】` 面板数据计量：混合 OLS、固定效应（FE）、随机效应（RE）与 Hausman 检验
#### 核心内容

**一句话：混合 OLS、固定效应（FE）、随机效应（RE）与 Hausman 检验。**

当我们连续多年追踪同一批城市、企业或家庭时，就能把误差项拆成两层：

`Yᵢₜ = β₀ + β₁Xᵢₜ + αᵢ + uᵢₜ`

其中 **`αᵢ` 是个体不随时间变化的不可观测特征**（例如某座城市的地理位置与商业文化、某家企业创始人天赋、某个人的先天智力与家庭底蕴）。正是这个 `αᵢ`，在单期截面回归里制造了大量棘手的遗漏变量偏倚。

面板模型给出三种经典处理策略：

| 模型 | 对 `αᵢ` 的核心假设 | 估计机制 | 能否保留不随时间变的 `Xᵢ`（如性别、纬度） |
| --- | --- | --- | --- |
| **混合 OLS（Pooled OLS）** | 忽略 `αᵢ`，假设 `Cov(Xᵢₜ, αᵢ) = 0` | 所有行堆一起做回归 | 能（但通常有偏） |
| **随机效应（RE, Random Effects）** | **强假设：`Cov(Xᵢₜ, αᵢ) = 0`** | GLS 准去均值（部分组内+组间） | 能（若假设成立效率最高） |
| **固定效应（FE, Fixed Effects）** | **允许 `Cov(Xᵢₜ, αᵢ) ≠ 0`！** | **组内去均值（Within）消除 `αᵢ`** | **不能**（被 `αᵢ` 完全吸收） |

**FE 为何是应用经济学家的镇山之宝？** 通过对每个个体计算时间均值 `ȳᵢ`、`x̄ᵢ` 并相减：

`(Yᵢₜ − ȳᵢ) = β₁(Xᵢₜ − x̄ᵢ) + (uᵢₜ − ūᵢ)`

不管 `αᵢ` 有多难测量、与 `Xᵢₜ` 有多强相关，只要它**不随时间变化**，就在相减瞬间彻底灰飞烟灭！等价的另一种写法是**一阶差分（FD）**：`ΔYᵢₜ = β₁ΔXᵢₜ + Δuᵢₜ`（`T = 2` 时 FE 与 FD 完全等价；`T ≥ 3` 时误差无自相关选 FE，误差近似随机游走选 FD）。

- **Hausman 检验的直觉**：如果 RE 的强外生假设成立，那么 `β̂_FE` 与 `β̂_RE` 都一致，两者差异应该很小；如果两者出现统计显著的偏离，说明 `αᵢ` 与 `Xᵢₜ` 确实相关，**必须放弃 RE，老老实实采用 FE**！
#### 核查与边界

- *实务进阶提示*：在聚类稳健标准误下经典 Hausman 公式可能不保证方差阵正定，现代实证更常用 **Mundlak（Correlated Random Effects）回归**——直接在 RE 中加入个体均值 `x̄ᵢ`，检验 `x̄ᵢ` 的系数是否联合为零。

```python
import numpy as np
import pandas as pd
from linearmodels.panel import PanelOLS, RandomEffects

rng = np.random.default_rng(120)
N, T = 200, 6
ids = np.repeat(np.arange(N), T)
yrs = np.tile(np.arange(2019, 2019 + T), N)
alpha_i = rng.normal(0, 2.0, N)
x = 0.8 * alpha_i[ids] + rng.normal(0, 1.0, N * T)  # X 与不可观测 αi 强相关！
y = 1.0 + 0.5 * x + alpha_i[ids] + rng.normal(0, 0.8, N * T)  # 真实 β = 0.5

df = pd.DataFrame({"id": ids, "year": yrs, "y": y, "x": x}).set_index(["id", "year"])
m_fe = PanelOLS.from_formula("y ~ x + EntityEffects", data=df).fit(cov_type="clustered", cluster_entity=True)
m_re = RandomEffects.from_formula("y ~ 1 + x", data=df).fit(cov_type="clustered", cluster_entity=True)

print(f"FE β_x = {m_fe.params['x']:.3f} (SE={m_fe.std_errors['x']:.3f})  <-- 精准识别 0.500")
print(f"RE β_x = {m_re.params['x']:.3f} (SE={m_re.std_errors['x']:.3f})  <-- 被 αi 严重拉偏")
```

等价 Stata 命令：
```stata
xtset id year
xtreg y x, fe vce(cluster id)
estimates store fe_mod
xtreg y x, re
estimates store re_mod
hausman fe_mod re_mod
```

---
### 第 17 课 `【核心必学】` 双向固定效应（TWFE）、维度吸收与组内变异损耗
#### 核心内容

**一句话：双向固定效应（TWFE）、维度吸收与组内变异损耗。**

在真实政策面板中，不仅每个城市有自己的固有禀赋 `αᵢ`，**每一年还有所有城市共同承受的宏观周期冲击 `λₜ`**（如全国信贷宽松、疫情冲击、汇率波动）。把两者同时放进回归，就是应用经济学的头号主力模型——**双向固定效应（Two-Way Fixed Effects, TWFE）**：

`Yᵢₜ = β₁Xᵢₜ + αᵢ + λₜ + uᵢₜ`

此时，参数 `β₁` 利用的变异是：**剥离了各城市长期固有水平，又剥离了当年全国共性波动之后，某个城市相对于其他城市在“自身时间轨迹上”的超额变化**。

在行业与企业面板里，实证论文还经常使用**高维固定效应组合**：
- **城市 + 行业×年份固定效应（`city + industry#year`）**：吸收每年特定行业的全国性景气轮动（例如 2021 年新能源全行业高景气）。
#### 核查与边界

- **省份×年份固定效应（`province#year`）**：吸收所有随时间变化的省级政策与宏观冲击，此时只能在同省不同地级市之间比较。

**两个极易忽视的实战隐患**：
1. **过控吸收与自由度枯竭**：每增加一层交叉固定效应，就会吃掉大量有效组内变异！如果 `Xᵢₜ` 在 `province×year` 内部几乎没有变化，你的核心系数 `β̂₁` 就会变成对几百个噪声抖动的过拟合，标准误暴涨或系数突然反号。**务必在表注或描述统计里核查剥离 FE 后 `X̃ᵢₜ` 的残余标准差（Residual SD）！**
2. **测量误差被 FE 成倍放大**：回想第 14 课的衰减偏倚公式 `Var(X*) / (Var(X*) + Var(e))`。个体固定效应去均值后，真实信号 `Var(X*)` 往往被砍掉 70%–90%，而随机填报误差 `Var(e)` 却基本保留下来，信噪比骤降会让固定效应系数比 OLS 更严重地向 0 衰减。

```python
import numpy as np
import pandas as pd
from linearmodels.panel import PanelOLS

rng = np.random.default_rng(135)
N, T = 150, 8
ids = np.repeat(np.arange(N), T)
yrs = np.tile(np.arange(2016, 2016 + T), N)
alpha_i = rng.normal(0, 1.5, N)[ids]
lam_t = np.tile(np.linspace(-0.8, 1.6, T), N)  # 强上升宏观趋势
x = 0.5 * alpha_i + 0.6 * lam_t + rng.normal(0, 0.7, N * T)
y = 2.0 + 0.9 * x + alpha_i + lam_t + rng.normal(0, 0.5, N * T)

df = pd.DataFrame({"id": ids, "year": yrs, "y": y, "x": x}).set_index(["id", "year"])
twfe = PanelOLS.from_formula("y ~ x + EntityEffects + TimeEffects", data=df).fit(
    cov_type="clustered", cluster_entity=True
)
print(twfe.summary.tables[1])
print("Within R2 =", round(twfe.rsquared_within, 4))
```

等价 Stata 命令：
```stata
* 强烈推荐安装 reghdfe（ssc install reghdfe, replace）
reghdfe y x control1 control2, absorb(city_id year) vce(cluster city_id)
```

---
### 第 18 课 `【进阶精通】` 双重差分（DID）、事件研究与交错政策负权重偏倚（Callaway-Sant'Anna）
#### 核心内容

**一句话：双重差分（DID）、事件研究与交错政策负权重偏倚（Callaway。**

*（本课聚焦计量经济学视角下多期交错 DID 的 Bacon 分解与异质稳健估计量，与互联网 A/B 课程中的基础实验对比形成互补）*

经典 2×2 双重差分（DID）要求所有处理组在同一期 `t₀` 接受政策。核心识别假设是**平行趋势假设（Parallel Trends）**：假如没有这项政策，处理组与对照组的平均结果轨迹应保持同步变化。检验它站得住脚的标准武器是**事件研究法（Event Study）**：

`Yᵢₜ = αᵢ + λₜ + Σₖ≠₋₁ θₖ · 1(t − gᵢ = k) + uᵢₜ`

把政策前 1 期（`k = −1`）设为基准期丢弃，观察政策前系数 `θ₋₅, θ₋₄, θ₋₃, θ₋₂` 是否围绕 0 平稳波动且统计不显著，再看政策后 `θ₀, θ₁, θ₂…` 是否出现清晰的结构性跃迁或渐进累积效应。

- **现代 DID 革命（2018–2024）：交错试点（Staggered Adoption）为什么会搞垮 TWFE？**现实里的公共政策几乎都是分批试点的（例如 2016 年第一批城市开通高铁、2018 年第二批开通、2020 年第三批开通）。
#### 核查与边界

- Goodman-Bacon (2021) 证明：传统 TWFE 估计值本质上是所有可能 2×2 DID 子比较的加权平均，其中包含一种极其危险的**“坏对照组”——拿「已经接受政策的早处理组」去充当「晚处理组」的对照组！**

当政策效应随实施年限逐渐放大（动态异质性效应，例如高铁开通第一年效果小、第三年效果翻倍），早处理组在后期仍处于强上升斜率中，减去它甚至会让**真实全为正的政策效应被 TWFE 算成显著负数（负权重偏倚）**。

**稳健替代方案（新范式）**：
1. **Callaway & Sant'Anna (2021, CS 估计量)**：按“首次受处理年份队列 `g` × 日历年份 `t`”分别估计纯净的 **`ATT(g, t)`**，**严格只使用「从未受处理组」或「尚未受处理组」作为干净对照组**，最后再按队列权重聚合成动态事件研究曲线。
2. **Sun & Abraham (2021)**：交互加权事件研究估计量（Stata: `eventstudyinteract`）。
3. **Borusyak, Jaravel & Spiess (2024)**：插补法（Imputation, Stata: `did_imputation`）。

```python
import numpy as np
import pandas as pd
from linearmodels.panel import PanelOLS

# 模拟交错试点：早期处理组效应动态递增（第1年+1，第2年+3，第3年+5），制造坏对照组偏倚
rng = np.random.default_rng(142)
N, T = 180, 6  # years 1..6
cohorts = np.repeat([2, 4, 99], N // 3)  # 2=早批，4=晚批，99=从未处理
rows = []
for i in range(N):
    ai = rng.normal(0, 1.0)
    g = cohorts[i]
    for t in range(1, T + 1):
        treated = 1 if t >= g else 0
        tau = (1.0 + 2.0 * (t - g)) if treated else 0.0  # 动态递增真实效应，全为正！
        y = ai + 0.5 * t + tau + rng.normal(0, 0.5)
        rows.append((i, t, g, treated, tau, y))
df = pd.DataFrame(rows, columns=["id", "t", "g", "treated", "tau_true", "y"]).set_index(["id", "t"])

twfe = PanelOLS.from_formula("y ~ treated + EntityEffects + TimeEffects", data=df).fit(
    cov_type="clustered", cluster_entity=True
)
# 纯净对照组对比（只保留晚批 g=4 与从未处理 g=99，聚焦 t=3 vs t=4..6）
true_att = df.loc[df["treated"] == 1, "tau_true"].mean()
clean_att = (
    df.query("g in [4, 99]").groupby(["g", "t"])["y"].mean().unstack("t")
)
did_g4_post = (clean_att.loc[4, 4:].mean() - clean_att.loc[4, :3].mean()) - (
    clean_att.loc[99, 4:].mean() - clean_att.loc[99, :3].mean()
)
print(f"真实全样本 ATT = {true_att:.3f} | 污染 TWFE 系数 = {twfe.params['treated']:.3f} | 晚批干净 DID = {did_g4_post:.3f}")
```

等价 Stata 命令：
```stata
* Bacon 分解查看坏对照组权重
bacondecomp y treated, ddetail
* Callaway-Sant'Anna 异质稳健估计量
csdid y control1, ivar(id) time(year) gvar(first_treat) method(dripw)
csdid_estat event
csdid_plot
```

---
### 第 19 课 `【进阶精通】` 二元选择模型：LPM、Logit 与 Probit 的边际效应（AME）
#### 核心内容

**一句话：二元选择模型：LPM、Logit 与 Probit 的边际效应（AME）。**

政策与微观调研中大量因变量是 **0/1 二元选择**：企业是否出口、农户是否参加保险、居民是否就业、贷款是否违约。此时我们真正想估计的是条件概率 **`P(Y = 1 | X)`**。

三种主流模型各有优劣：

| 模型 | 形式 | 优点 | 局限与风险 |
| --- | --- | --- | --- |
| **LPM（线性概率模型）** | 直接用 OLS 拟合 0/1 | 系数直观、易加高维固定效应 | 必然异方差；预测值可能 `< 0` 或 `> 1` |
| **Logit** | Logistic 逻辑分布 CDF | 概率严格落在 `(0, 1)`，尾部分布较厚 | 原始系数不能直接读成概率变化；FE 附随偏倚 |
| **Probit** | 标准正态分布 CDF | 概率严格落在 `(0, 1)`，潜变量直觉清晰 | 同上，且需注意边际效应计算 |

- **头号解读错误：把 Logit 原始系数直接说成“概率增加 X%”！**在 Logit/Probit 中，原始系数 `β̂ⱼ` 反映的是**潜变量索引（或对数几率 Log-Odds）**的变化。 要回答“多读 1 年书，就业概率提高几个百分点？
#### 核查与边界

- ”，必须计算 **平均边际效应（AME, Average Marginal Effect）**——即先算出每个样本点处的偏导 `f(Xᵢβ̂) · β̂ⱼ`，再对全部样本取平均。

对于连续变量，经验换算上 `Logit 系数 ≈ 1.6 × Probit 系数 ≈ 4 × LPM 系数`（在 `P = 0.5` 附近）。

```python
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

rng = np.random.default_rng(155)
n = 1200
edu = rng.normal(12, 3, n)
train = rng.binomial(1, 0.4, n)
z = -3.2 + 0.22 * edu + 0.85 * train
prob = 1 / (1 + np.exp(-z))
employed = rng.binomial(1, prob)
df = pd.DataFrame({"employed": employed, "edu": edu, "train": train})

lpm = smf.ols("employed ~ edu + train", data=df).fit(cov_type="HC1")
logit = smf.logit("employed ~ edu + train", data=df).fit(disp=False, cov_type="HC1")
probit = smf.probit("employed ~ edu + train", data=df).fit(disp=False, cov_type="HC1")

print("LPM 系数:\n", lpm.params[["edu", "train"]].round(4).to_dict())
print("Logit 原始系数 (勿直读为概率!):", logit.params[["edu", "train"]].round(4).to_dict())
print("Logit AME (平均边际效应):", {k: round(v, 4) for k, v in zip(["edu", "train"], logit.get_margeff().margeff)})
print("Probit AME (平均边际效应):", {k: round(v, 4) for k, v in zip(["edu", "train"], probit.get_margeff().margeff)})
```

等价 Stata 命令：
```stata
reg employed edu train, vce(robust)
logit employed edu train, vce(robust)
margins, dydx(*)   /* 计算 AME */
```

> **面板二元模型提示**：在固定效应 Logit 中若强行加几千个个体虚拟变量，会出现**附随参数偏倚（Incidental Parameters Problem）**导致估计严重不一致！短面板下优先用 **LPM + TWFE + 聚类 SE** 作为主基准，并以 **Conditional Logit / Correlated Random Effects (CRE) Probit** 做稳健性核对。

---
### 第 20 课 `【进阶精通】` 样本选择偏倚与截断数据：Heckman 两步法与 Tobit 直觉

我们在真实社会经济数据中看到的样本，往往不是随机掉落下来的，而是**个体主动选择后留下的“幸存者”**。两个典型场景极易误导粗心的回归分析：

- **场景 A：样本自选择（Sample Selection）→ Heckman 两步法**研究“女性受教育年限对市场工资的影响”时，我们**只能观测到选择出去工作的女性工资**；全职照料家庭的女性工资是缺失的。
- 如果高学历或高潜在工资女性更容易选择就业，那么在“仅限就业者”的子样本里跑 OLS，就把“劳动参与选择机制”混进了工资方程，导致教育回报率估计有偏！

Heckman (1979) 的两步手术刀：
1. **选择方程（全样本 Probit）**：用 `P(Workᵢ = 1 | Zᵢ) = Φ(Zᵢγ)` 预测个体进入观测样本的概率，并构造**逆米尔斯比率（Inverse Mills Ratio, `λᵢ = φ(Zᵢγ̂) / Φ(Zᵢγ̂)`）**，它度量了该个体“原本不容易就业、却偏偏出现在就业样本里”的未观测能力预期。
2. **结果方程（仅观测样本 OLS）**：在主回归里加入 `λᵢ` 作为额外控制项：`Wageᵢ = Xᵢβ + ρσᵤ λᵢ + vᵢ`。如果 `λᵢ` 的系数显著不为 0，证明原样本确实存在显著选择偏倚。

- **实战底线**：Heckman 方程虽然理论上仅凭 Probit 非线性即可识别，但在实务中**必须尽量放入一个排他性约束变量（Exclusion Restriction）**——它强力影响“是否参与（第一阶段）”，但不直接决定“工资高低（第二阶段）”，例如“家中是否有 6 岁以下学龄前幼儿”（存在争议需谨慎论证）。
- 否则 `λᵢ` 与 `Xᵢ` 会高度共线，两步法反而炸掉标准误。

- **场景 B：归并/堆积截断（Censoring）→ Tobit 模型**例如家庭慈善捐款额、商业医疗保险保费、企业当年新增研发支出：很多人选择“捐 0 元”，导致因变量在左端点 **`Y = 0`** 处出现一座尖锐的堆积峰。 此时 `E[Y|X]` 是折线而非直线，直接 OLS 会系统性压低斜率。
- **Tobit 模型**利用潜变量 `Y* = Xβ + u`、`Y = max(0, Y*)` 做极大似然估计，并用正态分布同时刻画“是否超过 0”和“超过 0 后取多大值”。

*注意*：Tobit 对异方差与非正态非常敏感，涉及大量零值的出口/贸易额问题，近年经济学界更偏好使用 **PPML（Poisson Pseudo-Maximum Likelihood）**！

等价 Stata 与 Python 思路参考：
```stata
* Heckman 两步法（注意 select 方程需额外含排他变量 num_kids）
heckman ln_wage edu exp exp2, select(employed = edu exp exp2 num_kids) twostep
* Tobit 左截断回归
tobit charity_amt income age, ll(0) vce(robust)
* 现代大量零值替代方案（需 ssc install ppmlhdfe）
ppmlhdfe export_val ln_gdp dist, absorb(exporter year) cluster(pair_id)
```

---
## 阶段四：宏观与金融时间序列计量及预测评估（第 21–26 课）

### 第 21 课 `【核心必学】` 时间序列基础：平稳性、ADF 单位根检验与伪回归灾难
#### 核心内容

**一句话：时间序列基础：平稳性、ADF 单位根检验与伪回归灾难。**

跨进时间序列的世界，横截面里赖以生存的“独立同分布抽样（MLR.2）”瞬间消失了：今天的 GDP 强烈依赖昨天的 GDP，本月通胀率承接上月通胀率。而时间序列里最典型的问题是**伪回归（Spurious Regression）**。

- 如果两个序列都是**非平稳随机游走（Random Walk / I(1) 单位根过程）**——比如“1990–2024 年全国奶茶店数量”和“同期全球平均海平面高度”——即使它们在物理和经济上**毫无半毛钱关系**，只要直接拿水平值做 OLS 回归，你会惊恐地发现：`R² = 0.92`、`t = 18.4`、`P < 0.0001`！
- 因为两者都带着单调漂移的随机趋势，普通 t 统计量的渐近分布彻底发散。

**平稳性（Weak Stationarity）的三大条件**：
1. 均值不随时间变化：`E[yₜ] = μ`（常数）。
2. 方差不随时间变化：`Var(yₜ) = σ² < ∞`。
3. 自协方差只取决于时间间隔 `h`，而不取决于当前时刻 `t`：`Cov(yₜ, yₜ₋ₕ) = γₕ`。

**单位根检验双保险（ADF + KPSS）**：
- **ADF（Augmented Dickey-Fuller）检验**：原假设 **`H₀ = 存在单位根（非平稳）`**。只有 `P < 0.05` 才能拒绝原假设，认为序列平稳。
- **KPSS 检验**：原假设恰恰相反，**`H₀ = 平稳`**。把两者结合交叉判断最稳妥：ADF 拒绝且 KPSS 不拒绝 → 放心认定平稳；两者冲突 → 谨慎怀疑接近单位根或存在结构断点（Structure Break）。
#### 核查与边界

- 若水平值 `yₜ` 非平稳，但一阶差分 `Δyₜ = yₜ − yₜ₋₁` 平稳，则称 `yₜ` 为**一阶单整序列 `I(1)`**（多数 GDP、股指、汇率、CPI 指数均属此类，取对数差分即近似增速/收益率）。

```python
import numpy as np
import statsmodels.api as sm
from statsmodels.tsa.stattools import adfuller

rng = np.random.default_rng(210)
T = 200
# 两条完全独立的随机游走！
rw1 = np.cumsum(rng.normal(0.05, 1.0, T))
rw2 = np.cumsum(rng.normal(0.04, 1.0, T))

spurious = sm.OLS(rw1, sm.add_constant(rw2)).fit()
print(f"伪回归 R2 = {spurious.rsquared:.3f}, t = {spurious.tvalues[1]:.2f}, p = {spurious.pvalues[1]:.2e}")
print("rw1 水平 ADF p =", round(adfuller(rw1)[1], 4))
print("rw1 一阶差分 ADF p =", round(adfuller(np.diff(rw1))[1], 6))
diff_reg = sm.OLS(np.diff(rw1), sm.add_constant(np.diff(rw2))).fit()
print(f"差分后回归 R2 = {diff_reg.rsquared:.3f}, t = {diff_reg.tvalues[1]:.2f}, p = {diff_reg.pvalues[1]:.4f}（回归真相！）")
```

等价 Stata 命令：
```stata
dfuller rw1, lags(2) trend
dfuller D.rw1, lags(2)
kpss rw1
```

---
### 第 22 课 `【核心必学】` AR、MA、ARMA 与 ARIMA 建模：ACF/PACF 定阶与季节调整

把非平稳序列差分 `d` 次变为平稳后，如何捕捉序列自身的惯性与冲击记忆？**Box-Jenkins 方法论**给出了经典的 **`ARIMA(p, d, q)`** 家族：
- **AR(p) 自回归**：今天的变动依赖过去 `p` 期的自己（如 GDP 增速惯性）。
- **I(d) 单整差分**：先对原序列做 `d` 次差分消除随机趋势（通常 `d = 0` 或 `1`，极少用 `d ≥ 2`）。
- **MA(q) 移动平均**：今天的变动依赖过去 `q` 期的随机预测冲击（如临时供应中断后的短期反弹）。

定阶时先看两张诊断图（ACF 自相关图 / PACF 偏自相关图），再用信息准则（**AIC / BIC**，越低越好；BIC 更惩罚复杂参数防过拟合）拍板：

| 过程 | ACF 图形特征 | PACF 图形特征 |
| --- | --- | --- |
| **AR(p)** | 拖尾（指数衰减或阻尼震荡） | **`p` 阶后截尾**（迅速落入置信带内） |
| **MA(q)** | **`q` 阶后截尾** | 拖尾 |
| **ARMA(p, q)** | 拖尾 | 拖尾（配合 AIC/BIC 网格搜索） |

#### 注意季节性（Seasonality）

- 零售额每逢春节和双十一暴涨、发电量每逢盛夏隆冬冲高。 如果直接把月度原值丢进普通 ARIMA，模型会把季节性错认成长期惯性。 标准做法是加入季节性项形成 **`SARIMA(p, d, q)(P, D, Q)ₛ`**（月度 `s = 12`，季度 `s = 4`），或先用 X-13ARIMA-SEATS 做官方口径季节调整。
- 最后必须做残差白噪声检验（**Ljung-Box Q 检验**）：若残差仍显著自相关（`P < 0.05`），说明序列里还剩没被模型榨干的可预测结构。

```python
import numpy as np
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.stats.diagnostic import acorr_ljungbox

rng = np.random.default_rng(222)
T = 240
e = rng.normal(0, 1.0, T)
y = np.zeros(T)
for t in range(1, T):
    y[t] = 0.65 * y[t - 1] + e[t] + 0.35 * e[t - 1]  # 真实 ARMA(1,1)

fit = ARIMA(y, order=(1, 0, 1)).fit()
print(f"AIC={fit.aic:.1f}, BIC={fit.bic:.1f}, ar1={fit.arparams[0]:.3f}, ma1={fit.maparams[0]:.3f}")
lb = acorr_ljungbox(fit.resid, lags=[10], return_df=True)
print("残差 Ljung-Box Q(10) p =", round(float(lb["lb_pvalue"].iloc[0]), 4))
```

等价 Stata 命令：
```stata
ac y
pac y
arima y, arima(1,0,1)
estat ic
wntestq resid, lags(10)
```

---
### 第 23 课 `【进阶精通】` 向量自回归（VAR）、脉冲响应（IRF）与格兰杰“因果”迷思
#### 核心内容

**一句话：向量自回归（VAR）、脉冲响应（IRF）与格兰杰“因果”迷思。**

宏观经济里没有孤岛：央行加息会影响通胀和失业率，而通胀回落又会反过来促使央行调整利率。**Sims (1980)** 提出的 **向量自回归（VAR, Vector Autoregression）** 干脆放弃人为强加谁是外生谁是内生，让系统里的所有平稳变量**彼此互为滞后解释变量**：

`Yₜ = c + A₁Yₜ₋₁ + A₂Yₜ₋₂ + … + AₚYₜ₋ₚ + εₜ`

**如何解读 VAR 的核心产出——脉冲响应函数（IRF）？**
由于 `A₁, …, Aₚ` 几十个回归系数彼此纠缠，单看某个系数的正负和星号毫无意义。实证宏观研究永远看两张图：
1. **脉冲响应函数（IRF）**：给货币政策利率一个标准差的正向意外冲击，追踪未来 1–12 个季度通胀与产出如何起伏、何时触底、多久收敛归零（务必带 90% 或 95% 置信区间带）。
2. **方差分解（FEVD）**：评估未来 `h` 步预测误差中，有多少百分比是由自身冲击解释、多少是由利率或油价冲击解释。

*技术关键点*：正交化 IRF（Cholesky 分解）对**变量的排列顺序非常敏感**！约定俗成把当期最外生、反应最慢的变量排在前面（例如：GDP → 通胀 → 政策利率），并务必调换顺序检验结论是否稳健。

- **戳破最大文字陷阱：格兰杰“因果检验”（Granger Causality）根本不是因果！**很多人看到 Stata 或 Python 吐出一句 `X Granger-causes Y (p = 0.002)` 就兴冲冲地在论文里写“证明了 X 是 Y 的原因”。 大错特错！
- 格兰杰检验的本质只是**“预测领先性”**：在控制了 `Y` 自身历史之后，加入 `X` 的历史值能否显著提升对未来 `Y` 的预测精度？
#### 核查与边界

- 经典反例：每年 11 月圣诞贺卡销量都高度“格兰杰引起”12 月零售额暴涨——但显然不是贺卡制造了圣诞节，而是两者都在预期同一个未来事件。

```python
import numpy as np
import pandas as pd
from statsmodels.tsa.api import VAR

rng = np.random.default_rng(233)
T = 220
x = np.zeros(T)
y = np.zeros(T)
for t in range(1, T):
    x[t] = 0.5 * x[t - 1] + rng.normal(0, 1.0)
    y[t] = 0.4 * y[t - 1] + 0.55 * x[t - 1] + rng.normal(0, 1.0)

df = pd.DataFrame({"x": x, "y": y})
model = VAR(df)
res = model.fit(maxlags=4, ic="bic")
print("BIC 选择滞后阶数:", res.k_ar)
print("格兰杰预测领先检验 (x -> y) p =", round(res.test_causality("y", ["x"]).pvalue, 6))
irf = res.irf(6)
print("x 冲击对 y 的第 1–4 期响应:", np.round(irf.irfs[1:5, 1, 0], 3))
```

等价 Stata 命令：
```stata
varsoc x y, maxlag(6)
var x y, lags(1/2)
vargranger
irf create m1, set(myirf) step(12) replace
irf graph oirf, impulse(x) response(y)
```

---
### 第 24 课 `【进阶精通】` 协整（Cointegration）与误差修正模型（ECM）
#### 核心内容

**一句话：协整（Cointegration）与误差修正模型（ECM）。**

- 既然第 21 课说非平稳 `I(1)` 序列不能直接做水平回归，必须先差分；那问题来了——**一阶差分会把变量之间长达几十年的“长期均衡关系”一起砍掉！** 例如居民消费 `C` 和可支配收入 `Y`、短期利率与长期利率、现货价格与期货价格，它们各自都在漫无目的地漂移（像一个醉汉和一条狗），但**两者的距离却始终拴在一根固定长度的绳子范围内**。

这就是 **Engle & Granger (1987)** 诺贝尔奖级贡献——**协整（Cointegration）**：如果两个或多个 `I(1)` 序列的某个线性组合 `eₜ = Yₜ − β₀ − β₁Xₜ` 居然是**平稳的 `I(0)`**，我们就说它们之间存在协整关系（长期均衡锚点）。

**两种标准检验方法**：
- **Engle-Granger 两步法**（适合双变量）：先对水平值跑 OLS 拿残差 `eₜ`，再对 `eₜ` 做 ADF 检验——*注意*：必须使用更严格的 Engle-Granger 专用临界值（比普通 ADF 负得更多），因为 `β̂` 是从同一批样本里凑出来的。
#### 核查与边界

- **Johansen 迹检验与最大特征值检验**（适合 3 个及以上变量）：可一次检验系统内存在 `r` 个协整向量，并顺势拟合向量误差修正模型（VECM）。

**误差修正模型（ECM, Error Correction Model）的经济学诗意**：一旦确认协整存在，就可以把长期锚点和短期波动优雅地缝合在一行方程里：

`ΔYₜ = α + γ · (Yₜ₋₁ − β̂₀ − β̂₁Xₜ₋₁) + δ · ΔXₜ + uₜ`

其中 **`γ`** 是**误差修正速度系数（Adjustment Speed）**，符号通常必须**显著为负（`−1 < γ < 0`）**！例如 `γ = −0.25` 表示：如果上一期消费意外跑得比长期均衡水平高出 100 元，本期就会被均衡拉力往回纠正 25 元。

```python
import numpy as np
from statsmodels.tsa.stattools import coint
import statsmodels.api as sm

rng = np.random.default_rng(244)
T = 250
x = np.cumsum(rng.normal(0.02, 1.0, T))
# 构造与 x 长期绑定的协整序列 y（真实长期斜率 = 1.5，均衡回归速度 = -0.3）
y = np.zeros(T)
y[0] = 1.5 * x[0]
for t in range(1, T):
    ect = y[t - 1] - 1.5 * x[t - 1]
    y[t] = y[t - 1] - 0.30 * ect + 1.5 * (x[t] - x[t - 1]) + rng.normal(0, 0.5)

stat, pval, _ = coint(y, x)
print(f"Engle-Granger 协整检验 stat={stat:.2f}, p={pval:.5f}（拒绝无协整！）")
ols_lr = sm.OLS(y, sm.add_constant(x)).fit()
ect_lag = ols_lr.resid[:-1]
dy, dx = np.diff(y), np.diff(x)
ecm = sm.OLS(dy, sm.add_constant(np.column_stack([ect_lag, dx]))).fit()
print(f"长期均衡斜率 ≈ {ols_lr.params[1]:.3f} | 短期弹性 ≈ {ecm.params[2]:.3f} | 误差修正 γ ≈ {ecm.params[1]:.3f}")
```

等价 Stata 命令：
```stata
vecrank y x, trend(constant) lags(2)
vec y x, trend(constant) rank(1) lags(2)
```

---
### 第 25 课 `【进阶精通】` 波动率聚集与 ARCH/GARCH 直觉：刻画宏观与金融风险

- 前面所有的回归都默认误差项的方差是静态的，但在汇率、大宗商品、主权债利差和宏观风险指数里，有一条铁律叫做**波动率聚集（Volatility Clustering）**——剧烈震荡的日子紧跟着剧烈震荡，风平浪静的时期紧跟着风平浪静。
- 这并不意味着收益率本身能被精准预测（均值接近零），而是**“风险的大小（条件方差 `σₜ²`）高度可预测”**。

**Engle (1982) 的 ARCH(q) 与 Bollerslev (1986) 的 GARCH(1, 1)** 把条件方差写成动态演进方程：

`σₜ² = ω + α · εₜ₋₁² + β · σₜ₋₁²`

三个参数读出全部直觉（要求 `ω > 0, α ≥ 0, β ≥ 0` 且 `α + β < 1` 以保证方差平稳）：
- **`α`（短期冲击敏感度）**：昨天突发一只黑天鹅，今天的预期波动率马上跳升多少？
- **`β`（波动率持续性/惯性）**：昨天的恐慌情绪有多少会延续到今天？
- **`α + β`** 越接近 1（金融市场常见 0.94–0.99），意味着一次冲击带来的动荡**半衰期**越长，长期无条件方差为 `ω / (1 − α − β)`。

**实用边界提醒**：GARCH 擅长刻画宏观/能源/汇率风险带、压力测试情景与政策公告前后的不确定性溢价；若有人宣称“我用 GARCH(1,1) 预测明天涨跌稳赚不赔”，可以直接笑一笑走开——它建模的是**二阶矩（波动幅）**，不是一阶矩（方向），且绝不构成任何交易建议。

```python
import numpy as np
# 安装：pip install arch
# 此处纯 numpy 模拟 GARCH(1,1) 序列并直观验证“收益率无自相关、平方收益率强自相关”
rng = np.random.default_rng(255)
T = 500
omega, alpha, beta = 0.05, 0.14, 0.80
eps, sig2 = np.zeros(T), np.ones(T)
for t in range(1, T):
    sig2[t] = omega + alpha * (eps[t - 1] ** 2) + beta * sig2[t - 1]
    eps[t] = np.sqrt(sig2[t]) * rng.normal()

corr_r = np.corrcoef(eps[:-1], eps[1:])[0, 1]
corr_r2 = np.corrcoef(eps[:-1] ** 2, eps[1:] ** 2)[0, 1]
print(f"收益一阶自相关 = {corr_r:.3f}（近乎白噪声）| 平方收益自相关 = {corr_r2:.3f}（强烈波动率聚集！）")
print("理论长期无条件方差 =", round(omega / (1 - alpha - beta), 3))
```


等价 Python `arch` 库与 Stata 命令：
```stata
arch r_series, arch(1) garch(1)
predict cond_var, variance
```

（Python 中调用 `arch.arch_model(r_series, vol='Garch', p=1, q=1).fit()` 即可一键估计）

---

### 第 26 课 `【核心必学】` 时间序列预测评估铁律：滚动起源交叉验证与 Diebold-Mariano 检验
#### 核心内容

**一句话：时间序列预测评估铁律：滚动起源交叉验证与 Diebold-Mariano 检验。**

- 在时间序列领域，**最致命的低级错误就是把机器学习的“随机 K 折交叉验证（Random K-Fold CV）”搬过来评估宏观预测！** 如果随机把 2023 年 7 月留作验证集、用 2023 年 6 月和 2023 年 8 月去训练预测它，相当于**拿着明天的报纸猜今天的收盘价（严重未来数据泄漏）**，算出的样本外 `R²` 虚高，一到真实上线就当场阵亡。

正确的评估纪律只有一条——**严格尊重时间箭头**：
- **扩窗滚动（Expanding Window / Rolling-Origin CV）**：先用 `[1, t₀]` 训练预测 `t₀+h`；再扩到 `[1, t₀+1]` 训练预测 `t₀+1+h`……一路滚动至样本末端。
- **固定滑窗（Rolling Window）**：只保留最近 `W` 期（例如过去 60 个月），当怀疑经济体制发生结构突变时，丢弃太久远的陈旧制度数据往往更准。

**常用预测损失指标与基准比较**：
- **RMSE**：对大错惩罚更重；**MAE**：对异常冲击更稳健；**永远和“朴素随机游走/均值基准”对比**！如果复杂的 VAR 预测 3 个月通胀的 RMSE 还打不过“直接猜等于上个月”，那复杂模型毫无实用价值。
#### 核查与边界

- **Diebold-Mariano (DM) 检验**：两个模型算出 `RMSE_A = 0.42` 和 `RMSE_B = 0.45`，到底是 A 真更强还是碰巧？计算两者每期损失差 `dₜ = e_A,t² − e_B,t²` 并用 Newey-West HAC 方差构造检验统计量，才能判定预测精度差异是否统计显著。

```python
import numpy as np
from statsmodels.tsa.arima.model import ARIMA

rng = np.random.default_rng(266)
T = 160
y = np.zeros(T)
for t in range(1, T):
    y[t] = 0.6 * y[t - 1] + rng.normal(0, 1.0)

# 扩窗 1 步滚动预测：对比 AR(1) 与 朴素持续基准 (y_hat = y_{t-1})
start = 100
err_ar, err_rw = [], []
for t in range(start, T):
    train = y[:t]
    pred_ar = ARIMA(train, order=(1, 0, 0)).fit().forecast(1)[0]
    pred_rw = train[-1]
    err_ar.append(y[t] - pred_ar)
    err_rw.append(y[t] - pred_rw)

err_ar, err_rw = np.array(err_ar), np.array(err_rw)
print(f"AR(1) 滚动 RMSE={np.sqrt(np.mean(err_ar**2)):.3f}, MAE={np.mean(np.abs(err_ar)):.3f}")
print(f"朴素基准   RMSE={np.sqrt(np.mean(err_rw**2)):.3f}, MAE={np.mean(np.abs(err_rw)):.3f}")
# 简易 DM 差值检验（1 步提前下可用样本均值/SE 近似）
d = err_ar ** 2 - err_rw ** 2
dm_t = d.mean() / (d.std(ddof=1) / np.sqrt(len(d)))
print(f"损失差均值 d̄={d.mean():.3f}, DM t 近似={dm_t:.2f}")
```

---
## 阶段五：产业组织、政策评估、论文复现与综合实战（第 27–32 课）

### 第 27 课 `【进阶精通】` 产业组织与“结构估计 vs 简约式”双轨思维

迈入高级应用经济学与反垄断/产业政策领域，你会反复听到一场持续了三十年的学术辩论：**简约式（Reduced-Form）** 与 **结构式（Structural Estimation）** 到底谁更强？

| 维度 | 简约式（DID / RDD / IV） | 结构式（BLP 需求 / 博弈均衡） |
| --- | --- | --- |
| 核心优势 | 假设透明、识别干净、少依赖强函数形式 | **可做反事实模拟（从未发生过的新政策）** |
| 主要短板 | 外部效度有限，难以回答“税率翻倍会怎样” | 假设繁重、黑箱感强，模型设定错则全盘歪 |
| 经典问题 | “某城 2018 年限购令让成交量降了多少？” | “若允许 A、B 两大航司合并，票价会涨几成？” |
| 代表应用 | 劳动经济、公共财政、发展经济政策评估 | 反垄断合并审查、平台定价、拍卖与规制设计 |

- **卢卡斯批判（Lucas Critique）**：宏观与产业政策一旦大幅改动，企业和消费者会重新优化自己的预期与行为规则，从历史旧制度下拟合出来的简约式相关系数可能当场失灵！
- 这就是为什么司法部反垄断局审查两家企业合并时，必须借助结构化的离散选择需求模型（如 Multinomial Logit / **BLP**）去估算出消费者的价格弹性与品牌替代率，再把合并后的定价均衡方程解出来，预测消费者剩余损失。

**最顶级的实证研究正在融合两者**：用**外生自然实验 / IV（简约式的严谨识别）**来锚定结构模型里最关键的少数弹性参数，再用**结构均衡模型**去做严谨的反事实政策推演与福利边界分析。

---
### 第 28 课 `【核心必学】` 公共政策成本收益分析（CBA）：社会贴现率、无谓损失与分配公平
#### 核心内容

**一句话：跑出一个“显著的因果效应 β̂₁”仅仅完成了政策评估的一半。**

跑出一个“显著的因果效应 `β̂₁`”仅仅完成了政策评估的一半！政府预算永远是有限的，决策者真正要问的终极问题是：**“这项政策到底值不值得花纳税人的钱去做？谁是受益者，谁在默默买单？”** 这就是**成本收益分析（Cost-Benefit Analysis, CBA）**。

> 🖼️ **配图占位（P-550）**：`assets/illustrations/econometrics-applied-economics-policy-course/03-panel-fe-policy-cba.webp`（16:9）—— 面板个体时间固定效应去噪与公共政策成本收益评估天平图。

一个站得住脚的政策 CBA 框架必须算清三本账：

**1. 净现值（NPV）与社会贴现率（Social Discount Rate, `r`）**基建与环保政策往往“前期砸重金、未来 30 年慢慢收益”。净现值公式：

`NPV = Σ (Bₜ − Cₜ) / (1 + r)ᵗ`

#### 核查与边界

- **贴现率 `r` 的微小变动足以反转气候政策的生死结论！** 例如一项 50 年后避免 1,000 亿元灾害的碳减排投资，用 `r = 7%` 折现今天只值 **34 亿元**，用 `r = 2%` 折现却高达 **372 亿元**（整整 11 倍）。 因此，任何负责任的 CBA 报告都必须做 **`r ∈ {2%, 3%, 5%, 7%}` 多档敏感性矩阵**。

**2. 公共资金边际成本（MCPF）与无谓损失（Deadweight Loss, DWL）**政府花的 1 亿元补贴并不是天上掉下来的，它来自征税，而征税扭曲价格与劳动激励会产生额外效率损耗。**哈伯格三角形（Harberger Triangle）**给出税率/扭曲引起的无谓损失近似公式：

`DWL ≈ ½ × t² × |ε| × P × Q`

注意平方项 `t²`：**税率翻倍，无谓损失翻四倍！** 而 **资金边际公共成本（MVPF, Hendren & Sprung-Keyser 2020）** 将这一思想统一为可跨政策横比的核心指标：

`MVPF = 受益者支付意愿 (WTP) / 政府净财政成本`

若某项教育补贴的 `MVPF = 2.8`，意味着财政每净掏 1 元钱，就能为社会创造 2.8 元福利；若某项补贴长期税收回流大于支出，MVPF 甚至为 `∞`。

**3. 效率之外的分配公平（Distributional Equity）**总净收益为正，不代表每个群体都在变好！例如碳税在总体效率上极佳，但低收入家庭能源支出占比更高，具备“累退性（Regressive）”。规范的政策评估必须按收入五分位/地区分别列出受损与受益群体，并讨论是否搭配转移支付对冲。

```python
import numpy as np

# 示例：评估一项初期投资 120 亿、第 1–20 年每年产生 11 亿综合社会效益的公共项目
cost0 = 120.0
annual_benefit = 11.0
years = np.arange(1, 21)

for r in [0.02, 0.03, 0.05, 0.07]:
    npv = -cost0 + np.sum(annual_benefit / ((1 + r) ** years))
    print(f"社会贴现率 r={r*100:.0f}% -> NPV = {npv:+.1f} 亿元 ({'通过' if npv > 0 else '亏损'})")

# 哈伯格三角形：税率从 10% 升至 20% 时的无谓损失倍数
t1, t2, eps, base_pq = 0.10, 0.20, 0.8, 1000.0
dwl1 = 0.5 * (t1 ** 2) * eps * base_pq
dwl2 = 0.5 * (t2 ** 2) * eps * base_pq
print(f"DWL(10%)={dwl1:.1f} vs DWL(20%)={dwl2:.1f}（放大 {dwl2/dwl1:.1f} 倍！）")
```

---
### 第 29 课 `【核心必学】` 精读与复现顶刊实证论文：稳健性、安慰剂与 Oster 边界
#### 核心内容

**一句话：精读与复现顶刊实证论文：稳健性、安慰剂与 Oster 边界。**

在学术界与顶尖智库里，“会跑回归”只是入门券，**能像审稿人一样拆解并复现一篇实证论文**才是分水岭。遇到一篇声称发现重大因果规律的论文，用这套“五维验真术”逐关盘问：

1. **变量与样本稳健性（Robustness）**：换用核心指标的替代口径、把 1%/99% 缩尾改成 5%/95%、剔除直辖市或极端危机年份、更换聚类层级，核心系数是否保持**方向一致且量级稳定**？
2. **安慰剂检验（Placebo Tests）**：
   - *时间安慰剂*：把政策实施年份人为提前 3 年，效应是否回归 0？
   - *空间/随机置换安慰剂*：把处理组身份随机洗牌 500 次并重跑回归，真实系数是否稳稳落在伪系数分布的极端尾部（前 1%–5%）？
3. **Oster (2019) 未观测遗漏变量边界**：面对“你还是可能漏掉了某个神秘变量 `Z`”的审稿灵魂拷问，Oster 通过对比**无控制短回归 `(β̃, R̃²)` 与加控制长回归 `(β̂, R²)` 的移动比例**，给出两个核心数：
   - **`δ*`**：假设 `R_max = min(1.3 × R², 1.0)`，未观测变量与核心变量的选择强度得是已观测控制变量的多少倍，才能把你的系数彻底拉到 0？**`δ* > 1` 通常被视为比较稳健**。
   - **调整后系数边界 `β*`**：如果 `[β̂, β*]` 区间不包含 0，则结论不易被遗漏混杂推翻。
4. **机制检验（Mechanisms）**：不要满足于“政策有效”，要沿着经济学逻辑去检验中间渠道（如高铁开通是否确实先拉动了城际客流与专利合作，再体现为服务业工资上涨）。
5. **诚实排查 P-hacking 痕迹**：注意观察 `t` 值分布是否恰好在 **`1.96–2.05`**（`P = 0.04–0.05`）处扎堆，或者核心表格一遇到稳健性检查就神秘失踪。

```python
import numpy as np

# 简化 Oster (2019) 近似边界公式演示（常见教学近似：R_max = 1.3 * R_long）
def oster_approx(b_short, r_short, b_long, r_long, r_max=None):
    if r_max is None:
        r_max = min(1.3 * r_long, 1.0)
    # 近似 β*(δ=1) = β_long - (β_short - β_long) * (R_max - R_long) / (R_long - R_short)
    denom = r_long - r_short
    if denom <= 0:
        return None, None
    b_star = b_long - (b_short - b_long) * (r_max - r_long) / denom
    # δ* 使 β*=0 所需的比例
    delta_star = (b_long * denom) / ((b_short - b_long) * (r_max - r_long))
    return round(b_star, 4), round(delta_star, 2)

b_s, r_s, b_l, r_l = 0.104, 0.168, 0.078, 0.319
b_star, delta_star = oster_approx(b_s, r_s, b_l, r_l)
print(f"Oster 边界区间: [{b_star}, {b_l}] | 拉归零所需 δ* = {delta_star}")
```

等价 Stata 命令：
```stata
* 安装：ssc install psacalc, replace
psacalc beta edu, rmax(0.415)
psacalc delta edu, rmax(0.415)
```

---
### 第 30 课 `【核心必学】` 可复现计量研究工作流：数据字典、清洗日志与局限披露

*AEA（美国经济学会）、AER* 等顶刊早已设立专门的 **Data Editor** 强制审核复现包（Replication Package）。不论你是写学位论文、做智库政策简报，还是在企业交研究报告，**不能从原始只读文件一键重跑出每张表每张图的研究，都没有合格交付！**

推荐采用极简清晰的四目录工程结构：
- `01_raw/`：**绝对只读**，存放原始下载数据及来源网址、下载日期、MD5 校验值。
- `02_code/`：按数字顺序命名的脚本（`01_clean.py` → `02_merge.py` → `03_tables.py` → `04_figures.py`），加一个 `run_all` 主入口。
- `03_clean/`：脚本自动生成的中间分析宽表，禁止人工用 Excel 点改覆盖。
- `04_output/`：自动导出的 LaTeX/CSV 回归表、高分辨率图与 `README.md` 复现说明。

**三份不可省略的透明度资产**：
1. **变量字典（Codebook）**：逐列记录原始变量名、计算公式、单位（元 vs 万元！当期价 vs 2015 年不变价）、缺失值编码（谨防 `-999` 或 `9999` 被当真值算进均值）。
2. **样本流失日志（Sample Waterfall）**：从原始 50,000 行出发，明确写清“剔除金融业 −2,100 行 → 剔除缺失核心变量 −1,450 行 → 保留连续 5 期面板 −3,200 行 → 最终 `N = 43,250`”。
3. **诚实的局限性披露段（Limitations）**：不要在报告末尾假装自己的设计无懈可击。坦荡写明：工具变量可能存在的微弱排他性争议、样本仅覆盖规模以上工业企业、外推至中小微企业须打折——**透明披露弱点反而会让资深审稿人和决策者对你倍增信任。**

---

### 第 31 课 `【进阶精通】` 端到端政策评估综合案例：城市高速铁路开通的面板评估
#### 核心内容

**一句话：端到端政策评估综合案例：城市高速铁路开通的面板评估。**

把前三十课串联成一次完整的真实风格政策评估闭环：**“地级市开通高铁对第二产业与服务业就业增长及土地财政的影响有多大？”**

**第一步：制度背景与内生性诊断**高铁站点并非掷骰子随机分配——经济更发达、政治级别更高、人口更稠密的城市更容易先通高铁（**反向因果 + 遗漏变量**）！因此简单的“已开通 vs 未开通”对比严重高估高铁红利。

**第二步：确定双轨识别方案**
- **主方案（交错面板 DID + 事件研究）**：收集 260 个非副省级地级市 2005–2019 年面板，剔除省会与直辖市（节点必经城市，内生性极强），使用 **Callaway-Sant'Anna** 估计量与 `city` 层级聚类 SE，检验开通前 4 期 `θ₋₄…θ₋₂ ≈ 0`。
- **交叉稳健性（历史铁路线 IV）**：借鉴经典地理交通文献，以 **1962 年历史铁路干线连接度 × 国家规划期时间虚拟变量**作为工具变量，剥离当代经济繁荣对选线的反作用，并核查一阶段有效 `F > 23`。

**第三步：完整 Python 模拟复现（交错面板 + TWFE 对比 + 成本收益粗算）**

```python
import numpy as np
import pandas as pd
from linearmodels.panel import PanelOLS

rng = np.random.default_rng(311)
n_city, years = 120, np.arange(2010, 2020)
rows = []
for c in range(n_city):
    # 模拟 3 组：2014 开通 (40城)、2016 开通 (40城)、从未开通 (40城)
    g = 2014 if c < 40 else (2016 if c < 80 else 9999)
    alpha_c = rng.normal(0.0, 0.35) + (0.45 if g == 2014 else (0.18 if g == 2016 else 0.0))
    for y in years:
        hsr = 1 if y >= g else 0
        # 真实高铁效应：第 0 年 +0.03，此后每年递增 0.02（服务业就业对数增幅）
        eff = (0.03 + 0.02 * (y - g)) if hsr else 0.0
        ln_emp = 4.2 + alpha_c + 0.04 * (y - 2010) + eff + rng.normal(0, 0.05)
        rows.append((c, y, g, hsr, eff, ln_emp))

df = pd.DataFrame(rows, columns=["city", "year", "g", "hsr", "eff_true", "ln_emp"]).set_index(["city", "year"])
twfe = PanelOLS.from_formula("ln_emp ~ hsr + EntityEffects + TimeEffects", data=df).fit(
    cov_type="clustered", cluster_entity=True
)
# 纯净对照组 2x2 核对（g=2016 vs never, 2015 -> 2016..2019）
sub = df.query("g in [2016, 9999]").groupby(["g", "year"])["ln_emp"].mean().unstack("year")
clean_did = (sub.loc[2016, 2016:].mean() - sub.loc[2016, :2015].mean()) - (
    sub.loc[9999, 2016:].mean() - sub.loc[9999, :2015].mean()
)
# 安慰剂：仅在从未受影响的政策前区间 2010..2013 检查早批 vs 晚批是否有先导趋势
pre = df.query("year <= 2013 and g in [2014, 9999]").groupby(["g", "year"])["ln_emp"].mean().unstack("year")
pre_diff = (pre.loc[2014, 2013] - pre.loc[2014, 2010]) - (pre.loc[9999, 2013] - pre.loc[9999, 2010])

print(f"真实全样本平均效应 = {df.loc[df['hsr']==1, 'eff_true'].mean():.4f}")
print(f"TWFE 估计效应      = {twfe.params['hsr']:.4f} (Cluster SE={twfe.std_errors['hsr']:.4f})")
print(f"干净 2016 队列 DID = {clean_did:.4f} | 真实 2016 队列效应 = {df.loc[(df['g']==2016)&(df['hsr']==1), 'eff_true'].mean():.4f}")
print(f"事前平行趋势检验 (2010->2013 差值) = {pre_diff:+.4f}（接近 0 则平行趋势可信）")
```

- **第四步：政策解释与 CBA 警示**即使验证了高铁对地级市服务业就业有 `+6%` 左右的正向拉动，切记把**空间再分配（虹吸效应）**与**全国净增量**区分开！ 很多时候沿线中小站点的客流增长可能伴随着非沿线县城的萎缩。
#### 核查与边界

- 同时必须核算动辄每公里数亿元的建设成本、年化运营亏损、社会贴现率（3% vs 7%）与地方债务可持续性，这才是超越单篇回归表的完整政策分析水准。

---
### 第 32 课 `【求职考证】` 计量经济学、政策分析师与经济学博士申请高频面试 10 题
#### 核心内容

**一句话：计量经济学、政策分析师与经济学博士申请高频面试 10 题。**

以下 10 道题目高度浓缩了央行/监管智库、顶尖高校经管保研/申博、互联网经济学家（Economist）以及咨询宏观组最常追问的核心考点。建议先独立口述答案，再点开参考解析对照查漏补缺。

<details>
<summary>第 1 题：在多元回归里，为什么“加了一个高度相关但真的影响 Y 的控制变量”，虽然 VIF 涨到了 15，通常也不能随便删掉它？</summary>

**参考解析**：不完全多重共线性不违背 MLR.1–MLR.5，OLS 依然无偏且一致，只是标准误被 `√VIF` 放大；但如果盲目删掉真正影响 `Y` 的变量，会立刻破坏零条件均值假设并制造致命的遗漏变量偏倚（OVB）。只要核心解释变量自身的 VIF 不夸张、标准误精度可接受，控制变量间高 VIF 完全无害。

</details>

<details>
<summary>第 2 题：请用最通俗的三句话解释 Frisch-Waugh-Lovell（FWL）偏出定理，并说明它在面板固定效应中的意义。</summary>

- **参考解析**：① 把解释变量 `X₁` 对控制变量 `W` 回归并取残差 `X̃₁`；② 把 `Y` 对 `W` 回归并取残差 `Ỹ`；③ 用 `Ỹ` 对 `X̃₁` 做一元回归，所得斜率与全多元回归的 `β̂₁` 完全相等。 在面板固定效应中，`W` 就是成千上万个个体/年份虚拟变量，FWL 让我们只需分别减去个体均值（去噪投影），无需显式生成巨大哑变量矩阵。

</details>

<details>
<summary>第 3 题：Log-Level 模型里虚拟变量 D 的系数是 β̂ = −0.35，能不能说“Y 平均下降了 35%”？</summary>

**参考解析**：不能！大系数时近似公式 `100·β̂%` 会严重失真。精确百分比变化为 **`exp(−0.35) − 1 ≈ −29.5%`**。只有在 `|β̂| < 0.15` 的小变动区间，近似值才比较接近精确值。

</details>

<details>
<summary>第 4 题：异方差和内生性各破坏了 OLS 的哪条假设？分别导致什么后果，怎么修补？</summary>

- **参考解析**：① **异方差**破坏 MLR.5（同方差），**不破坏无偏性与一致性**，但经典标准误、t 值和 P 值失真；修补方式是默认使用 `HC1` / `HC3` 稳健标准误（面板用聚类 SE）。
- ② **内生性**破坏 MLR.4（零条件均值 `E[u|X]=0`），导致 `β̂` **有偏且不一致**（加再多样本也没用）；修补必须依赖外生识别策略（IV/2SLS、FE、DID、RDD、自然实验）。

</details>

<details>
<summary>第 5 题：如果一个工具变量 Z 的一阶段 F 统计量只有 4.2，但二阶段回归 P = 0.01，你会采信这个结果吗？为什么？</summary>

- **参考解析**：绝不采信！ 这属于典型的**弱工具变量陷阱**。 当一阶段关联极弱时，即使存在微乎其微的排他性偏离，也会被极小的一阶段系数无限放大，而且常规 2SLS 渐近标准误和 P 值严重失真（假显著高发）。
- 必须更换更强外生工具变量、补充有效 F 检验（目标 `> 10`，严格 `> 23`）或改报对弱工具稳健的 Anderson-Rubin 置信区间。

</details>

<details>
<summary>第 6 题：什么是“解释变量测量误差导致的衰减偏倚”？为什么个体固定效应有时会把它放大？</summary>

- **参考解析**：当解释变量存在经典随机测量误差 `X = X* + e` 时，OLS 斜率会被乘以信噪比 `Var(X*) / [Var(X*) + Var(e)] < 1`，系统性地向零收缩。
- 引入个体固定效应去均值后，跨个体恒定的真实信号 `Var(X*)` 大幅减少，而短期随机填报噪声 `Var(e)` 占比相对飙升，导致信噪比进一步恶化、系数衰减更剧烈。

</details>

<details>
<summary>第 7 题：同样是交错试点政策，为什么现代顶刊不再接受单纯的 TWFE 回归？推荐怎么改？</summary>

- **参考解析**：Goodman-Bacon (2021) 证明交错 TWFE 中混杂了“拿早处理组充当晚处理组对照组”的坏比较；一旦政策效应随时间动态递增或跨队列异质，负权重可能把全部为正的真实效应扭曲成零甚至显著为负。
- 建议改用 **Callaway-Sant'Anna (`csdid`)**、**Sun-Abraham (`eventstudyinteract`)** 或 **Borusyak et al. (`did_imputation`)**，只用从未/尚未处理组做干净对比并绘事件研究图。

</details>

<details>
<summary>第 8 题：在面板政策评估中，为什么“省份层面出台的政策，只开 HC1 稳健 SE 不够，必须按省份聚类”？如果只有 10 个省份怎么办？</summary>

- **参考解析**：同一省份内的企业或城市共享宏观冲击与政策执行力度，存在强组内正相关；忽略聚类会让 software 误判有效独立样本量，Moulton 因子导致标准误成倍缩水、假阳性率飙升至 40%+。 聚类层级应至少对齐政策分配层级。
- 若独立聚类数 `G < 30`（如仅 10 个省），常规聚类 SE 仍可能偏小，须采用 **Wild Cluster Bootstrap**（如 `boottest`）。

</details>

<details>
<summary>第 9 题：时间序列中“两个序列存在格兰杰因果关系”是否证明 X 导致了 Y？那协整和伪回归又有什么本质区别？</summary>

- **参考解析**：格兰杰检验仅检验 **X 的过去值是否能显著提升对未来 Y 的预测精度（预测领先性）**，绝不等同于结构因果（反例：圣诞贺卡提前大卖“格兰杰预测”年底消费暴增）。
- 伪回归是两个独立 `I(1)` 序列因共含随机趋势而产生虚假高 `R²` 与 `t` 值，残差仍是非平稳 `I(1)`；协整则是它们的某个线性组合残差恰好回归为**平稳 `I(0)`**，反映真实的长期均衡约束，并可建立误差修正模型（ECM）。

</details>

<details>
<summary>第 10 题：为什么绝不能用机器学习的“随机 K 折交叉验证”来评价宏观通胀预测模型？</summary>

- **参考解析**：宏观时间序列高度自相关，随机 K 折会用未来月份（`t+1, t+2`）的数据去训练并预测过去月份（`t`），造成灾难性的前瞻数据泄漏，严重高估模型样本外能力。
#### 核查与边界

- 正确方法必须严格遵循时间顺序，采用**扩窗（Expanding Window）或固定滑窗（Rolling-Origin CV）**，并与朴素基准（随机游走/历史均值）做 **Diebold-Mariano 损失差检验**。

</details>

---
#### 毕业最小交付（1 个能拿出手的作品）

**模拟场景（虚构）**：100个城市2015—2024年面板数据，50个城市2021年最低工资上调8%，观察青年就业率。

**交付骨架**：`Y=β·(Treat×Post)+控制项+城市FE+年份FE`；报告事件研究图、城市聚类稳健SE与剔除异常年份结果。

**3条红线**：①平行趋势不能只看均值；②聚类层级要跟处理分配一致；③显著不等于政策因果。

**验收判据**：处理前趋势、安慰剂、替换样本三项稳健性齐全，系数单位可解释。

**免责声明**：仅作教学，不构成政策评价或咨询结论。

## 附录

### 附录 A：计量经济模型与识别方法速查矩阵

| 研究场景 / 核心挑战 | 首选方法 / 估计量 | 核心识别假设 | 必做诊断与关键阈值 |
| --- | --- | --- | --- |
| 横截面连续变量基准分析 | 多元 OLS + HC1 / HC3 | MLR.1–MLR.4 | BP/White、RESET、Oster 边界 |
| 百分比与弹性解读 | Log-Log / Log-Level | 正值（零值考虑 PPML） | 大系数用 `exp(β)−1` 精确换算 |
| 强遗漏变量 / 反向因果 / 测误 | IV / 2SLS | 相关性 + 排他性 | 一阶段 `F > 10`（严格 `> 23`） / AR CI |
| 纵向面板且存不可观测个体差异 | FE / TWFE + 聚类 SE | 组内严格外生 | Hausman/Mundlak、核对组内变异 |
| 交错试点公共政策 | Callaway-Sant'Anna / SA | 平行趋势 + 无预期 | 事件研究事前系数 ≈ 0 |
| 规则硬门槛资格线 | Sharp / Fuzzy RDD | 断点处无操纵扎堆 | McCrary 密度 + 协变量平滑 |
| 0/1 二元结果变量 | Logit / Probit（报 AME） | 分布正确 / 独立 | 严禁直读原始系数；面板对照 LPM |
| 样本自选择 / 零值堆积 | Heckman 两步 / Tobit / PPML | 排他性变量 / 正态假设 | 逆米尔斯比率 IMR 检验 |
| 宏观序列趋势与长期均衡 | ADF/KPSS → 协整 ECM | `I(1)` 且线性组合 `I(0)` | EG/Johansen 检定、`−1 < γ < 0` |
| 宏观联动与风险波动 | VAR/IRF · GARCH(1,1) | 平稳性 · `α+β < 1` | Ljung-Box、排序稳健、滚动 CV |

### 附录 B：Python（`statsmodels` / `linearmodels`）与 Stata 核心命令对照表

| 计量任务 | Python 核心调用 | Stata 经典命令 |
| --- | --- | --- |
| 多元 OLS + HC1/HC3 | `smf.ols("y ~ x1 + x2", df).fit(cov_type="HC3")` | `reg y x1 x2, vce(hc3)` |
| 聚类稳健 SE | `.fit(cov_type="cluster", cov_kwds={"groups": df["city"]})` | `reg y x1 x2, vce(cluster city)` |
| 异方差 BP / RESET | `het_breuschpagan(resid, exog)` / `linear_reset(m)` | `estat hettest` / `estat ovtest` |
| 多重共线性 VIF | `variance_inflation_factor(X.values, i)` | `estat vif` |
| 2SLS 工具变量 | `IV2SLS.from_formula("y ~ 1 + x + [d ~ z]", df).fit(cov_type="robust")` | `ivregress 2sls y x (d = z), vce(robust) first` |
| 面板 TWFE | `PanelOLS.from_formula("y ~ x + EntityEffects + TimeEffects", df)` | `reghdfe y x, absorb(id year) vce(cluster id)` |
| 交错 DID | `csdid` 逻辑（或 R `did::att_gt`） | `csdid y x, ivar(id) time(year) gvar(g)` |
| Logit 边际效应 | `smf.logit("y ~ x1 + x2", df).fit().get_margeff()` | `logit y x1 x2, vce(robust)` + `margins, dydx(*)` |
| 单位根 / 协整 | `adfuller(y)` / `coint(y, x)` | `dfuller y, lags(2)` / `vecrank y x` |
| VAR / 脉冲响应 | `VAR(df).fit(maxlags=4).irf(12)` | `var x y, lags(1/4)` + `irf graph oirf` |

### 附录 C：实证论文与政策评估报告 12 条审稿体检清单

1. **识别透明**：是否清楚说出了外生变异来源与经济机制，而非机械堆叠回归？
2. **OVB 防御**：是否分析遗漏变量偏倚符号，并尝试 Oster 边界或自然实验？
3. **标准误纪律**：是否默认使用 HC1/HC3，面板是否聚类至政策分配层级（小 `G` 用 Wild Bootstrap）？
4. **平行趋势**：DID 是否展示带置信区间的事件研究图且事前趋势平稳？
5. **交错偏倚**：分批试点是否使用 CS / SA / 插补法排除坏对照组负权重？
6. **弱工具检测**：IV/2SLS 是否报告一阶段 F（`> 10` / `> 23`）并严密论证排他约束？
7. **函数形式**：是否核对对数弹性换算（`exp(β)−1`）、二次项拐点区间及 RESET 检验？
8. **时间序列防雷**：是否检验单位根/协整防伪回归，并用滚动 CV 而非随机 K 折评价预测？
9. **经济量级**：是否同时汇报标准差变动量级与真实经济规模，而非唯三颗星论？
10. **稳健与安慰剂**：是否通过缩尾、替换指标、时间/空间安慰剂检验？
11. **政策全貌**：公共政策建议是否兼顾社会贴现率敏感性、无谓损失与分配公平？
12. **可复现与边界**：是否附带数据字典、样本流失日志、一键复现脚本与诚实局限声明？

---

#### R3 定向补强 · econometrics-applied-economics-policy-course

##### 反适用边界：什么时候不要用
- 显著不等于重要，相关不等于因果；固定效应不会自动消除随时间变化的遗漏因素，双重差分也不只因通过一次趋势检验就真的平行。 工具变量与排他性限制、断点设计的操纵、事件研究中的预期和交错处理偏倚，都要结合制度知识验证。
- 发现一个星号后反复换样本、变量和控制组属于选择性报告，若识别假设无法自洽，应改用描述、预测或更可信的自然实验，而不是给结果换一个因果标题。 微观数据涉及位置、健康和身份，必须遵循许可、最小化与保密规则；高影响的医疗、教育或个人处罚政策还需领域专家、伦理审查和可复核的预注册。

##### 官方工具清单与复现材料
- 工具清单：统计机构与主管部门的原始数据、问卷字典和修订记录，世界银行/国际组织的研究数据目录，政府项目资格规则和公开文件，学术期刊的预注册与复现包，以及 R、Python、Stata 等软件的官方文档与固定版本。 连接器、软件包版本和环境锁文件一并保存；公开数据的派生表也要保留清洗日志。
- 版权与数据使用协议先核对，不能绕过登录或把受限微观数据上传到公共平台。
```text
┌──────────────────────┐
│ 研究问题与目标参数    │
│          │           │
│          ▼           │
│ 制度规则能否产生变异  │
│          │           │
│          ▼           │
│ 识别假设→反事实/证伪  │
│          │           │
│          ▼           │
│ 诊断→稳健性→局限披露  │
└──────────────────────┘
```

## 实战要点与随身工具箱

干了十几年实证研究与政策评审的老学者，总结四条实证研究与政策评审的核心准则：

- **“先看散点图和描述表，最后再敲回归键”**：把均值、中位数、最小值、最大值扫一遍，往往三分钟就能抓出 `-999` 缺失编码、万元和元混用、或者某个城市人口写多了一个零。直接盲敲 `reghdfe` 出来的漂亮星号，一半是在给脏数据唱赞歌。
- **“把系数大小翻译给奶奶和部长听”**：汇报时戒掉“系数 0.043，在 1% 水平显著”的八股文，改成：“把这项政策推广到中等城市，人均工资平均提升约 4.4%（置信区间 2.1%–6.7%），折合每月约多 260 元，但财政补贴人均成本约 410 元——仍须评估长期外部性。”
- **“用两套假设不同的方法互相照镜子”**：如果交错 DID 给出 `+4.2%`、历史地理 IV 给出 `+5.1%`，即使两者各自有小瑕疵，方向一致且量级咬合会让整份报告的公信力跃升一个档次。
- **“永远保留一张‘不漂亮但诚实’的附录表”**：删掉异常点前后的结果、不同带宽的摇摆、未显著的机制渠道，主动放进附录透明展示，往往比千方百计藏起来更容易赢得顶尖审稿人的尊重。

### 典型事故复盘

以下三个典型失误供提交论文或政策报告前对照检查：

<details>
<summary>案例 1：「30 个省、10 年面板，三颗星稳健如山」，按省份聚类后 P 值从 0.001 飙到 0.42</summary>

- **现场还原**：一位研究员评估某项省级产业补贴政策，用 30 省 × 10 年 × 80 家企业共 24,000 行数据跑出 `reg y subsidy controls, vce(robust)`，汇报“补贴显著拉动企业专利 +14%，P = 0.001”。
- 审稿人只回了一行意见：`Please cluster SE at the province level.` 一加上 `cluster(prov_id)`，标准误瞬间放大 3.2 倍，`P` 值跳到 `0.42`。

**根因与教训**：补贴在省份层面分配，同省企业跨年份存在强序列与截面相关。忽略聚类制造了虚假的 24,000 个独立样本幻觉。**铁律：标准误聚类层级必须 ≥ 政策分配层级。**

</details>

<details>
<summary>案例 2：「GDP 和手机普及率回归 R² = 0.96」，误把非平稳趋势当因果预测模型</summary>

**现场还原**：某行业报告把 2005–2024 年全国某细分消费品销量和同期城镇居民人均可支配收入直接做水平 OLS，算出 `R² = 0.96`、`t = 22`，并据此预测明年销量将暴涨 18%。次年宏观增速小幅波动，实际销量反跌 6%，预测偏差极大。

**根因与教训**：两个自带上升趋势的 `I(1)` 序列直接回归就是教科书级**伪回归**。改为取对数一阶差分（比增速对增速）并做 ADF 与滚动 CV 后，真实解释力 `R²` 骤降至 `0.11`。

</details>

<details>
<summary>案例 3：「传统 TWFE 算出早批试点政策竟为显著负效应 −8%」，实为坏对照组反噬</summary>

- **现场还原**：某智库评估一项 2012–2019 年分四批推进的绿色信贷试点，传统 TWFE 回归惊现“显著抑制企业研发投入”。 项目组差点据此写下“建议叫停试点”的重磅内参。 复核时跑了 `bacondecomp` 才发现，早批高成长企业效应随年份翻倍，作为“坏对照组”压在了晚批企业头上，占据了高达 58% 的权重！
- 改用 Callaway-Sant'Anna 后，真实动态效应清晰转正并稳步递增。

**根因与教训**：交错政策只要存在动态异质效应，传统 TWFE 就不再可靠。**铁律：交错试点必跑 Bacon 分解与异质稳健估计量，画出完整事件研究曲线。**

</details>

### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`GDP`** | Gross Domestic Product | 国内生产总值（一段时间新创造的商品服务总值） |
| **`CPI`** | Consumer Price Index | 居民消费价格指数（衡量日常物价通胀冷暖） |
| **`NPV`** | Net Present Value | 净现值：未来收益折现减成本，>0 才划算 |
| **`CSV`** | Comma-Separated Values | 逗号分隔纯文本表格，Excel 和代码都能直接读写 |
| **`幸存者偏差`** | Survivorship Bias | 只看到成功露面的极少数案例，忘了失败沉默的大多数 |
