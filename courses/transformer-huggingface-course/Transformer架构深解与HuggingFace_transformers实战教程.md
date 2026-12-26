# Transformer 架构深解与 Hugging Face transformers 实战（24 课 + 2 附录）

> **官方权威文档直链**（适配基线：`PyTorch 2.x · Hugging Face transformers / datasets / peft / trl` · 核验 `2026-12`）：[Hugging Face Transformers 文档](https://huggingface.co/docs/transformers/index) · [PEFT (LoRA) 文档](https://huggingface.co/docs/peft/index) · [Datasets 文档](https://huggingface.co/docs/datasets/index) · [TRL 后训练文档](https://huggingface.co/docs/trl/index) · [PyTorch 官网](https://pytorch.org/)
> *安全提示：加载社区模型务必优先 `safetensors` 权重，**严禁随手设置 `trust_remote_code=True` 运行未审查的陌生仓库 Python 代码！***

> **前置纠偏与定位**：很多人口头说“transform 框架”，准确拼写是 **`Transformer`（现代大模型底层神经网络架构）** 与 **`transformers`（Hugging Face 开源模型库）**！请先具备 [《Python 基础》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html)、[《数理逻辑桥接课》](../cs-math-logic-foundation/程序员与AI零基础数理逻辑桥接课.html) 与 [《PyTorch 与 AI 工程化》](../pytorch-ai-engineering-course/PyTorch_RAG工程化_测评与本地推理部署教程.html)。

## 阶段一：Transformer 架构逐层拆解（第 1–9 课）

### 第 1 课 `【核心必学】` 为什么 Transformer 取代了老式 RNN？
- **大白话类比**：老式 RNN 读长文章像“传话游戏”，第 1 个词算完才能把隐状态传给第 2 个词，排成一字长蛇阵，读到第 500 个词时开头早就传歪忘了；Transformer 则像把整篇文章摊在会议桌上，所有词同时举手互相核对关联，一步到位。
- **核心原理**：RNN 的时间步串行依赖（`h_t = f(h_{t-1}, x_t)`）卡死了 GPU 数千个并行核心，且反向传播极易梯度消失。Transformer 用自注意力矩阵乘法一次性计算全序列任意两词的关联权重，最大路径长度从 $O(n)$ 降到 $O(1)$，训练吞吐与长程建模能力实现跃迁。
- **老师傅避坑**：别以为注意力没有代价！标准自注意力的计算与显存复杂度是序列长度的平方 $O(n^2)$，上下文拉长 4 倍计算量会暴涨 16 倍，这也是后面必须学 FlashAttention 与 KV Cache 的原因。

### 第 2 课 `【核心必学】` 三大变体：Encoder-Only / Decoder-Only / Encoder-Decoder
- **大白话类比**：Encoder-Only（BERT）像“做阅读理解划重点的考官”，通篇前后都能看；Decoder-Only（GPT/Llama/Qwen/DeepSeek）像“写作文的作家”，只能顺着上文逐字续写；Encoder-Decoder（T5）像“同声传译”，先把原文吃透再翻译成目标语。
- **核心选型**：
  - **Encoder-Only**：双向自注意力，专精文本分类、实体抽取、向量 Embedding 与 RAG 重排（Reranker）。
  - **Decoder-Only**：加因果掩码只看前文，预训练目标高度统一且极易扩展规模（Scaling Law），已成为当前生成式大模型的绝对主流。
  - **Encoder-Decoder**：机器翻译、摘要改写等强输入输出映射任务的经典结构。
- **老师傅避坑**：做 RAG 向量检索时，别直接拿普通对话 Decoder 模型最后一个词的向量硬算相似度，优先选用专门训练的双向 Embedding / Reranker 模型，检索召回率会高出一大截。

### 第 3 课 `【核心必学】` Tokenization（BPE / SentencePiece）与词嵌入 `Embedding`
- **大白话类比**：模型不认汉字也不认字母，只认数字。Tokenizer 就像“智能切词字典”，把高频词块编成固定整数 ID；`Embedding` 则是“语义坐标系”，查表把整数 ID 变成一串高维浮点向量，让意思相近的词在空间里靠得更近。
- **核心原理与代码**：现代大模型常用字节级 BPE 或 SentencePiece 子词切分，既防生僻字 OOV，又控制词表体积。查表本质是 `nn.Embedding(vocab_size, d_model)`，输入 `[B, T]` 输出 `[B, T, d_model]`：
```python
ids = tokenizer.encode("Transformer很强大", add_special_tokens=False)
# 文本 -> 整数 ID 列表 -> Embedding 矩阵按行索引 -> [seq_len, d_model]
```
- **老师傅避坑**：不同模型的中文压缩率天差地别！老外为主的词表可能 1 个汉字拆成 2–3 个 Token，既费上下文又烧钱；微调中文业务前务必实测词表对中文语料的 Token/字比例。

### 第 4 课 `【核心必学】` Scaled Dot-Product Self-Attention（亲手拖动体验！）
- **大白话类比**：自注意力就像在图书馆查资料——**Query（Q）** 是你手里的检索问题，**Key（K）** 是每本书脊上的标签，**Value（V）** 是书里的正文。把 Q 和每本书的 K 做点积算匹配度，经 Softmax 归一化成权重，再按权重加权抄录 V 的内容。
- **核心原理**：公式为 `Attention(Q, K, V) = softmax((Q · K^T) / √d_k) · V`。当向量维度 `d_k` 较大（如 128）时，点积方差会放大 `d_k` 倍，直接喂给 Softmax 会把最大值推向 1、其余推向 0，导致梯度趋近于 0 而学不动；除以 `√d_k` 正是为了把方差拉回 1，保住梯度健康流动。
- **动手提示**：在下方互动实验里调整 Q/K 相似度与缩放系数，直观观察注意力权重分布变化。
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `attention_matrix_lab`。
- **老师傅避坑**：手写实现时务必核对 `softmax(dim=-1)` 作用在 Key 维度上，确保每一行权重之和等于 1；维度写错成 `dim=-2` 会让模型静默学废且很难排查。

### 第 5 课 `【核心必学】` 因果掩码（Causal Mask）与多头注意力（Multi-Head）
- **大白话类比**：训练生成模型时整句话是一次性喂进去的，为了防止第 3 个词偷看第 4 个词“抄答案”，必须拉上一块三角形遮羞布（因果掩码）；而**多头注意力**就像雇了 32 个各有所长的审稿助手，有人盯主谓宾、有人盯代词指代、有人盯标点语气，最后汇总意见。
- **核心原理**：因果掩码将注意力分数矩阵的上三角（未来位置）在 Softmax 之前填入 $-\infty$，经 $e^{-\infty}=0$ 后未来词权重严格清零。多头则是把 `d_model` 拆成 `num_heads` 份（每份维度 `d_head = d_model / num_heads`），并行算完再拼接经输出投影矩阵 $W_O$ 融合。
- **老师傅避坑**：千万别在 Softmax **之后**才把上三角乘 0！那样剩余权重之和不再是 1，且概率分布已经泄漏了未来词的归一化分母，必须在 Softmax **之前**用 `-inf`（或 `torch.finfo(dtype).min`）掩码。

### 第 6 课 `【核心必学】` 位置编码进化：正弦位置编码 → RoPE 旋转位置编码
- **大白话类比**：纯自注意力像把词扔进袋子里两两握手，根本分不清“狗咬人”和“人咬狗”。早期正弦位置编码是给每个词贴上固定门牌号（绝对位置）；现代主流的 **RoPE（Rotary Position Embedding）** 则是让每个词的 Q/K 向量按所在位置旋转对应角度，两词点积时夹角只取决于它们的**相对距离**。
- **核心原理**：RoPE 将 Q/K 相邻两维视作复数，在位置 $m$ 乘上旋转矩阵 $R_m$，于是 $(R_m q)^T (R_n k) = q^T R_{n-m} k$，天然注入相对位置信息，且随距离增大具备远程衰减特性，搭配 YaRN / NTK 缩放即可平滑外推至 128K 甚至更长上下文。
- **老师傅避坑**：RoPE 只作用在 **Q 和 K** 上，**绝不对 V 旋转**！另外在切换模型长上下文配置时，记得核对 `rope_theta` 与 `rope_scaling` 参数，否则超长文本直接胡言乱语。

### 第 7 课 `【核心必学】` 残差连接、`RMSNorm` 与 `FFN / SwiGLU`
- **大白话类比**：如果把 80 层大模型比作 80 层大楼，**残差连接 `x + f(x)`** 就是贯穿全程的直达电梯，让梯度不用逐层爬楼梯而消失；**Pre-Norm + RMSNorm** 像每层入口的稳压器；**FFN（SwiGLU）** 则是加工车间——注意力层负责词与词“互通有无”，FFN 负责把收到的信息深度提炼并存储世界知识。
- **核心原理**：现代 Decoder Block 普遍采用 **Pre-Norm**（先归一化再进子层，比原论文 Post-Norm 训练稳定得多），并用 **`RMSNorm`** 省去均值计算、提速且等价稳健；激活模块改用门控 **`SwiGLU(x) = (SiLU(xW_g) \odot xW_u) W_d`**，在同等参数量下表达力显著优于传统 ReLU 两层 MLP。
- **老师傅避坑**：SwiGLU 有 3 个线性矩阵（gate/up/down），为了总参数量不暴涨，其隐藏维度 `intermediate_size` 通常设为普通 FFN `4d` 的约 `2/3`（常见 `8/3 d` 并对齐到 128 或 256 倍数以吃满 GPU Tensor Core）。

### 第 8 课 `【进阶精通】` 现代提速黑科技：`KV Cache`、`GQA` 与 `FlashAttention`
- **大白话类比**：生成第 101 个字时，前 100 个字的 K 和 V 其实早就算过了，**KV Cache** 就是把它们抄在草稿纸上复用；草稿纸太厚爆显存怎么办？**GQA** 让 8 个 Q 头共用 1 组 K/V 纸张；**FlashAttention** 则是把计算拆成小块塞进 GPU 高速缓存（SRAM）里就地算完，免去反复搬运大矩阵到慢速显存（HBM）。
- **核心原理**：推理时开启 `use_cache=True` 将每步解码从 $O(n^2)$ 降到 $O(n)$；GQA（Grouped-Query Attention）在 MHA 精度与 MQA 省显存之间取得最佳平衡；FlashAttention 利用在线 Softmax 分块计算，**数学上完全精确无损**，却把注意力显存从 $O(n^2)$ 降到 $O(n)$。
- **老师傅避坑**：训练阶段千万别开 `use_cache=True`（与 `gradient_checkpointing` 冲突且浪费显存）；只有自回归推理生成阶段才开启 KV Cache。

### 第 9 课 `【进阶精通】` 混合专家架构 `MoE`（为什么总参数巨大却很省算力？）
- **大白话类比**：稠密模型（Dense）像一个全科医生，不管感冒还是骨折都要调动全身脑细胞；**MoE（Mixture of Experts）** 像一家大型综合医院，门口有个分诊台（Router），每个 Token 进来只挂号看最对口的 2–8 个专科专家（FFN），其余专家按兵不动。
- **核心原理**：Router 通过线性层 + Top-K Softmax 为每个 Token 挑选活跃专家并加权求和。这样总知识容量可以做到几百 B，而单 Token 推理计算量（FLOPs）只相当于几十 B 甚至几 B 小模型，训练和推理速度都大幅加快。
- **老师傅避坑**：新人最常踩的认知大坑——“MoE 激活参数只有 3B，我 8GB 显卡应该能跑吧？”**错！** 分诊台随时可能路由到任意专家，所以**全部专家权重（如总参 32B）依然必须完整装进显存**，只是算得快，省的是算力不是总权重显存！

<details>
<summary>自测：为什么大模型推理越来越长时，KV Cache 会吃爆显卡显存？</summary>
每生成 1 个新 Token 都要缓存每一层所有历史 Token 的 Key 和 Value 向量，显存占用随“层数 × KV 头数 × 上下文长度 × 并发 Batch × 精度字节数”线性飙升，因此现代模型普遍引入 GQA / MLA 与 PagedAttention 优化。
</details>

## 阶段二：用 PyTorch 理解最小 Decoder Block（第 10–13 课）

### 第 10 课 `【核心必学】` 12 行核心自注意力代码直觉
- **大白话类比**：把前面学的所有数学概念翻译成 PyTorch 张量体操，核心就四步：算匹配分 → 除以缩放因子 → 盖上未来掩码 → Softmax 加权取 Value。看懂这 10 行，你就不再把大模型当黑盒。
- **核心代码**：
```python
import torch, torch.nn.functional as F

def causal_attention(q, k, v):
    # q, k, v 形状均为 [batch, heads, seq_len, d_head]
    d = q.size(-1)
    scores = (q @ k.transpose(-2, -1)) / (d ** 0.5)
    mask = torch.triu(torch.ones_like(scores, dtype=torch.bool), diagonal=1)
    scores = scores.masked_fill(mask, float("-inf"))
    return F.softmax(scores, dim=-1) @ v
```
- **老师傅避坑**：在 `fp16` 半精度下做 Softmax 容易溢出产生 `NaN`，工程中建议用 PyTorch 2.x 内置的 `F.scaled_dot_product_attention(q, k, v, is_causal=True)`，会自动在底层调用 FlashAttention 并以 `fp32` 稳定累加。

### 第 11 课 `【核心必学】` 采样解码策略：`temperature`、`top_k`、`top_p`
- **大白话类比**：模型算完最后一层的输出，其实是一张覆盖词表里几万个词的概率抽奖转盘。`temperature` 决定转盘是“稳健按第一名选”还是“放飞创意”；`top_k` 只留前 K 名候选；`top_p`（核采样）只留累计概率刚好达到 p（如 0.9）的头部候选，自动剔除胡说八道的长尾词。
- **核心原理与配置**：
  - 写代码、做数学、抽 JSON 结构化字段：**低温 `temperature=0` 或 `0.1–0.2`**，关闭随机发散（贪心或极窄采样）。
  - 文案润色、头脑风暴、故事创作：适当调高 `temperature=0.7–0.9`、`top_p=0.9`，配合 `repetition_penalty` 防复读机。
- **老师傅避坑**：`temperature=0` 在 `transformers.generate()` 里会报错或退化，代码里应设 `do_sample=False` 实现确定性贪心解码；且不要同时把 `temperature` 拉到 1.5 以上又放开 `top_p=1.0`，模型必吐乱码。

### 第 12 课 `【核心必学】` `Next Token Prediction` 与交叉熵损失
- **大白话类比**：大模型预训练的底层任务朴素到令人发指——就是永无止境的“成语接龙/完形填空”。给你上文“床前明月”，模型猜下一个词的概率分布，若给“光”的概率只有 0.1，老师就用交叉熵狠狠扣分，反向传播微调参数让下次猜“光”的概率更高。
- **核心原理**：训练时输入 `input_ids[:, :-1]`，目标标签右移一位 `labels[:, 1:]`，计算 `F.cross_entropy(logits.view(-1, V), targets.view(-1), ignore_index=-100)`。评估指标常用困惑度 `PPL = e^loss`，PPL 越低说明模型对下文越胸有成竹。
- **老师傅避坑**：用 Hugging Face `AutoModelForCausalLM(input_ids=..., labels=...)` 时，**库内部已经自动帮你做了右移一位（shift）对齐**！千万不要自己手动错位后再传给 `labels`，否则模型学成“原地复读当前词”。

### 第 13 课 `【核心必学】` 上下文窗与“大海捞针”衰减现象
- **大白话类比**：模型号称支持 `128K` 上下文，就像给你一张能放 200 页资料的大书桌——能放得下，不代表你把关键条款藏在第 103 页角落里时人眼一定能一眼盯到。研究表明模型对开头和结尾最敏感，中间段落最容易“走神”（Lost in the Middle）。
- **核心工程对策**：
  - 把最硬的系统约束与输出格式要求放在 **System Prompt 开头与用户指令末尾**（首尾强调）。
  - 喂进长文档时别一股脑全塞，先用精准 RAG / Rerank 提炼 Top-5 证据块并标明编号来源。
  - 长上下文同时会线性拖慢首字延迟（TTFT）并吃光 KV Cache，要算好延迟与费用账。
- **老师傅避坑**：别迷信宣传单上的“百万上下文无损”，上线长文档问答前，一定要用自己业务的“中间段埋针题”实测召回准确率再决定窗口上限。

## 阶段三：Hugging Face `transformers` 全家桶实战（第 14–21 课）

### 第 14 课 `【核心必学】` 生态全景：`Hub`、`transformers`、`datasets`、`accelerate`、`peft`、`trl`
- **大白话类比**：Hugging Face 全家桶就像一条现代化 AI 造车流水线：`Hub` 是全球零件仓库（模型界的 GitHub），`datasets` 是传送带运数据，`transformers` 是核心引擎架子，`accelerate` 是多卡并行变速箱，`peft` 是轻量改装套件，`trl` 则是让车学会遵守交规的驾校教练（后训练对齐）。
- **核心安装与分工**：
```bash
pip install -U transformers datasets accelerate peft trl safetensors
```
  - 日常推理：`transformers` + `safetensors`；
  - 行业微调：`datasets` + `peft`（LoRA） + `trl`（`SFTTrainer` / `DPOTrainer` / `GRPOTrainer`）；
  - 多卡扩展：`accelerate launch` 统一无缝切单卡/DDP/FSDP/DeepSpeed。
- **老师傅避坑**：不同版本的 `transformers`、`peft`、`trl` 之间 API 迭代非常快，进项目第一件事就是用 `pip freeze` 或 `uv.lock` 锁死版本，严禁在生产环境盲目 `pip install -U`。

### 第 15 课 `【核心必学】` `AutoTokenizer` 与 `AutoModelForCausalLM` 黄金用法
- **大白话类比**：`Auto*` 类就像万能转接头——不管底层是 Qwen、Llama 还是 Mistral，你只管把模型目录或官方仓库 ID 递给 `AutoModelForCausalLM`，它会自动读 `config.json` 组装对应的网络结构并载入权重。
- **核心代码**：
```python
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

model_id = "Qwen/Qwen2.5-0.5B-Instruct"  # 示例：按需替换为官方可信模型 ID
tok = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(
    model_id, torch_dtype="auto", device_map="auto"
)
prompt = tok.apply_chat_template(
    [{"role": "user", "content": "用一句话解释梯度下降"}],
    tokenize=False, add_generation_prompt=True,
)
inputs = tok(prompt, return_tensors="pt").to(model.device)
out = model.generate(**inputs, max_new_tokens=128, do_sample=False)
print(tok.decode(out[0][inputs["input_ids"].shape[-1]:], skip_special_tokens=True))
```
- **老师傅避坑**：解码输出时记得切片 `out[0][inputs["input_ids"].shape[-1]:]`，否则会把你的输入 Prompt 原封不动连同回复一起打印出来；另外生产环境优先固定 `revision="<commit_hash>"` 防上游静默更新。

### 第 16 课 `【核心必学】` `Chat Template` 对话模板千万别搞错！
- **大白话类比**：不同厂家的大模型在训练时学了各自的“对讲机暗号”——有的用 `<|im_start|>user`，有的用 `[INST]`。如果你手拼 `"用户: 你好\n助手:"` 喂进去，模型听不懂暗号，要么答非所问，要么说完答案不知道该发结束符，一直自问自答吐到爆。
- **核心原理与用法**：所有规范的 Instruct 模型都在 `tokenizer_config.json` 里自带 Jinja2 模板。一律调用 `tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)`，生成标准带角色边界与 `assistant` 起始引导的字符串。
- **老师傅避坑**：做 SFT 微调造数据时设 `add_generation_prompt=False`（因为数据里已包含助手回答与结尾 EOS）；做推理提问时才设 `add_generation_prompt=True`。微调和推理模板只要差一个换行符，效果就可能断崖下跌！

### 第 17 课 `【核心必学】` `pipeline()` 极速原型验证
- **大白话类比**：`pipeline()` 就像微波炉速食餐——把“分词 → 送进 GPU 推理 → 后处理还原成人类可读标签”三步全打包成一行，特别适合立项第一天 5 分钟验证技术可行性。
- **核心代码**：
```python
from transformers import pipeline

clf = pipeline("sentiment-analysis", model="MODEL_ID", device_map="auto")
print(clf(["物流神速，包装很扎实！", "发错货了，客服半天不回。"]))
```
  - 常见任务名：`text-generation`、`text-classification`、`token-classification`（NER）、`feature-extraction`（向量）、`automatic-speech-recognition`。
- **老师傅避坑**：`pipeline()` 适合做快速 POC 和离线脚本，**不要直接把默认单条 `pipeline` 塞进高并发生产 API**！批量离线跑数据时要显式传 `batch_size=16`，高并发大模型生成服务则应交给 vLLM / SGLang。

### 第 18 课 `【进阶精通】` `datasets` 与 `DataCollator` 批处理对齐
- **大白话类比**：一个 Batch 里有长句子也有短句子，GPU 矩阵要求每条数据长度齐刷刷一致，所以短句子要补齐占位符（`padding`）；同时贴一张“蒙版”（`attention_mask`）告诉注意力机制“补出来的 0 别理它”，再把提问段的标签涂成 `-100`，让模型只为助手回答打分。
- **核心原理**：`datasets` 底层基于 Apache Arrow 内存映射，百 GB 语料也能流式（`streaming=True`）不爆内存读取；`DataCollatorForSeq2Seq` 或 TRL `SFTTrainer` 会自动动态按当前 Batch 最长样本补齐（Dynamic Padding），比全局补到 4096 省一半以上算力。
- **老师傅避坑**：Decoder-Only 模型做**批量推理**时务必设置 `tokenizer.padding_side = "left"`！如果用默认的右补齐，新生成的词会接在 `<pad>` 后面，输出直接变成一团乱码。

### 第 19 课 `【进阶精通】` `Trainer` + `bf16` + 梯度累积
- **大白话类比**：单张显卡显存只够塞 2 条样本，但算法需要 32 条样本算一次平均梯度才稳定怎么办？**梯度累积**就是“分 16 趟搬砖，把每趟算出的梯度先存起来相加，满 32 条后再统一更新一次权重”，用时间换显存，数学上和真 `batch_size=32` 基本等价。
- **核心配置**：
```python
from transformers import TrainingArguments

args = TrainingArguments(
    output_dir="./out",
    per_device_train_batch_size=2,
    gradient_accumulation_steps=16,  # 等效总 batch = 2 * 16 = 32
    learning_rate=2e-4,
    lr_scheduler_type="cosine",
    warmup_ratio=0.05,
    bf16=True,                       # Ampere(30系/A100)及以上卡首选 bf16
    gradient_checkpointing=True,
    logging_steps=10,
)
```
- **老师傅避坑**：老款 GPU（如 T4 / V100）不支持硬件 `bf16`，需改用 `fp16=True`；而 3090/4090/A100/H100 强烈首选 `bf16`，动态范围与 `fp32` 一样大，几乎彻底告别 `fp16` 常见的梯度溢出 `NaN` 翻车。

### 第 20 课 `【进阶精通】` `PEFT` LoRA 微调与合并权重导出
- **大白话类比**：全参数微调 7B 大模型像把整本大百科全书重新排版印刷，显存和磁盘都要爆；**LoRA（低秩适配）** 则是冻住原书一字不动，只贴上几张轻巧的“活页便利贴”（两个极瘦的低秩矩阵 $A \cdot B$），训练只更新 0.5%–2% 的参数，训完还能一键把便利贴合并印回原书，推理零额外延迟！
- **核心代码**：
```python
from peft import LoraConfig, get_peft_model

lora_cfg = LoraConfig(
    r=16, lora_alpha=32, lora_dropout=0.05,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    task_type="CAUSAL_LM",
)
model = get_peft_model(model, lora_cfg)
model.print_trainable_parameters()
# 导出上线时：merged = model.merge_and_unload(); merged.save_pretrained("./merged")
```
- **老师傅避坑**：新手常只挂 `["q_proj", "v_proj"]`，如今行业最佳实践是把 **Attention + MLP 所有线性层**都挂上 LoRA（如上 7 个模块），效果直逼全参微调；此外 LoRA 的学习率通常要比全参微调大 5–10 倍（如 `1e-4 ~ 2e-4`）。

### 第 21 课 `【核心必学】` 安全红线：`trust_remote_code` 与许可证审查
- **大白话类比**：`trust_remote_code=True` 等同于从网上随便下载一个陌生人的 `run_me.py` 并在你拥有公司内网权限的服务器上直接双点运行；而 `.bin / .pt`（Pickle 格式）权重文件同样可能在反序列化瞬间悄悄执行恶意命令！
- **核心安全规范**：
  1. 权重文件一律优先 `.safetensors`（纯张量二进制，零代码执行风险），拒收来路不明的 `.ckpt / .bin`。
  2. 尽量使用 `transformers` 原生已合入的架构，非开 `trust_remote_code=True` 不可时，必须先固定 `revision` 哈希并逐行人工审计仓库里的 `.py` 文件。
  3. 商用上线前务必读清模型卡 `License`（Apache-2.0 / MIT 最友好，部分模型对月活/营收或衍生分发有限制）。
- **老师傅避坑**：别忘了检查你微调所用的**数据集许可证**与隐私合规！拿禁止商用的闭源模型输出合成数据去微调自家商用模型，可能直接触发法律与协议违约风险。

## 阶段四：排错、面试与毕业路线（第 22–24 课）

### 第 22 课 `【核心必学】` 显存 OOM 救急 5 板斧
- **大白话类比**：训练报 `CUDA out of memory` 别慌，显存主要被四座大山吃掉：模型权重、梯度、优化器状态（AdamW 占大头）和前向激活值。按“先砍激活、再砍精度、最后砍优化器”的顺序五斧下去，24GB 显卡也能稳跑微调。
- **标准救火顺序**：
  1. **精度减半**：开启 `bf16=True`（权重与激活立即省一半）。
  2. **算力换显存**：开启 `gradient_checkpointing=True`（丢弃中间激活，反向时重算，激活显存暴降 60%+）。
  3. **拆小单步 Batch**：把 `per_device_train_batch_size` 降到 `1` 或 `2`，调大 `gradient_accumulation_steps`。
  4. **上 QLoRA + 8-bit 优化器**：基座 `4-bit NF4` 量化加载 + `paged_adamw_8bit`。
  5. **裁剪序列长度**：按数据 95 分位设置 `max_length`（别把 500 字的数据盲目设成 8192）。
- **老师傅避坑**：如果训练跑了 20 步才突然 OOM，多半是某一条超长异常脏样本进了 Batch，或在评估循环里忘了加 `with torch.no_grad():` 导致计算图无限堆积。

### 第 23 课 `【求职考证】` Transformer 面试高频 6 连问
- **大白话类比**：大厂 AI 面试官问底层架构，不是要你背论文年份，而是看你能不能把“数学原因 → 工程痛点 → 落地取舍”串成一条活逻辑。
- **必背 6 题答题骨架**：
  1. **为什么除 $\sqrt{d_k}$**：控制点积方差为 1，防 Softmax 饱和梯度消失。
  2. **Causal Mask 加在哪**：Softmax 之前加 $-\infty$，严格阻断未来信息泄漏。
  3. **RoPE 好在哪**：乘性旋转将相对位置编码进 Q/K 点积，兼具远程衰减与长文本外推能力。
  4. **KV Cache 与 GQA 关系**：KV Cache 省去重复计算但随长度/并发暴涨，GQA 让多 Q 共享少组 K/V 直接压缩缓存体积。
  5. **Pre-Norm vs Post-Norm**：Pre-Norm 保留干净残差主干，深层网络无需苛刻 Warmup 也能稳健收敛。
  6. **LoRA 原理**：冻结基座 $W_0$，旁路学习低秩增量 $\Delta W = B A$（初始化 $B=0$ 保证起步等价原模型），上线可合并无推理开销。
- **老师傅避坑**：面试切忌只背干瘪名词！每个答案最后补一句真实工程体验（比如“我微调时曾因为没设左 padding 导致 batch 推理乱码”），通过率瞬间翻倍。

### 第 24 课 `【通关实战】` 用 50 行代码验证你的第一个 Mini-Transformer 前向流
- **大白话类比**：纸上得来终觉浅，把第 10 课的 `causal_attention` 和 `RMSNorm`、残差、前馈网络焊成一个真实可跑的 `MiniBlock`，亲眼盯着张量形状从 `[2, 16, 64]` 进来再完好无损地出去，才算真正入门。
- **核心验收骨架**：
```python
import torch, torch.nn as nn, torch.nn.functional as F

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

blk = MiniDecoderBlock()
y = blk(torch.randn(2, 16, 64))
print("Output shape:", y.shape)  # 期望 torch.Size([2, 16, 64])
```
- **老师傅避坑**：`transpose(1, 2)` 之后直接 `.view(...)` 会因内存不连续报错，养成先调 `.contiguous()` 或改用 `.reshape(...)` 的好习惯；通关后请顺手用 `loss = y.sum(); loss.backward()` 验证梯度无 `NaN`。

<details>
<summary>自测：为什么用 SFT 微调对话模型时，用户提问部分的 label 要设为 -100？</summary>
PyTorch 交叉熵损失默认忽略 ignore_index=-100，让模型只专注于学习如何写出高质量的“助手回答”，而不浪费容量去死背用户的提问模板。
</details>

## 附录
### 附录 A Transformer 核心模块速查表
| 组件 | 作用 |
| --- | --- |
| `Tokenizer` | 文本与整数 Token ID 互转 |
| `RoPE` | 旋转相对位置编码 |
| `GQA / FlashAttention` | 降 KV Cache 显存 / 加速注意力读写 |
| `RMSNorm / SwiGLU` | 稳定深层训练 / 高效前馈激活 |
| `KV Cache` | 推理阶段缓存历史 K/V 防重算 |
| `MoE` | 稀疏激活部分专家以省算力 |

### 附录 B 5 大高频踩坑清单
1. 手拼对话 prompt 忘了调 `apply_chat_template` 导致模型答非所问或停不下来。
2. 盲目加 `trust_remote_code=True` 运行未审查代码。
3. 微调时不设 `attention_mask` 或未把提问段 label 置 `-100`。
4. 推理长文本忽略 `KV Cache` 显存溢出。
5. 以为 MoE “激活参数少”就只需要一点点显存（**全部专家权重仍需加载！**）。

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 用 Hugging Face 加载大模型先核对 **`tokenizer.pad_token` 与 `chat_template`**——错用旧模板会导致微调效果崩盘且推理无限吐字停不下来！
2. 微调先跑通 **`LoRA / QLoRA`**（看清显存与验证集曲线）再考虑全参微调；记得设置 `gradient_checkpointing_enable()` + `bf16=True` 救显存！
3. 下载大权重前核对开源仓库许可证（Apache 2.0 / MIT vs 限制商用协议），优先只加载 **`safetensors`** 格式。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：Tokenizer 左右 padding 方向与模型训练时反了导致批量推理全乱码、`attention_mask` 漏传让模型把 pad 当正文算、误信陌生仓库 `trust_remote_code=True` 跑出木马。救火顺序：① 核验 `tokenizer.padding_side` 与 `eos_token`；② 对比单条推理与 batch 推理结果是否一致；③ 除非源码审阅否则禁开 `trust_remote_code`。

### 三、随身工具箱与老手组合口诀
- Hugging Face Hub CLI + Transformers（`huggingface-cli` 断点下载校验）
- PEFT + TRL / LLaMA-Factory（低代码快速跑通 LoRA/DPO 微调实验）
- BertViz（直观可视化自注意力头到底在盯哪几个词）

> **组合用法口诀**：加载模型优先 `safetensors` + 指定精确版本 revision → 批推理必带 `attention_mask` → 显存不够先上 `bfloat16` 与 FlashAttention。

### 四、「一招验真」带徒弟自检
- **通关动作**：对同一段中文/英文文本分别做“单条推理”和“带 padding 批推理”，验证二者输出的 logits/生成文本误差几乎为零（没漏传 `attention_mask`）。
