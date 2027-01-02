# PyTorch、RAG 工程化、测评与本地推理部署

> **安全与合规红线**：下载开源模型权重优先认准官方可信仓库与 `.safetensors` 格式（避免来历不明的 `.pkl` / `.pt` Pickle 文件在反序列化时执行恶意代码）；遗留 PyTorch checkpoint 加载显式传 `weights_only=True`；Ollama/vLLM 默认仅绑定 `127.0.0.1` 禁裸露公网；API Key 禁硬编码入库；涉及用户隐私数据须本地或合规私有化部署。

> **前置知识与本课定位**：请先掌握 [《Python 零基础》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html) 与 [《数理逻辑桥接课》](../cs-math-logic-foundation/程序员与AI零基础数理逻辑桥接课.html)。本课打通“只会调接口”与“真正 AI 工程师（PyTorch 训练微调 + 混合检索 RAG + Eval 回归测评 + 量化与高并发部署）”之间的工程断层。

## 第一部分：PyTorch 核心地基

### 第 1 课 从会调 API 到真正理解深度学习

零基础导读：PyTorch 用张量和自动微分训练模型；工程化再接入 Transformer、参数高效适配、检索评测、服务部署与量化。它像一张会记录每步计算并可倒放的实验台，前进时得输出，回放时算每步对误差的贡献；但数据、评测和部署不会因框架方便而自动正确。

做问答系统时先固定评测集，比较检索、重排和适配后的模型；保存可复现配置与权重，部署前测延迟、显存、量化和失败输入。模型能训练不等于业务有效，GPU 显存够也不等于吞吐高；只看平均生成速度、没有数据切分与端到端评测，微调可能只记住答案。

#### 0. 零基础先装环境（Python 虚拟环境 + PyTorch CPU/GPU 验证）

PyTorch 不能直接双击运行，需要 **Python 3.10–3.12 + 独立虚拟环境（`venv` 或 `uv`）+ PyTorch 安装包**，并推荐搭配免费编辑器 **VS Code（装 Python + Jupyter 扩展）**。

```bash
# 1. 创建并激活独立虚拟环境（Win PowerShell: .venv\Scripts\Activate.ps1）
python -m venv .venv
source .venv/bin/activate

# 2. 没 NVIDIA 独立显卡的电脑先装 CPU 版（体积小、100% 能跟着学）
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
# 若有 NVIDIA 独显，请以 pytorch.org 首页按你的 CUDA 版本生成的官方命令为准

# 3. 运行 1 行自检，确认安装成功
python -c "import torch; print('PyTorch:', torch.__version__, 'CUDA可用:', torch.cuda.is_available())"
```

- **验证成功**：终端正常打印 `PyTorch: 2.x.x CUDA可用: True/False`（CPU 版显示 `False` 完全正常，能跑通本章全部教学张量运算）。
- **最常见报错**：提示 `No module named 'torch'` → 终端忘激活 `.venv`，或 VS Code 右下角选错了 Python 解释器（切到 `.venv` 里的那个即可）。

#### 1. PyTorch（第 1 课）：概念来路与适用边界

##### 1.1 PyTorch（第 1 课）：核心概念与背景

早期深度学习框架静态图晦涩难调，研究人员苦不堪言；Meta 开源的 PyTorch 以“所写即所得”动态图与亲切 Python 风格横扫全球科研与工业界。

**关键节点**：

- **2016**：PyTorch 开源，以动态计算图迅速征服学术圈
- **2018**：PyTorch 1.0 合并生产部署能力
- **2023**：PyTorch 2.0 引入 torch.compile 提速训练推理
- **当下**：成为大模型、视觉与多模态工程绝对主流框架

#### 2. 动手核验：从会调 API 到真正理解深度学习

| 操作 | 输入形状 | 输出形状 | 常见坑 |
| :--- | :--- | :--- | :--- |
| `x.unsqueeze(1)` | `[B, C]` | `[B, 1, C]` | 用于匹配 `[B, T, C]` 做广播相加 |
| `x.squeeze(-1)` | `[B, T, 1]` | `[B, T]` | 不传维度时可能把 `B=1` 一并挤掉导致报错 |
| `x.transpose(1, 2)` | `[B, T, C]` | `[B, C, T]` | 改变 stride 变不连续，紧接 `.view` 会报错，须先 `.contiguous()` 或改 `.reshape()` |
| `x.permute(0, 3, 1, 2)` | `[B, H, W, C]` | `[B, C, H, W]` | OpenCV/PIL 图像喂 PyTorch 卷积必做 |
| `torch.cat([a, b], dim=-1)` | `[B, T, 64]`, `[B, T, 32]` | `[B, T, 96]` | 除拼接维外其余维必须完全相等 |

| dtype | 每元素字节 | 动态范围 / 精度 | 典型用途 |
| :--- | :--- | :--- | :--- |
| `torch.float32` (`fp32`) | 4 B | 范围大、精度高 | 优化器主权重、数值敏感归一化 |
| `torch.bfloat16` (`bf16`) | 2 B | 范围同 `fp32`，不易溢出 | **RTX 30/40系、A100/H100 首选训练精度** |
| `torch.float16` (`fp16`) | 2 B | 范围小，易上溢/下溢变 `NaN` | 老卡 T4/V100（须配 `GradScaler`） |
| `torch.int64` (`long`) | 8 B | 整数索引 | `token_ids`、`CrossEntropyLoss` 目标标签 |

#### 3. 底层结构：从会调 API 到真正理解深度学习

- **工程现实**：调用一次 `client.chat.completions.create()` 只需 10 行代码；但面对 **幻觉编造、首字延迟 8 秒、账单失控、私有数据禁出内网** 四大生产问题时，必须靠 AI 工程能力兜底。
- **AI 工程师五根支柱与系统全景图**：

```text
[1. 数据清洗/切片] ──► [2. PyTorch/LoRA 微调] ──► [.safetensors 安全权重]
         │                                               │
         ▼                                               ▼
[3. 混合检索+Rerank RAG] ──(含 Pre-Filter 权限)──► [5. 量化/Ollama/vLLM 服务]
         │                                               │
         └──────────────► [4. Eval 自动化回归测评] ◄──────┘
                         (Recall / Faithfulness / TTFT / TPS)

```

- **主流开发工具**： 推荐使用 **PyCharm** 或 **VS Code（Python / Jupyter 扩展）** 编写与调试代码（勿用系统记事本）；实验过程使用 **TensorBoard / Weights & Biases / MLflow** 记录 loss 与超参；使用 **`nvtop` / `nvidia-smi dmon`** 盯显存与 GPU 利用率；使用 **`torch.profiler`** 定位 DataLoader 瓶颈。
- **IDE 与可观测工具**： 推荐使用 **PyCharm** 或 **VS Code（Python / Jupyter 扩展）** 编写与调试代码（勿用系统记事本）；实验过程使用 **TensorBoard / Weights & Biases / MLflow** 记录 loss 与超参；使用 **`nvtop` / `nvidia-smi dmon`** 盯显存与 GPU 利用率；使用 **`torch.profiler`** 定位 DataLoader 瓶颈。
- **最小依赖核查（安装版本以官方最新文档为准）**：`torch`、`transformers`、`safetensors`、`sentence-transformers`、`rank-bm25`、`datasets`。
- **PyTorch 常用张量形状变换速查（最常触发维度报错处）**：

- **标准工程目录骨架**：`configs/`（模型与切片 YAML）、`data/`（原始文档与 Eval 黄金 JSONL）、`src/ingest.py`（解析切片入库）、`src/retrieve.py`（BM25+向量+RRF+Rerank）、`src/eval.py`（自动化回归报告）、`src/train_lora.py`（轻量微调）、`checkpoints/`（仅存经核验的 `.safetensors`）。

<hr class="ztjh-merge-sep" />

**衔接：张量（`Tensor`）与 GPU / MPS 加速**

- **大白话定义**：`Tensor` 是支持自动求导与 GPU 并行计算的多维数组：0 维标量 `()`、1 维向量 `(C,)`、2 维矩阵 `(B, C)`、3 维序列 `(B, T, C)`、4 维图像批次 `(B, C, H, W)`。
- **常见张量 dtype 与字节宽对照**：

```python
import torch

device = (
    "cuda" if torch.cuda.is_available()
    else ("mps" if torch.backends.mps.is_available() else "cpu")
)
x = torch.randn(4, 16, device=device)  # 模型与输入张量必须位于同一设备
linear = torch.nn.Linear(16, 8).to(device)
y = linear(x)
print(device, y.shape, y.dtype)

```

- **高频报错 vs 修复**：`RuntimeError: Expected all tensors to be on the same device` → 打印 `model_param.device` 与 `x.device`，将漏移的张量/模型 `.to(device)`；`Expected scalar type Long` → `CrossEntropyLoss` 的类别标签须为 `y.long()`。

#### 4. 停手条件：从会调 API 到真正理解深度学习

- **三端设备自适应写法（禁止硬编码 `.cuda()`）**：
### 第 2 课 自动求导 `autograd` 与梯度清零坑

- **核心三步顺序（不可颠倒）**：
  1. `optimizer.zero_grad(set_to_none=True)`：清空上一轮残留梯度（`set_to_none=True` 比填零更省内存读写）。
  2. `loss.backward()`：沿动态计算图反向传播计算各叶子参数 `.grad`。
  3. `optimizer.step()`：按优化器规则（如 AdamW）更新参数。
- **典型 bug vs 正确写法**：

| 错误写法 | 症状 | 正确写法 |
| :--- | :--- | :--- |
| 漏写 `optimizer.zero_grad()` | 梯度每步累加，等效步长畸变、Loss 震荡爆炸 | 每个参数更新周期前清零（梯度累积除外） |
| 评估时写 `loss.item()` 前未 `detach()` | 把带计算图的 `loss` 存进列表 `losses.append(loss)` 引发**内存/显存持续泄漏 OOM** | 记录指标一律写 `losses.append(loss.item())` |
| 对非标量直接 `y.backward()` | 报错 `grad can be implicitly created only for scalar outputs` | 先归约成标量（如 `.mean()` 或 `.sum()`）再反向 |

- **PyTorch 混合精度 + 梯度累积标准写法（防 `fp16` 溢出与显存峰值爆表）**：

```python
accum_steps = 4
opt.zero_grad(set_to_none=True)
for step, (bx, by) in enumerate(train_loader, start=1):
    bx, by = bx.to(device), by.to(device)
    with torch.autocast(device_type="cuda", dtype=torch.bfloat16):  # 支持 bf16 显卡首选
        logits = model(bx)
        loss = loss_fn(logits, by) / accum_steps  # 必须先除累积步数，保持梯度尺度一致
    loss.backward()
    if step % accum_steps == 0:
        nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
        opt.step()
        opt.zero_grad(set_to_none=True)

```

- **常见错误**：做梯度累积时漏写 `/ accum_steps`（等价把学习率放大 `accum_steps` 倍），或在 `fp16` 老卡（T4/V100）上未配 `torch.amp.GradScaler()` 导致梯度下溢归零。

### 第 3 课 `Dataset`、`DataLoader` 与标准训练/验证循环

- **数据集切分铁律**：严格划分 **训练集（学规律）/ 验证集（调超参与早停）/ 测试集（密封终验）**；`shuffle=True` 仅用于训练集。
- **吞吐调优要点**：CUDA 训练常用 `pin_memory=True` 加速 CPU→GPU 拷贝；Linux 下可设 `num_workers=2~8` 并行加载（Windows/Jupyter 下遇多进程报错时先降为 `num_workers=0` 排障）。
- **完整可运行最小分类训练/评估模板**：

```python
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

torch.manual_seed(42)
device = "cuda" if torch.cuda.is_available() else "cpu"

ds_train = TensorDataset(torch.randn(128, 16), torch.randint(0, 2, (128,)))
ds_val = TensorDataset(torch.randn(32, 16), torch.randint(0, 2, (32,)))
train_loader = DataLoader(ds_train, batch_size=16, shuffle=True)
val_loader = DataLoader(ds_val, batch_size=16, shuffle=False)

model = nn.Sequential(nn.Linear(16, 32), nn.ReLU(), nn.Linear(32, 2)).to(device)
opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-2)
loss_fn = nn.CrossEntropyLoss()

for epoch in range(3):
    model.train()
    tr_loss = 0.0
    for bx, by in train_loader:
        bx, by = bx.to(device), by.to(device)
        opt.zero_grad(set_to_none=True)
        loss = loss_fn(model(bx), by)
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
        opt.step()
        tr_loss += loss.item()

    model.eval()  # 关闭 Dropout、锁定 BatchNorm 运行均值/方差
    correct = 0
    with torch.inference_mode():  # 免建计算图，开销低于 no_grad()
        for bx, by in val_loader:
            bx, by = bx.to(device), by.to(device)
            correct += (model(bx).argmax(dim=-1) == by).sum().item()
    print(f"epoch={epoch+1} train_loss={tr_loss/len(train_loader):.4f} val_acc={correct/len(ds_val):.3f}")

```

### 第 4 课 过拟合、欠拟合与正则化（早停 / Dropout / 学习率调度）

| 训练现象 | 诊断 | 对症措施 |
| :--- | :--- | :--- |
| 训练 Loss 与验证 Loss 均高且停滞 | **欠拟合**（容量不足 / LR 过小 / 标签bug） | 先做 **1-batch 过拟合测试**；放大网络容量、调大 LR、查标签对齐 |
| 训练 Loss 趋 0，验证 Loss 反升 | **过拟合**（死记硬背） | 增补高质量数据、加 `weight_decay` / `Dropout`、数据增强、**Early Stopping** |
| Loss 剧烈抖动或出现 `NaN` | 学习率过高 / 脏数据 / `fp16` 溢出 | 降 LR、启用 `clip_grad_norm_`、切 `bf16`、排查输入 `inf/nan` |

- **标准调度器配方**：`Warmup`（前 5% 步数线性预热，防初始大梯度冲毁权重）+ `CosineAnnealingLR`（后期细步收敛）。

### 第 5 课 Tokenizer（词元）与为什么中文有时更费 Token

#### 1. Tokenizer（词元）：形成机制与判断依据

- **工作原理**：文本经 BPE / SentencePiece 子词表切分为整数 Token ID 序列后才能输入 Embedding。
- **三大工程影响**：
  1. **成本与窗口差异**：早期英文中心词表可能把 1 个汉字拆为 2–3 个字节 Token；新世代多语/国产模型对中文压缩率通常显著更高（微调前务必实测 `tokens / 汉字数`）。
  2. **字符级任务盲区**：大模型看不到单词内逐字母拼写，遇到“统计某词含几个字母 r”容易数错（因为整个词块只对应 1–2 个整数 ID）。
  3. **计费与限长口径**：API 账单、`max_model_len` 与 `max_tokens` 一律按 Token 计数，非按字符数。

#### 2. 自注意力机制（Self-Attention）白话直觉

- **类比（图书馆检索）**：`Query (Q)` 是当前词发出的查询，`Key (K)` 是句子里每个词的索引标签，`Value (V)` 是每个词携带的实际语义。通过 `(Q @ K^T) / √d_k` 计算相关性得分，经 `softmax(dim=-1)` 归一为概率权重，再加权汇聚 `V`。
- **多头注意力（Multi-Head）**：将特征维 `d_model` 均分到 `H` 个子空间并行计算（如 `4096 / 32 = 128`），分别捕获语法结构、指代关系、长程主题等不同维度信息。

#### 3. 什么时候用 Prompt、RAG 还是微调（Fine-Tuning）？

严格按成本从低到高决策，禁止跳过前两层盲目微调：

| 层次 | 方案 | 适用条件 | 成本与维护 |
| :--- | :--- | :--- | :--- |
| **第 1 层** | **Prompt + Few-Shot + 结构化输出** | 通用总结、分类、信息抽取 | 极低（分钟级验证） |
| **第 2 层** | **RAG（混合检索 + 重排）** | 私有文档、高频更新知识、**必须可溯源引用** | 低–中（改知识只需重建索引） |
| **第 3 层** | **LoRA（轻量微调大模型的插件补丁） / QLoRA 微调** | 固定特定格式/领域术语、或大模型蒸馏给小模型降延迟 | 中–高（需高质量清洗样本与 Eval） |

#### 4. LoRA / QLoRA 高效微调原理

- **原理拆解**：冻结预训练权重 `W0`（shape `[d_out, d_in]`），旁路挂两个极瘦的低秩矩阵 `B ([d_out, r])` 与 `A ([r, d_in])`（秩 `r` 常取 `8/16/32`）。前向输出 `W0·x + (alpha/r) * B·A·x`。初始化 `A` 随机、`B` 全零，确保训练起点等价原模型；上线前 `merge_and_unload()` 合并进 `W0`，推理零额外开销。
- **QLoRA 显存优势**：基座权重以 `4-bit NF4` 量化冻结，仅用 `bf16` 训练约 0.5%–2% 的旁路 LoRA 参数并配分页 8-bit 优化器，让单张 16–24GB 消费级显卡即可跑通 7B/8B 微调实验（实际显存以 `seq_len` 与 `batch_size` 实测为准）。
- **单卡微调显存组件对照表（以 7B/8B 级模型、短序列 `seq=1024` 为例，粗略数量级估算）**：

| 微调方案 | 基座权重 | 梯度 + 优化器 | 激活 (开 checkpointing)；典型最低显卡起步 |
| :--- | :--- | :--- | :--- |
| 全参微调 (`BF16 + AdamW`) | ~15 GB | ~90–100 GB | ~5–15 GB；多卡 80GB (FSDP/DeepSpeed) |
| LoRA (`BF16`) | ~15 GB | ~0.5–2 GB | ~3–8 GB；单卡 24GB（紧）/ 40GB+ |
| **QLoRA (`4-bit NF4 + paged_adamw_8bit`)** | **~5 GB** | **~0.5–1.5 GB** | **~3–8 GB**；**单卡 16–24GB** |

*(注：数值为教学粗估，随 `max_length`、`batch_size`、`target_modules` 与框架版本显著波动，以 `nvidia-smi` 实测为准)*

<hr class="ztjh-merge-sep" />

**衔接：安全权重格式：`safetensors` vs 高危 `pickle`**

- **风险本质**：传统 `.pkl` / `.pt` / `.pth` 依赖 Python `pickle` 反序列化，恶意构造的文件可在 `torch.load()` 瞬间执行任意系统命令。
- **安全规范清单**：
  1. 优先下载官方仓库的 **`.safetensors`**（纯张量数据，零代码执行，支持 `mmap` 快速加载）或 **`GGUF`**。
  2. 读取遗留 PyTorch checkpoint 时显式传 `torch.load(path, map_location="cpu", weights_only=True)`。
  3. 生产环境锁定仓库 `revision`（commit hash）并核验 SHA256，默认禁用未经源码审查的 `trust_remote_code=True`。
- **本地权重目录安全扫描脚本（纯 Python 标准库，上线前检查）**：

```python
from pathlib import Path
import hashlib

def audit_model_dir(model_dir: str):
    risky_ext = {".pkl", ".pickle", ".pt", ".pth", ".bin", ".ckpt"}
    for p in sorted(Path(model_dir).rglob("*")):
        if not p.is_file():
            continue
        if p.suffix.lower() in risky_ext:
            print(f"[告警-Pickle风险] {p} (如确需加载，须核验来源并传 weights_only=True)")
        elif p.suffix.lower() == ".safetensors":
            h = hashlib.sha256()
            with open(p, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
            print(f"[安全-safetensors] {p.name} sha256={h.hexdigest()[:16]}...")

```

## 第二部分：生产级 RAG 检索增强工程

### 第 6 课 文档解析与分块（Chunking）生死线

- **工程真相**：RAG 答非所问，约 80% 源自解析毁掉表格/排版，或硬按固定字符切断了标题与正文关联。
- **三种高质量切块策略**：
  1. **结构化解析**：PDF 优先用保留版面与表格的解析工具（PyMuPDF / Docling / Unstructured 等），将表格转成完整 Markdown 或 HTML。
  2. **按标题层级 + 重叠切分**：块长常见 `300–600` Token、相邻块保留 `10%–15%` Overlap；每块头部注入面包屑上下文（如 `[员工手册 > 休假制度 > 年假]`）。
  3. **父子切块（Parent-Child）**：用 `150–250` Token 小块精确命中检索，把关联的 `600–1000` Token 父段落送给大模型阅读，兼得命中率与语境完整度。
- **按 Markdown 标题切块并保留重叠的最小代码（纯 Python 标准库）**：

```python
import re

def chunk_markdown(md_text: str, max_chars: int = 400, overlap: int = 60) -> list[dict]:
    """按标题分段后再做滑动窗口切块，避免把章节标题和正文拆散"""
    sections = re.split(r"(?m)^(?=#{1,3}\s)", md_text.strip())
    chunks = []
    for sec in sections:
        sec = sec.strip()
        if not sec:
            continue
        title = sec.splitlines()[0].lstrip("#").strip()
        body = "\n".join(sec.splitlines()[1:]).strip() or sec
        start = 0
        while start < len(body):
            piece = body[start:start + max_chars]
            chunks.append({"title": title, "text": f"[{title}]\n{piece}"})
            if start + max_chars >= len(body):
                break
            start += max(1, max_chars - overlap)
    return chunks

```

### 第 7 课 Embedding 向量检索与混合检索（BM25 + 向量）

#### 1. BM25 + 向量：形成机制与判断依据

- **互补原理**：向量检索擅长同义词语义匹配（“电脑卡顿”→“性能优化”），但对精确报错码 `ERR_5042`、产品型号 `RTX-4090D`、法规条文号极易漏召回；BM25 关键词检索恰好相反。
- **RRF（倒数排名融合）最小可运行代码（零外部依赖）**：

```python
def rrf_fuse(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    """将多路检索有序 doc_id 列表融合为统一排序（无需对齐 BM25 与余弦分数量纲）"""
    scores: dict[str, float] = {}
    for rank_list in rankings:
        for rank, doc_id in enumerate(rank_list, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda x: -x[1])

bm25_top = ["doc_err", "doc_ops", "doc_faq"]
vec_top = ["doc_faq", "doc_err", "doc_guide"]
print(rrf_fuse([bm25_top, vec_top]))  # doc_err 与 doc_faq 双路命中排名居首

```

#### 2. Reranker 重排器：把 Top 20 精准洗成 Top 5

- **双塔 vs 交叉编码器**：初筛向量库采用 Bi-Encoder（文档预先算向量，查询毫秒级对比，但问与答之间无细粒度交互）；**Reranker（Cross-Encoder，如 BGE-Reranker）** 将 `(query, passage)` 拼在一起过 Transformer 注意力逐字比对打分，精度高得多但耗时略增。
- **标准漏斗**：`BM25 Top-30 + Vector Top-30 → RRF 去重 Top-25 → Reranker 精排 Top-5 → LLM 生成`（通常仅增加 30–120 ms，却大幅压缩输入 Token 并减少幻觉）。
- **RAG 权限隔离 + 混合检索最小伪代码骨架**：

```python
def rag_answer(query: str, user_claims: dict) -> dict:
    # 1. 强制从服务端验签凭证提取租户与角色，绝不信任前端参数
    acl_filter = {"tenant_id": user_claims["tenant_id"], "roles_any": user_claims["roles"]}
    # 2. Pre-Filtering：在 BM25 与向量检索层直接过滤无权限切片
    bm25_ids = bm25_search(query, where=acl_filter, top_k=30)
    vec_ids = vector_search(query, where=acl_filter, top_k=30)
    # 3. RRF 融合去重并取 Top-25 交 Cross-Encoder 精排
    candidates = rrf_fuse([bm25_ids, vec_ids])[:25]
    ranked = rerank_cross_encoder(query, candidates, top_k=5)
    # 4. 低分拦截拒答，避免浪费推理开销与强行编造
    if not ranked or ranked[0]["score"] < 0.35:
        return {"answer": "当前知识库未收录该信息，请核实原文。", "citations": []}
    # 5. 低温生成并附带 [1]..[n] 来源编号
    return generate_with_citations(query, ranked, temperature=0.1)

```

### 第 8 课 强制引用出处与拒答机制

#### 1. 强制引用出处：概念来路与适用边界

- **Prompt 双重硬约束**：
  1. 将召回块按 `[1] 来源: 文件名#页码\n内容` 编号注入上下文，要求每条关键结论后附 `[编号]`，前端将 `[1]` 渲染为可点开核验原文的卡片。
  2. **明确写入拒答条款**：“仅依据给定资料回答；若资料未提及答案，直接回复『当前知识库未收录该信息，请核实原文』，禁止猜测金额、日期、版本号或政策条款。”
- **低分拦截兜底**：当 Reranker 最高得分低于验证集阈值（说明知识库确实没有相关段落）时，可直接触发拒答而无需浪费 LLM 生成费用。

强制引用要从检索阶段开始：把文档切成可追踪 chunk，保留文件 ID、标题、版本、页码/段落和权限；生成时要求输出引用 ID，代码再用规则检查引用是否存在、是否属于当前用户可见资料、片段是否支持结论。

模型可能编造引用或把检索到的不相关内容硬拼，因此引用核查是后置校验，不是让模型“自觉诚实”。

没有检索证据、证据冲突或问题超出范围时返回明确拒答并给下一步。

拒答不是一句“不知道”：

区分无权限、没有资料、资料过期、问题模糊和模型能力不足，分别提示申请权限、补充范围、查看最新版本或转人工。 接口输出可包含 `answer`、`citations`、`confidence`、`reason`、`fallback`，日志保存检索分数与校验结果；

验收用支持、无支持、冲突、恶意注入和无权限样例，指标看引用准确率、支持率和错误拒答率。 错误做法是把相似度最高片段强塞给模型、引用只显示文件名不核对内容、或为降拒答率放行无证据回答；可追溯性比语言流畅更重要。

拒答不是一句“不知道”：

区分无权限、没有资料、资料过期、问题模糊和模型能力不足，分别提示申请权限、补充范围、查看最新版本或转人工。 接口输出可包含 `answer`、`citations`、`confidence`、`reason`、`fallback`，日志保存检索分数与校验结果；

验收用支持、无支持、冲突、恶意注入和无权限样例，指标看引用准确率、支持率和错误拒答率。 错误做法是把相似度最高片段强塞给模型、引用只显示文件名不核对内容、或为降拒答率放行无证据回答；可追溯性比语言流畅更重要。

验收用支持、无支持、冲突、恶意注入和无权限样例，指标看引用准确率、支持率和错误拒答率。

错误做法是把相似度最高片段强塞给模型、引用只显示文件名不核对内容、或为降拒答率放行无证据回答；可追溯性比语言流畅更重要。

#### 2. RAG 权限隔离（多租户防越权泄密）

- **高危错误做法**：先把全公司文档（含薪资表、他部门合同）召回进 Prompt，再写“如果用户不是管理员不要说出薪资”，**一次简单的提示词注入即可套出全部上下文。**
- **正确架构（Pre-Filtering 前置硬过滤）**：

```text
用户请求 (携带服务端验签 JWT: tenant_id / dept_id / roles)
        │
        ▼
[检索层强制 WHERE 过滤] ── 仅在有权切片集合内执行 BM25 + 向量检索
        │  (无权限切片绝不进入应用内存或 Prompt)
        ▼
[Rerank] → [LLM 生成 + 引用校验]

```

### 第 9 课 没有 Eval 就没有工程与RAG 关键指标

- **配比建议（50–100 题起步）**：
  - `60%` 真实高频核心问答；
  - `20%` 边界/多跳/含精确编号与型号的难例；
  - `20%` 知识库确实未收录的 **必拒答题**（防止模型乱编）。
- **每题字段（JSONL）**：`id`、`question`、`gold_answer`、`expected_doc_ids`、`must_refuse`、`tags`。每次调整切块策略、Embedding 模型、Prompt 或底层 LLM 时，全量重跑保存对比表。
- **最小 `Recall@k` 与拒答准确率评估脚本（纯 Python 标准库）**：

```python
def eval_retrieval_and_refusal(cases: list[dict], preds: list[dict], k: int = 5):
    hit = 0
    normal_cnt = 0
    refuse_ok = 0
    refuse_cnt = 0
    for c, p in zip(cases, preds):
        if c.get("must_refuse"):
            refuse_cnt += 1
            if p.get("refused"):
                refuse_ok += 1
        else:
            normal_cnt += 1
            topk = set(p.get("retrieved_doc_ids", [])[:k])
            if topk & set(c.get("expected_doc_ids", [])):
                hit += 1
    recall = hit / normal_cnt if normal_cnt else 0.0
    ref_acc = refuse_ok / refuse_cnt if refuse_cnt else 0.0
    print(f"Recall@{k}={recall:.3f} ({hit}/{normal_cnt}) | 拒答准确率={ref_acc:.3f} ({refuse_ok}/{refuse_cnt})")

```

- **RAG 端到端故障定位清单**：
  1. 若 `Recall@5 < 0.80`：先查 PDF 表格/扫描件 OCR 是否乱码，再检查 BM25 精确词权重与 Reranker 是否开启。
  2. 若 `Recall@5 >= 0.90` 但回答依然出错：排查 `temperature` 是否过高、引用编号 Prompt 是否过松、上下文是否被无关噪音块挤占。
  3. **若拒答准确率低（模型强行编造）**：加低分阈值拦截（Reranker top-1 score 低于阈值直接走兜底回复）。

<hr class="ztjh-merge-sep" />

**衔接：RAG 关键指标：召回率、忠实度与相关性**

#### 1. 没有 Eval 就没有工程：操作顺序与验收点

按 **RAG 三角定位表** 先拆解故障层级再动手修改：

| 指标 | 考核目标 | 不达标时的根因 | 优先修复动作 |
| :--- | :--- | :--- | :--- |
| **`Context Recall@k`** | Top-k 召回块是否覆盖标准答案依据 | 切片破坏结构 / 术语漏召回 / 权限误拦 | 修解析、父子切块、加 BM25 + RRF + Reranker |
| **`Faithfulness`（忠实度）** | 回答每句话是否都能被召回原文支撑 | 大模型脑补幻觉 / 温度过高 | 降 `temperature` 至 `0–0.2`、强化引用约束、加低分拒答 |
| **`Answer Relevance`** | 是否正面回答且格式精炼 | 提问含糊 / 多轮指代丢失 | 增加 Query Rewrite（补全指代）与输出模板 |

#### 2. LLM-as-a-Judge 自动化评审与人工抽检

- **设计规范**：使用独立强模型按明确 **0/1/2 分评分细则（Rubric）** 评审，并强制要求模型“先输出核验依据 reasoning，再输出最终 score JSON”，降低盲目打分噪声。
- **LLM-as-a-Judge 忠实度评审 Prompt 模板**：

```text
你是严谨的事实核查评审员。仅根据 <evidence> 判断 <answer> 是否存在无依据编造。
评分细则：
- 2 分：answer 中每条核心事实均可在 evidence 中找到明确依据，无夸大或虚构。
- 1 分：主体事实有依据，但夹带少量未证实细节或措辞过度外推。
- 0 分：存在关键事实错误、捏造数据/条款，或与 evidence 直接矛盾。
请先输出 1-2 句 reasoning，再输出严格 JSON：{"reasoning":"...","score":0|1|2}

```

- **偏见防范**：评审模型天然存在 **位置偏见**（A/B 对比时偏好靠前项，须交换顺序评两次取平均）、**长度偏见**与**同家族偏好**；上线前必须抽检 20–30 条与人类专家标注计算一致率。

#### 3. 成本、延迟（TTFT / TPS）与提示词版本管理

- **核心性能口径**：
  - **`TTFT`（Time To First Token）**：首字延迟，决定用户体感“是否卡顿”；交互式场景必须开启 SSE 流式返回。
  - **`TPS`（Tokens Per Second）**：每秒吐字数，人类阅读舒适区通常 `≥ 20–30 tok/s`。
- **可观测与版本化**：将 System Prompt、Few-Shot、Chunk 配置与模型版本纳入 Git 管理；线上每条请求记录 Trace ID、召回切片 ID、输入/输出 Token 数、TTFT/总耗时与用户点赞/点踩反馈，禁止明文记录敏感 PII。
- **典型 RAG 线上请求耗时预算分解表（目标端到端首字 `TTFT < 1.5 s`）**：

| 阶段 | 健康耗时预算 | 慢查询常见根因 |
| :--- | :--- | :--- |
| Query Rewrite / 鉴权解析 | `20–80 ms` | 多余的串行大模型改写调用 |
| BM25 + 向量库检索 (`Pre-Filter`) | `20–100 ms` | 向量索引未建 HNSW/IVF 或 metadata 缺索引 |
| Reranker Cross-Encoder (Top-25→5) | `30–120 ms` | 跑在 CPU 上或候选过多 |
| LLM Prefill（生成首字） | `200–800 ms` | 输入拼接过长、未开 Prefix Caching |
| LLM Decode（流式 SSE） | `20–40 ms/tok` | 并发过高触发排队或显存带宽瓶颈 |

## 第三部分：量化、本地推理与上线部署

### 第 10 课 量化原理与显存（VRAM）估算器

#### 1. VRAM：核心要点与使用条件

- **量化精度字节速查表**（权重显存粗估 ≈ `参数量(B) × 每参字节 × 1.15`）：

| 精度格式 | 每参数字节 | 8B 模型仅权重显存 | 典型场景 |
| :--- | :--- | :--- | :--- |
| `FP32` | 4.0 B | ~36.8 GB | 全精度科研校验 |
| `FP16 / BF16` | 2.0 B | ~18.4 GB | 推理无损基线 / LoRA 底座 |
| `FP8 / INT8` | 1.0 B | ~9.2 GB | Hopper/Ada 卡高吞吐生产 |
| `INT4 / Q4_K_M` | ~0.55 B | ~5.1 GB | 消费级显卡/笔记本甜点位 |

- **提醒**：总显存还须叠加 **KV Cache（随并发数 × 上下文长度线性增长）** 与运行时激活缓冲。使用下方交互估算器测算：

<!-- WIDGET:llm_vram_estimator -->

#### 2. 个人/内网极速本地部署：Ollama

- 从 [Ollama 官网](https://ollama.com/) 安装后，运行示例（具体模型标签以官网最新列表为准）：

```bash
ollama pull qwen3:8b       # 拉取量化模型
ollama run qwen3:8b        # 终端交互对话，/bye 退出
ollama ps                  # 核验 GPU/CPU 卸载比例（争取 100% GPU）

```

- **OpenAI 兼容接口**：默认监听本机 `http://127.0.0.1:11434/v1`。
- **安全红线**：**禁止无鉴权将 `11434` 端口暴露至公网**（Docker 中须写 `-p 127.0.0.1:11434:11434`）；如需内网多人共享，前置反向代理鉴权与限流。

#### 3. 高并发生产推理：`vLLM` 与 PagedAttention

- **为什么生产多用户不用原生 `model.generate()`**：静态批处理要等最长请求结束，且连续 KV 显存预留导致 60%+ 碎片浪费。
- **`vLLM` 两大核心机制**：
  1. **PagedAttention**：将 KV Cache 拆分为固定大小物理块（类似 OS 虚拟内存分页），按需分配且支持共享前缀 Zero-copy。
  2. **Continuous Batching**：按每步解码动态插入/退出请求，搭配 Chunked Prefill 避免长输入卡顿在线吐字。
- **最小安全启动模板**：

```bash
python -m vllm.entrypoints.openai.api_server \
  --model Qwen/Qwen3-8B-FP8 \
  --served-model-name qwen3-8b \
  --max-model-len 16384 \
  --gpu-memory-utilization 0.90 \
  --host 127.0.0.1 --port 8000 \
  --api-key "$VLLM_API_KEY"

```

*(注：参数以当前安装的 `vLLM` 官方最新文档为准；API Key 通过环境变量传入)*

### 第 11 课 AI 应用安全红线（防提示词注入、越狱与 PII 泄露）

#### 1. 防提示词注入、越狱与 PII 泄露：操作顺序与验收点

1. **提示词注入防护（Prompt Injection）**：外部网页/PDF/邮件均属不可信数据，可能夹带越权指令。高危写操作（删库、发邮件、转账）必须经过 **确定性权限校验 + 人工确认**，禁止交给 LLM 自主直调。
2. **数据脱敏与出网边界**：手机号、身份证号、银行卡号、密钥在进入日志与第三方 API 前须正则/NER 脱敏；涉密文档严格内网部署。
3. **资源防滥用**：对外接口必配单用户 RPM / 每日 Token 配额、最大输入长度与 `max_tokens` 硬上限，防止恶意刷账单或长文本 DoS。

#### 2. 端到端闭环：RAG 知识库 + 30 题 Eval 对比报告

基于仓库参考脚手架 `projects/ai-rag-eval-starter/`（或公开技术文档）完成可量化复盘的

对比实验：

1. **方案 A（基线）**：固定 500 字硬切块 + 单路向量检索 Top-5。
2. **方案 B（优化）**：标题语义切块（含父子上下文）+ BM25/向量 RRF 混合检索 + Reranker 精排 Top-5 + 编号引用与低分拒答。
3. **输出 30 题对比表（含 6 题必拒答题）**：`Recall@5`、`Faithfulness`、拒答准确率、平均 TTFT/耗时、单题平均 Token 消耗。

> **配套实战工程**：[ai-rag-eval-starter](../../projects/ai-rag-eval-starter/README.md) 可直接运行。建议动手：把检索证据、拒答和评测从模型推理层拆开。

#### 3. PyTorch、RAG 工程化、测评与本地推理部署｜AI 应用安全红线：Lv1｜零基础最小版（跑通）

**第 1 步｜建目录与文件**

```bash
python -c "from pathlib import Path; p=Path('r11_torch/tiny_train.py'); p.parent.mkdir(parents=True, exist_ok=True); p.touch()"
python -m pip install "torch>=2.4"

```

**第 2 步｜复制完整代码**

```python
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

torch.manual_seed(7)
# 固定随机种子与确定性算法，训练损失才能在不同机器上做回归比较
torch.use_deterministic_algorithms(True)

# nn.Linear 只接受二维输入，reshape(-1, 1) 把每行整理成一个特征
x = torch.linspace(-2.0, 2.0, 64).reshape(-1, 1)
y = 3.0 * x + 1.0 + 0.05 * torch.randn_like(x)
loader = DataLoader(TensorDataset(x, y), batch_size=16, shuffle=False)

model = nn.Linear(1, 1)
loss_fn = nn.MSELoss()
optimizer = torch.optim.SGD(model.parameters(), lr=0.08)

first_loss = None
for epoch in range(80):
    for batch_x, batch_y in loader:
        prediction = model(batch_x)
        loss = loss_fn(prediction, batch_y)
        # PyTorch 默认累加梯度，每批反传前必须清零上一批的旧梯度。
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
    if first_loss is None:
        first_loss = float(loss.detach())

torch.save(model.state_dict(), "tiny_model.pt")
# 保存 state_dict 而不是整个模型对象，便于跨版本部署和审计权重
final_loss = float(loss.detach())
print({
    "epochs": 80,
    "loss_decreased": final_loss < first_loss,
    "loss_below_0.1": final_loss < 0.1,
    "checkpoint": "tiny_model.pt",
})

```

**第 3 步｜运行并核对输出**

```bash
python r11_torch/tiny_train.py

```

预期输出：

```text
{'epochs': 80, 'loss_decreased': True, 'loss_below_0.1': True, 'checkpoint': 'tiny_model.pt'}

```

**第 4 步｜故意改错看坑（真实报错）**：

把 `x` 保持成一维再送入 `nn.Linear(1, 1)`，会得到 `RuntimeError: mat1 and mat2 shapes cannot be multiplied`；修法是在入口显式 `reshape(-1, 1)` 并在批处理前校验形状。

修法是在入口显式 `reshape(-1, 1)` 并在批处理前校验形状。

#### 4. PyTorch、RAG 工程化、测评与本地推理部署｜AI 应用安全红线：Lv2｜进阶升级 + 正规大厂目录结构

大厂标准分层目录树：

```text
rag-serving/
├─ pipelines/{ingest,retrieve,rerank}
├─ prompts/{v1,v2}
├─ evals/{cases,reports}
├─ serving/{api,model_registry}
└─ configs/{dev,prod}.json

```

**关键增量代码（本地向量检索与无证据回退）**

```python
import torch
import torch.nn.functional as F

DOCS = {
    "billing": "refund invoice billing payment",
    "login": "password login account session",
    "shipping": "parcel delivery address courier",
}

def vectorize(text):
    # 词表只从文档语料构造，离线推理无需加载外部词典或网络服务。
    words = text.lower().split()
    return torch.tensor([1.0 if word in words else 0.0 for word in VOCAB])

VOCAB = sorted({word for text in DOCS.values() for word in text.split()})
query = vectorize("refund invoice status")
ranking = []
for doc_id, text in DOCS.items():
    # 余弦分数用于候选召回，必须保留证据原文，不能只输出一个标签。
    score = F.cosine_similarity(query, vectorize(text), dim=0).item()
    ranking.append((score, doc_id, text))
ranking.sort(reverse=True)
best_score, best_id, evidence = ranking[0]
# 分数低于阈值时转人工，宁可少答也不拼接无依据结论
decision = {"doc": best_id, "grounded": best_score >= 0.35,
            "evidence": evidence, "action": "answer" if best_score >= 0.35 else "human"}
print(decision)

```

预期输出：

```text
{'doc': 'billing', 'grounded': True, 'evidence': 'refund invoice billing payment', 'action': 'answer'}

```

#### 5. PyTorch、RAG 工程化、测评与本地推理部署｜AI 应用安全红线：Lv3｜准上线加固清单

- **配置与密钥**：模型路径、阈值、超时与设备由环境/配置注入；权重哈希入清单，代码和日志不含真实密钥。
- **可观测**：记录模型哈希、输入长度、检索分数、TTFT/延迟与回退原因，日志脱敏并暴露 `/healthz`。
- **稳定性**：模型加载失败或显存不足回退到上一版本；无足够证据时明确拒答，禁止拼接不存在的引用。
- **授权与安全**：只使用许可证明确的权重与文档，租户资料按前缀隔离；输出长度和并发都受限。
- **交付与回滚**：固定 30 题评测集并在 CI 检查 Recall@5、答案正确率和注入拒绝率；异常秒级切回旧模型。
- **可测验收**：Recall@5 ≥0.85、30 题正确率 ≥90%、缺证据拒答 ≥80%；简历可写“示例目标：搭建 500 篇文档 RAG，Recall@5 85%，P95 延迟 300 ms。”

#### 6. 毕业最小交付

完成一个小模型的训练、评估、保存和推理闭环，固定随机种子与数据版本。

提交损失/验证曲线、错误切片、ONNX 或 TorchScript 导出一致性及本地 API 的延迟与失败处理。
