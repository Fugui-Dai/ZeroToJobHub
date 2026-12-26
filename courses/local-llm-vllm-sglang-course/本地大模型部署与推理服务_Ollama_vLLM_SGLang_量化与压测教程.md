# 本地大模型部署与高并发推理服务：Ollama / vLLM / SGLang / 量化与压测

> **官方开源直链**（适配基线：`Ollama · llama.cpp · vLLM · SGLang · AWQ/GGUF/FP8` · 核验 `2026-12`）：[Ollama 官网](https://ollama.com/) · [vLLM 官方文档](https://docs.vllm.ai/) · [SGLang 文档](https://docs.sglang.ai/) · [llama.cpp 仓库](https://github.com/ggml-org/llama.cpp)
> *安全红线：**严禁**把 Ollama `11434` 或 vLLM `8000` 端口无鉴权裸奔到公网（会被白嫖算力挖矿或窃取对话！）；一律前置认证网关 + 限流 + 内网隔离！*

> **前置**：建议先学 [《PyTorch 与 RAG 工程化》](../pytorch-ai-engineering-course/PyTorch_RAG工程化_测评与本地推理部署教程.html) 或 [《GPU 并行与 AI Infra》](../gpu-cuda-triton-infra/GPU并行计算_CUDA_Triton与分布式训练AI_Infra教程.html)。从“笔记本跑个隐私模型”到“公司集群扛住 200 并发低延迟出字”，本课打通 **推理工程最后一公里**！

## 阶段一：显存、带宽与推理核心指标（第 1–5 课）
### 第 1 课 `【核心必学】` 决定推理速度的两个物理瓶颈：`Prefill`（算力）vs `Decode`（显存带宽！）
- **`Prefill`（首字阶段，Compute-bound）**：并行吃进长 Prompt，决定 **`TTFT`（首字延迟）**；
- **`Decode`（逐字吐出阶段，Memory-bandwidth-bound）**：每吐 1 个 token 都要把几十 GB 权重从显存搬一遍，决定 **`TPOT / tok/s`**！
### 第 2 课 `【核心必学】` 交互计算器：模型权重 + `KV Cache` 显存估算
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `llm_vram_kv_calc`。
### 第 3 课 `【核心必学】` 个人电脑 vs 生产集群选型对照
| 场景 | 首选引擎 | 核心优势 |
| :--- | :--- | :--- |
| 个人笔记本 / 离线隐私助手 | **Ollama / LM Studio / llama.cpp** | 一条命令即跑、GGUF CPU+GPU 混跑 |
| 公司高并发生产 API 服务 | **vLLM** | PagedAttention、Continuous Batching、OpenAI 兼容 |
| 重前缀复用（Agent/RAG/结构化输出） | **SGLang** | RadixAttention 树形前缀缓存、极快 JSON 约束解码 |
### 第 4 课 `【核心必学】` 认识 `KV Cache`：为什么上下文拉到 128K 会爆显存？
不缓存之前每个 token 的 Key/Value 矩阵，每生成一个新字就得重算整篇小说！缓存后虽飞快，但显存占用随 **`并发数 × 上下文长度`** 急剧增长（好在现代模型用 `GQA` 显著缩小了它！）。
### 第 5 课 `【核心必学】` MoE（混合专家）模型显存真相
比如 `Total 32B / Active 3B`：推理速度像 3B 一样飞快，但**显存仍需装得下完整的 `32B` 权重**！

## 阶段二：个人端秒跑——Ollama 与 `llama.cpp`（第 6–9 课）
### 第 6 课 `【核心必学】` Ollama 安装与 3 条常用命令
```bash
ollama serve                          # 启动本地 OpenAI 兼容服务（默认仅 127.0.0.1:11434）
ollama pull qwen3:8b                  # 拉取量化模型（按显存选 4B/8B/14B/32B）
ollama run qwen3:8b                   # 终端交互对话
```
### 第 7 课 `【核心必学】` `GGUF` 量化等级怎么选（`Q4_K_M` 黄金甜点！）
`FP16`（2B/参）→ `Q8_0`（近无损 ~1B/参）→ **`Q4_K_M`（质量/速度/显存黄金平衡点 ~0.6B/参！）** → `Q2_K`（智商大幅下降，尽量别用！）。
### 第 8 课 `【核心必学】` Ollama 环境变量与局域网安全
留意 `OLLAMA_MAX_LOADED_MODELS`、`OLLAMA_NUM_PARALLEL`、`OLLAMA_CONTEXT_LENGTH`；**绝不要不加认证就把 `OLLAMA_HOST=0.0.0.0` 放公网**！
### 第 9 课 `【核心必学】` Apple Silicon 统一内存与 Windows/Linux 显卡实测边界
MacBook 64GB 统一内存能装下 70B Q4，但内存带宽决定吐字速度不及 H100/4090，适合个人离线写码与原型验证。

## 阶段三：生产推理双王——`vLLM` 与 `SGLang`（第 10–17 课）
### 第 10 课 `【核心必学】` **`PagedAttention`** 革命：像操作系统虚拟内存管 KV Cache！
传统连续预分配浪费高达 `60%–80%` 显存碎片；vLLM 把 KV Cache 切成固定小页按需分配，有效吞吐飙升 **数倍到十倍以上**！
### 第 11 课 `【核心必学】` **`Continuous Batching`**（连续批处理）：告别干等最慢那条！
静态批处理里短请求回答完必须傻等长请求写完；连续批处理在**每个 Decode 步**动态插队新请求，GPU 利用率拉满！
### 第 12 课 `【核心必学】` 一条命令起生产级 OpenAI 兼容 vLLM 服务
```bash
python -m vllm.entrypoints.openai.api_server \
  --model Qwen/Qwen3-8B-FP8 \
  --max-model-len 16384 \
  --gpu-memory-utilization 0.90 \
  --enable-prefix-caching \
  --api-key "$VLLM_API_KEY" \
  --port 8000
```
### 第 13 课 `【核心必学】` **SGLang `RadixAttention`**：多轮 Agent 与 RAG 提速神器
自动把共享 System Prompt / 公共文档前缀组织成基数树（Radix Tree）复用 KV Cache，重复提问首字延迟大幅骤降！
### 第 14 课 `【核心必学】` 张量并行（TP）vs 流水线并行（PP）
单张 24GB 放不下 70B 模型？用 `--tensor-parallel-size 4` 切到 4 张卡协同算（需要 NVLink/高带宽 PCIe 减少通信瓶颈！）。
### 第 15 课 `【核心必学】` 投机采样（Speculative Decoding）与结构化 JSON 输出
小草稿模型先猜 5 个 token，大模型并行 1 次验证接受，**数学上完全无损输出分布**却能提速 `1.5×–2.5×`！
### 第 16 课 `【核心必学】` 量化家族选型：`FP8` / `AWQ` / `GPTQ` / `EXL2` / `NVFP4`
新一代 Hopper/Blackwell GPU 首选 **`FP8`**（硬件原生加速且几乎零掉点！）；消费级卡高并发常用 `AWQ / GPTQ INT4`（务必在你的真实业务 Eval 集测掉点！）。
### 第 17 课 `【核心必学】` 生产接入网关：流式 SSE、超时取消与客户端断连释放
用户关网页时后端要及时取消上游推理请求，别白烧宝贵 GPU 把其他用户堵死在排队里！

## 阶段四：压测、显存急救与成本账本（第 18–24 课）
### 第 18 课 `【核心必学】` **自建 GPU vs 买商用 API**：算清盈亏平衡点！
并发极低/流量波峰极大（半夜 0 QPS）：**直接调云 API 最省钱**！24h 高负载持续满载跑 + 有强隐私数据不出域要求：自建 vLLM 成本能省 3–8 倍！
### 第 19 课 `【核心必学】` 正确压测大模型（别只看 QPS，看 4 个核心指标！）
盯死：**`TTFT P95`**（首字等待）、**`TPOT P95`**（吐字流畅度，人眼阅读 ≥ 20–30 tok/s 舒适）、**`Output tok/s`**（总吞吐）与 **失败/OOM 率**。
### 第 20 课 `【核心必学】` CUDA OOM 与启动慢 4 招急救
① 调低 `--max-model-len`（别无脑开 128K！）；② 启用 FP8 权重 / FP8 KV Cache；③ 降低 `--gpu-memory-utilization` 留缓冲；④ 首次启动缓存编译好的 CUDA Graph。
### 第 21 课 `【核心必学】` LoRA 多适配器热加载（一卡服务几十个专属小模型！）
vLLM 支持底座只加载 1 次，按请求动态切换不同客户微调好的轻量 LoRA，省下巨额显存成本。
### 第 22 课 `【核心必学】` 监控看板（`/metrics` 接入 Prometheus + Grafana）
盯紧 `num_requests_waiting`（排队长度！）、`gpu_cache_usage_perc`（KV Cache 占满信号！）与 Prefix Cache 命中率。
### 第 23 课 `【核心必学】` 安全部署清单（无裸端口、模型哈希校验、防提示词炸弹长文本）
限制单请求 `max_tokens` 与最大输入长度，防止 1 条 100 万字请求占死整张卡！
### 第 24 课 `【核心必学】` 毕业实战：压测对比 Ollama vs vLLM 同模型 16 并发表现
记录 TTFT、TPOT 与总吞吐差距，生成你的硬件选型报告！

<details>
<summary>自测：为什么一个 32B 参数的 MoE 模型如果“每次只激活 3B 参数”，在单张 16GB 显卡上依然可能直接装不下？</summary>
因为 MoE 虽然每个 token 只计算少量专家（速度快），但路由器随时可能激活任意专家，所以推理引擎通常仍需把全部 32B 完整权重驻留在显存中（即使 FP4 量化后也需要约 18–20GB 含 KV Cache 余量）。
</details>

<details>
<summary>自测：为什么 vLLM 服务需要重点监控 gpu_cache_usage_perc 和 num_requests_waiting？</summary>
当 KV Cache 显存接近 100% 时，新请求或长输出会被迫抢占驱逐（Preemption）并进入排队，导致 TTFT 首字延迟呈指数飙升甚至触发超时雪崩。
</details>

## 附录 A：快速经验公式
- **权重显存（GB）≈ 参数量(B) × 每参数字节数 × 1.15**（FP16=`2B`，FP8/INT8=`1B`，INT4=`0.55B`）。

## 附录 B：配套衔接
- 测评与防护 → [《MCP/A2A 与 Agent 测评》](../mcp-a2a-agent-evals-course/MCP_A2A协议与AI_Agent测评工程_Evals_Tracing_Guardrails教程.html)
- 底层并行 → [《GPU / CUDA / Triton》](../gpu-cuda-triton-infra/GPU并行计算_CUDA_Triton与分布式训练AI_Infra教程.html)

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 别只看总参数猜显存！MoE（混合专家）虽快但**仍需显存装得下全部权重**；上下文开 `128K` 并发一上来，**KV Cache 分分钟吃光显存比权重还大**，按真实业务调小 `--max-model-len`！
2. 个人笔记本跑 `GGUF` 直接选 **`Q4_K_M`**（质量速度甜点），生产集群高并发且共享系统前缀/RAG 场景优先对比 **vLLM（开 prefix caching）与 SGLang（RadixAttention）**。
3. 绝对禁把 `11434` / `8000` 裸露公网，也务必设单请求 `max_tokens` 与超时断连取消（用户关网页别继续白烧你几千块一张的 GPU！）。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：Ollama/vLLM 默认绑定 `0.0.0.0` 无鉴权放公网被人白嫖跑崩、显存没算 KV Cache 一开长上下文直接 OOM、只测单人 token/s 就以为能扛 50 并发。救火顺序：① 立刻防火墙封端口并加内网代理鉴权；② 显存算清「权重 + KV Cache + 激活开销」并调低 `max-model-len`；③ 用真实并发压测盯 TTFT 与 TPOT。

### 三、随身工具箱与老手组合口诀
- vLLM / SGLang bench_serving（精准压测 TTFT/TPOT/吞吐，非普通 ab）
- Ollama + Open WebUI（局域网安全隔离部署轻量助手）
- Prometheus + Grafana（盯死 `gpu_cache_usage_perc` 与排队数！）

> **组合用法口诀**：选量化模型先核验官方来源与显存预算 → 单机体验用 Ollama，高并发服务用 vLLM/SGLang → 必测并发下的 TTFT/吞吐/显存峰值三指标。

### 四、「一招验真」带徒弟自检
- **通关动作**：用 `nvidia-smi` 记录模型空闲与 4 并发压测时的真实显存占用、首字延迟（TTFT）和总吞吐（tok/s），并验证监听地址没裸露公网。
