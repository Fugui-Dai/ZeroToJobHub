# 模型压缩、量化蒸馏与端侧 AI 部署精通：PTQ/QAT、剪枝、知识蒸馏、ONNX/TensorRT 与 NPU 推理（32 课 + 3 附录）


> **模型授权与端侧安全边界**：在执行剪枝、蒸馏或量化分发前，务必核验源模型权重与训练数据的商用许可证（如 Apache 2.0、MIT、Llama 社区许可及特定蒸馏输出使用条款），严禁违反上游模型协议将受限输出用于商业竞争模型训练。端侧部署须落实模型防逆向与权重加密（如二进制封装、密钥绑定、TEE 安全区加载），并充分发挥端侧本地推理的**隐私保护优势**（敏感图像、音频、车内状态与个人文档不出设备）。对于自动驾驶、工业质检、医疗辅助等安全攸关场景，任何 INT8/INT4 量化或剪枝版本上线前必须通过覆盖极端长尾工况的回归测试集、稳态时延 P99 与温控降频压测。

---

## 阶段一：零基础——端侧算力、内存墙与压缩全景（第 1–6 课）

### 第 1 课 `【零基础必修】` 课程全景与端侧压缩参数工具
#### 核心内容

**一句话：课程全景与端侧压缩参数工具。**

- 很多初学者第一次把训练好的 PyTorch 模型搬到 Jetson 开发板、Android 手机或瑞芯微盒子上时，都会遇到同样的灵魂三问：**为什么模型权重在硬盘上只有几百 MB，一加载进内存就 OOM 闪退？为什么论文里 FLOPs 低了一半，真机延迟反而变慢了？为什么浮点精度 92% 的检测模型转为 INT8 后就出现大量漏检？**

- 这三个问题恰好构成了本课程的核心主线。
- 在服务端，我们通常拥有多张 80 GB HBM 显存的 GPU、300–700 W 的供电与稳定的机房空调，核心优化目标是**高并发吞吐（Throughput）、Continuous Batching 与多机张量并行**——那是 `local-llm-vllm-sglang-course` 的主场。

而一旦模型走进手机、耳机、扫地机、智能座舱、无人机与工业相机，约束条件瞬间倒转：可用内存可能只有 1–6 GB，持续散热功率（TDP）只有 3–15 W，用户却要求首帧延迟低于 50 ms、视觉检测跑满 30 FPS、且断网离线可用。

本课程共 5 个阶段、32 课与 3 个速查附录，遵循一条极其务实的工程推进路径：

1. **物理直觉与测量地基（第 1–6 课）**：用 Roofline 模型看懂算力墙与内存带宽墙，摸清 FP32 到 INT4/NF4 的比特表示，建立“参数量 ≠ 计算量 ≠ 真实时延”的工程标尺。
2. **量化数学与大模型压缩核心（第 7–13 课）**：手推仿射量化 Scale 与 Zero-Point 公式，攻克 Transformer 激活异常值难题，深入掌握 GPTQ、AWQ、SmoothQuant、GGUF K-Quants、FP8 与 QAT 量化感知训练。
3. **剪枝、蒸馏与轻量化架构（第 14–20 课）**：区分无结构稀疏与 2:4/通道结构化剪枝，掌握 Logits/特征/思维链蒸馏与 MobileNet/低秩分解等源头瘦身手段。
4. **中间表示、图优化与编译引擎（第 21–26 课）**：打通 ONNX 导出、Constant Folding、算子融合、TensorRT 构建、CoreML/QNN/RKNN/NCNN 端侧引擎与异构回退排坑。
5. **真机精度对齐与量产闭环（第 27–32 课）**：逐层余弦相似度排障、端侧投机解码、硬件零拷贝前后处理、温控压测、综合端侧实战与 10 道高频面试题。

- 先别急着死记概念。
- 打开下方的**端侧模型压缩与量化误差计算工具**，亲手拉动滑块感受三个反直觉现象：第一，把一个 3B 模型从 FP16 压到 INT4 之后，手机端理论解码速度为什么几乎翻了 3.5 倍；第二，在 256 个整数档位的 INT8 张量里只注入 1 个极端异常值通道，正常通道的信噪比（SQNR）为什么会瞬间雪崩；第三，不同芯片平台对应的量产引擎与常见掉点故障该如何快速分流。

<!-- WIDGET:edge_quant_lab -->

| 对比维度 | 云端 / 服务端 LLM 推理 | 端侧 / 边缘 AI 部署（本课聚焦） |
| :--- | :--- | :--- |
| 典型硬件 | A100 / H100 / 多卡 4090 | 手机 SoC、Jetson Orin、RK3588、车机座舱芯片 |
| 核心资源墙 | 显存容量与跨卡通信带宽 | **内存带宽、静态 RAM、功耗散热（TDP）** |
| 典型 Batch | 16–256（追求系统总吞吐） | **1（追求单用户极致延迟与首帧响应）** |
| 主流精度 | BF16 / FP8 / W4A16 | **INT8 W8A8 / INT4 W4A16 / 混合精度 FP16+INT8** |
#### 核查与边界

| 关键指标 | tok/s/GPU、TTFT、ITL、成本/百万 Token | **FPS、P99 延迟、峰值 RSS 内存、温控稳态、mAP/PPL** |

学完本课后，建议你在笔记本里建立一个固定实验目录，准备好 `torch`、`onnx`、`onnxruntime`、`onnxsim`、`numpy` 四个基础包，后续每学一课都可以直接运行对应脚本验证数值变化。

---

> **主流开发工具 / IDE**：推荐使用 **PyCharm** 或 **VS Code（Python / Jupyter 扩展）**，**勿用系统记事本编写代码**。
### 第 2 课 `【零基础必修】` 内存带宽墙、功耗墙与 Roofline 模型
#### 核心内容

**一句话：内存带宽墙、功耗墙与 Roofline 模型。**

在芯片规格表上，厂商最爱宣传的数字是 **TOPS（每秒万亿次操作）**，比如“算力高达 100 TOPS”。但真正做过部署的工程师都知道，把一个大模型搬上去，实际算力利用率经常连 15% 都不到。决定模型快慢的真正裁判，是经典的 **Roofline（屋顶线）模型**。

Roofline 模型只需要记住两个硬件常数和一个模型指标：

- 硬件峰值算力 `P_peak`（单位：FLOP/s 或 OP/s，例如 100 TOPS）。
- 硬件内存带宽 `BW_peak`（单位：Byte/s，例如手机 LPDDR5X 约 68 GB/s，RK3588 约 25 GB/s）。
- 算子的**算术强度（Arithmetic Intensity, AI）**：每从内存搬运 1 字节数据，能执行多少次乘加运算，即 `AI = 计算量 (OPs) / 访存量 (Bytes)`。

硬件的拐点算术强度为 `AI_ridge = P_peak / BW_peak`。由此立刻得出两种完全不同的瓶颈状态：

- **访存受限（Memory-bound）**：当 `AI < AI_ridge` 时，计算单元大部分时间都在“干瞪眼等数据”。此时**实际吞吐 ≈ BW_peak × AI**，哪怕你把算力再翻 10 倍，速度也纹丝不动；只有**压缩数据位宽（量化）或减少权重搬运（剪枝/融合）**才能真正提速。
- **计算受限（Compute-bound）**：当 `AI ≥ AI_ridge` 时，数据喂得够快，算力被吃满。此时**实际吞吐 ≈ P_peak**，优化方向变成利用低比特 Tensor Core/NPU MAC 阵列、算子分块与更紧凑的网络结构。

下面我们用一小段 Python 脚本，直观比较**视觉卷积（Conv）**与**大模型解码（Batch=1 GEMV）**在同一块边缘芯片上的算术强度差异：

```python
def roofline_check(name, ops, bytes_moved, p_tops, bw_gbs):
    ai = ops / bytes_moved                 # OP / Byte
    ridge = (p_tops * 1e12) / (bw_gbs * 1e9)
    bound = "Compute-bound（算力受限）" if ai >= ridge else "Memory-bound（带宽受限）"
    est_time_ms = max(ops / (p_tops * 1e12), bytes_moved / (bw_gbs * 1e9)) * 1e3
    print(f"[{name}] AI={ai:.1f} OP/B | Ridge={ridge:.1f} | {bound} | 下限={est_time_ms:.3f} ms")

# 假设边缘芯片：40 TOPS INT8，带宽 68 GB/s
# 1) LLM Decode 单层线性投影：M=1, K=4096, N=4096 (FP16 权重)
roofline_check("LLM Decode B=1 (FP16)", 2 * 1 * 4096 * 4096, 4096 * 4096 * 2, 40, 68)
# 2) 同层压缩到 INT4 权重 (0.5 Byte/param)
roofline_check("LLM Decode B=1 (INT4)", 2 * 1 * 4096 * 4096, 4096 * 4096 * 0.5, 40, 68)
# 3) LLM Prefill (seq=512, FP16)
roofline_check("LLM Prefill L=512 (FP16)", 2 * 512 * 4096 * 4096, 4096 * 4096 * 2, 40, 68)
# 4) 典型 3x3 视觉卷积 (H=W=80, Cin=128, Cout=128, INT8)
ops_conv = 2 * 80 * 80 * 128 * 128 * 9
bytes_conv = (128 * 128 * 9 + 80 * 80 * 128 * 2) * 1
roofline_check("YOLO 3x3 Conv (INT8)", ops_conv, bytes_conv, 40, 68)
```

- 对比如下：**LLM 在 Batch=1 解码阶段，无论 FP16 还是 INT4，算术强度都低到只有 1–4 OP/B**，而芯片拐点高达 `588 OP/B`——它纯粹是在用带宽“搬砖”！
- 因此，把 3B 大模型从 FP16（6 GB）压到 INT4（约 1.7 GB），解码速度直接提升约 3.5 倍，根本原因不是 INT4 算得更快，而是**每生成一个 Token 从 LPDDR 搬运的字节数少了 3.5 倍**。 相反，Prefill 阶段（长输入并行）和中等分辨率 3×3 卷积更容易接近计算受限区。

- 除内存墙外，端侧还有一道看不见的**功耗墙（Power Wall）**：在 45 nm 甚至现代 5 nm 工艺下，一次 32-bit 浮点乘法消耗的能量远低于从片外 DRAM 读取一次 32-bit 数据（**片外 DRAM 访存能耗通常是片内计算的 100–500 倍**）。
#### 核查与边界

- 这意味着量化与算子融合（让中间激活留在 SRAM 里不落盘）不仅加速，还直接决定了手机会不会发烫降频、机器人电池能不能多撑 2 小时。

---
### 第 3 课 `【零基础必修】` 数值格式全景：FP32、TF32、FP16、BF16、FP8、INT8、INT4 与 NF4
#### 核心内容

**一句话：数值格式全景：FP32、TF32、FP16、BF16、FP8、INT8。**

- 如果把神经网络的权重和激活比作测量尺，数值格式就决定了这把尺子有**多长（动态范围 Dynamic Range）**以及**刻度有多细（精度 Precision）**。 所有浮点格式都由三部分组成：1 位符号位（S）、E 位指数位（Exponent，决定动态范围）、M 位尾数位（Mantissa，决定有效数字精度），其数值公式为：

`value = (-1)^S × 2^(E - bias) × (1 + M / 2^M_bits)`

不同格式就是在这三段比特里做权衡。下面这张全景表建议你直接收藏到工程笔记中：

| 格式 | 总位宽 | 符号 / 指数 / 尾数 | 数值范围（约） | 相对 FP32 带宽 | 典型适用场景 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| FP32 | 32 bit | 1 / 8 / 23 | ±3.4×10^38 | 1.0× | 训练主权重、敏感算子（LayerNorm/Softmax）累加 |
| TF32 | 19 bit | 1 / 8 / 10 | ±3.4×10^38 | 1.0×（存储仍 32b） | Ampere+ GPU 矩阵乘默认加速格式 |
| FP16 | 16 bit | 1 / 5 / 10 | ±65504 | 0.5× | 端侧 GPU/NPU 默认推理精度（**警惕 >65504 溢出 NaN**） |
| BF16 | 16 bit | 1 / 8 / 7 | ±3.4×10^38 | 0.5× | 大模型训练与推理（范围同 FP32，极难溢出） |
| FP8 (E4M3) | 8 bit | 1 / 4 / 3 | ±448 | 0.25× | Hopper/Ada/Blackwell 前向权重与激活 |
| FP8 (E5M2) | 8 bit | 1 / 5 / 2 | ±57344 | 0.25× | FP8 训练反向梯度（大范围优先） |
| INT8 | 8 bit | 定点整数 | [-128, 127] 或 [0, 255] | 0.25× | **端侧 NPU（QNN/RKNN/TRT）黄金量产精度** |
| INT4 | 4 bit | 定点整数 | [-8, 7] 或 [0, 15] | 0.125× | 大模型端侧 Weight-Only 压缩（AWQ/GPTQ） |
#### 核查与边界

| NF4 | 4 bit | 16 个分位数查表 | 归一化 [-1, 1] | 0.125× | QLoRA 微调与正态分布权重（信息论最优刻度） |

在实际部署中，有三个关键规律如下：

1. **FP16 溢出陷阱**：很多从 PyTorch BF16 训练出来的视觉或 LLM 模型，直接导出 TensorRT/CoreML 的 FP16 模式会突然输出 `NaN`。原因就是某些残差分支或 `x²` 中间值超过了 `65504`（而 BF16 上限是 `3.4×10^38`）。解决办法是对易溢出层开启 FP32 累加或插入缩放。
2. **E4M3 与 E5M2 的分工**：FP8 不是一种格式，而是两种。前向传播权重与激活分布较紧凑，用尾数更多的 **E4M3** 保精度；梯度动态范围极大，用指数更多的 **E5M2** 防下溢归零。
3. **NF4（NormalFloat 4）为什么比均匀 INT4 更准**：预训练权重近似服从零均值正态分布，大量数值挤在 0 附近，边缘稀疏。均匀 INT4 把 16 个档位等距切分，导致 0 附近太粗、两端太浪费；NF4 则按标准正态分布的等概率分位数设置 16 个非均匀刻度，让每个档位落入的权重数量相等，在信息论意义上达到最小量化损失。

用几行 Python 就能看出浮点表示的有限精度本质：

```python
import numpy as np

for dtype in [np.float32, np.float16]:
    x = np.array([1.0, 1.0005, 65500.0, 70000.0], dtype=dtype)
    print(dtype.__name__, "->", x)
# 注意 float16 下 1.0005 会被舍入，70000.0 直接溢出成 inf！
```

---
### 第 4 课 `【零基础必修】` 模型压缩四大支柱：量化、剪枝、知识蒸馏与轻量化架构

面对一个“体积太大、速度太慢、耗电太高”的基线模型，初学者往往只有“量化到 INT8”这一招。实际上，工业界完整的模型压缩工具箱由**四大正交支柱**组成，它们可以单独使用，也可以按顺序叠加形成“组合拳”：

| 压缩支柱 | 核心动作 | 典型压缩比 | 典型提速 | 精度风险 | 是否需要重训 / 数据 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **量化（Quantization）** | 降低数值表示位宽（FP32→FP16→INT8→INT4） | 2×–8× | 1.5×–4× | 低–中 | PTQ 仅需少量校准集；QAT 需微调 |
| **剪枝（Pruning）** | 删除冗余权重、卷积通道、注意力头或整层 | 1.3×–4× | 1.2×–2.5×（需结构化） | 中–高 | 通常需要恢复性微调（Recovery FT） |
| **知识蒸馏（Distillation）** | 用大模型（Teacher）软分布指导小模型（Student） | 3×–20× | 2×–10× | 低–中 | 需要无标签或少量标注训练集 |
| **轻量化架构与分解** | 从头选高效算子（DWConv、GQA、低秩 SVD） | 2×–10× | 2×–5× | 低 | 设计/选型阶段决定或微调 |

一个经过验证的工业级压缩决策漏斗通常按以下顺序推进，**不要一开始就做高难度剪枝**：

1. **先选对架构尺寸**：如果你需要在 RK3588 上跑 30 FPS 目标检测，不要选用 100M 参数的重型检测器，直接从 YOLOv8s/YOLO11s、RT-DETR-Lite 或 MobileNet 骨干出发；小 LLM 优先选原生带 **GQA（Grouped Query Attention）** 的 1.5B–3B 模型（KV 缓存天生小 4–8 倍）。
2. **再尝试低成本 PTQ 量化**：FP16 几乎无损先做 baseline，再测 INT8 W8A8 或 INT4 AWQ。这一步通常只需几分钟到几十分钟，性价比最高。
3. **精度不够或尺寸仍超标时，引入 KD / QAT**：把你手里高精度的大教师模型蒸馏到轻量学生架构，或者在量化节点下做 1–5 个 Epoch 的 QAT 微调追回掉点。
4. **最后再做结构化剪枝与低秩分解**：针对特定冗余层（比如分类头、超大 Embedding 词表、高通道瓶颈层）做精细裁剪，配合短周期微调。

> **一线经验法则**：多种技术叠加时，推荐顺序是 **“架构选型 / 蒸馏 → 结构化剪枝 → 恢复微调 → 量化（PTQ/QAT）→ 图融合编译”**。量化永远放在最后一步，因为一旦提前量化，后续训练梯度会变噪且收益被覆盖。

---

### 第 5 课 `【核心必学】` 真实效率怎么测：Params、FLOPs/MACs、内存峰值与端到端延迟
#### 核心内容

**一句话：真实效率怎么测：Params、FLOPs/MACs、内存峰值与端到端延迟。**

很多论文写着“我们的方法减少了 45% 的 FLOPs”，但当你满怀期待地把它部署到手机或 Jetson 上，实测延迟可能只快了 5%，甚至倒退了 10%。原因很简单：**Params 与 FLOPs 只是理论静态指标，而真实耗时是由算子访存、并行度、内存碎片与算子调度共同决定的。**

先区分两个常见误区：

- **FLOPs 与 MACs 的 2 倍差**：一次乘加运算 `y += a × b` 算作 1 个 MAC（Multiply-Accumulate），但包含 1 次乘法和 1 次加法，算作 2 个 FLOPs。对比指标前先确认单位。
#### 核查与边界

- **为什么低 FLOPs 反而更慢？** 典型反例是**深度可分离卷积（Depthwise Separable Conv）**和**多分支结构（如早期的 ShuffleNet/NASNet）**。虽然理论计算量暴降，但它们的**访存成本（MAC：Memory Access Cost）极高**、计算图碎裂、GPU/NPU 无法充分铺满计算阵列，导致 Kernel 启动开销与缓存未命中吃掉了所有理论收益。

建立靠谱的性能评测体系，必须同时盯住 5 个维度：

1. **端到端延迟（E2E Latency）**：包含“图像解码/Tokenize → 预处理 → 推理 → 后处理/NMS”，不要只测纯 `forward()`。必须分别记录 **Mean、P50、P95、P99**。
2. **吞吐量（FPS / tok/s）**：区分单流稳态 FPS 与多流并发吞吐；LLM 必须拆开测 **Prefill（首字延迟 TTFT）** 和 **Decode（逐字延迟 ITL）**。
3. **峰值内存（Peak RSS / GPU VRAM）**：包括模型权重 + 激活缓冲区（Scratchpad）+ 运行时库本身（光 CUDA 上下文或 TRT Runtime 就可能吃掉 200–500 MB）。
4. **冷启动时间（Cold Start）**：从进程启动到第一次返回结果的时间（如 mmap 零拷贝加载 vs 反序列化编译）。
5. **稳态功耗与温度（Thermal Sustainability）**：手机/机器人至少连续跑 **10–15 分钟**，别被前 10 秒睿频假象骗了。

在 PyTorch/CUDA 上测时延，切记**异步执行陷阱**和**预热（Warmup）**。下面这段最小基准模板可以直接复用：

```python
import time
import numpy as np
import torch

@torch.inference_mode()
def benchmark_latency(model, x, warmup=30, iters=200):
    model.eval()
    is_cuda = x.is_cuda
    for _ in range(warmup):
        _ = model(x)
    if is_cuda:
        torch.cuda.synchronize()

    latencies_ms = []
    for _ in range(iters):
        if is_cuda:
            start = torch.cuda.Event(enable_timing=True)
            end = torch.cuda.Event(enable_timing=True)
            start.record()
            _ = model(x)
            end.record()
            torch.cuda.synchronize()
            latencies_ms.append(start.elapsed_time(end))
        else:
            t0 = time.perf_counter()
            _ = model(x)
            latencies_ms.append((time.perf_counter() - t0) * 1000.0)

    arr = np.array(latencies_ms)
    print(f"Mean={arr.mean():.2f}ms | P50={np.percentile(arr,50):.2f}ms | P95={np.percentile(arr,95):.2f}ms | P99={np.percentile(arr,99):.2f}ms")
```

如果少写了 `torch.cuda.synchronize()`，你测到的只是 CPU **下发 Kernel 命令**的微秒级耗时，而不是 GPU 真正算完的时间——这是新手最容易犯的 benchmark 笑话。

---
### 第 6 课 `【零基础必修】` 端侧部署全链路工具地图：从 PyTorch 到目标芯片运行时

很多新人面对 ONNX、TensorRT、CoreML、QNN、RKNN、ExecuTorch、NCNN、MNN、llama.cpp 这一大堆英文缩写容易混淆。它们位于同一条流水线的不同工位上，把这张分层地图印在脑海里，以后看到任何新框架都能立刻定位：

```text
[训练框架层]   PyTorch / JAX / TensorFlow
      │        (产出的 .pt / .safetensors 为 FP32/BF16 动态图权重)
      ▼
[压缩与量化层] NVIDIA ModelOpt / Qualcomm AIMET / PyTorch torchao / AutoAWQ / GPTQ / NNCF
      │        (剪枝、蒸馏、PTQ/QAT 插入 Q/DQ 节点或输出分组量化权重)
      ▼
[中间表示层]   ONNX (.onnx) / Torch ExportedProgram (.pte) / GGUF (.gguf) / TFLite (.tflite)
      │        (脱钩 Python 动态依赖，做常量折叠、算子融合、形状推导)
      ▼
[硬件编译层]   trtexec(.engine) / qnn-context-binary / rknn-toolkit2(.rknn) / coremltools(.mlpackage)
      │        (针对特定芯片 SRAM、DMA、指令集做 Kernel 自动调优与内存复用规划)
      ▼
[端侧运行时]   TensorRT / ONNX Runtime / QNN / RKNN / CoreML / LiteRT / ExecuTorch / NCNN / MNN
               (纯 C++/Swift/Rust 调用，配合 DMA-BUF 零拷贝与多线程绑核跑满帧率)
```


看清这条链路，你会立刻避开两个最常见的工程误区：

- **误区一：把中间表示当最终运行时**。比如把 `.onnx` 直接丢给默认的 Python `onnxruntime` CPU 就说“已经部署完了”。ONNX 的最大价值是“标准桥梁”，真正压榨硬件算力通常要再过一层特定硬件的 EP 或编译器（如 TensorRT、QNN、RKNN、CoreML）。
- **误区二：忽略“训练-部署”语义对齐**。不要只保存模型权重 `.pt`，必须把**输入分辨率、颜色通道顺序（RGB/BGR）、归一化均值方差、Tokenizer 词表配置、后处理阈值**一起打包成不可变的部署清单（`manifest.json`）。实际项目中，超过 30% 的“导出后精度莫名变差”，追查到底都是预处理少除了 255 或 RGB/BGR 搞反了。

阶段一至此完成。你已经建立了带宽墙、数值格式、压缩支柱、正确测速和端侧工具链五大底层直觉。接下来阶段二，我们将拿起手术刀，彻底拆解量化背后的数学原理与现代大模型量化算法。

---

## 阶段二：入门——量化数学、PTQ/QAT 与大模型量化（第 7–13 课）

### 第 7 课 `【核心必学】` 仿射量化数学：Scale、Zero-Point、对称/非对称与 SQNR
#### 核心内容

**一句话：仿射量化数学：Scale、Zero-Point、对称/非对称与 SQNR。**

> 🖼️ **配图占位（P-455）**：`assets/illustrations/model-compression-quantization-edge-ai-course/01-fp16-int8-int4-quant-mapping.webp`（16:9）—— 浮点权重分布映射到 INT8/INT4 离散刻度与异常值通道保护（AWQ/SmoothQuant）图。

所有均匀定点量化（Uniform Affine Quantization）的本质，都是在实数区间 `[r_min, r_max]` 和整数区间 `[q_min, q_max]` 之间建立一条线性映射直线。只需要两个参数：**缩放因子 Scale（`S`，浮点正数）** 和 **零点 Zero-Point（`Z`，整数）**。

核心量化与反量化公式非常简洁：

- **量化（Quantize）**：`q = clip(round(x / S) + Z, q_min, q_max)`
- **反量化（Dequantize）**：`x̂ = S × (q - Z)`

其中整数范围取决于位宽 `b` 和是否有符号：INT8 有符号常用 `[-127, 127]`（对称）或 `[-128, 127]`，无符号 UINT8 为 `[0, 255]`。根据 `Z` 是否强制为 0，分为两大流派：

- **非对称量化（Asymmetric）**：允许 `Z ≠ 0`，把 `r_min` 精确对齐 `q_min`，`r_max` 对齐 `q_max`。
  - `S = (r_max - r_min) / (q_max - q_min)`
  - `Z = clip(round(q_min - r_min / S), q_min, q_max)`
  - 优点：面对 ReLU `[0, 6]` 或 SiLU `[-0.28, 4.5]` 这类**严重偏态的激活值**，不浪费任何一格刻度。
  - 缺点：矩阵乘 `(X_q - Z_x)(W_q - Z_w)` 会多出交叉项，需要编译器在离线阶段把权重相关偏置折叠进 `bias`。
- **对称量化（Symmetric）**：强制 `Z = 0`，使用绝对值最大值 `α = max(|r_min|, |r_max|)`，范围对称 `[-α, α]`。
  - `S = α / q_max`（对于有符号 INT8，`q_max = 127`）
  - 优点：硬件算子极其干净，权重矩阵零点为 0，**无额外偏置补偿开销**。适合零均值对称分布的**神经网络权重**。

量化引入的失真来自两处：**舍入误差（Rounding Error，由步长 `S` 决定，上限 `S / 2`）**与**截断误差（Clipping Error，超出 `[-α, α]` 的极端值被硬削平）**。我们用 **SQNR（信号量化噪声比，单位 dB）** 来客观衡量量化保真度：

`SQNR = 10 × log₁₀( Σ x² / Σ (x - x̂)² )`

#### 核查与边界

- 经验参考值：均匀分布每增加 1 bit，SQNR 约提高 `6.02 dB`；因此 **INT8 理论极限约 48 dB，INT4 约 24 dB**。 一般工程要求单层输出 SQNR > 30 dB（INT8）才不容易影响整体精度。 下面用 Python 亲手实现并对比非对称与对称量化在 ReLU 分布上的差距：

```python
import numpy as np

def quant_dequant(x, bits=8, sym=True):
    if sym:
        qmax = (1 << (bits - 1)) - 1
        qmin = -qmax
        scale = max(np.max(np.abs(x)), 1e-8) / qmax
        zp = 0
    else:
        qmin, qmax = 0, (1 << bits) - 1
        xmin, xmax = float(np.min(x)), float(np.max(x))
        scale = max(xmax - xmin, 1e-8) / (qmax - qmin)
        zp = int(np.clip(np.round(qmin - xmin / scale), qmin, qmax))
    q = np.clip(np.round(x / scale) + zp, qmin, qmax)
    x_hat = (q - zp) * scale
    noise = np.sum((x - x_hat) ** 2)
    sqnr = 10 * np.log10(np.sum(x ** 2) / max(noise, 1e-12))
    return scale, zp, sqnr

rng = np.random.default_rng(42)
relu_act = np.maximum(0.0, rng.normal(0.5, 1.2, size=10000))  # 模拟 ReLU 非负激活
print("Symmetric INT8 :", quant_dequant(relu_act, 8, sym=True))
print("Asymmetric INT8:", quant_dequant(relu_act, 8, sym=False))
```

运行后你会看到：对于非负 ReLU 激活，**非对称量化的 SQNR 稳定比对称量化高出约 6 dB**——相当于白白多赚了 1 个比特的精度！这也是高通 HTP、TFLite 和 RKNN 等端侧 NPU 普遍采用 **“激活非对称 + 权重对称”** 组合的数学根源。

---
### 第 8 课 `【核心必学】` 量化粒度权衡：Per-Tensor、Per-Channel 与 Per-Group

如果把上一课的 `S` 和 `Z` 想象成“度量尺”，接下来的核心问题是：**整张权重矩阵共用 1 把尺子，还是每一行各配 1 把尺子，还是每 128 个数就配 1 把尺子？** 这就是**量化粒度（Quantization Granularity）**。

| 量化粒度 | 缩放参数共享范围 | 精度表现 | 存储额外开销（以 INT4 为例） | 硬件与引擎支持 |
| :--- | :--- | :--- | :--- | :--- |
| **Per-Tensor（逐张量）** | 整个矩阵/特征图 1 组 `(S, Z)` | 较差（易被单通道峰值拖垮） | 几乎为 0 | 所有老式 NPU、激活值常用 |
| **Per-Channel（逐通道/逐行）** | 每个输出通道/卷积核 1 组 `(S, Z)` | 好（**INT8 权重标配**） | 极小（<0.5%） | TensorRT/QNN/RKNN/CoreML 原生支持 |
| **Per-Token（逐 Token）** | LLM 动态激活的每个 Token 1 组 `S` | 很好（消除句子间长度差异） | 可忽略 | SmoothQuant/FP8/vLLM 常用 |
| **Per-Group（分组，g=128/64）** | 每 128 或 64 个权重元素 1 组 `(S, Z)` | **极佳（INT4 权重标配）** | 若 FP16 Scale：g=128 约 +0.125 bit/w；g=64 约 +0.25 bit/w | AWQ/GPTQ/GGUF/TensorRT-LLM |

计算分组量化的真实有效位宽非常有用：对于 **INT4 + FP16 Scale + g=128**：
- 每 128 个权重占 `128 × 4 = 512 bit`；
- 1 个 FP16 Scale 占 `16 bit`（若含 4-bit Zero-Point 再加 `4 bit`）；
- 实际平均位宽 = `(512 + 16 + 4) / 128 ≈ 4.16 bit/param`（再加上对齐与未量化层，整模约 `0.56 Byte/param`，正好对应第 1 课实验室里算出的体积）。

- **为什么激活值很少做 Per-Channel 量化？** 在矩阵乘 `Y = X × W` 中，`X` 的形状是 `[M, K]`，`W` 的形状是 `[K, N]`。 如果权重 `W` 是按输出通道 `N`（逐列）量化，每个输出元素 `Y[i, j]` 刚好只需要乘一个标量 `S_w[j]`，可以在累加完直接提取到循环外，零额外代价！
- 但如果激活 `X` 是按输入通道 `K`（逐列）量化，缩放因子 `S_x[k]` 就会被死死卡在求和符号 `Σ_k` 里面，硬件无法一次性使用高效的 INT8 整数累加器。 因此工程黄金组合是：**权重 Per-Channel / Per-Group，激活 Per-Tensor / Per-Token**。

---
### 第 9 课 `【核心必学】` PTQ 训练后量化校准算法：MinMax、Percentile、KL 熵与 MSE
#### 核心内容

**一句话：MinMax、Percentile、KL 熵与 MSE。**

- **PTQ（Post-Training Quantization，训练后量化）** 是工业界落地最快的方法：不需要重训模型，也无需反向传播，只需准备 **128–1024 条代表真实线上分布的无标签校准数据（Calibration Dataset）**，跑一遍前向推理统计激活值分布，确定每层最佳的截断阈值 `α`（即 `S` 的分子）。

不同的截断阈值选择算法，本质是在**“减小截断误差”**和**“减小舍入误差”**之间找甜点：

| 校准算法 | 核心思想 | 优点 | 缺陷与适用场景 |
| :--- | :--- | :--- | :--- |
| **MinMax** | 直接取校准集出现过的真实 `min/max` | 实现极简、零计算开销 | 对极端异常值高度敏感，一个坏样本毁整层 |
| **Percentile（百分位截断）** | 丢掉最大 0.01%–0.1% 的尾部点（如 99.99%） | 稳健剔除偶发毛刺 | 百分位超参需手调，对长尾重分布可能截太狠 |
| **Entropy / KL 散度** | 遍历候选 `α`，使浮点与量化直方图的 **KL 散度最小**（TensorRT 默认） | 信息论最优保留分布形状 | 校准耗时略高；在视觉 CNN/YOLO 上表现极稳 |
| **MSE（最小均方误差）** | 网格搜索使 `Σ (x - x̂)²` 最小的 `α`（常配合 L2.4 次方 Lp 范数） | 对输出幅度误差最直接敏感 | 适合权重或 LLM 激活校准（如 RKNN mmse） |
#### 核查与边界

| **EMA（滑动平均）** | 每个 Batch 按指数滑动更新 `min/max` | 抑制单个异常 Batch 波动 | 常用于 QAT 或多批静态 PTQ |

下面这段 Python 代码用 2048 个分箱直方图演示 **KL 散度校准** 的核心直觉，你马上能理解 TensorRT 底层 `IInt8EntropyCalibrator2` 在干什么：

```python
import numpy as np

def kl_calibrate_absmax(x, bins=2048, num_quant=128):
    abs_x = np.abs(x)
    hist, edges = np.histogram(abs_x, bins=bins, range=(0, abs_x.max()))
    hist = hist.astype(np.float64)
    best_kl, best_alpha = float("inf"), abs_x.max()

    for i in range(num_quant, bins):
        # 将超过第 i 个 bin 的尾部质量全部折叠到最后一个有效 bin（模拟 clip）
        ref_dist = hist[:i].copy()
        ref_dist[-1] += hist[i:].sum()
        if ref_dist.sum() == 0:
            continue
        ref_p = ref_dist / ref_dist.sum()

        # 把 i 个 bin 等分成 num_quant 个量化桶再展开回 i 个 bin 计算 KL
        splits = np.array_split(hist[:i], num_quant)
        q_dist = np.zeros(i)
        idx = 0
        for s in splits:
            non_zero = (s > 0).sum()
            if non_zero > 0:
                avg = s.sum() / non_zero
                q_dist[idx:idx + len(s)] = np.where(s > 0, avg, 0.0)
            idx += len(s)
        q_p = q_dist / max(q_dist.sum(), 1e-12)

        mask = (ref_p > 0) & (q_p > 0)
        kl = np.sum(ref_p[mask] * np.log(ref_p[mask] / q_p[mask]))
        if kl < best_kl:
            best_kl = kl
            best_alpha = edges[i]
    return best_alpha, best_kl

rng = np.random.default_rng(0)
data = np.concatenate([rng.normal(0, 1.0, 50000), np.array([25.0, -28.0, 31.0])])
alpha, kl = kl_calibrate_absmax(data)
print(f"MinMax absmax={np.max(np.abs(data)):.2f} | KL最优 absmax={alpha:.2f} (KL={kl:.5f})")
```

> **校准集红线**：校准集**绝对不能用全零/随机高斯噪声图**（“反正只测速度不看精度”是自欺欺人——随机图会彻底搞坏 Scale）。正确做法是按业务场景分层抽样（白天/夜间/强光/雨雾、不同长度 Prompt），保证分布与线上一致。

---
### 第 10 课 `【核心必学】` Transformer 激活异常值难题：为什么 6B+ 大模型朴素 W8A8 会直接崩塌？
#### 核心内容

**一句话：为什么 6B+ 大模型朴素 W8A8 会直接崩塌。**

2022 年前后，研究者们把视觉时代百试百灵的 INT8 W8A8 PTQ 直接套到 6.7B 及以上参数的大语言模型上时，震惊地发现：**困惑度（PPL）直接炸到几百上千，输出全是乱码！** 罪魁祸首就是 **Emergent Activation Outliers（涌现激活异常值）**。

在 Transformer（OPT、Llama、Qwen 等）参数规模跨越约 6B 后，网络内部会自发形成一个奇特的几何结构：

- 权重矩阵 `W` 的数值非常乖巧，99.9% 集中在 `[-0.1, 0.1]` 的零均值正态分布里，**极易量化**。
- 但输入激活 `X` 中，有大约 **0.1%–1% 的固定通道（Feature Dimensions）**，它们的绝对值常年高达 **50–150**，是普通通道（`0.5–2.0`）的 **20–100 倍**，而且跨所有 Token、所有输入句子都会出现在**完全相同的那几列通道里**。
#### 核查与边界

- 这些异常值通道携带了极高密度的语义与全局归一化信息，**既不能直接剪掉（一 clip 就掉点），又不能直接用 Per-Tensor/Per-Token INT8 量化**——因为一旦包含它们，整张张量的 Scale 就被强行撑大 50 倍，剩下 99% 的正常通道全部被压扁成 0 和 ±1。

你在第 1 课实验室第 2 标签页里打开“注入异常值通道”按钮，看到的 SQNR 瞬间从 46 dB 掉到十几 dB，就是这个现象的精确复刻。

为了破解这个难题，学术与工程界演化出两条极其优雅的主流解法：

1. **只量化权重（Weight-Only：W4A16 / W8A16）**：既然激活难量化、权重好量化，那就保留激活为 FP16，只把占内存大头和带宽大头的权重压到 INT4/INT8，算的时候现场反量化成 FP16 乘。代表算法：**GPTQ、AWQ、GGUF K-Quants**。它最适合 **Batch=1 的端侧单用户解码**。
2. **等价迁移量化难度（W8A8 全整数加速）**：利用矩阵乘的数学恒等变换，把激活上突兀的尖峰“抹平”转移到平缓的权重矩阵里，让两者都变成容易 INT8 量化的分布，从而吃满芯片的 INT8 Tensor Core/NPU 算力。代表算法：**SmoothQuant、QuaRot / SpinQuant（正交旋转矩阵均匀化异常值）**。

下面这段极简 Python 脚本，可以让你在几毫秒内亲眼看到：只要存在 1 个幅度 60 的异常值通道，朴素 Per-Tensor INT8 对其余正常激活的摧毁力有多恐怖：

```python
import torch

torch.manual_seed(7)
X = torch.randn(512, 1024) * 0.8          # 正常激活标准差约 0.8
outlier_cols = [12, 237, 811]
X[:, outlier_cols] = torch.randn(512, 3) * 55.0  # 仅 0.3% 通道出现 55~100 尖峰

# 朴素 Per-Tensor 对称 INT8 量化
scale = X.abs().max() / 127.0
X_q = torch.clamp(torch.round(X / scale), -127, 127) * scale

normal_mask = torch.ones(1024, dtype=torch.bool)
normal_mask[outlier_cols] = False
normal_err = (X[:, normal_mask] - X_q[:, normal_mask]).abs()
zero_ratio = (X_q[:, normal_mask] == 0).float().mean().item()
print(f"Scale={scale:.3f} | 正常通道平均绝对误差={normal_err.mean():.3f} | 被压成0的比例={zero_ratio:.1%}")
```

接下来第 11 课我们就亲手拆解 GPTQ、AWQ 与 SmoothQuant 这三大算法巨头。

---
### 第 11 课 `【进阶精通】` GPTQ、AWQ 与 SmoothQuant 核心原理与选型实战

这三个名字几乎包揽了今天所有端侧与开源 LLM 量化的头条。用最通透的工程语言对比它们各自在算什么：

#### 1. GPTQ（基于二阶海森矩阵的逐列误差补偿）
- GPTQ 的核心思想是：**“我把第 1 列权重粗暴四舍五入到 INT4 产生的误差，可以通过微调后面还没量化的权重列来精确抵消掉！”** 它在数学上源自 Optimal Brain Quantization（OBQ），利用近似二阶海森矩阵逆 `H^(-1) = (2 X X^T + λI)^(-1)` 计算每一列量化后，其余未量化列需要做多少补偿才能让层输出 `‖XW - XŴ‖²` 最小，并配合 Lazy Batch Update 和 Cholesky 分解把 175B 模型的量化压缩到几小时内（7B 模型仅需几分钟）。

#### 2. AWQ（Activation-Aware Weight Quantization：保护 1% 显著权重）
- MIT 团队发现了一个更惊艳的直觉：**不要只看权重本身谁绝对值大，要看它乘的激活通道谁的幅值大！** 大约只有 **0.1%–1% 的关键权重通道**对应着巨大的激活幅值，直接决定了输出质量。 如果把它们和普通权重混在一起做 INT4 量化，误差会被巨大激活放大 50 倍。
- AWQ 既不把这些通道存成混合精度 FP16（那样会破坏硬件对齐），也不依赖容易过拟合校准集的反向更新，而是引入一个**逐通道数学等价缩放向量 `s`**：

`Y = X × W = (X / s) × (s × W)`

- 把显著通道的权重**放大 `s` 倍**（使它远高于量化步长，相对误差大幅下降），同时把对应的输入激活**缩小 `s` 倍**（恰好把异常值峰值压下去，且可在融合进前一层 RMSNorm/LayerNorm 时零开销完成）。
- 因为不挑校准集、几乎不损坏跨领域泛化能力（如代码/数学/多语言），**AWQ 成为目前端侧 4-bit 部署最稳健的默认首选**。

#### 3. SmoothQuant（把量化难度从激活“搬家”到权重）
SmoothQuant 用了和 AWQ 几乎同构的等价缩放公式 `Y = (X diag(s)^(-1)) × (diag(s) W)`，但目标不同——它是为了让 **W 和 X 都能上 W8A8 INT8 Tensor Core**！缩放系数由超参数 `α ∈ [0, 1]`（LLM 常用 `0.5`）精确折中：

`s_j = max(|X_j|)^α / max(|W_j|)^(1 - α)`

当 `α = 0.5` 时，激活的巨大尖峰和权重的微小分布刚好“各退一步”达到完美均衡，W8A8 在 OPT-175B / Llama-70B 上也能做到近乎零掉点！

| 维度 | GPTQ (W4A16) | AWQ (W4A16) | SmoothQuant (W8A8) |
| :--- | :--- | :--- | :--- |
| 加速目标 | 省显存 + 提速解码（Bandwidth） | 省显存 + 提速解码（Bandwidth） | **吃满 INT8 算力（Prefill + 大 Batch）** |
| 核心机制 | 二阶 Hessian 误差补偿 | 按激活显著性逐通道等价缩放 | 迁移激活异常值到权重（超参 α） |
| 对校准集敏感度 | 中（过小或偏域易退化） | **低（跨领域泛化极稳）** | 中（依赖真实激活通道峰值统计） |
| 典型工具库 | `gptqmodel` / AutoGPTQ | `llm-compressor` / AutoAWQ | NVIDIA ModelOpt / TensorRT-LLM |

下面用几行 PyTorch 代码体验 SmoothQuant 缩放前后激活与权重最大幅值的戏剧性均衡过程：

```python
import torch

torch.manual_seed(0)
# 模拟含异常值通道 (第 3 列峰值 60.0) 的激活 X 和平缓权重 W
X = torch.randn(128, 8)
X[:, 3] *= 25.0
W = torch.randn(8, 16) * 0.2

alpha = 0.5
act_scales = X.abs().max(dim=0).values.clamp(min=1e-5)
w_scales = W.abs().max(dim=1).values.clamp(min=1e-5)
s = (act_scales.pow(alpha) / w_scales.pow(1.0 - alpha)).clamp(min=1e-5)

X_smooth = X / s.view(1, -1)
W_smooth = W * s.view(-1, 1)

print("平滑前 max|X|=", X.abs().max().item(), "max|W|=", W.abs().max().item())
print("平滑后 max|X|=", X_smooth.abs().max().item(), "max|W|=", W_smooth.abs().max().item())
print("输出最大等价误差=", ((X @ W) - (X_smooth @ W_smooth)).abs().max().item())
```

---
### 第 12 课 `【核心必学】` GGUF K-Quants、FP8 与端侧 KV Cache（大模型推理时的历史记忆缓存） 量化实战

当你把目光转向手机/PC 本地 CPU/Metal/Vulkan 运行的 `llama.cpp` 生态，或者在 Jetson Orin / 新一代边缘 GPU 上做长上下文推理时，会高频遇到两个概念：**GGUF K-Quants** 和 **KV Cache 量化**。

#### GGUF K-Quants（混合位宽大块量化）
`llama.cpp` 的 `Q4_K_M`、`Q5_K_M`、`Q3_K_S` 这些神秘命名，本质是**高度工程化的两级缩放 + 关键层自动升精度**：

- **Super-block（大块，256 权重）**：每 256 个权重分成 8 个子块（每块 32 个），子块自己的 Scale/Min 先被量化成 6-bit 整数，整个大块再共用 1 个 FP16 的超缩放因子，大幅摊薄元数据开销。
- **`_M` vs `_S` 后缀**：`M`（Medium）代表会把对精度最敏感的张量（如 `attention.wv`、`feed_forward.w2` 和部分前/后层）自动升档到 6-bit（Q6_K），而普通层维持 4-bit。因此 **Q4_K_M 往往是端侧质量和体积的绝对甜点（平均约 4.8–5.0 bit/param）**。
- **I-Quants（如 `IQ4_XS` / `IQ3_M`）**：配合重要性矩阵（`imatrix`）做向量码本量化，在极低位宽（2–3.5 bit）下远超传统均匀量化。

#### FP8 E4M3 与 KV Cache 量化
- 在长文本场景（如端侧 RAG 总结 16K–32K 文档），KV Cache 占用的内存经常反超小模型权重本身！
- 以 Llama-3-8B 为例，FP16 下单并发 16K 上下文的 KV Cache 计算如下：`2 (K&V) × 32 layers × 8 KV_heads × 128 head_dim × 2 Bytes × 16384 ≈ 2.15 GB`如果开启 **KV Cache FP8 E4M3 或 INT8 量化**，内存直接减半至 ~1.07 GB，且长文检索（Needle-in-a-Haystack）精度几乎无损；但要警惕 **KV INT4 量化**：在多步数学推理与长文精确召回中，Key 向量同样存在固定通道异常值，直接上朴素 INT4 容易出现“忘记前文关键数字”的幻觉，工程上通常采用 **K Per-Channel + V Per-Token** 或至少保留 **KV INT8 / FP8**。

用 `llama.cpp` CLI 执行带重要性矩阵的量化命令示例（离线转换流程）：

```bash
# 1) 将 HuggingFace 权重转为 FP16 GGUF 中间文件
python convert_hf_to_gguf.py ./models/qwen2.5-3b-instruct --outtype f16 --outfile qwen2.5-3b-f16.gguf

# 2) 用代表真实业务语料的文本生成 imatrix（可选，低比特强烈推荐）
./llama-imatrix -m qwen2.5-3b-f16.gguf -f calib_corpus.txt -o qwen2.5-3b.imatrix --chunks 64

# 3) 量化为端侧甜点格式 Q4_K_M
./llama-quantize --imatrix qwen2.5-3b.imatrix qwen2.5-3b-f16.gguf qwen2.5-3b-Q4_K_M.gguf Q4_K_M
```

---
### 第 13 课 `【核心必学】` QAT 量化感知训练：FakeQuant、STE 直通估计器与 BN 折叠
#### 核心内容

**一句话：QAT 量化感知训练：FakeQuant、STE 直通估计器与 BN 折叠。**

当 PTQ（无论你怎么换校准算法和混合精度）依然压不住精度掉点——尤其是 **INT8 轻量视觉检测模型（YOLOv8n/MobileNet）、端侧语音 KWS、或者极限 INT4/INT2 量化**时，就该祭出终极大招：**QAT（Quantization-Aware Training，量化感知训练）**。

QAT 的核心思想极其朴素：**既然模型最终要活在“满是离散阶梯”的量化世界里，那就别在纯浮点温床里练完再硬扔过去，而是从微调阶段起就让它提前适应量化噪声！** 实现需注意三个关键点：

1. **FakeQuant（伪量化节点）**：在训练图中插入 `FakeQuant(x)` 算子，它实际上依然用 FP32 张量存储和运算，但在前向传播时严格执行 `x → quantize → dequantize → x̂`，把舍入和截断误差**原汁原味地注入前向结果**，同时动态更新 `scale`（或作为可学习参数，如 LSQ 算法）。
2. **STE（Straight-Through Estimator，直通估计器）**：量化函数 `round()` 的导数几乎处处为 0，在截断区间外也为 0，直接反向传播会导致梯度彻底死掉、权重完全更新不了！STE 的天才妥协是：**前向用真 `round`，反向假装它是恒等函数（在 `[q_min, q_max]` 内把梯度原样放行 `∂L/∂x = ∂L/∂x̂`，超出截断区间才把梯度置零）**。
3. **BatchNorm 折叠（BN Folding，易错细节）**：在推理时，`Conv + BN` 一定会被融合成单个卷积。如果在 QAT 时不提前折叠 BN，训练中的权重尺度与推理时融合后的真实权重尺度根本不一致，甚至导致统计均值方差剧烈抖动。**必须在开启 QAT 前执行 `fuse_modules`（或使用带 BN 折叠的 FakeQuant 包装）**。

下面是教学版 PyTorch 手写 **STE 伪量化 + BN 折叠** 的极简核心实现：

```python
import torch
import torch.nn as nn

class FakeQuantSTE(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x, scale, qmin=-127, qmax=127):
        x_scaled = x / scale
        ctx.save_for_backward(x_scaled)
        ctx.qmin, ctx.qmax = qmin, qmax
        q = torch.clamp(torch.round(x_scaled), qmin, qmax)
        return q * scale  # 反量化保持 FP32 数值域

    @staticmethod
    def backward(ctx, grad_output):
        (x_scaled,) = ctx.saved_tensors
        # STE：有效区间内直通梯度，溢出截断区梯度置 0
        mask = (x_scaled >= ctx.qmin) & (x_scaled <= ctx.qmax)
        return grad_output * mask.to(grad_output.dtype), None, None, None

def fold_conv_bn(conv: nn.Conv2d, bn: nn.BatchNorm2d):
    """数学等价将 BN 参数吸收进 Conv 权重与偏置，供 QAT/部署前执行"""
    with torch.no_grad():
        gamma, beta = bn.weight, bn.bias
        mean, var, eps = bn.running_mean, bn.running_var, bn.eps
        inv_std = torch.rsqrt(var + eps)
        w_scale = (gamma * inv_std).view(-1, 1, 1, 1)
        conv.weight.mul_(w_scale)
        bias = conv.bias if conv.bias is not None else torch.zeros_like(mean)
        conv.bias = nn.Parameter((bias - mean) * gamma * inv_std + beta)
    return conv
```

> **QAT 调参黄金法则**：不要从零用 QAT 训大模型，而是**基于已收敛的 FP32/FP16 权重，先用 PTQ 校准初始化 Scale，再把学习率降到正常微调的 1/10（如 `1e-5`–`1e-4`）做 1–5 个 Epoch 恢复微调**。训练末期往往还要冻结 BN 统计量与 Scale 参数，防止最后一个 Batch 的噪声破坏最佳刻度。

---

#### 核查与边界

## 阶段三：进阶——结构化剪枝、知识蒸馏与轻量化架构（第 14–20 课）

### 第 14 课 `【核心必学】` 非结构化剪枝 vs 结构化剪枝：为什么 90% 稀疏度可能 0 提速？

> 🖼️ **配图占位（P-456）**：`assets/illustrations/model-compression-quantization-edge-ai-course/02-pruning-distillation-teacher-student.webp`（16:9）—— 结构化通道剪枝与大模型教师向轻量学生模型知识蒸馏传递图。

剪枝实践中有个常见误区：“老板，我把模型权重 90% 都置零了，精度只掉了 0.3%！”结果一上真机测速，发现**模型文件和延迟一毫秒都没变**。这正是剪枝领域最经典的分水岭：**非结构化稀疏（Unstructured） vs 结构化剪枝（Structured）**。

- **非结构化剪枝（Element-wise）**：把单个绝对值小的权重元素随机位置置为 `0`。矩阵形状 `[Cout, Cin, K, K]` 丝毫未变，存储零散坐标索引（CSR/CSC 格式）反而可能增大访存开销，在通用 GPU/NPU 密集矩阵乘引擎上通常需要达到 **95% 以上稀疏度** 才可能勉强跑赢 Dense GEMM。
- **半结构化 2:4 稀疏（N:M Sparsity）**：NVIDIA Ampere/Hopper/Blackwell 架构硬件专属的“甜点”——强制每连续 4 个权重里最多保留 2 个非零值（50% 稀疏度）。因为索引只需要 2-bit 元数据即可硬解码，**Sparse Tensor Core 可以提供真实且稳定的最高 2× 算力加速（实测常为 1.3×–1.7×）**，而且配合微调几乎不掉点。
- **结构化剪枝（Structured）**：直接按**整个卷积通道（Channel）、整个神经元、整个注意力头（Head）、甚至整层 Transformer Block** 物理删减矩阵维度（例如 `512 → 320`）。结果是一个完全规整、尺寸更小的稠密模型，**不需要任何特殊硬件指令集，在所有 CPU、GPU、手机 NPU 上 100% 兑现体积压缩与实测提速！**

| 剪枝粒度 | 矩阵维度变化 | 通用硬件实测提速 | 精度保持难度 | 典型场景 |
| :--- | :--- | :--- | :--- | :--- |
| 非结构化（随机置 0） | 不变 | 几乎 0（甚至变慢） | 最低 | 学术研究、极少数专用稀疏芯片 |
| **2:4 半结构化稀疏** | 50% 硬件压缩 | **1.3×–1.7×（Ampere+ GPU）** | 低–中 | TensorRT / 服务端与 Jetson Orin |
| **通道 / 注意力头剪枝** | 物理变瘦 | **全平台 1.2×–2.5×** | 中 | 视觉 CNN（YOLO/ResNet）、端侧部署 |
| **整层（Depth）剪枝** | 层数物理减少 | **全平台显著降延迟** | 高 | LLM 深度裁剪（需蒸馏恢复） |

因此面向端侧 NPU 交付时，记住一句话：**只要没有确认目标芯片原生支持稀疏加速指令，默认只做结构化剪枝，坚决别浪费时间在随机置零上。**

---

### 第 15 课 `【进阶精通】` 结构化通道/头/层剪枝实战：重要性评分、DepGraph 依赖与恢复微调
#### 核心内容

**一句话：结构化通道/头/层剪枝实战：重要性评分、DepGraph 依赖与恢复微调。**

- 做结构化剪枝，工程上最容易撞碎南墙的地方不是公式，而是**跨层维度耦合（Coupled Dependencies）**。
- 举个例子：你决定剪掉 ResNet 残差块主分支输出的第 17 号通道，那么残差加法另一侧的 `Shortcut`、后续的 `BatchNorm`、以及下一层的输入通道第 17 号**必须全部同步剪掉**，否则张量维度直接报错 `RuntimeError: The size of tensor a (63) must match tensor b (64)`。

成熟的现代剪枝流水线包含三个标准步骤：

1. **重要性评估（Importance Criteria）**：判断哪些通道/头最“可有可无”。
   - **L1 / L2 范数**：直接算每个输出通道权重范数，简单但忽略激活分布。
   - **BN γ 系数**：在训练时给 BN 缩放因子 `γ` 加 L1 正则化（Network Slimming），趋近于 0 的通道直接剪。
#### 核查与边界

   - **一阶泰勒展开（Taylor Importance）**：`I = |∂L/∂w × w|`（基于少量校准数据反传一次），精确估计“去掉该通道后 Loss 会暴涨多少”，**目前综合效果最稳**。
2. **自动依赖图解析（如 `torch-pruning` 的 DepGraph）**：把模型 Trace 成计算图，自动识别 `Conv -> BN -> ReLU -> Add -> Concat` 之间所有需要联动删除的通道组（Dependency Group），避免手工维护剪枝索引。
3. **迭代剪枝 + 恢复微调（Iterative Prune & Finetune）**：不要一次性砍掉 50% 通道（大概率直接不可逆崩塌）。正确节奏是 **每轮剪 10%–15% → 微调恢复 2–5 个 Epoch → 再剪下一轮**，并注意**保护首尾关键层（Stem 与检测头）以及设定单层最低保留通道数（如 `max(8, align_to_8)`，对齐 NPU Tensor 硬件块大小）**。

> **硬件对齐彩蛋**：在 NVIDIA Tensor Core 和大多数 NPU 上，通道数如果不是 **8 或 16 的倍数**（比如剪完剩下 `113` 通道），硬件底层会自动补零填充成 `120` 或 `128`，导致“剪了通道却没提速”。工程剪枝时务必加上 `round_to=8`（或 `16`）。

```python
# 使用 torch-pruning 思路演示通道对齐与重要性裁剪（伪代码/标准 API 结构）
# pip install torch-pruning
import torch
import torch.nn as nn
import torch_pruning as tp

model = nn.Sequential(nn.Conv2d(3, 64, 3, padding=1), nn.BatchNorm2d(64), nn.ReLU(),
                      nn.Conv2d(64, 128, 3, padding=1), nn.BatchNorm2d(128), nn.ReLU(),
                      nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(128, 10))
example_inputs = torch.randn(1, 3, 64, 64)

imp = tp.importance.MagnitudeImportance(p=2)
ignored_layers = [model[-1]]  # 保护最终分类头输出维度不被剪裁
pruner = tp.pruner.MetaPruner(
    model, example_inputs, importance=imp,
    pruning_ratio=0.3,
    round_to=8,               # 关键：对齐 8 的倍数吃满硬件 Tensor Core/NPU
    ignored_layers=ignored_layers,
)
pruner.step()
print("剪枝后输出形状:", model(example_inputs).shape)
```

---
### 第 16 课 `【核心必学】` 知识蒸馏（KD）核心机制：温度 T、软标签 KL 散度与硬标签混合

如果说量化和剪枝是给模型“瘦身动手术”，那么**知识蒸馏（Knowledge Distillation, KD）**就是让一个笨重但见多识广的**教师模型（Teacher）**，将输出分布与中间特征传授给一个天生小巧的**学生模型（Student）**。

- 为什么只靠真实 One-Hot 标签 `[0, 0, 1, 0]` 训练小模型不如跟老师学？
- Hinton 在经典论文里揭示了**暗知识（Dark Knowledge）**的力量：面对一张宝马轿车的照片，老师给出的概率不是冷冰冰的 `[猫:0, 卡车:0, 轿车:1, 垃圾桶:0]`，而是 `[猫:0.0001, 卡车:0.08, 轿车:0.91, 垃圾桶:0.0099]`——“虽然它是轿车，但它跟卡车挺像的，绝不是猫！
- ”这些非目标类别之间的相对概率比例，蕴含着比硬标签丰富几个数量级的类间几何关系。

为了让小概率之间的差异不被 Softmax 的指数放大压成 `0`，引入**温度系数 `T`（通常取 `2–8`）**：

`p_i(T) = exp(z_i / T) / Σ_j exp(z_j / T)`

温度 `T` 越高，概率分布越平缓，暗知识越明显。最终蒸馏总损失由两部分组成：

`L_total = α × T² × KL(softmax(z_t / T) ‖ softmax(z_s / T)) + (1 - α) × CE(y_true, softmax(z_s))`

#### 注意保留系数 `T²`

因为软标签除以 `T` 后，反向传播的梯度幅度会同步缩小 `1 / T²` 倍；乘回 `T²` 才能保证软损失与硬标签交叉熵 `CE` 的梯度处于同一量级。下面是可以直接塞进训练循环的 PyTorch 标准实现：

```python
import torch.nn as nn
import torch.nn.functional as F

class KDLoss(nn.Module):
    def __init__(self, temperature: float = 4.0, alpha: float = 0.7):
        super().__init__()
        self.T = temperature
        self.alpha = alpha

    def forward(self, student_logits, teacher_logits, targets):
        log_p_s = F.log_softmax(student_logits / self.T, dim=-1)
        p_t = F.softmax(teacher_logits / self.T, dim=-1)
        soft_loss = F.kl_div(log_p_s, p_t, reduction="batchmean") * (self.T ** 2)
        hard_loss = F.cross_entropy(student_logits, targets)
        return self.alpha * soft_loss + (1.0 - self.alpha) * hard_loss
```

> **工程提速小窍门**：如果你的训练集固定且不含强随机数据增强，完全可以提前把教师模型的 Top-K Logits 离线缓存到磁盘（只需前向跑 1 遍），学生训练时根本不用把庞大教师常驻显存，训练速度和显存占用立刻回到小模型水平。

---
### 第 17 课 `【进阶精通】` 中间特征与注意力蒸馏：FitNets、MiniLM 与通道对齐投影
#### 核心内容

**一句话：中间特征与注意力蒸馏：FitNets、MiniLM 与通道对齐投影。**

- 只模仿老师最后一层输出（Logits 蒸馏）有时不够解渴——尤其是对于**目标检测、语义分割、深度估计**或**极深 Transformer 压到浅层学生**时，学生光看最终答案，很难悟出老师中间层是怎么一步步提取纹理和全局关系的。
- 于是诞生了**中间层特征蒸馏（Feature-based KD）**与**关系/注意力蒸馏（Relation/Attention KD）**。

1. **FitNets（隐藏层特征拟合）**：在教师的中间特征图 `F_t ∈ R^(C_t × H × W)` 与学生对应层 `F_s ∈ R^(C_s × H × W)` 之间，因为学生更瘦（`C_s < C_t`），无法直接算 MSE 距离。工程解法是在学生侧挂一个**仅在训练期存在的 `1×1` 卷积投影头（Adaptor/Projector）**把通道拉齐，部署前直接扔掉，**推理零开销**。
2. **CWD（Channel-wise Distillation，常用于检测与分割）**：在目标检测和分割里，前景目标只占很小面积，直接算像素 MSE 会被大片背景淹没。CWD 先在**每个通道的空间维度 `(H×W)` 上做 Softmax** 转成概率热点图，再用 KL 散度对齐，强迫学生精准盯住和老师一模一样的物体边界与显著区域。
3. **MiniLM（Transformer 自注意力关系蒸馏）**：针对 BERT/Qwen/ViT 等模型，与其硬对齐维度不同的隐状态 `hidden_states`，不如对齐**最后一层或均匀采样的 Q-K 注意力分布矩阵（`softmax(QK^T / √d)`）以及 V-V 价值关系矩阵**——这两个矩阵的形状都是 `[seq_len, seq_len]`，天生与模型宽度解耦，让 3B 学生也能完美学会 32B 老师的长距离指代与结构化注意力模式。

记住一个反直觉结论：**师生容量差距不要过大**。如果强行让 100M 的大模型直接教 2M 的极小模型（Capacity Gap 太大），学生容易“听天书”学崩；引入一个 20M 的“助教模型（TAKD: Teacher Assistant）”两级接力，精度经常明显高出一步到位。

下面给出 **CWD 通道热点蒸馏损失** 的即插即用 PyTorch 实现（适合目标检测/语义分割特征图对齐）：

```python
import torch.nn as nn
import torch.nn.functional as F

class ChannelWiseDistillLoss(nn.Module):
    def __init__(self, c_student: int, c_teacher: int, temperature: float = 4.0):
        super().__init__()
        self.T = temperature
        # 训练期 1x1 投影头对齐通道数，部署导出前丢弃，推理零开销！
        self.proj = nn.Conv2d(c_student, c_teacher, kernel_size=1, bias=False) if c_student != c_teacher else nn.Identity()

    def forward(self, f_s, f_t):
        f_s = self.proj(f_s)
        B, C, H, W = f_t.shape
        # 在空间维度 (H*W) 上归一化为概率热点图，突出前景目标
        log_p_s = F.log_softmax(f_s.view(B, C, -1) / self.T, dim=-1)
        p_t = F.softmax(f_t.view(B, C, -1) / self.T, dim=-1)
        return F.kl_div(log_p_s, p_t, reduction="sum") * (self.T ** 2) / (B * C)
```

| 蒸馏层级 | 对齐对象 | 是否需训练期投影头 | 适用任务首选 |
| :--- | :--- | :--- | :--- |
| Logits 蒸馏 | 最终分类/词表概率分布 | 否（同词表/同类别） | 图像分类、文本分类、轻量 NLP |
| FitNets / CWD | 中间特征图 / 通道热点 | 是（`1×1` Conv，部署扔掉） | **目标检测、语义分割、深度估计** |
#### 核查与边界

| MiniLM 注意力蒸馏 | Q-K / V-V 自注意力矩阵 | 否（形状 `[L, L]` 天然解耦） | BERT/ViT/Qwen 层数与宽度同步压缩 |

---
### 第 18 课 `【进阶精通】` 大模型推理蒸馏：用 70B/前沿教师安全赋能 1.5B–7B 端侧小模型
#### 核心内容

**一句话：大模型推理蒸馏：用 70B/前沿教师安全赋能 1.5B–7B 端侧小模型。**

进入 LLM 时代，蒸馏的形态发生了一次大进化：很多端侧产品不再局限于对齐庞大的词表概率矩阵（Logits 跨词表成本太高且闭源 API 不给 Logits），而是转向**输出级序列蒸馏（Sequence-Level / SFT + CoT Distillation）**。

它的核心价值在于：**把云端大模型昂贵的“慢思考过程（Chain-of-Thought）”、工具调用规范与边界拒答策略，浓缩成端侧 1.5B–7B 小模型离线能秒跑的“肌肉记忆”。** 一套可靠的端侧 LLM 蒸馏流水线分为 4 步：

1. **高质量种子题与分布覆盖**：别用单一模板凑数量。按端侧真实意图分布（指令改写、表格提取、离线助手问答、多轮工具调用、边缘异常输入）构造多样化 Prompt。
2. **教师生成 + 严格自动化校验（Rejection Sampling）**：对数学、代码、JSON Schema 提取与业务分类任务，不要盲信老师生成的第一条答案——让老师生成 N 条（如 N=4），**仅保留通过单元测试、JSON Schema 校验或规则答案比对正确的样本**，把幻觉污染扼杀在蒸馏之前。
3. **保留“精简推理链”而非啰嗦废话**：给 3B 端侧小模型蒸馏 2000 Token 的超长思考链会导致端侧延迟爆炸（手机上等 60 秒！）；在保证准确率前提下，用“先给关键步骤要点再给结论”的中短 CoT（150–400 Token）体验最好。
4. **合规红线与防自退化**：**严格遵守教师模型服务协议/开源许可证**（禁止违规抓取受限闭源 API 用于商业竞品模型训练；优先选择允许自由衍生与商用的开源权重教师，如 Apache 2.0 协议模型）。同时在蒸馏微调后必须保留一部分原始通用指令数据混合回放，防止小模型变成只会做单一题型的“偏科生”。

为了避免“把垃圾数据蒸进小模型”，建议用以下极简**拒绝采样校验管线**过滤教师生成数据：

```python
import json

def filter_distill_samples(candidates, required_keys=("intent", "slots", "reply")):
    """端侧结构化助手蒸馏数据过滤：严控长度与 Schema 合法性"""
    accepted = []
    for item in candidates:
        raw = item.get("teacher_output", "").strip()
        # 1) 过滤过长思考链，防止端侧手机响应超时
        if len(raw) > 800:
            continue
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError:
            continue
        # 2) 校验必填字段与非空
        if all(k in obj and obj[k] not in (None, "") for k in required_keys):
            accepted.append({
                "instruction": item["prompt"],
                "output": json.dumps(obj, ensure_ascii=False)
            })
    return accepted
```

| 蒸馏策略 | 典型教师→学生配比 | 端侧收益 | 主要风险 |
| :--- | :--- | :--- | :--- |
| 通用 SFT 序列蒸馏 | 32B/70B → 1.5B/3B | 指令遵循大幅跃升 | 易学到啰嗦风格拉高延迟 |
| **拒绝采样 CoT 蒸馏** | 开源推理大模型 → 3B/7B | 数学/代码/工具调用显著增强 | 需严格编写自动化校验器 |
#### 核查与边界

| 领域结构化 JSON 蒸馏 | 强教师 → 0.5B/1.5B | **格式合法率可达 99%+，离线秒回** | 需混合 10%–20% 通用回放防遗忘 |

一个容易忽略的细节是**Tokenizer 与 Chat Template 一致性**：导出蒸馏语料时须使用**学生模型自己的聊天模板**渲染，不要把教师的特殊角色标记直接混进去训练。

---
### 第 19 课 `【核心必学】` 轻量化网络设计模式：深度可分离卷积、倒残差与状态空间高效架构
#### 核心内容

**一句话：压缩的最高境界不是“事后减肥”，而是“出生就匀称”。**

压缩的最高境界不是“事后减肥”，而是**“出生就匀称”**。了解这些经典端侧友好算子设计模式，能让你在项目第 1 天选型时就避开巨坑：

1. **深度可分离卷积（Depthwise Separable Conv，MobileNetV1）**：把标准 `3×3` 卷积（`K×K×Cin×Cout`）拆成“逐通道 `3×3` 空间卷积（Depthwise）”+“`1×1` 跨通道混合（Pointwise）”。理论计算量直接降至原来的约 `1/9`！但切记：**在老式 NPU 或高带宽 GPU 上，过高比例的 `3×3` DWConv 会因内存带宽受限反而不如标准 `3×3` 卷积快（这也是 RepVGG / ResNet 在 TensorRT 上经常反超 MobileNet 的原因）**。
2. **倒残差瓶颈（Inverted Residual, MobileNetV2/V3）**：标准 ResNet 是“宽 → 窄 → 宽”，倒残差反过来“窄 → `1×1`升维 6× → DWConv → `1×1`线性降维”，在低维线性空间做残差连接，大幅减少特征图常驻 SRAM 压力，避免 ReLU 在低维空间破坏信息。
3. **结构重参数化（RepVGG / MobileOne）**：训练时用 `3×3 + 1×1 + Identity` 多分支提高精度，部署前利用线性叠加性质**数学无损融合成单路纯 `3×3` 卷积**——兼顾多分支精度与单路极致 NPU 吞吐。
4. **端侧 LLM 架构级瘦身三板斧**：
   - **GQA / MQA**：让多个 Query 头共享 1 组 Key/Value 头，KV Cache 体积直降 4–8 倍。
   - **RoPE + SwiGLU + RMSNorm**：硬件融合友好、数值稳定。
   - **线性注意力 / 状态空间模型（如 Mamba / Hybrid Gated DeltaNet）**：将长上下文 KV 缓存从随长度 `O(L)` 线性增长压成固定常数大小 `O(1)`，对内存极其抠门的手机/IoT 长对话具有革命意义。

下表对比常用轻量化算子在“理论计算量”与“真机 NPU/GPU 速度”上的真实差异：

| 算子 / 模块 | 相对理论 MACs | 算术强度（访存友好度） | 高带宽 GPU 表现 | 手机/嵌入式 NPU 表现 |
| :--- | :--- | :--- | :--- | :--- |
| 标准 `3×3` 卷积 | 基准 `1.0×` | 高（计算密集） | **极快（Tensor Core 吃满）** | 快 |
| 深度可分离 `DW + 1×1` | ~`1/8`–`1/9` | 低（易带宽受限） | 一般（Kernel 碎） | **省电省算，MobileNet 经典** |
| RepVGG 重参数化单路 | 略高 | 极高（无分支） | **极快** | **极快（SRAM 复用最优）** |
| MHA 多头注意力 | 基准 | KV 随长度线性暴涨 | 显存易炸 | 长文本极易 OOM |
#### 核查与边界

| **GQA 分组查询注意力** | 略降 | **KV 缓存直降 4–8×** | **极快** | **端侧 LLM 首选** |

下面的小脚本直观演示 **RepVGG 结构重参数化**：训练期用 `3×3 + 1×1 + Identity` 三分支提升表征，部署前零误差合并进 1 个纯 `3×3` 卷积核：

```python
import torch
import torch.nn.functional as F

def fuse_3x3_and_1x1(w3, b3, w1, b1):
    # 将 1x1 卷积核零填充至 3x3 中心后直接线性相加
    w1_pad = F.pad(w1, [1, 1, 1, 1])
    return w3 + w1_pad, b3 + b1

x = torch.randn(1, 16, 32, 32)
w3, b3 = torch.randn(32, 16, 3, 3), torch.randn(32)
w1, b1 = torch.randn(32, 16, 1, 1), torch.randn(32)
y_multi = F.conv2d(x, w3, b3, padding=1) + F.conv2d(x, w1, b1, padding=0)
wf, bf = fuse_3x3_and_1x1(w3, b3, w1, b1)
y_fused = F.conv2d(x, wf, bf, padding=1)
print("重参数化最大数值误差:", (y_multi - y_fused).abs().max().item())
```

---
### 第 20 课 `【进阶精通】` 低秩矩阵分解与词表/Embedding 压缩：突破端侧 RAM 最后一公里
#### 核心内容

**一句话：低秩矩阵分解与词表/Embedding 压缩：突破端侧 RAM 最后一公里。**

当你把一个 0.5B–1.5B 小大模型量化完准备塞进 1 GB RAM 的 IoT 盒子时，突然发现一个极易被忽视的“隐形肥肉”：**词表 Embedding 与 LM Head 权重**！

算一笔账就吓一跳：假设词表大小 `V = 152,000`（多语言现代词表常见尺寸），隐藏维度 `d = 2048`：
- 仅 `embed_tokens` 一个矩阵就包含 `152,000 × 2048 = 3.11 亿参数`；
#### 核查与边界

- 如果不绑定权重（untied `lm_head`），两张表加起来就是 **6.22 亿参数**，比很多 0.5B 模型的全部 Transformer 层加起来还要重。

两招专门切这块肥肉的手术刀：

1. **权重绑定（Weight Tying）与词表裁剪（Vocabulary Pruning）**：强制 `lm_head` 与 `embed_tokens` 共享同一份物理权重（直接省一半）；如果端侧产品只服务中文+英文垂直指令（完全不需要泰语、希伯来语、阿拉伯语及冷门生僻字），可扫描目标语料将 15 万词表安全裁剪至 **3–5 万高频子词**（同步映射 Token ID 并做短周期微调），体积立刻砍掉 60%–70%。
2. **低秩矩阵分解（SVD / Truncated SVD）**：针对某个肥胖的全连接层 `W ∈ R^(m × n)`，当其奇异值衰减很快时，将其近似分解为两个瘦矩阵的乘积 `W ≈ U_r × V_r`（其中 `U_r ∈ R^(m × r)`，`V_r ∈ R^(r × n)`）。只有当秩 `r < (m × n) / (m + n)` 时才能真正省参数和计算量。比如对于 `4096 × 4096` 矩阵，取 `r = 1024`，参数量从 `16.8M` 降至 `8.4M`（直接腰斩）。

```python
import torch

def low_rank_factorize(W: torch.Tensor, keep_energy: float = 0.90):
    """按奇异值能量保留率执行截断 SVD 分解"""
    U, S, Vh = torch.linalg.svd(W.float(), full_matrices=False)
    energy = torch.cumsum(S ** 2, dim=0) / torch.sum(S ** 2)
    r = int(torch.searchsorted(energy, keep_energy).item()) + 1
    m, n = W.shape
    orig = m * n
    comp = r * (m + n)
    print(f"原始 {m}x{n} ({orig/1e6:.2f}M) | 保留能量 {keep_energy:.0%} → 秩 r={r} | 分解后 {comp/1e6:.2f}M (比值={comp/orig:.2f}x)")
    # 若 comp >= orig 说明该层满秩严重，不适合低秩分解
    return U[:, :r] * torch.sqrt(S[:r]), torch.sqrt(S[:r]).unsqueeze(1) * Vh[:r, :]

# 构造带一定低秩结构的演示矩阵
A_true = torch.randn(1024, 128) @ torch.randn(128, 1024) + 0.05 * torch.randn(1024, 1024)
U_r, V_r = low_rank_factorize(A_true, keep_energy=0.95)
```

---
## 阶段四：深入——ONNX 导出、图优化、TensorRT 与 NPU 编译（第 21–26 课）

### 第 21 课 `【核心必学】` 导出干净的 ONNX 图：dynamic_axes、Opset 选择与控制流修复
#### 核心内容

**一句话：dynamic_axes、Opset 选择与控制流修复。**

> 🖼️ **配图占位（P-457）**：`assets/illustrations/model-compression-quantization-edge-ai-course/03-onnx-tensorrt-npu-compiler.webp`（16:9）—— 计算图导出 ONNX、算子融合编译并部署至 GPU/手机/车机 NPU 端侧推理图。

从 PyTorch 迈向跨平台部署的第一步，几乎都是导出 **ONNX（Open Neural Network Exchange）**。一张“脏”的 ONNX 图会充满冗余的 `Shape → Gather → Unsqueeze → Cast` 碎片，轻则导致 NPU 编译报错，重则触发静默回退让性能暴跌。

导出前务必做好四件基本功：

1. **务必 `model.eval()` + `torch.inference_mode()`**：关闭 Dropout、冻结 BN 统计量，否则每次导出结果都在随机漂移。
2. **选对 Opset 版本**：**不要盲目追最新 Opset**。服务器端 TensorRT 10.x 推荐 **Opset 17–19**；手机/嵌入式 NPU（RKNN、QNN、老版本 ONNX Runtime）最稳的黄金区间往往是 **Opset 12–16**。
3. **区分静态导出与动态导出**：端侧 NPU（RKNN、CoreML ANE、QNN）强烈偏好**固定静态 Shape**，编译器能把所有缓冲区地址在离线阶段写死；GPU/服务端 ONNX Runtime 和 TensorRT 则通过 `dynamic_axes` 支持可变 Batch 或可变序列长度。
4. **修复数据依赖控制流（if/for 陷阱）**：传统 `torch.onnx.export` 基于 Trace，遇到 `if x.sum() > 0:` 只会固化当时那条分支，把另一条分支彻底蒸发！解决办法是改写成张量算子 `torch.where`、避免 `.item()`/`.numpy()` 跳出图外，或使用 PyTorch 2.x 新一代 **`dynamo=True`（`torch.export`）** 导出器配合 `dynamic_shapes` 约束。

```python
import torch
import onnx

def export_clean_onnx(model, dummy_input, out_path="model.onnx", opset=17, dynamic=True):
    model.eval()
    kwargs = {}
    if dynamic:
        kwargs["dynamic_axes"] = {
            "input": {0: "batch", 2: "height", 3: "width"},
            "output": {0: "batch"}
        }
    with torch.inference_mode():
        torch.onnx.export(
            model,
            dummy_input,
            out_path,
            export_params=True,
            opset_version=opset,
            do_constant_folding=True,      # 导出期先折掉常量分支
            input_names=["input"],
            output_names=["output"],
            **kwargs
        )
    # 立即执行结构合法性检查
    proto = onnx.load(out_path)
    onnx.checker.check_model(proto)
    print(f"ONNX 导出并校验通过: {out_path} (Opset={opset}, IR={proto.ir_version})")
```

---

#### 核查与边界

### 第 22 课 `【核心必学】` 图优化与算子融合：Constant Folding、Conv+BN+ReLU 与 Polygraphy

刚导出的 `.onnx` 就像一份未优化的源码，真正的编译魔法来自**图优化（Graph Optimization）**与**算子融合（Operator Fusion）**。

- 为什么算子融合能带来显著加速（甚至 2×–4×）？
- 回到第 2 课的带宽墙：**未融合时**，执行 `Conv -> Bias -> BN -> ReLU` 需要 4 次独立启动 Kernel，每次都把巨大的中间特征图从片内 SRAM 写回慢速 DRAM 再读出来；**融合后**，整个复合链被编译成**1 个单一 Fused Kernel**，所有中间结果全程待在寄存器里，**DRAM 读写次数从 4 轮骤降到 1 轮，同时消除 3 次 Kernel 启动开销！**

常见四大必做图优化：

- **常量折叠（Constant Folding）**：把所有只依赖权重/常量的子图（如预先算好的 `anchors`、位置编码缩放、静态 Reshape 目标尺寸）在离线编译期直接算死成一个常数张量。
- **冗余消除（Dead Node & Identity Elimination）**：去掉连续的 `Transpose -> Transpose`、无意义的 `Cast(FP32->FP32)`、未使用的输出分支。
- **垂直算子融合**：`Conv + BN + Add(残差) + ReLU/SiLU`、`MatMul + Add + GELU`、`RMSNorm + Linear`、`QKV 投影合并`（把三个独立 Linear 拼成一个大矩阵乘）。
- **水平融合（Horizontal Fusion）**：把同输入的多分支 `1×1` 卷积拼接成一个更宽的卷积，提升计算并行度。

日常开发中，两把命令行瑞士军刀必备：**`onnxsim`（ONNX Simplifier）** 与 **`polygraphy`（NVIDIA 图调试工具）**。导出后立刻顺手洗一遍图：

```bash
# 1) 一键简化多余 Shape/Gather/Constant 子图并验证输出数值一致性
python -m onnxsim model_raw.onnx model_sim.onnx --overwrite-input-shape "input:1,3,640,640"

# 2) 用 Polygraphy 折叠常量并检查算子类型直方图（提前抓出 NPU 不支持算子！）
polygraphy surgeon sanitize model_sim.onnx --fold-constants -o model_clean.onnx
polygraphy inspect model model_clean.onnx --show layers
```

同时打开 **Netron** 可视化对比 `model_raw.onnx` 与 `model_clean.onnx`，你经常会看到上千个碎节点瞬间缩减成干干净净的几百个核心算子——养成每次导出都“先 simplify 再 inspect”的肌肉记忆，能省掉一半端侧排障时间。

---
### 第 23 课 `【核心必学】` ONNX Runtime 生产调优：Execution Providers、IO Binding 与绑核
#### 核心内容

**一句话：Execution Providers、IO Binding 与绑核。**

- 如果你的业务需要一套代码同时覆盖 **Windows 工控机（DirectML/OpenVINO）、Linux 服务器（CUDA/TensorRT）、macOS/iOS（CoreML）和 Android（XNNPACK/NNAPI）**，**ONNX Runtime（ORT）** 是最省心的跨平台基座。
#### 核查与边界

- 但默认配置往往远远跑不满硬件性能，必须掌握三个生产级调优杠杆：

1. **Execution Provider（EP）优先级链**：指定 `providers=["TensorrtExecutionProvider", "CUDAExecutionProvider", "CPUExecutionProvider"]` 时，ORT 会自动尝试按顺序卸载算子。**务必关注日志里的 Fallback 警告**，否则某个算子掉到 CPU 反而变慢。
2. **IO Binding 零拷贝**：默认 `session.run(None, {"input": np_arr})` 每次调用都会把 NumPy 数组从 CPU 内存 `cudaMemcpy` 到 GPU，算完再拷回 CPU，高并发小模型上拷贝耗时甚至超过推理本身！使用 **`session.io_binding()`** 把输入/输出直接绑定到已预分配的 GPU 显存指针上，彻底消灭重复分配与无谓搬运。
3. **线程控制与大小核绑定（CPU 场景极关键）**：在 ARM 手机/工控机上，默认 ORT 会开启全部逻辑核心，导致**大核苦等小核完成同步栅栏（Barrier）**，吞吐不升反降。正确做法是设置 `intra_op_num_threads` 等于**性能大核数量**（如 2 或 4）、`inter_op_num_threads = 1`，并将 `Spin` 自旋等待调优。

```python
import numpy as np
import onnxruntime as ort

def create_tuned_ort_session(onnx_path, use_cuda=True):
    opts = ort.SessionOptions()
    opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    opts.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
    opts.intra_op_num_threads = 4          # 绑定物理大核数，切忌盲目开满
    opts.inter_op_num_threads = 1
    opts.add_session_config_entry("session.intra_op.allow_spinning", "1")
    # 离线缓存优化后的图，加速二次冷启动
    opts.optimized_model_filepath = onnx_path + ".opt.onnx"

    providers = ["CUDAExecutionProvider", "CPUExecutionProvider"] if use_cuda else ["CPUExecutionProvider"]
    return ort.InferenceSession(onnx_path, sess_options=opts, providers=providers)

def run_with_iobinding(sess, gpu_input_ortvalue, out_name="output"):
    binding = sess.io_binding()
    binding.bind_ortvalue_input("input", gpu_input_ortvalue)
    binding.bind_output(out_name, device_type="cuda", device_id=0)
    sess.run_with_iobinding(binding)
    return binding.get_outputs()[0]  # 仍留在 GPU 显存上，零回拷！
```

---
### 第 24 课 `【进阶精通】` NVIDIA TensorRT 深度精通：trtexec、精度构建、动态 Shape 与插件
#### 核心内容

**一句话：trtexec、精度构建、动态 Shape 与插件。**

- 在 NVIDIA 桌面 GPU 与 **Jetson Orin 车规/机器人平台**上，**TensorRT** 是毫无疑问的高性能推理引擎。
- 它会针对你手头这块具体 GPU 的 SM 数量、L2 缓存大小和 Tensor Core 世代，**现场实测搜索成百上千种融合 Kernel 实现，挑出最快的一套固化成 `.engine` 二进制计划文件**。

**四大核心工程铁律**：

1. **Engine 强绑定硬件与版本**：在 RTX 4090 上编出来的 `.engine` 无法放到 Jetson Orin 上跑，甚至升级 TensorRT 小版本后也需要重编。**量产正确姿势是在 CI/目标设备上现场编译，或分发版本锁定容器**。
#### 核查与边界

2. **动态 Shape 的 Optimization Profile**：对于动态 Batch/分辨率，编译期必须明确给出三档边界：`minShapes`（最小）、`optShapes`（**最常见线上尺寸，TRT 按它调优最快 Kernel！**）、`maxShapes`（分配最大工作空间显存）。不要把 `maxShapes` 设得过大浪费宝贵显存。
3. **显式量化（Q/DQ）取代老旧隐式校准**：TensorRT 10.x 已全面拥抱 **Explicit Quantization（Strongly Typed）**——先用 **NVIDIA ModelOpt**（支持 PTQ/QAT/SmoothQuant/AWQ/FP8）在 PyTorch 导出带标准 `QuantizeLinear / DequantizeLinear` 节点的 ONNX，再由 `trtexec` 直接编译，可控性和精度透明度远胜黑盒隐式 INT8。
4. **计时缓存与快速迭代**：构建大型 Engine 动辄 5–15 分钟，务必加上 `--timingCacheFile=timing.cache` 保存调优结果，二次构建时间直接缩水 70%。

```bash
# 1) 快速基准测试：FP16 + 动态 Shape Profile + 计时缓存 + 逐层耗时 Profile
trtexec --onnx=yolov8s_sim.onnx \
        --saveEngine=yolov8s_fp16.engine \
        --fp16 \
        --minShapes=images:1x3x640x640 \
        --optShapes=images:1x3x640x640 \
        --maxShapes=images:4x3x640x640 \
        --timingCacheFile=trt.timing.cache \
        --dumpLayerInfo \
        --exportProfile=layer_profile.json \
        --warmUp=1000 --duration=5

# 2) 编译已包含 Q/DQ 显式量化节点的 INT8/FP8 ONNX 引擎
trtexec --onnx=model_qdq.onnx \
        --saveEngine=model_int8.engine \
        --stronglyTyped \
        --memPoolSize=workspace:2048MiB
```

当模型包含 TensorRT 原生不支持的算子（如自定义稀疏点云体素化、特殊 CUDA 融合注意力），不要强行切回 PyTorch CPU！可以编写继承 `IPluginV3` 的自定义 CUDA Plugin 注册进 Engine，保持整张图全程驻留 GPU 零拷贝执行。

---
### 第 25 课 `【核心必学】` 手机、车机与嵌入式 NPU 生态实战：CoreML、QNN、RKNN、LiteRT、NCNN

真正把算法送上亿万台终端设备，你必须熟知五大主流硬件阵营的**官方最优通道**与各自脾气：

| 目标平台 / 芯片 | 官方首选栈 | 量化与转换链路 | 硬件偏好的数据/量化细节 |
| :--- | :--- | :--- | :--- |
| **Apple（iPhone/iPad/Mac）** | CoreML（ANE + Metal GPU）/ MLX | PyTorch → `coremltools` (`.mlpackage`) | ANE 偏爱 **静态 4D NCHW、W8A16 或 4-bit Palettization（聚类查表）** |
| **高通骁龙（手机/车机 HTP）** | **Qualcomm QNN / SNPE** | PyTorch → **AIMET** 校准 → ONNX → `qnn-onnx-converter` → Context Binary | HTP 擅长 **W8A8/W8A16（激活非对称 + 权重逐通道对称）** |
| **瑞芯微 RK3588 / 嵌入式 Linux** | **RKNN-Toolkit2 + Runtime** | 简化 ONNX（Opset 12–16）→ `.rknn` + RGA 硬件前处理 | 必须**静态 Shape**；把检测头 Decode/NMS 移出图外用 C++ 跑 |
| **Android 通用 / 端侧小模型** | **LiteRT**（原 TFLite）/ **ExecuTorch** | PyTorch → `.tflite` 或 `.pte`（Delegate 派发 NPU/GPU） | 关注算子 Delegate 覆盖率，避免大量 Fallback |
| **纯 ARM CPU（极低成本/跨平台）** | **NCNN / MNN / llama.cpp** | ONNX/PyTorch → `.param/.bin` 或 `.gguf` | 无第三方重依赖（仅数百 KB），深度榨干 **ARM NEON / FP16 / i8mm** |

三条几乎通吃所有 NPU 的跨平台“保命法则”：

1. **优先选择 NHWC / NCHW 与硬件一致的布局**：很多移动 NPU 原生是 NHWC（Channel-Last），如果首尾频繁插入 `Transpose` 重排，单靠内存搬运就会白吃 2–4 ms。
2. **用基础算子替代花哨算子**：尽量把 `HardSwish`、`GELU`、`Dynamic Slice`、`GridSample`、`5D Permute` 检查一遍——NPU 的硬件电路不是通用 CPU，**最爱 `Conv2d`、`DepthwiseConv`、`MatMul`、`Add`、`Relu/Silu`、`AvgPool`、`Concat`**。
3. **NPU 离线量化须导出并锁定 Encoding**：特别是高通 QNN 与瑞芯微 RKNN，尽量使用 **hybrid quantization（混合精度）** 手动把敏感的检测头回归分支、Attention Softmax、LayerNorm 锁定为 FP16，核心主干跑 INT8，往往能以不到 10% 的延迟代价追回 95% 的精度掉点。

---

### 第 26 课 `【进阶精通】` 异构执行与算子回退陷阱：消灭吞吐腰斩 5× 的 CPU↔NPU 乒乓拷贝

端侧部署常见问题：**“全模型跑在纯 CPU 上也许要 25 ms，全模型跑在 NPU 上只要 6 ms，但 95% 跑 NPU + 5% 回退 CPU，经常能慢到 45 ms！”** 这就是恐怖的 **Operator Fallback（算子回退）与异构乒乓拷贝（Ping-Pong Copy）陷阱**。

为什么 1 个小算子就能拖垮整张图？拆解一下时间账单：

1. **图切碎（Graph Partitioning）**：假设 NPU 算到第 38 层遇到了一个不支持的 `GridSample` 或动态 `ScatterND`，编译器被迫把整张图斩成三段：`子图 A (NPU)` → `子图 B (CPU)` → `子图 C (NPU)`。
2. **数据同步与内存搬运**：NPU 必须先停下来发中断通知 CPU，等待缓存刷写（Cache Flush/Invalidate）；如果是分立内存还得跨总线搬运张量。
3. **格式与精度双重转换**：NPU 内部常是专有的分块排布（如 `NC1HWC0`）+ `INT8`，CPU 算子要求标准 `NCHW` + `FP32`——于是来回就要做 **“反分块 + 反量化 → CPU 单核慢算 → 重新量化 + 重新分块”**，仅这一套折腾就能吞掉 15–30 ms！

**诊断与根除四步法**：

- **第一步：导出分区报告**。在 CoreML 用 Xcode Compute Plan（绿色是 ANE、黄色是 GPU、灰色是 CPU）；在高通 QNN 看 `qnn-net-run` 的 op 派发图；在 RKNN 用 `init_runtime(perf_debug=True)`；在 TRT 看 `dumpLayerInfo`。
- **第二步：揪出“首尾无关”的罪魁祸首**。90% 的图切碎都发生在**预处理/后处理尾巴上**（比如 YOLOv8 的 DFL Decode、NMS、Resize、Sigmoid 后接 TopK）。立刻把它们**从图导出里砍掉**，改由 C++（NEON/SIMD）在 CPU 上算那几千个框，NPU 瞬间恢复 100% 单图纯净运行！
- **第三步：算子等价改写**。例如：把 `1D/5D` 张量操作降维成标准 `4D NCHW`；把带动态边界的 `Slice` 改成静态 `Conv(1×1)` 或固定步长索引；把 `LayerNorm` 中触发 FP32 回退的大数均值方差改成硬件友好等价实现。
- **第四步：做“整体耗时决策”**。如果某个极小模型（< 2 ms）前后拷贝就占了 1.5 ms，不必强行上 NPU，**直接用 MNN/NCNN/XNNPACK 跑 ARM CPU 大核，往往延迟更低且省掉 NPU 唤醒功耗！**

---

## 阶段五：精通——精度对齐、端侧极致优化与工程落地（第 27–32 课）

### 第 27 课 `【核心必学】` 逐层精度对齐取证：余弦相似度、SNR 定位与敏感层混合精度
#### 核心内容

**一句话：逐层精度对齐取证：余弦相似度、SNR 定位与敏感层混合精度。**

当你把 PyTorch FP32 模型转为 ONNX/TensorRT/NPU 量化版，一旦发现指标掉点（比如目标检测 mAP 从 52.3 跌到 46.1，或者 OCR 频频认错字），不要盲目调超参。高手排障靠的是**法医级逐层精度对齐（Layer-by-Layer Forensics）**。

标准定位流程只需 3 步：

1. **锁定 Golden 输入与基准输出**：固定一份真实的预处理后 `.npy` 张量作为输入（**排除任何预处理差异**），分别 dump 出 PyTorch FP32（Golden 参考）与目标量化引擎每一层中间节点的输出张量。
2. **双指标扫描每层误差**：
   - **余弦相似度（Cosine Similarity）**：衡量向量方向是否跑偏。正常 INT8 层通常 **> 0.995**；如果某一层突然从 `0.997` 断崖式跌破 `0.95`，**它就是“第一作案现场”！**
#### 核查与边界

   - **相对 SNR（dB）与最大绝对误差（Max Abs Diff）**：防止出现方向没偏但幅度整体放大 10 倍或局部溢出成 `NaN/Inf` 的隐蔽 Bug。
3. **手术刀式混合精度回退（Mixed-Precision）**：不要把整网退回 FP16！只把刚才抓到的那 2–5 个敏感层（常见累犯：**首层卷积、检测/分类最终投影头、`Softmax`、`LayerNorm`、`Sigmoid`/`SiLU` 尖峰层、以及跨尺度 `Concat` 前的投影**）单独设为 FP16/FP32，其余 95% 计算层依然跑高速 INT8。

下面是一段直接可用的**逐层误差扫描取证脚本**，能一秒钟打印出整张网里谁在“投毒”：

```python
import numpy as np

def layer_forensics(golden_outputs: dict, quant_outputs: dict, cos_thresh=0.99):
    print(f"{'Layer Name':<34} {'CosSim':>9} {'SNR(dB)':>9} {'MaxErr':>10} {'Status'}")
    print("-" * 76)
    first_bad = None
    for name, g in golden_outputs.items():
        if name not in quant_outputs:
            continue
        q = quant_outputs[name]
        gf = g.astype(np.float64).ravel()
        qf = q.astype(np.float64).ravel()

        if not np.all(np.isfinite(qf)):
            print(f"{name:<34} {'NaN/Inf':>9} {'-inf':>9} {'INF':>10}  [CRITICAL 溢出!]")
            first_bad = first_bad or name
            continue

        denom = max(np.linalg.norm(gf) * np.linalg.norm(qf), 1e-12)
        cos = float(np.dot(gf, qf) / denom)
        err = gf - qf
        snr = 10.0 * np.log10(max(np.sum(gf ** 2), 1e-12) / max(np.sum(err ** 2), 1e-12))
        max_err = float(np.max(np.abs(err)))

        flag = "OK" if cos >= cos_thresh and snr >= 22 else "SUSPECT"
        if flag == "SUSPECT" and first_bad is None:
            first_bad = name
        print(f"{name:<34} {cos:>9.5f} {snr:>9.2f} {max_err:>10.5f}  {flag}")

    print("\n第一误差爆发层定位:", first_bad or "未发现异常（全层对齐良好）")
```

> **切记先排查 NaN/Inf 再看余弦相似度**：有时 FP16 溢出只坏了一个元素，平均误差看起来不大，但后续经过一次 GlobalPool 或 Softmax 就会瞬间污染整张特征图。

---
### 第 28 课 `【进阶精通】` 端侧小 LLM 极致加速：投机解码、KV 压缩与上下文管理

- 在第 2 课我们算过：在手机和边缘盒子上跑 Batch=1 的小 LLM，**本质是严重吃不满算力的“搬砖工”（Memory-bound）**。 每次吐 1 个 Token，芯片都要把整份几 GB 的权重从 LPDDR 搬一遍。 有没有办法让**搬 1 次权重，却一次吐出 2–4 个 Token**？
- 答案是端侧性价比极高的**投机解码（Speculative Decoding）**！

核心原理非常讨喜（且**数学上保证输出分布与原模型 100% 无损一致**）：

1. **草稿器（Draft Model）飞速猜词**：用一个极小的草稿头（如 `EAGLE-2`、`Medusa` 多头并行预测，或仅 0.1B 的同词表小模型，甚至针对端侧 RAG/摘要的 **N-gram 查表草稿 Prompt Lookup**），瞬间往前猜 `K = 4` 个候选 Token。
2. **目标模型（Target Model）并行验证**：把这 4 个候选拼在一起做一次 **Batch/Seq=4 的并行前向验证**。因为端侧 Decoding 严重带宽受限，验证 4 个 Token 的搬运时间**几乎等同于验证 1 个 Token**。
3. **接受/拒绝采样**：只要前 3 个猜对了，你就白赚了 3 个 Token（有效吞吐瞬间提升 **1.8×–2.6×**）；猜错的那一位直接用目标模型修正，并截断重来。

在端侧配合以下三招上下文工程，体验再上新台阶：

- **Prompt Prefix Caching（系统提示词 KV 缓存固化）**：端侧智能助手/车机指令的 System Prompt 几乎万年不变。提前在冷启动后预计算好 KV 并留在内存池，用户每次说话直接跳过 Prefill，**首字延迟（TTFT）从 800 ms 骤降至 120 ms**！
- **Sliding Window + Attention Sink**：保持最前 `4` 个“注意力锚点 Token”不丢，中间超长历史滑窗淘汰，防止手机运行 30 轮对话后 KV Cache 撑爆内存或引发精度崩溃。
- **KV Cache INT8 / FP8 压缩**：内存立省一半，在端侧长文本问答中兼顾召回与速度。

用几行数学公式就能估算**投机解码的预期加速比**（假设单步猜 `γ` 个词，草稿耗时仅为目标模型一步的 `c` 倍，平均接受率 `α ∈ [0, 1]`）：

- 每次验证步骤平均吐出的有效 Token 数：`E[tokens] = (1 - α^(γ + 1)) / (1 - α)`
- 每次验证步骤的总耗时倍率：`T_step = γ × c + 1`（当草稿极小如 EAGLE/N-gram 时，`c ≈ 0.03–0.08`）
- **理论加速比 ≈ E[tokens] / (γ × c + 1)**

| 场景类型 | 平均接受率 `α` | 草稿步长 `γ` | 草稿开销 `c` | 预期端侧解码加速比 |
| :--- | :--- | :--- | :--- | :--- |
| 代码补全 / JSON 提取 | `0.85` | 4 | 0.05 | **~2.6×**（高度可预测，收益爆炸） |
| 端侧 RAG 文档摘录 | `0.78` | 4 | 0.02（Prompt Lookup） | **~2.9×**（零额外草稿权重内存） |
| 自由创意闲聊 | `0.50` | 3 | 0.06 | ~1.5×（收益适中，注意控制功耗） |

因此端侧部署时，**先上 Prompt Lookup（N-gram 查表投机）几乎是零内存代价的白嫖提速**，然后再评估是否值得额外常驻一个小型 Draft 模型。

---
### 第 29 课 `【核心必学】` 内存池、DMA-BUF 零拷贝与硬件加速前后处理
#### 核心内容

**一句话：内存池、DMA-BUF 零拷贝与硬件加速前后处理。**

- 在端侧视频与视觉项目里，无数工程师把模型从 30 ms 优化到 8 ms 之后欢欣鼓舞，结果一接上摄像头跑全链路，总耗时居然还是 **32 ms**！
- 打开 Perfetto / `tegrastats` 一看：模型只花了 8 ms，而 **Python/OpenCV 的 `cv2.cvtColor` + `cv2.resize` + `float32 / 255.0` + 内存拷贝吃掉了整整 24 ms，外加狂吃两颗 CPU 大核！**

端侧高帧率工程核心原则是：**把图像从摄像头传感器到 NPU 张量的整条路径做成“零拷贝 + 硬件卸载”**：

1. **硬件前处理卸载（ISP / RGA / GPU / VIC）**：
   - 在瑞芯微 RK3588 上用 **RGA（2D 硬件光栅图形加速单元）** 直接做 `NV12(YUV) → RGB + Letterbox Resize + 旋转`，耗时通常 < 1 ms 且 CPU 占用接近 0。
   - 在 Jetson Orin 上用 **NVIDIA VIC / CUDA Kernel** 将颜色转换、缩放、归一化（`(x - mean) / std`）与 HWC→CHW 排布**融合成 1 个 GPU Kernel**；
   - 在 Android/iOS 上用 **OpenCL / Vulkan / Metal Compute Shader** 替代 CPU OpenCV；
   - 若不得不在 CPU 做，至少改用 **libyuv + ARM NEON 查表归一化**。
2. **DMA-BUF / 统一物理内存零拷贝**：摄像头驱动分配的 `DMA-BUF` 文件描述符直接映射给 RGA 与 NPU 输入句柄（如 RKNN `rknn_create_mem_from_fd`、TensorRT Zero-Copy），整条管道零 `memcpy`。
3. **预分配静态内存池（Pre-allocated Memory Pool）**：推理主循环内**严禁高频 `malloc`/`new`/创建大对象**。启动阶段一次性预分配好输入缓冲池、中间 Ping-Pong 缓冲和输出解析区，避免内存碎片和周期性 GC/缺页中断造成的 P99 尖刺抖动。
4. **融合“量化输入”**：如果端侧 NPU 输入是 `UINT8 [0, 255]`，直接在模型导出时把均值方差吸收到首层卷积权重/Bias 里，**彻底免除逐像素 `float32` 归一化循环**，光这一项就能把前处理带宽砍掉 **4 倍**。

对比一条 1080p 摄像头帧经过传统 OpenCV 管道与零拷贝硬件管道的时间账单（以典型 RK3588 / 手机 SoC 测算）：

| 流水线阶段 | 传统 Python/OpenCV + 多次拷贝 | 零拷贝 + 硬件卸载（RGA/CUDA/Metal） |
| :--- | :--- | :--- |
| `NV12 → RGB` + Resize + Letterbox | 11–18 ms（占满 1–2 颗 CPU 核） | **0.6–1.2 ms（RGA/VIC 硬件完成）** |
| `/255.0` 归一化与 HWC→CHW | 6–10 ms（FP32 内存暴涨 4×） | **0.0 ms（融合进首层卷积/Quant 参数）** |
| 输入拷贝至 NPU/GPU | 2–4 ms（`memcpy`） | **0.0 ms（DMA-BUF 句柄直通）** |
| NPU 模型纯推理（YOLO INT8） | 7.5 ms | 7.5 ms |
#### 核查与边界

| **端到端总延迟** | **26.5–39.5 ms（跑不满 30 FPS）** | **~8.5 ms（轻松跑满 60+ FPS）** |

记住端侧性能黄金公式：**当模型纯推理压进 10 ms 后，继续抠量化带来的收益往往只有 1 ms，而把前后处理和拷贝改成硬件零拷贝，动辄直接砍掉 15–20 ms！**

---
### 第 30 课 `【进阶精通】` 温控降频、电池功耗与多模型协同调度

很多 Demo 在会议室空调下展示 30 秒表现良好，一交到客户手上装进夏天烈日下的车机中控或封闭外壳的工业相机里，**跑不到 5 分钟帧率直接腰斩、画面卡成 PPT，甚至触发过热保护直接杀进程**。这就是端侧量产必考题：**温控墙（Thermal Throttling）与稳态功耗管理**。

工程级热设计与多模型调度策略：

1. **只信 15–30 分钟稳态压测（Sustained Benchmark）**：用脚本同时记录 `FPS`、`P99 延迟`、芯片温度（`thermal_zone`）、NPU/GPU 频率与整机电流（mA/W）。区分“峰值性能（Burst）”与“不降频可持续性能（Sustained）”。
2. **多模型时间片协同与异构错峰**：一台扫地机/座舱里可能同时跑 **唤醒词 KWS（常驻）+ 目标检测 YOLO（15–30 FPS）+ 语音识别 ASR（按需）+ 端侧小 LLM（对话时触发）**。
   - **空间与算力解耦**：轻量常驻唤醒放极低功耗的 **DSP / Micro-NPU（几十毫瓦）**，只有被唤醒后才上电主 NPU；
   - **内存优先级与优雅卸载（Eviction）**：收到系统低内存回调（如 Android `onTrimMemory`）时，优先释放闲置大模型的 KV Cache 或用 `mmap` 让 OS 安全换出只读权重页，绝不能让高实时避障视觉进程被 OOM Killer 干掉。
3. **动态帧率与分辨率退化（Graceful Degradation）**：建立温度状态机——当芯片结温突破阈值（如 75 °C）时，主动将非关键视觉检测从 30 FPS 平滑降为 15 FPS（或检测分辨率 640→480），用可控轻微降质换取**永不卡死、永不宕机**。
4. **避免大小核与空转功耗**：推理线程在等待摄像头下一帧时必须用条件变量/信号量休眠，**不要用 `while(1)` 自旋空转**白烧电池。

一个简单可靠的**端侧温控分级降级状态机**可以直接落地到 C++/Python 主循环中：

| 温度档位（SoC 结温） | 触发滞回区间 | 调度动作 | 用户感知影响 |
| :--- | :--- | :--- | :--- |
| 绿灯（正常 `< 68 °C`） | 降温回 `< 63 °C` 恢复 | 视觉满帧 30 FPS（640）+ LLM 正常解码 | 满血体验 |
| 黄灯（预警 `68–78 °C`） | 降温回 `< 72 °C` 恢复 | 视觉降为 20 FPS；LLM 限制 `max_tokens` 与草稿步长 | 几乎无感，稳住温度斜率 |
| 红灯（过热 `> 78 °C`） | 降温回 `< 72 °C` 恢复 | 视觉降为 10–15 FPS（480）；暂缓非关键后台任务 | 略微降质，**杜绝卡死与过热关机** |

> **工程细节：须加滞回区间（Hysteresis）。** 如果在 `75 °C` 既触发降频又触发恢复，芯片温度在 `74.9 ↔ 75.1 °C` 之间抖动会导致帧率与分辨率每秒频繁切换。加上 5–6 °C 的恢复迟滞带，系统才会稳定运行。

---

### 第 31 课 `【进阶精通】` 端到端综合实战：边缘视觉检测 + 小 LLM 语音助手全链路压缩与部署

让我们用一道贴近真实量产的**双模态端侧综合项目**，把全书 30 课的技能彻底串成闭环：**在一部 6 GB 可用内存的边缘主机/Jetson Orin 或 RK3588（假设功耗预算 ≤12 W）上，同时部署一套“实时缺陷/目标检测视觉管道 + 离线小 LLM 报告与交互助手”**。

#### 第一步：预算拆解与架构选型（应用第 1–5 课）
- **视觉通道**：选轻量单阶段检测器 `YOLO11s`（~9.4M 参数，原生硬件友好 `Conv/SiLU`，640×640 静态输入），目标稳态 **≥ 30 FPS（≤ 33 ms，其中纯推理 ≤ 12 ms）**。
- **端侧 LLM 通道**：选带 GQA 的 `Qwen2.5-3B-Instruct`（原 FP16 占 6 GB 直接爆内存），经压缩后目标 **内存 ≤ 2.4 GB、解码 ≥ 15 tok/s**。
- **总内存水位核算**：视觉 INT8 Engine（~35 MB 运行时）+ LLM INT4（~1.7 GB 权重 + ~0.5 GB KV/激活缓冲）+ 系统预留（~1.2 GB）≈ **3.4 GB / 6.0 GB**，留有充裕安全余量防 LMK。

#### 第二步：模型压缩与量化闭环（应用第 7–19 课）
1. **视觉模型**：先导出静态 Opset 16 ONNX，将 `DFL Decode + NMS` 剥离到 C++ 端侧后处理；收集 500 张覆盖白天/低照/逆光/遮挡的真实产线图做 **INT8 KL/MSE 校准**；用第 27 课 `layer_forensics` 抓出检测头回归层余弦相似度偏低，单独保留为 **FP16 混合精度**；若 mAP50 仍掉 > 0.8%，启用 BN 折叠 + 3 Epoch QAT 微调追平基准。
2. **小 LLM**：先用垂直巡检报告语料配合开源强教师做拒绝采样 SFT 蒸馏精简输出（将平均回复从 350 字压到 120 字结构化 JSON，端侧体验快 3 倍）；再做 **AWQ INT4（`g=128`）** 或 **GGUF Q4_K_M** 量化，并启用 KV Cache FP8/INT8 与 System Prompt 前缀 KV 固化。

#### 第三步：编译、零拷贝管道与验收清单（应用第 21–30 课）
```text
[验收上线 Gate Checklist — 未全部绿灯禁止发布]
[ ] 1. 视觉模型与 LLM 均保留 FP16 Golden 基线与同输入逐层 CosSim 报告（关键层 > 0.99）
[ ] 2. 端侧量化集覆盖至少 3 类极端长尾场景（夜间/遮挡/异常格式 Prompt），无 NaN/死循环
[ ] 3. NPU Profiler 确认主干 100% 驻留 NPU/GPU，零无意义 CPU↔NPU 乒乓回退
[ ] 4. 前处理已融合归一化/硬件加速，推理循环内零动态 malloc，稳态 RSS 曲线完全走平
[ ] 5. 连续 20 分钟双模型并发压测：最高结温受控、稳态 FPS ≥ 28、LLM 解码不低于目标底线
[ ] 6. 权重加密/校验与开源许可证清单归档，核心敏感图像音频 100% 本地闭环不出端
```

#### Lv1｜零基础最小版

做什么：比较原模型与量化模型的关键指标，发现精度或校准误差退化就阻止端侧发布。

最低版本：Python 3.11+。建文件：`python -c "from pathlib import Path; Path('quant_gate.py').write_text('', encoding='utf-8')"`。

```python
baseline = {"accuracy": 0.91, "recall": 0.87, "p95_ms": 48.0, "model_mb": 268.0}
candidate = {"accuracy": 0.902, "recall": 0.858, "p95_ms": 22.0, "model_mb": 71.0}
MAX_DROP = {"accuracy": 0.015, "recall": 0.02}

def release_gate(base: dict, quant: dict) -> dict:
    problems = []
    # 端侧发布先看任务质量，不能因为体积缩小四倍就忽略召回下降
    for metric, limit in MAX_DROP.items():
        drop = base[metric] - quant[metric]
        if drop > limit:
            problems.append(f"{metric.upper()}_DROP:{drop:.3f}")
    # 模型要变小且延迟变快才有实际设备收益
    if quant["model_mb"] >= base["model_mb"] or quant["p95_ms"] >= base["p95_ms"]:
        problems.append("NO_RESOURCE_GAIN")
    # 量化产物必须能由编译器/运行时校验，禁止改成未知扩展名伪装
    if quant["model_mb"] <= 0:
        problems.append("EMPTY_MODEL")
    compression = base["model_mb"] / quant["model_mb"]
    return {"ok": not problems, "compression": round(compression, 2),
            "latency_gain": round(base["p95_ms"] - quant["p95_ms"], 1),
            "problems": problems}

report = release_gate(baseline, candidate)
assert report["ok"] and report["compression"] >= 3.5
print(report)
```

运行：`python quant_gate.py`。预期输出：`{'ok': True, 'compression': 3.77, 'latency_gain': 26.0, 'problems': []}`。

真实报错：把候选 `accuracy` 调到 `0.89` 会命中 `ACCURACY_DROP`；原因：掉点超过 1.5 个百分点。修法：先补校准集或换量化粒度，不要放宽门禁掩盖回归。

#### Lv2｜进阶升级（正规大厂分层）

```text
edge-compression/
├── datasets/{calibration,validation,slice_reports}/
├── pipelines/{ptq,qat,prune,distill}/
├── exporters/{onnx,tensorrt,npu}/
├── runtimes/{cpu,gpu,npu}/
├── evals/{accuracy,latency,energy,robustness}/
├── models/{fp32,int8,manifest}/
└── serving/{device_profiles,rollback}/
```

增量层实现对称逐张量量化，把浮点权重映射到 INT8，并显式阻断全零输入导致的除零。

```python
def quantize_int8(weights: list[float]) -> dict:
    if not weights:
        raise ValueError("empty_tensor")
    peak = max(abs(value) for value in weights)
    # 对称量化尺度只由最大绝对值决定，全零张量无需除零
    scale = peak / 127 if peak else 1.0
    # 截断到 int8 范围，避免极端离群值溢出成回绕值
    q_values = [max(-127, min(127, round(value / scale))) for value in weights]
    # 反量化误差可用于定位异常通道或校准集覆盖不足
    error = max(abs(value - q * scale) for value, q in zip(weights, q_values))
    assert error <= peak * 0.01, "QUANT_ERROR_TOO_HIGH"
    # 返回尺度、整数量化值与最大误差供发布门禁比对
    return {"scale": scale, "q": q_values, "max_error": error}

print(quantize_int8([0.7, -0.35, 0.09]))
```

#### Lv3｜准上线加固清单

- 配置隔离：模型来源、许可证、校准集路径与导出器参数写入清单；设备密钥和遥测地址不打包进模型文件。
- 可观测：记录模型哈希、精度、量化方法、校准集版本、各切片准确率、P95、功耗和内存峰值，线上可按设备回传健康摘要。
- 稳定性：校准/导出/端侧推理均设超时与内存上限，失败不覆盖上一可用模型；线程/队列有界，支持断点与优雅退出。
- 安全：权重优先 safetensors，检查哈希与许可证；输入尺寸、范围与整数溢出防护，禁止上传原始敏感图像音频。
- 迁移门禁：量化前后逐层误差、关键类别、鲁棒性和真实设备延迟都要测；NPU 不支持算子必须在导出阶段显式列出。
- 回滚：端侧保留签名 FP 或上一量化版本，灰度设备失败率触发自动回退；云端保留可复现转换脚本与环境锁文件。

验收：① 精度下降超阈值或模型体积没有变小时必须拒绝发布；② 空张量与零权重输入不能除零或产生 NaN。  
简历示例：建立 QAI 端侧发布门禁，模型体积缩小 73%，关键类召回保持 98.6%，边缘 P95 降低 54%。

---
### 第 32 课 `【求职考证】` 模型压缩与端侧 AI 部署工程师高频面试 10 题（含展开详解）
#### 核心内容

**一句话：模型压缩与端侧 AI 部署工程师高频面试 10 题（含展开详解）。**

准备冲刺算法压缩、推理引擎、芯片部署（NVIDIA/高通/华为/地平线/车企智能驾驶/手机厂商）岗位的读者，建议合上答案先自己口述一遍，再逐题展开核对核心得分点。

1. **面试题 1：为什么 LLM 在 Batch=1 解码阶段做 INT4 量化能提速约 3×，但同样压到 INT4 对大 Batch Prefill 或某些高分辨率 CNN 提速没那么明显？**
<details>
<summary>展开参考答案与加分点</summary>

- 用 Roofline 模型回答：LLM Batch=1 解码属于典型的 **Memory-bound（访存受限）**，算术强度（AI）只有约 1–4 OP/Byte（远低于芯片拐点），耗时几乎全花在从 DRAM/HBM 搬运权重；INT4 权重字节数是 FP16 的 1/4（加 Scale 约 1/3.5），搬运量直降所以速度接近线性暴涨。

而大 Batch Prefill 和高分辨率 3×3 卷积更容易处于 **Compute-bound（算力受限）**，此时瓶颈在 MAC 计算阵列；若硬件缺乏原生 INT4 计算核心或反量化（Dequant）指令本身消耗周期，加速比就会明显回落。
</details>

2. **面试题 2：对称量化与非对称量化各有什么优缺点？为什么端侧 NPU 普遍喜欢“权重对称逐通道 + 激活非对称逐张量”？**
<details>
<summary>展开参考答案与加分点</summary>

对称量化强制 `Z=0`，计算无交叉偏置项、硬件极简，适合近似零均值对称分布的权重；非对称量化允许 `Z≠0`，能完美贴合 ReLU `[0, +∞)` 或 SiLU 等偏态分布的激活，避免浪费一半整数刻度（SQNR 提升约 6 dB）。在 `Y = X × W` 中，权重逐输出通道（`N` 维）量化可把 `S_w[j]` 提取到求和循环外零开销计算；激活若逐输入通道（`K` 维）量化则卡在求和号内无法用整数累加器。因此“权对称 Per-Channel + 激非对称 Per-Tensor”是精度与硬件效率的黄金平衡点。
</details>

3. **面试题 3：6B 以上大模型做朴素 INT8 W8A8 PTQ 为什么经常直接崩溃？SmoothQuant 和 AWQ 分别怎么解决？**
<details>
<summary>展开参考答案与加分点</summary>

- 核心原因是 **Emergent Activation Outliers**：模型超 ~6B 后，激活中约 0.1%–1% 固定通道常年出现 20–100× 的极端峰值，直接撑大整张张量的 Scale，把 99% 正常通道压扁成 0/±1。
- **SmoothQuant** 面向 W8A8 全整数算力加速，通过数学等价变换 `(X/s)(sW)` 用平衡系数 `α`（常取 0.5）将激活的巨大尖峰平滑迁移到平缓的权重矩阵里。

**AWQ** 面向 W4A16 权重压缩，依据“激活幅值大的通道对应关键 1% 权重”，用逐通道缩放放大显著权重并缩小对应激活，免混合精度破坏对齐且跨领域泛化极稳。
</details>

4. **面试题 4：GPTQ、AWQ 与 GGUF Q4_K_M 在工程选型上如何取舍？**
<details>
<summary>展开参考答案与加分点</summary>

GPU/Jetson 服务端或边缘盒子（TensorRT-LLM / vLLM / SGLang）：优先 **AWQ**（校准快、不挑校准集、多领域稳、内核生态极成熟）；若追求特定垂直任务极致压缩或有高质量同域校准集，可对比 **GPTQ**（二阶 Hessian 误差补偿）。手机/Mac/纯 x86-ARM CPU（llama.cpp 生态）：优先 **GGUF Q4_K_M**（超级块双级缩放 + 自动保留敏感层到 6-bit），配合 `imatrix` 在低比特下稳健且跨平台零依赖。
</details>

5. **面试题 5：QAT 训练时为什么需要 STE（直通估计器）？为什么必须在 QAT 前折叠 BatchNorm？**
<details>
<summary>展开参考答案与加分点</summary>

量化算子中的 `round()` 导数几乎处处为 0，标准反向传播会使梯度断流导致权重无法更新；STE 前向严格执行取整截断模拟噪声，反向在有效范围 `[q_min, q_max]` 内把梯度原样直通放行（截断区外置 0），打通端到端优化。BN 折叠是因为真实推理时 `Conv+BN` 会合并成单一线性权重；若训练期不先折叠，BN 动态统计均值方差与权重缩放相互耦合，导致伪量化学到的 Scale 与实际部署图严重失配引发掉点。
</details>

6. **面试题 6：为什么很多“90% 稀疏度”的剪枝模型部署后没有加速？工程上应该怎么做？**
<details>
<summary>展开参考答案与加分点</summary>

非结构化剪枝只把零散元素置 0，权重矩阵维度完全没变，通用 GPU/NPU 密集矩阵乘引擎仍会按完整矩阵读数和计算，额外维护稀疏索引反而变慢。工程上有两条可行路线：一是在 Ampere+ NVIDIA GPU 上使用硬件原生的 **2:4 半结构化稀疏**（最多 2× 加速）；二是面向通用端侧 NPU 做**结构化通道/头/层剪枝**，物理缩小矩阵维度，并注意使用 DepGraph 联动剪裁耦合层且将通道数对齐到 8 或 16 的倍数。
</details>

7. **面试题 7：知识蒸馏中温度系数 `T` 起什么作用？为什么 KL 损失前面要乘 `T²`？**
<details>
<summary>展开参考答案与加分点</summary>

低温下 Softmax 会把非目标类别概率压得极小（几乎全 0），丢失教师判断出的类间相似性（暗知识）。提高温度 `T`（常用 2–8）可以平滑概率分布、放大负类间的相对信息。数学求导可知，logits 除以 `T` 后，KL 散度对 logits 的梯度幅度会缩小 `1 / T²` 倍；乘上 `T²` 可以把软标签损失梯度还原到与硬标签交叉熵 `CE` 相同的量级，避免高温度下软监督信号失效。
</details>

8. **面试题 8：模型部署到手机/车机 NPU 后反而比纯 CPU 慢 3 倍，你按什么顺序排查？**
<details>
<summary>展开参考答案与加分点</summary>

第一怀疑**算子回退（Operator Fallback）导致 CPU↔NPU 乒乓拷贝与图切碎**，立刻打开 Profiler/Compute Plan 查看算子派发与分区数量；第二检查是否有后处理（Decode/NMS/TopK）或不支持算子（GridSample/5D Transpose/Dynamic Slice）混在图内，将其剥离图外或等价改写；第三检查布局转换（NCHW↔NHWC）与频繁的数据重排；第四排查是否误开 CPU 全核线程导致大小核等待、或前后处理没走零拷贝/硬件加速（RGA/GPU/ISP），甚至小模型本身太小拷贝开销高于计算收益。
</details>

9. **面试题 9：INT8 量化后目标检测 mAP 掉了 6 个点，你的标准化排障步骤是什么？**
<details>
<summary>展开参考答案与加分点</summary>

1. **固定输入隔离变量**：用同一份 `.npy` 输入排查预处理（RGB/BGR、归一化、插值方式），并确认已调用 `model.eval()`。
2. **查数值异常**：检查是否有 NaN/Inf 或 FP16 溢出。
3. **审校准集**：确认没有分布偏移或假数据，并对比 MinMax、KL、MSE 三种量化方案。
4. **定位爆发层**：跑**逐层余弦相似度（CosSim）与 SNR 扫描**，找到第一个断崖式跌破 `0.99` 的层。
5. **回退敏感层**：首层卷积、检测头回归、Softmax/LayerNorm 等敏感层改回 FP16 做**混合精度回退**。
6. **仍不达标再升级**：上 BN 折叠 + 短周期 **QAT**；LLM 可改用 AWQ/SmoothQuant。
</details>

#### 核查与边界

10. **面试题 10：如何让一个端侧视觉 + 小 LLM 产品通过“真机量产级”性能与稳定性验收？**
<details>
<summary>展开参考答案与加分点</summary>

不要只测 10 秒峰值跑分！至少做到：① 分开统计 Mean/P50/P95/P99 端到端时延与首字 TTFT/解码 ITL；② 执行 **15–30 分钟连续稳态热压测**，观察结温与 DVFS 降频曲线；③ 监控峰值 RSS 与长跑内存曲线（验证静态内存池无泄漏、不触发 LMK 杀进程）；④ 配置多模型算力/内存优先级与温控降帧降分辨率状态机；⑤ 落地权重保护、隐私本地闭环与源模型许可证合规核查。
</details>

---
## 附录

### 附录 A：常见精度格式与压缩方案速查表

| 方案 / 格式 | 有效位宽（约） | 权重压缩比（较 FP16） | 精度损失风险 | 首选硬件与框架 |
| :--- | :--- | :--- | :--- | :--- |
| FP32 | 32 bit | 0.5× | 基准 | PyTorch 训练、Golden 参考、敏感累加 |
| FP16 / BF16 | 16 bit | 1.0× | 极低（注意 FP16 溢出） | TRT、CoreML、GPU 基线 |
| FP8 E4M3 | 8 bit | 2.0× | 极低 | Hopper / Ada / Blackwell、TRT-LLM |
| INT8 W8A8 (PTQ) | 8.1 bit | 1.98× | 低–中（LLM 需 SmoothQuant） | TensorRT、QNN HTP、RKNN、OpenVINO |
| INT8 W8A8 (QAT) | 8.1 bit | 1.98× | 极低 | 轻量 CNN/YOLO/KWS 量产首选 |
| W8A16 | 8.2 bit | 1.95× | 极低 | CoreML ANE、通用 GPU 权重压缩 |
| INT4 AWQ / GPTQ (g=128) | ~4.5 bit | ~3.55× | 低 | TensorRT-LLM、vLLM、Jetson Orin |
| GGUF Q4_K_M | ~4.9 bit | ~3.26× | 低 | llama.cpp（手机/PC CPU/Metal） |
| 2:4 稀疏 + FP8/INT8 | 等效减半计算 | 2.0×–4.0× | 中 | Ampere+ GPU Sparse Tensor Core |

### 附录 B：端侧部署常用 CLI 与诊断命令速查表

```bash
# 1) ONNX 校验与简化
python -c "import onnx; onnx.checker.check_model('model.onnx')"
python -m onnxsim raw.onnx sim.onnx --overwrite-input-shape "input:1,3,640,640"

# 2) Polygraphy 算子检查 / 常量折叠 / 精度逐层对比
polygraphy inspect model sim.onnx --show layers
polygraphy surgeon sanitize sim.onnx --fold-constants -o clean.onnx
polygraphy run clean.onnx --onnxrt --trt --fp16 --atol 1e-2 --rtol 1e-2 --trt-outputs mark all --onnx-outputs mark all

# 3) TensorRT 编译与性能分析
trtexec --onnx=clean.onnx --saveEngine=model.engine --fp16 --timingCacheFile=t.cache --dumpLayerInfo --exportProfile=prof.json

# 4) GGUF 转换与 imatrix 量化
python convert_hf_to_gguf.py ./hf_dir --outtype f16 --outfile model-f16.gguf
./llama-quantize --imatrix model.imatrix model-f16.gguf model-Q4_K_M.gguf Q4_K_M

# 5) 端侧温控与实时硬件监控
tegrastats --interval 1000                                     # NVIDIA Jetson
adb shell "cat /sys/class/thermal/thermal_zone*/temp"          # Android / Linux SoC
```


### 附录 C：端侧部署与量化常用工具开源生态清单

- **PyTorch 官方压缩**：`torchao`（现代 FP8/INT8/INT4 原生量化与剪枝）、`ExecuTorch`（移动端统一导出运行栈）
- **芯片原厂权威量化栈**：`NVIDIA ModelOpt`（TRT/TRT-LLM 显式量化/AWQ/SmoothQuant/QAT）、`Qualcomm AIMET`（HTP 必配 AdaRound/CLE）、`Intel NNCF`（OpenVINO 压缩）、`Rockchip RKNN-Toolkit2`
- **LLM 量化与端侧引擎**：`llm-compressor`、`AutoAWQ`、`gptqmodel`、`llama.cpp`（GGUF）、`MLX`（Apple Silicon）
- **跨平台轻量化与调试**：`ONNX Runtime`、`ONNX Simplifier`、`Polygraphy`、`Netron`、`NCNN`（腾讯）、`MNN`（阿里）、`LiteRT`（Google）、`torch-pruning`（DepGraph 结构化剪枝）

---

#### R3 定向补强 · model-compression-quantization-edge-ai-course

##### 结构图解：压缩不能只看模型文件
```text
┌────────────────────────┐
│ 基线：精度/延迟/内存   │
│          │             │
│          ▼             │
│ 校准数据→量化/蒸馏     │
│          │             │
│          ▼             │
│ 目标硬件内核与算子支持 │
│          │             │
│          ▼             │
│ 精度分层/温度/功耗回测 │
└────────────────────────┘
```
- 每个节点都要有基线：INT8 文件变小仍可能在目标 NPU 回退到慢算子；剪枝的稀疏结构不被硬件支持也不会加速。 量化校准集要覆盖实际输入分布，但不能用测试集调参；蒸馏学生可能放大偏见与幻觉。 校准失败时先看异常层/外点，而非直接改全模型。
- 图用于指导回退链：若某算子不支持，可选择 CPU 回退或保持 FP16，但必须在延迟和内存预算中验证，不把名义模型大小当真实常驻内存。 上板先跑无压缩基线，再保存功耗、温度、首帧和精度，任何优化都需“快且仍正确”双重证据。

## 实战要点与随身工具箱

干端侧部署多年，真正拉开新手和老兵差距的，往往不是会不会推公式，而是这几条用真金白银换来的随身绝招：

1. **先跑通“全链条最蠢基线”，再动第一刀量化**：拿到新模型的第一天，哪怕 FP32 只有 2 FPS，也要先把“预处理 → 推理 → 后处理 → 指标评估”全链路在目标设备上跑通并锁死 Golden 输出。永远不要同时改架构、改量化、改后处理！
2. **所有算子图里，把“头和尾”砍干净最省时间**：检测模型的 Decode/NMS、分割的 ArgMax/插值、OCR 的 CTC Beam Search，全都可以留在 C++ 端侧几百微秒算完。让 NPU 只干它最擅长的纯粹卷积与矩阵乘，多数图回退问题可直接消除。
3. **永远保留一套“30 秒回归验毒集”**：每次改量化参数、升级 TensorRT/RKNN SDK 或更新算子库，立刻用固定的 50 张难例图像或 30 条边界 Prompt 跑一遍回归。SDK 升级悄悄修好 1 个 Bug 同时引入 2 个数值偏差，是量产现场最常见的惊喜。
4. **遇到“奇怪掉点”，先怀疑数据预处理，再怀疑量化算法**：RGB/BGR 顺序、Letterbox 填充色（`114` vs `0`）、`bilinear align_corners=True/False`、Tokenizer 少加了 `<|im_start|>` 特殊符号——这四个低级错误制造的“掉点”比算法本身多得多。

### 典型事故复盘

<details>
<summary>案例 1：拿随机噪声图做 INT8 校准，测出 60 FPS 兴冲冲上线，现场识别率归零</summary>

**现象**：某实习生在交付 Jetson 视觉检测引擎时，嫌拷贝业务图片麻烦，用 `np.random.rand(1, 3, 640, 640)` 生成了 100 张噪声图跑 TensorRT INT8 校准，测速 62 FPS 后直接发版，结果现场产线误检率 100%。
**根因**：随机噪声激活均匀分布在很窄的区间，导致所有层学到的 Scale 与真实工业强反光场景相差十倍，真实特征图一进来大面积饱和截断。
**铁律**：**测速可以用假数据，但校准集必须用分层抽样的真实业务数据（覆盖高低照度、边界工况）**，且发版前强制走 Golden 验证集指标卡点。
</details>

<details>
<summary>案例 2：YOLO 检测头强行全 INT8 量化，框坐标明显抖动漂移</summary>

**现象**：RK3588 上将某检测模型全图 INT8 量化后，分类置信度看起来挺正常，但边界框（BBox）剧烈抖动，小目标 mAP 直降 8 个点。
**根因**：回归分支输出直接对应像素坐标偏移量，对微小的量化阶梯极其敏感，且最后几层卷积与 DFL 分布高度不均匀。
**铁律**：对检测/关键点/深度估计模型，默认对**回归头最后 1–3 层卷积启用 Hybrid FP16 混合精度**，并把 DFL/Decode 拆出 NPU 图外用 FP32 C++ 计算，通常仅增加 <1 ms 耗时即可追回绝大部分 mAP。
</details>

<details>
<summary>案例 3：手机端推理开满 8 线程，帧率反而比 4 线程慢了 42%</summary>

**现象**：某安卓旗舰机部署纯 CPU NCNN/ORT 语音模型，工程师直觉设 `num_threads = 8` 跑满八核，结果单帧延迟从 18 ms 恶化到 31 ms，手机还迅速发烫。
**根因**：现代手机 SoC 为“大核 + 中核 + 能效小核”异构架构，OpenMP/ORT 默认把矩阵分块均摊给 8 个核；计算快的超大核每层都要在屏障处干等极慢的小核算完，同时跨簇缓存一致性抖动暴增。
**铁律**：ARM 端侧推理默认**仅绑性能大核/中核（常用 2–4 线程）**，务必对 `1 / 2 / 4 / 6 / 8` 线程逐档实测选取延迟最低且功耗最低的甜点。
</details>

<details>
<summary>翻车案例 4：FP16 导出大模型直接吐出全屏 NaN，误以为量化算法有 Bug</summary>

**现象**：某团队把 BF16 微调好的视觉-语言多模态模型直接转 TensorRT `--fp16`，推理输出全为 `NaN`。
**根因**：BF16 指数位宽同 FP32（上限 `3.4×10^38`），训练期某层残差累加峰值达到 `85000` 毫无感觉；一转 FP16（上限 `65504`）瞬间上溢成 `Inf`，再经 Softmax `Inf/Inf` 全网沦为 `NaN`。
**铁律**：凡是由 BF16 转 FP16 的模型，第一时间用 `polygraphy` 扫描每层 `max|x|` 与 `isfinite`，定位超 `65504` 的层单独强制保留 FP32 累加或缩放残差因子。
</details>


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`NPU`** | Neural Processing Unit | 专做低功耗 AI 推理加速的芯片单元 |
| **`LLM`** | Large Language Model | 大语言模型，擅长理解和生成文字与代码 |
| **`FPS`** | Frames Per Second | 每秒画面帧数：越高越顺滑（常见 30/60/120 帧） |
| **`CUDA`** | Compute Unified Device Architecture | 英伟达显卡并行计算平台 |
| **`P99`** | 99th Percentile Latency | 99% 的请求都比它快，专门抓最慢 1% 长尾延迟 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`SoC`** | System on Chip | 片上系统：一颗芯片集成 CPU/GPU/NPU 等模块 |
| **`DMA`** | Direct Memory Access | 直接内存访问：不占 CPU 直接外设↔内存搬数据 |
| **`vLLM`** | vLLM | 高并发开源大模型推理引擎 |
| **`RAM`** | Random Access Memory | 运行内存（内存条）：程序干活时的临时桌面，断电数据清空 |
| **`RAG`** | Retrieval-Augmented Generation | 检索增强生成：先搜私域资料再让 AI 照着答，少瞎编 |
| **`OOM`** | Out Of Memory | 内存溢出：程序吃光内存被系统强杀 |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`P95`** | 95th Percentile Latency | 95% 的请求都比它快，比平均值更能暴露卡顿 |
