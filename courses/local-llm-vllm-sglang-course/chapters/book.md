# 本地大模型部署与高并发推理服务：Ollama / vLLM / SGLang / 量化与压测（24 课 + 3 附录）

> **一分钟学习坐标**
> - **现行基线**：以当前受支持 CUDA、Ollama、vLLM、SGLang 版本为准；Ollama 面向本地开发，生产高并发按吞吐与显存证据选型。
> - **主线范围**：671B / 蒸馏 → 量化预算 → WSL2 CUDA
> - **完成证据**：wsl --shutdown 重启后 systemctl is-active ollama 为 active
> - **边界提醒**：不从第三方中转站发送密钥或隐私；服务默认只监听本机，远程访问加 TLS 与鉴权；模型权重核验来源，生产做好显存与并发保护。

> **官方开源直链**（适配基线：`Ollama · llama.cpp · vLLM · SGLang · AWQ/GGUF/FP8` · 核验 `2026-12`，具体参数与显存占用以官方最新文档为准）：[Ollama 官网](https://ollama.com/) · [vLLM 官方文档](https://docs.vllm.ai/) · [SGLang 文档](https://docs.sglang.ai/) · [llama.cpp 仓库](https://github.com/ggml-org/llama.cpp)
>
> **安全与合规红线**：严禁将 Ollama `11434`、vLLM `8000` 或 SGLang `30000` 端口无鉴权暴露至公网；统一绑定 `127.0.0.1` 或内网私有子网，前置认证网关 + 限流；API Key 严禁硬编码入库或写进 Dockerfile；模型权重优先 `.safetensors` 或官方可信 GGUF，拒绝加载来源不明的 `.pkl` / `.ckpt` 文件及未经源码审查的 `trust_remote_code=True`。

> **前置知识与本课定位**：建议先学 [《PyTorch 与 RAG 工程化》](../pytorch-ai-engineering-course/PyTorch_RAG工程化_测评与本地推理部署教程.html) 或 [《GPU 并行与 AI Infra》](../gpu-cuda-triton-infra/GPU并行计算_CUDA_Triton与分布式训练AI_Infra教程.html)。覆盖从个人笔记本离线部署到生产集群高并发低延迟推理服务的完整工程闭环。

## 阶段一：显存、带宽与推理核心指标（第 1–5 课）

### 第 1 课 `【核心必学】` 决定推理速度的两个物理瓶颈：`Prefill`（算力）vs `Decode`（显存带宽）
#### 核心内容

**一句话：Prefill（算力）vs Decode（显存带宽）。**

- **大白话类比**：LLM 生成回复分两阶段——**Prefill（预填充）** 像一口气通读整份 5000 字合同，瓶颈在于计算核心算力（TFLOPS）；**Decode（逐字解码）** 像每写 1 个字就把整套几十 GB 权重从显存搬进计算核心算一遍，单请求瓶颈在于**显存带宽（GB/s）**。
- **核心性能指标定义**：
  - **`TTFT`（Time To First Token，首字延迟）**：由 Prefill 主导，属 **Compute-bound**；输入 Prompt 越长，TTFT 越高。
  - **`TPOT`（Time Per Output Token）与 `tok/s`**：由 Decode 主导，低并发下属 **Memory-bandwidth-bound**。
  - **单流 Decode 理论上限估算**：`理论最大 tok/s ≈ 显存带宽(GB/s) / 实际活跃模型权重(GB)`（扣除约 20%–35% 实际利用率损耗）。

| 显卡型号（示例） | 显存容量 | 标称显存带宽 | 8B `Q4` (~5 GB) 理论单流极限 | 8B `FP16` (~16 GB) 理论单流极限 | 定位 |
| :--- | ---: | ---: | ---: | ---: | :--- |
| RTX 4060 Ti 16G | 16 GB | ~288 GB/s | ~57 tok/s | 几乎装不下/极紧 | 个人入门本地推理 |
| RTX 3090 / 4090 | 24 GB | ~936–1008 GB/s | ~187–200 tok/s | ~58–63 tok/s | 开发测试 / 轻量内网 |
| L40S | 48 GB | ~864 GB/s | ~172 tok/s | ~54 tok/s | 高性价比企业 FP8 推理 |
| A100 80GB | 80 GB | ~1935–2039 GB/s | ~380+ tok/s | ~120 tok/s | 大模型多并发 |
| H100 SXM 80GB | 80 GB | ~3350 GB/s | — | ~200+ tok/s | 高吞吐旗舰 FP8/FP16 |

*(注：具体硬件规格与实测吞吐受驱动、算子实现、序列长度与并发影响，以厂商规格表和压测为准)*

#### 本地大模型推理服务分层架构

```text
客户端 (OpenAI 兼容 API / SDK / WebUI)
        │  HTTPS + Bearer Token + 请求体长度校验
        ▼
推理网关 (Nginx / Envoy / APISIX / LiteLLM)
        ├── 鉴权 / 按租户限流 (RPM/TPM) / max_tokens 硬上限 / 日志脱敏 / 断连透传
        ▼
推理引擎 (Ollama / vLLM / SGLang)
        ├── 调度层：Continuous Batching + Chunked Prefill + Prefix Caching / RadixAttention
        ├── 显存层：PagedAttention KV Cache 块表 + CUDA Graph
        └── 模型层：量化权重 (.safetensors / FP8 / AWQ / GGUF) ──► GPU 显存 (VRAM)
```

- **主流开发工具 / IDE 与可观测工具**：
  - **IDE**：**PyCharm** 或 **VS Code（Python / Remote-SSH / Jupyter 扩展）**（勿用系统记事本编写代码）。
  - **显卡与推理监控**：**`nvtop` / `nvidia-smi dmon`**、**`DCGM Exporter`**、**Prometheus + Grafana**、**Weights & Biases / TensorBoard**（评估量化前后精度回归）。
- **常用诊断 CLI 速查表（Linux / NVIDIA）**：

| 命令 | 作用 | 关键关注字段 |
| :--- | :--- | :--- |
| `nvidia-smi dmon -s um -d 1` | 每秒采样显存与利用率 | `sm`（算力%）、`mem`（带宽%）、`fb`（已用显存 MB） |
| `nvidia-smi topo -m` | 查看多卡互联拓扑 | `NV*` 表示 NVLink，`SYS/NODE` 表示慢速跨桥 PCIe |
| `ss -tlnp \| grep -E '11434\|8000\|30000'` | 排查推理端口监听地址 | 必须为 `127.0.0.1` 或内网 IP，禁 `0.0.0.0` 裸露公网 |
| `nvtop` | 交互式实时 GPU 监控 | 多卡负载均衡与单进程显存泄漏 |
| `du -sh ~/.cache/huggingface/hub/*` | 查看本地权重磁盘占用 | 避免反复下载撑爆系统盘 |
### 第 2 课 `【核心必学】` 交互计算器：模型权重 + `KV Cache` 显存估算

- **显存组成公式**：`总显存(GB) ≈ 权重显存 × 1.15 + 单并发 KV Cache × 并发数 + CUDA Graph/激活缓冲`。
- 其中 `1.15` 系数预留了运行时开销与安全冗余。动手调节下方交互计算器，观察参数量、量化位宽、上下文长度与并发数对显存红线的影响：

<!-- WIDGET:llm_vram_kv_calc -->

- **容量安全边界**：计算结果达到 `23.8 GB / 24 GB` 属于高危配置，生产环境必须保留 **10%–15% 显存裕度** 以防 CUDA 上下文、临时张量与突发长请求触发 OOM。

### 第 3 课 `【核心必学】` 个人电脑 vs 生产集群选型对照

| 业务场景 | 首选引擎 | 核心优势 | 局限 |
| :--- | :--- | :--- | :--- |
| 个人笔记本 / 离线隐私助手 | **Ollama / LM Studio / llama.cpp** | 安装即跑、GGUF CPU+GPU 混跑、低门槛 | 高并发排队明显、无精细 KV 分页 |
| 企业高并发通用 API 服务 | **vLLM** | PagedAttention、Continuous Batching、OpenAI 兼容、生态最广 | 配置项多、仅限 Linux/GPU 为主 |
| 强前缀复用（多轮 Agent / RAG / JSON） | **SGLang** | RadixAttention 树形前缀缓存、压缩状态机约束解码 | 对特定模型/硬件支持需核验最新文档 |
| 端侧/嵌入式 ARM / Android / 苹果 | **llama.cpp / MLX / ExecuTorch** | 零 Python 依赖、跨平台编译、低内存占用 | 无大规模批处理调度 |

- **迁移阈值**：稳定并发用户超过 `5–8` 人，或需要严格 P95 TTFT / 限流 / 监控指标时，即应从 Ollama 切换至 vLLM 或 SGLang。

### 第 4 课 `【核心必学】` 认识 `KV Cache`：为什么上下文拉到 128K 会爆显存？

- **物理公式**：`单请求 KV Cache (字节) = 2 × 层数(L) × KV头数(H_kv) × 头维度(d_head) × 序列长度(T) × 精度字节(FP16=2, FP8=1)`。
- **典型模型 KV Cache（大模型推理时的历史记忆缓存） 显存对照（纯手算示例，假设 `L=32, H_kv=8, d_head=128, FP16`，即典型的 8B GQA 架构）**：
  - 每 Token KV Cache 字节 = `2 × 32 × 8 × 128 × 2 = 131,072 B = 128 KB/token`。

| 上下文长度 `T` | 1 并发 KV Cache | 16 并发 KV Cache | 64 并发 KV Cache |
| :--- | ---: | ---: | ---: |
| `4,096` (4K) | `0.5 GB` | `8.0 GB` | `32.0 GB` |
| `16,384` (16K) | `2.0 GB` | `32.0 GB` | `128.0 GB` |
| `131,072` (128K) | `16.0 GB` | `256.0 GB` | `1024.0 GB` |

- **工程压缩手段**：① 按业务真实长度下调 `--max-model-len`（如 `16384` 而非盲目拉满 `131072`）；② 优先选用 **GQA / MLA** 架构模型；③ 开启 **`--kv-cache-dtype fp8`**（需硬件支持并经业务 Eval 验证无明显精度损失，显存再减半）。

### 第 5 课 `【核心必学】` MoE（混合专家）模型显存真相

- **架构原理**：MoE（如总参 32B / 激活 3B）在每个 FFN 层维护多个专家网络，Router 为每个 Token 动态选中 Top-K 专家计算。
- **容量与速度解耦**：
  - **Decode 吞吐**：仅搬运被激活专家权重，速度接近小模型。
  - **总显存占用**：Router 随时可能路由至任意专家，因此 **全部总参数权重仍须完整驻留显存**。
- **常见误区**：误以为“Active 3B”能塞进 8GB 显卡；一旦触发 CPU/内存 Offload 经 PCIe 搬运，吐字速度会骤降至 `2–5 tok/s`。

## 阶段二：个人端秒跑——Ollama 与 `llama.cpp`（第 6–9 课）

### 第 6 课 `【核心必学】` Ollama 安装与常用管理命令

```bash
ollama serve                # 启动本地服务（默认仅监听 127.0.0.1:11434）
ollama pull qwen3:8b        # 拉取量化模型（标签以官方模型库最新名称为准）
ollama run qwen3:8b         # 终端交互对话（输入 /bye 退出）
ollama list                 # 查看本地已缓存模型及磁盘体积
ollama ps                   # 查看常驻显存模型及 GPU/CPU 拆分比例
ollama rm old-model:tag     # 清理不再使用的模型释放磁盘
```

- **性能自检第一步**：吐字变慢先执行 `ollama ps`，核对 `PROCESSOR` 列。若出现 `50% CPU / 50% GPU`，说明显存溢出到内存，应换小一档参数或减小上下文长度（`num_ctx`），力争 `100% GPU`。
- **OpenAI 兼容调用测试（本机 `127.0.0.1`）**：

```bash
curl -s http://127.0.0.1:11434/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"qwen3:8b","messages":[{"role":"user","content":"用一句话解释KV Cache"}],"temperature":0.2}'
```

- **自定义 Modelfile 示例（固定系统提示与上下文窗口）**：

```text
FROM qwen3:8b
PARAMETER temperature 0.2
PARAMETER num_ctx 8192
SYSTEM """你是简洁严谨的运维助手。未知事实直接说明不确定，不要编造命令参数。"""
```

创建命令：`ollama create ops-assistant -f Modelfile`；运行：`ollama run ops-assistant`。

- **`llama.cpp` 直接运行 GGUF（适合精确调层与排查）**：

```bash
# -ngl 99 尽量将所有层卸载至 GPU；-c 8192 限制上下文；-b 512 批处理大小
./llama-server -m ./models/qwen-8b-q4_k_m.gguf \
  -ngl 99 -c 8192 --host 127.0.0.1 --port 8080 --api-key "$LLAMA_API_KEY"
```

*(参数随 `llama.cpp` 最新版本调整，以官方 README 为准；务必保持 `--host 127.0.0.1`)*

### 第 7 课 `【核心必学】` `GGUF` 量化等级怎么选（`Q4_K_M` 甜点位）

| 量化等级 | 约每参字节 | 8B 模型体积 | 质量与速度特征 | 建议场景 |
| :--- | ---: | ---: | :--- | :--- |
| `FP16 / BF16` | ~2.0 B | ~16 GB | 原始无损，吞吐较慢 | 显存富余的基准对比 |
| `Q8_0` | ~1.05 B | ~8.5 GB | 近乎无损 | 代码/数学/严谨抽取 |
| `Q6_K` | ~0.80 B | ~6.5 GB | 精度极高 | 显存介于 8B Q8 与 Q4 之间 |
| **`Q4_K_M`** | **~0.60 B** | **~5.0 GB** | **显存/速度/质量综合最优** | **绝大多数个人本地部署首选** |
| `Q3_K_M` | ~0.48 B | ~4.0 GB | 复杂推理开始掉点 | 仅极端受限时临时应急 |
| `Q2_K / IQ2` | ~0.35 B | ~3.0 GB | 幻觉与逻辑崩坏显著增加 | 不推荐（宁可换更小参数的 `Q4_K_M`） |

- **供应链安全**：仅从官方发行源或知名可信量化仓库下载 `.gguf` 文件，核验 SHA256；拒绝来历不明的魔改模型包。

### 第 8 课 `【核心必学】` Ollama 环境变量与局域网安全

```bash
# 推荐配置（systemd / 启动环境变量）
OLLAMA_HOST=127.0.0.1:11434       # 保持默认回环监听，禁止裸设 0.0.0.0
OLLAMA_MAX_LOADED_MODELS=1        # 防止多模型同时驻留挤爆显存
OLLAMA_NUM_PARALLEL=4             # 并发槽位（每槽都会分走一份 KV Cache）
OLLAMA_CONTEXT_LENGTH=8192        # 按需控制上下文，抑制 KV Cache 膨胀
OLLAMA_KEEP_ALIVE=5m              # 闲置 5 分钟自动卸载释放显存
```

- **Docker 暴露公网经典陷阱**：

| 错误写法 | 风险 | 正确写法 |
| :--- | :--- | :--- |
| `docker run -p 11434:11434 ollama/ollama` | Docker 会直接写 iptables 绕过部分 UFW 防火墙规则，将 `11434` 裸露公网 | `docker run -p 127.0.0.1:11434:11434 ollama/ollama`（对外经鉴权反向代理） |
| 写死 `OLLAMA_HOST=0.0.0.0:11434` | 扫描器数分钟内发现并盗刷算力 | 绑定 `127.0.0.1` 或内网网卡 + Nginx Bearer 鉴权 + IP 白名单 |

### 第 9 课 `【核心必学】` Apple Silicon 统一内存与 Windows/Linux 显卡实测边界

| 平台 | 优势 | 短板 / 常见坑 |
| :--- | :--- | :--- |
| **Apple Silicon (M Pro/Max/Ultra)** | 统一内存容量大（36–192GB），可单机跑 32B–70B 量化模型，功耗低静音 | Prefill 算力弱于同价独显、并发吞吐低；系统默认约 75% 内存供 GPU，超限引发 Swap 卡死 |
| **Linux + NVIDIA GPU** | CUDA/FlashAttention/FP8/vLLM/SGLang 完整生产栈 | 驱动与 CUDA 版本错配、无 NVLink 多卡 TP 通信瓶颈 |
| **Windows + NVIDIA GPU** | 消费级开发体验友好 | 笔记本核显独显切换、散热功耗墙降频；生产 vLLM 建议在 Linux 或 WSL2 容器运行 |

## 阶段三：生产推理双王——`vLLM` 与 `SGLang`（第 10–17 课）

### 第 10 课 `【核心必学】` PagedAttention 革命：像操作系统虚拟内存管 KV Cache

- **痛点**：传统连续预留 KV 显存导致外部碎片与大量未用空间浪费（利用率常低于 30%–40%）。
- **PagedAttention 原理图**：

```text
请求 A 逻辑 KV 序列: [Block 0][Block 1][Block 2]
                         │        │        │    (Block Table 逻辑→物理映射)
                         ▼        ▼        ▼
GPU 物理 KV 显存池:   [P7] ... [P2] ... [P14] ... [P3 (空闲)] [P9 (与请求B共享前缀!)]
```

- **常见误解纠偏**：vLLM 启动后 `nvidia-smi` 显示显存占满 `90%`（默认 `--gpu-memory-utilization 0.90`）**并非内存泄漏**，而是主动预分配 KV Cache 块池。若同一张卡需共存 Embedding / Reranker 服务，应将主模型下调至 `0.65–0.75` 并留足共存缓冲。

### 第 11 课 `【核心必学】` Continuous Batching（连续批处理）

- **对比**：静态批处理需等本批最慢请求生成完毕才能接新请求；**Continuous Batching（Iteration-level Scheduling）** 在每生成一个 Token 后动态剔除已完成请求并补入等待队列新请求。
- **Chunked Prefill**：将超长 Prompt 的 Prefill 拆分为多个小 chunk 与 Decode 步混批调度（`--enable-chunked-prefill`），避免一条 16K 长输入把正在流式吐字的在线用户阻塞数秒。
- **调优参数**：压测并发时 TPOT 尾延迟抖动大，优先检查 `--enable-chunked-prefill` 与 `--max-num-batched-tokens`（如 `2048` / `4096`）。
- **静态批处理 vs Continuous Batching 调度时序对比图**：

```text
静态批处理（Static Batching — 短请求被迫陪等长请求）:
时间步:  t1  t2  t3  t4  t5  t6  t7  t8
请求 A:  [■   ■   ■  IDLE IDLE IDLE IDLE]  (t3 已结束，槽位空转!)
请求 B:  [■   ■   ■   ■   ■   ■   ■   ■]
请求 C:  [        排队等待至 t8 结束后才能进场...         ]

连续批处理（Continuous Batching — 到站即下，空槽即补）:
时间步:  t1  t2  t3  t4  t5  t6  t7  t8
请求 A:  [■   ■   ■]                       (t3 结束即释放)
请求 C:              [■   ■   ■   ■   ■]   (t4 立刻补位，GPU 持续满载!)
请求 B:  [■   ■   ■   ■   ■   ■   ■   ■]
```

### 第 12 课 `【核心必学】` 一条命令起生产级 OpenAI 兼容 vLLM 服务
#### 核心内容

**一句话：一条命令起生产级 OpenAI 兼容 vLLM 服务。**

```bash
export VLLM_API_KEY="replace-with-strong-random-key"  # 实际部署从密钥管理服务注入，禁入 Git

vllm serve Qwen/Qwen3-8B-FP8 \
  --served-model-name qwen3-8b \
  --max-model-len 16384 \
  --gpu-memory-utilization 0.90 \
  --enable-prefix-caching \
  --enable-chunked-prefill \
  --host 127.0.0.1 \
  --port 8000 \
  --api-key "$VLLM_API_KEY"
```

*(注：新版 vLLM 提供 `vllm serve` CLI，亦兼容 `python -m vllm.entrypoints.openai.api_server`；具体参数以官方最新文档为准)*

- **客户端无缝对接（Python OpenAI SDK）**：

```python
import os
from openai import OpenAI

client = OpenAI(
    base_url="http://127.0.0.1:8000/v1",
    api_key=os.environ["VLLM_API_KEY"],
)
resp = client.chat.completions.create(
    model="qwen3-8b",
    messages=[{"role": "user", "content": "解释 Continuous Batching"}],
    max_tokens=256,
    temperature=0.2,
)
print(resp.choices[0].message.content)
```

- **Docker Compose 生产级 vLLM 模板（锁内网 + 持久化缓存 + 显存共享内存 `--ipc=host`）**：

```yaml
services:
  vllm:
    image: vllm/vllm-openai:latest   # 生产环境应锁定精确版本号或 SHA256 digest
    restart: unless-stopped
    ipc: host                        # 多卡 NCCL 通信必需共享内存
    ports:
      - "127.0.0.1:8000:8000"        # 严禁写成 "8000:8000"
    environment:
      - VLLM_API_KEY=${VLLM_API_KEY} # 从外部 .env 或密钥服务注入，禁入 Git
    volumes:
      - /data/models:/models:ro
      - /data/vllm-cache:/root/.cache
    command: >
      --model /models/Qwen3-8B-FP8
      --served-model-name qwen3-8b
      --max-model-len 16384
      --gpu-memory-utilization 0.90
      --enable-prefix-caching
      --enable-chunked-prefill
      --api-key ${VLLM_API_KEY}
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
```

*(注：镜像 tag 与参数请核验 [vLLM 官方文档](https://docs.vllm.ai/) 最新版本)*
### 第 13 课 `【核心必学】` SGLang `RadixAttention`：多轮 Agent 与 RAG 前缀缓存

- **Radix Tree 复用机制**：将历次请求的 KV Cache 组织为前缀树；多轮对话历史、共享 System Prompt、RAG 公共制度文档均可在树上 O(前缀长度) 直接命中复用，大幅压低 Prefill 延迟与计算开销。
- **启动示例（仅监听本机回环，生产配密钥与反代）**：

```bash
python -m sglang.launch_server \
  --model-path Qwen/Qwen3-8B-FP8 \
  --host 127.0.0.1 \
  --port 30000 \
  --context-length 16384 \
  --api-key "$SGLANG_API_KEY"
```

- **核心启动与前缀缓存命中优化**：
  - 静态内容（系统角色、工具 JSON Schema、固定业务规则、公共 RAG 规范）严格放在 Prompt 最前方，动态内容（时间戳、请求 ID、当前用户提问）全部放在最后一条 `user` 消息中。
  - **SGLang 常用关键启动参数速查表（参数名以 [SGLang 官方文档](https://docs.sglang.ai/) 最新版本为准）**：

| 参数 | 作用 | 调优建议 |
| :--- | :--- | :--- |
| `--model-path` | 本地 `.safetensors` 或 HF 仓库 ID | 生产优先本地预下载路径 + 锁版本 |
| `--tp-size` | 张量并行卡数 | NVLink 同机按 `2/4/8` 设置 |
| `--mem-fraction-static` | 分配给权重 + KV 池的显存比例 | 类似 vLLM 利用率，默认约 `0.85–0.90`，共卡部署须下调 |
| `--context-length` | 最大支持上下文长度 | 按业务真实 P99 设置，禁盲拉满 `131072` |
| `--kv-cache-dtype` | KV Cache 量化精度 | 支持硬件可测 `fp8_e5m2`（显存减半，须跑 Eval） |
| `--host 127.0.0.1` | 绑定监听地址 | 默认仅监听本机回环，禁裸露公网 |

| 错误写法 | 后果 | 正确写法 |
| :--- | :--- | :--- |
| System Prompt 首行写入 `当前时间：2026-12-29 14:22:03` | 每次请求第 1 个块就失效，整棵前缀树命中率跌至 0% | 静态规范/工具定义/公共知识放最前，**动态时间/用户 ID 移至末尾 user 消息** |

- **前缀缓存命中率自检代码（OpenAI SDK 检查 `prompt_tokens_details`）**：

```python
# 发送两次共享长前缀、仅末尾提问不同的请求，对比 cached_tokens 与 TTFT 差异
for q in ["总结第1条", "总结第2条"]:
    r = client.chat.completions.create(
        model="qwen3-8b",
        messages=[
            {"role": "system", "content": LONG_STATIC_POLICY_TEXT},
            {"role": "user", "content": q},
        ],
        max_tokens=128,
    )
    print(q, "usage=", r.usage)
```

### 第 14 课 `【核心必学】` 张量并行（TP）vs 流水线并行（PP）

- **选型原则**：
  - **TP（Tensor Parallelism）**：同机高速互联（NVLink）首选 `--tensor-parallel-size 2/4/8`（须整除注意力 KV 头数与隐藏维度），延迟最低。
  - **PP（Pipeline Parallelism）**：跨机节点扩容或低带宽互联时，采用机内 TP + 机间 PP。
- **启动前必查拓扑**：

```bash
nvidia-smi topo -m
```

若输出显示 `NODE` / `SYS` / 普通 PCIe 无 `NV*` 直连，消费级四卡强开 `TP=4` 可能因每层 AllReduce 通信阻塞反不如双卡量化方案。

### 第 15 课 `【核心必学】` 投机采样（Speculative Decoding）与结构化 JSON 输出

- **投机采样（Speculative Decoding）**：由小草稿模型（或内置 MTP / Eagle 投机头）先快速预测 `K` 个 Token，主模型一次前向并行核验，接受正确前缀并在首个分歧点修正。**严格保持输出概率分布数学等价（无损）**，低并发下常提速 `1.5×–2.5×`。
- **适用边界**：极高并发下 GPU 计算单元已被打满，草稿与核验开销可能抵消收益，上线前必用真实并发分布 A/B 压测。
- **结构化 JSON 输出**：通过 `response_format={"type": "json_schema", ...}` 结合引导解码状态机（FSM/xgrammar），采样阶段将非法语法 Token 的 logit 掩码为 `-inf`，保障 100% 合法 JSON。
- **结构化输出 OpenAI 兼容调用示例**：

```python
import os
from openai import OpenAI

client = OpenAI(base_url="http://127.0.0.1:8000/v1", api_key=os.environ["VLLM_API_KEY"])
schema = {
    "type": "object",
    "properties": {
        "severity": {"type": "string", "enum": ["low", "medium", "high"]},
        "summary": {"type": "string"},
    },
    "required": ["severity", "summary"],
    "additionalProperties": False,
}
resp = client.chat.completions.create(
    model="qwen3-8b",
    messages=[{"role": "user", "content": "日志显示数据库连接池满，返回JSON告警"}],
    response_format={"type": "json_schema", "json_schema": {"name": "alert", "schema": schema}},
    temperature=0.0,
)
print(resp.choices[0].message.content)
```

- **常见坑**：开启严格 Schema 约束后，仍须给请求设置 `max_tokens` 与 JSON 解析 `try/except`，以防触达 `max_tokens` 截断导致半截 JSON。

### 第 16 课 `【核心必学】` 量化家族选型：`FP8` / `AWQ` / `GPTQ` / `EXL2` / `NVFP4`

| 格式 | 位宽 | 硬件亲和度 | 特点与适用场景 |
| :--- | :--- | :--- | :--- |
| **`FP8`** | 8-bit 浮点 | Ada / Hopper / Blackwell（4090 / L40S / H100 / B200） | 原生 Tensor Core 加速，几乎无损，新卡首选 |
| **`NVFP4`** | 4-bit 浮点 | Blackwell（B200 等） | 极高吞吐与显存压缩，需核验引擎支持与精度 |
| **`AWQ`** | 4-bit 整数 | Ampere / 消费级（A100 / A10 / 3090） | 保护约 1% 显著权重通道，反量化核快 |
| **`GPTQ`** | 4-bit 整数 | 广泛支持 | 成熟生态，但部分模型掉点略高于 AWQ |
| **`GGUF`** | 2–8 bit 混合 | CPU / Apple Silicon / 混跑 | `llama.cpp` 与 `Ollama` 标准格式 |

- **验收红线**：量化模型必须跑业务专属 Eval 集（重点测 **代码生成、长上下文遵循、复杂 JSON 结构化抽取**），不可仅凭公开选择题榜单数字放行。

### 第 17 课 `【核心必学】` 生产接入网关：流式 SSE、超时取消与客户端断连释放

- **Nginx 流式反向代理关键配置**：

```nginx
location /v1/ {
    proxy_pass http://127.0.0.1:8000/v1/;
    proxy_http_version 1.1;
    proxy_set_header Connection "";
    proxy_buffering off;          # 必须关闭缓冲，否则 SSE 流式退化为整块卡顿
    proxy_cache off;
    proxy_read_timeout 300s;      # 兼顾长 Prefill 与深度思考模型首字等待
    chunked_transfer_encoding on;
}
```

- **断连取消（Abort Propagation）**：网关与业务后端监听客户端断开信号（FastAPI `request.is_disconnected()` / Go `ctx.Done()`），立即断开上游流请求，让 vLLM/SGLang 立刻释放 KV Cache 槽位并停止空烧 GPU。
- **常见网关错误 vs 正确配置**：

| 网关问题 | 症状 | 正确处理 |
| :--- | :--- | :--- |
| 未关 Nginx 缓冲 | SSE 流式输出等 10 秒一次性吐完 | 加 `proxy_buffering off; proxy_cache off;` 与 `X-Accel-Buffering: no` |
| 超时过短（默认 60s） | 长 Prefill 或思考模型报 `504 Gateway Timeout` | 按业务放宽 `proxy_read_timeout 300s` 并定期发 `: ping\n\n` 心跳 |
| 未透传断连取消 | 用户关页面后 GPU 仍持续计算数十秒 | 后端异步流生成器 `try ... finally` 显式关闭上游 HTTP 响应 |
| 无单请求输入限长 | 一条 10 万字垃圾请求打崩 KV Cache | 网关按字节/Token 预拦截超长请求并返回 `413` |

## 阶段四：压测、显存急救与成本账本（第 18–24 课）

### 第 18 课 `【核心必学】` 自建 GPU vs 买商用 API：算清盈亏平衡点

| 评估维度 | 商用大模型 API | 自建 vLLM / SGLang 集群 |
| :--- | :--- | :--- |
| **流量形态** | 潮汐波动大、低日活、探索验证期 | 7×24 持续高利用率（`> 50%`） |
| **数据合规** | 可接受脱敏后合规出网 | 涉密/金融/医疗/政务严格内网不出域 |
| **模型定制** | 仅需通用旗舰能力 | 跑私有 LoRA/微调模型或可控低成本小模型 |
| **真实总成本 (TCO)** | 按实际 Token 付费，无闲置损耗 | 含折旧/租金 + 机房电费 + **2× 冗余双活** + 运维人力 |

- **盈亏平衡手算公式（纯 Python 标准库模板，填入当前真实报价计算）**：

```python
def monthly_breakeven_tokens_m(
    gpu_monthly_cost_cny: float,  # 单节点月租金/折旧+电费(含冗余双活)
    ops_cost_cny: float,          # 分摊月运维人力成本
    api_price_per_m_tok: float,   # 商用API混合每百万Token单价(元)
) -> float:
    return (gpu_monthly_cost_cny + ops_cost_cny) / api_price_per_m_tok

print("盈亏平衡月调用量(百万Token):", round(monthly_breakeven_tokens_m(20000, 10000, 4.0), 1))
```

*(注：以上数字仅为算账公式占位示例，实际云卡租金与 API 单价以各厂商最新官方价格表为准)*

### 第 19 课 `【核心必学】` 正确压测大模型（4 大核心指标）
#### 核心内容

**一句话：正确压测大模型（4 大核心指标）。**

- **禁区**：禁用 `ab` 测平均 QPS，也禁用重复相同 `"你好"` 测吞吐（命中前缀缓存会产生虚高十倍假数据）。
- **四项核心验收指标**：
  1. **`TTFT P50 / P95`**：首字延迟（交互聊天建议 P95 `< 1.5 s`）。
  2. **`TPOT P50 / P95`**：每生成 Token 间隔（舒适区 `< 35–50 ms/tok`，即 `≥ 20–30 tok/s`）。
  3. **`Output tok/s`**：集群有效总输出吞吐。
  4. **错误率 / 超时率 / 抢占驱逐次数（Preemptions）**。
- **vLLM 官方压测 CLI（参数以当前安装版本为准）**：

```bash
vllm bench serve \
  --model Qwen/Qwen3-8B-FP8 \
  --base-url http://127.0.0.1:8000 \
  --dataset-name random \
  --random-input-len 1024 \
  --random-output-len 256 \
  --request-rate 8 \
  --num-prompts 200
```

#### 核查与边界

- **轻量化流式 TTFT / TPOT 并发压测脚本骨架（仅需 `httpx`，或替换 `openai` SDK）**：

```python
import asyncio
import json
import os
import time
import httpx

async def one_req(client: httpx.AsyncClient, url: str, api_key: str, prompt: str):
    t0 = time.perf_counter()
    first_t = None
    tokens = 0
    async with client.stream(
        "POST", url,
        headers={"Authorization": f"Bearer {api_key}"},
        json={"model": "qwen3-8b", "stream": True, "max_tokens": 128,
              "messages": [{"role": "user", "content": prompt}]},
        timeout=60.0,
    ) as r:
        r.raise_for_status()
        async for line in r.aiter_lines():
            if not line.startswith("data: ") or line == "data: [DONE]":
                continue
            chunk = json.loads(line[6:])
            delta = chunk["choices"][0]["delta"].get("content", "")
            if delta:
                if first_t is None:
                    first_t = time.perf_counter()
                tokens += 1
    end_t = time.perf_counter()
    ttft = (first_t - t0) if first_t else (end_t - t0)
    tpot = ((end_t - first_t) / max(1, tokens - 1)) if first_t and tokens > 1 else 0.0
    return ttft, tpot, tokens
```

*(压测时务必用不同长度与内容的随机脱敏 Prompt，并记录 P50 / P95 / P99 分位数与错误率)*
### 第 20 课 `【核心必学】` CUDA OOM 与启动慢 4 招急救

先定位 OOM 发生阶段再动手：

| 发生阶段 | 根因 | 急救措施 |
| :--- | :--- | :--- |
| **模型加载阶段 OOM** | 权重本身超过单卡可用显存 | 切换 `FP8 / AWQ / INT4` 量化，或加大 `--tensor-parallel-size` |
| **KV 初始化/Profiling 阶段** | `--max-model-len` 过大或其它进程占显存 | 下调 `--max-model-len`（如 `16384`）、查 `nvidia-smi` 清孤儿进程、降 `--gpu-memory-utilization 0.85` |
| **运行高峰期抢占/OOM** | 并发过多或突发超长输出 | 开 `--kv-cache-dtype fp8`、限流 `--max-num-seqs`、网关强制限制 `max_tokens` |
| **容器冷启动过慢（>3 min）** | 在线拉权重或每次重新编译 CUDA Graph/Inductor | 权重预置本地 NVMe、挂载持久化编译缓存卷 |

- **排障命令清单（按顺序执行）**：

```bash
# 1. 查看是谁占着 GPU 显存（常有上次崩溃残留的僵尸 python 进程）
nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv

# 2. 若启动报 NCCL 超时或卡死，排查容器共享内存与网络接口
df -h /dev/shm          # Docker 默认 64MB 太小，必须配 --ipc=host 或 --shm-size=8g

# 3. 检查本地权重是否为完整的 .safetensors 分片，防残缺下载
ls -lh /models/Qwen3-8B-FP8/*.safetensors /models/Qwen3-8B-FP8/config.json
```

### 第 21 课 `【核心必学】` LoRA 多适配器热加载（单卡服务多租户）

```bash
vllm serve Qwen/Qwen3-8B-FP8 \
  --enable-lora \
  --max-loras 8 \
  --max-lora-rank 32 \
  --lora-modules finance=/models/lora-fin legal=/models/lora-law \
  --host 127.0.0.1 --port 8000 --api-key "$VLLM_API_KEY"
```

- 客户端通过 `model="finance"` 或 `model="legal"` 动态路由，同一 Batch 可混跑不同适配器。按实际最大秩设置 `--max-lora-rank`（避免盲设 `128` 浪费缓冲显存），并在网关校验租户对指定 LoRA 名称的访问权限。

### 第 22 课 `【核心必学】` 监控看板（`/metrics` 接入 Prometheus + Grafana）

必配告警核心指标（vLLM 原生暴露 `/metrics`，指标名以当前版本文档为准）：

| 指标名 | 含义 | 告警参考阈值 |
| :--- | :--- | :--- |
| `vllm:num_requests_waiting` | 排队等待数 | 持续 `> 0` 说明容量吃紧，触发扩容或限流 |
| `vllm:gpu_cache_usage_perc` | KV Cache 池占用率 | `> 0.85` 预警，`→ 1.0` 即将触发抢占驱逐 |
| `vllm:prefix_cache_hit_rate` | 前缀缓存命中率 | 显著偏低时排查动态 Prompt 位置 |
| `vllm:time_to_first_token_seconds` | 首字延迟分布 | 盯 P95 / P99 是否超 SLA（服务可用性承诺） |
| `vllm:time_per_output_token_seconds` | 解码间隔分布 | 盯 P95 是否超过 `50 ms` |
| **DCGM GPU 硬件指标** | 温度 / 功耗 / ECC 纠错 | 温度撞墙降频或 ECC 不可纠错立即摘流 |

### 第 23 课 `【核心必学】` 安全部署清单（上线前逐项勾验）

1. **网络隔离**：推理引擎绑定 `127.0.0.1` 或内网私有子网；上线后从外部公网 IP 实测 `11434 / 8000 / 30000` 均不可达。
2. **认证与配额**：网关强制 API Key / mTLS 鉴权，配置按租户 RPM/TPM 限流、输入 Token 硬上限与 `max_tokens <= 4096`（防长文本 DoS）。
3. **供应链验真**：权重优先 `.safetensors`，固定镜像 digest 与模型 commit hash，禁用未审计的 `trust_remote_code=True`。
4. **缓存与租户隔离**：敏感租户需评估 Prefix Cache 侧信道风险（按需隔离或关闭跨租户共享）。
5. **日志脱敏**：只记延迟、状态码与 Token 数，严禁明文打印用户敏感 Prompt/回复。
- **FastAPI 网关层断连取消 + 限长保护最小模板**：

```python
import os
import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse

app = FastAPI()
VLLM_URL = "http://127.0.0.1:8000/v1/chat/completions"
MAX_INPUT_CHARS = 16000
MAX_OUT_TOKENS = 2048

@app.post("/api/chat")
async def chat_proxy(req: Request):
    body = await req.json()
    text_len = sum(len(str(m.get("content", ""))) for m in body.get("messages", []))
    if text_len > MAX_INPUT_CHARS:
        raise HTTPException(status_code=413, detail="输入过长，已拦截")
    body["max_tokens"] = min(int(body.get("max_tokens", 512)), MAX_OUT_TOKENS)
    body["stream"] = True

    async def gen():
        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream(
                "POST", VLLM_URL,
                headers={"Authorization": f"Bearer {os.environ['VLLM_API_KEY']}"},
                json=body,
            ) as resp:
                async for chunk in resp.aiter_bytes():
                    if await req.is_disconnected():
                        break  # 客户端断开立即退出上下文，关闭上游连接释放 KV 槽位
                    yield chunk

    return StreamingResponse(gen(), media_type="text/event-stream")
```

### 第 24 课 `【核心必学】` 毕业实战：压测对比 Ollama vs vLLM 同模型 16 并发表现

1. **控制变量**：选同一 7B/8B 级模型，依次单独启动 Ollama（`Q4_K_M`）与 vLLM（`AWQ/FP8`），确认前一个完全退出且 `nvidia-smi` 显存归零后再启动后者。
2. **预热与采样**：各发 5 条预热请求避开冷启动抖动，随后在 `concurrency=1` 与 `concurrency=16` 下各发送 64 条分布一致的随机请求（输入 512 / 输出 256 Token）。
3. **交付对比表**：

| 引擎 / 并发 | 显存峰值 (GB) | TTFT P50 / P95 (ms) | TPOT P95 (ms) | 总输出吞吐 (tok/s) | 成功率 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Ollama (`c=1`) | 实测填写 | 实测填写 | 实测填写 | 实测填写 | % |
| Ollama (`c=16`) | 实测填写 | 实测填写 | 实测填写 | 实测填写 | % |
| vLLM (`c=1`) | 实测填写 | 实测填写 | 实测填写 | 实测填写 | % |
| vLLM (`c=16`) | 实测填写 | 实测填写 | 实测填写 | 实测填写 | % |

#### Lv1｜零基础最小版

做什么：对本地 OpenAI 兼容端点发起并发压测，计算成功率、吞吐和 P95 延迟，自动比较两套服务。

最低版本：Python 3.11+；服务需兼容 `/v1/chat/completions`。建文件：`python -c "from pathlib import Path; Path('infer_bench.py').write_text('', encoding='utf-8')"`。

```python
import json
import os
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

URL = os.environ.get("LLM_BASE_URL", "http://127.0.0.1:8000") + "/v1/chat/completions"
MODEL = os.environ.get("LLM_MODEL", "local-model")
TOKEN = os.environ.get("LLM_API_KEY", "local-not-required")

def one_call(index: int) -> dict:
    payload = {"model": MODEL, "max_tokens": 64, "temperature": 0,
               "messages": [{"role": "user", "content": f"回答 1+1，编号 {index}"}]}
    request = urllib.request.Request(
        URL, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {TOKEN}"})
    started = time.perf_counter()
    # 每次请求独立计时，服务端排队时间也会反映在用户体感延迟里
    with urllib.request.urlopen(request, timeout=30) as response:
        body = json.loads(response.read().decode("utf-8"))
    return {"ok": bool(body.get("choices")), "ms": (time.perf_counter() - started) * 1000}

started = time.perf_counter()
with ThreadPoolExecutor(max_workers=16) as pool:
    rows = list(pool.map(one_call, range(32)))
elapsed = time.perf_counter() - started
latencies = sorted(row["ms"] for row in rows if row["ok"])
p95 = latencies[max(0, int(len(latencies) * 0.95) - 1)]
# 失败率单独统计，不能用成功请求的漂亮延迟掩盖超时
assert all(row["ok"] for row in rows), "benchmark_has_failures"
print({"ok": len(latencies), "p95_ms": round(p95, 1),
       "rps": round(len(rows) / elapsed, 2), "model": MODEL})
```

运行：`python infer_bench.py`（先启动 Ollama 或 vLLM 的 OpenAI 兼容服务）。预期输出形如：`{'ok': 32, 'p95_ms': 912.4, 'rps': 4.61, 'model': 'local-model'}`。

真实报错：服务未启动会报 `URLError: [Errno 111] Connection refused`；原因：`LLM_BASE_URL` 不可达或端口错。修法：先确认服务 `/v1/models` 可访问，再设置环境变量重跑。

#### Lv2｜进阶升级（正规大厂分层）

```text
llm-serving/
├── clients/{bench,loadgen,health}/
├── serving/{vllm,sglang,ollama}/
├── benchmarks/{datasets,configs,raw}/
├── analysis/{latency,cost,gpu_util}/
├── routing/{fallback,quota}/
├── observability/{metrics,trace}/
└── infra/k8s/{base,overlays}/{dev,prod}/
```

增量分析器比较两套服务的端到端延迟、token 吞吐和 GPU 利用率，只有正确率与失败率达标后才允许按成本选型。

```python
def compare(vllm: dict, ollama: dict, quality_gap: float = 0.0) -> dict:
    # 先过质量和失败率门槛，再比较性能，禁止用更快但错误的服务取胜
    eligible = [name for name, row in {"vllm": vllm, "ollama": ollama}.items()
                if row["pass_rate"] >= 0.95 and row["timeout_rate"] <= 0.01]
    if not eligible:
        return {"winner": None, "reason": "quality_or_reliability_gate"}
    # 综合每千 token 成本与 P95，避免只看单请求瞬时速度
    winner = min(eligible, key=lambda name:
                 (vllm if name == "vllm" else ollama)["p95_ms"]
                 + (vllm if name == "vllm" else ollama)["cost_per_1k"] * 8)
    return {"winner": winner, "quality_gap": quality_gap, "eligible": eligible}

# 只有同时过质量与可靠性门槛的服务才会进入成本比较
print(compare({"pass_rate": .98, "timeout_rate": 0, "p95_ms": 900, "cost_per_1k": .02},
              {"pass_rate": .96, "timeout_rate": 0, "p95_ms": 1400, "cost_per_1k": .01}))
```

#### Lv3｜准上线加固清单

- 配置隔离：模型路径、端口、API Key 和 GPU 配额由环境变量/K8s Secret 注入；压测数据不含真实用户文本。
- 可观测：采集 TTFT、TPOT、P50/P95、tokens/s、请求失败率、排队时间、显存与 GPU 利用率，Trace 按请求 ID 聚合。
- 稳定性：网关设置连接和生成总超时、并发上限、排队拒绝、重试退避；优雅停机等待在途流结束并释放显存缓存。
- 安全：推理端口只开内网，启用认证与租户限流；模型权重校验哈希并使用安全格式，提示词日志脱敏。
- 评测门禁：同一模型、量化级别、上下文长度和并发下比较质量、失败率、P95 与成本；达不到 SLA 不切换。
- 回滚：模型版本、量化文件、vLLM/SGLang 配置与路由权重版本化；灰度流量异常时切回旧实例并保留压测证据。

验收：① 任一次请求失败必须让基准显式失败；② 正确率不达标的服务即使更快也不能入选。  
简历示例：完成 16 并发本地推理对比，P95 延迟优化 38%，失败率控制在 0.3% 以下并形成成本模型。
## 附录 A：快速经验公式与纯 Python 显存估算脚本

- **权重显存粗估**：`GB ≈ 参数量(B) × 每参字节 × 1.15`（`FP16=2`，`FP8/INT8=1`，`INT4≈0.55`）。
- **KV Cache 粗估（标准库可跑）**：

```python
def kv_cache_gb(layers, kv_heads, head_dim, seq_len, batch, dtype_bytes=2):
    # 2 代表 K 与 V 两份矩阵
    bytes_total = 2 * layers * kv_heads * head_dim * seq_len * batch * dtype_bytes
    return bytes_total / (1024 ** 3)

# 示例：8B GQA (32层, 8 KV头, dim=128), 16并发, 16K上下文, FP16 vs FP8
print("FP16 KV (GB):", round(kv_cache_gb(32, 8, 128, 16384, 16, 2), 2))
print("FP8  KV (GB):", round(kv_cache_gb(32, 8, 128, 16384, 16, 1), 2))
```

*(预期输出：`FP16 KV (GB): 32.0`；`FP8 KV (GB): 16.0`。实际值还受 PagedAttention 块对齐影响)*

- **常用模型权重 + 单并发 8K KV 显存速查参考表（纯粗估，实际以实测为准）**：

| 模型规模（近似） | 量化格式 | 仅权重 × 1.15 | 常见适用显卡起步 |
| :--- | :--- | ---: | :--- |
| `7B / 8B` | `Q4_K_M / AWQ` | `~5.1 GB` | 8–12 GB（个人）/ 24 GB（并发） |
| `7B / 8B` | `FP8` | `~9.2 GB` | 16–24 GB |
| `14B` | `Q4_K_M / AWQ` | `~8.9 GB` | 16–24 GB |
| `32B` | `Q4_K_M / AWQ` | `~20.2 GB` | 24 GB（紧）/ 48 GB（稳） |
| `32B` | `FP8` | `~36.8 GB` | 48 GB（如 L40S）/ 80 GB |
| `70B / 72B` | `AWQ / INT4` | `~45.0 GB` | 2×48 GB 或 1×80 GB（并发受限） |
| `70B / 72B` | `FP8` | `~82.8 GB` | 2×80 GB（TP=2） |

- **常见 TP/PP 并行部署决策速查表**：

| 硬件拓扑 | 模型需求 | 推荐配置 | 核心风险 |
| :--- | :--- | :--- | :--- |
| 单卡 24GB（3090/4090） | 8B `FP8/AWQ`、14B `AWQ` | `TP=1` | 上下文开过大导致 KV Cache OOM |
| 双卡 24GB（PCIe 无 NVLink） | 32B `AWQ` | 先测 `TP=2` vs 单卡小模型 | 跨 PCIe AllReduce 通信拖慢 Decode |
| 单机 2–8× H100/A100 NVLink | 70B `FP8` / 巨型 MoE | `TP=2 / 4 / 8`（须整除 KV 头数） | 注意 `ipc: host` 共享内存与 NCCL 超时 |
| 跨机多节点 | 几百 B 级旗舰 MoE | 机内 `TP=8` + 机间 `PP`（或 EP） | 网络带宽与调度器尾延迟放大 |

### 附录：速查表与自查清单（合并）

#### 附录 B：配套衔接与常见 Bug / 事故排障清单

| 典型故障 | 根因 | 排查命令 / 手段 | 修复方案 |
| :--- | :--- | :--- | :--- |
| 外部扫描器白嫖 GPU | Ollama/vLLM 绑 `0.0.0.0` 或 Docker `-p 11434:11434` | `ss -tlnp` / 外网端口探测 | 绑 `127.0.0.1` + 反代鉴权 + 防火墙 |
| 流式输出卡死变整包返回 | Nginx 开启了默认 `proxy_buffering` | 抓包看响应是否按块到达 | 设 `proxy_buffering off; proxy_cache off;` |
| GPU 空转却持续高占用 | 客户端断连未取消上游推理 | 查网关日志与 `num_requests_running` | 透传 `is_disconnected()` 立即 Abort |
| SGLang/vLLM 缓存命中率为 0% | System Prompt 首部放时间戳/随机 ID | 查 `prefix_cache_hit_rate` | 静态放头、动态变量放 user 消息末尾 |
| `ollama` 吐字掉到 3 tok/s | 显存不足溢到 CPU 内存 | `ollama ps` 查 `PROCESSOR` | 换小一号模型或减 `num_ctx` |
| 并发一高延迟指数爆炸 | `gpu_cache_usage_perc` 逼近 100% 触发抢占 | 查 Prometheus 抢占与 KV 指标 | 限 `max-model-len`、开 FP8 KV、扩容 |

- 测评与防护衔接 → [《MCP/A2A 与 Agent 测评》](../mcp-a2a-agent-evals-course/MCP_A2A协议与AI_Agent测评工程_Evals_Tracing_Guardrails教程.html)
- 底层并行衔接 → [《GPU / CUDA / Triton》](../gpu-cuda-triton-infra/GPU并行计算_CUDA_Triton与分布式训练AI_Infra教程.html)

#### R3 定向补强 · local-llm-vllm-sglang-course

##### 反适用边界：什么时候不要用
- 本地部署不等于数据天然不出机器：遥测、崩溃上传、插件与下载模型仍可能外联，需要网络审计。 量化降到低比特不一定更快，解量化、KV 缓存和批次大小可能抵消收益；也不应先量化再找精度损失。
- 单人偶发使用一个 7B 模型改用 llama.cpp/Ollama 等面向本地推理的运行器更简单，多请求 GPU 吞吐才需要 vLLM/SGLang 一类服务化引擎。 长上下文会显著占用 KV 缓存，`max context` 不是免费额度；不要用同一端口无认证暴露给局域网。

##### 官方工具清单
- **vLLM / SGLang 官方文档与服务指标**：核对模型支持、并行参数、批次与 KV 缓存；版本变化快，以官方最新说明和锁文件为准。
- **GPU 厂商官方工具**：查看显存、利用率与温度，显存保留余量，避免 OOM 后反复重启。
- **模型仓库官方许可证与模型卡**：核对商用许可、训练数据限制和量化格式，不从不明镜像加载权重。
- **llama.cpp 官方工具或对应本地运行器**：用于单机小流量对照，测首 token、续写速度与内存。
- **压测客户端与 OpenTelemetry**：同时记录输入长度分布、输出长度、并发、拒绝率和延迟百分位，不能只报平均 tokens/s。

所有基准都用同一模型、精度与长度分布，报告失败率与内存峰值。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

1. 显存估算必须同时算清 **全部权重（含 MoE 全部专家）+ 并发 KV Cache + 10%–15% 运行缓冲**，按业务真实长度下调 `--max-model-len`。
2. 个人本地 `GGUF` 默认选 **`Q4_K_M`**；生产多并发服务按场景对比 **vLLM（开 prefix caching）与 SGLang（RadixAttention）**。
3. 严禁裸露 `11434 / 8000 / 30000` 公网端口，网关层必配鉴权、`max_tokens` 上限与客户端断连取消。

### 二、常见事故复盘与排查顺序

> 典型事故：Docker 映射裸露端口遭盗刷；忽略并发 KV Cache 导致长上下文高峰 OOM；仅用单流 `tok/s` 评估吞吐误判集群容量。排查顺序：① 防火墙封端口并验证外网不可达；② 对照 `nvidia-smi` / `ollama ps` / `gpu_cache_usage_perc` 定位瓶颈阶段；③ 用贴近真实分布的并发压测核验 TTFT/TPOT P95。

### 三、随身工具箱与组合口诀

- **压测与显存观测**：`vllm bench serve` / SGLang bench + `nvidia-smi dmon` / `nvtop` / `nvidia-smi topo -m`
- **监控与网关**：Prometheus + Grafana + DCGM Exporter + Nginx/APISIX/LiteLLM
- **轻量本地界面**：Ollama + Open WebUI（局域网严格隔离鉴权）

> **组合口诀**：核验权重来源与显存预算 → 单机用 Ollama，多并发用 vLLM/SGLang → 必测并发 TTFT P95 / TPOT P95 / 总吞吐 / 显存峰值。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`vLLM`** | vLLM | 高并发开源大模型推理引擎 |
| **`SGLang`** | Structured Generation Language | 主打高吞吐与结构化输出的大模型推理引擎 |
| **`Ollama`** | Ollama | 本地一行命令运行开源大模型的工具 |
| **`P95`** | 95th Percentile Latency | 95% 的请求都比它快，比平均值更能暴露卡顿 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`OOM`** | Out Of Memory | 内存溢出：程序吃光内存被系统强杀 |
| **`CUDA`** | Compute Unified Device Architecture | 英伟达显卡并行计算平台 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`RAG`** | Retrieval-Augmented Generation | 检索增强生成：先搜私域资料再让 AI 照着答，少瞎编 |
| **`PCIe`** | Peripheral Component Interconnect Express | 主板上的高速扩展通道，显卡和高速固态硬盘都插在这里 |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`P99`** | 99th Percentile Latency | 99% 的请求都比它快，专门抓最慢 1% 长尾延迟 |
| **`LoRA`** | Low-Rank Adaptation | 低秩微调：只改一小部分外挂参数，大幅省显存 |
| **`CLI`** | Command Line Interface | 命令行界面：在黑框/终端里敲指令操作电脑或工具 |


### 精通级毕业验收项目与交付标准（本地大模型部署与高并发推理服务：Ollama / vLLM / SGLang / 量化与压测）

- **综合实战任务**：完成一次从数据切分、基线模型、训练/对齐/量化到离线评测与显存吞吐记录的实验闭环。核心检验术语：`vLLM`、`SGLang`、`Ollama`、`P95`。
- **安全与边界红线**：优先 `.safetensors` 权重，拒跑来源不明 `.pkl/.ckpt`。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 给出可复现随机种子、基线对比与误差分析（不只是刷单一高分） | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 数据泄漏导致指标虚高，或忽略上线推理显存/P99 延迟约束 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |

## 专题精修：本地大模型推理与服务的关键判据与可复现验收

### 现行基线

- 以当前受支持 CUDA、Ollama、vLLM、SGLang 版本为准；Ollama 面向本地开发，生产高并发按吞吐与显存证据选型。

### 版本与高风险纠偏

- DeepSeek-R1 满血是 671B MoE、每 token 激活约 37B，不是 660B；1.5B/7B/14B/32B 蒸馏模型基于 Qwen/Llama 稠密基座，架构和资源需求不同。
- deepseek-r1:1.5b 的 Q4 约 1.1 GB，通常 2–4 GB 显存即可，甚至可 CPU 8 GB 内存运行；10–12 GB 显存适合更大的 7B/8B/14B 量化。
- WSL2 systemd 需 /etc/wsl.conf 中 [boot] systemd=true；systemd Environment 不展开 PATH=$PATH，要写明确路径。
- Ubuntu 24.04 Python 3.12 直接全局 pip 会遇 PEP 668；用 python3 -m venv 或 uv 建立环境。
- Ollama Python 参数是 client.chat(model=..., messages=[...])；多轮必须传 st.session_state['message']，客户端用 client 不是 clent。
- OpenAI SDK 连本地 Ollama 使用 base_url=http://localhost:11434/v1 且必须传 api_key='ollama' 占位，不写真实密钥。
- OLLAMA_MODELS 可把模型目录迁到容量充足的盘；Windows 修改后重启服务并核对新目录与下载日志。
- 1M tokens 约等于 150–170 万中文字符，价格与模型名以官方最新页面为准；不写死历史单价或 50–70 万这种错换算。

### 易混概念对照

| 易混概念 A | 易混概念 B | 核心区别 | 实战取舍 |
| :--- | :--- | :--- | :--- |
| Ollama | vLLM | Ollama 适合低门槛本地调用，vLLM 侧重连续批处理与高吞吐 | 本地原型与生产并发不能直接等价 |
| 满血 MoE | 蒸馏小模型 | 满血 R1 为 671B MoE 激活约 37B，小模型是稠密蒸馏产物 | 名字相同不等于同一参数架构 |
| venv | 全局 pip | venv 隔离项目依赖并规避 PEP 668，全局 pip 易破坏系统 Python | 服务部署固定锁文件与环境 |

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| MoE | Mixture of Experts | 参数总量与每 token 激活量不同 |
| Quantization | low-bit weight representation | 以更低位数存权重、降低显存 |
| WSL2 | Windows Subsystem for Linux 2 | 在 Windows 上运行 Linux 与 CUDA 环境 |
| systemd | Linux service manager | 托管 Ollama 后台服务 |
| OLLAMA_MODELS | model storage environment variable | 改变本地权重目录 |
| PEP 668 | externally managed environment | 阻止直接污染系统 Python |

### 最小验证命令

```bash
ollama --version
# 预期：输出当前 Ollama 版本
systemctl status ollama
# 预期：Linux/systemd 环境显示 active (running)
python3 -m venv .venv
# 预期：创建隔离虚拟环境并避免 PEP 668 冲突
```

### 操作顺序与通过证据

1. **显存预算**：先确认 GPU 架构、显存和量化等级，再选 1.5B/7B/14B 或生产服务 通过证据：nvidia-smi 与模型实际加载日志一致
2. **本地 API**：启动 Ollama，向 localhost:11434/v1 发送最小 chat 请求并传 api_key=ollama 通过证据：返回 JSON 且多轮 messages 含历史
3. **WSL 服务**：确认 /etc/wsl.conf 的 [boot] systemd=true，写明确 PATH 的服务单元 通过证据：wsl --shutdown 重启后 systemctl is-active ollama 为 active

### 结构、内存与执行链图解

#### 671B / 蒸馏

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 671B / 蒸馏                                                                    │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 671B MoE 保存大量专家参数                                               │
│                                       ▼                                        │
│ [处理] 每 token 仅激活 37B 子集                                                │
│                                       ▼                                        │
│ [处理] 蒸馏小模型是稠密基座训练                                                │
│                                       ▼                                        │
│ [输出] 显存估算看权重位数和运行时开销                                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 量化预算

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 量化预算                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 参数数量乘每参数位数                                                    │
│                                       ▼                                        │
│ [处理] Q4 权重约 0.5–0.65 byte/参数                                            │
│                                       ▼                                        │
│ [处理] 加 KV cache 与上下文缓冲                                                │
│                                       ▼                                        │
│ [输出] 用实际加载日志校准                                                      │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### WSL2 CUDA

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ WSL2 CUDA                                                                      │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Windows NVIDIA 驱动暴露 GPU                                             │
│                                       ▼                                        │
│ [处理] WSL2 内确认 CUDA 可见                                                   │
│                                       ▼                                        │
│ [处理] 磁盘解压 .tar.zst 或包管理安装                                          │
│                                       ▼                                        │
│ [输出] ollama serve 检查模型加载                                               │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### systemd 服务

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ systemd 服务                                                                   │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] wsl.conf 开启 systemd=true                                              │
│                                       ▼                                        │
│ [处理] 单元文件写绝对 PATH                                                     │
│                                       ▼                                        │
│ [处理] OLLAMA_MODELS 指定持久目录                                              │
│                                       ▼                                        │
│ [输出] systemctl enable/status 验证                                            │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 本地 API

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 本地 API                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Ollama 监听 127.0.0.1:11434                                             │
│                                       ▼                                        │
│ [处理] OpenAI 兼容路径 /v1                                                     │
│                                       ▼                                        │
│ [处理] 应用传 model 与 messages                                                │
│                                       ▼                                        │
│ [输出] Chatbox/Cherry Studio 连接测试                                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Python 会话

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Python 会话                                                                    │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 输入追加 user 消息                                                      │
│                                       ▼                                        │
│ [处理] client.chat 发送完整 messages                                           │
│                                       ▼                                        │
│ [处理] assistant 内容写回会话                                                  │
│                                       ▼                                        │
│ [输出] 显示或持久化状态                                                        │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 开发 / 生产

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 开发 / 生产                                                                    │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 开发机优先 Ollama                                                       │
│                                       ▼                                        │
│ [处理] 多并发比较 vLLM/SGLang                                                  │
│                                       ▼                                        │
│ [处理] 按模型架构测 TTFT/吞吐                                                  │
│                                       ▼                                        │
│ [输出] 结合显存和 SLA 灰度                                                     │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 模型路由

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 模型路由                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 模型别名映射实际权重                                                    │
│                                       ▼                                        │
│ [处理] 本地与远端网关分流                                                      │
│                                       ▼                                        │
│ [处理] 超时、重试与降级                                                        │
│                                       ▼                                        │
│ [输出] 用量和失败率监控                                                        │
└────────────────────────────────────────────────────────────────────────────────┘
```

### 真实报错与修复

- **TypeError: chat() got an unexpected keyword argument 'modle'**：改用 model= 与 messages=，核对 SDK 版本。
- **externally-managed-environment**：不要加破坏系统保护参数，创建 venv 或使用 uv。

> [!WARNING]
> **安全与合规边界**：不从第三方中转站发送密钥或隐私；服务默认只监听本机，远程访问加 TLS 与鉴权；模型权重核验来源，生产做好显存与并发保护。
