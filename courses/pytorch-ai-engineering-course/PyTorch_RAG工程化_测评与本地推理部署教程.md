# PyTorch、RAG 工程化、测评与本地推理部署（24 课 + 2 附录）

> **官方下载与权威文档直链**（适配基线：`PyTorch 2.x · Transformers · vLLM · Ollama` · 核验 `2026-12`）：[PyTorch 官网](https://pytorch.org/) · [Hugging Face 文档](https://huggingface.co/docs) · [Ollama 官网](https://ollama.com/) · [vLLM 文档](https://docs.vllm.ai/) · [ONNX Runtime](https://onnxruntime.ai/)
> *安全与合规提示：下载开源模型权重优先认准官方可信仓库与 `safetensors` 格式（避免来历不明的 `.pkl` Pickle 文件可能夹带恶意代码！）；涉及用户隐私数据务必本地或合规私有化部署。*

> **前置知识与本课定位**：请先掌握 [《Python 零基础》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html) 与 [《数理逻辑桥接课》](../cs-math-logic-foundation/程序员与AI零基础数理逻辑桥接课.html)。本课补齐了 **`ai-agent-usage-guide`（会用工具）** 和 **真正 AI 工程师（懂原理、会训练微调、会调 RAG、会做 Eval 测评、会量化部署）** 之间的核心断层！

## 阶段一：PyTorch 核心地基（第 1–5 课）
### 第 1 课 `【进阶精通】` 从会调 API 到真正理解深度学习
调大模型 API 谁都会；AI 工程师的护城河在于：**数据清洗质量、模型选型、RAG 召回精度、自动化测评（Eval）与推理成本控制**。
### 第 2 课 `【核心必学】` 张量（`Tensor`）与 GPU / MPS 加速
`Tensor` 就是“能在 GPU 上并行算的多维数组”。三端环境：NVIDIA 显卡装 CUDA 版 PyTorch；Apple Silicon Mac 用 `mps`；没独显也可先用 `cpu` 或免费云笔记本学概念！
### 第 3 课 `【核心必学】` 自动求导 `autograd` 与梯度清零坑
记住 PyTorch 训练循环三板斧：**`optimizer.zero_grad()`（不清空梯度会累加爆炸！） → `loss.backward()` → `optimizer.step()`**。
### 第 4 课 `【核心必学】` `Dataset`、`DataLoader` 与标准训练/验证循环
永远切出 **训练集 / 验证集 / 测试集**（绝不能在测试集上调参自欺欺人！），关注 `model.train()` vs `model.eval()` 与 `with torch.no_grad():`。
### 第 5 课 `【核心必学】` 过拟合、欠拟合与正则化（早停 / Dropout / 学习率调度）
训练 Loss 狂降但验证 Loss 反升 = **过拟合（死记硬背）**！解法：更多高质量数据、权重衰减、Dropout 与 Early Stopping。

## 阶段二：Transformer 与微调直觉（第 6–10 课）
### 第 6 课 `【进阶精通】` Tokenizer（词元）与为什么中文有时更费 Token
LLM 看到的不是汉字或字母，而是切分后的数字 ID（Token）。计费、上下文长度与“数 strawberry 有几个 r”这类翻车，根源都在 Token 切分。
### 第 7 课 `【进阶精通】` 自注意力机制（Self-Attention）白话直觉
用 `Query / Key / Value` 想象“在图书馆查资料”：拿问题 `Q` 去和每段书签 `K` 算相似度（点积！），相似度高就多读一点它对应的内容 `V`。
### 第 8 课 `【核心必学】` 什么时候用 Prompt、RAG 还是微调（Fine-Tuning）？
**黄金决策树**：
- 知识经常更新、要带出处溯源 → **首选 RAG**；
- 改输出格式/语气/特定专业风格且有高质量样本 → **微调（LoRA）**；
- 通用任务 → **先调 Prompt + Few-Shot + 强模型**，最后才考虑微调！
### 第 9 课 `【进阶精通】` LoRA / QLoRA 高效微调原理
冻结大模型 99% 参数，只在关键层旁挂两个小低秩矩阵练少量参数，让消费级单卡也能微调开源 7B/8B 模型！
### 第 10 课 `【核心必学】` 安全权重格式：`safetensors` vs 高危 `pickle`
Python 旧版 `.pt/.pkl` 反序列化可执行任意代码！**只下载可信来源的 `safetensors` 或 `GGUF` 格式权重。**

## 阶段三：生产级 RAG 检索增强工程（第 11–15 课）
### 第 11 课 `【核心必学】` 文档解析与分块（Chunking）生死线
**“垃圾进，垃圾出”**：PDF 表格解析碎了、分块把一句话从中间劈成两半，换再贵的大模型也答不对！常用“按标题语义切块 + 适度重叠（Overlap）”。
### 第 12 课 `【核心必学】` Embedding 向量检索与混合检索（BM25 + 向量）
纯向量检索擅长找同义词，但遇到精确错误码、合同编号常失灵；生产标准是 **关键词 `BM25` + 向量语义混合检索（RRF 融合）**！
### 第 13 课 `【进阶精通】` Reranker 重排器：把 Top 20 精准洗成 Top 5
先用快检索粗捞 20–50 段，再用精排 Cross-Encoder（Reranker）打分取前 5 段喂给模型，幻觉大幅下降！
### 第 14 课 `【核心必学】` 强制引用出处与拒答机制
系统提示要求模型“每条结论附带 `[来源文档-段落]`，文档里没写就坦白说**不知道**”，严禁瞎编政策数字！
### 第 15 课 `【进阶精通】` RAG 权限隔离（多租户防越权泄密）
必须在**向量/关键词检索过滤层**就按用户权限过滤文档，绝不能把老板薪资表召回进模型再指望提示词让它“保密”！

## 阶段四：AI 测评（Eval）与可观测性（第 16–19 课）
### 第 16 课 `【核心必学】` 没有 Eval 就没有工程：先建 50 题黄金测试集
别靠“感觉新提示词变聪明了”！收集 50–200 条真实高频提问（含刁钻边界、诱惑幻觉与拒答题）组成回归集，每次改模型/分块/提示词都自动跑一遍打分。
### 第 17 课 `【进阶精通】` RAG 关键指标：召回率、忠实度与相关性
先查是 **“没搜到”**（检索 Recall 低）还是 **“搜到了但模型瞎说”**（Faithfulness 低）——病因不同，药方完全不同！
### 第 18 课 `【进阶精通】` LLM-as-a-Judge 自动化评审与人工抽检
用更强模型按明确 rubric 打分只能辅助提速，**上线前必须做人工抽样盲测校准**，防评审模型自身偏见（如偏爱长回答）。
### 第 19 课 `【核心必学】` 成本、延迟（TTFT / TPS）与提示词版本管理
盯紧首字延迟 `TTFT`（用户体感快慢）与生成速度 `TPS`，把 Prompt 当代码一样进 Git 做版本回归。

## 阶段五：量化、本地推理与上线部署（第 20–24 课）
### 第 20 课 `【核心必学】` 量化原理与显存（VRAM）估算器
把 16 位浮点参数压缩到 INT8 / INT4，显存砍到约 1/2–1/4，速度提升显著，轻微精度折损在多数任务中可接受：
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `llm_vram_estimator`。
### 第 21 课 `【核心必学】` 个人/内网极速本地部署：`Ollama`
装好 [Ollama](https://ollama.com/) 后一条命令拉起兼容 OpenAI 接口的本地推理服务，适合隐私文档总结与离线实验。
### 第 22 课 `【进阶精通】` 高并发生产推理：`vLLM` 与 PagedAttention
团队/公网多用户并发请求别拿 `Ollama` 或原生 `transformers.generate()` 硬扛！**`vLLM`** 通过连续批处理与 PagedAttention 把 GPU 吞吐拉高数倍。
### 第 23 课 `【核心必学】` AI 应用安全红线（防提示词注入、越狱与 PII 泄露）
用户输入进日志前脱敏；工具调用强制参数校验与最小权限；对外暴露模型接口必加限流与配额防刷爆账单！
### 第 24 课 `【通关实战】` 端到端闭环：RAG 知识库 + 30 题 Eval 对比报告
用一份公开技术文档搭建混合检索 RAG → 写 30 道带标准答案测试题 → 对比“纯向量”vs“混合检索+重排”的命中率与拒答准确率，输出真实量化报告！

<details>
<summary>自测：公司想让大模型回答最新内部制度并标出出处，应该优先上 LoRA 微调还是 RAG？</summary>
首选 RAG！微调很难保证新规实时更新且无法天然精确溯源引用原文；RAG 更新文档只需重新切块入库，并可严格附带出处与权限过滤。
</details>

## 附录
### 附录 A AI 工程高频缩写速查表
| 缩写 | 全称 / 大白话 |
| --- | --- |
| `RAG` | 检索增强生成（先查资料再作答） |
| `LoRA / QLoRA` | 低秩/量化低秩轻量微调 |
| `Eval` | 自动化质量评估回归集 |
| `TTFT / TPS` | 首字延迟 / 每秒生成 Token 数 |
| `VRAM` | 显卡显存容量 |
| `KV Cache` | 注意力键值缓存（决定长上下文耗显存多少） |

### 附录 B 6 大常见 AI 工程翻车清单
1. 知识库效果差就盲目砸钱微调（先修文档解析、分块和混合检索！）。
2. 训练循环忘写 `optimizer.zero_grad()`。
3. 下载来源不明 `.pkl` 模型权重。
4. 不建黄金测试集，每次改动靠拍脑袋“感觉还行”。
5. 在向量检索后才让提示词“保密”导致越权泄密。
6. 忽略 GPU 并发 KV Cache 显存导致线上 OOM 崩盘。

## 附录 C：PyTorch 标准训练循环 5 步模板（防梯度累加与评估模式漏写！）
```python
import torch, torch.nn as nn

model = nn.Sequential(nn.Linear(16, 32), nn.ReLU(), nn.Linear(32, 2))
opt = torch.optim.AdamW(model.parameters(), lr=1e-3)
loss_fn = nn.CrossEntropyLoss()

model.train()
for x, y in [(torch.randn(8, 16), torch.randint(0, 2, (8,)))]:
    opt.zero_grad()          # 1. 清空旧梯度（忘记清会疯狂累加炸裂！）
    logits = model(x)        # 2. 前向传播
    loss = loss_fn(logits, y)# 3. 计算损失
    loss.backward()          # 4. 反向传播
    opt.step()               # 5. 更新参数

model.eval()                 # 推理必切 eval()（关 Dropout、固定 BatchNorm！）
with torch.inference_mode(): # 比 no_grad() 更省开销！
    preds = model(torch.randn(4, 16)).argmax(dim=-1)
```

<details>
<summary>自测：为什么 PyTorch 做验证集测试或线上推理时，务必同时写 model.eval() 和 with torch.inference_mode():？</summary>
model.eval() 会关闭 Dropout 随机丢弃并固定 BatchNorm 统计量以保证输出稳定；inference_mode() 会禁止构建计算图并省掉大量梯度显存，显著提速并防 OOM。
</details>

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 新模型跑训练第 1 步先做 **“单 Batch 过拟合测试”**（10 条样本能否把 loss 砸到接近 0？）——砸不下去 100% 是你的标签、学习率、漏写 `zero_grad()` 或归一化写错！
2. 推理和验证集必同时写 **`model.eval()` + `with torch.inference_mode():`**；用 RAG 遇到回答胡编时，**先查召回出来的 Top-5 原文到底有没有答案（80% 锅在切片和检索，不在大模型！）**。
3. 固定随机种子、`torch.cuda.amp.autocast(dtype=torch.bfloat16)` 省显存防 NaN（比 `fp16` 稳太多！），记得存 Checkpoint 时顺手存优化器状态。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：训练忘写 `optimizer.zero_grad()` 梯度越攒越炸、测试忘切 `model.eval()` + `torch.no_grad()` 显存爆炸且 BN/Dropout 乱跳、RAG 切块太碎搜不到答案。救火顺序：① 先用 1 个极小 batch 尝试过拟合到 loss≈0（不降必是代码/标签 Bug）；② 打印输入输出 shape 与 NaN/Inf 位置；③ RAG 分开测召回率与生成幻觉。

### 三、随身工具箱与老手组合口诀
- Weights & Biases / TensorBoard / MLflow（实时看 loss 曲线与对比实验）
- Ragas / TruLens（量化测评 RAG 召回率与忠实度）
- torch.profiler / nvidia-smi dmon（定位 DataLoader 喂饭慢还是显存真满）

> **组合用法口诀**：训练前锁随机种子并先过 1-batch 过拟合检查 → TensorBoard/W&B 盯 loss/梯度范数/显存 → RAG 评测先查召回 Top-k 命中再调 Prompt。

### 四、「一招验真」带徒弟自检
- **通关动作**：写一段 15 行训练骨架，故意漏写 `zero_grad()` 对比有/无时的梯度数值差异，再验证切换到 `torch.no_grad()` 后推理显存明显下降。
