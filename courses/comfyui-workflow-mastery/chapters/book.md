# ComfyUI 零基础到商业节点工作流与 API 自动化实战


> **安全红线**：模型优先只下载 **`.safetensors`** 格式，拒绝来历不明的 **`.ckpt` / `.pkl`**（Python Pickle 反序列化可执行任意代码）；安装陌生第三方 Custom Node 等同运行对方 Python 脚本，安装前须核查开源仓库与依赖；默认端口 `8188` 无登录鉴权，**禁止加 `--listen 0.0.0.0` 直接裸露到公网**。商用项目须核验模型权重许可证、肖像权授权与素材版权，并按平台规则标注“AI 生成”标识。

> **前置知识与本课定位**：零基础友好（若需深入理解去噪与扩散数学原理，可配合 [《扩散模型与 AI 图像生成工程》](../diffusion-image-ai-course/扩散模型与AI图像生成工程_Diffusion_Flux_ControlNet教程.html)）。ComfyUI 把图像与视频生成拆解为透明可编程的节点图——省显存、每张成图自带完整 JSON 工作流可复现，还能导出 `API Format` 无缝接入生产后端。节点名、参数范围与插件版本迭代较快，具体选项以官方文档与插件仓库最新说明为准。

---

## 阶段一：硬件选型、安装与模型目录真相（第 1–5 课）

### 第 1 课 `【核心必学】` 为什么专业工作室全转去 ComfyUI 了？

**大白话类比**：传统黑盒 WebUI 像只有 4 个按钮的胶囊咖啡机（按下去等结果，中间坏了没法拆开修）；**ComfyUI** 像透明流水线工作台——加载模型、文本编码、空间控制、采样去噪、潜空间解码、局部修脸全拆成独立积木节点，想换哪个模块就换哪个模块。

**三项核心工程优势**：
- **极致控显存**：借助动态权重卸载（CPU offload）与 FP8/GGUF 量化，8GB 显卡也能跑通原本需要 24GB 显存的大模型。
- **资产级透明可复现**：每张 ComfyUI 导出的 PNG 图片元数据中都内嵌完整节点图 JSON，拖回空白画布即可还原模型、提示词、参数与种子。
- **直通生产自动化**：文生图、图生视频、电商批处理换背景与后端 `API Format` 调用共用同一套图结构，无需推倒重写。

**主流开发工具 / IDE 与架构全景**：
- 编写 Python 批处理脚本、`extra_model_paths.yaml` 与 API JSON 时，使用 **VS Code / Cursor / PyCharm**，勿用系统记事本修改配置（易混入 BOM 或中文引号导致解析报错）。

```text
Load Checkpoint / UNET + DualCLIP + VAE
        │           │                │
     [MODEL]     [CLIP]            [VAE]
        │           │                │
        ▼           ▼                │
   Apply LoRA   CLIP Text Encode     │
        │     (正面/负面 + 引导系数)  │
        │           │                │
        │     [CONDITIONING]         │
        │           │                │
        ▼           ▼                │
  ControlNet / IP-Adapter (可选)     │
        │           │                │
        └─────► [KSampler] ◄── Empty Latent / VAE Encode
                    │
                 [LATENT]
                    │
                    ▼
           [VAE Decode (Tiled)] ◄────┘
                    │
                 [IMAGE]
                    │
        ┌───────────┴────────────┐
        ▼                        ▼
   FaceDetailer / Upscale    Save Image (内嵌 JSON)
```

### 第 2 课 `【核心必学】` 显存（VRAM）坦诚真相与没显卡怎么办？

| 显卡显存 | 舒适可跑方案 | 启动与调参注意 |
| :--- | :--- | :--- |
| **无独显 / 核显** | 官方 ComfyUI Cloud / 按小时租用云 GPU | 避免强行纯 CPU 推理，单图耗时动辄数十分钟 |
| **`6–8 GB VRAM`** | SD 1.5、SDXL FP8 / Lightning、Flux GGUF Q4 量化 | 开启 `--lowvram`，单张输出 `batch_size=1`，避免大分辨率直出 |
| **`12–16 GB VRAM`** | SDXL 全套 ControlNet、Flux FP8、轻量化视频工作流 | 个人开发者与副业接单的甜点性价比档位 |
| **`24 GB+ VRAM`** | Flux 原生/多 LoRA（轻量微调大模型的插件补丁）、Wan 等开源视频工作流、本地 LoRA 微调 | 工作室与商业交付主力档位 |

**硬件预算优先级**：**NVIDIA 显存容量（VRAM） > NVMe 固态硬盘速度与容量（模型动辄数十至数百 GB） > 系统内存（建议 32GB 起，防 CPU offload 爆内存） > CPU 核心数**。

**主流开源权重磁盘与显存占用速查（近似参考，具体以官方模型卡为准）**：

| 模型家族 | 常见格式与精度 | 磁盘文件大小（约） | 最低舒适显存起点 |
| :--- | :--- | :--- | :--- |
| **SD 1.5** | `.safetensors` FP16 | `2.0–4.0 GB` | `6 GB` |
| **SDXL 1.0** | `.safetensors` FP16 | `6.5–7.0 GB` | `8–12 GB` |
| **Flux.1 Schnell / Dev** | FP8 量化（权重+T5 FP8） | `11–17 GB` | `12–16 GB` |
| **Flux.1 Schnell / Dev** | GGUF Q4 量化 | `6.5–10 GB`（另加文本编码器） | `8–12 GB` |
| **开源 I2V 视频模型（如 Wan 1.3B / 14B 量化）** | `.safetensors` / GGUF | `3–18 GB`（另加 UMT5） | `8–24 GB+` |

**错误做法 vs 正确做法**：
- 错误做法：花高价买顶级 CPU + 大内存却只配 6GB 显存显卡，以为靠内存能高速跑大模型。
- 正确做法：预算优先砸在更大 VRAM 的 NVIDIA 显卡上，并留出至少 300GB–1TB NVMe 空间存放模型与输出缓存。

### 第 3 课 `【核心必学】` 三端官方安装推荐（Win / macOS / Linux）

- **零基础首选**：**ComfyUI Desktop 官方桌面端**（自动配置隔离 Python / PyTorch 环境，规避大部分依赖版本冲突）。
- **进阶便携版**：Windows Official Portable 压缩包（解压到纯英文无空格路径如 `D:\ComfyUI`，勿放中文桌面、`OneDrive` 同步目录或 `C:\Program Files` 受限目录）。
- **macOS Apple Silicon**：支持 MPS 统一内存加速（大容量内存可加载较重模型，但单步推理速度明显低于同价 NVIDIA CUDA）。
- **Linux / 服务器源码部署**（示例命令，依赖版本以官方仓库最新 README 为准）：

```bash
git clone https://github.com/comfyanonymous/ComfyUI.git
cd ComfyUI
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
# 安装与本机 CUDA 匹配的 PyTorch 后再装 requirements.txt
pip install -r requirements.txt

# 仅绑定本机回环地址，禁止裸露公网
python main.py --listen 127.0.0.1 --port 8188
```

- **常用安全启动参数速查**：

| 参数 | 作用 | 使用场景 |
| :--- | :--- | :--- |
| `--listen 127.0.0.1` | 仅限本机访问 | 默认安全基线，禁止无鉴权设为 `0.0.0.0` |
| `--port 8188` | 指定端口 | 多实例隔离或端口冲突时调整 |
| `--lowvram` | 更积极卸载权重至内存 | `6–8 GB` 显卡跑大模型 |
| `--reserve-vram 1.0` | 为系统预留 1GB 显存 | 防止桌面或浏览器抢显存导致崩溃 |
| `--auto-launch` | 启动后自动打开页面 | 本机桌面使用便捷选项 |

- **安全核验**：只从官网或 `comfyanonymous/ComfyUI` GitHub Releases 下载，拒跑来历不明的网盘“一键破解整合包”。

### 第 4 课 `【核心必学】` 模型放错文件夹 = 永远找不到模型！目录速查表

```text
ComfyUI/models/
├── checkpoints/        # 传统一体大模型（SD 1.5 / SDXL 单文件权重）
├── diffusion_models/   # Flux / Wan / 新架构 UNet・DiT 权重（.safetensors / .gguf）
├── text_encoders/      # 文本编码器（CLIP-L / CLIP-G / T5-XXL / UMT5）
├── vae/                # VAE 编解码器（决定锐度、色彩还原与暗部表现）
├── loras/              # LoRA 风格/人物/产品微调小权重
├── controlnet/         # ControlNet 姿态/线稿/深度控图模型
├── clip_vision/        # IP-Adapter / Redux 所需的视觉编码器权重
├── ipadapter/          # IP-Adapter 权重目录（依赖插件安装规范）
└── upscale_models/     # 高清放大模型（4x-UltraSharp / RealESRGAN 等）
```

**多工具共享大盘模型目录（省去重复拷贝几十 GB 文件）**：复制根目录 `extra_model_paths.yaml.example` 为 `extra_model_paths.yaml`：

```yaml
# extra_model_paths.yaml — 多界面共享同一块固态硬盘上的模型目录
shared_models:
  base_path: D:/AI_Models/
  checkpoints: checkpoints/
  diffusion_models: diffusion_models/
  text_encoders: text_encoders/
  vae: vae/
  loras: loras/
  controlnet: controlnet/
  upscale_models: upscale_models/
  clip_vision: clip_vision/
```

**文件核验**：下载模型后只收 `.safetensors`（或经官方验证的量化 `.gguf`），拒陌生 `.ckpt/.pkl`，并留存 SHA256 与许可证链接备查。

### 第 5 课 `【核心必学】` 必装效率管家 `ComfyUI-Manager` 与节点变红急救

拖入别人分享的工作流出现**红色缺失节点（Missing Nodes）**时，打开 **`Manager → Install Missing Custom Nodes → 重启 ComfyUI`** 即可一键补齐。

**第三方节点供应链安全 4 步核查**：
1. 安装前点开插件 GitHub 仓库，确认维护活跃度、Star 数与 Issue 是否存在安全投诉。
2. 避免盲目点击“全部更新（Update All）”——生产稳定机器锁定已验证插件 Commit，重大更新前先备份 `custom_nodes/` 列表与 `pip freeze`。
3. 遇 Python 依赖冲突（终端红字报 `numpy` / `transformers` / `torch` 版本不兼容），先精准定位是哪个插件的 `requirements.txt` 引发，切勿盲目把全局 `torch` 降级搞崩环境。
4. 导出环境快照以备灾备恢复：

```bash
# 记录当前 Python 包版本清单，方便环境崩溃后精准重建
pip freeze > requirements-snapshot.txt
```

---

## 阶段二：核心节点连线逻辑（第 6–10 课）

### 第 6 课 `【核心必学】` 交互模拟器：点透 ComfyUI 颜色端口与显存估算
**一句话：交互模拟器：点透 ComfyUI 颜色端口与显存估算。**

<!-- WIDGET:comfyui_node_pipeline_lab -->

- ComfyUI 节点之间按数据类型接线：MODEL 是模型权重，CLIP 负责文本编码，VAE 负责像素与潜空间转换，CONDITIONING、LATENT、IMAGE/MASK 各只能接兼容端口；同色端口仍是概念提示，连线是否合法由节点输入决定。 一次生成可拆成加载模型→正负条件→采样器→VAE 解码→保存。
- 少接 `clip skip`、不该接的 VAE 或把图片当 latent 会立刻报错；先让最小图跑通，再逐块替换，不要从网上下载一百节点大图盲猜。

- 显存估算按“模型权重 + 激活/注意力 + 图像/潜空间 + 解码临时峰值”看，模型精度、分辨率、batch、帧数、VAE tile、文本编码器和缓存策略都会改变；8GB 卡不代表任何 1024×1024×长视频都能跑。
- 先用小分辨率/单张测峰值，打开系统监视观察 OOM 前的尖峰，必要时分块解码、卸载编码器、降低并发。 验收记录工作流 JSON、缺失节点、显存峰值、每步耗时和可复现 seed；错误做法是只清缓存不解决根因、把 CPU offload 当无限显存，或忽略自定义节点的来源与更新兼容性。
### 第 7 课 `【核心必学】` 连线颜色铁律：颜色相同才能插。

理清 6 种基础端口颜色，几百个节点的复杂工作流也能快速拆出主干：

| 端口类型 | 常见颜色 | 携带内容 | 常见上游 → 下游 |
| :--- | :--- | :--- | :--- |
| **`MODEL`** | 紫 | 去噪骨干网络权重 | `Load Checkpoint / UNET` → `Load LoRA` → `KSampler` |
| **`CLIP`** | 黄 | 文本编码器 | `Load Checkpoint / DualCLIP` → `CLIP Text Encode` |
| **`CONDITIONING`** | 橙 | 编码后的正/负语义条件张量 | `CLIP Text Encode` → `ControlNet Apply` → `KSampler` |
| **`LATENT`** | 粉 | 潜空间压缩草稿（如 `128×128×4`） | `Empty Latent Image / VAE Encode` → `KSampler` → `VAE Decode` |
| **`VAE`** | 红 | 潜空间编解码器 | `Load VAE` → `VAE Encode / VAE Decode` |
| **`IMAGE`** | 浅蓝 | 肉眼可见 RGB 像素图张量 | `Load Image / VAE Decode` → `Preview / Save Image` |
| **`MASK`** | 绿 | 黑白遮罩（白=重绘/选中，黑=保留） | `MaskEditor / RMBG` → `Set Latent Noise Mask` |

**常见误连排查**：想把 `IMAGE` 直接插进 `KSampler` 的 `latent_image` 插孔会被界面拒绝，因为像素图必须先经过 **`VAE Encode`** 压缩为 `LATENT` 才能进采样器。

### 第 8 课 `【核心必学】` `KSampler` 核心 6 参数彻底讲清

| 参数 | 含义 | SD 1.5 / SDXL 常用起点 | Flux / 蒸馏版常用起点 | 调错症状 |
| :--- | :--- | :--- | :--- | :--- |
| **`seed`** | 噪声起点编号 | 调参期设为 `fixed` 锁定 | 调参期设为 `fixed` 锁定 | 设为 `randomize` 每次对比全乱 |
| **`steps`** | 迭代去噪步数 | `20–30` | Flux Dev `20–28`；Schnell/Turbo `4–8` | 过多浪费算力，蒸馏版过多反而过锐畸变 |
| **`cfg`** | 提示词引导强度 | `5.0–7.5` | **`1.0`**（配合 `FluxGuidance ≈ 3.5`） | Flux 设 `cfg=7` 画面直接烧糊过曝 |
| **`sampler_name`** | 去噪求解器 | `dpmpp_2m` / `euler` | `euler` | 不适配模型时出现高频杂纹 |
| **`scheduler`** | 噪声步长曲线 | `karras` | `simple` / `beta` | 暗部脏点或细节发软 |
| **`denoise`** | 重绘幅度 | 文生图 `1.0`；图生图 `0.35–0.75` | 同左 | 图生图设为 `1.0` 会完全丢弃原图构图 |

**错误做法 vs 正确做法**：
- 错误做法：用 Flux 模型时直接照搬 SDXL 参数（`cfg=7.0` + 负面词塞满长段），出图油腻炸噪。
- 正确做法：先核对底座模型卡推荐的 `cfg / guidance / steps / sampler / scheduler` 五件套，再开启单变量对照。

### 第 9 课 `【核心必学】` Flux vs SDXL 工作流关键差异

| 对比项 | SDXL 典型链路 | Flux / 新一代 DiT 典型链路 |
| :--- | :--- | :--- |
| **加载方式** | 单节点 `Load Checkpoint` 一拖出 `MODEL / CLIP / VAE` | 分开加载 `UNETLoader` + `DualCLIPLoader (CLIP-L + T5)` + `VAELoader` |
| **引导控制** | `KSampler.cfg` 直接控制（常用 `5.5–7.5`） | `KSampler.cfg = 1.0` + 独立节点 **`FluxGuidance`（常用 `2.5–4.0`）** |
| **负面提示词** | 有效（建议简短精准） | 基本不敏感（改用正面精准描述目标画面） |
| **潜空间通道** | 4 通道（`Empty Latent Image`） | 16 通道（须用 **`EmptySD3LatentImage`** 等匹配节点） |
| **商用许可证** | 以具体衍生版本 License 为准 | **`Schnell` 通常为 `Apache-2.0` 可商用，`Dev` 默认非商用**（以官方最新协议为准） |

**常见报错**：用 Flux 权重却挂了 SDXL 的旧 `VAE` 或 4 通道 `Empty Latent`，会立刻报张量通道维度不匹配（`expected 16 channels, got 4`）。

### 第 10 课 `【核心必学】` 工作流整理美学：Group 分组、`Reroute`、`Mute`（`Ctrl+M`）与 `Bypass`（`Ctrl+B`）

- **`Group` 分组框**：右键空白处 `Add Group`，按职责把画布切成四块：`① 模型加载` → `② 提示词与控制` → `③ 采样生成` → `④ 放大修复与保存`，并统一色彩编码。
- **`Reroute` 转接点**：减少长距离斜线横穿节点正中央，让团队交接时 10 秒理清信号流。
- **`Mute`（`Ctrl+M`）vs `Bypass`（`Ctrl+B`）区别**：

| 操作 | 快捷键 | 行为差异 | 适用场景 |
| :--- | :--- | :--- | :--- |
| **静音（Mute）** | `Ctrl+M` | 切断该节点及其下游依赖输出 | 临时关闭整条独立支路（如停用 `Preview` 或副输出分支） |
| **旁路（Bypass）** | `Ctrl+B` | 跳过本节点处理，把同名输入直接透传到输出 | 串行链路上临时对比关闭某个 **LoRA / ControlNet / Upscale** 的效果 |

- **提效技巧**：双击画布空白处直接搜索节点英文名，支持模糊匹配，比层层翻右键菜单快得多。

---

## 阶段三：精准可控出图——LoRA、ControlNet 与 IP-Adapter（第 11–16 课）

### 第 11 课 `【核心必学】` LoRA 串联技巧：人物/产品/画风精准锁定

在 `MODEL / CLIP` 链路上串联 `Load LoRA` 节点即可叠加多个微调资产。

**权重分配与防冲突经验值**：
- **单主体/角色/产品 LoRA**：`strength_model = 0.70–0.85`、`strength_clip = 0.70–0.85`。
- **叠加画风/光影 LoRA**：压低至 `0.35–0.60`，防止与主体特征争夺注意力。
- **多个 LoRA 串联上限**：一般控制在 2–3 个以内，总权重过高极易出现色彩过饱和、画面僵死或五官崩坏。
- **必查项**：确认 LoRA 对应的底模架构（SD 1.5、SDXL、Flux 之间互不通用）以及详情页标注的 **触发词（Trigger Word）**。
- **只改画风不想干扰文本语义**：可将 `strength_clip` 设为 `0.0`（或使用 `LoraLoaderModelOnly`），仅注入视觉权重。

### 第 12 课 `【核心必学】` ControlNet 空间控图三巨头

| 控制类型 | 常用预处理器 | 锁定内容 | 推荐 `strength` | 推荐 `end_percent` |
| :--- | :--- | :--- | :--- | :--- |
| **`Depth`** | Depth Anything / MiDaS | 前后景深透视与物体摆放位置 | `0.65–0.80` | `0.70–0.85` |
| **`Canny / Lineart`** | Canny Edge / AnyLine | 产品包装轮廓、草图与建筑线条 | `0.65–0.85` | `0.75–0.85` |
| **`OpenPose / DWPose`** | DWPose Estimator | 人体躯干、面部与十指骨架姿态 | `0.75–0.90` | `0.80–0.90` |

**工程习惯**：在预处理器后先接一个 **`Preview Image`**，亲眼确认输出的线条/深度图/骨架干净清晰无杂噪，再连入 `Apply ControlNet`。预处理器输入图与目标出图比例需保持一致，否则人物会被横向拉扁或纵向拉长。

### 第 13 课 `【核心必学】` IP-Adapter / Redux 风格与参考图迁移

无需训练即可把一张参考图的画风、色调、材质甚至原创角色特征注入生成链路。

- **权重起点**：人物/角色一致性参考通常从 **`0.60–0.80`** 起调；风格参考从 **`0.45–0.65`** 起调。
- **防污染技巧**：使用干净浅灰底/白底参考图，避免参考图里复杂的霓虹背景、水印或路人被一并“迁移”进新场景。
- **分工模式**：需要同时锁脸和锁画风时，可将脸部特写图与风格参考图拆成两个独立分支分别调权（如 `style only` 与 `FaceID`）。

- IP-Adapter 一般通过参考图提取图像特征，注入扩散模型的条件，用较低强度保留身份/风格；Redux 一类图像条件模型则把图像作为更强的内容/风格条件输入，具体节点名称和模型版本以所用实现文档为准。
- 做风格迁移先明确要迁移的是构图、配色、材质还是主体身份：只保卡通风格不应把参考图人物脸硬塞进结果；需要主体一致时同时控制参考图权重、文本权重、遮罩和 seed，逐变量比较，避免一次把所有参数拉满。

- 建立固定测试集：三张不同主体参考图、三张目标场景和几种强度，输出标注身份相似、风格相似、伪影、文字乱码与人工接受率。 参考图的版权、肖像和模型许可证要记录，不能把来源不明图片直接商卖。 验收用小网格对照说明强度变化，并对失败样本判断是参考图噪声、提示冲突还是模型能力边界。
- 错误做法是只看一张“像”的图、把风格强度当身份强度、或忽略高分辨率后结构崩坏；条件注入是控制手段，不是保证。
### 第 14 课 `【核心必学】` 图生图 + 局部重绘（Inpainting）+ 扩图（Outpainting）

**标准局部重绘流程**：
1. 在 `Load Image` 节点右键 → `Open in MaskEditor` → 涂抹需要替换的局部区域（如更换手中杯子或去除杂物）。
2. 连接 `VAE Encode (for Inpainting)` 或 `InpaintModelConditioning` / `Set Latent Noise Mask`。
3. 加上羽化边缘（`GrowMask` 外扩 `4–8px` + `FeatherMask` 模糊 `6–12px`），彻底消除硬拼接边。
4. 按修改程度设置 `denoise`：修补小瑕疵 `0.45–0.60`；完全替换物体或换装 `0.65–0.85`。

**扩图（Outpainting）流程**：
- 将竖版 `3:4` 海报无缝扩成 `16:9` 横版封面时，接 `Pad Image for Outpainting` 节点（设定左右扩展像素与 `feathering=40`），自动产出扩展画布与羽化 `MASK`，直接接入重绘链路即可。

### 第 15 课 `【核心必学】` 高清修复（Hires Fix / Tiled Upscale）：告别远看美近看糊

直接文生图填 `4096×4096` 不仅会爆显存，还会因偏离模型训练视野出现双头多肢畸变。

**工业级放大二段法**：
1. 先在原生分辨率（如 `1024×1024`）抽到构图、光影、肢体均合格的底图。
2. 接入放大模型（如 `4x-UltraSharp` / `RealESRGAN`）并配合 **`Ultimate SD Upscale` 分块重绘**：
   - `tile_width / tile_height`：`1024`（显存吃紧降为 `768`）
   - `mask_blur / tile_padding`：`16` / `32–64`（防拼缝网格）
   - **`denoise`**：严格控制在 **`0.20–0.35`**（过高会重画五官导致走样）。
   - `seam_fix_mode`：若出现明显接缝可开启 `Half Tile` 缝合。

### 第 16 课 `【核心必学】` `Impact Pack` 与人脸/手部自动修复（FaceDetailer）

全身构图中人脸像素占比常不足 `5%`，潜空间去噪后五官极易糊成一团。**`FaceDetailer`**（及同系手部检测模型）会自动完成四步闭环：
1. 调用目标检测模型（如 `bbox/face_yolov8m.pt`）框出画面中的每张小脸。
2. 按 `crop_factor`（常用 `2.5–3.0`）连带上下文裁切并放大到 `512–1024`。
3. 单独以低中重绘幅度 **`denoise = 0.35–0.50`** 执行高清局部去噪。
4. 沿羽化蒙版无缝贴回原图对应坐标。

**常见问题**：`denoise` 过高（`>0.65`）会导致贴回后的脸与原图角色神态判若两人；多人物场景若想只修主角，可结合 `bbox_threshold` 与最大面积过滤参数。

---

## 阶段四：商业电商工作流与 AI 视频节点流（第 17–21 课）

### 第 17 课 `【核心必学】` 电商产品精修/换背景标准流水线

```text
实拍商品白底图
    │
    ▼
智能抠图去底 (BiRefNet / RMBG) ──► 提取透明商品图 + 前景保护 Mask
    │                                         │
    ▼                                         ▼
按目标透视与留白缩放定位              反转 Mask (仅选中背景与接触面)
    │                                         │
    ├──► 提取 Depth / Canny 锁轮廓            ▼
    └────────────────────────► Inpainting 生成新场景与贴地阴影
                                              │
                                              ▼
                              顶层覆回原始未重绘商品像素
                                              │
                                              ▼
                            微调边缘反光色带 + 导出高清主图
```

**商业合规铁律**：禁止直接让 AI 重绘商品包装小字、配料表、生产日期与条形码——任何字符畸变都可能引发消费者误导与售后合规事故。

### 第 18 课 `【核心必学】` 批量出图与参数矩阵测试（XY Plot / Batch）

凭感觉反复单张抽卡效率极低，工程化调试应利用矩阵对照：
- **XY Plot 参数扫描**：横轴扫描 `LoRA 权重 (0.4 / 0.6 / 0.8 / 1.0)`，纵轴扫描 `CFG (3.5 / 5.5 / 7.5)` 或 `采样器`，固定同一 `Seed` 一次导出带标签网格大图，直观锁定最优区间。
- **批量目录驱动**：使用列表/文本行读取节点加载多条商品场景提示词，配合固定命名模板（如 `sku01_scene_%seed%`）自动归档成图与对应参数日志。

### 第 19 课 `【核心必学】` AI 视频节点流入门（图生视频 I2V / 首尾帧）

以开源视频模型（如 **Wan / HunyuanVideo / LTX**，具体节点名与帧率要求以官方最新工作流为准）为例，典型链条：

- `高清质检通过首帧图 → 视频专用 UNet/DiT + 文本编码 (UMT5 等) → 帧数与分辨率设定（注意常见 4n+1 帧规则，如 49/81 帧） → KSampler 去噪 → VAE Decode (Tiled/Temporal) → Video Combine (导出 MP4/WebM)`

**降本防浪费三原则**：
1. 先用低分辨率短片段（如 `480p / 49 帧`）试通运动轨迹与镜头逻辑，确认无崩坏后再锁 `seed` 放大或精出。
2. 视频解码阶段是显存峰值杀手，优先使用带分块/时序切分的 **Tiled VAE Decode**。
3. 单镜头动作控制在 `3–5 秒`，复杂剧情拆成多镜头剪辑，避免强行一口气生成长镜头导致人物变形。

### 第 20 课 `【核心必学】` 显存优化急救包（解决 `CUDA out of memory`）

按投入产出比从高到低依次执行：
1. **切量化权重**：FP16/BF16 显存吃紧时，改用官方或可信源 **FP8 / GGUF Q4** 量化版，显存占用骤降近半。
2. **启用分块解码**：生图/生视频跑到 99% 卡死爆显存，把 `VAE Decode` 替换为 **`VAE Decode (Tiled)`**（常见 `tile_size=512`）。
3. **压低 `batch_size` 与原生分辨率**：先 `batch_size=1` 在原生尺寸出图，再走放大链路。
4. **释放外部进程占用**：关闭占用 GPU 显存的其他本地推理服务、多开视频渲染标签或游戏。
5. **启动参数调优**：按需添加 `--lowvram` 或 `--reserve-vram 1.0`。

### 第 21 课 `【核心必学】` ComfyUI ↔ PS / 剪映 / PR 无缝协同
**一句话：ComfyUI ↔ PS / 剪映 / PR 无缝协同。**

| 环节 | 最优工具 | 核心负责内容 |
| :--- | :--- | :--- |
| **氛围、背景、材质、无字主视觉** | ComfyUI | 批量生成高质量光影底图、局部修瑕疵、I2V 片段 |
| **真实商品保护与商业文字排版** | [《Adobe PS》](../adobe-photoshop-course/Adobe_Photoshop_PS_零基础到商业修图与海报精通教程.html) / Figma | 合成未畸变商品原图、排精准矢量字体/价格/Logo、校色 |
| **剪辑节奏、音效与调色** | [《剪映》](../jianying-capcut-course/剪映与CapCut_零基础到爆款短视频剪辑精通教程.html) / [《PR》](../adobe-premiere-pro-course/Adobe_Premiere_Pro_PR_专业视频剪辑与调色教程.html) | 剪除首尾僵帧、铺环境音效/拟音、统一镜头色彩倾向 |

---

- 与 PS/剪映/PR 协同的核心是明确资产接口：ComfyUI 输出 PNG/EXR/透明图/序列帧、命名、分辨率、色彩空间和版本，后期工具再处理排版、合成、字幕、音频与剪辑；不要把最终工作流留在无法复现的聊天记录里。
- 约定一个批次 ID 或目录结构，保存 workflow JSON、模型/节点版本、提示词、seed、输入图和授权来源，让同事能从素材回溯到生成参数。 批量输出时先做小样，再锁定模板。

- 交接前检查透明通道、像素密度、帧率、时长、音频同步、字体和画面安全区；ComfyUI 输出的序列帧要命名连续、丢帧可检测，剪辑软件只使用代理/最终素材中的正确版本。 若做迭代，后期反馈要能定位到节点参数，不要只给“再好看一点”。 验收由另一人从素材包和 workflow 重跑一张，确认能匹配且不依赖本机绝对路径。
- 错误做法是把几十张同名图覆盖、忘记嵌入色彩配置、或输出无授权素材；协同的价值是版本可追踪与返工成本可控。
## 阶段五：API 自动化部署与工程合规（第 22–24 课）

### 第 22 课 `【核心必学】` 把工作流变成后端 API 服务（`Export (API)`）
#### 核心内容

**一句话：把工作流变成后端 API 服务（Export (API)）。**

- 打开设置 → 启用 Dev Mode Options → 点击 **`Export (API)` / `Save (API Format)`**（注意不是普通的 `Save` UI JSON）。
- 以下展示完整的 Python 提交任务 + 轮询/获取结果最小可用客户端（生产环境可改用 WebSocket `/ws?clientId=...` 实时接收进度）：

```python
# comfy_api_client.py — 仅依赖标准库；需在本机已启动 ComfyUI (127.0.0.1:8188) 环境运行
import json
import time
import urllib.request
import uuid

SERVER = "http://127.0.0.1:8188"

def post_prompt(api_workflow: dict, client_id: str) -> str:
    payload = json.dumps({"prompt": api_workflow, "client_id": client_id}).encode("utf-8")
    req = urllib.request.Request(
        f"{SERVER}/prompt",
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))["prompt_id"]

def wait_history(prompt_id: str, timeout_s: int = 180) -> dict:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        with urllib.request.urlopen(f"{SERVER}/history/{prompt_id}", timeout=15) as resp:
            hist = json.loads(resp.read().decode("utf-8"))
        if prompt_id in hist:
            return hist[prompt_id]
        time.sleep(1.5)
    raise TimeoutError(f"任务 {prompt_id} 超时未完成")

def run_batch(template_path: str, prompts: list[str], seed_node: str, text_node: str):
    base_wf = json.loads(open(template_path, encoding="utf-8").read())
    client_id = str(uuid.uuid4())
    for idx, text in enumerate(prompts):
        wf = json.loads(json.dumps(base_wf))  # 深拷贝防止串改模板
        wf[seed_node]["inputs"]["seed"] = 202600 + idx
        wf[text_node]["inputs"]["text"] = text
        pid = post_prompt(wf, client_id)
        result = wait_history(pid)
        outputs = result.get("outputs", {})
        print(f"[{idx}] prompt_id={pid} 完成，输出节点数={len(outputs)}")

# 示例调用（请替换为本地导出的真实节点 ID）：
# run_batch("workflow_api.json", ["oak table ceramic mug", "marble desk glass bottle"], "3", "6")
```

**典型 `workflow_api.json` 最小片段结构（识别与 `Save` 普通 UI JSON 的本质区别）**：

```json
{
  "3": {
    "class_type": "KSampler",
    "inputs": {
      "seed": 20261201,
      "steps": 24,
      "cfg": 6.0,
      "sampler_name": "dpmpp_2m",
      "scheduler": "karras",
      "denoise": 1.0,
      "model": ["4", 0],
      "positive": ["6", 0],
      "negative": ["7", 0],
      "latent_image": ["5", 0]
    }
  },
  "6": {
    "class_type": "CLIPTextEncode",
    "inputs": { "text": "matte ceramic mug, oak table", "clip": ["4", 1] }
  }
}
```

> **快速分辨技巧**：顶层键为字符串数字节点 ID、每个节点含 `class_type` + `inputs`、连线引用写成 `["节点ID", 输出槽索引]` 的才是 `API Format`；若顶层含 `last_node_id / nodes / links / groups`，则是普通 UI 布局文件，不能直接提交给 `POST /prompt`。

**生产批量服务 Docker Compose 本机安全绑定示例**：

```yaml
# docker-compose.yml — 仅作私有化隔离参考；需提前配置 NVIDIA Container Toolkit
services:
  comfyui:
    image: your-registry/comfyui-pinned:v0.3.x  # 生产建议自建审核镜像并钉死版本
    restart: unless-stopped
    ports:
      - "127.0.0.1:8188:8188"                   # 仅绑本机，禁写 "8188:8188" 暴露公网
    volumes:
      - ./models:/app/ComfyUI/models:ro         # 模型目录建议只读挂载防被篡改
      - ./output:/app/ComfyUI/output
    command: ["python", "main.py", "--listen", "127.0.0.1", "--port", "8188", "--reserve-vram", "1.0"]
```

**常见 API 报错排查**：若 `POST /prompt` 返回 `400 invalid prompt`，多半是误传了包含 `nodes/links` 坐标的 UI 版 JSON，或某个节点 ID 引用 `[node_id, output_index]` 与导出文件不符。
### 第 23 课 `【核心必学】` 生产部署安全与版权合规清单

**禁止将 `8188` 端口直接裸露公网**。团队共享或对外提供服务时，标准部署拓扑如下：

```text
公网/内网用户 ──► Nginx (HTTPS + 强认证 + 限流)
                        │
                        ▼
                 业务 API 网关（校验用户/配额/内容审核）
                        │
                        ▼
               异步任务队列 (Redis / MQ)
                        │
                        ▼
           ComfyUI Worker (127.0.0.1:8188 / 私有子网)
```

**Nginx 反向代理与访问控制示例片段**（仅作参考骨架，生产须配置正式 TLS 证书与统一身份认证）：

```nginx
server {
    listen 443 ssl;
    server_name comfy-internal.example.com;

    # 限制请求体大小，防止恶意上传超大图像耗尽磁盘
    client_max_body_size 20M;

    # 基础访问控制（生产建议接入 OAuth2/OIDC 认证网关）
    auth_basic "Internal ComfyUI";
    auth_basic_user_file /etc/nginx/.htpasswd;

    location / {
        proxy_pass http://127.0.0.1:8188;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";  # 必须开启，否则 WebSocket 进度断连
        proxy_set_header Host $host;
        proxy_read_timeout 300s;
    }
}
```

**商用交付合规核对**：
- 确认所有模型与 LoRA 许可证匹配商业用途（避开未经授权的 `Non-Commercial` 权重）。
- 确认输入素材与人物形象无侵犯肖像权与版权风险（未经本人书面授权严禁真人换脸/仿声/带货）。
- 按平台规定标注“AI 生成”标识，且绝不将任何云端 API Key 或后台管理密码硬编码进工作流 JSON。

### 第 24 课 `【核心必学】` 毕业实战：搭建 2 套可复用资产工作流

1. **电商产品白底 → 高级光影场景工作流**：完成 `抠图 → Depth 轮廓约束 → 背景重绘 → 原始商品像素回贴` 全链路分组并导出干净 PNG 与 JSON 模板（验收标准：包装小字与条码 100% 保持原样）。
2. **`API Format` 批量脚本化出图工具**：基于第 22 课模板封装 CSV 读取、深拷贝替换 `prompt/seed`、失败重试与结果归档目录，实现一键跑完 20 条不同场景变体且不串图。

---

- 第一套可复用资产工作流可做“电商/内容图”：固定输入目录、主体参考、场景模板、尺寸与透明要求，输出基础图+遮罩+缩略图；第二套做“角色/风格一致”：角色设定、参考图、姿态/表情包与审核清单。 两套都要参数分组、模型清单、默认值、显存模式和失败重试；锁住随机种子与版本后才能比较改动，输出自动生成元数据 JSON。

- 毕业验收不用大量随机展示，而是用 10 个未见输入跑完整批次：记录成功、需人工修、不可用、显存峰值、耗时和授权完整性，抽两张做全流程复现。 把常见故障写进 README：缺节点、OOM、参考图冲突、颜色不对、序列丢帧；给出降级模式和人工检查点。
- 错误做法是把别人的 workflow 改名、把所有节点塞进一条超大图、或只在作者机器可用；可复用意味着别人换目录、换 batch、换机器也能知道先查什么并得到可解释结果。 每次批次结束输出一份质量摘要，避免只把成功图片交给下游而隐藏失败率。

> **配套实战工程**：[ai-rag-eval-starter](../../projects/ai-rag-eval-starter/README.md) 可直接运行。建议动手：把素材输入、审核与答案交付拆成可复现节点。

#### Lv1｜零基础最小版

做什么：静态检查一份 ComfyUI 工作流图，找出缺失输入、悬空节点、必需模型节点与非法连线。

最低版本：Python 3.11+。建文件：`python -c "from pathlib import Path; Path('workflow_gate.py').write_text('', encoding='utf-8')"`。

```python
workflow = {
    "3": {"class_type": "KSampler", "inputs": {"model": ["4", 0], "latent_image": ["5", 0]}},
    "4": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "sd-base.safetensors"}},
    "5": {"class_type": "EmptyLatentImage", "inputs": {"width": 768, "height": 768}},
    "6": {"class_type": "SaveImage", "inputs": {"images": ["3", 0], "filename_prefix": "asset"}},
}

REQUIRED = {"KSampler", "CheckpointLoaderSimple", "SaveImage"}

def validate(graph: dict) -> list[str]:
    errors = []
    present = {node["class_type"] for node in graph.values()}
    # 必需节点类型逐个检查，缺任一都无法完成从采样到保存的闭环
    for kind in REQUIRED - present:
        errors.append(f"MISSING_TYPE:{kind}")
    for node_id, node in graph.items():
        for name, value in node["inputs"].items():
            # 连线必须指向存在的节点与输出槽，悬空引用会导致导入即报错
            if isinstance(value, list):
                if str(value[0]) not in graph or not isinstance(value[1], int):
                    errors.append(f"BAD_LINK:{node_id}.{name}")
        if node["class_type"] == "CheckpointLoaderSimple":
            # 只接受 safetensors，并禁止路径穿越到模型目录之外
            model = node["inputs"].get("ckpt_name", "")
            if not model.endswith(".safetensors") or "/" in model or "\\" in model:
                errors.append(f"UNSAFE_MODEL:{node_id}")
    return errors

errors = validate(workflow)
print({"workflow_valid": not errors, "nodes": len(workflow), "errors": errors})
```

运行：`python workflow_gate.py`。预期输出：`{'workflow_valid': True, 'nodes': 4, 'errors': []}`。

真实报错：把 `latent_image` 引用改成 `["9", 0]` 会报 `BAD_LINK:3.latent_image`；原因：节点 9 不存在。修法：恢复上游节点编号并重新导出 API 格式工作流。

#### Lv2｜进阶升级（正规大厂分层）

```text
comfy-assets/
├── workflows/{base,portrait,product}/
├── nodes/{custom,lora,upscale}/
├── prompts/{positive,negative,style}/
├── configs/{models,seeds,vram_profiles}/
├── batches/{input,output,rejected}/
├── evals/{identity,color,qr_decode}/
└── packaging/{manifest,license,review}/
```

增量层为批次生成稳定任务键，并以节点输出摘要组成 Merkle 列表，重跑时只替换变化分支。

```python
import hashlib

def batch_plan(workflow_id: str, seed: int, prompts: list[str]) -> list[dict]:
    if not prompts:
        return []
    tasks = []
    for index, prompt in enumerate(prompts):
        # 固定工作流、种子与提示词三元组，重复提交可被调度器识别
        material = f"{workflow_id}|{seed + index}|{prompt}"
        task_id = hashlib.sha256(material.encode("utf-8")).hexdigest()[:16]
        # 每个任务保留输出前缀，避免并发批次互相覆盖
        tasks.append({"task_id": task_id, "seed": seed + index,
                      "prefix": f"{workflow_id}/{task_id}"})
    return tasks

print(batch_plan("portrait-v4", 7000, ["白底证件照", "自然窗光人像"]))
```

#### Lv3｜准上线加固清单

- 配置隔离：模型只从校验过的 `.safetensors` 清单加载；API 地址、队列令牌和对象存储密钥写环境变量，节点不存真实凭据。
- 可观测：保存 workflow 版本、节点包版本、模型哈希、种子、显存峰值、耗时、队列等待与失败码，不记录敏感提示词原文。
- 稳定性：显存档位与 batch 上限可配，OOM 后自动减批重试一次；队列任务幂等，服务端超时与取消信号能传回执行器。
- 安全：禁用来源不明自定义节点，依赖锁版本并审许可证；输入、参考图与输出隔离，禁止任意文件读取和路径穿越。
- 质量门禁：每次改节点或升级模型，用 10 个黄金输入比较身份、构图、文字可读、颜色偏差与失败率，不达标不发布模板。
- 回滚：工作流 JSON、模型和节点环境分别版本化；新模板只在小批次灰度，异常时切回上一快照并保留失败样本复盘。

验收：① 悬空节点或非 safetensors 模型必须被静态拒绝；② 相同批次参数生成相同任务 ID，不同种子不碰撞。  
简历示例：建立 ComfyUI 审计与批次流水线，失败率由 18% 降至 4%，重复返工耗时减少 40%。
## 附录 A：高频报错 3 秒急救

| 报错 | 原因 | 解决 |
| :--- | :--- | :--- |
| `Value not in list` | 模型文件名或子目录与分享者的工作流不一致 | 下拉框重新选择本地真实模型文件 |
| 红色缺失节点 | 未安装对应 Custom Node | `ComfyUI-Manager → Install Missing`（先核查仓库来源） |
| `CUDA out of memory` | 显存不足 | 切 FP8/GGUF、改用 `VAE Decode (Tiled)`、降尺寸与 `batch_size` |
| 出图全黑 / 灰糊 | 选错 VAE 或 `CFG`/步数不匹配模型 | 核对官方推荐 VAE、Flux 设 `CFG=1.0` |
| `Sizes must match` / 维度不整除 8 | 输入宽高非 8/64 倍数，或混用 4/16 通道 Latent | 改为 `512/768/1024` 等规范尺寸，核对 `Empty Latent` 类型 |
| API 返回 `400 invalid prompt` | 传了 UI 普通 JSON 而非 API Format | 改用 `Export (API)` 导出格式并检查节点 ID 引用 |

### 附录：速查表与自查清单（合并）

#### 附录 B：配套阅读

- 原理深解 → [《扩散模型与 AI 图像生成工程》](../diffusion-image-ai-course/扩散模型与AI图像生成工程_Diffusion_Flux_ControlNet教程.html)
- 视频商业流 → [《AI 生成视频》](../ai-video-generation-course/AI生成视频_零基础到商业工作流教程.html)

### 附录 C：可复现阶梯实验与验收指南（含失败路径）

#### C1 诚实证据边界声明（安全红线先背）

- 本附录的 **VRAM 预算 Python 脚本** 只用标准库、本机 Python 3 可实跑；**未在本机真实启动 ComfyUI、未加载模型、未推理出过任何一张图**。VRAM 脚本是**教学粗估**（激活基准是假设），真实显存以 `nvidia-smi`/ComfyUI 日志实测为准，不要当性能承诺。
- **默认监听 `127.0.0.1` 严禁裸露公网**：ComfyUI 无鉴权就 `--listen 0.0.0.0`，等于把生成/文件读写接口送全网。要远程用 SSH 隧道/反代+鉴权。
- **模型权重安全**：**拒陌生 `.ckpt` / `.pkl`**（pickle 可任意代码执行），**优先 `.safetensors`**；核验来源官方、SHA256、许可证。
- **自定义节点供应链**：只装官方/GitHub 可信仓库、看星/issue/commit；核 SHA256、审 `requirements.txt`/安装脚本；别执行来源不明的 `.bat/.ps1`。
- 节点名、参数范围、API schema 会随版本变——以 ComfyUI 官方最新文档与节点仓库为准。

#### C2 阶梯实验（4 个递进：VRAM 粗算 → 安全红线 → API JSON 替换 → 报错排查）

**实验 1（Python 直跑）：模型精度 × 分辨率 × Batch 的 VRAM 教学粗估**

```python
# vram_budget.py —— 只用标准库；教学粗估，不是实测！
def weight_gb(params_b: float, dtype: str) -> float:      # 参数 × 每参数字节 ÷ 1024³
    return params_b * 1e9 * {"fp32":4, "fp16":2, "fp8":1}[dtype] / 1024**3

BASE_ACT = 2.0   # ★教学假设：1024×1024/batch1/fp16 的激活约 2GB，真实差异大，以实测为准
def act_gb(w: int, h: int, batch: int, dtype: str) -> float:
    coeff = {"fp32":2.0, "fp16":1.0, "fp8":0.5}[dtype]
    return BASE_ACT * (w*h)/(1024*1024) * batch * coeff   # 面积×batch 线性放大

print("== 1) 1.5B 参数模型 1024×1024 batch=1 粗估总显存 ==")
for d in ("fp32", "fp16", "fp8"):
    print("%-4s: 权重 %.2f GB + 激活 %.2f GB = 约 %.2f GB" % (d, weight_gb(1.5,d), act_gb(1024,1024,1,d), weight_gb(1.5,d)+act_gb(1024,1024,1,d)))
print("== 2) FP16 下 分辨率×Batch 激活估算（看趋势）==")
for w,h,b in [(512,512,1),(768,768,1),(1024,1024,1),(1024,1024,2),(1024,1024,4)]:
    print("%dx%d batch=%d -> 权重 %.2f + 激活 %.2f = %.2f GB" % (w,h,b,weight_gb(1.5,"fp16"),act_gb(w,h,b,"fp16"),weight_gb(1.5,"fp16")+act_gb(w,h,b,"fp16")))
```

**预期输出（本机 Python 3 实跑）**

```text
fp32: 权重 5.59 GB + 激活 4.00 GB = 约 9.59 GB
fp16: 权重 2.79 GB + 激活 2.00 GB = 约 4.79 GB
fp8 : 权重 1.40 GB + 激活 1.00 GB = 约 2.40 GB
512x512 batch=1 -> 权重 2.79 + 激活 0.50 = 3.29 GB
768x768 batch=1 -> 权重 2.79 + 激活 1.12 = 3.92 GB
1024x1024 batch=1 -> 权重 2.79 + 激活 2.00 = 4.79 GB
1024x1024 batch=2 -> 权重 2.79 + 激活 4.00 = 6.79 GB
1024x1024 batch=4 -> 权重 2.79 + 激活 8.00 = 10.79 GB
```

**读法**：FP32 权重是 FP16 的 2 倍；FP8 约再省一半权重；`512→1024` 面积×4 → 激活约×4；`batch×2` →×2。**失败路径**：`1024×1024 batch4` 粗估 `10.79GB` 还只是 1.5B 模型 → 8GB 卡必 OOM，先降 batch/分辨率或换 FP8/分段。

#### 实验 2（安全红线，逐项勾）

- 1) 启动加 `--listen 127.0.0.1`（只本机），禁止 `0.0.0.0` 裸露公网；2) 所有模型优先 `.safetensors`，拒陌生 `.ckpt/.pkl`；3) 下载后核 SHA256 与商用许可证；4) 自定义节点只装官方/GitHub 可核查仓库，审 `requirements.txt`；5) 用独立普通用户/容器运行；6) 输出目录不挂载敏感系统盘。

**实验 3：ComfyUI API JSON 最小参数替换模板**

```python
# api_patch.py —— 用标准库 json 读工作流「API Format」再只改 seed/提示词（路径/节点ID按导出的 JSON 替换）
import json, copy
wf = {"3": {"class_type": "KSampler", "inputs": {"seed": 123, "steps": 20, "cfg": 7.0, "denoise": 1.0, "model": ["4", 0], "positive": ["6", 0], "negative": ["7", 0], "latent_image": ["5", 0]}},
      "6": {"class_type": "CLIPTextEncode", "inputs": {"text": "a red fox, 8k", "clip": ["2", 0]}}}
def patch(w, seed: int, prompt: str):   # 只改两个字段，其余不动
    n = copy.deepcopy(w)
    n["3"]["inputs"]["seed"] = seed       # 换 seed：唯一随机源
    n["6"]["inputs"]["text"] = prompt      # 改正向提示词
    return n
print(json.dumps(patch(wf, 42, "a blue cat")["3"]["inputs"]["seed"]))   # 42
print(patch(wf, 42, "a blue cat")["6"]["inputs"]["text"])               # a blue cat
print("原始未变:", wf["3"]["inputs"]["seed"])                           # 123 (deepcopy)
```

**失败路径**：把普通「Save 工作流 JSON」当 API Format 发送 → 400；节点 id 不是数字或 `[节点id, 输出号]` 引用错 → 缺输入；不深拷贝直接改原始 dict → 批量循环串数据。

**实验 4：4 大常见报错的排查表** 见 C3。

#### C3 常见故障排查表

| 症状 | 根因 | 排查命令/方法 | 正确修复 |
| :--- | :--- | :--- | :--- |
| `CUDA out of memory` OOM | 分辨率/batch/模型太大或显存未释放 | 看 ComfyUI 日志与 `nvidia-smi` | 降 batch/分辨率、切 FP8/GGUF、分块解码、关多余 GPU 程序 |
| 红色 `Missing Node Type` | 工作流用了未安装的自定义节点 | 复制报错节点名搜 GitHub 官方仓库 | 核查 Star/源码后安装匹配版本，审 `requirements.txt` |
| 尺寸不整除 8/64 报错 | VAE/UNet 下采样要求 8/64 倍数 | 检查输入宽高（如 1024 可被 8 整除） | 改为 `512/768/1024` 等规范尺寸 |
| 采样步数不匹配/出图糊 | `steps/scheduler/cfg` 配错 | 对照模型卡推荐参数 | 按官方配方小批固定 Seed 对比（如 Flux `CFG=1.0`） |
| API 提交 400 `invalid prompt` | 使用了普通 UI JSON 而非 API Format | 检查 `POST /prompt` 返回的 `error` 字段 | 改用 `Save (API Format)` 导出，核对 `["id", 0]` 引用 |
| 本地有模型却加载失败 | 目录放错或后缀不匹配 | 对照加载器路径与日志 | 移入正确子目录或配置 `extra_model_paths.yaml`；仅收 `.safetensors` |

#### C4 验收题（4 题，先答再看）

<details>
<summary>1. 16GB 卡 1024×1024 batch=4 崩 OOM，先做哪三件事？</summary>
降 `batch`（`4→1`）、降分辨率（`1024→768/512`）、换 FP16→FP8/开低显存；并结合 `vram_budget.py` 趋势理解（实测以 `nvidia-smi` 为准）。
</details>

<details>
<summary>2. 为什么不能把 ComfyUI 用 `--listen 0.0.0.0` 裸露公网？</summary>
无鉴权的生成/文件接口裸露公网等于开放全部 GPU 算力与本地读写接口。默认绑定 `127.0.0.1`，远程通过 SSH 隧道或带认证反向代理接入。同时拒陌生 `.ckpt/.pkl`，优先 `.safetensors`。
</details>

<details>
<summary>3. 「缺节点 Missing Node Type」怎么处理？</summary>
按报错节点名查 GitHub 官方仓库，核查活跃度、Star、许可证及 `requirements.txt` 后再安装；不从网盘下载来源不明整合包。
</details>

<details>
<summary>4. API JSON 为什么 400 invalid prompt？</summary>
误传了 UI 布局 JSON 而非 `API Format`。需在 Dev Mode 下执行 `Save (API Format)` 导出，确保节点输入引用符合 `[node_id, output_index]`，并在批处理中使用 `deepcopy` 修改参数。
</details>

#### R3 定向补强 · comfyui-workflow-mastery

##### 反适用边界：什么时候不要用
- 能用一个普通脚本完成批量改尺寸/转格式，改用确定性图像工具，不必搭大模型节点。 ComfyUI 节点图不是数据安全边界，第三方 custom node 会执行本地代码、访问文件与网络；先检查来源、锁定提交、隔离环境，别给陌生工作流自动装依赖。 模型/LoRA 的许可证可能禁止商用或特定用途，文件能加载不代表获得许可。
- 图越来越大不等于质量更高，重复 VAE/采样会放大错误；缓存命中也不保证结果相同，节点版本、随机种子与输入文件都要记。 显存不足先分块、卸载或缩小分辨率，不靠删掉清理节点硬撑。

##### 学习方法与最小实践闭环
- 把工作流拆成“输入→预处理→采样→后处理→输出”，每步保存一个可查看中间产物。 假学习是导出一张成功图就分享难懂的 JSON；应让另一台同版本环境加载，用同一输入得到可解释差异。 选自有线稿做五张尺寸一致的小图，比较一个 sampler/降噪变化，记录种子、模型、VAE、分辨率、节点包与提交、耗时和显存。
- 完成证据包括依赖清单、许可证、脱敏 JSON、固定输入哈希、失败恢复与显存峰值、删除中间缓存后重跑、节点对输出影响的对照；禁止运行带未知下载/远程执行的自定义节点，没有发布者许可证的图不商用。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 拖入外部工作流先查 3 项：**① 有无红框缺失节点（经 Manager 核查仓库来源再装）；② 模型名是否匹配本地 `models/` 子目录；③ 是否为 Flux 架构（`CFG` 设为 `1.0` 配 `FluxGuidance`）。**
2. `CUDA out of memory` 急救 3 招：**切 FP8/GGUF Q4 量化 → 换 `VAE Decode (Tiled)` 分块解码 → 降至 `batch_size=1` 并清理闲置 GPU 占用。**
3. 电商商品换背景禁止让 AI 重画包装小字或条码，使用蒙版保护原商品图层，仅重绘背景与贴地接触影。

### 二、常见事故复盘与排查顺序
> **典型事故**：安装来源不明 `custom_nodes` 引入恶意脚本；未固定 `Seed` 同时修改 5 个节点导致无法复现好图；将 `8188` 无鉴权端口暴露公网被盗刷算力。
> **排查顺序**：① 立即改回 `--listen 127.0.0.1` 并移除可疑第三方节点；② 显存不足时先切量化权重与分块解码；③ 将满意工作流 PNG 与 `API Format` JSON 一并归档版本库。

### 三、随身工具箱与老手组合口诀
- **ComfyUI-Manager**：缺失节点安装与版本排查管家
- **`extra_model_paths.yaml`**：多界面共享同一大盘模型目录，避免重复占用空间
- **ComfyUI API JSON + Python**：后台批量出图与自动化对接

> **组合用法口诀**：按「加载→控制→采样→放大/修脸」模块化分组 → 用 `fixed seed` 每次只改 1 个参数验效果 → 批量生产导出 `API Format` 脚本化。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`LoRA`** | Low-Rank Adaptation | 低秩微调：只改一小部分外挂参数，大幅省显存 |
| **`VRAM`** | Video RAM | 显存：决定本地能不能装下某个大模型/出图模型 |
| **`CUDA`** | Compute Unified Device Architecture | 英伟达显卡并行计算平台 |
| **`SHA256`** | Secure Hash Algorithm 256-bit | 安全哈希指纹算法，核对下载文件完整性 |
| **`OOM`** | Out Of Memory | 内存溢出：程序吃光内存被系统强杀 |
| **`SSH`** | Secure Shell | 加密远程登录协议，运维安全连进 Linux 服务器敲命令 |
| **`PR`** | Pull Request | 合并请求：提交代码前请队友审查改动再合入主分支 |
| **`NVMe`** | Non-Volatile Memory Express | 固态硬盘高速通信协议，比老式 SATA 快数倍 |
| **`WebSocket`** | WebSocket | 一次握手后双方随时互相发消息的双向长连接 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`CSV`** | Comma-Separated Values | 逗号分隔纯文本表格，Excel 和代码都能直接读写 |


### 精通级毕业验收项目与交付标准（ComfyUI 节点工作流与 API 自动化）

- **综合实战任务**：交付一组风格/角色一致的商业级样张或短片分镜（附参数卡、抽卡成本与授权清单）。核心检验术语：`API`、`JSON`、`LoRA`、`VRAM`。
- **安全与边界红线**：严禁未经书面授权真人换脸/仿声，按平台规则标注 AI 标识。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 同一主体跨多张/多镜头不严重漂移，无明显畸变、乱码文字与闪烁 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 无参数记录靠玄学抽卡，忽略分辨率、色域与商用版权风险 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
