# Transformer 架构深解与 Hugging Face transformers 实战（24 课 + 3 附录）


> **前置纠偏与定位**：准确术语为 **`Transformer`**（底层神经网络架构）与 **`transformers`**（Hugging Face 开源模型库），不是 “transform 框架”。前置基础：[《Python 基础》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html)、[《数理逻辑桥接课》](../cs-math-logic-foundation/程序员与AI零基础数理逻辑桥接课.html) 与 [《PyTorch 与 AI 工程化》](../pytorch-ai-engineering-course/PyTorch_RAG工程化_测评与本地推理部署教程.html)。
>
> **安全与合规红线**：权重一律优先 **`.safetensors`**（拒绝来源不明的 `.bin`/`.pt`/`.pkl` 反序列化执行风险）；生产环境锁定 `revision` commit hash，默认禁用未经源码审查的 `trust_remote_code=True`；`HF_TOKEN`、`WANDB_API_KEY` 等凭证禁止硬编码入库；商用前核验模型与微调数据集许可证（以官方仓库最新 `LICENSE` 为准）。

## 阶段一：Transformer 架构逐层拆解（第 1–9 课）

### 第 1 课 `【核心必学】` 为什么 Transformer 取代了老式 RNN？

- **大白话类比**：RNN 读长句像传话游戏，第 1 个词算完才能把隐状态传给第 2 个词，无法并行且长距信息容易衰减；Transformer 将整段 Token 同时铺开，让所有位置一次性并行计算两两相关性，最大信息路径从 `O(n)` 降至 `O(1)`。
- **核心代价提示**：标准自注意力的分数矩阵维度为 `[B, H, T, T]`，计算与显存复杂度随序列长度呈 **`O(T²)`** 平方增长——上下文拉长 4 倍，注意力开销增长 16 倍。这是后续引入 **FlashAttention**、**GQA** 与 **KV Cache** 的根本动因。

- **Decoder-Only 大模型前向张量流全景图**：

```text
输入文本 ──Tokenizer──► input_ids [B, T] (int64)
                            │
                            ▼  Embedding 查表 [V, d_model]
                         x [B, T, d_model]
                            │
              ┌─────────────▼─────────────┐
              │   Transformer Block × L   │
              │  ┌─ RMSNorm(x)            │
              │  ├─ Q/K/V 线性投影 + RoPE │ (仅 Q/K 旋转)
              │  ├─ GQA 因果注意力 + Wo   │
              │  └─ 残差相加 x = x + attn │
              │  ┌─ RMSNorm(x)            │
              │  ├─ SwiGLU FFN (g/u/d)    │
              │  └─ 残差相加 x = x + ffn  │
              └─────────────┬─────────────┘
                            ▼
                 Final RMSNorm → lm_head [d_model, V]
                            │
                            ▼
                  logits [B, T, V] ──► 训练: CE Loss (右移一位)
                                       推理: 采样/贪心选下一个 Token
```

- **主流开发工具 / IDE 与可观测工具**：推荐使用 **PyCharm** 或 **VS Code（Python / Jupyter 扩展）**（勿用系统记事本）；可视化注意力头可用 **BertViz**；训练过程用 **TensorBoard / Weights & Biases** 盯 loss 与梯度范数；显存观测用 **`nvtop` / `nvidia-smi dmon`**。

### 第 2 课 `【核心必学】` 三大变体：Encoder-Only / Decoder-Only / Encoder-Decoder

| 架构家族 | 注意力掩码 | 代表模型 | 强项任务 | 选型要点 |
| :--- | :--- | :--- | :--- | :--- |
| **Encoder-Only** | 双向可见 | BERT / RoBERTa / BGE | 分类、NER、向量 Embedding、Reranker | RAG（先查本地资料再让大模型作答） 检索与重排首选专用双向模型 |
| **Decoder-Only** | 因果单向（仅看前文） | GPT / Llama / Qwen / DeepSeek | 通用对话、代码、推理、Agent | 预训练目标统一，Scaling Law 最强 |
| **Encoder-Decoder** | 编码双向 + 解码交叉 | T5 / BART / Whisper | 翻译、摘要、语音转写 | 强输入输出映射任务经典结构 |

- **误区纠偏**：做 RAG 向量召回时，不要直接拿未做对比学习的普通对话 Decoder 模型尾 Token 硬算余弦相似度，优先使用专门训练的双向 Embedding / Reranker 模型。

### 第 3 课 `【核心必学】` Tokenization（BPE / SentencePiece）与词嵌入 `Embedding`

- **工作原理**：文本 → 子词切词器（字节级 BPE / SentencePiece）→ 整数 `input_ids [B, T]` → `nn.Embedding(vocab_size, d_model)` 按行查表输出浮点张量 `[B, T, d_model]`。
- **典型参数量估算**：若 `vocab_size = 151,936`、`d_model = 4,096`，仅词嵌入表参数量 = `151,936 × 4,096 ≈ 6.22 亿（0.62B）`；`BF16` 占用约 `1.24 GB`（若未做 `tie_word_embeddings` 共享，输出 `lm_head` 会再占一份相同大小）。

```python
from transformers import AutoTokenizer

tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-0.5B-Instruct")
text = "Transformer 架构与中文 Token 压缩率实测"
ids = tok.encode(text, add_special_tokens=False)
print("字符数:", len(text), "Token数:", len(ids), "压缩比(tok/char):", round(len(ids) / len(text), 2))
print("切块预览:", [tok.decode([i]) for i in ids])
```

- **微调前必检**：实测业务语料的 `Token / 字` 比例。不同词表对中文/代码/生僻专业术语的切分长度差异可达 2 倍，直接影响训练吞吐、API 成本与有效上下文容量。
- **常见词汇切分维度变化表**：

| 输入/操作 | 张量形状 | 说明 |
| :--- | :--- | :--- |
| `tokenizer(texts, padding=True)` | `input_ids: [B, T]` | 批量整数 ID（`int64`） |
| `attention_mask` | `[B, T]` | `1` 有效 Token，`0` 补齐 `<pad>` |
| `Embedding(input_ids)` | `[B, T, d_model]` | 查表映射为连续语义向量 |
| `q, k, v` 分多头后 | `[B, H, T, d_head]` | `H * d_head == d_model`（GQA 下 K/V 头数 `H_kv < H`） |
| `logits = lm_head(hidden)` | `[B, T, vocab_size]` | 每个位置对全词表的未归一打分 |

- **标准工程目录骨架**：`configs/`（训练 YAML）、`data/`（原始与模板化 JSONL）、`scripts/`（数据质检、SFT/LoRA、合并导出、评测脚本）、`models/`（仅存经 SHA256 核验的 `.safetensors` 本地缓存）。

### 第 4 课 `【核心必学】` Scaled Dot-Product Self-Attention（互动实验）

- **公式**：`Attention(Q, K, V) = softmax((Q · K^T) / √d_k) · V`。
- **为何除以 `√d_k`**：若 `Q` 和 `K` 各分量近似均值为 0、方差为 1 的独立变量，点积 `Q · K^T` 的方差会放大为 `d_k`。当 `d_k = 128` 时，未缩放点积极易出现 `±25` 的极端值，经 Softmax 饱和成接近 `[1, 0, 0, ...]` 的硬分布，梯度趋近 0 无法更新；除以 `√d_k` 将方差重新拉回 `1`。
- 拖动下方互动实验参数，观察相似度与缩放系数对注意力权重分布的影响：

<!-- WIDGET:attention_matrix_lab -->

- **维度易错点**：Softmax 必须作用在 **Key 维度 `dim=-1`**，确保每行（每个 Query 对所有 Key）权重之和等于 `1.0`；错写成 `dim=-2` 会导致静默学废。
- **缩放因子 `1/√d_k` 数值稳定性验证（纯 Python 标准库）**：

```python
import math

def softmax(xs):
    m = max(xs)
    es = [math.exp(x - m) for x in xs]
    s = sum(es)
    return [e / s for e in es]

raw_scores = [24.0, 21.0, 12.0, -5.0]          # 未缩放的大点积（d_k=128 常见量级）
scaled_scores = [x / math.sqrt(128) for x in raw_scores]
print("未缩放 softmax:", [round(p, 4) for p in softmax(raw_scores)])
print("缩放后 softmax:", [round(p, 4) for p in softmax(scaled_scores)])
```

*(输出规律：未缩放分布高度尖锐接近 `[0.9526, 0.0474, 0, 0]`，极端值易导致梯度趋零；除 `√128` 后分布恢复平滑可导)*

### 第 5 课 `【核心必学】` 因果掩码（Causal Mask）与多头注意力（Multi-Head）

- **因果掩码（Causal Mask）**：在 `softmax` **之前**将分数矩阵上三角（未来位置 `j > i`）设为 **`-inf`**（或低精度安全极小值 `torch.finfo(dtype).min`），使 `exp(-inf) = 0`，严格阻断信息泄漏。
- **典型 bug vs 正确写法**：
  - 错误：在 Softmax **之后**把上三角置 0 → 剩余元素之和不再为 1，且归一化分母已泄漏未来信息。
  - 正确：在 Softmax **之前**使用 `scores.masked_fill(mask, float("-inf"))`（或直接调用 PyTorch 2.x `F.scaled_dot_product_attention(..., is_causal=True)`）。
- **多头注意力张量变换**：`[B, T, d_model] → view [B, T, H, d_head] → transpose(1, 2) [B, H, T, d_head] → 注意力 → transpose(1, 2).contiguous().view [B, T, d_model] → W_o`。
- **因果掩码矩阵可视化（4 Token 序列，`0` 允许看，`-∞` 屏蔽未来）**：

```text
          K0(今天)  K1(天气)  K2(真好)  K3(呀)
Q0(今天) [   0       -∞        -∞       -∞   ]  ← 只看自己
Q1(天气) [   0        0        -∞       -∞   ]  ← 看 K0, K1
Q2(真好) [   0        0         0       -∞   ]  ← 看 K0, K1, K2
Q3(呀)   [   0        0         0        0   ]  ← 看全部历史
```

- **常见掩码 Bug**：用 `float("-inf")` 与全行均为 `-inf` 的 Padding 查询行组合时，Softmax 算 `0 / 0` 会产出 **`NaN`**！修复方式：使用 `attention_mask` 只屏蔽 Key 侧，并在 Loss 计算时忽略 Query 为 pad 的位置（`ignore_index=-100`）。

### 第 6 课 `【核心必学】` 位置编码进化：正弦位置编码 → RoPE 旋转位置编码

- **演进路径**：绝对正弦编码（难以长外推）→ 可学习绝对位置编码（固定最大长度）→ **RoPE（旋转位置编码）**（现代 LLM 绝对主流）。
- **RoPE 机制**：将 `Q` 和 `K` 的每对相邻维度看作二维平面向量（或复数），按所在位置 `m` 旋转角度 `m · θ`。两点积满足 `(R_m q)^T (R_n k) = q^T R_(n-m) k`，内积仅取决于相对距离 `n - m`，兼具远程衰减与配合 `YaRN / NTK` 外推长上下文的能力。
- **两个工程坑点**：
  1. **RoPE 只作用在 `Q` 和 `K` 上，绝不旋转 `V`**。
  2. 修改模型上下文长度配置时须核对 `config.json` 中 `rope_theta` 与 `rope_scaling`，盲改 `max_position_embeddings` 会导致超长区乱码。
- **RoPE 最小二维旋转实现直觉（PyTorch）**：

```python
import torch

def apply_rope_pair(x: torch.Tensor, pos: torch.Tensor, theta: float = 10000.0):
    # x: [B, H, T, d_head] (d_head 为偶数), pos: [T]
    d = x.size(-1)
    freqs = 1.0 / (theta ** (torch.arange(0, d, 2, device=x.device).float() / d))
    angles = torch.outer(pos.float(), freqs)          # [T, d/2]
    cos, sin = angles.cos()[None, None], angles.sin()[None, None]
    x_even, x_odd = x[..., 0::2], x[..., 1::2]
    out = torch.stack([x_even * cos - x_odd * sin, x_even * sin + x_odd * cos], dim=-1)
    return out.flatten(-2)
```

*(工程提醒：不同模型交错排布不同——Llama/Qwen 常采用前后半切分 `rotate_half` 而非奇偶交错，手写复刻时须对照对应模型源码 `modeling_*.py`)*

### 第 7 课 `【核心必学】` 残差连接、`RMSNorm` 与 `FFN / SwiGLU`

- **Pre-Norm + 残差主干**：`x = x + Attn(RMSNorm(x))`、`x = x + FFN(RMSNorm(x))`。相比早期 Post-Norm，Pre-Norm 保持了一条无阻碍直通残差高速公路，深层网络梯度稳定且不易崩盘。
- **`RMSNorm`**：省去 LayerNorm 的减均值操作，只按均方根缩放：`y = x / sqrt(mean(x²) + eps) * gamma`，计算更省带宽且稳定性相当。
- **`SwiGLU` 前馈层**：`SwiGLU(x) = (SiLU(x W_g) ⊙ (x W_u)) W_d`。因包含 3 个矩阵（gate / up / down），为保持总参数量接近传统两层 MLP 的 `4d` 规模，隐藏维度 `intermediate_size` 常设约 `(8/3) * d_model` 并向上对齐至 `128 / 256` 倍数以吃满 GPU Tensor Core。
- **RMSNorm 与 SwiGLU 最小 PyTorch 实现（兼容旧版 PyTorch）**：

```python
import torch
import torch.nn as nn
import torch.nn.functional as F

class RMSNorm(nn.Module):
    def __init__(self, dim: int, eps: float = 1e-6):
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(dim))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        norm = x.float().pow(2).mean(-1, keepdim=True).add(self.eps).rsqrt()
        return (x.float() * norm).type_as(x) * self.weight

class SwiGLU(nn.Module):
    def __init__(self, d_model: int, hidden_dim: int):
        super().__init__()
        self.w_gate = nn.Linear(d_model, hidden_dim, bias=False)
        self.w_up = nn.Linear(d_model, hidden_dim, bias=False)
        self.w_down = nn.Linear(hidden_dim, d_model, bias=False)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.w_down(F.silu(self.w_gate(x)) * self.w_up(x))
```

*(稳定性要点：`RMSNorm` 内部先 `.float()` 累加平方和再开方，避免 `fp16/bf16` 大激活值平方溢出成 `inf/NaN`)*

### 第 8 课 `【进阶精通】` 现代提速黑科技：`KV Cache`、`GQA` 与 `FlashAttention`

| 技术 | 解决什么瓶颈 | 数学是否无损 | 工程生效阶段 |
| :--- | :--- | :--- | :--- |
| **`KV Cache`** | 消除 Decode 阶段重复计算历史 K/V | 是 | **仅自回归推理**（训练禁开 `use_cache=True`） |
| **`GQA`（分组查询注意力）** | 让多个 Q 头共享 1 组 K/V 头，大幅压缩 KV Cache | 略微架构权衡 | 训练与推理全链路（如 32 Q 头共享 8 KV 头，KV 省 4×） |
| **`FlashAttention`** | 分块放进 GPU 高速 SRAM 在线计算 Softmax，避免读写 `[T, T]` 大矩阵到慢速 HBM | 是（数值精确等价） | 训练长序列与推理 Prefill，显存 `O(T²) → O(T)` |

- **排障提醒**：训练时开启 `gradient_checkpointing=True` 必须显式设置 `model.config.use_cache = False`，否则报警告或导致无效显存占用。
- **MHA vs GQA vs MQA 参数与 KV 显存对照（假设 `H_q = 32, d_head = 128`）**：

| 机制 | Q 头数 | K/V 头数 | KV 矩阵缩放比例 | 典型代表 |
| :--- | ---: | ---: | ---: | :--- |
| **MHA（多头）** | 32 | 32 | `1.00×` | 早期 GPT-3 / Llama-1 7B |
| **GQA（分组查询）** | 32 | 8 (或 4) | **`0.25×` (省 4 倍)** | Llama-3 / Qwen2.5/3 / Mistral |
| **MQA（多查询）** | 32 | 1 | `0.031×` (省 32 倍) | 早期极速推理模型（质量略妥协） |

- **GQA 代码对齐写法**：在 `scaled_dot_product_attention` 中，PyTorch 2.5+ 原生支持 `enable_gqa=True`；旧版本需手动对 `k, v` 调用 `repeat_interleave(num_q_heads // num_kv_heads, dim=1)` 将 KV 头广播至与 Q 头一致。

### 第 9 课 `【进阶精通】` 混合专家架构 `MoE`（为什么总参数巨大却很省算力？）

- **结构**：将单一稠密 FFN 替换为 `E` 个并行专家 FFN + 轻量门控 Router；每个 Token 仅激活得分最高的 Top-K 个专家（如 64 选 2 或 8）。
- **显存与算力边界对照**：
  - **计算量 FLOPs**：随 **激活参数** 线性缩放（极省算力、快）。
  - **显存占用 VRAM**：必须装下 **全部专家总权重**（不可按激活参数估算显卡容量）。
  - **训练难点**：Router 易出现负载不均（所有 Token 扎堆涌向少数专家），须配负载均衡辅助损失（Aux Loss）或无辅助偏置路由。

## 阶段二：用 PyTorch 理解最小 Decoder Block（第 10–13 课）

### 第 10 课 `【核心必学】` 12 行核心自注意力代码直觉

```python
import torch
import torch.nn.functional as F

def causal_attention(q: torch.Tensor, k: torch.Tensor, v: torch.Tensor) -> torch.Tensor:
    # q, k, v 形状: [batch, heads, seq_len, d_head]
    d = q.size(-1)
    scores = (q @ k.transpose(-2, -1)) / (d ** 0.5)
    mask = torch.triu(torch.ones_like(scores, dtype=torch.bool), diagonal=1)
    scores = scores.masked_fill(mask, float("-inf"))
    return F.softmax(scores, dim=-1) @ v

# 生产推荐直接调 PyTorch 2.x 内置算子（自动调度 FlashAttention / 稳定数值）
# out = F.scaled_dot_product_attention(q, k, v, is_causal=True)
```

- **半精度稳定性提示**：手动在 `fp16` 下计算 Softmax 极易上溢出现 `NaN`，如必须手写，先转 `scores.float()` 做 Softmax 再转回原 `dtype`；更稳妥方式是直接用 `F.scaled_dot_product_attention`。

### 第 11 课 `【核心必学】` 采样解码策略：`temperature`、`top_k`、`top_p`

| 任务场景 | 推荐参数组合 | 注意事项 |
| :--- | :--- | :--- |
| 代码生成 / 数学计算 / 严格 JSON | `do_sample=False`（确定性贪心）或 `temp=0.1–0.2` | `transformers.generate` 传入 `temperature=0` 可能报错或警告，须用 `do_sample=False` |
| 通用事实问答 / 摘要 | `do_sample=True, temperature=0.3–0.5, top_p=0.9` | 抑制胡编与僵硬重复 |
| 创意写作 / 脑暴 | `do_sample=True, temperature=0.7–0.9, top_p=0.92, top_k=50` | 禁同时开 `temperature>1.5` 与 `top_p=1.0` |

### 第 12 课 `【核心必学】` `Next Token Prediction` 与交叉熵损失

- **手工实现（移位对齐）**：`logits[:, :-1, :]` 预测 `labels[:, 1:]`，`ignore_index=-100` 忽略 `<pad>` 与无需计算 loss 的提示词段。
- **困惑度指标**：`PPL = exp(loss)`（`loss=0` 对应 `PPL=1`，越低说明模型对下文预测越准确）。
- **手写 Next Token Loss 最小验证代码（PyTorch）**：

```python
import torch
import torch.nn.functional as F

B, T, V = 2, 6, 100
logits = torch.randn(B, T, V)
labels = torch.randint(0, V, (B, T))
labels[:, :2] = -100  # 忽略前 2 个提示词 Token，不计入交叉熵

shift_logits = logits[:, :-1, :].contiguous()
shift_labels = labels[:, 1:].contiguous()
loss = F.cross_entropy(shift_logits.view(-1, V), shift_labels.view(-1), ignore_index=-100)
print(f"loss={loss.item():.4f}  PPL={torch.exp(loss).item():.2f}")
```

- **高频双重移位坑**：

| 错误写法 | 后果 | 正确写法 |
| :--- | :--- | :--- |
| 调用 HF `AutoModelForCausalLM(input_ids=x, labels=shifted_x)` 时自己先手动右移了一次 | HF 内部会**再次自动 shift 一位**，导致模型学成预测“下下个词” | 直接传与 `input_ids` 等长对齐的 `labels`（仅将不需要算 loss 位置置 `-100`） |

### 第 13 课 `【核心必学】` 上下文窗与“大海捞针”衰减现象

- **Lost in the Middle 效应**：模型对上下文 **开头与结尾** 关注度最高，中间长段信息召回率常显著下滑。
- **三项工程对策**：
  1. 硬性格式约束与关键规则同时置于 System 开头与 User 结尾。
  2. 长文档问答优先走 **RAG / Reranker** 浓缩 Top-5 证据块并编号引用，避免直接塞满 128K。
  3. 业务上线长窗前必做 **中间段埋针测试（Needle-in-a-Haystack）**，实测召回率而非轻信标称窗长。


上下文窗口是模型一次能接收的最大 token 数，包含系统提示、历史、用户问题、检索片段和准备生成的 token；“200K 上下文”不表示每段都能同等利用。注意力成本、训练时的长度分布和位置编码会让模型在长文中间/远端遗漏信息，即“大海捞针”衰减；不同模型、任务和 needle 位置差异很大，要用自己的数据测。长窗口也不是免费的，输入 token、延迟和成本都会上升。

工程策略是把上下文预算显式分配：保留最近对话、压缩历史摘要、先检索再精选片段、给每段来源和序号、将真正问题放近末尾，并在超限前截断。评测做不同长度（1K、10K、100K）和针位置（开头/中间/结尾）的检索/问答，记录准确率与延迟；只测最长长度会掩盖中间遗忘。验收给固定样本和失败样例；错误做法是“窗口够大所以全塞”、跨用户混入历史、或无脑截掉系统约束；上下文是预算，选择与排序比容量更关键。

## 阶段三：Hugging Face `transformers` 全家桶实战（第 14–21 课）

### 第 14 课 `【核心必学】` 生态全景：`Hub`、`transformers`、`datasets`、`accelerate`、`peft`、`trl`

```text
[Hugging Face Hub]  (模型仓库/数据集/Model Card/License/SHA256)
        │  下载/缓存 (.safetensors, 锁定 revision)
        ▼
[datasets] ── Arrow 内存映射 / streaming 流式读取 ──► [transformers]
  (Tokenizer / AutoModel / Trainer)
                                                               │
┌─────────────────────────────────────────────┼────────────────────
  ───┐
▼ ▼ ▼
[peft] (LoRA / QLoRA) [trl] (SFT / DPO / GRPO) [accelerate] (DDP/FSD
  P/DeepSpeed)
```

- **版本锁定铁律**：`transformers`、`peft`、`trl`、`accelerate` 间 API 变更频繁，项目初始化即执行 `pip freeze > requirements.lock` 或 `uv.lock`；生产环境严禁无约束 `pip install -U`。

```bash
pip install transformers datasets accelerate peft trl safetensors
```

### 第 15 课 `【核心必学】` `AutoTokenizer` 与 `AutoModelForCausalLM` 黄金用法

```python
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

model_id = "Qwen/Qwen2.5-0.5B-Instruct"  # 示例：生产请锁定 revision="<commit_hash>"
tok = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    torch_dtype="auto",     # 或显式 torch.bfloat16（新版亦支持 dtype="auto"，以官方为准）
    device_map="auto",
)

messages = [{"role": "user", "content": "用一句话解释梯度下降"}]
prompt = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
inputs = tok(prompt, return_tensors="pt").to(model.device)
input_len = inputs["input_ids"].shape[-1]

with torch.inference_mode():
    out = model.generate(**inputs, max_new_tokens=128, do_sample=False)
print(tok.decode(out[0][input_len:], skip_special_tokens=True))
```

- **常见细节坑**：若忘记切片 `out[0][input_len:]`，解码文本会把整段输入 Prompt 一并打印；若多卡环境下 `device_map="auto"` 把模型切在多个设备，输入张量送入 `model.device`（或首层所在设备）。
- **离线安全下载 CLI（使用 `huggingface-cli` 锁 `revision` 并仅拉 `.safetensors`）**：

```bash
# 先登录或通过环境变量 HF_TOKEN 注入只读令牌，严禁硬编码
huggingface-cli download Qwen/Qwen2.5-0.5B-Instruct \
  --local-dir ./models/qwen2.5-0.5b \
  --revision main \
  --exclude "*.bin" "*.pt" "*.pth" "*.ckpt"
```

- **离线环境加载（断网服务器防联网超时）**：

```python
import os
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
tok = AutoTokenizer.from_pretrained("./models/qwen2.5-0.5b", local_files_only=True)
model = AutoModelForCausalLM.from_pretrained("./models/qwen2.5-0.5b", local_files_only=True, torch_dtype="auto")
```

- **生产发版提醒**：将 `--revision` 替换为精确的 40 位 commit SHA（示例处仅写 `main` 演示），并在 CI 中核验下载目录仅含 `.safetensors` 与配置 JSON。

### 第 16 课 `【核心必学】` `Chat Template` 对话模板配置要点

- **核心规则**：一律使用模型自带 `tokenizer.apply_chat_template()`，严禁手动拼接 `"用户: ...\n助手:"`。
- **训练 vs 推理开关对比**：

| 阶段 | `add_generation_prompt` | 结尾是否含 `EOS` | 典型错误后果 |
| :--- | :--- | :--- | :--- |
| **SFT 微调造样本** | `False` | **必须包含**（否则模型学不会停止吐字） | 推理时不停自问自答直到撞 `max_new_tokens` |
| **推理生成提问** | `True` | 不含（等待模型生成直到吐出 EOS） | 模型把 user 当没说完，接着替用户补充提问 |

- **模板渲染结果肉眼核验代码（开训前必跑）**：

```python
messages = [
    {"role": "system", "content": "你是严谨的后端助手。"},
    {"role": "user", "content": "解释 HTTP 429"},
    {"role": "assistant", "content": "429 Too Many Requests 表示触发限流。"},
]
rendered = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=False)
print(repr(rendered))  # 用 repr() 看清隐藏换行符 \n 与特殊结束符 <|im_end|> / <|eot_id|>
```

### 第 17 课 `【核心必学】` `pipeline()` 极速原型验证

> **大白话理解**：`pipeline()` 是 Hugging Face 打包好的**“一键傻瓜家电”**——你只管说任务类型（比如情感分析 `sentiment-analysis`）和模型名，分词、前向推理、结果解码全替你串好了，3 行代码就能先验证效果。

```python
from transformers import pipeline

# 快速 POC 或离线批处理，注意批量传 batch_size 吃满 GPU
clf = pipeline("sentiment-analysis", model="MODEL_ID", device_map="auto")
print(clf(["物流准时，包装完好。", "漏发配件，客服未回复。"], batch_size=2))
```

- **适用边界**：`pipeline()` 适合立项验证与离线脚本；高并发在线 LLM 生成 API 请迁往 **vLLM / SGLang**。

### 第 18 课 `【进阶精通】` `datasets` 与 `DataCollator` 批处理对齐

- **流式加载百 GB 语料**：`ds = load_dataset("...", split="train", streaming=True)`，底层基于 Arrow 不爆内存。
- **Decoder-Only 批量推理左右补齐铁律**：

| 场景 | `tokenizer.padding_side` | 原因 |
| :--- | :--- | :--- |
| **Decoder-Only 批量生成（Inference）** | **`"left"`**（左补齐） | 确保新生成 Token 紧接每条句子的真实末尾，而非接在 `<pad>` 后面 |
| **Encoder-Only / 部分训练场景** | `"right"`（右补齐） | 常规默认，但训练时须配 `attention_mask` 并将 pad label 置 `-100` |

- **必检 `pad_token`**：Llama 等部分基础模型默认无 `pad_token`（为 `None`），批量处理前先检查：`if tok.pad_token is None: tok.pad_token = tok.eos_token`（微调若需区分结束符，可核验模型卡推荐专用 pad token，避免将结尾 EOS 全部误 mask 为 `-100`）。
- **批量推理验证脚本（对比单条 vs 左补齐 batch 输出是否一致）**：

```python
tok.padding_side = "left"
if tok.pad_token is None:
    tok.pad_token = tok.eos_token

prompts = ["你好，1+1等于几？", "请用一句话总结什么是反向传播算法。"]
batch = tok(prompts, return_tensors="pt", padding=True).to(model.device)
with torch.inference_mode():
    outs = model.generate(**batch, max_new_tokens=64, do_sample=False, pad_token_id=tok.pad_token_id)

# 左补齐后，所有样本有效输入均结束于同一列 input_width，切片统一！
input_width = batch["input_ids"].shape[1]
for i, seq in enumerate(outs):
    print(f"[{i}]", tok.decode(seq[input_width:], skip_special_tokens=True))
```

- **核心判据**：如果 `batch` 推理的答案明显劣于单条推理或出现乱码，立即检查 `padding_side`、`attention_mask` 是否传入、`pad_token_id` 是否设置。

### 第 19 课 `【进阶精通】` `Trainer` + `bf16` + 梯度累积

> **三个名词 10 秒懂**：① `Trainer`＝把训练循环封装好的自动流水线；② `bf16`＝半精度浮点数（显存占用几乎减半，现代显卡更快）；③ **梯度累积**＝显存一次塞不下 32 条数据时，每次塞 2 条连跑 16 步“攒够一车”再更新一次参数，效果等价！

```python
from transformers import TrainingArguments

args = TrainingArguments(
    output_dir="./out",
    per_device_train_batch_size=2,
    gradient_accumulation_steps=16,  # 等效总 batch = 2 * 16 = 32
    learning_rate=2e-4,
    lr_scheduler_type="cosine",
    warmup_ratio=0.05,
    bf16=True,                       # 30/40系、A100/H100 首选；T4/V100 改用 fp16=True
    gradient_checkpointing=True,
    logging_steps=10,
    save_strategy="steps",
    save_steps=100,
    save_total_limit=3,
)
```

*(注：参数名以当前安装的 `transformers` 官方最新文档为准)*

### 第 20 课 `【进阶精通】` `PEFT` LoRA（轻量微调大模型的插件补丁） 微调与合并权重导出

```python
from peft import LoraConfig, get_peft_model

lora_cfg = LoraConfig(
    r=16,
    lora_alpha=32,
    lora_dropout=0.05,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    task_type="CAUSAL_LM",
)
model.config.use_cache = False  # 训练阶段关闭 KV Cache，配合梯度检查点
model = get_peft_model(model, lora_cfg)
model.print_trainable_parameters()

# 训练验收完成后合并权重导出为安全 safetensors：
# merged = model.merge_and_unload()
# merged.save_pretrained("./merged", safe_serialization=True)
# tok.save_pretrained("./merged")
```

- **实践经验**：将 Attention + MLP 全部线性层纳入 `target_modules` 通常显著优于仅挂 `q_proj / v_proj`；LoRA 学习率常见 `1e-4 ~ 2e-4`（高于全参微调）。若显存紧缺，加载底座时叠加 `BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.bfloat16)` 即构成 QLoRA。
- **LoRA 参数量与秩 `r` 速查估算（以单个 `[4096, 4096]` 线性层为例）**：

| 秩 `r` | 原层参数量 | LoRA 旁路参数 `2×4096×r` | 占比 | 适用场景 |
| :--- | ---: | ---: | ---: | :--- |
| `r = 8` | 16.78M | 65.5K | `0.39%` | 格式规范、轻量语气微调 |
| `r = 16` | 16.78M | 131.1K | `0.78%` | 绝大多数行业 SFT 默认首选 |
| `r = 32` | 16.78M | 262.1K | `1.56%` | 复杂代码/推理/多领域混合微调 |
| `r = 64` | 16.78M | 524.3K | `3.12%` | 数据量较大（>5万条）且显存充裕 |

- **典型参数搭配经验**：`lora_alpha` 常取 `r` 的 `2` 倍（即缩放系数 `alpha / r = 2.0`）；调整 `r` 时建议先固定 `alpha / r` 比例做消融实验。
- **常见合并踩坑**：若在 `4-bit` 量化加载的 QLoRA 模型上直接调用 `merge_and_unload()`，会损失精度或报错；正确合并流程是先以 `BF16/FP16` 重新加载原始基座 → `PeftModel.from_pretrained(base, adapter_dir)` → `merge_and_unload()` → `save_pretrained(..., safe_serialization=True)`。

### 第 21 课 `【核心必学】` 安全红线：`trust_remote_code` 与许可证审查

1. **权重格式红线**：只优先加载 `.safetensors`（纯张量、零代码执行风险），拒载来历不明的 `.bin / .pt / .pkl`；遗留权重显式传 `weights_only=True`。
2. **`trust_remote_code=True` 风险**：等同于自动下载并执行第三方任意 `.py` 代码。尽量使用 `transformers` 原生内置架构；确需开启时必须固定 `revision` commit hash 并逐行人工审计仓库全部 `.py` 文件。
3. **双重许可证核查**：同时检查 **基座模型 `License`**（如 Apache-2.0 / MIT vs 月活/商用限制条款）与 **微调数据集来源协议**。

## 阶段四：排错、面试与毕业路线（第 22–24 课）

### 第 22 课 `【核心必学】` 显存 OOM 救急 5 板斧

按投入产出比从高到低依次执行：

| 顺序 | 动作 | 省显存来源 | 代价 |
| :--- | :--- | :--- | :--- |
| 1 | `bf16=True`（或老卡 `fp16=True`） | 权重与激活减半 | 几乎无损 |
| 2 | `gradient_checkpointing=True` + `use_cache=False` | 激活显存降 60%+ | 训练速度慢约 20%–30% |
| 3 | `per_device_train_batch_size=1` + 调大 `gradient_accumulation_steps` | 峰值激活骤降 | 等效 Batch 不变 |
| 4 | 上 **QLoRA (`4-bit NF4`) + `paged_adamw_8bit`** | 底座权重与优化器状态大降 | 轻微速度损耗 |
| 5 | 按数据 P95 分布合理裁剪 `max_length` | 避免单条超长脏样本引爆全 Batch | 检查长文截断影响 |

- **运行中突发 OOM 排查**：若前 20 步正常、第 21 步突然 OOM，多半是某条超长脏样本混入，或评估循环漏写 `with torch.inference_mode():` 堆积计算图。

### 第 23 课 `【求职考证】` Transformer 面试高频 6 连问

1. **为什么除以 `√d_k`？** → 控制点积方差为 `1`，防 Softmax 饱和梯度消失。
2. **Causal Mask 为什么必须加在 Softmax 之前且填 `-inf`？** → 确保未来词权重严格为 `0` 且剩余历史权重和仍为 `1`，无分母信息泄漏。
3. **RoPE 优势在哪？仅作用在哪些矩阵上？** → 乘性旋转将相对距离编入点积，兼具远程衰减与外推能力；仅作用在 **Q 和 K**，不作用于 V。
4. **KV Cache 与 GQA 如何协同省显存？** → KV Cache 消除重算但随 `并发×长度` 暴增，GQA 让多个 Q 头共享少组 K/V 头，直接等比压缩缓存。
5. **Pre-Norm 相比 Post-Norm 优势？** → 保留干净残差主干通道，深层网络梯度稳定、更易收敛。
6. **LoRA 初始化为什么设 `B=0, A` 随机？** → 保证 `t=0` 时旁路增量 `B·A = 0`，训练起点严格等价原预训练模型，不破坏已有知识。

### 第 24 课 `【进阶精通】` 用 50 行代码验证你的第一个 Mini-Transformer 前向流

```python
import torch
import torch.nn as nn
import torch.nn.functional as F

class MiniDecoderBlock(nn.Module):
    def __init__(self, d=64, heads=4):
        super().__init__()
        self.heads, self.dh = heads, d // heads
        self.norm1, self.norm2 = nn.RMSNorm(d), nn.RMSNorm(d)
        self.qkv = nn.Linear(d, 3 * d, bias=False)
        self.proj = nn.Linear(d, d, bias=False)
        self.ffn = nn.Sequential(nn.Linear(d, 4 * d), nn.SiLU(), nn.Linear(4 * d, d))

    def forward(self, x):
        B, T, C = x.shape
        q, k, v = self.qkv(self.norm1(x)).chunk(3, dim=-1)
        q, k, v = [t.view(B, T, self.heads, self.dh).transpose(1, 2) for t in (q, k, v)]
        attn = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        x = x + self.proj(attn.transpose(1, 2).contiguous().view(B, T, C))
        return x + self.ffn(self.norm2(x))

torch.manual_seed(42)
blk = MiniDecoderBlock(d=64, heads=4)
x = torch.randn(2, 16, 64)
y = blk(x)
loss = y.pow(2).mean()
loss.backward()
print("Output shape:", y.shape, "| loss:", round(loss.item(), 4), "| grad finite:", torch.isfinite(blk.proj.weight.grad).all().item())
```

- **常见维度坑**：`transpose(1, 2)` 改变步长导致内存不连续，紧接 `.view(...)` 会报 `view size is not compatible with input tensor's size and stride`，务必先调 `.contiguous()` 或改用 `.reshape(...)`。*(注：`nn.RMSNorm` 需较新 PyTorch 版本，如 2.4+，旧版本可自行用 `x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + eps) * weight` 实现)*
- **常见 PyTorch / HF 报错速查对照表**：

| 报错关键词 | 典型根因 | 直接修复 |
| :--- | :--- | :--- |
| `view size is not compatible` | `transpose/permute` 后直接 `.view()` | 改 `.contiguous().view(...)` 或 `.reshape(...)` |
| `expected scalar type Long` | `input_ids` 或 `labels` 不是 `int64` | 显式 `.long()` |
| `must have same dtype` | `bf16` 权重与 `fp32` 手建张量混算 | 启用 `autocast` 或对齐 `.to(model.dtype)` |
| `grad_checkpointing + use_cache` | 训练态同时开启梯度检查点与 KV 缓存 | 显式设 `model.config.use_cache = False` |
| `CUDA error: device-side assert` | `Embedding` 索引越界（`token_id >= vocab_size`）或标签超出类别 | 切 `CUDA_LAUNCH_BLOCKING=1` 定位并校验 `ids.max() < vocab_size` |
| `Decoder-only architecture` 警告 | 批量推理未设 `padding_side="left"` | 推理前设 `tok.padding_side = "left"` 并传 `attention_mask` |

> **配套实战工程**：[ai-rag-eval-starter](../../projects/ai-rag-eval-starter/README.md) 可直接运行。建议动手：给本地模型回答加入检索、引用和知识库外拒答。

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：先手算一个 4×4 因果自注意力矩阵，再用 Hugging Face 本地配置实例化微型 GPT-2，核对 logits 形状与掩码效果。

**最低版本**：Python 3.12+、NumPy 2.x；Lv2 另需 PyTorch 2.4+ 与 `transformers` 4.45+。

##### Lv1｜零基础最小版（10 分钟跑通）

**第 1 步｜建目录与文件**

```bash
python -c "from pathlib import Path; p=Path('r11_transformer/attention.py'); p.parent.mkdir(parents=True, exist_ok=True); p.touch()"
```

**第 2 步｜复制完整代码**

```python
import numpy as np

np.random.seed(7)
SEQ_LEN, DIM = 4, 8

q = np.random.randn(SEQ_LEN, DIM)
k = np.random.randn(SEQ_LEN, DIM)
v = np.random.randn(SEQ_LEN, DIM)

def softmax(matrix):
    # 先减同行最大值，避免 exp 溢出造成 NaN。
    shifted = matrix - matrix.max(axis=-1, keepdims=True)
    exp = np.exp(shifted)
    return exp / exp.sum(axis=-1, keepdims=True)

scores = q @ k.T / np.sqrt(DIM)

# 上三角位置改成极小负数，保证第 i 个 Token 看不到后续位置。
causal_mask = np.triu(np.full((SEQ_LEN, SEQ_LEN), -1e9), k=1)
weights = softmax(scores + causal_mask)
output = weights @ v

print("attention_shape=", weights.shape)
print("row_sums=", np.round(weights.sum(axis=1), 6).tolist())
future_masked = bool(weights[0, 1:].max() < 1e-12)
# 用断言把因果掩码变成可执行门禁，漏掩码时必须失败而不是只打印 False。
assert future_masked, "future token leak"
print("future_masked=", future_masked)
print("output_finite=", bool(np.isfinite(output).all()))
```

**第 3 步｜运行并核对输出**

```bash
python r11_transformer/attention.py
```

预期输出：

```text
attention_shape= (4, 4)
row_sums= [1.0, 1.0, 1.0, 1.0]
future_masked= True
output_finite= True
```

**第 4 步｜故意改错看坑（真实报错）**：把 `-1e9` 掩码写成 `0` 会触发 `AssertionError: future token leak`；修法是对上三角施加强负值，并用可执行断言保证第 0 行后三列接近 0。

##### Lv2｜进阶升级 + 正规大厂目录结构

大厂标准分层目录树：

```text
transformer-lab/
├─ models/{configs,tokenizers,adapters}
├─ preprocessing/{dataset,collator}
├─ training/{trainer,checkpoint}
├─ evaluation/{shape,mask,report}
└─ serving/{batch,health}
```

**关键增量代码（离线构造微型 GPT-2，核对形状与有限值）**

```python
import torch
from transformers import GPT2Config, GPT2LMHeadModel

torch.manual_seed(7)
# 用极小配置在内存中构造模型，验证形状无需下载远程权重。
config = GPT2Config(
    vocab_size=64,
    n_positions=16,
    n_embd=16,
    n_layer=1,
    n_head=2,
    pad_token_id=0,
)
model = GPT2LMHeadModel(config).eval()
input_ids = torch.tensor([[1, 4, 9, 7]], dtype=torch.long)
attention_mask = torch.ones_like(input_ids)

# eval 模式关闭训练态随机分支，固定输入才能得到稳定回归结果。
with torch.no_grad():
    logits = model(input_ids=input_ids, attention_mask=attention_mask).logits

expected = (1, 4, 64)
# 尾维等于词表大小，有限值检查可提前发现掩码或初始化导致的 NaN。
print({
    "shape_ok": tuple(logits.shape) == expected,
    "finite": bool(torch.isfinite(logits).all()),
    "vocab_tail": int(logits.shape[-1]),
})
```

预期输出：

```text
{'shape_ok': True, 'finite': True, 'vocab_tail': 64}
```

##### Lv3｜准上线加固清单

- 配置与密钥：模型 ID、修订号、适配器路径和随机种子版本化；Hugging Face 令牌只走环境变量，仓库仅留示例键名。
- 可观测：记录 input shape、attention mask、模型哈希、Token 数与 P95 延迟；输入正文和令牌脱敏并暴露 `/healthz`。
- 稳定性：批次 token 上限、超时和内存预算必须显式限制；形状不一致立即拒绝，模型加载失败回滚上一修订。
- 安全：优先固定 revision 和本地缓存哈希；不可信文本只作数据，不拼接进系统指令，输出按 Schema 校验。
- 交付与回滚：CI 运行形状、因果掩码、NaN 和固定评测集回归；新权重异常时可切回上一 checkpoint。
- 可测验收：logits 形状 100% 正确、未来 Token 泄漏 0；简历可写“示例目标：验证 1 层 Transformer 前向，固定种子重放 3 次，掩码与稳定性缺陷 0。”

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A Transformer 核心模块速查表

| 组件 | 作用 |
| :--- | :--- |
| `Tokenizer` | 文本与整数 Token ID 双向转换 |
| `Embedding` | Token ID 查表映射为 `d_model` 维浮点向量 |
| `RoPE` | 对 Q/K 旋转编码相对位置信息 |
| `GQA / FlashAttention` | 压缩 KV Cache 显存 / 加速长序列注意力 |
| `RMSNorm / SwiGLU` | 稳定深层训练 / 高效门控前馈层 |
| `KV Cache` | 推理阶段缓存历史 K/V 消除重复计算 |
| `MoE` | 稀疏激活部分专家以省算力（全部权重仍占显存） |

#### 附录 B 常见 Bug / 事故对比与排障清单

| 常见错误 | 症状 | 正确做法 |
| :--- | :--- | :--- |
| 手拼对话字符串漏调 `apply_chat_template` | 答非所问、停不下来 | 统一调模板（训练 `False` / 推理 `True`） |
| 批量推理用默认右补齐 `"right"` | Batch 输出全乱码 | Decoder-Only 批量生成设 `padding_side="left"` |
| `pad_token = eos_token` 后直接全 mask `-100` | 真实结尾 EOS 被忽略，模型学不会停止 | 核对掩码逻辑，仅屏蔽补齐位 `pad`，保留结尾 EOS |
| 遗漏 `attention_mask` | 模型把 `<pad>` 当有效正文算注意力 | 所有批处理输入显式传 `attention_mask` |
| 训练开了 `use_cache=True` | 与梯度检查点冲突或暴涨显存 | 训练设 `model.config.use_cache = False` |
| 误开 `trust_remote_code=True` | 执行恶意第三方代码 | 优先原生架构；必要时锁 `revision` 并人工审计 |
| 以为 MoE 激活 3B 只需要小显存 | 加载即 OOM | 按总参数量估算权重显存 |

### 附录 C：Transformer 常见配置与参数量手算核验（纯 Python 标准库）

```python
def estimate_dense_params_b(vocab, d_model, layers, intermediate, num_heads, num_kv_heads, tie_embed=True):
    # 粗略估算现代 GQA + SwiGLU 稠密 Decoder-Only 模型参数量（单位：十亿 B）
    head_dim = d_model // num_heads
    embed = vocab * d_model * (1 if tie_embed else 2)
    attn_per_layer = d_model * (num_heads * head_dim) * 2 + 2 * d_model * (num_kv_heads * head_dim)
    ffn_per_layer = 3 * d_model * intermediate  # SwiGLU: gate, up, down
    norms_per_layer = 2 * d_model
    total = embed + layers * (attn_per_layer + ffn_per_layer + norms_per_layer) + d_model
    return total / 1e9

# 示例结构估算（接近常见 8B 级 GQA 模型尺寸）
p_b = estimate_dense_params_b(
    vocab=128256, d_model=4096, layers=32, intermediate=14336,
    num_heads=32, num_kv_heads=8, tie_embed=False
)
print(f"估算总参数量: {p_b:.2f}B | BF16 权重约 {p_b * 2:.1f} GB")
```

*(预期输出：约 `8.03B | BF16 权重约 16.1 GB`。精确参数量以对应模型 `config.json` 与 `sum(p.numel() for p in model.parameters())` 为准)*

- **多卡分布式启动 CLI 速查（`accelerate`）**：

```bash
# 首次交互生成多卡配置（选择 DDP / FSDP / DeepSpeed 与 bf16）
accelerate config

# 使用 4 张本地 GPU 启动训练脚本（替代手写 torchrun）
accelerate launch --num_processes=4 scripts/train_sft.py --config configs/sft.yaml
```

- **训练前 safetensors 权重元信息与完整性检查（零执行反序列化风险）**：

```python
from safetensors import safe_open

# 无需将大权重完整载入显存，即可检查张量名、形状与 dtype（防残缺或错配）
with safe_open("./models/qwen2.5-0.5b/model.safetensors", framework="pt", device="cpu") as f:
    keys = list(f.keys())
    print("张量总数:", len(keys))
    for k in keys[:5]:
        s = f.get_slice(k)
        print(f"  {k}: shape={s.get_shape()}")
```

- **常见训练参数配置对照表（LoRA SFT 起步基线，随数据集规模与显卡实测调整）**：

| 模型量级 | `per_device_bs` | `grad_accum` | 等效 Batch | `lr` (LoRA) | `lora_r / alpha` | `max_length` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `0.5B–3B` | 4–8 | 4–8 | 32 | `2e-4` | `16 / 32` | `1024–2048` |
| `7B–8B` | 1–2 | 16–32 | 32 | `1e-4 ~ 2e-4` | `16 / 32` | `1024–2048` |
| `14B–32B` (QLoRA) | 1 | 32 | 32 | `5e-5 ~ 1e-4` | `16 / 32` | `1024–2048` |

#### R3 定向补强 · transformer-huggingface-course

##### 反适用边界：什么时候不要用
Transformer 不是所有表格/时间序列的默认选择；样本少、解释要求高或时延极低时改用树模型/线性模型/规则。换模型不能靠复制 pipeline 名称：tokenizer、max length、特殊 token、padding side、attention mask 与标签映射必须配套；截断掉结论再让分类器判断会错。生成任务里模型“流畅”不是事实，解码温度不解决知识错误；闭源权重和训练数据许可证要查，不能只看到 `open` 就商用。微调不总胜过检索/提示；小类别改动优先评测提示与规则。

##### 官方工具清单
- **Hugging Face Transformers/Trainer 官方文档**：核对任务头、logits、labels、eval 模式与 generation 配置；库版本以官方当前文档和锁文件为准。
- **Datasets 官方文档**：保持切分不泄漏，检查重复样本、标签分布和去标识，不直接加载来源不明脚本。
- **Evaluate/项目官方指标实现**：宏/微平均、阈值与校准明确，训练集指标不作为泛化结论。
- **Safetensors/官方模型卡与许可证**：核对权重格式、来源、许可、数据和限制；不加载陌生 `pickle` 权重。

##### 闭卷自测
<details class="qa-box">
<summary>1. `model.eval()` 就关闭梯度了吗？</summary>
<p>不。eval 切 Dropout/BN 等行为；推理还应在 `torch.no_grad` 或 `inference_mode`，否则计算图与内存仍增。</p>
</details>
<details class="qa-box">
<summary>2. 为什么不能把所有句子截到 512 token？</summary>
<p>重要证据可能在末尾。应分块/滑窗或选择支持长上下文并验证；截断率要作数据质量指标。</p>
</details>
<details class="qa-box">
<summary>3. 数据集随机切分可能泄漏什么？</summary>
<p>同一人的多段、重复文档或近重复样本跨训练测试，模型记住即可高分。应分组/时间去重切分并报告外部测试。</p>
</details>

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

1. 加载 Hugging Face 模型先核对 **`tokenizer.pad_token`、`padding_side` 与 `chat_template`**，并对比单条推理与 batch 推理结果完全一致。
2. 微调优先跑通 **`LoRA / QLoRA`** 并监控验证集曲线（配 `gradient_checkpointing=True` + `bf16=True` + `use_cache=False`），确认收益后再评估全参。
3. 权重只认准 **`.safetensors` + 固定 `revision`**；上线商用前核查模型与数据集双方许可证。

### 二、常见事故复盘与排查顺序

> 典型事故：Tokenizer 左右 padding 反向导致 batch 输出乱码；手动移位叠加 HF 内部移位导致训练失真；盲开 `trust_remote_code=True` 引入供应链风险。排查顺序：① 对照单条 vs batch 输出；② 打印解码后的实际训练文本与 `labels != -100` 片段肉眼核验；③ 禁用未审计远程代码。

### 三、随身工具箱与组合口诀

- **模型下载与版本管理**：`huggingface-cli`（断点续传、校验哈希与锁定 `revision`）
- **微调与对齐框架**：`PEFT` + `TRL` / `LLaMA-Factory` + `Accelerate`
- **注意力可视化与监控**：BertViz + TensorBoard / Weights & Biases + `nvtop`

> **组合口诀**：优先 `safetensors` + 锁 `revision` → 核验模板与左/右 padding → 批推理必带 `attention_mask` → 显存吃紧先开 `bf16` + 梯度检查点 + FlashAttention。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`LoRA`** | Low-Rank Adaptation | 低秩微调：只改一小部分外挂参数，大幅省显存 |
| **`QLoRA`** | Quantized LoRA | 底模量化压缩后再做 LoRA 微调，消费级显卡也能跑 |
| **`OOM`** | Out Of Memory | 内存溢出：程序吃光内存被系统强杀 |
| **`RAG`** | Retrieval-Augmented Generation | 检索增强生成：先搜私域资料再让 AI 照着答，少瞎编 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`LLM`** | Large Language Model | 大语言模型，擅长理解和生成文字与代码 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`CLI`** | Command Line Interface | 命令行界面：在黑框/终端里敲指令操作电脑或工具 |
| **`vLLM`** | vLLM | 高并发开源大模型推理引擎 |
| **`YAML`** | YAML Ain't Markup Language | 靠缩进表示层级的配置文件格式（Docker/K8s/CI 常用） |
| **`VRAM`** | Video RAM | 显存：决定本地能不能装下某个大模型/出图模型 |
| **`SHA256`** | Secure Hash Algorithm 256-bit | 安全哈希指纹算法，核对下载文件完整性 |
| **`SGLang`** | Structured Generation Language | 主打高吞吐与结构化输出的大模型推理引擎 |
| **`P95`** | 95th Percentile Latency | 95% 的请求都比它快，比平均值更能暴露卡顿 |


### 精通级毕业验收项目与交付标准（Transformer 架构深解与 Hugging Face transformers 实战）

- **综合实战任务**：完成一次从数据切分、基线模型、训练/对齐/量化到离线评测与显存吞吐记录的实验闭环。核心检验术语：`LoRA`、`QLoRA`、`OOM`、`RAG`。
- **安全与边界红线**：优先 `.safetensors` 权重，拒跑来源不明 `.pkl/.ckpt`。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 给出可复现随机种子、基线对比与误差分析（不只是刷单一高分） | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 数据泄漏导致指标虚高，或忽略上线推理显存/P99 延迟约束 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
