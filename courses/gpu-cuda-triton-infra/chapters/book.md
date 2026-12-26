# GPU 并行计算、CUDA / Triton 与分布式训练 AI Infra（20 课 + 2 附录）

> **官方权威文档直链**：[NVIDIA CUDA 文档](https://docs.nvidia.com/cuda/) · [OpenAI Triton 文档](https://triton-lang.org/main/index.html) · [PyTorch Distributed](https://pytorch.org/docs/stable/distributed.html) · [DeepSpeed 文档](https://www.deepspeed.ai/)
> *定位说明：本课帮你打通 **“大模型为什么这么吃显存和带宽？算子优化和分布式训练到底在干嘛？”** 的硬核底层视角（无独显也能完全读懂核心工程直觉！）。*

> **前置知识与本课定位**：请先具备 [《Python 基础》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html)、[《C 语言》](../c-zero-to-job/index.html)（概念）与 [《PyTorch 与 AI 工程化》](../pytorch-ai-engineering-course/PyTorch_RAG工程化_测评与本地推理部署教程.html)。

## 阶段一：GPU 硬件直觉与性能天花板（第 1–6 课）
### 第 1 课 `【核心必学】` CPU（几名院士）vs GPU（几千名小学生）
CPU 擅长复杂分支逻辑低延迟串行；**GPU 牺牲复杂控制电路，塞进成千上万个简单计算核心并行算矩阵乘加！**
### 第 2 课 `【核心必学】` 显存层级：`HBM`（大仓库） vs `SRAM`（手边草稿纸）
从 HBM 搬数据到计算核心，比真正做一次乘法 **慢几十到上百倍！**
### 第 3 课 `【核心必学】` **核心心法：Compute-Bound vs Memory-Bound（Roofline）**
- **训练 / 预填充 Prefill**：大批量矩阵乘，主要卡 **算力（FLOPS）**；
- **逐字生成 Decode**：每次只算 1 个新 Token 却要把几十 GB 权重全从显存读一遍，主要卡 **显存带宽（TB/s）**！
### 第 4 课 `【核心必学】` 为什么“算子融合（Kernel Fusion）”提速巨猛？
原本 `Add → RMSNorm → Activation` 要往返 HBM 读写 3 趟！融合成 1 个算子留在片上 SRAM 一口气算完，速度瞬间起飞（`FlashAttention` 也是这个哲学！）。
### 第 5 课 `【核心必学】` 混合精度：`FP32` / `FP16` / `BF16` / `FP8`
**`BF16`** 拥有和 `FP32` 一样的指数范围，训练大模型几乎不怕数值下溢变 `NaN`，全面碾压老式 `FP16`！
### 第 6 课 `【核心必学】` 显卡体检：`nvidia-smi`、`nvtop` 与真利用假利用
看到 `GPU-Util 100%` 别高兴太早！如果 CPU `DataLoader` 喂数据太慢或都在等通信同步，真实算力利用率（**MFU**）可能只有 10%！

<details>
<summary>自测：为什么大模型在单用户逐字输出（Decode）阶段，提高显卡“核心算力”往往不如提高“显存带宽”提速明显？</summary>
Decode 阶段每吐 1 个字都要从显存完整读取一遍模型权重，计算量相对很小，属于典型的 Memory-Bound（显存带宽受限）任务。
</details>

## 阶段二：CUDA 与 Triton 算子直觉（第 7–11 课）
### 第 7 课 `【核心必学】` `CUDA` 执行模型：`Grid → Block → Thread → Warp (32)`
理解 32 个线程绑在一起齐步走（`Warp`）——**最怕 `if/else` 分支发散**，会导致一半线程干等浪费算力！
### 第 8 课 `【核心必学】` 合并访存与 Shared Memory
相邻线程去读相邻显存地址（合并成一次搬运），速度差好几倍！
### 第 9 课 `【核心必学】` `Triton`：用类 Python 写出接近手写 CUDA 的高性能算子
不必一开始硬啃复杂 C++ CUDA 模板！`Triton` 帮你自动管内存合并与线程调度，开发者专注 **分块（Tiling）** 逻辑，已经成为现代 AI 工程热门技能。
### 第 10 课 `【核心必学】` `torch.compile()` 免费提速按钮
PyTorch 2.x 自带编译图优化与算子融合，常只需加一行代码就能拿 15%–40% 提速。
### 第 11 课 `【核心必学】` 性能剖析：`PyTorch Profiler` 与 `Nsight Systems`
**永远先 Profile 找到真瓶颈，再动手优化！** 盲猜优化 90% 白费劲。

## 阶段三：多卡分布式训练与集群工程（第 12–20 课）
### 第 12 课 `【核心必学】` 算清训练到底要多少显存？（远不止权重！）
**以全参训练 AdamW 为例**：除了权重本身，还要存 **梯度 + 优化器一阶/二阶动量（常为权重数倍！） + 前向激活值（随 Batch 和长度暴涨！）**——一般粗算全参训练显存常是推理 FP16 的 **`~4–8 倍`以上！**
### 第 13 课 `【核心必学】` `DDP`（数据并行）与 `AllReduce` 同步梯度
每张卡放一份完整模型、各吃不同数据，算完梯度通过 **`NCCL AllReduce`** 求平均同步。
### 第 14 课 `【核心必学】` `FSDP` / `ZeRO-1/2/3`：把状态切分到多张卡！
单卡塞不下全模型？把 **优化器状态（ZeRO-1）、梯度（ZeRO-2）、模型参数（ZeRO-3）** 分片摊到 8 张卡上！
### 第 15 课 `【进阶精通】` 3D 并行直觉：`DP` / `TP`（张量并行）/ `PP`（流水线并行）
- **`TP`（张量并行）**：把单层大矩阵劈开，需要极快机内 **`NVLink`** 互联！
- **`PP`（流水线并行）**：前 20 层放卡 1、后 20 层放卡 2（注意流水线气泡空转损耗）。
### 第 16 课 `【核心必学】` 互连瓶颈：`PCIe` vs `NVLink` vs `InfiniBand / RoCE`
卡间通信慢，买再贵的 GPU 也在干等！多机集群非常看重高速 RDMA 网络。
### 第 17 课 `【核心必学】` 容错与断点续训（Checkpointing）
千卡训练每天都会遇到硬件坏卡/掉线！**必须自动化异步存快照 + 健康巡检 + 快速拉起续训**。
### 第 18 课 `【核心必学】` 推理引擎优化：连续批处理与投机采样
把不同用户的请求动态拼进同一个 Batch 塞满显卡，大幅摊薄单位 Token 成本。
### 第 19 课 `【求职考证】` AI Infra 岗位图谱与准备重点
训练框架 / 推理引擎 / 算子开发 / 集群调度（Slurm/K8s）——**扎实的 C++/Python + Linux 网络 + OS + 性能调优内功是铁饭碗！**
### 第 20 课 `【通关实战】` 用纸笔算清“某 7B 模型全参训练 vs QLoRA 微调”显存账单
对比 `7B × 2B (FP16)` 推理权重 (`~14GB`)、全参 AdamW 状态 (`~80–112GB+`) 与 `QLoRA 4-bit` 单卡可跑差异，彻底告别盲目买卡/租卡！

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
