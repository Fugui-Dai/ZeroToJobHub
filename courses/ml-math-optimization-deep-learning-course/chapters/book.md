# 深度学习数学与优化算法精讲：线性代数、概率信息论、反向传播、归一化与现代优化器（32 课 + 3 附录）


> **学习与实验边界**：所有代码示例均使用纯 Python、NumPy 或标准 PyTorch（CPU 即可验证绝大多数数值与梯度性质，涉及 FP16/BF16 与显存的章节提供硬件无关的数值等价演示）。阅读时建议配合每课的「数值手算例」与「可运行验证脚本」亲手改动参数观察梯度与 Loss 变化，严禁跳过代码验证只背结论。

---

## 阶段一：零基础——线性代数、矩阵张量与微积分直觉（第 1–6 课）

### 第 1 课 `【零基础必修】` 课程全景与数学参数工具
#### 核心内容

**一句话：课程全景与数学参数工具。**

很多初学者学深度学习数学时容易陷入两个极端：要么抱着厚重的大学教材从公理证明一路啃到放弃，要么直接抄框架代码、遇到 `Loss = NaN` 或训练不收敛就只能盲目重启。真正能在工程与面试中打赢仗的学习路线只有一条——**把每一个数学概念都锚定在一个具体可观测的模型现象上**。

本课程共 32 课，分为五个循序渐进的阶段：

| 阶段 | 课次 | 核心模块 | 学完你能独立解决什么问题 |
| :--- | :--- | :--- | :--- |
| 阶段一：零基础 | 第 1–6 课 | 向量、矩阵变换、秩与 SVD、导数/梯度/雅可比/海森 | 看懂张量维度广播、LoRA 低秩直觉、多变量求导方向 |
| 阶段二：入门 | 第 7–13 课 | 概率分布、MLE/MAP、信息论交叉熵、KL、自动微分 | 推导 Softmax+CE 梯度、用 `gradcheck` 验算自定义算子 |
| 阶段三：进阶 | 第 14–20 课 | 激活函数、初始化方差、梯度稳定、归一化、正则化与泛化 | 设计 100 层不崩的残差块、区分 BN/LN/RMSNorm 陷阱 |
| 阶段四：深入 | 第 21–26 课 | SGD/动量/AdamW/Muon、LR 调度、AMP 混合精度 | 合理配置 Warmup、解耦权重衰减、梯累与 FP16/BF16 缩放 |
#### 核查与边界

| 阶段五：精通 | 第 27–32 课 | Scaling Law、μP、注意力稳定、训练排障、手写引擎、面试 | 定位 Loss Spike、用 100 行纯 Python 写出微自动微分引擎 |

下方内置 **深度学习数学与优化参数工具**。建议你先完成三个 1 分钟小实验：

1. **在「1. 优化器轨迹与余弦 LR」标签页**：把条件数 `κ` 拉到 `20`，学习率 `η` 拉到 `0.12`，观察红色 SGD 轨迹为何在陡峭方向剧烈撞墙震荡，而靛蓝色 AdamW 能平滑切向原点。
2. **在「2. Softmax 温度 · 交叉熵 · KL · PPL」标签页**：切换「One-Hot」与「标签平滑」，然后把温度 `T` 从 `0.25` 拖到 `2.50`，直观感受交叉熵、信息熵、KL 散度恒等式 `H(P, Q) = H(P) + KL(P ‖ Q)` 如何严丝合缝地成立。
3. **在「3. 训练曲线病症诊断树」标签页**：提前浏览真实训练中最常遇到的 6 类曲线异常形态，带着问题进入后续课程。

<!-- WIDGET:dl_math_opt_lab -->

为了确认本地实验环境就绪，你可以运行下面这段基线脚本，检查 Python、NumPy 与 PyTorch 版本以及基础矩阵计算精度：

```python
import numpy as np
import torch

print("NumPy:", np.__version__)
print("PyTorch:", torch.__version__)
print("CUDA available:", torch.cuda.is_available())

# 快速验证张量运算与自动求导闭环
w = torch.tensor([2.0, -3.0], requires_grad=True)
x = torch.tensor([1.5, 4.0])
y = (w * x).sum() ** 2  # y = (2*1.5 + (-3)*4)^2 = (-9)^2 = 81
y.backward()
print("y =", y.item(), "grad_w =", w.grad.tolist())
# 手算校验：∂y/∂w = 2 * (w·x) * x = 2 * (-9) * [1.5, 4.0] = [-27.0, -72.0]
```

记住这个小习惯：**每学一个数学性质，都用 5 行代码把理论值与数值结果对齐到小数点后 5 位**。当你亲眼看到公式与控制台输出完全吻合，畏难情绪就会瞬间消失。

---

> **主流开发工具 / IDE**：推荐使用 **VS Code / IntelliJ IDEA / PyCharm**（按实际语言选用主流 IDE），**勿用系统记事本编写代码**。
### 第 2 课 `【零基础必修】` 数学与训练异常定位：从 Loss NaN 到收敛缓慢
#### 核心内容

**一句话：数学与训练异常定位：从 Loss NaN 到收敛缓慢。**

线上训练任务突然挂掉、显卡烧了一整晚却吐出 `loss: nan`、验证集精度比基线低 5 个百分点——工程师排查这些事故时，表面看的是代码，底层对应的是数学与数值问题。把工程症状与数学根因一一挂钩，是你学习本课程最强的加速器。

| 典型训练症状 | 常见误判方向 | 真正的数学根因 | 对应课次 |
| :--- | :--- | :--- | :--- |
| 前 50 步 Loss 直接 `NaN` | 「是不是 GPU 显存坏了？」 | FP16 上溢（>65504）、`log(0)`、Adam 初期 `√vₜ` 过小 | 第 13、25、30 课 |
| Loss 死平在 `ln(C)` 不动 | 「是不是数据路径读错了？」 | 双重 Softmax 梯度消失、初始化方差衰减为 0 | 第 12、15、16 课 |
| 显存突然 OOM（爆显存） | 「是不是模型参数太大？」 | 忘记前向计算图会缓存全部激活值供反向链式求导 | 第 11、29 课 |
| 训练极快但验证集崩盘 | 「是不是过拟合直接加数据？」 | BatchNorm 在小 batch 下 `running_mean/var` 失配 | 第 17、30 课 |
| 增大 Batch Size 后效果变差 | 「是不是批越大越容易过拟合？」 | 未按噪声尺度/临界批大小联动调整学习率与 Warmup | 第 18、21、25 课 |
#### 核查与边界

| 微调大模型掉点严重 | 「是不是训练 epoch 不够？」 | 低秩更新维度错配或权重衰减惩罚了归一化/偏置参数 | 第 5、19、23 课 |

我们用一个极简的数值灾难实验亲眼看看：**为什么仅仅 1 行 `log(p)` 就会把整轮训练炸穿成 `NaN`**。

```python
import torch
import torch.nn.functional as F

# 构造极端 logits（例如未缩放的点积注意力或大权重初始化）
logits = torch.tensor([[100.0, 1.0, 0.5], [1.0, 100.0, 0.5]], dtype=torch.float16)
target = torch.tensor([2, 0])  # 真实类别对应较小的 logit

# 危险写法：裸 exp / log（FP16 最大值仅 65504，exp(100) 直接溢出为 inf）
exp_raw = torch.exp(logits)
probs_raw = exp_raw / exp_raw.sum(dim=-1, keepdim=True)
loss_bad = -torch.log(probs_raw[range(2), target]).mean()
print("危险 FP16 裸 Softmax loss:", loss_bad.item())  # nan!

# 安全写法：先减去行最大值（Log-Sum-Exp 平移不变性），并在 FP32 下算交叉熵
loss_safe = F.cross_entropy(logits.float(), target)
print("安全 FP32 LogSumExp CE loss:", round(loss_safe.item(), 4))  # 99.5
```

看清这个对比了吗？`exp(100)` 在 FP16 里溢出为 `inf`，接着 `inf / inf` 变成 `NaN`；一旦某个权重梯度染上 `NaN`，在接下来的反向传播链式乘法里它会像病毒一样传染给每一层参数，**哪怕只出现一次 `NaN`，整个模型权重就永久报废**。

而在数学上，`Softmax(z) = Softmax(z - c)` 对任意常数 `c` 严格成立，只要取 `c = max(z)`，所有指数项的输入都 `≤ 0`，最大值永远是 `exp(0) = 1`，从根源上消灭了上溢。这就是数学不是纸上谈兵、而是生产稳定性保证。

---
### 第 3 课 `【零基础必修】` 向量、点积、余弦相似度与范数（L1/L2/Frobenius）

在深度学习里，一切离散对象最终都会被编码成**向量（Vector）**：一张图片拍平是向量、一个词元的 Embedding 是向量、一层神经网络的梯度也是向量。理解向量只有三个核心动作：**测方向、测夹角、测长度**。

#### 1. 点积（Dot Product）与余弦相似度

设两个同维向量 `a = [a₁, a₂, …, aₙ]` 与 `b = [b₁, b₂, …, bₙ]`，它们的点积有两种等价写法：

- 代数定义：`a · b = ∑ᵢ aᵢ × bᵢ`
- 几何定义：`a · b = ‖a‖₂ × ‖b‖₂ × cos(θ)`

- 这个等式极其关键：**点积同时混杂了「方向相似性 `cos(θ)`」与「向量长度 `‖a‖₂、‖b‖₂`」**。
- 在 Transformer 注意力机制中，`q · k` 随维度 `d` 增大方差放大到 `d`，所以必须除以 `√d` 拉回单位方差；在检索增强（RAG）中，如果不想让高频词因模长过大霸占排名前列，就要去掉长度影响，只保留纯方向指标——**余弦相似度**：

`cos(a, b) = (a · b) ÷ (‖a‖₂ × ‖b‖₂ + ε)`

其中分母里的 `ε`（如 `1e-8`）是为了防止零向量导致除零 `NaN`。

#### 2. 范数家族：L1、L2、无穷范数与 Frobenius 范数

| 范数名称 | 数学公式 | 几何等高线形状 | 深度学习典型用途 |
| :--- | :--- | :--- | :--- |
| L1 范数 `‖x‖₁` | `∑ᵢ \|xᵢ\|` | 菱形（有尖角） | Lasso 稀疏正则、L1/MAE 损失（对异常值更鲁棒） |
| L2 范数 `‖x‖₂` | `√(∑ᵢ xᵢ²)` | 正圆形 / 超球面 | 权重衰减（Weight Decay）、梯度裁剪 `clip_grad_norm_` |
| 无穷范数 `‖x‖∞` | `maxᵢ \|xᵢ\|` | 正方形 / 超立方体 | 对抗攻击扰动预算（PGD/FGSM）、权重量化缩放因子 |
| Frobenius 范数 `‖W‖_F` | `√(∑ᵢ ∑ⱼ Wᵢⱼ²)` | 矩阵拉平后的 L2 | 矩阵权重范数监控、谱分析与正交初始化校验 |

**数值手算例**：设 `a = [3, 4]`，`b = [-4, 3]`。

- `‖a‖₁ = |3| + |4| = 7`；`‖a‖₂ = √(3² + 4²) = 5`；`‖a‖∞ = max(3, 4) = 4`。
- `a · b = 3×(-4) + 4×3 = -12 + 12 = 0` → `cos(θ) = 0`，两向量严格正交（夹角 90°）。

```python
import numpy as np

a = np.array([3.0, 4.0])
b = np.array([-4.0, 3.0])
c = np.array([6.0, 8.0])  # 与 a 同向但长度为 2 倍

def cos_sim(u, v, eps=1e-12):
    return np.dot(u, v) / (np.linalg.norm(u) * np.linalg.norm(v) + eps)

print("a·b =", np.dot(a, b), "cos(a,b) =", round(cos_sim(a, b), 6))
print("a·c =", np.dot(a, c), "cos(a,c) =", round(cos_sim(a, c), 6))  # 点积翻倍但余弦仍为 1.0
print("L1/L2/Linf of a:", np.linalg.norm(a, 1), np.linalg.norm(a, 2), np.linalg.norm(a, np.inf))

W = np.array([[1.0, 2.0], [3.0, 4.0]])
print("Frobenius norm of W:", round(np.linalg.norm(W, "fro"), 6), "手算 sqrt(30):", round(np.sqrt(30), 6))
```

在排查大模型训练时，工程师最爱打的两个监控指标就是**梯度 L2 范数**（判断有没有梯度爆炸）和**参数 Frobenius 范数**（判断权重衰减有没有生效）。

---

### 第 4 课 `【零基础必修】` 矩阵作为线性变换、张量广播与 einsum 直觉

不要把矩阵乘法 `y = Wx` 仅仅背成「左行乘右列」。矩阵在几何上是**空间变形机器**：它把旧坐标系下的向量 `x`，经过旋转、缩放、错切或降维投影，映射到新空间里的向量 `y`。矩阵 `W` 的**第 `j` 列**，就是原来的第 `j` 个基向量 `eⱼ` 经过变换后的落点。

#### 1. 矩阵乘法的维度铁律与两种视角

如果 `X` 形状是 `(B, D_in)`（`B` 条样本，每条 `D_in` 维），权重 `W` 形状是 `(D_in, D_out)`，那么 `Y = X @ W` 形状是 `(B, D_out)`。两个相邻内维 `D_in` 必须消掉，你可以同时用两个视角理解它：

- **线性组合视角**：每个输出神经元是所有输入特征的加权和（内积）。
- **秩-1 叠加视角**：`A @ B = ∑ₖ a_col(k) ⊗ b_row(k)`，即多个外积矩阵之和。这个视角将在下一课直接导出 SVD 与 LoRA。

#### 2. 张量广播（Broadcasting）三条铁律

PyTorch 和 NumPy 在执行逐元素加减乘除时，会按**从右向左对齐维度**的规则自动补齐：

1. 如果两个张量秩（维度数）不同，在较短形状的**左侧**补 `1`。
2. 在每一个对应维度上，尺寸必须**相等**，或者**其中一个是 `1`**。
3. 尺寸为 `1` 的维度会被虚拟复制以匹配对方（不真正拷贝内存，直到写回结果）。

**常见事故警示**：形状 `(B,)` 和 `(B, 1)` 相加，PyTorch 不会报错，而是默默广播成 **`(B, B)` 二维方阵**！很多回归任务 Loss 算出来毫无异常但显存莫名爆炸，元凶就是少了一个 `squeeze(-1)`。

#### 3. 用 `einsum` 一行看懂多维注意力运算

爱因斯坦求和记号 `torch.einsum` 把「下标匹配、对齐、乘法与求和」写得像母语一样清晰：**出现在箭头右侧的下标保留，消失的下标被求和消掉**。

```python
import torch

# 1. 广播陷阱演示：预测 (4,) 与标签 (4,1) 直接相减会变成 (4,4)!
pred = torch.tensor([1.0, 2.0, 3.0, 4.0])
label = torch.tensor([[1.0], [2.0], [3.0], [4.0]])
print("广播陷阱 shape:", (pred - label).shape)  # torch.Size([4, 4])
print("正确对齐 shape:", (pred - label.squeeze(-1)).shape)  # torch.Size([4])

# 2. 用 einsum 表达多头注意力打分 QK^T
B, H, T, D = 2, 4, 8, 16
Q = torch.randn(B, H, T, D)
K = torch.randn(B, H, T, D)
scores_matmul = (Q @ K.transpose(-2, -1)) / (D ** 0.5)
scores_einsum = torch.einsum("bhid,bhjd->bhij", Q, K) / (D ** 0.5)
print("einsum 与 matmul 最大误差:", (scores_matmul - scores_einsum).abs().max().item())

# 3. 批处理双线性映射与特征外积
x = torch.randn(3, 5)
y = torch.randn(3, 7)
outer = torch.einsum("bi,bj->bij", x, y)
print("批外积 shape:", outer.shape)  # (3, 5, 7)
```

以后读 Transformer、MoE 或扩散模型源码遇到 `view + permute + bmm + reshape` 连招眼花缭乱时，试着在草稿纸上把它翻译成 `einsum` 的字母下标，维度流向清晰可见。

---

### 第 5 课 `【核心必学】` 矩阵秩、特征值/特征向量与 SVD（为什么 LoRA 能省 99% 参数）

如果一个 `4096 × 4096` 的权重矩阵 `W` 有 1677 万个参数，它真的在所有 4096 个方向上都平等地存储信息吗？答案是否定的。**矩阵秩（Rank）**、**特征分解**与**奇异值分解（SVD）**揭示了高维权重里显著的低维结构。

#### 1. 矩阵秩：线性变换的真实维度

矩阵 `W` 的秩 `rank(W)` 是其独立行（或独立列）的最大个数，几何含义是**输入空间经过 `W` 变换后还剩下几个维度**。如果 `rank(W) = r < min(m, n)`，说明矩阵发生了降维压缩，信息存在于一个 `r` 维子空间里。

#### 2. 特征值与特征向量：变换中的「不变方向」

对于方阵 `A`，如果非零向量 `v` 满足 `A v = λ v`，那么 `v` 就是**特征向量**，`λ` 就是**特征值**——经过矩阵变换后，`v` 的方向丝毫不偏，只被拉伸了 `λ` 倍。

在优化算法中，对称半正定矩阵（如海森矩阵 `H`）的最大特征值 `λ_max` 与最小特征值 `λ_min` 之比叫**条件数**：`κ = λ_max ÷ λ_min`。`κ` 越大，损失地形就越像又窄又陡的峡谷，这正是你在第 1 课参数工具里看到的 SGD 撞墙震荡的数学本质。

#### 3. 奇异值分解（SVD）与 LoRA 低秩微调

特征分解只适用于方阵，而 **SVD 适用于任意 `m × n` 矩形矩阵**：

`W = U Σ Vᵀ`

- `U`（`m × m`）和 `V`（`n × n`）是正交矩阵（纯旋转，不改变向量长度）。
- `Σ` 是对角阵，对角线上是非负且从大到小排列的**奇异值** `σ₁ ≥ σ₂ ≥ … ≥ σ_r > 0`。

保留前 `r` 个最大的奇异值做截断 SVD（Eckart–Young 定理保证它是**Frobenius 范数下最优的秩-`r` 近似**）：`W ≈ U_r Σ_r V_rᵀ`。如果前 16 个奇异值占据了 95% 的能量（`∑ σᵢ²`），那么矩阵 `W` 的「有效信息」几乎完全装在一个秩为 16 的低维通道里。

**这就是 LoRA（Low-Rank Adaptation）爆火的数学底座**：微调大模型时，权重增量 `ΔW` 往往具有极低的内在秩。与其直接更新 `4096 × 4096 = 16,777,216` 个参数，不如将其参数化为两个瘦高/矮胖小矩阵的乘积：

`W_new = W_0 + (α ÷ r) × B @ A`，其中 `A ∈ ℝ^(r × 4096)`，`B ∈ ℝ^(4096 × r)`

当 `r = 16` 时，可训练参数量骤降为 `2 × 4096 × 16 = 131,072`，**节省了 99.2% 的优化器状态与梯度显存**！并且初始化时令 `B = 0`、`A ~ N(0, σ²)`，就能保证第 0 步 `ΔW = 0`，不破坏预训练模型的原有能力。

```python
import numpy as np

# 模拟一个内在秩较低的微调增量矩阵 (128 x 128)
rng = np.random.default_rng(42)
true_signal = rng.normal(size=(128, 4)) @ rng.normal(size=(4, 128))
noise = 0.05 * rng.normal(size=(128, 128))
delta_W = true_signal + noise

U, S, Vt = np.linalg.svd(delta_W, full_matrices=False)
energy_ratio = np.cumsum(S ** 2) / np.sum(S ** 2)
print("前 4 个奇异值累计能量占比:", f"{energy_ratio[3] * 100:.2f}%")

# 用 r=4 的低秩近似重建
r = 4
W_approx = (U[:, :r] * S[:r]) @ Vt[:r, :]
rel_err = np.linalg.norm(delta_W - W_approx, "fro") / np.linalg.norm(delta_W, "fro")
params_full = 128 * 128
params_lora = 128 * r + r * 128
print(f"相对重构误差: {rel_err:.4f} | 参数量: {params_full} -> {params_lora} (节省 {(1 - params_lora/params_full)*100:.1f}%)")
```


---

### 第 6 课 `【零基础必修】` 导数、偏导、梯度、雅可比矩阵与海森矩阵直觉

优化的本质是在高维山脉里找最低点，而微积分给你的就是**指南针（一阶导数）**和**地形曲率仪（二阶导数）**。深度学习里输入输出维度组合不同，导数也随之升级出四个名字：

| 概念 | 输入 → 输出 | 导数对象形状 | 物理/工程直觉 |
| :--- | :--- | :--- | :--- |
| 导数 `f'(x)` | 标量 → 标量 | 标量 | 某一点切线的斜率 |
| 梯度 `∇f(x)` | 向量 `ℝⁿ` → 标量 `ℝ` | 向量 `ℝⁿ` | **函数上升最快的方向**，故下降走 `-∇f(x)` |
| 雅可比矩阵 `J` | 向量 `ℝⁿ` → 向量 `ℝᵐ` | 矩阵 `m × n` | `Jᵢⱼ = ∂yᵢ / ∂xⱼ`，记录每个输出对每个输入的敏感度 |
| 海森矩阵 `H` | 向量 `ℝⁿ` → 标量 `ℝ` | 对称方阵 `n × n` | `Hᵢⱼ = ∂²L / (∂xᵢ ∂xⱼ)`，刻画局部地形是碗底、山顶还是马鞍 |

#### 1. 梯度为什么垂直于等高线？

沿任意单位方向 `u` 移动的瞬时变化率（方向导数）为 `D_u L = ∇L · u = ‖∇L‖₂ × cos(θ)`。显然：

- 当 `θ = 0°`（沿 `∇L` 方向），上升最快。
- 当 `θ = 180°`（沿 `-∇L` 方向），**下降最快**。
- 当 `θ = 90°`（沿等高线切线方向），函数值变化率为 `0`——所以梯度永远垂直于等高线。

#### 2. 为什么实际训练几乎不直接求完整海森矩阵？

海森矩阵给出局部二阶泰勒展开：`L(θ + δ) ≈ L(θ) + ∇Lᵀδ + 0.5 × δᵀ H δ`。如果能求逆 `H⁻¹`，牛顿法一步就能跳到二次曲面碗底。但对一个拥有 `N = 10⁸` 参数的网络，完整海森矩阵有 `N² = 10¹⁶` 个元素（按 FP32 算需要 4000 万 GB 显存）。

所以现代深度学习采用**只算一阶梯度的反向传播**，再辅以 **AdamW 的对角二阶矩近似** 或 **Muon/Shampoo 的分块曲率近似**。

不过，我们依然可以用 PyTorch 计算小函数的精确梯度和海森矩阵，用来直觉化判断某一点是极小值（特征值全正）、极大值（全负）还是鞍点（有正有负）：

```python
import torch

def saddle_fn(x):
    # f(x0, x1) = x0^2 - x1^2，经典马鞍面，(0,0) 梯度为 0 但不是极值点
    return x[0] ** 2 - x[1] ** 2

pt = torch.tensor([0.0, 0.0], requires_grad=True)
grad = torch.autograd.grad(saddle_fn(pt), pt)[0]
hess = torch.autograd.functional.hessian(saddle_fn, pt)
eigvals = torch.linalg.eigvalsh(hess)

print("梯度 ∇f(0,0):", grad.tolist())       # [0.0, 0.0]
print("海森矩阵 H:\n", hess)                # [[2, 0], [0, -2]]
print("特征值:", eigvals.tolist())          # [-2.0, 2.0] 一正一负 -> 严格鞍点!

# 对比：向量函数 y = [x0^2 + x1, sin(x0*x1)] 的雅可比矩阵
def vec_fn(x):
    return torch.stack([x[0] ** 2 + x[1], torch.sin(x[0] * x[1])])

x_vec = torch.tensor([1.0, 2.0])
jac = torch.autograd.functional.jacobian(vec_fn, x_vec)
print("雅可比矩阵 J (2x2):\n", jac)
```


阶段一收官！现在你手里已经握住了深度学习的几何语言（向量、余弦、矩阵变换、秩、SVD）和微积分指南针（梯度、雅可比、海森）。接下来阶段二，我们把视角切换成**不确定性与信息度量**，彻底打通概率论、交叉熵、KL 散度与自动微分。

---

## 阶段二：入门——概率统计、信息论、损失函数与自动微分（第 7–13 课）

### 第 7 课 `【核心必学】` 深度学习四大概率分布与 Softmax 温度 T

深度学习模型输出的本质从来不是「一个死板的答案」，而是**条件概率分布 `P(y | x; θ)`**。不同任务的输出层和损失函数，完全取决于你假设目标变量 `y` 服从哪一种概率分布：

| 分布名称 | 适用输出 | 概率质量/密度函数 | 对应的激活函数与损失 |
| :--- | :--- | :--- | :--- |
| 高斯分布 `N(μ, σ²)` | 连续值回归（房价、坐标、噪声预测） | `p(y) ∝ exp(-(y - μ)² ÷ (2σ²))` | 线性输出 + MSE 损失 |
| 伯努利分布 `Bernoulli(p)` | 二分类 / 多标签分类 | `p(y) = pʸ (1 - p)^(1 - y)` | Sigmoid + BCE 损失 |
| 分类分布 `Categorical(p)` | 多分类 / 下一个 Token 预测 | `p(y = k) = pₖ`（`∑ pₖ = 1`） | Softmax + Cross-Entropy |
| 拉普拉斯分布 `Laplace(μ, b)` | 对离群点鲁棒的回归 | `p(y) ∝ exp(-\|y - μ\| ÷ b)` | 线性输出 + MAE/L1 损失 |

#### Softmax 与温度系数 `T`

分类网络最后一层的原始打分（logits）`z = [z₁, …, z_K]` 可以取任意实数。为了将其映射为合法的概率分布（非负且求和为 1），我们使用带温度参数 `T > 0` 的 Softmax：

`pᵢ(T) = exp((zᵢ - z_max) ÷ T) ÷ ∑ⱼ exp((zⱼ - z_max) ÷ T)`

温度 `T` 控制分布的「尖锐程度（熵）」：

- **`T → 0⁺`**：最大值对应的概率趋近 `1`，其余趋近 `0`，退化为确定性的 `argmax`（贪婪采样）。
- **`T = 1`**：标准训练态 Softmax。
- **`T > 1`**：拉平各类别概率差距，暴露出「次优类别」之间的相对相似度（Hinton 称之为「暗知识」Dark Knowledge），常用于**知识蒸馏**与大模型创意文本采样。

**数值手算例**：设 `z = [2.0, 1.0, 0.0]`。

- 当 `T = 1`：减去最大值 2 得 `[0, -1, -2]`，指数为 `[1, 0.3679, 0.1353]`，求和 `1.5032` → `p = [0.6652, 0.2447, 0.0900]`。
- 当 `T = 2`：除以 2 后为 `[0, -0.5, -1]`，指数为 `[1, 0.6065, 0.3679]`，求和 `1.9744` → `p = [0.5065, 0.3072, 0.1863]`（明显更平缓）。

```python
import numpy as np

def softmax(z, T=1.0):
    s = (z - np.max(z)) / T
    e = np.exp(s)
    return e / np.sum(e)

z = np.array([2.0, 1.0, 0.0])
for T in [0.3, 1.0, 2.0, 5.0]:
    p = softmax(z, T)
    ent = -np.sum(p * np.log(p + 1e-12))
    print(f"T={T:3.1f} | p={np.round(p, 4)} | 熵 H={ent:.4f} nats")
```


你可以回到第 1 课参数工具的「标签页 2」，拖拉温度滑块 `T` 观察概率柱状图与熵 `H(Q)` 的联动变化。

---

### 第 8 课 `【核心必学】` 最大似然估计 MLE vs 最大后验估计 MAP（为什么 L2 正则就是高斯先验）

面试官最爱问的一道直击灵魂的问题：**「为什么分类用交叉熵、回归用 MSE，而且加个 L2 权重衰减就能防过拟合？」** 答案只有六个字——**MLE 与 MAP 推导**。

#### 1. MLE（最大似然估计）：只相信观测数据

给定独立同分布样本 `D = {(xᵢ, yᵢ)}ᵢ₌₁ᴺ`，MLE 寻找一组参数 `θ`，使得这批数据出现的联合概率（似然）最大：

`θ_MLE = argmax_θ ∏ᵢ P(yᵢ | xᵢ; θ)`

为了把连乘变成求和（既防浮点下溢又方便求导），两边同时取负对数，就得到**负对数似然（NLL）损失**：

`θ_MLE = argmin_θ -∑ᵢ ln P(yᵢ | xᵢ; θ)`

神奇的一幕立刻发生：

- 假设 `yᵢ | xᵢ ~ N(f_θ(xᵢ), σ²)`（高斯噪声）：`-ln P = (yᵢ - f_θ(xᵢ))² ÷ (2σ²) + 常数` → **最小化 NLL 严格等价于最小化 MSE 损失！**
- 假设 `yᵢ | xᵢ ~ Categorical(p_θ(xᵢ))`：`-ln P = -∑ₖ yᵢₖ ln pᵢₖ` → **最小化 NLL 严格等价于最小化交叉熵损失！**

#### 2. MAP（最大后验估计）：给参数装上「先验信念」

当数据量少或模型容量大时，纯 MLE 容易靠极端巨大的权重 `‖θ‖` 死记硬背噪声。贝叶斯学派引入**参数先验分布 `P(θ)`**，最大化后验概率：

`θ_MAP = argmax_θ P(θ | D) ∝ P(D | θ) × P(θ)`

同样取负对数：

`θ_MAP = argmin_θ [ -∑ᵢ ln P(yᵢ | xᵢ; θ) - ln P(θ) ]`

- **高斯先验** `θ ~ N(0, τ²I)`：`-ln P(θ) = ‖θ‖₂² ÷ (2τ²) + 常数` → **这正是 L2 正则化（Ridge）！** 先验方差 `τ²` 越小（信念越强：权重应当靠近 0），正则系数 `λ = σ² ÷ τ²` 就越大。
- **拉普拉斯先验** `θ ~ Laplace(0, b)`：`-ln P(θ) = ‖θ‖₁ ÷ b + 常数` → **这正是 L1 正则化（Lasso）！** 因为拉普拉斯分布在 0 处有尖峰，偏好产生稀疏的 0 权重。

```python
import numpy as np

# 数值验证：样本极少的高次多项式回归中，MAP (L2) 如何驯服极端权重
rng = np.random.default_rng(7)
x = np.linspace(-1, 1, 10)
y = 2.0 * x + 0.3 * rng.normal(size=10)
Phi = np.vstack([x ** d for d in range(8)]).T  # 7 次多项式，10 个点拟合 8 个参数

# MLE（λ=0）vs MAP（λ=1.0，对应高斯先验）
w_mle = np.linalg.solve(Phi.T @ Phi + 1e-10 * np.eye(8), Phi.T @ y)
lam = 1.0
w_map = np.linalg.solve(Phi.T @ Phi + lam * np.eye(8), Phi.T @ y)

print("MLE 权重 L2 范数:", round(np.linalg.norm(w_mle), 4), "| 最大绝对值:", round(np.max(np.abs(w_mle)), 4))
print("MAP 权重 L2 范数:", round(np.linalg.norm(w_map), 4), "| 最大绝对值:", round(np.max(np.abs(w_map)), 4))
print("MAP 一次项系数（真实值 2.0）:", round(w_map[1], 4))
```


记住这个一一对应关系：**loss 函数来自似然假设 `P(y|x,θ)`，正则项来自先验假设 `P(θ)`**。

---

### 第 9 课 `【核心必学】` 信息论三剑客：熵、交叉熵、KL 散度（前向 vs 反向）与困惑度

香农信息论用「消除多少不确定性（惊喜度）」给概率分布定价。事件 `x` 发生的概率 `p(x)` 越小，它发生时的**信息量（自信息）** `-ln p(x)` 就越大。由此派生出深度学习天天见的四个指标：

| 指标 | 公式（自然对数单位 nats） | 含义与性质 |
| :--- | :--- | :--- |
| 信息熵 `H(P)` | `-∑ᵢ pᵢ ln pᵢ` | 分布 `P` 自身的不确定性；确定分布熵为 0，均匀分布熵最大 `ln K` |
| 交叉熵 `H(P, Q)` | `-∑ᵢ pᵢ ln qᵢ` | 用模型分布 `Q` 的编码方案去编码真实分布 `P` 的平均码长 |
| KL 散度 `KL(P ‖ Q)` | `∑ᵢ pᵢ ln(pᵢ ÷ qᵢ)` | 永远 `≥ 0`（吉布斯不等式），当且仅当 `P = Q` 时为 0；**不对称！** |
| 困惑度 `PPL` | `exp(H(P, Q))` | 大语言模型评估核心指标，直觉是「每步预测等价于在几个等概率词里瞎猜」 |

核心恒等式：

`H(P, Q) = H(P) + KL(P ‖ Q)`

因为真实分布 `P`（数据标签）不随模型参数 `θ` 改变，`H(P)` 是常数！所以**最小化交叉熵 `H(P, Q)` 与最小化前向 KL 散度 `KL(P ‖ Q)` 的梯度完全等价**。

#### 常见混淆点：前向 KL 与反向 KL

KL 散度**不满足交换律** `KL(P ‖ Q) ≠ KL(Q ‖ P)`。假设真实分布 `P` 是双峰分布（比如两个合理答案），而模型 `Q` 只能拟合单峰高斯：

- **前向 KL `KL(P ‖ Q) = 𝔼_P[ln(P/Q)]`（Mean-Seeking / 覆盖模式）**：只要 `P(x) > 0` 而 `Q(x) ≈ 0`，惩罚项 `ln(P/Q)` 就会炸到 `+∞`。因此 `Q` 被迫**铺开覆盖 `P` 的所有峰**（宁可中间填点低概率区域，也不能漏掉任何一个峰）。监督学习（MLE/交叉熵）与标准知识蒸馏用的是前向 KL。
- **反向 KL `KL(Q ‖ P) = 𝔼_Q[ln(Q/P)]`（Mode-Seeking / 锁峰模式）**：只要 `P(x) ≈ 0` 就逼迫 `Q(x) → 0`，但 `P(x) > 0` 时 `Q(x)` 可以放心设为 `0`。因此 `Q` 会**精准锁定 `P` 中最高的某一个峰**，绝不生成低概率的「缝合怪」。变分推断（VI）和 RLHF/PPO 约束往往涉及反向 KL 特性。

```python
import numpy as np

P = np.array([0.70, 0.20, 0.08, 0.02])
Q = np.array([0.40, 0.35, 0.20, 0.05])

H_P = -np.sum(P * np.log(P))
CE_PQ = -np.sum(P * np.log(Q))
FKL = np.sum(P * np.log(P / Q))
RKL = np.sum(Q * np.log(Q / P))
PPL = np.exp(CE_PQ)

print(f"H(P)={H_P:.5f}, KL(P||Q)={FKL:.5f}, 两者之和={H_P + FKL:.5f}")
print(f"H(P,Q)={CE_PQ:.5f} (严格相等!), PPL={PPL:.3f}")
print(f"前向 KL={FKL:.5f} vs 反向 KL={RKL:.5f} (明显不对称!)")
```


---

### 第 10 课 `【核心必学】` 损失函数全景图：MSE、Huber、BCE、CE、Focal Loss 与 InfoNCE
#### 核心内容

**一句话：MSE、Huber、BCE、CE、Focal Loss 与 InfoNCE。**

选错损失函数就像给赛车装拖拉机轮胎——模型哪怕结构再精巧，梯度也会被拉向错误目标。下面这张全景表覆盖工业界 95% 的训练场景：

| 损失函数 | 核心公式 | 梯度特性与适用场景 |
| :--- | :--- | :--- |
| MSE (L2) | `mean((y - ŷ)²)` | 梯度 `2(ŷ - y)` 与误差成正比，易被异常大误差带偏；常规回归 |
| Huber (Smooth L1) | `\|e\| ≤ δ` 时 `0.5e²`，否则 `δ(\|e\| - 0.5δ)` | 兼顾碗底平滑二阶收敛与大误差梯度有界；目标检测框回归 |
| BCE | `-[y ln σ(z) + (1-y) ln(1-σ(z))]` | 配合 `BCEWithLogitsLoss` 内置稳定 LogSumExp；二分类/多标签 |
| Cross-Entropy | `-ln Softmax(z)_y` | 对错分样本惩罚无上限，梯度简洁 `p - y`；多分类/LLM Next-Token |
| Focal Loss | `-αₜ (1 - pₜ)^γ ln(pₜ)` | 自动压低易分类背景样本权重（如 `pₜ=0.95, γ=2` 时权重降为 0.0025）；严重不平衡检测 |
| InfoNCE 对比损失 | `-ln [exp(sim⁺/τ) ÷ ∑ⱼ exp(simⱼ/τ)]` | 把负样本当成大分类池做交叉熵；CLIP 图文对齐、双塔召回、表征学习 |

#### 数值手算例：Focal Loss 如何「劫富济贫」

设 `γ = 2`，`αₜ = 1`：

- 简单背景样本模型已预测 `pₜ = 0.90`：普通 CE 损失 `-ln(0.9) = 0.1054`；Focal Loss 乘以 `(1 - 0.9)² = 0.01`，降至 `0.0011`（缩小 **100 倍**）。
- 难样本模型只预测 `pₜ = 0.20`：普通 CE 损失 `-ln(0.2) = 1.6094`；Focal Loss 乘以 `(1 - 0.2)² = 0.64`，仍保持 `1.0300`（主导总梯度）。

```python
import torch
import torch.nn.functional as F

# 1. Focal Loss 实现与权重对比
logits = torch.tensor([[2.2, 0.0], [-1.38, 0.0]])  # 样本0易分(p≈0.90)，样本1难分(p≈0.20)
targets = torch.tensor([0, 0])
ce = F.cross_entropy(logits, targets, reduction="none")
pt = torch.exp(-ce)
focal = ((1 - pt) ** 2.0) * ce
print("易/难样本 CE:", ce.tolist())
print("易/难样本 Focal(γ=2):", focal.tolist())

# 2. 对称 InfoNCE（CLIP 风格图文对比损失）
img_emb = F.normalize(torch.randn(8, 32), dim=-1)
txt_emb = F.normalize(img_emb + 0.1 * torch.randn(8, 32), dim=-1)
tau = 0.07
sim = (img_emb @ txt_emb.T) / tau
labels = torch.arange(8)
loss_clip = 0.5 * (F.cross_entropy(sim, labels) + F.cross_entropy(sim.T, labels))
print("对称 InfoNCE Loss:", round(loss_clip.item(), 4))
```

注意 InfoNCE 里**温度 `τ` 极其敏感**：`τ` 太小会让难负样本梯度极端尖锐，太大则拉不开正负样本距离（CLIP 将 `ln(1/τ)` 设为可学习标量并裁剪上限为 `ln(100)`，防止梯度爆炸）。

---
### 第 11 课 `【核心必学】` 计算图与反向模式自动微分（为什么反向传播比数值差分快 O(N) 倍）

训练一个 10 亿参数的模型时，我们需要计算损失标量 `L` 对全部 `N = 10⁹` 个参数的偏导数。你有三种求导方式，效率相差十亿倍：

1. **有限差分（数值求导）**：`(L(θ + h eᵢ) - L(θ)) ÷ h`。每个参数都要单独跑一次前向传播，总代价 **`O(N)` 次前向**——10 亿参数需要算到天荒地老，且受浮点舍入误差困扰。
2. **前向模式 AD（Forward-Mode / JVP）**：从输入向输出传播切向量，适合「输入少、输出多」（如输入 3 维坐标、输出百万像素）。
3. **反向模式 AD（Reverse-Mode / VJP，即反向传播）**：从最终**标量 Loss** 出发，沿着有向无环计算图（DAG）倒推链式法则。**仅仅 1 次前向 + 1 次反向**（计算量约等于 3 次前向），就能一次性拿到全部 `N` 个参数的精确梯度。

> 🖼️ **配图占位（P-443）**：`assets/illustrations/ml-math-optimization-deep-learning-course/01-autograd-backprop-chain-rule.webp`（16:9）—— 计算图前向传播与梯度沿链式法则反向回传及激活值缓存图。

#### 反向传播的唯一核心法则与显存代价

对于计算图中的任意中间节点 `z = f(x, y)`，反向传递到 `z` 的上游梯度为 `g_z = ∂L / ∂z`。该节点只需要做一件极简的事——**把上游梯度乘以本节点的局部导数，累加回输入**：

- `∂L/∂x += g_z × (∂z/∂x)`（注意是 **`+=`**！因为若 `x` 被多条分支复用，必须按多元链式法则把各路梯度相加）
- `∂L/∂y += g_z × (∂z/∂y)`

- **这也直接揭示了为什么训练比推理吃显存得多**：比如乘法节点 `z = x × y`，反向算 `∂L/∂x` 需要用到 `y`，算 `∂L/∂y` 需要用到 `x`。 所以框架在前向传播时必须**把所有中间激活值（Activations）缓存进显存**，直到反向传播经过该节点后才释放。
- 而推理阶段套上 `with torch.inference_mode():` 不建图不存激活值，显存立减数倍。

```python
import torch

# 观察分支复用时梯度自动累加 (+=)，以及推理模式关闭计算图
x = torch.tensor(3.0, requires_grad=True)
a = x * x        # 分支1：a = 9, ∂a/∂x = 6
b = 2.0 * x      # 分支2：b = 6, ∂b/∂x = 2
L = a + b        # L = 15, ∂L/∂a = 1, ∂L/∂b = 1
L.backward()
print("x.grad (应为 6+2=8):", x.grad.item())

# 验证非叶节点默认不保留 grad，节省显存
print("中间节点 a.grad:", a.grad)  # None
```

工程里最常见的内存泄漏 Bug 就是把带计算图的张量直接 `losses.append(loss)` 存进列表！正确做法永远是 `losses.append(loss.item())` 或 `loss.detach()`。

---
### 第 12 课 `【核心必学】` 手推三大核心反向传播：MLP 线性层、Softmax+CE 与残差跳连

不用怕手推矩阵求导，记住**维度匹配法则（Shape Check）**几乎不会出错：任何一个变量 `X` 的梯度 `dX`，形状**永远与 `X` 本身一模一样**。

#### 1. 线性层 `Y = X @ W + b`

设 `X: (B, D_in)`，`W: (D_in, D_out)`，`b: (D_out,)`，上游梯度 `dY = ∂L/∂Y: (B, D_out)`。直接配形状就能写出全部三个梯度：

- `dW = Xᵀ @ dY` → 形状 `(D_in, B) @ (B, D_out) = (D_in, D_out)` ✓
- `dX = dY @ Wᵀ` → 形状 `(B, D_out) @ (D_out, D_in) = (B, D_in)` ✓
- `db = ∑_batch dY` → 沿第 0 维求和，形状 `(D_out,)` ✓

#### 2. Softmax + Cross-Entropy 联合梯度（最美公式之一）

单样本下 `p = Softmax(z)`，真实 one-hot 标签为 `y`，损失 `L = -∑ₖ yₖ ln pₖ`。分别求 `∂L/∂p` 再乘 `Softmax` 的雅可比矩阵，冗长的交叉项奇迹般全部抵消，只剩下极其清爽的一行：

`∂L / ∂z = p - y`

如果是 `B` 个样本的 mean reduction，则是 `(p - y) ÷ B`。直觉无比通透：**预测概率高过真实标签（`p - y > 0`），梯度就为正，把该 logit 往下压；真实类别预测不足（`p - 1 < 0`），梯度就为负，把该 logit 往上拉！**

#### 3. 残差跳连 `y = x + F(x)`

反向梯度根据加法规则直接分流：

`∂L / ∂x = (∂L / ∂y) × (I + ∂F / ∂x) = ∂L/∂y + (∂L/∂y) × (∂F/∂x)`

看到了吗？括号里的**单位阵 `I` 为梯度开辟了一条无损高速公路**——哪怕子网络分支 `∂F/∂x` 的梯度衰减到接近 `0`，上游梯度依然能通过 `+ 1` 原封不动地直达最浅层。

```python
import numpy as np

# 手写前向 + 反向与 PyTorch 自动求导逐元素对齐校验
import torch
import torch.nn.functional as F

rng = np.random.default_rng(0)
B, Din, Dout = 4, 5, 3
X_np = rng.normal(size=(B, Din))
W_np = rng.normal(size=(Din, Dout))
b_np = rng.normal(size=(Dout,))
y_idx = np.array([1, 0, 2, 1])

# NumPy 手算
Z = X_np @ W_np + b_np
Z_shift = Z - Z.max(axis=1, keepdims=True)
P = np.exp(Z_shift) / np.exp(Z_shift).sum(axis=1, keepdims=True)
loss_np = -np.log(P[np.arange(B), y_idx]).mean()

Y_oh = np.zeros_like(P)
Y_oh[np.arange(B), y_idx] = 1.0
dZ = (P - Y_oh) / B
dW_np = X_np.T @ dZ
db_np = dZ.sum(axis=0)
dX_np = dZ @ W_np.T

# PyTorch 校验
X_t = torch.tensor(X_np, requires_grad=True)
W_t = torch.tensor(W_np, requires_grad=True)
b_t = torch.tensor(b_np, requires_grad=True)
loss_t = F.cross_entropy(X_t @ W_t + b_t, torch.tensor(y_idx))
loss_t.backward()

print("loss 误差:", abs(loss_np - loss_t.item()))
print("dW 最大误差:", np.max(np.abs(dW_np - W_t.grad.numpy())))
print("db 最大误差:", np.max(np.abs(db_np - b_t.grad.numpy())))
print("dX 最大误差:", np.max(np.abs(dX_np - X_t.grad.numpy())))
```


当你亲手跑出 `1e-16` 量级的误差时，反向传播对你来说就不再是黑魔法，而是清清楚楚的矩阵算术。

---

### 第 13 课 `【进阶精通】` 数值梯度校验（gradcheck）与浮点精度陷阱（FP32 vs FP16 vs BF16）
#### 核心内容

**一句话：数值梯度校验（gradcheck）与浮点精度陷阱（FP32 vs FP16。**

写完自定义算子或手推反向传播，怎么 100% 确认代码没有漏负号、少除 `B` 或写错广播？用**中心有限差分**校验解析梯度，误差比单边差分小一个数量级（从 `O(h)` 提升到 `O(h²)`）：

`g_num(θᵢ) = [ L(θ + h eᵢ) - L(θ - h eᵢ) ] ÷ (2h)`

**铁律**：做 `gradcheck` 时**必须使用 `float64`（双精度）**，并令 `h ≈ 1e-6`。如果用 `float32`，有限差分的舍入噪声与截断误差会互相打架，导致正确的梯度也被误报失败。

#### FP32 vs FP16 vs BF16：为什么现代大模型训练全面倒向 BF16？

先记住浮点数的位宽结构：`1 位符号 + E 位指数（决定动态范围）+ M 位尾数（决定有效数字精度）`：

| 格式 | 总位数 | 指数位 E | 尾数位 M | 最大正数 | 最小正规正数 | 精度 ε (approx) | 训练问题 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| FP32 | 32 | 8 | 23 | `3.4 × 10³⁸` | `1.2 × 10⁻³⁸` | `1.2 × 10⁻⁷` | 显存与带宽开销最大 |
| FP16 | 16 | **5** | 10 | **`65,504`** | `6.1 × 10⁻⁵` | `9.8 × 10⁻⁴` | 极易上溢 `Inf/NaN` 或下溢为 `0`，**必须配 GradScaler** |
| BF16 | 16 | **8** | 7 | **`3.4 × 10³⁸`** | `1.2 × 10⁻³⁸` | `7.8 × 10⁻³` | 动态范围同 FP32 几乎不溢出；但尾数短，**小梯度累加需 FP32 主权重** |

看懂这个对比就瞬间明白两件事：
1. **大数吃小数（吸收误差）**：如果权重 `w = 1.0`，单步更新量 `Δw = -0.0005`，在 BF16（有效精度约 `1/128 ≈ 0.0078`）里 `1.0 - 0.0005` 会**四舍五入依然等于 `1.0`**，模型原地卡死！这就是为什么混合精度训练必须维护一份 **FP32 Master Weights（主权重）**。
2. **FP16 梯度下溢为 0**：很多反向梯度落在 `10⁻⁶ ~ 10⁻⁸`，FP16 表示不了直接归零。所以需要 **Loss Scaling** 先把损失放大 `65536` 倍再反向传播（详见第 26 课）。

```python
import torch

# 1. gradcheck（必须 float64）
def my_gelu_approx(x):
    return 0.5 * x * (1.0 + torch.tanh(0.7978845608 * (x + 0.044715 * x ** 3)))

x64 = torch.randn(3, 4, dtype=torch.float64, requires_grad=True)
ok = torch.autograd.gradcheck(my_gelu_approx, (x64,), eps=1e-6, atol=1e-4)
print("gradcheck 通过:", ok)

# 2. 亲眼目睹 BF16/FP16 大数吃小数与上溢
for dt in [torch.float32, torch.float16, torch.bfloat16]:
    w = torch.tensor(1.0, dtype=dt)
    upd = torch.tensor(1e-3, dtype=dt)
    big = torch.tensor(1e5, dtype=dt)
    print(f"{str(dt):14s} | 1.0 - 1e-3 = {(w - upd).item():.6f} | 100000 = {big.item()}")
```

---
## 阶段三：进阶——激活初始化、梯度稳定、归一化与泛化力学（第 14–20 课）

### 第 14 课 `【核心必学】` 激活函数演进：从 Sigmoid 饱和到 ReLU 死神经元、GELU、SiLU 与 SwiGLU
#### 核心内容

**一句话：激活函数演进：从 Sigmoid 饱和到 ReLU 死神经元、GELU。**

如果没有非线性激活函数，叠 100 层线性变换 `W₁₀₀ … W₂ W₁ x` 在数学上等价于 **1 层单矩阵乘法 `W_eff x`**，模型永远学不出弯曲的决策边界。但激活函数选得不好，反向传播就会被「压死」。

| 激活函数 | 公式 | 最大导数 | 核心优势 | 主要缺陷与工程现状 |
| :--- | :--- | :--- | :--- | :--- |
| Sigmoid | `1 ÷ (1 + e⁻ˣ)` | **0.25**（在 x=0） | 输出 `(0,1)` 可解释为概率 | 两端饱和梯度归零；输出非零中心；深层隐藏层已淘汰 |
| Tanh | `(eˣ - e⁻ˣ) ÷ (eˣ + e⁻ˣ)` | 1.0（在 x=0） | 零中心对称 | 两端仍严重饱和；多用于门控（LSTM/GRU） |
| ReLU | `max(0, x)` | 1.0（x>0） | 正区无饱和、计算极快 | **死神经元（Dead ReLU）**：负区梯度恒 0，永久失活 |
| GELU | `x × Φ(x)` | ~1.13 | 平滑非单调，概率门控直觉 | BERT、GPT-2/3、ViT 标配 |
| SiLU (Swish) | `x × σ(x)` | ~1.10 | 平滑无硬拐点、负区小幅保留梯度 | CNN (EfficientNet) 与现代 LLM FFN 基础组件 |
| SwiGLU | `SiLU(x W_gate) ⊙ (x W_up)` | 动态门控 | 双线性特征交互表达力极强 | **Llama/Qwen/DeepSeek 标配**（需 3 个矩阵，常设隐藏维为 `8/3 d` 对齐参数量） |

#### 数值直觉：为什么 20 层 Sigmoid 必死？

Sigmoid 导数最大值只有 `0.25`（出现在 `x = 0` 处），其他位置更小。经过 20 层链式乘法，哪怕每层权重都恰好为 1，梯度也会被压缩至 `0.25²⁰ ≈ 9 × 10⁻¹³`——**浅层权重根本收不到任何更新信号**。

```python
import torch
import torch.nn.functional as F

xs = torch.linspace(-4, 4, 9)
print("输入 x:     ", [round(v, 1) for v in xs.tolist()])
print("Sigmoid':   ", [round(v, 3) for v in (torch.sigmoid(xs) * (1 - torch.sigmoid(xs))).tolist()])
print("ReLU':      ", [1.0 if v > 0 else 0.0 for v in xs.tolist()])
print("SiLU(x):    ", [round(v, 3) for v in F.silu(xs).tolist()])
print("GELU(x):    ", [round(v, 3) for v in F.gelu(xs).tolist()])

# SwiGLU 参数量对齐演示：标准 FFN (d -> 4d -> d) 参数 = 8d^2
# SwiGLU 有 gate / up / down 三个矩阵，总参数 = 3 * d * h；设 h ≈ (8/3)*d 即可对齐！
d = 4096
h_swiglu = int(round((8 * d / 3) / 256) * 256)  # 向上/就近对齐 256 利于 TensorCore
print(f"d={d} -> 标准FFN(4d) 参数={8*d*d:,} | SwiGLU(h={h_swiglu}) 参数={3*d*h_swiglu:,}")
```

---
### 第 15 课 `【核心必学】` 权重初始化数学：Xavier/Glorot 与 Kaiming/He 方差守恒推导

- 初始化不是「随便采点高斯噪声」。 想象信号穿过 50 层全连接网络：如果每层把激活值的标准差放大到 `1.2` 倍，50 层后信号方差飙升至 `1.2⁵⁰ ≈ 9,100`（直接爆炸）；如果缩小到 `0.8` 倍，50 层后缩成 `0.8⁵⁰ ≈ 1.4 × 10⁻⁵`（彻底消失）。
- **好的初始化只有一个目标：让每一层前向激活方差与反向梯度方差都保持为常数 `1`（方差守恒）。**

#### 1. 线性层方差推导

设 `yⱼ = ∑ᵢ₌₁^{n_in} wᵢⱼ xᵢ`，假设 `w` 与 `x` 独立、均值为 0，那么：

`Var(y) = n_in × Var(w) × Var(x)`

要使 `Var(y) = Var(x)`，必须满足 `n_in × Var(w) = 1`，即 `Var(w) = 1 ÷ n_in`。

同理看反向传播 `dxᵢ = ∑ⱼ₌₁^{n_out} wᵢⱼ dyⱼ`，要使梯度方差不炸不灭，需要 `n_out × Var(w) = 1`，即 `Var(w) = 1 ÷ n_out`。

#### 2. Xavier 与 Kaiming 的折中与修正

- **Xavier / Glorot 初始化**（适合 Tanh / Sigmoid 等近似线性对称激活）：同时照顾前向和反向，取调和平均：
  `Var(W) = 2 ÷ (n_in + n_out)`
- **Kaiming / He 初始化**（适合 ReLU / LeakyReLU）：ReLU 会把负半轴全部砍成 0，导致**输出能量（二阶矩）恰好减半** `E[ReLU(z)²] = 0.5 × Var(z)`！为了补回这失去的一半方差，分子必须乘以 2：
  `Var(W) = 2 ÷ n_in`（fan_in 模式）

- **现代大模型附加技巧（残差深度缩放）**：在 GPT-2 / Llama 中，每层 Transformer Block 有 Attention 和 FFN 两条残差分支相加，经过 `L` 层后主干方差会线性增长到 `1 + 2L × Var(branch)`。
- 因此通常对每个残差分支的输出投影层 `W_o` 和 `W_down` 额外乘以缩放系数 `1 ÷ √(2L)`，让 100 层模型从第 0 步起输出方差依然稳稳锁定在 `O(1)`。

```python
import torch
import torch.nn as nn

def probe_variance(init_mode, layers=40, width=512):
    x = torch.randn(64, width)
    for _ in range(layers):
        W = torch.empty(width, width)
        if init_mode == "bad_small":
            nn.init.normal_(W, std=0.01)
        elif init_mode == "bad_large":
            nn.init.normal_(W, std=0.1)
        elif init_mode == "xavier":
            nn.init.xavier_normal_(W)
        elif init_mode == "kaiming":
            nn.init.kaiming_normal_(W, nonlinearity="relu")
        x = torch.relu(x @ W.T)
    return x.std().item()

for mode in ["bad_small", "bad_large", "xavier", "kaiming"]:
    print(f"{mode:10s} | 40 层 ReLU 后激活 std = {probe_variance(mode):.6e}")
```

运行结果：`bad_small` 衰减成 `0`，`bad_large` 炸成 `10¹²`，`xavier` 缩水到 `10⁻⁶`，只有 **`kaiming`** 经过 40 层后标准差依然稳定停在 **`1.0` 附近**。

---
### 第 16 课 `【核心必学】` 梯度消失与梯度爆炸：残差、门控与梯度裁剪（By Norm vs By Value）

深层网络（或长序列 RNN）的梯度本质上是**一长串雅可比矩阵的连乘**：

`∂L / ∂h₁ = (∂L / ∂h_L) × ∏ₜ₌₁^{L-1} (∂h_{t+1} / ∂hₜ)`

只要每个雅可比矩阵的最大奇异值略小于 1（如 `0.9`），乘 100 次就是 `0.9¹⁰⁰ ≈ 2.6 × 10⁻⁵`（**梯度消失**）；只要略大于 1（如 `1.1`），乘 100 次就是 `1.1¹⁰⁰ ≈ 13,780`（**梯度爆炸**）。

三大核心治理武器各司其职：

1. **残差连接（ResNet / Transformer）**：将乘法链改为「加法 + 乘法」`h_{t+1} = hₜ + F(hₜ)`，反向矩阵变为 `(I + ∂F/∂hₜ)`，确保最小奇异值被单位阵兜底在 1 附近，彻底根治梯度消失。
2. **门控机制（LSTM / GRU / SwiGLU）**：用数据驱动的 sigmoid 门动态决定「记住多少旧梯度」，在长距离依赖上打通记忆通道。
3. **梯度裁剪（Gradient Clipping）**：专治梯度爆炸，分为两种截然不同的做法：
   - **按范数裁剪（`clip_grad_norm_`，工程绝对主流）**：计算**全局所有参数梯度拼在一起的 L2 范数 `‖g‖₂`**，如果超过阈值 `c`（常用 `1.0`），就整体等比缩放 `g ← g × (c ÷ ‖g‖₂)`。**优点：严格保持梯度更新方向不变！**
   - **按值裁剪（`clip_grad_value_`）**：逐元素截断到 `[-v, +v]`。**缺点：会扭曲梯度的真实方向！** 比如 `[100, 1]` 被截成 `[1, 1]`，方向直接偏转 44°。

```python
import torch

# 演示按范数裁剪保留方向 vs 按值裁剪扭曲方向
g_orig = torch.tensor([100.0, 1.0])

g_norm = g_orig.clone()
max_norm = 1.0
total_norm = g_norm.norm(2)
if total_norm > max_norm:
    g_norm.mul_(max_norm / (total_norm + 1e-6))

g_val = torch.clamp(g_orig, -1.0, 1.0)

cos_norm = torch.dot(g_orig, g_norm) / (g_orig.norm() * g_norm.norm())
cos_val = torch.dot(g_orig, g_val) / (g_orig.norm() * g_val.norm())

print(f"按范数裁剪: {g_norm.tolist()} | 与原梯度余弦相似度={cos_norm.item():.6f}")
print(f"按值裁剪:   {g_val.tolist()} | 与原梯度余弦相似度={cos_val.item():.6f}")
```


**易错细节**：在 AMP 混合精度训练中，**必须在 `scaler.unscale_(optimizer)` 之后、`scaler.step(optimizer)` 之前**执行 `clip_grad_norm_`，否则你裁剪的是被放大 65536 倍的假梯度，导致裁剪阈值失效。

---

### 第 17 课 `【核心必学】` 归一化家族深度拆解：BatchNorm、LayerNorm、GroupNorm、RMSNorm 与 Pre-LN vs Post-LN

当中间层激活值的均值漂移、方差失控时，后续层就像在流沙上建大楼。归一化层的本质就是把特征张量沿指定维度拉回「零均值、单位方差」，再配两个可学习的缩放 `γ` 和偏移 `β` 恢复表达能力：

`y = γ × (x - μ) ÷ √(σ² + ε) + β`

不同归一化层的**唯一区别，就是「沿哪个维度切片求均值 `μ` 和方差 `σ²`」**。

> 🖼️ **配图占位（P-445）**：`assets/illustrations/ml-math-optimization-deep-learning-course/03-normalization-bn-ln-rmsnorm.webp`（16:9）—— BatchNorm、LayerNorm 与 RMSNorm 在三维张量切片上的归一化维度对照图。

| 归一化方法 | 张量维度示例 | 求统计量的维度 | 是否依赖 Batch Size | 典型主战场与特性 |
| :--- | :--- | :--- | :--- | :--- |
| BatchNorm (BN) | `(B, C, H, W)` | `(B, H, W)` 每个通道独立 | **是（致命弱点）** | CNN/ResNet；eval 用 `running_mean/var` |
| LayerNorm (LN) | `(B, T, D)` | `(D,)` 单样本单 Token | 否 | GPT-2/BERT/ViT；变长序列友好 |
| GroupNorm (GN) | `(B, C, H, W)` | `(C/G, H, W)` 通道分组 | 否 | 小 batch 目标检测、扩散模型 UNet |
| RMSNorm | `(B, T, D)` | `(D,)` **去掉减均值中心化** | 否 | **Llama/Qwen/Gemma 标配**，省计算提速 10–25% |

#### 1. RMSNorm 为什么敢直接砍掉减均值？

研究发现，LayerNorm 真正起决定作用的是**缩放不变性（重新缩放激活范数）**，而不是「把均值平移到 0」。RMSNorm 只除以均方根：

`RMSNorm(x) = γ × x ÷ √(mean(x²) + ε)`

少算一次均值归约、少读一遍内存，数学表达更简洁、GPU 访存更省。

#### 2. BatchNorm 的常见问题：`train()` vs `eval()` 统计量撕裂

- 训练时 BN 用当前 batch 的 `μ_B, σ²_B`（同时带一点噪声起到隐式正则效果），并以动量更新滑动平均值 `running_mean = (1 - m) × running_mean + m × μ_B`。 推理时一旦切 `model.eval()`，BN 立刻改用冻结的 `running` 值。
- 如果单卡 `batch_size` 只有 2 或 4，批统计量噪声极大会导致验证精度暴跌。

#### 3. Transformer 架构生死线：Post-LN vs Pre-LN

- **Post-LN（原始 Transformer）**：`x = LN(x + F(x))`。归一化卡在残差主干上，深层梯度被逐层缩放，**没有极其精细的 Warmup 极易训崩**。
- **Pre-LN（现代 LLM 绝对主流）**：`x = x + F(LN(x))`。归一化挪进残差支路内部，**主干恒等映射完全裸露畅通**，梯度从顶层一路滑到底层，训练稳定性大幅飞跃（代价是极端深层时可能出现表示坍缩，故常在最后再加一个 Final Norm）。

```python
import torch
import torch.nn as nn

# 手写 RMSNorm 与 PyTorch (如支持) / 公式等价验证
class RMSNorm(nn.Module):
    def __init__(self, dim: int, eps: float = 1e-6):
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(dim))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # 工程铁律：在 FP32 下算平方均值防溢出/下溢，再 cast 回原 dtype
        orig_dtype = x.dtype
        x_f = x.float()
        rms = torch.rsqrt(x_f.pow(2).mean(dim=-1, keepdim=True) + self.eps)
        return (x_f * rms).to(orig_dtype) * self.weight

x = torch.randn(2, 10, 64)
ln = nn.LayerNorm(64)
rms = RMSNorm(64)
print("LN 输出均值/方差:", round(ln(x)[0, 0].mean().item(), 4), round(ln(x)[0, 0].var(unbiased=False).item(), 4))
print("RMS 输出均方根:", round(rms(x)[0, 0].pow(2).mean().sqrt().item(), 4))
```

---
### 第 18 课 `【进阶精通】` 损失地形几何：鞍点、极小值平坦度（Sharp vs Flat）与批大小噪声尺度

初学优化常见误区是「卡在局部极小值里出不来」。但在拥有数亿参数的高维非凸损失地形里，真正的常态完全相反——**极高维空间里几乎不存在「所有方向都向上弯」的坏局部极小值，到处都是密密麻麻的鞍点（Saddle Points）！**

#### 1. 为什么高维空间鞍点比局部极小值多得多？

- 假设某临界点处海森矩阵的 `N` 个特征值各自有 `50%` 概率为正、`50%` 概率为负。 要成为局部极小值，必须**全部 `N` 个特征值同时为正**，概率仅为 `0.5ᴺ`！ 当 `N = 1000` 时，`0.5¹⁰⁰⁰ ≈ 10⁻³⁰¹`——比宇宙原子总数的倒数还小无数倍。
- 而梯度噪声（Mini-batch SGD 的随机抖动）恰恰能像轻轻推一把那样，帮优化器轻松滑离鞍点。

#### 2. 尖锐极小值（Sharp Minima）vs 平坦极小值（Flat Minima）

两个同样把训练 Loss 降到 `0.05` 的解，泛化能力可能天差地别：

- **尖锐极小值**（海森最大特征值 `λ_max` 很大）：测试集与训练集之间只要发生一点轻微分布偏移（等价于把损失地形左右平移了一点点），Loss 就会顺着陡峭岩壁暴涨。
- **平坦极小值**（`λ_max` 小、谷底宽阔）：地形稍有偏移，Loss 依然稳在低谷里，**测试集泛化显著更强**。

#### 3. 批大小噪声尺度（Gradient Noise Scale）

Mini-batch 的梯度可以拆成「真实全量梯度 + 零均值噪声」`g_B = g_true + ε_B`，噪声协方差与 `1 ÷ B` 成反比：

- **小 Batch Size**：噪声大，像自带高温抖动，不容易掉进尖锐窄坑，更容易逃逸到宽阔的平坦谷底。
- **超大 Batch Size**：梯度过于精准干净，需要配合更大的学习率、充分的 Warmup 与解耦权重衰减来补回探索性。

```python
import torch

# 用随机向量幂迭代（无需构建完整海森矩阵）估算模型曲率尖锐度指标 λ_max
x = torch.linspace(-2, 2, 100).unsqueeze(1)
y = torch.sin(x)
model = torch.nn.Sequential(torch.nn.Linear(1, 16), torch.nn.Tanh(), torch.nn.Linear(16, 1))
loss = torch.nn.functional.mse_loss(model(x), y)

params = list(model.parameters())
grads = torch.autograd.grad(loss, params, create_graph=True)
flat_g = torch.cat([g.reshape(-1) for g in grads])

# 1 步 Hessian-Vector Product (HVP) 演示：不展开 N×N 矩阵即可算 H @ v
v = torch.randn_like(flat_g)
v = v / v.norm()
hv_tuple = torch.autograd.grad(torch.dot(flat_g, v), params, retain_graph=False)
hv = torch.cat([h.reshape(-1) for h in hv_tuple])
rayleigh = torch.dot(v, hv).item()
print(f"参数量 N={flat_g.numel()} | 单次 HVP 估计的曲率方向导数 vᵀHv = {rayleigh:.4f}")
```


---

### 第 19 课 `【核心必学】` 正则化力学：Dropout 反向缩放、解耦权重衰减、标签平滑与 Mixup

正则化不是「乱加惩罚项碰运气」，每一种有效正则技术都在数学上针对性地压制模型的某种过拟合捷径：

#### 1. Dropout 与 Inverted Dropout 缩放

- 训练时以概率 `p` 随机把神经元置 0，逼迫网络学会**分布式冗余表征**，效果近似对 `2ⁿ` 个共享权重的子网络做指数级集成。
- 为了在 `model.eval()` 推理时不必把每个权重手动乘以 `(1 - p)`，PyTorch 采用 **Inverted Dropout**：训练前向时直接把保留下来的激活值除以 `(1 - p)`，保证训练与推理的激活期望严格一致：`E[x_drop] = (1 - p) × x ÷ (1 - p) = x`。

#### 2. 权重衰减（Weight Decay）与「参数豁免清单」

权重衰减每步按比例把参数往 0 收缩：`θ ← (1 - ηλ) θ`。**工程铁律：永远不要对 `bias`、`LayerNorm/RMSNorm.weight`、`Embedding` 随意施加常规强权重衰减**！因为归一化层的 `γ` 初始化为 `1`（表达「不缩放」），强行把 `γ` 往 0 拉会破坏层间信号尺度。

#### 3. 标签平滑（Label Smoothing）

- 把硬 one-hot 标签 `[1, 0, 0, 0]` 软化为 `y_smooth = (1 - ε) y + ε ÷ K`（例如 `ε = 0.1, K = 4` → `[0.925, 0.025, 0.025, 0.025]`）。
- 数学上它等价于**在交叉熵损失里加入一个惩罚预测分布过于尖锐的 `KL(Uniform ‖ Q)` 项**，阻止 logits 无限膨胀到 `+∞`，显著改善模型置信度校准（Calibration）。

#### 4. Mixup / CutMix：邻域线性插值

随机抽取两条样本按 `λ ~ Beta(α, α)` 混合：`x̃ = λ x₁ + (1 - λ) x₂`，`ỹ = λ y₁ + (1 - λ) y₂`。它强迫模型在样本之间的空白区域保持**线性过渡而非陡峭悬崖**，大幅增强对抗鲁棒性与泛化边界平滑度。

```python
import torch
import torch.nn.functional as F

# 验证 Inverted Dropout 期望守恒 & Label Smoothing 损失计算
torch.manual_seed(42)
x = torch.ones(10000, 10)
drop = torch.nn.Dropout(p=0.3)
drop.train()
out_train = drop(x)
print("Dropout 训练态均值（理论上严格逼近 1.0）:", round(out_train.mean().item(), 4))
print("非零元素缩放后的值（1/(1-0.3)=1.4286）:", round(out_train[out_train > 0][0].item(), 4))

# 标签平滑对比：极端自信 logits 在 hard vs smooth 标签下的损失差异
logits = torch.tensor([[10.0, -2.0, -2.0, -2.0]])
target = torch.tensor([0])
print("极自信 Hard CE:", round(F.cross_entropy(logits, target, label_smoothing=0.0).item(), 6))
print("极自信 Smooth(0.1) CE:", round(F.cross_entropy(logits, target, label_smoothing=0.1).item(), 6))
```

注意最后两行：标签平滑会让极自信样本的 Loss 维持在一个温和的正下界（防止权重继续疯长），所以**开了标签平滑后训练 Loss 的绝对数值偏高是完全正常的，看验证集 Acc/ECE 才是裁判！**

---
### 第 20 课 `【进阶精通】` 偏差-方差权衡与现代「双下降」（Double Descent）与 Grokking 直觉

传统教科书画给你的是一条漂亮的 U 型曲线：模型太小 → **欠拟合（高偏差 Bias）**；模型太大 → **过拟合（高方差 Variance）**，最优解在中间那个甜蜜点。但大模型时代狠狠改写了这条经验法则——**模型参数越过「插值阈值」之后，测试误差竟然会先飙升、再掉头持续下降！**

#### 1. 经典偏差-方差分解（MSE）

对于任意回归模型 `f̂(x)`，其期望测试误差可以严格拆为三项：

`E[(y - f̂(x))²] = Bias² + Variance + σ²_noise`

- **偏差平方 `Bias²`**：模型平均预测与真实规律之间的系统差距（模型表达力不够）。
- **方差 `Variance`**：换一批训练样本后，模型预测波动的剧烈程度（太敏感记噪声）。
- **不可约噪声 `σ²_noise`**：数据本身的随机底噪，任何模型都无法突破该下界。

#### 2. 现代双下降（Double Descent）

- **欠参数区（参数量 `P < 样本量 N`）**：遵循经典 U 型曲线，随着 `P` 接近 `N`（刚好能强行插值拟合全部带噪训练点），模型被迫用极其扭曲剧烈的高频曲线去穿过每一个噪声点，**测试误差在 `P ≈ N` 处达到尖峰爆炸**。
- **过参数区（`P ≫ N`）**：有无穷多组解都能做到训练误差为 0。此时梯度下降与权重衰减发挥**隐式正则化（最小范数偏好）**，从无数个零误差解中自动挑出最平滑的那一条，**测试误差再次下降，甚至远低于经典甜蜜点！**

#### 3. 顿悟现象（Grokking）

- 在小型算法任务（如模运算 `a + b mod 97`）上训练 Transformer 时，经常看到一类典型现象：训练准确率在第 500 步就达到 100%，而测试准确率连续 5,000 步死卡在 1% 随机水平；但只要**保持 Weight Decay 继续训练**，某一步测试准确率会像开窍了一样突然垂直拉升到 100%！

数学根因是：**记忆解参数范数大、泛化解参数范数小**，权重衰减持续侵蚀记忆电路，逼迫模型最终重构出简洁通用的代数结构。

```python
import numpy as np

# 用极简随机特征回归演示「插值阈值 P ≈ N」处的误差尖峰（双下降缩影）
rng = np.random.default_rng(1)
N_train, N_test, d = 30, 200, 10
X_tr = rng.normal(size=(N_train, d))
X_te = rng.normal(size=(N_test, d))
true_w = rng.normal(size=d)
y_tr = X_tr @ true_w + 0.3 * rng.normal(size=N_train)
y_te = X_te @ true_w

for P in [5, 15, 30, 60, 180]:
    W_rand = rng.normal(scale=1/np.sqrt(d), size=(d, P))
    Z_tr = np.tanh(X_tr @ W_rand)
    Z_te = np.tanh(X_te @ W_rand)
    # 最小范数伪逆解（等价于极端微小正则的 GD 终点）
    alpha = np.linalg.pinv(Z_tr) @ y_tr
    mse_te = np.mean((Z_te @ alpha - y_te) ** 2)
    print(f"特征维度 P={P:3d} (N={N_train}) | 测试 MSE = {mse_te:8.4f}")
```


看到 `P = 30` 恰好撞上 `N_train = 30` 时测试 MSE 猛然爆表，而 `P = 180` 时又奇迹般降回低位了吗？这就是现代深度学习为什么「越大越好训」的底层数理缩影。

---

## 阶段四：深入——现代优化器、学习率调度与混合精度训练（第 21–26 课）

### 第 21 课 `【核心必学】` 梯度下降三形态（Batch / Mini-batch / SGD）与临界批大小
#### 核心内容

**一句话：梯度下降的核心更新公式简单到只有一行：θₜ₊₁ = θₜ - η × gₜ。**

梯度下降的核心更新公式简单到只有一行：`θₜ₊₁ = θₜ - η × gₜ`。全部工程差异都集中在「用多少条样本估算这一次梯度 `gₜ`」：

| 形态 | 每次采样数 `B` | 梯度方差 | 硬件吞吐与逃逸能力 |
| :--- | :--- | :--- | :--- |
| Full-Batch GD | 全部 `N` 条 | `0`（精确） | 内存开销极大、极慢、易陷于尖锐极小值 |
| 纯 SGD | `1` 条 | 极大 | GPU 算力严重浪费、Loss 曲线剧烈锯齿 |
| Mini-batch SGD | `B` 条（如 32 ~ 4096） | `∝ 1/B` | **压榨 GPU 并行矩阵乘 + 保留有益噪声**，绝对主流 |

#### 临界批大小（Critical Batch Size, `B_crit`）

OpenAI 在《An Empirical Model of Large-Batch Training》里给出了极其重要的工程规律：**并非 Batch Size 翻倍，收敛所需步数就能永远减半！**

记 `B_noise = tr(Σ) ÷ ‖G_true‖₂²`（梯度噪声方差与真实梯度信号平方之比）：

- 当 **`B ≪ B_noise`（噪声主导区）**：每次把批大小翻倍，梯度信噪比显著提升，**达到同一目标 Loss 所需的步数几乎减半**（近似线性加速）。
- 当 **`B ≫ B_noise`（信号饱和区）**：梯度的随机噪声早已被平均干净了，再继续堆大 Batch Size，每步下降幅度几乎不再增加，**纯属白烧算力 Token！**

**配套学习率缩放法则**：
- 对于 **SGD**：一般采用线性缩放法则（Linear Scaling Rule）：`η_new = η_base × (B_new ÷ B_base)`（因为每 Epoch 更新步数少了 `k` 倍，需要步子迈大 `k` 倍）。
- 对于 **AdamW**：因为自带二阶矩归一化，通常采用更温和的平方根缩放法则：`η_new = η_base × √(B_new ÷ B_base)`，且必须在扩大批大小的同时**拉长 Warmup 步数**。

```python
import numpy as np

# 模拟梯度信噪比与边际收益随 Batch Size 的变化
rng = np.random.default_rng(0)
g_true = np.array([1.0, 0.5, -0.2, 0.8])
norm_sq = np.sum(g_true ** 2)
sigma = 3.0
# 单样本梯度噪声协方差 tr(Σ) = d * sigma^2
b_crit = (len(g_true) * sigma ** 2) / norm_sq
print(f"理论临界批大小 B_crit = {b_crit:.1f}")

for B in [4, 16, 64, 256, 1024]:
    # 估算 200 次随机 mini-batch 平均梯度的余弦相似度
    cos_list = []
    for _ in range(200):
        g_hat = g_true + rng.normal(scale=sigma / np.sqrt(B), size=len(g_true))
        cos_list.append(np.dot(g_hat, g_true) / (np.linalg.norm(g_hat) * np.linalg.norm(g_true)))
    print(f"B={B:4d} | 平均梯度方向余弦相似度 = {np.mean(cos_list):.4f}")
```

---
### 第 22 课 `【核心必学】` 动量（Momentum）与 Nesterov 加速梯度（NAG）物理直觉

在第 1 课参数工具里，当峡谷条件数 `κ = 14` 时，普通 SGD 在陡峭方向 `y` 上来回猛撞、在平坦方向 `x` 上龟速爬行。**Momentum（重球法）**借用了牛顿力学里「小球滚下山谷带有惯性」的智慧：

`vₜ = β × vₜ₋₁ + gₜ`（PyTorch 默认形式，`β` 常取 `0.9`）  
`θₜ₊₁ = θₜ - η × vₜ`

看清它如何一举两得：

- **在陡峭震荡方向 `y`**：梯度正负交替（`+10, -10, +10, -10`），指数滑动平均后正负相互抵消，**震荡幅度骤降！**
- **在平坦一致方向 `x`**：梯度长期同号（`-1, -1, -1, -1`），速度一路累加至稳态 **`v_∞ = g ÷ (1 - β)`**（当 `β = 0.9` 时相当于免费加速 **10 倍**）。

#### Nesterov 加速梯度（NAG）：先「探一步」再踩刹车

经典动量在极低谷容易因为惯性过大冲过头。Nesterov 做了极其优雅的一小步改动——**先按当前惯性预测下一拍的大概位置 `θ_lookahead = θₜ - ηβ vₜ₋₁`，再去那个超前位置计算梯度！**

- 下坡平坦处：超前位置梯度方向不变，加速更稳。
- 即将冲上对面陡坡时：超前位置已经提前感受到**反向阻力梯度**，相当于**提前点刹**，大幅收敛过冲震荡。

```python
import numpy as np

# 数值对比：条件数 κ=20 峡谷上 SGD vs Momentum vs NAG（50 步终点 Loss）
def run_opt(mode, kappa=20.0, lr=0.08, beta=0.9, steps=50):
    x, y = -4.0, 1.5
    vx, vy = 0.0, 0.0
    for _ in range(steps):
        if mode == "sgd":
            gx, gy = x, kappa * y
            x -= lr * gx
            y -= lr * gy
        elif mode == "mom":
            gx, gy = x, kappa * y
            vx = beta * vx + gx
            vy = beta * vy + gy
            x -= lr * vx
            y -= lr * vy
        elif mode == "nag":
            lx, ly = x - lr * beta * vx, y - lr * beta * vy
            gx, gy = lx, kappa * ly
            vx = beta * vx + gx
            vy = beta * vy + gy
            x -= lr * vx
            y -= lr * vy
    return 0.5 * (x * x + kappa * y * y)

for m in ["sgd", "mom", "nag"]:
    print(f"{m:4s} | 50 步后 Loss = {run_opt(m):.6f}")
```


---

### 第 23 课 `【核心必学】` 自适应优化器演进：AdaGrad → RMSProp → Adam 偏差修正 → 为什么 AdamW 完胜 L2-Adam
#### 核心内容

**一句话：自适应优化器演进。**

动量解决了「方向一致的加速」，但没有解决「**不同参数维度梯度量级相差 1000 倍**」的问题（例如稀疏词表里罕见词的 Embedding 梯度极稀疏、高频词梯度密集，或 Transformer 各层曲率悬殊）。自适应优化器的进化线就是一部修 Bug 史：

> 🖼️ **配图占位（P-444）**：`assets/illustrations/ml-math-optimization-deep-learning-course/02-optimizer-landscape-adamw-cosine.webp`（16:9）—— 损失地形等高线上 SGD 动量与 AdamW 自适应步长及余弦学习率衰减轨迹图。

1. **AdaGrad**（2011）：累计全部历史梯度平方 `Gₜ = ∑ᵢ₌₁ᵗ gᵢ²`，更新时除以 `√(Gₜ + ε)`。**缺点**：`Gₜ` 只增不减，训练后期学习率被活活压成 0，提前罢工。
2. **RMSProp**（2012）：改用**指数移动平均** `vₜ = β₂ vₜ₋₁ + (1 - β₂) gₜ²`，遗忘远古梯度，让有效学习率保持稳健。
3. **Adam**（2014）：把 **Momentum 一阶矩 `mₜ`** 和 **RMSProp 二阶矩 `vₜ`** 合体，并加上关键的**冷启动偏差修正（Bias Correction）**。
   - 为什么必须做偏差修正？因为 `m₀ = 0, v₀ = 0`，第 1 步 `v₁ = (1 - β₂) g₁²`。若 `β₂ = 0.999`，则 `v₁` 只有真实梯度平方的 **`0.1%`**，严重偏向 0。
   - 修正公式：`m̂ₜ = mₜ ÷ (1 - β₁ᵗ)`，`v̂ₜ = vₜ ÷ (1 - β₂ᵗ)`，随后更新 `θₜ₊₁ = θₜ - η × m̂ₜ ÷ (√v̂ₜ + ε)`。

#### 致命差异：Adam + L2 正则 vs AdamW（解耦权重衰减）

很多工程师以为「在 Loss 里加 `0.5λ‖θ‖²`（即 `weight_decay` 传进老版 Adam）」等价于权重衰减。**错！大错特错！**

- 在 **SGD** 中：`g_total = g + λθ`，更新 `θ ← θ - ηg - ηλθ = (1 - ηλ)θ - ηg`，两者确实严格等价。
- 在 **Adam** 中：`λθ` 被混进了梯度 `g_total`，一起进入了分母 `√v̂ₜ` 的自适应缩放！**梯度历史越大（更新剧烈）的参数，分母 `√v̂ₜ` 越大，其 L2 惩罚反而被缩得越小！** 导致权重衰减彻底失效且与学习率耦死。
- **AdamW**（Loshchilov & Hutter, 2019）把权重衰减从梯度中彻底剥离（Decoupled），直接作用在参数本体上：
  `θₜ₊₁ = (1 - ηλ) × θₜ - η × m̂ₜ ÷ (√v̂ₜ + ε)`

**记住这个黄金结论**：用 Adam 系列优化器时，**永远选 `torch.optim.AdamW` 而不是 `Adam`**，并确保 `bias` 与 `Norm` 参数组 `weight_decay=0.0`。

```python
import torch

# 验证第 1 步 Adam 偏差修正的必要性 & Adam vs AdamW 参数组配置规范
b1, b2 = 0.9, 0.999
g = 2.0
v1_raw = (1 - b2) * (g ** 2)
v1_hat = v1_raw / (1 - b2 ** 1)
print(f"第 1 步真实 g²={g**2:.4f} | 未修正 v1={v1_raw:.6f} (严重低估!) | 修正后 v̂1={v1_hat:.4f}")

# 生产级 AdamW 参数分组模板（解耦 bias 与 norm 权重衰减）
def build_adamw_groups(model, lr=3e-4, wd=0.1, betas=(0.9, 0.95)):
    decay, no_decay = [], []
    for name, p in model.named_parameters():
        if not p.requires_grad:
            continue
        # 铁律：一维参数（bias、LayerNorm/RMSNorm 权重）不做权重衰减
        if p.ndim < 2 or "bias" in name or "norm" in name:
            no_decay.append(p)
        else:
            decay.append(p)
    return torch.optim.AdamW([
        {"params": decay, "weight_decay": wd},
        {"params": no_decay, "weight_decay": 0.0},
    ], lr=lr, betas=betas, eps=1e-8)
```

---
### 第 24 课 `【进阶精通】` 现代大模型优化器前沿：Adafactor、8-bit AdamW、Lion 与 Muon 矩阵正交化直觉
#### 核心内容

**一句话：现代大模型优化器前沿。**

- 训练一个 70B（700 亿）参数的大模型时，光优化器状态就吃得让人肉疼：**FP32 权重(4B) + 梯度(4B) + AdamW 一阶矩 m(4B) + 二阶矩 v(4B) = 每参数 16 字节！** 70B 参数仅静态状态就要 **1.12 TB 显存**（不算激活值）！
- 现代优化器演进就是围绕「省显存」与「更优二阶几何」展开的：

| 优化器 | 状态显存/参数 | 核心创新点 | 典型适用场景 |
| :--- | :--- | :--- | :--- |
| 标准 AdamW | 8 字节（m + v） | 解耦权重衰减，稳定标杆 | 绝大多数 CV/NLP/LLM 基线 |
| Adafactor | **极低（行列分解）** | 将 `m × n` 的 `v` 近似分解为行均值 `r(m)` 与列均值 `c(n)` 外积 | 显存受限微调（如 T5 时代） |
| 8-bit AdamW | ~2 字节（动态分块量化） | 对 `m`、`v` 状态做块级非线性 8-bit 量化，精度几乎无损 | 单卡/多卡 LoRA 或全参微调省显存 |
| Lion | 4 字节（**只有 m**） | 只存一阶矩，用 `sign(β₁ m + (1-β₁)g)` 取符号更新（固定步长幅度） | 视觉/扩散与部分 LLM；需调小 LR 3–10 倍、调大 WD |
| **Muon** | ~4 字节（动量矩阵） | 对**二维线性层梯度动量矩阵**做 Newton-Schulz 正交化 | 2024–2025 大模型预训练新星，极高 Token 效率 |

#### 一分钟看懂 Muon 为什么在 LLM 预训练里惊艳众人

AdamW 是**逐元素（coordinate-wise）**独立缩放每个参数，忽略了「权重 `W` 是一个整体二维矩阵」的事实。如果动量矩阵 `M` 的奇异值谱严重倾斜（少数大奇异值主导），AdamW 依然受限于行/列相关性。

- **Muon（MomentUm Orthogonalized by Newton-Schulz）**把二维动量矩阵 `M = U Σ Vᵀ` 的所有奇异值直接拉平近似为 `1`，得到最接近 `M` 的正交矩阵 `U Vᵀ`（**谱范数归一化**）！
- 不需要昂贵的 `svd()`，只需在 GPU BF16 矩阵乘上跑 5 步纯多项式 **Newton-Schulz 迭代**，就能飞速完成近似正交化：

```python
import torch

def zeropower_via_newtonschulz5(G: torch.Tensor, steps: int = 5) -> torch.Tensor:
    """简化版 Muon 核心算子：用 5 步纯矩阵乘近似将 G 的奇异值拉平至 ~1"""
    assert G.ndim == 2
    a, b, c = 3.4445, -4.7750, 2.0315
    X = G.float()
    if G.size(0) > G.size(1):
        X = X.T
    X = X / (X.norm() + 1e-7)  # 归一化 Frobenius 范数，确保奇异值落入 [0, 1] 收敛域
    for _ in range(steps):
        A = X @ X.T
        B = b * A + c * (A @ A)
        X = a * X + B @ X
    if G.size(0) > G.size(1):
        X = X.T
    return X

G = torch.randn(32, 16)
# 人为放大第一个奇异值，模拟极端病态梯度矩阵
G_skew = G.clone()
G_skew[:, 0] *= 30.0
s_before = torch.linalg.svdvals(G_skew)
O = zeropower_via_newtonschulz5(G_skew, steps=5)
s_after = torch.linalg.svdvals(O)
print(f"正交化前条件数 σ_max/σ_min = {(s_before[0]/s_before[-1]).item():.2f}")
print(f"正交化后条件数 σ_max/σ_min = {(s_after[0]/s_after[-1]).item():.2f} (几乎全平!)")
```

工程实践中，Muon 通常**只用于隐藏层的 2D 线性权重矩阵**，而 `Embedding`、输出头 `lm_head` 与 1D `Norm/bias` 参数依然交给 AdamW 处理。

---
### 第 25 课 `【核心必学】` 学习率调度：Linear Warmup（防 Adam 早期方差过大）、Cosine、WSD 与 OneCycleLR

如果说优化器是赛车引擎，**学习率调度器（LR Scheduler）**就是油门与刹车踏板。

#### 1. 为什么必须有 Linear Warmup（线性预热）？

训练刚启动的 100~2000 步里：
- 权重还是随机初始化的，损失地形陡峭且不规则。
- AdamW 的二阶矩估计 `vₜ` 只见过寥寥几个 batch，样本方差极大，一旦某个 batch 恰好梯度很小，分母 `√v̂ₜ` 偏小就会把有效更新步长瞬间弹射放大。
- **Linear Warmup** 在前 `T_w` 步将学习率从 `0` 线性爬升到峰值 `η_max`（LLM 常取总步数的 `1%~5%`），等 `mₜ` 和 `vₜ` 统计平稳、权重离开随机悬崖后，再全速巡航。

#### 2. 主流三大衰减策略对比

| 调度策略 | 曲线形状 | 核心公式与特点 | 最佳使用场景 |
| :--- | :--- | :--- | :--- |
| **Warmup + Cosine** | 线性爬升 → 余弦平滑滑落至 `0.1 × η_max` | `η(t) = η_min + 0.5(η_max - η_min)(1 + cos(πp))`；末尾低 LR 精细收敛至宽谷 | 提前确定好总训练步数的经典标配 |
| **WSD（Warmup-Stable-Decay）** | 线性爬升 → **长平台恒定** → 末尾骤降退火 | 随时可以从 Stable 平台**分叉退火**出不同数据量checkpoint，支持无限续训。 | **现代开源大模型预训练（MiniCPM/Qwen/DeepSeek）** |
| **OneCycleLR** | 升到高 LR 再快速余弦降到接近 0，反向联动动量 | 超收敛（Super-Convergence），用高 LR 当隐式正则跨越窄谷 | 固定小 Epoch 的 CV/表格监督训练 |

注意一个**常见工程坑**：余弦衰减的终点 `η_min` 一般设为 **`0.1 × η_max`** 而不是绝对 `0`（或根据任务设为 `0.01~0.1`）；另外如果做了断点续训，**须同时保存 `scheduler.state_dict()`**，否则重启后学习率突然跳回峰值，瞬间打出巨大 Loss Spike。

```python
import math

def cosine_with_warmup_lr(step, total_steps, warmup_steps, max_lr=3e-4, min_lr=3e-5):
    if step < warmup_steps:
        return max_lr * (step + 1) / max(1, warmup_steps)
    progress = (step - warmup_steps) / max(1, total_steps - warmup_steps)
    progress = min(1.0, max(0.0, progress))
    return min_lr + 0.5 * (max_lr - min_lr) * (1.0 + math.cos(math.pi * progress))

def wsd_lr(step, total_steps, warmup_steps, decay_steps, max_lr=3e-4, min_lr=0.0):
    if step < warmup_steps:
        return max_lr * (step + 1) / max(1, warmup_steps)
    if step < total_steps - decay_steps:
        return max_lr  # 恒定巡航平台，随时可续训分叉!
    progress = (step - (total_steps - decay_steps)) / max(1, decay_steps)
    return min_lr + 0.5 * (max_lr - min_lr) * (1.0 + math.cos(math.pi * progress))

for s in [0, 50, 100, 500, 850, 1000]:
    print(f"step={s:4d} | Cosine LR={cosine_with_warmup_lr(s, 1000, 100):.6f} | WSD LR={wsd_lr(s, 1000, 100, 200):.6f}")
```


---

### 第 26 课 `【核心必学】` 混合精度训练数学：AMP、FP16 动态 Loss Scaling、BF16 与梯度累积等价性

现代 GPU 的 Tensor Core 在 FP16 / BF16 下的算力是 FP32 的 **2~8 倍**，显存带宽压力直接砍半。混合精度训练（AMP）不是盲目把所有张量转半精度，而是精密的「精度分工」：

| 计算/存储对象 | 推荐精度 | 数学理由 |
| :--- | :--- | :--- |
| 矩阵乘与卷积前向/反向（GEMM/Conv） | **BF16**（首选）或 FP16 | 吃满 Tensor Core 吞吐，省一半激活显存 |
| 归约敏感算子（Softmax、CE Loss、LayerNorm/RMSNorm） | **FP32** | 防止指数上溢与极小方差分母失真 |
| 模型主权重（Master Weights）与 AdamW 状态 `m, v` | **FP32** | 防止「大数吃小数」导致微小学习率更新被吞噬 |

#### FP16 必备机制：Dynamic Loss Scaling

BF16 因为拥有 8 位指数（与 FP32 同动态范围），**不需要 GradScaler**；而老卡（V100/T4 等）跑 FP16 时，极小梯度（如 `10⁻⁶`）直接下溢成 0。Dynamic Loss Scaling 的解法非常巧妙：

1. 前向算出标量 `loss` 后，先乘以缩放因子 `S`（初始如 `S = 65536`）：`(loss * S).backward()`。
2. 所有梯度都同时被放大了 `S` 倍，逃离 FP16 下溢死区。
3. 更新权重前执行 `scaler.unscale_(optimizer)`，把梯度再除以 `S` 还原到真实尺度。
4. 如果检查到梯度里有 `Inf/NaN`，**跳过本步参数更新并把 `S` 减半**；若连续 2000 步一切正常，把 `S` 翻倍继续探索更大动态范围。

#### 梯度累积（Gradient Accumulation）的两条等价性注意

显存装不下大 batch `B = 128`，只好拆成 `K = 4` 个 `micro_batch = 32` 累加梯度再 `step()` 一次：

1. **必须除 `K`**：PyTorch 默认 `loss.backward()` 是累加梯度。如果用 `reduction='mean'` 而不写 `loss = loss / K`，等效梯度会被放大 `K` 倍！（若不同 micro-batch 有效 Token 数不等，更精确的做法是按**全局总 Token 数**归一化）
2. **BatchNorm 不等价！** 梯度累积只累积了梯度，**无法扩大 BatchNorm 前向统计窗口**——每步 BN 依然只看 32 条样本的均值方差！所以小 micro-batch + 大梯累场景优先用 GroupNorm / LayerNorm / RMSNorm。

```python
import torch
import torch.nn as nn
import torch.nn.functional as F

# 严格验证：大 batch 一次更新 vs 梯度累积 (除 K) 的梯度误差应接近 0
torch.manual_seed(0)
model = nn.Sequential(nn.Linear(8, 16), nn.GELU(), nn.Linear(16, 4))
X_all = torch.randn(16, 8)
y_all = torch.randint(0, 4, (16,))

# 1. 大 batch=16 一次性算
model.zero_grad(set_to_none=True)
loss_full = F.cross_entropy(model(X_all), y_all)
loss_full.backward()
grads_full = [p.grad.clone() for p in model.parameters()]

# 2. 梯度累积：4 个 micro_batch=4
K = 4
model.zero_grad(set_to_none=True)
for i in range(K):
    xb = X_all[i * 4:(i + 1) * 4]
    yb = y_all[i * 4:(i + 1) * 4]
    loss_mb = F.cross_entropy(model(xb), yb) / K
    loss_mb.backward()

max_diff = max((g1 - p.grad).abs().max().item() for g1, p in zip(grads_full, model.parameters()))
print(f"梯度累积与全批最大误差（应 ~1e-7）: {max_diff:.2e}")
```


---

## 阶段五：精通——缩放律、注意力稳定、排障取证与手写引擎（第 27–32 课）

### 第 27 课 `【进阶精通】` 神经缩放律（Scaling Law）：Kaplan vs Chinchilla、算力最优前沿与不可约熵下界
#### 核心内容

**一句话：大模型训练动辄烧掉百万美元算力，工程师绝不能靠「先拍个模型尺寸跑跑看」。**

大模型训练动辄烧掉百万美元算力，工程师绝不能靠「先拍个模型尺寸跑跑看」。**神经缩放律（Neural Scaling Laws）**发现：在参数量 `N`、训练 Token 数 `D` 和总算力 `C` 的好几个数量级跨度内，测试交叉熵损失 `L` 居然呈现极其优雅的**幂律关系（双对数坐标下的直线）**：

`L(N, D) = E + A ÷ N^α + B ÷ D^β`

- **`E`（不可约损失下界）**：自然语言本身的香农熵底噪（大约在 `1.69 nats` 左右，再大的模型也降不破它）。
- **`A ÷ N^α`**：受模型容量限制带来的误差。
- **`B ÷ D^β`**：受训练数据量限制带来的误差。

此外，Dense Transformer 的训练总浮点运算量（FLOPs）满足经典的黄金估算式：

**`C ≈ 6 × N × D`**（前向约 `2ND`，反向求输入与权重梯度约 `4ND`，合计 `6ND`）

#### Kaplan (2020) vs Chinchilla (2022) 的重大修正

| 结论维度 | Kaplan et al. (2020) | Chinchilla / Hoffmann et al. (2022) |
| :--- | :--- | :--- |
| 最优配比（固定算力 `C`） | 偏向**狂堆参数 `N`**（`N ∝ C^0.73, D ∝ C^0.27`） | **参数与数据等比例放大**（`N ∝ C^0.5, D ∝ C^0.5`） |
| 经验 Token/参数比 | 偏欠训练（如 GPT-3 175B 只训了 300B tokens，比值 ~1.7） | **约 `D ≈ 20 × N`**（如 70B 模型配 1.4T tokens） |
| 工程现实演进 | — | 现代小模型为降低**推理成本**，普遍**刻意超训（Over-train）**至 `100N ~ 500N`（如 Llama-3 8B 训了 15T tokens） |

```python
# 计算不同规模 Dense LLM 的 Chinchilla 最优算力与训练耗时粗估
def estimate_training(params_b, tokens_t, gpu_count=64, tflops_per_gpu=300):
    # 假设单卡实际有效 MFU 后的算力约 300 TFLOPs (如 H100 BF16 实测约 40%~50% MFU)
    N = params_b * 1e9
    D = tokens_t * 1e12
    flops = 6 * N * D
    total_flops_per_sec = gpu_count * tflops_per_gpu * 1e12
    days = flops / total_flops_per_sec / 86400
    return flops, days

for name, N_b, D_t in [("Chinchilla-7B", 7, 0.14), ("Llama3-8B超训", 8, 15.0), ("Chinchilla-70B", 70, 1.4)]:
    fl, d = estimate_training(N_b, D_t, gpu_count=512, tflops_per_gpu=350)
    print(f"{name:16s} | 总算力={fl:.2e} FLOPs | 512卡预计={d:6.2f} 天")
```

**核心启示**：**训练看总算力 `6ND`，推理看参数量 `N`！** 所以如果一个模型将被调用数十亿次，用比 Chinchilla 多 10 倍的数据去「过度训练」一个 8B 小模型，往往比训练一个 70B 大模型划算百倍。

---
### 第 28 课 `【进阶精通】` 最大更新参数化（μP）直觉：在小模型上调一次超参直接迁移到百亿大模型

- 传统参数化（SP，Standard Parameterization）有个极痛的工程问题：你在 `width = 256` 的小代理模型上辛辛苦苦搜出最优学习率 `lr = 1e-3`，等放大到 `width = 4096` 正式开训时，**最优学习率彻底失效、直接炸 Loss**——因为大模型每层宽度 `n` 增大 16 倍后，前向激活更新量 `Δh` 随宽度发散或缩水，必须重新烧钱做超参网格搜索。

**μP（Maximal Update Parameterization，Yang et al. 2022）**从数学上推导出唯一一套「**特征更新幅度与网络宽度 `n` 无关（始终 `Θ(1)`）**」的缩放规则。对使用 **AdamW** 的隐藏层而言，核心法则极其清爽：

| 层类型 | 初始化方差 | AdamW 学习率缩放 | 输出前向乘子 |
| :--- | :--- | :--- | :--- |
| 输入层（Embedding / Input） | `Θ(1)` | `Θ(1)` | `Θ(1)`（或固定缩放） |
| 隐藏层线性矩阵 `W` | `Θ(1 / n_in)` | **`Θ(1 / n_in)`**（宽度翻倍，LR 减半） | `1` |
| 输出层（`lm_head`） | `Θ(1 / n_in)`（或 0） | **`Θ(1 / n_in)`** | **`Θ(1 / n_in)`**（或 `base_width / width`） |

这样一来，无论模型宽度是 `256`、`1024` 还是 `8192`，**各个宽度下测试 Loss vs `log(lr)` 曲线的最低点会奇迹般重合在同一个横坐标上！**

```python
import torch
import torch.nn as nn

# 直观演示：SP 下宽度放大导致第 1 步输出更新 Δh 暴涨，而 μP 下 Δh 保持稳定 O(1)
def measure_step_delta(width, use_mup=False):
    torch.manual_seed(0)
    x = torch.randn(8, width)
    lin = nn.Linear(width, width, bias=False)
    nn.init.normal_(lin.weight, std=width ** -0.5)
    y0 = lin(x)
    # 模拟 AdamW 更新：每个元素近似沿 ±1 方向移动 lr
    lr = (1e-2 * (256.0 / width)) if use_mup else 1e-2
    with torch.no_grad():
        lin.weight -= lr * torch.sign(torch.randn_like(lin.weight))
    y1 = lin(x)
    return (y1 - y0).abs().mean().item()

print("宽度  | SP Δh 均值 | μP Δh 均值")
for w in [256, 1024, 4096]:
    print(f"{w:4d}  | {measure_step_delta(w, False):10.4f} | {measure_step_delta(w, True):10.4f}")
```

运行输出里你会亲眼看到：宽度从 `256` 扩到 `4096`（放大 16 倍），SP 的 `Δh` 猛涨 **4 倍**（按 `√width` 发散）；而 μP 只是把隐藏层学习率乘了个 `base_width / width`，`Δh` 居然**纹丝不动地稳在常数附近！**

---
### 第 29 课 `【进阶精通】` 注意力机制的数学稳定性：1/√d_k、FlashAttention 在线 Softmax、QK-Norm 与 Soft-Capping

Transformer 之所以能跑通 100k+ 超长上下文而不崩不炸，全靠四项精密的数学稳定性设计：

#### 1. 为什么必须除以 `√d_k`？

- 设 `q, k ∈ ℝ^{d_k}` 各分量独立同分布、均值 0 方差 1，则点积 `q · k = ∑ᵢ₌₁^{d_k} qᵢ kᵢ` 的均值是 0，但方差是 **`d_k`**（标准差 `√d_k`）！
- 当 `d_k = 128` 时，点积轻易飙到 `±30`，把 Softmax 推进饱和区（一个概率 `0.99999`，其余全 `0`），**Softmax 雅可比梯度几乎归零**！ 除以 `√d_k` 瞬间把方差拉回 `1`。

#### 2. FlashAttention 的数学魔法：Online Softmax 分块归约

- 标准注意力要显式存下 `N × N` 注意力矩阵（`N = 32768` 时单头 FP16 矩阵就 2 GB），且 Bottleneck 在慢速 HBM 显存读写。
- FlashAttention **完全不改变数学结果**，利用**分块在线 Softmax（Online Softmax）**在高速 SRAM 里一块块流式更新最大值 `m` 与指数分母 `ℓ`：

- 新块进来时算出局部最大值 `m_new = max(m_old, m_block)`。
- 用修正系数 `exp(m_old - m_new)` 动态缩回历史累加的分母 `ℓ` 与输出向量 `O`。
- **显存复杂度从 `O(N²)` 骤降至 `O(N)`！**

#### 3. QK-Norm 与 Logit Soft-Capping（防止长训熵坍缩与 Spike）

超大模型训到中后期，注意力权重范数自然长大，使 `QKᵀ / √d_k` 的 logits 再次膨胀飙过 `50`，引发突发 Loss Spike。现代两大绝招：
- **QK-Norm**（Gemma 2 / Qwen 3 / ViT-22B）：在算点积前先对 `Q` 和 `K` 分别做一次 `RMSNorm`，硬性锁死点积上界。
- **Logit Soft-Capping**（Gemma 2）：用 `cap × tanh(logits ÷ cap)` 平滑软截断（例如 `cap = 30.0` 或 `50.0`），彻底杜绝极端打分。

```python
import torch

# 验证分块 Online Softmax 与全量标准 Softmax 数值严格一致（误差 ~1e-6）
torch.manual_seed(42)
z = torch.randn(1024)
# 标准全量 Softmax
p_std = torch.softmax(z, dim=0)

# 分 4 块 Online Softmax 计算归一化常数与输出
chunks = z.chunk(4)
m = torch.tensor(-float("inf"))
l = torch.tensor(0.0)
for c in chunks:
    m_new = torch.maximum(m, c.max())
    l = l * torch.exp(m - m_new) + torch.exp(c - m_new).sum()
    m = m_new

p_online = torch.exp(z - m) / l
print("Online Softmax 与标准 Softmax 最大误差:", (p_std - p_online).abs().max().item())

# Logit soft-capping 示例
cap = 30.0
extreme = torch.tensor([-200.0, -30.0, 0.0, 30.0, 200.0])
print("Soft-cap(30) 后:", [round(v, 3) for v in (cap * torch.tanh(extreme / cap)).tolist()])
```

---
### 第 30 课 `【核心必学】` 真实训练病症取证排障：Loss Spike、NaN 定位、死神经元与泛化鸿沟

当一个跑了 3 天的训练突然崩盘时，菜鸟只会改个学习率从头重跑，老手会像法医一样按 **5 分钟取证 SOP** 精准抓出真凶：

#### 取证 1：NaN / Inf 第一现场定位

在崩溃前的短复现脚本里开启 `torch.autograd.set_detect_anomaly(True)`（**注意：会拖慢 3–5 倍速度，仅排障时开，严禁留生产！**），或者给关键模块挂载轻量前向/反向 Hook，直接打印**第一个吐出非有限值（`~torch.isfinite(t).all()`）的层名与算子**。

#### 取证 2：Loss Spike 黄金四查

1. **查坏批次**：把引发尖峰的 `batch_idx` 数据 dump 出来，看有没有全 `pad` 导致 `valid_tokens = 0`（除零）、标签越界 `-1` 未 ignore、或重复乱码文本。
2. **查梯度范数尖峰**：记录每步裁剪前的 `total_grad_norm`，若尖峰比 Loss Spike 早出现 1 步，说明是曲率悬崖冲击，调低 `AdamW beta2`（`0.999 → 0.95`）并启用 `QK-Norm`。
3. **查死神经元比例**：监控 ReLU/SwiGLU 激活张量中 `(act == 0).float().mean()`，若某层超过 `90%` 为 0，说明初始化过偏或学习率过高把神经元打死了。
4. **查 Train–Val Gap 归因**：若 Train Acc 99% 而 Val Acc 65%（过拟合）且 Val Loss 飙升，优先查置信度校准（加 Label Smoothing / Dropout / Weight Decay）；若 Train Loss 和 Val Loss **同步偏高**，说明是欠拟合或代码 Bug（如学习率太小、数据增强太狠、忘记解冻主干）。

```python
import torch
import torch.nn as nn

def attach_nan_watch(model: nn.Module):
    """零侵入 NaN/Inf 前向取证钩子（仅调试期启用）"""
    handles = []
    for name, module in model.named_modules():
        if len(list(module.children())) == 0:  # 仅挂载叶子层
            def _hook(mod, inp, out, n=name):
                if isinstance(out, torch.Tensor) and not torch.isfinite(out).all():
                    raise RuntimeError(
                        f"[NaN/Inf 取证] 首次爆发层: {n} | shape={tuple(out.shape)} "
                        f"| nan={torch.isnan(out).sum().item()} | inf={torch.isinf(out).sum().item()}"
                    )
            handles.append(module.register_forward_hook(_hook))
    return handles

# 用完记得移除钩子: for h in handles: h.remove()
print("轻量 NaN 监视钩子定义完成，可在 1 秒内定位首个爆数值叶子层。")
```


建议每次新写模型架构后，强制先跑 **「Overfit 1 Batch 冒烟测试」**：只拿 1 个 8 样本的 mini-batch 训 100 步。**如果连 8 条样本都背不到 `Loss < 0.01`，绝对不要浪费一分钟去跑全量数据集！**

---

### 第 31 课 `【进阶精通】` 综合实战：100 行纯 Python 从零手写微自动微分引擎与 AdamW 优化器
#### 核心内容

**一句话：100 行纯 Python 从零手写微自动微分引擎与 AdamW 优化器。**

- 学数学的最高境界是「**我不用 PyTorch，也能用 100 行纯 Python 写出计算图、反向传播、Cross-Entropy 与 AdamW！**」下面的 `MicroVal` 引擎完全不依赖任何第三方库，却完整包含了：动态计算图构建、拓扑排序反向传播、分支梯度累加 `+=`、防溢出的 Softmax、以及带偏差修正的解耦 AdamW。

```python
import math
import random

class Val:
    """标量级动态计算图节点（纯 Python 微自动微分引擎）"""
    def __init__(self, data, children=(), op=""):
        self.data = float(data)
        self.grad = 0.0
        self._backward = lambda: None
        self._prev = set(children)
        self._op = op

    def __add__(self, other):
        other = other if isinstance(other, Val) else Val(other)
        out = Val(self.data + other.data, (self, other), "+")
        def _bwd():
            self.grad += out.grad
            other.grad += out.grad
        out._backward = _bwd
        return out

    def __radd__(self, other): return self + other
    def __neg__(self): return self * -1.0
    def __sub__(self, other): return self + (-other)

    def __mul__(self, other):
        other = other if isinstance(other, Val) else Val(other)
        out = Val(self.data * other.data, (self, other), "*")
        def _bwd():
            self.grad += other.data * out.grad
            other.grad += self.data * out.grad
        out._backward = _bwd
        return out

    def __rmul__(self, other): return self * other

    def tanh(self):
        t = math.tanh(self.data)
        out = Val(t, (self,), "tanh")
        def _bwd():
            self.grad += (1.0 - t * t) * out.grad
        out._backward = _bwd
        return out

    def exp(self):
        e = math.exp(max(-50.0, min(50.0, self.data)))  # 数值保护
        out = Val(e, (self,), "exp")
        def _bwd():
            self.grad += e * out.grad
        out._backward = _bwd
        return out

    def log(self):
        v = max(1e-12, self.data)
        out = Val(math.log(v), (self,), "log")
        def _bwd():
            self.grad += (1.0 / v) * out.grad
        out._backward = _bwd
        return out

    def backward(self):
        topo, visited = [], set()
        def build(v):
            if v not in visited:
                visited.add(v)
                for c in v._prev:
                    build(c)
                topo.append(v)
        build(self)
        self.grad = 1.0
        for node in reversed(topo):
            node._backward()

class MicroAdamW:
    """带冷启动偏差修正与解耦权重衰减的 AdamW"""
    def __init__(self, params, lr=0.05, beta1=0.9, beta2=0.99, eps=1e-8, wd=0.01):
        self.params = params
        self.lr, self.b1, self.b2, self.eps, self.wd = lr, beta1, beta2, eps, wd
        self.m = [0.0] * len(params)
        self.v = [0.0] * len(params)
        self.t = 0

    def step(self):
        self.t += 1
        for i, p in enumerate(self.params):
            g = p.grad
            self.m[i] = self.b1 * self.m[i] + (1 - self.b1) * g
            self.v[i] = self.b2 * self.v[i] + (1 - self.b2) * (g * g)
            m_hat = self.m[i] / (1 - self.b1 ** self.t)
            v_hat = self.v[i] / (1 - self.b2 ** self.t)
            # 解耦权重衰减：直接作用于参数本体 p.data，不进入 m/v 分母
            p.data = p.data * (1 - self.lr * self.wd) - self.lr * m_hat / (math.sqrt(v_hat) + self.eps)

    def zero_grad(self):
        for p in self.params:
            p.grad = 0.0

# 实战验收：纯 Python 训练一个微型 MLP 解决非线性 XOR 分类（交叉熵损失）
random.seed(42)
W1 = [[Val(random.uniform(-1, 1)) for _ in range(2)] for _ in range(4)]
b1 = [Val(0.0) for _ in range(4)]
W2 = [[Val(random.uniform(-1, 1)) for _ in range(4)] for _ in range(2)]
b2 = [Val(0.0) for _ in range(2)]
params = [p for row in W1 for p in row] + b1 + [p for row in W2 for p in row] + b2
opt = MicroAdamW(params, lr=0.08, wd=0.01)

data = [([0, 0], 0), ([0, 1], 1), ([1, 0], 1), ([1, 1], 0)]
for epoch in range(1, 121):
    total_loss = Val(0.0)
    for x, y in data:
        h = [(W1[j][0] * x[0] + W1[j][1] * x[1] + b1[j]).tanh() for j in range(4)]
        logits = [sum(W2[c][j] * h[j] for j in range(4)) + b2[c] for c in range(2)]
        m_val = max(logits[0].data, logits[1].data)  # 平移防溢出
        exps = [(l - m_val).exp() for l in logits]
        denom = exps[0] + exps[1]
        loss_i = -(exps[y].log() - denom.log())
        total_loss = total_loss + loss_i
    avg_loss = total_loss * 0.25
    opt.zero_grad()
    avg_loss.backward()
    opt.step()
    if epoch in (1, 30, 60, 120):
        print(f"Epoch {epoch:3d} | XOR CE Loss = {avg_loss.data:.5f}")
```

跑完上面这段纯 Python 代码，你会看到 `Epoch 1` 的 `0.7+` 一路顺滑降到 `Epoch 120` 的 `0.01` 以下！你刚刚在零外部依赖下亲手复现了整个深度学习时代的发动机心脏。

#### Lv1｜零基础最小版

做什么：用有限差分校验一个手写自动微分节点的梯度，亲眼确认链式法则和数值近似一致。

最低版本：Python 3.11+。建文件：`python -c "from pathlib import Path; Path('grad_check.py').write_text('', encoding='utf-8')"`。

```python
import math

class Value:
    def __init__(self, data: float, grad: float = 0.0):
        self.data = data
        self.grad = grad
        self._parents = ()
        self._backward = lambda: None

    def __mul__(self, other):
        out = Value(self.data * other.data)
        out._parents = ((self, other.data), (other, self.data))
        def backward():
            # 乘法局部偏导分别是另一个输入，按链式法则累加到上游
            for parent, local_grad in out._parents:
                parent.grad += local_grad * out.grad
        out._backward = backward
        return out

def square(x: float) -> float:
    value = Value(x)
    z = value * value
    z.grad = 1.0
    z._backward()
    return value.grad

def numeric(x: float, eps: float = 1e-6) -> float:
    # 中心差分对称抵消一阶误差，只用于校验而不替代反向传播
    return ((x + eps) ** 2 - (x - eps) ** 2) / (2 * eps)

analytic, approx = square(3.5), numeric(3.5)
assert math.isclose(analytic, approx, rel_tol=1e-5), (analytic, approx)
print({"analytic": analytic, "numeric": approx, "delta": abs(analytic - approx)})
```

运行：`python grad_check.py`。预期输出：`{'analytic': 7.0, 'numeric': 7.000000000978446, 'delta': 9.784457688510884e-10}`。

真实报错：把 `z._backward()` 移到累加 `z.grad` 之前会得到 `analytic=0.0`；原因：上游梯度尚未注入。修法：先设输出梯度为 1，再反向传播并检查每步链式关系。

#### Lv2｜进阶升级（正规大厂分层）

```text
micrograd-lab/
├── autograd/{value,ops,graph}/
├── nn/{layers,losses,init}/
├── optim/{sgd,adamw,scheduler}/
├── data/{xor,mini_batches}/
├── evals/{finite_diff,grad_clip}/
├── experiments/{configs,seeds}/
└── reports/{loss_curve,param_norms}/
```

增量 AdamW 同时更新一阶动量、二阶矩并施加解耦权重衰减；状态字典按键保存，便于断点续训。

```python
def adamw_step(param: dict, grad: float, lr: float = 0.01,
               beta1: float = 0.9, beta2: float = 0.999,
               eps: float = 1e-8, weight_decay: float = 0.01,
               step: int = 1) -> None:
    # 一阶矩追踪方向，二阶矩给不同参数自适应步长
    param["m"] = beta1 * param["m"] + (1 - beta1) * grad
    param["v"] = beta2 * param["v"] + (1 - beta2) * grad * grad
    # 偏差修正让第一步不会因初始化为零而步长过小
    m_hat = param["m"] / (1 - beta1 ** step)
    v_hat = param["v"] / (1 - beta2 ** step)
    # 解耦权重衰减直接作用于参数，不混入 Adam 动量项
    param["w"] -= lr * (m_hat / (v_hat ** 0.5 + eps) + weight_decay * param["w"])

param = {"w": 2.0, "m": 0.0, "v": 0.0}
for step in range(1, 4):
    adamw_step(param, grad=0.5, step=step)
print({"w": round(param["w"], 5), "m": round(param["m"], 5), "v": round(param["v"], 5)})
```

#### Lv3｜准上线加固清单

- 配置隔离：训练随机种子、数据路径、学习率和实验名写配置；数据集哈希与代码版本固定，敏感样本不进入公共实验目录。
- 可观测：记录每步 loss、梯度范数、参数范数、显存、吞吐与 NaN 数；日志附带 run ID，超阈值立即停机。
- 稳定性：梯度裁剪、学习率预热/衰减、检查点原子写入与断点恢复；数据加载失败重试有限，不吞掉异常继续训练。
- 安全：不从不可信来源反序列化模型或 pickle；依赖与权重校验哈希；训练数据去标识化并遵守许可证。
- 可复现门禁：至少跑有限差分梯度校验、固定种子小样例回归、单位/积分测试；结果偏差超过阈值阻断实验晋级。
- 回滚：模型检查点、优化器状态、配置和指标快照绑定保存；线上只加载评测通过的版本，异常切回上一检查点。

验收：① 解析梯度与数值梯度误差在阈值内；② 固定输入重复运行，loss 与参数更新一致且无 NaN。  
简历示例：实现零依赖自动微分与 AdamW 实验框架，覆盖 18 个梯度校验，训练回归可复现率达到 100%。

---
### 第 32 课 `【求职考证】` 算法工程师数学与优化高频面试 10 题（附逐题参考答案）

下面精选 10 道大厂大模型/算法工程师面试中最常追问的「底层数学 + 优化工程」连环题。先自己口述答案，再点开折叠栏逐条核对得分要点：

#### 1. 为什么 AdamW 普遍比「Adam + L2 正则」泛化更好？

<details>
<summary>点击展开参考答案</summary>

- 在 SGD 中，损失加 L2 正则 `0.5λ‖θ‖²` 等价于权重衰减 `θ ← (1 - ηλ)θ - ηg`。 但在 Adam 中，L2 项 `λθ` 会混入梯度 `g` 一起进入一阶矩 `mₜ` 和二阶矩 `√vₜ` 分母中。 梯度历史幅值大的参数，其 `√vₜ` 也大，导致施加的 L2 惩罚反而被严重缩小，且权重衰减系数与学习率强耦合。

AdamW 将权重衰减解耦，直接乘在参数本体上 `θ ← (1 - ηλ)θ - η m̂ₜ/(√v̂ₜ + ε)`，使各维参数承受统一尺度的收缩正则，显著提升泛化性与超参可迁移性。

</details>

#### 2. 为什么交叉熵损失等价于最小化 KL 散度？前向 KL 和反向 KL 有什么本质区别？

<details>
<summary>点击展开参考答案</summary>

- 由恒等式 `H(P, Q) = H(P) + KL(P ‖ Q)`，真实数据分布 `P` 与模型参数无关，`H(P)` 是常数，故最小化交叉熵 `H(P, Q)` 与最小化前向 KL `KL(P ‖ Q)` 的梯度完全等价。
- 区别在于不对称性：前向 KL `𝔼_P[ln(P/Q)]` 在 `P>0, Q→0` 时惩罚无穷大，迫使 `Q` **覆盖所有峰（Mean-Seeking）**，适合监督学习与蒸馏；反向 KL `𝔼_Q[ln(Q/P)]` 在 `P→0, Q>0` 时惩罚无穷大，迫使 `Q` **锁定最高峰避免低概率区域（Mode-Seeking）**，常见于变分推断与策略对齐。

</details>

#### 3. 推导 Softmax + Cross-Entropy 对 logits `z` 的梯度，并解释为什么数值实现要先减最大值？

<details>
<summary>点击展开参考答案</summary>

- 单样本下 `L = -∑ₖ yₖ ln pₖ`，利用链式法则求导并化简 Softmax 雅可比 `∂pₖ/∂zᵢ = pₖ(δᵢₖ - pᵢ)` 后，所有交叉项抵消，结果为极简的 `∂L/∂z = p - y`（batch 平均再除以 `B`）。
- 因为 `Softmax(z) = Softmax(z - c)` 对任意常数 `c` 具有平移不变性，工程上令 `c = max(z)`，使所有指数输入 `≤ 0`、`exp(zᵢ - c) ∈ (0, 1]`，彻底杜绝 `exp(100)` 在 FP16/FP32 中溢出成 `Inf` 再变 `NaN`。

</details>

#### 4. 为什么现代 LLM（Llama / Qwen）普遍用 RMSNorm + Pre-LN 取代 BatchNorm / Post-LN？

<details>
<summary>点击展开参考答案</summary>

- ① 不用 BatchNorm：变长序列与多卡/小 micro-batch 场景下，BN 依赖跨样本批统计量，`train()` 与 `eval()` 的 `running_mean/var` 极易失配且与梯度累积不等价。
- ② 用 Pre-LN 取代 Post-LN：Pre-LN 把归一化放在残差分支内 `x + F(Norm(x))`，保留了无阻碍的恒等梯度高速通道，深层网络无需极端苛刻的 Warmup 即可稳定收敛。

③ 用 RMSNorm 取代 LayerNorm：实验表明均值平移贡献微弱，真正核心是范数重缩放，砍掉减均值归约既保持精度又节省显存带宽与计算延迟。

</details>

#### 5. Kaiming 初始化和 Xavier 初始化的公式差异与推导依据是什么？

<details>
<summary>点击展开参考答案</summary>

- 线性层 `y = Wx` 在零均值独立假设下有 `Var(y) = n_in Var(W) Var(x)`。 Xavier 同时照顾前向和反向方差守恒，取 `Var(W) = 2 / (n_in + n_out)`，适用于 Sigmoid/Tanh 等原点近似线性的激活函数。
- Kaiming 针对 ReLU：由于 ReLU 将负半轴置 0，激活二阶矩恰好减半，因此必须将方差补偿翻倍为 `Var(W) = 2 / n_in`（fan_in 模式），才能保证 50~100 层后激活与梯度方差仍稳定在 `O(1)`。

</details>

#### 6. 混合精度训练中 FP16 与 BF16 分别有哪些局限？为什么都要保留 FP32 Master Weights？

<details>
<summary>点击展开参考答案</summary>

- FP16 只有 5 位指数，最大值仅 65504、最小正规正数约 `6.1e-5`，极易上溢成 `Inf/NaN` 或梯度下溢归 0，因此必须搭配 Dynamic Loss Scaling（GradScaler）。
- BF16 有 8 位指数，动态范围与 FP32 完全一致，几乎不会溢出，无需 GradScaler；但 BF16 只有 7 位尾数（精度约 `0.78%`），如果直接用 BF16 存储和更新权重，小学习率下的微小更新量会被「大数吃小数」直接四舍五入吞没，因此两者都必须维护 FP32 主权重（Master Weights）做精确累加更新。

</details>

#### 7. Transformer 为什么要在注意力点积后除以 `√d_k`？

<details>
<summary>点击展开参考答案</summary>

- 若 `q` 和 `k` 的每个维度均独立且服从零均值单位方差分布，则点积 `q · k` 的方差会线性放大到 `d_k`（标准差 `√d_k`）。
- 维度较高时（如 `d_k = 128`），点积出现大量绝对值极大的数值，将 Softmax 推入极端饱和区（分布接近 One-Hot），而饱和区 Softmax 的导数 `pᵢ(1 - pᵢ)` 接近于 0，引发梯度消失与注意力熵坍缩。 除以 `√d_k` 可将点积方差严格拉回 1，维持健康的梯度流动性。

</details>

#### 8. 解释 AdamW 训练初期为什么必须做 Linear Warmup？为什么 LLM 常用 `β₂ = 0.95` 而非 `0.999`？

<details>
<summary>点击展开参考答案</summary>

- 训练初期权重处于随机悬崖区域，梯度波动剧烈，且二阶矩 `vₜ` 只累积了极少数样本，方差估计极不稳定，小梯度会使 `1/√v̂ₜ` 放大导致有效步长瞬间失控。 Linear Warmup 让学习率从 0 线性爬升，待 `mₜ, vₜ` 统计稳健后再达到峰值。
- 而 LLM 预训练中 `β₂ = 0.999` 记忆窗口长达约 1000 步，面对突发曲率突变或脏批次冲击时响应过慢；改用 `β₂ = 0.95`（窗口约 20 步）能更快适应局部梯度尺度变化，显著降低 Loss Spike 频率。

</details>

#### 9. 反向模式自动微分（Backprop）为什么比有限差分和前向模式 AD 更适合训练神经网络？

<details>
<summary>点击展开参考答案</summary>

- 神经网络的优化目标是「多输入（`N = 10⁸~10¹¹` 个参数）→ 单标量输出（Loss）」。 有限差分需要扰动每个参数跑 `O(N)` 次前向，且有舍入误差；前向模式 AD 每次只能得到标量对某一个输入方向（或单个参数）的导数，同样需 `O(N)` 遍。
- 反向模式 AD 从标量 Loss 出发沿计算图倒推链式法则，只需 1 次前向 + 1 次反向（约 3 倍前向算力）即可同时算出全部 `N` 个参数的精确梯度，代价与参数量 `N` 解耦，代价仅是前向阶段需缓存中间激活值。

</details>

#### 10. 结合 Chinchilla Scaling Law 与推理经济学，解释为什么 Llama-3 8B 要用 15T Tokens「超训」？

<details>
<summary>点击展开参考答案</summary>

- Chinchilla 给出的是「固定训练算力 `C ≈ 6ND` 下 Loss 最低」的算力最优配比，大约 `D ≈ 20N`（如 8B 配 160B tokens）。 但它忽略了部署后的**总推理成本**：线上推理显存与单 token 延迟主要由参数量 `N` 决定。
- 如果一个开源小模型会被全球调用数万亿次，多花一次性训练算力把 8B 模型超训到 15T tokens（`≈ 1875N`），依然能让 Loss 持续逼近不可约熵下界，换来远超同体积基线的性能与极低的长期推理成本。

</details>

---
## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A 核心数学公式速查表（Unicode 便携版）

| 类别 | 名称 | 核心公式 |
| :--- | :--- | :--- |
| 线性代数 | 余弦相似度 | `cos(a, b) = (a · b) ÷ (‖a‖₂ × ‖b‖₂ + ε)` |
| 线性代数 | SVD 低秩分解 | `W = U Σ Vᵀ ≈ U_r Σ_r V_rᵀ`，LoRA: `W₀ + (α/r) B A` |
| 线性代数 | 条件数 | `κ = λ_max ÷ λ_min`（SGD 稳定上界 `η < 2 ÷ λ_max`） |
| 概率信息 | Softmax (稳定版) | `pᵢ = exp((zᵢ - max z) ÷ T) ÷ ∑ⱼ exp((zⱼ - max z) ÷ T)` |
| 概率信息 | 信息论恒等式 | `H(P, Q) = H(P) + KL(P ‖ Q)`，`PPL = exp(H(P, Q))` |
| 反向传播 | Softmax + CE 梯度 | `∂L / ∂z = (p - y) ÷ B` |
| 反向传播 | 线性层梯度 | `dW = Xᵀ dY`，`dX = dY Wᵀ`，`db = ∑_batch dY` |
| 数值稳定 | Xavier / Kaiming | Xavier: `2/(n_in+n_out)`；Kaiming(ReLU): `2/n_in` |
| 归一化 | RMSNorm | `γ × x ÷ √(mean(x²) + ε)` |
| 优化器 | AdamW 更新 | `θₜ₊₁ = (1 - ηλ)θₜ - η × m̂ₜ ÷ (√v̂ₜ + ε)` |
| 缩放律 | Dense 训练算力 | `C ≈ 6 × N × D`；Chinchilla 最优约 `D ≈ 20N` |

#### 附录 B 常见 PyTorch API 与数学概念对照表

| 数学概念 | PyTorch 推荐 API | 注意事项 |
| :--- | :--- | :--- |
| 数值稳定交叉熵 | `F.cross_entropy(logits, y)` | 传 raw logits，**不要**提前套 `softmax` |
| 数值稳定二分类 | `F.binary_cross_entropy_with_logits` | 比 `BCELoss(sigmoid(x))` 稳定得多 |
| 按范数梯度裁剪 | `nn.utils.clip_grad_norm_(params, 1.0)` | AMP FP16 下必须在 `unscale_` 之后调用 |
| 解耦权重衰减优化器 | `torch.optim.AdamW` | `bias`/`norm` 设为 `weight_decay=0.0` |
| 梯度自动验证 | `torch.autograd.gradcheck` | 必须传 `torch.float64` 张量 |
| 推理禁图省显存 | `with torch.inference_mode():` | 比 `torch.no_grad()` 开销更低 |
| 混合精度上下文 | `torch.amp.autocast('cuda', dtype=torch.bfloat16)` | BF16 无需 `GradScaler`；FP16 必配 |
| NaN/Inf 定位调试 | `torch.autograd.set_detect_anomaly(True)` | 仅本地复现开启，严禁长期开生产 |

#### 附录 C 推荐经典论文与进阶阅读路线

1. **反向传播与优化奠基**：Rumelhart et al. (1986) *Learning representations by back-propagating errors*；Kingma & Ba (2015) *Adam*；Loshchilov & Hutter (2019) *Decoupled Weight Decay Regularization (AdamW)*。
2. **初始化与归一化**：Glorot & Bengio (2010) *Xavier*；He et al. (2015) *Kaiming*；Zhang & Sennrich (2019) *RMSNorm*；Xiong et al. (2020) *On Layer Normalization in the Transformer Architecture (Pre-LN vs Post-LN)*。
3. **现代大模型优化与缩放**：Hoffmann et al. (2022) *Chinchilla Scaling Laws*；Yang et al. (2022) *Tensor Programs V (μP)*；Dao et al. (2022) *FlashAttention*；Hu et al. (2021) *LoRA*；Jordan et al. (2024) *Muon*。

---

#### R3 定向补强 · ml-math-optimization-deep-learning-course

##### 反适用边界：什么时候不要用
- loss 下降不代表验证更准，训练准确率高也不代表泛化；学习率大、批次/尺度变化会使梯度看似发散，不能只换优化器。 矩阵求导维度错误常被广播掩盖，改用最小张量形状核对；交叉熵的 logits 已含 softmax，不要重复 softmax。
- batch norm 在小 batch 或测试统计不稳时要重新选择归一化；ReLU 神经元全零可能影响学习。 简单线性可解任务改用解析/线性基线，不必上深层网络；梯度裁剪不会修复标签错误，调参记录也不能替代数据质量。

##### 结构图解：一次训练闭环
```text
┌────────────────────────┐
│ 数据批次 → 前向 logits │
│          │             │
│          ▼             │
│ 损失/正则 → 反向梯度   │
│          │             │
│          ▼             │
│ 裁剪/优化器 → 更新     │
│          │             │
│          ▼             │
│ 验证/校准→早停与回滚   │
└────────────────────────┘
```

##### 最小实践闭环：在合成二维数据上诊断
- 生成两个非线性类别，先手算或线性基线，再训练两层小网络。 记录每个张量形状、损失、学习率、权重范数、训练与验证曲线；故意放大学习率、错标一成训练样本或测试时忘记 `eval`，观察 loss 与指标差异。
- 完成证据包括数据可视化、参数/梯度、种子与硬件、实验表、失败曲线、归一化/验证集/早停修正与最终阈值；只有能解释曲线来自哪里，才把调参当学习，而非抽卡。

## 实战要点与随身工具箱

### 绝招 1：新模型上线前的「4 步冒烟检查清单」

1. **第 0 步初始 Loss 校验**：`C` 分类任务开训第 0 步 Loss 必须严丝合缝贴近 `-ln(1/C) = ln(C)`（如 10 分类 ≈ `2.3026`，32000 词表 LLM ≈ `10.3735`）。若偏离超过 20%，立刻查初始化方差与输出头。
2. **1-Batch 过拟合校验**：固定 1 个 8 样本批跑 100 步，必须把 Loss 压到 `< 0.01`。压不下去 100% 是代码/梯度断流 Bug。
3. **梯度与参数范数比率监控**：健康的 AdamW 训练中，每层 `‖ΔW‖ ÷ ‖W‖`（单步相对更新率）通常落在 `1e-4 ~ 1e-2` 之间。
4. **BF16 优先策略**：在 Ampere（A100/3090/4090）及以上显卡上，优先使用 `bfloat16`，避免 FP16 的 `GradScaler` 复杂度；但损失函数和归一化内部强制转 `.float()`。

### 绝招 2：参数组与学习率一键体检脚本

```python
def audit_optimizer_setup(model, optimizer):
    """开训前 1 秒体检：防漏参数、防 Norm/Bias 被误权重衰减"""
    opt_params = {p for g in optimizer.param_groups for p in g["params"]}
    missing = [n for n, p in model.named_parameters() if p.requires_grad and p not in opt_params]
    bad_wd = []
    for g in optimizer.param_groups:
        if g.get("weight_decay", 0.0) > 0:
            for p in g["params"]:
                if p.ndim < 2:
                    bad_wd.append(tuple(p.shape))
    print(f"漏传优化器参数数: {len(missing)} | 被误加 WD 的 1D 参数数: {len(bad_wd)}")
    if missing:
        print("缺失示例:", missing[:5])
```


### 典型事故复盘

<details>
<summary>案例 1：分类准确率死卡 10%——在 nn.CrossEntropyLoss 前多套了一层 Softmax</summary>

- **现象**：10 分类 ResNet 训练 30 个 Epoch，Loss 卡在 `2.18` 纹丝不动，验证准确率永远停在 `10%` 随机水平。 **根因**：模型 `forward()` 结尾写了 `return torch.softmax(x, dim=-1)`，而训练循环又调用 `nn.CrossEntropyLoss()`。
- 输入被双重指数压缩到 `[0, 1]` 区间，有效 logits 差值被抹平，梯度直接衰减至正常值的 1/10 以下，且永远无法把正确类概率推到 1。 **修复**：删掉 `forward()` 中的 `softmax`，直接返回 raw logits 给 `F.cross_entropy`。 修正后 2 个 Epoch 内准确率冲上 `86%`。

</details>

<details>
<summary>案例 2：梯度累积开启后训练曲线彻底爆炸——既没除 accum_steps 又混用了小 BatchNorm</summary>

- **现象**：把单卡 `batch_size=64` 改成 `micro_batch=8, accum_steps=8` 省显存，结果前 10 步 Loss 剧烈震荡发散，且 `eval()` 验证掉点 14%。
- **根因**：双重数学事故叠加：① `loss.backward()` 前忘记除以 `8`，导致有效梯度被放大 8 倍（学习率等价暴涨 8 倍）；② 模型含大量 `BatchNorm2d`，梯度累积并不能放大 BN 的前向统计窗口，8 样本的批均值方差噪声极高，彻底污染了 `running_mean/var`。
- **修复**：严格写 `loss = criterion(out, y) / accum_steps`；同时将小 micro-batch 下的 BN 替换为 `GroupNorm(32, C)`，收敛曲线瞬间与大 batch 基线严丝合缝重合。

</details>

<details>
<summary>案例 3：断点续训后第 1 步瞬间飙出巨大 Loss Spike——漏存 Scheduler 与 GradScaler 状态</summary>

- **现象**：大模型预训练到第 20,000 步因集群抢占中断，从 Checkpoint 恢复后 Loss 从 `2.35` 一秒炸回 `5.80`，且后续无法完全恢复。
- **根因**：恢复脚本只加载了 `model.state_dict()` 和 `optimizer.state_dict()`，漏掉了 `scheduler.state_dict()` 和随机数种子（以及 DataLoader 的采样进度）。 重启时学习率直接退回初始设置，或再次撞上刚才已经看过的坏批次。
- **修复**：Checkpoint 必须原子化保存 `{model, optimizer, scheduler, scaler, step, rng_state}` 六件套，恢复时严格核对打印的 `current_lr` 与中断前一致。

</details>


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`LLM`** | Large Language Model | 大语言模型，擅长理解和生成文字与代码 |
| **`LoRA`** | Low-Rank Adaptation | 低秩微调：只改一小部分外挂参数，大幅省显存 |
| **`MAE`** | Mean Absolute Error | 平均绝对误差，预测值和真实值平均差多少 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`SOP`** | Standard Operating Procedure | 标准作业程序：照着做不出错的书面操作清单 |
| **`RLHF`** | RL from Human Feedback | 用人类偏好打分微调大模型，让回答更安全贴合需求 |
| **`RAG`** | Retrieval-Augmented Generation | 检索增强生成：先搜私域资料再让 AI 照着答，少瞎编 |
| **`OOM`** | Out Of Memory | 内存溢出：程序吃光内存被系统强杀 |
| **`NLP`** | Natural Language Processing | 自然语言处理：让电脑理解、翻译和生成人类语言 |
| **`HBM`** | High Bandwidth Memory | 堆叠在 AI 芯片旁的超高带宽显存 |
| **`DAG`** | Directed Acyclic Graph | 有向无环图：任务按依赖排开且不能形成死循环 |
| **`GPU`** | Graphics Processing Unit | 图形处理器（显卡），专管画面渲染、视频编解码和 AI 并行计算 |
| **`CPU`** | Central Processing Unit | 中央处理器（电脑大脑），负责跑程序、做计算和调度任务 |
