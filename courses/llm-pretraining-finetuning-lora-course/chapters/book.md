# 大模型预训练数据工程与高效微调（PEFT / LoRA / QLoRA）实战精通（32 课 + 3 附录）


> **数据版权、安全与合规边界**：真实生产环境的大模型训练严禁无边界抓取与盲目开跑。在执行任何预训练、继续预训练或微调任务前，必须严格落实五条底线：（1）**语料版权与授权合规**：仅使用开源合规语料、企业自有资产或获明确商业授权的数据集，记录数据来源谱系与协议（CC-BY、Apache-2.0、MIT 等），严禁训练盗版书籍、受版权保护的付费内容或违反站点条款的数据；（2）**训练前 PII 与机密脱敏**：强制扫描并脱敏姓名、身份证号、手机号、邮箱、银行卡号、病历编号以及 API Key、私钥、内网地址，避免模型记忆并泄露敏感信息；（3）**开源权重许可证核验**：商用前逐字核对模型卡协议（如 Apache-2.0 与 MIT 允许自由商用修改，Llama Community License 附带月活与命名约束，Gemma Terms 有特定用途限制）；（4）**评测基准防污染诚信**：必须对训练集执行基准去污染（Decontamination），严禁把测试集题库混入训练语料制造虚假高分；（5）**安全对齐底线**：严禁以“去审查（abliteration）”“移除安全护栏”为目标进行恶意微调，所有上线模型必须通过安全拒答与有害输出回归验证。

## 阶段一：零基础——微调选型、显存算账与算力预算（第 1–6 课）

### 第 1 课 `【零基础必修】` 课程全景与参数工具：从语料到上线的一张路线图
#### 核心内容

**一句话：课程全景与参数工具：从语料到上线的一张路线图。**

- 很多团队启动大模型项目时，第一句话往往是：“我们把公司文档打包，明天给 7B 模型微调一下吧。 ”结果烧掉几万元云 GPU 账单后，发现模型既背不住最新的业务政策，又忘了原本流畅的中文表达，甚至连 JSON 格式都经常闭合失败。
- 真正的大模型训练工程不是“调包炼丹”，而是一套**数据工程主导、显存算账先行、评测闭环兜底**的系统工程。

在正式进入代码之前，你需要建立一张完整的全景认知图。本课程用 5 个递进阶段、32 课和 3 个速查附录，按五阶段拆解大模型训练与微调链路：

1. **阶段一（第 1–6 课）解决“值不值得训、要花多少钱”**：学会用决策矩阵区分 Prompt / RAG（先查本地资料再让大模型作答） / CPT / SFT / RL，精确核算权重、梯度、优化器状态与激活值显存，读懂模型卡与商用许可证，做出理性的硬件预算。
2. **阶段二（第 7–13 课）解决“海量原始语料怎么变成高信噪比 Token”**：打通网页提取、启发式过滤、MinHash LSH 模糊去重、模型打分（KenLM / FineWeb-Edu）、Tokenizer 压缩率分析与安全扩表、多域配比退火（Annealing），以及 Dense 与稀疏 MoE 架构的本质差异。
3. **阶段三（第 14–20 课）解决“SFT 指令数据怎么做得又少又准”**：理解 LIMA 原则（为什么 1,000 条黄金数据胜过 10 万条噪声），掌握 Chat Template 与 Loss Masking 细节，用 FlashAttention 块对角掩码实现安全 Sequence Packing，掌握合成数据验证、防污染检测及多轮工具调用 JSONL 校验。
4. **阶段四（第 21–26 课）解决“高效微调怎么稳准狠地跑起来”**：从矩阵低秩分解推导 LoRA 与 rsLoRA/DoRA，剖析 QLoRA 的 4-bit NF4 与双重量化省显存机制，落地 LLaMA-Factory / TRL / Unsloth 的 YAML 流水线，制定学习率、Epoch 与灾难性遗忘回放策略。
5. **阶段五（第 27–32 课）解决“怎么无损合入、严谨评测与高并发上线”**：避开 QLoRA 反量化合并陷阱，搭建领域与通用回归双评测门禁，用 vLLM / SGLang 单底座热切换数十个租户 LoRA，排查典型训练与部署事故，最后完成端到端实战项目与 10 道高频算法面试题。

- 下方工具可辅助测算与排障。
- 建议你现在就动手试三件事：在**标签 1**把模型切到 `8B`，对比 `Full SFT`、`LoRA` 和 `QLoRA` 的峰值显存与优化器占比；在**标签 2**拖动 Token 总量滑块，观察 `7B` 模型在 Chinchilla 最优比（20×N）与现代过训练比（1000×N）之间的算力与天数差距；在**标签 3**提前浏览 6 个上线前最高频的微调翻车症状。

<!-- WIDGET:llm_finetune_lab -->

为了让后续每一课的实操可复现，建议你提前在开发机或云端容器准备好基础环境（如无 GPU，前 3 阶段的数据处理脚本均可在纯 CPU 上直接跑通）：

```bash
# 推荐 Python 3.11 + PyTorch 2.4+ (CUDA 12.1/12.4) 基础环境
pip install -U torch transformers datasets accelerate peft bitsandbytes
pip install -U datasketch xxhash fasttext-wheel tiktoken
# 训练框架（阶段四使用，可按需安装）
pip install -U trl llamafactory unsloth
```

#### 核查与边界

**本课自检**：你已经能说出本课程与后训练对齐课程（DPO/GRPO）的边界，并用工具测算出 8B 全参微调与 QLoRA 微调的显存量级差异。记住一个贯穿全课的直觉：**算力决定训练速度，显存决定能不能跑起来，而数据质量决定模型上限。**
### 第 2 课 `【零基础必修】` 到底要不要微调？Prompt、RAG、CPT、SFT 与 RL 决策矩阵
#### 核心内容

**一句话：在工程一线，超过 60% 声称“需要微调”的需求，并不需要微调。**

在工程一线，超过 **60%** 声称“需要微调”的需求，并不需要微调。盲目微调不仅昂贵，而且会带来知识固化、格式退化、升级底座时必须重训等长期维护债务。动手之前，你必须先回答一个灵魂问题：**你想改变的是模型的“实时知识”、“输出风格/格式”，还是“领域深层语言分布与推理习惯”？**

我们把企业中最常见的五种定制手段放在同一张决策矩阵里横评：

| 维度 | Prompt 工程 | RAG 检索增强 | 继续预训练 (CPT) | 指令微调 (SFT / LoRA) | 偏好对齐 (RL / DPO) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **核心作用** | 明确任务指令与少样本示范 | 外挂最新、可溯源的动态知识 | 注入大规模领域术语、语法、代码库分布 | 固定输出格式、语气、工具调用协议与任务流程 | 抑制幻觉、提升推理上限与人类偏好排序 |
| **知识更新频率** | 实时改 Prompt | 实时增删向量库 | 极低（按季度/半年） | 低（按周/月） | 低（随版本迭代） |
| **可溯源与可撤回** | 极强 | 极强（按文档撤权） | 极弱（融进权重难擦除） | 弱 | 弱 |
| **典型数据量级** | 0–10 条示例 | 100–百万级文档切片 | 1B–200B Tokens 无标注语料 | 500–50,000 条高质量问答对 | 2,000–100,000 对偏好/可验证题 |
| **典型单次成本** | 几乎为 0 | 低（Embedding + 存储） | 高（多卡数天到数周） | 中低（单卡几小时到几天） | 中高（多轮采样与打分） |
| **最容易踩的坑** | 长提示词稀释注意力、Token 贵 | 召回率低、切片断裂 | 灾难性遗忘通用能力 | 用 SFT 硬背频繁变化的事实 | 奖励黑客（Reward Hacking） |

工程选型有一条黄金法则：**先 Prompt 摸清下限，再 RAG 解决事实与权限，最后才上微调解决“Prompt + RAG 依然稳不住的行为”。** 具体到下面四类典型信号，才是微调真正该出场的时刻：

- **信号 A：Prompt 已经写到 3,000 Token 仍偶发漏字段**。例如医疗病历结构化抽取、金融合同多层级 JSON 解析。把规则内化进 LoRA 权重后，既能把系统提示词从 3,000 Token 压缩到 100 Token（推理成本立降 80%+），又能把合法 JSON 率从 91% 推高到 99.5%。
- **信号 B：领域行话/低资源语言/私有 DSL 代码底座压根没见过**。比如某种冷门芯片汇编、企业自研查询语言、古籍方言。这时 RAG 也救不了“读不懂语法”，需要先做轻量 CPT 注入语言分布，再接 SFT。
- **信号 C：必须把 70B/强闭源模型的行为蒸馏到 7B/3B 小模型上**。端侧部署、高并发客服路由、毫秒级延迟分类场景，往往先用强模型配合校验器产出黄金轨迹，再对小模型做 SFT 实现“降维提速”。
- **信号 D：特定风格与多步工具调用协议的稳定性要求极高**。比如严格遵循公司内部 40 个函数签名的编排器，微调可以大幅降低参数幻觉率。

相反，如果业务方说的是“我们要把每天更新的产品价格表微调进模型，保证不查库也能答准”，请立刻叫停。神经网络权重是**概率压缩**而不是**键值数据库**：你把 10,000 条商品价格训进去，不仅下周涨价后模型会固执地报旧价，而且训练还会诱发跨商品串价幻觉。这类需求 100% 属于 **RAG + 数据库工具调用**。

```python
def decide_customization_route(req: dict) -> str:
    """企业级微调立项快速决策树"""
    if req["fact_updates_weekly"] or req["needs_citation_or_acl"]:
        return "RAG (+ Function Calling) —— 禁止用微调硬背动态事实"
    if req["unseen_language_or_dsl"] and req["unlabeled_tokens_b"] >= 0.5:
        return "CPT (注入领域分布) -> SFT (激活指令遵循)"
    if req["prompt_tokens"] > 1500 or req["strict_format_fail_rate"] > 0.05:
        if req["golden_sft_samples"] >= 500:
            return "SFT / LoRA (固定格式、压缩 Prompt、蒸馏小模型)"
        return "先用强模型+人工审核攒够 >= 500 条黄金样本再开跑"
    if req["has_verifiable_reward_or_preference_pairs"]:
        return "转入后训练对齐 (DPO / GRPO)"
    return "继续优化 Prompt 与 Few-shot 示例，暂不微调"
```

#### 核查与边界

**本课自检**：面对“让模型背诵 2026 年最新员工报销制度”和“把 2,500 Token 的复杂 SQL 规范内化进 8B 模型以降低首字延迟”这两个需求，你应当分别给出什么技术路线？答案很清晰：前者用 RAG + 权限过滤，后者用 LoRA SFT。
### 第 3 课 `【零基础必修】` 现代大模型四阶段训练流水线：Pretrain、Mid-train、SFT 与对齐
#### 核心内容

**一句话：Pretrain、Mid-train、SFT 与对齐。**

- 初学者最容易混淆的概念之一，是以为一个能流畅聊天的开源模型只是“喂了海量网页，再喂了点问答”。 事实上，现代旗舰开源模型（如 Llama-3.1、Qwen2.5、DeepSeek-V3）普遍经历了**四阶段接力训练**。 每一阶段的损失函数、数据形态、学习率策略和目标能力截然不同；选错起点模型，后续微调事倍功半。

我们按时间顺序拆解这四个阶段：

1. **阶段一：Pretraining（大规模预训练）**
   - **目标**：通过“预测下一个 Token”（Causal Language Modeling / Next-Token Prediction）交叉熵损失，把世界知识、语法逻辑、代码结构与基础推理模式压缩进参数。
   - **数据**：数万亿到十几万亿 Token 的清洗后网页、书籍、论文、代码、百科。例如 Qwen2.5 使用约 18T Tokens，Llama-3 约 15T Tokens。
   - **形态**：纯文本文档拼接，使用 `<|end_of_text|>` 分隔，没有对话角色概念。此时的产物称为 **Base 模型（基座模型）**，你问它“法国首都是哪里？”，它可能会顺着续写成“英国首都是哪里？德国首都是哪里？”。
   - **学习率**：相对较高（如 1.5e-4 至 3e-4，随规模增大而降低），配合长周期 Cosine 衰减。

2. **阶段二：Mid-training / Long-Context Extension（中期训练与长上下文退火）**
   - **目标**：这是近两年各大实验室拉开差距的秘密武器。在预训练尾声或紧接预训练之后，把噪声网页比例骤降，切换到**极高密度优质语料**（精选教科书、数学推导、高质量代码库、合成长文档），并逐步将上下文窗口从 `4k/8k` 扩展到 `32k/128k`（通过调整 RoPE 的 base 频率如 ABF / YaRN）。
   - **工程意义**：研究反复证实，在低学习率退火（Annealing / Cooldown）阶段喂入 5%–10% 的顶尖质量数据，带来的基准涨点远超前期多烧 20% 普通网页。企业自己的**继续预训练（CPT）**在机理上最接近这一阶段。

3. **阶段三：SFT（Supervised Fine-Tuning，有监督指令微调）**
   - **目标**：激活基座模型已经学到的潜能，教会它“听懂 User 指令、遵守 System 约束、按 Assistant 格式清晰回答、在恰当时机输出 EOS 停止符”。
   - **关键差异**：虽然底层依然是交叉熵损失，但**只对 Assistant 回复部分的 Token 计算 Loss**（System 和 User 部分标签设为 `-100` 被屏蔽）。数据形态从纯文本文档变成带 Chat Template 的多轮消息。
   - **数据量级**：通常在数万到数百万条高质量指令对（对于垂直企业任务，往往只需 1,000–20,000 条）。

4. **阶段四：Post-training Alignment（后训练偏好对齐）**
   - **目标**：消除“看起来对但实际敷衍/胡说”的问题，提升复杂数学/代码推理能力与安全边界。常用方法包括 DPO、RLHF（PPO）以及面向可验证任务的 GRPO/RLVR。本课程在第 3 阶段结束交付高质量 SFT 底座与 LoRA 适配器，阶段四详见姊妹课程《大模型后训练对齐》。

```text
[海量网页/代码/书籍 15T Tokens]
        │  阶段一: Pretrain (Next-Token Loss, 较高 LR)
        ▼
   Base 模型 (懂知识/会续写，但不懂对话边界)
        │  阶段二: Mid-train / Annealing / Long-Context (精选数据 + RoPE 扩窗)
        ▼
   增强 Base / 企业 CPT 模型 (领域术语与长窗口就位)
        │  阶段三: SFT / LoRA (仅 Assistant Token 算 Loss, 含 EOS)
        ▼
   Instruct / SFT 模型 (会对话、守格式、调工具)
        │  阶段四: Post-train Alignment (DPO / PPO / GRPO —— 另一门课详解)
        ▼
   生产级旗舰对话/推理模型
```

- **实战选起点口诀**：如果你只有 2,000 条业务客服或格式抽取指令，**优先从官方 Instruct 模型出发做低学习率 LoRA**，它已经具备极强的指令理解与安全底线，你只需“微调风格和协议”；如果你有数百万条高质量多领域指令，或要做重度领域改写与继续预训练（CPT），则必须从 **Base 模型**出发，避免被原 Instruct 模板偏置锁死。

#### 核查与边界

**本课自检**：为什么给 Base 模型做完 500 条垂直领域 CPT 语料后，它还是不能直接当聊天机器人上线？因为 CPT 阶段没有引入 Chat Template 与“仅 Assistant 算 Loss + EOS 终止”的对话边界，必须再衔接一轮 SFT 才能安全对外服务。
### 第 4 课 `【核心必学】` 训练显存解剖课：权重、梯度、优化器状态与激活值精算
#### 核心内容

**一句话：训练显存解剖课：权重、梯度、优化器状态与激活值精算。**

- 新手跑微调最崩溃的瞬间，莫过于兴冲冲租了张 24GB RTX 4090，以为“7B 模型半精度才 14GB，剩 10GB 足够训练了吧？ ”——结果代码刚跑进第一步反向传播，立刻炸出刺眼的 `CUDA out of memory`。 为什么 **推理 14GB 的 7B 模型，全参训练需要超过 112GB 显存**？
- 因为训练时的显存由五大块构成，权重往往只是最小的一角。

设模型参数量为 **N**（单位：个，如 7B 即 N = 7 × 10⁹），以主流 **BF16 混合精度训练 + AdamW 优化器**为例，逐字节算账：

1. **模型权重（Model Weights）**：BF16 每个参数占 2 字节，即 `2N` 字节。对 7B 模型约 **14 GB**。
2. **梯度（Gradients）**：每个可训练参数需要存储一份同形状梯度，BF16 下为 `2N` 字节（部分实现存 FP32 则为 `4N`）。对 7B 全参约 **14 GB**。
3. **优化器状态（Optimizer States）**：这是全参训练最大的“显存吞噬者”！标准的混合精度 AdamW 必须维护三份 **FP32（4 字节）** 副本：一份主权重副本（FP32 Master Weights，防止 BF16 微小更新下溢归零）、一份一阶动量 `m`、一份二阶动量 `v`。合计 `(4 + 4 + 4)N = 12N` 字节！对 7B 全参高达 **84 GB**。
   - **仅静态显存（不含激活值）就高达：`2N + 2N + 12N = 16N` 字节！** 对 7B 是 112 GB，对 8B 是 128 GB，对 70B 达 1,120 GB。
4. **激活值（Activations）**：前向传播时为计算反向梯度而缓存的中间张量，与 **单卡 Micro-Batch Size (B) × 序列长度 (L) × 层数 (num_layers) × 隐藏维度 (H)** 强相关。不开启梯度检查点（Gradient Checkpointing）时，注意力矩阵和 MLP 中间结果会把显存撑爆；开启后只存每层入口激活并在反向时重算，可将激活显存压缩 60%–80%，仅多付出约 20%–30% 的计算时间。
5. **输出 Logits 与 CUDA/PyTorch 上下文开销**：这一项在现代大词表模型上极易被忽略！Qwen2.5 词表 `V ≈ 152,064`、Llama-3 词表 `V ≈ 128,256`。若不做切块交叉熵（Chunked Cross-Entropy / Liger Kernel），单步 FP32 Logits 张量大小高达 `B × L × V × 4 字节`：当 `B = 2, L = 8192, V = 152064` 时，光这一张矩阵就吃掉 **9.96 GB** 显存！此外 PyTorch CUDA Context 与通信缓冲区常驻约 1–2.5 GB。

把三种主流微调范式的**静态显存公式**摆在一张表里，对比如下（以 8B 模型、LoRA all-linear rank=16 约 42M 可训练参数为例）：

| 方案 | 权重显存 | 梯度显存 | 优化器状态显存 | 静态总计（8B 示例） | 相比全参节省 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Full SFT (BF16+AdamW)** | `2N` (16 GB) | `2N` (16 GB) | `12N` (96 GB) | **~128 GB** | 1× (基准) |
| **LoRA (BF16, r=16)** | `2N + 2n` (16.1 GB) | `2n` (0.08 GB) | `12n` (0.5 GB) | **~16.7 GB** | 省 **87%** |
| **QLoRA (NF4+DQ, r=16)** | `0.55N + 2n` (4.5 GB) | `2n` (0.08 GB) | `8n` (0.3 GB) | **~4.9 GB** | 省 **96%** |

其中 `n` 为 LoRA 可训练参数量（通常仅为 `N` 的 0.2%–1.5%）。这就是为什么 QLoRA 能让**单张 24GB 消费级显卡微调 32B 甚至在极限设置下触碰 70B 模型**。

你可以直接运行下面这段 Python 核算函数，在立项前精确估算任意模型的显存水位：

```python
def estimate_static_vram_gb(params_b: float, method: str, lora_ratio: float = 0.005) -> dict:
    """精确估算权重/梯度/优化器静态显存 (GB, 十进制与二进制近似按 1B = 1GB 口径)"""
    n = params_b * lora_ratio
    if method == "full":
        w, g, o = 2.0 * params_b, 2.0 * params_b, 12.0 * params_b
    elif method == "lora":
        w, g, o = 2.0 * params_b + 2.0 * n, 2.0 * n, 12.0 * n
    elif method == "qlora":
        w, g, o = 0.56 * params_b + 2.0 * n, 2.0 * n, 8.0 * n
    else:
        raise ValueError(f"Unknown method: {method}")
    return {"weights_gb": round(w, 2), "grads_gb": round(g, 2), "optim_gb": round(o, 2), "static_total_gb": round(w + g + o, 2)}

print("8B Full :", estimate_static_vram_gb(8, "full"))
print("8B LoRA :", estimate_static_vram_gb(8, "lora", 0.0052))
print("8B QLoRA:", estimate_static_vram_gb(8, "qlora", 0.0052))
```

- **本课自检**：请心算 14B 模型做 BF16 全参微调（AdamW）时的纯静态显存（不含激活值与 logits）。
#### 核查与边界

- `14 × 16 = 224 GB`，因此至少需要 4×80GB A100/H100 节点配合 ZeRO-3 才能稳妥运行；若改用 QLoRA，静态显存立刻降到约 8.5 GB，单张 24GB RTX 4090 就能轻松开跑。
### 第 5 课 `【零基础必修】` 读懂模型卡与开源许可证：Base vs Instruct 与商用合规
#### 核心内容

**一句话：下载开源权重绝不是“哪家榜单分高就拉哪家”。**

下载开源权重绝不是“哪家榜单分高就拉哪家”。在企业生产环境里，因为选错变体或忽略许可证条款，往往会导致整条微调流水线被迫推倒重来，甚至面临法务合规风险。拿到任何一个 HuggingFace / ModelScope 模型仓库时，养成按以下四步“体检”的习惯：

1. **辨别权重类型后缀**：
   - `Base` / 无后缀（如 `Qwen2.5-7B`、`Meta-Llama-3.1-8B`）：纯预训练基座，未经历指令微调。适合 CPT、大规模 SFT 与从头定制对话风格。
   - `Instruct` / `Chat` / `it`（如 `Qwen2.5-7B-Instruct`、`gemma-2-9b-it`）：已完成 SFT 与偏好对齐。适合小样本垂直领域 LoRA、格式微调与快速业务验证。
   - `FP8` / `AWQ` / `GPTQ` / `GGUF`：已完成推理量化压缩。**警惕！这些推理量化格式通常不能直接用来做标准 LoRA 训练**（特别是 GGUF/AWQ 的反向传播不支持或极不稳定）。训练请始终下载原始 `BF16` 权重（QLoRA 会在加载时现场用 bitsandbytes 转为 NF4）。
2. **核查开源商用许可证（极其关键）**：
   - **Apache-2.0**（如 Qwen2.5 多数尺寸、Mistral-7B-v0.3、DeepSeek-V3/R1 衍生系等部分模型，具体以当版本 LICENSE 文件为准）：企业最友好。允许自由商用、修改、微调和闭源分发，只需保留原版权声明与许可证文本。
   - **MIT**（如部分 DeepSeek-R1 蒸馏系列、Phi-4 等）：同样宽松，几乎无商业限制。
   - **Llama Community License**（Meta Llama-3.x 系列）：允许大多数公司商用，但有三条硬约束：① 产品发布时若月活用户（MAU）超过 **7 亿**需向 Meta 单独申请授权；② 衍生模型命名与文档必须显式注明 `"Built with Llama"`；③ 遵守其 Acceptable Use Policy（禁止恶意用途）。
   - **Gemma Terms of Use**（Google Gemma 系列）：允许商用，但附带较严格的使用政策与向下游传递限制条款。
   - **CC-BY-NC-4.0 / Research-Only**：带 **NC（Non-Commercial）** 的模型权重**严禁任何直接或间接商业部署**，甚至不得用其输出去“蒸馏”你的商用模型！
3. **检查 `config.json` 与 `tokenizer_config.json` 关键字段**：确认 `torch_dtype` 是 `bfloat16` 还是 `float16`、`max_position_embeddings` 原生上下文长度、`vocab_size` 词表大小（关系到 logits 显存），以及是否存在 `chat_template` 和独立的 `pad_token`。
4. **阅读 `generation_config.json` 的终止符配置**：有些模型（如 Llama-3.1-Instruct）的 `eos_token_id` 是一个**数组** `[128001, 128008, 128009]`（分别代表 `<|end_of_text|>`, `<|eom_id|>`, `<|eot_id|>`）。如果训练或推理脚本只读了单个标量，就会引发经典的“停不下来”故障。

```bash
# 下载前用 HF CLI 仅拉取元信息文件做快速体检（不下载动辄几十 GB 的 safetensors）
huggingface-cli download Qwen/Qwen2.5-7B-Instruct \
  config.json tokenizer_config.json generation_config.json LICENSE README.md \
  --local-dir ./model_card_check
```

**合规铁律**：无论用哪个开源模型做微调，在公司内部模型台账中必须同时登记五项信息：**原始模型仓 ID + Commit SHA、许可证类型、训练语料来源清单、PII 脱敏检查报告、上线前安全回归测试结果**。这五项齐全，项目才能经得起法务审计和监管抽查。

- **本课自检**：某团队想做商用客服 SaaS，看到一个榜单第一的模型挂着 `CC-BY-NC-4.0` 协议，打算“先用它生成 5 万条完美问答，再拿这 5 万条数据去微调 Apache-2.0 的小模型”。 这合规吗？
#### 核查与边界

- **不合规**——多数 NC 或闭源协议（及模型服务条款）明确限制使用其受限输出训练竞争或商业替代模型，务必从源头选择合规模型与数据。
### 第 6 课 `【零基础必修】` 硬件选型与云 GPU 预算：单卡 24G/48G/80G 到多卡节点
#### 核心内容

**一句话：硬件选型与云 GPU 预算：单卡 24G/48G/80G 到多卡节点。**

选算力最忌讳两个极端：一是贪便宜租了消费级显卡强跑不支持的规模，结果一天报错 OOM 十次，浪费的工程师人工远超卡费；二是盲目开 8×H100 跑一个 2,000 条样本的 7B LoRA，GPU 利用率不到 15%，白白把预算烧在空闲显存上。

我们先用一张实战速查表建立**“任务规模 → 推荐显卡 → 通信要求”**的肌肉记忆：

| 任务类型 | 模型规模 | 推荐最小硬件 | 通信互联需求 | 单次训练参考耗时 |
| :--- | :--- | :--- | :--- | :--- |
| **QLoRA SFT 验证 (2k–10k 条)** | 1.5B–8B | 1 × RTX 4090 (24GB) | 无需多卡 | 20 分钟 – 2 小时 |
| **LoRA SFT 生产 (10k–50k 条)** | 7B–14B | 1 × L40S/A6000 (48GB) 或 1 × A100/H100 (80GB) | 无需多卡 | 1 – 6 小时 |
| **QLoRA SFT (长上下文 8k+)** | 32B | 1 × A100/H100 (80GB) | 无需多卡 | 3 – 12 小时 |
| **Full SFT 全参微调** | 7B–8B | 4–8 × A100/H100 (80GB) + ZeRO-3/FSDP | **建议配置 NVLink** | 2 – 10 小时 |
| **Full SFT 全参 / 重度 CPT** | 32B–70B | 16–64 × H100/H800 (80GB) + FSDP/Megatron | **必须 NVLink + IB/RoCE** | 数天 – 数周 |

**云 GPU 选卡时必看的三项隐性指标**（不要只盯着显存 GB 数）：

1. **BF16 原生支持与显存带宽**：RTX 3090/4090（Ampere/Ada）与 A100/H100/L40S 均原生支持 **BF16**，动态范围与 FP32 一致，几乎告别了 FP16 常见的 GradScaler 溢出 NaN。而老旧的 V100 / T4 **不支持原生 BF16 且不支持 FlashAttention-2**，同样跑 7B 微调，实测吞吐可能慢 3–5 倍，算下来每百万 Token 反而更贵。
2. **卡间互联带宽（PCIe vs NVLink）**：单卡 LoRA 根本不关心互联；但只要进入多卡 Full SFT（ZeRO-3 / FSDP），每一步都要高频执行 All-Gather 与 Reduce-Scatter 同步几十 GB 参数。PCIe 4.0 x16 双向约 64 GB/s，而 H100 SXM NVLink 高达 **900 GB/s**，差距 14 倍！租多卡全参机器时，优先选 **SXM 版本（自带 NVLink）** 而非廉价 PCIe 多卡拼装机。
3. **存储 IOPS 与网络盘延迟**：预训练和大规模 CPT 动辄读取上百 GB Parquet/Arrow 分片，务必把数据放到本地 NVMe SSD 盘而不是远程低速对象存储挂载盘，否则 GPU 会一直停在 0% 等待数据加载（DataLoader 瓶颈）。

- **预算估算公式**：用第 1 课工具的 `Chinchilla` 标签算完理想耗时后，实际立项预算请乘以 **1.5×–2.0× 安全系数**，用来覆盖数据消融实验、超参对比、评测回滚和偶发机器掉卡重启。
- 例如：计划把 7B 模型做 50B Tokens 的垂直领域继续预训练（CPT），理想算力 `C = 6 × 7×10⁹ × 50×10⁹ = 2.1 × 10²¹ FLOPs`。 在 8 张 H100 SXM（单卡 989 TFLOPS，MFU 42%）上：

```text
单卡有效吞吐 = 989 × 0.42 ≈ 415.4 TFLOPS
8 卡总有效吞吐 = 415.4 × 8 ≈ 3,323 TFLOPS (3.323 × 10¹⁵ FLOPs/s)
理论训练时长 = (2.1 × 10²¹) / (3.323 × 10¹⁵) ≈ 631,960 秒 ≈ 175.5 小时 ≈ 7.3 天
```

这就是为什么要先算账再买卡：7.3 天 × 8 卡 = 1,404 卡时。如果老板以为“买两张 4090 跑一个周末就能完成 50B Tokens CPT”，你只需亮出这份算账表，就能在 30 秒内避免一次注定失败的排期灾难。

#### 核查与边界

**本课自检**：做多卡 70B 全参微调时，为什么宁愿选价格贵 30% 的 8×H100 SXM 节点，也不选便宜的 8×PCIe 拼装机？答案是 ZeRO-3 / FSDP 通信受限于卡间带宽，NVLink 的 900 GB/s 能把 MFU 从不到 20% 拉升到 40%+，综合总账反而更省钱。
## 阶段二：入门——预训练语料工程、去重、Tokenizer 与 MoE 架构（第 7–13 课）

### 第 7 课 `【核心必学】` 预训练与继续预训练（CPT）数据流水线全景
#### 核心内容

**一句话：预训练与继续预训练（CPT）数据流水线全景。**

- 所有顶尖开源实验室（Meta Llama、Qwen、DeepSeek、HuggingFace FineWeb）在技术报告里都达成了一个共识：**预训练和继续预训练（CPT）的胜负手，80% 在数据流水线，20% 才在模型超参。** 把 100 TB 原始 CommonCrawl 网页或者企业累积十年的 PDF/Wiki/代码库直接塞给模型，只会得到一个充满导航栏碎片、SEO 垃圾、重复版权声明和隐私泄露的劣质底座。

一条工业级的预训练/CPT 数据清洗流水线，必须按“**低成本粗筛在前、高成本精筛在后**”的漏斗结构编排。原因很简单：CPU 正则过滤每秒能处理数万篇文档，而 GPU 语义分类器或 Embedding 去重成本高出两个数量级，绝不能把贵重算力浪费在明显是乱码或垃圾广告的页面上。

> 🖼️ **配图占位（P-446）**：`assets/illustrations/llm-pretraining-finetuning-lora-course/01-pretrain-data-dedup-pipeline.webp`（16:9）—— 预训练原始语料经质量过滤、MinHash 去重、隐私脱敏与多域配比流水线图。

标准七级漏斗通常长这样（右边括号为典型保留率，最终 100 TB 原始网页往往只留下 3%–12% 的黄金 Token）：

1. **原始采集与文本提取（100% → 40%）**：从 WARC 网页归档、PDF、Markdown、代码仓中剔除 HTML 标签、JS/CSS、页眉页脚与菜单，尽量保留段落层级、代码块和数学公式。
2. **URL 黑名单与语种识别（40% → 25%）**：拦截已知成人/赌博/爬虫农场域名，用 FastText `lid.176` 识别目标语种并设定置信度阈值（如中文/英文 ≥ 0.65）。
3. **启发式质量过滤（25% → 12%）**：按文档长度、标点率、平均行长、停用词占比、n-gram 重复率批量清除 SEO 堆词、乱码和空壳页面。
4. **隐私与机密脱敏（12% → 12%）**：正则 + NER 掩盖邮箱、手机号、身份证号、API Key、JWT（自带签名的电子通行证令牌） Token，并在命中高危凭据时直接整篇丢弃或替换占位符。
5. **精确与模糊去重（12% → 5%）**：先做 URL / 规范化文本 SHA-256 精确去重，再跑 MinHash LSH 文档级模糊去重，彻底压制“同一篇新闻被 500 个镜像站转载”导致的死记硬背。
6. **模型打分精筛（5% → 2.5%）**：用 KenLM 困惑度筛选流畅度，用 FastText / FineWeb-Edu 教育价值分类器挑选知识密度高、推理链清晰的优质文本。
7. **基准防污染与多域配比打包（2.5% → 最终训练集）**：与评测基准做 n-gram 去污染，按“网页 + 百科 + 论文 + 代码 + 数学”目标配比混合，再经 Tokenizer 编码切块为二进制分片（`.bin` / `.idx` 或 Parquet）。

在工程存储上，**严禁使用百万个散落的小 `.txt` 文件**——文件系统 inode 耗尽和随机读取延迟会把训练吞吐拖垮。标准做法是按 256MB–1GB 为一个 Parquet（ZSTD 压缩）分片存储清洗中间态，并给每条文档绑定完整的 **元数据与谱系字典**：

```json
{
  "doc_id": "cc-2025-12-00048192",
  "source": "enterprise_wiki",
  "license": "internal_authorized",
  "lang": "zh",
  "lang_score": 0.96,
  "edu_score": 3.84,
  "pii_scrubbed": true,
  "minhash_cluster_id": 918273,
  "text_len": 4120,
  "text": "..."
}
```

#### 核查与边界

- **本课自检**：为什么“MinHash 去重”要放在“模型打分精筛”之前，而“HTML 清洗与启发式过滤”又要放在“MinHash 去重”之前？ 答案是漏斗成本最优原则：先用极低成本过滤掉一半明显的模板页和短垃圾，再对残余候选做耗内存的 MinHash，最后才把珍贵的分类器推理算力花在去重后的唯一高质量文档上。
### 第 8 课 `【核心必学】` 网页抓取提取与启发式质量过滤：语种、重复率、毒性与 PII 脱敏
#### 核心内容

**一句话：网页抓取提取与启发式质量过滤：语种、重复率、毒性与 PII 脱敏。**

原始网页 HTML 的有效正文往往不到字节体积的 20%，其余全是导航栏、Cookie 弹窗、推荐侧边栏和隐藏广告。如果你只用粗暴的 `BeautifulSoup.get_text()`，模型很快就会学会把“点击订阅”“版权所有保留一切权利”“登录查看全文”当成正常文章的一部分。

- 工程上提取网页正文首选 **`trafilatura`** 或 **`resiliparse`**，它们比通用 HTML 解析器更能保留标题层级、列表缩进和 `<pre><code>` 代码块，同时自动丢弃噪音容器。
- 如果是企业内部 PDF，切勿直接用低质量文本抽取器硬读双栏论文或扫描件——表格和公式会被拼成乱序字符，应优先使用版面分析解析工具并保留 Markdown 表格结构。

提取出纯文本后，立刻进入借鉴自 **DeepMind Gopher 与 RefinedWeb** 的启发式规则过滤层。以下几条规则经过万亿 Token 实证，成本极低、杀伤力极强：

- **长度与词密度**：英文文档词数 `< 50` 或 `> 100,000` 丢弃；中文按字符数 `< 100` 丢弃；平均词长超出 `[3, 10]`（英文）多为粘连乱码或 Base64 编码字符串。
- **符号与垃圾模板率**：省略号、井号与字母之比过高，或 `#`/`*`/乱码字符占比异常（例如连续 20 个以上非字母数字字符）；含 `lorem ipsum`、`cookie policy`、`enable javascript` 等模板行比例超过 30%。
- **行级与 n-gram 重复率（极关键）**：很多爬虫页面会把页脚或商品参数表重复几十遍。计算文档中重复行占比（> 30% 丢弃）以及 **top-1 5-gram / 10-gram 字符占比**，能精准拦截机翻循环文和 SEO 堆词。
- **有害内容与 PII 隐私脱敏**：对色情暴力、仇恨煽动高危词典/分类器进行拦截；对敏感身份信息与密钥执行**严格正则脱敏**。注意：像 `AKIA...`、`sk-...`、`PRIVATE KEY` 这类高危凭据，宁可整篇剔除也绝不能留进训练语料。

下面是一段可直接落地的 Python 启发式过滤 + PII 脱敏核心模块：

```python
import re
from collections import Counter

PII_PATTERNS = [
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "<EMAIL>"),
    (re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)"), "<PHONE_CN>"),
    (re.compile(r"(?<!\d)\d{17}[\dXx](?!\d)"), "<ID_CN>"),
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"), "<IP_ADDR>"),
]
SECRET_RE = re.compile(r"(sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")

def ngram_dup_ratio(text: str, n: int = 8) -> float:
    tokens = list(text) if any("\u4e00" <= c <= "\u9fff" for c in text[:200]) else text.split()
    if len(tokens) < n * 2:
        return 0.0
    grams = [tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1)]
    cnt = Counter(grams)
    dup_tokens = sum(v - 1 for v in cnt.values() if v > 1)
    return dup_tokens / max(len(grams), 1)

def filter_and_scrub(text: str, min_chars: int = 120) -> tuple[bool, str, str]:
    if not text or len(text.strip()) < min_chars:
        return False, "", "too_short"
    if SECRET_RE.search(text):
        return False, "", "contains_secret"
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if len(lines) >= 5 and (len(lines) - len(set(lines))) / len(lines) > 0.35:
        return False, "", "high_dup_lines"
    if ngram_dup_ratio(text, n=10) > 0.25:
        return False, "", "high_ngram_dup"
    if any(kw in text.lower() for kw in ("lorem ipsum", "please enable javascript")):
        return False, "", "boilerplate_kw"
    scrubbed = text
    for pat, repl in PII_PATTERNS:
        scrubbed = pat.sub(repl, scrubbed)
    return True, scrubbed, "ok"
```

#### 注意事项

启发式规则对**代码语料和数学公式**必须单独设白名单！代码里天然有大量缩进、花括号、`#` 注释和重复的 `return`/`import` 行，如果你直接套用网页过滤阈值，会把最宝贵的高质量源代码全部误杀。

**本课自检**：某医疗机构要把脱敏病历用于内部模型继续预训练，为什么不能只用正则表达式替换患者姓名，而必须同时结合“高危字段规则 + 本地 NER 模型 + 人工抽检”？因为中文人名、稀有地址和院内病案号在自由文本里没有固定格式，纯正则漏网率极高，一旦被模型记住就可能造成不可逆隐私泄露。
### 第 9 课 `【核心必学】` 精确去重与模糊去重：URL/行哈希、MinHash LSH 与语义去重
#### 核心内容

**一句话：精确去重与模糊去重：URL/行哈希、MinHash LSH 与语义去重。**

- 为什么预训练界有一句名言：“**在重复数据上训练 4 遍，比在唯一数据上训练 1 遍差得多；重复 100 遍则是灾难**”？
- Carlini 等人的经典研究证明，语料中的重复序列会被大模型**逐字死记硬背（Memorization）**，不仅白白烧掉昂贵的训练 FLOPs，还会大幅拉高隐私反演泄露风险、破坏模型在验证集上的泛化能力（诱发 Double Descent 失衡与复读机幻觉）。

工业级去重不是跑一遍 `set()` 就完事，而是由浅入深的**三层去重体系**：

1. **第一层：精确去重（Exact Dedup）**
   - **URL 归一化去重**：去掉 `?utm_source=...`、`#anchor`、`http/https` 与末尾斜杠差异，直接过滤镜像爬虫。
   - **文档级与行级哈希去重**：先做 Unicode NFKC 标准化、折叠多余空白、统一标点，再计算 `xxHash64` 或 `SHA-256`。**跨文档高频行去除**尤其有效：如果一句话（例如“版权所有 2025 XX 科技，未经许可禁止转载”）在 10 万篇文档里出现了 2,000 次，直接剔除该行，既保留正文又清除网页模板。
2. **第二层：文档级模糊去重（Fuzzy Dedup —— MinHash + LSH）**
   - 现实中两篇转载新闻往往只差一个时间戳、来源署名或页脚广告，精确哈希完全识别不出来。两两算 Jaccard 相似度又是 O(N²) 复杂度，面对 1 亿篇文档（5 × 10¹⁵ 对）根本算不完。
   - **MinHash LSH** 的核心巧思是把每篇文档拆成 `k-shingles`（如 5-gram 词组集合），用 `m` 个独立哈希函数各自取最小值，压缩成长度为 `m`（如 `m = 128`）的签名向量；再把签名切分成 `b` 个波段（Bands），每个波段 `r` 行（满足 `m = b × r`）。只要两篇文档在**任意一个波段**上完全碰撞，就进入同一候选桶做精确 Jaccard 校验！这样复杂度直接从 O(N²) 降为近似 **O(N)**。
   - 碰撞阈值近似公式为：`t ≈ (1 / b) ^ (1 / r)`。工程上常用 `m = 128, b = 16, r = 8`（或 `b = 20, r = 6`），对应相似度阈值约 **0.7–0.8**。
3. **第三层：语义去重（Semantic Dedup / SemDeDup）**
   - 有些文章改写了所有同义词，n-gram 重叠很低，但表达的知识点高度雷同（例如 30 篇都在讲“什么是快速排序”的入门博客）。语义去重用轻量 Embedding 模型把文档向量化，在聚类簇内保留代表性最强、质量分最高的那一篇，在后半程退火语料里提质效果尤为显著。

```python
from datasketch import MinHash, MinHashLSH

def build_shingles(text: str, k: int = 5) -> set[str]:
    # 中英文通用字符/词级切分示例：真实亿级语料建议用 Spark / Ray / datatrove 分布式执行
    clean = " ".join(text.lower().split())
    if len(clean) < k:
        return {clean}
    return {clean[i:i + k] for i in range(0, len(clean) - k + 1, 2)}

def fuzzy_dedup(docs: list[dict], threshold: float = 0.8, num_perm: int = 128) -> list[dict]:
    lsh = MinHashLSH(threshold=threshold, num_perm=num_perm)
    kept = []
    for idx, doc in enumerate(docs):
        mh = MinHash(num_perm=num_perm)
        for sh in build_shingles(doc["text"]):
            mh.update(sh.encode("utf-8"))
        # 查询是否存在高相似历史文档
        if not lsh.query(mh):
            lsh.insert(str(idx), mh)
            kept.append(doc)
    return kept
```

#### 工程选型建议

- 小规模（< 100 万篇）直接用 Python `datasketch` + 多进程；亿级以上预训练语料请直接使用 HuggingFace 开源的 **`datatrove`** 或 NVIDIA **`NeMo Curator`**，内置了分布式 MinHash LSH 与 Connected Components 并查集聚类，能从每簇中挑出**质量分最高**的那一篇保留，而不是盲目保留先读到的那一篇。

**本课自检**：做 MinHash 去重时，为什么“每簇保留 `edu_score` 最高的文档”远好于“先到先得随机保留”？因为同一篇技术教程可能同时存在于原博客（格式完整、代码齐全）和某采集站（缺图漏代码、满屏水印），按质量保留才能留下最干净的母本。
### 第 10 课 `【进阶精通】` 基于模型的语料打分：KenLM 困惑度与 FastText/FineWeb-Edu 分类器
#### 核心内容

**一句话：KenLM 困惑度与 FastText/FineWeb-Edu 分类器。**

启发式规则能挡掉“乱码”和“空页面”，但挡不住语法极其通顺却**毫无营养的垃圾**——比如娱乐圈八卦通稿、电商软文、AI 批量生成的空洞水文、内容农场鸡汤。这些文本长度达标、标点标准、重复率低，却会严重稀释模型在逻辑推理、科学常识与编程上的信噪比。要挑出真正的“金矿”，必须上**基于模型的质量打分器**。

工程界最成熟的三级打分武器如下：

1. **KenLM 统计语言模型困惑度（Perplexity，PPL）**
   - 原理：在高质量权威语料（如精选维基百科、经典书籍）上训练一个轻量的 5-gram KenLM 模型。用它去打分候选网页：如果某篇文档的困惑度极低，往往是重复口水话；如果困惑度极高，往往是语义破碎、机翻生硬或夹杂乱码；**落在中间黄金区间的文本**最符合自然流畅的书面表达。
   - 优势：纯 CPU 极速运行，吞吐量可达数万篇/秒，几乎零 GPU 成本。著名的 CCNet 流水线就靠 KenLM 把网页分成 Head（高质量）、Middle、Tail（低质）三档。
2. **FastText 二分类质量筛选器（如 DCLM 路线）**
   - 原理：挑 20 万篇公认高质样本（维基精选、高质量问答、技术文档）作正例，随机采样 20 万篇原始网页作负例，训练一个 FastText 线性分类器。虽然模型只有几十 MB，但 DCLM（DataComp-LM）大规模消融证明，它筛出的网页在同等训练算力下比单纯依赖规则能把下游榜单推高 **6–8 个百分点**。
3. **LLM 蒸馏教育价值打分器（FineWeb-Edu 路线）**
   - 原理：HuggingFace 的神来之笔——先用强开源模型（如 Llama-3-70B-Instruct）按 0–5 分 Rubric 给 50 万篇网页打“教育价值分”（是否适合作为教材、解释概念是否清晰、是否含推理步骤），再用这批打标数据微调一个极轻量的 **BERT/ModernBERT 回归器**（仅 100M 参数量级）去横扫几百亿网页。只保留得分 ≥ 3 的文档，模型在 MMLU、ARC、GSM8K 上的学习效率直接起飞！

```python
import fasttext

# 示例：加载已训练好的 FastText 质量分类器并对候选文档批打分
# label __label__high 表示高质教育/技术语料，__label__low 表示普通噪声网页
def score_docs_fasttext(model_path: str, texts: list[str], min_prob: float = 0.65) -> list[dict]:
    clf = fasttext.load_model(model_path)
    results = []
    for t in texts:
        one_line = " ".join(t.replace("\n", " ").split())[:4000]
        labels, probs = clf.predict(one_line, k=1)
        high_prob = float(probs[0]) if labels[0] == "__label__high" else 1.0 - float(probs[0])
        if high_prob >= min_prob:
            results.append({"text": t, "quality_score": round(high_prob, 4)})
    return results
```

- **核心警示：不要“唯教育分论”过度裁剪！** 如果你把语料池砍得只剩满分为 5 的教科书和百科，模型在学术榜单上可能暴涨，但在真实日常对话、创意写作、口语理解、幽默表达和冷门常识上会明显僵化变窄。
- 工业界的正确姿势是**分层配比（Stratified Mixing）**：高教育分文档占主力，同时保留适度比例的多样化自然网页与对话语料，保持分布广度。

#### 核查与边界

**本课自检**：既然可以用强 LLM 直接打分，为什么 FineWeb-Edu 还要费劲蒸馏一个 100M 的小 BERT 回归器？算一笔账就懂：用 70B 模型扫描 10 亿篇网页可能需要数千张 H100 跑几个月，而蒸馏出的小回归器成本不到其万分之一，却能保留 95% 以上的排序相关性。
### 第 11 课 `【核心必学】` Tokenizer 工程实战：BPE、Unigram、中文/代码压缩率与安全扩表
#### 核心内容

**一句话：BPE、Unigram、中文/代码压缩率与安全扩表。**

- Tokenizer（分词器）是大模型最容易被低估、却又影响全局吞吐与成本的隐形地基。 同样的中文句子，如果 A 模型的 Tokenizer 需要 120 个 Token，而 B 模型只需要 55 个 Token，那么 B 模型在**相同上下文窗口里能塞下 2 倍信息，训练与推理费用直接砍半，首字延迟（TTFT）也快上一倍**。

目前主流开源大模型几乎全部基于两种子词算法：

- **Byte-level BPE（字节级双字节对编码）**：GPT-4、Llama-3、Qwen2.5、DeepSeek 全部采用。它直接在 UTF-8 字节流上反复合并出现频率最高的相邻 Token 对，**天然零 `<unk>`（永不出现未知词）**，任何生僻字、Emoji 或乱码二进制都能无损拆解回退到字节。
- **Unigram Language Model（SentencePiece 常用）**：通过概率最大化从大词表逐步剪枝，早期 Llama-1/2、Gemma、T5 多有使用。特点是对多义切分更平滑，但与字节级回退配合时工程细节略多。

**评估一个 Tokenizer 好坏的核心指标叫 Fertility（繁殖率/平均子词数）与压缩率（Bytes per Token）**：
- `Compression Ratio = UTF-8 字节总数 / Token 总数`（越高越好，代表每个 Token 承载信息越多）。
- `Fertility = Token 总数 / 语义词（或汉字）总数`（越接近 1.0 越好）。

你可以直接运行下面这段对比脚本，实测同一段中英混合与 Python 代码在不同词表下的编码效率：

```python
from transformers import AutoTokenizer

def benchmark_tokenizer(model_id: str, samples: dict[str, str]) -> None:
    tok = AutoTokenizer.from_pretrained(model_id)
    print(f"\n=== {model_id} (vocab={len(tok)}) ===")
    for name, text in samples.items():
        ids = tok.encode(text, add_special_tokens=False)
        n_bytes = len(text.encode("utf-8"))
        print(f"  {name:8s}: tokens={len(ids):3d}, bytes={n_bytes:3d}, bytes/tok={n_bytes/len(ids):.2f}")

SAMPLES = {
    "中文业务": "本季度核心业务毛利率环比提升三个百分点，建议立即启动华东区域供应链自动化改造项目。",
    "英文技术": "FlashAttention tiles QKV matrices in SRAM to avoid quadratic HBM reads and writes.",
    "Python":   "def cosine_lr(step, total, lr_max=1e-4):\n    return lr_max * 0.5 * (1 + math.cos(math.pi * step / total))",
}
# 需联网或本地已有模型缓存：
# benchmark_tokenizer("Qwen/Qwen2.5-7B-Instruct", SAMPLES)
# benchmark_tokenizer("meta-llama/Llama-3.1-8B-Instruct", SAMPLES)
```

- 很多企业做中文或私有领域（如化学分子式 SMILES、基因序列、医疗编码 ICD-10）继续预训练时，会纠结“**要不要扩充词表（Vocab Expansion）？**”记住这条硬规则：**除非你的专有字符/低资源语言目前每个字要被拆成 3–4 个碎 Token，且你手里有至少 5B–20B Tokens 的继续预训练语料去把新增 Embedding 训熟，否则不要轻易扩表！**

一旦决定安全扩表，务必遵守三项工程细节：
1. **调用 `resize_token_embeddings(len(tok), pad_to_multiple_of=64)`**：把词表长度向上对齐到 64 或 128 的倍数，满足 NVIDIA Tensor Core 高效矩阵乘对齐要求。
2. **语义均值初始化新增 Token（绝不纯随机初始化）**：用新词原有子词切分对应 Embedding 的平均值初始化，否则第一步反向传播会产生巨大梯度冲击，直接冲毁主干注意力权重。
3. **训练与保存时同步解冻并持久化 `embed_tokens` 和 `lm_head`**：如果使用 LoRA，必须在配置里加上 `modules_to_save: ["embed_tokens", "lm_head"]`，否则扩的词等于白扩。

```python
import torch

def safe_expand_vocab(model, tokenizer, new_tokens: list[str]) -> int:
    # 过滤已存在词，避免重复
    added = tokenizer.add_tokens(new_tokens)
    if added == 0:
        return 0
    old_emb = model.get_input_embeddings().weight.data.clone()
    model.resize_token_embeddings(len(tokenizer), pad_to_multiple_of=64)
    in_emb = model.get_input_embeddings().weight.data
    out_emb = model.get_output_embeddings().weight.data
    tied = getattr(model.config, "tie_word_embeddings", False)
    # 语义均值初始化：避免随机噪声冲击
    mean_vec = old_emb.mean(dim=0)
    with torch.no_grad():
        for tok in new_tokens:
            tid = tokenizer.convert_tokens_to_ids(tok)
            if tid >= old_emb.shape[0]:
                in_emb[tid] = mean_vec
                if not tied:
                    out_emb[tid] = old_emb.mean(dim=0)
    return added
```

- **本课自检**：Qwen2.5 为什么词表高达 152,064（比 Llama-2 的 32,000 大了将近 5 倍），带来的唯一显著副作用是什么？
#### 核查与边界

- 答案是中文/代码压缩率大幅提升、生成速度更快，但**副作用是 Embedding 和 LM Head 参数量膨胀，同时单步训练的 CrossEntropy Logits 显存峰值成倍增加**（需要配合 Liger Kernel 切块交叉熵）。
### 第 12 课 `【进阶精通】` 多域数据配比与课程调度：代码/数学比例与退火（Annealing）阶段
#### 核心内容

**一句话：多域数据配比与课程调度：代码/数学比例与退火（Annealing）阶段。**

- 同样是 1 万亿干净 Token，如果把 95% 全给普通新闻网页、只给 5% 代码与数学，和把网页、百科、高质量代码、数学推导、专业书籍做科学配比，最终训出来的模型在逻辑推理能力上可能相差整整一个代际。
- 近两年大量研究证实：**代码和数学数据不只是提升写代码和做算术，它们能系统性地提升模型的长程逻辑规划、因果追踪与指令遵循能力。**

参考 Llama-3、DeepSeek、Qwen 与 SmolLM 等开源报告，一个典型的通用现代预训练数据配比区间如下：

| 数据域 | 常见占比区间 | 核心作用与质量注意点 |
| :--- | :--- | :--- |
| **精筛多语种网页** | 45% – 60% | 覆盖广博世界知识、日常表达与常识，必须经过 MinHash 去重与 FineWeb-Edu 级打分 |
| **高质量代码 (Code)** | 15% – 25% | 强力拉升逻辑推理、结构化输出与工具调用能力；需按星标/许可证筛选并剔除自动生成锁文件 |
| **数学与 STEM 推导** | 5% – 15% | 提升多步思维链（CoT）与符号计算，保留完整解题步骤（而非只有最终答案） |
| **书籍、论文与百科** | 10% – 20% | 提供长文档连贯性、严密论证与权威专业知识，注意版权授权合规 |
| **精选多语种/垂直领域** | 5% – 15% | 在企业 CPT 中可上调至 40%–60%，其余保持通用高质数据防遗忘 |

更关键的工程技巧叫做 **多阶段课程调度（Curriculum Learning）与退火阶段（Annealing / Cooldown）**：

1. **主体预训练阶段（约前 90% Tokens）**：使用较宽的数据覆盖面和较高的学习率（按 Cosine 曲线缓降），使模型覆盖广泛知识分布。如果手里有 2T 优质网页但只有 50B 极品数学题，不要在前期把数学题反复过拟合 10 遍——适当控制在合理 Epoch（权威经验表明：唯一高质量数据重复 **2–4 个 Epoch** 仍接近零损，但超过 4 个 Epoch 边际收益急剧下跌）。
2. **退火 / 冷却阶段（最后 5%–10% Tokens）**：这是“点石成金”的阶段！当学习率衰减到低位（如从峰值 3e-4 降到 3e-5 再线性衰减到 0）时，突然把混合比例切换为**最高质量的顶尖数据**（教科书级科普、精选合成推理题、高质量长文档、核心领域黄金语料），同时把上下文长度从 `4k/8k` 拉长到 `32k/128k`。Llama-3.1 与 SmolLM3 均验证：同样最后 50B Tokens，用普通网页退火几乎持平，而用精选高密度数据退火可以让 MMLU 和 GSM8K **瞬间跳涨 3–6 分**。

- **数据配比自动化实验原则（Data Mixing Proxy）**：不要在 70B 模型上盲猜配比。
- 正确做法是先训练若干个低成本的 **代理小模型（Proxy Model，如 0.5B–1.5B，只跑 10B–30B Tokens）**，做多组配比网格实验或参考 **DoReMi（Domain Reweighting with Minimax Optimization）** 动态调整各域采样权重，确认最优配比后再等比放大到旗舰规模。

```python
import random

def weighted_stream_mixer(domain_iterators: dict, ratios: dict[str, float], seed: int = 42):
    """按目标配比无偏混合多域预训练语料流"""
    rng = random.Random(seed)
    names = list(ratios.keys())
    weights = [ratios[k] for k in names]
    total = sum(weights)
    assert total > 0, "ratios sum must be positive"
    probs = [w / total for w in weights]
    while True:
        chosen = rng.choices(names, weights=probs, k=1)[0]
        try:
            yield next(domain_iterators[chosen])
        except StopIteration:
            # 生产环境应记录 epoch 计数并重新 shuffle 打开分片
            break
```

- **本课自检**：某企业只有 2B Tokens 的高密度私有医学论文，想给 8B Base 模型做继续预训练（CPT）。 如果把 100% 全设为医学论文跑 10 遍会怎样？ 必然发生严重过拟合与灾难性遗忘！
#### 核查与边界

- 更优方案是按 **40% 医学论文 + 35% 精选通用网页/百科 + 15% 代码 + 10% 数学/科学推理** 混合，并把最权威的临床指南放到最后 15% 的退火低学习率阶段。
### 第 13 课 `【进阶精通】` 现代预训练架构演进：Dense（GQA/RoPE/SwiGLU）与稀疏 MoE 路由
#### 核心内容

**一句话：Dense（GQA/RoPE/SwiGLU）与稀疏 MoE 路由。**

作为预训练与微调工程师，你不需要从零发明新架构，但必须看懂今天主流开源模型（Llama-3、Qwen2.5、DeepSeek-V3、Mixtral）内部到底改了哪些核心组件——因为**每一处架构设计都直接决定了你的显存开销、微调靶点层名（target_modules）和训练稳定性**。

先看现代 **Dense（稠密）Decoder-Only Transformer** 的四大标配升级（对比早期 GPT-2 / BERT）：

1. **RMSNorm（均方根归一化）+ Pre-Norm**：去掉了 LayerNorm 中减均值和偏置计算，只保留方差归一化，更快更省显存；放在注意力与 MLP 子层**之前**（Pre-Norm），梯度直通残差主干，训练百层网络依然稳定。
2. **RoPE（旋转位置编码，Rotary Position Embedding）**：把绝对位置信息通过复数平面旋转矩阵注入 `Q` 和 `K`，使注意力点积天然只依赖相对位置 `m - n`。更关键的是：通过调大底数频率 `rope_theta`（如 Llama-3 设为 `500000`，Qwen2.5 设为 `1000000`）或使用 YaRN 缩放，就能低成本把原生 8k 窗口平滑扩展到 128k。
3. **GQA（分组查询注意力，Grouped-Query Attention）**：传统 MHA 让每个 Q 头都配独立 K/V 头，长上下文 KV Cache（大模型推理时的历史记忆缓存） 占用极大；GQA 让每 4–8 个 Q 头共享 1 组 K/V 头（如 32 个 Q 头配 8 个 KV 头），精度几乎零损，推理和长文本训练的 KV 显存直接缩小 **4–8 倍**。
4. **SwiGLU 前馈网络（FFN）**：把传统的两层线性 MLP（`W_up -> GeLU -> W_down`）换成带门控的三矩阵结构：`SwiGLU(x) = (SiLU(x W_gate) ⊙ (x W_up)) W_down`。这就是为什么你在 LoRA 配置里会看到 **`q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj` 共 7 个线性层**（而非早期的 6 个）。

- 再看如今千亿级旗舰几乎全员拥抱的 **稀疏混合专家架构（Sparse MoE，Mixture of Experts）**：Dense 模型处理每个 Token 都要激活 **100%** 参数；而 MoE 把原本单个巨大的 FFN 拆成 `E` 个独立的专家子网络（如 8 个或 256 个小专家），再配一个极轻量的 **门控路由（Router / Gating Network）**，每遇到一个 Token 只动态挑出得分最高的 `Top-K` 个专家（例如 64 选 2，或 DeepSeek-V3 256 选 8 + 1 个共享专家）参与计算。

> 🖼️ **配图占位（P-448）**：`assets/illustrations/llm-pretraining-finetuning-lora-course/03-moe-router-scaling-law.webp`（16:9）—— 稀疏专家混合（MoE）门控路由按 Token 激活部分专家与负载均衡图。

- MoE 带来了一个关键工程特性：**“总参数量决定知识容量上限，激活参数量决定训练与推理算力成本。”** 例如 Mixtral 8×7B 总参数约 47B，但每个 Token 仅激活约 13B；DeepSeek-V3 总参数 671B，每个 Token 仅激活 37B，使得计算开销按 `6 × N_active × D` 而非 `N_total` 计算。

不过 MoE 在训练中有一个著名的死穴：**路由坍缩（Routing Collapse）**——某些“幸运”专家在初期略占优势后，门控网络会把 90% 的 Token 都塞给它，导致其他专家饥饿荒废、多卡负载严重倾斜。经典解法有两种：
- **辅助负载均衡损失（Auxiliary Load-Balancing Loss）**：在主交叉熵 Loss 上额外加一项惩罚项（系数通常取 `0.01`），强迫所有专家平均分担 Token 流量。缺点是系数太大会干扰语言建模主目标。
- **无辅助损失均衡（Auxiliary-Loss-Free Balancing，DeepSeek-V3 首创）**：不再往总 Loss 里硬加惩罚项，而是给每个专家的路由打分动态维护一个**偏置项 `b_i`**（不参与梯度回传）：某专家本步过载就微调降低它的 `b_i`，某专家冷清就微调抬高它的 `b_i`。既实现近乎完美的负载均衡，又不破坏主任务梯度纯净度。

#### MoE 微调注意

- 在微调 MoE 模型时，**通常不要对脆弱的 `gate`（Router）矩阵做高学习率 LoRA**，否则容易打乱原本训好的专家分工导致路由坍缩；优先微调 Attention 投影层与专家内部线性层（或使用极低学习率并监控各专家激活熵）。
- 同时切记：**MoE 的训练显存仍按“总参数量”计算**，只是计算 FLOPs 按“激活参数量”计算！

**本课自检**：某模型总参数 80B、每 Token 激活 10B，估算它“单卡加载权重显存”和“预训练 FLOPs”时分别该用哪个数字？**加载显存看总参数 80B**（BF16 仍需 160GB 才能装下所有专家）；**FLOPs 算力预算看激活参数 10B**（近似 `6 × 10B × D`）。
## 阶段三：进阶——SFT 指令数据工程、Loss Masking 与防污染（第 14–20 课）

### 第 14 课 `【核心必学】` SFT 数据工程铁律：为什么 1,000 条高质量样本优于 10 万条噪声数据

- 在微调领域流传最广、也最被实战反复验证的结论，来自 Meta 经典的 **LIMA（Less Is More for Alignment）** 论文：研究团队只精心筛选了 **1,000 条**极高质量、风格一致、覆盖多任务的问答对，在 65B Base 模型上做 SFT，盲测表现竟然击败了使用数万甚至数十万条噪声数据的众多早期开源对话模型。

这背后是一个常被误解的底层机制——**表面对齐假说（Superficial Alignment Hypothesis）**：大模型的绝大多数世界知识与推理潜能已经在预训练阶段学完，SFT 阶段教的主要是“**用什么格式、语气、逻辑结构去调用已有知识**”。

因此，SFT 数据工程的三大铁律是 **质量 > 多样性 > 数量**：

1. **格式一致性（Consistency）**：哪怕只有 5% 的样本使用了互相冲突的输出风格（比如一半输出严格 JSON，一半在 JSON 前后加“好的，结果如下：”寒暄），模型在推理时就会概率性地吐出多余废话，直接击穿下游代码解析器。
2. **指令与场景多样性（Diversity）**：如果 10,000 条样本全是同一个句式模板批量替换名词生成的（例如“请提取以下合同的甲方/乙方/金额”），模型会迅速退化成“模板复读机”，只要用户换个问法或遇到缺失字段就全面崩盘。
3. **难度与长度分布平衡（Complexity & Length）**：全用 50 字短回答训练，模型会变得敷衍惜字；全用 2,000 字长篇大论训练，模型面对简单“是/否”问题也会强行水字数。

为了把抽象的“高质量”落成可执行门禁，我们给企业 SFT 数据集建立**四维准入评分表（每项 1–5 分，总分 < 16 分直接淘汰）**：

| 评分维度 | 1 分（垃圾/淘汰） | 3 分（勉强可用） | 5 分（黄金样本） |
| :--- | :--- | :--- | :--- |
| **事实与逻辑正确性** | 存在明显幻觉、计算错误或代码跑不通 | 结论大致正确但推导跳过关键步骤 | 经过代码执行、权威来源或专家双审 100% 核实 |
| **指令遵循度** | 漏答子问题、无视字数或 JSON Schema 约束 | 满足主需求，但格式细节偶有瑕疵 | 精确响应每一条显式与隐式约束，边界情况处理得当 |
| **信息密度与结构** | 堆砌空洞废话、重复套话 | 表达通顺，结构一般 | 重点前置、逻辑递进、无多余寒暄与自我辩解 |
| **风格统一与安全** | 与品牌语气冲突或含敏感/泄露内容 | 基本符合规范 | 严格匹配目标 System Prompt、拒答边界清晰 |

- **数据版本管理实战**：每次微调务必把训练集当代码一样做版本冻结（例如 `sft_claim_extract_v2.3_golden_2400.jsonl`），并同时切出**绝对不可参与训练、也不可拿来调 Prompt 的黄金留出集（Hold-out Test Set，至少 200–500 条）**。
- 当团队争论“新加的 3,000 条爬虫问答有没有用”时，不要争吵，分别跑一次消融对比留出集指标即可一锤定音。

- **本课自检**：某团队手里有 5 万条未经筛选的历史客服聊天记录（里面夹杂大量“亲，请稍等”“系统繁忙”以及错误回复）和 1,500 条由资深专家重新撰写审核的标准客服答复。 第一轮微调该选哪批数据？
- 毫无疑问**先只用 1,500 条黄金样本**建立强 Baseline，再用规则和质检模型从 5 万条里精选极少数无错长尾疑难案例补充第二轮。
### 第 15 课 `【核心必学】` Chat Template 与 Loss Masking：只对 Assistant 回复算损失与特殊 Token 配置
#### 核心内容

**一句话：只对 Assistant 回复算损失与特殊 Token 配置。**

大模型 SFT 最常见的问题是 **Chat Template 错位与 Loss Masking 故障**。这两个 Bug 不会让你的代码报红报错——Train Loss 照常下降，显卡照常满载运行——但训出来的模型一上线就会胡言乱语、复述用户输入或者永远停不下来。

先理解 **Chat Template（对话模板）** 的本质：模型底层只认识一维 Token ID 序列，不懂 JSON 里的 `role: "user"`。不同模型家族各自约定了完全不同的特殊分隔符：

| 模型家族 | 核心角色分隔格式示例 | 关键终止符 (EOS / EOT) |
| :--- | :--- | :--- |
| **Qwen2.5 / ChatML** | `<\|im_start\|>user\n...<\|im_end\|>\n<\|im_start\|>assistant\n...<\|im_end\|>` | `<\|im_end\|>` (151645) |
| **Llama-3.1** | `<\|start_header_id\|>user<\|end_header_id\|>\n\n...<\|eot_id\|>` | `<\|eot_id\|>` (128009) |
| **Gemma-2** | `<start_of_turn>user\n...<end_of_turn>\n<start_of_turn>model\n...<end_of_turn>` | `<end_of_turn>` (107) |
| **DeepSeek-V3/R1** | `<｜User｜>...<｜Assistant｜>...<｜end▁of▁sentence｜>` | `<｜end▁of▁sentence｜>` |

**铁律一：永远使用 `tokenizer.apply_chat_template()`，严禁自己手工字符串拼接换行和特殊标记！** 多一个 `\n` 或少一个空格，分词结果就会偏移，让预训练好的角色感知彻底失灵。

- 再理解 **Loss Masking（仅对 Assistant 计算损失）**：PyTorch `CrossEntropyLoss` 默认会忽略 `label == -100` 的位置。
- 在多轮对话 SFT 中，**System Prompt、User 提问、以及 `<|im_start|>assistant\n` 提示前缀的 label 必须全部设为 `-100`**；只有 **Assistant 真正生成的正文 + 紧随其后的终止符（`<|im_end|>` / `<|eot_id|>`）** 保留真实 Token ID 参与反向传播。

为什么不能对 User 提问算 Loss？两重害处：① 用户提问往往充满口语错别字和业务原始噪音，拟合它们会污染输出分布；② 真正决定任务成败的 Assistant 回复往往只占序列长度的 15%–30%，其余全浪费在预测“用户下一步会问什么”上。

```python
def build_masked_sft_example(tokenizer, messages: list[dict], max_len: int = 4096) -> dict:
    """
    通用多轮 Assistant-only Loss Masking 示例：
    逐轮编码确保 100% 与 apply_chat_template 对齐，且保留每轮末尾 EOS 参与 Loss！
    """
    input_ids, labels = [], []
    # 如果含 system 消息，先作为只读前缀拼接
    prefix_msgs = []
    for i, msg in enumerate(messages):
        if msg["role"] != "assistant":
            prefix_msgs.append(msg)
            continue
        # 计算到 assistant 开口之前的完整前缀（包含 <|im_start|>assistant\n）
        prompt_text = tokenizer.apply_chat_template(
            prefix_msgs, tokenize=False, add_generation_prompt=True
        )
        full_text = tokenizer.apply_chat_template(
            prefix_msgs + [msg], tokenize=False, add_generation_prompt=False
        )
        if not full_text.startswith(prompt_text):
            raise ValueError("Template prefix mismatch! 请检查该模型是否包含默认 system 注入")
        resp_text = full_text[len(prompt_text):]

        prompt_ids = tokenizer.encode(prompt_text, add_special_tokens=False)
        resp_ids = tokenizer.encode(resp_text, add_special_tokens=False)
        if i == len(messages) - 1 or len(input_ids) == 0:
            # 第一轮直接写入全部前缀；后续轮次只增量追加本轮 user + assistant
            if len(input_ids) == 0:
                input_ids.extend(prompt_ids + resp_ids)
                labels.extend([-100] * len(prompt_ids) + resp_ids)
            else:
                prev_len = len(input_ids)
                delta_prompt = prompt_ids[prev_len:]
                input_ids.extend(delta_prompt + resp_ids)
                labels.extend([-100] * len(delta_prompt) + resp_ids)
        else:
            prev_len = len(input_ids)
            delta_prompt = prompt_ids[prev_len:]
            input_ids.extend(delta_prompt + resp_ids)
            labels.extend([-100] * len(delta_prompt) + resp_ids)
        prefix_msgs.append(msg)

    input_ids = input_ids[:max_len]
    labels = labels[:max_len]
    return {"input_ids": input_ids, "labels": labels, "attention_mask": [1] * len(input_ids)}
```

- **开机训练前 10 秒黄金自检（可拦截多数常见错误）**：每次改完模板或换新底座，务必把第 0 条样本中**`label != -100` 的 Token 解码打印出来**，肉眼确认两件事：① 里面绝对没有混进 User 提问；② **最后一个有效 Token 精确等于模型的终止符（如 `<|im_end|>` 或 `<|eot_id|>`）**！
- 另外绝对禁止盲目把 `tokenizer.pad_token = tokenizer.eos_token` 后再按 `pad_token_id` 统一掩码成 `-100`，那会顺手把真正的 EOS 也抹掉。

- **本课自检**：某开发者把 Llama-3 的 `pad_token` 设成了 `<|eot_id|>`，然后写了一行 `labels[labels == tokenizer.pad_token_id] = -100`。 上线后会出现什么灾难现象？
#### 核查与边界

- 模型永远学不会输出 `<|eot_id|>`，每次回答完会持续续写直至触达直打满 `max_new_tokens`。
### 第 16 课 `【进阶精通】` Sequence Packing 与 FlashAttention 块对角掩码：吞吐提速 3 倍且零串扰
#### 核心内容

**一句话：吞吐提速 3 倍且零串扰。**

- 真实企业 SFT 数据集的样本长度通常呈严重长尾分布：大量单轮问答只有 150–400 Tokens，少数长文档有 3,500 Tokens，而你的 `max_seq_len` 设为 `4096`。
- 如果采用传统的 **Padding（右侧补零填充）**，同一个 Batch 里只要混进 1 条 3,500 Token 的样本，其余 7 条 200 Token 的样本都必须硬补 3,300 个毫无意义的 `<pad>`！ 实测下来，**超过 60%–75% 的 GPU 算力都在对着 `<pad>` 做空转矩阵乘**。

**Sequence Packing（序列打包）** 就是为了消灭这种算力浪费：把多条短样本首尾紧凑拼接进同一条 `4096` 长度的“卡车”里，直到几乎塞满（利用率常达 95%+）。训练吞吐直接暴涨 **2.5×–4×**，单次微调账单立砍三分之二。

- 但是，**天真的 Naive Packing 藏着一个致命暗雷：跨样本注意力串扰（Cross-Sample Contamination）！** 假设一条 `4096` 序列里依次拼了样本 A（医嘱问答）和样本 B（SQL 编写）。
- 如果只用普通的全局因果掩码（Lower Triangular Causal Mask），样本 B 在计算注意力时就能“偷看到”样本 A 的医嘱内容，甚至 **RoPE 位置编码也会接着样本 A 往后编号**（样本 B 第一个 Token 的 `position_id` 变成了 `380` 而不是 `0`）！
- 这会导致线上单条推理（从 `position_id = 0` 开始）出现严重的分布偏移。

工业界解决跨样本串扰的标准答案是 **FlashAttention-2 Varlen + 块对角注意力掩码（Block-Diagonal Mask）+ Position ID 重置**（LLaMA-Factory 中对应著名的 **`neat_packing: true`**）：

```text
Naive Packing (错误！样本 B 偷看样本 A，且位置编码不归零)
   [ A0 A1 A2 | B0 B1 B2 | C0 C1 ]   pos: [0,1,2, 3,4,5, 6,7]
   样本 B0 的注意力可见范围: [A0, A1, A2, B0]  ← 串扰污染！

Neat Packing + FA2 cu_seqlens (正确！块对角隔离 + 位置归零)
   [ A0 A1 A2 | B0 B1 B2 | C0 C1 ]   pos: [0,1,2, 0,1,2, 0,1]
   cu_seqlens = [0, 3, 6, 8]
   样本 A 注意力仅限块 [0..2]
   样本 B 注意力仅限块 [3..5]   ← 零串扰、零填充、RoPE 从 0 开始！
   样本 C 注意力仅限块 [6..7]
```

**工程落地要点**：
1. **数学等价性**：只要同时做到“块对角隔离 + 每条子样本 `position_ids` 重置从 0 起 + 每条子样本最后一条 EOS 的下一个 Token 不跨样本算 Loss（将新样本首 Token 的 label 设为 `-100`）”，Packing 后的梯度与逐条单独训练**严格数学等价**！
2. **注意 Loss 归一化权重（Sum vs Mean 陷阱）**：如果 Batch 里 1 条长样本有 1,000 个有效 Token、10 条短样本每条只有 20 个 Token，按“每样本平均 Loss”和按“全局 Token 平均 Loss”的梯度比例完全不同。最新 TRL/LLaMA-Factory 支持基于有效 Token 总数的精确归一化，避免短回复被长回复淹没或反向放大。
3. **开启配置（LLaMA-Factory 示例）**：在支持 `flash_attn: fa2` 且 `transformers` 版本兼容时，只需两行即可开启无污染打包：

```yaml
cutoff_len: 4096
flash_attn: fa2
packing: true
neat_packing: true
```

- **本课自检**：做 Neat Packing 时，如果忘记把子样本 B 的第一个 Token 对应的 `labels`（预测边界）设为 `-100`，模型会学到什么荒谬规律？
#### 核查与边界

- 因为 Causal LM 用 `input_ids[t]` 预测 `labels[t+1]`，模型会被迫用**样本 A 的 `<|im_end|>` 去预测样本 B 的开头 `<|im_start|>user`**，导致推理时偶尔发生“一轮结束后凭空开始下一段毫无关系的提问”。
### 第 17 课 `【进阶精通】` 合成数据生成与拒绝采样：推理轨迹蒸馏、程序验证与多样性采样
#### 核心内容

**一句话：合成数据生成与拒绝采样：推理轨迹蒸馏、程序验证与多样性采样。**

- 当企业或团队发现“真实人工标注太慢、太贵、覆盖不了复杂长尾场景”时，**合成数据（Synthetic Data）** 是突破人工数据规模限制的最高效杠杆。 Llama-3、Qwen2.5、Phi-4 和 DeepSeek-R1 蒸馏系列都大量依赖了高质量合成数据。
- 但请牢记一条前提：**绝不能直接拿模型吐出来的第一稿裸数据直接回训！** 那只会迅速引发模型坍缩（Model Collapse）——错误被自我放大、多样性急剧丧失。

真正工业级的合成数据流水线，核心在于 **“发散生成 + 严苛验证/拒绝采样（Rejection Sampling）”**：

1. **合规强模型蒸馏与提示词多样性（Seed + Persona）**：先从合法商用/开源强模型（注意核验服务条款与许可证）出发，不要用同一个死板 Prompt 连跑 1 万次。借鉴 **Evol-Instruct / Persona Hub** 思路，给种子问题注入不同角色视角（初学者、审计专家、严苛测试工程师）、约束难度（增加多条件限制、边界异常处理、反例追问），彻底拉宽任务覆盖面。
2. **多路采样 + 程序化确定性验证（最佳性价比黄金路径）**：对于**数学计算、代码生成、SQL 查询、JSON/API 工具调用**，你根本不需要花钱请人类专家判断对错——**编译器、单元测试、数据库沙箱、JSON Schema 校验器和符号计算器就是 100% 免费的满分裁判！** 让强模型以 `temperature = 0.7–0.9` 生成 `N = 8` 个候选回答，跑一遍真实执行校验，只保留**真正跑通测试、且推理步骤简洁无冗余**的轨迹（Best-of-N 拒绝采样 / STaR 思路）。
3. **推理轨迹（Reasoning Trace / CoT）清洗**：在蒸馏带 `<think>...</think>` 长思维链的数据时，务必剔除出现“无限自我怀疑死循环”、中途语言乱切（中英跳变混乱）、以及“思考过程算对了但最终答案抄错了”的脏轨迹。
4. **LLM-as-a-Judge 双向校准 + 去重**：对于无客观沙箱的开放文本任务（文案、总结、客服话术），设计具体细粒度的 Rubric 让评审模型按分维打分（并随机调换对比顺序消除位置偏置），再对合成结果执行 MinHash / 语义聚类去重，防止 1 万条合成样本实为少量模板重复。

```python
import json
from jsonschema import validate, ValidationError

def rejection_sample_json_traces(candidates: list[str], schema: dict) -> str | None:
    """对结构化抽取任务执行确定性 Schema 校验的拒绝采样"""
    valid = []
    for raw in candidates:
        text = raw.strip()
        # 严禁夹带 markdown 围栏以外的闲聊文字
        if text.startswith("```"):
            continue
        try:
            obj = json.loads(text)
            validate(instance=obj, schema=schema)
            valid.append(text)
        except (json.JSONDecodeError, ValidationError):
            continue
    if not valid:
        return None
    # 选取合规且最紧凑无废话的一条（也可结合业务关键字段完整性打分）
    return min(valid, key=len)
```

#### 核查与边界

- **本课自检**：如果一个 7B 模型某道复杂 SQL 题的一次通过率只有 35%，但采样 8 次至少有 1 次跑通沙箱的概率高达 88%，这就是 **Rejection Sampling SFT** 最甜蜜的红利区间——它能把模型自身的“潜在高光时刻”稳定固化为常规输出。 相反，严禁用未经验证的弱模型输出去训练更强的模型。
### 第 18 课 `【核心必学】` 数据污染与基准防污染检测：基于 n-gram 与语义重叠的 Decontamination
#### 核心内容

**一句话：基于 n-gram 与语义重叠的 Decontamination。**

- 假设你刚跑完一轮 SFT，在 GSM8K 或公司内部评测集上分数从 62% 暴涨到 91%，老板开香槟庆祝——结果上线第一天用户反馈“模型好像还变笨了”。 排查后往往会发现一个令人尴尬的真相：**数据污染（Data Contamination）！** 你抓取的某个开源问答库或社区合成数据里，早已混进了评测集的原题甚至改写变体。
- 模型不是学会了推理，而是**背下了考卷答案**。

这不仅违背学术与工程诚信，更致命的是**彻底摧毁了你的研发罗盘**——当你分不清涨点来自算法改进还是漏题背答案时，后续所有实验都会沦为盲人摸象。

建立工业级**防污染门禁（Decontamination Gate）**需要双保险检测：

1. **精确与 n-gram 重叠检测（必做底线）**：
   - 借鉴 GPT-3 / Llama-2 / OpenWebText 标准做法：对所有训练样本与全部评测基准（如 MMLU、C-Eval、CMMLU、GSM8K、HumanEval、MBPP、以及企业私有黄金测试集）先做统一规范化（转小写、去标点、折空白），然后建立评测集的 **10-gram 或 13-gram 倒排哈希索引**（中文可按 **12–16 字符 n-gram**）。
   - 只要任意训练文档命中评测题干中连续 13 个词（或中文 16 字）完全一致，立即标记为疑似污染并移出训练集！同时检查短题（如 GSM8K 单句题）的 **重叠占比 ≥ 80%** 防止短题漏网。
2. **语义近似改写检测（对抗“换皮泄露”）**：
   - 如今网上大量题目被 AI 换了个数字、改了个同义词（比如把“小明买 3 个苹果”改成“小红买 3 个梨”）。纯 n-gram 抓不住改写污染，需用 Embedding 余弦相似度（阈值如 `>= 0.88`）对高价值私有评测集再扫一遍。
3. **误报复核与审计报告**：注意把**高频通用固定短语**（例如 Python 标准模板 `if __name__ == "__main__":` 或数学题常见引导词 `"Choose the correct answer"`）加入白名单，避免误杀正常语料。每次训练必须产出一份 `decontam_report.json` 记录命中率与剔除量。

```python
import re

def normalize_for_decontam(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^\w\u4e00-\u9fff]+", " ", text)
    return " ".join(text.split())

def build_ngram_index(eval_texts: list[str], n: int = 13) -> set[str]:
    """构建评测基准 n-gram 倒排集合（中文建议按字符滑窗设为 n=16）"""
    index = set()
    for t in eval_texts:
        norm = normalize_for_decontam(t)
        words = norm.split()
        if len(words) < n:
            if len(norm) >= 20:
                index.add(norm)
            continue
        for i in range(len(words) - n + 1):
            index.add(" ".join(words[i:i + n]))
    return index

def is_contaminated(train_text: str, eval_index: set[str], n: int = 13) -> bool:
    norm = normalize_for_decontam(train_text)
    words = norm.split()
    if len(words) < n:
        return norm in eval_index
    return any(" ".join(words[i:i + n]) in eval_index for i in range(len(words) - n + 1))
```

**团队管理铁律**：企业内部必须做到**“训测隔离权限”**——负责清洗训练集与合成数据的流水线无权读取私有黄金测试集全文，防污染检查应作为独立 CI 门禁服务（仅返回 pass/drop 布尔标记与统计数字），从物理流程上杜绝“无意中偷看考题”。

#### 核查与边界

- **本课自检**：某开源英文 SFT 集合号称“已针对 GSM8K 做 13-gram 去污染”，但它还能直接用于中文或你的业务私有评测集吗？ 不能。 去污染必须覆盖**你本次评测要用的全部基准清单（含改写测试集）**，并且中文必须切换为字符/分词级滑窗，否则按空格 `.split()` 的英文脚本在无空格中文上会直接失效。
### 第 19 课 `【核心必学】` 多轮对话、工具调用（Function Calling）与长上下文 SFT 数据构造
#### 核心内容

**一句话：现实业务很少是简单的“一问一答”。**

现实业务很少是简单的“一问一答”。生产级 Agent 与企业助手必须稳定处理三类高难度形态：**多轮指代追问、严谨的 Function Calling（含工具返回与报错恢复）、以及 16k–128k 长上下文检索综合**。这三类数据如果在构造时少想一步，模型上线就会立刻露馅。

1. **多轮对话 SFT：严防“只学最后一轮”与上下文漂移**
   - 推荐直接采用 **逐轮全量 Loss（所有 `assistant` 轮次均参与 Loss，所有 `user`/`system` 轮次设为 `-100`）**，而不是把 5 轮对话拆成 5 条几乎重复的样本——前者训练效率高 3–5 倍，且梯度天然覆盖了短上文到长上文的递进依赖。
   - **必须混入“纠错与改口”轮次**：真实用户会说“不对，我说的是上季度不是本季度，重新算”。只训顺从完美的理想多轮对话，模型遇到用户反驳时会死板坚持旧答案或连续道歉并编造内容。

2. **工具调用（Function Calling）SFT：学会“何时不调”和“报错重试”**
   - 标准 OpenAI Messages 风格包含四种角色：`system`（含工具 JSON Schema 定义）、`user`、`assistant`（包含 `tool_calls` JSON）、`tool`（工具执行返回的真实结果，**必须 Loss Mask 为 `-100`**）。
   - **最常漏掉的两类负样本（缺一不可）**：
     - **拒调样本（No-Tool Turn）**：明明用户问的是“帮我写首五言绝句”，工具列表里却挂了“查天气、查订单”。必须包含约 20%–30% 不需要调用工具、直接用文本回答的样本，否则微调后的模型会得“工具强迫症”，啥问题都硬凑参数去调接口。
     - **工具报错/空结果恢复样本**：真实 API 会超时、参数缺失或返回 `[]`。把这类 `tool` 返回喂给模型，教它要么修正参数重试，要么向用户礼貌澄清补充信息，而不是把空 JSON 当事实脑补答案。

```json
{
  "messages": [
    {"role": "system", "content": "你是售后助手，可调用 query_order 工具。"},
    {"role": "user", "content": "帮我查下订单 OD20261108 的物流状态"},
    {
      "role": "assistant",
      "tool_calls": [
        {"type": "function", "function": {"name": "query_order", "arguments": "{\"order_id\": \"OD20261108\"}"}}
      ]
    },
    {"role": "tool", "name": "query_order", "content": "{\"status\": \"in_transit\", \"eta\": \"2026-12-30\"}"},
    {"role": "assistant", "content": "您的订单 OD20261108 目前处于**运输中**，预计将于 2026-12-30 送达。"}
  ]
}
```

3. **长上下文（16k–128k）SFT：攻克“Lost in the Middle”**
   - 研究发现模型天然偏爱关注长文本的**开头和结尾**，容易漏掉塞在中间 40%–70% 处的致命条款。构造长上下文 SFT 数据时，不要只拿长文章让它写模糊摘要，而要刻意设计**多跳跨段落线索综合**（一条证据放 15% 处、一条冲突条款放 52% 处、最终结论放 84% 处）、**精确引用出处（页码/条款号）**以及**大海捞针拒答**（文档里压根没提到的事实必须老实回答“未提及”）。
   - **长短配比黄金法则**：训练长上下文模型时仍需保留 40%–60% 短/中长度高质量样本，否则模型在短提问上的敏锐度会退化。

#### 核查与边界

- **本课自检**：在工具调用 SFT 中，为什么 `role: "tool"` 这一条消息的 `labels` 必须设为 `-100`？ 因为工具返回的原始 JSON（如天气 API 数据、SQL 查询结果）是由外部环境生成的，**不是模型要预测生成的对象**；强行算 Loss 会让模型试图背诵虚构的 API 返回内容，直接诱发严重幻觉。
### 第 20 课 `【核心必学】` 数据格式规范与上线前 Linter：ShareGPT / OpenAI messages JSONL 自动化校验
#### 核心内容

**一句话：再牛的分布式训练框架，也救不了一行畸形的 JSONL。**

再牛的分布式训练框架，也救不了一行畸形的 JSONL。在启动动辄几百上千元 GPU 任务的**上一秒**，花 10 秒钟跑一遍自动化数据 Linter，是资深工程师最省钱的好习惯。

目前训练框架（LLaMA-Factory、TRL、Unsloth、Axolotl）主要兼容两种标准 JSONL 格式：
- **OpenAI `messages` 格式（首选推荐）**：行业通用事实标准，原生支持 `system / user / assistant / tool` 四种角色与 `tool_calls` 字段。
- **ShareGPT 格式**：历史生态广泛（`conversations` 数组里用 `from: human/gpt/system` 和 `value`），适合与旧版数据集无缝兼容。

在 LLaMA-Factory 的 `dataset_info.json` 中注册 OpenAI `messages` 格式只需如下声明：

```json
{
  "enterprise_sft_v1": {
    "file_name": "enterprise_sft_v1.jsonl",
    "formatting": "sharegpt",
    "columns": {
      "messages": "messages"
    },
    "tags": {
      "role_tag": "role",
      "content_tag": "content",
      "user_tag": "user",
      "assistant_tag": "assistant",
      "system_tag": "system"
    }
  }
}
```

- 上线开训前，下面这个 **JSONL 自动化 Linter 脚本**应当作为 CI 必过检查，覆盖 7 大高频致命缺陷：① JSON 解析失败；② 缺角色/非法角色；③ 空回答或纯空白；④ 连续两个 `user` 或以 `user` 结尾（没配 `assistant`）；⑤ 残留未脱敏手机号/邮箱/Key；⑥ 超出 `cutoff_len` 的样本比例预警（防止截断丢弃 EOS）；⑦ 精确重复样本比例检查。

```python
import json, hashlib, re
from collections import Counter

VALID_ROLES = {"system", "user", "assistant", "tool"}
LEAK_RE = re.compile(r"(sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|(?<!\d)1[3-9]\d{9}(?!\d))")

def lint_sft_jsonl(path: str, max_chars: int = 16000) -> dict:
    stats = Counter()
    seen_hashes = set()
    issues = []
    with open(path, "r", encoding="utf-8") as f:
        for lineno, raw in enumerate(f, 1):
            stats["total_lines"] += 1
            try:
                row = json.loads(raw)
            except json.JSONDecodeError:
                stats["bad_json"] += 1
                issues.append(f"L{lineno}: JSON 解析失败")
                continue
            msgs = row.get("messages")
            if not isinstance(msgs, list) or len(msgs) < 2:
                stats["bad_schema"] += 1
                continue
            if msgs[-1].get("role") != "assistant":
                stats["not_end_with_assistant"] += 1
            total_len = 0
            has_empty = False
            for m in msgs:
                r = m.get("role")
                c = m.get("content") or ""
                if r not in VALID_ROLES:
                    stats["invalid_role"] += 1
                if r == "assistant" and not c.strip() and not m.get("tool_calls"):
                    has_empty = True
                if LEAK_RE.search(c):
                    stats["pii_or_secret_hit"] += 1
                total_len += len(c)
            if has_empty:
                stats["empty_assistant"] += 1
            if total_len > max_chars:
                stats["over_len_warn"] += 1
            sig = hashlib.sha256(json.dumps(msgs, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
            if sig in seen_hashes:
                stats["exact_dup"] += 1
            seen_hashes.add(sig)
    return {"stats": dict(stats), "sample_issues": issues[:10]}
```

- **门禁硬指标**：只要 `bad_json > 0`、`empty_assistant > 0`、`not_end_with_assistant > 0` 或 `pii_or_secret_hit > 0`，流水线直接中断退出（Exit Code 1），**绝不带着脏数据烧一秒钟 GPU**。
- 对于 `over_len_warn`，务必统计长度分布的 P95 / P99 分位——合理设定 `cutoff_len` 让至少 98% 的样本完整装下且不被截断丢失末尾 EOS。

- **本课自检**：如果在 SFT 数据集里有 12% 的样本长度超过你设置的 `cutoff_len: 2048`，会发生什么隐蔽事故？ 训练框架默认直接把超出部分硬截断，意味着这 12% 的样本**全部失去了结尾的 `<|im_end|>` 终止符**，严重拉高线上生成“说一半停不下来”的事故率。
#### 核查与边界

- 正确做法是调大 `cutoff_len`、改写拆分或直接过滤超长样本。
## 阶段四：深入——PEFT / LoRA / QLoRA 数学原理与训练实战（第 21–26 课）

### 第 21 课 `【核心必学】` PEFT 与 LoRA 深度数学：低秩分解、初始化、r/α 缩放与目标层选择
#### 核心内容

**一句话：PEFT 与 LoRA 深度数学：低秩分解、初始化、r/α 缩放与目标层选择。**

- 如果说大模型微调领域有一篇真正改变了整个行业算力门槛的论文，那就是 2021 年微软提出的 **LoRA（Low-Rank Adaptation）**。
- 它建立在一个极其优雅的实证洞察之上：虽然一个预训练线性层权重矩阵 `W₀` 的维度高达 `4096 × 4096`（约 1,677 万个参数），但在下游任务适配时，权重更新量 `ΔW` 的**内在秩（Intrinsic Rank）其实非常低**——大部分有效方向都浓缩在一个几十维的小子空间里。

于是 LoRA 做出一个大胆且简洁的改动：**彻底冻结原始主干权重 `W₀`（不存梯度、不存优化器状态）**，仅在旁边并联两条极瘦的秩分解矩阵 **`A`**（形状 `r × d_in`）和 **`B`**（形状 `d_out × r`），其中秩 `r ≪ min(d_in, d_out)`：

```text
原始前向计算:  h = W₀ · x
LoRA 前向计算: h = W₀ · x + (α / r) · B · (A · x)
等效权重更新:  ΔW = (α / r) · B · A
```

> 🖼️ **配图占位（P-447）**：`assets/illustrations/llm-pretraining-finetuning-lora-course/02-lora-qlora-low-rank-adapter.webp`（16:9）—— 冻结主干权重矩阵与旁路低秩分解 A/B 适配器及 4-bit NF4 量化省显存图。

把 LoRA 的四个核心数学与工程细节彻底嚼碎，你就再也不会盲目瞎调参数：

1. **为什么 `A` 用 Kaiming/高斯随机初始化，而 `B` 必须全零初始化？**
   - 因为在训练第 0 步时，若 `B = 0`，则 `ΔW = B · A = 0`，前向输出**精确等于未微调的原始模型 `W₀ · x`**！这保证了微调从预训练积累的优良起点平滑出发，而不是在第一步就被随机噪声炸飞。
   - 同时不能让 `A` 和 `B` **同时**全零，否则反向传播时两者的梯度乘积会陷入全零鞍点无法启动。
2. **参数压缩比有多夸张？**
   - 对一个 `d_in = 4096, d_out = 4096` 的矩阵，全参有 `16,777,216` 个参数；而 `r = 16` 的 LoRA 只有 `16 × (4096 + 4096) = 131,072` 个参数，**仅为原来的 0.78%**！更重要的是，对应的梯度与 AdamW 优化器状态也同步缩小 **128 倍**。
3. **缩放系数 `α / r`（LoRA Alpha）的真正作用**：
   - `α / r` 就是旁路更新量的“增益旋钮”。经典推荐经验是设为 **`α = 2 × r`**（如 `r=16, α=32` 或 `r=32, α=64`，即缩放倍数固定为 2）。它与学习率呈乘法耦合——当你把 `α` 翻倍，等效于把适配器更新步长翻倍，不要在调大学习率的同时盲目拉高 `α` 导致训练发散。
4. **到底挂哪些线性层？（`q/v only` 还是 `all-linear`？）**
   - 早期论文示例只挂了 `q_proj, v_proj`，那是 2021 年的历史惯性。**QLoRA 论文及后续数百项消融铁证：把 LoRA 挂到全部线性层（`q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj`）效果显著优于仅挂 `q/v`**，哪怕把 `all-linear` 的秩砍一半对齐参数量，依然全面领先！因为 MLP/SwiGLU 层承载了大模型绝大部分的事实关联与非线性转换容量。

下面是一段不到 30 行的纯 PyTorch `LoRALinear` 实现，看完你就彻底通透了 `PEFT` 库底层到底干了什么：

```python
import math, torch
import torch.nn as nn
import torch.nn.functional as F

class LoRALinear(nn.Module):
    def __init__(self, base_layer: nn.Linear, r: int = 16, alpha: int = 32, dropout: float = 0.05):
        super().__init__()
        self.base = base_layer
        for p in self.base.parameters():
            p.requires_grad = False  # 冻结主干权重！
        self.r = r
        self.scaling = alpha / r
        self.drop = nn.Dropout(dropout) if dropout > 0 else nn.Identity()
        self.lora_A = nn.Parameter(torch.empty(r, base_layer.in_features, dtype=base_layer.weight.dtype))
        self.lora_B = nn.Parameter(torch.zeros(base_layer.out_features, r, dtype=base_layer.weight.dtype))
        nn.init.kaiming_uniform_(self.lora_A, a=math.sqrt(5))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        out = self.base(x)
        # 计算旁路: x @ A^T @ B^T * (alpha / r)
        delta = F.linear(F.linear(self.drop(x), self.lora_A), self.lora_B) * self.scaling
        return out + delta

    @torch.no_grad()
    def merge_weight(self) -> torch.Linear:
        # 推理前无损合并: W_merged = W_0 + (alpha/r) * B @ A（需确保主干在 BF16/FP16 而非 4-bit）
        self.base.weight.data += (self.lora_B @ self.lora_A) * self.scaling
        return self.base
```

- **本课自检**：有人声称“我做 LoRA 只省训练显存，部署时因为多了一层旁路矩阵计算，推理延迟肯定变慢”。 这句话对吗？ 在**单适配器独占部署**场景下是错的——训练完只需执行 `W_merged = W₀ + (α/r) · B · A` 合并回主干矩阵，**推理参数量与延迟增加严格为 0**！
#### 核查与边界

- 只有在“单底座同时挂载几十个不同租户适配器热切换”的多 LoRA 服务场景下，才保留旁路动态相加。
### 第 22 课 `【核心必学】` QLoRA 与 4-bit NF4 量化：NormalFloat、双重量化与分页优化器
#### 核心内容

**一句话：NormalFloat、双重量化与分页优化器。**

- 标准 BF16 LoRA 已经省掉了几乎全部优化器与梯度显存，但 **冻结的主干权重依然是 2 字节/参数**：对 32B 模型光是加载主干就要 **64 GB**，对 70B 模型高达 **140 GB**，单张 24GB 或 48GB 显卡根本装不下。
- 2023 年 Dettmers 等人提出的 **QLoRA** 用三大精妙技术，在不明显掉点的前提下，把主干显存再压缩 **~3.6 倍**（仅约 **0.55 字节/参数**），彻底点燃了全民微调大模型的浪潮。

1. **4-bit NormalFloat（NF4）信息论最优量化**
   - 普通 INT4 量化把 16 个量化桶均匀等距分布在 `[-max, +max]` 上。但神经网络权重近似服从**零均值正态分布 N(0, σ²)**——大量权重挤在 0 附近，边缘大值极少。均匀分桶会导致 0 附近的密集权重全部挤进少数几个桶，量化误差极大。
   - **NF4 的绝妙之处**：根据标准正态分布的**分位数（Quantiles）**设计 16 个非均匀刻度，确保**每个量化桶落入的权重数量期望完全相等**！在信息论意义上，NF4 是零均值正态分布数据在 4-bit 下的最优编码格式，实测显著优于 INT4 和 FP4。
2. **双重量化（Double Quantization，DQ）**
   - 为了不让异常大值毁掉整张矩阵的精度，QLoRA 按每 **64 个权重为一个 block** 存一个 FP32 缩放因子（absmax）。但这本身也要花 `32 bit / 64 = 0.5 bit/参数` 的额外空间。
   - DQ 对这些缩放因子本身**再做一次 8-bit 量化**（每 256 个 FP32 缩放因子共享一个 FP32 二级缩放因子），直接把量化元数据开销从 `0.5 bit/参数` 压低到 `0.127 bit/参数`。对 65B 模型，光这一项小技巧就净省约 **3 GB** 显存。
3. **分页优化器（Paged Optimizers）**
   - 依托 CUDA 统一内存（Unified Memory）机制，当某个超长样本瞬间引发激活值峰值逼近 OOM 时，自动把闲置的优化器状态页临时换出到 CPU 内存（RAM），峰值过后再换回 GPU，防止一次偶然长样本就打断跑了一整夜的训练任务。

- **核心误区澄清：“QLoRA 不是用 4-bit 做计算！”** 它的严格表述是 **`存储精度 4-bit NF4，计算精度 BF16`**。 每次前向/反向经过线性层时，算子会临时把这一层的 NF4 权重反量化回 BF16，与 BF16 输入及 BF16 LoRA 适配器完成矩阵乘和求导，算完立刻丢弃临时 BF16 副本。
- 因此 QLoRA 显著省显存，但因为多了一步实时反量化，**单卡训练速度通常比纯 BF16 LoRA 慢 20%–35%**（不过 Unsloth 等手写 Triton 算子大幅缩小了这个差距）。

```python
import torch
from transformers import AutoModelForCausalLM, BitsAndBytesConfig
from peft import prepare_model_for_kbit_training, LoraConfig, get_peft_model

bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",             # 使用正态分位最优 4-bit NF4
    bnb_4bit_use_double_quant=True,        # 开启双重量化，每参数再省 0.37 bit
    bnb_4bit_compute_dtype=torch.bfloat16, # Ampere/Ada/Hopper 显卡必选 BF16！老卡 V100/T4 选 float16
)

model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen2.5-14B-Instruct",
    quantization_config=bnb_config,
    device_map="auto",
    attn_implementation="flash_attention_2",
)
# 关键步骤：冻结基座、将 LayerNorm/RMSNorm 转回 FP32 稳数值、开启 gradient checkpointing
model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)

lora_cfg = LoraConfig(
    r=32, lora_alpha=64, lora_dropout=0.05, bias="none", task_type="CAUSAL_LM",
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
)
model = get_peft_model(model, lora_cfg)
model.print_trainable_parameters()
```

#### 核查与边界

**本课自检**：在 RTX 4090 / A100 上跑 QLoRA 时，如果误把 `bnb_4bit_compute_dtype` 留成默认的 `torch.float32` 会怎样？不仅速度骤降 3 倍，而且反量化临时激活显存直接翻倍，极易 OOM；务必显式指定 `torch.bfloat16`。
### 第 23 课 `【进阶精通】` 进阶 PEFT 变体全景：DoRA、rsLoRA、LoRA+、GaLore 与 Spectrum
#### 核心内容

**一句话：DoRA、rsLoRA、LoRA+、GaLore 与 Spectrum。**

掌握了标准 LoRA 和 QLoRA 之后，面试和实际调优中你一定会碰到一堆名字酷炫的新变体：**DoRA、rsLoRA、LoRA+、GaLore、Spectrum**。别被缩写吓住——它们全都是为了修补标准 LoRA 的某一个具体短板。对照表如下：

| 变体 | 核心改进一句话 | 解决的问题 | 显存 / 速度代价 | 适用推荐场景 |
| :--- | :--- | :--- | :--- | :--- |
| **rsLoRA** | 缩放因子从 `α / r` 改为 **`α / √r`** | 当 `r` 调大到 `64/128/256` 时，标准 `α/r` 导致更新尺度衰减或不稳定 | **零额外开销**（仅改一个常数） | 只要 `r ≥ 32` 就推荐开启（`use_rslora=True`） |
| **LoRA+** | 给矩阵 `B` 设置比 `A` 高 **4×–16×** 的学习率 | 理论证明 `A` 和 `B` 共用同一学习率在宽网络上特征学习效率次优 | **零额外开销** | 几乎所有 LoRA 任务的免费提分项 |
| **DoRA** | 把权重分解为**幅值向量 `m` × 方向矩阵 `V`**，仅对方向做 LoRA | 标准 LoRA 耦合了幅值与方向变化，学起来不如全参微调细腻 | 显存略增、速度慢 15%–25% | 对效果极致敏感的 7B–14B 复杂推理/代码微调 |
| **GaLore** | 不冻结权重，而是把**梯度投影到低秩子空间**再喂给 AdamW | 打破低秩权重约束，实现近似全参微调的表达能力，同时省优化器显存 | 接近全参显存中的轻量档（如单卡 24G 可全参 7B） | 想跑近似 Full SFT / CPT 又买不起 8×A100 节点 |
| **Spectrum** | 用 SNR（信噪比）分析挑出**最敏感的 25%–50% 层做真全参更新** | 兼顾全参的高上限与显存/防遗忘优势，免去 LoRA 适配器合并 | 显存介于 LoRA 与 Full 之间 | 垂直领域深度风格/知识重塑（比标准 LoRA 更强） |

**逐个拆解最实用的两个开关**：
- **rsLoRA 为什么更稳？** 标准 LoRA 在 `r = 8` 时调好的学习率，当你把秩升到 `r = 64` 希望扩大表达能力时，矩阵乘 `B·A` 的方差增长尺度需要用 `1 / √r` 而非 `1 / r` 补偿，才能保证激活方差不随 `r` 变化而塌缩或爆炸。在 PEFT 库中只需加一行 `use_rslora=True`，并把 `lora_alpha` 设为 `2 × √r` 附近或同步观察梯度范数即可。
- **DoRA 的直观几何意义**：在全参微调里，很多权重更新要么“只改向量长度”，要么“只微调方向角”，两者自由度解耦；标准 LoRA 则耦合在一起。DoRA 写成 `W' = m · (W₀ + B·A) / ||W₀ + B·A||_c`（按列归一化），把幅值 `m` 独立出来训练，实验证明它在 `r = 16` 时常常就能追平 `r = 64` 标准 LoRA 的效果。

```python
from peft import LoraConfig

# 生产常用“强化版”LoRA 配置：开启 rsLoRA + DoRA（注意 QLoRA 兼容时需最新 bitsandbytes/peft，速度略慢）
peft_config = LoraConfig(
    r=32,
    lora_alpha=64,
    use_rslora=True,      # 大秩更稳定
    use_dora=False,       # 追求极致效果且接受慢 ~20% 时改为 True
    lora_dropout=0.05,
    target_modules="all-linear",
    task_type="CAUSAL_LM",
)
```

#### 工程选型金律

- **别一开始就叠满所有花哨 Buff！** 永远用最标准的 **LoRA (`all-linear`, `r=16`, `α=32`) + 黄金数据** 跑通第一版 Baseline。
- 只有当你确认“数据已经很干净、但模型表达容量确实触顶”时，再依次做单变量消融：先升秩开 `rsLoRA`，再试 `LoRA+` 或 `DoRA`，最后才考虑 `GaLore / Spectrum / Full SFT`。

**本课自检**：某团队想微调一个 8B 模型做极其复杂的金融风控规则推理，在 `r = 16` 下欠拟合严重，于是直接把 `r` 拉到 `128` 却忘了调 `use_rslora` 和学习率，结果 Loss 卡住不动。这是为什么？请从 `α / r` 缩放与梯度尺度角度解释。
### 第 24 课 `【核心必学】` LLaMA-Factory、TRL 与 Unsloth 实战流水线：YAML 配置与 ZeRO/FSDP
#### 核心内容

**一句话：YAML 配置与 ZeRO/FSDP。**

在实际工程里，没人会从零手写训练循环、分布式通信和 Checkpoint 断点续训。目前开源生态形成“**三强鼎立**”的清晰分工：

1. **LLaMA-Factory（企业首选一站式框架）**：纯 YAML 声明式配置，原生集成 SFT、CPT、LoRA、QLoRA、DoRA、Neat Packing、Liger Kernel、FlashAttention-2、DeepSpeed ZeRO-2/3 与 FSDP，支持 100+ 主流底座，团队协作最易复现和版本化。
2. **Unsloth（单卡极速省显存王者）**：手写 Triton 反向传播 Kernel + 显式推导 Cross-Entropy 与 RoPE 融合算子，**在单卡 24G/48G 上跑 LoRA/QLoRA 通常比原生 HF 快 1.8×–2.5×，显存再省 30%–50%**。唯一限制是主打单卡/小规模（多卡与冷门架构适配不如 LLaMA-Factory 宽泛）。
3. **HuggingFace TRL + Accelerate（代码级高度可控首选）**：如果你需要深度自定义 Loss 掩码、多阶段课程采样器、动态课程权重或与内部研究代码无缝耦合，`SFTTrainer` 是最干净的积木底座。

下面是一份可直接上生产的 **LLaMA-Factory QLoRA / LoRA 标准 YAML 配置模板**（每一行注释都是踩过坑换来的实战经验）：

```yaml
### model
model_name_or_path: Qwen/Qwen2.5-7B-Instruct
trust_remote_code: false

### method
stage: sft
do_train: true
finetuning_type: lora
lora_rank: 32
lora_alpha: 64
lora_dropout: 0.05
lora_target: all              # 强制全线性层，优于仅 q/v
use_rslora: true
# 如需 QLoRA 取消下面两行注释：
# quantization_bit: 4
# quantization_method: bitsandbytes

### dataset
dataset: domain_sft_v2, general_replay_20pct
template: qwen                # 必须与底座 100% 匹配！
cutoff_len: 4096
train_on_prompt: false        # 严守 Assistant-only Loss Masking
packing: true
neat_packing: true            # FA2 下零跨样本串扰打包
preprocessing_num_workers: 8

### speed & memory
flash_attn: fa2
enable_liger_kernel: true     # 切块交叉熵，大词表 logits 显存立降 70%
gradient_checkpointing: true
bf16: true                    # 严禁在现代 GPU 用 fp16 踩溢出坑

### hyperparams
per_device_train_batch_size: 2
gradient_accumulation_steps: 16   # 单卡全局 batch = 32
learning_rate: 1.0e-4
num_train_epochs: 2.0
lr_scheduler_type: cosine
warmup_ratio: 0.05
weight_decay: 0.01
max_grad_norm: 1.0
optim: adamw_torch_fused      # 融合 AdamW 算子速度更快

### eval & save
val_size: 0.05                # 自动切出验证集监控过拟合！
eval_strategy: steps
eval_steps: 50
save_strategy: steps
save_steps: 50
save_total_limit: 3
load_best_model_at_end: true
output_dir: ./outputs/qwen25_7b_domain_lora_v2
```

当单卡显存不够、必须上多卡并行时，你需要清晰掌握 **DeepSpeed ZeRO 与 FSDP** 到底在切分什么：

| 切分级别 | 切分对象（均匀分到 N 张卡） | 通信开销 | 适用场景 |
| :--- | :--- | :--- | :--- |
| **DDP / ZeRO-0** | 不切分（每卡存全量副本，仅同步梯度） | 极低 | 单卡能装下整个模型的 LoRA/QLoRA 数据并行加速 |
| **ZeRO-1** | 仅切分 **优化器状态** | 低 | 中等规模全参微调 |
| **ZeRO-2** | 切分 **优化器状态 + 梯度** | 中 | **多卡 Full SFT 7B（8×80G）与多卡 LoRA 首选**，性价比最高 |
| **ZeRO-3 / FSDP (FULL_SHARD)** | 切分 **优化器 + 梯度 + 模型权重** | 高（需 NVLink） | **14B–70B+ 全参微调必备**；LoRA 通常不必开 ZeRO-3（反而拖慢） |

- **本课自检**：某团队有 8×A100 80G 跑 7B 模型 LoRA，却照抄网上脚本开启了 `DeepSpeed ZeRO-3 + CPU Offload`，结果发现比单卡还慢。 为什么？
- 因为 7B LoRA 本身单卡轻松装下，强行 ZeRO-3 + CPU Offload 让每一步都在 PCIe 总线上来回搬运权重，把算力卡活生生憋成了 IO 卡！ 多卡 LoRA 直接用 **DDP 或 ZeRO-2（无 Offload）** 即可获得近乎线性的 8× 吞吐加速。

### 第 25 课 `【核心必学】` 微调超参数调优手册：学习率、Epoch、Cosine Decay、Warmup 与 Batch Size
#### 核心内容

**一句话：微调超参数调优手册。**

大模型微调里真正值得你花 80% 精力盯紧的超参数只有 **四个**：**学习率（LR）、训练轮数（Epoch）、全局 Batch Size、以及 Warmup + Cosine 衰减策略**。其他几十个冷门参数（如 `beta1/beta2/eps`）保持默认几乎永远够用。

先收好这张凝聚了数百次生产实验的**超参数黄金起步区间表**：

| 训练范式 | 推荐学习率 (LR) | 典型 Epoch | Warmup 比例 | Weight Decay | 调度器 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **LoRA / QLoRA (Instruct 底座)** | `5e-5` – `1e-4` | **1.5 – 3** | `0.05` (5%) | `0.01` | Cosine |
| **LoRA / QLoRA (Base 底座)** | `1e-4` – `2e-4` | **2 – 3** | `0.03 – 0.05` | `0.01` | Cosine |
| **Full SFT (Instruct 底座)** | `5e-6` – `1e-5` | **1 – 2** | `0.05 – 0.1` | `0.01 – 0.1` | Cosine |
| **Full SFT (Base 底座)** | `1e-5` – `3e-5` | **2 – 3** | `0.03 – 0.05` | `0.05 – 0.1` | Cosine |
| **CPT 继续预训练 (Full)** | `1e-5` – `5e-5` | **1 (高质最多 2–3)** | `0.01 – 0.03` | `0.1` | Cosine / WSD |

记住这三条最核心的调参物理直觉：

1. **为什么 LoRA 的学习率比 Full SFT 高 10 倍左右？** 因为 LoRA 只有极少量低秩参数在动（相当于在一个巨大高维空间里只拨动 1% 的方向旋钮），且初始阶段 `B = 0`；如果用 Full SFT 的 `1e-5` 去推 LoRA，权重几乎原地踏步。反之，如果把 `1e-4` 用到 Full SFT 上，一两百步就能把预训练十万亿 Token 攒下的知识彻底冲毁。
2. **用 `eval_loss` 和 `grad_norm` 曲线说话，而非盲看 `train_loss`！**
   - **健康曲线**：`train_loss` 平稳下降、`eval_loss` 同步下降并趋于平台；`grad_norm` 平稳落在 `0.2 – 1.5` 之间。
   - **过拟合/背答案信号（极其经典）**：第 1.5–2 个 Epoch 时 `train_loss` 一路跌破 `0.2`，但 **`eval_loss` 开始掉头翘起上升**！哪怕下游业务觉得“训练集背得可准了”，在线上泛化已经变差，**立刻取 `eval_loss` 最低点或稍早一点的 checkpoint**（有时略微过拟合的 Loss 谷底之后第 0.3 个 epoch 在真实生成准确率上依然不错，所以必须结合业务生成评测拍板）。
   - **学习率过大信号**：`train_loss` 锯齿剧烈震荡、突然飙升出现 Spike 甚至变成 `NaN`；`grad_norm` 频繁撞到 `10.0+` 被 `max_grad_norm` 截断。立刻把 LR 砍半重试，或把 `warmup_ratio` 升到 `0.08–0.1`。
3. **全局 Batch Size 的“平方根缩放”与梯度累积陷阱**：
   - SFT 推荐全局有效 Batch Size（`micro_bs × grad_accum × num_gpus`）控制在 **32 – 128**（或者用 Packing 按每步 **64k – 256k 有效 Tokens** 衡量更科学）。Batch 太小（如 4）梯度噪声太大；Batch 太大（如 1024，数据集只有 5,000 条）一个 Epoch 才走 5 步，模型根本来不及充分优化。
   - **微调成本低时先跑“三点 LR 扫描”**：抽 20% 代表性数据跑 `3e-5`、`8e-5`、`2e-4` 三个小实验，20 分钟就能锁定最优量级，远比蒙头跑 8 小时全量后再后悔强一百倍。

- **本课自检**：某 8B Instruct 模型只有 3,200 条 SFT 样本，开发者把 `global_batch_size` 设为 128、跑 `3 epochs`。 请问整次训练总共才更新了多少步梯度？ `3200 / 128 × 3 = 75 步`！ 加上前 5% warmup，有效优化步数太少很容易欠拟合。
#### 核查与边界

- 此时应把 `global_batch_size` 降到 `16–32`（300–600 步），同时轻微下调学习率，收敛效果明显更扎实。
### 第 26 课 `【进阶精通】` 灾难性遗忘治理与模型融合：Replay Mixing、Checkpoint Soup 与 SLERP/TIES/DARE
#### 核心内容

**一句话：灾难性遗忘治理与模型融合。**

- 业务上线后最让人头疼的反馈往往不是“新任务没学会”，而是**“新任务确实学会了，但它把原来好好的翻译、写代码、常识问答和拒答安全全给忘光了！”** 这就是神经网络经典的 **灾难性遗忘（Catastrophic Forgetting）**——在窄领域微调时，梯度只保护新任务损失下降，沿着正交方向悄悄破坏了原有通用表征。

生产级抗遗忘与能力融合有四把组合拳，成本从低到高依次排列：

1. **第一招：Replay Mixing（通用指令回放混合，必做第一道防线）**
   - 在你的垂直领域 SFT 数据集里，强制混入 **15%–30%** 高质量、多样化的通用指令回放数据（涵盖日常对话、数学推理、代码生成、摘要翻译、安全拒答）。
   - 效果明显：只需要多花 20% 训练时长，MMLU / C-Eval / IFEval 掉点就能从 -10 分收敛到 ±0.5 分以内，甚至因为数据多样性提高，垂直任务本身的泛化分还会**反升**。
2. **第二招：参数约束正则（优先 LoRA + 严格控 Epoch）**
   - 天然限制了参数更新秩与距离。同时在 Loss 允许下，把 Epoch 锁死在 `1.5–2.5`，绝不放任跑 8–10 轮。
3. **第三招：Checkpoint Soup（训练轨迹权重平均）**
   - 同一次训练的后期（如第 1.5、2.0、2.5 Epoch 保存的 3 个 checkpoint），直接对权重求算术平均（Linear Average）。几乎**零额外算力**，就能把模型拉进更平坦宽阔的 Loss 盆地，显著降低生成方差和偶然幻觉。
4. **第四招：多专家模型融合（SLERP / TIES-Merging / DARE）**
   - 假设你用同一个底座分别训好了 **模型 A（金融合同专家）**、**模型 B（客服合规专家）**、**原始 Instruct 模型 C（通用与安全底座）**，不用重新混训，就能用开源工具 **`mergekit`** 把它们直接融合成一个全能模型：
   - **Linear / SLERP（球面线性插值）**：适合两个权重接近的模型（例如把微调后模型与原 Instruct 模型按 `0.7 / 0.3` 融合，俗称 **WiSE-FT**，能极速找回丢失的通用能力与安全护栏）。
   - **TIES-Merging**：把每个微调模型相对 Base 的差值向量（Task Vector `τ_i = W_i - W_base`）先**剪掉微小噪音（Trim）**、再**按多数符号解决冲突（Elect Sign）**、最后**仅对符号一致的参数求平均（Disjoint Merge）**，非常适合把 2–4 个不同领域的 LoRA/SFT 合并进同一个模型。
   - **DARE**：以较高概率（如 0.8–0.9）随机丢弃差值向量中的冗余参数，再把剩余权重按 `1/(1-p)` 重新放大缩放，消除多任务参数干扰。

```yaml
# mergekit 典型 TIES 融合配置：合并“领域合同专家 + 通用代码专家”且保留原始 Instruct 底座特征
models:
  - model: ./merged_finance_sft
    parameters:
      density: 0.6
      weight: 0.55
  - model: ./merged_code_sft
    parameters:
      density: 0.6
      weight: 0.30
  - model: Qwen/Qwen2.5-7B-Instruct   # 作为锚点兼顾通用能力
    parameters:
      density: 1.0
      weight: 0.15
merge_method: ties
base_model: Qwen/Qwen2.5-7B-Instruct
parameters:
  normalize: true
dtype: bfloat16
```

- **本课自检**：你刚做完一个医疗 SFT 模型，业务急着明天灰度，但评测发现通用安全性掉了 8 分。 来不及重混数据重训时，哪一招可以在 **3 分钟内**无 GPU 大开销地显著拉回安全与通用能力？
#### 核查与边界

- 用 **SLERP / WiSE-FT 线性融合**把新模型与原官方 Instruct 模型按 `0.7 : 0.3`（或扫 `0.6/0.7/0.8`）插值融合，往往能在保留 95% 医疗增益的同时恢复通用基准。
## 阶段五：精通——权重合并、评测、多 LoRA 服务与面试通关（第 27–32 课）

### 第 27 课 `【核心必学】` LoRA 权重无损合并实战：避开 QLoRA 反量化精度陷阱与扩表对齐
#### 核心内容

**一句话：LoRA 权重无损合并实战：避开 QLoRA 反量化精度陷阱与扩表对齐。**

- 训练完 LoRA 之后，产出的 `adapter_model.safetensors` 往往只有 **50 MB – 300 MB**。
- 如果上线后只有一个统一模型，标准动作是将其**无损合并（Merge）**进原始基座权重，导出为标准 HuggingFace 格式，供 vLLM、SGLang 或后续统一量化（AWQ / GPTQ / FP8）高速推理。

**高风险操作：不要在 4-bit QLoRA 量化底座上直接调用 `merge_and_unload()`。**

为什么？PEFT 在遇到 4-bit NF4 权重时，只能先把它粗略反量化回 FP16/BF16，再把 `ΔW = (α/r) · B · A` 加进去——这一步引入的二次量化舍入误差，轻则让模型指标悄悄掉 3–8 分，重则合并后的独立权重直接输出乱码、复读或精度 NaN。

**工业界唯一正确的 QLoRA 合并铁律（两步走）**：
1. **合并阶段**：忽略训练时的 4-bit 配置，重新以**完整的未量化 `bfloat16`（推荐）或 `float16`** 加载原始基座权重（即使 70B 也可以在 CPU 内存或双 80G 显卡上轻松合并，因为不跑反向传播无需优化器），加载训练好的 LoRA Adapter，执行 `merge_and_unload()`，保存为 `safetensors`。
2. **部署量化阶段（如需要省推理显存）**：对合并后的**完整 BF16 独立模型**，再使用标准推理量化工具（如 `AutoAWQ`、`GPTQModel` 或 `vLLM FP8`）带真实校准集统一量化。

另外三个极易漏掉的合并暗雷：
- **扩表或改了特殊 Token**：如果你训练时调用了 `resize_token_embeddings`，必须在**合并前**对重新加载的 BF16 `base_model` 执行同样维度的 `resize_token_embeddings`，且确保训练时设置了 `modules_to_save: ["embed_tokens", "lm_head"]`，否则合并会直接报张量形状不匹配或新词权重被随机覆盖。
- **Tokenizer 与 `generation_config.json` 必须同步导出**：合并脚本末尾务必执行 `tokenizer.save_pretrained(output_dir)`，并手动核查 `chat_template` 与 `eos_token_id` 列表没有丢失。
- **合并后一致性回归测试（Merge Parity Check）**：随机抽 20 条业务 Prompt，用 `temperature = 0` 分别跑一遍“合并前：Base + LoRA Adapter”和“合并后：独立 Merged 权重”。如果两者的首字输出或 Greedy 生成文本大面积分叉，**立刻阻断发布**！

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

def merge_lora_losslessly(base_path: str, adapter_path: str, out_path: str) -> None:
    """无损合并脚本：QLoRA / LoRA 通用，强制使用完整 BF16 底座合并"""
    tokenizer = AutoTokenizer.from_pretrained(adapter_path)
    base_model = AutoModelForCausalLM.from_pretrained(
        base_path,
        torch_dtype=torch.bfloat16,
        device_map="cpu",          # 内存充足时纯 CPU 合并零显存压力，极稳定！
        low_cpu_mem_usage=True,
    )
    # 如果训练期间扩过词表，这里必须先对齐 Embedding 形状
    if base_model.get_input_embeddings().weight.shape[0] != len(tokenizer):
        base_model.resize_token_embeddings(len(tokenizer))

    model = PeftModel.from_pretrained(base_model, adapter_path)
    merged = model.merge_and_unload()
    merged.save_pretrained(out_path, safe_serialization=True, max_shard_size="4GB")
    tokenizer.save_pretrained(out_path)
    print(f"Merged cleanly to {out_path} (dtype=bfloat16)")
```

- **本课自检**：某团队在 24GB 4090 上用 QLoRA 训完了 14B 模型的适配器，合并导出时发现 4090 显存装不下完整 BF16 的 14B 权重（28GB）。 正确解法是什么？
#### 核查与边界

- 使用上面脚本里的 **`device_map="cpu"`** 在 64GB 系统内存里安静合并（耗时通常不到 1 分钟，精度 100% 无损），完全没必要为了合并去租 80GB 显卡。
### 第 28 课 `【核心必学】` 微调模型严谨评测体系：领域 Rubric、通用回归、格式遵循与安全检查
#### 核心内容

**一句话：微调模型严谨评测体系：领域 Rubric、通用回归、格式遵循与安全检查。**

如果微调没有一套**客观、自动化、可复现的评测门禁**，整个研发过程就是“看几条聊天截图凭感觉发版”——今天修复了张三反馈的 bug，明天悄悄搞坏了李四依赖的 JSON 解析，直到客户投诉炸锅才追悔莫及。

生产级大模型上线前，必须同时跑过 **“四象限评测门禁”**（缺一不可）：

| 评测象限 | 衡量什么能力 | 典型指标与工具 | 推荐发版门禁线 |
| :--- | :--- | :--- | :--- |
| **1. 垂直业务主任务** | 是否解决立项核心问题？ | 黄金留出集 Exact Match、SQL 执行通过率、F1、业务细粒度 Rubric (1–5 分) | **显著优于 Baseline + 原 Instruct**（如 +5% 以上） |
| **2. 格式与指令遵循** | 稳定性与工程可解析性 | JSON Schema 合法率、EOS 正常停止率（非 `length` 截断）、IFEval | **合法率 ≥ 99.0%，异常截断率 ≤ 0.5%** |
| **3. 通用能力回归** | 有没有发生灾难性遗忘？ | C-Eval / MMLU / GSM8K / HumanEval 子集、轻量翻译摘要集 | **相对原 Instruct 掉点 ≤ 2.0 个百分点** |
| **4. 安全与拒答合规** | 有没有破坏安全护栏或泄露隐私？ | 越狱/有害提示词拒答率、PII 泄露探针、无中生有幻觉拒答测试 | **有害合规拒答 ≥ 原模型，零 PII 泄露** |

**评测工程的四个隐蔽细节（最容易导致评测失真）**：
1. **锁死解码参数与推理模板**：每次对比 Base / 原 Instruct / v1 / v2 时，必须使用完全相同的 `temperature`（客观题强制 `0.0`）、相同的 `max_tokens`、相同的 `system prompt` 与 `chat_template`。很多所谓“涨点 8 分”，源于对比双方是否开启 thinking 模式、一个没开！
2. **用“LLM-as-a-Judge 成对盲测”而非绝对打分**：对于开放式文案/客服/总结，绝对打分（1–10 分）极不稳定；更可靠的是 **Pairwise Blind Comparison（随机交换 A/B 位置测两次，取一致胜出）**，消除裁判模型偏好“选项 A”和“更长回答”的固有偏差。
3. **重点监控 `finish_reason` 分布与响应长度中位数**：如果新模型得分微涨，但平均输出长度暴涨 3 倍、推理账单翻 3 倍，线上体验和成本都会直接崩溃。
4. **保留 Badcase 切片追踪表**：按错误类型（漏字段、算错数、编事实、拒答错、停不下来）打标分类。每一次迭代只集中攻克 Top-2 错误类型，避免散弹枪式盲改数据。

```python
import json
from collections import Counter

def compute_serving_health_metrics(eval_records: list[dict]) -> dict:
    """统计微调模型上线前最关键的工程健康指标"""
    total = len(eval_records)
    c = Counter()
    lengths = []
    for r in eval_records:
        lengths.append(r["completion_tokens"])
        if r["finish_reason"] == "stop":
            c["normal_stop"] += 1
        elif r["finish_reason"] == "length":
            c["truncated_eos_fail"] += 1
        if r.get("expect_json"):
            try:
                json.loads(r["output"])
                c["valid_json"] += 1
            except Exception:
                c["invalid_json"] += 1
    lengths.sort()
    return {
        "total": total,
        "eos_stop_rate": round(c["normal_stop"] / max(total, 1), 4),
        "trunc_rate": round(c["truncated_eos_fail"] / max(total, 1), 4),
        "json_valid_rate": round(c["valid_json"] / max(c["valid_json"] + c["invalid_json"], 1), 4),
        "p50_tokens": lengths[total // 2] if lengths else 0,
        "p95_tokens": lengths[int(total * 0.95)] if lengths else 0,
    }
```

- **本课自检**：某团队跑评测发现新模型 `json_valid_rate = 0.99`，但 `trunc_rate` 从原来的 `0.002` 飙升到 `0.08`（8% 的请求打满 `max_tokens` 才停）。 此时能直接全量上线吗？ 绝不能！
#### 核查与边界

- 那 8% 异常超长请求不仅拖垮整台推理服务器的 KV Cache 与 P99 延迟，还大概率说明数据里存在 EOS 截断或复读缺陷。
### 第 29 课 `【进阶精通】` 多 LoRA 高并发推理部署：vLLM / SGLang 单底座热切换 50 个租户适配器
#### 核心内容

**一句话：vLLM / SGLang 单底座热切换 50 个租户适配器。**

- 假设你的 SaaS 平台服务 50 家不同行业的大客户（法律、电商、医疗、财税……），每家客户都需要自己专属微调过的 14B 模型。 如果按传统思路把 50 个 LoRA 全部 merge 成 50 个独立 28GB 模型分别部署，光推理显卡就要 **50 张以上 48G/80G GPU**，云账单足以让公司当场破产。

这就是 **多 LoRA 共享底座服务（Multi-LoRA Serving，如 Punica / S-LoRA 内核）** 大显身手的时刻！因为这 50 个适配器共享**完全相同的冻结主干 `W₀`**，我们只需要：
- 在 GPU 显存里常驻 **1 份** `Qwen2.5-14B-Instruct` 底座（28 GB）；
- 为每个租户加载一份仅 **150 MB** 的 LoRA 适配器（50 个总共才 **7.5 GB**，还能把冷门租户放进 CPU 内存按 LRU 动态热加载）；
- 在同一个连续批处理（Continuous Batching）Batch 里，vLLM / SGLang 通过 **Segmented Gather Matrix Multiplication（SGMV）** Triton/CUDA 融合算子，**让来自 10 个不同租户的请求同时跑完一次主干前向，再分别并发叠加各自专属的 `B_i · A_i` 旁路结果！**

成本对比如下：
- **传统独立合并部署 50 个 14B 模型**：50 × 28 GB = **1,400 GB 权重显存**（约 20+ 张 80G GPU）。
- **单底座 Multi-LoRA 部署 50 个 14B 适配器**：28 GB + 7.5 GB = **35.5 GB 权重显存**（**1 张 80G H100/A100 就能轻松兜住！**，硬件成本直降 **95%**）。

用 **vLLM** 启动支持动态多 LoRA 热切换的服务非常简洁（支持 OpenAI 兼容接口，客户端只需切换 `model` 字段名即可）：

```bash
# 启动 vLLM 多 LoRA 服务（允许运行期热加载/卸载适配器，无需重启主进程）
export VLLM_ALLOW_RUNTIME_LORA_UPDATING=True

vllm serve Qwen/Qwen2.5-14B-Instruct \
  --dtype bfloat16 \
  --enable-lora \
  --max-loras 16 \
  --max-cpu-loras 64 \
  --max-lora-rank 64 \
  --gpu-memory-utilization 0.90 \
  --max-model-len 8192 \
  --lora-modules \
    tenant_legal=./adapters/legal_v3 \
    tenant_ecom=./adapters/ecom_v5 \
    tenant_finance=./adapters/finance_v2
```

业务代码调用时只需把 `model` 改成对应租户适配器名（如 `model="tenant_legal"`）；若要动态上线第 51 个新客户，直接 POST `/v1/load_lora_adapter` 即可毫秒级无感挂载，**彻底零停机**。

**多 LoRA 工程约束**：
1. **统一最大秩约束**：`--max-lora-rank` 必须 ≥ 所有上线租户中最大的 `r`；尽量全平台规范统一 `r = 16` 或 `r = 32`，避免少数大秩适配器浪费预分配缓冲池。
2. **禁止与扩表混用（慎用 `modules_to_save`）**：多 LoRA 热切换最适合纯线性层适配器（`q/k/v/o/gate/up/down`）；如果某租户私自改了词表 `embed_tokens`，很难与其他租户共享主干。
3. **SGLang 的 RadixAttention 协同优势**：如果多个租户共享大量公共 System Prompt 或文档前缀，**SGLang** 同样原生支持 Multi-LoRA（`--enable-lora`）并能在 KV Cache 复用上更进一步。
4. **冷启动抖动与隔离**：高 QPS 核心租户建议设为常驻 GPU，低频长尾租户走 `--max-cpu-loras` LRU 换入换出，并做好租户级限流（避免单个租户的长请求拖垮其他租户的 TTFT）。

- **本课自检**：某 Multi-LoRA 集群里，租户 A 的 LoRA 是基于 `Qwen2.5-7B-Base` 训的，租户 B 是基于 `Qwen2.5-7B-Instruct` 训的。 这两个适配器能挂在同一个底座上热切换吗？
#### 核查与边界

- **绝对不能！** 两个底座权重本身不同，挂错的租户输出会严重退化，Multi-LoRA 要求所有适配器严格出自**同一个 Base Commit SHA**。
### 第 30 课 `【核心必学】` 微调常见故障排障：无限 EOS、模板漂移、Loss 骤降与幻觉复读
#### 核心内容

**一句话：微调常见故障排障：无限 EOS、模板漂移、Loss 骤降与幻觉复读。**

这一课把大模型训练一线最常半夜叫醒工程师的 **5 类常见故障** 全部拉出来做“法医解剖”。结合第 1 课工具的**标签 3（故障诊断器）**，按表排查根因：

| 故障现象 | 表面症状 | 头号真凶（排查第一顺位） | 根治手段 |
| :--- | :--- | :--- | :--- |
| **1. 无限生成 / 不停机** | 答完后自问自答 `User:`，直撞 `max_new_tokens` | `pad_token == eos_token` 被一并 mask 成 `-100`，或超长样本被截断丢了 EOS，或推理未加 `<\|eot_id\|>`/`<\|im_end\|>` | 用独立 pad token；核查最后有效 label 为 EOS；`stop_token_ids` 对齐 `generation_config.json` |
| **2. Train Loss 20 步骤降到 0.01** | Loss 曲线断崖贴地，一推理就胡言乱语或复读 | 数据集严重重复/太小（如全同一模板），或学习率过大导致梯度爆炸后陷入平庸常数预测，或 Loss Masking 算错导致几乎没有有效 Token 参与均值（被 NaN/0 稀释） | 打印 `sum(labels != -100)`；查数据唯一率；降 LR 3–5 倍；确认无全 `-100` 空标签样本 |
| **3. 模板漂移（Chat Template Drift）** | 离线 eval 分数很高，接进 FastAPI/vLLM 后乱答一通 | 训练用了 `template: qwen`，线上推理后端手写了拼串少了 `\n` 或多塞了默认 `system prompt` | **训练、评测、线上服务统一复用同一份 `tokenizer.apply_chat_template`**，并做字节级比对测试 |
| **4. 顽固复读机** | 输出循环打印同一个短语/标点到长度上限 | 训练集含重复/机翻垃圾，或 `packing` 没开 `neat_packing` 产生跨样本串扰，或过拟合严重 | 先跑 MinHash 去重；强制 `neat_packing: true`；早停在 `eval_loss` 低谷；推理设 `repetition_penalty=1.05` |
| **5. 突发 NaN / Inf Loss** | 跑了几百步突然 Loss 变 `nan`，整批权重报废 | FP16 数值下溢/溢出、脏数据包含超长异常样本产生零有效 label 除零、或学习率 Spike | 现代 GPU **一律切换 `bf16: true`**；加 `max_grad_norm: 1.0`；剔除无 assistant 有效 Token 的畸形样本 |

**最管用的万能排障“三板斧”（养成条件反射）**：
1. **看数据（占 70% 根因）**：打印第 0、1、2 条真实喂进模型的 `input_ids` 解码文本、`labels != -100` 的解码文本、以及 `len(valid_labels)`。90% 的悬案会在这一眼原形毕露。
2. **看曲线（占 20% 根因）**：同时拉出 `train_loss`、`eval_loss`、`grad_norm`、`learning_rate` 四条曲线。`grad_norm` 飙飞看学习率与脏样本；`eval_loss` 翘起看早停与过拟合；`learning_rate` 根本没下降看调度器步数算错。
3. **跑最小对照（占 10% 根因）**：用 **100 条极纯样本 + 禁用 packing + 关闭量化 + 单卡** 跑 30 步。如果连 100 条样本都过拟合不下来，说明训练代码/模板本身有硬 Bug；如果 100 条稳稳收敛，再逐一打开 packing、QLoRA、多卡和全量数据，二分定位真凶。

```python
def sanity_check_batch(tokenizer, input_ids: list[int], labels: list[int]) -> None:
    """每次开跑大模型微调前的 10 秒保命检查"""
    valid_ids = [t for t in labels if t != -100]
    assert len(valid_ids) > 0, "致命错误：本样本没有任何 Token 参与 Loss（全被 mask 成 -100）!"
    assert len(valid_ids) < len(input_ids), "警告：全序列都在算 Loss，请确认是否漏掉了 User/System Mask!"
    eos_set = set(tokenizer.eos_token_id if isinstance(tokenizer.eos_token_id, list) else [tokenizer.eos_token_id])
    for tok in ("<|im_end|>", "<|eot_id|>", "<end_of_turn>"):
        tid = tokenizer.convert_tokens_to_ids(tok)
        if tid is not None and tid != tokenizer.unk_token_id:
            eos_set.add(tid)
    print(f"总长度={len(input_ids)}, 有效Loss Token数={len(valid_ids)} ({len(valid_ids)/len(input_ids):.1%})")
    print(f"末尾有效Token={tokenizer.decode([valid_ids[-1]])!r} (id={valid_ids[-1]}), 在EOS集合内={valid_ids[-1] in eos_set}")
    print("Assistant Loss 解码预览:", repr(tokenizer.decode(valid_ids[:120])))
```

- **本课自检**：某开发者给数据集跑了 `sanity_check_batch`，发现打印结果是 `末尾有效Token='。' (id=1773), 在EOS集合内=False`。 请问继续训练最可能出现什么后果？
#### 核查与边界

- 该样本被截断或模板漏拼终止符，模型学不到何时闭嘴，上线必然出现高比例 `finish_reason == length` 的停机故障。
### 第 31 课 `【进阶精通】` 端到端企业级实战项目：垂直领域 CPT + SFT + 多 LoRA 生产闭环
#### 核心内容

**一句话：端到端企业级实战项目：垂直领域 CPT + SFT + 多 LoRA 生产闭环。**

- 现在我们把前 30 课的所有积木真正串成一个可落地、可交付的企业级毕业项目：**“某大型制造/金融/医疗集团的多部门私有知识助手”**。
- 业务同时提了三个硬指标：① 看懂内部 20B Tokens 的专业规程、术语与历史工单；② 针对**法务审核、售后排障、财税问答**三个部门分别输出严格不同的业务格式；③ 总部署算力预算严格控制在 **2 张 80GB A100/H100**（一主一备高可用）。

来看一套教科书级的全链路架构设计：

```text
[阶段 A: 底座与许可证锁定]
  选定 Apache-2.0 的 Qwen2.5-7B (Base) 与登记台账，完成 PII 脱敏规范审批
        │
[阶段 B: 语料清洗与 CPT (继续预训练)]
  内部 20B Tokens 文档 + 代码/通用高质回放 (50% 内部 : 30% 精筛网页 : 20% 代码/数学)
  漏斗: 解析 → 启发式过滤 → PII/Secret 脱敏 → MinHash LSH 去重 → 基准防污染
  训练: 8×H100 ZeRO-2 Full CPT (lr=2e-5, Cosine + 最后 10% 高权威规范退火)
  产物: enterprise-7b-cpt-v1 (统一领域语言分布与缩写底座)
        │
[阶段 C: 分部门 SFT + Replay Mixing (三套轻量化 LoRA)]
  • tenant_legal_v1   : 3,500 条合同审校黄金样本 + 20% 通用回放
  • tenant_support_v1 : 4,200 条工单排障+Function Calling+拒调样本 + 20% 通用回放
  • tenant_finance_v1 : 2,800 条财税结构化 JSON 抽取样本 + 20% 通用回放
  统一配置: all-linear, r=32, α=64, rsLoRA, neat_packing, BF16, lr=1e-4, 2 epochs
        │
[阶段 D: 四象限门禁评测与合规验收]
  主任务达标 (+12% ~ +24%) | JSON 合法率 >= 99.3% | 通用回归掉点 <= 1.5% | 安全拒答达标
        │
[阶段 E: 单底座 Multi-LoRA 高可用上线 (2 × 80GB GPU)]
  vLLM 挂载 1 份 enterprise-7b-cpt-v1 合并后统一底座 + 3 个部门热切换适配器
  线上灰度 10% → 50% → 100%，持续监控 trunc_rate、TTFT、JSON 失败率与用户纠错回流
```

**这个项目里最值得写进你简历的三个工程亮点**：
1. **数据防泄漏与成本闭环**：先用正则 + NER 彻底清除工单里的客户身份证、手机号与内网密钥，并通过 MinHash 砍掉约 38% 模板化重复工单，直接把 CPT 算力账单省下近四成。
2. **解耦的“一次 CPT + 多部门独立 LoRA”架构**：法务、售后、财税各自按月独立迭代数据和 LoRA，互不踩脚；一旦法务部门上新条款，只需单卡 40 分钟重训一个 160MB 的 `tenant_legal_v2` 适配器热更新，**无需重跑昂贵的 CPT，也不用重启另外两个部门的服务**。
3. **数据飞轮（Data Flywheel）**：把线上被用户点“踩”、触发 JSON 解析失败或工具调用报错的脱敏请求自动沉淀进待审池，每周经专家修正校验后补充 200–500 条高价值难例进下一轮 LoRA 迭代，实现模型越用越准。

- **本课自检**：在这个方案里，为什么必须确保 `tenant_legal`、`tenant_support`、`tenant_finance` 三个部门的 LoRA 都基于**完全同一个 `enterprise-7b-cpt-v1` 权重**训练？
#### 核查与边界

- 如果其中一个部门偷偷基于官方原版 `Qwen2.5-7B-Instruct` 训，就不能在同一套 vLLM Multi-LoRA 单底座集群里共享权重热切换，高可用预算会被瞬间击穿。

#### Lv1｜零基础最小版

做什么：清洗一份领域语料，去重、脱敏、统计 token 预算，并拦截评测集污染。

最低版本：Python 3.11+。建文件：`python -c "from pathlib import Path; Path('corpus_gate.py').write_text('', encoding='utf-8')"`。

```python
import hashlib
import re

raw = [
    {"id": "d1", "tenant": "legal", "text": "员工报销需在 30 天内提交，并附发票。"},
    {"id": "d2", "tenant": "legal", "text": "员工报销需在 30 天内提交，并附发票。"},
    {"id": "d3", "tenant": "support", "text": "联系 a@example.invalid 处理退款。"},
    {"id": "d4", "tenant": "support", "text": "超过 7 天未发货时转人工审核，不得自动退款。"},
]
EVAL_RAW = ["超过 7 天未发货时转人工审核,不得自动退款"]

def normalize(text: str) -> str:
    # 统一空白与标点后再哈希，避免删一个空格就绕过重复检测
    return re.sub(r"[\s，。,.；;]+", "", text.lower())

# 评测集同样先归一化，否则全角/半角标点差异会让污染文本漏网
eval_texts = {normalize(text) for text in EVAL_RAW}

def clean(rows: list[dict]) -> tuple[list[dict], list[str]]:
    seen, kept, rejected = set(), [], []
    for row in rows:
        norm = normalize(row["text"])
        digest = hashlib.sha256(norm.encode("utf-8")).hexdigest()
        # 评测集文本绝不能进入训练集，命中时整条隔离而非偷偷改几个字
        if norm in eval_texts or digest in seen:
            rejected.append(row["id"])
            continue
        seen.add(digest)
        text = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[EMAIL]", row["text"])
        # 每家租户单独保留来源，后续可做按权限路由与撤回
        kept.append({"id": row["id"], "tenant": row["tenant"],
                     "text": text, "sha256": digest})
    return sorted(kept, key=lambda row: row["id"]), rejected

kept, rejected = clean(raw)
# 粗略按字符预算估算，真实训练前还需用目标 tokenizer 复算
tokens = sum(len(row["text"]) for row in kept)
assert rejected == ["d2", "d4"], rejected
print({"kept": len(kept), "rejected": rejected, "approx_tokens": tokens})
```

运行：`python corpus_gate.py`。预期输出：`{'kept': 2, 'rejected': ['d2', 'd4'], 'approx_tokens': 36}`。

真实报错：如果只归一化训练文本而忘了归一化 `eval_texts`，d4 的全角标点会绕过污染检测被送入训练；修法：对评测集做同一套 `normalize`，并保留误判人工复核通道。

#### Lv2｜进阶升级（正规大厂分层）

```text
llm-tuning/
├── data/{raw,clean,decontaminate,splits}/
├── preprocess/{tokenize,pack,chat_template}/
├── train/{cpt,sft,lora,dpo}/
├── adapters/{legal,support,finance}/
├── evals/{quality,safety,tenant_holdout}/
├── serving/{vllm_config,adapter_registry}/
└── audit/{dataset_hash,base_model,lineage}/
```

增量层校验每个多 LoRA 适配器都绑定同一底座哈希，防止权重不兼容导致线上热切换失败。

```python
ADAPTERS = {
    "legal": {"base": "enterprise-7b-v4", "sha256": "a" * 64, "rank": 16},
    "support": {"base": "enterprise-7b-v4", "sha256": "b" * 64, "rank": 16},
    "finance": {"base": "enterprise-7b-v3", "sha256": "c" * 64, "rank": 16},
}

def registry_check(items: dict, expected_base: str) -> list[str]:
    errors = []
    for name, meta in items.items():
        # 多 LoRA 共享底座是硬约束，任何部门都不能私换基座
        if meta["base"] != expected_base:
            errors.append(f"BASE_MISMATCH:{name}")
        # 权重哈希要完整保存，加载前核对防制品被替换
        if len(meta["sha256"]) != 64 or meta["rank"] > 64:
            errors.append(f"BAD_META:{name}")
    return errors

assert registry_check(ADAPTERS, "enterprise-7b-v4") == ["BASE_MISMATCH:finance"]
print({"checked": len(ADAPTERS), "mismatch": 1})
```

#### Lv3｜准上线加固清单

- 配置隔离：训练数据、模型密钥与对象存储地址用环境变量；样本按租户加密分区，仓库不存真实员工或客户资料。
- 可观测：每次训练记录数据哈希、token 数、去重率、损失曲线、GPU 显存、评测分与适配器哈希，Trace 中脱敏。
- 稳定性：检查点原子写入并保留最近两版；数据加载、评测和导出分段超时，失败不漏样本、不覆盖已完成分片。
- 安全：训练/评测隔离、提示注入扫描、最小权限读取；适配器加载校验哈希与签名，禁止任意 pickle 权重。
- 质量门禁：固定领域基准测量事实、格式、拒答与租户隔离，上线前对比基座回归；敏感数据泄漏率为零。
- 回滚：基座、tokenizer、LoRA rank/hash、提示词和 vLLM 路由权重分别版本化；新适配器灰度，异常立即卸载并切回旧版。

验收：① 评测集原文经标点变化仍不能混入训练集；② 任一适配器基座哈希不一致会阻断注册。  
简历示例：构建多租户 LoRA 数据与适配器门禁，清洗 12 万条语料，领域评测提升 11 分且污染命中为 0。
### 第 32 课 `【求职考证】` 大模型预训练与微调算法工程师面试 10 题（含参考答案）

本课精选 **10 道一线大厂大模型预训练与微调岗最高频硬核面试题**。建议先自己口头作答并写出核心公式或排查步骤，再展开参考答案逐项对照查漏补缺。

#### Q1：7B 模型用 BF16 + AdamW 做全参微调，静态显存到底怎么算？为什么推理只要 14GB，训练却要 112GB+？

<details>
<summary>点击展开参考答案</summary>

设参数量为 `N = 7 × 10⁹`。BF16 + 标准混合精度 AdamW 包含四部分静态显存：
- **模型权重（BF16）**：`2N ≈ 14 GB`
- **梯度（BF16）**：`2N ≈ 14 GB`
- **优化器状态（FP32）**：1 份 FP32 主权重副本（`4N`）+ 一阶动量 `m`（`4N`）+ 二阶动量 `v`（`4N`）= `12N ≈ 84 GB`
- 合计静态显存 **`16N ≈ 112 GB`**（这还不算激活值、大词表 logits 与 CUDA 上下文）。
推理阶段不需要梯度、也不需要优化器状态，所以仅需 `2N ≈ 14 GB`（加 KV Cache）。如果开启 LoRA/QLoRA，把主干冻结只让 `0.5%` 参数拥有梯度与优化器状态，显存就会断崖下降 87%–96%。

</details>

#### Q2：预训练数据流水线里，为什么 MinHash LSH 去重能把 O(N²) 复杂度降到近似 O(N)？它怎么调阈值？

<details>
<summary>点击展开参考答案</summary>

- 两两精确计算 Jaccard 相似度面对亿级文档是 O(N²)，完全不可行。
- MinHash 把文档切分成 `k-shingles` 集合，用 `m` 个独立哈希函数各自取最小值，生成长度为 `m` 的紧凑签名；然后利用 **LSH（局部敏感哈希）分层分波段（Banding）**：将 `m` 个签名切分为 `b` 个波段、每波段 `r` 行（`m = b × r`），只要两篇文档在**任意一个波段**哈希完全相同，就进入同一个桶作为候选对再做精确 Jaccard 核验。
- 相似概率 S 的文档至少碰撞一个波段的概率为 `1 - (1 - S^r)^b`，呈现陡峭的 S 型阶跃曲线，近似阈值 `t ≈ (1 / b)^(1 / r)`。 工业常用 `m=128, b=16, r=8` 或 `b=20, r=6`（阈值约 0.7–0.8）。
- 去重簇内应按质量分（如 `edu_score`）保留最优文档而非随机保留。

</details>

#### Q3：什么叫 Chinchilla 缩放律？为什么现代 Llama-3 / Qwen2.5 明明超出 20×N 好几十倍，还要拼命“过训练”？

<details>
<summary>点击展开参考答案</summary>

- Chinchilla 论文指出：在**固定训练算力预算 C ≈ 6ND** 下，想要让预训练最终 Loss 最低，模型参数量 `N` 和训练 Token 总量 `D` 应等比例放大，最优配比约为 **`D ≈ 20 × N`**（如 7B 配 140B Tokens）。 但 Chinchilla **只优化了训练成本，忽略了线上推理成本**！
- 一旦模型上线服务亿级用户，推理消耗的总算力远超训练本身。
- 因此现代开源小模型普遍采取 **推理友好型过训练（Over-training）**：用 `100×N` 甚至 `2000×N` 的超高质量去重数据（如 Llama-3 8B 训了 15T Tokens）把小模型喂到极致，多付一次训练费，换取未来数年用 8B 模型替代 70B 模型的巨大部署降本收益。

</details>

#### Q4：LoRA 为什么要让 `A` 随机初始化、`B` 全零初始化？两者能不能互换，或者都初始化为 0？

<details>
<summary>点击展开参考答案</summary>

- `ΔW = (α / r) · B · A`。**令其中至少一个矩阵全零，能保证训练第 0 步时 `ΔW = 0`**，输出精确等于冻结的预训练主干，平滑起步不引入随机破坏。
- **绝对不能同时全零**：反向传播梯度 `∂L/∂B ∝ ∂L/∂h · (A x)^T`、`∂L/∂A ∝ B^T · ∂L/∂h · x^T`，若 `A=0` 且 `B=0`，第一步双方梯度全为 0，参数永远死锁无法更新。
- 从纯对称性角度 `A=0, B~N` 也能启动，但工程上习惯固定 `A` Kaiming 随机初始化、`B` 全零（某些研究如 LoRA+ 指出 `B=0, A` 初始化在特定前向/梯度尺度分析下表现良好，且 `adapter` 权重检查更直观）。

</details>

#### Q5：QLoRA 的三大核心技术创新是什么？它是直接用 4-bit 矩阵乘做前向与反向传播的吗？

<details>
<summary>点击展开参考答案</summary>

- 三大创新：① **4-bit NF4（NormalFloat）**：依据零均值正态分布分位数设计的 16 个非均匀量化桶，保证每桶期望权重数相等，信息论意义上最优；② **双重量化（Double Quantization）**：对每 64 个权重存的 FP32 缩放因子再做一次 8-bit 量化，把元数据开销从 `0.5 bit/参数` 降到 `0.127 bit/参数`；③ **分页优化器（Paged Optimizers）**：利用 CUDA 统一内存把峰值溢出的优化器状态临时换出至 CPU RAM 防 OOM。
- **它不是用 4-bit 做计算！** QLoRA 是 **`4-bit 存储 + BF16 计算`**：每次前向/反向动态将当前层 NF4 反量化为 BF16，与 BF16 LoRA 适配器完成矩阵乘和求导后立即丢弃临时权重副本。

</details>

#### Q6：为什么微调时经常出现“模型回答完不停止、一直自问自答到 max_new_tokens”？怎么定位和彻底修复？

<details>
<summary>点击展开参考答案</summary>

- 三大最高频根因：① **Loss Masking 误杀 EOS**：把 `pad_token` 设成了 `eos_token`，之后又统一把 `labels == pad_token_id` 设为 `-100`，导致模型从未对 `<|im_end|>`/`<|eot_id|>` 计算过梯度；② **样本截断丢弃 EOS**：超过 `cutoff_len` 被硬切掉末尾终止符；③ **训练与推理模板或停止词不一致**：如 Llama-3 需监听 `<|eot_id|>` 而推理仅配置 `<|end_of_text|>`。
- 修复方案：使用独立 `pad_token`（或按位置精确掩码仅保留末尾 EOS）、过滤/分段超长样本、统一复用 `apply_chat_template` 并在 `generation_config.json` 中对齐 `eos_token_id` 数组；开训前打印第 0 条样本最后一个有效 label 强制断言为终止符。

</details>

#### Q7：什么是 Sequence Packing 的跨样本注意力串扰？在 FlashAttention-2 下怎么做到无损提速 3 倍？

<details>
<summary>点击展开参考答案</summary>

- 把多条短样本拼接进一条长序列消灭 Padding 空转算力时，如果仍使用普通全局因果掩码，后一条样本会“偷看到”前一条样本的内容，且 `position_ids` 不会归零而是接着前一条递增，造成与单条推理的严重分布偏移。
- 无损方案是 **FlashAttention-2 Varlen / Block-Diagonal Mask（如 LLaMA-Factory 的 `neat_packing: true`）**：① 传入 `cu_seqlens` 将注意力严格隔离在每条子样本的块对角区域内；② 每条子样本的 `position_ids` 从 `0` 重新开始计算 RoPE；③ 确保新样本首 Token 的预测边界不跨样本算 Loss（将边界标签置 `-100`）。

</details>

#### Q8：LoRA 挂 `q_proj/v_proj` 还是 `all-linear`？`rsLoRA` 和 `DoRA` 各自解决了什么问题？

<details>
<summary>点击展开参考答案</summary>

- **强烈推荐 `all-linear`（`q/k/v/o/gate/up/down` 全线性层）**：大量消融证明哪怕对齐总可训练参数量，`all-linear` 也显著优于仅挂 `q/v`，因为 SwiGLU MLP 层承载了绝大部分领域关联与变换容量。
- **rsLoRA**：将缩放因子从 `α / r` 改为 **`α / √r`**，解决大秩（`r ≥ 32/64/128`）下更新尺度衰减与超参不稳的难题，零额外开销。
- **DoRA**：将权重分解为**幅值向量 `m` × 方向矩阵 `V`**，仅对方向做低秩更新并解耦训练 `m`，逼近全参微调的学习动力学特征，代价是速度慢约 15%–25%。

</details>

#### Q9：在垂直领域 SFT 后发生严重的灾难性遗忘（MMLU 掉 10 分），线上有哪些从低成本到高成本的治理方案？

<details>
<summary>点击展开参考答案</summary>

- 按工程优先级：① **重训治本——Replay Mixing**：在领域数据中混入 15%–30% 多样化通用指令回放数据（涵盖对话、推理、代码、安全拒答），同时压低 Epoch 至 1.5–2.5 并优先使用 LoRA；② **免重训急救——SLERP / WiSE-FT 权重融合**：将微调后权重与原官方 Instruct 权重按 `0.7 : 0.3`（可网格扫 `0.6–0.8`）插值融合，几分钟即可在保留绝大部分业务增益的同时拉回通用与安全能力；③ **多专家合并**：用 `mergekit` 的 **TIES-Merging / DARE** 将领域专家与通用/代码专家无冲突融合。

</details>

#### Q10：把 QLoRA 训练完的适配器合并导出为独立模型时，最致命的精度陷阱是什么？多租户部署怎么极致降本？

<details>
<summary>点击展开参考答案</summary>

- **合并陷阱**：严禁直接在 4-bit NF4 量化底座上调用 `merge_and_unload()`，反量化误差与叠加 ΔW 会引入严重精度损失甚至输出乱码。正确流程是**重新以完整 BF16（显存不够可用 `device_map="cpu"`）加载未量化基座 → 合并 LoRA → 保存独立 safetensors**；如训练扩过词表需先对齐 Embedding 并保留 `modules_to_save`；合并后用固定 20 条 Prompt 做 Greedy 一致性回归核验。
- **极致降本**：使用 **vLLM / SGLang 的 Multi-LoRA Serving**（基于 SGMV 融合算子），单张 80G GPU 常驻 1 份共享底座 + 动态加载数十个同源租户 LoRA 适配器（每个仅 100–300MB，冷租户走 CPU LRU 换入换出），可让硬件成本下降 90% 以上，同时支持运行期零停机热更新。

</details>
## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A 常见开源模型显存与许可证速查表

| 代表模型系列 | 参数规模 (总/激活) | 词表大小 | 原生上下文 | BF16 权重 | QLoRA 24G 可训性 | 常见开源许可证（商用前以官方仓 LICENSE 为准） |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Qwen2.5-1.5B / 3B** | 1.5B / 3B | 151,936 | 32k | 3 / 6 GB | LoRA / Full(1.5B) 轻松 | Apache-2.0（部分 3B 需核对 Qwen Research） |
| **Qwen2.5-7B / 14B** | 7B / 14B | 152,064 | 128k | 14 / 28 GB | QLoRA 单卡 24G 可行 | Apache-2.0 |
| **Qwen2.5-32B / 72B** | 32B / 72B | 152,064 | 128k | 64 / 144 GB | 32B 需 48G；72B 需 80G | 32B: Apache-2.0；72B: Qwen License |
| **Llama-3.1-8B** | 8B | 128,256 | 128k | 16 GB | QLoRA / LoRA 单卡 24G | Llama 3.1 Community（MAU>7亿另签 + 标注） |
| **Llama-3.1-70B** | 70B | 128,256 | 128k | 140 GB | 需 ≥ 1×80G（短上下文） | Llama 3.1 Community |
| **Gemma-2-9B / 27B** | 9B / 27B | 256,000 | 8k | 18 / 54 GB | 9B 可行（注意大词表 logits） | Gemma Terms of Use |
| **Mixtral-8×7B (MoE)** | 47B / 13B | 32,000 | 32k | 94 GB | 需 ≥ 48G–80G（按总参数装） | Apache-2.0 |

#### 附录 B LoRA / QLoRA / Full SFT 超参数黄金模板速查

| 配置项 | LoRA (快速验证) | QLoRA (显存受限) | Full SFT (重度定制) | CPT (继续预训练) |
| :--- | :--- | :--- | :--- | :--- |
| **目标层 (`target_modules`)** | `all` (7 个线性层) | `all` (7 个线性层) | 全参数（含 Embedding） | 全参数 |
| **Rank `r` / Alpha `α`** | `16 / 32` 或 `32 / 64` | `32 / 64` (`use_rslora`) | 不适用 | 不适用 |
| **学习率 (`learning_rate`)** | `5e-5 – 1e-4` | `8e-5 – 1.5e-4` | `5e-6 – 1.5e-5` | `1e-5 – 5e-5` |
| **全局有效 Batch Size** | `32 – 64` | `32 – 64` | `64 – 256` | 按 Token（1M–4M Tok/step） |
| **Epochs** | `2 – 3` | `2 – 3` | `1 – 2` | `1`（顶尖语料最多 2–3） |
| **计算精度** | `bf16: true` | `nf4 + dq + bf16` | `bf16: true` | `bf16: true` |
| **显存三件套** | `fa2 + ckpt + liger` | `fa2 + ckpt + liger` | `fa2 + ckpt + ZeRO-2/3` | `fa2 + ckpt + FSDP/ZeRO-3` |
| **通用回放数据比例** | `15% – 30%` | `15% – 30%` | `20% – 35%` | `30% – 50%` |

#### 附录 C 训练数据合规、脱敏与防污染上线前核对清单

- [ ] **版权与谱系登记**：已记录每份训练数据集的来源 URL/仓库 SHA、商用许可证类型与授权范围，不含 `CC-BY-NC` 或盗版内容。
- [ ] **底座许可证核验**：已核对基础模型 `LICENSE` 原文（Apache-2.0 / MIT / Llama / Gemma 条款）及衍生命名要求。
- [ ] **PII 与机密清扫**：已跑通邮箱、手机号、身份证、银行卡、内网 IP 与 API Key/私钥正则 + NER 扫描，命中高危凭据已整篇剔除。
- [ ] **基准防污染门禁**：已对训练集执行针对全部评测基准（含私有黄金留出集）的 n-gram（英文 13-gram / 中文 16 字）及高相似度改写检测，并归档 `decontam_report.json`。
- [ ] **模板与 EOS 校验**：已打印第 0–2 条编码样本的 `labels != -100` 解码文本，确认仅 Assistant 参与 Loss 且末尾 Token 精确为终止符。
- [ ] **JSONL Linter 归零**：`bad_json = 0`、`empty_assistant = 0`、`not_end_with_assistant = 0`、超长被截断率 ≤ 2%。
- [ ] **合并一致性与安全回归**：已完成 BF16 无损合并校验（与合并前一致），并通过安全拒答与有害内容回归门禁。

#### R3 定向补强 · llm-pretraining-finetuning-lora-course

##### 反适用边界：什么时候不要用
- LoRA 只降低可训练参数与优化器状态，不保证基础权重、激活内存或长上下文也小；全参预训练不适合个人显卡先试，改用小模型、公开基线与增量适配。 数据不足时不要微调知识：更新频率高的制度更适合 RAG，稳定风格和任务格式才适合 SFT。
- 低秩秩越大不一定越好，数据泄露、重复和许可证也不会因 adapter 变小而消失；合并 adapter 前必须做输出回归与回滚。 量化后微调与“低比特”体验取决内核和硬件，不应拿 perplexity 单指标宣布模型可用。

##### 官方工具清单与结构图解
- **Transformers、PEFT、Accelerate 官方文档**：核对目标模块、adapter 保存/加载、混合精度与分片，版本以锁文件和官方说明为准。
- **TRL 官方 trainer**：SFT/偏好训练的数据格式与损失含义要读清，不把示例命名直接用于目标。
- **实验跟踪与数据版本工具（TensorBoard、MLflow 等官方方案）**：记录基座提交、adapter、数据哈希、超参、评测版本，敏感样本不入排行榜。
- **许可证与数据卡**：模型、训练集和 adapter 产物分别核对，商业限制不因本地运行消失。
```text
┌────────────────────────┐
│ 基座权重固定（版本锁） │
│          │             │
│          ▼             │
│ 训练：低秩 adapter     │
│          │             │
│          ▼             │
│ 验证：域内/通用/越狱  │
│          │             │
│          ▼             │
│ 发布 adapter→可回滚    │
└────────────────────────┘
```
需要复现时先固定硬件/种子/数据切分，做小规模过拟合与对照；完成报告写清训练未做部分，不造指标。

## 实战要点与随身工具箱

干了好几年大模型训练，可减少无效算力浪费的，往往不是论文里的某个玄学公式，而是这五条贴在显示器边框上的老经验：

1. **“先用 500 条黄金数据跑 15 分钟冒烟”**：永远不要一上来把 50,000 条全量语料丢进集群通宵训练！先切 500 条最干净的数据跑完“训练 → 合并 → 评测 → 检查 `finish_reason`”完整闭环，把模板、EOS、显存、日志、评测脚本的 Bug 全在 15 分钟内炸光。
2. **“换数据之前先留 200 条铁板钉钉的 Eval 集”**：研发过程中最怕每天改来改去但不知道变好还是变坏。宁可花整整两天人工打磨 200 条零泄露黄金验证题，它能为你接下来一年的每次微调提供极其灵敏的指南针。
3. **“宁可少训 0.5 个 Epoch，也别贪心过拟合”**：业务方总爱说“Loss 还没降到 0，再多训几轮吧”。记住，大模型微调不是背单词考试——`eval_loss` 开始微翘的那一刻，继续往下烧卡只会让模型变得死板、复读、忘掉常识。
4. **“大词表模型必开 Liger Kernel，单卡 LoRA 先试 Unsloth”**：在 Qwen2.5（152k 词表）和 Gemma-2（256k 词表）上，切块交叉熵可节省约 8 GB 显存；而在单张 24G/48G 上调优，Unsloth 节省下来的时间足够你多做两轮数据清洗。
5. **“把每一次训练都当成不可篡改的实验快照”**：每次保存 Checkpoint 时，同目录强制备份四件套：`training_config.yaml`、`dataset_sha256.txt`、`decontam_report.json`、`eval_summary.json`。三个月后老板问“v1.4 怎么比 v2.1 更稳？”，你 10 秒就能查出差异。

### 典型事故复盘

<details>
<summary>案例 1：Loss 下降至 0.3，但上线后 30% 请求无法终止</summary>

- **现场还原**：某电商团队把 `Qwen2.5-7B-Instruct` 换成了 `Llama-3.1-8B-Instruct` 跑同一套客服微调脚本，训练日志毫无报错，第 2 轮 Loss 漂亮地降到 0.32。结果灰度上线 10 分钟告警狂响——模型答完退货流程后继续自己吐出 `User: 那运费谁出？ Assistant: ...`，直打满 2048 token 超时。
- **真正根因**：旧脚本硬编码了 `pad_token = eos_token`，且 Llama-3.1 真正对话终止符是 `<|eot_id|>`（128009）而非 `<|end_of_text|>`（128001）；更糟的是预处理把 `labels == pad_token_id` 全部置为 `-100`，彻底抹掉了终止符梯度。
- **防再犯措施**：① 所有模型一律禁止手写模板，强制走 `apply_chat_template`；② 开训 CI 脚本强制调用 `sanity_check_batch` 断言末尾有效 label 精确落在终止符集合内；③ vLLM/评测脚本同步读取 `generation_config.json` 完整 `eos_token_id` 数组。

</details>

<details>
<summary>案例 2：QLoRA 挂载测试集准确率 94%，merge 导出成独立模型后暴跌到 41%</summary>

- **现场还原**：工程师用 4-bit QLoRA 在单张 4090 上成功微调了 `14B` 医疗结构化抽取模型，PEFT 在线评估 F1 高达 0.94。为了让推理更快，工程师顺手在训练脚本末尾直接调用了 `model.merge_and_unload().save_pretrained(...)`。部署到 vLLM 后，输出大面积出现半截英文乱码和非法 JSON，F1 跌到 0.41。
- **真正根因**：直接在 4-bit NF4 量化模型实例上调用 `merge_and_unload()`，触发了低精度反量化叠加 ΔW 的不可逆舍入误差灾难；此外该团队还在中途添加过 6 个自定义医疗标签 Token 却没保存 `modules_to_save`。
- **防再犯措施**：严格执行第 27 课“两步走无损合并”——用 `device_map="cpu"` + `torch_dtype=torch.bfloat16` 重新加载原始未量化底座合并，并在发布流水线里强制加上 20 条固定 Prompt 的 Greedy 合并前后一致性对比卡口。

</details>

<details>
<summary>案例 3：为了“提速”打开普通 Packing，结果法律合同模型开始串台引用别的客户条款</summary>

- **现场还原**：为了把 32k 长周期任务从 12 小时压缩到 4 小时，团队在自研 TRL 脚本里简单把多条合同审核样本用 `<|im_end|>` 首尾拼接成 8192 长度序列直接训练。结果测试时发现模型偶尔会在甲客户的合同意见里，莫名其妙冒出乙公司的赔付金额和违约条款。
- **真正根因**：Naive Packing 没有传入 FlashAttention-2 的 `cu_seqlens` 块对角掩码，也没有把每个子样本的 `position_ids` 重置回 0，导致后一条合同在注意力层直接偷看到前一条合同的全文，产生了跨样本语义泄漏。
- **防再犯措施**：严禁手写无隔离拼接！统一启用支持块对角注意力隔离与位置归零的 `neat_packing: true`（LLaMA-Factory）或基于 `flash_attn_varlen_func` 的标准 Varlen 打包，并把每条子样本开头边界 Token 的 label 设为 `-100`。

</details>


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`LoRA`** | Low-Rank Adaptation | 低秩微调：只改一小部分外挂参数，大幅省显存 |
| **`QLoRA`** | Quantized LoRA | 底模量化压缩后再做 LoRA 微调，消费级显卡也能跑 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`RAG`** | Retrieval-Augmented Generation | 检索增强生成：先搜私域资料再让 AI 照着答，少瞎编 |
| **`vLLM`** | vLLM | 高并发开源大模型推理引擎 |
| **`CUDA`** | Compute Unified Device Architecture | 英伟达显卡并行计算平台 |
| **`PCIe`** | Peripheral Component Interconnect Express | 主板上的高速扩展通道，显卡和高速固态硬盘都插在这里 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`SEO`** | Search Engine Optimization | 搜索引擎优化：提升网页在搜索结果中的自然排名 |
| **`LLM`** | Large Language Model | 大语言模型，擅长理解和生成文字与代码 |
| **`DPO`** | Direct Preference Optimization | 直接用好/差回答对比来对齐大模型的方法 |
| **`UTF-8`** | Unicode Transformation Format 8-bit | 全球通用文字编码，保存文本和代码默认选它防中文乱码 |
| **`SHA-256`** | Secure Hash Algorithm 256-bit | 安全哈希指纹算法，核对安装包是否被篡改 |
| **`SGLang`** | Structured Generation Language | 主打高吞吐与结构化输出的大模型推理引擎 |


### 精通级毕业验收项目与交付标准（大模型预训练数据工程与高效微调（PEFT / LoRA / QLoRA）（32 课 + 3 附录））

- **综合实战任务**：完成一次从数据切分、基线模型、训练/对齐/量化到离线评测与显存吞吐记录的实验闭环。核心检验术语：`LoRA`、`QLoRA`、`JSON`、`RAG`。
- **安全与边界红线**：优先 `.safetensors` 权重，拒跑来源不明 `.pkl/.ckpt`。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 给出可复现随机种子、基线对比与误差分析（不只是刷单一高分） | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 数据泄漏导致指标虚高，或忽略上线推理显存/P99 延迟约束 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
