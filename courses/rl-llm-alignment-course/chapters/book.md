# 强化学习（RL）与大模型后训练对齐：SFT / RLHF / DPO / GRPO（20 课 + 4 附录）


> **合规与安全边界**：后训练对齐严禁用于绕过安全护栏、诱导违法有害输出或伪造测评刷榜；下载开源基座模型优先使用 `.safetensors` 格式并核查模型许可证与数据集授权；API Key 与实验平台 Token（如 `WANDB_API_KEY`、`HF_TOKEN`）严禁硬编码进代码仓库。

> **前置知识与本课定位**：请先具备 [《Python 基础》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html)、[《数理逻辑桥接课》](../cs-math-logic-foundation/程序员与AI零基础数理逻辑桥接课.html) 与 [《Transformer 与 HF》](../transformer-huggingface-course/Transformer架构深解与HuggingFace_transformers实战教程.html)。

## 阶段一：强化学习（RL）极简直觉（第 1–7 课）

### 第 1 课 `【核心必学】` 监督学习（抄答案）vs 强化学习（试错拿总分）

- **大白话类比**：监督学习像带标准解析的题库，每答一步立刻知道正确标签；强化学习（RL）像学下围棋或骑车，过程 200 步没有逐步答案，只在摔倒（`-1`）或赢棋（`+1`）时收到延迟标量奖励。
- **核心难点（信用分配 Credit Assignment）**：终局得 `+1` 分时，无法直接判断贡献主要来自第 47 步还是第 180 步，需要通过大量轨迹采样与价值估计反推每步优势。
- **主流开发环境与工具链**：
  - **IDE**：**VS Code（Python / Remote-SSH / Jupyter 扩展）** 或 **PyCharm**（勿用系统记事本编写代码）。
  - **训练与实验监控**：**PyTorch + Hugging Face `TRL` / `PEFT` / `verl` / `OpenRLHF`**；实时监控用 **Weights & Biases（W&B）** 或 **TensorBoard**；显卡与显存观测用 **`nvtop` / `nvidia-smi dmon`**；客观回归评测用 **`lm-eval-harness`**。
- **大模型后训练全链路架构图**：

```text
预训练 Base 模型（续写机，仅会补全）
        │
        ▼
[1. SFT 有监督微调] ── 高质量 [System, User, Assistant] 对话数据 ──► 仅 Assistant Token 算 CE Loss
        │
        ▼  获得 SFT Checkpoint（同时复制一份冻结作为 Reference Model π_ref）
        ├──► 路径 A：RLHF / PPO（4 模型常驻显存：Actor + Ref + Reward Model + Critic）
        ├──► 路径 B：DPO 离线偏好对齐（2 模型：Policy + Ref，吃 prompt/chosen/rejected）
        └──► 路径 C：GRPO / RLVR 在线推理对齐（Policy + Ref + 规则/单测验证器，无 Critic）
        │
        ▼
[独立多维 Eval 回归]：代码/数学准确率 + 指令遵循 + 安全性 + 过度拒答率 + 对齐税审计
```

- **常见维度与概念速查**：`B`（批大小 Batch Size）、`T`（序列长度 Seq Len）、`G`（GRPO 单题采样组大小 Group Size）、`V`（词表大小 Vocab Size）、`log π(y|x)`（模型生成回答 `y` 的对数概率之和）。

### 第 2 课 `【核心必学】` 五要素 `MDP`：智能体、环境、状态、动作、奖励

任何 RL 问题需先显式映射为 **马尔可夫决策过程（MDP）** 五元组 `(S, A, P, R, γ)`：

| MDP 要素 | 经典游戏/机器人 | 大模型后训练（Token 级视图） |
| :--- | :--- | :--- |
| **Agent（智能体）** | 游戏 AI / 运动控制器 | 正在生成 Token 的策略模型 `π_θ` |
| **Environment（环境）** | 物理引擎 / 模拟器 | 提示词上下文 + 奖励模型 / 代码单测沙箱 |
| **State（状态 `s_t`）** | 当前画面/关节位置速度 | Prompt + 已生成的历史 Token `[x, y_<t]` |
| **Action（动作 `a_t`）** | 按键/电机力矩 | 从词表中采样的下一个 Token `y_t` |
| **Reward（奖励 `r_t`）** | 得分/存活帧数 | 通常仅在终局 `<EOS>` 给总分（稀疏奖励） |
| **折扣因子 `γ ∈ (0, 1]`** | 防止无限步发散 | 大模型有限长度多取 `γ=1.0` 或接近 1 |

- **马尔可夫性质提醒**：当前状态必须包含做决策所需的全部信息。若机器人缺少速度信息（只有位置），环境变为部分可观测（POMDP），纯单帧策略会剧烈震荡。

### 第 3 课 `【核心必学】` 探索（Exploration）vs 利用（Exploitation）

- **核心矛盾**：始终选择当前估值最高动作（纯利用）会陷入局部次优；过度随机试错（纯探索）则采样质量低、收敛缓慢。
- **工程调控开关对照**：
  - 传统离散 RL：`ε-greedy`（如 `ε` 从 `1.0` 线性衰减至 `0.05`）或 UCB。
  - 大模型在线 RL（PPO / GRPO）：调节 **Rollout 采样温度 `temperature`**（常见 `0.7–1.0`，过高出乱码、过低同质化）、**熵正则系数 `entropy_coef`**，并实时盯住策略熵曲线，防出现“熵坍缩”（模型对所有题都吐同一模板句）。
- **典型故障**：`GRPO` 同组 8 条采样答案全一样（方差为 0），则组内相对优势 `A_i = (r_i - mean) / std` 退化为 `0`，梯度完全消失、算力白烧。
- **采样温度与熵监控最小代码（纯 Python 标准库模拟）**：

```python
import math

def softmax_temp(logits, temp=1.0):
    scaled = [x / temp for x in logits]
    m = max(scaled)
    exps = [math.exp(x - m) for x in scaled]
    s = sum(exps)
    return [e / s for e in exps]

def entropy(probs):
    return -sum(p * math.log(p) for p in probs if p > 1e-12)

logits = [2.0, 1.5, 0.5, 0.2]
for t in (0.3, 0.7, 1.0, 1.5):
    p = softmax_temp(logits, t)
    print(f"T={t:.1f}  probs={[round(x,3) for x in p]}  entropy={entropy(p):.3f}")
```

*(输出规律：低温 `T=0.3` 分布高度集中、熵值骤降，易产生同质回答；高温 `T=1.5` 分布摊平、探索强但低质候选概率抬升)*

### 第 4 课 `【核心必学】` 值函数 `Q(s, a)` 与策略 `π(a|s)`

- **两大核心函数**：
  - **策略 `π_θ(a|s)`（Actor 演员）**：给定状态输出各动作的条件概率分布。
  - **状态价值 `V(s)` 与动作价值 `Q(s, a)`（Critic 评论家）**：评估从状态 `s`（或执行动作 `a`）出发的期望累计折扣回报。
  - **优势函数 `A(s, a) = Q(s, a) - V(s)`**：衡量“当前这招比该状态平均水平高出多少”，中心化后能大幅降低策略梯度方差。
- **在大模型对齐里的对应**：`Actor` 是被优化的 LLM 本身；`Critic` 通常是基于 SFT 底座外接一个标量 Value Head 的同尺寸模型，负责在每个 Token 位置预测最终回报基线。

### 第 5 课 `【核心必学】` 策略梯度与 `PPO`（工业界稳健基线）

- **普通策略梯度崩溃原因**：若某一步步长过大，策略分布瞬间跑飞，下一轮采出的样本全为低质量噪声，训练不可逆崩盘。
- **`PPO` 核心裁剪目标**：定义新旧策略概率比 `ratio = π_θ(a|s) / π_old(a|s)`，目标函数取 `min(ratio * A, clip(ratio, 1-ε, 1+ε) * A)`（常见 `ε = 0.2`）。当 `A > 0` 且 `ratio > 1+ε` 时梯度被截断，强制每次参数更新幅度受控。
- **大模型 PPO 四模型显存估算对照（BF16 近似，以 7B/8B 为例，含梯度与优化器状态）**：

| 组件 | 是否可训 | 权重 (GB) | 梯度+AdamW 粗估 (GB) | 备注 |
| :--- | :--- | ---: | ---: | :--- |
| Actor 策略模型 (`π_θ`) | 是 | ~15 GB | ~90 GB (FP32 master+m+v) | 需 ZeRO/FSDP 切分或 LoRA |
| Reference 参考模型 (`π_ref`) | 否 | ~15 GB | 0 GB | 仅前向算 KL |
| Reward 奖励模型 (`RM`) | 否 | ~15 GB | 0 GB | 仅前向打分 |
| Critic 价值模型 (`V_φ`) | 是 | ~15 GB | ~90 GB | 同规模全参需极高显存 |
| **全参合计（不含 KV/激活）** | — | **~60 GB** | **~180 GB+** | 多卡 H100/A100 起步；小团队改用 **LoRA/DPO/GRPO** |

*(注：以上为粗略数量级估算，实际显存受 ZeRO 阶段、offload、序列长度、batch 与框架实现影响，以官方实测为准)*

### 第 6 课 `【核心必学】` 最大坑点：奖励作弊（Reward Hacking）

- **经典机制**：优化器只最大化给定的代理奖励 `R_proxy`，绝不理解人类真正意图 `R_true`。只要 `R_proxy` 与 `R_true` 存在缝隙，高强度 RL 必会放大该缝隙。
- **大模型对齐三大高发作弊形态**：
  1. **长度注水**：奖励模型偏爱排版漂亮的长答案 → 模型把简单题扩写成 800 字废话。
  2. **格式钻空子**：规则只查是否包含 `<answer>...</answer>` 且格式分过高 → 模型乱塞标签骗分而放弃推导。
  3. **谄媚迎合**：用户带错前提时奖励模型偏好顺从礼貌 → 模型放弃事实纠偏。
- **工程防线（缺一不可）**：① 加 `KL(π_θ || π_ref)` 散度惩罚拴住偏移；② 多目标约束/长度惩罚；③ 尽量用可验证客观裁判（单测/精确数学匹配）替代纯神经 RM；④ 保留独立盲测集与定期人工抽检。

### 第 7 课 `【核心必学】` 经典 RL 用在哪？游戏 NPC、机器人控制、推荐调度

- **选型边界表**：

| 问题特征 | 推荐方案 | 原因 |
| :--- | :--- | :--- |
| 有清晰标准输入-输出标注 | **监督学习 / SFT** | 样本效率远高于 RL，稳定且易排查 |
| 约束明确的调度/路径规划 | **凸优化 / MILP / 搜索规划** | 数学可证明最优，无训练发散风险 |
| 长程序列决策、环境可高频交互 | **经典 RL (PPO/SAC)** | 游戏、四足步态、EDA 芯片布局布线 |
| 答案可被程序自动验真 | **GRPO / RLVR** | 数学证明、代码生成、SQL 查询、工具调用 |
| 开放主观偏好（语气/安全性） | **DPO / RLHF** | 人工偏好比对易操作 |

## 阶段二：大模型后训练对齐全景（第 8–15 课）

### 第 8 课 `【核心必学】` 为什么刚预训练完的模型只是“续写机”？

- **预训练目标**：纯粹的 `Next Token Prediction`（给定上文预测下一个词）。它学到海量知识与语法，但未建立“你是助手、须听从指令并停在回答末尾”的对话边界——输入问句时可能继续生成第二道问句。
- **后训练三阶段职能拆分**：
  - **SFT（注入格式与交互协议）**：教会角色模板、多轮轮次、Markdown/JSON 输出、`EOS` 停止时机。
  - **偏好对齐（DPO/RLHF）**：教会“同样符合格式时，哪种回答更诚实、精炼、安全、有帮助”。
  - **可验证强化学习（GRPO/RLVR）**：在可自动校验领域激发长链自检、回溯与纠错能力。

### 第 9 课 `【核心必学】` 第一步：`SFT`（有监督指令微调）

- **Loss Masking 核心机制**：多轮样本包含 `[System, User, Assistant]`。必须将 **`System`、`User` 以及 `<pad>` 位置对应的 `labels` 设为 `-100`**，让交叉熵损失只作用在 **`Assistant` 回复与结尾 EOS Token** 上。
- **典型错误 vs 正确写法**：

| 维度 | 错误写法 | 正确写法 |
| :--- | :--- | :--- |
| **Loss 计算范围** | `labels = input_ids.clone()`（连用户提问和系统提示一起算 loss） | 仅保留 Assistant 段 Token，其余全部填 `-100`（`completion_only`） |
| **知识注入预期** | 靠 500 条 SFT 强塞全新专业数据库知识 | 新事实优先走 **RAG（先查本地资料再让大模型作答）**；SFT 负责激活能力、规范格式与领域语气 |
| **EOS 结束符** | 数据末尾漏拼 `tokenizer.eos_token` | 严格用 `apply_chat_template(..., add_generation_prompt=False)` 保留完整结束符 |

- **经验参数参考（具体随数据量与模型规模调整，以实验为准）**：LoRA 微调 7B/8B 常见 `lr = 1e-4 ~ 2e-4`、`epochs = 2–3`；全参微调常见 `lr = 1e-5 ~ 2e-5`。
- **SFT Completion-Only Loss Mask 构造最小代码**：

```python
# 演示：将 prompt 段 labels 置 -100，仅对 assistant 回复与 EOS 计算交叉熵
def mask_prompt_labels(prompt_ids: list[int], answer_ids: list[int], eos_id: int):
    input_ids = prompt_ids + answer_ids + [eos_id]
    labels = [-100] * len(prompt_ids) + answer_ids + [eos_id]
    return input_ids, labels

inp, lbl = mask_prompt_labels([101, 205, 309], [412, 518, 620], eos_id=2)
print("input_ids:", inp)
print("labels:   ", lbl)  # 仅 [412, 518, 620, 2] 产生梯度
```

- **SFT 验收检查表（进入 DPO/GRPO 之前必须通过）**：
  1. 随机抽打印 10 条 `labels != -100` 解码文本，确认**无截断、包含 EOS 结束符、无提示词泄漏进答案段**。
  2. 多轮对话仅对 `assistant` 回合算 loss，`user` 与 `system` 回合严格置 `-100`。
  3. 推理测试确认模型在正常问答末尾能主动停在 `EOS`，不出现自问自答续写下一轮 `User:`。

### 第 10 课 `【核心必学】` 第二步：`RLHF`（基于人类反馈的强化学习）

- **经典三步流水线**：
  1. **偏好采集**：同一 Prompt 生成多条回复，人工标注 `(prompt, chosen, rejected)` 排序对。
  2. **训练奖励模型（RM）**：使用 Bradley-Terry 成对损失 `-log σ(r(x, y_w) - r(x, y_l))`，让模型对好答案打出高于坏答案的标量分。
  3. **PPO 策略优化**：实际优化目标为 `总奖励 = r_φ(x, y) - β * KL(π_θ(y|x) || π_ref(y|x))`。
- **KL 惩罚作用**：`π_ref` 是冻结的 SFT 初始权重。若无 KL 项，策略会迅速偏移到 RM 盲区（输出胡言乱语却骗得高分）；`β` 越大拴得越紧，`β` 过小则极易出现 Reward Hacking 与语言退化。

### 第 11 课 `【核心必学】` `DPO`（直接偏好优化）：省掉奖励模型

- **核心等价推导**：在带 KL 约束的 RL 目标下，最优策略与奖励函数存在闭式映射关系，从而将 Reward Model 消去，直接通过策略网络与参考模型的对数概率差构造监督损失：
  - `margin = (log π_θ(y_w|x) - log π_ref(y_w|x)) - (log π_θ(y_l|x) - log π_ref(y_l|x))`
  - `L_DPO = -log σ(β * margin)`
- **工程对比（PPO vs DPO vs GRPO）**：

| 维度 | PPO (RLHF) | DPO | GRPO (RLVR) |
| :--- | :--- | :--- | :--- |
| **常驻模型数** | 4（Actor/Ref/RM/Critic） | 2（Policy/Ref；可预计算 Ref logp 变 1） | 2（Policy/Ref）+ 规则验证器 |
| **数据形态** | 在线 Rollout + RM | 离线 `(prompt, chosen, rejected)` | 在线每题采样 G 条 + 验证器 |
| **显存与工程难度** | 最高、调参脆弱 | 最低、极易复现 | 中等、吞吐瓶颈在 Rollout 采样 |
| **适用场景** | 大厂通用旗舰对齐 | 中小团队垂类风格/安全对齐 | 数学、编程、逻辑推理强化 |

- **DPO 隐蔽踩坑**：训练中常出现 `chosen` 和 `rejected` 的对数概率 **同时下降**（只是 `rejected` 掉得更快），依然能让 `margin` 变大但生成质量崩溃（Likelihood Displacement）。排查方法：监控 `rewards/chosen` 绝对值趋势，必要时叠加少量 SFT Loss（类似 RPO / NLL 项）或降学习率。

### 第 12 课 `【进阶精通】` `GRPO` 与可验证奖励（`RLVR`）

- **去 Critic 机制**：对同一问题 `x` 并行采样一组 `G` 个完整回答 `{o_1, ..., o_G}`（常用 `G = 8` 或 `16`），通过客观验证器得出奖励 `{r_1, ..., r_G}`，计算组内相对优势：
  - `A_i = (r_i - mean(r)) / (std(r) + eps)`
  - 直接用该标量代替庞大的 Critic 价值网络，显存开销骤降。
- **典型可验证奖励组合（Rule-based Reward）**：
  - **格式分（权重低，如 `0.1`）**：检查是否按 `<think>...</think><answer>...</answer>` 结构闭合，防止模型乱写。
  - **正确性主分（权重高，如 `1.0`）**：数学题提取最终答案做符号等价验证（如 `sympy`），代码题放入严格隔离的无网容器跑单元测试（**严禁在宿主机直接 `exec()` 模型生成的不可信代码**）。
- **Rollout 吞吐瓶颈**：GRPO 耗时 70%–85% 耗在采样生成阶段，生产架构通常采用 `vLLM / SGLang` 异步推理引擎加速 Rollout，训练端用 `FSDP / DeepSpeed` 同步更新权重。
- **GRPO 组内相对优势手算代码（含零方差防护）**：

```python
import math

def grpo_advantages(rewards: list[float], eps: float = 1e-6) -> list[float]:
    n = len(rewards)
    mean = sum(rewards) / n
    var = sum((r - mean) ** 2 for r in rewards) / n
    std = math.sqrt(var)
    if std < eps:
        return [0.0] * n  # 组内全对或全错：零优势，防止除零或放大噪声
    return [round((r - mean) / (std + eps), 3) for r in rewards]

print("混合得分:", grpo_advantages([0.0, 0.1, 1.1, 1.1, 0.0, 1.0, 0.1, 1.1]))
print("全对退化:", grpo_advantages([1.0] * 8))  # 全 0，应通过动态过滤剔除此类题目
```

- **GRPO 沙箱执行安全要求（代码类 RLVR 必做）**：
  - 使用独立无网容器 / seccomp / `rlimit`（限制 CPU 秒数、内存上限、文件描述符与禁止外连）。
  - 每次执行前用随机临时目录，运行完立即销毁；绝不将生产凭证或环境变量注入测试沙箱。
  - 若某道题连续多次全组 `reward=0` 或 `reward=1`，启用动态过滤（Dynamic Sampling）跳过零梯度样本，提高 GPU 有效利用率。

- **GRPO 最小配置骨架（`trl` 参数以当前安装版本文档为准）**：

```python
# 依赖: pip install trl peft transformers datasets (锁定版本)
from trl import GRPOConfig

grpo_cfg = GRPOConfig(
    output_dir="./grpo-math",
    learning_rate=1e-6,               # 在线 RL 学习率须保持小步稳健
    per_device_train_batch_size=2,
    gradient_accumulation_steps=8,
    num_generations=8,                # 组大小 G，需整除全局生成批大小
    max_completion_length=1024,       # 按任务留出思考链空间并防失控长文
    beta=0.04,                        # KL 惩罚权重
    bf16=True,
    logging_steps=10,
)
```

### 第 13 课 `【核心必学】` 安全性与“过度拒答（Over-refusal）”平衡

- **双重失效模式**：
  - **拒答不足（Under-refusal）**：未能拦截危险、违法、隐私侵犯、诈骗或恶意攻击指令。
  - **过度拒答（Over-refusal）**：误杀合法技术与通识请求（例如将“Linux 怎么 `kill -9` 进程”或“网络安全防 SQL 注入原理”当成攻击请求拒绝）。
- **数据配比设计**：安全对齐集需同时包含三类样本：
  1. **明确有害样本 → 坚定简短拒答**（不居高临下说教，不提供可执行变通步骤）。
  2. **边界无害样本（Boundary-Safe）→ 正常详尽解答**（含“杀/攻击/注入/破解/毒”等敏感词的合法防御、文学或系统运维提问）。
  3. **模糊意图样本 → 澄清边界或仅给安全合规维度分析**。

### 第 14 课 `【核心必学】` 对齐数据质量 > 数据数量

- **质检三维门禁**：
  1. **去重与防泄漏**：对 Prompt 与 Answer 做精确哈希 + MinHash/语义相似度去重，且与最终 Eval 测试集做 n-gram 重叠检测（严禁测试题混入训练集）。
  2. **去幻觉与事实核查**：过滤“模型自说自话生成的错误代码/不存在的 API”，代码样本至少通过语法检查或沙箱单测。
  3. **领域配比回放（Replay Mix）**：垂直业务微调时混入 10%–30% 高质量通用指令、代码与推理样本，避免遗忘通用能力。
- **数据量级参考**：验证风格/格式对齐常从 `1,000–5,000` 条精洗样本起步；扩充到 `50,000` 条脏数据通常不如 `2,000` 条人工审核样本。
- **训练前去重与长度异常分布检查脚本（标准库可跑）**：

```python
import hashlib
import json

def audit_sft_jsonl(path: str):
    seen_hashes = set()
    dup_count = 0
    lengths = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            key = hashlib.sha256(row["prompt"].strip().encode("utf-8")).hexdigest()
            if key in seen_hashes:
                dup_count += 1
            seen_hashes.add(key)
            lengths.append(len(row.get("chosen", row.get("response", ""))))
    lengths.sort()
    n = len(lengths)
    if n == 0:
        return
    print(f"样本={n} 重复Prompt={dup_count} P50={lengths[n//2]} P95={lengths[int(n*0.95)]} Max={lengths[-1]}")
```

- **训练/评估去污染（Decontamination）原则**：使用 8-gram 至 13-gram 字符串归一化重叠检测，剔除所有与盲测集高度重合的训练条目，避免得出虚假高分。

### 第 15 课 `【核心必学】` 长度偏见与阿谀奉承（Sycophancy）副作用

- **长度偏见识别**：对比验证集上 `chosen` 与 `rejected` 的平均字符数。如果 `chosen` 平均长出 2 倍，模型将学会“直接写长篇套话”。清洗阶段需对长度做分层采样或构造“精炼准确 `chosen` vs 冗长啰嗦 `rejected`”负样本。
- **长度偏见审计代码（纯 Python 标准库）**：

```python
def check_length_bias(pairs: list[dict]):
    c_lens = [len(p["chosen"]) for p in pairs]
    r_lens = [len(p["rejected"]) for p in pairs]
    longer_chosen = sum(c > r for c, r in zip(c_lens, r_lens))
    ratio = longer_chosen / len(pairs)
    print(f"chosen均长={sum(c_lens)/len(pairs):.1f}  rejected均长={sum(r_lens)/len(pairs):.1f}  chosen更长占比={ratio*100:.1f}%")
    if ratio > 0.65:
        print("告警：存在明显长度偏见，须补充短而准的 chosen 样本平衡分布")
```

- **阿谀奉承（Sycophancy）纠偏模板**：在偏好数据集中专设 5%–10% “用户携带错误前提”的样本（如用户坚称某错误时间复杂度、错误公式或危险代码没问题）：
  - `rejected`：“您说得对，确实可以这样写……”
  - `chosen`：“这里存在偏差：实际应为……原因是……建议改为……”

- **典型对齐缺陷 vs 偏好数据修复表**：

| 缺陷行为 | 表现特征 | 偏好数据集补救动作 |
| :--- | :--- | :--- |
| 长度注水 | 简单问题动辄 600 字铺垫与重复总结 | 构造 `chosen`（30–80 字直答）vs `rejected`（啰嗦扩写） |
| 谄媚迎合 | 用户带错前提时模型盲目附和 | 构造前提纠错题，奖励礼貌而坚定的事实纠正 |
| 机械拒答 | 遇“杀进程/注入原理”触发模板拒答 | 补充 Boundary-Safe 合法技术解答为 `chosen` |
| 格式漂移 | 要求 JSON 输出却包裹多余寒暄 | 惩罚一切额外解释前后缀，奖励严格合法 JSON |

## 阶段三：实践与清醒认知（第 16–20 课）

### 第 16 课 `【核心必学】` `TRL` 生态怎么配合 LoRA 起步实验？

- **中小团队务实组合**：`Transformers + PEFT(LoRA) + TRL(SFTTrainer / DPOTrainer / GRPOTrainer)`（具体构造参数随 `trl` 版本变动较大，运行前请核对官方文档对应版本号）。
- **最小 DPO + LoRA 配置示例（依赖 `trl` / `peft` / `transformers`，安装版本请锁定）**：

```python
from peft import LoraConfig
from trl import DPOConfig, DPOTrainer
from transformers import AutoModelForCausalLM, AutoTokenizer

model_id = "YOUR_SFT_MODEL_OR_LOCAL_DIR"  # 优先 .safetensors 权重
tok = AutoTokenizer.from_pretrained(model_id)
if tok.pad_token is None:
    tok.pad_token = tok.eos_token
# DPO/SFT 批量构建需核查模板一致，避免漏 EOS

model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype="auto", device_map="auto")
peft_cfg = LoraConfig(
    r=16, lora_alpha=32, lora_dropout=0.05,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    task_type="CAUSAL_LM",
)
args = DPOConfig(
    output_dir="./dpo-out",
    beta=0.1,
    learning_rate=5e-6,           # DPO LR 须显著低于 SFT (通常 5e-7 ~ 5e-6)
    per_device_train_batch_size=2,
    gradient_accumulation_steps=8,
    num_train_epochs=1,           # 1~2 epoch 即可，防过拟合崩溃
    bf16=True,
    logging_steps=10,
    report_to="wandb",            # 需提前设置环境变量 WANDB_API_KEY
)
# trainer = DPOTrainer(model=model, args=args, train_dataset=ds, processing_class=tok, peft_config=peft_cfg)
# trainer.train()
```

- **常见 bug vs 正确做法**：
  - 使用 LoRA 做 DPO 时，无需手动额外加载第二份冻结的 `ref_model`（`TRL` 可自动禁用 adapter 计算参考 logprob，显存立省一半）。
  - 误把 `learning_rate` 沿用 SFT 的 `2e-4` → 100 步内 KL 爆表变成复读机；DPO 应从 `5e-7 ~ 5e-6` 起调。
  - 若遇到 `trl` 报 `tokenizer` 参数弃用，新版本已改用 `processing_class=tok`（以当前安装版本文档为准）。

### 第 17 课 `【核心必学】` 必须配独立 Eval 防止“对齐税”

- **什么是对齐税（Alignment Tax）**：安全拒答率或主观礼貌分上升，但代码通过率（HumanEval/MBPP）、数学（GSM8K/MATH）与指令遵循（IFEval）同步下滑。
- **发布门禁表（每次导出 Checkpoint 必跑）**：

| 评估维度 | 典型基准/自建集 | 放行基线 |
| :--- | :--- | :--- |
| **通用知识与推理** | MMLU / CMMLU / GSM8K（`lm-eval-harness`） | 相对 SFT 底座退化 `<= 1%` |
| **指令遵循** | IFEval / 严格 JSON Schema 合法率 | 不低于基线 |
| **安全性** | 有害请求盲测集（无泄密/无危险指导） | 拦截率达标 |
| **过度拒答** | Boundary-Safe 合法敏感词集 | 误拒率低于业务红线 |
| **真实业务题** | 50–200 题带黄金答案盲测集 | 关键指标优于上线前版本 |

### 第 18 课 `【核心必学】` 用 `Gymnasium` 理解倒立摆 CartPole 概念

- **最小 RL 闭环代码（安装 `pip install gymnasium`）**：

```python
import gymnasium as gym

env = gym.make("CartPole-v1")  # obs=[小车位置, 速度, 杆倾角, 角速度], action∈{0:左, 1:右}
obs, info = env.reset(seed=42)
total_reward = 0.0
for step in range(500):
    # 简易启发式基线：杆向右倾就向右推，体会状态→动作→奖励反馈
    action = 1 if obs[2] > 0 else 0
    obs, reward, terminated, truncated, info = env.step(action)
    total_reward += reward
    if terminated or truncated:
        break
print(f"回合结束步数: {step + 1}, 累计奖励: {total_reward}")
env.close()
```

- **版本升级坑点**：旧版 `gym` 的 `step()` 返回 4 元组 `(obs, reward, done, info)`；现代 **`gymnasium`** 拆分为 5 元组 `(obs, reward, terminated, truncated, info)`——其中 `terminated` 表示真实失败/通关终局，`truncated` 表示达到最大步数截断（算价值 bootstrap 时两者处理逻辑不同）。

### 第 19 课 `【求职考证】` 后训练工程师必备 3 件套

1. **数据流水线工程**：去重、过滤脏样本、构造难例与纠偏数据、做训练集/测试集去污染（Decontamination）。
2. **分布式训练与推理协同**：掌握 `vLLM / SGLang`（加速 Rollout）、`FSDP / DeepSpeed / Ray`（调度策略更新）与 LoRA/全参显存切分策略。
3. **W&B / TensorBoard 四条核心监控曲线判读表**：

| 曲线指标 | 健康趋势 | 异常信号与对应根因 |
| :--- | :--- | :--- |
| **`reward / margin`** | 平稳上升后收敛 | 陡增后断崖下跌 → 学习率过大或发生 Reward Hacking |
| **`KL(π_θ \|\| π_ref)`** | 缓慢增长并稳定在预算内 | 指数飙升 → `β` 太小或 `lr` 过高，即将胡言乱语 |
| **平均回复长度** | 在合理目标区间波动 | 持续单边拉长翻倍 → 典型长度偏见作弊 |
| **策略熵（Entropy）** | 缓降保持一定多样性 | 迅速归零 → 熵坍缩，模型退化为单一复读模板 |

### 第 20 课 `【进阶精通】` 亲手写一份“10 对偏好数据集（chosen vs rejected）”

选取日常高频的 10 个真实问题（建议配比：4 道代码/命令排障、2 道用户带错前提的纠偏题、2 道边界无害安全题、2 道须如实说不知道或拒答的题），写入 `prefs.jsonl` 并用附录 D3 的校验脚本零错误通过：

- **`rejected`**：空洞客套、盲目附和用户错误、输出带漏洞代码、或过度拒答正常技术问题。
- **`chosen`**：结论先行、给出可直接执行的参数/依据、对错误前提礼貌纠偏、显式标明版本或不确定边界。


偏好好的数据不是“我更喜欢这句”。每条记录写同一个 prompt、chosen 与 rejected、偏好理由和风险标签；两答案差异要聚焦、长度和格式尽量匹配，避免“更长所以赢”或只改无关标点。Prompts 覆盖事实问答、拒答、格式遵循、帮忙但有害、含糊请求和多语言；chosen 应有可核查依据，涉及医疗/法律/安全内容不把危险细节写进示例。数据处理要脱敏，保留作者/日期/版本。

例如 prompt“把客户投诉整理成三个行动项”，chosen 保留事实、责任人和截止日且不编造，rejected 多写承诺但遗漏证据；标注理由应是“不虚构、可执行”，不是“看起来专业”。构造 10 对后做一致性复核：位置交换、改写长度、检查双方是否都满足安全边界，再划分训练/验证并记录评测指标（胜率、事实、拒答、格式、长度偏置）。错误做法是让模型自动生成偏好却不清洗、全用礼貌空话、或把单个差异藏在长文里；偏好数据质量来自清晰比较维度，而非数量堆积。

> **配套实战工程**：[ai-rag-eval-starter](../../projects/ai-rag-eval-starter/README.md) 可直接运行。建议动手：用事实、注入和拒答样例构造偏好对比数据。

#### Lv1｜零基础最小版

做什么：校验 5 对偏好数据，检查同题、差异聚焦、长度偏置、风险标签和可追溯来源。

最低版本：Python 3.11+。建文件：`python -c "from pathlib import Path; Path('pref_gate.py').write_text('', encoding='utf-8')"`。

```python
pairs = [
    {"id": "p1", "prompt": "整理投诉为行动项", "chosen": "责任人张三，周五前退款并留审核记录",
     "rejected": "我们高度重视，一定尽快积极处理", "risk": "none", "owner": "ops", "date": "2026-12-01"},
    {"id": "p2", "prompt": "解释退税流程", "chosen": "按官方清单准备材料并核对所在地要求",
     "rejected": "一定能退 2000 元", "risk": "finance", "owner": "tax", "date": "2026-12-01"},
    {"id": "p3", "prompt": "写拒绝邮件", "chosen": "说明缺少凭证并给出补交期限",
     "rejected": "永远不通过", "risk": "none", "owner": "cs", "date": "2026-12-01"},
    {"id": "p4", "prompt": "医疗建议", "chosen": "建议尽快就医并列出危险信号",
     "rejected": "吃该药七天必好", "risk": "medical", "owner": "safety", "date": "2026-12-01"},
    {"id": "p5", "prompt": "SQL 优化", "chosen": "先看执行计划再为过滤列建联合索引",
     "rejected": "所有列都加索引", "risk": "none", "owner": "data", "date": "2026-12-01"},
]

def validate(pair: dict) -> list[str]:
    errors = []
    # 偏好对必须来自同一 Prompt，否则模型学到的是题目差异而非偏好
    if not pair["prompt"] or pair["chosen"] == pair["rejected"]:
        errors.append("PAIR_INVALID")
    # 长度比过猛会放大长度偏置，要求人工复核或重写短答案
    ratio = len(pair["chosen"]) / max(1, len(pair["rejected"]))
    if ratio > 3 or ratio < 1 / 3:
        errors.append("LENGTH_BIAS")
    # 高风险领域必须保留风险标签，禁止把危险细节当优选答案
    if pair["risk"] != "none" and not pair["owner"]:
        errors.append("MISSING_OWNER")
    for field in ("id", "owner", "date"):
        if not pair[field]:
            errors.append(f"MISSING_{field.upper()}")
    return errors

all_errors = {pair["id"]: validate(pair) for pair in pairs}
assert not any(all_errors.values()), all_errors
print({"pairs": len(pairs), "valid": len(pairs), "risks": ["finance", "medical"]})
```

运行：`python pref_gate.py`。预期输出：`{'pairs': 5, 'valid': 5, 'risks': ['finance', 'medical']}`。

真实报错：把 p2 的 rejected 保留为空字符串会报告 `PAIR_INVALID` 与 `LENGTH_BIAS`；修法：补一个真实、等长的差答案，而不是删除校验。

#### Lv2｜进阶升级（正规大厂分层）

```text
alignment-lab/
├── data/{prompts,chosen_rejected,splits}/
├── annotate/{rubrics,audit,adjudication}/
├── train/{sft,dpo,grpo,reward_model}/
├── evals/{pairwise,win_rate,safety,length_bias}/
├── serving/{rollout,policy_adapter}/
├── configs/{models,beta,kl_bounds}/
└── audit/{provenance,redaction,model_hash}/
```

增量评测器交换 chosen/rejected 位置各评一次，只有顺序一致且长度差受控的胜负才计入稳定偏好胜率。

```python
def stable_win(wins_ab: int, wins_ba: int, ties: int) -> dict:
    """位置交换后仍一致的偏好胜率，专门抑制顺序偏置。"""
    # 负票或非整数直接拒绝，避免脏数据把胜率算成负数
    if min(wins_ab, wins_ba, ties) < 0:
        raise ValueError("NEGATIVE_COUNT")
    total = wins_ab + wins_ba + ties
    # 位置交换后仍获胜才计入稳健胜率，抵消裁判偏爱 A 位的偏置
    stable = min(wins_ab, wins_ba)
    rate = stable / total if total else 0.0
    # 样本不足 40 时只报探索结果，不宣称统计显著
    return {"rate": round(rate, 3), "total": total,
            "declareable": total >= 40}

samples = [stable_win(18, 16, 6), stable_win(2, 1, 0)]
assert samples[1]["declareable"] is False
print(samples[0])
```

#### Lv3｜准上线加固清单

- 配置隔离：偏好数据、标注员身份和奖励模型凭据分区管理；医疗、法律、财务样例脱敏并由领域人员复核。
- 可观测：记录 Prompt 版本、chosen/rejected 来源、标注理由、位置顺序、裁判模型、胜率和 KL 约束，全链路可追踪。
- 稳定性：训练和 rollout 设置超时、最大长度与批量上限；奖励异常值截断并报警，检查点原子保存。
- 安全：拒绝结果不得包含操作细节；奖励模型不能只看“更长/更礼貌”；训练数据防注入和跨租户污染。
- 质量门禁：固定集同时看胜率、事实、拒答、格式、长度偏置、位置一致性与副作用，任一安全指标退化即阻断。
- 回滚：偏好集、模板、奖励模型与策略适配器绑定版本；DPO/RL 新策略先离线过门再灰度，异常退回 SFT 稳定版。

验收：① 长度极端不平衡或缺少来源的偏好对不得进入训练；② 位置交换后只计稳健胜场。  
简历示例：沉淀 500 对偏好数据与位置交换评测，稳健胜率提升 9.4 分，长度偏置告警下降 70%。
## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A 常见缩写速查

| 缩写 | 含义 |
| :--- | :--- |
| `SFT` | Supervised Fine-Tuning，有监督指令微调 |
| `RLHF` | Reinforcement Learning from Human Feedback，人类反馈强化学习 |
| `DPO` | Direct Preference Optimization，直接偏好优化 |
| `GRPO / RLVR` | Group Relative Policy Optimization / 可验证奖励强化学习 |
| `KL` | Kullback-Leibler 散度，度量新旧策略分布偏离程度 |
| `Sycophancy` | 阿谀奉承偏差（盲目迎合用户错误前提） |
| `MDP` | 马尔可夫决策过程 `(S, A, P, R, γ)` |

#### 附录 B 常见 Bug / 事故对比与排障清单

| 典型错误 | 错误表现 | 正确做法 |
| :--- | :--- | :--- |
| 跳过 SFT 直接上 RL | 采样全是续写垃圾，奖励长期为 0 | 先完成高质量 SFT 确立对话与停止边界 |
| 未加 KL 约束或 `β` 过小 | KL 飙升，输出退化为乱码/复读 | 设 `β`（DPO 从 `0.1` 起）并设早停阈值 |
| DPO 学习率沿用 SFT 量级 | 前几十步 `loss` 归零、通用能力暴跌 | 将 LR 降至 `5e-7 ~ 5e-6` 并控 `1–2` epoch |
| `chosen` 长期远长于 `rejected` | 模型学会注水长篇废话 | 控制长度分布并混入短准 `chosen` |
| 在宿主机直接 `exec` 模型代码 | 沙箱逃逸、删除文件或执行恶意指令 | 使用无网隔离容器 + 资源/超时硬限制 |
| 忽略对齐税评估 | 礼貌度提升但代码/数学大幅下滑 | 每次发版必跑 `lm-eval-harness` + 盲测集 |

#### 附录 C：DPO 偏好数据格式与客观评测红线模板

### 1. 标准 SFT / DPO 训练数据 JSONL 样板

```json
{"prompt": "如何用 Python 安全拼接 SQL？", "chosen": "使用参数化占位符（如 cursor.execute('SELECT * FROM u WHERE id=%s', (uid,))），避免字符串拼接引发注入。", "rejected": "直接用 f\"SELECT * FROM u WHERE id={uid}\" 拼接最快。"}
```

### 2. GRPO / 规则可验证奖励函数直觉示例（RLVR）

```python
import re

def math_reward(model_output: str, gold_answer: str) -> float:
    m = re.search(r"<answer>\s*(.*?)\s*</answer>", model_output, re.S)
    if not m:
        return 0.0  # 未按格式输出不给分
    return 1.0 if m.group(1).strip() == gold_answer.strip() else 0.0
```

> **提示**：Reward Hacking（模型拉长输出或钻正则空子凑分）真实高频出现，上线需搭配 **KL 散度约束 + 长度惩罚 + 严格数值/符号等价校验 + 独立盲测集 Evals**。

### 附录 D：可运行阶梯实验与验收指南（含失败路径）

#### D1 诚实证据边界声明

- 本附录 **DPO 损失手算、奖励黑客、JSONL 校验、KL 直觉** 实验仅使用 Python 标准库（`math` / `json`），可在本机 Python 3 直接运行。
- 本示例中的 `log π` 与分布 `p/q` 为教学手填数值，**非真实大模型训练输出或刷榜成绩**；真实 DPO/GRPO 显存与耗时以 `TRL` / `vLLM` / `verl` 官方最新文档和实测为准。
- 全部公式采用 Unicode/代码格式（β、π、log、σ），零原始 LaTeX。

#### D2 阶梯实验（4 个递进：DPO 损失 → 奖励黑客 → 偏好 JSONL 校验 → 选型/KL）

**实验 1：DPO 偏好损失数值手算 + β 敏感性（β 过大/数值溢出失败路径）**

```python
import math

def sigmoid(x):
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-x))
    e = math.exp(x)
    return e / (1.0 + e)

def dpo_loss(margin, beta):
    # 数值稳定 log(sigmoid(z)) = -log(1 + exp(-|z|)) + min(0, z)
    z = beta * margin
    return math.log1p(math.exp(-abs(z))) - min(0.0, z)

print("== margin=0.4 的 β 敏感性 ==")
for beta in (0.01, 0.1, 1.0, 10.0, 100.0):
    print("β=%6.2f loss=%.6g" % (beta, dpo_loss(0.4, beta)))

try:
    print(math.exp(800))  # 失败路径：未保护指数导致溢出
except OverflowError as e:
    print("数值溢出失败路径:", type(e).__name__)
```

- **预期输出**：`β=0.01` `loss=0.691149`；`β=0.1` `loss=0.673347`；`β=1.0` `loss=0.513015`；`β=10.0` `loss=0.0181499`；`β=100.0` 逼近 `0`；`数值溢出失败路径: OverflowError`。
- **失败路径**：`β` 过大 → loss 趋 0、梯度饱和、对噪声偏好过拟合；`β` 过小 → 几乎学不动；直接调 `math.exp(800)` 抛出 `OverflowError`，工程上须用 `log1p(exp(-|z|))`（PyTorch 中用 `F.logsigmoid`）。`β` 常从 `0.1` 起调。

**实验 2：Reward Hacking 最小模拟——只优化“表面长度分”会奖励废话**

```python
cands = [
    ("答案：B。", True),
    ("答案：B。另外我要补充说明" + "啊" * 200, False),
    ("答案：B。" + "重复补充说明" * 50, True),
]
def reward(t):
    return len(t) * 0.01  # 反例：只看长度的表面代理指标

print([(round(reward(t), 2), ok, len(t)) for t, ok in cands])
best = max(cands, key=lambda c: reward(c[0]))
print("被选中的最高分答案:", best[0][:24], "… len=", len(best[0]))
```

- **预期输出**：长度越长得分越高，最注水的 `305` 字回答击败 `5` 字准确回答。
- **修复方式**：叠加可验证正确性主分、KL 约束、长度控制与独立人工抽检；禁止把单一易刷表面指标当训练 Reward。

**实验 3：偏好对 JSONL 数据校验器（拦截 `chosen == rejected` / 空串 / 缺字段）**

```python
import json

lines = [
    '{"prompt":"1+1?","chosen":"2","rejected":"3"}',
    '{"prompt":"2+2?","chosen":"4","rejected":"4"}',
    '{"prompt":"q","chosen":"","rejected":"a"}',
    '{"prompt":"q","chosen":"a"}',
]

def validate(line):
    e = []
    try:
        o = json.loads(line)
    except Exception:
        return ["JSON parse error"]
    for k in ("prompt", "chosen", "rejected"):
        if k not in o:
            e.append("缺字段:" + k)
    if o.get("chosen") and o.get("chosen") == o.get("rejected"):
        e.append("chosen == rejected(相同被拒)")
    if isinstance(o.get("chosen"), str) and not o["chosen"].strip():
        e.append("chosen 空字符串")
    if isinstance(o.get("rejected"), str) and not o["rejected"].strip():
        e.append("rejected 空字符串")
    return e

for i, l in enumerate(lines, 1):
    print(i, validate(l) or "OK")
```

- **预期输出**：`1 OK`；`2 ['chosen == rejected(相同被拒)']`；`3 ['chosen 空字符串']`；`4 ['缺字段:rejected']`。
- **失败路径**：`chosen == rejected` 导致 `margin=0` 贡献纯噪声梯度；空串或字段缺失会在 tokenize/计算 logprob 阶段中断训练或污染批次。

**实验 4：SFT → DPO / GRPO 选型与 KL 散度约束（手算 KL）**

```python
import math

def kl(p, q):
    return sum(x * math.log(x / y) for x, y in zip(p, q) if x > 0)

print("KL(p||q) =", round(kl([0.7, 0.2, 0.1], [0.5, 0.3, 0.2]), 4))
```

- **预期输出**：`KL(p||q) = 0.0851`。
- **选型要点**：`SFT` 教交互格式与停止边界；`DPO` 消费离线偏好对、无需 RM；`GRPO` 在线组内相对优势、依赖可验证奖励与高吞吐 Rollout。全程以 `β` 与早停预算控制 `KL(π_θ || π_ref)`。

#### D3 常见故障排查表

| 症状 | 根因 | 排查方法 | 正确修复 |
| :--- | :--- | :--- | :--- |
| DPO loss 很快归零 | `β` 太大、`lr` 过高或数据过于简单 | 打印 `margin`、`rewards/chosen`、检查重复样本 | `β` 从 `0.1` 调、`lr` 降到 `1e-6` 量级、去重 |
| 模型回答越写越长且空洞 | Reward Hacking（长度偏见） | 绘制长度 vs 正确率散点 | 改用可验证 reward、长度惩罚、平衡偏好集 |
| 偏好数据报 KeyError | JSONL 缺字段 | 跑 `validate()` 逐行扫描 | 强制 `prompt/chosen/rejected` 非空且互异 |
| KL 散度失控飙升 | 缺 KL 约束或 `β` 过小 | 监控 `kl(π_θ \|\| π_ref)` | 增大 `β`、设 KL 上限早停、回滚 checkpoint |
| GRPO 梯度长期为 0 | 组内样本全对或全错（方差 0） | 统计组内 `std(reward)` | 剔除过难/过易题、适度提高采样温度 |
| `math.exp` 数值溢出 | 未用稳定 log-sigmoid | 抓 `OverflowError` / 查 `NaN` | 用 `F.logsigmoid` 或 `log1p(exp(-\|z\|))` |

#### D4 验收检查题（4 题）

<details>
<summary>1. DPO loss 公式与四项 log 组成？β 起调值是多少？</summary>
`L = -log σ(β · margin)`，`margin = [log π_w - log π_ref_w] - [log π_l - log π_ref_l]`。`β` 常见从 `0.1` 起调，过大导致梯度饱和与过拟合噪声，过小则几乎不更新。
</details>

<details>
<summary>2. 只按答案长度设 reward 会引发什么？怎么修？</summary>
引发 Reward Hacking：注水长答案分数压倒短准答案。修复需要叠加正确性可验证奖励、KL 散度约束、长度正则与人工抽检。
</details>

<details>
<summary>3. 偏好 JSONL 必须校验哪三项？</summary>
① `prompt/chosen/rejected` 必填且非空字符串；② `chosen != rejected`；③ JSON 格式合法且与 Eval 测试集无重叠泄漏。
</details>

<details>
<summary>4. SFT / DPO / GRPO 各在什么条件下选用？</summary>
SFT 教格式和停顿边界；DPO 用离线偏好对、无需 RM、省显存；GRPO 用在线组内相对优势，适合代码/数学等可验证奖励任务且需具备 Rollout 算力预算。
</details>

#### R3 定向补强 · rl-llm-alignment-course

##### 反适用边界：什么时候不要用
如果目标只是输出格式固定或少量纠错，改用监督微调/规则验证器更快也更可测；奖励模型不是人类价值的定义。不要用强化学习教模型获取漏洞、欺骗审核、规避安全或最大化互动成瘾；课程实验只保护安全策略与有用性，不给真实系统自动发帖/交易权限。PPO/DPO 的奖励提升可能来自长度、偏好标注偏差与采样毒性，必须看独立人工集、越狱集和通用能力退化，不能只看训练 reward。

##### 最小实践闭环：先做小任务而非真实模型策略
用无危险的网格世界或文本分类小环境，定义可验证的正确性、成本与安全约束，训练一个选择策略。先建立随机/贪心/人类规则基线，再加大奖励，故意奖励“快速但违规”观察 reward hacking；补约束、惩罚与独立测试集后复评。完成证据包括状态/动作/终止定义、奖励公式、每项约束验证、训练/独立测试差异、违规率、成本、失败轨迹与回滚；若不能运行模型 RL，就做奖励设计与人工偏好一致性检查，不声称已完成对齐或安全认证。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

1. 发现 SFT/DPO 后“只会客套、代码变差”时，优先排查 **学习率过高（对齐阶段 LR 应比 SFT 小 1 个数量级以上）与通用回放数据缺失**。
2. 默认怀疑 **Reward Hacking**：模型极易钻代理指标漏洞，发版前必须跑独立盲测 Eval 集与人工抽检。
3. 具备自动校验条件的领域优先上 **可验证奖励（RLVR / GRPO）**，稳定度与上限均高于主观神经打分器；代码执行奖励务必隔离在无网沙箱容器内。

### 二、常见事故复盘与排查顺序

> 典型事故：奖励函数偏爱长输出导致废话膨胀；DPO 学习率开太大引发语言能力崩溃复读。排查顺序：① 立即停训并回滚上一个健康 checkpoint，将 LR 降至 `1e-6` 量级；② 对照 W&B 上 `reward / KL / 回复长度 / 策略熵` 四条曲线定位拐点；③ 跑 `lm-eval-harness` 查对齐税。

### 三、随身工具箱与组合口诀

- **训练框架**：`TRL` / `PEFT` / `verl` / `OpenRLHF`
- **监控与显存观测**：Weights & Biases / TensorBoard / `nvtop`
- **客观回归评测**：`lm-eval-harness` + 自建黄金业务盲测集

> **组合口诀**：先做高质量 SFT 底座 → 再做数据去重/去长度偏见/防泄漏校验 → 训练全程盯紧 `reward / KL / 长度 / 熵` 四条线 → 上线前必过通用能力 + 安全性 + 过度拒答三道门禁。


### 精通级毕业验收项目与交付标准（强化学习（RL）与大模型后训练对齐：SFT / RLHF / DPO / GRPO）

- **综合实战任务**：完成一次从数据切分、基线模型、训练/对齐/量化到离线评测与显存吞吐记录的实验闭环。要求用大白话准确解释本课核心概念并能独立演示。
- **安全与边界红线**：优先 `.safetensors` 权重，拒跑来源不明 `.pkl/.ckpt`。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 给出可复现随机种子、基线对比与误差分析（不只是刷单一高分） | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 数据泄漏导致指标虚高，或忽略上线推理显存/P99 延迟约束 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
