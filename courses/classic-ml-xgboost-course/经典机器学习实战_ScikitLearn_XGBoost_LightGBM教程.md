# 经典机器学习实战：Scikit-learn / XGBoost / LightGBM（22 课 + 2 附录）

> **官方权威文档直链**：[Scikit-learn 文档](https://scikit-learn.org/stable/) · [XGBoost 文档](https://xgboost.readthedocs.io/) · [LightGBM 文档](https://lightgbm.readthedocs.io/) · [SHAP 文档](https://shap.readthedocs.io/)
> *提示：表格数据（如风控、销量预测、流失预警）优先用本课经典模型，往往比砸钱上 LLM 更快、更准、更便宜且可解释！*

> **前置知识与本课定位**：请先掌握 [《Python 基础》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html)、[《数据分析 Excel/SQL/Pandas》](../data-analysis-excel-bi/数据分析与办公自动化_Excel_SQL_Pandas_BI教程.html) 与 [《数理逻辑桥接课》](../cs-math-logic-foundation/程序员与AI零基础数理逻辑桥接课.html)。

## 阶段一：机器学习核心范式与防泄漏（第 1–6 课）
### 第 1 课 `【核心必学】` 监督、无监督与什么时候别用大模型
表格预测优先 **XGBoost / LightGBM / CatBoost**；非结构化文本/图像/多模态才上深度学习与大模型！
### 第 2 课 `【核心必学】` 分类 vs 回归（选对目标与指标）
预测“会不会流失”是分类；预测“下月卖多少元”是回归（别把金额当分类乱算！）。
### 第 3 课 `【核心必学】` **第一大翻车元凶：数据泄漏（Data Leakage）**
切记：**所有标准化、缺失值填充、特征编码必须放进 `Pipeline`，只在训练集 `fit`！** 时间序列预测绝不能随机打乱切分（把未来偷塞进训练集 = 线下 99 分线上惨败！）。
### 第 4 课 `【核心必学】` 交叉验证（K-Fold / Stratified / TimeSeriesSplit）
一次随机切分运气成分太大；用 5 折交叉验证看均值与方差更稳！
### 第 5 课 `【核心必学】` 类别不平衡陷阱：别再迷信 `Accuracy` 准确率！
欺诈交易只占 `0.5%`，傻瓜模型全猜“正常”准确率都有 `99.5%`！不平衡分类必看 **`Precision / Recall / F1 / PR-AUC / ROC-AUC`**。
### 第 6 课 `【核心必学】` 回归指标：`MAE`、`RMSE` 与 `R²`
`RMSE` 对极端异常大误差更敏感；业务汇报直接讲 **`MAE`（平均差多少钱/几单）** 最直观！

## 阶段二：核心算法与特征工程（第 7–14 课）
### 第 7 课 `【核心必学】` 线性回归与逻辑回归（极强解释性基线）
永远先跑一个简单的 Logistic/Linear 基线！如果复杂模型只比它高 0.001，宁可用简单模型省运维！
### 第 8 课 `【核心必学】` 决策树与随机森林（Bagging 抗过拟合）
理解分裂准则（Gini/信息增益）与“多棵树投票降低方差”。
### 第 9 课 `【核心必学】` 梯度提升树王者：`XGBoost` 与 `LightGBM`
Boosting 一棵接一棵专门去修前一棵树犯的错！`LightGBM` 基于直方图和按叶子生长，百万行数据几秒跑完；`CatBoost` 原生极擅长高基数类别特征。
### 第 10 课 `【核心必学】` 特征工程（通常比调参多涨 5 倍分！）
时间衍生（星期几/节假日/距上次消费天数）、统计滑窗聚合（近 7/30 天均值）、交互比率、类别编码（One-Hot / Target Encoding 防泄漏！）。
### 第 11 课 `【核心必学】` 无监督：`K-Means` 聚类与 `PCA` 降维
客户分群、异常点初筛；注意 K-Means 之前 **必须做特征标准化**！
### 第 12 课 `【核心必学】` 异常检测（`Isolation Forest`）
在没有坏样本标签的场景里先挑出离群可疑行为供人工复核。
### 第 13 课 `【核心必学】` 超参数调优（`Optuna` / 随机搜索）
别用穷举网格搜索跑三天！先做特征和防泄漏，再用 `Optuna` 配早停高效搜参。
### 第 14 课 `【进阶精通】` 模型可解释性：`SHAP` 告诉业务“为什么判他高风险”
金融/医疗/风控监管绝不接受黑盒拒贷！`SHAP` 能算出每个特征对单笔预测贡献了 `+0.2` 还是 `-0.1`！

<details>
<summary>自测：在只有 1% 正样本的欺诈检测里，模型 Accuracy 达到 99% 说明效果很棒吗？</summary>
不说明！只要无脑预测全部正常就能拿到 99% 准确率，但欺诈抓捕率为 0。应改看 Recall、Precision、PR-AUC 与实际业务误杀成本。
</details>

## 阶段三：上线部署与监控（第 15–22 课）
### 第 15 课 `【核心必学】` `Pipeline` 封装防线上线下不一致
把清洗、编码、缩放与模型打包进同一个 Scikit-learn `Pipeline` 对象统一序列化。
### 第 16 课 `【核心必学】` 概率校准与业务阈值决策
模型输出 `0.3` 概率时，要结合“误杀损失 vs 漏放损失”定最终报警阈值，而不是机械死用 `0.5`！
### 第 17 课 `【核心必学】` 线下高分上线崩盘：特征漂移与概念漂移
市场季节和用户行为变了，模型半年后自然退化——持续监控特征分布 `PSI` 与真实后验指标，定期重训。
### 第 18 课 `【核心必学】` 推荐系统直觉（召回 → 粗排 → 精排 → 重排）
工业级推荐不是一个模型硬算 1000 万商品，而是漏斗逐层筛。
### 第 19 课 `【核心必学】` A/B 测试验证真收益
离线 AUC 涨了 `0.005` 不代表线上真能多赚钱，必须做受控小流量 A/B 对照看显著性！
### 第 20 课 `【核心必学】` 公平性与隐私合规红线
风控/招聘模型严防违规使用歧视性特征或非法获取个人征信数据。
### 第 21 课 `【求职考证】` 算法/数据科学面试高频 5 问
L1 vs L2 正则化、Bagging vs Boosting、为什么防泄漏用 Pipeline、不平衡指标选择、时间序列切分。
### 第 22 课 `【通关实战】` 20 行 Scikit-learn 跑通流失预测 Baseline + 交叉验证
```python
from sklearn.datasets import make_classification
from sklearn.model_selection import cross_val_score, StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
X, y = make_classification(n_samples=600, weights=[0.9, 0.1], random_state=42)
pipe = make_pipeline(StandardScaler(), LogisticRegression())
print("ROC-AUC:", cross_val_score(pipe, X, y, cv=StratifiedKFold(5), scoring="roc_auc").mean().round(3))
```

<details>
<summary>自测：为什么在切分训练集和测试集之前就对全量数据做了 StandardScaler().fit_transform(X) 是严重错误？</summary>
这会把测试集的均值和方差信息提前泄露进训练阶段（数据泄漏），导致交叉验证评估虚高失真。正确做法是只在训练集上 fit，再 transform 测试集（放进 Pipeline 自动完成）。
</details>

## 附录
### 附录 A 表格模型选型速查
- **基线/高解释**：Logistic / Ridge；**表格大杀器**：LightGBM / XGBoost / CatBoost；**无监督分群**：K-Means；**可解释归因**：SHAP。

### 附录 B 5 大新手翻车清单
1. 先缩放/填缺失再切分数据集（数据泄漏）。
2. 时间序列任务随机打乱 `train_test_split`。
3. 类别极不平衡时只盯着 Accuracy 自嗨。
4. 不看业务特征就疯狂跑 10 小时调超参数。
5. 上线后从不监控特征分布与线上真实转化。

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
