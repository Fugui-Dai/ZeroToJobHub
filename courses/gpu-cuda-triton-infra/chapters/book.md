# GPU 并行计算、CUDA / Triton 与分布式训练 AI Infra（20 课 + 3 附录）


> **前置知识与本课定位**：请先具备 [《Python 基础》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html)、[《C 语言》](../c-zero-to-job/index.html)（概念）与 [《PyTorch 与 AI 工程化》](../pytorch-ai-engineering-course/PyTorch_RAG工程化_测评与本地推理部署教程.html)。本教材覆盖从单卡显存模型、CUDA / Triton 算子融合到多卡 DDP / FSDP 分布式训练与推理引擎调优的完整工程链路；软件版本、显卡算力指标与依赖参数以 NVIDIA / PyTorch 官方最新文档为准。

## 地基准备：目录结构、工具链与核心术语表

### 典型算子与分布式训练工程目录树

```text
ai-infra-lab/
├── pyproject.toml              # 依赖锁（torch / triton / transformers）
├── configs/
│   ├── fsdp_7b.yaml            # 多卡分片策略与混合精度配置
│   └── ds_zero2.json           # DeepSpeed ZeRO 配置
├── kernels/
│   ├── vec_add.cu              # 原生 CUDA C 示例
│   ├── vec_add_triton.py       # Triton 分块向量加与融合算子
│   └── bench_roofline.py       # Warmup + synchronize 基准脚本
├── train/
│   ├── ddp_train.py            # torchrun 启动的数据并行训练入口
│   └── checkpoint_async.py     # 异步快照与断点续训模块
├── profiles/                   # nsys-rep / torch.profiler json 轨迹目录（加入 .gitignore）
└── scripts/
    └── health_check.sh         # 开训前 NCCL / ECC / 显存健康巡检脚本
```

### 主流开发工具、IDE 与性能剖析器

| 工具 | 适用场景 | 推荐用法 |
| --- | --- | --- |
| **VS Code**（Python / C++ / Jupyter / Remote-SSH 扩展） | 远程连接 Linux GPU 服务器写 Triton/PyTorch/CUDA | 通过 Remote-SSH 直连训练机，禁止用系统记事本改代码 |
| **PyCharm** | 本地调试复杂 Python 训练框架与依赖管理 | 配合远程解释器映射 conda/uv 环境 |
| **Nsight Systems (`nsys`)** | 查看 CPU 线程、GPU Kernel、NCCL 通信全景时间轴 | 抓取 3–5 个训练步定位空洞与通信阻塞 |
| **Nsight Compute (`ncu`)** | 剖析单个 CUDA/Triton Kernel 的带宽、寄存器与 Warp 效率 | 只对热点 Kernel 抓指标，避免全模型采集过慢 |
| **`nvtop` / `nvidia-smi dmon`** | 终端实时盯多卡显存、功耗、温度、PCIe/NVLink 吞吐 | SSH 多屏并排监控训练健康状态 |

### 核心术语对照表

| 术语 | 大白话定义 | 工程关注指标 |
| --- | --- | --- |
| **SM（Streaming Multiprocessor）** | GPU 内部的独立“车间”，包含算术核心、Tensor Core、调度器与 SRAM | SM 占用率（Occupancy） |
| **HBM（High Bandwidth Memory）** | 显卡主显存，容量大（如 24GB/80GB）但访问延迟达数百周期 | 显存带宽利用率（GB/s） |
| **SRAM / Shared Memory** | SM 片上高速小缓存，容量 KB–MB 级，带宽远高于 HBM | 片上数据复用率、Bank Conflict |
| **Kernel** | 一次由 CPU 发起、在 GPU 上成千上万线程并行执行的函数 | 启动开销（Launch Overhead）与时长 |
| **算术强度（Arithmetic Intensity）** | 每从 HBM 搬运 1 字节数据所执行的浮点运算次数（FLOPs/Byte） | 对比硬件拐点判断瓶颈类型 |
| **MFU（Model FLOPS Utilization）** | 模型实际有效算力 ÷ 显卡标称峰值算力 | 大模型训练真实效率口径 |
| **NCCL** | NVIDIA 多卡/多机集合通信库（AllReduce、AllGather 等） | 通信带宽与等待气泡时间 |
| **RDMA（IB / RoCE v2）** | 跨机网卡直读远端显存/内存，绕过 CPU 多次拷贝 | 跨机延迟与尾延迟 |

---

## 阶段一：GPU 硬件架构与性能瓶颈（第 1–6 课）

### 第 1 课 `【核心必学】` CPU（几名院士）vs GPU（几千名小学生）

- **本质差异**：CPU 把大量晶体管面积花在大缓存、乱序执行和复杂分支预测上，适合处理低延迟、强逻辑依赖的串行任务；GPU 缩减单个控制单元面积，塞入成千上万个简单算术单元（CUDA Core）和专攻矩阵乘加的 Tensor Core，适合大规模数据并行（SIMD/SIMT）运算。
- **编程思维转变**：CPU 优化关心“单线程如何少走弯路”；GPU 优化关心“能否把任务拆成上万个相互独立的小块，喂饱所有 SM，并避免线程互相等待”。

```text
CPU（少核强逻辑）                    GPU（多核高吞吐）
┌─────────────────────────┐          ┌───┬───┬───┬───┬───┬───┬───┬───┐
│  大 L2/L3 缓存 & 分支预测 │          │SM0│SM1│SM2│SM3│SM4│SM5│...│SMN│
├──────────┬──────────────┤          ├───┴───┴───┴───┴───┴───┴───┴───┤
│ ALU  ALU │  控制单元     │          │        片上共享 L2 缓存        │
└──────────┴──────────────┘          ├───────────────────────────────┤
                                     │     HBM 主显存（容量大、延迟高） │
                                     └───────────────────────────────┘
```

- **主机端与设备端异步执行**：PyTorch 调用 GPU 算子时，CPU 只是把指令压入 CUDA Stream 队列后立刻返回，GPU 在后台排队执行。计时和调试异常必须显式同步。

> **主流开发工具 / IDE**：推荐使用 **PyCharm** 或 **VS Code（Python / Jupyter 扩展）**，搭配 Linux 远程 SSH 连接 GPU 节点，勿用系统记事本编写代码。

- **典型错误 vs 正确做法**：

| 典型错误 | 正确做法 |
| --- | --- |
| 在 Python `for` 循环里逐元素读取 `.item()` 到 CPU 判断 | 全程保持 Tensor 在 GPU 上做向量化切片、掩码与归约 |
| 每次小矩阵运算都 `.cpu().numpy()` 转回主机 | 仅在日志采样或最终落盘阶段同步回 CPU |

### 第 2 课 `【核心必学】` 显存层级：`HBM`（大仓库） vs `SRAM`（手边草稿纸）

显存体系呈金字塔结构，越靠近计算单元速度越快、容量越小：

```text
[寄存器 Register]      每线程独享，延迟 ~1 周期，容量极小
       ▲
[Shared Memory / L1]   单 Block 共享（SRAM），速度比 HBM 快约 10–20 倍
       ▲
[L2 Cache]             全芯片 SM 共享，几十 MB 级
       ▲
[HBM 主显存]           数十 GB 级（如 24GB/80GB），延迟数百周期
       ▲
[主机内存 CPU RAM]      经 PCIe 总线通信，带宽比 HBM 低一个数量级
```

- **第一性能铁律**：现代 GPU 的算术吞吐极高，多数常规算子真正耗时耗电的环节是**数据在 HBM 与 SM 之间的反复搬运**。
- **典型错误 vs 正确做法**：

| 典型错误 | 正确做法 |
| --- | --- |
| 中间结果反复写回 HBM，再被下一个算子立刻读回 | 通过算子融合或分块（Tiling）把中间结果留在寄存器/SRAM 中 |
| 把超大规模词表、缓存无上限常驻 HBM 导致碎片 OOM | 预估峰值显存，按需 `pin_memory=True` 异步主机→显卡传输 |

### 第 3 课 `【核心必学】` 核心心法：Compute-Bound vs Memory-Bound（Roofline）

用**算术强度（Arithmetic Intensity = FLOPs / Bytes）**对照硬件的**算力-带宽拐点（Ridge Point = 峰值 FLOPs / 显存带宽）**，即可定量判断瓶颈：

| 阶段/任务 | 瓶颈类型 | 通俗解释 | 优化方向 |
| --- | --- | --- | --- |
| **大 Batch 训练 / Prefill 预填充** | **Compute-Bound（算力受限）** | 搬一次权重能并行算成千上万个 Token | 用 `BF16/FP8` Tensor Core、对齐矩阵维度至 8/16 的倍数 |
| **逐字生成 Decode / 逐元素算子** | **Memory-Bound（带宽受限）** | 每吐 1 个字要把几十 GB 权重完整搬一遍 | 量化（INT4/FP8 减搬运量）、算子融合、连续批处理 |

- **可核验 Python 估算脚本**：

```python
def roofline_check(flops: float, bytes_moved: float, peak_tflops: float, bw_gbps: float) -> str:
    ai = flops / bytes_moved                       # 算术强度 FLOPs/Byte
    ridge = (peak_tflops * 1e12) / (bw_gbps * 1e9) # 硬件拐点 FLOPs/Byte
    kind = "Compute-Bound" if ai >= ridge else "Memory-Bound"
    return f"AI={ai:.2f}, ridge={ridge:.2f} -> {kind}"

# 示例：某 7B 模型 BF16 逐字 Decode（Batch=1）：权重搬运约 14GB，算力约 14G FLOPs
print(roofline_check(flops=14e9, bytes_moved=14e9, peak_tflops=312, bw_gbps=2000))
# 输出 AI=1.00, ridge=156.00 -> Memory-Bound
```

> 注：以上峰值 TFLOPS 与带宽仅作示例代入，具体型号参数以 NVIDIA 官方白皮书为准。

### 第 4 课 `【核心必学】` 为什么“算子融合（Kernel Fusion）”提速显著

- **未融合路径**：依次执行 `x = a + b`、`y = rms_norm(x)`、`z = silu(y)` 三个独立 PyTorch 算子时，GPU 需要执行 **3 次 Kernel 启动**并往返 HBM 读写 **6 趟**（读 `a,b` 写 `x`；读 `x` 写 `y`；读 `y` 写 `z`）。对于逐元素与归约操作，时间几乎全消耗在访存等待上。
- **融合路径**：合并为 1 个 CUDA/Triton Kernel 后，数据仅从 HBM 读入片上寄存器/SRAM **1 次**，连续完成相加、归一化、激活后写回 HBM **1 次**，访存量直降约 2/3。
- **`FlashAttention` 核心思想**：常规 Attention 会构造 `N × N` 的巨型注意力分数矩阵并写回 HBM，长序列显存与带宽双双爆炸；FlashAttention 通过对 `Q, K, V` 分块（Tiling）与在线 Softmax（Online Softmax），全程把中间矩阵留在 SRAM 中计算，显存复杂度从 `O(N²)` 降至 `O(N)`。

- **典型错误 vs 正确做法**：

| 典型错误 | 正确做法 |
| --- | --- |
| 在推理热路径里手写多行 Python 逐元素组合算子 | 使用 `torch.compile`、PyTorch 2.x SDPA 或自定义 Triton 融合算子 |
| 盲目追求“把所有层塞进一个超大 Kernel” | 只融合 Memory-Bound 相邻算子，防止寄存器溢出（Register Spilling） |

### 第 5 课 `【核心必学】` 混合精度：`FP32` / `FP16` / `BF16` / `FP8`

不同浮点格式的区别在于**指数位（决定数值范围）**与**尾数位（决定小数精度）**：

| 精度 | 符号/指数/尾数 | 最大可表示值 | 典型用途 | 主要风险 |
| --- | --- | --- | --- | --- |
| `FP32` | 1 / 8 / 23 | ~3.4e38 | 主权重（Master Weights）、累加器 | 显存与带宽占用最高 |
| `FP16` | 1 / 5 / 10 | `65504` | 旧款显卡推理/训练 | 梯度易上溢成 `NaN`，需 Loss Scaling |
| `BF16` | 1 / 8 / 7 | ~3.4e38 | 现代大模型训练与推理主流 | 小数精度略粗，累加仍建议 `FP32` |
| `FP8` | E4M3 / E5M2 | ~448 / ~57344 | 新一代架构高吞吐训练/推理 | 需按通道/张量动态缩放，硬件支持视架构而定 |

- **PyTorch 规范开启方式**：

```python
import torch

with torch.amp.autocast(device_type="cuda", dtype=torch.bfloat16):
    logits = model(input_ids)
    loss = criterion(logits, labels)
loss.backward()
```

- **注意事项**：涉及 Softmax、LayerNorm/RMSNorm、损失函数累加时，内部保持 `FP32` 累加可避免精度漂移；使用 `BF16` 前先用 `torch.cuda.is_bf16_supported()` 核验硬件支持。

### 第 6 课 `【核心必学】` 显卡体检：`nvidia-smi`、`nvtop` 与真利用假利用

- **`GPU-Util` 的统计口径陷阱**：`nvidia-smi` 的 `GPU-Util` 仅统计“过去采样周期内，是否有至少一个 Kernel 正在占用 GPU”。即便只有 1 个线程在空等通信、或者频繁发射极小算子，该数值也可能显示 100%。
- **正确体检组合**：

```bash
# 1. 每 1 秒采样显存、SM 利用率、功耗、PCIe/NVLink
nvidia-smi dmon -s pucvmt -d 1

# 2. 查看多卡拓扑（确认是 NVLink 还是 PCIe/SYS）
nvidia-smi topo -m

# 3. 排查孤儿进程占用显存
nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv
```

- **真实指标 MFU 计算**：

```text
MFU = (单步模型理论 FLOPs / 单步真实耗时秒数) / 显卡理论峰值 FLOPs
注：Dense Decoder 训练单 token 理论 FLOPs 近似 6 * 参数量 N（前向 2N + 反向 4N）
```

若 `GPU-Util` 很高但功耗远低于 TDP 上限、且 MFU 长期偏低，说明任务正受限于**访存带宽、细碎小 Kernel 发射、CPU `DataLoader` 阻塞或通信等待**。

---

## 阶段二：CUDA 与 Triton 算子直觉（第 7–11 课）

### 第 7 课 `【核心必学】` `CUDA` 执行模型：`Grid → Block → Thread → Warp (32)`

CUDA 用三级层级组织并行线程，硬件再按 32 线程一组调度执行：

```text
Grid（整个核函数任务）
 ├── Block 0（分配到某一个 SM，共享一块 Shared Memory）
 │    ├── Warp 0（线程 0..31，SIMT 锁步执行）
 │    ├── Warp 1（线程 32..63）
 │    └── ...
 └── Block 1 ...
```

- **Warp 分支发散（Warp Divergence）**：同一个 Warp 内的 32 个线程若部分满足 `if`、部分走 `else`，硬件只能串行执行两个分支并屏蔽非活跃线程，吞吐直接下降。跨 Block 或跨整个 Warp 的统一分支不会造成发散。
- **最小 CUDA C 向量加法示例（`vec_add.cu`）**：

```cuda
#include <cuda_runtime.h>

__global__ void vec_add_kernel(const float* x, const float* y, float* out, int n) {
    int idx = blockIdx.x * blockDim.x + threadIdx.x;
    if (idx < n) {  // 边界保护：防止总线程数超过数组长度 n 造成越界踩显存
        out[idx] = x[idx] + y[idx];
    }
}

void launch_vec_add(const float* x, const float* y, float* out, int n) {
    int threads = 256;
    int blocks = (n + threads - 1) / threads; // 向上取整覆盖尾部元素
    vec_add_kernel<<<blocks, threads>>>(x, y, out, n);
}
```

- **典型错误 vs 正确做法**：

| 典型错误 | 正确做法 |
| --- | --- |
| 漏写 `if (idx < n)`，认为 `n` 一定是 `256` 的整数倍 | 所有 Kernel 入口统一加边界检查，并用非整除长度（如 `n=100003`）验证 |
| 核函数启动后不检查异步错误 | 调试期检查 `cudaGetLastError()` 与 `cudaDeviceSynchronize()` 返回值 |

### 第 8 课 `【核心必学】` 合并访存与 Shared Memory

- **合并访存（Coalesced Access）**：同一个 Warp 内相邻的 32 个线程读取**连续且对齐**的显存地址时，控制器会将请求合并为少量宽事务（如 128 字节缓存行）；跨步（Strided）或随机地址访问会触发大量无用字节搬运，有效带宽明显下跌。

```text
合并访存（优）：T0->[0] T1->[1] T2->[2] ... T31->[31]  ==> 1 次连续宽事务
跨步访存（差）：T0->[0] T1->[32] T2->[64] ...          ==> 多趟分散事务，浪费带宽
```

- **Shared Memory 分块复用（Tiled Matrix Multiply 思路）**：矩阵乘法 `C = A × B` 若每个线程直接从 HBM 读取整行整列，同一元素会被重复搬运 `N` 次；按 `TILE=16/32` 先由整个 Block 协作加载小块进 `__shared__`，同步 `__syncthreads()` 后反复在片上累加，再滑向下一块，显著降低 HBM 压力。
- **Bank Conflict 概念**：Shared Memory 通常分为 32 个 Bank；若同一 Warp 内多个线程同时访问同一 Bank 的**不同地址**，访问会被串行化。常见缓解手段是给二维共享内存数组多加一列 Padding（如 `__shared__ float tile[32][33]`）。
- **分块矩阵乘法 CUDA C 骨架（`matmul_tiled.cu`）**：

```cuda
#define TILE 16

__global__ void matmul_tiled(const float* A, const float* B, float* C, int M, int N, int K) {
    __shared__ float As[TILE][TILE + 1]; // +1 列避免 Shared Memory Bank Conflict
    __shared__ float Bs[TILE][TILE + 1];

    int row = blockIdx.y * TILE + threadIdx.y;
    int col = blockIdx.x * TILE + threadIdx.x;
    float acc = 0.0f;

    for (int t = 0; t < (K + TILE - 1) / TILE; ++t) {
        int a_col = t * TILE + threadIdx.x;
        int b_row = t * TILE + threadIdx.y;
        As[threadIdx.y][threadIdx.x] = (row < M && a_col < K) ? A[row * K + a_col] : 0.0f;
        Bs[threadIdx.y][threadIdx.x] = (b_row < K && col < N) ? B[b_row * N + col] : 0.0f;
        __syncthreads(); // 等待本 Block 内全部线程搬运完毕

        #pragma unroll
        for (int k = 0; k < TILE; ++k) {
            acc += As[threadIdx.y][k] * Bs[k][threadIdx.x];
        }
        __syncthreads(); // 防止下一轮搬运覆盖仍在读取的旧 tile
    }
    if (row < M && col < N) {
        C[row * N + col] = acc;
    }
}
```

两次 `__syncthreads()` 缺一不可：第一次保证计算前数据已就位，第二次保证下一轮覆盖前旧数据已算完。

### 第 9 课 `【核心必学】` `Triton`：用类 Python 写出接近手写 CUDA 的高性能算子

手写原生 CUDA C++ 需要手动管理线程索引、共享内存分配、同步屏障与 Bank Conflict。**OpenAI Triton** 将编程粒度提升到 **Block（分块张量）** 级别，编译器自动完成合并访存、向量化与寄存器调度，适合快速实现融合算子。

- **融合 `SiLU(a + b)` 实用 Triton Kernel 示例**：

```python
import torch
import triton
import triton.language as tl

@triton.jit
def fused_add_silu_kernel(a_ptr, b_ptr, out_ptr, n_elements, BLOCK: tl.constexpr):
    pid = tl.program_id(axis=0)
    offs = pid * BLOCK + tl.arange(0, BLOCK)
    mask = offs < n_elements
    a = tl.load(a_ptr + offs, mask=mask, other=0.0).to(tl.float32)
    b = tl.load(b_ptr + offs, mask=mask, other=0.0).to(tl.float32)
    x = a + b
    y = x * tl.sigmoid(x)
    tl.store(out_ptr + offs, y, mask=mask)

def fused_add_silu(a: torch.Tensor, b: torch.Tensor) -> torch.Tensor:
    assert a.is_cuda and b.is_cuda and a.shape == b.shape
    a, b = a.contiguous(), b.contiguous()
    out = torch.empty_like(a)
    n = a.numel()
    BLOCK = 1024
    grid = (triton.cdiv(n, BLOCK),)
    fused_add_silu_kernel[grid](a, b, out, n, BLOCK=BLOCK)
    return out
```

- **精度核验要点**：每次编写或修改 Triton Kernel 后，必须与 `FP32` 参考实现在随机输入与**非整除边界尺寸**上比对最大绝对误差（如 `torch.testing.assert_close(out, ref, rtol=1e-3, atol=1e-3)`），并检查是否传入非连续张量导致内存语义错误。

### 第 10 课 `【核心必学】` `torch.compile()` 免费提速按钮

`torch.compile(model)` 底层由 **TorchDynamo**（捕获 Python 字节码计算图）与 **TorchInductor**（自动生成融合 Triton/C++ 代码）组成。

```python
import torch

compiled = torch.compile(model, mode="default")  # 或 "reduce-overhead"（启用 CUDA Graph）
# 前 1~2 次执行包含图捕获与编译预热，线上服务需在接收流量前先完成 Warmup
```

| 参数/陷阱 | 说明与排查方式 |
| --- | --- |
| **Graph Break（图断裂）** | `forward` 内出现 `print`、`.item()`、第三方非纯张量库会打断图并回退到 eager 模式 |
| **动态形状反复重编译** | 变长输入建议加 `dynamic=True` 或将序列长度按桶对齐（如 128/256/512） |
| **诊断环境变量** | `TORCH_LOGS="graph_breaks,recompiles"` 打印断裂与重编译原因 |
| **安全注意** | 禁用或严格限制未知来源的动态形状请求触发无限编译，防止服务端 CPU 耗尽 |

### 第 11 课 `【核心必学】` 性能剖析：`PyTorch Profiler` 与 `Nsight Systems`

性能调优遵循单一原则：**先采集基线轨迹，再针对性改动，改动后复测对比**。

- **1. PyTorch Profiler 抓取 3 个稳态训练步**：

```python
import torch
from torch.profiler import profile, ProfilerActivity, schedule

sched = schedule(wait=2, warmup=2, active=3, repeat=1)
with profile(
    activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA],
    schedule=sched,
    record_shapes=True,
    profile_memory=True,
) as prof:
    for step, batch in enumerate(loader):
        if step >= 7:
            break
        train_step(batch)
        prof.step()

print(prof.key_averages().table(sort_by="cuda_time_total", row_limit=15))
prof.export_chrome_trace("profiles/trace.json")  # 用 Perfetto (ui.perfetto.dev) 离线打开
```

- **2. Nsight Systems (`nsys`) 抓多卡训练全景**：

```bash
nsys profile -t cuda,nvtx,osrt,cudnn,cublas \
  --output=profiles/ddp_step \
  --force-overwrite=true \
  torchrun --nproc_per_node=4 train/ddp_train.py
```

- **时间轴 3 秒读图法**：
  1. GPU 行出现大段**空白无 Kernel** → CPU `DataLoader` 解码慢或 Python 调度瓶颈（增加 `num_workers`、`pin_memory=True`、预取）；
  2. GPU 行密密麻麻极短小条（微秒级）→ 细碎算子启动开销（用 `torch.compile` 或融合算子）；
  3. 反向末尾或每层间出现长条 **`ncclKernel_AllReduce`** → 通信带宽受限或未启用梯度通信重叠。

---

## 阶段三：多卡分布式训练与集群工程（第 12–20 课）

### 第 12 课 `【核心必学】` 算清训练到底要多少显存（远不止权重）

以参数量 `P`（单位：十亿 B，1B 约 1e9 参数）做混合精度 **AdamW 全参训练** 估算：

| 组成部分 | 存储精度与公式 | 7B 模型约占显存 |
| --- | --- | --- |
| 模型工作权重 | BF16 (`2P` 字节) | ~14 GB |
| 反向梯度 | BF16/FP32 (`2P~4P` 字节) | ~14–28 GB |
| **AdamW 优化器状态**（FP32 主权重 + m + v） | FP32 (`12P` 字节) | **~84 GB** |
| **前向激活值（Activations）** | 随 `Batch × SeqLen × Hidden × Layers` 增长 | 数 GB 至数十 GB |
| **CUDA Context 与显存碎片** | 运行时保留 | ~1–4 GB |

- **激活值省显存手段**：开启 **Activation Checkpointing（梯度检查点）** 后，前向只保存每层/每几层的边界激活，反向用到中间结果时重新计算一次，以约 25%–33% 的额外计算时间换取激活显存大幅下降。

### 第 13 课 `【核心必学】` `DDP`（数据并行）与 `AllReduce` 同步梯度

单卡能放下完整模型但吞吐不足时使用 `DDP`：每张卡保存完整副本并切分不同小 Batch，反向计算时按桶（Bucket）通过 **NCCL Ring-AllReduce** 边算边同步平均梯度。

```text
GPU0 [梯度 g0] ──► AllReduce (求和/N) ──► GPU0 [平均梯度 ḡ]
GPU1 [梯度 g1] ──►      (Ring 环状)   ──► GPU1 [平均梯度 ḡ]
GPU2 [梯度 g2] ──►  与反向计算重叠隐藏 ──► GPU2 [平均梯度 ḡ]
GPU3 [梯度 g3] ──►                    ──► GPU3 [平均梯度 ḡ]
```

- **标准 `torchrun` 启动模板**：

```python
# train/ddp_train.py
import os, torch
import torch.distributed as dist
from torch.nn.parallel import DistributedDataParallel as DDP

def main():
    dist.init_process_group(backend="nccl")
    local_rank = int(os.environ["LOCAL_RANK"])
    torch.cuda.set_device(local_rank)

    model = build_model().to(local_rank)
    model = DDP(model, device_ids=[local_rank])
    # 配合 DistributedSampler，每个 epoch 前调用 sampler.set_epoch(epoch)
    ...
    dist.destroy_process_group()

if __name__ == "__main__":
    main()
```

```bash
# 单机 4 卡启动（每卡一个独立进程，避免 Python GIL 争抢）
torchrun --standalone --nproc_per_node=4 train/ddp_train.py
```

- **典型错误 vs 正确做法**：

| 典型错误 | 正确做法 |
| --- | --- |
| 每个 epoch 忘记调用 `sampler.set_epoch(epoch)` | 在 epoch 循环开头调用，保证每轮打乱顺序不同 |
| 仅用单进程 `DataParallel (DP)` | 改用多进程 `DDP`（DP 受限于 GIL 与主卡显存瓶颈） |
| 只有 `rank 0` 保存日志时其他进程提前退出 | 仅在 `rank == 0` 写日志/Checkpoint，关键边界加 `dist.barrier()` |

### 第 14 课 `【核心必学】` `FSDP` / `ZeRO-1/2/3`：把状态切分到多张卡

当模型权重 + 梯度 + 优化器状态超过单卡容量时，将冗余状态分片到 `N` 张卡：

| 策略 | 分片内容 | 相比 DDP 通信变化 | 显存降幅（8 卡估算） |
| --- | --- | --- | --- |
| **ZeRO-1** | 仅切分优化器状态（`12P`） | 几乎不增加 | ~3–4×（如 7B 单卡状态大幅缩减） |
| **ZeRO-2** | 切分优化器状态 + 梯度 | 基本持平（ReduceScatter 替代 AllReduce） | ~4–6× |
| **ZeRO-3 / FSDP FULL_SHARD** | 切分优化器 + 梯度 + 模型参数 | 增加前向/反向 `AllGather` 通信 | 近似线性除以 `N` |

- **PyTorch FSDP 选择要点**：
  - 按 Transformer **Block 粒度**（如 `transformer_auto_wrap_policy`）进行分片包装，避免把单个 Linear 拆太碎导致频繁 `AllGather`；
  - 机内 NVLink 带宽充足时可用 `FULL_SHARD`；跨低速网络节点间可评估 `HYBRID_SHARD`（机内切分参数、机间数据并行，减少跨机参数拉取）。

- **最小 FSDP 包装骨架（API 随 PyTorch 版本演进，以官方文档为准）**：

```python
import functools, torch
from torch.distributed.fsdp import (
    FullyShardedDataParallel as FSDP,
    MixedPrecision,
    ShardingStrategy,
)
from torch.distributed.fsdp.wrap import transformer_auto_wrap_policy

auto_wrap = functools.partial(
    transformer_auto_wrap_policy,
    transformer_layer_cls={TransformerBlock},
)
mp_policy = MixedPrecision(
    param_dtype=torch.bfloat16,
    reduce_dtype=torch.bfloat16,
    buffer_dtype=torch.bfloat16,
)
model = FSDP(
    model,
    auto_wrap_policy=auto_wrap,
    mixed_precision=mp_policy,
    sharding_strategy=ShardingStrategy.FULL_SHARD,
    device_id=torch.cuda.current_device(),
)
```

> 关键点：`optimizer` 应在 `FSDP(model)` 包装**之后**再基于 `model.parameters()` 创建，否则优化器持有的是未分片的旧引用。

### 第 15 课 `【进阶精通】` 3D 并行直觉：`DP` / `TP`（张量并行）/ `PP`（流水线并行）

百亿至千亿参数模型通常组合三种维度：

```text
节点 1（8x GPU，NVLink 高速互联）      节点 2（8x GPU，NVLink 高速互联）
┌─────────────────────────┐  PP 接力  ┌─────────────────────────┐
│ 层 1..20（内部按 TP 切分）│ ────────► │ 层 21..40（内部按 TP 切分）│
└─────────────────────────┘  IB/RoCE  └─────────────────────────┘
             ▲                                      ▲
             └─────────── 跨组 DP 同步梯度 ──────────┘
```

- **TP（张量并行）**：把单层巨大 MLP/Attention 矩阵按行/列切开分给多卡，每层前向反向均需高频 `AllReduce`，**只适合拥有 NVLink 的同一台节点内部**。
- **PP（流水线并行）**：按层切给不同节点，只传输层间激活值，通信量小，但会产生空闲等待气泡（Bubble）；通过把一个大 Batch 拆成多个 **Micro-Batch** 填充流水线压低气泡率（常见 1F1B 调度）。
- **DP（数据并行）**：跨副本横向扩展全局 Batch Size，提高吞吐。

### 第 16 课 `【核心必学】` 互连瓶颈：`PCIe` vs `NVLink` vs `InfiniBand / RoCE`

- **拓扑带宽量级对比**（具体代数规格以厂商官方手册为准）：

| 互连层级 | 典型带宽量级 | 适用并行方式 | 常见误区 |
| --- | --- | --- | --- |
| 普通千兆/万兆 TCP 以太网 | ~0.1–1.25 GB/s | 小规模异步通信/推理 API | 强跑多机全参大模型训练 |
| **PCIe Gen4/Gen5**（机内插槽） | 数十 GB/s（单向） | DDP、中小模型 FSDP | 跨 PCIe 开关跑高通信 TP |
| **NVLink / NVSwitch**（机内专用） | 数百 GB/s 级 | 张量并行 TP、高速 FSDP | 忽视拓扑未绑 NUMA 导致跨 CPU Socket 绕行 |
| **InfiniBand / RoCE v2（RDMA）** | 数百 Gb/s 端口级 | 多机大模型 DDP / FSDP / PP | 未验证网卡 RoCE 流控与 NCCL 插件是否真正启用 |

- **检查机内拓扑命令**：`nvidia-smi topo -m`。结果中 `NV#` 表示 NVLink 直连，`PIX`/`PXB` 走 PCIe 桥，`SYS` 需跨越 CPU Socket（通信最慢，尽量避免）。

### 第 17 课 `【核心必学】` 容错与断点续训（Checkpointing）

千卡集群连续训练数周时，掉卡、显存 ECC 报错、光模块闪断与存储抖动属于常态事件。工程防崩机制包含三部分：

1. **开训前巡检**：验证每卡 `nvidia-smi` 无 Xid 错误、磁盘空间充足、运行 `nccl-tests`（如 `all_reduce_perf`）筛选慢卡或坏网卡。
2. **异步分层 Checkpoint**：若同步把数十 GB 状态写向远端对象存储，全部 GPU 会空等数分钟；标准做法是先高速拷贝到本机 CPU 内存或 NVMe（或使用 PyTorch Distributed Checkpoint 异步 API），再由后台进程上传至对象存储。
3. **自动重调度与确定性续训**：保存内容除模型权重外，还需包含**优化器状态、学习率调度器、随机数种子、数据加载器偏移步数**；否则重启后 Loss 曲线会出现明显跳变。

### 第 18 课 `【核心必学】` 推理引擎优化：连续批处理与投机采样

线上 LLM 服务核心关注两个延迟指标与一个吞吐指标：**TTFT（首字延迟）**、**TPOT（每输出字间隔）**、**Tokens/s（总吞吐）**。三大主流优化手段：

1. **Continuous Batching（连续批处理）**：传统静态批处理必须等同一批里最长的回答生成完毕；连续批处理在每个 Decode 步结束时立即回收已完成请求槽位并插入新请求，消除长短句混排浪费。
2. **Prefix Caching（前缀 KV Cache 复用）**：多个请求共享长 System Prompt 或多轮历史时，通过哈希块（如 PagedAttention 块表）复用已计算的 KV Cache，直接削减 Prefill 耗时。
3. **Speculative Decoding（投机采样）**：由轻量草稿模型快速预测 `K` 个候选 Token，目标大模型仅执行 **1 次前向** 并行验证全部候选；通过拒绝采样准则保证数学输出分布与原模型严格一致。

> 推理引擎部署提示：vLLM / SGLang / TensorRT-LLM 的 API 服务默认监听本机或受控内网，禁止无鉴权裸露公网，并严格限制最大上下文与并发队列防 OOM 拒绝服务。

### 第 19 课 `【求职考证】` AI Infra 岗位图谱与准备重点

| 方向 | 核心技术栈 | 常见面试考察点 |
| --- | --- | --- |
| **训练框架** | PyTorch DDP/FSDP、Megatron-LM、DeepSpeed | 显存账单估算、3D 并行通信量、MFU 优化实例 |
| **推理引擎** | vLLM、SGLang、TensorRT-LLM、量化 | Prefill/Decode 瓶颈拆解、PagedAttention、KV Cache 容量估算 |
| **算子开发** | CUDA C++、Triton、CUTLASS | 合并访存、Shared Memory 分块、算子融合与误差验证 |
| **集群与运维** | Kubernetes、Slurm、RDMA、Prometheus | 慢节点定位、NCCL 超时排查、容器 `/dev/shm` 与故障自愈 |

- **可展示的最小作品建议**：选取一个常见模块（如 RMSNorm + SiLU 或带 Mask 的 Softmax），交付「PyTorch 基线实现 + Triton 融合实现 + 误差测试脚本 + 不同序列长度/Batch 的带宽对比图 + Nsight/Profiler 截图」。

### 第 20 课 `【进阶精通】` 用纸笔算清“某 7B 模型全参训练 vs QLoRA 微调”显存账单

| 方案 | 权重 | 梯度 | 优化器状态 | 激活值（开启重算） | 估算总显存 | 硬件门槛 |
| --- | --- | --- | --- | --- | --- | --- |
| **纯推理（BF16）** | `14 GB` | 0 | 0 | KV Cache（视并发与长度） | `16–22 GB` | 单张 24GB 显卡 |
| **纯推理（INT4 量化）** | `~4 GB` | 0 | 0 | KV Cache | `6–10 GB` | 单张 12–16GB 显卡 |
| **全参 AdamW 微调（BF16）** | `14 GB` | `14 GB` | `84 GB` | `10–30 GB` | **`122–142 GB+`** | 需多卡 FSDP/ZeRO |
| **LoRA（BF16 基座）** | `14 GB` | `<0.5 GB` | `<1 GB` | `4–12 GB` | `~20–28 GB` | 24GB（短序列）或 40–80GB |
| **QLoRA（4-bit 基座 + BF16 LoRA）** | `~4 GB` | `<0.5 GB` | `<1 GB` | `3–8 GB` | **`~8–14 GB`** | 单张 16–24GB 消费卡 |

- **核验公式**：`KV Cache 字节 ≈ 2 × 层数 × KV头数 × 头维度 × 序列长度 × Batch × 字节数`（采用 GQA 的模型务必代入 `KV 头数` 而非总 Attention 头数，避免高估 4–8 倍）。

- **可核验 KV Cache 显存计算脚本**：

```python
def kv_cache_gb(
    num_layers: int,
    num_kv_heads: int,
    head_dim: int,
    seq_len: int,
    batch_size: int,
    dtype_bytes: int = 2, # BF16/FP16=2, FP8=1
) -> float:
    total_bytes = 2 * num_layers * num_kv_heads * head_dim * seq_len * batch_size * dtype_bytes
    return total_bytes / (1024 ** 3)

# 示例：32 层、8 个 GQA KV 头、head_dim=128、ctx=8192、并发 batch=16、BF16
print(f"KV Cache = {kv_cache_gb(32, 8, 128, 8192, 16, 2):.2f} GiB")
# 输出：KV Cache = 16.00 GiB（长上下文高并发下极易反超模型权重本身！）
```

- **主流推理引擎选型参考（特性演进快，以各项目官网最新文档为准）**：

| 引擎 | 核心强项 | 典型部署场景 |
| --- | --- | --- |
| **vLLM** | PagedAttention 成熟、社区生态与模型适配面广 | 通用高吞吐 OpenAI 兼容 API 服务 |
| **SGLang** | RadixAttention 前缀树缓存、结构化输出约束快 | 多轮 Agent、共享长 System Prompt 场景 |
| **TensorRT-LLM** | 与 NVIDIA 底层算子/量化深度融合 | 极低延迟 SLA、固定主力型号长期压榨性能 |

#### Lv1｜零基础最小版

做什么：算清 7B 模型全参训练、LoRA 微调与 QLoRA 的显存账单，并标出是否超过 24GB 显卡。

最低版本：Python 3.11+。建文件：`python -c "from pathlib import Path; Path('vram_budget.py').write_text('', encoding='utf-8')"`。

```python
CARD_GB = 24

def budget(params_b: float, precision_bytes: float, optimizer_multiplier: int,
           trainable_ratio: float = 1.0, offload: bool = False) -> dict:
    # 权重按参数量与每个元素字节数计算，7B 即 70 亿参数
    weights_gb = params_b * precision_bytes
    # 全参 Adam 通常需梯度与两份一阶/二阶动量，再叠加激活和通信余量
    trainable_gb = weights_gb * optimizer_multiplier * trainable_ratio
    activation_gb = weights_gb * 0.18 * max(trainable_ratio, 0.12)
    if offload:
        trainable_gb *= 0.45
    total = weights_gb + trainable_gb + activation_gb
    # 低于 20% 余量也视为风险，因为碎片和临时缓冲区会放大峰值
    return {"total_gb": round(total, 1), "fits_24gb": total <= CARD_GB * 0.8}

plans = {
    "full": budget(7, 2, 5),
    "lora": budget(7, 2, 5, 0.03),
    "qlora": budget(7, 0.5, 5, 0.008, offload=True),
}
full, lora, qlora = plans["full"], plans["lora"], plans["qlora"]
assert qlora["fits_24gb"] and not full["fits_24gb"]
# 同一公式对比三档方案，结果可直接抄进显存预算评审表
print({"full_gb": full["total_gb"], "lora_gb": lora["total_gb"],
       "qlora_gb": qlora["total_gb"], "qlora_fits": qlora["fits_24gb"]})
```

运行：`python vram_budget.py`。预期输出：`{'full_gb': 86.5, 'lora_gb': 16.4, 'qlora_gb': 3.6, 'qlora_fits': True}`。

真实报错：忘记把 `precision_bytes` 从 2 改成 0.5（4-bit 平均）会把 QLoRA 算成 40GB 级；修法：量化位宽按 `bits / 8` 换算，并把激活和碎片余量另算。

#### Lv2｜进阶升级（正规大厂分层）

```text
gpu-training/
├── kernels/{layernorm,attention,fused}/
├── train/{ddp,fsdp,checkpoint,sharding}/
├── memory/{planner,profiler,offload}/
├── benchmarks/{bandwidth,nccl,samples}/
├── configs/{gpu,precision,batch}/
├── observability/{nvml,trace}/
└── ci/{kernel_tests,oom_guard}/
```

增量 KV Cache 规划器按并发、序列长度和层数估算常驻显存，给推理服务选择安全并发。

```python
def kv_cache_gb(concurrency: int, seq_len: int, layers: int = 32,
                kv_heads: int = 8, head_dim: int = 128,
                bytes_per_elem: float = 2.0) -> float:
    # 非法并发或上下文直接拒绝，避免负预算被误判为可承载
    if concurrency <= 0 or seq_len <= 0:
        raise ValueError("INVALID_SHAPE")
    # KV 需同时存 Key 与 Value，每 token 每层占 2×头数×维度×字节
    per_token = 2 * layers * kv_heads * head_dim * bytes_per_elem
    # 并发与最大上下文会线性放大缓存，必须给调度器留出实际序列空间
    return concurrency * seq_len * per_token / (1024 ** 3)

needed = kv_cache_gb(16, 8192)
assert kv_cache_gb(8, 8192) * 2 == needed
# 20GB 可用卡还预留 4GB 给权重/临时缓冲，只有缓存不超预算才允许启动
print({"kv_cache_gb": round(needed, 2), "admit_16x8k": needed <= 4.0})
```

#### Lv3｜准上线加固清单

- 配置隔离：数据路径、节点清单、集群凭据与实验密钥分离；训练数据版本、代码提交和 GPU 型号写入运行配置。
- 可观测：采集 GPU 利用率、显存峰值、温度、功耗、NCCL 带宽、tokens/s、loss 与 NaN；trace 关联数据批次和检查点。
- 稳定性：显存规划留 20% 余量，梯度累积/分片有上限；NCCL 超时、断点续训和原子检查点防止长作业白跑。
- 安全：共享集群按角色隔离，训练数据去标识化；内核与镜像锁定来源和哈希，禁止从不可信路径加载扩展。
- CI 门禁：算子数值对齐、固定种子梯度回归、OOM 压测和小规模吞吐基线均通过才允许换容器或内核。
- 回滚：CUDA/Triton 版本、模型检查点和训练配置成套保存；新内核灰度到影子节点，异常回退上一镜像与检查点。

验收：① 7B 全参训练与 QLoRA 预算能按公式逐项解释；② 并发提高一倍时 KV Cache 预算同步翻倍并提前拒绝超配。  
简历示例：建立 GPU 显存与 KV Cache 规划器，将 16 并发 8K 服务 OOM 率降至 0，单卡吞吐提升 26%。

---
## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A：AI Infra 核心缩写速查

| 缩写 | 含义 | 备注 |
| --- | --- | --- |
| `HBM` / `SRAM` | 高带宽主显存 / SM 片上高速缓存 | 带宽相差约 10–20 倍 |
| `MFU` | Model FLOPS Utilization | 模型有效算力利用率 |
| `DDP` / `FSDP` | 数据并行 / 全分片数据并行 | PyTorch 原生分布式接口 |
| `TP` / `PP` | 张量并行 / 流水线并行 | 高通信 TP 限制在 NVLink 机内 |
| `NCCL` | NVIDIA 集合通信库 | 多卡/多机 GPU 梯度与参数同步 |
| `TTFT` / `TPOT` | 首字延迟 / 每输出字间隔 | LLM 推理延迟核心指标 |

#### 附录 B：高频报错与排障急救表

| 报错特征 | 常见根因 | 排查与修复 |
| --- | --- | --- |
| `CUDA out of memory` | 激活值/优化器/KV Cache 超限或碎片堆积 | 降 micro-batch、开梯度检查点、`PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` |
| `NCCL error: unhandled system error` 或卡死 | Docker `/dev/shm` 过小（默认 64MB）或网卡防火墙阻断 | Docker 启动加 `--shm-size=16g`；加 `NCCL_DEBUG=INFO` 定位阻塞 rank 与接口 |
| `RuntimeError: CUDA error: device-side assert` | 越界下标或标签超出词表大小（异步报出） | 设 `CUDA_LAUNCH_BLOCKING=1` 让报错停在真实触发行 |
| `GPU-Util 0%` 或周期性掉零 | CPU `DataLoader` 瓶颈或同步写盘 | 提高 `num_workers`、开 `pin_memory=True`、改为异步 Checkpoint |
| `NaN` / `Inf` Loss | `FP16` 溢出、学习率过高或除零 | 切 `BF16`、查归一化 epsilon、开启梯度裁剪 `clip_grad_norm_` |

### 附录 C：PyTorch / Triton / 分布式核心核验代码

#### 1. PyTorch 准确测 GPU 耗时（Warmup + `synchronize`）

```python
import time, torch

x = torch.randn(4096, 4096, device="cuda", dtype=torch.bfloat16)
for _ in range(10):  # 预热：消除首次编译与 CUDA Context 启动偏差
    _ = x @ x
torch.cuda.synchronize()

t0 = time.perf_counter()
for _ in range(50):
    y = x @ x
torch.cuda.synchronize()  # 必须同步，否则仅测到 CPU 异步发射耗时
print(f"avg={(time.perf_counter() - t0) * 1000 / 50:.3f} ms")
```

#### 2. 最小 Triton 向量加法 Kernel 骨架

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

#### 3. 分布式训练容器安全启动检查项

```bash
# 查看容器共享内存（低于 1GB 时多进程 DataLoader 与 NCCL 易触发 Bus error）
df -h /dev/shm

# 多卡调试环境变量（定位通信故障后关闭 INFO 日志以免拖慢吞吐）
export NCCL_DEBUG=INFO
export TORCH_NCCL_ASYNC_ERROR_HANDLING=1
```

#### R3 定向补强 · gpu-cuda-triton-infra

##### 反适用边界：什么时候不要用
高 occupancy 不代表更快：带宽、寄存器、共享内存、分支 warp divergence 都限制性能；小 kernel 可能被启动开销击败。CPU 端 `cudaDeviceSynchronize` 到处加会失去异步，但去掉后必须管理 stream、事件与缓冲区生命周期；Triton 不是无代价 Python，block/warp 配置与硬件架构相关。不要用 benchmark 默认缓存结果或只跑大 batch 宣称普适，安全关键数值的 NaN、边界与确定性要先核对。一个简单矩阵乘改用官方 cuBLAS/PyTorch 内核，通常比重写更快。

##### 最小实践闭环：一个小 kernel 的三类瓶颈
只实现逐元素加或缩放，先与官方库/CPU 小样例核对结果，再扫不同大小和 block 配置。用厂商官方 profiler 看内存带宽、warp stall 与寄存器，不只看 runtime；分别缩小数据、增加 block、改共享内存，记录一个瓶颈改善是否让另一个指标恶化。完成证据包括 GPU/驱动/库版本、正确性边界（NaN/越界）、冷热计时、反复取中位数、内存传输是否计入、CPU fallback 与 Triton/CUDA 对照；没有兼容 GPU 时只做静态检查与纸面资源分析并明确未实测。

##### 闭卷自测
<details class="qa-box">
<summary>1. 为什么第一次运行明显慢？</summary>
<p>包含编译、模块加载与缓存冷启动；性能应区分预热后稳定态和首次成本。</p>
</details>
<details class="qa-box">
<summary>2. 合并访存为什么重要？</summary>
<p>相邻线程访问连续地址可更好利用 cache line/带宽；随机跨步会增事务数，但实际以硬件和 profiler 为准。</p>
</details>
<details class="qa-box">
<summary>3. 共享内存越多越好吗？</summary>
<p>不。它挤占 SM 资源并可能降低 occupancy，还可能 bank conflict；按算法分块测。</p>
</details>

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

1. 在 PyTorch 里测 GPU 耗时必须先 Warmup 预热并调用 `torch.cuda.synchronize()`，否则测到的是 CPU 异步压队列的假耗时。
2. 先用 `Nsight Systems` / `PyTorch Profiler` 判断任务属于算力受限（Compute-Bound）还是显存带宽受限（Memory-Bound）；多数逐元素小算子卡在带宽搬运，优先考虑算子融合或 `torch.compile`。
3. 多卡训练无报错卡死时，优先检查 Docker `/dev/shm`（启动参数加 `--shm-size=16g`）、网卡防火墙与 `NCCL_SOCKET_IFNAME`，并用 `NCCL_DEBUG=INFO` 抓阻塞 rank。

### 二、常见事故复盘与排查顺序

> 典型事故：只看 `GPU-Util 100%` 忽视 DataLoader 饿死或通信空等；Triton/CUDA 忘记边界掩码 `mask` 静默越界踩坏显存；多卡训练未做异常节点隔离导致整晚算力空转。排查顺序：① `nvidia-smi dmon` 与 Profiler 分清算力/带宽/CPU/通信四类瓶颈；② 用非整除尺寸验证 Kernel 掩码与数值误差；③ 多卡设 `NCCL_DEBUG=INFO` 核对超时 rank。

### 三、随身工具箱与组合用法

- **NVIDIA Nsight Systems / Compute**：透视 Kernel 启动空洞与带宽利用
- **`nvtop` / `nvidia-smi dmon`**：终端实时监控多卡算力、显存与功耗
- **Triton**：用类 Python 语法编写融合 GPU Kernel，开发与迭代效率显著高于手写原生 CUDA

> **组合用法口诀**：先 Profiling 算清算术强度（Roofline），再决定融合算子或调精度 → Kernel 开发先用小尺寸及非整除长度与 FP32 参考结果比对最大误差 → 持续监控 PCIe/NVLink、`/dev/shm` 与显存碎片。


### 精通级毕业验收项目与交付标准（GPU 并行计算、CUDA / Triton 与分布式训练 AI Infra）

- **综合实战任务**：完成一次从数据切分、基线模型、训练/对齐/量化到离线评测与显存吞吐记录的实验闭环。要求用大白话准确解释本课核心概念并能独立演示。
- **安全与边界红线**：优先 `.safetensors` 权重，拒跑来源不明 `.pkl/.ckpt`。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 给出可复现随机种子、基线对比与误差分析（不只是刷单一高分） | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 数据泄漏导致指标虚高，或忽略上线推理显存/P99 延迟约束 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
