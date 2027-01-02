# 推荐系统、搜索排序与计算广告算法实战：召回、粗排、精排、重排与多任务学习

> **算法伦理、隐私与合规边界**：依据《互联网信息服务算法推荐管理规定》与《个人信息保护法》，工业搜广推系统必须守住三条红线：① **反信息茧房与多样性保障**：不得利用沉迷机制无节制诱导连续消费，必须在重排层设置类目/作者打散窗口与跨兴趣探索流量；② **禁止价格歧视与大数据杀熟**：电商与本地生活排序定价模型严禁根据用户画像、设备型号、消费能力对相同商品实施差异化提价；③ **最小必要采集与用户知情选择权**：敏感特征严格脱敏并遵循最小必要原则，前端必须提供便捷的个性化推荐关闭按钮（一键切换至时间流/热门非个性化榜）与兴趣标签增删管理入口。

---

## 第一部分：搜广推漏斗直觉、特征工程与离线评测基石；协同过滤、双塔召回、多兴趣序列与粗排架构

### 第 1 课 课程导览与搜广推参数工具

零基础导读：推荐与搜索先召回候选，再排序、重排并兼顾体验；广告再加竞价、质量、预算和校准，评估要区分点击、转化与长期价值。它像舞台选角，先从海量演员中找出可能合适的人，再细看演技、搭配与档期；只凭一次试镜点击就签下全员，常会重复又失望。

信息流先做多路召回和负采样校正，精排预测兴趣与转化，重排控制多样性；广告排序结合出价和质量，并以真实收益与校准检查日志。点击模型学到的点击不等于用户满意，曝光日志也不代表没有偏置；不断追实时点击、忽略位置偏差与校准，会制造标题党、茧房和预算错配。

#### 1. 推荐系统（第 1 课）：概念来路与适用边界

##### 1.1 推荐系统（第 1 课）：版本与演进

推荐、搜索与计算广告是机器学习商业变现最成熟的超级工程系统：在几十毫秒内从亿级候选池里为每个人精准匹配内容、商品与广告。

**关键节点**：

- **2006–2010**：协同过滤与矩阵分解在 Netflix 竞赛与电商推荐中奠定工业基础
- **2016–2018**：Wide & Deep、DeepFM、DIN 与双塔召回推动深度学习全面接管精排与召回
- **2018–2021**：MMoE、PLE、ESMM 多任务建模与 oCPX 智能出价大幅提升广告与内容效率
- **2024–2026**：超长行为序列建模（SIM/TWIN）与生成式语义 ID 推荐开启下一代范式

#### 2. 动手核验：课程导览与搜广推参数工具

本课程共设 5 个阶段、32 课与 3 份速查附录，遵循“先建立物理约束→再拆解单点模型→最后打通多目标与系统工程”的递进路径：

#### 3. 底层结构：课程导览与搜广推参数工具

在打开任何推荐算法论文之前，先建立一个工程直觉：

**推荐、搜索与计算广告并非三个彼此割裂的孤岛，而是共用同一套“候选漏斗—多目标打分—集合重排—线上实验”底座的孪生系统**。 当你刷短视频、在电商搜索关键词、或看到一条标注“广告”的原生卡片时，背后都在几十毫秒内完成了数百万至数亿物品的筛选、打分与商业博弈。

在打开任何推荐算法论文之前，先建立一个工程直觉：

**推荐、搜索与计算广告并非三个彼此割裂的孤岛，而是共用同一套“候选漏斗—多目标打分—集合重排—线上实验”底座的孪生系统**。 当你刷短视频、在电商搜索关键词、或看到一条标注“广告”的原生卡片时，背后都在几十毫秒内完成了数百万至数亿物品的筛选、打分与商业博弈。

为了让你在阅读文字公式前先“摸到”系统物理边界，我们在第一课直接嵌入了三合一交互式沙盒。

建议你在学习不同阶段时反复回来拖拽滑块：
1. **阶段一~二**：打开标签 ①（四层漏斗耗时与算力预算），把精排候选数 `N` 从 150 拉到 500，感受 80ms SLA 如何在 GPU 推理耗时面前瞬间击穿；
2. **阶段三~四**：打开标签 ②（多目标精排与广告 eCPM 混排），切换“纯点击导向”预设，观察高点击但只有 6 秒完播的标题党视频如何篡位霸榜，再调高打散惩罚系数 `λ` 观察同作者两条视频如何被自动隔开；
3. **阶段五**：打开标签 ③（GAUC/校准/冷启动诊断手册），提前熟悉线上值班最高频的五类 P0 事故与排查清单。

<!-- WIDGET:recsys_rank_lab -->

> **主流开发工具 / IDE**：推荐使用 **GoLand** 或 **VS Code（Go 扩展）**，**勿用系统记事本编写代码**。

#### 4. 停手条件：课程导览与搜广推参数工具

- **学习建议与前置门槛**：只要具备 Python 基础与 PyTorch 张量操作直觉即可无障碍入门。 本课程所有数学公式均采用直观的 Unicode 表达并配套代码逐行映射；遇到工程指标（如 AUC、LogLoss、COPC、NDCG），请务必结合“它在线上会骗你什么”的反例去记，这正是工业界区分新手与资深工程师的分水岭。
### 第 2 课 为什么单个模型搞不定 1 亿物品与 50ms 延迟？工业四层漏斗

**一句话：为什么单个模型搞不定 1 亿物品与 50ms 延迟？工业四层漏斗。**

- 假设你的短视频平台拥有 `1 亿`（100,000,000）条候选视频，用户下拉刷新一次，要求后端在 `50–80ms` 内返回 10 条最契合他此刻心情的视频，峰值并发达到 `10,000 QPS`。
- 如果直接用线上最强的深度精排模型（含用户长序列注意力 DIN 与多任务 MMoE，单条打分约 `0.018 GFLOPs`）把 1 亿条全部打一遍分，算一笔物理账：

- **单请求计算量**：`10^8 × 0.018 GFLOPs = 1,800,000 GFLOPs = 1,800 TFLOPs`；
- **集群实时算力**：乘以 `10,000 QPS` 等于 `1.8 × 10^7 TFLOPs/s`；
- **硬件成本**：即便按单张高端推理卡有效算力 `18 TFLOPS` 折算，也需要整整 **`100 万张 GPU`**，还不算从 KV 数据库拉取 1 亿条视频实时统计特征带来的网络带宽爆炸。

这就是工业界不得不采用**四层漏斗（Cascade Ranking）**的根本原因：

每一层都在**算力开销**与**表达能力**之间做精准阶梯权衡，越往上游越快越粗、越往下游越精越慢。

> 🖼️ **配图占位（P-452）**：`assets/illustrations/recsys-search-ranking-ads-algo-course/01-recsys-four-stage-funnel.webp`（16:9）， 工业推荐漏斗：百万物品池经多路召回、粗排、精排到重排打散全链路图。

下面是亿级内容平台典型的四层漏斗配比与特征约束表：

| 漏斗层级 | 输入 → 输出规模 | 延迟预算 | 允许特征复杂度；典型算法范式；核心评估指标 |
| :--- | :--- | :--- | :--- |
| **召回（Recall）** | 1 亿 → 3,000 | 10–15 ms | 仅支持解耦向量与倒排索引；多路召回、ItemCF/Swing、双塔+HNSW；Recall@K、覆盖率 |
| **粗排（Pre-Rank）** | 3,000 → 500 | 5–8 ms | 轻量静态交叉或精排蒸馏内积；轻量双塔/COLD、精排知识蒸馏；粗精排一致性（NDCG/Hit） |
| **精排（Rank）** | 500 → 100 | 20–30 ms | 全量交叉、长行为序列、多目标；DeepFM、DCN-v2、DIN/SIM、MMoE/PLE；GAUC、LogLoss、PCOC |
| **重排（Rerank）** | 100 → 10~20 | 5–10 ms | 列表上下文（Listwise）、业务规则；PRM/SetRank、MMR/DPP、广告混排；留存、时长、多样性 ILD |

- **漏斗的致命副作用，“漏斗损耗（Funnel Loss）”**：如果高相关性候选在召回层被丢弃（没有进入那 3,000 条），那么哪怕精排模型参数量达到千亿也永远看不到它。
- 因此，成熟的算法团队绝不只盯着精排 GAUC 的千分之二提升，还会定期做**全链路穿透诊断**：从随机采样库中直接绕过召回送入精排打分，计算“高精排分物品被召回/粗排误杀的比例（Miss Rate）”，以此判断瓶颈到底卡在哪一层。

<hr class="ztjh-merge-sep" />

**衔接：推荐、搜索与计算广告的三维解剖：意图、供给与商业目标**

初学者常问：“搜广推的面试题为什么几乎一模一样？

初学者常问：“搜广推的面试题为什么几乎一模一样？ ”答案是三者的底层工程骨架（召回→粗排→精排→重排）和核心神经网络模块（Embedding + 交叉 + 注意力 + 多任务）高度通用。 但在**业务第一性原理、优化目标与硬约束**上，三者存在本质差异，如果生搬硬套必然出错。

但在**业务第一性原理、优化目标与硬约束**上，三者存在本质差异，如果生搬硬套必然出错。

| 对比维度 | 信息流推荐（RecSys） | 搜索引擎（Search） | 计算广告（Computational Ads） |
| :--- | :--- | :--- | :--- |
| **用户意图信号** | **弱显式**：无 Query，靠历史行为推断 | **强显式**：用户主动输入 Query 词 | **被动触达或半意图**：借用搜/推流量 |
| **核心匹配问题** | 猜你此刻想看什么（Interest） | 返回你明确在找什么（Relevance） | 在合适时机推给易转化人群（ROI） |
| **首要质量门槛** | 新鲜度、多样性、沉浸时长 | **文本/语义相关性**（错题一票否决） | **绝对概率校准**（pCTR/pCVR 准确） |
| **商业/生态目标** | DAU、次留、人均停留时长 | 搜索成功率、首屏点击、长尾满足 | 平台收入（RPM）、广告主 ROI、低打扰 |
| **典型独有模块** | 兴趣探索、冷启动保量、打散 | Query 改写、QP 意图识别、BM25 | 竞价（GSP/VCG）、预算平滑（Pacing） |
| **典型失效案例** | 信息茧房、标题党刷屏 | 搜“苹果手机”出“苹果醋” | pCTR 虚高导致 oCPA 大额赔付 |

用一条公式就能看清三者的排序目标差异：
- **推荐系统**：`Score = ∑ w_k × f(p_k)`（如 pCTR、pFinish、E[WatchTime]、pLike 的多目标融合），追求用户长期留存与生态健康；
- **搜索排序**：`Score = Relevance(Query, Doc) × UserPreference(User, Doc)`，注意**相关性是硬门槛**（很多电商主搜会先用相关性档位 `L1/L2/L3` 做分层截断，绝对不允许高点击率的不相关商品压过精准商品）；
- **计算广告**：`eCPM = pCTR × pCVR × TargetCPA × 1000 × PacingFactor`，注意这里的概率必须是**真实物理概率**（calibrated probability），而不是只看相对顺序的任意打分，只要高估 20%，广告主就会多花 20% 冤枉钱并迅速停止投放。

理解了这三张底牌，你在面对业务方需求时就能一眼判断该动哪个旋钮：

搜索没结果优先查 Query 改写与召回，广告赔付优先查校准与延迟归因，推荐时长跌优先查多目标融分权重与负反馈衰减。

### 第 3 课 推荐系统的特征工程：五类特征、稀疏 ID 与哈希技巧
#### 1. 推荐系统的特征工程：概念来路与适用边界

**一句话：推荐系统的特征工程：五类特征、稀疏 ID 与哈希技巧。**

在搜广推界流传着一句至理名言：“数据和特征决定了机器学习的上限，而模型和算法只是逼近这个上限。

在搜广推界流传着一句至理名言：**“数据和特征决定了机器学习的上限，而模型和算法只是逼近这个上限。 ”** 与 CV/NLP 面对稠密像素或连续 token 不同，搜广推的特征输入是高度异构的“超高维高度稀疏表格 + 变长行为序列”。

工业界标准特征体系按归属分为五大类：

1. **用户侧特征（User Features）**：静态属性（注册天数、城市等级、设备 OS，严禁用于杀熟）、动态统计（近 1h/1d/7d 点击数、平均观看时长、活跃时段）、长期偏好分布（最常看 Top-5 一级类目及其权重）。
2. **物品侧特征（Item Features）**：基础属性（作者 ID、类目、标签、视频时长、发布时间戳、价格带）、多模态内容向量（CLIP/LLM 提取的标题与封面语义表征）、后验统计（发布后 1h 曝光/点击/完播率，需做平滑防止小样本噪声）。
3. **上下文特征（Context Features）**：请求时刻（小时、星期几、是否节假日）、场景槽位（首页双列/单列/搜索结果页、曝光坑位号）、网络环境（Wi-Fi 还是 5G，直接影响长视频播放意愿）。
4. **交叉特征（Cross Features）**：人工构造的强信号，例如 `用户性别 × 物品类目`、`用户最近搜索词 ∩ 商品标题重合度`、`物品历史 CTR 在该用户城市的分桶表现`。
5. **用户行为序列特征（Sequence Features）**：用户最近点击/点赞/完播/购买的 N 个物品 ID、类目 ID 及对应行为发生距今的时间差 `Δt`（这是 DIN/DIEN/SIM 等现代精排模型的灵魂）。

- **稀疏高基数 ID 与 Hash Trick（特征哈希）**：电商平台往往有 `10 亿` 用户 ID 和 `1 亿` 商品 ID，若使用传统连续词表（Vocab）做映射，不仅维护成本极高，线上随时涌入的新 ID 还会触发 OOV（词表外）。
#### 2. 推荐系统、搜索排序与计算广告算法实战：召回、粗排、精排、重排与多任务学习｜推荐系统的特征工程：核查与边界

- 工程上通常采用 **Hash Trick** 将任意字符串特征映射到固定大小 `B`（如 `10^7`）的 Embedding 槽位中，并对连续数值特征做**分桶离散化（Bucketization）**（如按等频分位点或对数刻度 `floor(log(1 + x))` 切桶），让神经网络能优雅地学习非线性响应曲线。

```python
import hashlib
import math
import torch
import torch.nn as nn

def hash_feature(feat_name: str, feat_val: str, num_buckets: int = 100000) -> int:
    """将任意稀疏类别特征稳定映射为 [0, num_buckets) 的整数索引（训推一致）"""
    raw = f"{feat_name}={feat_val}".encode("utf-8")
    digest = hashlib.md5(raw).hexdigest()
    return int(digest[:12], 16) % num_buckets

def log_bucket(value: float, max_bucket: int = 31) -> int:
    """对长尾连续数值（如曝光量、价格、时长）执行对数分桶离散化"""
    if value <= 0:
        return 0
    return min(max_bucket, int(math.floor(math.log2(1.0 + value))))

class SparseEmbeddingLayer(nn.Module):
    def __init__(self, num_buckets: int, embed_dim: int):
        super().__init__()
        self.emb = nn.Embedding(num_buckets, embed_dim)
        nn.init.normal_(self.emb.weight, mean=0.0, std=0.01)

    def forward(self, bucket_ids: torch.Tensor) -> torch.Tensor:
        return self.emb(bucket_ids)

# 演示：同一特征名即使出现相同字符串值 "100"，因带前缀不会发生跨特征碰撞
print("user_city bucket:", hash_feature("user_city", "100"))
print("item_cat  bucket:", hash_feature("item_cat", "100"))
print("watch_cnt bucket:", log_bucket(125.0))

```

> **工程提示**：不要用 Python 内置 `hash()` 做线上线下特征哈希！因为 Python 3 默认开启 `PYTHONHASHSEED` 随机化，每次重启进程同一字符串的哈希值都会变，直接导致灾难性的训推不一致。务必使用带固定盐值的确定性哈希（如 `MurmurHash3`、`FarmHash` 或 `MD5` 截断）。
### 第 4 课 离线指标为什么会撒谎？AUC、GAUC、LogLoss、NDCG 与线上北极星
#### 1. 离线指标为什么会撒谎？AUC：形成机制与判断依据

**一句话：离线指标为什么会撒谎？AUC、GAUC、LogLoss、NDCG 与线上北极星。**

新手最困惑的一件事莫过于：**“我的新模型离线 AUC 涨了 +0.5%，老板兴高采烈推上线，结果线上 CTR 跌了 1.8%！ ”** 这不是玄学，而是全局 AUC 的数学定义本身存在盲区。

” 这不是玄学，而是全局 AUC 的数学定义本身存在盲区。

- 设正样本集合 `P`、负样本集合 `N`，全局 AUC 衡量的是“随机抽一个正样本和一个负样本，模型给正样本打分高于负样本的概率”。 在推荐系统里，不同用户的点击率天生悬殊：重度老用户随手点（基线 CTR = 40%），新用户只看不点（基线 CTR = 2%）。
- 哪怕模型根本不懂个性化排序，只要学会“老用户打高分、新用户打低分”，全局 AUC 就能刷得很高！

但在真正线上刷新时，我们只关心同一个用户内部的候选物品谁排前面，从不需要拿张三的物品和李四的物品比高低。

**GAUC（Group AUC）** 正是为修复这一缺陷而生，它先分别计算每个用户 `u` 内部的正负样本 AUC，再按曝光量或点击量做加权平均：

`GAUC = ∑_u (w_u × AUC_u) ÷ ∑_u w_u`（其中仅保留既有正样本又有负样本的活跃用户，权重 `w_u` 常取用户曝光数 `impressions_u`）

下面用一段纯 Python 代码直观演示“模型只会区分用户活跃度，不会排物品”时，AUC 如何严重虚高而 GAUC 立刻揭穿真相：

```python
def calc_auc(labels, scores):
    pos = [s for y, s in zip(labels, scores) if y == 1]
    neg = [s for y, s in zip(labels, scores) if y == 0]
    if not pos or not neg:
        return None
    wins = 0.0
    for p in pos:
        for n in neg:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return wins / (len(pos) * len(neg))

# 用户 A（高活，正例多）：模型盲目全给高分 [0.90, 0.85]，其实把负例排在了正例前面
y_a, s_a = [0, 1], [0.90, 0.85]
# 用户 B（低活，负例多）：模型盲目全给低分 [0.20, 0.15]，同样排反了！
y_b, s_b = [1, 0], [0.15, 0.20]

global_auc = calc_auc(y_a + y_b, s_a + s_b)
auc_a, auc_b = calc_auc(y_a, s_a), calc_auc(y_b, s_b)
gauc = (len(y_a) * auc_a + len(y_b) * auc_b) / (len(y_a) + len(y_b))
print(f"全局 AUC = {global_auc:.3f} (虚高骗人！) | GAUC = {gauc:.3f} (真实全是排反！)")

```

运行这段代码，你会看到令人警醒的结果：

**两个用户内部的排序全部错误（GAUC = 0.000），但全局 AUC 却高达 0.500**； 如果用户数更多、正负比差异更大，全局 AUC 甚至能轻松飙到 0.75 以上。

如果用户数更多、正负比差异更大，全局 AUC 甚至能轻松飙到 0.75 以上。

完整的工业评估指标矩阵如下：
- **召回层**：`Recall@K`（命中的真实点击物品占比）、`HitRate@K`（至少命中 1 条的请求占比）、类目覆盖率（Coverage）；
- **排序层**：`GAUC`（单用户排序能力）、`NDCG@K`（带位置折损的排序质量，`DCG = ∑ (2^rel_i - 1) ÷ log2(i + 1)`）、`LogLoss`（交叉熵，衡量概率准不准）、`PCOC = 预估均值 ÷ 实际均值`（校准度，越接近 1.0 越好）；
#### 2. 推荐系统、搜索排序与计算广告算法实战：召回、粗排、精排、重排与多任务学习｜离线指标为什么会撒谎？AUC、GAUC、LogLoss、NDCG 与线上北极星：核查与边界

- **线上北极星**：DAU、次日/7 日留存率、人均有效消费时长、商业收入 RPM（每千次展示收入）、用户负反馈率（“不感兴趣”/举报/滑走率）。
### 第 5 课 样本构建与数据泄漏防线：穿越、曝光日志、延迟归因与标题党陷阱

在工业推荐项目中，超过 60% 的“离线指标高、线上效果差”事故，根源都不在模型结构，而在**训练样本脏了或漏了**。本课列出必须写进 CI 检查的四条铁律：

本课列出必须写进 CI 检查的四条铁律：

1. **Point-in-Time Join（防时间穿越）**：如果一条曝光日志发生在 `2026-05-01 14:23:05`，你绝不能用离线 Hive 里 `2026-05-01` 全天汇总完的“当日物品点击率”去拼它的特征，因为那个数字里已经包含了这条样本未来的点击结果！正确做法是：所有统计特征必须严格满足 `特征统计截止时间 ≤ 曝光发生时间`（推荐直接用线上推理时刻的 Redis 快照落盘，即 **Log-and-Wait** 架构）。
2. **真曝光日志 vs 伪曝光（Viewability）**：服务端返回了 10 条物品给 App，但用户看了第 1 条就退出，第 4~10 条根本没滑到屏幕上。如果把没滑到的 7 条也标为负样本（label=0），模型会误以为“用户讨厌这些好内容”。必须依赖前端埋点回传**真实可视曝光**（如卡片露出面积 ≥ 50% 且停留 ≥ 300ms）作为负样本来源。
3. **延迟归因（Delayed Feedback）**：点击在几秒内发生，但电商下单、课程购买或游戏付费可能发生在点击后的数小时甚至 7 天内。如果 T+1 就仓促把“点击后 2 小时没付款”的样本标为 CVR=0，就会产生大量**假负样本（False Negative）**。工程解法包括：设定归因等待窗口（如 24h~7d）、或采用 **DFM（Delayed Feedback Model）** 引入生存分析权重、或用“先写负例→后期转化到达再补一条正例”的 **Fake Negative Weighted (FNW)** 流式纠偏机制。
4. **标题党陷阱（Clickbait Bias）**：单纯以“点击=1、未点击=0”构建单目标样本，系统会迅速被震惊体、夸张封面占据，虽然短期 CTR 节节攀升，但用户点进去 2 秒就退出来，次留崩盘。现代推荐系统必须引入**有效点击 / 有效消费**定义（例如 `点击 且 观看时长 ≥ 5s`，或直接拆分多任务同时预测点击、完播与负反馈）。

---

### 第 6 课 经典协同过滤复盘：ItemCF、Swing 为何抑制热门噪音及 BPR 矩阵分解
#### 1. 经典协同过滤复盘：核心结构与关键关系

**一句话：ItemCF、Swing 为何抑制热门噪音及 BPR 矩阵分解。**

深度学习火了十年，但大厂线上多路召回里 **ItemCF 和 Swing 至今依然贡献着 20%–40% 的核心成交与点击**。 因为

它们直接捕获了极其精准的群体共现关系，可解释性强、更新快、无需 GPU 推理。

因为它们直接捕获了极其精准的群体共现关系，可解释性强、更新快、无需 GPU 推理。

- **ItemCF 的致命软肋，哈利·波特问题（Harry Potter Problem）**：传统 ItemCF 相似度公式为：`sim(i, j) = |U(i) ∩ U(j)| ÷ sqrt(|U(i)| × |U(j)|)`当某个用户是羊毛党、代购或重度水军（点了 500 个风马牛不相及的商品），或者某个商品是全站人手一单的纸巾/热门剧时，它们会在共现矩阵里把毫不相关的商品硬拉成“相似邻居”。

- **阿里 Swing 算法的精妙解法**：Swing 不仅看“有多少共同用户同时点过物品 `i` 和 `j`”，更进一步看**“这些共同用户本身有多小众”**，如果两个用户 `u` 和 `v` 除了同时买过 `i` 和 `j` 之外，**共同买过的其他商品很少**（`I_u ∩ I_v` 很小），说明他俩不是随大流的凑热闹群体，而是拥有高度重合小众品味的“铁杆同类”，此时他俩构成的“秋千（Swing）结构”置信度极高：

`Swing(i, j) = ∑_{u

∈ U(i)∩U(j)} ∑_{v ∈

U(i)∩U(j), v≠u} [ 1 ÷ (α + |I(u) ∩ I(v)|) ]`（其中平滑项

`α`

通常取

`1.0`）

```python
from collections import defaultdict
import math

def compute_swing_sim(user_items: dict, alpha: float = 1.0, top_k: int = 10) -> dict:
    """简洁工业版 Swing 物品相似度计算（生产需按活跃度截断超长用户序列）"""
    item_users = defaultdict(set)
    for u, items in user_items.items():
        # 工程防爆：跳过异常高频用户（代购/爬虫），避免 O(N^2) 爆炸
        if len(items) > 200:
            continue
        for it in items:
            item_users[it].add(u)

    # 预计算每对共同用户的交集大小
    user_overlap = {}
    items = list(item_users.keys())
    swing_scores = defaultdict(lambda: defaultdict(float))

    for idx_i in range(len(items)):
        i = items[idx_i]
        ui = list(item_users[i])
        for idx_j in range(idx_i + 1, len(items)):
            j = items[idx_j]
            common_users = [u for u in ui if u in item_users[j]]
            if len(common_users) < 2:
                continue
            score = 0.0
            for a in range(len(common_users)):
                u = common_users[a]
                for b in range(a + 1, len(common_users)):
                    v = common_users[b]
                    key = (u, v) if u < v else (v, u)
                    if key not in user_overlap:
                        user_overlap[key] = len(user_items[u] & user_items[v])
                    score += 1.0 / (alpha + user_overlap[key])
            swing_scores[i][j] = score
            swing_scores[j][i] = score

    return {
        it: sorted(nbrs.items(), key=lambda x: -x[1])[:top_k]
        for it, nbrs in swing_scores.items()
    }

```

- **矩阵分解（MF）与 Pairwise BPR 损失**：协同过滤只能匹配有历史共现的物品，为了学到隐含语义向量，矩阵分解将用户 `u` 和物品 `i` 映射到同一 `d` 维隐空间。
#### 2. 推荐系统、搜索排序与计算广告算法实战：召回、粗排、精排、重排与多任务学习｜经典协同过滤复盘：核查与边界

- 由于推荐系统多为隐式反馈（没点不代表讨厌，只是没看到），**BPR（Bayesian Personalized Ranking）** 放弃点对点拟合 0/1，转而优化**成对偏序关系**，让用户点击过的正样本 `i` 得分高于随机采样的未点击负样本 `j`：`Loss_BPR = - mean( log( σ( score(u, i) - score(u, j) ) ) )`这正是从经典推荐迈向现代向量召回的理论桥梁。
### 第 7 课 双塔召回架构（DSSM）：向量解耦、HNSW 检索与交叉盲区
#### 1. DSSM：概念来路与适用边界

**一句话：双塔召回架构（DSSM）：向量解耦、HNSW 检索与交叉盲区。**

经典协同过滤面对没有共同点击记录的冷门好物束手无策，于是工业界全面普及了**双塔模型（Two-Tower / DSSM）**。它的核心思想极其优雅：

**严格隔离用户侧与物品侧的特征输入，分别经过独立的 DNN 编码器输出 L2 归一化向量 `e_u` 与 `e_i`，最后只在塔顶做一次极轻量的点积（内积/余弦相似度）**。

经典协同过滤面对没有共同点击记录的冷门好物束手无策，于是工业界全面普及了**双塔模型（Two-Tower / DSSM）**。它的核心思想极其优雅：

**严格隔离用户侧与物品侧的特征输入，分别经过独立的 DNN 编码器输出 L2 归一化向量 `e_u` 与 `e_i`，最后只在塔顶做一次极轻量的点积（内积/余弦相似度）**。

```text
  [用户 ID/画像/历史序列]              [物品 ID/类目/内容语义]
            ↓                                    ↓
     User Tower (MLP)                     Item Tower (MLP)
            ↓                                    ↓
      L2 Normalize (e_u)                  L2 Normalize (e_i)
            └────────── 仅在塔顶做点积 ⟨e_u, e_i⟩ ──────────┘

```

为什么双塔可在 `10ms` 内检索 `1 亿` 物品？因为**物理时空完全解耦**：
1. **离线阶段**：把 1 亿条物品全部过一遍 Item Tower，算出 1 亿个 `128 维` 向量，灌入近似最近邻检索库（**ANN**，如 **FAISS IVF-PQ** 或 **HNSW** 图索引）；
2. **在线阶段**：用户刷新时，只需算 **1 次** User Tower 得到实时用户向量 `e_u`，向 ANN 集群发起一次 `Top-K` 检索即可在 5–10ms 内取回最相似的 500–1000 条物品。

> 🖼️ **配图占位（P-453）**：`assets/illustrations/recsys-search-ranking-ads-algo-course/02-two-tower-din-mmoe-arch.webp`（16:9）， 双塔召回、用户行为序列注意力（DIN）与多目标专家门控（MMoE/PLE）架构图。

**双塔的先天缺陷（表达瓶颈）**：正因为塔顶之前禁止用户侧和物品侧交互，双塔**无法捕获细粒度交叉特征**（比如“用户此刻点击了手机壳→对当前候选的钢化膜做动态注意力匹配”），也难以把“用户年龄 × 物品价格带”直接丢进去联合编码。因此，双塔擅长召回语义相似的候选，绝不能替代精排！

因此，双塔擅长召回语义相似的候选，绝不能替代精排！

```python
import torch
import torch.nn as nn
import torch.nn.functional as F

class TwoTowerModel(nn.Module):
    def __init__(self, user_dim: int, item_dim: int, hidden_dim: int = 256, out_dim: int = 128, temperature: float = 0.05):
        super().__init__()
        self.temperature = temperature
        self.user_tower = nn.Sequential(
            nn.Linear(user_dim, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, out_dim),
        )
        self.item_tower = nn.Sequential(
            nn.Linear(item_dim, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, out_dim),
        )

    def encode_user(self, user_feat: torch.Tensor) -> torch.Tensor:
        return F.normalize(self.user_tower(user_feat), p=2, dim=-1)

    def encode_item(self, item_feat: torch.Tensor) -> torch.Tensor:
        return F.normalize(self.item_tower(item_feat), p=2, dim=-1)

    def forward(self, user_feat: torch.Tensor, item_feat: torch.Tensor, item_log_q: torch.Tensor = None):
        # In-batch negatives: 一个 batch 内 B 个样本互相构成 B×B 相似度矩阵
        u_emb = self.encode_user(user_feat)        # [B, D]
        i_emb = self.encode_item(item_feat)        # [B, D]
        logits = torch.matmul(u_emb, i_emb.T) / self.temperature  # [B, B]
        if item_log_q is not None:
            # LogQ 流行度纠偏：减去物品在 batch 中被采到的对数概率
            logits = logits - item_log_q.unsqueeze(0)
        labels = torch.arange(logits.size(0), device=logits.device)
        loss = F.cross_entropy(logits, labels)
        return loss, logits

```

**ANN 选型小贴士**：
- `HNSW`（分层可导航小世界图）：召回精度极高（Recall@100 可达 98%+）、延迟低至 3ms，但内存占用较大（1 亿 128 维 FP32 约需 50–80GB，开启 SQ8 量化可省一半以上）；
#### 2. 推荐系统、搜索排序与计算广告算法实战：召回、粗排、精排、重排与多任务学习｜双塔召回架构：核查与边界

- `IVF-PQ`（倒排乘积量化）：内存极省，适合十亿级超大规模，但极端长尾召回精度略低于 HNSW，且需定期重训练聚类中心。
### 第 8 课 召回负采样与选择偏差纠偏：In-Batch、LogQ 与困难负样本

- 在面试中被问得最多、也是双塔召回能否上线涨点的核心分水岭，就是**负采样（Negative Sampling）**。
- 很多新人直接拿“精排的曝光未点击”去训双塔召回，上线直接暴跌，这叫**样本选择偏差（Sample Selection Bias）**：精排曝光过的物品本来就和用户很相关，只学区分“用户点过的 A”和“差一点就点到的 B”，模型根本没学会把全库 1 亿条不相关的 C/D/E 挡在门外！

工业界主流的三种负采样策略及其纠偏机制：

1. **Batch 内负采样（In-Batch Negatives）**：一个 batch 有 `B=1024` 条正样本对 `(u_1, i_1), ..., (u_B, i_B)`，直接把同一个 batch 里其他 `B-1` 个用户的正样本物品当作当前用户的负样本。优点是 GPU 矩阵乘一次完成、零额外 I/O；**致命缺陷是热门偏置**，热门爆款在正样本中出现频率极高，因而被当成负样本打压的次数也呈指数级飙升，最终把好内容打死。
2. **LogQ 流行度纠偏（Google 经典方案）**：既然热门物品被采样为负样本的概率 `Q(j)` 偏高，我们就在 Softmax 的 `logits` 里显式减去它的对数概率：
   `logit_corr(u, j) = ⟨e_u, e_j⟩ ÷ τ - log(Q(j))`
**注意**：**训练时减去 `log(Q(j))`，线上 ANN 检索时不需要也不应该加回**，因为数学上它相当于在还原无偏的均匀分布交叉熵梯度。`Q(j)` 可用 Count-Min Sketch 或滑动窗口指

数衰减实时估算。

`Q(j)` 可用 Count-Min Sketch 或滑动窗口指数衰减实时估算。
3. **困难负样本挖掘（Hard Negative Mining）**：只用随机负样本（如给数码男负采样一条母婴广告），模型很快就把 loss 降到 0，学不到细粒度边界。正确配比是 **“全局随机负样本（保底打通 1 亿全库）+ 少量中等难度负样本（同大类未点击/粗排高分未进精排）+ 过滤假负样本”**。尤其要警惕**假负样本（False Negatives）**：同 batch 内如果别的用户的正样本 `j` 恰好和当前用户点击过的 `i` 是同一款商品（或极高相似），必须用 mask 屏蔽掉它的负样本梯度，否则模型左右互搏。
### 第 9 课 多兴趣与序列召回：MIND 动态路由、ComiRec 与 SASRec
#### 1. 多兴趣与序列召回：概念来路与适用边界

**一句话：多兴趣与序列召回：MIND 动态路由、ComiRec 与 SASRec。**

单个 128 维用户向量就像把一个人硬塞进一个标签里：

如果张三上午爱看“硬核汽车评测”，晚上爱看“减脂餐做法”，把这两个兴趣平均成一个向量，结果落在中间可能给他召回一堆“在车里做减脂餐”的莫名其妙视频。

**多兴趣召回（MIND / ComiRec）** 让 User Tower 输出 `K` 个（通常

`K = 4~8`）独立的兴趣向量 `e_u^(1), ..., e_u^(K)`，分别代表用户的不同兴趣簇：
- **MIND（阿里）**：借用胶囊网络（Capsule Network）的动态路由机制，把用户历史行为序列自动软聚类为 `K` 个兴趣胶囊；
- **ComiRec（阿里升级）**：提供更轻量可控的多头自注意力（SA）版，计算效率更高且支持在多兴趣召回后融合**可控多样性因子**。训练时，只选取与当前目标正样本物品最接近的那一个兴趣向量来计算 InfoNCE 损失（`argmax_k ⟨e_u^(k), e_i⟩`），让各个兴趣头自然分工、各司其职。

- **序列召回（SASRec / Bert4Rec）**：当用户处于强烈连贯的探索会话中（例如刚看完《三体》第 1 集、紧接着看原著解析），行为的**先后顺序**至关重要。
- **SASRec** 将因果自注意力 Transformer（Causal Self-Attention，类似 Decoder-only GPT 结构）直接作用于用户历史物品 ID 序列，预测下一个即将交互的物品向量；**Bert4Rec** 则采用双向完形填空（Cloze Mask）捕获前后文依赖。
- 工程上，由于线上每次刷新只需对最新窗口（如最近 50 次行为）做一次前向，配合 KV 缓存或轻量 2 层 Transformer，延迟可稳定控制在 3–5ms。

```python
import torch
import torch.nn as nn
import torch.nn.functional as F

class MultiInterestComiRec(nn.Module):
    """ComiRec-SA 多兴趣提取模块：输出 K 个 L2 归一化的用户兴趣向量"""
    def __init__(self, embed_dim: int, num_interests: int = 4, attn_dim: int = 64):
        super().__init__()
        self.num_interests = num_interests
        self.w1 = nn.Linear(embed_dim, attn_dim, bias=False)
        self.w2 = nn.Linear(attn_dim, num_interests, bias=False)

    def forward(self, seq_emb: torch.Tensor, seq_mask: torch.Tensor) -> torch.Tensor:
        # seq_emb: [B, T, D] | seq_mask: [B, T] (1=有效, 0=padding)
        attn = self.w2(torch.tanh(self.w1(seq_emb)))          # [B, T, K]
        attn = attn.transpose(1, 2)                           # [B, K, T]
        mask = (seq_mask == 0).unsqueeze(1)                   # [B, 1, T]
        attn = attn.masked_fill(mask, -1e9)
        weights = F.softmax(attn, dim=-1)                     # [B, K, T]
        interests = torch.bmm(weights, seq_emb)               # [B, K, D]
        return F.normalize(interests, p=2, dim=-1)

```

- **多兴趣上线检索与融合细节**：假设 User Tower 输出 `K=4` 个兴趣向量，线上向 HNSW 并行发起 4 次 Top-M 检索，得到 `4 × M` 条候选后，按“单兴趣内余弦分 + 兴趣权重先验”执行贪心去重合并。
#### 2. 推荐系统、搜索排序与计算广告算法实战：召回、粗排、精排、重排与多任务学习｜多兴趣与序列召回：核查与边界

- 若直接对 4 个向量取最大分合并，强主兴趣往往会把次兴趣挤出榜外，因此工程上建议为每个兴趣头保留至少 **10%–20% 的保底配额**，让“冷门副爱好”也能持续得到试探与刷新。
### 第 10 课 图神经网络召回直观与多路召回融合与配额分配

当用户和物品之间缺乏文本语义、且交互高度稀疏时，用户-物品二部图（Bipartite Graph）蕴含着强大的**高阶协同信号**：

`用户 A → 买过物品 1 ← 用户 B → 买过物品 2`。传统 ItemCF 只看二跳，而图算法能优雅地捕获 3 跳、4 跳的隐式社区关联。

传统 ItemCF 只看二跳，而图算法能优雅地捕获 3 跳、4 跳的隐式社区关联。

- **Node2Vec（随机游走时代）**：在图上按带偏置（BFS 广度倾向结构相似，DFS 深度倾向社区同质）的参数 `p, q` 模拟大量随机游走序列，把物品当成句子里的词送入 Word2Vec（Skip-Gram）训练出向量。优点是全离线可并行、极易落地，缺点是冷启动节点完全没有边。
- **PinSage（Pinterest 工业范式）**：为解决全图 GCN 邻居爆炸问题，通过**随机游走访问次数（Personalized PageRank）**为每个物品只采样最重要的固定数量邻居，结合图文内容特征做 GraphSAGE 聚合，支持亿级节点动态增量推理。
- **LightGCN（极简去繁主义）**：研究者惊喜地发现，在推荐的纯净 ID 二部图上，传统 GCN 里的**特征线性变换矩阵 `W`** 和 **非线性激活函数 `ReLU`** 非但没用，反而严重伤害了协同过滤性能！LightGCN 直接砍掉这两样东西，只保留最纯净的邻居对称归一化加权平均，并把第 `0, 1, ..., L` 层的 Embedding 逐层求均值作为最终表示：

`e_u^(k+1) = ∑_{i ∈

N(u)} (1 ÷ sqrt(|N(u)| × |N(i)|)) × e_i^(k)`

`e_u_final = (1 ÷ (L + 1)) × ∑_{k=0}^L e_u^(k)`

> **实战忠告**：线上图召回绝不要直接在线跑实时图推理！标准做法是离线用 Spark/DGL 每天产出图 Embedding 灌入 HNSW 检索库，并配合**实时 I2I 触发（Swing）**补齐分钟级新行为。

| 图召回算法 | 邻居采样方式 | 是否支持冷启动节点 | 训练算力与内存成本；线上落地推荐度 |
| :--- | :--- | :--- | :--- |
| **Node2Vec** | 带偏置随机游走序列 | 否（无边节点无法游走） | 低（可分布式 CPU 跑通）；中（适合静态辅助通道） |
| **PinSage** | PPR 重要性加权采样 | 是（融合图文内容特征） | 中高（需 GPU 小图采样）；高（电商/内容大厂主流） |
| **LightGCN** | 全二部图对称归一化 | 否（纯 ID 协同过滤） | 中（去线性层后收敛极快）；高（与双塔互补强） |

#### 1. 图神经网络召回直观：核心要点与使用条件

- 构图之前务必清洗三类毒边，① 异常刷单/爬虫账号（度远高于 P99.9，会把全库粘成一团）；② 全站刚需标品节点（如运费险、测试链接、1 分钱体验卡）；③ 弱信号噪声边（只用有效点击/加购/完播 ≥ 10s 建边，而非误触即建边）。
- 此外，图训练必须严格按时间切分（如用 `T-30~T-1` 构图、预测 `T` 日交互），绝不能把测试日的新边混入邻接矩阵造成图泄漏。

<hr class="ztjh-merge-sep" />

**衔接：多路召回融合与配额分配：U2I、I2I、热门、新品与关注流**

真实大厂的召回层从来不是单一双塔一统天下，而是**10–30 条异构召回通道并发拉取、去重合并**。

因为每条通道的“特长”和“盲区”互补：

| 召回通道 | 类型 | 核心擅长场景 | 典型配额占比 |
| :--- | :--- | :--- | :--- |
| **双塔/多兴趣向量（U2I）** | 模型召回 | 泛化兴趣匹配、语义联想 | 25%–35% |
| Swing / ItemCF（I2I） | 触发召回 | 基于最近 10 个点击的强相关连刷 | 20%–30% |
| **序列/图向量召回** | 模型召回 | 会话连贯性、高阶社区挖掘 | 10%–15% |
| **关注作者/订阅流** | 社交召回 | 铁粉留存、强确定性消费 | 5%–10% |
| **同城/LBS 地理召回** | 规则召回 | 本地生活、新闻、同城活动 | 5%–10% |
| **分人群热门/飙升榜** | 统计召回 | 新用户兜底、突发社会热点 | 5%–10% |
| **新物品冷启专用池** | 生态召回 | 打破马太效应、保障创作者供给 | 8%–15% |

**多路归并的三大工程难题**：
1. **分值量纲不统一**：Swing 分可能是 `0.02~18.5`，双塔余弦在 `-1~1`，热门榜是排名名次，**绝不能直接相加比大小**！通常采用**分通道独立截断配额（Quota Allocation）**，或做先验转化率映射后再合并。
2. **动态配额（Dynamic Quota）**：给高活跃老用户少分点热门榜、多分点个性化 U2I/I2I；给刚注册 5 分钟的新用户大幅提高热门/地域/优质冷启配额。
3. **全局去重与布隆过滤器**：多路并行拉回 5,000 条后，必须通过**已曝光过滤服务**（常用 Redis Bitmap、RoaringBitmap 或 Bloom Filter）剔除用户近 7~30 天已经看过的物品，避免“刚刷完又推一遍”的低级事故。

**召回通道健康度监控与剪枝（Pruning）**：不是召回通道越多越好！

很多老系统运行两年后堆了 40 多路召回，其中一半只贡献了 0.3% 的最终曝光却平白吃掉 15ms 并发等待时间。

成熟团队每周会拉一份**召回归因看板**，盯紧三个指标：
- **独享贡献率（Exclusive Hit Rate）**：某条通道召回且**其他所有通道都没召回**、最终被用户真实点击的物品占比；如果连续 30 天独享率 < 0.5%，果断下线瘦身；
- **精排通过率**：该通道送入精排的物品中，最终挤进 Top-10 展示的比例（衡量通道精确度）；
- **超时降级策略**：多路并发使用 `CompletableFuture / Coroutine` 设定硬超时（如 `12ms`），哪一路抖动超时立刻截断丢弃，绝不拖死整个主请求。

### 第 11 课 粗排架构（Pre-Ranking）：COLD、精排知识蒸馏与轻量交叉

- 早年推荐系统只有“召回→精排→重排”三层，但随着精排模型参数膨胀（加入超长行为序列与多层交叉），精排能扛住的候选上限从 2,000 条一路被压缩到 150~300 条。 如果召回拉回 4,000 条直接截断，大量优质内容会白白流失。 **粗排（Pre-Ranking）** 正是架在“超轻解耦召回”和“重型精排”之间的弹性桥梁。

工业界粗排演进经历三代：
1. **第一代（轻量双塔）**：沿用双塔但输入更丰富、维度更大，缺点依然是缺乏特征交叉，粗排和精排的排序结果常常打架（**粗精排不一致**）。
2. **第二代（COLD，阿里）**：将双塔的离线向量化理念打破，利用 GPU/SIMD 算力红利，直接把用户侧和物品侧少量**核心交叉特征**送入一个极轻量的 SE-Net（挤压激励网络）做特征筛选与剪枝，做到在线 5ms 给 3,000 条候选打分。
3. **第三代（精排知识蒸馏 + Listwise 对齐）**：精排模型是粗排最好的“老师”。与其让粗排自己对着稀疏的 0/1 点击标签硬学，不如让离线精排给同一请求下的数百条候选打上软分数 `s_rank`，再用 **KL 散度或 Pairwise Margin Loss** 训练粗排去逼近精排的 Top-K 排序！同时引入**未曝光候选样本（随机抽样或召回落选池）**缓解选择偏差。

```python
import torch
import torch.nn.functional as F

def prerank_distill_loss(
    student_logits: torch.Tensor,
    teacher_logits: torch.Tensor,
    click_labels: torch.Tensor,
    alpha: float = 0.7,
    temp: float = 2.0,
) -> torch.Tensor:
    """
    粗排知识蒸馏损失：同时对齐精排老师的概率分布与真实点击标签
    student_logits / teacher_logits: [B, M] 每个请求下的 M 个候选打分
    """
    # 1. 硬标签 BCE 损失（保持绝对点击辨别力）
    loss_hard = F.binary_cross_entropy_with_logits(student_logits, click_labels.float())
    # 2. 软标签 Listwise KL 散度（对齐精排 Top-M 相对顺序）
    t_prob = F.softmax(teacher_logits.detach() / temp, dim=-1)
    s_log_prob = F.log_softmax(student_logits / temp, dim=-1)
    loss_kd = F.kl_div(s_log_prob, t_prob, reduction="batchmean") * (temp ** 2)
    return alpha * loss_kd + (1.0 - alpha) * loss_hard

```

**粗排评估金指标**：除了常规 GAUC，粗排团队每天盯得最紧的是 **Recall@TopN_vs_Rank（精排前 50 名里有百分之多少被粗排成功放行了）**。只要粗排把精排最喜欢的 Top-50 留住 92% 以上，整个漏斗就已经非常接近“用精排全扫 3, 000 条”的效果。

**粗排评估金指标**：除了常规 GAUC，粗排团队每天盯得最紧的是 **Recall@TopN_vs_Rank（精排前 50 名里有百分之多少被粗排成功放行了）**。只要粗排把精排最喜欢的 Top-50 留住 92% 以上，整个漏斗就已经非常接近“用精排全扫 3, 000 条”的效果。

---

## 第二部分：CTR/CVR 精排演化、长序列注意力与多任务纠偏

### 第 12 课 CTR 精排模型演化全景：从 LR、GBDT+LR、FM 到 DeepFM 与 DCN-v2
#### 1. CTR 精排模型演化全景：概念来路与适用边界

**一句话：从 LR、GBDT+LR、FM 到 DeepFM 与 DCN-v2。**

精排模型的发展史，本质上是一部**“如何更自动、更高效地建模高阶特征交叉”**的历史。

理解这条主线，就能把散落各处的几十篇经典论文串成一条线：

1. **LR（逻辑回归）**：超快、可解释、支持亿级稀疏权重在线更新，但完全没有自动交叉能力，全靠算法工程师人肉手搓 `A×B×C` 特征。
2. **GBDT+LR（Facebook 2014）**：用梯度提升树自动找出高阶非线性组合特征（叶子节点索引），再作为 one-hot 输入给 LR 做端到端权重拟合。缺陷是树模型不适合处理超高基数 ID 特征，且两阶段训练非联合优化。
3. **FM（因子分解机）**：为每个特征 `i` 学习一个隐向量 `v_i`，用内积 `⟨v_i, v_j⟩` 估计任意二阶交叉权重。利用巧妙的平方差化简公式，把原本 `O(k × n^2)` 的计算复杂度降至 **`O(k × n)`**：
`∑_{i<j} ⟨v_i, v_j⟩

x_i x_j = 0.5 × ∑_{f

=1}^k [ (∑_i v_{i,f} x_i)^2 - ∑_i (v_{i,f} x_i)^2 ]`
4. **Wide & Deep（Google 2016）**：左路 Wide（LR + 人工交叉）负责**记忆（Memorization）**历史强关联规则，右路 Deep（Embedding + MLP）负责**泛化（Generalization）**未见过的特征组合。
5. **DeepFM（华为 2017）**：用 FM 直接替代 Wide 部分，且 FM 和 Deep **共享同一份 Embedding 矩阵**，既省去人工交叉，又联合优化低阶显式交叉与高阶隐式交叉。
6. **DCN / DCN-v2（Google 2017/2021）**：MLP 学习多项式交叉效率较低。DCN 显式设计 **Cross Network**，每层计算 `x_{l+1} = x_0 ⊙ (W_l x_l + b_l) + x_l`，叠加 `L` 层即可精准产生所有最高 `L+1` 阶的有界交叉项！DCN-v2 将 DCN 中表达能力受限的向量权重升级为低秩分解矩阵 `U_l V_l^T`，成为如今大厂精排的标配底座。

```python
import torch
import torch.nn as nn

class DeepFM(nn.Module):
    """工业简洁版 DeepFM：共享 Embedding 同时输出一阶线性、二阶 FM 交叉与高阶 DNN"""
    def __init__(self, vocab_size: int, num_fields: int, embed_dim: int = 16, hidden_dims=(128, 64)):
        super().__init__()
        self.first_order = nn.Embedding(vocab_size, 1)
        self.embedding = nn.Embedding(vocab_size, embed_dim)
        self.bias = nn.Parameter(torch.zeros(1))

        layers = []
        in_dim = num_fields * embed_dim
        for h in hidden_dims:
            layers += [nn.Linear(in_dim, h), nn.LayerNorm(h), nn.ReLU(), nn.Dropout(0.1)]
            in_dim = h
        layers.append(nn.Linear(in_dim, 1))
        self.dnn = nn.Sequential(*layers)

    def forward(self, field_ids: torch.Tensor) -> torch.Tensor:
        # field_ids: [B, num_fields]
        y_first = self.first_order(field_ids).sum(dim=1) + self.bias  # [B, 1]
        emb = self.embedding(field_ids)                               # [B, F, D]
        # FM 二阶化简 O(F*D)
        sum_sq = emb.sum(dim=1).pow(2)
        sq_sum = emb.pow(2).sum(dim=1)
        y_fm = 0.5 * (sum_sq - sq_sum).sum(dim=1, keepdim=True)       # [B, 1]
        y_deep = self.dnn(emb.flatten(start_dim=1))                   # [B, 1]
        return (y_first + y_fm + y_deep).squeeze(-1)                  # logit [B]

class CrossLayerV2(nn.Module):
    """DCN-v2 低秩交叉层：x_{l+1} = x_0 * (U (V^T x_l) + b) + x_l"""
    def __init__(self, dim: int, low_rank: int = 32):
        super().__init__()
        self.u = nn.Linear(low_rank, dim, bias=True)
        self.v = nn.Linear(dim, low_rank, bias=False)

    def forward(self, x0: torch.Tensor, xl: torch.Tensor) -> torch.Tensor:
        return x0 * self.u(self.v(xl)) + xl

```

#### 2. 推荐系统、搜索排序与计算广告算法实战：召回、粗排、精排、重排与多任务学习｜CTR 精排模型演化全景：核查与边界

### 第 13 课 用户行为序列建模：DIN 目标注意力、DIEN 与 SIM 超长万级序列
#### 1. 用户行为序列建模：概念来路与适用边界

**一句话：用户行为序列建模：DIN 目标注意力、DIEN 与 SIM 超长万级序列。**

在电商和短视频场景，过去很长一段时间里，工程师都是把用户最近点击的 50 个商品 Embedding **直接求平均（Mean Pooling）**。 这会

产生一个荒谬的结果：无论候选物品是“机械键盘”还是“婴儿推车”，喂给精排的用户历史向量都是完全一样的！历史信息被无差别稀释了。

这会产生一个荒谬的结果：无论候选物品是“机械键盘”还是“婴儿推车”，喂给精排的用户历史向量都是完全一样的！

历史信息被无差别稀释了。

- **DIN（Deep Interest Network，阿里 2018）** 提出了一个直击灵魂的改进，**Target Attention（目标激活注意力）**：用当前正在打分的**候选物品 `e_target`** 作为 Query，动态去检索用户历史序列 `{e_1, ..., e_T}`，相关度高的历史行为赋予大权重，无关的历史行为权重归零！
- **注意**：DIN 论文故意**不做 Softmax 归一化**，保留权重之和来同时表达“用户对该垂类兴趣的绝对强度”。

```python
import torch
import torch.nn as nn

class DINAttention(nn.Module):
    """DIN Target Attention：依据候选物品动态激活用户历史行为序列"""
    def __init__(self, embed_dim: int, hidden_dim: int = 64):
        super().__init__()
        # 经典四元拼接：[h, q, h - q, h * q]
        self.mlp = nn.Sequential(
            nn.Linear(embed_dim * 4, hidden_dim),
            nn.PReLU(),
            nn.Linear(hidden_dim, 1),
        )

    def forward(self, target_emb: torch.Tensor, seq_emb: torch.Tensor, seq_mask: torch.Tensor) -> torch.Tensor:
        # target_emb: [B, D] | seq_emb: [B, T, D] | seq_mask: [B, T] (1=有效, 0=padding)
        seq_len = seq_emb.size(1)
        q = target_emb.unsqueeze(1).expand(-1, seq_len, -1)
        din_in = torch.cat([seq_emb, q, seq_emb - q, seq_emb * q], dim=-1)  # [B, T, 4D]
        weights = self.mlp(din_in).squeeze(-1)                               # [B, T]
        # 屏蔽 padding 位置；DIN 原版不做 Softmax 以保留兴趣绝对强度
        weights = weights * seq_mask.float()
        weighted_sum = torch.bmm(weights.unsqueeze(1), seq_emb).squeeze(1)   # [B, D]
        return weighted_sum

```

**演进到 DIEN 与超长终身序列（SIM / TWIN）**：
- **DIEN**：人的兴趣会随时间漂移。DIEN 用 GRU 抽取序列兴趣演化状态，并配合 AUGRU（带注意力更新门的 GRU）与辅助损失让模型预测“下一个点击”。
- **SIM（Search-based User Interest Model，阿里）**：普通 DIN 只能喂进最近 `50~100` 个行为，但一个老用户 3 年内可能点击过 **`10,000+`** 条内容！如果在精排里直接对 10,000 条算注意力，延迟会立刻爆炸。SIM 提出经典的**两阶段子序列检索**：
  1. **GSU（通用搜索单元）**：在线用硬规则（同二级类目）或轻量向量内积，从 10,000 条终身序列中毫秒级筛出与当前候选最相关的 `Top-50` 历史行为；
  2. **ESU（精确搜索单元）**：只在这 50 条浓缩子序列上运行完整 Target Attention。
#### 2. 推荐系统、搜索排序与计算广告算法实战：召回、粗排、精排、重排与多任务学习｜用户行为序列建模：核查与边界

- **TWIN（快手）**：修复了 SIM 中 GSU 与 ESU 特征口径不一致的隐患，在 GSU 阶段直接复用 ESU 同一套注意力权重投影做快速检索，实现亿级日活下的超长序列精准提分。
### 第 14 课 多任务学习（MTL）：负迁移灾难、MMoE 专家门控与 PLE 渐进分层
#### 1. MTL：核心结构与关键关系

**一句话：真实业务从来不是单看点击率。**

真实业务从来不是单看点击率。

真实业务从来不是单看点击率。 短视频要同时预估 **pCTR（点击）、pFinish（完播）、pLike（点赞）、pShare（转发）、pComment（评论）、pDislike（不感兴趣）**； 电商要同时预估点击、加购、收藏与购买。如果为 6 个目标建 6 个独立大模型，训练与推理成本直接翻 6 倍。

电商要同时预估点击、加购、收藏与购买。

如果为 6 个目标建 6 个独立大模型，训练与推理成本直接翻 6 倍。

- 早期常见方案是 **Shared-Bottom（共享底层硬参数）**：共用同一个底层网络，只在塔顶分出 6 个独立小头。
- 但上线后易出现，**负迁移（Negative Transfer） / 跷跷板效应（Seesaw Phenomenon）**：某些目标之间存在天然冲突（例如“标题党点击”与“高完播点赞”反向拉扯），强行共享底层导致 pCTR 涨了、pLike 却暴跌！

- **MMoE（Multi-gate Mixture-of-Experts，Google 2018）**：把单一共享底层拆分成 `E` 个并行的**专家子网络（Experts）**，并为**每个任务单独配备一个 Softmax 门控网络（Gate）**。
- 相关性强的任务学会给同一组专家分配高权重，冲突的任务自动学会偏向不同的专家：`f_t(x) = Tower_t( ∑_{e=1}^E Gate_t(x)_e × Expert_e(x) )`

- **PLE（Progressive Layered Extraction，腾讯 2020）**：MMoE 依然存在隐蔽的耦合，所有专家都在全局池中共享梯度更新。
- PLE 彻底做出物理隔离，将专家划分为**任务专属专家（Task-Specific Experts）**与**共享专家（Shared Experts）**，并采用多层渐进提取（CGC 模块堆叠），在推荐与游戏广告场景下几乎完全消除了多任务跷跷板。

```python
import torch
import torch.nn as nn
import torch.nn.functional as F

class MMoELayer(nn.Module):
    """标准 MMoE 层：多专家共享池 + 任务独立软门控"""
    def __init__(self, input_dim: int, expert_dim: int, num_experts: int = 4, num_tasks: int = 3):
        super().__init__()
        self.num_experts = num_experts
        self.num_tasks = num_tasks
        self.experts = nn.ModuleList([
            nn.Sequential(nn.Linear(input_dim, expert_dim), nn.ReLU())
            for _ in range(num_experts)
        ])
        self.gates = nn.ModuleList([
            nn.Linear(input_dim, num_experts) for _ in range(num_tasks)
        ])

    def forward(self, x: torch.Tensor):
        # expert_outs: [B, E, D]
        expert_outs = torch.stack([exp(x) for exp in self.experts], dim=1)
        task_inputs = []
        for t in range(self.num_tasks):
            gate_w = F.softmax(self.gates[t](x), dim=-1).unsqueeze(-1)  # [B, E, 1]
            fused = torch.sum(gate_w * expert_outs, dim=1)              # [B, D]
            task_inputs.append(fused)
        return task_inputs

```

- **多任务工程要点**：如果主任务 `pCTR` 样本数是全量 100 万，而稀疏任务 `pShare` 只有 5,000 个正样本，直接在 `Loss = L_ctr + L_share` 里等权相加，稀疏任务会被主任务梯度淹没。
#### 2. 推荐系统、搜索排序与计算广告算法实战：召回、粗排、精排、重排与多任务学习｜多任务学习：核查与边界

- 务必使用动态梯度权重平衡（如 **GradNorm** 或不确定性加权）并对各任务塔设置独立的学习率裁剪或 Warmup。
### 第 15 课 CVR 转化率建模与全链路纠偏：SSB、ESMM 与位置偏差 PAL/IPS

在电商与广告领域，**CVR（点击后转化率 = P(转化 | 曝光, 点击)）** 是直接决定成交和收入的命脉。

在电商与广告领域，**CVR（点击后转化率 = P(转化 | 曝光, 点击)）** 是直接决定成交和收入的命脉。 但如果你直接拿“点击过的样本”训一个二分类器去预估 CVR，在线上对**全部曝光候选**打分时，一定会遭遇两大经典偏差：

1. **样本选择偏差（SSB, Sample Selection Bias）**：模型训练只在“已点击空间”学习，推理却面对“全曝光空间”（包含 95% 未点击的候选）。训练与推理分布彻底错位！
2. **数据稀疏性（DS, Data Sparsity）**：点击本身只有 2%–5%，下单转化更是只有点击的 1%–3%，训练 CVR 塔的正样本极其稀少，Embedding 根本训不熟。

**ESMM（Entire Space Multi-Task Model，阿里 2018）** 给出了一招极其优雅的“全空间乘法约束”解法：

利用概率链式法则，把隐式的转化率拆解为全曝光空间内直接可观测的两个显式目标：
`pCTCVR = P(点击=1, 转化=1 | 曝光) = pCTR × pCVR`
训练时：
- **CTR 塔与 CTCVR 塔都在全量曝光空间计算损失**，完全绕开 SSB；
- **CVR 塔没有任何直接标签监督**，而是作为中间隐藏变量通过 `pCTCVR = pCTR × pCVR` 反向传播接收梯度，且与 CTR 塔**共享底层 Embedding**，彻底缓解数据稀疏。
（工程提示：为防止极小的 `pCTR` 造成数值下溢或 `pCVR` 越界，必须用 `clamp` 限制范围，并注意在严格追求高精 CVR 校准的广告场景中，
ESMM 仍常搭配 IPS 逆倾向加权或局部校准层）

**位置偏差（Position Bias）纠偏**：

排在第一屏第 1 位的物品，天然比第 10 位多拿 5~8 倍点击。如果把位置 ID 直接当普通特征丢进精排，模型会过度依赖位置特征，造成恶性马太效应。主流纠偏解法有二：

如果把位置 ID 直接当普通特征丢进精排，模型会过度依赖位置特征，造成恶性马太效应。

主流纠偏解法有二：
- **PAL（Position-bias Aware Learning）**：双塔/双子网思路，精排主干输出与位置无关的真实偏好分 `b_ui`，另设一个极轻量的位置分支输出曝光位置概率 `p_pos(k)`，训练时拟合 `p_click = p_pos(k) × b_ui`；**线上推理时直接丢掉位置分支，只取无偏的 `b_ui`**。
- **IPS（Inverse Propensity Scoring）**：给每个样本乘上曝光位置的逆倾向权重 `1 ÷ P(observed | pos)`（需做权重裁剪 Clipping 防方差爆炸），在损失函数层面把第 1 位和第 10 位拉回同一条起跑线。

#### 1. CVR 转化率建模与全链路纠偏：概念来路与适用边界

做什么：计算一条推荐样本的 CTR、CVR、CTCVR，并检查 ESMM 概率约束是否被破坏。

最低版本：Python 3.11+。

最低版本：Python 3.11+。建文件：

`python -c "from pathlib import Path; Path('

cvr_math.py').write_text('', encoding='utf-8')"`。

```python
import math

def clamp(value: float, low: float = 1e-6, high: float = 1 - 1e-6) -> float:
    # Sigmoid 输出在极端 logit 下可能贴边，先夹紧再做除法
    return min(high, max(low, value))

def sigmoid(logit: float) -> float:
    # 分正负两支计算 exp，避免极大负值或正值造成数值溢出
    if logit >= 0:
        return clamp(1 / (1 + math.exp(-logit)))
    exp_x = math.exp(logit)
    return clamp(exp_x / (1 + exp_x))

def train_step(logit_ctr: float, logit_cvr: float) -> dict:
    ctr = sigmoid(logit_ctr)
    cvr_given_click = sigmoid(logit_cvr)
    # ESMM 把点击与点击后转化两个任务相乘得到曝光到转化的联合概率
    ctcvr = ctr * cvr_given_click
    # 联合概率不可能超过点击率，这是模型输出与监控的核心不变量
    assert 0 <= ctcvr <= ctr, "CTCVR_EXCEEDS_CTR"
    return {"p_ctr": round(ctr, 4),
            "p_cvr_click": round(cvr_given_click, 4),
            "p_ctcvr": round(ctcvr, 4)}

rows = [train_step(0.7, -1.2), train_step(-0.2, -1.5)]
assert all(row["p_ctcvr"] <= row["p_ctr"] for row in rows)
print(rows[0])

```

运行：`python cvr_math.py`。

运行：`python cvr_math.py`。 预期输出：

`{'p_ctr': 0.6682, 'p_cvr_click': 0.2315, 'p_ctcvr': 0.1547}`。

真实报错：把转化头当成“全体曝光转化率”直接和 CTR 相乘会重复计权；原因：ESMM 的第二个头学习的是 `P(y=1 | click=1)`。

修法：明确条件概率口径并在损失中用曝光样本联合训练。

#### 2. 推荐系统、搜索排序与计算广告算法实战：召回、粗排、精排、重排与多任务学习｜CVR 转化率建模与全链路纠偏：Lv2｜进阶升级（正规大厂分层）

```text
ranking-platform/
├── recall/{itemcf,embedding,hot}/
├── ranking/{ctr,cvr,esmm,multitask}/
├── debias/{position,pal,ips}/
├── features/{offline,realtime,online_store}/
├── training/{samples,loss,calibration}/
├── serving/{ranker,fallback,experiments}/
└── evals/{auc,gauc,cvr,calibration,bias}/

```

增量校准器用位置逆倾向权重修正曝光偏差，并裁剪极端权重控制方差与有效样本量。

```python
def ips_stats(positions: list[int], propensities: list[float]) -> dict:
    # 空列表直接返回，避免 max() 在空序列上抛异常
    if not propensities:
        return {"samples": 0, "max_weight": 0.0,
                "effective_n": 0.0, "biased": False}
    # 倾向得分必须在 (0,1]，否则倒数权重没有概率意义
    assert all(0 < p <= 1 for p in propensities)
    # 位置越靠前被观察概率越高，权重需要反映日志机制
    raw = [1 / p for p in propensities]
    clipped = [min(10.0, weight) for weight in raw]
    # 权重平方和用于估计有效样本量，提醒高方差样本不要主导训练
    ess = sum(clipped) ** 2 / sum(w * w for w in clipped)
    return {"samples": len(positions), "max_weight": max(clipped),
            "effective_n": round(ess, 2), "biased": raw != clipped}

print(ips_stats([1, 2, 3, 4], [0.8, 0.5, 0.2, 0.05]))

```

#### 3. 推荐系统、搜索排序与计算广告算法实战：召回、粗排、精排、重排与多任务学习｜CVR 转化率建模与全链路纠偏：Lv3｜准上线加固清单

- **配置隔离**：特征源、实验分流、模型与广告预算配置分离；用户标识脱敏，训练数据按租户/业务权限分区。
- **可观测**：监控 AUC、GAUC、PCTR/PCTCVR 校准、位置分布、覆盖率、探索率与延迟；按模型版本和流量桶切片。
- **稳定性**：推理服务设超时、降级召回与有界队列；特征缺失返回安全默认值，模型加载失败切回上一版本。
- **安全合规**：参数化查询特征日志，禁止按敏感属性歧视投放；广告/推荐实验保留同意、撤回和审计记录。
- **离线门禁**：按时间切分评估并做位置/选择偏差校正；上线前检查校准误差、冷启动切片与新旧模型反事实约束。
- **回滚**：模型、特征、实验配置与特征回填任务版本化；小流量 A/B 先验，核心指标恶化立即停流并回滚模型与投放策略。

验收：① 任意输出满足 `0 ≤ pCTCVR ≤ pCTR ≤ 1`；② IPS 权重被裁剪并报告有效样本量而非只看均值。
简历示例：完成 ESMM 与位置去偏评测闭环，CVR 校准误差下降 42%，线上首屏转化率提升 6.8%。
### 第 16 课 时长与连续目标建模与多目标融分公式

- 对于短视频、长视频和图文阅读平台，**消费时长（Watch Time）** 比单纯点击更能代表用户的真实满意度。
- 然而，直接用 MSE（均方误差）回归去预测“用户会看几秒”，在工业界几乎都会失败，因为**视频时长分布高度长尾且存在剧烈离散性**（80% 的人划走看了 2 秒，10% 看 30 秒，极少数人挂机看了 3,600 秒），单个离群值产生的巨大 MSE 梯度就能把神经网络直接炸飞！

工业界成熟落地的三种连续时长建模范式：

1. **WLR（Weighted Logistic Regression，YouTube 2016 经典）**：技巧极其巧妙，训练时只用**点击正样本**赋权为真实观看时长 `w = T_watch`，未点击负样本赋权为 `1`（单位权重）。此时逻辑回归学到的 Odds（赔率）在数学上恰好近似等于**期望观看时长**：
   `Odds = p ÷ (1 - p) ≈ E[T_watch | x]`
   线上推理直接输出 `exp(logit)` 即可作为期望时长打分。

   > **局限提醒**：WLR 的近似只在 `p` 很小时成立；如果短视频默认自动播放（点击率接近 100%），该假设失效，需转向 D2Q 或多桶分类。
2. **D2Q（Duration-Deconfounded Quantile-based，快手 2022）**：视频自身总长度是强烈混杂因子（600 秒的长视频天然比 10 秒的短视频平均观看秒数多，容易导致模型只推长视频）。D2Q 先按视频总时长分桶，将用户的绝对观看秒数转化为**相对分位数（Quantile，如“超越了该时长档位 75% 的观众”）**进行回归，推理时再通过逆分位数映射还原期望时长，完美消除时长偏置！
3. **Ordinal Regression / 多阈值二分类（工程最稳妥）**：直接构造 `K` 个二分类头：`P(T ≥ 3s), P(T ≥ 10s), P(T ≥ 30s), P(T ≥ 60s), P(完播)`。根据积分期望恒等式，把各阈值概率加权求和就是稳健的期望观看时长（`E[T] ≈ ∑ Δt_k × P(T ≥ t_k)`），训练稳定、梯度有界、天然抗异常挂机噪点。

<hr class="ztjh-merge-sep" />

**衔接：多目标融分公式：如何科学平衡点击、完播、互动与长期留存**

**一句话：多目标融分公式：如何科学平衡点击、完播、互动与长期留存。**

- 精排 MMoE/PLE 吐出了一堆预估值：`pCTR = 0.12`、`pFinish = 0.35`、`E[Time] = 42s`、`pLike = 0.05`、`pShare = 0.01`、`pDislike = 0.004`。 最终列表只能有一个标量 `FinalScore` 来决定谁排第 1、谁排第 2。
- 怎么把这 6 个量纲完全不同的数字“揉”成一个最优总分？

工业界常见的融分公式形态主要有两种：
- **加性线性融分**：`Score = w_1 × pCTR + w_2 × log(1 + E[Time]) + w_3 × pLike + w_4 × pShare - w_5 × pDislike`（直观可控，方便业务按周微调）；
- **幂次连乘融分（最流行）**：`Score = (pCTR + α_1)^β_1 × (E[Time] + α_2)^β_2 × (pLike + α_3)^β_3 × exp(-λ × pDislike)`（对某一项极差的内容有天然一票否决效果，例如 `pCTR` 再高，只要预估观看只有 1 秒或负反馈高，乘出来依然垫底，强烈克制标题党）。

**不要凭主观经验改权重** 修改任何一个权重 `β_k` 都会引发全局跷跷板（比如调高点赞权重后，人均时长可能悄悄跌 1.5%）。成熟团队的科学寻优流程如下：

成熟团队的科学寻优流程如下：
1. **离线重放与帕累托前沿（Pareto Frontier）**：用 **贝叶斯优化（Optuna/TPE）**、**CEM（交叉熵方法）** 或 **进化算法（CMA-ES）** 在历史请求重排日志上搜索上千组权重，画出“时长 vs 互动 vs 负反馈”的帕累托最优前沿；
2. **线上小流量 Multi-Bandit 动态调权**：把帕累托前沿上最有希望的 5 组权重推入小流量分桶，按线上真实指标（如 `留存增益 - 罚分×负反馈`）收敛出全局最优；
3. **分人群个性化融分（User-Specific Weights）**：新用户多给 `pCTR` 和完播权重帮助破冰，资深老用户提高 `pLike/pShare` 权重提升社区粘性。

**多目标融分线上落地的三大防坑规则**：
1. **数值防爆与下限保护（Epsilon Smoothing）**：连乘公式中如果某条冷启新视频预估 `pShare = 0.0001`，直接开幂会把总分拉到接近 0，误杀所有新内容！必须加上先验平滑项 `α_k`（如 `(pShare + 0.01)^0.3`）。
2. **线上权重变更走配置中心**：绝不要把权重写死在 C++ 推理镜像里！用 Apollo/Nacos 等热更新配置中心管理融分公式系数，配合 A/B 分桶实时调优与一键回滚。
3. **长期价值校验**：每当某组权重让短期 CTR 大涨而次留持平甚至微跌时，立刻检查是否过度奖励了“高点击低满足”的短平快内容，必要时给负反馈项（举报/快退/不感兴趣）加大指数惩罚。

| 目标组合策略 | 短期点击 CTR | 人均时长 | 互动率；长期留存风险；适用业务阶段 |
| :--- | :--- | :--- | :--- |
| **纯 pCTR 单目标** | 极高 | 偏低（标题党多） | 低；高（生态恶化）；仅适合极早期冷启动 |
| **线性加权多目标** | 高 | 中高 | 中高；低（可解释性强）；业务常规迭代期 |
| **幂次连乘 + 负反馈惩罚** | 均衡 | 高 | 高；极低（防短板）；成熟内容/短视频平台 |

### 第 17 课 概率校准（Calibration）：Platt Scaling、保序回归与负采样 Log-Odds 还原
#### 1. Calibration：操作顺序与验收点

**一句话：Platt Scaling、保序回归与负采样 Log-Odds 还原。**

- 在推荐自然流里，只要排序对，哪怕模型把真实 5% 的点击率统统输出成 `0.50` 和 `0.48`，列表顺序也不会乱；**但在计算广告和混排系统里，未校准的概率是核弹级灾难！** 因为广告 `eCPM = pCTR × pCVR × Bid × 1000`，如果某个广告计划的 `pCTR` 被虚高了 1.5 倍，它就会以虚高的 eCPM 抢走本属于自然流和高ROI广告的流量，最终导致广告主严重超成本、触发平台大额赔付。

衡量校准度的核心指标是 **PCOC（或 COPC）= ∑ p_hat ÷ ∑ y_true**（理想值严格等于

`1.00`，工业容忍区间 `0.98~1.02`）以及按分桶计算的 **ECE（Expected Calibration E rror）**。

- 引发概率不准的第一号元凶是**负采样未还原**：为省算力，训练时常按比例 `r`（如 `r = 0.1`，即仅保留 10% 负样本）做负采样。
- 此时模型输出的概率 `p` 偏高，线上推理前**必须**执行严格的贝叶斯 Log-Odds 纠偏公式：`p_real = p ÷ (p + (1 - p) ÷ r)`（等价于在 logit 空间直接加上 `log(r)`：`logit_real = logit + log(r)`）

除了负采样纠偏，工业界常在精排输出后额外挂载一层轻量的**在线实时校准模块**：
- **Platt Scaling**： 拟合两个极少参数 `p_cal = σ(a × logit + b)`，泛化稳健、不易过拟合，适合样本少的细分行业；
- **温度缩放（Temperature Scaling）**： 拟合两个极少参数 `p_cal = σ(a × logit + b)`，泛化稳健、不易过拟合，适合样本少的细分行业；
- **Isotonic Regression（保序回归）**：非参数分段单调函数，能精确修复各种 S 型/U 型非线性偏移，但容易在小样本桶阶梯抖动；
#### 2. 推荐系统、搜索排序与计算广告算法实战：召回、粗排、精排、重排与多任务学习｜概率校准：核查与边界

- **分场景在线自适应校准（PID / 滑动窗口）**：按“广告位 × 行业 × 新老计划”分桶统计最近 1 小时真实 PCOC，动态微调乘法系数 `k`，迅速抵御大促/周末的流量分布剧变。

```python
import math

def correct_neg_sampling(p_sampled: float, neg_keep_rate: float) -> float:
    """负采样概率还原：neg_keep_rate = 0.1 表示仅保留了 10% 负样本"""
    p = max(min(p_sampled, 1.0 - 1e-7), 1e-7)
    return p / (p + (1.0 - p) / neg_keep_rate)

def pcoc(preds, labels) -> float:
    """计算校准比值 PCOC = 预估均值 / 真实正例均值（越接近 1.0 越准）"""
    actual_sum = sum(labels)
    if actual_sum == 0:
        return float("inf")
    return sum(preds) / actual_sum

# 演示：真实 pCTR = 0.05，负采样 1:10 (r=0.1) 训练后模型吐出 ~0.345
raw_pred = 0.3448
print("未纠偏概率:", round(raw_pred, 4), "-> 纠偏还原真实概率:", round(correct_neg_sampling(raw_pred, 0.1), 4))

```

---

## 第三部分：重排多样性、搜索 LTR、计算广告 eCPM 与冷启动

### 第 18 课 重排与上下文感知 Listwise 模型：PRM Transformer 与 SetRank

精排模型采用 **Pointwise（逐条独立打分）** 假设：

打第 3 条视频时，它根本不知道第 1、2 条排了什么！ 结果可能出现一种滑稽局面，虽然单条看每条分都很高，但前 5 条全是一个博主的连续系列视频，或者全是深沉长视频没有轻松调剂，用户看到第 3 条就审美疲劳直接划走退出 App。

精排模型采用 **Pointwise（逐条独立打分）** 假设：

打第 3 条视频时，它根本不知道第 1、2 条排了什么！ 结果可能出现一种滑稽局面，虽然单条看每条分都很高，但前 5 条全是一个博主的连续系列视频，或者全是深沉长视频没有轻松调剂，用户看到第 3 条就审美疲劳直接划走退出 App。

**重排（Reranking）** 打破独立假设，把精排选出的 Top-N（如 50~100 条）当成一个**整体列表（List / Set）**来建模，捕获物品之间的**互相抑制（同质竞争）与互相促进（搭配互补，如“手机+耳机”）**。

- **PRM（Personalized Re-ranking Model，阿里 2019）**：工业界落地最广泛的重排架构。它直接把精排排好序的 `N` 个物品向量拼成长度 `N` 的序列，加上**位置编码（Position Embedding）**和**精排融合先验分**，喂入几层轻量 **Transformer Self-Attention**！通过全局自注意力，每个物品都能“看见”排在自己前后所有候选的属性和主题，从而输出融合上下文后的全新打分。
- **SetRank（微软 2020）**：针对精排初始顺序偏差问题，干脆去掉位置编码，做到对输入排列完全不变（Permutation-Invariant），用集合自注意力直接输出最优排列。
- **生成式重排（Evaluator-Generator）**：重排时若直接贪心取 Top-10，可能错过全局最优组合（类似背包问题）。前沿大厂常采用 **“生成器（Beam Search/PPO 生成多组候选排列）→ 评估器（Listwise 模型打整屏总收益分）→ 选全局最高分一屏”** 的两阶段架构。

**PRM 上线必踩的两个工程大坑**：
1. **特征膨胀与序列截断**：精排送进 100 条候选，如果每条都塞进 1,024 维全量特征，Transformer Self-Attention 的 KV 计算会瞬间吃掉 15ms。重排层通常仅保留压缩后的关键语义向量（如 64 维）、核心类目/作者 ID 与精排各目标预估分 `pCTR/pFinish/pLike`。
2. **线上训练样本严格还原上下文**：重排模型的训练标签不再是孤立点击，而是**该用户在这一整屏真实曝光列表下的相对行为**；如果训练时只取了点击过的那几条组成假列表，模型就会完全学歪。此外，重排评估除单条 GAUC 外，还需新增 **List-level NDCG** 与 **ILD（列表内两两语义平均距离）** 来衡量整体观感。

| 重排方案 | 上下文交互能力 | 在线延迟（N=100→10） | 训练与维护成本；典型适用阶段 |
| :--- | :--- | :--- | :--- |
| **滑窗规则 + MMR** | 弱（仅看相似度与频次） | < 1ms | 极低；全平台必须兜底标配 |
| PRM Transformer | 强（全列表两两注意） | 3–6ms（GPU/TensorRT） | 中（需列表级日志）；成熟信息流/电商重排 |
| **生成器-评估器** | 极强（组合级全局寻优） | 6–10ms（Beam 剪枝） | 高（易分布偏移）；头部短视频/大型 App |

### 第 19 课 多样性、新颖性与业务规则与搜索排序与 Learning-to-Rank

重排除了上下文模型，还必须建立**多样性保障与生态调控**的硬防线，这既是留存的需要，也是遵守《算法推荐管理规定》“反信息茧房”的刚需。

1. **硬规则滑窗打散（工程必配底线）**：例如“每连续 5 条最多 1 条同作者”、“每连续 4 条最多 2 条同二级类目”、“近 24 小时用户点过不感兴趣的标签降权 90%”、“同封面视觉哈希相似的重复搬运内容直接合并去重”。
2. **MMR（Maximal Marginal Relevance，最大边际相关性）**：经典贪心算法，每挑下一个位置 `i` 时，在“自身高相关性”与“和已选集合 `S` 最相似那条的冗余度”之间做线性权衡：
   `MMR(i) = λ × Score(i) - (1 - λ) × max_{j ∈ S} Sim(i, j)`
3. **DPP（Determinantal Point Process，行列式点过程）**：相比 MMR 只盯“最像的那一条”，DPP 用**核矩阵 `L = Diag(r) × S × Diag(r)` 的行列式几何体积**来同时度量整个集合的质量（相关性向量 `r`）和正交分散度（相似度矩阵 `S`）。**直观几何意义**：向量越长（物品分越高）且彼此夹角越接近垂直（内容越不重复），张成的超平行多面体体积越大，被选中的概率越高！工程上使用 Fast Greedy MAP 推理，在 `O(K^2 × N)` 复杂度内即可毫秒级选出 Top-K 优雅分散的集合。

```python
def mmr_rerank(candidates, sim_matrix, top_k=5, lam=0.7):
    """
    MMR 贪心多样性重排
    candidates: [(item_id, score), ...]
    sim_matrix: dict[(id_a, id_b)] -> similarity in [0, 1]
    """
    selected = []
    remaining = list(candidates)
    while remaining and len(selected) < top_k:
        best_idx, best_val = 0, -1e9
        for idx, (cid, cscore) in enumerate(remaining):
            if not selected:
                mmr = lam * cscore
            else:
                max_sim = max(
                    sim_matrix.get((cid, sid), sim_matrix.get((sid, cid), 0.0))
                    for sid, _ in selected
                )
                mmr = lam * cscore - (1.0 - lam) * max_sim
            if mmr > best_val:
                best_val = mmr
                best_idx = idx
        selected.append(remaining.pop(best_idx))
    return selected

```

<hr class="ztjh-merge-sep" />

**衔接：搜索排序与 Learning-to-Rank：QP 意图理解、BM25+语义双路与 LambdaMART**

搜索与推荐最大的分水岭是那短短几个字的 **Query（查询词）**。
完整的工业搜索链路在漏斗最前端多出了一座极其关键的大山，**QP（Query Processing，查询理解）**：
1. **纠错与归一化**：把“爱疯15pro max”映射为标准词“iPhone 15 Pro Max”，去掉无意义停用词；
2. **分词与权重（Term Weight）**：识别“白色 蓝牙耳机 降噪”中，“蓝牙耳机”是核心主干词（不可丢），“白色”是修饰属性词（可放宽）；
3. **意图识别与类目预测**：判断搜“苹果”的用户到底是要水果生鲜还是数码手机（可结合用户近期行为偏好消歧）；
4. **Query 改写与扩展**：解决“零结果/少结果”长尾查询，利用同义词、历史共点与向量近邻扩展召回。

- **混合召回（BM25 + 语义向量）**：纯关键词倒排（**BM25**）精准抗幻觉，遇到精确型号/SKU 编号稳如泰山，但无法匹配同义表达（“显瘦连衣裙” vs “修身长裙”）；纯语义向量（**Bi-Encoder / ColBERT**）懂同义语义，但偶尔会丢掉核心品牌词或否定词（“不含糖”搜出“高糖”）。
- 工业搜索必须走**双路并行召回 + RRF（倒数排名融合）或精排交叉打分**。

**Learning-to-Rank（LTR）三大范式**：
- **Pointwise**：预测单文档绝对相关性档位（如 0~4 分）或点击率，简单但忽略相对顺序；
- **Pairwise（RankNet / LambdaMART）**：只关心同一 Query 下文档 `i` 是否应该排在文档 `j` 前面。**LambdaMART** 是 GBDT 树模型与 NDCG 排序梯度的巅峰结合，它把成对交换引发的 **`|ΔNDCG|`** 直接作为梯度缩放因子（Lambda 梯度），逼迫模型优先把**高分文档排进 Top-3**，而不是浪费力气纠正第 80 名和第 90 名的顺序。
- **Listwise（ListNet / LambdaRank）**：直接优化整个结果列表的分布散度或直接代理 NDCG。在特征密集的垂类搜索和重排精打细算阶段，**LambdaMART（LightGBM `lambdarank`）依然极难被小神经网络击败**。
### 第 20 课 计算广告核心算法：eCPM/oCPX、GSP 与 VCG 竞价、预算平滑 PID
#### 1. 计算广告核心算法：形成机制与判断依据

**一句话：eCPM/oCPX、GSP 与 VCG 竞价、预算平滑 PID。**

计算广告是互联网行业变现效率最高的精密机器，它必须同时讨好三方：

**用户（少打扰）、广告主（ROI 达标）、平台（收入 RPM 最大化）**。

> 🖼️ **配图占位（P-454）**：`assets/illustrations/recsys-search-ranking-ads-algo-course/03-ads-ecpm-rerank-diversity.webp`（16:9）， 内容推荐与计算广告 eCPM 混排、多样性打散与冷启动探索平衡图。

**排序竞价公式演化（从 CPC 到 oCPX）**：
- `CPM（按千次曝光计费）`：`eCPM = Bid_CPM`；
- `CPC（按点击计费）`：`eCPM = pCTR × Bid_CPC × 1000`；
- **`oCPM / oCPA（智能转化出价，当今绝对主流）`**：广告主只填“我愿意为一个有效下单/留资最多掏多少钱（`TargetCPA`）”，平台算法全自动替他算每次展示该值多少钱：
  `eCPM = pCTR × pCVR × TargetCPA × 1000 × PacingFactor`

**拍卖计费机制：GSP vs VCG**：
- **GSP（广义二价拍卖，工业界 90%+ 采用）**：赢家不用按自己的高出价付钱，而是只需支付“**刚好压过下一名竞争者所需的那一点点钱**”：`Pay_1 = (eCPM_2 ÷ pCTR_1) ÷ 1000 + 0.01`。为什么不直接用最高价（一价拍卖）？因为一价会促使广告主频繁试探底价，GSP 更易理解且商业稳健；
- **VCG（维克里-克拉克-格罗夫斯机制）**：理论上的“完美诚实机制”（说真话报真实心理价位是唯一占优策略），收费等于“你的出现给其他竞争者造成的总社会福利损失”，但因规则过于晦涩导致向中小广告主解释账单困难，仅在部分巨头特定场景使用。

- **预算平滑控制器（Budget Pacing）**：如果一个广告主充了 10 万元想均匀投满 24 小时，你不做控速，可能在凌晨 0 点到 2 点就把全天预算烧光，错失白天高转化流量。
#### 2. 推荐系统、搜索排序与计算广告算法实战：召回、粗排、精排、重排与多任务学习｜计算广告核心算法：核查与边界

- 标准工程解法是**PID 闭环控制器**：每分钟对比“实际已消耗曲线”与“理想流量消耗曲线（按大盘全天流量分布加权）”，动态输出乘子 `PacingFactor`（超速了调小出价乘子降速，落后了温和抬高）。

```python
class BudgetPacingPID:
    """简洁工业级广告预算平滑 PID 控制器：实时调整出价乘子 alpha"""
    def __init__(self, kp=0.8, ki=0.05, kd=0.1, min_alpha=0.1, max_alpha=2.0):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.min_alpha, self.max_alpha = min_alpha, max_alpha
        self.integral = 0.0
        self.prev_err = 0.0

    def step(self, target_spend_ratio: float, actual_spend_ratio: float, current_alpha: float) -> float:
        # err > 0 说明花得太慢（需提价加速）；err < 0 说明花得太快（需降价刹车）
        err = target_spend_ratio - actual_spend_ratio
        self.integral = max(-2.0, min(2.0, self.integral + err))  # 积分限幅防饱和
        deriv = err - self.prev_err
        self.prev_err = err
        delta = self.kp * err + self.ki * self.integral + self.kd * deriv
        return max(self.min_alpha, min(self.max_alpha, current_alpha * (1.0 + delta)))

```
### 第 21 课 原生广告与自然内容混排：动态广告位、体验折损与全局收益最优
#### 1. 原生广告与自然内容混排：形成机制与判断依据

**一句话：原生广告与自然内容混排：动态广告位、体验折损与全局收益最优。**

早年信息流采用**固定广告坑位**（比如死板地每 5 条硬塞 1 条广告，第 5、10、15 位永远是广告）。

这种做法浪费巨大：有些用户此刻购物意图极强，且这条原生广告质量超高，连看两屏插两条他根本不反感；而另一些用户刚点进来寻找放松、且候选广告相关度极低，硬插一条直接把人吓跑导致次日留存暴跌。

**动态混排（Dynamic Ad Slot Allocation）** 把自然内容与广告拉到**同一张谈判桌**上

进行统一价值评估：`GlobalValue = α × OrganicUserValue + β × AdsECPM - γ × AdLoadPenalty(slot_gap, user_fatigue)`

其中关键在于三个机制：
1. **首屏/开屏保护与最小间隔约束**：如首屏第 1 条禁止出现低相关硬广，两条广告之间间隔不少于 `K` 条自然内容（防用户视觉厌恶）；
2. **动态广告加载率（Dynamic Ad Load）**：利用强化学习（如 DQN / Constrained MDP）或线上分桶实时感知用户状态，**高留存风险用户降低广告密度保留存，高商业转化意图用户适度释放高质量原生广告位**；
3. **跨队对齐底线**：自然推荐团队与商业广告团队必须共用统一的**“留存换收入汇率（ROI Trade-off）”**，不能各自为政，否则单方过度加权另一方导致全公司总利润下滑。

**可落地的贪心动态混排伪代码（支持最小间隔与首坑保护）**：

```python
def dynamic_blend_feed(organic_list, ads_list, total_slots=10, min_gap=3, ad_load_coeff=0.025):
    """
    将排序好的自然内容与广告列表做动态混排：
    - 第 1 坑禁止低相关硬广（首坑保护）
    - 两条广告之间至少间隔 min_gap 条自然内容
    """
    result = []
    oi, ai = 0, 0
    last_ad_pos = -999

    for slot in range(1, total_slots + 1):
        can_put_ad = (ai < len(ads_list)) and (slot > 1) and ((slot - last_ad_pos) > min_gap)
        has_org = oi < len(organic_list)

        if can_put_ad and has_org:
            org_val = organic_list[oi]["score"]
            ad_val = ads_list[ai]["org_score"] * 0.55 + ads_list[ai]["ecpm"] * ad_load_coeff
            if ad_val >= org_val:
                result.append(ads_list[ai])
                ai += 1
                last_ad_pos = slot
            else:
                result.append(organic_list[oi])
                oi += 1
        elif has_org:
            result.append(organic_list[oi])
            oi += 1
        elif ai < len(ads_list):
            result.append(ads_list[ai])
            ai += 1
            last_ad_pos = slot
    return result

```

#### 2. 混排实验的双重考核红线

任何抬高 `ad_load_coeff` 换收入的实验，都必须同时监控 **Ad Load（广告占比）、人均总时长、次日留存、单位 DAUs 广告总收入（ARPU）**；
如果出现“eCPM 涨了但次留跌导致总长期 LTV 为负”，哪怕本季度账面好看也必须果断回退。
### 第 22 课 冷启动与探索利用（EE）：多模态表征、流量扶持与 UCB/Thompson/LinUCB
#### 1. 冷启动与探索利用（EE）：概念来路与适用边界

**一句话：多模态表征、流量扶持与 UCB/Thompson/LinUCB。**

新用户刚注册没有任何历史行为，新发布的好视频没有任何点击和完播数据，如果纯靠 ID 协同过滤和精排历史统计，系统永远陷入“**没曝光→没数据→预估低→更没曝光**”的死循环。

**内容冷启动与用户冷启动解法**：
- **新物品冷启动（Item Cold-Start）**：① 在召回层切出固定 `8%~15%` 冷启保量池；② 精排端对曝光小于 500 的新物品降低稀疏 ID 权重，主靠**多模态内容语义向量（CLIP/LLM 提取图文音特征）**与相似老爆款映射打分；③ 接入分钟级 Flink 实时反馈，一旦冷启种子曝光（如 200 次）中出现高完播率/高互动率，立刻升级推入主流量池。
- **新用户冷启动（User Cold-Start）**：引导页轻量兴趣标签勾选（允许跳过，遵守合规）、利用设备/地域/时段做分群热榜兜底、用 **Multi-Armed Bandits（多臂老虎机）** 快速试探用户偏好。

**经典探索利用（Explore-Exploit）算法对比**：
- **ε-greedy**：以 `1-ε` 概率选当前均值最高的内容，以 `ε` 概率随机试探。实现简单但盲目（对明确很烂的选项也浪费探索流量）；
- **UCB（置信上界）**：乐观地给“**曝光次数越少（不确定性越大）**”的新内容加上探索奖励：
  `UCB_i = mean_r_i + c × sqrt( ln(N) ÷ n_i )`
（`N` 为总试验次数，`n_i` 为物品 `i` 被曝光次数，新内容 `n_i` 小所以上界天然高，曝光变多后自动收敛回真实表现）；
- **Thompson Sampling（汤普森采样）**：为每个物品维护点击率后验分布 `Beta(α + clicks, β + non_clicks)`，每次请求从分布中**随机抽样一次**来排序，天然实现贝叶斯概率探索，效果通常优于 UCB；
#### 2. 推荐系统、搜索排序与计算广告算法实战：召回、粗排、精排、重排与多任务学习｜冷启动与探索利用：核查与边界

- **LinUCB（上下文老虎机）**：将物品/用户特征 `x` 引入线性模型，在考虑特征的前提下精准计算不确定性置信椭球，最适合海量新物品的在线冷启探索。

```python
import math
import random

def select_arm_ucb(counts, rewards, total_steps, c=1.2):
    best_arm, best_score = 0, -1e9
    for i in range(len(counts)):
        if counts[i] == 0:
            return i  # 未曝光新内容优先给 1 次破冰机会
        mean_r = rewards[i] / counts[i]
        bonus = c * math.sqrt(math.log(max(total_steps, 2)) / counts[i])
        if mean_r + bonus > best_score:
            best_score = mean_r + bonus
            best_arm = i
    return best_arm

def select_arm_thompson(successes, failures):
    best_arm, best_sample = 0, -1.0
    for i in range(len(successes)):
        sample = random.betavariate(1.0 + successes[i], 1.0 + failures[i])
        if sample > best_sample:
            best_sample = sample
            best_arm = i
    return best_arm

```

---

## 第四部分：超大规模稀疏基础设施、生成式推荐、A/B 评测与大厂实战

### 第 23 课 超大规模稀疏 Embedding 基础设施

- 大语言模型参数量大，主要是**稠密矩阵（Dense 参数，如 70B = 140GB）**；而头部短视频/电商精排模型的总参数量常常轻松突破 **1TB~10TB**，其中 **99% 以上都是稀疏 ID Embedding 表**（数十亿用户 ID、物品 ID、交叉组合 ID），稠密 MLP 网络本身反而只有几十 MB！
- 这决定了搜广推的系统架构与 LLM 训练完全不同。

**核心工程底座三大件**：
1. **Parameter Server（参数服务器 PS）与动态哈希表**：单机显存装不下 5TB Embedding，必须通过分片式 PS（如字节 Monolith、阿里 XDL、腾讯 Angel 或 TorchRec）把稀疏表切片存放在数十台大内存 CPU 节点或分层 HBM+DRAM 集群中；传统固定词表需要重建索引，现代系统一律采用**无碰撞动态哈希表（Cuckoo Hash / Flat Hash Map）**，新 ID 随时插入、冷门过期 ID（如 90 天零交互）通过 **Feature Eviction（频率+时间衰减淘汰机制）** 自动回收内存，防止 OOM。
2. **异步流式在线学习（Online Learning）**：昨天的爆款热搜、今天凌晨刚上架的新品，如果等 T+1 离线天级重训，黄花菜都凉了！工业界标配 **Kafka + Flink 实时流式特征与样本拼接（Joiner）**，将曝光、点击、完播在 **30 秒~5 分钟内** 回流至在线训练集群，以增量方式微调 Embedding 与顶层权重，每隔几分钟增量热更新（Delta Sync）推送至线上推理服务。
3. **梯度更新防抖**：高频 ID 与低频 ID 差距百万倍，在线训练通常采用 **AdaGrad / FTRL**（对稀疏特征极其友好，天然实现自动学习率衰减与 L1 稀疏化置零），避免单一热爆款把权重冲飞。

**工业稀疏训练/推理基础设施对比表**：

| 架构组件 | 离线天级重训（Batch） | 准实时流式在线学习（Online） | 工程权衡关键点 |
| :--- | :--- | :--- | :--- |
| **数据来源** | HDFS / 数仓 Parquet | Kafka + Flink 实时 Joiner | 流式必须处理好曝光-点击-转化延迟匹配 |
| **参数存储** | 分布式 PS / HBM+DRAM 分级 | 无碰撞动态哈希表（Monolith） | 严控冷门 ID 淘汰频率防止误杀飙升新品 |
| **模型同步** | 全量导出校验 + 灰度发布 | 分钟级 Delta 增量热推送 | 增量同步需做版本快照，异常时 30s 回滚 |
| **典型收益** | 基线稳定、全局收敛好 | 新品/热点响应从天级缩至分钟级 | 二者常并存：“天级基座纠偏 + 流式实时追热” |

- **高频 OOM 与性能排查贴士**：在线服务拉取 TB 级 Embedding 时，90% 的慢查询来自长尾大 Key 或网络扇出过高。
- **标准优化手段包括**：Embedding 维度分层（高频特征 64 维、低频长尾 8 维）、FP16/INT8 量化存储节省一半显存与带宽、以及在 GPU 推理机前置极速本地 LRU 缓存热点物品向量（通常能拦截 60%+ 的重复远程查询）。

<hr class="ztjh-merge-sep" />

**衔接：生成式推荐与 LLM4Rec 前沿：Semantic ID（RQ-VAE）、HSTU 与 OneRec 冷静评估**

2024–2026 年搜广推学术与工业界最炙手可热的方向，莫过于**用类似 LLM 的单阶段生成式架构（Generative Recommendation）统一甚至替代传统四层漏斗**：

- **Semantic ID 与 RQ-VAE（残差向量量化）**：传统物品 ID 只是毫无语义关系的随机哈希数字（商品 A 和商品 B 再像，ID 向量初始也毫无关联）。**RQ-VAE** 把物品的多模态内容表征递归量化为一串**离散语义码本（如 `[12, 48, 7, 103]`）**，前缀相同的物品天然语义相近！从此，推荐不再是从 1 亿条里做暴力分类，而是像大语言模型预测下一个词一样，自回归逐 token 生成用户下一个想看的物品 Semantic ID（如 Google TIGER、快手 OneRec）。
- **HSTU（Meta 2024）**：将推荐问题彻底重塑为统一的异构动作序列建模（Actions + Items + Timestamps），用专为超高基数非平稳序列定制的 HSTU 注意力块取代传统 DLRM/DCN，在十亿级样本下首次清晰验证了推荐领域的 **Scaling Law（规模定律）**。

**资深工程师的冷静落地评估（别盲目跟风 All-in）**：
- **适合直接用 LLM/生成式推荐的场景**：离线高质量内容语义特征提取（冷启动大幅涨点）、Query 改写与意图理解、多模态标签打标、对话式导购推荐、小规模高客单价垂类精排/重排。
- **当前依然难以全面替代传统漏斗的硬瓶颈**：**线上延迟与推理成本**（自回归生成 10 个物品仍比一次前向+HNSW 贵数倍到十数倍）、**实时性**（在线分钟级流式更新千亿生成模型极难）、**商业约束与硬控制**（广告精准竞价 eCPM、品牌保量、精确类目屏蔽与严格校准在纯生成式框架下远不如传统漏斗好控）。务实路线永远是“**先用 Semantic ID / LLM 赋能特征与冷启动，再在局部场景灰度探索 OneRec/HSTU**”。

| 对比维度 | 传统四层漏斗（Recall→Rerank） | 生成式推荐（OneRec / HSTU / TIGER） |
| :--- | :--- | :--- |
| **端到端信息损耗** | 存在（各层目标与特征口径割裂） | 极小（统一序列生成与偏好对齐） |
| 10,000 QPS 算力成本 | 低且可控（ANN+轻量分层） | 高（自回归 Decoding 与大 KV Cache） |
| **分钟级新品/热点入库** | 极快（实时流写 HNSW/PS 即可） | 较慢（需重新量化码本并微调权重） |
| **广告竞价与强业务规则** | 成熟可控（精准校准 + PID + 滑窗） | 仍在探索（需外挂约束解码或后处理） |
| 2026 务实落地建议 | 依然是亿级主流量核心底座 | 优先用于语义特征、冷启与局部重排灰度 |

### 第 24 课 在线 A/B 测试深水区与线上事故排查与值班指南

离线 GAUC 再漂亮，没有经过严格线上 **A/B 实验** 显著验证的改动，一律不能全量上线。

**工业实验平台三大核心设计**：
1. **正交分层实验架构（Google Over-lapping Layers）**：公司同时有 50 个算法组在跑实验，如果切 50 份每组只有 2% 流量，样本量根本达不到统计显著。解决办法是按模块（如召回层、精排层、重排层、UI 交互层）划分**正交层**，每层拥有独立的哈希盐值（`Hash(user_id + layer_salt) % 100`），让同一用户在不同层随机独立落桶，理论上可同时支撑数百个实验并行且期望互不干扰。
2. **上线前必做 AA 验证与 SRM 检查**：在实验开跑前先用完全相同的线上策略跑两组对比，验证**样本比例不匹配（SRM，如本该 50%:50% 却变成 50.6%:49.4%）** 与指标基线假阳性率。如果发现 SRM，立刻停掉排查分流 bug，**此时看任何涨跌数据都是垃圾**。
3. **小流量灵敏武器，Interleaving（交错测试）**：当精排两个模型差异微小时，传统 A/B 可能要跑 2 周才显著。Team Draft Interleaving 将老模型 A 和新模型 B 的返回列表像洗牌一样**交错混编展示给同一个用户**，直接看用户更多点了谁，灵敏度比传统 A/B 高出 **10~100 倍**，非常适合召回/排序离线初筛。

- **容易被忽视的统计陷阱，网络效应与创作者侧外溢（Spillover）**：在社交/双边市场（外卖骑手、短视频创作者）做实验，给实验组用户流量倾斜扶持冷启作者，实验组用户可能“帮新作者积累了互动权重”，从而间接改变了对照组看到的榜单！
- 这类存在**SUTVA 违背（干涉效应）**的场景，不能简单按 User 分桶，必须改用 **Cluster-based 分群（按社交社区/城市切分）** 或 **Switchback（按时间窗口与地理网格交替切换策略）** 才能测出真实收益。

**上线前统计显著性 Checklist（别被 p < 0.05 骗了）**：
- **实验周期至少覆盖 1–2 个完整周周期（7~14 天）**：避免只在周末或周二看收益（工作日与休息日用户行为结构差异极大），同时抵消**新奇效应（Novelty Effect）**，用户因为新鲜感前 2 天多点了几下，第 5 天就疲劳回归常态；
- **多重检验校正（Bonferroni / FDR）**：如果你一口气看了 30 个细分指标，即使策略毫无效果，纯靠运气也会出现 1~2 个 `p < 0.05` 的假阳性“显著涨点”；
- **长期反转（Holdout）实验**：公司通常常年保留 1%–5% 的全局长期对照组（不接任何本季度新策略），用来核验“十几个单次涨 0.3% 的实验叠加起来，到底是真的涨了 3%，还是互相吃红利只涨了 0.8%”。

<hr class="ztjh-merge-sep" />

**衔接：线上事故排查与值班指南：特征置零、训推不一致与马太失控**

再厉害的模型也扛不住一次凌晨 3 点的线上事故。以下是搜广推工程师必须铭记于心的四类高危生产故障及止血 SOP：

| 故障类型 | 典型症状 | 最常见根因 | P0 立即止血与根治 |
| :--- | :--- | :--- | :--- |
| **特征缺失/全零灾难** | 大盘 CTR/时长瞬间断崖跌 5%~15% | 上游 Redis 集群抖动、字段改名未通知、序列化解析异常 | 自动监控特征空值率与均值漂移（PSI）；触发熔断切回兜底稳定基线模型；特征空值阈值 >1% 报警 |
| **训推不一致（Skew）** | 离线指标创新高，上线全量直方图塌缩 | 离线用 Hive T+1 默认填 `0`，线上缺省填 `-1`；Python/C++ 分桶边界差 1e-6 | 抽样 1% 线上特征与离线逐字段 Diff；落地 **Log-and-Wait**（训练直接读线上推理快照） |
| Embedding 过期/OOM | 热门新品点击暴跌或 PS 节点重启 | 冷门 ID 淘汰误删正在飙升的新品，或突发事件新 ID 撑爆哈希表 | 对新发布/高增速 ID 设置淘汰白名单保护期；监控 PS 内存水位与 OOV 比例 |
| **马太效应失控/死循环** | 极少数视频垄断 40% 大盘曝光，生态僵化 | 热门统计特征强自反馈 + 重排未开流量封顶与频控 | 给单物品/单作者加每小时曝光上限（Cap）；保留硬性探索与冷启保量通道 |

- **黄金值班三板斧**：看到核心指标异动，**不要第一时间猜模型算法问题！** 依次排查：① 流量分桶与上游埋点是否异常（SRM/日志丢失）；② P99 延迟与超时降级率是否飙升（超时自动走热门兜底会拉崩 CTR）；③ 核心特征覆盖率、空值率与打分分布 PCOC 是否跳变。 90% 的 P0 事故在前 5 分钟就能靠这三步锁定根因。

**上线前必备的自动化防线（CI/CD 质量门禁）**：
1. **Offline Smoke Replay（离线冒烟回放）**：新模型打包上线前，必须用固定 1 万条历史请求做前向推理，校验输出无 `NaN/Inf`、分值分布分位数（P10/P50/P90）与旧模型偏差在阈值内、且单批 P99 耗时不超过预算红线；
2. **Shadow Traffic（影子流量）**：正式切分用户流量前，先将 1% 线上真实请求异步复制发给新模型跑一遍（不展示给用户），观察内存水位、CPU/GPU 负载及预估均值 PCOC 稳定 30 分钟后再进灰度；
3. **Canary 渐进放量与自动熔断**：按 `0.5% → 5% → 20% → 50% → 100%` 放量，每个台阶配置自动熔断规则（例如若 P99 超过 120ms 或广告 PCOC 偏离 `0.90~1.10` 持续 5 分钟，自动切回上一稳定版本）。

### 第 25 课 端到端实战蓝图：从 0 设计一个 1 亿视频的短视频推荐系统

把前 30 课的所有拼图严丝合缝地拼起来，我们来完整设计一个支持 **1 亿候选视频、10, 000 QPS、80ms P99 SLA** 的工业级短视频推荐系统架构：

```text
用户刷新请求 (10,000 QPS)
   │
   ▼
[1] API 网关与画像拼装 (5ms) ── 读 Redis 实时画像、最近 50 次实时行为、负反馈黑名单
   │
   ▼
[2] 多路并行召回 (12ms, 1亿 → 3,500 条)
   ├─ 双塔/多兴趣 U2I (HNSW ANN, 配额 1,100)
   ├─ Swing / ItemCF I2I (实时触发, 配额 900)
   ├─ 序列/图向量召回 (SASRec/PinSage, 配额 450)
   ├─ 关注作者流 + 同城热榜 (规则, 配额 450)
   ├─ 新视频冷启专用池 (多模态保量, 配额 400)
   └─ 全局已曝光过滤 (RoaringBitmap 去重 → 剩 ~2,800 条)
   │
   ▼
[3] 粗排层 Pre-Rank (6ms, 2,800 → 500 条)
   └─ 精排蒸馏轻量交叉模型 (COLD 风格, GPU FP16 批量推理)
   │
   ▼
[4] 精排层 Rank (26ms, 500 → 120 条)
   ├─ 特征服务并发拉取 (KV 批查 + SIM GSU 检索终身 Top-50 序列)
   ├─ 主模型：DCN-v2 + DIN/SIM + PLE 六任务 (pCTR/pFinish/时长分位/pLike/pShare/pDislike)
   ├─ 在线校准层 (负采样 Log-Odds 还原 + 分场景 PCOC 自适应校准)
   └─ 幂次多目标融分 + 广告 eCPM 联合打分
   │
   ▼
[5] 重排与混排层 Rerank (8ms, 120 → 10 条)
   ├─ PRM Transformer 上下文重排
   ├─ 动态原生广告槽位混排 (PID 控速 + 首坑保护 + 最小间隔)
   └─ 硬规则滑窗打散 (作者/类目频控) + DPP 多样性微调 + UCB 探索坑位
   │
   ▼
总计 P99 耗时 ≈ 57ms（距离 80ms SLA 保留 23ms 高峰抖动缓冲）

```

**配套闭环数据飞轮**：客户端真实曝光/时长/互动埋点 → Kafka → Flink 实时Join 线上特征快照（Log-and-Wait

，彻底杜绝训推不一致）→ ① 一路送入分钟级在线学习 PS 更新热门/冷启 Embedding；② 一路落盘 HDFS

供天级全量重训与离线 A/B 评估。

② 一路落盘 HDFS 供天级全量重训与离线 A/B 评估。

### 第 26 课 搜广推算法工程师面试高频 10 问（含折叠精解）

本课精选大厂推荐、搜索、计算广告岗一面至终面最高频的 10 道硬核考题。

建议先合上参考答案自己口述一遍核心公式与工程权衡，再展开核对是否踩中了面试官的加分点。

#### 1. 含折叠精解：核心要点与使用条件

**点击展开精解**

全局 AUC 混排了不同用户的正负样本，模型只要学会区分高活用户（基线点击率高）和低活用户（基线点击率低），就能刷高全局 AUC，却没有提升单用户内部排序能力。 此外，数据穿越、负样本口径不一致或标题党高点击低完播也会导致离线虚高。 改进方案：

核心排序指标改用分用户加权 **GAUC** 与 **NDCG@K**，配合 **PCOC** 检查校准度，并严格检验特征时间戳防泄漏。

此外，数据穿越、负样本口径不一致或标题党高点击低完播也会导致离线虚高。

全局 AUC 混排了不同用户的正负样本，模型只要学会区分高活用户（基线点击率高）和低活用户（基线点击率低），就能刷高全局 AUC，却没有提升单用户内部排序能力。 此外，数据穿越、负样本口径不一致或标题党高点击低完播也会导致离线虚高。 改进方案：

核心排序指标改用分用户加权 **GAUC** 与 **NDCG@K**，配合 **PCOC** 检查校准度，并严格检验特征时间戳防泄漏。

#### 2. 问 2：双塔召回为什么不能直接用精排“曝光未点击”做负样本？In-Batch 负采样怎么纠偏？

**点击展开精解**

精排曝光过的物品已经是全库中高度相关的少数派，只用曝光未点击会让双塔遭遇严重的**样本选择偏差（SSB）**，没学会把海量不相关物品挡在门外。 正确做法是混合“全局随机负样本 + 少量中等难度负样本”。使用 In-Batch

负采样时，热门物品作为正样本频次高，因而被当成负样本打压的次数也极高，需采用 **LogQ 纠偏**：

训练时在 Softmax `logits` 减去 `log(Q(j))`，线上检索不加回； 同时用 mask 屏蔽 batch 内同用户/同物品的假负样本。

正确做法是混合“全局随机负样本 + 少量中等难度负样本”。

精排曝光过的物品已经是全库中高度相关的少数派，只用曝光未点击会让双塔遭遇严重的**样本选择偏差（SSB）**，没学会把海量不相关物品挡在门外。 正确做法是混合“全局随机负样本 + 少量中等难度负样本”。使用 In-Batch

负采样时，热门物品作为正样本频次高，因而被当成负样本打压的次数也极高，需采用 **LogQ 纠偏**：

训练时在 Softmax `logits` 减去 `log(Q(j))`，线上检索不加回； 同时用 mask 屏蔽 batch 内同用户/同物品的假负样本。

同时用 mask 屏蔽 batch 内同用户/同物品的假负样本。

#### 3. 问 3：DIN 为什么不做 Softmax 归一化？如果用户行为序列涨到 10,000 条怎么办？

**点击展开精解**

DIN 刻意取消 Softmax 是为了保留注意力权重之和，从而同时表达“历史行为和候选的相关度”以及“用户对该垂类兴趣的绝对强度”（例如用户看过 20 条球鞋和只看过 1 条

球鞋，归一化后权重之和都是 1，会丢失频次强度信息）。 面对万级超长序列直接算注意力会打爆线上耗时，标准方案是 **SIM/TWIN 两阶段检索**：

先用 GSU（类目硬匹配或轻量向量内积）筛出 Top-50 相关历史行为，再用 ESU 做完整 Target Attention。

DIN 刻意取消 Softmax 是为了保留注意力权重之和，从而同时表达“历史行为和候选的相关度”以及“用户对该垂类兴趣的绝对强度”（例如用户看过 20 条球鞋和只看过 1 条

球鞋，归一化后权重之和都是 1，会丢失频次强度信息）。 面对万级超长序列直接算注意力会打爆线上耗时，标准方案是 **SIM/TWIN 两阶段检索**：

先用 GSU（类目硬匹配或轻量向量内积）筛出 Top-50 相关历史行为，再用 ESU 做完整 Target Attention。

#### 4. 问 4：MMoE 相比 Shared-Bottom 解决了什么问题？PLE 又改进了什么？

**点击展开精解**

Shared-Bottom 所有任务硬共享底层参数，当目标之间存在冲突（如点击与高完播）时易产生**负迁移/跷跷板效应**。 MMoE 把底层拆为多个并行专家子网络，每个任务配独立门控动态组合专家，缓解了冲突。

但 MMoE 中所有专家仍是全局共享的，梯度依然存在隐性耦合； PLE 显式将专家划分为**任务专属专家**和**共享专家**，结合多层渐进提取（CGC），进一步根治复杂多任务跷跷板。

MMoE 把底层拆为多个并行专家子网络，每个任务配独立门控动态组合专家，缓解了冲突。

但 MMoE 中所有专家仍是全局共享的，梯度依然存在隐性耦合；Shared-Bottom 所有任务硬共享底层参数，当目标之间存在冲突（如点击与高完播）时易产生**负迁移/跷跷板效应**。 MMoE 把底层拆为多个并行专家子网络，每个任务配独立门控动态组合专家，缓解了冲突。

但 MMoE 中所有专家仍是全局共享的，梯度依然存在隐性耦合； PLE 显式将专家划分为**任务专属专家**和**共享专家**，结合多层渐进提取（CGC），进一步根治复杂多任务跷跷板。

#### 5. 问 5：ESMM 是如何同时解决 CVR 的样本选择偏差（SSB）和数据稀疏性（DS）的？

**点击展开精解**

传统 CVR 模型仅在已点击空间训练，却在全曝光空间推理，导致 SSB；且点击样本稀少导致 DS。

传统 CVR 模型仅在已点击空间训练，却在全曝光空间推理，导致 SSB；且点击样本稀少导致 DS。ESMM 利用概率恒等式 `pCTCVR = pCTR × pCVR`，同时训练 CTR 和 CTCVR 两个**全曝光空间**可见目标，不直接用标签监督 CVR 塔，而是让 CVR 塔作为隐变量接受梯度回传，并与 CTR 塔共享底层 Embedding 矩阵，从而一举缓解 SSB 与数据稀疏问题。

#### 6. 问 6：广告精排模型如果做负采样 1:10，不校准会出什么大事？怎么数学还原？

**点击展开精解**

负采样未纠偏会导致预估 `pCTR` 系统性严重高估。

负采样未纠偏会导致预估 `pCTR` 系统性严重高估。 由于广告排序和扣费公式

`eCPM = pCTR × pCVR × TargetCPA × 1000` 强依赖真实物理概率，虚高的 `pCTR` 会引发广告虚高竞价、挤占自然流、导致广告主超成本与平台赔付飙升。还原公式为：

`p_real = p ÷ (p + (1 - p) ÷ r)`（其中 `r=0.1` 为负样本保留率）； 上线后还需搭配分场景保序回归或温度缩放锁死 PCOC 在 0.98~1.02。

负采样未纠偏会导致预估 `pCTR` 系统性严重高估。 由于广告排序和扣费公式

`eCPM = pCTR × pCVR × TargetCPA × 1000` 强依赖真实物理概率，虚高的 `pCTR` 会引发广告虚高竞价、挤占自然流、导致广告主超成本与平台赔付飙升。还原公式为：

`p_real = p ÷ (p + (1 - p) ÷ r)`（其中 `r=0.1` 为负样本保留率）； 上线后还需搭配分场景保序回归或温度缩放锁死 PCOC 在 0.98~1.02。

上线后还需搭配分场景保序回归或温度缩放锁死 PCOC 在 0.98~1.02。

#### 7. 问 7：Swing 协同过滤相比传统 ItemCF 为什么能抗“热门噪音/哈利·波特问题”？

**点击展开精解**

传统 ItemCF 只统计共同点击用户数并用物品热度开方归一化，但异常活跃用户（如羊毛党、爬虫）和爆款通用品仍会导致无关商品被拉近。 Swing 深入考察共同用户对 `(u, v)` 之间**其他共同购买物品的交集大小**：

交集越小说明两用户不是随大流而是小众同好，权重 `1 ÷ (α + |I(u) ∩ I(v)|)` 越高，从而精准滤除热门噪音。

传统 ItemCF 只统计共同点击用户数并用物品热度开方归一化，但异常活跃用户（如羊毛党、爬虫）和爆款通用品仍会导致无关商品被拉近。 Swing 深入考察共同用户对 `(u, v)` 之间**其他共同购买物品的交集大小**：

交集越小说明两用户不是随大流而是小众同好，权重 `1 ÷ (α + |I(u) ∩ I(v)|)` 越高，从而精准滤除热门噪音。

#### 8. 问 8：计算广告中 GSP 和 VCG 竞价有什么区别？为什么工业界大多用 GSP？

**点击展开精解**

GSP（广义二价拍卖）赢家支付刚好超过下一名竞争者的最低必要费用（按 eCPM 反推）；VCG 则向赢家收取“因他的存在给其他所有竞争者造成的总社会福利损失”。

GSP（广义二价拍卖）赢家支付刚好超过下一名竞争者的最低必要费用（按 eCPM 反推）；VCG 则向赢家收取“因他的存在给其他所有竞争者造成的总社会福利损失”。 虽然 VCG 在理论上具备激励相容性（如实报价是唯一最优策略），但计费逻辑晦涩、难以向广告主透明解释对账单，且在特定情形下平台收益反而可能低于 GSP，因此工业界广泛采用 GSP。

#### 9. 问 9：如何从 0 解决“离线指标很好，上线后效果暴跌”的训推不一致问题？

**点击展开精解**

核心定位方法是开启 **1% 线上特征快照落盘**，按 RequestID 与离线 Hive 训练特征逐字段做 Diff，重点排查缺失值默认值（0 vs -1 vs 均值）、连续特征分桶边界、哈希函数（严禁用随机盐 `hash()`）及实时特征更新延迟。 根治方案是落地 **Log-and-Wait** 架

构：训练直接消费线上推理时刻保存的特征快照，并与线上共用同一套 C++/Rust 特征计算算子库。

核心定位方法是开启 **1% 线上特征快照落盘**，按 RequestID 与离线 Hive 训练特征逐字段做 Diff，重点排查缺失值默认值（0 vs -1 vs 均值）、连续特征分桶边界、哈希函数（严禁用随机盐 `hash()`）及实时特征更新延迟。 根治方案是落地 **Log-and-Wait** 架

构：训练直接消费线上推理时刻保存的特征快照，并与线上共用同一套 C++/Rust 特征计算算子库。

#### 10. 问 10：如何看待生成式推荐（OneRec / HSTU）对传统四层漏斗的替代前景？

**点击展开精解**

生成式推荐通过 RQ-VAE Semantic ID 将物品语义离散化，再用类似 LLM 的自回归架构直接生成推荐序列，打破了漏斗层间信息损耗，在学术与部分大厂验证了推荐领域的 Scaling Law。但工程全面替代仍面临三大硬约束：

在线自回归推理延迟与 GPU 成本远高于 ANN+轻量精排、分钟级流式增量更新难度大、广告竞价/保量/强校准等商业硬规则难以在纯端到端生成中精准控制。 当前最务实的工业路线是用多模态/LLM 强化语义与

冷启，在重排或垂类场景渐进式灰度生成式方案。

生成式推荐通过 RQ-VAE Semantic ID 将物品语义离散化，再用类似 LLM 的自回归架构直接生成推荐序列，打破了漏斗层间信息损耗，在学术与部分大厂验证了推荐领域的 Scaling Law。但工程全面替代仍面临三大硬约束：

在线自回归推理延迟与 GPU 成本远高于 ANN+轻量精排、分钟级流式增量更新难度大、广告竞价/保量/强校准等商业硬规则难以在纯端到端生成中精准控制。 当前最务实的工业路线是用多模态/LLM 强化语义与

冷启，在重排或垂类场景渐进式灰度生成式方案。

当前最务实的工业路线是用多模态/LLM 强化语义与冷启，在重排或垂类场景渐进式灰度生成式方案。

---

#### 11. 毕业最小交付

用公开书目元数据，不含个人借阅。

先做热门、内容相似和协同过滤基线，按用户分组切分，不随机拆同一用户交互；报告 Recall@K、NDCG、覆盖率和冷启动表现，再在本地纸面/模拟界面比较相关性与多样性。

用公开书目元数据，不含个人借阅。 先做热门、内容相似和协同过滤基线，按用户分组切分，不随机拆同一用户交互； 报告 Recall@K、NDCG、覆盖率和冷启动表现，再在本地纸面/模拟界面比较相关性与多样性。

核对材料包括召回/排序分阶段、日志负反馈、位置偏差、曝光与同质化、流行度集中、受保护属性的不公平、隐私同意与人工关闭入口； 不能只优化点击，也不为商业收入隐藏广告标识或用感情脆弱性定向，线上效果需真正实验而非离线分数。

不能只优化点击，也不为商业收入隐藏广告标识或用感情脆弱性定向，线上效果需真正实验而非离线分数。
