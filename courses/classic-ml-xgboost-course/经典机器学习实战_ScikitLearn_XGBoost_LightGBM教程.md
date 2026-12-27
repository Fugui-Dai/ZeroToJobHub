# 经典机器学习实战：Scikit-learn / XGBoost / LightGBM（22 课 + 2 附录）

> **官方权威文档直链**：[Scikit-learn 文档](https://scikit-learn.org/stable/) · [XGBoost 文档](https://xgboost.readthedocs.io/) · [LightGBM 文档](https://lightgbm.readthedocs.io/) · [SHAP 文档](https://shap.readthedocs.io/)
> *老师傅忠告：企业里 80% 的核心盈利预测任务（金融风控、销量预测、用户流失预警、定价、推荐精排）都是**表格结构化数据**！在这类战场，本课的 **LightGBM / XGBoost / CatBoost** 往往比砸钱上 LLM 更快、更准、便宜 1000 倍且 100% 可解释！*

> **前置知识与本课定位**：如果对机器学习基本概念还陌生，强烈建议先用 2 小时看完 [《AI 与机器学习零基础启蒙》](../ai-ml-zero-foundation/人工智能与机器学习零基础通俗启蒙_告别数学恐惧教程.html) 再来实战！同时配合 [《Python 零基础到求职》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html) 与 [《数据分析 Excel/SQL/BI》](../data-analysis-excel-bi/数据分析与办公自动化_Excel_SQL_Pandas_BI教程.html) 食用效果最佳。

## 阶段一：机器学习核心范式与防泄漏铁律（第 1–6 课）

### 第 1 课 `【核心必学】` 监督、无监督与“什么时候绝对别乱上大模型”
- **表格结构化数据（Excel/数据库行列）**：首选 **树模型三剑客（LightGBM / XGBoost / CatBoost）** + 逻辑回归基线，CPU 几秒钟跑完且精度极高！
- **非结构化数据（自由文本、照片、语音、代码）**：才上深度学习与大模型（PyTorch / Transformer / LLM）。拿千亿参数大模型去预测一张 20 列用户特征表的违约概率，纯属拿火箭送外卖！

### 第 2 课 `【核心必学】` 分类 vs 回归（先定准目标，别搞错评估尺子！）
- **二分类 / 多分类**：预测离散标签（会不会流失、是不是欺诈、属于哪类客户）→ 输出概率 `0~1`，再按业务阈值决策。
- **回归**：预测连续数值（下月销售额、二手房成交价、送餐耗时分钟数）→ 绝不要把金额强行切成粗糙区间当分类算（除非业务明确只需分档！）。

### 第 3 课 `【核心必学】` **第一大翻车元凶：数据泄漏（Data Leakage）**
> **大白话类比**：数据泄漏就是**高考前老师不小心把密封真题印进了模拟卷里**——平时模考 99.8 分欢天喜地，一到真正上线面对陌生新用户直接考成 55 分！

- **3 种最隐蔽泄漏现场与根治法**：
  1. **预处理泄漏**：在切分 `train/test` 之前就对全表跑 `StandardScaler().fit_transform(X)` 或用全表均值填缺失值！→ **根治**：所有预处理和模型一律封进 `sklearn.pipeline.Pipeline`，确保只在训练集 `fit`！
  2. **时间穿越泄漏**：用“未来的订单”去预测“过去的订单”（对时间序列任务乱用随机打乱 `train_test_split`）！→ **根治**：涉及时间演化的业务一律**按时间点严格切分**（1–9 月训练，10 月验证，11 月测试）！
  3. **事后特征泄漏**：预测“下单瞬间是否会退货”，却把“退款审核时长”这种事后才产生的列塞进了特征！

### 第 4 课 `【核心必学】` 交叉验证（K-Fold / StratifiedKFold / TimeSeriesSplit）
只随机切分一次 80/20，运气好坏可能让分数上下波动 3%！标准工业做法是 **5 折分层交叉验证（`StratifiedKFold(5)`）**——保证每一折里正负样本比例一致，同时看 5 折的 **均值（看准度）** 和 **标准差（看稳不稳）**；时间序列数据则用 **`TimeSeriesSplit`** 滚动向前验证！

### 第 5 课 `【核心必学】` 类别不平衡陷阱：彻底戒掉只看 `Accuracy` 准确率！
当 10,000 笔交易里只有 50 笔盗刷（0.5%）时，一个闭眼全猜“正常”的傻瓜模型准确率高达 **99.5%**，实际价值为 **0**！
- **正路评估三板斧**：
  - **Precision（精确率 / 查准率）**：你拉响警报拦住的订单里，真坏人占多少？（太低会误杀正常客户惹投诉）；
  - **Recall（召回率 / 查全率）**：所有真坏人里，你抓住了多少？（风控/癌症筛查漏抓代价极惨！）；
  - **PR-AUC / F1 / ROC-AUC**：极度不平衡时 **PR-AUC** 比 ROC-AUC 更敏锐真实！

### 第 6 课 `【核心必学】` 回归指标怎么选：`MAE`、`RMSE`、`MAPE` 与 `R²`
- **`MAE`（平均绝对误差）**：平均每单猜偏多少元——**跟老板汇报最直观，一眼听懂！**
- **`RMSE`（均方根误差）**：对极端离群大错惩罚更狠（猜偏 100 元的惩罚是猜偏 10 元的 100 倍），适合容错率低的精准预测。
- **`MAPE`（平均百分比误差）**：注意当真实值为 `0` 时分母爆零！此时改用 `SMAPE` 或 `MAE / 均值`。

## 阶段二：核心算法与特征工程实战（第 7–14 课）

### 第 7 课 `【核心必学】` 线性回归与逻辑回归（工业界永不过时的“基准试金石”）
任何新项目第一天**必须先用 15 分钟跑通逻辑回归 / Ridge 回归 Baseline**！① 它自带 L1（特征稀疏筛选）/ L2（防权重爆炸）正则化，极难过拟合；② 权重系数直接可解释；③ 只有后续复杂树模型在严谨验证下显著超过这个基线，才值得上复杂方案！

### 第 8 课 `【核心必学】` 决策树与随机森林（Bagging 并行投票抗过拟合）
> **大白话类比**：单棵决策树像一个固执的专家，很容易钻牛角尖记住训练样本的偶发噪声（高方差/过拟合）；**随机森林（Random Forest）**则是同时请 **200 位专家，每人随机只看一部分样本和一部分特征各自建树，最后投票取平均**——个体偏见互相抵消，稳健度飙升！

### 第 9 课 `【核心必学】` 梯度提升树王者：`XGBoost` / `LightGBM` / `CatBoost` 选型对照
与随机森林“并行投票”不同，**GBDT（梯度提升树）**是“串行纠错”——第 2 棵树专啃第 1 棵树算错的残差，第 3 棵树专啃前两棵合计的残差，百棵接力威力惊人！
| 框架 | 核心强项 | 适用场景 |
| --- | --- | --- |
| **`LightGBM`** | 直方图分桶 + Leaf-wise 生长，**速度极快省内存** | 百万级以上大表首选主力（注意控 `num_leaves` 防过拟合！） |
| **`XGBoost`** | 经典稳健、正则项完善、生态与部署最全 | 竞赛、金融风控与生产老牌常青树 |
| **`CatBoost`** | 原生无泄漏处理高基数类别特征（如城市/SKU ID） | 类别列极多、不想手动折腾编码的业务表 |

### 第 10 课 `【核心必学】` 特征工程：真正把模型分数拉高 5 倍的核心内功！
> **老师傅名言**：数据和特征决定了机器学习效果的上限，模型和调参只是无限逼近这个上限！

最立竿见影的 **4 类高价值特征构造法**：
1. **时间周期特征**：把时间戳拆成星期几、是否周末/大促、距离上次购买天数（Recency）；
2. **滑窗聚合特征**：近 7 天 / 30 天消费总额、下单频次、客单价环比变化率；
3. **业务交叉比率**：`近 7 天退货次数 / 总下单次数`、`当前客单价 / 历史平均客单价`（比孤立原始数强十倍！）；
4. **类别编码防坑**：低基数（<10 类）用 `One-Hot`；高基数用折内防泄漏的 `Target Encoding` 或直接交给 `CatBoost / LightGBM` 原生 `categorical_feature`！

### 第 11 课 `【核心必学】` 无监督实战：`K-Means` 客户分群与 `PCA` 降维
- **K-Means 客户分群**（如按 RFM：最近消费/频次/金额分 4 群）前**必须先做特征标准化（StandardScaler）**！否则“消费金额 0–100,000”会把“消费次数 1–20”在欧氏距离里完全淹没！用肘部法则（Elbow）和轮廓系数辅助挑群数 K，更重要的是每群业务含义清晰可运营！
- **PCA 主成分分析**：把几十个高度相关特征压缩为少数几个正交主成分，常用于可视化与去除共线性。

### 第 12 课 `【核心必学】` 无标签异常检测：`Isolation Forest（孤立森林）`
刚上线新业务还没有足够“已确认盗刷/设备故障”标签怎么办？用 **孤立森林**——正常样本抱团需要切很多刀才能隔开，**孤立离群怪胎只需要切 2–3 刀就被单独拎出来**！输出异常得分排 Top-1% 交人工审核，一边拦风险一边迅速攒出第一批高质量正样本！

### 第 13 课 `【核心必学】` 高效超参数调优（`Optuna` + 早停 `early_stopping`）
千万别一上来跑 10 小时的暴力网格搜索（GridSearch）！正确调参顺序：
1. 先锁死学习率 `0.05` 并开启 **`early_stopping_rounds=50`** 自动找最佳树棵数；
2. 优先用 **`Optuna`**（贝叶斯智能寻优）重点调 4 个真正管用的防过拟合旋钮：`max_depth / num_leaves`（控复杂度）、`min_child_samples`（控叶子最小样本）、`subsample / colsample_bytree`（行列随机采样）、`reg_alpha / reg_lambda`（正则化）！

### 第 14 课 `【进阶精通】` 模型可解释性：`SHAP` 让黑盒开口说人话！
金融拒贷、医疗预警或大客户流失预警上线时，业务老大一定会追问：“为什么系统给这位客户打 88 分高风险？”
用 **`SHAP`（Shapley Additive exPlanations）** 只需 5 行代码，既能画出全局特征贡献榜（Summary Plot），又能针对**具体某 1 个客户**清晰展示瀑布图：“基础风险 20% + 近 7 天登录骤降(+35%) + 客诉未闭环(+28%) - 老会员时长(-5%) = 78%”，瞬间赢得业务信任，还能一眼揪出异常穿越特征！

<details>
<summary>自测：在只有 1% 正样本的欺诈检测里，模型 Accuracy 达到 99% 说明效果很棒吗？</summary>
不说明！只要无脑预测全部正常就能拿到 99% 准确率，但欺诈抓捕率（Recall）为 0。应改看 Recall、Precision、PR-AUC 与结合真实误杀/漏放金额算出的业务收益矩阵。
</details>

## 阶段三：从 Notebook 到生产上线与漂移监控（第 15–22 课）

### 第 15 课 `【核心必学】` 用 `Pipeline` + `ColumnTransformer` 杜绝线上线下特征不一致
真实上线头号事故是 **Training-Serving Skew（训练推理偏差）**：训练时用 Python 算的均值填充，上线时后端用 Java 写错了一个除零逻辑！把全部数值缩放、缺失值填充、类别编码与模型严密封装进同一个 Scikit-learn `Pipeline`，保存（推荐 `skops` / ONNX 或可信内网 `joblib`）并在上线前用 50 条样本核对离线和在线预测值小数点后 5 位完全一致！

### 第 16 课 `【核心必学】` 概率校准与业务收益最优阈值决策
模型默认以 `0.5` 作为正负切分点往往是错的！假设**发一张 5 元挽留券**给即将流失的用户能挽回 **100 元利润**，哪怕某用户预测流失概率只有 `0.15`，发券期望收益 `0.15 × 100 - 5 = +10 元` 依然大赚！根据真实“误杀成本 vs 漏放成本”扫一遍阈值曲线找**总净利最高点**，才叫真正懂业务的算法工程师！

### 第 17 课 `【核心必学】` 线下高分上线崩盘：特征漂移（PSI）与概念漂移
模型不是一劳永逸的铁疙瘩：双十一促销、新品改价、竞品补贴都会改变数据分布！线上必须持续监控 **PSI（群体稳定性指标：`PSI < 0.1` 稳定、`0.1–0.25` 预警、`> 0.25` 严重漂移需排查重训！）** 与线上后验真实转化率，建立按月/季度滚动重训机制。

### 第 18 课 `【核心必学】` 工业推荐系统漏斗直觉（召回 → 粗排 → 精排 → 重排）
面对 1,000 万件商品，不可能让精细模型对每件商品挨个打分（会算到明年！）。大厂统一采用 4 级漏斗：**召回**（多路极速捞出 1,000 个候选）→ **粗排**（轻量模型筛到 200 个）→ **精排**（LightGBM / 深度 CTR 模型精准打分挑前 30）→ **重排**（打散同品类防满屏全是同一双鞋、兼顾新品探索与生态规则）。

### 第 19 课 `【核心必学】` A/B 测试验证真业务收益（别被离线 AUC 骗了！）
离线验证 AUC 涨了 `0.008` 不代表上线一定能多赚钱！上线前必做严谨的**随机分流 A/B 实验**（提前算好最小样本量、检查分流是否均匀无 AA 偏差、跑满至少 1 个完整周周期避开周末效应、做统计显著性 `p < 0.05` 检验），拿真实成交/留存增量说话！

### 第 20 课 `【核心必学】` 公平性、隐私安全与算法合规红线
金融授信、招聘筛选与保险定价模型，严禁直接或变相引入涉嫌非法歧视的受保护属性，严禁使用非法购买的黑产公民征信数据；同时在安全边界上，绝不加载互联网陌生来源的 `.pkl` / `.joblib` 文件（Python pickle 反序列化可执行任意恶意系统命令！）。

### 第 21 课 `【求职考证】` 算法 / 数据科学面试高频 5 问通关思路
1. **L1 vs L2 正则化区别**：L1 倾向把无用特征权重压成精确 `0`（自动特征选择）；L2 把权重平滑缩小防共线性过拟合。
2. **Bagging（随机森林）vs Boosting（XGBoost/LightGBM）**：前者并行降方差，后者串行残差拟合降偏差。
3. **为什么防泄漏必须用 `Pipeline`**：确保每一折交叉验证里统计量仅从当前训练折拟合，零偷看验证折。
4. **类别极不平衡怎么处理**：调评估指标（PR-AUC/F1）+ 类权重 `class_weight='balanced'` + 业务阈值寻优（慎用盲目过采样扭曲真实校准概率！）。
5. **时间序列如何验证**：按时间向前滚动切分，严禁随机打乱。

### 第 22 课 `【通关实战】` 20 行 Scikit-learn 跑通防泄漏流失预测 Baseline + 交叉验证
在本地新建 `ml_baseline.py` 亲手跑通这段干净无泄漏模板，然后试着替换成 `HistGradientBoostingClassifier` 或 `LightGBM` 对比 5 折分数提升：
```python
from sklearn.datasets import make_classification
from sklearn.model_selection import cross_val_score, StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

X, y = make_classification(n_samples=1000, weights=[0.9, 0.1], random_state=42)
pipe = make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced"))
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
scores = cross_val_score(pipe, X, y, cv=cv, scoring="average_precision")
print(f"5-Fold PR-AUC: mean={scores.mean():.3f}, std={scores.std():.3f}")
```

<details>
<summary>自测：为什么在切分训练集和测试集之前就对全量数据做了 StandardScaler().fit_transform(X) 是严重错误？</summary>
这会把测试集的均值和方差信息提前泄露进训练阶段（数据泄漏），导致交叉验证评估虚高失真。正确做法是只在训练集上 fit，再 transform 测试集——直接封装进 Pipeline 即可自动杜绝。
</details>

## 附录
### 附录 A 表格模型选型速查
- **基线 / 强可解释**：LogisticRegression / Ridge（封装进 `Pipeline`）。
- **表格主力大杀器**：`LightGBM`（快省内存）/ `XGBoost`（稳健）/ `CatBoost`（强吃类别列）。
- **无监督分群 & 异常**：`K-Means`（前必标准化）/ `Isolation Forest`。
- **可解释归因 & 调参**：`SHAP` + `Optuna`。

### 附录 B 5 大新手翻车清单
1. 先全局缩放/填缺失再切分数据集（预处理数据泄漏）。
2. 时间序列任务使用随机打乱 `train_test_split` 导致时间穿越。
3. 类别极不平衡时只盯着 Accuracy 99% 自嗨。
4. 还没清洗数据和做业务特征，就先花 10 小时暴力网格搜超参数。
5. 上线后从不监控特征分布 `PSI` 与线上真实转化退化。

### 附录 C：可运行阶梯实验与验收指南（含失败路径）

#### C1 诚实证据边界声明

- 本附录的 Gini/信息增益、数据泄漏对照、时序切分、指标口径实验**只用 Python 标准库**，本机 Python 3 实跑。
- **未在本机安装 scikit-learn / XGBoost / LightGBM / Pandas，也无 GPU**：本附录没有调用任何真实模型库、不是真实数据上的跑分；只是从零手算**核心概念与踩坑**。真库 API/参数以官方最新文档为准。
- 本课 `prereq_level=进阶`。**先看懂概念，再去调用真库**——不要伪造 `sklearn.metrics` 输出。

#### C2 阶梯实验（4 个递进：分裂手算 → 数据泄漏 → 时序切分 → 指标口径）

**实验 1：基尼不纯度 / 信息增益手算决策树分裂**

```python
# ml_tabular_lab.py（节选）— 只用标准库 math
import math
def gini(ys):
    n=len(ys); return 1-sum((ys.count(c)/n)**2 for c in set(ys)) if n else 0
def entropy(ys):
    n=len(ys); return -sum((ys.count(c)/n)*math.log2(ys.count(c)/n) for c in set(ys)) if n else 0
root=[0,0,1,1]
print("root Gini=%.3f entropy=%.3f"%(gini(root),entropy(root)))     # .500 1.000
for name,left,right in [("A(完美分)",[0,0],[1,1]),("B(各半)",[0,1],[0,1])]:
    w=(len(left)*gini(left)+len(right)*gini(right))/len(root)
    print(name,"weighted Gini=%.3f Gini gain=%.3f info gain=%.3f"%(w,gini(root)-w,entropy(root)-(len(left)*entropy(left)+len(right)*entropy(right))/len(root)))
```

**预期输出**：`root Gini=0.500 entropy=1.000`；`A(完美分) weighted Gini=0.000 Gini gain=0.500 info gain=1.000`；`B(各半) weighted Gini=0.500 Gini gain=0.000 info gain=0.000`。
**失败路径**：只看节点纯度不看加权（子节点样本少不算权重）→ 选错分裂；信息增益偏向多取值特征（用增益率 C4.5 或限深度）；忘了基尼/熵要对同一集合。

**实验 2：数据泄漏——先全局标准化/填缺失再切分 vs 训练集 fit → 测试集 transform**

```python
train=[1.0,2.0,3.0]; test=[100.0,101.0,102.0]
def fit(xs): m=sum(xs)/len(xs); return m,(sum((x-m)**2 for x in xs)/len(xs))**0.5
mt,st=fit(train); allv=train+test; ma,sa=fit(allv)
print("正确 fit只train: mu=%.2f sigma=%.2f"%(mt,st)); print(" transform test:",[round((x-mt)/st,2) for x in test])
print("泄漏 先全局fit: mu=%.2f sigma=%.2f"%(ma,sa)); print(" transform test:",[round((x-ma)/sa,2) for x in test])
```

**预期输出**：正确 `mu=2.00 sigma=0.82` → `transform test: [120.02, 121.25, 122.47]`；泄漏 `mu=51.50 sigma=49.51` → `transform test: [0.98, 1.0, 1.02]`。
**失败路径**：先在整个数据集 `fit` 标准化/均值填缺失/选特征再做 CV → 测试集（甚至验证集）的均值方差被算进训练 → 分数虚高。**正确顺序**：`train_test_split`（先切）→ 只在训练集 `fit`（scaler/ imputer）→ 同一 `transform` 测试集 → 交叉验证用折叠内 fit（`Pipeline`）。**时间序列更不能随机切**（下条）。

**实验 3：时间序列防未来函数——`TimeSeriesSplit` 扩张窗口，严禁随机 KFold**

```python
# 12 个月数据：每次用过去训练，只对紧接的未来验证（expanding）
for i in range(1,4):
    cut=3*i
    print("fold",i,"train=1..%d"%cut,"val=%d..%d"%(cut+1,cut+3))
print("✗ 随机 KFold 会 train 含未来: 例 train含 t=12, val含 t=1 -> 未来泄露")
```

**预期输出**：`fold1 train1..3 val4..6`；`fold2 train1..6 val7..9`；`fold3 train1..9 val10..12`；随机 KFold 把未来样本放进训练 → 未来函数。
**失败路径**：时间和随机 KFold 混用、随机打乱时间戳、用全期均值做特征 → 用未来预测过去；要按日期排序滚动切、做时序差/滞后特征只能用当时可得信息（lag/rolling 不许 center）。**scikit-learn 用 `TimeSeriesSplit`**（不是 StratifiedKFold）。

**实验 4：指标口径——极端不平衡下 PR-AUC vs ROC-AUC**

```python
TP,FN,TN,FP=8,2,970,20
prec=TP/(TP+FP); rec=TP/(TP+FN); f1=2*prec*rec/(prec+rec)
print("准确率 %.1f%% 精确率 %.2f 召回 %.2f F1 %.2f"%((TP+TN)/(TP+TN+FN+FP)*100,prec,rec,f1))
print("ROC-AUC 可被 TN 撑很高(0.99)；PR-AUC 看正类 precision/recall -> 正类极稀有更该看 PR-AUC")
```

**预期输出**：`准确率 97.8% 精确率 0.29 召回 0.80 F1 0.42`；说明 ROC-AUC 因 TN 大容易看似完美，**正类极端不平衡看 PR-AUC（平均精度 AP）/召回**。
**失败路径**：只看 ROC-AUC 0.99 就上线→正类只10个、误报20=precision 0.29 实际不可用；阈值的选取要看业务代价（漏报/误报）。**真实工程清单（未在机跑）**：`sklearn.model_selection.StratifiedKFold/TimeSeriesSplit`、`Pipeline`+`ColumnTransformer`（fit on train）、`sklearn.metrics.average_precision_score/roc_auc_score/confusion_matrix`、XGBoost `eval_metric=['aucpr','auc']`、`scale_pos_weight`、`early_stopping_rounds`、`train_test_split(stratify=y,random_state=42)`、全流程 seed 固定。

#### C3 常见翻车排查表

| 症状 | 根因 | 排查方法 | 正确修复 |
|---|---|---|---|
| CV分数爆高线上差 | 数据泄漏：全局 fit | 检查 scaler.fit 在全量？ | 先切分，train fit / test transform，Pipeline |
| 时间序列预测离谱高 | 随机 KFold 用未来 | 看 fold 的日期范围 | TimeSeriesSplit，lag/rolling只看过去 |
| 98%准确却没用 | 不平衡只看 accuracy | 打混淆矩阵 | 看 precision/recall/F1、PR-AUC |
| 决策树选错分裂 | 没加权/增益偏向 | 手算 weighted Gini | 加权 Gini、增益率、限深度 |
| 调参越调越差 | 在验证集反复调 | 看是否用测试 | 划分valid/test, nested CV |
| 换随机种子结果乱 | 没固定 random_state | 看随机种子 | 固定 seed + 多seed 均值 |

#### C4 验收自测题（4 题，先答再看）

<details>
<summary>1. Gini 0.5 怎么来的？A 分裂的 Gini gain 是多少？</summary>
root [0,0,1,1]：1−(0.5²+0.5²)=0.5。A 左右纯[0,0]/[1,1]，加权Gini=0 → gain0.5；B 各半 gain0。选 A。信息增益同 A=1.0。
</details>

<details>
<summary>2. 标准化先做全量再切分错在哪？正确顺序？</summary>
全量 fit 的 μ/σ 把测试集信息混进来（实例：正确 μ2 σ0.82 → test 120；泄漏 μ51.5 σ49.5 → test 0.98），CV 分虚高。正确：先 split → 仅 train fit → 同 scaler transform test → Pipeline 在每折内 fit。
</details>

<details>
<summary>3. 为什么时间序列不能随机 KFold？</summary>
随机切会让训练折包含未来日期（如 train t12, val t1）→ 未来函数 score 虚高、上线崩。用 TimeSeriesSplit expanding：fold1 train1..3 val4..6 等；特征只能用当时过去的 lag/rolling（rolling 不加 center）。
</details>

<details>
<summary>4. 正类 1%、ROC-AUC 0.99 该信吗？看什么？</summary>
只看 ROC-AUC 会被 TN 撑高（本例 97.8% 准但 precision .29）；极端不平衡要看 PR-AUC（average_precision）/召回/precision 与业务代价。scikit 用 average_precision_score，XGB 用 scale_pos_weight + eval aucpr。
</details>


## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 表格数据（风控/点击率/销冠预测）别迷信大模型！**先跑通 Logistic Regression + LightGBM/XGBoost 基线**，90% 场景又快又准又好解释！
2. 头号学术与职场翻车：**数据泄漏（Data Leakage）！** 必须在切分 train/test **之后** 才做归一化/缺失值填充/目标编码；时间序列预测**绝不能随机打乱 K-Fold，必须按时间滚动切分！**
3. 业务不平衡样本（如 1% 欺诈率）绝不看 `Accuracy`（全猜正常也有 99%！），盯紧 **`PR-AUC / F1 / 业务收益矩阵`**。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：先在全量数据做标准化/缺失值填充/特征选择再切训练集造成“数据穿越”，离线 AUC 0.98 上线崩成 0.55；类别极度不平衡却只看准确率。救火顺序：① 立刻改用 `Pipeline` 把预处理严格封进交叉验证折内；② 改看 PR-AUC / Recall@K / 业务收益；③ 时间序列数据严禁随机打乱改用时间切分。

### 三、随身工具箱与老手组合口诀
- LightGBM / XGBoost / CatBoost（表格数据三驾马车，CatBoost 原生吃类别特征超香）
- SHAP（向老板/风控合理解释“为什么模型拒了这一单”）
- Optuna（贝叶斯自动调超参数，告别手动瞎试）

> **组合用法口诀**：永远先切 train/val/test 再做一切统计变换 → 必建极简 Baseline（如逻辑回归/均值）再上 XGBoost/LightGBM → 用 SHAP 解释关键特征排错穿越。

### 四、「一招验真」带徒弟自检
- **通关动作**：用 `sklearn.pipeline.Pipeline` 跑一次 5 折交叉验证，并故意放一个与标签相关的“未来字段”看特征重要性是否立刻报警冲到第一。
