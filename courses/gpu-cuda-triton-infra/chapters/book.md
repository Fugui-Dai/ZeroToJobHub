# GPU 并行计算、CUDA / Triton 与分布式训练 AI Infra（20 课 + 2 附录）

> **官方权威文档直链**：[NVIDIA CUDA 文档](https://docs.nvidia.com/cuda/) · [OpenAI Triton 文档](https://triton-lang.org/main/index.html) · [PyTorch Distributed](https://pytorch.org/docs/stable/distributed.html) · [DeepSpeed 文档](https://www.deepspeed.ai/)
> *定位说明：本课帮你打通 **“大模型为什么这么吃显存和带宽？算子优化和分布式训练到底在干嘛？”** 的硬核底层视角（无独显也能完全读懂核心工程直觉！）。*

> **前置知识与本课定位**：请先具备 [《Python 基础》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html)、[《C 语言》](../c-zero-to-job/index.html)（概念）与 [《PyTorch 与 AI 工程化》](../pytorch-ai-engineering-course/PyTorch_RAG工程化_测评与本地推理部署教程.html)。

## 阶段一：GPU 硬件直觉与性能天花板（第 1–6 课）
### 第 1 课 `【核心必学】` CPU（几名院士）vs GPU（几千名小学生）
> **大白话类比**：**CPU** 像 8 位顶级数学院士，配着超大缓存和分支预测器，解复杂逻辑题单步飞快；**GPU** 则把芯片大部分面积省下来塞进**几千个简单算术小核心（加上专攻矩阵乘的 Tensor Core）**，解复杂 `if/else` 笨手笨脚，但同时算 100 万次加法乘法能把 CPU 按在地上摩擦！
- **编程思维转变**：写 GPU 代码不是优化“单线程跑多快”，而是把大任务拆成上万个互不依赖的小块，让所有核心同时开工！

### 第 2 课 `【核心必学】` 显存层级：`HBM`（大仓库） vs `SRAM`（手边草稿纸）
> **大白话类比**：显卡上 80GB 的 **`HBM` 主显存** 像城郊大仓库（容量大、但开车去拿一趟要几百个时钟周期）；计算核心旁只有几十 MB 的 **`SRAM / Shared Memory`** 像手边草稿纸（速度比 HBM 快 **10–20 倍**！）。
- **第一性能铁律**：在现代 GPU 上，**算术计算本身极快，真正耗时耗电的大头往往是把数据在 HBM 和计算单元之间来回搬运！**

### 第 3 课 `【核心必学】` **核心心法：Compute-Bound vs Memory-Bound（Roofline）**
用“算术强度（每搬 1 字节数据要做多少次乘加运算）”把所有 GPU 任务一刀切成两类：
| 阶段/任务 | 瓶颈类型 | 通俗解释 | 优化方向 |
| --- | --- | --- | --- |
| **大 Batch 训练 / Prefill 预填充** | **Compute-Bound（算力受限）** | 搬一次权重能并行算成千上万个 Token | 用 `BF16/FP8` Tensor Core、增大矩阵块尺寸 |
| **逐字生成 Decode / 逐元素算子** | **Memory-Bound（带宽受限）** | 每吐 1 个字要把几十 GB 权重全搬一遍 | **量化（INT4/FP8 减搬运量）+ 算子融合 + 连续批处理** |

### 第 4 课 `【核心必学】` 为什么“算子融合（Kernel Fusion）”提速巨猛？
- **未融合的蠢搬运**：连续执行 `x = a + b` → `y = rms_norm(x)` → `z = silu(y)` 三个独立 PyTorch 算子，GPU 要来回读写 HBM 显存 **6 趟**，95% 时间全花在等搬数据！
- **算子融合（Kernel Fusion）**：把三步合成 **1 个 CUDA/Triton Kernel**，数据只从 HBM 读进片上 SRAM 一次，一口气算完加、归一化、激活后再写回 HBM，吞吐立涨 **2–4 倍**！大名鼎鼎的 **`FlashAttention`** 核心秘诀也是分块放进 SRAM 避免写出巨型注意力矩阵！

### 第 5 课 `【核心必学】` 混合精度：`FP32` / `FP16` / `BF16` / `FP8`
- **为什么训练告别老式 `FP16` 全面转向 `BF16`**：`FP16` 指数位太短，最大值仅 `65504`，训练大模型动不动梯度上溢变 `NaN` 还得配繁琐的 Loss Scaling；**`BF16`（Brain Float 16）**保留了和 `FP32` 一样宽的指数动态范围，显存减半、速度翻倍、几乎从不溢出！
- **`FP8`**：新一代 GPU（Hopper/Blackwell 等）原生支持，进一步把大模型训练和推理吞吐推向新高度。

### 第 6 课 `【核心必学】` 显卡体检：`nvidia-smi`、`nvtop` 与真利用假利用
- **经典假象陷阱**：盯着 `nvidia-smi` 看到 `GPU-Util: 100%` 就以为显卡吃满了？大错特错！`GPU-Util` 只统计“过去一秒内有没有任意一个极小的 Kernel 在跑”，哪怕只有一个线程在空等通信或刷小算子它都报 100%！
- **看真指标**：用 `nvtop` 看功耗是否逼近 TDP 上限，用真实 **MFU（Model FLOPS Utilization，模型有效算力利用率）** 与 Profiler 轨迹抓出 CPU `DataLoader` 喂饭慢和通信空洞！

<details>
<summary>自测：为什么大模型在单用户逐字输出（Decode）阶段，提高显卡“核心算力”往往不如提高“显存带宽”提速明显？</summary>
Decode 阶段每吐 1 个字都要从显存完整读取一遍模型权重，计算量相对很小，属于典型的 Memory-Bound（显存带宽受限）任务。
</details>

## 阶段二：CUDA 与 Triton 算子直觉（第 7–11 课）
### 第 7 课 `【核心必学】` `CUDA` 执行模型：`Grid → Block → Thread → Warp (32)`
> **大白话类比**：把 CUDA 线程组织成军队编制——整个任务是一个 **`Grid`（军团）**，拆成上百个 **`Block`（连队，共享一块高速 Shared Memory）**，每个连队里每 **32 个士兵绑定为一个 `Warp`（排）** 齐步执行同一条指令！
- **Warp 分支发散坑**：如果一个 Warp 里 16 个线程走 `if`、16 个线程走 `else`，硬件只能先把前一半冻结、跑完后一半再反过来跑，算力直接腰斩！

### 第 8 课 `【核心必学】` 合并访存与 Shared Memory
- **合并访存（Coalesced Memory Access）**：当一个 Warp 里相邻的 32 个线程去读取内存中**连续相邻的地址**时，显存控制器能把 32 次请求合并成 1 次宽事务搬运；如果跨步乱跳访问，有效带宽直接暴跌 4–8 倍！
- **Shared Memory 分块复用**：做矩阵乘法时，先把小块 `A/B` 搬进 Block 内 Shared Memory，让连队里所有线程反复读取几十次，大幅减少去 HBM 大仓库跑腿的次数！

### 第 9 课 `【核心必学】` `Triton`：用类 Python 写出接近手写 CUDA 的高性能算子
- **为什么现代 AI Infra 工程师狂爱 `Triton`**：手写原生 CUDA C++ 需要亲自操心线程级同步、Bank Conflict 和寄存器分配，动辄写 300 行极易踩内存越界；**OpenAI Triton** 让你直接用 Python 语法按 **Block 分块（Tiling）** 思考，编译器自动帮你搞定合并访存与 Shared Memory 调度——30 行代码就能跑出接近手写 CUDA 的融合算子性能！

### 第 10 课 `【核心必学】` `torch.compile()` 免费提速按钮
- PyTorch 2.x 的杀手锏：在模型前加一行 `model = torch.compile(model)`，底层 `TorchDynamo + TorchInductor` 会把整段 Python 动态图捕获并自动生成融合后的 **Triton 算子代码**，省去海量 Python 解释器发射开销，常见模型几乎零改代码即可白嫖 **15%–40%** 提速（注意首次运行有编译预热耗时，且避免在 `forward` 里插入导致 Graph Break 的动态 Python 打印）。

### 第 11 课 `【核心必学】` 性能剖析：`PyTorch Profiler` 与 `Nsight Systems`
- **优化界第一铁律：先量再改（Measure, Don't Guess）！**
- 用 `torch.profiler` 或 NVIDIA **`nsys`（Nsight Systems）** 抓出 3 个训练步的时间轴（Chrome Tracing / Perfetto 查看）：一眼就能分辨时间到底浪费在 **CPU 数据加载空白洞（GPU 饿死）**、**大量细碎小 Kernel 发射延迟**、还是 **多卡 `AllReduce` 通信阻塞**！

## 阶段三：多卡分布式训练与集群工程（第 12–20 课）
### 第 12 课 `【核心必学】` 算清训练到底要多少显存？（远不止权重！）
很多新手以为 7B 模型 FP16 占 14GB，那 24GB 显卡就能全参微调——一跑立刻爆 `CUDA OOM`！看看混合精度 AdamW 全参训练的真实四大显存吞金兽（以参数量 `P` 计）：
| 组成部分 | 精度与字节数 | 7B 模型约占显存 |
| --- | --- | --- |
| 模型工作权重 | BF16 (`2P`) | ~14 GB |
| 反向梯度 | BF16/FP32 (`2P~4P`) | ~14–28 GB |
| **AdamW 优化器状态**（FP32 主副本 + 一/二阶动量） | FP32 (`12P`) | **~84 GB！** |
| **前向激活值（Activations）** | 随 Batch × 序列长度暴涨 | 几 GB 到几十 GB（靠 **Activation Checkpointing** 用重算换显存！） |

### 第 13 课 `【核心必学】` `DDP`（数据并行）与 `AllReduce` 同步梯度
- 当单卡塞得下完整模型，想靠 8 张卡把训练提速 8 倍时用 **`DDP`（DistributedDataParallel）**：每张卡放一份完整模型，各自切分不同的小 Batch 数据独立算前向/反向，算完梯度后通过 **`NCCL AllReduce`** 通信把 8 份梯度求和取平均，再同步更新参数（且能做到“边反向算后层梯度、边同步前层梯度”隐藏通信耗时！）。

### 第 14 课 `【核心必学】` `FSDP` / `ZeRO-1/2/3`：把状态切分到多张卡！
- **解决“单卡装不下优化器和大模型”的终极分片术**（DeepSpeed ZeRO 与 PyTorch FSDP 核心理念相通）：
  - **`ZeRO-1`**：只把最占空间的 **优化器状态** 切分摊到 8 张卡（通信几乎不增，显存直降约 4 倍！）；
  - **`ZeRO-2`**：连 **梯度** 也切分；
  - **`ZeRO-3 / FSDP FULL_SHARD`**：连 **模型参数本身** 也切分，算到哪一层再临时 `AllGather` 凑齐、算完立刻释放——让 8 张卡合力训下超大规模模型！

### 第 15 课 `【进阶精通】` 3D 并行直觉：`DP` / `TP`（张量并行）/ `PP`（流水线并行）
百亿/千亿参数大模型训练单靠一种并行不够，需要三维组合：
- **`DP`（数据并行）**：跨机横向扩展 Batch 吞吐；
- **`TP`（张量并行）**：把单层巨大矩阵乘法横竖劈开分到多卡并行算，**每层都要高频同步，必须限制在拥有高速 `NVLink` 的同一台 8 卡机内部！**
- **`PP`（流水线并行）**：把 80 层模型按“第 1–20 层放节点 1，第 21–40 层放节点 2...”接力切开（靠 Micro-Batch 切小流水线减少空等气泡 Bubble）。

### 第 16 课 `【核心必学】` 互连瓶颈：`PCIe` vs `NVLink` vs `InfiniBand / RoCE`
- **买顶级显卡配烂网线等于法拉利跑乡间土路！**
  - **机内卡间**：普通 `PCIe` 带宽有限（几十 GB/s），而 **`NVLink`** 可达数百 GB/s，是张量并行 TP 的命根子；
  - **跨机网络**：普通千兆/万兆 TCP 以太网延迟太高，大规模多机集群必须依赖支持 **RDMA（GPU 显存直连绕过 CPU 拷贝）** 的 **InfiniBand 或 RoCE v2** 高速网！

### 第 17 课 `【核心必学】` 容错与断点续训（Checkpointing）
- 单卡故障率看似极低，但放到千卡集群连跑 30 天，**几乎每天都会碰到掉卡、显存 ECC 报错或光模块闪断！**
- **工程防崩三件套**：1) 开训前跑 NCCL 通信压测与硬件健康巡检剔除病卡；2) 采用 **异步分层 Checkpointing**（先秒存到本机内存/NVMe，再后台刷对象存储，不卡住 GPU 训练）；3) 监控到掉卡自动隔离重调度并从最近快照续训！

### 第 18 课 `【核心必学】` 推理引擎优化：连续批处理与投机采样
把线上推理单价打下来的三大工程绝招：
1. **Continuous Batching（连续批处理）**：不用傻等一个 Batch 里最慢的长回答写完，只要有请求结束立刻无缝塞进新请求；
2. **Prefix Caching（前缀 KV 缓存复用）**：多轮对话或共享超长 System Prompt 时直接复用已算好的 KV Cache，首字延迟直降；
3. **Speculative Decoding（投机采样）**：让极快的小草稿模型一口气猜出 4–5 个词，大模型只用 **1 次前向验证** 批量拍板验收，数学上保证输出分布严格等价却提速 1.5–2.5 倍！

### 第 19 课 `【求职考证】` AI Infra 岗位图谱与准备重点
大模型算法卷到飞起，但 **AI Infra（底层基础设施）** 常年高薪缺人，主要分 4 个方向：
- **训练框架**（Megatron-LM / FSDP / DeepSpeed 并行与显存优化）；
- **推理引擎**（vLLM / SGLang / TensorRT-LLM 吞吐与低延迟调优）；
- **算子开发**（CUDA / Triton / 异构芯片算子融合）；
- **集群调度与运维**（Kubernetes / Slurm + RDMA 网络与故障自愈）。
底层内功永远是：**扎实的 C++/Python + Linux 操作系统与网络 + 性能 Profiling 实战案例**！

### 第 20 课 `【通关实战】` 用纸笔算清“某 7B 模型全参训练 vs QLoRA 微调”显存账单
亲手列一张显存预算表，彻底摆脱“盲目买卡/租卡”：
1. **纯推理（FP16/BF16）**：`7B × 2B ≈ 14 GB` + KV Cache（单张 24GB 消费卡轻松跑）；
2. **全参数 AdamW 微调**：权重 `14 GB` + 梯度 `14 GB` + 优化器状态 `84 GB` + 激活值 `10–30 GB` ≈ **`120–140 GB+`**（单张 80GB 显卡都装不下，必须多卡 FSDP/ZeRO！）；
3. **QLoRA（4-bit 基座 + BF16 LoRA 旁路）**：基座仅 `~4 GB` + 微小 LoRA 梯度/优化器 `< 1 GB` + 激活值（配梯度检查点）≈ **`8–14 GB`**，单张 16GB/24GB 显卡稳稳拿下！

<details>
<summary>自测：为什么单卡 24GB 显存跑 7B 模型推理很轻松，但做“7B 全参数 AdamW 训练”却立刻爆显存 OOM？</summary>
训练除了模型参数外，还必须同时保存 FP32 主权重备份、梯度、AdamW 优化器一阶/二阶状态以及前向激活值，总显存往往是纯推理权重的数倍以上。
</details>

## 附录
### 附录 A AI Infra 核心缩写速查
- **`HBM / SRAM`**：高带宽主显存 / 极快片上缓存；**`MFU`**：模型算力利用率；**`DDP / FSDP`**：数据并行 / 全分片数据并行；**`TP / PP`**：张量并行 / 流水线并行；**`NCCL`**：NVIDIA 多卡通信库。

### 附录 B 5 大性能排障坑点
1. 只看 `GPU-Util` 不看 `MFU` 与 DataLoader 等待时间。
2. 没先用 Profiler 定位瓶颈就瞎改算子。
3. 跨低速 PCIe/普通以太网硬开高通信张量并行（TP）。
4. 大规模训练不做异步 Checkpoint 与掉卡自动拉起。
5. 忽略激活值显存与长文本 `KV Cache` 线性爆炸。

## 附录 C：PyTorch / Triton / CUDA 核心性能核验代码

### 1. PyTorch 准确测 GPU 耗时铁律（必须 `torch.cuda.synchronize()`！）
```python
import time, torch

x = torch.randn(4096, 4096, device="cuda", dtype=torch.bfloat16)
_ = x @ x  # 预热 Warmup！消除首次编译/CUDA Context 启动误差
torch.cuda.synchronize()
t0 = time.perf_counter()
y = x @ x
torch.cuda.synchronize() # 忘记这一行测到的只是异步下发耗时（严重偏小）！
print(f"elapsed={(time.perf_counter() - t0) * 1000:.3f} ms")
```

### 2. 最小 Triton 向量加法 Kernel 骨架（感受 GPU 分块并行）
```python
import triton, triton.language as tl

@triton.jit
def add_kernel(x_ptr, y_ptr, out_ptr, n, BLOCK: tl.constexpr):
    pid = tl.program_id(0)
    offs = pid * BLOCK + tl.arange(0, BLOCK)
    mask = offs < n
    x = tl.load(x_ptr + offs, mask=mask)
    y = tl.load(y_ptr + offs, mask=mask)
    tl.store(out_ptr + offs, x + y, mask=mask)
```
> **⚠️ 诊断铁律**：如果 `nvidia-smi` 利用率长期低于 30%，先怀疑 **DataLoader CPU 解码阻塞 / 小 Batch 发射开销**，而非立刻花钱买更大显卡！

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 在 PyTorch 里测 GPU 时间**绝不能忘加 `torch.cuda.synchronize()` 且先 Warmup 预热**，否则测到的只是 CPU 扔指令的假耗时（差 100 倍！）。
2. 先用 `Nsight` / `PyTorch Profiler` 看清自己是 **算力瓶颈（Compute-bound）还是显存带宽瓶颈（Memory-bound）**——80% 小算子全慢在带宽来回搬数据，靠 **算子融合（Triton）** 立竿见影！
3. 多卡分布式训练卡死无报错？先设 `NCCL_DEBUG=INFO` 与检查防火墙/共享内存 `/dev/shm`（Docker 默认 64MB 必爆！启动加 `--shm-size=16g`！）。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：GPU 利用率 100% 却全卡在主机 CPU 数据搬运（DataLoader 瓶颈）或小核启动开销、Triton/CUDA 忘记边界掩码 `mask` 越界静默踩坏显存、多卡通信卡死 NCCL。救火顺序：① 立刻用 `nvidia-smi` + Nsight Systems / PyTorch Profiler 分清是算力受限、带宽受限还是 CPU 饿死 GPU；② 核验线程块边界 mask；③ 多卡设 `NCCL_DEBUG=INFO` 抓阻塞rank。

### 三、随身工具箱与老手组合口诀
- NVIDIA Nsight Systems / Compute（透视 Kernel 启动空洞与带宽利用）
- nvtop / nvidia-smi dmon（终端实时监控多卡算力/显存/功耗）
- Triton（用 Python 快速写融合 GPU Kernel，效率吊打新手手撸 CUDA）

> **组合用法口诀**：优化铁律：先 Profiling 算清算术强度（Roofline），再决定融合算子或调精度 → Kernel 开发先用小尺寸跟 FP32 参考结果比对最大误差 → 监控 PCIe/NVLink 与显存碎片。

### 四、「一招验真」带徒弟自检
- **通关动作**：写出一个极简向量相加 Triton/CUDA 核函数，故意传入非 2 的整数次幂长度（如 `N=1003`），验证带 `mask` 时输出误差为 0 且不越界崩溃。
