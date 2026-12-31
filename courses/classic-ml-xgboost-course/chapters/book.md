# 经典机器学习实战：Scikit-learn / XGBoost / LightGBM（11 课 + 3 附录）


> **工程定位**：企业中绝大多数结构化表格预测任务（金融风控、销量预测、流失预警、定价、推荐精排）优先采用 **LightGBM / XGBoost / CatBoost** 与逻辑回归基线，具备训练快、部署轻量与可解释性强的优势。
> **前置知识与衔接**：机器学习基础概念见 [《AI 与机器学习零基础启蒙》](../ai-ml-zero-foundation/人工智能与机器学习零基础通俗启蒙_告别数学恐惧教程.html)；配套工具见 [《Python 零基础到求职》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html) 与 [《数据分析 Excel/SQL/BI》](../data-analysis-excel-bi/数据分析与办公自动化_Excel_SQL_Pandas_BI教程.html)。
> **版本与安全说明**：`scikit-learn`、`xgboost`、`lightgbm`、`catboost`、`shap`、`optuna` API 随版本演进，以官方最新文档为准；禁止反序列化加载来历不明的 `.pkl` / `.joblib` 文件（`pickle` 可执行任意代码）。
> **主流开发工具 / IDE**：PyCharm 或 VS Code（Python + Jupyter 扩展），勿用系统记事本编写代码。

## 零基础总览：核心术语与表格建模全链路

| 术语 | 大白话含义 | 对应字段或指标 |
| --- | --- | :--- |
| **特征（Feature, `X`）** | 用来做预测的已知线索列 | 近 30 天下单数、会员等级 |
| **标签（Label, `y`）** | 希望预测的目标结果列 | 是否违约（0/1）、成交金额 |
| **Baseline（基线）** | 用最短时间跑通的极简对照模型 | 逻辑回归 / Ridge / 历史均值 |
| **数据泄漏（Leakage）** | 训练过程偷看到测试集或未来信息 | 全局 `fit`、时间穿越、事后列 |
| **过拟合（Overfitting）** | 把训练集噪声当规律背下，泛化差 | 训练分高、验证分显著偏低 |
| **交叉验证（CV）** | 把数据轮流切片验证取均值与标准差 | `StratifiedKFold`、`TimeSeriesSplit` |
| **PR-AUC / AP** | 精确率-召回率曲线下面积 | 极不平衡正类核心指标 |
| **SHAP** | 量化每个特征对单次预测的贡献值 | 瀑布图 / 全局特征重要度 |
| **PSI** | 对比线上与训练期分布差异的指标 | `<0.1` 稳定，`>0.25` 显著漂移 |

```text
[原始业务表] -> [严格按时间/分组切分 train / val / test]
                        |
          [仅在 train 折内 fit: 缺失填充/缩放/编码]  <-- sklearn Pipeline 防泄漏
                        |
          [Baseline (LR/Ridge) -> GBDT (LGB/XGB/CatBoost)]
                        |
          [CV 评估 (PR-AUC/MAE) + Optuna 早停调优 + SHAP 归因]
                        |
          [业务成本矩阵选阈值 -> 安全导出 (ONNX/skops/JSON)]
                        |
          [A/B 在线实验 -> 持续监控 PSI 与后验指标 -> 滚动重训]
```

推荐工程目录结构：

```text
tabular-ml-project/
├── data/                # 只读原始快照（按日期/分组划分，严禁入 Git）
├── features/            # 特征工程 Pipeline（无未来函数）
├── models/              # 导出模型（JSON/ONNX/skops）与元数据清单 YAML
├── src/
│   ├── train.py
│   └── evaluate.py
└── requirements.txt     # 锁定依赖版本
```

**最小隔离环境初始化（Python 3.11+）**：

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux / macOS:      source .venv/bin/activate
pip install scikit-learn xgboost lightgbm catboost shap optuna pandas
python -c "import sklearn, xgboost, lightgbm; print(sklearn.__version__, xgboost.__version__, lightgbm.__version__)"
```

---

## 阶段一：机器学习核心范式与防泄漏铁律（第 1–2 课）

### 第 1 课 监督、无监督与模型选型边界等 3 个连续主题

#### 1. 监督、无监督与模型选型边界

| 任务类型 | 数据形态 | 首选模型族 | 不适用反例 |
| --- | :--- | :--- | :--- |
| **监督 · 表格数据** | 数据库/Excel 行列 | Logistic/Ridge 基线 → LightGBM/XGBoost/CatBoost | 用千亿 LLM 预测 20 列违约表 |
| **监督 · 非结构化** | 图像、文本、音频 | PyTorch 深度学习 / Transformer / 预训练模型 | 只用原始像素拼表格进决策树 |
| **无监督 · 分群/降维** | 无目标标签 | `K-Means`、`HDBSCAN`、`PCA` | 未标准化直接算欧氏距离 |
| **无监督 · 异常检测** | 极少或无异常标签 | `Isolation Forest`、稳健统计分位数 | 盲目强套有监督二分类 |

#### 2. 分类 vs 回归（先定准目标与输出契约）

- **分类（Classification）**：预测离散类别（流失/欺诈/评级），模型应优先输出校准后的**概率 `0~1`**，再由业务阈值决策，便于后期随时调整运营策略而无需重训模型。
- **回归（Regression）**：预测连续数值（销售额、房价、履约分钟数），尽量保留原始连续目标，避免人为切档造成信息损失。金额类长尾目标（如订单金额）可对比直接拟合与 `log1p` 变换后还原 `expm1` 的误差表现。

**建模前 EDA（探索性数据分析）6 项必查表**：

| 检查项 | 诊断目的 | 异常处理建议 |
| :--- | :--- | :--- |
| 行列数与唯一主键 | 排除重复订单/重复用户行 | 去重或确认聚合粒度 |
| 缺失率与缺失机制 | 区分随机缺失 vs 业务未发生 | 树模型可原生处理或追加 `is_missing` 标志 |
| 目标分布与正类比例 | 判断是否极不平衡或长尾 | 确定 `PR-AUC` / `log1p` 与切分策略 |
| 基数与常量列 | 剔除零方差列、识别高基数 ID | 禁将 `user_id` 当数值特征直接喂入模型 |
| 时间跨度与突变点 | 发现断流、改版、促销异常周 | 排查脏周期并按时间点切分 |
| 与目标相关性异常高 | 高度疑似事后穿越特征 | 回溯字段生成时间戳，严防泄漏 |

#### 3. 第一类常见错误：数据泄漏（Data Leakage）

数据泄漏相当于把正式考题混入平时模拟卷，导致离线指标虚高、上线大幅下跌。常见三类隐蔽现场：

| 泄漏类型 | 错误做法 | 正确做法 |
| :--- | :--- | :--- |
| **预处理泄漏** | 切分前对全量执行 `StandardScaler().fit_transform(X)` 或均值填充 | 先切分，预处理与模型全部封进 `Pipeline`，仅在训练折 `fit` |
| **时间穿越泄漏** | 时序/订单表用随机打乱 `train_test_split` | 严格按时间戳切分（如 1–9 月训练、10 月验证、11 月测试） |
| **事后特征泄漏** | 预测“下单时是否退货”却放入“退款审核耗时” | 建特征白名单，仅保留**预测时刻线上真实可得**的字段 |

### 第 2 课 交叉验证（`K-Fold` / `StratifiedKFold` / `TimeSeriesSplit`）等 3 个连续主题

#### 1. 交叉验证（`K-Fold` / `StratifiedKFold` / `TimeSeriesSplit`）

单次 80/20 切分易受随机种子波动影响。常用方案对比：

| 数据特征 | 推荐 CV 策略 | 关键注意 |
| :--- | :--- | :--- |
| 独立同分布表格分类 | `StratifiedKFold(n_splits=5)` | 保持各折正负样本比例一致，同时报告均值与标准差 |
| 同一用户/设备多行记录 | `GroupKFold` / `StratifiedGroupKFold` | 防止同一用户的不同记录同时出现在训练和验证集 |
| 强时间演化业务数据 | `TimeSeriesSplit` / 滚动时间窗 | 严禁随机打乱，验证集日期严格晚于训练集 |

#### 2. 类别不平衡陷阱：戒掉只看 `Accuracy

10,000 笔交易含 50 笔盗刷（0.5%）时，恒输出“正常”的无效模型 `Accuracy` 也有 **99.5%**。

| 指标 | 公式含义 | 业务权衡场景 |
| --- | :--- | :--- |
| **Precision（精确率）** | `TP / (TP + FP)` 报警中真坏人占比 | 拦截误杀代价高（正常用户投诉） |
| **Recall（召回率）** | `TP / (TP + FN)` 真坏人中被抓比例 | 漏报代价极高（大额盗刷、设备故障） |
| **F1** | Precision 与 Recall 调和平均 | 关注二者的均衡折中 |
| **PR-AUC (`AP`)** | 正类 P-R 曲线下面积 | 极不平衡正类首选，不受海量 TN 稀释 |
| **ROC-AUC** | 排序区分能力（TPR vs FPR） | 衡量整体排序，但在 0.1% 正类下易显得虚高 |

**混淆矩阵（Confusion Matrix）业务含义示意（盗刷检测场景）**：

```text
                       模型预测: 正常 (0)        模型预测: 盗刷拦截 (1)
实际: 正常 (0)       |  TN (正确放行, 无损失)  |  FP (误杀正常客户, 客服/流失成本)
实际: 盗刷 (1)       |  FN (漏放盗刷, 赔付损失)|  TP (成功拦截, 止损收益)
```

- 精确率高但召回率低：拦得准但漏得多；召回率高但精确率低：宁可错杀导致大量误报投诉。业务上线应先明确单笔 `FP` 与 `FN` 的估算金额，再确定决策阈值。

#### 3. 回归指标选型：`MAE`、`RMSE`、`MAPE` 与 `R²

| 指标 | 对大误差敏感度 | 零值风险 | 典型用途 |
| --- | :---: | :---: | :--- |
| **MAE** | 线性（稳健） | 无 | 直观汇报“平均每单偏差多少元” |
| **RMSE** | 平方惩罚（敏感） | 无 | 容错低、需严惩极端大误差的场景 |
| **MAPE** | 百分比相对误差 | **真实值为 0 时分母除零** | 销量均远大于 0 的跨量级对比（含零改用 SMAPE/WAPE） |
| **R²** | 解释方差比例 | 负值提示逊于均值基线 | 辅助衡量模型相对常数预测的改进 |

**标准库可运行：回归指标对比（规避真实值为 0 时的 `MAPE` 除零崩溃）**：

```python
import math

def reg_metrics(y_true: list[float], y_pred: list[float]) -> dict[str, float]:
    n = len(y_true)
    mae = sum(abs(a - b) for a, b in zip(y_true, y_pred)) / n
    rmse = math.sqrt(sum((a - b) ** 2 for a, b in zip(y_true, y_pred)) / n)
    wape = sum(abs(a - b) for a, b in zip(y_true, y_pred)) / max(sum(abs(a) for a in y_true), 1e-9)
    smape = sum(2 * abs(a - b) / max(abs(a) + abs(b), 1e-9) for a, b in zip(y_true, y_pred)) / n
    return {"MAE": round(mae, 3), "RMSE": round(rmse, 3), "WAPE": round(wape, 3), "SMAPE": round(smape, 3)}

print(reg_metrics([0.0, 10.0, 100.0, 50.0], [1.0, 12.0, 80.0, 48.0]))
```

---

## 阶段二：核心算法与特征工程实战（第 3–7 课）

### 第 3 课 线性回归与逻辑回归（Baseline 基准试金石）等 2 个连续主题

#### 1. 线性回归与逻辑回归（Baseline 基准试金石）

**一句话：线性回归与逻辑回归（Baseline 基准试金石）。**

- 项目启动第一天优先建立 `StandardScaler + LogisticRegression / Ridge` 基线：① 带 L1（权重稀疏、筛选特征）或 L2（抑制共线性膨胀）正则化；② 系数直观可解释；③ 任何复杂树模型必须先在相同切分协议下稳定超越 Baseline 才值得上线。

- 线性回归预测连续值，形式是特征加权和加偏置；逻辑回归先把加权和经 sigmoid 变成概率，再用交叉熵训练二分类。 它们是理解偏差、方差、正则化和特征尺度的基准，不要把“线性”误解为只能画直线：加特征交互/多项式后可表达弯曲边界，但也会过拟合。
- 训练前要划分训练/验证/测试，分类处理类别比例，数值特征标准化，缺失值策略固定。

- 评价不是只看准确率：回归看 MAE/RMSE 并解释误差单位，分类看混淆矩阵、精确率/召回率和校准；阈值应按误报/漏报成本选择。 例如预测违约，漏掉高风险与误拒正常客户的代价不同。 验收建立最简单可解释 baseline，记录特征版本、系数/重要性、学习曲线和测试集结果，再用树模型比较是否真的增益。
- 错误做法是把测试集反复调到好看、用随机切分处理时间序列、或把相关系数当系数因果；基准的作用是暴露问题和提供诚实的增益。

#### 2. 决策树与随机森林（Bagging 并行降方差）

**一句话：单棵深树容易记忆训练集偶发噪声（高方差/过拟合）。**

- **随机森林（Random Forest）** 同时执行样本 Bootstrap 抽样与特征子集抽样，并行构建数百棵树取投票/均值，显著降低方差且对异常特征缩放不敏感，适合作为中小型表格的强基线。


- 决策树按特征阈值递归切分，用信息增益/基尼等指标降低不纯度，单棵树易记住训练噪声；随机森林用 Bootstrap 样本训练多棵树，并在每次分裂随机选部分特征，最后投票/平均降低方差。 Bagging 的关键是“并行、有放回重采样、聚合”，不是多塞几棵更深的树。
- 对高基数 ID、时间泄漏和类别编码要小心，树可能学到无意义捷径；树深、叶最小样本、特征采样和树数都影响泛化。

- 评估要看 OOB 只能作辅助，最终仍在独立验证集看指标、子群差异和校准。 随机森林能给出特征重要性，但重要性受编码、相关特征和分裂次数影响，不能直接声称因果。
- 验收用简单 baseline 对比、做学习曲线、检查单棵树深度和验证集误差，并保存随机种子；错误做法是不断加深直到训练准确率 100%、用测试集调树数、或把特征重要性当业务决策理由。 模型应配合解释和误差样本人工审查。

### 第 4 课 `【核心必学】` 梯度提升树：`XGBoost` / `LightGBM` / `CatBoost` 选型与参考骨架

#### 核心内容

**一句话：采用串行残差拟合：后续每棵树专门修正前面集成模型的拟合残差（主要降偏差）。**

**GBDT** 采用串行残差拟合：后续每棵树专门修正前面集成模型的拟合残差（主要降偏差）。

| 框架 | 分裂与特征特性 | 核心防过拟合参数 | 推荐场景 |
| --- | :--- | :--- | :--- |
| **LightGBM** | 直方图分桶 + Leaf-wise，速度快省内存 | `num_leaves`、`min_child_samples`、`max_depth` | 百万级以上大表主力 |
| **XGBoost** | Depth-wise 稳健，正则化与部署生态完备 | `max_depth`、`min_child_weight`、`reg_lambda` | 风控、竞赛、跨语言导出 |
#### 核查与边界

| **CatBoost** | 有序目标统计，原生处理高基数类别列 | `depth`、`l2_leaf_reg`、`random_strength` | 城市/SKU/类目极多的表格 |

**XGBoost 二分类不平衡训练参考骨架**（未在本机安装运行，API 参数以官方最新文档为准）：

```python
import xgboost as xgb

scale_pos_weight = (y_train == 0).sum() / max((y_train == 1).sum(), 1)
model = xgb.XGBClassifier(
    n_estimators=2000,
    learning_rate=0.05,
    max_depth=5,
    subsample=0.8,
    colsample_bytree=0.8,
    reg_alpha=0.1,
    reg_lambda=1.0,
    scale_pos_weight=scale_pos_weight,
    eval_metric="aucpr",
    early_stopping_rounds=50,
    random_state=42,
    n_jobs=-1,
)
model.fit(X_train, y_train, eval_set=[(X_val, y_val)], verbose=False)
# 导出安全跨语言 JSON 模型，替代 pickle
model.save_model("models/xgb_churn.json")
```

**`LightGBM` 与 `CatBoost` 参考骨架（原生类别特征写法，API 以官方最新文档为准）**：

```python
# LightGBM（百万级大表主力）
import lightgbm as lgb
lgb_model = lgb.LGBMClassifier(
    n_estimators=2000, learning_rate=0.05, num_leaves=31,
    min_child_samples=50, subsample=0.8, colsample_bytree=0.8, random_state=42,
)
lgb_model.fit(
    X_train, y_train, eval_set=[(X_val, y_val)],
    categorical_feature=["channel", "city"],
    callbacks=[lgb.early_stopping(50, verbose=False)],
)
lgb_model.booster_.save_model("models/lgb_churn.txt")

# CatBoost（高基数类别列无需手工 One-Hot）
from catboost import CatBoostClassifier
cb_model = CatBoostClassifier(
    iterations=2000, learning_rate=0.05, depth=6,
    eval_metric="PRAUC", early_stopping_rounds=50, random_seed=42, verbose=0,
)
cb_model.fit(X_train, y_train, cat_features=["channel", "city", "sku_cat"], eval_set=(X_val, y_val))
cb_model.save_model("models/cb_churn.cbm")
```

### 第 5 课 特征工程：决定效果上限的四类构造法等 2 个连续主题

#### 1. 特征工程：决定效果上限的四类构造法

表格数据上，构造高信息密度业务特征往往比暴力调参提升更大：
1. **时间周期与间隔**：星期几、是否周末/大促、距离上次下单天数（Recency）。
2. **因果滑窗聚合**：仅使用**当前时刻之前**的近 7/30 天消费总额、频次与环比。
3. **业务比率与交叉**：`近 7 天退货次数 / 近 7 天下单次数`、`当前客单价 / 历史平均客单价`。
4. **类别编码策略**：低基数（<10 类）用 `One-Hot`；高基数用折内防泄漏 `TargetEncoder`，或交由 `CatBoost` / `LightGBM` 原生 `categorical_feature` 处理。

**Pandas 无未来函数滑窗示例**（`closed="left"` 或先 `shift(1)` 确保不含当前行标签/当期结果）：

```python
# df 已按 ['user_id', 'order_ts'] 升序排序
df["dow"] = df["order_ts"].dt.dayofweek
df["is_weekend"] = (df["dow"] >= 5).astype(int)
df["prev_amount_mean_3"] = (
    df.groupby("user_id")["amount"]
      .transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean())
)
df["amt_vs_hist_ratio"] = df["amount"] / (df["prev_amount_mean_3"].fillna(df["amount"]) + 1e-6)
```

- **高基数类别防泄漏 `Target Encoding` 思路**：绝不能在全量数据上直接用 `groupby(cat)["y"].mean()` 映射回训练行（会把自身标签和验证标签编码进特征）。
- 正确做法是：① 使用 `scikit-learn` 内置折内 `TargetEncoder(smooth="auto")` 装入 `Pipeline`；② 或手工按 K 折外样本统计（Out-Of-Fold）并对小样本类别做贝叶斯平滑：`(count * cat_mean + m * global_mean) / (count + m)`。

#### 2. 无监督实战：`K-Means` 客户分群与 `PCA` 降维

- `K-Means` 基于欧氏距离，**运行前必须先做 `StandardScaler`**；否则大尺度字段（消费金额 `0–100000`）会完全主导距离，令频次字段（`1–20`）失效。
- 借助肘部法则（Inertia）与轮廓系数（Silhouette Score）初选 `K`，最终以“各群业务画像清晰、运营策略可区分”为准。
- `PCA` 将高相关连续特征正交压缩至少数主成分，用于二维/三维可视化或去除强共线性（同样须仅在训练集 `fit`）。

```python
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

X_scaled = StandardScaler().fit_transform(X_rfm)  # 生产应把 Scaler 存进 Pipeline 供新客推理
for k in range(3, 7):
    labels = KMeans(n_clusters=k, n_init="auto", random_state=42).fit_predict(X_scaled)
    print(f"k={k}, silhouette={silhouette_score(X_scaled, labels):.3f}")
```

### 第 6 课 无标签异常检测：`Isolation Forest`（孤立森林）等 2 个连续主题

#### 1. 无标签异常检测：`Isolation Forest`（孤立森林）

缺乏足够已标注欺诈/故障样本时，可用孤立森林做冷启动初筛。原理：正常点分布密集，随机超平面需切很多刀才能分离；离群异常点通常只需切少数几刀即被孤立。

```python
from sklearn.ensemble import IsolationForest

iso = IsolationForest(n_estimators=200, contamination=0.01, random_state=42)
iso.fit(X_train_normal_or_unlabeled)
# score_samples 越小越异常；取最低 1% 交人工复核沉淀首批标签
anomaly_score = -iso.score_samples(X_new)
```

#### 2. 高效超参数调优（`Optuna` + 早停 `early_stopping`）

**一句话：高效超参数调优（Optuna + 早停 early_stopping）。**

- 推荐调参顺序：① 固定 `learning_rate=0.05` 并开启 `early_stopping_rounds=50` 自动确定树棵数；② 用 `Optuna` 优先调节决定复杂度与泛化的核心旋钮（`num_leaves`/`max_depth`、`min_child_samples`/`min_child_weight`、`subsample`/`colsample_bytree`、`reg_alpha`/`reg_lambda`）；③ 最后单独把 `learning_rate` 降至 `0.02–0.03` 重新早停收敛。

```python
import optuna

def objective(trial):
    params = {
        "max_depth": trial.suggest_int("max_depth", 3, 8),
        "min_child_weight": trial.suggest_int("min_child_weight", 1, 20),
        "subsample": trial.suggest_float("subsample", 0.6, 1.0),
        "colsample_bytree": trial.suggest_float("colsample_bytree", 0.5, 1.0),
        "reg_lambda": trial.suggest_float("reg_lambda", 1e-2, 10.0, log=True),
    }
    # evaluate_cv_pr_auc 使用同一固定 CV 划分训练模型并返回平均 PR-AUC
    return evaluate_cv_pr_auc(params)

study = optuna.create_study(direction="maximize")
study.optimize(objective, n_trials=40)
```

**欠拟合 vs 过拟合调参方向对照表**：

| 诊断症状 | 含义 | 优先调节方向 |
| :--- | :--- | :--- |
| 训练分与验证分**都偏低** | 欠拟合（表达能力不足或特征弱） | 优先补业务特征；适度增大 `max_depth` / `num_leaves`、降低 `reg_lambda` |
| 训练分极高、验证分明显低 | 过拟合（记住训练噪声） | 减小 `num_leaves`/`max_depth`、增大 `min_child_samples`、调低 `subsample`/`colsample_bytree`、增大 `reg_alpha`/`reg_lambda` |
| 各折分数方差极大 | 样本少、切分不稳定或离群值干扰 | 检查异常样本、改用多种子/重复分层 CV、简化特征 |

### 第 7 课 `【进阶精通】` 模型可解释性：`SHAP` 归因与穿越特征排查

风控拒单、授信或高价值流失挽留常需要面向业务逐单解释预测依据。`SHAP` 基于博弈论 Shapley 值分解特征贡献：

```python
import shap

explainer = shap.TreeExplainer(model)
shap_values = explainer(X_val)
# 全局重要度: shap.plots.beeswarm(shap_values)
# 单样本归因: shap.plots.waterfall(shap_values[0])
```

工程额外价值：若某看似普通字段的 SHAP 贡献率远超所有业务直觉强特征（如 `update_ts`、`status_code`），往往意味着抓到了隐蔽的**事后穿越泄漏特征**。

**`SHAP` 使用排障速查表**：

| 现象 | 常见原因 | 处理方式 |
| :--- | :--- | :--- |
| 大表计算 `TreeExplainer` 极慢 | 样本量达百万级 | 抽取 5,000–20,000 条代表性验证样本做全局分析 |
| 两强相关特征重要度此消彼长 | 共线性稀释（如“近 7 天”与“近 14 天消费”） | 合并/筛选冗余特征，或按业务分组汇总 SHAP 值 |
| 预测值与基准+SHAP 和不符 | 分类任务处于 log-odds 空间而非概率空间 | 核对 `model_output` 参数与 `base_values` 量纲 |
| 单个无意义 ID 字段霸榜 | 严重事后泄漏或记住训练期噪声 | 立刻核查字段生成时间线并剔除重训 |

---

## 阶段三：从 Notebook 到生产上线与漂移监控（第 8–11 课）

### 第 8 课 `【核心必学】` 用 `Pipeline` + `ColumnTransformer` 杜绝训练推理偏差

**Training-Serving Skew** 是线上模型掉分主因（如训练时按某规则填缺失，上线后端代码写错默认值或字段顺序）。

```python
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression

num_cols = ["age", "recency_days", "spend_30d"]
cat_cols = ["channel", "vip_tier"]

pre = ColumnTransformer([
    ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())]), num_cols),
    ("cat", Pipeline([("imp", SimpleImputer(strategy="most_frequent")), ("oh", OneHotEncoder(handle_unknown="ignore"))]), cat_cols),
])
pipe = Pipeline([("pre", pre), ("clf", LogisticRegression(class_weight="balanced", max_iter=1000))])
```

上线验收：抽取 50 条覆盖边界值与缺失值的固定样本，验证离线推理与线上服务返回概率误差在 `1e-5` 以内。持久化格式优先 **`model.save_model("*.json")`、`ONNX` 或 `skops`**，避免跨环境与反序列化安全隐患。

**离线特征与线上实时服务对齐清单（避免 Training-Serving Skew）**：
1. 固定特征名称与严格列顺序（将 `feature_names` 写入模型 manifest 并在推理入口断言校验）；
2. 缺失值、`NaN`、`Inf` 与未知类别值的兜底规则统一固化于同一套转换代码或 `ONNX`/`Pipeline`；
3. 导出前抽取 50 条覆盖边界/缺失/极端大值的样本，持久化输入输出 Golden Test JSON，发布新版本时强制核对误差 `< 1e-5`。

### 第 9 课 概率校准与业务收益最优阈值决策等 2 个连续主题

#### 1. 概率校准与业务收益最优阈值决策

默认阈值 `0.5` 假设误报与漏报代价完全相等，这在商业场景中几乎不成立。

**标准库可运行：按真实收益矩阵搜索最优发券阈值**

```python
# 假设场景：挽留券成本 5 元，成功挽回真实流失用户可保住 100 元毛利
def find_best_threshold(y_true, probs, gain_tp=95.0, cost_fp=5.0):
    best_t, best_profit = 0.5, float("-inf")
    for k in range(1, 100):
        t = k / 100.0
        profit = 0.0
        for yt, p in zip(y_true, probs):
            if p >= t:
                profit += gain_tp if yt == 1 else -cost_fp
        if profit > best_profit:
            best_t, best_profit = t, profit
    return best_t, best_profit

y_demo = [0, 0, 0, 1, 0, 1, 0, 0, 1, 0]
p_demo = [0.04, 0.08, 0.12, 0.19, 0.05, 0.62, 0.21, 0.03, 0.44, 0.09]
t_opt, prof = find_best_threshold(y_demo, p_demo)
print(f"最优阈值={t_opt:.2f}, 预计净收益={prof:.1f}")
```

使用 `scale_pos_weight` 或欠采样会扭曲模型输出概率的真实刻度，阈值计算或概率展示前应使用 `CalibratedClassifierCV` 做 Platt/Isotonic 校准（或直接用真实分布验证收益）。

#### 2. 特征漂移（PSI）与概念漂移监控

| PSI 范围 | 状态判断 | 建议动作 |
| :---: | :--- | :--- |
| `< 0.10` | 分布稳定 | 常规监控 |
| `0.10 – 0.25` | 轻微/中度漂移 | 排查业务改版、数据源字段变更与促销影响 |
| `> 0.25` | 显著漂移 | 立即检查上游管道，评估重训与阈值重标定 |

**标准库可运行：PSI 计算函数**

```python
import math

def calc_psi(expected_pcts: list[float], actual_pcts: list[float], eps: float = 1e-6) -> float:
    total = 0.0
    for e, a in zip(expected_pcts, actual_pcts):
        e = max(e, eps)
        a = max(a, eps)
        total += (a - e) * math.log(a / e)
    return round(total, 4)

print("稳定分布 PSI:", calc_psi([0.2, 0.3, 0.3, 0.2], [0.21, 0.29, 0.28, 0.22]))
print("显著漂移 PSI:", calc_psi([0.2, 0.3, 0.3, 0.2], [0.05, 0.15, 0.35, 0.45]))
```

- **生产分箱与监控节奏铁律**：计算 `PSI` 的分箱边界（quantile edges）**必须仅在基线训练集上一次性固定**，线上新数据落入同一套分箱统计占比；禁止按线上当月数据重新切分位点（否则会掩盖整体均值偏移）。
- 建议频率：核心特征分布每日巡检、模型输出分数分布每日巡检、后验真实标签指标（如 T+7/T+30 坏账率）按回收周期复盘。

| 监控层 | 指标 | 典型触发阈值 |
| :--- | :--- | :--- |
| 上游数据质量 | 缺失率突变、枚举新增未知值 | 较基线变化 > 5% 立即告警 |
| 特征分布漂移 | 单特征 `PSI`（固定基线分箱） | `> 0.10` 关注，`> 0.25` 排查重训 |
| 预测分布漂移 | 模型输出概率分箱 `PSI`、拦截率 | 连续 3 日偏离基线需人工介入 |
| 后验业务效果 | 真实 `PR-AUC` / 挽回率 / 坏账率 | 显著劣于回滚基准则切回旧版或影子重训 |

### 第 10 课 工业推荐系统四级漏斗直觉等 2 个连续主题

#### 1. 工业推荐系统四级漏斗直觉

> **为什么要分四级漏斗？** 如果拿最精密的大模型给 1000 万件商品逐一打分，用户刷一次手机要等半分钟！所以先用简单粗暴的规则“海选”（召回）→ 轻量模型初筛（粗排）→ 精密模型细打分（精排）→ 最后做去重防刷屏（重排），既快又准。

```text
10,000,000 商品池
  --> [召回 Recall]  多路向量/协同过滤/规则极速捞回 ~1,000 候选
  --> [粗排 Pre-rank] 轻量双塔/LR 筛选至 ~200 候选
  --> [精排 Rank]     LightGBM / 深度 CTR・CVR 模型精打分选 Top 30
  --> [重排 Re-rank]  去重打散品类、新品探索、业务规则兜底
```

经典表格 GBDT 在中小型推荐精排、广告点击率早期基线以及重排融合打分阶段依然具有高性价比。

#### 2. A/B 测试验证真实业务收益

离线 AUC 提升不等于线上收入增长。标准 A/B 上线前检查项：
1. **分流均匀性检验（AA / SRM）**：验证实验组与对照组流量比例符合预设（如 50/50 无样本比率失配）。
2. **完整周期运行**：至少覆盖完整 1 个自然周以消除工作日与周末周期性偏差。
3. **护栏指标齐备**：除主指标（如成交额/留存）外，同步盯紧延迟、投诉率、退款率与客诉量。
4. **统计显著性与样本量**：提前确定最小可检测效应（MDE）与显著性水平（常规 `p < 0.05`），避免中途窥探结果提前停实验。

**标准库可运行：A/B 实验分流均匀性（SRM）卡方快检（50/50 预设流量）**：

```python
def srm_chi2_50_50(n_control: int, n_treat: int) -> tuple[float, str]:
    total = n_control + n_treat
    exp = total / 2.0
    chi2 = ((n_control - exp) ** 2 + (n_treat - exp) ** 2) / exp
    # 自由度 df=1，alpha=0.001 临界值约 10.83；显著超出说明分流或日志上报存在 Bug
    status = "SRM 异常：暂停下结论并排查分流" if chi2 > 10.83 else "分流比例未见显著异常"
    return round(chi2, 2), status

print(srm_chi2_50_50(50120, 49880))
print(srm_chi2_50_50(51200, 48800))
```

### 第 11 课 公平性、隐私合规与模型制品安全等 3 个连续主题

#### 1. 公平性、隐私合规与模型制品安全

- **数据与特征合规**：授信、招聘、保险定价模型严禁直接或变相引入违法歧视受保护特征；严禁使用来源不明或违规采集的个人数据。
- **制品反序列化安全**：Python `pickle` / `joblib` 加载时可执行任意代码。仅从内部受控且校验哈希的制品库读取模型，并优先迁移至 **`XGBoost JSON`、`LightGBM TXT`、`ONNX` 或 `skops`**。

- 公平性先定义受保护属性和业务场景，检查不同群体上的误报/漏报、校准和拒绝率，而不是只看总体 AUC。 差异可能来自采样的历史偏差、代理特征（邮编等间接代表群体）和标签定义；移除敏感列不保证公平，因为相关变量仍在。 选阈值时要明确成本与治理，不能偷偷用敏感信息定价、招聘或信贷；地区法规和具体场景要按专业意见核对。

- 隐私方面做最小化采集、去标识化、访问控制和模型制品权限，训练数据的删除/撤回要有可执行流程；模型文件、特征清单、阈值、校准器和评估结果都算资产，可能被窃取或篡改。
- 验收做数据卡和模型卡、子群指标、对抗性/异常输入检查、依赖漏洞和制品签名；错误做法是把公平性当一次报告、把隐私当“删掉姓名列”、或只保护训练数据不保护推理日志。 上线后要监控漂移、申诉与人工复核。 模型上线前应由业务、法务与技术共同确认可解释的拒绝理由和人工纠错渠道。

#### 2. 算法与数据科学面试高频 5 问

| 问题 | 核心答点 |
| :--- | :--- |
| L1 vs L2 正则化区别？ | L1 产生稀疏解（特征选择）；L2 平滑压缩权重缓解共线性与过拟合 |
| Bagging vs Boosting？ | 随机森林并行降方差；GBDT 串行拟合残差降偏差 |
| 为何必须用 `Pipeline`？ | 保证 CV 每折仅用训练折统计量 `fit`，杜绝预处理泄漏与线上线下偏差 |
| 极不平衡分类如何处理？ | 换用 `PR-AUC`/`F1` + 类别权重 + 成本矩阵寻优阈值（慎用盲目过采样扭曲概率） |
| 时间序列如何划分验证集？ | 严格按时间顺序滚动扩张切分，滞后/滑窗特征仅引用历史时刻 |

#### 3. 最小可复现防泄漏 Baseline 模板

安装 `scikit-learn` 后运行 `ml_baseline.py`，后续可替换 `HistGradientBoostingClassifier` 或 `LightGBM` 在完全相同的 `cv` 上横向对比：

```python
from sklearn.datasets import make_classification
from sklearn.model_selection import cross_val_score, StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

X, y = make_classification(n_samples=1000, weights=[0.9, 0.1], random_state=42)
pipe = make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=1000))
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
scores = cross_val_score(pipe, X, y, cv=cv, scoring="average_precision")
print(f"5-Fold PR-AUC: mean={scores.mean():.3f}, std={scores.std():.3f}")
```

**生产模型清单（Model Manifest YAML 示例）**：

```yaml
model_name: churn_xgb_v2
artifact_path: models/xgb_churn_v2.json
artifact_sha256: "<COMPUTED_SHA256>"
train_window: "2026-01-01..2026-09-30"
val_window: "2026-10-01..2026-10-31"
test_metric_pr_auc: 0.412
decision_threshold: 0.18
owner: growth-ml-team
```

---

> **配套实战工程**：[ai-rag-eval-starter](../../projects/ai-rag-eval-starter/README.md) 可直接运行。建议动手：为检索或分类样本建立可解释基准和离线指标。

##### 毕业最小交付（1 个能拿出手的作品）

**做什么**：用固定种子生成 240 条不平衡表格样本，训练一个浅层 XGBoost 模型，并输出受控的 PR-AUC 门槛结果和模型卡。

**最低版本**：Python 3.12+、NumPy 2.x、scikit-learn 1.5+、XGBoost 2.1+。

##### Lv1｜零基础最小版（10 分钟跑通）

**第 1 步｜建目录与文件**

```bash
python -c "from pathlib import Path; p=Path('r11_tabular/xgb_smoke.py'); p.parent.mkdir(parents=True, exist_ok=True); p.touch()"
python -m pip install "numpy>=2" "scikit-learn>=1.5" "xgboost>=2.1"
```

**第 2 步｜复制完整代码**

```python
import json

import numpy as np
from sklearn.datasets import make_classification
from sklearn.metrics import average_precision_score
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier

FEATURES, LABELS = make_classification(
    n_samples=240,
    n_features=6,
    n_informative=4,
    weights=[0.78, 0.22],
    class_sep=1.6,
    random_state=7,
)
train_x, test_x, train_y, test_y = train_test_split(
    FEATURES,
    LABELS,
    test_size=0.25,
    random_state=7,
    stratify=LABELS,
)
# 分层切分保留少数类比例，避免随机切分偶然把正样本抽空。

# 浅树与学习率上限先控制过拟合，再谈调参宽度。
model = XGBClassifier(
    n_estimators=45,
    max_depth=2,
    learning_rate=0.18,
    subsample=0.9,
    colsample_bytree=0.9,
    eval_metric="logloss",
    random_state=7,
)
model.fit(train_x, train_y)
probabilities = model.predict_proba(test_x)[:, 1]
pr_auc = average_precision_score(test_y, probabilities)
print(json.dumps({
    "train_rows": len(train_y),
    "test_rows": len(test_y),
    "pr_auc_pass": bool(pr_auc >= 0.70),
}, ensure_ascii=False))
```

**第 3 步｜运行并核对输出**

```bash
python r11_tabular/xgb_smoke.py
```

预期输出：

```text
{"train_rows": 180, "test_rows": 60, "pr_auc_pass": true}
```

**第 4 步｜故意改错看坑（真实报错）**：训练时用 NumPy 数组、预测时却传入列顺序不同的 DataFrame，XGBoost 会报 `ValueError: feature_names mismatch`；修法是固定列清单并在推理入口按清单重排。

##### Lv2｜进阶升级 + 正规大厂目录结构

大厂标准分层目录树：

```text
tabular-platform/
├─ data/{raw,splits}
├─ features/{transformers,schema}
├─ training/{baseline,xgb}
├─ evaluation/{metrics,model_card}
└─ serving/{api,monitor}
```

**关键增量代码（Scaler 与模型封装进同一 Pipeline）**

```python
import json

from sklearn.metrics import average_precision_score
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

pipeline = make_pipeline(
    # 缩放器放进 Pipeline，交叉验证每折都只拟合训练部分以防泄漏。
    StandardScaler(),
    XGBClassifier(
        n_estimators=35,
        max_depth=2,
        learning_rate=0.2,
        eval_metric="logloss",
        random_state=7,
        n_jobs=1,
    ),
)
folds = StratifiedKFold(n_splits=3, shuffle=True, random_state=7)
# 用固定折口令切分可重复，PR-AUC 比准确率更适合不平衡标签。
scores = cross_val_score(
    pipeline,
    FEATURES,
    LABELS,
    scoring="average_precision",
    cv=folds,
)
spread = max(scores) - min(scores)
# 折间波动过大时要求复核，不能只挑一个好看的平均值上线。
report = {
    "folds": len(scores),
    "auc_pass_folds": sum(score >= 0.65 for score in scores),
    "spread_le_0.15": bool(spread <= 0.15),
    "status": "PASS" if spread <= 0.15 else "REVIEW",
}
print(json.dumps(report, ensure_ascii=False))
```

预期输出：

```text
{"folds": 3, "auc_pass_folds": 3, "spread_le_0.15": true, "status": "PASS"}
```

##### Lv3｜准上线加固清单

- 数据与配置：记录训练截止时间、特征版本、随机种子和数据许可；阈值与权重由配置管理，不写进代码。
- 可观测：每次训练保存 PR-AUC、校准曲线和模型卡；日志记录特征分布告警并脱敏，不记录原始用户行。
- 稳定性：空输入、缺列、NaN 比例超限时拒绝预测并回落人工；训练失败保留上一已签名模型。
- 安全：模型服务校验字段类型和长度；训练产物做哈希与最小权限存储，禁止把敏感样本带到外部服务。
- 交付与回滚：CI 检查时间切分、3 个 Seed 波动与特征漂移；指标下降超阈值自动阻断并回滚。
- 可测验收：3 折/3 Seed 的 PR-AUC 波动 ≤0.02、测试集只用一次；简历可写“示例目标：构建无泄漏表格模型，PR-AUC 达 0.70，较 0.22 的多数类基线提升 0.48。”

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A 表格模型选型速查

| 场景 | 首选方案 | 配套组件 |
| :--- | :--- | :--- |
| 极简基准 / 强可解释 | LogisticRegression / Ridge | `Pipeline` + `StandardScaler` |
| 表格主力高精度 | `LightGBM` / `XGBoost` / `CatBoost` | `Optuna` + 早停 + `SHAP` |
| 无标签客户分群 | `K-Means` | 强制前置标准化 + 轮廓系数 |
| 无标签异常检测 | `Isolation Forest` | Top-1% 人工复核回流 |
| 安全跨语言部署 | `ONNX` / 原生 JSON・TXT / `skops` | 50 样本离线在线对齐校验 |

#### 附录 B 常见建模失误清单

1. 先全局缩放/填缺失再切分数据集（预处理泄漏）。
2. 时间序列任务使用随机打乱 `train_test_split`（时间穿越）。
3. 类别极不平衡时仅汇报 `Accuracy`（指标失真）。
4. 未做好数据清洗与业务特征前先长时间暴力网格调参。
5. 上线后从不监控特征 `PSI` 与真实后验指标漂移。
6. 从不可信外部来源直接 `pickle.load` 加载模型文件。

### 附录 C：可运行阶梯实验与验收指南（含失败路径）

#### C1 诚实证据边界声明

- 本附录 Gini/信息增益、数据泄漏对照、时序切分、指标口径实验**仅依赖 Python 标准库**，可在任意 Python 3 环境直接运行。
- 本附录不依赖已安装的 `scikit-learn` / `XGBoost` / `LightGBM` / `Pandas` 或 GPU，不包含真实业务数据集跑分；真库 API 与参数以官方最新文档为准。

#### C2 阶梯实验（4 个递进：分裂手算 → 数据泄漏 → 时序切分 → 指标口径）

**实验 1：基尼不纯度 / 信息增益手算决策树分裂**

```python
import math

def gini(ys):
    n = len(ys)
    return 1 - sum((ys.count(c) / n) ** 2 for c in set(ys)) if n else 0

def entropy(ys):
    n = len(ys)
    return -sum((ys.count(c) / n) * math.log2(ys.count(c) / n) for c in set(ys)) if n else 0

root = [0, 0, 1, 1]
print("root Gini=%.3f entropy=%.3f" % (gini(root), entropy(root)))
for name, left, right in [("A(完美分)", [0, 0], [1, 1]), ("B(各半)", [0, 1], [0, 1])]:
    w_g = (len(left) * gini(left) + len(right) * gini(right)) / len(root)
    w_e = (len(left) * entropy(left) + len(right) * entropy(right)) / len(root)
    print(name, "weighted Gini=%.3f Gini gain=%.3f info gain=%.3f" % (w_g, gini(root) - w_g, entropy(root) - w_e))
```

- **参考输出**：`root Gini=0.500 entropy=1.000`；`A(完美分) weighted Gini=0.000 Gini gain=0.500 info gain=1.000`；`B(各半) weighted Gini=0.500 Gini gain=0.000 info gain=0.000`。
- **失败路径**：只看单一子节点纯度而忽略样本数加权会导致选错分裂；信息增益偏向多取值特征（需控制树深或采用增益率）。

**实验 2：数据泄漏对照（先全局 fit vs 仅训练集 fit）**

```python
train = [1.0, 2.0, 3.0]
test = [100.0, 101.0, 102.0]

def fit(xs):
    m = sum(xs) / len(xs)
    return m, (sum((x - m) ** 2 for x in xs) / len(xs)) ** 0.5

mt, st = fit(train)
ma, sa = fit(train + test)
print("正确 fit只train: mu=%.2f sigma=%.2f" % (mt, st), "-> test:", [round((x - mt) / st, 2) for x in test])
print("泄漏 先全局fit: mu=%.2f sigma=%.2f" % (ma, sa), "-> test:", [round((x - ma) / sa, 2) for x in test])
```

- **参考输出**：正确 `mu=2.00 sigma=0.82 -> test: [120.02, 121.25, 122.47]`；泄漏 `mu=51.50 sigma=49.51 -> test: [0.98, 1.0, 1.02]`。 **失败路径**：切分前全局标准化或填缺失会把测试集分布带入训练，导致 CV 虚高。
- 正确顺序为：**先切分 → 仅训练折 `fit` → 同参数 `transform` 验证/测试折**。

**实验 3：时间序列防未来函数（扩张窗口）**

```python
for i in range(1, 4):
    cut = 3 * i
    print(f"fold {i}: train=1..{cut}  val={cut + 1}..{cut + 3}")
print("反例: 随机 KFold 可能出现 train 含 t=12、val 含 t=1，构成未来信息泄漏")
```

```python
# 业务数据切分常用防穿越检查函数（标准库，核验 train/val/test 无时间戳重叠或实体泄漏）
def assert_no_time_overlap(train_ts: list[int], val_ts: list[int], test_ts: list[int]) -> None:
    assert max(train_ts) < min(val_ts), "train 与 val 存在时间重叠!"
    assert max(val_ts) < min(test_ts), "val 与 test 存在时间重叠!"

def assert_no_entity_overlap(train_ids: set[str], val_ids: set[str]) -> None:
    overlap = train_ids & val_ids
    assert not overlap, f"发现 {len(overlap)} 个实体同时跨训练与验证集!"
```

**失败路径**：随机打乱时间戳或使用 `rolling(..., center=True)` 会引入未来数据；生产中应采用 `TimeSeriesSplit` 与严格历史滞后特征。

**实验 4：极端不平衡下指标口径对比**

```python
TP, FN, TN, FP = 8, 2, 970, 20
prec = TP / (TP + FP)
rec = TP / (TP + FN)
f1 = 2 * prec * rec / (prec + rec)
print("准确率 %.1f%% 精确率 %.2f 召回 %.2f F1 %.2f" % ((TP + TN) / (TP + TN + FN + FP) * 100, prec, rec, f1))
```

**参考输出**：`准确率 97.8% 精确率 0.29 召回 0.80 F1 0.42`。当负类极多时 `Accuracy` 与 `ROC-AUC` 易显虚高，需优先关注 **`PR-AUC`（平均精度 AP）、召回率、精确率及业务净收益**。

#### C3 常见故障排查表

| 症状 | 根因 | 排查方法 | 正确修复 |
| --- | --- | --- | --- |
| 离线 CV 极高线上骤降 | 数据泄漏：全局 `fit` 或事后列 | 检查 `fit` 位置与 SHAP 异常榜首特征 | 先切分，装入 `Pipeline`，移除事后字段 |
| 时序预测异常准确 | 随机 KFold 导致未来穿越 | 打印各折日期上下界 | 换 `TimeSeriesSplit`，禁用 `center=True` |
| 98% 准确率无业务价值 | 类别不平衡误看 Accuracy | 输出混淆矩阵 | 改看 `PR-AUC` / `Precision` / `Recall` / 成本矩阵 |
| 树模型选错分裂 | 忽略加权或高基数偏向 | 核对加权 Gini | 限制深度/`min_child_samples`、检查类别编码 |
| 调参后测试集反降 | 在单一验证集过拟合调参 | 核对是否隔离终测集 | 留独立 Holdout 测试集或 Nested CV |
| 复现结果漂移 | 未固定随机种子 | 检查 `random_state` | 固定种子并报告多折均值与标准差 |

#### C4 关键概念核验

| 问题 | 核验结论 |
| :--- | :--- |
| 为什么不能在切分前全局标准化？ | 会把测试集均值方差混入训练（如 `[1,2,3]` 与 `[100,101,102]` 混算后测试值被压成 `~1.0`） |
| 决策树 `A([0,0],[1,1])` 与 `B([0,1],[0,1])` 选谁？ | `root Gini=0.500`，A 加权 Gini 为 `0.000`（gain `0.500`），B gain 为 `0.000`，选 A |
| 时间序列验证应选用何种切分？ | 扩张/滚动时间窗口（`TimeSeriesSplit`），禁止随机 KFold |
| 正类 1%、ROC-AUC 0.99 能否直接上线？ | 不能，须查混淆矩阵、`PR-AUC` 与真实业务误杀/漏报收益 |

#### R3 定向补强 · classic-ml-xgboost-course

##### 反适用边界：什么时候不要用
- 没有历史标签、样本少且特征不稳定时不要先上 XGBoost；改用规则/领域模型并做可解释基线。 先看看每个特征是否未来可得，目标泄漏、同一用户跨训练验证和时序随机切分会虚高。 高特征重要性不是因果，SHAP 也不证明谁造成违约。
- 类别极不均衡下准确率 99% 可能只是全猜多数类，阈值要由成本和校准决定；“模型上线提升”也要区分预测性能与干预效果。

##### 最小实践闭环：表格风险预测
- 用公开或有授权的无个人身份表格，先做线性/逻辑基线，再训练树模型，固定随机种子并只按时间/用户分组验证。 构建未来可得、训练期计算的字段，排除事后字段；比较 AUC、PR、校准与不同阈值下误报/漏报，列出失败用户群体。
- 完成证据包括数据字典、切分、基线、超参搜索范围、训练/推理版本、阈值与人工使用方式、漂移和回退；如果需要解释，给单例特征贡献与反事实验证，不把分数贴给个人作为拒绝唯一依据，涉及信贷/就业须专业合规评估。

##### 闭卷自测
<details class="qa-box">
<summary>1. 训练集 AUC 0.99 能上线吗？</summary>
<p>不。先看泄漏、切分和外部验证；高训练分数可能是背答案，真实部署还要校准与容量。</p>
</details>
<details class="qa-box">
<summary>2. 为什么丢掉随机种子的复现很重要？</summary>
<p>数据切分、采样、并行和版本不同会改分数；保留环境与原始划分才能审计模型差异。</p>
</details>
<details class="qa-box">
<summary>3. 特征重要性高能否用于干预？</summary>
<p>不能自动。模型关联受混淆和选择影响；干预要实验或因果设计评估。</p>
</details>

## 工程要点与常用工具

### 一、3 条核心工程要点
1. 表格预测任务优先跑通 **逻辑回归/Ridge Baseline + LightGBM/XGBoost/CatBoost**，兼顾速度、精度与可解释性。
2. 严守防泄漏底线：先切分（时序按时间切）→ 统计变换仅在训练折 `fit`（封入 `Pipeline`）→ 排除事后字段。
3. 不平衡样本紧盯 **`PR-AUC` / `F1` / 业务收益矩阵**，上线后持续监控 `PSI` 漂移。

### 二、常见问题与排查顺序
遇到离线高分线上崩盘：① 检查 `Pipeline` 外是否残留全局 `fit`；② 检查是否存在时间穿越或 SHAP 异常高权重事后列；③ 核对线下与线上特征工程实现及缺失值填充一致性；④ 核对概率校准与业务阈值。

### 三、常用工具组合
- **LightGBM / XGBoost / CatBoost**：表格主力模型（`CatBoost` 擅长高基数类别特征）
- **SHAP + Optuna**：单样本归因排错与贝叶斯早停调参
- **ONNX / skops / 原生 JSON**：安全跨环境模型导出

> **工程口诀**：先切分再变换 → 建极简 Baseline → 上 GBDT 配早停 → 用 SHAP 查穿越 → 监控 PSI 防漂移。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`AUC`** | Area Under ROC Curve | 分类模型区分能力分（0.5 瞎猜，越接近 1 越好） |
| **`SHAP`** | SHapley Additive exPlanations | 解释机器学习模型为何给出该预测的归因方法 |
| **`PR`** | Pull Request | 合并请求：提交代码前请队友审查改动再合入主分支 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`RMSE`** | Root Mean Square Error | 均方根误差，对大预测失误惩罚更重 |
| **`MAE`** | Mean Absolute Error | 平均绝对误差，预测值和真实值平均差多少 |
| **`YAML`** | YAML Ain't Markup Language | 靠缩进表示层级的配置文件格式（Docker/K8s/CI 常用） |
| **`SKU`** | Stock Keeping Unit | 最小库存单位（如“红色 L 码”算一个 SKU） |
| **`LLM`** | Large Language Model | 大语言模型，擅长理解和生成文字与代码 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`SQL`** | Structured Query Language | 结构化查询语言：跟关系型数据库查数改数的通用语言 |
| **`GPU`** | Graphics Processing Unit | 图形处理器（显卡），专管画面渲染、视频编解码和 AI 并行计算 |


### 精通级毕业验收项目与交付标准（经典机器学习实战：Scikit-learn / XGBoost / LightGBM）

- **综合实战任务**：围绕一组真实/脱敏样本数据完成清洗、指标建模、可视化看板或实验检验报告。核心检验术语：`AUC`、`SHAP`、`PR`、`JSON`。
- **安全与边界红线**：严守用户隐私脱敏与数据最小可见原则。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 口径唯一明确、可一键重跑复现，并写清结论的适用边界与反例 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 直接拿均值下结论，忽略辛普森悖论、幸存者偏差与脏数据 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
