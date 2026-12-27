# ComfyUI 零基础到商业节点工作流与 API 自动化实战

> **官方下载与权威文档直链**（适配基线：`ComfyUI Desktop / Portable · Flux / SDXL · Wan/Video` · 核验 `2026-12`）：[ComfyUI 官网](https://www.comfy.org/) · [ComfyUI 官方文档](https://docs.comfy.org/) · [ComfyUI GitHub](https://github.com/comfyanonymous/ComfyUI) · [ComfyUI-Manager](https://github.com/ltdrdata/ComfyUI-Manager) · [Hugging Face 模型库](https://huggingface.co/)
> *⚠️ **安全红线**：模型优先只下载 **`.safetensors`** 格式，**严禁运行来历不明的 `.ckpt` / `.pkl`（可执行恶意代码！）**；安装陌生第三方 Custom Node 等于运行别人 Python 脚本，务必核查开源仓库；默认端口 `8188` 无登录鉴权，**禁止加 `--listen 0.0.0.0` 直接裸奔到公网！***

> **前置知识与本课定位**：零基础友好（若想深挖去噪与扩散数学原理，可配合 [《扩散模型与 AI 图像生成工程》](../diffusion-image-ai-course/扩散模型与AI图像生成工程_Diffusion_Flux_ControlNet教程.html)）。比起点黑盒按钮，**ComfyUI 是目前开源 AI 图像/视频工业化生产的绝对标准**——省显存、极速、每张成图自带完整 JSON 工作流可复现，还能直接暴露 API 接进你的软件产品！

## 阶段一：硬件选型、安装与模型目录真相（第 1–5 课）

### 第 1 课 `【核心必学】` 为什么专业工作室全转去 ComfyUI 了？
- **极致控显存**：8GB 显卡也能靠量化与 offload 跑通大模型；
- **完全透明可复现**：每一张 ComfyUI 导出的 PNG 图片里都**内置了完整节点 JSON**——别人发你一张图，拖进画布一秒还原全套参数！
- **无痛接视频/自动化**：文生图、图生视频、批处理换背景、接入后端 API 一套全通。

### 第 2 课 `【核心必学】` 显存（VRAM）坦诚真相与没显卡怎么办？
| 显卡显存 | 舒适可跑方案 | 避坑提醒 |
| :--- | :--- | :--- |
| **无独显 / 核显** | **官方 ComfyUI Cloud / 按小时租云 GPU** | 别强行 CPU 跑，一张图要 20 分钟！ |
| **`6–8 GB VRAM`** | SD 1.5、SDXL FP8 / Lightning、Flux GGUF Q4 量化 | 必开 `--lowvram`，少开超高分辨率 |
| **`12–16 GB VRAM`** | SDXL 全套 ControlNet、Flux FP8、轻量化视频模型 | 个人玩家**最甜点性价比档位！** |
| **`24 GB+ VRAM`** | Flux 原生/多 LoRA、Wan/开源视频工作流、本地微调 | 工作室/商用主力档 |

### 第 3 课 `【核心必学】` 三端官方安装推荐（Win / macOS / Linux）
- **零基础首选**：**ComfyUI Desktop 官方桌面端**（自动配 Python / PyTorch，省掉 90% 报错！）；
- **老玩家便携版**：Windows Official Portable 压缩包（解压到**纯英文无空格路径**如 `D:\ComfyUI`，别放桌面或 `C:\Program Files`！）；
- **macOS Apple Silicon**：支持 MPS 加速（统一内存大，但速度慢于同价 NVIDIA CUDA）。

### 第 4 课 `【核心必学】` **模型放错文件夹 = 永远找不到模型！** 目录速查表
```text
ComfyUI/models/
├── checkpoints/        # 传统一体大模型（SD1.5 / SDXL）
├── diffusion_models/   # Flux / Wan / 新架构 UNet・DiT 权重（常放 .safetensors/.gguf）
├── text_encoders/      # 文本编码器（CLIP / T5 / UMT5）
├── vae/                # VAE 编解码器（管清晰度与色彩！）
├── loras/              # LoRA 风格/人物/产品微调小模型
├── controlnet/         # ControlNet 姿态/线稿/深度控图模型
└── upscale_models/     # 高清放大模型（4x-UltraSharp 等）
```
**秘籍**：多套界面共用一套模型？改根目录 `extra_model_paths.yaml` 指向同一个大盘目录，立省 100GB 固态空间！

### 第 5 课 `【核心必学】` 必装效率管家 **`ComfyUI-Manager`** 与节点变红急救
装完 Manager 后，拖入别人工作流出现 **红色缺失节点（Missing Nodes）** 时，只需点 **`Manager → Install Missing Custom Nodes → 重启`**（装前看一眼仓库名和来源可信度！）。

## 阶段二：彻底吃透核心节点连线逻辑（第 6–10 课）

### 第 6 课 `【核心必学】` 交互模拟器：点透 ComfyUI 颜色端口与显存估算
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `comfyui_node_pipeline_lab`。

### 第 7 课 `【核心必学】` **连线颜色铁律**：颜色相同才能插！
记住这 6 种核心线缆类型，看任何几百个节点的“蜘蛛网”都能 10 秒理清主干：
- **`MODEL`**（紫）：模型骨架权重；
- **`CLIP`**（黄）：语言理解大脑（把文字翻译成 `CONDITIONING` 橙色条件！）；
- **`LATENT`**（粉）：**潜空间“压缩草稿纸”**（`512×512` 图片被压成 `64×64` 噪声画布省百倍算力！）；
- **`VAE`**（红）：把潜空间草稿“显影”还原成肉眼可见 **`IMAGE`**（浅蓝像素图）！

### 第 8 课 `【核心必学】` `KSampler` 核心 6 参数彻底讲清（别瞎拧！）
- **`seed`（种子）**：固定它 = 锁住构图微调提示词；随机 = 抽盲盒。
- **`steps`（步数）**：常规 `20–30` 步；Turbo/Lightning/Schnell 只需 `4–8` 步（步数太多反而糊或炸！）。
- **`cfg`（引导系数）**：SD1.5/SDXL 常用 `5–8`；**Flux 常用 `CFG = 1.0`**（靠 `FluxGuidance ≈ 3.5` 控制！设成 7 画面直接烧糊！）。
- **`sampler_name` / `scheduler`**：稳妥万能组合 `euler` + `simple`（Flux）或 `dpmpp_2m` + `karras`（SDXL）。
- **`denoise`（重绘幅度）**：文生图必须 **`1.0`**；图生图/局部重绘常用 **`0.35–0.75`**！

### 第 9 课 `【核心必学】` Flux vs SDXL 工作流关键差异（新手踩坑第 1 名！）
- **SDXL**：单 `Load Checkpoint` 一拖出 `MODEL / CLIP / VAE`，正负提示词都有效；
- **Flux / 新一代 DiT**：通常分开加载 `UNET / DualCLIP (CLIP-L + T5) / VAE` + **`FluxGuidance`**；**注意 Flux 对负面提示词基本不敏感**（写正面描述更有效！），且务必核查模型商用授权（`Schnell` Apache 2.0 可商用，`Dev` 默认非商用！）。

### 第 10 课 `【核心必学】` 工作流整理美学：Group 分组、`Reroute`、`Mute`（`Ctrl+M`）与 `Bypass`（`Ctrl+B`）
按 `Ctrl+M` 静音跳过某节点、按 `Ctrl+B` 直通旁路（如临时关掉放大或 ControlNet 对比效果！）；双击画布空白处搜节点名，比翻菜单快 10 倍！

<details>
<summary>自测：刚学 ComfyUI 的人把别人分享的 Flux 工作流 CFG 从 1.0 调高到 7.5，出图结果为什么严重过曝发糊？</summary>
Flux 属于蒸馏引导架构（Guidance-distilled），内部已用 FluxGuidance 节点（常设 3.0–4.0）承担提示词遵循度；KSampler 里的 CFG 必须保持 1.0，调高会引发极端过饱和与伪影炸图。
</details>

## 阶段三：精准可控出图——LoRA、ControlNet 与 IP-Adapter（第 11–16 课）

### 第 11 课 `【核心必学】` **LoRA 串联技巧**：人物/产品/画风精准锁定
在 `MODEL / CLIP` 链路上串联多个 `Load LoRA` 节点；**避坑**：先从权重 `0.6–0.8` 起调，几个 LoRA 同时开 `1.0` 画面极易崩坏！**记住配套触发词（Trigger Word）**。

### 第 12 课 `【核心必学】` **ControlNet 空间控图三巨头**
1. **`Depth`（深度图）**：锁住空间透视、房间格局与产品立体结构；
2. **`Canny / Lineart`（边缘/线稿）**：把草图/产品轮廓线精准上色渲染；
3. **`OpenPose / DWPose`（骨架姿态）**：精确锁死人物手势与站姿！
记住配合预处理器（`controlnet_aux`）先看一眼中间预览图是否干净再接进采样！

### 第 13 课 `【核心必学】` **IP-Adapter / Redux 风格与参考图迁移**
不用写 500 字形容“这件赛博风陶瓷杯长什么样”——直接喂一张参考图提取视觉特征，锁定画风、色彩、材质甚至产品外观！

### 第 14 课 `【核心必学】` **图生图 + 局部重绘（Inpainting）+ 扩图（Outpainting）**
右键图片 → `Open in MaskEditor` 涂抹要改的区域（如只换手里的咖啡杯不改人脸）→ 用 `Set Latent Noise Mask` 或 `InpaintModelConditioning` → **`denoise` 调 `0.55–0.8`** 局部重生，再接边缘羽化防接缝！

### 第 15 课 `【核心必学】` **高清修复（Hires Fix / Tiled Upscale）**：告别远看美近看糊
别一上来直接文生 `4096×4096`（不仅爆显存，还会出现“三只手两个头”畸变！）。正道：**先原生比例生成 `1024×1024` 好构图 → 接放大模型（`4x-UltraSharp` / `Ultimate SD Upscale` 分块放大）+ 低 `denoise (0.2–0.35)` 精修纹理！**

### 第 16 课 `【核心必学】` `Impact Pack` 与人脸/手部自动修复（FaceDetailer）
自动检测小全身照里崩坏的人脸或手部，裁出高清放大重绘后再无缝贴回——电商模特图神器！

## 阶段四：商业电商工作流与 AI 视频节点流（第 17–21 课）

### 第 17 课 `【核心必学】` **电商产品精修/换背景标准流水线**
`产品实拍图 → 智能抠图去底（BiRefNet / RMBG） → 摆好位置+光影蒙版 → 垫入 Depth/Canny 锁死产品文字不变形 → 重绘场景与贴地接触影 → 叠加原始产品图层像素保护`！（**绝不能直接让 AI 重画包装上的小字，必成乱码！**）

### 第 18 课 `【核心必学】` 批量出图与参数矩阵测试（XY Plot / Batch）
自动读取 CSV / 多行提示词批量跑 100 张商品场景图，并对比不同 LoRA 权重/采样器的出图效果。

### 第 19 课 `【核心必学】` **AI 视频节点流入门（图生视频 I2V / 首尾帧）**
以开源视频模型（如 **Wan / HunyuanVideo / LTX**）为例，核心链条：`高清首帧图 → 视频专用 UNet + UMT5 编码 → 帧数/FPS 控制（注意 4n+1 规则与显存占用！） → VAE 分块解码 → Video Combine 输出 MP4`。记得先用低分辨率短帧数（`480p / 49 帧`）试通运镜，再升高清！

### 第 20 课 `【核心必学】` 显存优化急救包（解决 `CUDA out of memory`！）
1. 切 **FP8 / GGUF Q4 量化模型**；2. 用 **`VAE Decode (Tiled)` 分块解码**（高清图/视频防爆神器！）；3. 清缓存/关掉多余浏览器标签；4. 启动参数加 `--lowvram` 或 `--reserve-vram 1`。

### 第 21 课 `【核心必学】` ComfyUI ↔ PS / 剪映 / PR 无缝协同
ComfyUI 出高清无字主视觉与素材层 → 丢进 [《Adobe PS》](../adobe-photoshop-course/Adobe_Photoshop_PS_零基础到商业修图与海报精通教程.html) 排精准商业字体 → 视频片段进 [《剪映》](../jianying-capcut-course/剪映与CapCut_零基础到爆款短视频剪辑精通教程.html) 或 [《PR》](../adobe-premiere-pro-course/Adobe_Premiere_Pro_PR_专业视频剪辑与调色教程.html) 剪节奏配音！

## 阶段五：API 自动化部署与工程合规（第 22–24 课）

### 第 22 课 `【核心必学】` **把工作流变成后端 API 服务（`Export (API)`）**
设置 → 开启 Dev Mode → `Save (API Format)` 导出干净 JSON！你的 Python / Go / Node.js 后端只需动态替换 `prompt` 文本、输入图片路径和 `seed`，通过 HTTP `POST /prompt` + WebSocket 监听进度就能批量自动出图：
```python
import json, urllib.request
wf = json.loads(open("workflow_api.json", encoding="utf-8").read())
wf["6"]["inputs"]["text"] = "minimalist ceramic coffee mug on warm oak table, soft sunlight"
req = urllib.request.Request(
    "http://127.0.0.1:8188/prompt",
    data=json.dumps({"prompt": wf}).encode("utf-8"),
    headers={"Content-Type": "application/json"},
)
print(urllib.request.urlopen(req).read().decode("utf-8"))
```

### 第 23 课 `【核心必学】` 生产部署安全与版权合规清单
- 若要给团队/公网提供接口：**绝不直接暴露 `8188`！** 放内网隔离容器 + 前置认证网关 + 任务队列限流（防同时并发 50 张打爆显存 OOM）；
- 商用交付核查：模型许可证（Apache 2.0 vs 非商用条款）、素材来源与人物肖像权授权、按平台规定标注 AI 生成标识！

### 第 24 课 `【核心必学】` 毕业实战：搭建 2 套可复用资产工作流
① 一套“电商产品白底→高级场景光影（保留原字不畸变）”JSON 工作流；② 一套带 `API Format` 的 Python 批处理脚本。

<details>
<summary>自测：为什么做电商海报时，绝对不能让扩散模型直接重绘“瓶身上的品牌小字和条形码”？</summary>
潜空间去噪重绘很难保证微小文字、LOGO 几何和条形码的 100% 像素准确，极易生成错别字或乱码造成严重商誉/合规事故。正道是用蒙版锁定原始产品区域，仅重绘背景与接触光影，或最后在 PS 中贴回原图与矢量文字。
</details>

## 附录 A：高频报错 3 秒急救
| 报错 | 原因 | 解决 |
| :--- | :--- | :--- |
| `Value not in list` | 模型文件名或子目录和别人工作流不一致 | 下拉框重新选中你本地真实模型 |
| 红色缺失节点 | 没装对应 Custom Node | `ComfyUI-Manager → Install Missing` |
| `CUDA out of memory` | 显存爆了 | 切 FP8/GGUF、改用 `VAE Decode (Tiled)`、降尺寸 |
| 出图全黑 / 灰糊 | 选错 VAE 或 `CFG` / 步数不匹配模型 | 核对官方推荐 VAE 与采样参数 |

## 附录 B：配套阅读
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
**读法**：FP32 权重是 FP16 的 2 倍；FP8 约再省一半权重；512→1024 面积×4 → 激活约×4；batch×2 →×2。**失败路径**：1024×1024 batch4 粗估 10.79GB 还只是 1.5B 模型 → 8GB 卡必 OOM，先降 batch/分辨率或换 FP8/分段。

**实验 2（安全红线，逐项勾）：** 1) 启动加 `--listen 127.0.0.1`（只本机）绝不用 `0.0.0.0` 裸公网；2) 所有模型必须是 `.safetensors`，拒 `.ckpt/.pkl`；3) 下载后核 SHA256、许可证允许商用；4) 自定义节点只装官方/GitHub 可核查仓库，审 requirements；5) 用独立用户/容器运行，别用管理员；6) 输出目录不挂敏感盘。

**实验 3：ComfyUI API JSON 最小参数替换模板**

```python
# api_patch.py —— 用标准库 json 读工作流「API Format」再只改 seed/提示词（路径/节点ID按你导出的 JSON 替）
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

**失败路径**：把抓到的「网页版超长 JSON」当 API Format 发→400；节点 id 不是数字/`[节点id,输出号]` 引用错→缺输入；不复制直接改原始 dict→批量循环串数据。**导出 API Format（不是 Save 的普通 JSON）**并先 `POST /prompt` 小步验证。

**实验 4：4 大常见报错的排查表（症状→根因→查→修）** 见 C3。

#### C3 常见翻车排查表

| 症状 | 根因 | 排查命令/方法 | 正确修复 |
|---|---|---|---|
| `CUDA out of memory` OOM | 分辨率/batch/模型太大 或 显存没释放 | 看 ComfyUI 日志显存数；`nvidia-smi` | 降 batch/分辨率、FP16/FP8、分块解码、关其它 GPU 程序 |
| 红色「Missing Node Type」缺节点 | 工作流用了没装的自定义节点 | 报错节点名 → 搜 GitHub 官方仓库 | 装匹配版本节点，核 SHA256；别乱装野节点 |
| 尺寸不整除 8/64 报错 | VAE/UNet 下采样要 8/64 的倍数 | 检查输入宽高（如 1024 要能被 8 整除） | 改 512/768/1024 等 8 或64倍数 |
| 采样步数不匹配/出图糊 | steps/scheduler 配错或步数太少 | 看 KSampler 的 steps/scheduler 值与模型推荐 | 按官方推荐(如 20–30步)小批对比；先固定 seed 一次改一项 |
| API 提交 400 `invalid prompt` | 用了普通工作流 JSON 不是 API Format | 看 POST /prompt 返回的 error 字段 | 导出 API Format，节点输入引用 `["id",0]` 对齐 |
| 明明本地有模型却加载失败 | 模型目录/文件名不对 | 看加载器节点路径与 ComfyUI 日志 | 放对 models/checkpoints；只收 .safetensors |

#### C4 验收自测题（4 题，先答再看）

<details>
<summary>1. 16GB 卡 1024×1024 batch=4 崩 OOM，先做哪三件事？</summary>
降 `batch`（4→1）、降分辨率（1024→768/512）、换 FP16→FP8/开低显存；并用本附录 VRAM 粗估看 `1.5B 1024 batch4≈10.79GB` 只是假设。必须实测确认，不能只信脚本。
</details>

<details>
<summary>2. 为什么不能把 ComfyUI 用 `--listen 0.0.0.0` 裸公网？</summary>
无鉴权的生成/文件接口裸露公网=随便谁都能上传/读文件/耗 GPU。默认只 `127.0.0.1`；远程用 SSH 隧道反向代理+认证。另拒 `.ckpt/.pkl`，优先 `.safetensors`，自定义节点核 GitHub/SHA256。
</details>

<details>
<summary>3. 「缺节点 Missing Node Type」怎么处理？</summary>
报错里找节点名 → 去 GitHub 官方仓库装对应 ComfyUI 自定义节点（核 commit/star/许可证）→ 安装前看 `requirements.txt`；审 SHA256、别从网盘乱下。装好后重开。
</details>

<details>
<summary>4. API JSON 为什么 400 invalid prompt？</summary>
你用的可能是 UI 工作流 JSON，不是 API Format。要在 ComfyUI 里「Save (API Format)」导出；节点输入引用须 `[node_id, output_index]` 形式。用本附录 `api_patch.py` deepcopy 后只改 seed/prompt。
</details>


## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 拖入别人分享的工作流先看 3 件事：**① 有没有红框缺失节点（用 Manager 核实来源再装）；② 模型名是否对应你本地 `models/` 子目录；③ 是不是 Flux（`CFG` 必须设 `1.0`！）**。
2. 爆显存 `CUDA out of memory` 急救 3 招：**切 FP8/GGUF Q4 量化 → 换 `VAE Decode (Tiled)` 分块解码 → 减批量 `batch_size=1` 并清显存**！
3. 电商产品换背景**绝对别让 AI 直接重画包装小字/条码**（必变乱码），用蒙版锁死原商品图仅重绘背景和贴地投影！

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：随便跑陌生 `custom_nodes` 装进恶意脚本、一张图没锁 Seed 乱调 5 个节点结果出好图永远复现不了、12G 显存硬上 FP16 大模型直接红框 OOM。救火顺序：① 显存爆立刻换 FP8/GGUF 量化版或开分块 VAE Decode；② 陌生节点先看 GitHub 代码活跃度与来源；③ 每版好图连带工作流 PNG/JSON 一起存档。

### 三、随身工具箱与老手组合口诀
- ComfyUI-Manager（装缺节点与更新生态管家）
- extra_model_paths.yaml（多工具共享同一大盘模型目录，省百 GB 硬盘）
- ComfyUI API JSON + Python（批跑 100 张场景图接入后台业务）

> **组合用法口诀**：把工作流拆成「加载→控制→采样→放大/修脸」模块化分组 → 用 `fixed seed` 每次只改 1 个参数验效果 → 批量出产导出 API JSON 脚本化。

### 四、「一招验真」带徒弟自检
- **通关动作**：把你跑通的一个工作流导出为 PNG 和 `API Format JSON`，确认把 PNG 拖回空画布后能完整还原所有节点和参数，并用固定 seed 复现同一张图。
