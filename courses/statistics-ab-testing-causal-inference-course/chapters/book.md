# 统计学、A/B 实验设计与因果推断精通：假设检验、CUPED、DID、PSM 与 Uplift 建模（32 课 + 3 附录）


> **统计诚信与伦理边界**：统计学与实验科学不能用来迎合预设结论。本课程严格遵循三大底线：（1）**反对任何形式的 P-hacking 与数据挖掘操纵**：严禁偷看数据提前停实验、严禁事后切十几个子群只挑显著的那一个汇报、严禁删掉反常样本而不做透明披露；（2）**实验安全与知情同意边界**：涉及医疗健康、金融信用、心理情绪或未成年人的实验必须通过伦理审查并设置熔断护栏指标，不得在无保护条件下制造不可逆伤害；（3）**杜绝欺骗性定价与暗黑模式实验**：严禁利用 A/B 实验进行隐藏式大数据杀熟、伪造稀缺倒计时或诱导性扣费，长期品牌信任永远高于短期转化率毛刺。

---

## 阶段一：概率分布、描述统计与抽样直觉（第 1–6 课）

### 第 1 课 `【零基础必修】` 课程全景与实验科学工作台
#### 核心内容

**一句话：课程全景与实验科学工作台。**

在数据驱动的企业里，最昂贵的错误往往不是“没有数据”，而是**把随机波动当成业务突破，或者把相关性误判成因果性**。一次看似带来 +8% 转化率的按钮改版，可能是周末流量结构变化造成的假象；一条“买了高端保险的用户续费率更高”的结论，可能只是高净值人群本来就更愿意续费。

要摆脱经验臆断与事后归因，我们需要一条层层递进的证据链：

| 阶段 | 核心问题 | 关键方法 | 典型业务场景 |
| --- | --- | --- | --- |
| 阶段一（第 1–6 课） | 数据长得什么样？波动有多大？ | 描述统计、概率分布、CLT、Bootstrap | 识别长尾异常值、消除辛普森悖论 |
| 阶段二（第 7–13 课） | 观测到的差异是运气还是实力？ | Z/t/Welch/卡方、置换检验、Delta Method、BH-FDR、贝叶斯 A/B | 判断转化率/CTR/GMV 提升是否显著 |
| 阶段三（第 14–20 课） | 线上 A/B 实验如何规范设计？ | 样本量与 MDE、SUTVA/Switchback、SRM、序贯检验、CUPED、HTE | 电商搜索改版、派单算法、推送策略 |
| 阶段四（第 21–26 课） | 不能做 A/B 时怎么证明因果？ | DAG、潜在结果、PSM/IPW、DID、RDD、IV/2SLS、SCM | 城市级补贴、会员门槛、全量监管策略 |
| 阶段五（第 27–32 课） | 如何精准投放并守住统计底线？ | Uplift（S/T/X-Learner）、DML、防 P-hacking、高管汇报 | 优惠券精细化发放、年度实验复盘与面试 |

课程内置纯前端互动实验室，我们内置了纯前端互动实验室。你可以立刻调整对照组与实验组人数、制造一次 SRM 样本比例失衡、拖动 CUPED 相关系数 `ρ` 查看省下的实验天数，或者用选型树快速定位你的业务问题该用哪种因果方法。

<!-- WIDGET:stats_causal_lab -->

**互动实验室速用指南**：
1. 打开 **「1. A/B 检验 · SRM · 样本量」** 标签，先点击「示例：显著正向（无 SRM）」，再点击「示例：SRM 失衡陷阱」。注意两个示例的转化率完全一样（5.00% vs 5.40%），但一旦 B 组少掉约 4% 的流量，SRM 警报就会把显著性结论冻结。
2. 打开 **「2. CUPED 降方差模拟器」**，把相关系数 `ρ` 从 0.20 拖到 0.70，观察所需实验周期如何被压缩近一半（`1 − 0.70² = 0.51`）。
3. 打开 **「3. 因果推断选型树」**，尝试切换「不能随机 → 有硬阈值」与「不能随机 → 有前后面板且只有 2 个试点城市」，看系统分别推荐 RDD 还是合成控制法（SCM）。

> **学习节奏建议**：如果你完全没有数理统计背景，建议重点手算第 2–6 课的数值例子，把“标准误”和“标准差”的区别刻进直觉；如果你已经在做日常 A/B，建议直接精读第 11 课（比率指标与 Delta Method）、第 16 课（SRM）、第 18 课（序贯偷看）和第 19 课（CUPED），这四课覆盖了工业界 约 80% 的高频误区。

---

#### 统计实验与因果推断常用工具与数据清单

- **工具栈**：Python（`scipy.stats`、`statsmodels`、`dowhy`、`econml`）；必备字段：实验分流键（`user_id`）、分组标识（`variant`）、实验前协变量（`X_pre`，用于 CUPED）、主指标与护栏指标。

> **主流开发工具 / IDE**：推荐使用 **PyCharm** 或 **VS Code（Python / Jupyter 扩展）**，**勿用系统记事本编写代码**。
### 第 2 课 `【零基础必修】` 相关不等于因果：伪相关、混杂因子与反向因果
#### 核心内容

**一句话：“冰淇淋销量越高的月份，溺水人数越多。**

“冰淇淋销量越高的月份，溺水人数越多。”小学生都能一眼看出，禁用冰淇淋并不会减少溺水，因为背后有一个同时推高两者的**混杂因子（Confounder）**——夏季高温。然而在商业分析里，混杂因子往往穿上西装，更为隐蔽。

相关系数 `r` 衡量的是两个变量是否倾向于一起变化，取值在 `−1` 到 `+1` 之间。即使 `r = 0.85` 且 P 值极小，背后也至少存在四种截然不同的结构：

| 机制 | 结构箭头 | 商业真实案例 | 错误决策后果 |
| --- | --- | --- | --- |
| 真实因果 | X → Y | 缩短结账步骤 → 支付完成率上升 | 唯一值得直接放量的情况 |
| 反向因果 | Y → X | “使用客服 FAQ 的用户留存率高” | 其实是高意愿留存用户才主动查 FAQ |
| 混杂因子 | Z → X 且 Z → Y | “安装高端插件的店铺 GMV 更高” | 其实是头部大商家（Z）既装插件又卖得多 |
| 伪相关 / 巧合 | 无直接关系 | 两组单调增长的时间序列（如 APP 日活与全国咖啡消费量） | 误把宏观趋势当成产品功能功劳 |

#### 伪相关算例

假设你分析某在线教育产品的数据，发现“观看回放 ≥ 3 次的学员”完课率高达 82%，未观看者仅 34%。业务方可能误以为应强制用户观看回放。但如果先按“学员历史学习时长（混杂因子 Z）”分层，你会看到完全不同的真相：

- 高自律学员（Z = 高）：看回放完课率 85%，不看回放完课率 84%（差值仅 +1 pp）。
- 低自律学员（Z = 低）：看回放完课率 32%，不看回放完课率 31%（差值仅 +1 pp）。

原来“看回放”本身几乎不提升完课率，**只是高自律学员既爱看回放又容易完课**！下面用 Python 模拟这组数据，对比直接相关性与控制混杂因子后的真实效应：

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 4000
# 潜在自律度 Z：0=低自律，1=高自律
z = rng.binomial(1, 0.45, size=n)
# 高自律学员更爱看回放 X
p_replay = np.where(z == 1, 0.78, 0.15)
x_replay = rng.binomial(1, p_replay)
# 真实因果效应仅 +0.02（2 个百分点），主要由 Z 决定完课率 Y
p_finish = 0.28 + 0.55 * z + 0.02 * x_replay
y_finish = rng.binomial(1, p_finish)

df = pd.DataFrame({"z_discipline": z, "x_replay": x_replay, "y_finish": y_finish})
naive_diff = df.loc[df.x_replay == 1, "y_finish"].mean() - df.loc[df.x_replay == 0, "y_finish"].mean()
strat_diff = (
    df.groupby(["z_discipline", "x_replay"])["y_finish"]
    .mean()
    .unstack()
    .eval("`1` - `0`")
)
print(f"未分层直接对比差异: {naive_diff:+.3f}")
print("按自律度分层后差异:")
print(strat_diff.round(3))
```

运行结果会直观地展示：未分层时“看回放”看起来惊人地提升了约 `+0.40`（40 个百分点），而分层后每一层的真实提升都只有 `+0.02` 左右。

**自检口诀**：每次看到一张漂亮的相关性散点图或对比柱状图，先停下来问三个问题：（1）有没有可能反过来是结果导致了原因？（2）有没有第三个变量同时推动了两者？（3）如果两组都是随时间上涨的曲线，先做一阶差分（看变化率而不是绝对值），相关性还在不在？

---
### 第 3 课 `【零基础必修】` 描述统计的陷阱：均值与中位数、偏态、IQR 与辛普森悖论
#### 核心内容

**一句话：在业务周报里，“人均指标”是最容易骗人的指标之一。**

在业务周报里，“人均指标”是最容易骗人的指标之一。均值（Mean）把所有数值加总后除以样本数，它的致命弱点是对极端值高度敏感。假设一家茶馆坐着 9 位月薪 8,000 元的顾客，这时走入一位月薪 1,000 万元的高管：

- 均值从 8,000 元飙升到 `(9 × 8,000 + 10,000,000) ÷ 10 = 1,007,200` 元；
- 中位数（Median，排序后最中间的值）依然稳稳停留在 8,000 元。

互联网产品中的订单金额（GMV）、用户时长、社交互动数几乎全是**右偏分布（Right-skewed）**：绝大多数用户贡献很少，少数鲸鱼用户贡献极大。此时只报均值会产生严重误导，标准的描述统计组合应同时报告：

| 指标 | 定义 / 公式 | 抗离群值能力 | 适用场景 |
| --- | --- | --- | --- |
| 均值 `μ` | `(∑ xᵢ) ÷ n` | 弱（易被拉偏） | 总量核算、ARPU、对称分布 |
| 中位数 `P50` | 排序后 50% 分位点 | 强 | 典型用户收入、页面加载耗时 |
| 四分位距 `IQR` | `Q3 − Q1 = P75 − P25` | 强 | 衡量主体人群离散度、异常值筛查 |
| 缩尾均值（Winsorized） | 将顶部/底部 1% 截断至阈值后求均值 | 中高 | A/B 实验中稳定 GMV 方差 |
| 偏度（Skewness） | 衡量分布左右不对称程度 | — | 大于 +1 通常提示严重右偏 |

**另一个经典陷阱是辛普森悖论（Simpson's Paradox）**：两个策略在**每一个分组**里都是 A 胜过 B，但合并总表后却变成 B 胜过 A！数学根源在于**分组权重失衡（混杂变量影响了流量分配）**。

看一个真实的医院/转化率数字示例：某电商对比「老版收银台 A」与「新版收银台 B」的支付成功率：

| 渠道 | 新版 B 支付成功率 | 老版 A 支付成功率 | 谁赢？ |
| --- | --- | --- | --- |
| 移动端（高转化场景） | 90 / 100 = 90.0% | 85 / 100 = 85.0% | B 胜（+5.0 pp） |
| PC 端（复杂/低转化场景） | 200 / 900 = 22.2% | 10 / 100 = 10.0% | B 胜（+12.2 pp） |
#### 核查与边界

| 合并总体 | 290 / 1000 = **29.0%** | 95 / 200 = **47.5%** | **A 逆转胜（+18.5 pp）！** |

为什么？因为新版 B 承接了 90% 的低转化 PC 流量，而老版 A 一半都是高转化移动端流量。直接看总表会把更优秀的 B 直接砍掉。用 Python 演示 IQR 异常值检测与分层加权还原：

```python
import numpy as np

# 模拟右偏订单金额（元）
rng = np.random.default_rng(7)
orders = np.concatenate([rng.lognormal(mean=4.2, sigma=0.7, size=990), np.array([15000]*10)])

q1, med, q3 = np.percentile(orders, [25, 50, 75])
iqr = q3 - q1
upper_fence = q3 + 1.5 * iqr
p99 = np.percentile(orders, 99)
winsorized_mean = np.clip(orders, None, p99).mean()

print(f"均值: {orders.mean():.1f} | 中位数: {med:.1f} | 99%缩尾均值: {winsorized_mean:.1f}")
print(f"Q1={q1:.1f}, Q3={q3:.1f}, IQR={iqr:.1f}, Tukey 上界={upper_fence:.1f}")
print(f"超出上界的订单数: {(orders > upper_fence).sum()} 笔")
```

**实战纪律**：凡是做实验前后对比或跨版本指标评估，必须先检查「维度构成占比」（端、新老客、渠道、地区）。一旦某个核心维度在 A/B 组中的占比差异超过 1–2 个百分点，就必须警惕辛普森悖论并排查 SRM。

---
### 第 4 课 `【零基础必修】` 业务中的六大概率分布：伯努利、二项、泊松、正态、对数正态与帕累托
#### 核心内容

**一句话：为什么做 A/B 实验不能把所有指标都塞进同一个统计公式里。**

为什么做 A/B 实验不能把所有指标都塞进同一个统计公式里？因为不同业务指标背后遵循着截然不同的**数据生成过程（概率分布）**。选错分布，方差算错，显著性检验就会系统性失真。

下面这张全景对照表覆盖了互联网与金融 95% 的核心业务指标：

| 分布名称 | 取值类型 | 典型业务指标 | 均值与方差特征 | 推荐检验思路 |
| --- | --- | --- | --- | --- |
| 伯努利分布（Bernoulli） | `{0, 1}` | 单次点击、单个用户是否下单 | `μ = p`, `σ² = p(1 − p)` | 单用户层面是 0/1，汇总后用二项/Z 检验 |
| 二项分布（Binomial） | `{0, 1, ..., n}` | n 名独立用户中的转化人数 | `μ = np`, `σ² = np(1 − p)` | 双比例 Z 检验、卡方、Fisher 精确检验 |
| 泊松分布（Poisson） | `{0, 1, 2, ...}` | 每小时客服进线数、每日报错次数 | `μ = λ`, `σ² = λ`（均值=方差） | 率比检验；若方差远大于均值需改用负二项 |
| 正态分布（Normal） | `(-∞, +∞)` | 大样本均值、身高误差、部分连续评分 | 对称钟形，68–95–99.7 法则 | Z 检验、t 检验、Welch t 检验 |
| 对数正态分布（Log-Normal） | `(0, +∞)` | 订单金额、页面加载耗时、停留时长 | 取对数 `ln(X)` 后近似正态，严重右偏 | 置换检验、Mann-Whitney U、对数变换 |
| 帕累托分布（Pareto） | `[xₘ, +∞)` | 鲸鱼用户付费、网红播放量、城市人口 | 极重尾（二八定律），方差可能无穷大 | 分位数检验、缩尾处理、Bootstrap |

#### 核查与边界

- **特别提醒：泊松过离散（Overdispersion）陷阱**。 很多工程师用泊松分布建模“人均下单数”，结果发现方差是均值的 5 倍（因为有高频老客和只逛不买的游客）。 如果硬套泊松方差公式，标准误会被严重低估，假阳性率飙升。 这时应该直接使用基于用户级汇总值的 Welch t 检验、负二项回归或 Bootstrap。

下面用 Python 生成并打印六大分布的偏度与变异系数（`CV = σ ÷ μ`），感受“长尾”的威力：

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(123)
n = 10000
samples = {
    "Bernoulli(p=0.05)": rng.binomial(1, 0.05, n),
    "Binomial(n=100,p=0.05)": rng.binomial(100, 0.05, n),
    "Poisson(lam=4)": rng.poisson(4, n),
    "Normal(mu=100,sd=15)": rng.normal(100, 15, n),
    "LogNormal(mu=3,sd=1.2)": rng.lognormal(3, 1.2, n),
    "Pareto(alpha=1.8)": (rng.pareto(1.8, n) + 1) * 10,
}

for name, arr in samples.items():
    cv = arr.std(ddof=1) / arr.mean()
    print(f"{name:24s} | 均值={arr.mean():8.2f} | 中位={np.median(arr):7.2f} | CV={cv:5.2f} | 偏度={stats.skew(arr):6.2f}")
```

你会看到：`Normal` 的偏度接近 0，均值几乎等于中位数；而 `LogNormal` 和 `Pareto` 的变异系数 `CV` 动辄大于 2 甚至 5，偏度极高。**一个经验法则**：只要指标的偏度大于 2 或 Top 1% 样本贡献了超过 30% 的总量，就不要盲目相信小样本下的正态 t 检验。

---
### 第 5 课 `【核心必学】` 抽样误差、中心极限定理（CLT）与标准误

既然大多数订单金额和用户时长都严重右偏，为什么工业界 A/B 实验平台还是天天都在用 Z 检验和 t 检验？答案就藏在概率论最伟大的定理之一——**中心极限定理（Central Limit Theorem, CLT）**。

CLT 说的是一件近乎神奇的事：**不管原始个体数据长得多奇怪（偏态、双峰、0/1 离散），只要样本彼此独立、方差有限且样本量 `n` 足够大，样本均值 `x̄` 本身的抽样分布都会趋近于正态分布！**

公式如下：
- 抽样分布的均值 = 总体真实均值 `μ`；
- 抽样分布的标准差（叫做**标准误 Standard Error, SE**）= `σ ÷ √n`。

初学者最容易混淆的两个概念是**标准差（SD）**和**标准误（SE）**：
- **标准差 `SD`**：描述**单个用户之间**有多分散。样本量从 1,000 涨到 1,000,000，`SD` 基本不变。
- **标准误 `SE`**：描述**样本均值**有多不稳定。样本量扩大 100 倍，`SE` 会缩小到原来的 `1 ÷ √100 = 1/10`。

**平方根法则的商业代价**：想把实验的检测精度提高 1 倍（标准误减半），需要把样本量扩大到 **4 倍**；想提高 10 倍，需要 **100 倍**！这就是为什么在日活有限的产品上，指望靠 A/B 实验检测 +0.1% 的微小转化率变动几乎是不可能的。

下面用 Python 亲眼验证：从极端右偏的指数分布中反复抽样 2,000 次，看 `n = 1`、`n = 10`、`n = 100` 时均值的偏度与标准误如何变化：

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(2026)
# 总体：指数分布（均值=50，标准差=50，偏度=2.0）
pop = rng.exponential(scale=50.0, size=500000)
pop_sd = pop.std(ddof=0)

for n in [1, 10, 30, 100, 400]:
    means = rng.choice(pop, size=(2000, n), replace=True).mean(axis=1)
    theo_se = pop_sd / np.sqrt(n)
    print(f"n={n:3d} | 理论SE={theo_se:6.2f} | 模拟SE={means.std(ddof=1):6.2f} | 均值偏度={stats.skew(means):5.2f}")
```

**CLT 的失效边界（什么时候“n ≥ 30”神话会破产？）**：教科书常说“n ≥ 30 就能用正态近似”，这在极低转化率（如 `p = 0.001` 的广告点击率）或极端重尾 GMV 下会失效。判断标准不是只看 `n`，而是看：
1. 二项转化场景：确保 `n × p ≥ 10` 且 `n × (1 − p) ≥ 10`（如转化率 0.1% 时，每组至少要 10,000 个用户）。
2. 重尾金额场景：偏度极高时，往往需要 `n ≥ 5,000` 甚至结合缩尾/置换检验才能让 CLT 真正收敛。

---

### 第 6 课 `【核心必学】` Bootstrap 重采样：用算力建立不确定性直觉
#### 核心内容

**一句话：Bootstrap 重采样：用算力建立不确定性直觉。**

面对中位数、P90 延迟、GMV/用户数这种既没有漂亮闭式方差公式、分布又高度偏斜的指标，传统公式派常常束手无策。**Bootstrap（自助重采样）**提供了直接的数值计算路径：**既然不知道总体的抽样分布，就用当前样本本身作为“代理总体”，有放回地反复抽样 `B = 5,000` 次！**

操作步骤只需 4 步：
1. 假设对照组有 `n_A` 个用户、实验组有 `n_B` 个用户。
2. 分别从 A 组**有放回**随机抽取 `n_A` 个用户，从 B 组有放回抽取 `n_B` 个用户，构成一次重采样样本。
3. 在这一次重采样样本上计算你关心的任意统计量 `θ*`（如中位数差、P95 延迟差、相对提升率 `(μ_B − μ_A) ÷ μ_A`）。
4. 重复上述过程 `B = 2,000 ~ 10,000` 次，取所有 `θ*` 的 `2.5%` 和 `97.5%` 分位数，即得到 **95% 百分位 Bootstrap 置信区间**。

下面演示如何用 Bootstrap 为**「订单金额 P90 分位数差值」**计算置信区间——这是几乎没有简单解析公式的经典业务指标：

```python
import numpy as np

rng = np.random.default_rng(99)
# 模拟 A/B 两组右偏订单金额（元）
rev_a = rng.lognormal(mean=4.0, sigma=0.9, size=1500)
rev_b = rng.lognormal(mean=4.08, sigma=0.9, size=1500)

obs_diff = np.percentile(rev_b, 90) - np.percentile(rev_a, 90)

B = 3000
boot_diffs = np.empty(B)
for b in range(B):
    sa = rng.choice(rev_a, size=len(rev_a), replace=True)
    sb = rng.choice(rev_b, size=len(rev_b), replace=True)
    boot_diffs[b] = np.percentile(sb, 90) - np.percentile(sa, 90)

ci_low, ci_high = np.percentile(boot_diffs, [2.5, 97.5])
print(f"P90 观测差值: {obs_diff:+.2f} 元")
print(f"95% Bootstrap 置信区间: [{ci_low:+.2f}, {ci_high:+.2f}] 元")
print(f"重采样 SE: {boot_diffs.std(ddof=1):.2f} 元")
```

**工业界加速与三大禁区**：
- **Poisson Bootstrap（线上大数据版）**：当样本量达到亿级时，不可能在内存里反复 `choice`。可为每个用户独立生成权重 `w ~ Poisson(1)` 进行分布式加权聚合，数学上与有放回重采样渐近等价。
- **禁区一（抽样单元错误）**：必须以**随机化单元（通常是 user_id）**为单位整体重采样，绝不能把同一用户的 10 条订单拆开独立重采样，否则会严重低估方差。
- **禁区二（极小样本与极值）**：当 `n < 20` 或关注 `max` / `P99.9` 时，Bootstrap 无法“造出”样本里没出现过的极值，区间覆盖率会偏低。
#### 核查与边界

- **禁区三（时间序列相关）**：具有强自相关的日度数据不能打乱重采样，应使用块重采样（Block Bootstrap）。

---
## 阶段二：假设检验、置信区间、多重校正与贝叶斯决策（第 7–13 课）

### 第 7 课 `【核心必学】` 原假设与备择假设：一类错误 α、二类错误 β 与统计功效
#### 核心内容

**一句话：假设检验的逻辑和刑事法庭的“无罪推定”一模一样。**

假设检验的逻辑和刑事法庭的“无罪推定”一模一样。在开庭前，我们默认被告无罪——这叫做**原假设 `H₀`**（例如：新策略与旧策略真实效果没有差异，`μ_B − μ_A = 0`）。而我们希望用数据证明的业务猜想叫做**备择假设 `H₁`**（例如：新策略有差异，`μ_B − μ_A ≠ 0`）。

> 🖼️ **配图占位（P-458）**：`assets/illustrations/statistics-ab-testing-causal-inference-course/01-hypothesis-testing-alpha-beta.webp`（16:9）—— 原假设与备择假设双分布曲线、显著性阈值及一二类错误风险区域图。

在做出“拒绝 `H₀`”或“不拒绝 `H₀`”的判决时，由于抽样随机性，我们可能犯两类错误：

| 真实世界 \ 实验判决 | 不拒绝 H₀（维持现状/不下发） | 拒绝 H₀（宣称有效/全量上线） |
| --- | --- | --- |
| H₀ 为真（新策略其实没用） | 正确决定（概率 `1 − α`） | **一类错误（假阳性 / 误报）**，概率 = `α` |
| H₁ 为真（新策略真的有效） | **二类错误（假阴性 / 漏报）**，概率 = `β` | 正确检出（**统计功效 Power** = `1 − β`） |

**业务代价权衡**：`α` 和 `β` 是一对跷跷板。固定样本量时，把 `α` 压得更严（如从 0.05 降到 0.001），误报少了，但漏掉好策略的概率 `β` 必然上升。
- 在**高频发版、改动低风险**的 UI 探索场景，行业常用 `α = 0.05`，`Power = 0.80`（即允许 5% 误报、20% 漏报）。
- 在**医疗药品审批、风控主策略、支付核心链路**，一次误报代价极大，通常收紧到 `α = 0.01`，并加大样本量维持 `Power = 0.90`。

- **双尾 vs 单尾的选择纪律**：工业界 A/B 实验平台默认强制使用**双尾检验（Two-sided test）**。 虽然单尾检验能把临界值从 `1.96` 降到 `1.645`（省约 20% 样本量），但它假设“新策略绝对不可能变差”。
#### 核查与边界

- 现实中，几乎所有看似只增不减的改动都可能把指标做崩；事后看到结果正向才偷偷改成单尾检验，是典型的 P-hacking。

下面用 Python 计算在给定 `α`、样本量 `n` 和真实效应下，统计功效 `1 − β` 的精准数值：

```python
import numpy as np
from scipy import stats

def calc_power_two_prop(p1, p2, n_per_group, alpha=0.05):
    z_alpha = stats.norm.ppf(1 - alpha / 2)
    diff = abs(p2 - p1)
    se = np.sqrt((p1 * (1 - p1) + p2 * (1 - p2)) / n_per_group)
    # 近似双尾功效（主尾 + 可忽略的反向尾）
    power = 1 - stats.norm.cdf(z_alpha - diff / se) + stats.norm.cdf(-z_alpha - diff / se)
    return power

for n in [5000, 15000, 30000, 50000]:
    pwr = calc_power_two_prop(p1=0.05, p2=0.054, n_per_group=n, alpha=0.05)
    print(f"每组样本量={n:6d} | 检测 5.0%→5.4% (+8%相对提升) 的功效={pwr*100:5.1f}%")
```

输出会清晰地告诉你：在 5.0% 基线转化率下，如果每组只有 5,000 人，哪怕新策略真的带来了 +8% 相对提升，你也有超过 80% 的概率根本检测不出来（`Power < 20%`）——这不是策略不行，而是实验设计“近视”了。

---
### 第 8 课 `【核心必学】` P 值的真相与置信区间：为什么 P = 0.049 不代表 95.1% 有效
#### 核心内容

**一句话：P 值的真相与置信区间：为什么 P = 0.049 不代表 95.1% 有效。**

面试官最爱问的一道灵魂拷问：“某次 A/B 实验算出 `P = 0.049`，产品经理高兴地说‘这个新功能有 95.1% 的概率有效，可以全量了！’他说得对吗？”

**大错特错！**

P 值的严格定义是：**假设原假设 `H₀` 为真（即新策略完全无效）的前提下，仅凭随机运气，观察到当前这么极端或更极端数据的概率**。写成条件概率就是 `P(观察到数据 ≥ 当前 | H₀ 为真)`，而不是 `P(H₁ 为真 | 观察到数据)`。

为什么两者天差地别？因为少了**先验概率（Base Rate）**！用贝叶斯定理算一笔令人清醒的账：假设你们团队一年做 100 次创意实验，根据行业经验，真正有效的想法只有 10%（10 个真有效，90 个其实无效），实验设置为 `α = 0.05`、`Power = 0.80`：
- 10 个真有效实验里，能显著检出的有：`10 × 80% = 8` 个（真阳性）；
- 90 个无效实验里，纯属运气误报显著的有：`90 × 5% = 4.5` 个（假阳性）；
- 因此，在所有报告 `P < 0.05` 的“赢家实验”里，真正有效的比例（**阳性预测值 PPV**）只有：`8 ÷ (8 + 4.5) = 64%`！而不是 95%。

这就是为什么著名统计学家常强调：**别再只盯着 P = 0.049 和 P = 0.051 那条武断的生死线，把置信区间（Confidence Interval, CI）画出来！**

对比两种同样“未显著”或“刚显著”的结果：
- 方案甲：相对提升 `+0.2%`，95% CI 为 `[+0.02%, +0.38%]`，`P = 0.03` → **统计显著，但商业上毫无意义**（大样本放大了微尘）。
- 方案乙：相对提升 `+6.0%`，95% CI 为 `[−1.0%, +13.0%]`，`P = 0.09` → **统计不显著，但潜力巨大**（样本不足，值得继续收集或用 CUPED 降方差）。
#### 核查与边界

- 方案丙：相对提升 `+0.1%`，95% CI 为 `[−0.4%, +0.6%]`，`P = 0.70` → **精准零效应**，可以放心下线止损，省下研发维护成本。

下面用 Python 模拟“先验胜率”如何决定 `P < 0.05` 结果的真实可信度：

```python
def false_discovery_risk(prior_true, alpha=0.05, power=0.80):
    tp = prior_true * power
    fp = (1 - prior_true) * alpha
    ppv = tp / (tp + fp)
    return ppv, 1 - ppv

for prior in [0.05, 0.10, 0.20, 0.50]:
    ppv, fdr = false_discovery_risk(prior, alpha=0.05, power=0.80)
    print(f"团队历史真有效率={prior*100:4.0f}% | 显著结果中真有效比例(PPV)={ppv*100:5.1f}% | 假阳性占比={fdr*100:5.1f}%")
```

**置信区间的正确口语表达**：“如果我们在相同条件下重复做 100 次实验，每次算出一个 95% 置信区间，其中大约会有 95 个区间包含真实的总体差值。”（而不能说“真实值有 95% 概率落在这个已经算出来的固定区间内”，后者属于贝叶斯可信区间的解释）

---
### 第 9 课 `【核心必学】` 双样本 Z 检验、t 检验、Welch t 检验与卡方检验
#### 核心内容

**一句话：掌握了原理之后，进入日常最常用的四大参数/频数检验家族。**

掌握了原理之后，进入日常最常用的四大参数/频数检验家族。选择依据如下：**先看指标是连续均值还是二元计数，再看方差是否相等、样本量是否足够大**。

| 检验方法 | 适用指标类型 | 核心前提 | 关键计算公式 |
| --- | --- | --- | --- |
| 双比例 Z 检验 | 转化率、点击率（用户级 0/1） | `np ≥ 10` 且 `n(1−p) ≥ 10` | `z = (p_B − p_A) ÷ √[p̄(1−p̄)(1/n_A + 1/n_B)]` |
| Student t 检验 | 连续均值（假设两组方差相等） | 近似正态/大样本 + 方差齐性 | 合并方差 `s_p²`，自由度 `n_A + n_B − 2` |
| **Welch t 检验（默认推荐）** | 连续均值（不要求方差相等） | 仅需独立性 + CLT 成立 | `t = (x̄_B − x̄_A) ÷ √(s_A²/n_A + s_B²/n_B)` |
| 卡方检验（Chi-square） | 列联表（多组 × 多类别转化） | 各单元格期望频数 `≥ 5` | `χ² = ∑ (O − E)² ÷ E` |

- **为什么工业界几乎永远默认 Welch t 检验而不是经典 Student t 检验？**经典 Student t 检验要求 A/B 两组方差严格相等（齐性假设）。 但在真实实验里，如果新策略真的有效（比如改了定价页或推送频次），它常常**既改变均值，又改变方差**！
- 当两组样本量也不完全相等时，Student t 检验的误报率会严重偏移；而 **Welch t 检验在方差相等时几乎不损失任何统计功效，在方差不等时仍保持稳健**，因此在 Python 中请养成默认写 `equal_var=False` 的习惯。

**手工算例与 Python 交叉验证**：某 App 改版引导页，A 组 50,000 人转化 2,500 人（5.00%），B 组 50,120 人转化 2,706 人（5.40%）：
- 合并转化率 `p̄ = (2500 + 2706) ÷ (50000 + 50120) = 0.05200`；
- 合并标准误 `SE = √(0.052 × 0.948 × (1/50000 + 1/50120)) ≈ 0.00140`；
#### 核查与边界

- `z = (0.054 − 0.050) ÷ 0.00140 ≈ 2.85`，双尾 `P ≈ 0.0044 < 0.05`，拒绝原假设。

```python
import numpy as np
from scipy import stats
from statsmodels.stats.proportion import proportions_ztest

# 1. 双比例 Z 检验
count = np.array([2706, 2500])
nobs = np.array([50120, 50000])
z_stat, p_z = proportions_ztest(count, nobs, alternative="two-sided")
print(f"双比例 Z 检验: z={z_stat:.4f}, p={p_z:.4f}")

# 2. 卡方检验（2x2 列联表，不做连续性校正与 Z² 完全等价）
table = np.array([[2706, 50120 - 2706], [2500, 50000 - 2500]])
chi2, p_chi, dof, _ = stats.chi2_contingency(table, correction=False)
print(f"卡方检验: chi2={chi2:.4f} (z²={z_stat**2:.4f}), p={p_chi:.4f}, dof={dof}")

# 3. Welch t 检验（连续指标：人均订单金额，异方差场景）
rng = np.random.default_rng(1)
rev_a = rng.normal(100, 20, size=2000)
rev_b = rng.normal(102.5, 35, size=1000)
t_welch, p_welch = stats.ttest_ind(rev_b, rev_a, equal_var=False)
print(f"Welch t 检验: t={t_welch:.4f}, p={p_welch:.4f}")
```

**小贴士**：当单单元格期望频数小于 5（例如罕见安全事件或小众 B2B 客户成交率）时，卡方近似失效，请改用 **Fisher 精确检验**（`stats.fisher_exact(table)`）。

---
### 第 10 课 `【核心必学】` 非参数检验与置换检验：处理长尾偏态的 GMV 与付费额
#### 核心内容

**一句话：非参数检验与置换检验：处理长尾偏态的 GMV 与付费额。**

- 在电商和游戏业务中，“人均付费（ARPU）”是最让人头疼的指标：95% 的用户付费 0 元，4.9% 的用户付 50 元，0.1% 的鲸鱼用户付 20,000 元。 如果实验组碰巧随机分进了 2 个鲸鱼用户，Welch t 检验立刻宣布“B 组 GMV 显著暴涨 +35%！ ”——这种结果一旦汇报出去，下周就会被打脸。

解决长尾偏态指标主要有两类武器：

1. **Mann-Whitney U 检验（又称 Wilcoxon 秩和检验）**：先把 A/B 两组所有数值合并排序，替换成名次（Rank），再比较两组名次的分布差异。它彻底免疫极端值，**但要注意一个常被忽略的语义陷阱**：严格来说，U 检验检验的是“随机从 B 组抽一人大于从 A 组抽一人的概率是否等于 0.5”（随机占优），**它并不检验均值差**！如果 B 组让头部 5% 鲸鱼用户付费翻倍（商业上赚大钱了），U 检验可能完全无动于衷。
2. **置换检验（Permutation Test）**：零分布假设最干净的方法！如果原假设 `H₀`（两组无差异）为真，那么每个用户身上的“A 组 / B 组”标签是可以随意互换的。我们把两组数据混在一起，随机重新打乱贴标签 `B = 10,000` 次，计算每次打乱后的均值差（或缩尾均值差、中位数差），看真实观测差值在这个置换零分布里有多极端。

**实操建议**：对于业务最终关心的**总营收/ARPU**，优先用**「99% 缩尾后的 Welch t 检验 + 置换检验双重验证」**；对于加载耗时、响应延迟等体感指标，直接用 **Mann-Whitney U 检验 + P50/P90 Bootstrap 置信区间**。

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(42)
# 模拟零膨胀右偏 ARPU：90% 为 0，10% 为对数正态付费
def sim_arpu(n, p_pay, mu_log):
    pay = rng.binomial(1, p_pay, n)
    amt = rng.lognormal(mu_log, 1.1, n)
    return pay * amt

arpu_a = sim_arpu(3000, 0.08, 3.8)
arpu_b = sim_arpu(3000, 0.09, 3.9)

# 1. Mann-Whitney U 检验
u_stat, p_u = stats.mannwhitneyu(arpu_b, arpu_a, alternative="two-sided")

# 2. 置换检验（检验均值差）
obs_diff = arpu_b.mean() - arpu_a.mean()
pooled = np.concatenate([arpu_a, arpu_b])
n_b = len(arpu_b)
B = 5000
count_extreme = 0
for _ in range(B):
    perm = rng.permutation(pooled)
    diff = perm[:n_b].mean() - perm[n_b:].mean()
    if abs(diff) >= abs(obs_diff):
        count_extreme += 1
p_perm = (count_extreme + 1) / (B + 1)

print(f"均值差={obs_diff:+.2f} 元 | Mann-Whitney U p={p_u:.4f} | 置换检验 p={p_perm:.4f}")
```

#### 注意

计算置换检验 P 值时，分子加 1、分母加 1（即 `(极端次数 + 1) ÷ (B + 1)`），这样避免出现理论上不可能的 `P = 0.0000` 并保证有限样本下严格有效。

---
### 第 11 课 `【进阶精通】` 比率指标与 Delta Method：为什么直接按用户做 t 检验会算错 CTR
#### 核心内容

**一句话：这是工业界 A/B 实验面试含金量最高、日常业务中也最容易做错的一道题。**

这是工业界 A/B 实验面试含金量最高、日常业务中也最容易做错的一道题。

假设我们按 **`user_id`（用户）** 随机分流，但要评估的是以下比率指标（Ratio Metric）：
- **点击率 CTR** = `总点击数 ÷ 总曝光数` = `(∑ Clickᵢ) ÷ (∑ Impᵢ)`
- **客单价 AOV** = `总GMV ÷ 总订单数` = `(∑ GMVᵢ) ÷ (∑ Ordersᵢ)`
- **人均会话点击** = `总点击数 ÷ 总会话数`

**错误做法 1（直接把每次曝光当成独立样本做 Z 检验）**：一个刷了 500 次信息流的活跃用户贡献了 500 条曝光，这 500 条曝光**高度自相关**，违反了独立同分布（i.i.d.）假设！这样算出来的样本量虚高几十倍，标准误被严重低估，假阳性率可以飙升到 **20%–50%**。

**错误做法 2（先算每个用户的 CTRᵢ，再求均值做 t 检验）**：这改变了业务指标定义！它把刷了 1 次的用户和刷了 1,000 次的用户赋予相同权重，算出来的是“用户平均 CTR”，而不是大盘“总点击 ÷ 总曝光”。

**正确解法：Delta Method（德尔塔方法）**。把比率写成两个用户级随机变量的均值之比 `R = Ȳ ÷ X̄`（其中 `Yᵢ` 是用户 `i` 的点击数，`Xᵢ` 是用户 `i` 的曝光数），通过一阶泰勒展开得到大样本渐近方差：

`Var(Ȳ ÷ X̄) ≈ (1 ÷ n) × (1 ÷ μ_X²) × [Var(Y) + R² × Var(X) − 2 × R × Cov(X, Y)]`

- 注意到公式里那个关键的协方差项 **`− 2 × R × Cov(X, Y)`**！ 通常曝光越多的用户点击也越多（正相关），不可忽略该协方差项。
#### 核查与边界

- 等价且更直观的工程技巧叫**线性化（Linearization）**：为每个用户定义一个新指标 `Lᵢ = Yᵢ − R₀ × Xᵢ`，然后直接对 `Lᵢ` 做标准 Welch t 检验，连 CUPED 都能无缝衔接。

```python
import numpy as np
from scipy import stats

def delta_ratio_test(num_c, den_c, num_t, den_t):
    """按用户级聚合的比率指标双样本 Delta Method 检验（如 CTR = clicks / imps）"""
    def ratio_stats(y, x):
        n = len(y)
        mu_y, mu_x = y.mean(), x.mean()
        r = mu_y / mu_x
        var_y = y.var(ddof=1)
        var_x = x.var(ddof=1)
        cov_xy = np.cov(y, x, ddof=1)[0, 1]
        var_r = (var_y + (r ** 2) * var_x - 2 * r * cov_xy) / (n * (mu_x ** 2))
        return r, var_r

    r_c, var_c = ratio_stats(num_c, den_c)
    r_t, var_t = ratio_stats(num_t, den_t)
    diff = r_t - r_c
    se = np.sqrt(var_c + var_t)
    z = diff / se
    p = 2 * (1 - stats.norm.cdf(abs(z)))
    return r_c, r_t, diff, se, z, p

rng = np.random.default_rng(10)
n = 10000
# 模拟活跃度高度不均的用户曝光数
imp_c = rng.negative_binomial(n=2, p=0.1, size=n) + 1
imp_t = rng.negative_binomial(n=2, p=0.1, size=n) + 1
# 同一用户点击存在相关性（个体偏好 beta）
u_c = rng.beta(2, 18, size=n)
u_t = rng.beta(2.12, 18, size=n)
clk_c = rng.binomial(imp_c, u_c)
clk_t = rng.binomial(imp_t, u_t)

# 正确：Delta Method
rc, rt, diff, se_delta, z_d, p_d = delta_ratio_test(clk_c, imp_c, clk_t, imp_t)
# 错误：忽略用户相关性，直接按总曝光做双比例 Z 检验
p_pool = (clk_c.sum() + clk_t.sum()) / (imp_c.sum() + imp_t.sum())
se_naive = np.sqrt(p_pool * (1 - p_pool) * (1 / imp_c.sum() + 1 / imp_t.sum()))
p_naive = 2 * (1 - stats.norm.cdf(abs(diff) / se_naive))

print(f"CTR_A={rc:.4f}, CTR_B={rt:.4f}, diff={diff:+.4f}")
print(f"正确 Delta Method: SE={se_delta:.5f}, p={p_d:.4f}")
print(f"错误 曝光级 Z 检验: SE={se_naive:.5f}, p={p_naive:.4f} (标准误被严重低估!)")
```

运行这段代码，你会震撼地看到错误做法的标准误明显缩水，把本该谨慎对待的波动夸大为“极显著”！记住：**分析单元（曝光）≠ 随机化单元（用户）时，永远优先用 Delta Method 或聚类稳健标准误**。

---
### 第 12 课 `【核心必学】` 多重假设检验校正：Bonferroni、Holm 与 Benjamini-Hochberg FDR
#### 核心内容

**一句话：多重假设检验校正。**

如果你给公司老板 20 个完全随机、毫无用处的新方案，分别做一次 `α = 0.05` 的检验，至少出现 **1 个假阳性“奇迹赢家”** 的概率是多少？

计算一下：`1 − (1 − 0.05)²⁰ = 1 − 0.358 = 64.2%`。

如果一次性看 50 个指标或者切 50 个用户分群，假阳性几乎是 **92.3%**！这就是经典的**多重检验问题（Multiple Hypothesis Testing）**。解决思路取决于你想控制哪类总体错误率：

| 方法 | 控制目标 | 调整逻辑 | 特点与适用场景 |
| --- | --- | --- | --- |
| **Bonferroni** | FWER（至少出 1 个假阳性的概率 ≤ α） | 阈值改为 `α ÷ m`（等价 `p_adj = min(m × p, 1)`） | 较保守，适合 3–5 个核心版本（如 A/B/C/D）严控误报 |
| **Holm-Bonferroni** | FWER（严格强于 Bonferroni） | P 值从小到大排序，依次比 `α ÷ (m − k + 1)` | 同样严控 FWER，但功效严格高于 Bonferroni，直接替代前者 |
| **Benjamini-Hochberg (BH)** | **FDR（所有宣称显著中假阳性的期望占比 ≤ q）** | 排序后依次比 `(k ÷ m) × q` | 工业界看 10–100 个指标/特征探索时的黄金标准 |

**数值速算**：假设同时检验 `m = 5` 个指标，排序后的原始 P 值为 `[0.008, 0.018, 0.032, 0.045, 0.210]`，目标 `α = q = 0.05`：
- **Bonferroni**（阈值统一为 `0.05 ÷ 5 = 0.01`）：只有第 1 个（`0.008`）显著。
- **Holm**（阈值依次为 `0.010, 0.0125, 0.0167, 0.025, 0.05`）：第 1 个 `0.008 ≤ 0.010` 过关；第 2 个 `0.018 > 0.0125` 卡住停止，共 1 个显著。
#### 核查与边界

- **BH-FDR**（阈值依次为 `0.01, 0.02, 0.03, 0.04, 0.05`）：从大到小找**最后一个满足 `p_(k) ≤ (k/m)q` 的位置**——第 2 个 `0.018 ≤ 0.02` 满足（第 3 个 `0.032 > 0.03` 不满足），因此第 1、2 个均显著。

```python
import numpy as np
from statsmodels.stats.multitest import multipletests

pvals = np.array([0.008, 0.018, 0.032, 0.045, 0.210])
for method, label in [("bonferroni", "Bonferroni"), ("holm", "Holm"), ("fdr_bh", "BH-FDR")]:
    reject, p_adj, _, _ = multipletests(pvals, alpha=0.05, method=method)
    print(f"{label:11s} | 拒绝原假设: {reject.tolist()} | 校正后P值: {np.round(p_adj, 4).tolist()}")
```

**工程实践法则**：实验上线前必须在文档中锁定**唯一的主指标（OEC / North Star）**，避免多重检验稀释主决策功效；其余辅助指标与子群下钻一律走 BH-FDR 校正并标注“探索性发现”，需要二次独立实验验证后才能放量。

---
### 第 13 课 `【进阶精通】` 贝叶斯 A/B 测试：Beta-Binomial 共轭、胜出概率与期望损失
#### 核心内容

**一句话：贝叶斯 A/B 测试：Beta-Binomial 共轭、胜出概率与期望损失。**

频率学派只能回答“如果无效，数据有多反常”，而业务高管真正想听的是两句话：**“B 组比 A 组强的概率到底是多少？”** 和 **“如果我现在强行上线 B 组但选错了，平均会亏掉多少转化率？”**

**贝叶斯 A/B 测试**正好直接回答这两个问题！对于二元转化指标（点击/购买/留存），我们使用极优雅的 **Beta-Binomial 共轭模型**：
- 先验分布：`p ~ Beta(α₀, β₀)`（无信息均匀先验取 `α₀ = 1, β₀ = 1`；若已有历史转化率知识，如大致 5%，可取弱信息先验 `Beta(5, 95)` 相当于虚拟 100 名历史用户）。
#### 核查与边界

- 观测到 `n` 名用户、`x` 次转化后，后验分布自动闭式更新为：**`p | data ~ Beta(α₀ + x, β₀ + n − x)`**。

有了 A 组和 B 组的后验分布，我们只需蒙特卡洛抽样 100,000 次，即可直接算出三大决策指标：
1. **胜出概率（Probability to Beat Control）**：`P(p_B > p_A | data)`。
2. **相对提升后验分布与 95% 可信区间（Credible Interval）**：这里终于可以名正言顺地说“真实提升有 95% 概率落在这个区间内”！
3. **期望损失（Expected Loss / Risk of Choosing B）**：`E[max(p_A − p_B, 0)]`。相比“P 值是否小于 0.05”，部分商业平台（如 VWO、Optimizely 早期模块）更爱设置**“期望损失 < 0.05 个百分点（如 0.0005）即可拍板决策”**——因为即便 B 组真的不如 A 组，可能付出的平均代价也已被封顶在可接受范围内。

```python
import numpy as np

def bayesian_ab_conversion(n_c, x_c, n_t, x_t, prior_a=1, prior_b=1, draws=200000, seed=42):
    rng = np.random.default_rng(seed)
    post_c = rng.beta(prior_a + x_c, prior_b + n_c - x_c, size=draws)
    post_t = rng.beta(prior_a + x_t, prior_b + n_t - x_t, size=draws)

    prob_t_beats_c = (post_t > post_c).mean()
    diff = post_t - post_c
    loss_choose_t = np.maximum(post_c - post_t, 0).mean()
    loss_choose_c = np.maximum(post_t - post_c, 0).mean()
    ci = np.percentile(diff, [2.5, 97.5])
    return prob_t_beats_c, loss_choose_t, loss_choose_c, ci

prob, loss_t, loss_c, ci = bayesian_ab_conversion(n_c=20000, x_c=1000, n_t=20000, x_t=1060)
print(f"P(B 优于 A) = {prob*100:.2f}%")
print(f"选 B 的期望损失 = {loss_t*100:.4f} pp | 选 A 的期望损失 = {loss_c*100:.4f} pp")
print(f"绝对差值 95% 可信区间: [{ci[0]*100:+.3f}, {ci[1]*100:+.3f}] pp")
```

**别被“贝叶斯不怕偷看”的神话误导**：虽然贝叶斯后验更新本身在数学上一致，但如果你每天盯着 `P(B > A) > 95%` 只要一达标就立刻停实验上线，长期的假阳性率依然会显著升高！要安全提前停机，依然应配合**期望损失阈值**（越严格越小）或第 18 课的**序贯检验方法**。

---
## 阶段三：工业级 A/B 实验工程、SRM 排查与 CUPED 降方差（第 14–20 课）

### 第 14 课 `【核心必学】` 样本量估算、MDE 规划与护栏指标体系
#### 核心内容

**一句话：“实验要跑多久？”绝不能回答“先跑一周看看”。**

“实验要跑多久？”绝不能回答“先跑一周看看”。上线前必须算清**样本量（Sample Size）**与**最小可检测效应（Minimum Detectable Effect, MDE）**。

- MDE 不是主观期望的涨幅，而是**业务上值得你付出研发与维护成本去全量上线的最小真实提升**。 例如改版一个高流量收银台，只要转化率提升 +1%（相对）一年就能多赚 500 万元，那么 MDE 可以设为 +1%；但改动一个低频设置页，提升 +1% 一年只多赚 2,000 元，连服务器成本都不够，MDE 就不必抠那么小。

双比例双尾检验的每组样本量近似公式为：

`n ≈ [Z_{1−α/2} × √(2p̄(1−p̄)) + Z_{1−β} × √(p₁(1−p₁) + p₂(1−p₂))]² ÷ (p₂ − p₁)²`

其中 `p̄ = (p₁ + p₂) ÷ 2`。从分母 `(p₂ − p₁)²` 可以立刻读出一条铁律：**MDE 减半，所需样本量直接翻 4 倍！**

| 基线转化率 | 相对 MDE = +2% | 相对 MDE = +5% | 相对 MDE = +10% | 相对 MDE = +20% |
| --- | --- | --- | --- | --- |
| 1.0% | ~3,900,000 / 组 | ~630,000 / 组 | ~160,000 / 组 | ~41,000 / 组 |
| 5.0% | ~750,000 / 组 | ~120,000 / 组 | ~31,000 / 组 | ~8,000 / 组 |
#### 核查与边界

| 20.0% | ~155,000 / 组 | ~25,000 / 组 | ~6,500 / 组 | ~1,700 / 组 |

（注：上表基于双尾 `α = 0.05`、`Power = 0.80` 估算；你也可以直接回到第 1 课的互动实验室里精准计算任意参数组合）

```python
import numpy as np
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize

def sample_size_prop(p1, rel_mde, alpha=0.05, power=0.80):
    p2 = p1 * (1 + rel_mde)
    es = proportion_effectsize(p2, p1)
    n_per_group = NormalIndPower().solve_power(effect_size=es, alpha=alpha, power=power, alternative="two-sided")
    return int(np.ceil(n_per_group)), p2

for rel_mde in [0.02, 0.05, 0.10]:
    n_grp, p2 = sample_size_prop(0.05, rel_mde)
    print(f"5.0% → {p2*100:.2f}% (相对+{rel_mde*100:.0f}%) | 每组={n_grp:,} | 双组={2*n_grp:,}")
```

**三层指标体系防“拆东墙补西墙”**：一个成熟的实验方案文档必须同时定义三类指标，缺一不可：
1. **核心决策指标（OEC / Primary Metric）**：最好只有 1 个（至多 2 个），直接决定上线与否，如人均 7 日净营收、核心漏斗支付成功率。
2. **护栏指标（Guardrail Metrics）**：**绝不允许显著劣化**的安全底线，涵盖体验（Crash 率、P95 延迟、退款率、取消率）、生态（长期留存、投诉率）与数据健康（SRM）。
3. **诊断/拆解指标（Diagnostic Metrics）**：用于解释“为什么涨了或跌了”，例如曝光数、加购率、页面停留时长。

---
### 第 15 课 `【核心必学】` 随机化单元、SUTVA 违背与干扰问题：聚类与 Switchback 实验
#### 核心内容

**一句话：随机化单元、SUTVA 违背与干扰问题：聚类与 Switchback 实验。**

标准 A/B 实验最隐蔽、也最致命的理论假设叫做 **SUTVA（Stable Unit Treatment Value Assumption，个体处理值稳定性假设）**：每个用户的潜在结果只取决于**他自己**被分到了哪一组，而**不受其他用户分组状态的影响**。

在以下三类业务里，SUTVA 假设会失效：
- **双边市场（外卖、网约车、电商竞价）**：假设你把 50% 的司机分到 B 组给他们更快派单，结果 B 组司机抢走了本该属于 A 组司机的订单！此时 B 组看起来暴涨 +15%，A 组暴跌 −12%，**平台总单量一单没多，只是发生了内部蚕食（Cannibalization）**。
- **社交网络（好友裂变、点赞互动、群聊）**：A 组用户给 B 组好友发了个新功能邀请，A 组的效果会直接溢出到 B 组。
- **库存/预算共享（限量秒杀券、广告预算）**：如果 B 组用户更快抢光了限量库存，A 组用户的转化率就会被动下降。

根据干扰类型，选择正确的**随机化单元（Randomization Unit）**：

| 随机化单元 | 适用场景 | 核心优点 | 主要代价 / 风险 |
| --- | --- | --- | --- |
| `user_id`（最常用） | 独立工具、个人推荐 UI、个人通知 | 样本量大、跨会话体验一致 | 双边与社交场景易受溢出污染 |
| `device_id` / `cookie` | 未登录访客落地页、注册流程 | 覆盖匿名流量 | 同一人多设备会串组；换设备丢失追踪 |
| `session` / `request` | 瞬时检索排序校验 | 样本量极大 | 体验前后割裂，无法衡量长期留存 |
| **聚类随机（Cluster / Geo）** | 社区社交群、B2B 企业账号、线下门店 | 阻断群内溢出，捕捉真实网络效应 | 有效样本量是群数而非用户数，方差大幅上升 |
#### 核查与边界

| **时间轮换（Switchback）** | 同城网约车派单、外卖定价、即时物流 | 同城同一时刻供需共用一套策略，彻底消除抢单干扰 | 需设计**洗脱期（Burn-in）**防止上一时间片残余效应 |

**Switchback 实验设计实战要点**：以某网约车平台测试“动态调价算法”为例，把每天切分为 30 分钟或 1 小时的时间窗口，每个窗口随机分配 A 或 B 策略：
1. 若时间片过短（如 5 分钟），上一片留下的在途订单会严重污染下一片（Carry-over Effect）。
2. 为每个窗口开头留出 5–10 分钟的**洗脱期（丢弃不计入统计）**。
3. 统计检验**必须以「城市 × 时间片」为单位聚合**（`n = 时间片数量`），绝不能按订单数算 P 值。

```python
import numpy as np
from scipy import stats

# 模拟 14 天 × 12 个两小时时间片 = 168 个 Switchback 窗口（已扣除洗脱期）
rng = np.random.default_rng(2026)
n_blocks = 168
assign = rng.binomial(1, 0.5, size=n_blocks)
# 模拟真实时间周期基线 + +3.2% 订单增量
baseline = 1200 + 250 * np.sin(np.linspace(0, 14 * 2 * np.pi, n_blocks))
orders = baseline + assign * 38 + rng.normal(0, 95, size=n_blocks)

g_a = orders[assign == 0]
g_b = orders[assign == 1]
t_stat, p_val = stats.ttest_ind(g_b, g_a, equal_var=False)
print(f"时间片数: A={len(g_a)}, B={len(g_b)} | 均单差={g_b.mean()-g_a.mean():+.1f} | Welch p={p_val:.4f}")
```

---
### 第 16 课 `【核心必学】` SRM 样本比例失衡：高频静默失效问题
#### 核心内容

**一句话：SRM 样本比例失衡：高频静默失效问题。**

微软实验团队（Kohavi 等人）在数万场真实线上实验中总结出一条震耳欲聋的警钟：**超过 6% 的工业级 A/B 实验存在严重的样本比例失衡（Sample Ratio Mismatch, SRM），而一旦发生 SRM，实验中算出的所有 P 值、置信区间与提升幅度全部作废！**

> 🖼️ **配图占位（P-459）**：`assets/illustrations/statistics-ab-testing-causal-inference-course/02-ab-testing-srm-cuped-variance.webp`（16:9）—— 实验流量正交切分、样本比例失衡预警与实验前协变量降方差示意图。

举个真实感极强的例子：某团队按 50% / 50% 切分了 10 万用户，实验结束看到 **A 组 50,000 人、B 组 48,100 人（49.03% vs 50.97%）**。直觉上差距不到 1 个百分点似乎可忽略——算一下卡方检验：
- 预期每组：`98,100 ÷ 2 = 49,050` 人；
- `χ² = (50000 − 49050)² ÷ 49050 + (48100 − 49050)² ÷ 49050 = 36.80`；
#### 核查与边界

- 自由度 `df = 1` 时，**`P ≈ 1.3 × 10⁻⁹`（不到十亿分之一）！** 这绝对不是随机波动，而是系统里藏着一只大 Bug。

为什么“才少了 3.8% 的人”会彻底摧毁实验结论？因为**消失的那 1,900 人几乎从来不是随机消失的！** 如果他们是因为新版页面加载超时、低端安卓机闪退、或重定向丢失才没上报进组埋点，那么留下的 B 组全是高端机高意愿幸存者——即使新版转化率真实值暴跌，报表上也会显示“B 组显著暴涨 +8%”！

```python
import numpy as np
from scipy import stats

def check_srm(observed_counts, expected_ratios):
    """SRM 卡方拟合优度审计；P < 0.001 立即冻结结论"""
    obs = np.asarray(observed_counts, dtype=float)
    exp_r = np.asarray(expected_ratios, dtype=float)
    exp_r = exp_r / exp_r.sum()
    exp = obs.sum() * exp_r
    chi2, p_val = stats.chisquare(f_obs=obs, f_exp=exp)
    status = "FAIL(严重失衡)" if p_val < 0.001 else ("WARN(需排查)" if p_val < 0.01 else "PASS(正常)")
    return chi2, p_val, status

for name, obs in [("正常实验", [50000, 50120]), ("隐蔽杀手", [50000, 48100])]:
    c2, p, st = check_srm(obs, [0.5, 0.5])
    print(f"{name} {obs} | χ²={c2:.2f} | p={p:.2e} | {st}")
```

**SRM 六步排查清单**：
1. **分流阶段 vs 触发阶段**：对比“分配网关日志人数”与“实际曝光埋点人数”，定位是不是 B 组独有页面丢埋点。
2. **分维度切片扫描**：按 OS（iOS/Android/Web）、App 版本号、浏览器、新老客逐一跑 SRM，通常可快速定位异常旧版本。
3. **爬虫与机器人过滤**：若新策略改变了 URL 或 DOM，可能只触发或屏蔽了某一组的爬虫流量。
4. **分流哈希冲突**：检查新旧实验是否共用了同一个随机种子/Hash Salt（层与层之间必须**正交**，即 `hash(user_id + layer_salt)`）。
5. **跨天留存与重入**：新老实验切换时，检查实验前老用户是否因为缓存未刷新而滞留在某一组。
6. **实验前特征均衡性检验（A/A Check）**：对两组实验前 7 天的核心指标（如历史活跃、历史消费）做一次 Welch t 检验，任何 `P < 0.01` 的异常差异都提示分流泄漏。

---
### 第 17 课 `【核心必学】` 新奇效应、首因效应与星期周期：实验周期规划的实战纪律

即使你的样本量计算出来只要 2 天就够了，**也绝对不要只跑 2 天就草率全量！** 人类行为受时间周期与心理惯性的强烈支配，过短的实验周期会被三种时间效应扭曲：

1. **新奇效应（Novelty Effect）**：把首页按钮改成闪亮的新样式，老用户因为好奇狂点一通，第 1–3 天点击率暴涨 +18%，但第 10 天后跌回 +0.5% 甚至转负。
2. **首因效应（Primacy Effect，反向新奇）**：改了老用户熟悉的导航位置或快捷键，头 3 天老用户找不到北、投诉飙升、转化暴跌；但两周适应后，新布局效率反而显著优于旧版。
3. **星期效应（Day-of-Week Cycle）**：外卖、在线教育、SaaS 工具、电影票在工作日与周末的用户结构截然不同。只跑周二周三的数据，可能完全代表不了周六周日。

**如何诊断新奇/首因效应？（Cohort 衰减对比法）**
最有效的方法不是只看大盘每日折线图，而是把用户拆成两组：
- **新用户队列（New Users）**：从未见过旧版本，**免疫新奇效应与首因效应**。
- **老用户队列（Existing Users）**：熟悉旧版本。

如果发现老用户的实验提升从第 1 天的 `+15%` 逐日滑坡到第 14 天的 `+2%`，而新用户的提升从第 1 天起就稳在 `+2%` 左右——你精准捕获了新奇效应！真实的长期收益更接近 **`+2%`**。

```python
import numpy as np

# 模拟 14 天老用户（含新奇衰减）与新用户（真实稳态）的每日相对提升(%)
days = np.arange(1, 15)
true_lift = 2.0
lift_existing = true_lift + 14.0 * np.exp(-days / 3.0)
lift_new = np.full_like(days, true_lift, dtype=float)

print("天数 | 老用户提升(%) | 新用户提升(%) | 差值(新奇效应估计)")
for d, le, ln in zip(days[[0, 2, 6, 9, 13]], lift_existing[[0, 2, 6, 9, 13]], lift_new[[0, 2, 6, 9, 13]]):
    print(f" D{d:02d} | {le:12.2f}% | {ln:12.2f}% | {le - ln:+.2f} pp")
```

**实验周期规划三条铁律**：
- 最短至少跑满 **1 个完整星期（7 天）**；涉及消费决策、订阅续费或可能引发习惯迁移的改版，至少跑满 **2–4 个完整星期（14–28 天）**。
- 避开重大法定节假日、双 11 大促等异常脉冲周期，除非你的实验目标本来就是验证大促玩法。
- **长期 Holdout 反转实验**：对于重磅产品改版，可保留 1%–5% 的全局长期对照组跑 1–3 个月，专门验证短期指标涨幅是否转化为长期净留存。

---

### 第 18 课 `【进阶精通】` 偷看问题（Peeking）与序贯检验：mSPRT 与 Alpha Spending
#### 核心内容

**一句话：实验跑了 3 天，产品经理每隔半小时刷新一次看板：“快看。**

实验跑了 3 天，产品经理每隔半小时刷新一次看板：“快看！今天 `P = 0.032` 了，是否可以提前全量上线？”

- 这就是工业界臭名昭著的 **偷看问题（Peeking Problem / Optional Stopping）**。 传统固定样本量假设检验的 `α = 0.05` 承诺**只对“提前锁定样本量后看最后一次”有效**。 如果你在实验期间每天偷看一次、只要 `P < 0.05` 就立刻宣布胜利停机，真实的一类错误（假阳性率）会暴涨到多夸张？
- 用 Python 跑 3,000 次纯随机 A/A 模拟验证一下：

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(7)
n_sims = 3000
look_points = [200, 400, 600, 800, 1000, 1500, 2000, 3000, 4000, 5000]
fp_fixed = 0
fp_peek = 0

for _ in range(n_sims):
    # A/A 两组完全来自同一正态分布（真实效应 = 0）
    a = rng.normal(0, 1, max(look_points))
    b = rng.normal(0, 1, max(look_points))
    # 1. 固定样本量只在最后看一次
    _, p_end = stats.ttest_ind(a, b)
    if p_end < 0.05:
        fp_fixed += 1
    # 2. 在 10 个节点不断偷看，任何一次显著即停
    hit = False
    for k in look_points:
        _, pk = stats.ttest_ind(a[:k], b[:k])
        if pk < 0.05:
            hit = True
            break
    if hit:
        fp_peek += 1

print(f"固定只看最后 1 次假阳性率: {fp_fixed/n_sims*100:.2f}% (预期 ~5.0%)")
print(f"偷看 10 次早停假阳性率:     {fp_peek/n_sims*100:.2f}% (严重膨胀!)")
```

你会亲眼看到假阳性率从 `5%` 飙升到 **18%–22%**（偷看越频繁，越接近 100% 必中假阳性）。

**合法早停的两大武器**：
1. **Alpha Spending / 群序贯检验（Group Sequential Testing, GST）**：提前规划好有限次检查点（如进度 25%、50%、75%、100%），使用 **O'Brien-Fleming 边界**把 `α = 0.05` 的预算科学分配出去——前期门槛极高（如进度 25% 时需 `P < 0.0001` 才能停），后期逐步放宽到 `P ≈ 0.044`，既保证总假阳性严格 ≤ 5%，又能在遇到超大收益或重大故障时安全早停。
2. **mSPRT（混合序贯概率比检验 / Always-Valid P-values）**：允许工程师**随时任意频率偷看**甚至持续监控！它不再基于单次 P 值，而是维护一个似然比鞅（Likelihood Ratio Martingale），只要总误报边界 `1 ÷ Λₙ ≤ α` 触发即可合法停止（Optimizely、Statsig 等现代平台已内置该算法）。

| 方法 | 是否允许随时偷看 | 中期止损/早赢能力 | 统计功效损失 | 适用场景 |
| --- | --- | --- | --- | --- |
| 固定样本检验（Fixed Horizon） | 严禁 | 无 | 0%（基准） | 周期短、流量稳的常规实验 |
| O'Brien-Fleming GST | 仅限预设检查点 | 强（大效应早停） | 极小（~2%–4%） | 临床试验、高风险核心发版 |
#### 核查与边界

| mSPRT（Always-valid） | 随时无限次 | 极强 | 中等（需多 10%–25% 样本） | 实时看板、自动化灰度发布 |

---
### 第 19 课 `【进阶精通】` CUPED 降方差实战：用实验前协变量砍掉 30%–50% 实验时长
#### 核心内容

**一句话：CUPED 降方差实战：用实验前协变量砍掉 30%–50% 实验时长。**

当你面对一个关键业务指标（如月留存、ARPU、搜索人均成交额），算完样本量发现“需要跑 6 周”，业务方急得跳脚时，微软 Deng 等人在 2013 年提出的 **CUPED（Controlled-experiment Using Pre-Experiment Data）** 就是你的核武器！

**核心思想**：一个用户在实验期间花了多少钱 `Y`，很大程度上由**他实验前本身就是不是高消费用户 `X`** 决定。这种“自带的个人体质差异”在 A/B 两组之间纯属背景噪声，把 `Var(Y)` 撑得很大。CUPED 的想法就是：**用每个用户实验前的数据把这部分固有噪声减去！**

构造调整后的新指标：

`Y_cuped = Y − θ × (X − E[X])`

三个令人拍案叫绝的数学性质：
1. **严格无偏**：因为 `X` 取自实验分流之前，A/B 两组 `E[X]` 相等，所以 **`E[Y_cuped_B − Y_cuped_A] = E[Y_B − Y_A]`**，真实实验效果丝毫不被改变。
2. **最优系数 `θ`**：用合并样本计算 `θ = Cov(X, Y) ÷ Var(X)`（其实等价于单变量 OLS 回归斜率）。
3. **方差缩减比例**：**`Var(Y_cuped) = Var(Y) × (1 − ρ²)`**，其中 `ρ` 是 `X` 与 `Y` 的相关系数。
   - 如果 `ρ = 0.50`：方差缩减 **25%**（省 25% 流量/时间）；
   - 如果 `ρ = 0.70`：方差缩减 **49%**（直接省一半时间）；
#### 核查与边界

   - 如果 `ρ = 0.80`：方差缩减 **64%**。

下面用 Python 完整演示一次 CUPED 实战，亲眼看同一个未显著的实验如何被 CUPED 精准剥离噪声：

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(2026)
n = 4000
# 实验前 14 天用户历史消费 X（两组同分布）
x_c = rng.lognormal(4.0, 0.8, size=n)
x_t = rng.lognormal(4.0, 0.8, size=n)
# 实验期消费 Y：高度依赖历史习惯 X，加上 B 组真实微弱提升 +2.8 元
y_c = 0.82 * x_c + rng.normal(12.0, 28.0, size=n)
y_t = 0.82 * x_t + rng.normal(12.0 + 2.8, 28.0, size=n)

# 1. 原始 Welch t 检验
diff_raw = y_t.mean() - y_c.mean()
t_raw, p_raw = stats.ttest_ind(y_t, y_c, equal_var=False)

# 2. 计算合并样本最优 theta（防止按组分别拟合引入偏倚）
x_all = np.concatenate([x_c, x_t])
y_all = np.concatenate([y_c, y_t])
theta = np.cov(x_all, y_all, ddof=1)[0, 1] / np.var(x_all, ddof=1)
rho = np.corrcoef(x_all, y_all)[0, 1]

x_mean = x_all.mean()
y_cuped_c = y_c - theta * (x_c - x_mean)
y_cuped_t = y_t - theta * (x_t - x_mean)

diff_cuped = y_cuped_t.mean() - y_cuped_c.mean()
t_cuped, p_cuped = stats.ttest_ind(y_cuped_t, y_cuped_c, equal_var=False)
var_reduction = 1 - (np.var(np.concatenate([y_cuped_c, y_cuped_t]), ddof=1) / np.var(y_all, ddof=1))

print(f"相关系数 ρ={rho:.3f} | 理论缩减={rho**2*100:.1f}% | 实测方差缩减={var_reduction*100:.1f}%")
print(f"原始检验:   diff={diff_raw:+.2f}, p={p_raw:.4f}")
print(f"CUPED 检验: diff={diff_cuped:+.2f}, p={p_cuped:.4f}")
```

**CUPED 三大红线（违反任意一条立刻制造虚假显著）**：
1. **协变量 `X` 必须严格取自实验分流之前**！绝不能用实验期的页面停留或点击数当协变量（否则引发严重的处理后变量污染）。
2. **`θ` 必须在 A+B 合并数据上统一估计一次**，且事先检验 `X` 在 A/B 两组之间无显著差异（无泄漏）。
3. **进阶延伸（CUPAC）**：如果单一历史指标相关性不够强，可以用机器学习模型（LightGBM）仅基于**实验前特征**预测 `Ŷ`，再把 `Ŷ` 作为协变量代入 CUPED（注意采用交叉拟合 Cross-fitting 防过拟合）。

---
### 第 20 课 `【进阶精通】` 异质性处理效应（HTE）与交互检验：拒绝事后捞赢家

一次实验整体不显著（`+0.3%`，`P = 0.62`），不甘心的同事立刻按省份、手机型号、年龄段、新老客切了 25 个子群，惊喜地喊道：“快看！iOS 二线城市 25–30 岁女性暴涨 +14%（`P = 0.012`），能否仅对该人群全量上线？”

这是工业界最高发的伪科学之一——**事后子群捞赢家（Post-hoc Subgroup Fishing）**。不仅多重检验让假阳性爆表，还有一个更常见的统计谬误：**“A 子群显著、B 子群不显著” ≠ “A 子群效果显著强于 B 子群”！**

正确检验**异质性处理效应（Heterogeneous Treatment Effect, HTE）**的方法是**交互项回归（Interaction Test）**：

`Y = β₀ + β₁ × T + β₂ × G + β₃ × (T × G) + ε`

其中 `T` 是实验组指示变量（0/1），`G` 是预先指定的子群变量（例如是否新客 0/1）。**决定“两群效果是否真的不同”的唯一钥匙，是交互项系数 `β₃` 是否显著**（并且应配合稳健标准误 `HC3` 及多重校正）。

```python
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

rng = np.random.default_rng(12)
n = 8000
t = rng.binomial(1, 0.5, size=n)
is_new = rng.binomial(1, 0.35, size=n)
# 老客效果 +0.5，新客真实效果 +4.0（交互项真实值 = +3.5）
y = 20.0 + 0.5 * t - 5.0 * is_new + 3.5 * (t * is_new) + rng.normal(0, 12.0, size=n)

df = pd.DataFrame({"y": y, "t": t, "is_new": is_new})
model = smf.ols("y ~ t * is_new", data=df).fit(cov_type="HC3")
print(model.summary().tables[1])
print(f"\n交互项 t:is_new 估计={model.params['t:is_new']:+.2f}, p={model.pvalues['t:is_new']:.4f}")
```

**HTE 实战黄金纪律**：
1. **事前注册（Pre-registration）**：只对上线前文档中明确有业务假说支撑的 1–3 个核心维度（如新老客、高低活）做确认性 HTE 检验。
2. **多重校正**：一旦横向扫描 5 个以上维度，强制走 BH-FDR 校正。
3. **Holdout 复验**：事后意外发现的“神仙子群”，先当作新假设，单独开一轮针对该人群的新实验确认，不要直接全量推送。

---

## 阶段四：准实验因果推断：当 A/B 实验无法落地时（第 21–26 课）

### 第 21 课 `【核心必学】` 因果图（DAG）：混杂、中介与对撞偏倚为什么不能乱控变量
#### 核心内容

**一句话：因果图（DAG）：混杂、中介与对撞偏倚为什么不能乱控变量。**

很多数据分析师的本能是：“既然怕漏掉变量，那我把表里所有字段全塞进回归模型控制住，不就最稳了吗？”——**Judea Pearl 的因果有向无环图（DAG）用铁的数学证明：控制错变量，反而会亲手制造虚假因果！**

> 🖼️ **配图占位（P-460）**：`assets/illustrations/statistics-ab-testing-causal-inference-course/03-causal-dag-did-rdd-panel.webp`（16:9）—— 因果有向无环图混杂阻断、双重差分平行趋势与断点回归跳跃图。

所有复杂业务因果图，都是由以下三种基本三元结构拼接而成的：

| 结构类型 | 箭头方向 | 不控制中间变量 M/Z/C 时 | 强行控制该变量后 | 实战铁律 |
| --- | --- | --- | --- | --- |
| **混杂结构（Fork / Confounder）** | `X ← Z → Y` | 后门路径打开，产生伪相关偏倚 | **后门路径被阻断，得到真实因果！** | **必须控制**（如年龄、历史消费） |
| **中介结构（Chain / Mediator）** | `X → M → Y` | 保留完整总因果效应 | 截断了中介路径，只剩直接效应（**过度控制偏倚**） | 评估总效应时**绝不控制** |
| **对撞结构（Collider）** | `X → C ← Y` | 路径天然关闭，无偏！ | **亲手打开伪相关路径（对撞偏倚）！** | **严禁控制或按 C 筛选！** |

#### 经典对撞偏倚案例（柏克森悖论 / 好莱坞悖论）

假设“颜值（X）”和“演技（Y）”在普通人群中完全独立无关，但只有**颜值或演技至少一样突出的人才能当上一线明星（C = 1）**。一旦你只分析“一线明星样本”（隐性控制了对撞节点 C），就会惊奇地发现：演技差的明星颜值极高，颜值平平的明星演技封神——呈现出强烈的**虚假负相关**！

在业务数据里，最常踩的对撞坑是**按“已成交用户”或“已投诉用户”或“实验后活跃用户”做筛选分析**。下面用 Python 验证这一反直觉现象：

```python
import numpy as np
import statsmodels.api as sm

rng = np.random.default_rng(77)
n = 10000
# 颜值 X 与 演技 Y 完全独立
talent = rng.normal(0, 1, n)
looks = rng.normal(0, 1, n)
# 对撞变量：只要综合突出就能出道成为明星 C
star = ((talent + looks) > 1.2).astype(int)

print(f"全人群相关系数: {np.corrcoef(talent, looks)[0, 1]:+.4f} (真实为 0)")
print(f"只看明星子群相关: {np.corrcoef(talent[star==1], looks[star==1])[0, 1]:+.4f} (制造出虚假负相关!)")

# 对比回归控制对撞变量前后
X_raw = sm.add_constant(looks)
X_ctrl = sm.add_constant(np.column_stack([looks, star]))
print(f"未控 C 时 looks 系数: {sm.OLS(talent, X_raw).fit().params[1]:+.4f}")
print(f"强控 C 后 looks 系数: {sm.OLS(talent, X_ctrl).fit().params[1]:+.4f}")
```

**后门准则（Backdoor Criterion）实操一句话**：在画出的业务 DAG 里，找出所有从 `X` 出发**箭头指向 `X`（逆行出发）**再通往 `Y` 的“后门路径”，选出一组能够阻断所有后门路径、且**不含任何 `X` 的后代节点（中介与对撞）**的变量集合进行控制。

---
### 第 22 课 `【核心必学】` 潜在结果框架（Rubin 因果模型）：ATE、ATT、CATE 与选择偏倚
#### 核心内容

**一句话：潜在结果框架（Rubin 因果模型）：ATE、ATT、CATE 与选择偏倚。**

如果说 DAG 帮我们画清因果地图，那么 **Rubin 潜在结果框架（Potential Outcomes Framework）** 则定义了我们到底在测量什么数。

对任意一位用户 `i`，在平行宇宙里同时存在两个潜在结果：
- `Yᵢ(1)`：如果他接受了干预（如发了 20 元券）会产生的消费额；
- `Yᵢ(0)`：如果他没有接受干预会产生的消费额。

用户 `i` 的**个体因果效应（ITE）**是 `τᵢ = Yᵢ(1) − Yᵢ(0)`。但**因果推断的根本难题（Fundamental Problem of Causal Inference）**在于：**现实世界里每个人只能活在一个宇宙里，你永远不可能同时观测到 `Yᵢ(1)` 和 `Yᵢ(0)`！**

于是我们将目光转向可估计的群体期望值：

| 指标 | 公式 | 商业含义 | 适用决策 |
| --- | --- | --- | --- |
| **ATE**（平均处理效应） | `E[Y(1) − Y(0)]` | 对**全量用户**都施加策略的平均增量 | 决定全站功能上线 |
| **ATT**（处理组平均效应） | `E[Y(1) − Y(0) \| T = 1]` | 对**当前实际领了补贴的那批人**的平均增量 | 复盘已定向投放的历史补贴 ROI |
| **CATE**（条件平均效应） | `E[Y(1) − Y(0) \| X = x]` | 特定特征画像人群的平均增量 | 精细化发券与 Uplift 定向排序 |

**为什么观察数据里的简单组间差值会骗人？** 把它做一次恒等代数拆解，你会彻底看清一切因果方法存在的意义：

`E[Y | T=1] − E[Y | T=0] = [E[Y(1) − Y(0) | T=1]] + [E[Y(0) | T=1] − E[Y(0) | T=0]]`

- 第一项：**处理组真实因果效应 ATT**；
- 第二项：**选择偏倚（Selection Bias）**——哪怕完全不干预，领券那群人（`T=1`）原本就比没领券那群人（`T=0`）更有购买力吗？

#### 核查与边界

- **随机化（A/B 实验）为什么被称为金标准？** 因为随机分配让 `T` 独立于 `(Y(1), Y(0))`，使 `E[Y(0) | T=1] = E[Y(0) | T=0]`，**第二项选择偏倚归零** 而接下来第 23–26 课的 PSM、IPW、DID、RDD、IV 和 SCM，本质上全是在**无法随机化时，想尽一切办法把“选择偏倚”逼近于 0** 的聪明技巧。

下面用 Python 在一个拥有“上帝视角（同时生成 `Y(0)` 和 `Y(1)`）”的模拟世界里，亲眼拆解观测差值 = 真实 ATT + 选择偏倚：

```python
import numpy as np

rng = np.random.default_rng(22)
n = 10000
# 潜在消费力潜变量
ability = rng.normal(100, 20, size=n)
# 平行宇宙里的两个潜在结果（真实因果效应固定为 +15 元）
y0 = ability + rng.normal(0, 10, size=n)
y1 = y0 + 15.0

# 情况一：自发领券（高消费力人群更爱领券，产生严重选择偏倚）
t_obs = (ability + rng.normal(0, 12, size=n) > 105).astype(int)
y_obs = np.where(t_obs == 1, y1, y0)
naive_obs = y_obs[t_obs == 1].mean() - y_obs[t_obs == 0].mean()
att_true = (y1[t_obs == 1] - y0[t_obs == 1]).mean()
sel_bias = y0[t_obs == 1].mean() - y0[t_obs == 0].mean()

# 情况二：随机 A/B 实验
t_rct = rng.binomial(1, 0.5, size=n)
y_rct = np.where(t_rct == 1, y1, y0)
ate_rct = y_rct[t_rct == 1].mean() - y_rct[t_rct == 0].mean()

print(f"观察数据 | 观测差值={naive_obs:+.2f} = 真实ATT({att_true:+.2f}) + 选择偏倚({sel_bias:+.2f})")
print(f"随机实验 | 观测差值={ate_rct:+.2f} (选择偏倚已被归零!)")
```

你会看到：明明真实因果效应只有 `+15.00` 元，自发领券的观察差值却虚高到 `+38` 元以上，因为超过一半都是原本就有钱的“选择偏倚”。

---
### 第 23 课 `【核心必学】` 倾向得分匹配（PSM）与逆概率加权（IPW）：SMD < 0.1 平衡检验
#### 核心内容

**一句话：假设公司上个月上线了“黑金会员”，没做 A/B 实验，所有用户自由选择是否开通。**

假设公司上个月上线了“黑金会员”，没做 A/B 实验，所有用户自由选择是否开通。待回答的问题：“开黑金会员到底让用户的月消费增加了多少？”

- 显然直接对比会员与非会员存在巨大选择偏倚（有钱人才开会员）。
- 如果在**条件独立假设（CIA：所有影响开通和消费的关键混杂因子 `X` 都已观测到）**以及**正性假设（`0 < e(X) < 1`，任意特征画像的人既有开通的也有未开通的）**下，**倾向得分 `e(X) = P(T = 1 | X)`**（用户开通会员的概率）可以把高维混杂压缩成一维标量。

两种主流落地方法：
1. **PSM（倾向得分匹配）**：给每个已开通会员的用户（`T=1`），在未开通人群里找一个**倾向得分最接近**（且卡尺 `caliper` 足够窄，如 `0.2 × SD(logit e)`）的“双胞胎”，对比配对后的均值差，得到 **ATT**。
2. **IPW（逆概率加权）**：不丢弃未匹配样本！给每位已处理用户赋予权重 `1 ÷ e(Xᵢ)`，给每位未处理用户赋予权重 `1 ÷ (1 − e(Xᵢ))`，把样本重新加权成“虚拟随机化人群”，直接估计 **ATE**。

**最核心的成败检验：协变量平衡性检验（SMD < 0.1）**！不要只看倾向得分直方图漂亮不漂亮，必须检查每一个关键特征的**标准化均值差（Standardized Mean Difference, SMD）**：
- `SMD = |μ_T − μ_C| ÷ √[(σ_T² + σ_C²) ÷ 2]`
- 匹配或加权**后**，所有关键特征的 `SMD` 必须压到 **`< 0.10`**（严格标准 `< 0.05`）。

```python
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

rng = np.random.default_rng(42)
n = 5000
income = rng.normal(0, 1, n)
freq = rng.normal(0, 1, n)
# 高收入、高频用户更容易开会员
logit_p = -0.3 + 0.9 * income + 0.8 * freq
t = rng.binomial(1, 1 / (1 + np.exp(-logit_p)))
# 真实会员因果效应 = +50 元
y = 200 + 80 * income + 60 * freq + 50 * t + rng.normal(0, 30, n)

df = pd.DataFrame({"income": income, "freq": freq, "t": t, "y": y})

# 1. 估计倾向得分 e(X)
ps = LogisticRegression().fit(df[["income", "freq"]], df["t"]).predict_proba(df[["income", "freq"]])[:, 1]
ps = np.clip(ps, 0.02, 0.98)  # 截尾防止极端权重爆炸
df["ps"] = ps

# 2. 朴素对比 vs IPW（Hájek 归一化稳定估计量）
naive = df.loc[df.t == 1, "y"].mean() - df.loc[df.t == 0, "y"].mean()
w1 = df["t"] / df["ps"]
w0 = (1 - df["t"]) / (1 - df["ps"])
ipw_ate = np.sum(w1 * df["y"]) / np.sum(w1) - np.sum(w0 * df["y"]) / np.sum(w0)

def smd(col, w1_arr=None, w0_arr=None):
    x1, x0 = df.loc[df.t == 1, col], df.loc[df.t == 0, col]
    if w1_arr is None:
        m1, m0 = x1.mean(), x0.mean()
        v1, v0 = x1.var(), x0.var()
    else:
        m1 = np.average(x1, weights=w1_arr)
        m0 = np.average(x0, weights=w0_arr)
        v1 = np.average((x1 - m1) ** 2, weights=w1_arr)
        v0 = np.average((x0 - m0) ** 2, weights=w0_arr)
    return abs(m1 - m0) / np.sqrt((v1 + v0) / 2)

print(f"朴素差异: {naive:+.1f} 元 (严重高估!) | IPW 估计 ATE: {ipw_ate:+.1f} 元 (真值=+50.0)")
for col in ["income", "freq"]:
    print(f"特征 {col:6s} | 加权前 SMD={smd(col):.3f} | 加权后 SMD={smd(col, w1[df.t==1], w0[df.t==0]):.3f}")
```

#### 提醒

PSM/IPW 的死穴是**无法消除未观测混杂（Unobserved Confounding）**！如果会员开通还取决于一个你表里根本没记下来的变量（比如“家里刚添二胎”），PSM 做得再漂亮依然有偏。所以汇报时务必补充敏感性分析（如 Rosenbaum Bounds）并坦诚说明CIA假设边界。

---
### 第 24 课 `【核心必学】` 双重差分（DID）：平行趋势检验、事件研究法与双向固定效应陷阱
#### 核心内容

**一句话：双重差分（DID）：平行趋势检验、事件研究法与双向固定效应陷阱。**

当你有**干预前和干预后的多期面板数据**，并且能找到一批没有接受干预的可比对照群体（比如 A 批 200 家门店上线了新收银系统，B 批 300 家门店暂未上线）时，**双重差分（Difference-in-Differences, DID）**是商业界使用频率最高、可信度极强的准实验武器。

DID 的核心逻辑是——**做两次减法**：
- 第一次减法（前后差）：扣除每个组自己**不随时间变化的固有体质差异**（比如门店面积、地段、老客底盘）；
- 第二次减法（组间差）：扣除所有门店**共同经历的外部时间趋势**（比如节假日、宏观消费回暖、竞品停业）。

公式：**`DID = (Y_{处理,后} − Y_{处理,前}) − (Y_{对照,后} − Y_{对照,前})`**

回归方程写法：`Y_{it} = α + β × Treatedᵢ + γ × Postₜ + δ × (Treatedᵢ × Postₜ) + ε_{it}`，交互项系数 **`δ`** 就是因果效应估计值。

- **数值速算**：上线前处理门店日均 GMV 为 100 万、对照门店为 80 万（固有差距 +20 万）；上线后处理门店涨到 128 万（+28 万）、对照门店涨到 92 万（大盘共性涨了 +12 万）。 那么 DID 真实增量 = `(128 − 100) − (92 − 80) = 28 − 12 = +16 万`。

**DID 唯一生死命脉：平行趋势假设（Parallel Trends）**
“如果当初没有上线新系统，处理门店和对照门店的走势应该保持平行。”你无法直接观测反事实，但可以通过**事件研究法（Event Study）**检查干预前的多期动态系数（`k = −4, −3, −2` 相对于基准期 `k = −1`）：
- 如果所有**干预前系数**都稳稳围绕 0 波动且 95% CI 跨越 0，平行趋势大概率可信；
- 如果干预前处理组就已经一路飙升（事前显著上升），DID 结果立刻不可信。

```python
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

rng = np.random.default_rng(24)
n_units = 200
t_periods = np.arange(-3, 4)  # t = -3,-2,-1 为事前，0,1,2,3 为事后
rows = []
for i in range(n_units):
    treated = 1 if i < 80 else 0
    unit_fe = rng.normal(50 + 18 * treated, 8)  # 固有体质差异
    for t in t_periods:
        time_fe = 3.5 * t + (5 if t == 1 else 0)  # 共同宏观趋势与冲击
        eff = 9.0 if (treated == 1 and t >= 0) else 0.0  # 真实因果效应 = +9.0
        y = unit_fe + time_fe + eff + rng.normal(0, 4.0)
        rows.append((i, t, treated, 1 if t >= 0 else 0, y))

df = pd.DataFrame(rows, columns=["unit", "t", "treated", "post", "y"])
# 标准 DID + 按个体聚类稳健标准误（面板数据必须聚类！）
mod_did = smf.ols("y ~ treated * post", data=df).fit(cov_type="cluster", cov_kwds={"groups": df["unit"]})
print(f"DID 估计效应: {mod_did.params['treated:post']:+.2f} (真值=+9.00), p={mod_did.pvalues['treated:post']:.2e}")

# 事件研究法（以 t = -1 为基准期）
df["rel_t"] = df["t"].where(df["treated"] == 1, -1)
es_mod = smf.ols("y ~ C(unit) + C(t) + C(rel_t, Treatment(reference=-1))", data=df).fit(
    cov_type="cluster", cov_kwds={"groups": df["unit"]}
)
print("\n事件研究法动态系数（事前应接近 0，事后应接近 +9）:")
for k in [-3, -2, 0, 1, 2, 3]:
    key = f"C(rel_t, Treatment(reference=-1))[T.{k}]"
    print(f"  t={k:+d} | 估计={es_mod.params[key]:+6.2f} | p={es_mod.pvalues[key]:.3f}")
```

- **进阶注意：双向固定效应（TWFE）错期上线陷阱**！ 当不同城市分批上线（Staggered Rollout，如第 1 月上 10 城、第 3 月上 20 城、第 6 月上 30 城）且效果随时间增强时，传统 TWFE 回归会把“**已经先上线的老城市**”偷偷当成“**后上线新城市的对照组**”，甚至把真实的正效应算成**负数**！
#### 核查与边界

- 错期上线场景请改用 **Callaway-Sant'Anna** 或 **Sun-Abraham** 稳健估计量。 此外，面板数据务必使用**个体聚类稳健标准误**，否则会严重低估误差。

---
### 第 25 课 `【进阶精通】` 断点回归（RDD）与工具变量（IV / 2SLS）：利用自然阈值与外生冲击

当连平行趋势面板数据也没有时，经济学家和顶配数据科学家还有两把手术刀——**RDD** 和 **IV**。

#### 1. 断点回归设计（RDD：Regression Discontinuity Design）
很多业务规则自带“硬阈值”：信用分 `≥ 650` 才给授信额度、月消费 `≥ 1,000` 元自动升 VIP、评分 `≥ 4.5` 分上首页精选。此时，**649 分的用户和 651 分的用户几乎长得一模一样**，唯一区别只是跨过了那条规则门槛。
- **清晰断点（Sharp RDD）**：过阈值 100% 触发处理，否则 0%。
- **模糊断点（Fuzzy RDD）**：过阈值后接受处理的概率显著跳升（如从 15% 跳到 75%），用局部 IV 估计。
- **核心前提与必做校验**：运行变量在阈值处不能被人为精准操控（例如发现 649 分极少、650 分异常扎堆，需跑 **McCrary 密度检验**）；并且其他无关协变量（年龄、性别）在阈值两侧必须连续无跳跃。

#### 2. 工具变量法（IV / 2SLS 两阶段最小二乘）
面对严重未观测混杂（如用户是否使用“极速达”服务受其未观测到的紧急需求影响），如果能找到一个**外生工具变量 `Z`**（比如随机发送的极速达免邮提醒、或当地当天的暴雨天气）：
- **相关性（Relevance）**：`Z` 显著影响处理 `T`（第一阶段回归 **`F 统计量 > 10`**，否则叫弱工具变量，偏倚会被放大数倍）；
- **排他性约束（Exclusion Restriction）**：`Z` **只能**通过 `T` 影响 `Y`，绝不能有直连箭头 `Z → Y`（无法用统计检验直接证明，全靠业务论证）；
- **单调性（Monotonicity）**：不存在“因为给了免邮券反而坚决不用”的反向违抗者（Defiers）。

```python
import numpy as np
import statsmodels.api as sm

rng = np.random.default_rng(25)
# === A. Sharp RDD 示例 ===
n = 4000
score = rng.uniform(550, 750, size=n)  # 信用分运行变量
cutoff = 650
c_s = score - cutoff
treated_rdd = (score >= cutoff).astype(int)
# 真实局部效应 = +12.0，且随信用分本身平滑上升
y_rdd = 50 + 0.35 * c_s + 12.0 * treated_rdd + rng.normal(0, 8.0, size=n)

# 仅取阈值附近带宽 ±30 分做局部线性回归（允许两侧斜率不同）
bw = np.abs(c_s) <= 30
X_rdd = sm.add_constant(np.column_stack([treated_rdd[bw], c_s[bw], (treated_rdd * c_s)[bw]]))
rdd_res = sm.OLS(y_rdd[bw], X_rdd).fit(cov_type="HC3")
print(f"RDD 局部效应(带宽±30): {rdd_res.params[1]:+.2f} (真值=+12.00), p={rdd_res.pvalues[1]:.2e}")

# === B. IV / 2SLS 手工演示（随机鼓励邮件 Z → 开通功能 T → 留存评分 Y）===
u_unobs = rng.normal(0, 1, size=n)  # 未观测强混杂
z_iv = rng.binomial(1, 0.5, size=n)  # 外生工具变量
t_iv = (0.55 * z_iv + 0.7 * u_unobs + rng.normal(0, 0.4, size=n) > 0.35).astype(int)
y_iv = 10.0 + 4.0 * t_iv + 5.0 * u_unobs + rng.normal(0, 1.5, size=n)  # 真实效应 = +4.0

# 朴素 OLS（受 U 污染严重高估）
ols_b = sm.OLS(y_iv, sm.add_constant(t_iv)).fit().params[1]
# 2SLS 第一阶段：用 Z 预测 T_hat，并检查 F 统计量
stage1 = sm.OLS(t_iv, sm.add_constant(z_iv)).fit()
f_stat = stage1.fvalue
t_hat = stage1.fittedvalues
# 2SLS 第二阶段：仅做点估计展示（生产环境请用 linearmodels.IV2SLS 获取正确 SE）
iv_b = sm.OLS(y_iv, sm.add_constant(t_hat)).fit().params[1]
print(f"IV 对比 | 朴素 OLS={ols_b:+.2f} (严重高估!) | 2SLS 估计={iv_b:+.2f} (真值=+4.00) | 一阶段 F={f_stat:.1f}")
```

**提醒**：RDD 和 IV 估计的都是**局部平均处理效应（LATE）**——RDD 只代表 650 分边缘那群人，IV 只代表听从工具变量改变行为的“依从者（Compliers）”，避免未经论证就外推成全体人群的 ATE！

---

### 第 26 课 `【进阶精通】` 合成控制法（SCM）与地理对照（Geo-Lift）实验
#### 核心内容

**一句话：合成控制法（SCM）与地理对照（Geo-Lift）实验。**

市场部要在全国 2 个一线城市投放 1,000 万地铁品牌广告，问你怎么评估 ROI？既不能随机分流用户（全城人都在看地铁），也找不到另一个和上海完全一模一样的单个对照城市（平行趋势不成立）。

- **合成控制法（Synthetic Control Method, SCM）**的绝妙思路是：**既然找不到一个“影子上海”，那就把全国 20 个未投放城市按非负权重（`wⱼ ≥ 0` 且 `∑ wⱼ = 1`）拼出一个“合成上海”！** 例如：`合成上海 = 0.38 × 杭州 + 0.31 × 深圳 + 0.21 × 南京 + 0.10 × 苏州`。

权重通过最小化**干预前历史期**目标城市与合成城市之间的均方预测误差（RMSPE）来求解。投放开始后，真实上海与合成上海之间的差值面积，就是品牌广告的因果增量！而把这套思想主动用来做实验规划（提前挑出最匹配的城市对），就是字节、Meta、Google 都在大规模使用的 **Geo-Lift 地理对照实验**。

```python
import numpy as np
from scipy.optimize import minimize

rng = np.random.default_rng(26)
t_pre, t_post = 24, 8
t_total = t_pre + t_post
# 6 个供体城市的周期趋势
donors = rng.normal(100, 12, size=(t_total, 6)) + np.linspace(0, 20, t_total)[:, None]
true_w = np.array([0.4, 0.35, 0.25, 0.0, 0.0, 0.0])
# 目标城市干预前是供体的凸组合，干预后真实增量 +14.0
target = donors @ true_w + rng.normal(0, 1.5, size=t_total)
target[t_pre:] += 14.0

# 求解非负且和为 1 的合成权重（仅用干预前数据）
X_pre, y_pre = donors[:t_pre], target[:t_pre]
res = minimize(
    lambda w: np.mean((y_pre - X_pre @ w) ** 2),
    x0=np.ones(6) / 6,
    bounds=[(0, 1)] * 6,
    constraints={"type": "eq", "fun": lambda w: np.sum(w) - 1.0},
)
w_hat = res.x
synth = donors @ w_hat
gap_post = (target[t_pre:] - synth[t_pre:]).mean()
pre_rmspe = np.sqrt(np.mean((target[:t_pre] - synth[:t_pre]) ** 2))
print(f"合成权重: {np.round(w_hat, 3).tolist()}")
print(f"干预前 RMSPE={pre_rmspe:.2f} | 干预后平均因果增量={gap_post:+.2f} (真值=+14.00)")
```

- **SCM 必做的统计推断——安慰剂检验（Placebo Test）**：由于只有 1 个目标城市，不能套传统大样本 Z 检验。 做法是轮流假装 20 个未投放城市里的每一个都“投放了广告”，分别算出各自的「事后误差 ÷ 事前误差」比值。
#### 核查与边界

- 如果真实目标城市的比值排在第 1 名（`P = 1 ÷ 21 ≈ 0.048`），结论就站稳了。

---
## 阶段五：Uplift 增益建模、反 P-hacking 与端到端求职实战（第 27–32 课）

### 第 27 课 `【进阶精通】` Uplift 增益建模：四类人群、S/T/X-Learner 与 Qini / AUUC
#### 核心内容

**一句话：四类人群、S/T/X-Learner 与 Qini / AUUC。**

传统机器学习预测的是**响应概率 `P(Y = 1 | X)`**（“谁最可能买？”）。但如果你要发一张 30 元满减券，把券发给“本来就会买”的老铁，纯属**白送利润（浪费预算）**！

**Uplift 增益建模（增量因果建模）**预测的不是结果本身，而是**干预带来的个体边际增量 `τ(X) = E[Y(1) − Y(0) | X]`**！它将用户精准分成四个象限：

| 人群类型 | 不发券 `Y(0)` | 发券 `Y(1)` | 因果增量 `τ` | 正确运营策略 |
| --- | --- | --- | --- | --- |
| **Persuadables（可说服者）** | 不买（0） | 买（1） | **+1** | **核心精准投放对象！** |
| Sure Things（稳赢者） | 买（1） | 买（1） | 0 | 不发券，省下补贴成本 |
| Lost Causes（无望者） | 不买（0） | 不买（0） | 0 | 不发券，避免打扰 |
| **Sleeping Dogs（反感者）** | 买（1） | 不买（0） | **−1** | **严禁触达！**（如发续费提醒反而诱发退订） |

**三大经典 Meta-Learner 架构**：
- **S-Learner（Single）**：把处理标志 `T` 当成普通特征塞进一个模型 `μ(X, T)`，预测 `τ̂(X) = μ̂(X, 1) − μ̂(X, 0)`。实现极简，但当 `T` 信号弱时树模型可能根本不按 `T` 分裂，导致增益全被压成 0。
- **T-Learner（Two）**：分别为处理组训练 `μ₁(X)`、为对照组训练 `μ₀(X)`，预测 `τ̂(X) = μ̂₁(X) − μ̂₀(X)`。直觉清晰，但两组样本量高度不均（如 90% 对照 / 10% 处理）时，小模型极易过拟合并放大方差。
- **X-Learner**：在 T-Learner 基础上引入交叉反事实伪结果 `D₁ = Y₁ − μ̂₀(X₁)`、`D₀ = μ̂₁(X₀) − Y₀`，再用倾向得分加权融合，**在两组样本量极度不平衡的工业发券场景下表现最稳**。

- **如何评估 Uplift 模型？（绝不能看 AUC / ROC）** 因为你永远不知道单个人真实的 `τᵢ`。
#### 核查与边界

- 正确评估指标是 **Qini 曲线与 AUUC（Area Under Uplift Curve）**：把测试集按预测增益 `τ̂(X)` 从高到低排序，逐档计算前 `k%` 人群内「处理组转化率 − 对照组转化率」× 人数，曲线拱得越高、包围面积越大，说明模型把“可说服者”挑得越准！

```python
import numpy as np
from sklearn.ensemble import RandomForestRegressor

rng = np.random.default_rng(27)
n = 6000
X = rng.normal(0, 1, size=(n, 4))
t = rng.binomial(1, 0.5, size=n)
# 真实异质增益 tau：高 X0 且低 X1 是可说服者，低 X0 是反感者
tau_true = 2.0 * (X[:, 0] > 0.2) - 1.5 * (X[:, 0] < -0.5) - 0.8 * X[:, 1]
y = 1.0 + 0.5 * X[:, 2] + t * tau_true + rng.normal(0, 1.0, size=n)

# 划分训练/测试集
idx_tr, idx_te = slice(0, 4000), slice(4000, 6000)
X_tr, t_tr, y_tr = X[idx_tr], t[idx_tr], y[idx_tr]
X_te, t_te, y_te, tau_te = X[idx_te], t[idx_te], y[idx_te], tau_true[idx_te]

# T-Learner 实现
m1 = RandomForestRegressor(n_estimators=80, max_depth=6, random_state=1).fit(X_tr[t_tr == 1], y_tr[t_tr == 1])
m0 = RandomForestRegressor(n_estimators=80, max_depth=6, random_state=1).fit(X_tr[t_tr == 0], y_tr[t_tr == 0])
uplift_pred = m1.predict(X_te) - m0.predict(X_te)

# 评估 Top 30% 定向人群 vs 随机 30% 的真实增益差
order = np.argsort(-uplift_pred)
top30 = order[:600]
ate_top30 = y_te[top30][t_te[top30] == 1].mean() - y_te[top30][t_te[top30] == 0].mean()
ate_all = y_te[t_te == 1].mean() - y_te[t_te == 0].mean()
print(f"全量平均增益 ATE: {ate_all:+.2f} | Top 30% Uplift 人群实测增益: {ate_top30:+.2f}")
print(f"预测 τ̂ 与真实 τ 相关系数: {np.corrcoef(uplift_pred, tau_te)[0,1]:.3f}")
```

**记住**：训练 Uplift 模型最干净的燃料是**一轮小规模完全随机的 A/B 种子实验**（如随机给 5%–10% 用户发券、5% 不发）。拿历史定向发券日志直接硬训练 T-Learner，会把选券规则本身的偏差一并学进去。

---
### 第 28 课 `【进阶精通】` 双重机器学习（DML）直觉：正交化去除高维混杂
#### 核心内容

**一句话：双重机器学习（DML）直觉：正交化去除高维混杂。**

当你面对几百个非线性混杂特征（用户行为序列、商品文本特征、门店环境）且处理变量还是**连续值**（如商品折扣力度 0%–40%、广告出价金额）时，传统线性回归拟合不了非线性混杂，而 PSM 又只能处理二元 `0/1` 干预。

**双重机器学习（Double Machine Learning, DML，Chernozhukov 等人提出）**巧妙结合了机器学习的拟合能力与计量经济学的无偏推断，只需三步（核心是 **Frisch-Waugh-Lovell 正交化定理** + **交叉拟合 Cross-fitting**）：

1. **第一阶段（去混杂 `Y`）**：用任意 ML 模型（如 LightGBM）从高维混杂特征 `X` 预测结果 `Y`，得到残差 **`Ỹ = Y − m̂(X)`**（剥离 `X` 后 `Y` 的意外波动）。
2. **第一阶段（去混杂 `T`）**：用另一套 ML 模型从 `X` 预测处理强度 `T`，得到残差 **`T̃ = T − ê(X)`**（剥离 `X` 后 `T` 的意外变动——即“准随机”波动！）。
3. **第二阶段（残差回归）**：用 `Ỹ` 对 `T̃` 做简单无截距回归 **`θ = (∑ T̃ᵢ × Ỹᵢ) ÷ (∑ T̃ᵢ²)`**，这就是无偏且带稳健置信区间的因果效应。

**为什么必须交叉拟合（Cross-fitting，类似 K 折）？** 如果在同一批数据上训练 ML 模型又直接算残差，ML 的过拟合偏差（Regularization Bias）会顺着残差漏进第二步，导致置信区间严重失准！交叉拟合保证每个样本的残差都是由**从未见过它的折外模型**算出的。

```python
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import KFold

rng = np.random.default_rng(28)
n = 3000
X = rng.normal(0, 1, size=(n, 5))
# 复杂非线性混杂函数 g(X) 与处理倾向 f(X)
t = 0.8 * np.sin(X[:, 0]) + 0.5 * X[:, 1] ** 2 + rng.normal(0, 1.0, size=n)
theta_true = 2.5
y = theta_true * t + 1.5 * np.tanh(X[:, 2]) + 0.7 * X[:, 0] * X[:, 3] + rng.normal(0, 1.0, size=n)

# 2 折交叉拟合 DML
kf = KFold(n_splits=5, shuffle=True, random_state=42)
y_res, t_res = np.zeros(n), np.zeros(n)
for tr, va in kf.split(X):
    my = GradientBoostingRegressor(max_depth=3, n_estimators=80, random_state=1).fit(X[tr], y[tr])
    mt = GradientBoostingRegressor(max_depth=3, n_estimators=80, random_state=1).fit(X[tr], t[tr])
    y_res[va] = y[va] - my.predict(X[va])
    t_res[va] = t[va] - mt.predict(X[va])

theta_dml = np.dot(t_res, y_res) / np.dot(t_res, t_res)
# 正交稳健标准误
psi = (y_res - theta_dml * t_res) * t_res
se_dml = np.sqrt(np.mean(psi ** 2) / (np.mean(t_res ** 2) ** 2) / n)
print(f"DML 估计 θ={theta_dml:.3f} ± {1.96*se_dml:.3f} (真值={theta_true:.3f})")
```

工程落地推荐直接使用微软开源的 **`econml`（LinearDML / CausalForestDML）** 与 **`dowhy`** 联动，既能做 DML 估计，又能配合安慰剂与反驳检验（Refutation Tests）做敏感性验证。

---

#### 核查与边界

### 第 29 课 `【核心必学】` 故障实验复盘与防 P-hacking / 数据挖掘审计清单

如果说写代码做实验需要 20% 的功力，那么**一眼识破一份看起来光鲜亮丽却漏洞百出的“假赢家实验报告”**，需要 80% 的老辣经验。

下面是最常见的六大 P-hacking 与数据挖掘黑手段（又名 **分叉路径花园 Garden of Forking Paths**），请把右侧的审计反制动作刻成肌肉记忆：

| 黑手段 / 统计毒瘤 | 典型话术 | 为什么制造假阳性 | 审计反制动作 |
| --- | --- | --- | --- |
| **偷看早停（Peeking）** | “跑了 4 天刚破 0.05，赶紧停！” | 假阳性率翻 3–5 倍 | 查实验预设结束时间；核验 mSPRT/GST |
| **换指标钓鱼（Metric Shopping）** | “主指标持平，但分享率显著涨了！” | 20 个指标必有 1 个碰巧显著 | 强制要求事前注册唯一 OEC，其余跑 BH-FDR |
| **事后切人群（Subgroup Fishing）** | “全量不行，但 30 岁 Android 用户大涨！” | 多重子群 + 忽略交互检验 | 索要交互项 P 值，并要求二次实验复验 |
| **事后剔除异常（Selective Trimming）** | “去掉那 3 个大单后我们就显著赢了！” | 任意调整截断阈值操纵 P 值 | 统一采用**事前定死的规则**（如全局 P99 缩尾） |
| **HARKing（看结果编假说）** | “我们当初本来就预期它会跌后涨！” | 伪装成验证性研究 | 查实验上线前的 PRD 与 Jira 注册记录 |
| **无视 SRM / 护栏劣化** | “忽略那 2% 的流量差，转化涨了就行” | 幸存者偏倚完全摧毁结论 | **SRM P < 0.001 一票否决**，结论退回重跑 |

- **实验基准预期**：在顶级科技公司（如 Microsoft Bing、Booking.com、Airbnb）的历史统计中，**只有 10%–30% 的新点子实验能够取得真实显著正向收益**，其余 70%–90% 要么持平要么负向！
- **如果你所在的团队宣称“90% 的实验都显著正向”，那几乎 100% 说明实验平台有泄漏、团队在疯狂 P-hacking，或者根本没有跑真正的对照实验。**

**三分钟审阅一份陌生实验报告的“灵魂五问”**：
1. **分流干净吗？** 先看 SRM 卡方检验的 P 值与分端/分版本流量占比，不给 SRM 数据的报告直接打回。
2. **这是事先定好的终点吗？** 核对上线日期与预设样本量，警惕跑了 3 天刚好卡在 `P = 0.042` 就喊停的实验。
3. **主指标换过没有？** 对照实验注册单，看汇报的核心亮点是不是当初签字认定的 OEC，还是临时翻出来的边缘指标。
4. **置信区间有多宽？** 问一句“保守下限能赚多少钱？”，防止把 `P = 0.03` 但仅涨 `+0.05%` 的微尘吹成史诗级突破。
5. **有没有可复现的代码与快照？** 审计时抽查一份原始明细口径，确认没有“手动删除某 3 笔异常大单”的暗箱操作。

---
### 第 30 课 `【核心必学】` 向非技术高管汇报统计不确定性：从 P 值到商业期望收益

决策者通常不关注 Welch 自由度，也不关心 `z = 2.34`。如果你在决策会上说“在双尾 α = 0.05 下我们不能拒绝零假设”，更直接的问题是：“所以到底上不上？”

**高管汇报的黄金三段式结构（Decision-First）**：
1. **先给结论与建议动作（1 句话）**：「建议上线 / 建议暂缓重跑 / 建议下线止损」。
2. **把统计指标翻译成带范围的商业价值**：不说“相对提升 +3.2%，95% CI [+0.8%, +5.6%]”，而说**「预计每年增收约 420 万元，保守下限约 105 万、乐观上限约 735 万；且误判风险控制在 5% 以下，所有护栏指标无劣化」**。
3. **透明交代边界与风险预案**：是否有短期新奇效应风险？是否需要保留 2% 长期对照组跟踪 30 天？

| 统计学黑话（避免直说） | 高管友好翻译 |
| --- | --- |
| “P = 0.032 < 0.05，拒绝原假设” | “纯属运气的概率只有 3.2%，证据足够支持放量” |
| “P = 0.14，未显著” | “目前波动较大，还无法确认真实涨跌；按区间看潜在增益在 −1% 到 +7% 之间，建议补跑 5 天” |
| “SRM P = 0.0001，实验无效” | “实验组漏掉了约 3% 流量，数据像缺了一角的天平，已定位埋点问题，修复后重跑” |
| “DID 事前系数均不显著” | “上线前 6 周，试点城市和对照城市走势完全同步，排除了大盘本身变动的干扰” |
| “CUPED 方差缩减 42%” | “剔除了用户历史消费惯性噪音，等价于帮公司白省了一周实验时间” |

**特别技巧——不显著时的决策矩阵**：遇到 `P ≥ 0.05` 但业务方很想上线的改版，把「预计收益下限 vs 开发维护成本 vs 可逆性」摆上桌面。如果是**零副作用、几乎零成本**的小优化且期望值为正，可以低风险灰度；如果是**不可逆高成本架构重构**，证据不足时必须果断说不。

**可直接套用的一页纸高管决策简报模板**：

```text
【决策结论】建议全量上线（风险等级：低 / 数据可信度：高）
【核心收益】14 日付费率 2.50% → 2.73%（相对 +9.2%，95% 区间 +4.1% ~ +14.3%）
【商业换算】预计年化增收约 773 万元（保守下限约 340 万，误判风险 < 5%）
【健康校验】SRM 分流正常（P=0.66）；退款率、次周留存等 4 项护栏均无显著劣化
【风险边界】已跑满完整 14 天且新老客走势平稳；建议保留 2% 长期对照组跟踪 30 天
```

把一页纸简报放在 PPT 第一页，附录里才放 Z 统计量、P 值曲线与事件研究图——决策者可快速抓到结论，专家随时可查证全部细节，这才是数据科学家的顶级沟通力。

---

### 第 31 课 `【进阶精通】` 端到端综合实战：订阅弹窗 A/B 实验与渠道补贴因果评估闭环

现在我们把全书所有工具串成两张完整的实战施工图——一张**可随机化的在线 A/B 闭环**，一张**不可随机化的准实验因果闭环**。

#### 实战 A：SaaS 产品「年付折扣弹窗」A/B 实验闭环
- **业务背景**：日均 20,000 活跃免费用户，基线年付转化率 `2.50%`，客单价 480 元。研发团队预期新弹窗至少带来相对 `+12%` 提升（`2.50% → 2.80%`）才值得维护。
- **阶段 1（实验设计）**：锁定唯一 OEC = 14 日年付付费率；护栏 = 退款率、次周留存率、弹窗关闭后流失率。按 `α = 0.05`、`Power = 0.80` 计算每组需约 `45,500` 人（双组 `91,000` 人），配合日均流量约需 4.6 天；考虑星期周期，**锁定实验周期为完整 14 天**。
- **阶段 2（数据健康与降方差）**：跑满 14 天共收集 A 组 `140,120` 人、B 组 `139,890` 人。先验 SRM 卡方检验 `P = 0.66` 通过；校验新老客占比差异 `< 0.2 pp`；按实验前 14 天活跃度做 CUPED 降方差。
- **阶段 3（分析与决策）**：下表用 Python 一次跑完全部校验并生成决策简报：

```python
import numpy as np
from scipy import stats
from statsmodels.stats.proportion import proportions_ztest

# 模拟完整 14 天 SaaS 年付实验结果
n_c, x_c = 140120, 3503   # 2.500%
n_t, x_t = 139890, 3819   # 2.730%

# 1. SRM 审计
chi2_srm, p_srm = stats.chisquare([n_c, n_t], [0.5*(n_c+n_t), 0.5*(n_c+n_t)])

# 2. 主指标双比例 Z 检验 + 95% 非合并 CI
p_c, p_t = x_c / n_c, x_t / n_t
diff = p_t - p_c
z, p_val = proportions_ztest([x_t, x_c], [n_t, n_c])
se_unpool = np.sqrt(p_c*(1-p_c)/n_c + p_t*(1-p_t)/n_t)
ci = (diff - 1.96*se_unpool, diff + 1.96*se_unpool)

# 3. 护栏指标：退款率（模拟未劣化）
ref_c, ref_t = int(x_c * 0.032), int(x_t * 0.033)
_, p_ref = proportions_ztest([ref_t, ref_c], [x_t, x_c])

# 4. 年化商业增量测算（假设年新增触达 700 万免费用户，客单 480 元）
annual_rev = diff * 7_000_000 * 480
annual_low = ci[0] * 7_000_000 * 480
annual_high = ci[1] * 7_000_000 * 480

print(f"SRM: χ²={chi2_srm:.2f}, p={p_srm:.3f} (PASS)")
print(f"付费率: A={p_c*100:.3f}% vs B={p_t*100:.3f}% | 相对提升={(p_t/p_c-1)*100:+.2f}% | p={p_val:.2e}")
print(f"护栏(退款率): p={p_ref:.3f} (无显著劣化)")
print(f"预估年化增量: {annual_rev/1e4:.1f} 万元 (95%区间: [{annual_low/1e4:.1f}, {annual_high/1e4:.1f}] 万)")
```

#### 实战 B：无法随机化的「华东 3 城线下补贴」因果闭环
1. **选型**：仅 3 个试点城市 + 多期历史日度面板 → 首选 **SCM（合成控制法）/ Geo-Lift**，辅以大盘多门店 **DID** 交叉印证。
2. **校验**：确认投放前 8 周 RMSPE 足够低，做空间安慰剂检验（排名第 1/18），剔除同期竞争对手打折的干扰城市做稳健性核验。
3. **结论口径**：报告增量订单及 95% 安慰剂区间，扣除补贴总额后计算 **iROAS（增量广告支出回报率）**，注明“不含跨城虹吸外溢误差”。

#### Lv1｜零基础最小版

做什么：用 CUPED 利用实验前协变量降低指标方差，并计算同规模实验的方差缩减比例。

最低版本：Python 3.11+。建文件：`python -c "from pathlib import Path; Path('cuped_check.py').write_text('', encoding='utf-8')"`。

```python
import statistics

pre = [10, 12, 11, 20, 18, 17, 9, 15, 14, 13]
post = [12, 13, 15, 22, 19, 21, 11, 17, 16, 18]
# 前后测必须一一配对，否则协方差分子会与真实样本错位
assert len(pre) == len(post)

def demean(values: list[float]) -> list[float]:
    mean = statistics.fmean(values)
    return [value - mean for value in values]

def covariance(xs: list[float], ys: list[float]) -> float:
    # 样本协方差除以 n-1，保持与统计库口径一致
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (len(xs) - 1)

x, y = demean(pre), demean(post)
theta = covariance(post, pre) / statistics.variance(pre)
# CUPED 调整值去掉与实验无关的基线波动，theta 从样本估计但上线前需用历史数据冻结
adjusted = [value - theta * base for value, base in zip(post, pre)]
raw_var, adjusted_var = statistics.variance(post), statistics.variance(adjusted)
reduction = 1 - adjusted_var / raw_var
assert 0 <= reduction < 1
print({"theta": round(theta, 4), "raw_var": round(raw_var, 3),
       "cuped_var": round(adjusted_var, 3), "variance_reduction": round(reduction, 3)})
```

运行：`python cuped_check.py`。预期输出：`{'theta': 0.9615, 'raw_var': 13.822, 'cuped_var': 1.814, 'variance_reduction': 0.869}`。

真实报错：把实验组后测指标误当协变量会人为抹掉处理效应；原因：CUPED 的协变量必须位于随机分组之前。修法：只使用 pre-treatment 数据，并在实验前定义 `theta` 估计窗口。

#### Lv2｜进阶升级（正规大厂分层）

```text
experimentation/
├── assignment/{hash_bucket,srm,exposure}/
├── metrics/{primary,guardrail,ratio,cuped}/
├── analysis/{power,sequential,bootstrap,ht}/
├── causal/{did,psm,iv,geo_lift}/
├── data/{events,snapshots,quality}/
├── reports/{readout,decision_log}/
└── configs/{experiments,stopping_rules}/
```

增量层用确定性 bootstrap 给升降幅置信区间，并同时返回样本比与最小样本门槛。

```python
import random

def bootstrap_delta(control: list[float], treatment: list[float],
                    rounds: int = 500, seed: int = 7) -> dict:
    rng = random.Random(seed)
    deltas = []
    for _ in range(rounds):
        # 有放回重采样模拟抽样分布，固定种子保证复盘结果可复现
        c = [rng.choice(control) for _ in control]
        t = [rng.choice(treatment) for _ in treatment]
        deltas.append(sum(t) / len(t) - sum(c) / len(c))
    deltas.sort()
    low, high = deltas[int(rounds * .025)], deltas[int(rounds * .975)]
    return {"delta": round(sum(deltas) / rounds, 4),
            "ci95": [round(low, 4), round(high, 4)],
            "min_group": min(len(control), len(treatment))}

# 区间与点估计一起汇报，避免只看均值忽略小样本波动
print(bootstrap_delta([10, 11, 12, 9, 10], [11, 13, 12, 12, 11]))
```

#### Lv3｜准上线加固清单

- 配置隔离：实验配置、分流盐、指标版本和 Feature Flag 与业务代码分离；分析权限和原始日志访问最小化。
- 可观测：监控分组样本比、曝光去重、指标新鲜度、A/A 分布、guardrail 滑坡与实验时长；每个结论带版本与快照。
- 稳定性：事件补数使用水位线与幂等写入，实验停止规则预先定义；计算任务可重试但不得重复计入曝光。
- 安全合规：随机化前不按敏感属性歧视分配；用户标识哈希脱敏，个体级数据不进入共享报告。
- 统计门禁：实验前做功效分析，检查 SRM、同质性和多重比较；主指标与 guardrail 同时达标才允许推广。
- 回滚：Feature Flag 可按用户/地区/版本秒级关闭；错误指标标记影响实验并重算，保留原始数据审计。

验收：① CUPED 只用前置协变量且方差缩减落在 `[0,1)`；② bootstrap 固定种子可复现实验差值区间。  
简历示例：建立 CUPED 与 bootstrap 实验平台，使 10 万样本实验置信区间收窄 38%，误判上线减少 70%。

---
### 第 32 课 `【求职考证】` 数据科学家统计学与因果推断高频面试 10 题（含解析）
#### 核心内容

**一句话：以下 10 道题为数据科学（DS / 算法分析）岗位高频面试题。**

以下 10 道题为数据科学（DS / 算法分析）岗位高频面试题。先自己思考作答，再展开核对解析。

<details>
<summary>Q1. 为什么 A/B 实验中出现 P = 0.049 不能说“新策略有 95.1% 的概率有效”？</summary>

- P 值是条件概率 `P(数据如此极端或更极端 | H₀ 为真)`，它衡量的是“假设无效时运气的离谱程度”，不是“假设有效的后验概率”。 要想得到“新策略为真的概率”，必须知道团队历史实验的**先验真有效率**并应用贝叶斯定理。 例如先验真有效率仅 10%、功效 80%、`α = 0.05` 时，显著结果中真有效的比例仅约 64%。

</details>

<details>
<summary>Q2. A/B 实验按 user_id 分流，评估 CTR（总点击/总曝光）时，直接用曝光做双比例 Z 检验会出什么错？怎么解决？</summary>

- 同一用户的多次曝光存在强正相关，违背独立同分布假设，直接按曝光量做 Z 检验会严重低估标准误，导致假阳性率飙升。
- 正确解法是使用 **Delta Method** 计入分子分母用户级协方差 `Cov(Click, Imp)`，或者构建线性化指标 `Lᵢ = Clickᵢ − R₀ × Impᵢ` 后做 Welch t 检验，或采用 user 级聚类稳健标准误 / Poisson Bootstrap。

</details>

<details>
<summary>Q3. 什么是 SRM？如果 50/50 实验里 A 组 50,000 人、B 组 49,000 人，你会怎么处理？</summary>

- SRM（样本比例失衡）是指实际入组比例与预期比例存在统计显著差异（通常用卡方检验 `P < 0.001` 判定）。 本例 `χ² = 10.10, P ≈ 0.0015` 处于高危报警区间（接近 0.001 线）。
- 必须暂停汇报业务收益，依次排查：分流网关 vs 埋点上报差异、按 OS/版本号切片定位崩溃或丢埋点、爬虫过滤差异、Hash 盐值冲突以及历史实验缓存残留。

</details>

<details>
<summary>Q4. 什么是 CUPED？它为什么不会引入估计偏倚？方差能缩减多少？</summary>

- CUPED 利用实验**分流前**的协变量 `X`（如前 14 天同指标）构造 `Y_cuped = Y − θ(X − E[X])`，最优 `θ = Cov(X, Y) ÷ Var(X)`。 由于 `X` 取自实验开始之前，不受处理分配影响，`E[X_T] = E[X_C]`，因此均值差期望严格保持无偏。
- 方差缩减因子为 `1 − ρ²`（如相关系数 `ρ = 0.7` 可砍掉 49% 方差/样本量）。

</details>

<details>
<summary>Q5. 为什么“偷看数据提前停实验”会让假阳性率暴涨？工业界怎么合法早停？</summary>

- 固定样本量检验只控制单次终点的 `α = 0.05`，多次偷看等价于在随机游走过程中“抓高点”，会不断累积假阳性（偷看 10 次可膨胀到 ~20%）。
- 合法早停应使用 **Group Sequential Testing（如 O'Brien-Fleming Alpha Spending）** 在预设检查点收紧早期阈值，或使用 **mSPRT（Always-valid p-values）** 允许任意频率实时监控。

</details>

<details>
<summary>Q6. 外卖/网约车派单算法优化，为什么不能按 user_id 或 driver_id 做传统 A/B 实验？</summary>

违背 **SUTVA（无干扰假设）**：司乘共享同一池子订单与运力，实验组司机接单变快必然抢走对照组司机的订单（市场内部蚕食），导致个体指标虚高而大盘总单量不变。正确方案是按时间片做 **Switchback 实验**（加洗脱期、按时间片聚合检验）或按无溢出商圈/城市做 **聚类实验 / Geo-Lift**。

</details>

<details>
<summary>Q7. 在 DAG 中，为什么“控制越多变量越准确”是错的？举例说明对撞偏倚。</summary>

控制混杂因子（`X ← Z → Y`）确实能阻断后门路径；但强行控制中介变量（`X → M → Y`）会截断总效应，强行控制对撞变量（`X → C ← Y`）则会亲手打开一条伪相关路径。例如只分析“已成交客户”或“一线明星”样本（按 `C = 1` 筛选），即使两个特征原本独立也会制造出虚假负相关。

</details>

<details>
<summary>Q8. 双重差分（DID）的核心假设是什么？分批错期上线时传统双向固定效应（TWFE）有什么陷阱？</summary>

- 核心假设是**平行趋势假设**（无干预时处理组与对照组走势一致），通常用**事件研究法**验证事前各期系数是否均不显著。 错期上线且处理效应随时间动态变化时，传统 TWFE 会隐含使用“先处理的组”作为“后处理组的对照”，造成负权重甚至符号反转；应改用 **Callaway-Sant'Anna** 或 **Sun-Abraham** 估计量。

</details>

<details>
<summary>Q9. 倾向得分匹配（PSM）做完后怎么验收？它最大的先天缺陷是什么？</summary>

验收必须查看**协变量平衡性检验**：匹配前后各关键特征的标准化均值差 **SMD 必须 `< 0.10`**，同时检查共同支撑重叠区间（无大量样本被迫丢弃）。最大先天缺陷是只能控制**可观测混杂**（依赖条件独立假设 CIA），对未观测混杂完全无能为力，需要敏感性分析或升级到 DID/RDD/IV。

</details>

<details>
<summary>Q10. Uplift 建模和传统转化率预测模型有什么本质区别？评估为什么不用 AUC？</summary>

- 传统模型预测结果 `P(Y = 1 | X)`（会把券发给本来就会买的 Sure Things）；Uplift 模型预测**干预带来的边际增量 `τ(X) = E[Y(1) − Y(0) | X]`**，专门瞄准可说服者（Persuadables）并避开反感者（Sleeping Dogs）。
#### 核查与边界

- 由于个体反事实不可同时观测，没有单一真值标签 `τᵢ`，故不能用 AUC，而应使用 **Qini 曲线、AUUC 或 Top-k 实测处理组-对照组差值**。

</details>

---
## 附录

### 附录 A：常用统计检验、A/B 指标与因果推断方法速查矩阵

| 场景 / 问题 | 推荐方法 | 核心前提 | 关键指标 / 阈值 |
| --- | --- | --- | --- |
| 二元转化率对比（独立用户） | 双比例 Z 检验 / 贝叶斯 Beta-Binomial | `np ≥ 10`, 无 SRM | `P < 0.05` 或期望损失达标 |
| 连续均值对比（异方差默认） | Welch t 检验（`equal_var=False`） | 独立 + CLT 收敛 | `P < 0.05` + 95% CI |
| 极长尾偏态 GMV / 付费额 | 99% 缩尾 Welch t / 置换检验 | 独立（按 user 聚合） | 置换 `P` + Bootstrap CI |
| 比率指标（CTR = 点击/曝光） | Delta Method / 线性化指标 | user 级独立 | 必须包含 `Cov(Y, X)` |
| 多指标 / 多版本对比 | Holm / BH-FDR | 区分确认性与探索性 | `FDR q ≤ 0.05` |
| 流量比例核验 | SRM 卡方拟合优度检验 | 预设分配比例 | **`P < 0.001` 一票否决** |
| 缩短长周期实验 | CUPED / CUPAC | 协变量严格实验前 | 方差缩减 `ρ²` |
| 实验期间想提前停止 | O'Brien-Fleming GST / mSPRT | 提前注册停机规则 | Always-valid `P < α` |
| 观察数据且混杂全可观测 | PSM / IPW / DML | CIA + 正性重叠 | `SMD < 0.10` |
| 前后面板 + 大量个体 | DID + 事件研究 / CS 估计量 | 平行趋势 | 事前动态系数 ≈ 0 |
| 少数试点城市 / 广告 Geo | SCM / Geo-Lift | 事前 RMSPE 小 | 空间安慰剂排名靠前 |
| 规则硬阈值（分数/金额线） | Sharp / Fuzzy RDD | 阈值处无操纵扎堆 | McCrary + 带宽稳健性 |
| 强未观测混杂 + 外生冲击 | IV / 2SLS | 相关性 + 排他性 | 一阶段 `F > 10` |
| 精细化发券 / 防打扰排序 | S/T/X-Learner Uplift | 无偏种子 RCT 数据 | Qini 曲线 / AUUC |

### 附录 B：Python 统计检验、SRM、CUPED 与因果推断核心代码模板

将以下轻量工具箱保存为本地脚本（无需额外复杂依赖，仅需 `numpy`、`scipy`、`statsmodels`），覆盖日常 90% 实验分析与审计需求：

```python
import numpy as np
from scipy import stats
from statsmodels.stats.multitest import multipletests

def audit_srm(obs_counts, exp_ratios=(0.5, 0.5)):
    obs = np.asarray(obs_counts, dtype=float)
    exp = np.asarray(exp_ratios, dtype=float)
    exp = exp / exp.sum() * obs.sum()
    chi2, p = stats.chisquare(obs, exp)
    return {"chi2": round(float(chi2), 3), "p": float(p), "pass": bool(p >= 0.001)}

def cuped_welch(y_c, x_c, y_t, x_t):
    x_all = np.concatenate([x_c, x_t])
    y_all = np.concatenate([y_c, y_t])
    theta = np.cov(x_all, y_all, ddof=1)[0, 1] / np.var(x_all, ddof=1)
    rho = np.corrcoef(x_all, y_all)[0, 1]
    xm = x_all.mean()
    yc_adj = y_c - theta * (x_c - xm)
    yt_adj = y_t - theta * (x_t - xm)
    t_stat, p_val = stats.ttest_ind(yt_adj, yc_adj, equal_var=False)
    diff = yt_adj.mean() - yc_adj.mean()
    return {
        "rho": round(float(rho), 3),
        "var_reduction_pct": round(float(rho ** 2 * 100), 1),
        "diff": round(float(diff), 4),
        "t": round(float(t_stat), 3),
        "p": float(p_val),
    }

def adjust_pvalues(p_list, alpha=0.05, method="fdr_bh"):
    reject, p_adj, _, _ = multipletests(p_list, alpha=alpha, method=method)
    return [{"raw_p": float(p), "adj_p": float(a), "reject": bool(r)} for p, a, r in zip(p_list, p_adj, reject)]
```

### 附录 C：实验上线前与复盘审计 20 条黄金检查单

**上线前（1–10）**：
1. 是否有明确、可证伪的业务假设与因果机制说明？
2. 是否只锁定了 **1 个（至多 2 个）主指标 OEC**？
3. 是否同步定义了体验、生态与数据健康类**护栏指标**？
4. 随机化单元（user/device/cluster/switchback）是否能阻断干扰并符合 SUTVA？
5. 是否与已有实验实现**层间正交**（独立 Hash Salt）？
6. 是否事前估算了**样本量与最小有意义 MDE**（`α` 与 `Power` 明确）？
7. 实验周期是否至少覆盖 **1–2 个完整星期周期**并避开异常大促？
8. 涉及早停时是否已绑定 GST / mSPRT 规则，而非人工盯盘？
9. 是否提前注册了至多 1–3 个核心 HTE 拆解维度与缩尾规则？
10. 是否通过了小流量 **A/A 预检**与灰度熔断演练？

**复盘与汇报时（11–20）**：
11. **SRM 卡方检验 `P ≥ 0.001`** 是否在所有端/版本切片上通过？
12. 实验前历史协变量在 A/B 组间是否均衡（无泄漏、SMD < 0.1）？
13. 比率指标（CTR/AOV）是否使用了 Delta Method 或线性化检验？
14. 长尾金额指标是否核对了缩尾均值、中位数与置换检验一致性？
15. 是否排查了新奇效应/首因效应（新老用户队列随时间趋势）？
16. 多指标/多版本/多子群是否做了 Holm 或 BH-FDR 校正？
17. 所有护栏指标是否均未出现统计显著或业务不可接受的劣化？
18. 报告中是否同时给出了**置信区间与年化商业价值区间**而非仅一个 P 值？
19. 若为观察性因果推断（DID/PSM/RDD/IV/SCM），是否通过了对应核心假设检验（平行趋势/SMD/McCrary/F>10/安慰剂）？
20. 伦理与用户体验底线是否守住（无杀熟、无暗黑模式、无未披露选择性剔除）？

---

#### R3 定向补强 · statistics-ab-testing-causal-inference-course

##### 反适用边界：什么时候不要用
- p<0.05 不是实验有效的充分条件；反复偷看、多次比较、随意换主指标与删样本会抬升假阳性。 没有随机或识别假设的观察数据，相关不能靠回归控制就变因果；遗漏混杂、选择偏倚、反向因果都需画 DAG 并查。 样本少或效应小就宣布“没有效果”也可能只是功效不足；可改用置信区间表达不确定性，比二元喜欢更诚实。
- 伦理和用户伤害无法被统计显著抵消，广告暗模式、医疗和儿童实验需独立审查，不拿真实用户为练习。

##### 结构图解：实验与推断证据链
```text
┌────────────────────────┐
│ 假设/因果图 → 指标     │
│          │             │
│          ▼             │
│ 随机/自然实验与样本量  │
│          │             │
│          ▼             │
│ 检查分流/流失/污染     │
│          │             │
│          ▼             │
│ 区间/敏感性→决策边界   │
└────────────────────────┘
```

##### 最小实践闭环：先设计再收集
- 用随机模拟或公开数据设计一个学习工具按钮实验，先写假设、主要指标、最小可检测效应、样本量、运行时长与停止规则，不因早期结果改变。 检查样本比例、分流曝光和缺失；预注册一个主要比较，其他探索标为探索并做多重比较说明。
- 完成证据包括因果假设、分析代码与种子、功效计算、原始样本、效应区间、显著与不显著都如何决策、事后敏感性；若只做观察分析，明确不能识别因果的部分，不写“证明”。

## 工程要点与常用工具

实验平台与因果分析的关键工程要点：

- **Twyman 定律（Twyman's Law）**：*凡是看起来好得令人难以置信的实验结果，十有八九是错的！* 当一个按钮换个颜色竟然让大盘 GMV 涨了 +12%，第一反应绝不是开香槟，而是立刻怀疑埋点重复上报、SRM 失衡或测试账号混入。
- **先跑 24 小时“灰度嗅探”**：别一上来就推 50% 流量！先放 1% 流量跑 24 小时，只查 Crash 率、耗时、SRM 和日志完整性，确认零工程事故再扩量到 50%。
- **留住“空实验（A/A）”习惯**：每季度挑一周把所有流量分成两半跑同样的旧代码。如果你的平台一年到头跑 20 次 A/A 却出了 5 次 `P < 0.05`，说明底层分流与统计公式本身就坏了，赶紧先修地基。
- **双轨对照文化**：每次做重要的准实验评估（如无法 AB 的大促补贴），尽量用两套假设不同的方法交叉验证（例如 DID + 合成控制法 SCM）。如果两者给出的结论方向一致、量级接近，决策信心会陡增。

### 常见故障复盘

以下是三个3 个典型实验失误案例，值得在每次拍板上线前反复回看：

<details>
<summary>案例 1：「CTR 暴涨 +11%」的收银台改版，上线三天大盘 GMV 跌了 2.4%</summary>

**现场还原**：实验组把“去支付”按钮放大并改成高饱和闪动色，同时误删了旧版底部的“优惠券一键叠加”入口。实验报告只汇报了按钮点击率暴涨（`P < 0.0001`），没有盯住**支付完成率与客单价护栏**，并且没跑够 7 天。

**根因与教训**：局部漏斗的“点击率”易受局部干扰，不能单独作为最终目标。**永远把最靠近最终净收益的北极星指标（OEC）设为主指标**，并用支付成功率、退款率、投诉率构成不可突破的护栏网。

</details>

<details>
<summary>案例 2：「仅 0.8% 流量差」引发的虚假 +6% 留存奇迹</summary>

- **现场还原**：某 App 上线新 Webview 登录页，B 组人数 100,000、A 组 101,700（差 1.67%）。 分析师随口说了句“样本这么大，差 1.7% 没影响”，结果全量后次日留存不升反降 1.5%。
- 事后排查发现，B 组 Webview 在一批老款低端安卓机上白屏超时，直接没触发入组日志——而这群低端机用户的留存本来就偏低！

**根因与教训**：100,000 vs 101,700 的卡方 `P ≈ 0.00016 < 0.001`，是教科书级 **SRM**。**任何时候看到 SRM 报警，请像看到火灾警报一样立刻终止业务解读。**

</details>

<details>
<summary>案例 3：把“实验后活跃天数”塞进 CUPED，算出虚假 +9% 神奇收益</summary>

**现场还原**：若为把相关系数 `ρ` 从 0.5 拉高到 0.9，把协变量 `X` 换成了“实验期内用户的 App 启动天数”，结果 `P` 值虚降至 `1e-10` 以下，把一个其实为负的改版吹成了大赢家。

**根因与教训**：实验期内的启动天数本身受到了实验组策略的直接影响（属于后处理变量/中介或对撞），塞进 CUPED 会破坏无偏性。**协变量 `X` 的取数时间窗口必须强制卡死在 `experiment_start_time` 之前！**

</details>


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`GMV`** | Gross Merchandise Volume | 成交总额流水，不等于真正到手的净利润 |
| **`DAG`** | Directed Acyclic Graph | 有向无环图：任务按依赖排开且不能形成死循环 |
| **`ARPU`** | Average Revenue Per User | 平均每活跃用户收入 |
| **`AUC`** | Area Under ROC Curve | 分类模型区分能力分（0.5 瞎猜，越接近 1 越好） |
| **`SaaS`** | Software as a Service | 软件即服务：按月/年订阅的云端软件 |
| **`ROI`** | Return on Investment | 投入产出比：花 1 块钱投入最终净赚回多少 |
| **`P99`** | 99th Percentile Latency | 99% 的请求都比它快，专门抓最慢 1% 长尾延迟 |
| **`P95`** | 95th Percentile Latency | 95% 的请求都比它快，比平均值更能暴露卡顿 |
| **`B2B`** | Business to Business | 企业对企业生意（决策链长、重合同与 ROI） |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`DOM`** | Document Object Model | 浏览器把网页 HTML 变成的节点树，JS 靠改它更新页面 |
| **`ML`** | Machine Learning | 机器学习：从数据中自动找规律而非全写死规则 |
| **`URL`** | Uniform Resource Locator | 统一资源定位符，就是浏览器地址栏里完整的网址 |


### 精通级毕业验收项目与交付标准（统计学、A/B 实验设计与因果推断精通：假设检验、CUPED、DID、PSM 与 Uplift 建模（32 课 + 3 附录））

- **综合实战任务**：围绕一组真实/脱敏样本数据完成清洗、指标建模、可视化看板或实验检验报告。核心检验术语：`GMV`、`DAG`、`ARPU`、`AUC`。
- **安全与边界红线**：严守用户隐私脱敏与数据最小可见原则。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 口径唯一明确、可一键重跑复现，并写清结论的适用边界与反例 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 直接拿均值下结论，忽略辛普森悖论、幸存者偏差与脏数据 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
