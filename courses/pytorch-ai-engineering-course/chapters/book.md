# PyTorch、RAG 工程化、测评与本地推理部署（24 课 + 4 附录）


> **安全与合规红线**：下载开源模型权重优先认准官方可信仓库与 `.safetensors` 格式（避免来历不明的 `.pkl` / `.pt` Pickle 文件在反序列化时执行恶意代码）；遗留 PyTorch checkpoint 加载显式传 `weights_only=True`；Ollama/vLLM 默认仅绑定 `127.0.0.1` 禁裸露公网；API Key 禁硬编码入库；涉及用户隐私数据须本地或合规私有化部署。

> **前置知识与本课定位**：请先掌握 [《Python 零基础》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html) 与 [《数理逻辑桥接课》](../cs-math-logic-foundation/程序员与AI零基础数理逻辑桥接课.html)。本课打通“只会调接口”与“真正 AI 工程师（PyTorch 训练微调 + 混合检索 RAG + Eval 回归测评 + 量化与高并发部署）”之间的工程断层。

## 阶段一：PyTorch 核心地基（第 1–5 课）

### 第 1 课 `【进阶精通】` 从会调 API 到真正理解深度学习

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

- **主流开发工具 / IDE 与可观测工具**：推荐使用 **PyCharm** 或 **VS Code（Python / Jupyter 扩展）** 编写与调试代码（勿用系统记事本）；实验过程使用 **TensorBoard / Weights & Biases / MLflow** 记录 loss 与超参；使用 **`nvtop` / `nvidia-smi dmon`** 盯显存与 GPU 利用率；使用 **`torch.profiler`** 定位 DataLoader 瓶颈。
- **最小依赖核查（安装版本以官方最新文档为准）**：`torch`、`transformers`、`safetensors`、`sentence-transformers`、`rank-bm25`、`datasets`。
- **PyTorch 常用张量形状变换速查（最常触发维度报错处）**：

| 操作 | 输入形状 | 输出形状 | 常见坑 |
| :--- | :--- | :--- | :--- |
| `x.unsqueeze(1)` | `[B, C]` | `[B, 1, C]` | 用于匹配 `[B, T, C]` 做广播相加 |
| `x.squeeze(-1)` | `[B, T, 1]` | `[B, T]` | 不传维度时可能把 `B=1` 一并挤掉导致报错 |
| `x.transpose(1, 2)` | `[B, T, C]` | `[B, C, T]` | 改变 stride 变不连续，紧接 `.view` 会报错，须先 `.contiguous()` 或改 `.reshape()` |
| `x.permute(0, 3, 1, 2)` | `[B, H, W, C]` | `[B, C, H, W]` | OpenCV/PIL 图像喂 PyTorch 卷积必做 |
| `torch.cat([a, b], dim=-1)` | `[B, T, 64]`, `[B, T, 32]` | `[B, T, 96]` | 除拼接维外其余维必须完全相等 |

- **标准工程目录骨架**：`configs/`（模型与切片 YAML）、`data/`（原始文档与 Eval 黄金 JSONL）、`src/ingest.py`（解析切片入库）、`src/retrieve.py`（BM25+向量+RRF+Rerank）、`src/eval.py`（自动化回归报告）、`src/train_lora.py`（轻量微调）、`checkpoints/`（仅存经核验的 `.safetensors`）。

### 第 2 课 `【核心必学】` 张量（`Tensor`）与 GPU / MPS 加速

- **大白话定义**：`Tensor` 是支持自动求导与 GPU 并行计算的多维数组：0 维标量 `()`、1 维向量 `(C,)`、2 维矩阵 `(B, C)`、3 维序列 `(B, T, C)`、4 维图像批次 `(B, C, H, W)`。
- **常见张量 dtype 与字节宽对照**：

| dtype | 每元素字节 | 动态范围 / 精度 | 典型用途 |
| :--- | ---: | :--- | :--- |
| `torch.float32` (`fp32`) | 4 B | 范围大、精度高 | 优化器主权重、数值敏感归一化 |
| `torch.bfloat16` (`bf16`) | 2 B | 范围同 `fp32`，不易溢出 | **RTX 30/40系、A100/H100 首选训练精度** |
| `torch.float16` (`fp16`) | 2 B | 范围小，易上溢/下溢变 `NaN` | 老卡 T4/V100（须配 `GradScaler`） |
| `torch.int64` (`long`) | 8 B | 整数索引 | `token_ids`、`CrossEntropyLoss` 目标标签 |

- **三端设备自适应写法（禁止硬编码 `.cuda()`）**：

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

### 第 3 课 `【核心必学】` 自动求导 `autograd` 与梯度清零坑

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

### 第 4 课 `【核心必学】` `Dataset`、`DataLoader` 与标准训练/验证循环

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

### 第 5 课 `【核心必学】` 过拟合、欠拟合与正则化（早停 / Dropout / 学习率调度）

| 训练现象 | 诊断 | 对症措施 |
| :--- | :--- | :--- |
| 训练 Loss 与验证 Loss 均高且停滞 | **欠拟合**（容量不足 / LR 过小 / 标签bug） | 先做 **1-batch 过拟合测试**；放大网络容量、调大 LR、查标签对齐 |
| 训练 Loss 趋 0，验证 Loss 反升 | **过拟合**（死记硬背） | 增补高质量数据、加 `weight_decay` / `Dropout`、数据增强、**Early Stopping** |
| Loss 剧烈抖动或出现 `NaN` | 学习率过高 / 脏数据 / `fp16` 溢出 | 降 LR、启用 `clip_grad_norm_`、切 `bf16`、排查输入 `inf/nan` |

- **标准调度器配方**：`Warmup`（前 5% 步数线性预热，防初始大梯度冲毁权重）+ `CosineAnnealingLR`（后期细步收敛）。

## 阶段二：Transformer 与微调直觉（第 6–10 课）

### 第 6 课 `【进阶精通】` Tokenizer（词元）与为什么中文有时更费 Token

- **工作原理**：文本经 BPE / SentencePiece 子词表切分为整数 Token ID 序列后才能输入 Embedding。
- **三大工程影响**：
  1. **成本与窗口差异**：早期英文中心词表可能把 1 个汉字拆为 2–3 个字节 Token；新世代多语/国产模型对中文压缩率通常显著更高（微调前务必实测 `tokens / 汉字数`）。
  2. **字符级任务盲区**：大模型看不到单词内逐字母拼写，遇到“统计某词含几个字母 r”容易数错（因为整个词块只对应 1–2 个整数 ID）。
  3. **计费与限长口径**：API 账单、`max_model_len` 与 `max_tokens` 一律按 Token 计数，非按字符数。

### 第 7 课 `【进阶精通】` 自注意力机制（Self-Attention）白话直觉

- **类比（图书馆检索）**：`Query (Q)` 是当前词发出的查询，`Key (K)` 是句子里每个词的索引标签，`Value (V)` 是每个词携带的实际语义。通过 `(Q @ K^T) / √d_k` 计算相关性得分，经 `softmax(dim=-1)` 归一为概率权重，再加权汇聚 `V`。
- **多头注意力（Multi-Head）**：将特征维 `d_model` 均分到 `H` 个子空间并行计算（如 `4096 / 32 = 128`），分别捕获语法结构、指代关系、长程主题等不同维度信息。

### 第 8 课 `【核心必学】` 什么时候用 Prompt、RAG 还是微调（Fine-Tuning）？

严格按成本从低到高决策，禁止跳过前两层盲目微调：

| 层次 | 方案 | 适用条件 | 成本与维护 |
| :--- | :--- | :--- | :--- |
| **第 1 层** | **Prompt + Few-Shot + 结构化输出** | 通用总结、分类、信息抽取 | 极低（分钟级验证） |
| **第 2 层** | **RAG（混合检索 + 重排）** | 私有文档、高频更新知识、**必须可溯源引用** | 低–中（改知识只需重建索引） |
| **第 3 层** | **LoRA（轻量微调大模型的插件补丁） / QLoRA 微调** | 固定特定格式/领域术语、或大模型蒸馏给小模型降延迟 | 中–高（需高质量清洗样本与 Eval） |

### 第 9 课 `【进阶精通】` LoRA / QLoRA 高效微调原理

- **原理拆解**：冻结预训练权重 `W0`（shape `[d_out, d_in]`），旁路挂两个极瘦的低秩矩阵 `B ([d_out, r])` 与 `A ([r, d_in])`（秩 `r` 常取 `8/16/32`）。前向输出 `W0·x + (alpha/r) * B·A·x`。初始化 `A` 随机、`B` 全零，确保训练起点等价原模型；上线前 `merge_and_unload()` 合并进 `W0`，推理零额外开销。
- **QLoRA 显存优势**：基座权重以 `4-bit NF4` 量化冻结，仅用 `bf16` 训练约 0.5%–2% 的旁路 LoRA 参数并配分页 8-bit 优化器，让单张 16–24GB 消费级显卡即可跑通 7B/8B 微调实验（实际显存以 `seq_len` 与 `batch_size` 实测为准）。
- **单卡微调显存组件对照表（以 7B/8B 级模型、短序列 `seq=1024` 为例，粗略数量级估算）**：

| 微调方案 | 基座权重 | 梯度 + 优化器 | 激活 (开 checkpointing) | 典型最低显卡起步 |
| :--- | ---: | ---: | ---: | :--- |
| 全参微调 (`BF16 + AdamW`) | ~15 GB | ~90–100 GB | ~5–15 GB | 多卡 80GB (FSDP/DeepSpeed) |
| LoRA (`BF16`) | ~15 GB | ~0.5–2 GB | ~3–8 GB | 单卡 24GB（紧）/ 40GB+ |
| **QLoRA (`4-bit NF4 + paged_adamw_8bit`)** | **~5 GB** | **~0.5–1.5 GB** | **~3–8 GB** | **单卡 16–24GB** |

*(注：数值为教学粗估，随 `max_length`、`batch_size`、`target_modules` 与框架版本显著波动，以 `nvidia-smi` 实测为准)*

### 第 10 课 `【核心必学】` 安全权重格式：`safetensors` vs 高危 `pickle`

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

## 阶段三：生产级 RAG 检索增强工程（第 11–15 课）

### 第 11 课 `【核心必学】` 文档解析与分块（Chunking）生死线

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

### 第 12 课 `【核心必学】` Embedding 向量检索与混合检索（BM25 + 向量）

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

### 第 13 课 `【进阶精通】` Reranker 重排器：把 Top 20 精准洗成 Top 5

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

### 第 14 课 `【核心必学】` 强制引用出处与拒答机制

- **Prompt 双重硬约束**：
  1. 将召回块按 `[1] 来源: 文件名#页码\n内容` 编号注入上下文，要求每条关键结论后附 `[编号]`，前端将 `[1]` 渲染为可点开核验原文的卡片。
  2. 明确写入拒答条款：“仅依据给定资料回答；若资料未提及答案，直接回复『当前知识库未收录该信息，请核实原文』，禁止猜测金额、日期、版本号或政策条款。”
- **低分拦截兜底**：当 Reranker 最高得分低于验证集阈值（说明知识库确实没有相关段落）时，可直接触发拒答而无需浪费 LLM 生成费用。


强制引用要从检索阶段开始：把文档切成可追踪 chunk，保留文件 ID、标题、版本、页码/段落和权限；生成时要求输出引用 ID，代码再用规则检查引用是否存在、是否属于当前用户可见资料、片段是否支持结论。模型可能编造引用或把检索到的不相关内容硬拼，因此引用核查是后置校验，不是让模型“自觉诚实”。没有检索证据、证据冲突或问题超出范围时返回明确拒答并给下一步。

拒答不是一句“不知道”：区分无权限、没有资料、资料过期、问题模糊和模型能力不足，分别提示申请权限、补充范围、查看最新版本或转人工。接口输出可包含 `answer`、`citations`、`confidence`、`reason`、`fallback`，日志保存检索分数与校验结果；验收用支持、无支持、冲突、恶意注入和无权限样例，指标看引用准确率、支持率和错误拒答率。错误做法是把相似度最高片段强塞给模型、引用只显示文件名不核对内容、或为降拒答率放行无证据回答；可追溯性比语言流畅更重要。

### 第 15 课 `【进阶精通】` RAG 权限隔离（多租户防越权泄密）

- **高危错误做法**：先把全公司文档（含薪资表、他部门合同）召回进 Prompt，再写“如果用户不是管理员不要说出薪资”——**一次简单的提示词注入即可套出全部上下文。**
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

## 阶段四：AI 测评（Eval）与可观测性（第 16–19 课）

### 第 16 课 `【核心必学】` 没有 Eval 就没有工程：先建 50 题黄金测试集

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
  3. 若拒答准确率低（模型强行编造）：加低分阈值拦截（Reranker top-1 score 低于阈值直接走兜底回复）。

### 第 17 课 `【进阶精通】` RAG 关键指标：召回率、忠实度与相关性

按 **RAG 三角定位表** 先拆解故障层级再动手修改：

| 指标 | 考核目标 | 不达标时的根因 | 优先修复动作 |
| :--- | :--- | :--- | :--- |
| **`Context Recall@k`** | Top-k 召回块是否覆盖标准答案依据 | 切片破坏结构 / 术语漏召回 / 权限误拦 | 修解析、父子切块、加 BM25 + RRF + Reranker |
| **`Faithfulness`（忠实度）** | 回答每句话是否都能被召回原文支撑 | 大模型脑补幻觉 / 温度过高 | 降 `temperature` 至 `0–0.2`、强化引用约束、加低分拒答 |
| **`Answer Relevance`** | 是否正面回答且格式精炼 | 提问含糊 / 多轮指代丢失 | 增加 Query Rewrite（补全指代）与输出模板 |

### 第 18 课 `【进阶精通】` LLM-as-a-Judge 自动化评审与人工抽检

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

### 第 19 课 `【核心必学】` 成本、延迟（TTFT / TPS）与提示词版本管理

- **核心性能口径**：
  - **`TTFT`（Time To First Token）**：首字延迟，决定用户体感“是否卡顿”；交互式场景必须开启 SSE 流式返回。
  - **`TPS`（Tokens Per Second）**：每秒吐字数，人类阅读舒适区通常 `≥ 20–30 tok/s`。
- **可观测与版本化**：将 System Prompt、Few-Shot、Chunk 配置与模型版本纳入 Git 管理；线上每条请求记录 Trace ID、召回切片 ID、输入/输出 Token 数、TTFT/总耗时与用户点赞/点踩反馈，禁止明文记录敏感 PII。
- **典型 RAG 线上请求耗时预算分解表（目标端到端首字 `TTFT < 1.5 s`）**：

| 阶段 | 健康耗时预算 | 慢查询常见根因 |
| :--- | ---: | :--- |
| Query Rewrite / 鉴权解析 | `20–80 ms` | 多余的串行大模型改写调用 |
| BM25 + 向量库检索 (`Pre-Filter`) | `20–100 ms` | 向量索引未建 HNSW/IVF 或 metadata 缺索引 |
| Reranker Cross-Encoder (Top-25→5) | `30–120 ms` | 跑在 CPU 上或候选过多 |
| LLM Prefill（生成首字） | `200–800 ms` | 输入拼接过长、未开 Prefix Caching |
| LLM Decode（流式 SSE） | `20–40 ms/tok` | 并发过高触发排队或显存带宽瓶颈 |

## 阶段五：量化、本地推理与上线部署（第 20–24 课）

### 第 20 课 `【核心必学】` 量化原理与显存（VRAM）估算器

- **量化精度字节速查表**（权重显存粗估 ≈ `参数量(B) × 每参字节 × 1.15`）：

| 精度格式 | 每参数字节 | 8B 模型仅权重显存 | 典型场景 |
| :--- | ---: | ---: | :--- |
| `FP32` | 4.0 B | ~36.8 GB | 全精度科研校验 |
| `FP16 / BF16` | 2.0 B | ~18.4 GB | 推理无损基线 / LoRA 底座 |
| `FP8 / INT8` | 1.0 B | ~9.2 GB | Hopper/Ada 卡高吞吐生产 |
| `INT4 / Q4_K_M` | ~0.55 B | ~5.1 GB | 消费级显卡/笔记本甜点位 |

- **提醒**：总显存还须叠加 **KV Cache（随并发数 × 上下文长度线性增长）** 与运行时激活缓冲。使用下方交互估算器测算：

<!-- WIDGET:llm_vram_estimator -->

### 第 21 课 `【核心必学】` 个人/内网极速本地部署：`Ollama`

- 从 [Ollama 官网](https://ollama.com/) 安装后，运行示例（具体模型标签以官网最新列表为准）：

```bash
ollama pull qwen3:8b       # 拉取量化模型
ollama run qwen3:8b        # 终端交互对话，/bye 退出
ollama ps                  # 核验 GPU/CPU 卸载比例（争取 100% GPU）
```

- **OpenAI 兼容接口**：默认监听本机 `http://127.0.0.1:11434/v1`。
- **安全红线**：**禁止无鉴权将 `11434` 端口暴露至公网**（Docker 中须写 `-p 127.0.0.1:11434:11434`）；如需内网多人共享，前置反向代理鉴权与限流。

### 第 22 课 `【进阶精通】` 高并发生产推理：`vLLM` 与 PagedAttention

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

### 第 23 课 `【核心必学】` AI 应用安全红线（防提示词注入、越狱与 PII 泄露）

1. **提示词注入防护（Prompt Injection）**：外部网页/PDF/邮件均属不可信数据，可能夹带越权指令。高危写操作（删库、发邮件、转账）必须经过 **确定性权限校验 + 人工确认**，禁止交给 LLM 自主直调。
2. **数据脱敏与出网边界**：手机号、身份证号、银行卡号、密钥在进入日志与第三方 API 前须正则/NER 脱敏；涉密文档严格内网部署。
3. **资源防滥用**：对外接口必配单用户 RPM / 每日 Token 配额、最大输入长度与 `max_tokens` 硬上限，防止恶意刷账单或长文本 DoS。

### 第 24 课 `【进阶精通】` 端到端闭环：RAG 知识库 + 30 题 Eval 对比报告

基于仓库参考脚手架 `projects/ai-rag-eval-starter/`（或公开技术文档）完成可量化复盘的对比实验：

1. **方案 A（基线）**：固定 500 字硬切块 + 单路向量检索 Top-5。
2. **方案 B（优化）**：标题语义切块（含父子上下文）+ BM25/向量 RRF 混合检索 + Reranker 精排 Top-5 + 编号引用与低分拒答。
3. **输出 30 题对比表（含 6 题必拒答题）**：`Recall@5`、`Faithfulness`、拒答准确率、平均 TTFT/耗时、单题平均 Token 消耗。

> **配套实战工程**：[ai-rag-eval-starter](../../projects/ai-rag-eval-starter/README.md) 可直接运行。建议动手：把检索证据、拒答和评测从模型推理层拆开。

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：用 PyTorch 训练一个一元线性回归，运行一次本地最小 RAG 打分，并亲眼核对模型产物与证据阈值。

**最低版本**：Python 3.12+、PyTorch 2.4+；本机若无 Torch 则保留为未实机编译项。

##### Lv1｜零基础最小版（10 分钟跑通）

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
# 固定随机种子与确定性算法，训练损失才能在不同机器上做回归比较。
torch.use_deterministic_algorithms(True)

# nn.Linear 只接受二维输入，reshape(-1, 1) 把每行整理成一个特征。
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
# 保存 state_dict 而不是整个模型对象，便于跨版本部署和审计权重。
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

**第 4 步｜故意改错看坑（真实报错）**：把 `x` 保持成一维再送入 `nn.Linear(1, 1)`，会得到 `RuntimeError: mat1 and mat2 shapes cannot be multiplied`；修法是在入口显式 `reshape(-1, 1)` 并在批处理前校验形状。

##### Lv2｜进阶升级 + 正规大厂目录结构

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
# 分数低于阈值时转人工，宁可少答也不拼接无依据结论。
decision = {"doc": best_id, "grounded": best_score >= 0.35,
            "evidence": evidence, "action": "answer" if best_score >= 0.35 else "human"}
print(decision)
```

预期输出：

```text
{'doc': 'billing', 'grounded': True, 'evidence': 'refund invoice billing payment', 'action': 'answer'}
```

##### Lv3｜准上线加固清单

- 配置与密钥：模型路径、阈值、超时与设备由环境/配置注入；权重哈希入清单，代码和日志不含真实密钥。
- 可观测：记录模型哈希、输入长度、检索分数、TTFT/延迟与回退原因，日志脱敏并暴露 `/healthz`。
- 稳定性：模型加载失败或显存不足回退到上一版本；无足够证据时明确拒答，禁止拼接不存在的引用。
- 授权与安全：只使用许可证明确的权重与文档，租户资料按前缀隔离；输出长度和并发都受限。
- 交付与回滚：固定 30 题评测集并在 CI 检查 Recall@5、答案正确率和注入拒绝率；异常秒级切回旧模型。
- 可测验收：Recall@5 ≥0.85、30 题正确率 ≥90%、缺证据拒答 ≥80%；简历可写“示例目标：搭建 500 篇文档 RAG，Recall@5 85%，P95 延迟 300 ms。”

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A AI 工程高频缩写速查表

| 缩写 | 全称 / 释义 |
| :--- | :--- |
| `RAG` | Retrieval-Augmented Generation，检索增强生成 |
| `LoRA / QLoRA` | 低秩 / 4-bit 量化低秩高效微调 |
| `RRF` | Reciprocal Rank Fusion，倒数排名融合 |
| `Eval` | 自动化质量评估回归测试集 |
| `TTFT / TPS` | 首字延迟 / 每秒生成 Token 数 |
| `VRAM` | 显卡显存容量 |
| `KV Cache` | 自回归推理键值缓存 |

#### 附录 B 常见 Bug / 事故对比与排障清单

| 典型错误 | 错误表现 | 正确做法 |
| :--- | :--- | :--- |
| RAG 效果差直接烧钱微调 | 回答依旧漏要点或幻觉 | 先修文档解析、分块与混合检索 + Reranker |
| 训练忘写 `optimizer.zero_grad()` | 梯度越积越大、Loss 抖动发散 | 每个更新步前调 `zero_grad(set_to_none=True)` |
| 评估把 `loss` 直接存 list | 显存/内存随 epoch 持续增长至 OOM | 仅存 Python 标量 `loss.item()` |
| 下载来源不明 `.pkl`/`.pt` | 存在反序列化执行木马风险 | 优先 `.safetensors` 或传 `weights_only=True` |
| 检索后仅靠 Prompt “保密” | 提示词注入即可套出跨租户资料 | 在向量库/ES 检索层强制 Pre-Filtering 鉴权 |
| 算显存只算模型权重 | 多并发或长上下文上线即 OOM | 加计梯度、优化器、激活或并发 KV Cache |

#### 附录 C：PyTorch 标准训练循环 5 步模板（防梯度累加与评估模式漏写）

```python
import torch
import torch.nn as nn

model = nn.Sequential(nn.Linear(16, 32), nn.ReLU(), nn.Linear(32, 2))
opt = torch.optim.AdamW(model.parameters(), lr=1e-3)
loss_fn = nn.CrossEntropyLoss()

model.train()
for x, y in [(torch.randn(8, 16), torch.randint(0, 2, (8,)))]:
    opt.zero_grad(set_to_none=True)  # 1. 清空旧梯度
    logits = model(x)                # 2. 前向传播
    loss = loss_fn(logits, y)        # 3. 计算损失
    loss.backward()                  # 4. 反向传播
    opt.step()                       # 5. 更新参数

model.eval()                         # 推理必切 eval()（关 Dropout、锁 BatchNorm）
with torch.inference_mode():         # 比 no_grad() 更省运行时开销
    preds = model(torch.randn(4, 16)).argmax(dim=-1)
```

### 附录 D：可运行阶梯实验与验收指南（含失败路径）

#### D1 诚实证据边界声明

- 本附录的**显存预算估算、Tensor 广播 shape 检查、zero_grad 累计模拟**均仅使用 Python 标准库，可在本机 Python 3 直接运行。
- 若本机无 PyTorch / CUDA / GPU，本实验属于手算/逻辑核对，**不等同于 `torch.cuda.memory_allocated()` 实测**。真实显存受 activation checkpointing、显存碎片、NCCL 通信缓冲与框架版本影响，请以 `nvidia-smi` / `nvtop` 及 PyTorch 官方最新文档实测为准。
- 零原始 LaTeX 公式。

#### D2 阶梯实验（4 个递进：显存预算 → 广播 shape → 模式/梯度清 → 可复现）

**实验 1：显存预算估算器——权重 + 梯度 + AdamW 状态 + 激活粗估**

```python
BYTES = {"fp32": 4, "fp16": 2, "bf16": 2, "int4": 0.5}

def estimate_gb(params_b, dtype, batch=1, seq=1024, hidden=4096, layers=32, train=True):
    w = params_b * 1e9 * BYTES[dtype] / 1024 ** 3      # 模型权重
    grad = w if train else 0                           # 梯度（简化同精度）
    opt = params_b * 1e9 * 12 / 1024 ** 3 if train else 0  # AdamW: m + v + fp32 master ≈ 12B/参数
    act = batch * seq * hidden * layers * 2 * 2 / 1024 ** 3  # 粗估激活值
    return w + grad + opt + act

print("== 1.5B 全参训练 seq1024 hidden4096 layers32 vs 24GB 显卡 ==")
for dt in ("fp32", "fp16", "bf16", "int4"):
    v = estimate_gb(1.5, dt)
    print(dt, round(v, 1), "GB ->", "OOM" if v > 24 else "OK")
print("纯推理权重 fp16:", round(1.5e9 * 2 / 1024 ** 3, 1), "GB; int4:", round(1.5e9 * 0.5 / 1024 ** 3, 1), "GB")
print("LoRA 1.5M 可训参数 optimizer≈", round(1.5e6 * 12 / 1024 ** 3, 3), "GB")
```

- **预期输出**：`fp32 28.4 GB -> OOM`；`fp16/bf16 22.9 GB -> OK`（紧平衡，放大 batch/seq 即爆）；`int4 18.7 GB -> OK`；推理 fp16 `2.8 GB`、int4 `0.7 GB`；LoRA optimizer 仅 `0.017 GB`。
- **失败路径**：仅按权重 `2.8 GB` 估算全参训练，遗漏梯度与 AdamW 状态 `~19.6 GB` 与激活开销，上线即 `CUDA OOM`。

**实验 2：Tensor 广播 / 维度不匹配模拟排查（`[B, T, C]` 常见错误）**

```python
def broadcast(a, b):
    n = max(len(a), len(b))
    a = (1,) * (n - len(a)) + a
    b = (1,) * (n - len(b)) + b
    out = []
    for x, y in zip(a, b):
        if x == y: out.append(x)
        elif x == 1: out.append(y)
        elif y == 1: out.append(x)
        else: raise ValueError(f"shape mismatch {a} vs {b}")
    return tuple(out)

for a, b in [((4, 10, 64), (64,)), ((4, 10, 64), (1, 10, 64)), ((4, 10, 64), (4, 64)), ((4, 10, 64), (4, 10, 32))]:
    try:
        print("broadcast", a, b, "->", broadcast(a, b))
    except Exception as e:
        print("broadcast", a, b, "->", type(e).__name__, e)
```

- **预期输出**：前两组正常返回 `(4, 10, 64)`；后两组抛出 `ValueError: shape mismatch`。
- **常见修复**：`[B, C]` 与 `[B, T, C]` 相加时，右对齐变成 `[1, B, C]` 对齐 `[B, T, C]` 必然报错，应显式用 `unsqueeze(1)` 变成 `[B, 1, C]`；注意力 mask `[B, T]` 须补成 `[B, 1, 1, T]` 才能匹配 `[B, H, T, T]`。

**实验 3：忘写 `zero_grad` 导致梯度累加模拟**

```python
g = 0.0
for step in range(1, 4):
    grad = (1 * 2 - 6) * 2  # -8
    g += grad               # 反例：未清零直接叠加
    print("step", step, "未清零 grad=", g)
print("正确：每步调用 optimizer.zero_grad(set_to_none=True)，各步 grad 保持 -8")
```

- **预期输出**：`-8.0 -> -16.0 -> -24.0`。注意：只有刻意做梯度累积（`loss = loss / accum_steps`）时才在 micro-step 间保留梯度，并在累计满后 `step()` + `zero_grad()`。

**实验 4：可复现性与 Checkpoint 完整保存清单**

1. 固定随机种子：`torch.manual_seed(42)`、`random.seed(42)`、`numpy.random.seed(42)`；严格复现可开 `torch.use_deterministic_algorithms(True)`（可能影响吞吐）。
2. 固定数据集切分索引文件、`git commit` 与 `pip freeze` 依赖快照。
3. 断点续训 Checkpoint 必含：`model_state_dict`、`optimizer.state_dict()`（丢失 AdamW 的一二阶动量会导致续训震荡退化）、`scheduler.state_dict()`、`epoch/step`、以及随机数状态。

#### D3 常见故障排查表

| 症状 | 根因 | 排查方法 | 正确修复 |
| :--- | :--- | :--- | :--- |
| `CUDA out of memory` | 漏算梯度/AdamW/激活或长样本突变 | 用 `estimate_gb` 核对、`nvidia-smi` | 降 `batch/seq`、开 `bf16`、梯度累积、LoRA、`gradient_checkpointing` |
| `shape mismatch` | 广播右对齐维度冲突 | 打印两端 `.shape` 逐维对比 | `unsqueeze` / `reshape` / 核对 `mask` 维数 |
| loss 抖动不收敛 | 忘清梯度 / 学习率过大 / 标签错位 | 打印 `.grad` 范数、跑单 batch 过拟合 | `zero_grad`、降 LR、核验数据管道 |
| 验证分数虚高/飘忽 | 忘调 `model.eval()` | 检查 Dropout/BN 模式 | 验证前 `model.eval()` + `torch.inference_mode()` |
| 推理显存随请求上涨 | 忘关梯度图或缓存张量未 `.item()` | 观察 `nvidia-smi` 显存趋势 | `inference_mode()`、统计值用 `.item()` |
| 重跑结果无法复现 | 未锁 seed / 续训未存优化器状态 | 检查 Checkpoint 键列表 | 固定种子 + 存完整 `optimizer/scheduler` |

#### D4 验收检查题（4 题）

<details>
<summary>1. 1.5B 全参训练 24GB 卡，FP32 / FP16 / INT4 估算值各是多少？</summary>
粗估包含权重+梯度+AdamW(12B/参数)+激活：`fp32` 约 `28.4 GB`（OOM）；`fp16/bf16` 约 `22.9 GB`（紧平衡）；`int4` 约 `18.7 GB`。只算权重会严重低估 7–8 倍。
</details>

<details>
<summary>2. `[B, T, C]` 与 `[B, C]` 直接相加为什么报错？</summary>
张量广播从右向左对齐，`[B, C]` 被视为 `[1, B, C]`，倒数第二维 `B` 与 `T` 不相等触发 `ValueError`。应改为 `b.unsqueeze(1)` 变成 `[B, 1, C]`。
</details>

<details>
<summary>3. 忘写 `zero_grad`、`eval()`、`inference_mode()` 各自后果是什么？</summary>
忘 `zero_grad` 导致梯度线性累加震荡；忘 `eval()` 导致 Dropout 随机丢弃、BN 用批均值污染验证分数；忘 `inference_mode()` 会构建多余计算图占用显存。
</details>

<details>
<summary>4. 断点续训 Checkpoint 除了 `model_state_dict` 还必须保存什么？</summary>
`optimizer.state_dict()`、`scheduler.state_dict()`、`epoch/step` 与随机状态（若用 fp16 还需 `scaler.state_dict()`）。丢掉优化器状态会导致续训初期梯度步长失衡。
</details>

#### R3 定向补强 · pytorch-ai-engineering-course

##### 反适用边界：什么时候不要用
先把张量搬上 GPU、把训练循环包成框架，不等于工程完成；数据加载、随机种子、切分配置、验证集与 checkpoint schema 才是可复现基础。`cuda()` 不是所有设备管理，CPU/多卡模型必须明确设备与 dtype；`.item()` 在循环里会同步 GPU，精度转换要在正确边界。不要看 GPU 利用率 100% 就说高效，数据瓶颈、等待和重复计算都可能隐藏其中；小数据实验改用更简单 NumPy/线性模型更快。梯度累积不等于增大 batch 的归一化效应，学习率与 BN 要重新核对，恢复训练还需保存优化器、调度器和随机状态。

##### 官方工具清单
- **PyTorch 官方 Profiler、Autograd、Distributed 与 checkpoint 文档**：定位算子、内存与通信，检查裁剪、损失缩放和设备映射；版本以官方当前稳定文档为准。
- **TensorBoard 或 PyTorch 官方日志方案**：记录 loss、指标、样本与配置，不把密钥/原始用户文本写入事件文件。
- **`torch.utils.data` 官方 DataLoader**：核对 worker seed、持久 worker 状态与锁页内存，不用巨大 batch 导致 OOM。
- **`torchinfo`/模型摘要工具与测试框架官方用法**：核对参数形状、参数量和前向/反向，工具不是正确性的替代。
- **锁文件、模型哈希与数据版本清单**：发布产物包含预处理、tokenizer、标签映射和评估脚本，便于回退。

先用小批次 overfit sanity check 验证代码能学，再逐项扩数据；每次只改一个变量，保存配置与原始日志。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

1. 新训练任务第 1 步先跑 **“1-Batch 过拟合测试”**（取 8–16 条样本验证能否将 loss 压到接近 0）；压不下则必有代码/标签/LR/归一化错误。
2. 推理与验证固定组合 **`model.eval()` + `with torch.inference_mode():`**；RAG 答错优先查 Top-5 召回原文是否包含依据，再改 Prompt。
3. 支持硬件 `bf16` 的显卡训练优先 `torch.autocast("cuda", dtype=torch.bfloat16)`，稳定性明显优于 `fp16`。

### 二、常见事故复盘与排查顺序

> 典型事故：忘写 `zero_grad()` 导致梯度爆炸；RAG 切块劈断表格导致检索零命中；权限在检索后过滤导致提示词注入泄密。排查顺序：① 单 batch 过拟合验证；② 打印 shape 与 `NaN/Inf`；③ RAG 分离评估 `Recall@k` 与 `Faithfulness`。

### 三、随身工具箱与组合口诀

- **实验追踪与性能分析**：Weights & Biases / TensorBoard / MLflow + `torch.profiler` + `nvtop` / `nvidia-smi dmon`
- **RAG 评估框架**：Ragas / TruLens + 自建 50 题黄金 JSONL
- **开发 IDE**：PyCharm / VS Code（Python / Jupyter 扩展）

> **组合口诀**：锁随机种子并过 1-batch 过拟合 → 盯 loss/梯度范数/显存 → RAG 先查召回再调 Prompt → 上线必验权限预过滤与 `.safetensors`。


### 精通级毕业验收项目与交付标准（PyTorch、RAG 工程化、测评与本地推理部署）

- **综合实战任务**：完成一次从数据切分、基线模型、训练/对齐/量化到离线评测与显存吞吐记录的实验闭环。要求用大白话准确解释本课核心概念并能独立演示。
- **安全与边界红线**：优先 `.safetensors` 权重，拒跑来源不明 `.pkl/.ckpt`。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 给出可复现随机种子、基线对比与误差分析（不只是刷单一高分） | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 数据泄漏导致指标虚高，或忽略上线推理显存/P99 延迟约束 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
