# 扩散模型与 AI 图像生成工程：Diffusion / Flux / ControlNet（20 课 + 2 附录）


> **官方开源与文档直链**：[Hugging Face Diffusers](https://huggingface.co/docs/diffusers/index) · [ComfyUI 官方文档](https://docs.comfy.org/) · [Blender 配合 3D 控图](https://www.blender.org/)
> **合规与伦理红线**：未经本人书面授权严禁生成或篡改真实人物肖像、严禁换脸/仿声/商业带货、严禁伪造证件与侵权低俗内容；公开发布逼真 AI 合成图像须按平台及法规要求标注“AI 生成”标识；商业用途须逐条核对底层模型权重许可证（部分非商用协议禁止用于收费商业广告，以官方最新条款为准）。

> **前置知识与本课定位**：使用可视化工作流可零基础上手；涉及原理部分建议搭配 [《数理逻辑桥接课》](../cs-math-logic-foundation/程序员与AI零基础数理逻辑桥接课.html) 与 [《摄影曝光调色》](../photo-video-editing-course/摄影拍照_手动调参与视频剪辑教程.html)。本课所有参数范围、节点名与依赖版本会随生态迭代变化，实操时以官方最新文档为准。

### 零基础环境与术语准备（开课前速览）

- **主流开发工具与 IDE**：编写 Python 推理脚本、YAML 训练配置与工作流 JSON 时，使用 **VS Code / Cursor / PyCharm**，勿用系统记事本修改配置（易混入中文引号或 BOM 编码导致解析失败）。
- **最小本地环境检查**：

```bash
# 1) 查看 NVIDIA 显卡型号、显存容量与 CUDA 驱动版本
nvidia-smi

# 2) 创建隔离虚拟环境（推荐使用 uv 或 python -m venv）
python -m venv .venv
# Windows PowerShell 激活
.venv\Scripts\Activate.ps1
# Linux / macOS 激活
source .venv/bin/activate

# 3) 查看已安装的 PyTorch 与 CUDA 可用状态
python -c "import torch; print('torch:', torch.__version__, 'cuda:', torch.cuda.is_available())"
```

- **高频基础术语表（大白话速查）**：

| 术语 | 大白话含义 | 工程中的作用 |
| :--- | :--- | :--- |
| **Token（词元）** | 文本编码器切分后的最小词块 | 决定提示词理解上限（如早期 CLIP 仅支持 77 个 Token） |
| **Latent（潜变量）** | 经 VAE 压缩后的低维特征张量 | 推理去噪的主战场，大幅降低显存与算力开销 |
| **VRAM（显存）** | 显卡自带高速内存 | 存放模型权重、文本编码器、中间激活值与 Batch |
| **FP16 / BF16 / FP8** | 不同位宽的浮点数精度 | 精度越低占用显存越小（FP8 权重约为 FP16 的一半） |
| **OOM（Out of Memory）** | 显存或内存耗尽报错 | 常见于分辨率过高、Batch 过大或未开启分块解码 |
| **Distilled（蒸馏模型）** | 压缩步数后的学生模型 | 仅需 4–8 步即可成图（如 Schnell / Turbo / Lightning） |
| **Checkpoint（检查点）** | 保存完整模型权重的文件 | 优先选 `.safetensors`，拒来历不明 `.ckpt/.pkl` |

- **Latent Diffusion 端到端数据流全景**：

```text
正面/负面提示词 (Prompt)
        │
        ▼
  [文本编码器 CLIP / T5] ──► 语义条件向量 (Conditioning)
                                       │
随机高斯噪声 (Latent z_T)               ▼ (Cross-Attention 注入)
        └──────────────► [去噪骨干 U-Net / DiT] ◄── 空间约束 (ControlNet: Canny/Depth/Pose)
                                  ▲ │                  参考特征 (IP-Adapter / Redux)
                                  │ ▼ (循环 N 步 Sampler/Scheduler)
                          干净潜变量 (Latent z_0)
                                    │
                                    ▼
                              [VAE 解码器]
                                    │
                                    ▼
                         高清 RGB 像素图 (PNG)
                  (含元数据/工作流 JSON + 合规水印标识)
```

---

## 阶段一：扩散模型原理直觉（第 1–6 课）

### 第 1 课 `【核心必学】` 前向加噪 vs 反向去噪（白话版）

**大白话类比**：把一张高清猫咪照片装进玻璃瓶，分 1000 步慢慢往里撒随机彩沙，最后变成纯电视雪花屏（**前向加噪过程**）。训练扩散模型，就是训练神经网络做一道单一而精确的题：给出任意时刻 `t` 的带噪图像 `x_t` 和文字条件，预测刚才混入的那层噪声 `ε`。推理生成时，系统直接注入一屏纯随机高斯噪声，反复预测并扣除噪声 20–30 步，画面就从噪点中浮现。

**两个关键工程推论**：
1. **为什么模型能“无中生有”**：训练阶段它见过数亿张“清晰图 → 半糊图 → 纯噪图”的逆向映射，学到的是自然图像的概率分布梯度（Score）。推理不是检索旧图拼贴，而是沿着分布梯度从随机起点走向“最符合文字描述的合理图像”。
2. **为什么早期步决定构图、后期步决定纹理**：高噪声阶段（`t` 较大）画面只有模糊色块，模型决定主体位置、轮廓与镜头角度；低噪声阶段（`t` 较小）大框架已锁定，模型专修皮肤毛孔、织物纹理与反光高光。

**前向加噪闭式表达与工程直觉**：
- `x_t = sqrt(ᾱ_t) · x_0 + sqrt(1 - ᾱ_t) · ε`，其中 `ε ~ N(0, I)` 为标准高斯噪声，`ᾱ_t = Π(1 - β_i)`。
- 训练时**不必真的循环加噪 500 步**，通过上述闭式公式可一步跳到任意时间步 `t`，直接计算预测噪声 `ε_θ(x_t, t, c)` 与真实 `ε` 之间的均方误差（MSE Loss）。

**错误做法 vs 正确做法**：

| 维度 | 错误做法 | 正确做法 |
| :--- | :--- | :--- |
| 理解去噪步数 | 以为步数越大画质越好，直接拉到 100 步 | 按采样器特性设在 20–30 步（蒸馏版 4–8 步），先锁 Seed 对比边际收益 |
| 排查构图崩坏 | 构图不对时反复微调后期细节词（如“8k、精致皮肤”） | 早期高噪声步决定构图，应调整画幅比例、主体构图词或接入 ControlNet |

### 第 2 课 `【核心必学】` 为什么需要 `Latent Diffusion`（潜在空间）？

**像素空间硬算的算力灾难**：一张 `1024×1024×3` 彩图包含 `3,145,728` 个数值。如果去噪网络在原像素维度上跑 30 步自注意力，显存与计算量会随像素面积二次方暴涨，消费级显卡直接 OOM。

**`VAE`（变分自编码器）的压缩分工**：
- **VAE Encoder**：把 `H × W × 3` 的像素图压缩到空间尺寸缩小 8 倍（面积缩小 **64 倍**）的 Latent 张量（SD1.5/SDXL 为 4 通道，Flux 为 16 通道），丢弃人眼难以察觉的高频冗余，保留语义结构与色调。
- **去噪主干**：只在微小潜空间里执行 25 步迭代。
- **VAE Decoder**：生成完成后一次性把 `z_0` 还原为可见 RGB 图。

**不同基座的 Latent 维度对比（以常用原生尺寸为例）**：

| 模型家族 | 原生分辨率 | 下采样倍数 | Latent 通道数 | Latent 张量形状 | 相对像素元素压缩比 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **SD 1.5** | `512×512` | `8×` | `4` | `64×64×4` | `48×` |
| **SDXL** | `1024×1024` | `8×` | `4` | `128×128×4` | `48×` |
| **Flux.1** | `1024×1024` | `8×` | `16` | `128×128×16` | `12×`（保留更细腻高频与文字特征） |

**常见报错与排查**：出图画面发灰、色偏严重或出现规则棋盘网格，常见原因是**混用了不配套的 VAE**（如给 SDXL 加载了 SD1.5 的 VAE），或 FP16 数值溢出导致 VAE 解码全黑（`NaN`），可切用 `BF16`、官方修复版 `sdxl-vae-fp16-fix` 或开启 `upcast_vae`。

**错误做法 vs 正确做法**：

| 维度 | 错误做法 | 正确做法 |
| :--- | :--- | :--- |
| 分辨率设置 | 随意输入 `1000×1000`、`750×1334` 等奇数尺寸 | 保持宽高为 `8`（建议 `64`）的整数倍，如 `1024×1024`、`832×1216` |
| 显存吃紧时解码 | 继续用默认全图 VAE Decode，最后 99% 处爆显存 | 切换 `enable_vae_tiling()` / `VAE Decode (Tiled)` 分块解码 |

### 第 3 课 `【核心必学】` 文本是怎么指挥画面的？（CLIP / T5 交叉注意力）

神经网络不认识汉字或英文句子。提示词需先经过 **文本编码器（Text Encoder）** 切分成 Token 并编码为向量序列，再在去噪网络每一层通过 **交叉注意力（Cross-Attention）** 把“文字语义（Key / Value）”对齐到“图像空间区域（Query）”。

**主流文本编码器演进与差异**：

| 模型代际 | 文本编码器组合 | 有效上下文长度 | 中文/复杂关系理解 |
| :--- | :--- | :--- | :--- |
| **SD 1.5** | 单 `CLIP ViT-L/14` | 77 Tokens（超出截断或需分块） | 仅偏英文短语标签，空间方位容易串位 |
| **SDXL** | 双编码器 `CLIP-L + OpenCLIP-G` | 77 Tokens（支持两路拼接） | 构图与质感提升明显，长句逻辑仍有限 |
| **Flux.1 / SD3** | `CLIP-L + T5-XXL`（部分支持 4096 维度） | 256–512 Tokens | 自然语言长句、多主体方位与英文文字大幅跃升 |
| **国产/多模态 DiT（如 Kolors / Qwen-Image 等）** | 通用 LLM / 多模态编码器 | 更长自然语言 | 原生中文语义与中文字形对齐更友好（以各模型卡为准） |

**为什么“否定词”经常失效（如“不要出现猫”）**：
- CLIP 编码器对逻辑否定词 `no / without / don't` 很不敏感。把“不要猫”放进正面提示词，模型注意力层反而高亮了“猫”这个 Token。
- **正确写法**：SD1.5/SDXL 中把要排除的元素放进 **Negative Prompt（负面提示词）**；而 Flux 等无 CFG 强引导模型对负面提示词不敏感，应直接**正面描写目标空旷场景**（例如写“干净空荡的橡木桌面”而非“桌上不要有杯子”）。

**提示词 Token 截断排查示例（Python）**：

```python
# 检查提示词是否超过 CLIP 77-Token 上限（需安装 transformers）
from transformers import CLIPTokenizer

tok = CLIPTokenizer.from_pretrained("openai/clip-vit-large-patch14")
prompt = "editorial product photography of a matte ceramic mug on oak table, window light, 85mm"
ids = tok(prompt, truncation=False)["input_ids"]
print(f"Token 数（含起止符）: {len(ids)} / 77")
if len(ids) > 77:
    print("警告：后半段描述可能被截断或衰减，建议精简形容词或改用支持 T5 的模型")
```

### 第 4 课 `【核心必学】` 核心参数：`Steps`、`CFG Scale`、`Sampler`、`Seed`

调图前先掌握这 4 个高频旋钮，用单变量对照法替换盲目试错：

| 参数 | 含义 | 参考区间（按模型族核验） | 失调典型症状 |
| :--- | :--- | :--- | :--- |
| **`Seed`（种子）** | 初始化高斯噪声矩阵的伪随机整数 | 任意固定整数（如 `42`、`20261201`） | 不锁 Seed 对比提示词，无法判断改动究竟有效还是运气 |
| **`CFG Scale`** | 无条件与有条件预测的差值放大倍数 | SD1.5/SDXL：`5.0–8.0`；Flux 蒸馏版：`CFG=1.0` 配 `Guidance=3.5` | 过高（`>12`）色块效果显著、轮廓焦糊；过低（`<2`）画面发灰跑题 |
| **`Steps`（步数）** | 迭代去噪轮次 | 常规：`20–30`；Turbo/Schnell/Lightning：`4–8` | 常规模型 `<10` 步未收敛模糊；蒸馏模型强开 30 步反而过锐畸变 |
| **`Sampler / Scheduler`** | 求解常微分/随机微分方程（ODE/SDE）的数值方法 | SDXL：`dpmpp_2m` + `karras`；Flux：`euler` + `simple` | 采样器与调度器不匹配模型训练配方时出现条纹、颗粒噪点 |

**单变量实验记录表模板（团队复用）**：

| 实验编号 | Seed | Steps | CFG / Guidance | Sampler + Scheduler | 唯一改动项 | 结论 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `EXP-01` | `202601` | `24` | `CFG 6.0` | `dpmpp_2m / karras` | 基线 | 构图自然，光影略平 |
| `EXP-02` | `202601` | `24` | `CFG 9.0` | `dpmpp_2m / karras` | 仅调 CFG | 饱和度过高，边缘生硬 |
| `EXP-03` | `202601` | `24` | `CFG 4.5` | `dpmpp_2m / karras` | 仅调 CFG | 肤色柔顺，略弱于主体强调 |

**错误做法 vs 正确做法**：
- 错误做法：一次同时改提示词、换模型、拉高 CFG、换采样器，出好图后说不清起作用的是哪一项。
- 正确做法：锁死 `Seed + 分辨率 + 模型`，每轮仅改 1 个旋钮或 1 组词，并把成图与 JSON 元数据一并归档。

### 第 5 课 `【核心必学】` 架构演进：U-Net → `DiT`（Diffusion Transformer）与 Flow Matching

| 对比维度 | 卷积 U-Net 时代（SD 1.5 / SDXL） | DiT + Flow Matching 时代（Flux / SD3 / 新一代视频基座） |
| :--- | :--- | :--- |
| **骨干网络** | 下采样/上采样卷积 + 跳跃连接 + 局部交叉注意力 | 将 Latent 切分为 Patch，全链路使用 Transformer 自注意力 |
| **全局空间一致性** | 长距离依赖弱，宽屏易出现双头、左右物体粘连 | 全局注意力打通全图，精确控制“左红右蓝、前实后虚” |
| **噪声轨迹** | 曲线 DDPM/DDIM 扩散路径 | Flow Matching 倾向直线速度场（Rectified Flow），少步更稳定 |
| **文字渲染** | 几乎不可用，字母乱拼 | 短英文标语清晰度显著提高，支持基础海报排版 |
| **算力与生态** | 参数小（0.9B–3.5B），LoRA/ControlNet 插件极丰富 | 参数大（8B–12B+），对显存/FP8 量化要求更高 |

**工程选型策略**：
- 6–8GB 显存老设备、强依赖成熟旧版姿态/深度插件、低成本大批量抽卡：SDXL（或其 Turbo/Lightning 蒸馏版）仍具高性价比。
- 12–24GB 显存、重视自然语言理解、空间关系精准、需要英文海报文字或高写实质感：优先 Flux / 新一代 DiT（需核查商用许可证）。

### 第 6 课 `【核心必学】` 为什么早期 AI 总画不好手和中文？

- **手部畸形三大根源**：
  1. **三维自遮挡组合爆炸**：五根手指叠加、握持、透视压缩产生的合法像素形态数以百万计，局部卷积网络难以同时维护“解剖学指节数约束”。
  2. **低像素占比**：全身人像中单只手常只占全图 `1%–2%` 面积，压缩进 8× 下采样 Latent 后只剩几个特征网格，缺乏足够信息量区分第 4 与第 5 根指头。
  3. **训练标注偏差**：图片说明文字很少精准写“露出了四根手指与拇指”，模型学到的统计分布只是“肤色长条状簇”。
- **文字渲染容错率为零**：草地多画一根草肉眼不会察觉，但汉字偏旁少一笔立刻穿帮。汉字字形高度密集且存在大量形近字，早期 CLIP 编码器对字符级拼写几乎失明。
- **工程兜底方案**：
  - 手部修复：先在原生分辨率构图 → 用 `OpenPose/DWPose` 锁手部骨架，或用 `FaceDetailer / HandDetailer` 裁切放大至 `512–768` 局部重绘。
  - 商用中文字：保留干净留白背景，回到 **Figma / Photoshop / Illustrator** 叠加可商用授权矢量字体（严禁把 AI 乱码字直接印制上架）。

---

## 阶段二：可控生成与工程工作流（第 7–14 课）

### 第 7 课 `【核心必学】` `ComfyUI` 节点流思想（把黑盒拆成流水线）

**大白话类比**：网页端“输字点生成”像微波炉（按按钮等出餐，黑盒不可见）；**ComfyUI** 像透明流水线工作台，把 `加载权重 → 文本编码 → ControlNet → 采样器 → VAE 解码` 拆成可连线、可复用的模块。

**工程核心价值**：
1. **资产级可复现**：每张 ComfyUI 输出的 PNG 在 `tEXt` 元数据中自动内嵌完整节点图 JSON，拖回画布即可还原模型、采样器、Seed 与连线。
2. **无缝 API 自动化**：支持导出 `API Format` JSON，配合 Python/Go/Node.js 后端直接提交 `POST /prompt` 批处理。
3. **精细显存调度**：按节点生命周期动态卸载权重至内存，8GB 显卡也能借助 FP8/GGUF 跑通大模型。

**从 PNG 提取内嵌工作流/参数（CLI 与 Python）**：

```python
# extract_png_meta.py — 读取 PNG 内嵌的 ComfyUI workflow / prompt 元数据
import json
from PIL import Image  # 需安装 pillow

img = Image.open("output_00001_.png")
for key in ("prompt", "workflow"):
    if key in img.info:
        data = json.loads(img.info[key])
        with open(f"extracted_{key}.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"已导出 extracted_{key}.json（节点数/顶层键数: {len(data)}）")
```

> 延伸系统学习：完整的节点连线规则、目录结构与 API 工程化见 [《ComfyUI 工作流精通》](../comfyui-workflow-mastery/ComfyUI_零基础到商业节点工作流与API自动化教程.html)。

### 第 8 课 `【核心必学】` `ControlNet` 精准控图：线稿、深度、姿态

纯文字难以精准表达空间几何关系。ControlNet 把提取出的几何控制图（边缘、深度、骨架）作为旁路残差信号注入去噪网络，实现“构图听控制图、光影材质听提示词”。

**常用三类预处理器与参数起点**：

| 预处理器类型 | 提取特征 | 适用场景 | 建议权重 `strength` | 建议结束比例 `end_percent` |
| :--- | :--- | :--- | :--- | :--- |
| **`Canny / Lineart`** | 物体边缘线条与轮廓 | 建筑效果图、产品线稿上色、包装轮廓锁死 | `0.65–0.85` | `0.75–0.85` |
| **`Depth`（如 Depth Anything）** | 镜头前后景深灰度距离 | 电商换景、室内软装、保留透视关系 | `0.60–0.80` | `0.70–0.85` |
| **`OpenPose / DWPose`** | 人体与手部关键点骨架 | 模特摆拍、多人站位、动作复刻 | `0.75–0.95` | `0.80–0.90` |

**为什么 `end_percent` 不要默认拉满 `1.0`**：最后 15%–20% 的低噪声步负责边缘光影过渡与自然材质纹理。若 ControlNet 控制全程介入到 `1.0`，画面常显得像生硬涂色画。提早放手让底座模型收尾，光影会明显更自然。

**错误做法 vs 正确做法**：
- 错误做法：直接把原图丢进 ControlNet 不预览中间控制图；或者多个 ControlNet 权重全拉到 `1.0` 互相打架。
- 正确做法：先接预览输出检查线稿/骨架是否干净无杂线；双 ControlNet 叠加时总和压在 `1.2–1.5` 左右，按主次分配权重。

### 第 9 课 `【核心必学】` `IP-Adapter` 与角色/产品一致性

- **风格与角色迁移（IP-Adapter / Flux Redux）**：用图像编码器（如 CLIP Vision）把参考图压缩为图像特征向量，与文本条件并行注入注意力层，不用训练模型即可借用画风、配色、材质或角色神态。
- **权重与分支取舍**：

| 目标 | 推荐喂图方式 | 权重起点 | 常见副作用与规避 |
| :--- | :--- | :--- | :--- |
| 仅借风格与色调 | Style 分支（弱化构图特征） | `0.45–0.65` | 权重过高会把参考图里的多余人物带进画面 |
| 维持原创角色面部一致 | 肩部以上干净浅灰底特写 + FaceID | `0.60–0.80` | 权重拉满 `1.0` 易造成僵硬贴图脸、转头困难 |
| 真实电商商品换背景 | **禁止纯 IP-Adapter 重画商品！** | 抠图蒙版保护 | 直接重画必定导致 Logo、成分表与外观比例变形 |

- **电商真实商品标准工序**：
  1. 用高质量分割工具（如 BiRefNet / PS 钢笔）精准抠出商品主体并保留透明通道。
  2. 人工确定商品在画布中的透视与落位，导出前景 Mask。
  3. 仅对**背景与接触面阴影区域**做局部重绘（Inpainting）或配合 `Depth` 生成自然光影环境。
  4. 将**原始未经过 AI 像素修改的商品图层**覆回最顶层，仅在边缘做 `1–3px` 环境反光融合与地面接触影叠加。

### 第 10 课 `【核心必学】` 图像 `LoRA`：风格与特定品牌资产微调

**什么时候真正需要训练 LoRA**：团队需要长期复用专属 IP 形象、固定插画画风或特定材质表面，仅靠提示词 + IP-Adapter 仍不稳定。若只是临时做 1–3 张图，优先用参考图控制，不必盲目开训。

**高质量训练集四要素**：
1. **数量与质量**：**15–40 张**高清无水印图（短边建议 `≥1024px`），剔除模糊图、重度压缩图与拼图。
2. **多样性覆盖**：涵盖特写、半身、全身、正面/侧面/背面及多光线场景；若全是大头自拍，模型将无法生成全身动作。
3. **打标（Caption）原则**：**描述你想“可变”的要素，把你想“固定绑定到触发词”的要素剥离或统一**。想让角色自由换衣服，就必须把每张图穿的衣服写进打标（否则衣服会被永久焊死在触发词上）。
4. **验证防过拟合**：训练途中保留第 `4 / 6 / 8 / 10` 个 Epoch 权重，用固定测试提示词矩阵对比（防止出现“背景也长出训练集沙发”的过拟合）。

**`ai-toolkit` / 通用 LoRA 训练 YAML 关键字段示意（字段名以具体工具官方最新文档为准）**：

```yaml
# lora_train_example.yaml — 仅作关键超参结构参考，实操按工具版本调整
job: extension
config:
  name: brand_mascot_v1
  process:
    - type: sd_trainer
      training_folder: output
      device: cuda:0
      trigger_word: "brmascot"       # 专属罕见触发词，避免与常用英文词冲突
      network:
        type: lora
        linear: 16                   # Rank：角色常用 16–32，复杂风格可 32–64
        linear_alpha: 16
      datasets:
        - folder_path: ./dataset/mascot_clean
          caption_ext: txt
          resolution: [1024]
      train:
        batch_size: 1
        steps: 1500                  # 25张图约 60 轮需按 Loss 与出图测试提前早停
        lr: 1e-4                     # 学习率过高迅速炸图，建议 5e-5 ~ 1.5e-4
        dtype: bf16
      save:
        dtype: float16               # 输出务必为 .safetensors 格式
        save_every: 250
```

> **数据合规**：禁止拿未书面授权的真实明星/他人照片训练 LoRA；训练前确认所有素材具备原创或商业授权。

### 第 11 课 `【核心必学】` 局部重绘（Inpainting）、扩图与高清放大（Upscale）

**出图三段论（避免一步硬出 4K 崩坏）**：
1. **原生分辨率定构图**：在模型训练分辨率附近（如 `1024×1024` / `896×1152`）快速出图定下构图与姿势。
2. **局部重绘修瑕疵**：只涂抹畸变手指、杂物或需替换物件，边缘羽化 `4–8px`，按修改幅度设定 `Denoise`：
   - 微调皮肤/光影融合：`0.25–0.40`
   - 修复局部手指/五官瑕疵：`0.45–0.60`
   - 完全替换物体或换装：`0.65–0.85`
3. **分块高清放大（Tiled Upscale）**：搭配 `4x-UltraSharp` 等放大模型按分块（Tile `1024×1024`，Overlap `64–128px`）重绘，保持 **`Denoise 0.20–0.35`** 补强毛孔与布料细节，不破坏原构图、不爆显存。

**错误做法 vs 正确做法**：

| 场景 | 错误做法 | 正确做法 |
| :--- | :--- | :--- |
| 追求 4K 海报 | 直接在文生图填 `4096×4096` 推理 | 先出 `1024` 稳构图，再经 Tile 分块低 Denoise 放大 |
| 局部重绘拼缝 | 硬边 Mask 涂抹 + `Denoise 1.0` | 外扩并羽化 `4–8px` + `Denoise 0.5–0.75` + 上下文裁剪（Pad） |
| 放大后人脸变陌生 | 放大时把 `Denoise` 拉到 `0.6` | 压低至 `0.20–0.35`，避免模型把五官重画 |

### 第 12 课 `【核心必学】` 摄影语言提示词公式

抛弃过时的空洞咒语 `masterpiece, best quality, 8k, ultra detailed, trending on artstation`——这些词无法告诉模型镜头在哪、光从哪来、材质是什么。改用 **6 段结构化摄影描述**：

`[主体与动作] + [景别与焦段] + [场景与环境道具] + [主光方向与色温] + [真实材质纹理] + [构图留白与画幅比例]`

**实战改写对照**：

| 维度 | 弱提示词（抽卡式） | 强提示词（摄影导演式） |
| :--- | :--- | :--- |
| **电商咖啡杯** | `a coffee cup, nice table, 8k, masterpiece, ultra realistic, best quality` | `matte cream ceramic mug with subtle hand-thrown glaze on a dark walnut table, 85mm lens shallow depth of field f/2.8, soft diffused morning window light from the left, warm highlights and gentle soft shadow, minimal composition with clean negative space on the right for typography, 16:9` |
| **户外人像** | `beautiful girl smiling, street, sunlight, bokeh, hd` | `candid waist-up portrait of a 26-year-old East Asian woman wearing a charcoal wool coat, 50mm lens at eye level, quiet urban alley after light rain with subtle wet pavement reflections, late afternoon golden backlight creating soft hair rim light, natural skin texture without heavy retouching, rule of thirds` |

**常用镜头与布光关键词速查**：
- **焦段景别**：`24mm wide angle`（宏大空间/建筑）· `35mm environmental portrait`（纪实感）· `50mm`（自然人眼透视）· `85mm/105mm`（人物特写/电商产品微压缩）· `macro`（微距肌理）
- **光影方向**：`soft diffused window light`（柔窗光）· `side lighting / Rembrandt lighting`（立体明暗）· `golden hour backlight / rim light`（暖逆光轮廓）· `overcast even light`（阴天无硬影，适合后期抠图）

### 第 13 课 `【核心必学】` 电商/设计真实落地闭环（人工修图收尾）

AI 生成不是替代平面设计全部流程，而是重构“探索—精修—排版”的耗时分配：

```text
需求与品牌规范 ──► AI 批量生成 15–20 套光影背景草图（10 分钟）
                        │
                        ▼
               人工筛选 2–3 套最佳构图与色温
                        │
                        ▼
         PS / Figma 合成真实抠图商品 + 接触阴影/反光融合
                        │
                        ▼
         矢量排版（商用授权字体/卖点标签/价格/合规标识）
                        │
                        ▼
           校色导出（sRGB 电商主图 / CMYK 印刷打样）
```

**分工边界清单**：
- **适合交给 AI**：环境背景发散、质感材质参考、光线情绪测试、无字氛围海报底图、局部杂物清除。
- **须由人工把关**：真实产品像素级保真（形状/颜色/Logo/条码）、中文字体层级与排版对齐、印刷出血位与 CMYK 偏色校准、广告法敏感词与版权授权核验。

### 第 14 课 `【进阶精通】` 用 Hugging Face `diffusers` Python 调用

将图像生成能力接入后端服务时，可使用官方 `diffusers` 库。以下为生产级**最小推理骨架**（字段名随库版本可能调整，以 [Diffusers 官方文档](https://huggingface.co/docs/diffusers/index) 为准）：

```python
# diffusers_service_demo.py — 仅在配备兼容 GPU 且已同意模型协议的环境运行
import torch
from diffusers import StableDiffusionXLPipeline  # 或 FluxPipeline（须核查协议与显存）

MODEL_ID = "stabilityai/stable-diffusion-xl-base-1.0"  # 建议生产下载到本地目录并锁定 commit

pipe = StableDiffusionXLPipeline.from_pretrained(
    MODEL_ID,
    torch_dtype=torch.float16,
    variant="fp16",
    use_safetensors=True,   # 强制只加载 safetensors，拒绝 pickle
)
pipe.enable_vae_tiling()    # 降低高分辨率解码峰值显存
pipe.to("cuda")

generator = torch.Generator(device="cuda").manual_seed(20261201)
image = pipe(
    prompt="matte ceramic coffee mug on oak table, left soft window light, 85mm",
    negative_prompt="blurry, watermark, distorted text, oversaturated",
    num_inference_steps=25,
    guidance_scale=6.0,
    width=1024,
    height=1024,
    generator=generator,
).images[0]
image.save("out_mug.png")
```

**生产上线必备 5 件套（缺一项易翻车）**：
1. **异步任务队列（Redis/Celery/MQ）**：HTTP 接口立刻返回 `task_id`，由固定并发数的 GPU Worker 消费，防止 20 人同时点生成把显卡打爆 OOM。
2. **输入/输出合规审核**：接入敏感内容与违规提示词过滤器，防止恶意诱导生成违法图像。
3. **频率限流与单用户配额**：按用户/IP 限制并发与日额度，避免算力账单失控。
4. **超时与显存清理**：单任务设硬超时，异常后记录日志并视情况调用 `torch.cuda.empty_cache()`。
5. **内网隔离**：推理服务默认监听 `127.0.0.1` 或私有子网，绝不把无鉴权推理端口裸露公网。

---

## 阶段三：安全、版权与去泡沫（第 15–20 课）

### 第 15 课 `【核心必学】` 模型与权重安全（只下 `safetensors`）

**风险原理**：早期 `.ckpt`、`.pt`、`.pkl` 格式底层基于 Python `pickle` 序列化。反序列化加载时，文件内部可夹带 `__reduce__` 等指令在**加载模型的瞬间执行任意系统命令**（窃取环境变量、SSH 密钥或植入木马），已被多起开源安全事件证实。

**权重安全核查流程**：
1. **格式一票否决**：只收 **`.safetensors`**（纯张量数据 + JSON 元数据，不含可执行字节码）；遇到陌生 `.ckpt` / `.pkl` 直接放弃下载。
2. **来源与哈希核验**：优先从 Hugging Face 官方认证组织或作者主仓库下载，并比对 SHA256 校验值。
3. **节点与脚本审查**：安装 ComfyUI 自定义节点或开源训练脚本前，查看仓库维护时间、Issue 与 `requirements.txt`，拒跑来源不明的网盘“一键整合包 `.exe`”。

**本地 SHA256 核验命令**：

```bash
# Windows PowerShell
Get-FileHash .\flux1-schnell-fp8.safetensors -Algorithm SHA256

# Linux / macOS
sha256sum ./flux1-schnell-fp8.safetensors
```

### 第 16 课 `【核心必学】` 开源模型商用许可证核查红线

“开源”或“权重可下载”不等于“免费无限商用”。商业广告、付费 SaaS 或客户交付前，须打开对应仓库 `LICENSE` 与 `Model Card` 逐条核对（以下为常见协议类型特征，**具体项目以官方最新条款为准**）：

| 协议类型 | 常见例子（举例） | 商业用途要点 |
| :--- | :--- | :--- |
| **`Apache-2.0` / `MIT`** | 部分 Schnell / 开源微调模型 | 通常允许商用、修改与闭源集成，须保留版权声明与免责条款 |
| **社区限制许可（RAIL / Community）** | 部分 SD / SDXL / 衍生社区协议 | 常带使用限制（禁违法/特定领域）或营收规模/分发附带条件 |
| **非商用许可（`Non-Commercial`）** | 部分 Dev / 研究权重 | **未经另行购买商业授权，严禁用于收费产品、商业广告或盈利 SaaS** |

**衍生微调模型“连坐”检查**：哪怕某个第三方 LoRA 或微调大模型自己写了 `MIT`，若它是基于 `Non-Commercial` 底座微调出来的，商用前依然须核查原底座授权边界，拿不准时咨询法务或直接换明确允许商用的基座。

### 第 17 课 `【核心必学】` 肖像权、侵权与标识披露规范

三条不可逾越的合规红线：
1. **肖像与人格权**：未经本人书面授权，严禁收集明星、KOL 或普通人照片训练 LoRA、换脸、换装或冒名带货。
2. **知识产权与商标**：严禁生成仿冒大牌 Logo、受版权保护的动漫/影视角色用于商业变现或盗版周边。
3. **AI 生成标识披露**：公开发布逼真、易引起误认的 AI 合成图文时，按平台规则及现行法律法规显式标注“AI 生成”或保留对应元数据标识，不用于制造虚假新闻或诈骗材料。

**上线/交付合规自查表**：

| 检查项 | 确认方式 |
| :--- | :--- |
| 素材来源合法 | 全部底图、参考图、LoRA 训练集为原创或已获授权 |
| 人物非未授权真人 | 使用原创虚构形象或已留存本人书面授权书 |
| 模型许可证匹配用途 | 收费商用项目仅使用明确允许商用的底座与 LoRA |
| 字体与辅助素材授权 | 后期 PS/Figma 叠加的字体、图标、纹理均具备商用许可 |
| 标识与存档齐全 | 已按规定加 AI 标识，保留工程 JSON、Seed 与授权凭据 |

### 第 18 课 `【核心必学】` 别盲目囤 200GB 模型不练审美

常见新手内耗：硬盘堆满 50 个大模型、每天追新插件，出图依然带有“过度磨皮、高饱和霓虹、塑料光泽、主体顶满边框”的廉价 AI 味。

**真正区分业余与专业交付的 4 项硬功夫**：
1. **留白与视线引导**：商业海报需要给标题和按钮留出干净的负空间，而不是把画面塞成满屏特效。
2. **光线逻辑自洽**：主光方向、环境反光色温与地面接触阴影必须一致，否则肉眼瞬间识别“假图贴纸”。
3. **色彩克制**：一套画面尽量锁定 `60% 主基调 + 30% 辅助色 + 10% 点缀色`，少用毫无依据的赛博紫蓝对冲。
4. **需求翻译能力**：能把客户模糊的“要高级感”，转译为“低饱和冷灰石膏质感、45° 硬侧光、留白占比 40%、85mm 微距”。

### 第 19 课 `【核心必学】` 衔接 AI 视频生成

直接“文生视频”极易出现构图随机、人物跨镜头变脸和道具凭空消失。工业成熟做法一律拆成“先静后动”：
1. 用本课的扩散工作流产出构图、光影、服装与手指均 100% 合格的**高质量首帧静态图**（必要时连尾帧一起定好）。
2. 把通过质检的静图送入 [《AI 生成视频实战》](../ai-video-generation-course/AI生成视频_零基础到商业工作流教程.html) 与 [《AI 视频角色一致性》](../ai-video-consistency-course/AI视频角色一致性_换装与动作复刻实战教程.html)，以图生视频（I2V）与姿态/首尾帧约束驱动每段 `3–5 秒` 稳定运镜。
3. **成本逻辑**：静图重抽一次仅耗几秒和极低成本，视频废片成本高出数倍甚至数十倍；所有定妆和构图错误都应在静图阶段拦截。

### 第 20 课 `【进阶精通】` 用固定 `Seed` 做 3 组受控参数实验

选定一句清晰摄影提示词（如 `matte ceramic mug on oak table, morning window light, 85mm shallow depth of field`），**锁定同一 `Seed`、模型、采样器与分辨率**，依次完成 3 组单变量实验并拼接对比图存档：

| 实验编号 | 唯一变动变量 | 建议测试档位 | 核心观察点 |
| :--- | :--- | :--- | :--- |
| **实验 A（CFG / Guidance）** | `CFG`（SDXL：`3 / 6 / 9 / 14`；Flux 改 `Guidance`：`1.5 / 3.5 / 6.0`） | 3–4 档 | 观察饱和度过冲、暗部死黑与边缘伪影的临界点 |
| **实验 B（Steps 步数）** | `num_inference_steps` | 常规模型 `10 / 20 / 35`；蒸馏模型 `2 / 4 / 8` | 对比耗时与细节增益，找到边际收益拐点 |
| **实验 C（光线与视角词）** | 仅替换光照或焦段短语 | `overcast diffused light` vs `golden hour side backlight` vs `dramatic studio rim light` | 直观体会光影词对材质反光、阴影硬度和情绪的精确操控 |

**验收产出**：保存 3 张横排拼图（标注每格参数）+ 1 份简短 `README.md` 记录显卡型号、耗时与个人结论。

---

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：在 5 个一维亮点上运行确定性噪声调度，观察前向加噪的均方误差逐步变大，再用“已知噪声”验证反向公式。

**最低版本**：Python 3.12+，仅用标准库；下表是公式教学，不冒充完整图像生成模型。

##### Lv1｜零基础最小版（10 分钟跑通）

**第 1 步｜建目录与文件**

```bash
python -c "from pathlib import Path; p=Path('r11_diffusion/noise_schedule.py'); p.parent.mkdir(parents=True, exist_ok=True); p.touch()"
```

**第 2 步｜复制完整代码**

```python
import math
import random

TARGET = [-0.8, -0.2, 0.3, 0.9, 1.2]
STEPS = 5

def cosine_alpha_bar(step, total=STEPS):
    # 余弦调度把末端信噪比压得更平滑，避免最后一步突变。
    progress = (step + 0.5) / total
    return math.cos((progress * math.pi / 2)) ** 2

def noisy_sample(value, noise, alpha_bar):
    # 前向扩散：保留 sqrt(alpha_bar) 的原始信号，再加入已知系数噪声。
    return alpha_bar ** 0.5 * value + (1 - alpha_bar) ** 0.5 * noise

rng = random.Random(42)
noise = [rng.uniform(-1.0, 1.0) for _ in TARGET]

for step in range(STEPS):
    # 固定同一份噪声逐步计算，便于把每个调度点直接做回归比较。
    alpha = cosine_alpha_bar(step)
    noisy = [noisy_sample(x, e, alpha) for x, e in zip(TARGET, noise)]
    mse = sum((x - y) ** 2 for x, y in zip(noisy, TARGET)) / len(TARGET)
    print(f"forward step={step} alpha_bar={alpha:.3f} mse={mse:.3f}")

alpha = cosine_alpha_bar(STEPS - 1)
last = [noisy_sample(x, e, alpha) for x, e in zip(TARGET, noise)]
recovered = [(x - (1 - alpha) ** 0.5 * e) / alpha ** 0.5
             for x, e in zip(last, noise)]
error = max(abs(a - b) for a, b in zip(recovered, TARGET))
# 反向公式若漏掉 sqrt，误差会越过数值容差并立即暴露。
if error > 1e-9:
    raise AssertionError(f"oracle reverse mismatch: {error}")
print(f"oracle_reverse_max_error={error:.8f}")
```

**第 3 步｜运行并核对输出**

```bash
python r11_diffusion/noise_schedule.py
```

预期输出：

```text
forward step=0 alpha_bar=0.976 mse=0.009
forward step=1 alpha_bar=0.794 mse=0.080
forward step=2 alpha_bar=0.500 mse=0.231
forward step=3 alpha_bar=0.206 mse=0.471
forward step=4 alpha_bar=0.024 mse=0.797
oracle_reverse_max_error=0.00000000
```

**第 4 步｜故意改错看坑（真实报错）**：把最后一步的 `alpha ** 0.5` 改为直接乘 `alpha`，会触发 `AssertionError: oracle reverse mismatch`；修法是统一用 `sqrt(alpha_bar)` 与 `sqrt(1-alpha_bar)`，让公式错误在生成前就失败。

##### Lv2｜进阶升级 + 正规大厂目录结构

大厂标准分层目录树：

```text
image-lab/
├─ configs/{scheduler,guardrails}
├─ pipelines/{diffusion,scoring}
├─ evals/{cases,reports}
├─ outputs/{seed42,seed42-control}
└─ scripts/run_manifest.py
```

**关键增量代码（可复现清单与授权门禁）**

```python
import hashlib
import json
from pathlib import Path

def fingerprint(config):
    # 只哈希排序后的业务字段，保证同一配置跨进程得到稳定运行号。
    raw = json.dumps(config, sort_keys=True, ensure_ascii=False).encode()
    return hashlib.sha256(raw).hexdigest()[:16]

def approve_run(config, weight_license, persona_consent):
    errors = []
    # 许可证、肖像同意和 Seed 任一不合法都要 fail-closed，不能先出图再补审。
    if weight_license != "apache-2.0":
        errors.append("weight_license_not_allowlisted")
    if not persona_consent:
        errors.append("persona_consent_missing")
    if not (1 <= config.get("seed", -1) <= 2 ** 32 - 1):
        errors.append("seed_out_of_range")
    return {"allowed": not errors, "errors": errors,
            "run_id": fingerprint(config)}

config = {"model": "synthetic-teaching", "seed": 42, "cfg": 4.5,
          "steps": 20, "loras": []}
decision = approve_run(config, "apache-2.0", True)
Path("r11_diffusion/run.json").write_text(
    # 清单与判定一起落盘，复现时能追溯当时采用的授权结论。
    json.dumps({**config, **decision}, ensure_ascii=False, indent=2),
    encoding="utf-8")
print(decision)
```

预期输出：

```text
{'allowed': True, 'errors': [], 'run_id': '2b7b6d739b4307ce'}
```

##### Lv3｜准上线加固清单

- 配置与授权：固定模型/权重哈希、提示词版本和 Seed；权重许可证、肖像授权缺失时直接拒绝运行。
- 可观测：生成清单记录 CFG、步数、耗时、失败样本；日志不写用户私密提示词与上传原图。
- 稳定性：固定 Seed 做回归对照，GPU OOM 时降低批大小或拒绝任务，不静默改参数。
- 内容安全：按业务白名单审核输入与输出，涉及真人肖像、商标或敏感题材必须转人工复核。
- 交付与回滚：保存 `run_manifest.json` 与对照图，CI 比对哈希和预算；异常可回滚到上一模型版本。
- 可测验收：4 个 Seed 的 12 份记录均能复算哈希，未授权权重/肖像样本拦截率 100%；简历可写“示例目标：建立 12 组扩散模型可复现清单，版权与肖像校验覆盖 100%，异常 15 分钟内回滚。”

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A 核心概念速查

- **`VAE`**：潜在空间编解码器，把像素图 8× 下采样压缩进潜空间再解码还原。
- **`CFG`**：无分类器引导系数，放大有条件与无条件噪声预测的差值以控制“听话程度”。
- **`DiT`**：Diffusion Transformer，以 Transformer 替代传统卷积 U-Net 的扩散骨干。
- **`Flow Matching`**：用连续向量场直线轨迹对齐噪声与数据的生成框架。
- **`ControlNet`**：注入线稿/深度/骨架等空间几何约束的旁路控制网络。
- **`IP-Adapter`**：把参考图视觉特征注入注意力层的零训练风格/角色参考模块。
- **`LoRA`**：低秩适配微调技术，通过极小权重文件注入特定角色、风格或材质资产。
- **`Inpainting`**：利用蒙版仅对图像局部区域重新去噪重绘的技术。

#### 附录 B 5 项常见问题清单

1. 未抠图直接让模型重画真实商品，导致形状比例失真、包装文字变乱码。
2. 下载来历不明的 `.ckpt / .pkl` 权重或未审查来源的第三方自定义节点脚本。
3. 未核对模型与底座许可证就用于收费商业项目或广告投放。
4. 堆砌数十个空洞质量形容词，却漏写主体、景别焦段、主光方向与留白比例。
5. 未做肖像授权与合规审核，直接生成逼真名人或易混淆虚假事件图像。

### 附录 C：可复现阶梯实验与验收指南（含失败路径）

#### C1 诚实证据边界声明（权重安全 + 版权/肖像红线）

- 本附录的 **噪声日程 & latent 压缩 Python 标准库数值实验** 在本机 Python 3 实跑，输出可复核；**未在本机 GPU 跑任何扩散模型/未渲染出图、未测 FPS**——不能把数值实验当「出图实测」。
- **版权/肖像红线**：未经本人书面授权严禁真人换脸/仿声/带货；不生成真人明星；发布按平台规则标注 **AI 标识**；商用要核验**模型许可证**（权重卡 LICENSE/模型卡）、数据集与训练版权、字体音乐许可。
- **权重安全**：**拒陌生 `.ckpt` / `.pkl`（pickle 可执行任意代码）**，**优先 `.safetensors`**；只从官方仓库/权威镜像下载并核 SHA256 与许可；本课标 `需先修`。
- 数值为常见 DDPM 公式教学演算（linear/cosine）与近似，**具体超参以所选模型官方文档为准**；本页不含原始 LaTeX，全用 Unicode/代码。

#### C2 阶梯实验（4 个递进：噪声日程 → CFG → Latent 压缩 → 权重安全核查）

**实验 1（Python 直跑）：linear vs cosine 的 βₜ / ᾱₜ 数列，看 t=0/250/500/999 剩余信号比与噪声比**

```python
# noise_schedule_lab.py — 只用标准库 math
import math
T = 1000
# 1) DDPM linear β：从 1e-4 线性加到 0.02
betas_lin = [1e-4 + (0.02 - 1e-4) * t / (T - 1) for t in range(T)]
abar_lin = []; a = 1.0
for b in betas_lin:
    a *= (1.0 - b); abar_lin.append(a)          # ᾱₜ = Π(1-βᵢ)
# 2) cosine schedule（Nichol & Dhariwal 2021 简化式）
s = 0.008
f = lambda t: math.cos(((t / T) + s) / (1 + s) * math.pi / 2) ** 2
norm = f(0); abar_cos = [f(t) / norm for t in range(T)]
print("t    | linear 信号比 sqrt(ᾱₜ) | 噪声比 sqrt(1-ᾱₜ) | cosine 信号比 | 噪声比")
for t in (0, 250, 500, 999):
    print("%4d | %8.4f | %8.4f | %8.4f | %8.4f" % (t, math.sqrt(abar_lin[t]), math.sqrt(1-abar_lin[t]), math.sqrt(abar_cos[t]), math.sqrt(1-abar_cos[t])))
print("前向闭式: x_t = sqrt(ᾱₜ)·x₀ + sqrt(1-ᾱₜ)·ε ; 平方和 =", round(abar_lin[500] + (1-abar_lin[500]), 6))
```

**预期输出（本机 Python 3 实跑，照抄）**

```text
t    | linear 信号比 sqrt(ᾱₜ) | 噪声比 sqrt(1-ᾱₜ) | cosine 信号比 | 噪声比
   0 |   0.9999 |   0.0100 |   1.0000 |   0.0000
 250 |   0.7221 |   0.6918 |   0.9203 |   0.3911
 500 |   0.2789 |   0.9603 |   0.7027 |   0.7114
 999 |   0.0064 |   1.0000 |   0.0016 |   1.0000
前向闭式: x_t = sqrt(ᾱₜ)·x₀ + sqrt(1-ᾱₜ)·ε ; 平方和 = 1.0
```

**读法/失败路径**：linear 早期信号掉得快（t=250 只剩 0.7221），cosine 早期保留更多信号（0.9203）、末段才快速加噪。把 β 当「噪声强度」直接乘到像素、忘记 `ᾱₜ=Π(1−βᵢ)` 累积 → 噪声日程全错；t 用到 1000 而数组只到 999 → IndexError。训练工程应使用张量双精度/稳定对数和计算累积值，避免 float 精度漂移。

**实验 2：CFG（Classifier-Free Guidance）为什么过曝/失真——公式与失败路径**

- CFG 公式：`ε̂ = ε_uncond + w × (ε_cond − ε_uncond)`；`w=1` 等同只用条件，`w=0` 等同无条件，`w` 越大越贴提示词。
- **过曝/失真失败路径**：`w` 过大（如 20+）→ 颜色过饱和、边缘焦糊、形体崩坏；`w` 太小 → 不听提示或模糊。常见起点 `3–7`（Flux 蒸馏模型通常设 `CFG=1.0` 配 `Guidance 3.5`），固定 Seed 测 `3/5/7/12` 对比。
- 小算例：`ε_uncond=1.0, ε_cond=−1.0` → `w=1: −1.0`；`w=3: −5.0`；`w=7: −13.0`；数值发散过快即导致画面失真。
- **取舍**：需强服从提示词时略升 `w`；追求自然写实时略降 `w`；过高还会与 Negative Prompt 互相抵消。

**实验 3：Latent 空间维度压缩比手算（Python 直跑）**

```python
# latent_compress.py —— 512×512×3 → 64×64×4（VAE 8× 下采样，通道 3→4）
px = 512 * 512 * 3
lat = 64 * 64 * 4
print("pixel elements:", px, "latent elements:", lat, "压缩比:", px / lat, "=(8×8×3/4)")
```

**预期输出**：`pixel elements: 786432 latent elements: 16384 压缩比: 48.0 =(8×8×3/4)`。
**失败路径**：把 `512×512` RGB 当作同尺寸 Latent 直接输入导致维度报错/爆显存；换 SDXL `1024×1024` 时 Latent 为 `128×128×4`，不可沿用 `64×64`。

**实验 4：模型权重安全与许可证核查（逐项打勾）**
1) 后缀 `.safetensors`？遇 `.ckpt/.pkl` 拒下载？2) 来源官方仓库/模型卡？3) 核过 SHA256？4) LICENSE 允许商用/二创？5) 训练数据/版权合规？6) 提示词不涉未授权真人肖像？7) 作品发布标 AI 标识？8) 记录模型名/版本/Seed/参数？9) 不用来源不明“一键整合包”。
**失败路径**：陌生 `.ckpt` 被 pickle 注入木马；下载盗版模型/字体商用侵权；无授权人脸构成肖像侵权。

#### C3 常见故障排查表

| 症状 | 根因 | 排查方法 | 正确修复 |
| :--- | :--- | :--- | :--- |
| 加噪后画面全噪声 / 变糊 | β 与 ᾱₜ 搞错，公式误乘 | 跑 `noise_schedule_lab.py` 对照表 | ᾱₜ 用连乘 Π(1−βᵢ)，`x_t` 用 sqrt 公式 |
| 调高 CFG 颜色过曝/畸形 | CFG 权重过大 | 固定 Seed 对比 `w=3/5/7/12` | 回退至 `3–7`（Flux 设 `CFG=1.0`） |
| 512 图片显存炸 | 忘了 VAE 压缩或全图解码 | 检查 Latent 维度与 VAE 设置 | 经 8× 下采样并开启 Tiled VAE Decode |
| 出图全黑或出现 NaN | FP16 数值溢出或错配 VAE | 查看终端 `NaN` 警告与 VAE 文件名 | 改用 `BF16`、`sdxl-vae-fp16-fix` 或匹配 VAE |
| 提示词不听指挥 | CFG 太低 / 超过 77 Token 被截断 | 检查 Token 数与权重 | 精简冗余词、调 w 或换 T5 模型/接 ControlNet |
| 换分辨率后出现双头畸变 | 偏离模型原生训练分辨率 | 对比模型卡推荐宽高 | 回归原生分辨率定构图，再分块低重绘放大 |

#### C4 验收题（4 题，先答再看）

<details>
<summary>1. linear 与 cosine 在 t=250 的剩余信号比分别是多少？说明什么？</summary>
linear `0.7221`、cosine `0.9203`（本附录实跑）。cosine 早期保留更多信号（加噪更缓），末段降得更陡；linear 早期掉得快。设计取舍：cosine 常用于更高分辨率；实际选择取决于模型训练配方。
</details>

<details>
<summary>2. CFG 的 w 从 5 调到 20 画面过曝，为什么？怎么找合适值？</summary>
CFG 将 `ε_uncond + w(ε_cond − ε_uncond)` 放大，w 过大导致数值发散、颜色过饱和与边缘焦糊。固定 Seed 只改 w：按 `3/5/7/12` 对照，回退到合适区间（常规 `3–7`，Flux 蒸馏版按模型卡设 `CFG=1.0`）。
</details>

<details>
<summary>3. 512×512×3 的图在 Latent 里多大？压缩比怎么算？</summary>
VAE 8 倍下采样：`512 → 64`；4 通道 Latent：`64×64×4 = 16,384` 元素对比 `512×512×3 = 786,432`，压缩比为 `48` 倍（`8×8×3/4`）。SDXL `1024×1024` 对应 `128×128×4`。
</details>

<details>
<summary>4. 下载模型时看到 .ckpt 怎么办？要核哪些许可证？</summary>
拒绝陌生 `.ckpt/.pkl`（pickle 反序列化可执行代码），优先 `.safetensors`；核验官方来源、SHA256、模型卡 LICENSE（是否允许商用）、训练数据版权与字体音乐许可；发布时按规则标注 AI 标识。
</details>

#### R3 定向补强 · diffusion-image-ai-course

##### 反适用边界：什么时候不要用
扩散模型擅长生成候选图，不是检索真实照片或复制合同文字的工具；精确数字、地图、图表与证件内容改用可控排版或真实数据绘图。不要用在世艺术家姓名、受保护角色或他人照片作为未经许可的风格/身份模板，也不要靠负面词生成规避平台的伤害内容。随机种子能复现一部分过程，但模型、调度器、VAE、切片与硬件变化仍会改变输出，不能把 seed 当唯一凭据。高分辨率反复放大容易制造纹理和假细节，检测器也会误判；来源声明、许可和人工审核比“AI 检测率”更可靠。

##### 最小实践闭环：一张原创信息插画
只做一张非人物商品广告或抽象知识卡，从自有 Sketch/文字/色板开始，明确要传达的层级。用商用条款已核对的基础模型生成背景候选，保留提示、负面约束、模型哈希、seed、步数/CFG、参考图来源，再用矢量/排版补精确标题。完成证据包括原始资产许可、三组候选与淘汰原因、角色/标志与文字检查、尺寸和色彩无障碍、放大前后伪影、人工修改路径、可复现记录及无第三方知名风格；若模型服务不允许商用或本地显卡不足，只做线框与许可比较，不把试用水印图发布。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 排查“出图灰蒙蒙 / 全黑 / 崩坏”先核对 4 项：**① 模型与 VAE 是否配套；② 采样器/步数/CFG 是否匹配模型（如 Flux `CFG=1.0`）；③ 分辨率是否在训练原生范围且为 8/64 倍数；④ 提示词是否自相矛盾或超长截断。**
2. 提升清晰度与手脚质量，统一走 **原生分辨率定构图 → 局部重绘修瑕疵（`Denoise 0.45–0.60`）→ 低重绘（`0.20–0.35`）分块放大 + FaceDetailer**，避免一步直出 4K。
3. 权重只选 **`.safetensors`**，拒绝陌生 `.ckpt/.pkl`；商业项目核查基座模型许可证（如 Flux Schnell 与 Dev 授权边界不同，以官方最新条款为准）。

### 二、常见事故复盘与排查顺序
> **典型事故**：加载来历不明 `.ckpt/.pkl` 引发反序列化安全风险；CFG 拉到 20 导致画面过饱和炸噪；将非商用模型或未授权肖像/商标投入商业广告收到侵权函。
> **排查顺序**：① 清理非官方与 pickle 格式权重，仅保留已核验 SHA256 的 `.safetensors`；② 把 CFG 回归模型推荐区间并核对 VAE 与调度器；③ 商用发布前完成许可证、肖像权与 AI 标识复核。

### 三、随身工具箱与老手组合口诀
- **ComfyUI**：可视化检查 Latent、ControlNet 预处理器中间图与 API 自动化
- **Hugging Face Diffusers**：Python 推理服务集成、批量出图与自定义流水线
- **ExifTool / Pillow PNG Info**：提取图片内嵌参数与工作流 JSON 存档
- **Photoshop / Figma**：商品原图合成、矢量文字排版与印前校色

> **组合用法口诀**：固定 `Seed + 采样器 + 步数 + CFG` 做单变量对比 → 构图先靠 ControlNet/线稿锁定再调光影质感 → 商用出图必过手部、文字、品牌水印与授权协议核查。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`LoRA`** | Low-Rank Adaptation | 低秩微调：只改一小部分外挂参数，大幅省显存 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`SHA256`** | Secure Hash Algorithm 256-bit | 安全哈希指纹算法，核对下载文件完整性 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`OOM`** | Out Of Memory | 内存溢出：程序吃光内存被系统强杀 |
| **`YAML`** | YAML Ain't Markup Language | 靠缩进表示层级的配置文件格式（Docker/K8s/CI 常用） |
| **`SaaS`** | Software as a Service | 软件即服务：按月/年订阅的云端软件 |
| **`VRAM`** | Video RAM | 显存：决定本地能不能装下某个大模型/出图模型 |
| **`SSH`** | Secure Shell | 加密远程登录协议，运维安全连进 Linux 服务器敲命令 |
| **`LLM`** | Large Language Model | 大语言模型，擅长理解和生成文字与代码 |
| **`KOL`** | Key Opinion Leader | 关键意见领袖（垂直大 V/达人），擅长破圈种草 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`FPS`** | Frames Per Second | 每秒画面帧数：越高越顺滑（常见 30/60/120 帧） |


### 精通级毕业验收项目与交付标准（扩散模型与 AI 图像生成工程：Diffusion / Flux / ControlNet）

- **综合实战任务**：交付一组风格/角色一致的商业级样张或短片分镜（附参数卡、抽卡成本与授权清单）。核心检验术语：`LoRA`、`JSON`、`SHA256`、`API`。
- **安全与边界红线**：严禁未经书面授权真人换脸/仿声，按平台规则标注 AI 标识。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 同一主体跨多张/多镜头不严重漂移，无明显畸变、乱码文字与闪烁 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 无参数记录靠玄学抽卡，忽略分辨率、色域与商用版权风险 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
