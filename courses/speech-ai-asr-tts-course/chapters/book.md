# 语音 AI 工程：ASR 识别、TTS 合成与实时语音对话（20 课 + 3 附录）


> **伦理与合规红线**：严禁未经当事人明确书面授权克隆他人声音用于诈骗、冒充亲友、恶搞造谣或商业配音侵权；涉音隐私音频需做脱敏、限期清理或本地离线处理；对外发布的 AI 合成语音应按平台与法规要求显著标识。模型参数、API 规范与开源许可证以官方最新文档为准。

> **前置知识与本课定位**：建议先了解 [《Python 基础》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html) 与 [《音视频 FFmpeg/WebRTC》](../av-ffmpeg-webrtc-course/音视频工程基础_FFmpeg_流媒体与WebRTC教程.html)。本教材覆盖车载语音、智能客服、播客字幕与实时语音对话的核心工程链路。

## 地基准备：工程目录、工具链与核心术语表

### 典型本地离线语音处理工程目录

```text
speech-pipeline/
├── pyproject.toml              # faster-whisper / silero-vad / jiwer / numpy
├── data/
│   ├── raw/                    # 原始录音（m4a/mp3/amr，严格加入 .gitignore 防隐私入库）
│   └── norm_16k/               # ffmpeg 标准化后的 16kHz 单声道 16-bit WAV
├── pipeline/
│   ├── preprocess.py           # ffprobe 检测 + 重采样 + 响度归一化
│   ├── vad_chunk.py            # Silero VAD 切分与首尾 padding
│   ├── asr_transcribe.py       # faster-whisper 转写与时间戳导出
│   ├── text_normalize.py       # 数字/日期/多音字文本归一化与敏感信息正则脱敏
│   └── eval_wer_cer.py         # WER/CER 与高危关键词专项评测
├── demo/
│   └── web_speech_demo.html    # 浏览器原生 Web Speech API 测试页
└── outputs/                    # 转写文本与质检报告（定期清理）
```

### 主流开发工具与调试软件

| 工具 | 适用场景 | 推荐用法 |
| --- | --- | --- |
| **VS Code（Python / Jupyter 扩展）** 或 **PyCharm** | 编写 Python 音频处理、ASR/TTS 流水线与评测脚本 | 配合虚拟环境 `.venv` 隔离依赖，勿用系统记事本编写代码 |
| **FFmpeg / `ffprobe`** | 格式检测、重采样至 `16kHz` 单声道、声道分离与响度归一 | 批处理前先用 `ffprobe` 校验原参数 |
| **Audacity** | 可视化查看波形爆音（削波）、静音底噪与频谱图 | 定位 VAD 误切、混响与双声道串音 |
| **Postman / `wscat` / 浏览器 DevTools** | 调试 WebSocket / WebRTC 信令与音频分包延迟 | 逐段打印首包时间戳定位 TTFB |

### 核心术语对照表

| 术语 | 大白话定义 | 常见取值 / 指标 |
| --- | --- | --- |
| **采样率（Sample Rate）** | 每秒钟对声音波形采样的次数 | 语音模型多用 `16000 Hz`（16kHz），电话 `8kHz` |
| **位深（Bit Depth）** | 每个采样点记录振幅的精细程度 | `16-bit PCM`（取值范围 -32768..32767） |
| **STFT / 梅尔频谱** | 把波形切短窗做频谱变换，并按人耳听觉压缩频率轴 | 窗长 `25ms`、步长 `10ms`、80/128 Mel Bins |
| **VAD（语音活动检测）** | 区分每一帧是“人声”还是“静音/稳态噪声” | 常见留白 padding `200–300ms` |
| **ASR / TTS** | 语音转文字 / 文字转语音 | 离线转写、流式识别、流式合成 |
| **WER / CER** | 英文词错率 / 中文字错率 | `(S + D + I) / N`，越低越好 |
| **AEC（回声消除）** | 从麦克风信号中减去扬声器正在播放的声音 | 防止 AI 听到自己声音自打断 |
| **TTFB（首包延迟）** | 用户说完到听见 AI 第一个声音的耗时 | 实时对话目标通常控制在 `300–600ms` |
| **Barge-in（实时打断）** | AI 播报过程中用户插话时立刻停止播放并切回倾听 | 依赖 AEC + VAD + 播放缓冲清空 |

---

## 阶段一：语音特征与 ASR 识别（第 1–7 课）

### 第 1 课 `【核心必学】` 声音波形、采样率与梅尔频谱（Mel-Spectrogram）

声音是空气振动形成的一维连续压力波，麦克风按固定时间间隔记录振幅离散化为数字数组，每秒记录点数即**采样率**。根据奈奎斯特采样定理，采样率必须大于信号最高频率的两倍：人声主要语义频段集中在 300Hz–3400Hz（泛音可达 8kHz），因此语音识别普遍采用 **`16kHz`**；高保真音乐与部分新一代 TTS 声码器则使用 `24kHz` 或 `48kHz`。

原始波形过于密集，工程上将其送入特征提取链路：

```text
原始 16kHz 一维波形 ──► 分帧加窗 (25ms 窗, 10ms 步长) ──► STFT 短时傅里叶变换
                                                            │
                                                            ▼
                          取对数压缩动态范围 ◄── 梅尔滤波器组 (模拟人耳低频敏感)
                                  │
                                  ▼
                    二维梅尔频谱图 [时间帧 × Mel 频率通道] ──► 输入声学模型
```

类比理解：梅尔频谱就像给声音画了一张五线谱热力图——横轴是时间，纵轴是音高（低频更细、高频更粗），亮度代表能量。由此，“听懂声音”转化为神经网络擅长的二维序列模式识别。

> **主流开发工具 / IDE**：推荐使用 **PyCharm** 或 **VS Code（Python / Jupyter 扩展）**，勿用系统记事本编写代码。

- **典型错误 vs 正确做法**：

| 典型错误 | 正确做法 |
| --- | --- |
| 模型按 `16kHz` 训练却直接传入 `48kHz` 采样点 | 训练与推理前严格校验采样率、窗长、Hop Length 与 Mel 维度完全一致 |
| 直接把立体声两个声道强行丢弃右声道 | 若为双轨分录（坐席/客户）应拆成两路独立单声道分别转写 |

### 第 2 课 `【核心必学】` `VAD` 语音活动检测：别把 2 小时静音都塞进大模型

`VAD`（Voice Activity Detection）站在 ASR 入口处做毫秒级人声门控。使用轻量模型（如 `Silero VAD`）将长音频过滤为有效语音片段，有两个直接工程收益：
1. 剔除空白冷场、翻页与空调稳态底噪，通常可减少 40%–60% 的 ASR 推理算力；
2. 消除 `Whisper` 等自回归模型在长静音段输出“谢谢观看”“请订阅”等**幻觉复读文本**的常见缺陷。

- **Python 分段与安全缓冲示例**：

```python
# 依赖与 API 可能随版本演进，具体参数以官方仓库文档为准
import torch

model, utils = torch.hub.load(repo_or_dir="snakers4/silero-vad", model="silero_vad")
get_speech_timestamps, read_audio, _, _, _ = utils

wav = read_audio("data/norm_16k/meeting.wav", sampling_rate=16000)
segments = get_speech_timestamps(
    wav,
    model,
    sampling_rate=16000,
    threshold=0.5,              # 越高越严格，嘈杂环境可微调至 0.55~0.65
    min_speech_duration_ms=250, # 过滤咳嗽、短敲击
    min_silence_duration_ms=400,# 允许句内自然短停顿
    speech_pad_ms=250,          # 前后留 250ms 缓冲，防止吞首尾字
)
for seg in segments[:5]:
    print(f"{seg['start']/16000:.2f}s -> {seg['end']/16000:.2f}s")
```

- **常见调参失误**：`threshold` 过高或 `speech_pad_ms=0` 会把轻声辅音（`s/t/p`）和句尾语气词切掉；`min_silence_duration_ms` 过长则失去切段意义，单段超过 30 秒还可能撞上模型上下文窗上限。

### 第 3 课 `【核心必学】` `Whisper` 与流式中文 ASR 直觉

离线整段转写与实时交互对架构的要求完全不同：

| 对比维度 | 离线整段模型（如 `Whisper` / `faster-whisper`） | 流式中文专精模型（如 `FunASR / Paraformer` 流式版） |
| --- | --- | --- |
| 工作窗口 | 默认 30s 音频块编码，适合播客、会议纪要、字幕 | 逐小块（如 60–300ms）增量输出并修正句尾 |
| 多语言与口音 | 覆盖几十种语言，混说能力强 | 中文场景延迟低、标点/热词定制成熟 |
| 典型延迟 | 数百 ms 至数秒 | 百毫秒级首字上屏 |

- **`faster-whisper` 离线转写示例**：

```python
from faster_whisper import WhisperModel

model = WhisperModel("medium", device="cuda", compute_type="float16")
segments, info = model.transcribe(
    "data/norm_16k/meeting.wav",
    language="zh",
    vad_filter=True,
    initial_prompt="以下是技术复盘会议，涉及 Kubernetes、PostgreSQL、Redis、FSDP。",
)
print(f"语言: {info.language}, 置信度: {info.language_probability:.2f}")
for s in segments:
    print(f"[{s.start:06.2f} -> {s.end:06.2f}] {s.text}")
```

- **热词偏置（Hotword Boosting）**：对业务专属产品名、简称、人名（如将 `Kubernetes` 误听为谐音词），离线 `Whisper` 可通过 `initial_prompt` 注入领域词表，流式 `FunASR` 等框架通常支持显式热词权重列表。

- **导出标准 SRT 字幕文件（实用工具函数）**：

```python
def fmt_srt_time(seconds: float) -> str:
    ms = int(round(max(0.0, seconds) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1_000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def write_srt(segments, out_path: str) -> None:
    lines = []
    for idx, seg in enumerate(segments, 1):
        lines.append(f"{idx}\n{fmt_srt_time(seg.start)} --> {fmt_srt_time(seg.end)}\n{seg.text.strip()}\n")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
```

- **典型错误 vs 正确做法**：

| 典型错误 | 正确做法 |
| --- | --- |
| 在实时通话中强行跑 30 秒滑窗的离线 Whisper 大模型 | 实时对话优先流式 ASR（如 FunASR 流式模型）或经优化的短窗方案 |
| 把无时间戳纯文本直接喂给视频剪辑轴 | 始终保留段级/词级 `start/end` 时间戳，便于回溯原音与校对 |

### 第 4 课 `【核心必学】` 评估指标：`WER`（英文词错率）与 `CER`（中文字错率）

主观听感无法支撑版本回归。标准错误率公式为：

`WER/CER = (S + D + I) ÷ (N)`

其中 `S` 为替换错、`D` 为漏掉、`I` 为多出，`N` 为参考标注总词/字数（中文按字、英文按词）。

- **可核验 Python 计算示例（编辑距离）**：

```python
def edit_distance(ref: list[str], hyp: list[str]) -> int:
    dp = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        prev, dp[0] = dp[0], i
        for j, h in enumerate(hyp, 1):
            cur = dp[j]
            dp[j] = min(dp[j] + 1, dp[j - 1] + 1, prev + (0 if r == h else 1))
            prev = cur
    return dp[-1]

def cer(ref_text: str, hyp_text: str) -> float:
    ref = [c for c in ref_text.strip() if c not in " ，。！？、,.!?"]
    hyp = [c for c in hyp_text.strip() if c not in " ，。！？、,.!?"]
    return edit_distance(ref, hyp) / max(len(ref), 1)

print(f"CER={cer('不要转账一万元', '要转账一万元'):.3f}")
# 输出 CER=0.143 —— 看起来错率不高，但语义完全反转！
```

- **指标盲区与业务验收口径**：`CER` 对每个字一视同仁，漏掉一个“不”字或听错一位金额数字在总分里几乎不显眼。上线前必须在常规测试集外单独维护**高危关键实体集**（否定词、金额、手机号、设备指令、专有名词）并单独统计精确匹配率。

### 第 5 课 `【核心必学】` 说话人分离（Diarization）与标点时间戳

多方会议转写需要输出“谁在何时说了哪句”，完整后处理链路如下：

```text
16kHz 音频 ─┬─► ASR + 词级时间戳 + 标点恢复 ─┐
            │                                ├──► 时间区间对齐融合 ──► [00:12-00:18] Speaker_1: ...
            └─► VAD 切段 ─► 声纹向量 ─► 聚类 ─┘
```

- **核心工程难点**：
  1. **重叠抢话（Overlap）**：多人同时发声时常规聚类会将两人声纹混成噪声，需引入重叠检测或改用近讲麦克风/分轨录音；
  2. **远场混响**：空旷会议室反射声会导致同一人前后声纹相似度下跌，聚类数误判（把 3 个人拆成 5 个标签）。
  3. **隐私提醒**：声纹向量（Embedding）属于生物识别特征，持久化存储须经用户知情同意并加密保护。

### 第 6 课 `【核心必学】` 音频预处理（重采样 `16kHz` 单声道）

绝大多数识别异常（识别慢、乱码、时间轴错乱、模型报错）源于输入音频格式不规范（如 `48kHz` 立体声 `M4A`、`8kHz` 电话 `AMR`、视频内嵌 `AAC`）。

- **第一步：用 `ffprobe` 检测原始参数**

```bash
ffprobe -v error -select_streams a:0 \
  -show_entries stream=codec_name,sample_rate,channels,bits_per_raw_sample,duration \
  -of default=noprint_wrappers=1 input.m4a
```

- **第二步：用 `ffmpeg` 转为标准 `16kHz / mono / 16-bit PCM WAV` 并做响度归一化**

```bash
ffmpeg -i input.m4a -vn -ar 16000 -ac 1 -c:a pcm_s16le -af loudnorm=I=-16:TP=-1.5:LRA=11 out_16k.wav
```

- **双声道电话录音正确拆轨命令**（严禁直接 `-ac 1` 盲目混缩导致声纹叠加或丢轨）：

```bash
# 左声道通常为坐席，右声道通常为客户（先用 Audacity 核实声道分布）
ffmpeg -i stereo_call.wav -map_channel 0.0.0 -ar 16000 -c:a pcm_s16le agent.wav
ffmpeg -i stereo_call.wav -map_channel 0.0.1 -ar 16000 -c:a pcm_s16le customer.wav
```

- **批量预处理与参数核验脚本（`pipeline/preprocess.py`）**：

```python
import json, subprocess
from pathlib import Path

def probe_audio(path: Path) -> dict:
    cmd = [
        "ffprobe", "-v", "error", "-select_streams", "a:0",
        "-show_entries", "stream=codec_name,sample_rate,channels,duration",
        "-of", "json", str(path),
    ]
    raw = subprocess.check_output(cmd, text=True)
    return json.loads(raw)["streams"][0]

def normalize_to_16k_mono(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-i", str(src),
        "-vn", "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le",
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        str(dst),
    ]
    subprocess.run(cmd, check=True)
```

> 安全提示：调用外部 `ffmpeg`/`ffprobe` 时一律使用参数列表（`subprocess.run([...])`），禁止使用 `shell=True` 拼接用户上传的文件名，防止命令注入。

### 第 7 课 `【核心必学】` 远场唤醒与噪声抑制（`Wake Word` / `AEC`）

车载、客厅音箱与厨房家电等远场环境同时面临路噪、风噪、音乐外放与混响。前端音频链路（AFE, Audio Front-End）通常由三模块串联：

| 模块 | 职责 | 失效后果 |
| --- | --- | --- |
| **AEC（声学回声消除）** | 以播放参考信号（Ref）为依据，抵消麦收到的本机外放声 | AI 听见自己的回答触发误打断或自言自语死循环 |
| **NS + 波束成形（Beamforming）** | 利用多麦相位差锁定人声方向，压制空调/胎噪/侧方干扰 | 远场信噪比暴跌，唤醒漏报、识别错字飙升 |
| **Wake Word（本地唤醒词）** | 低功耗端侧小模型常驻监听固定词（数百 KB 级） | 误唤醒频繁上传云端，造成隐私与算力双重浪费 |

- **调试铁律**：AEC 依赖播放与录音时钟同步。若系统出现严重时钟漂移或参考信号延迟未对齐，回声抵消会失效，优先用硬件 I2S 同步回路验证残余回声抑制比（ERLE）。

---

## 阶段二：TTS 语音合成与实时对话（第 8–14 课）

### 第 8 课 `【核心必学】` TTS 管线：文本归一化 → 声学特征 → 声码器

现代 TTS 合成链路由三段组成：

```text
原始文本 ("2026/12/26 花费¥3.14")
   │
   ▼  [1] 文本归一化 (TN) + 多音字消歧 (G2P)
规范音素序列 ("er ling er liu nian shi er yue er shi liu ri ...")
   │
   ▼  [2] 声学模型 (控制停顿、重音、基频曲线)
梅尔频谱 / 声学 Token
   │
   ▼  [3] 声码器 (Vocoder，如 HiFi-GAN / BigVGAN)
可播放波形 (PCM 24kHz)
```

- **最易被忽略的第一步（TN 边界用例表）**：

| 原始文本 | 错误直读 | 正确归一化读法 |
| --- | --- | --- |
| `2026/12/26` | 两千零二十六斜杠十二斜杠二十六 | 二零二六年十二月二十六日 |
| `3.14` / `v2.10` | 三点十四 / v 二点十 | 三点一四 / v 二点一零（版本号逐位读） |
| `10086` / `¥100` | 一万零八十六 / 符号一百 | 幺零零八六 / 一百元 |
| `中国银行行走` | 银行(xíng)走 | 中国银行(háng)行走(xíng) |

### 第 9 课 `【核心必学】` 流式 TTS 与首包延迟（TTFB）

实时对话中，若等 LLM 吐完 200 字再整段送 TTS，首声等待可达 4–8 秒。降低 TTFB 的核心是**按标点与字数双阈值流式切句**，并与 TTS 推流流水线重叠：

```python
import re

PUNCT = set("。！？；!?;,，")

def stream_sentence_chunks(token_iter, min_len: int = 8, max_len: int = 24):
    """按语义标点切分流式 LLM 输出，兼顾首句速度与韵律连贯性。"""
    buf = ""
    first_chunk = True
    for tok in token_iter:
        buf += tok
        threshold = min_len if first_chunk else 14
        if len(buf) >= threshold and (buf[-1] in PUNCT or len(buf) >= max_len):
            yield buf.strip()
            buf = ""
            first_chunk = False
    if buf.strip():
        yield buf.strip()
```

- **典型错误 vs 正确做法**：

| 典型错误 | 正确做法 |
| --- | --- |
| 按单个汉字送进流式 TTS | 首句 6–10 字即切以压低 TTFB，后续按自然标点 12–24 字切以保韵律 |
| 切句把 `3.14` 的小数点误判为句号 | 正则忽略数字之间的 `.` 和英文缩写 |

### 第 10 课 `【核心必学】` 经典级联架构：`VAD → ASR → LLM → TTS`

```text
用户麦克风 ──► [AEC + VAD] ──► [流式 ASR] ──► [LLM + RAG/工具] ──► [流式 TTS] ──► 扬声器
                   │              │                  │                  │
               起止事件         中间文本           审计日志/拦截       首包音频推流
```

- **工程优势**：每一层均可独立更换供应商或开源模型，天然支持**函数调用（Function Calling）、合规词审查、知识库检索（RAG）、逐句审计留痕**，故障排查可直接定位“听错了还是答错了”。
- **延迟账本拆分（示例预算，视模型与网络变化）**：

| 环节 | 非流式串行 | 流式重叠优化后目标 |
| --- | --- | --- |
| VAD 尾静音判停 | 800–1200 ms | 300–500 ms |
| ASR 尾字定稿 | 500–1000 ms | 150–300 ms |
| LLM 首 Token | 600–1200 ms | 200–400 ms |
| TTS 首包音频 | 500–1000 ms | 150–250 ms |
| 网络传输与抖动缓冲 | 100–300 ms | 50–120 ms |
| **合计体感首声** | **2.5–4.7 s** | **0.85–1.6 s** |

### 第 11 课 `【进阶精通】` 端到端语音大模型（Speech-to-Speech）直觉

端到端语音模型将音频离散化为 Audio Token，在同一模型内完成“理解音频 → 推理 → 直接输出语音 Token”，省去中间转写瓶颈，能保留语气犹豫、笑声、重音等副语言信息。

| 对比维度 | 经典级联架构 | 端到端 Speech-to-Speech |
| --- | --- | --- |
| 延迟与自然度 | 稍高，纯文本丢失语气 | 延迟低，副语言表现自然 |
| 可控性与工具调用 | 强（易接 RAG、规则引擎、合规审计） | 较弱，中间推理难以逐词审核 |
| 成本与调试 | 可分层选用轻量模型，易定位单环故障 | 显存/算力开销大，排障黑盒度高 |

工业界常用**混合架构**：前台交互层追求低延迟与自然停顿，核心业务指令（下单、查询、转账、控车）强制走可验证的文本工具调用与规则风控层。

### 第 12 课 `【核心必学】` 灵魂体验：实时打断（Barge-in）

实时打断的状态机与并发取消逻辑如下：

```text
           [SPEAKING 播报中]
                  │
     前端 AEC 过滤自身回声后，VAD 检测到
     持续 >= 200ms 且能量达标的新人声
                  │
                  ▼
     (1) 客户端立刻清空本地播放缓冲区
     (2) 向服务端发送 { type: "cancel", turn_id }
     (3) 服务端取消 LLM 生成协程与 TTS 推流队列
                  │
                  ▼
           [LISTENING 倾听中]
```

- **常见打断失误**：
  1. 未带 `turn_id` 序号校验，上一轮迟到的 TTS 尾包混入新一轮回答中播放；
  2. 没有最小持续时长阈值（如 200ms），咳嗽、翻纸或键盘敲击反复误打断 AI；
  3. 只在服务端停了生成，忘了清空浏览器/App 本地 AudioBuffer 导致 AI 继续多念 1–2 秒。

### 第 13 课 `【核心必学】` 传输通道选型：`WebRTC` vs `WebSocket`

| 维度 | `WebRTC`（公网实时语音首选） | `WebSocket`（内网/单向转写首选） |
| --- | --- | --- |
| 底层传输 | UDP（SRTP 加密） | TCP（TLS/WSS 加密） |
| 弱网丢包表现 | 无队头阻塞，配合 `Opus` PLC 隐藏丢包 | 单个丢包卡住后续所有包，易产生卡顿后快进 |
| 音频编码与前处理 | 内置 `Opus` 低码率编码 + 浏览器 AEC/NS/AGC | 需自行编解码与管理回声消除 |
| 防火墙穿透与部署 | 需配置 STUN/TURN（企业严苛网段成本较高） | 走 443 端口直通，调试与网关转发简单 |

- **选型建议**：手机/网页/车载面向公网的双向全双工语音对话优先 `WebRTC`；服务端内网微服务互传、离线文件上传或纯字幕单向推送优先 `WebSocket`。

- **WebRTC 实时语音建连与媒体流简图**：

```text
客户端 (Browser / App)                         网关 / 语音服务端
   │ 1. 信令通道 (HTTPS/WSS) 交换 SDP Offer/Answer    │
   ├─────────────────────────────────────────────────►│
   │ 2. ICE 探测公网可达候选路径 (STUN；严苛网络走 TURN) │
   │◄────────────────────────────────────────────────►│
   │ 3. 建立 DTLS 密钥协商 -> SRTP 加密 UDP 双向传输    │
   │◄══════════════ Opus 20ms 音频帧 ════════════════►│
```

- **音频帧参数与缓冲要点**：`Opus` 常见 `20ms` 打包周期、`16–32 kbps` 即可获得清晰人声；抖动缓冲（Jitter Buffer）过大增加通话迟滞，过小则弱网频繁爆音卡顿。生产部署 TURN 中继须启用临时鉴权凭据（如时间限制 HMAC），禁止开放无密码匿名中继被他人盗刷带宽。

### 第 14 课 `【核心必学】` 车载与无障碍场景特殊约束

1. **驾驶认知负荷限制**：驾驶员视线与双手受限，单轮语音回复应**结论先行、控制在 1–2 句内**。例如推荐地点时只播报最近或最匹配的 1 个选项并询问是否导航，禁止一口气朗读长列表与地址门牌细节。
2. **控车指令安全互锁**：涉及车门、后备箱、车窗、大灯等物理执行指令，必须绑定车速/档位安全条件与二次确认（或拒识拦截），避免乘客闲聊或车外喊话误触发。
3. **无障碍（视障）播报**：避免只用“这里”“蓝色按钮”等视觉指代词；状态切换（开始录音、思考中、识别结束）配备清晰短促的非语音提示音（Earcon），让用户明确系统状态。

---

## 阶段三：安全防骗与通关实战（第 15–20 课）

### 第 15 课 `【核心必学】` 声音克隆滥用与 AI 语音防骗防线

如今数秒清晰人声即可生成高相似度合成语音，必须守住两条刚性红线：

1. **法律与授权红线**：未经声音权人明确书面授权，不得采集、训练或合成他人声音用于商业配音、直播带货、恶搞造谣或冒充亲友。研发声音克隆功能时，服务端应强制核验本人朗读随机口令的活体录音并留存授权记录。
2. **个人与家庭防骗准则**：任何来电（含改号显示的熟人号码）只要出现“急用钱、出车祸、帮代付、发验证码、安全账户”等关键词，哪怕声音与本人几乎一致，操作原则只有一个：**立即挂断，主动回拨通讯录原号码或使用约定家庭暗语核实**。遇到疑似电信诈骗可拨打 `96110` 咨询/劝阻专线，已受损立即报警 `110`。

### 第 16 课 `【核心必学】` 音频隐私与水印溯源意识

人声包含内容隐私（姓名、身份证号、银行卡、病历）与生物特征（声纹）。合规语音系统至少落地四道措施：

1. **明示告知与最小采集**：开始收音必须有可见麦克风图标与提示，禁止后台静默录音；仅在必要窗口保存短音频。
2. **转写脱敏与留存周期**：入库前用正则将手机号、身份证号、银行卡号等敏感字段掩码处理，设置原始音频自动过期删除策略。
3. **AI 合成显式标识与溯源水印**：对外发布的 AI 合成播报、播客或视频，显著标注“内容由 AI 语音合成”，并在音频流中嵌入可验伪的数字水印/元数据（具体规范以平台与最新法规为准）。
4. **敏感场景离线优先**：医疗问诊、涉密会议与金融内部讨论优先采用内网/本机离线模型推理，禁止裸传公网第三方接口。

### 第 17 课 `【核心必学】` 离线语音备忘录工作流

面向保密会议的 **100% 本地离线** 四步处理流程：

```text
手机录音 (.m4a)
   │ 1. ffmpeg 转 16kHz/mono/16-bit WAV + loudnorm
   ▼
标准化 WAV ──► 2. Silero VAD 切分有效片段（留 250ms padding）
   │
   ▼ 3. faster-whisper / FunASR 本地推理输出带时间戳逐字稿
原始文本 ──► 4. 正则敏感信息脱敏 ──► 本地模型提炼「结论 / 待办 / 负责人」
```

- **基础正则脱敏 Python 示例**：

```python
import re

def mask_sensitive(text: str) -> str:
    text = re.sub(r"(?<!\d)1[3-9]\d{9}(?!\d)", "[手机号]", text)
    text = re.sub(r"(?<!\d)\d{17}[\dXx](?!\d)", "[身份证]", text)
    text = re.sub(r"(?<!\d)\d{16,19}(?!\d)", "[卡号]", text)
    return text
```

- **典型离线部署资源选型参考（实测速度随硬件/量化而异）**：

| 模型量级 / 量化 | 适用硬件 | 典型用途 |
| --- | --- | --- |
| `faster-whisper` `small` (`int8`) | 普通办公本 CPU | 个人短录音快速草稿 |
| `faster-whisper` `medium` (`float16` / `int8_float16`) | 6–8GB+ 显存消费卡 | 常规中文/中英混合会议纪要 |
| `faster-whisper` `large-v3` (`float16`) | 10GB+ 显存显卡 | 高精度播客、复杂口音离线精转 |
| `FunASR Paraformer` 流式 + 标点 | CPU 或入门 GPU | 中文会议实时字幕与低延迟客服 |

- **离线工作流检查清单**：① 原始音频与转写稿均写入 `.gitignore`；② 定期脚本清理超过保留期限的 `.wav` 中间文件；③ 仅将**脱敏后的纯文本**送入本地摘要模型；④ 若必须调用外部 LLM 摘要接口，须事先核实组织数据出境与隐私授权审批。

### 第 18 课 `【核心必学】` 客服语音质检与合规关键词检索

企业呼叫中心可通过自动化质检替代低覆盖率人工抽听，推荐采用“**双轨分声道 + 两层扫描 + 人工复核**”结构：

| 层次 | 检查内容 | 技术手段 |
| --- | --- | --- |
| 第 0 层（预处理） | 区分坐席与客户，计算静默占比、语速与抢话时长 | 双声道拆分 + VAD 时间戳交集 |
| 第 1 层（硬规则拦截） | 禁用承诺词（如“保本高息”“百分百根治”）、身份核验缺项 | 正则 + 关键词 + 时间戳精确定位 |
| 第 2 层（语义复审） | 服务态度、投诉升级苗头、承诺偏差与根因归纳 | 脱敏文本交由 LLM 按评分 Rubric 抽取证据句 |

- **最小合规规则扫描示例**：

```python
import re

RED_LINE_PATTERNS = {
    "违规收益承诺": r"(保本高息|稳赚不赔|绝对不亏|内幕消息)",
    "医疗绝对疗效": r"(100%根治|包治百病|药到病除|零副作用)",
}

def scan_transcript(items: list[dict]) -> list[dict]:
    """items: [{"role": "agent", "start": 12.3, "text": "..."}]"""
    hits = []
    for row in items:
        if row["role"] != "agent":
            continue
        for rule_name, pattern in RED_LINE_PATTERNS.items():
            for m in re.finditer(pattern, row["text"]):
                hits.append({"rule": rule_name, "at": row["start"], "match": m.group(0)})
    return hits
```

- **治理边界**：AI 质检输出仅作线索初筛与定位辅助，涉及绩效扣款、客户赔付或合规处置的高风险记录必须由人工复听原音段确认。

### 第 19 课 `【求职考证】` 语音工程面试高频 4 问

| 高频问题 | 答题要点骨架 |
| --- | --- |
| **1. 级联架构延迟怎么拆解与压低？** | 按 `VAD 尾静音 + ASR 尾字 + LLM 首 token + TTS 首包 + 网络` 五段拆账；强调全链路流式重叠、首句短切与公网改用 WebRTC |
| **2. VAD 阈值调坏了会有哪些后果？** | 太严/零缓冲导致吞首尾辅音与断句碎片；太松放进大段静音引发 Whisper 幻觉复读与算力浪费 |
| **3. 如何做不自激的 Barge-in 打断？** | `AEC` 回声消除防自打断 + 持续时长防咳嗽误触 + `turn_id` 防旧包串音 + 客户端立刻清播放缓冲 |
| **4. 为什么只看 WER/CER 上线仍会出事故？** | 举例否定词（“不”字漏识）、金额、版本号与业务热词，给出专项高危实体加权评测集方案 |

### 第 20 课 `【进阶精通】` 浏览器零成本体验语音识别 + 合成

新建本地 `demo/web_speech_demo.html`，使用浏览器原生 **Web Speech API** 测试文本归一化与流式识别修正现象（无须外部 API Key，注意 `SpeechRecognition` 兼容性因浏览器内核而异）：

```html
<!doctype html>
<html lang="zh-CN">
<head><meta charset="utf-8"><title>Web Speech 体验</title></head>
<body>
  <input id="txt" style="width:420px" value="2026年12月26日，我在中国银行行走3.14公里，花费100.5元">
  <button id="speakBtn">朗读测试 (TTS)</button>
  <button id="asrBtn">开始麦克风识别 (ASR)</button>
  <pre id="out"></pre>
  <script>
    const out = document.getElementById("out");
    document.getElementById("speakBtn").onclick = () => {
      speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(document.getElementById("txt").value);
      u.lang = "zh-CN";
      speechSynthesis.speak(u);
    };
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    document.getElementById("asrBtn").onclick = () => {
      if (!SR) { out.textContent = "当前浏览器不支持 SpeechRecognition"; return; }
      const rec = new SR();
      rec.lang = "zh-CN";
      rec.interimResults = true;
      rec.onresult = (e) => {
        const lines = Array.from(e.results).map(r => (r.isFinal ? "[定稿] " : "[流式] ") + r[0].transcript);
        out.textContent = lines.join("\n");
      };
      rec.start();
    };
  </script>
</body>
</html>
```

实验观察点：留意多音字“银行行走”是否读对、小数“3.14”与日期读法是否自然，以及 `[流式]` 中间结果如何在停顿后被 `[定稿]` 修正。

---

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：生成带静音段的 16 kHz 合成音频，用能量门限切出语音区间，再用编辑距离计算一次 CER。

**最低版本**：Python 3.12+，仅用标准库。

##### Lv1｜零基础最小版（10 分钟跑通）

**第 1 步｜建目录与文件**

```bash
python -c "from pathlib import Path; p=Path('r11_speech/vad_probe.py'); p.parent.mkdir(parents=True, exist_ok=True); p.touch()"
```

**第 2 步｜复制完整代码**

```python
import math
import struct
import wave

RATE, FRAME = 16000, 160
segments = [(0.2, 0.0), (0.3, 480.0), (0.2, 0.0)]
chunks = []
for duration, frequency in segments:
    count = int(duration * RATE)
    for index in range(count):
        seconds = index / RATE
        value = int(12000 * math.sin(2 * math.pi * frequency * seconds))
        # 写入前限幅，避免 int16 溢出导致 Pack 失败。
        safe = max(-32768, min(32767, value))
        chunks.append(struct.pack("<h", safe))

pcm = b"".join(chunks)
with wave.open("probe.wav", "wb") as handle:
    handle.setnchannels(1)
    handle.setsampwidth(2)
    handle.setframerate(RATE)
    handle.writeframes(pcm)

samples = struct.unpack("<" + "h" * (len(pcm) // 2), pcm)
active = []
for start in range(0, len(samples), FRAME):
    # 每 10 ms 做一次能量判定，帧长固定才能让时间戳稳定换算。
    frame = samples[start:start + FRAME]
    rms = math.sqrt(sum(value * value for value in frame) / len(frame))
    active.append((start / RATE, rms >= 1500))

spans = []
begin = None
for offset, is_active in active:
    if is_active and begin is None:
        begin = offset
    if not is_active and begin is not None:
        spans.append((round(begin, 2), round(offset, 2)))
        begin = None
print({"frames": len(active), "speech_spans": spans})
```

**第 3 步｜运行并核对输出**

```bash
python r11_speech/vad_probe.py
```

预期输出：

```text
{'frames': 70, 'speech_spans': [(0.2, 0.5)]}
```

**第 4 步｜故意改错看坑（真实报错）**：把幅值写成 `40000` 再执行 `struct.pack("<h", 40000)`，会得到 `struct.error: 'h' format requires -32768 <= number <= 32767`；修法是在量化入口先限幅，并记录削波比例。

##### Lv2｜进阶升级 + 正规大厂目录结构

大厂标准分层目录树：

```text
voice-pipeline/
├─ audio/{raw,normalized,metadata}
├─ pipelines/{vad,asr,tts}
├─ evals/{cer,latency,reports}
├─ serving/{api,health}
└─ configs/{dev,prod}.json
```

**关键增量代码（尾音保持与 CER 回归）**

```python
def edit_distance(reference, hypothesis):
    # 动态规划只保留上一行，空间从 O(mn) 降到 O(n)。
    previous = list(range(len(hypothesis) + 1))
    for i, ref in enumerate(reference, 1):
        current = [i]
        for j, hyp in enumerate(hypothesis, 1):
            cost = 0 if ref == hyp else 1
            current.append(min(current[-1] + 1, previous[j] + 1,
                               previous[j - 1] + cost))
        previous = current
    return previous[-1]

def vad_spans(flags, frame_ms=10, hangover=2):
    spans, start, quiet = [], None, 0
    for index, flag in enumerate(flags):
        if flag:
            start = index if start is None else start
            quiet = 0
        elif start is not None:
            quiet += 1
            if quiet > hangover:
                # 结束点保留刚才的 hangover 帧，避免吞掉轻声尾音。
                end = index - 1
                spans.append((round(start * frame_ms / 1000, 2),
                              round(end * frame_ms / 1000, 2)))
                start, quiet = None, 0
    if start is not None:
        spans.append((round(start * frame_ms / 1000, 2),
                      round(len(flags) * frame_ms / 1000, 2)))
    return spans

flags = [False] * 4 + [True] * 20 + [False] * 3 + [True] * 8 + [False] * 5
# 合成静音/有声帧固定可重放，便于核对 hangover 是否会吞尾音。
reference, hypothesis = "hello world", "hello word"
cer = edit_distance(reference, hypothesis) / len(reference)
print({"spans": vad_spans(flags), "cer": round(cer, 4)})
```

预期输出：

```text
{'spans': [(0.04, 0.25), (0.27, 0.36)], 'cer': 0.0909}
```

##### Lv3｜准上线加固清单

- 配置与授权：采样率、VAD 阈值、尾音帧与模型哈希版本化；录音前取得明确授权，音频与密钥分库保存。
- 可观测：记录音频时长、VAD 段、CER、首包延迟和模型版本；转写文本与原始音频按最小权限留存。
- 稳定性：静音、噪声、超长音频和 TTS 超时必须分段限时处理；下游失败保留原音频并转人工。
- 安全：不克隆未授权声纹；输出水印/元数据可追溯，日志脱敏并限制可下载音频范围。
- 交付与回滚：CI 跑 30 段固定音频的 CER、尾音截断与 P95 延迟；模型异常回滚上一版本。
- 可测验收：尾音截断 0、CER 相对基线下降 ≥20%、TTS 首包 P95 <1.5 秒；简历可写“示例目标：完成 30 段语音流水线，CER 9.09%，首包 P95 320 ms。”

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A：语音 AI 核心缩写速查

| 缩写 | 全称 | 用途 |
| --- | --- | --- |
| `ASR` | Automatic Speech Recognition | 语音转文字 |
| `TTS` | Text-to-Speech | 文字转语音 |
| `VAD` | Voice Activity Detection | 区分人声与静音/底噪 |
| `WER` / `CER` | Word / Character Error Rate | 英文词错率 / 中文字错率 |
| `AEC` | Acoustic Echo Cancellation | 声学回声消除 |
| `TN` / `G2P` | Text Normalization / Grapheme-to-Phoneme | 文本归一化 / 字素转音素 |
| `TTFB` | Time To First Byte | 首包音频响应延迟 |
| `PLC` | Packet Loss Concealment | 弱网丢包隐藏补偿 |

#### 附录 B：高频故障排查急救表

| 现象 | 常见根因 | 排查与解决 |
| --- | --- | --- |
| 识别结果像慢动作/乱码 | 采样率或位深 mismatch（如 48kHz 当 16kHz 喂入） | 用 `ffprobe` 校验并统一重采样为 `16kHz / mono / pcm_s16le` |
| 静音段反复输出“谢谢观看” | 长静音未接 VAD 或阈值过低 | 接入 Silero VAD 切段并调优 `min_speech_duration_ms` |
| 句首/句尾频繁吞字 | VAD `speech_pad_ms` 过小或阈值过高 | 前后增加 `200–300ms` 缓冲，略微下调触发阈值 |
| AI 自己打断自己循环说话 | 缺 AEC 回声消除或参考信号未对齐 | 检查硬件/浏览器 AEC 启用状态与参考信号时钟同步 |
| 打断后仍播 1 秒旧回答 | 客户端未清播放队列或无 `turn_id` 校验 | 打断触发立即清空本地 AudioBuffer，丢弃旧 `turn_id` 音频帧 |
| 弱网声音先卡再快进 | 使用 TCP WebSocket 产生队头阻塞 | 公网实时对讲改用 WebRTC（UDP + Opus） |

#### 附录 C：常见风险核对清单

1. 上线前核查是否保存了音频采集知情告知与脱敏定时清理机制。
2. 语音克隆类功能是否具备本人书面授权留存与活体随机口令验证。
3. 对外发布 AI 合成语音是否已明确标注来源。
4. 评测集是否覆盖否定词、金额、电话号、专有名词与真实噪声环境。
5. 实时语音链路是否实现客户端清缓冲 + 服务端取消生成的并发闭环。

#### R3 定向补强 · speech-ai-asr-tts-course

##### 反适用边界：什么时候不要用
WER 下降不代表人名、金额、否定或方言都安全；不同口音/听障语音/噪声要分层看，不用标准普通话平均值代替。TTS 不能克隆未授权声音，就算模型卡写了 research 也不是商业或冒充许可；合成音频要有来源与标识。ASR 的流畅纠错可能把“不要”改成“要”，关键指令需保留原始候选并二次确认。不能把公开演讲录音倒入第三方无留存协议服务；实时语音可改用流式输出并处理取消，不应无限等待整句才回应。模型对低资源语言有偏时，加人工通道而非强推自动结论。

##### 最小实践闭环：自己录一段数字与否定句
用本人合法录音，在安静与有背景声两种环境各读五句，包含日期、金额、姓名和拒绝词。记录原始 WAV/采样率、ASR 文本、时间戳与人工标准答案，按实体错误和 WER 分析；再用自己声音的 TTS 只生成教学片段，并标记合成。完成证据包括同意与保留、信噪比、设备/模型、混淆矩阵、数字/否定专项错误、TTS 相似度与自然度盲听、延迟、取消、隐私删除和无法运行时的缺失说明；不模拟领导人或他人紧急求助，不用真实客服通话。

##### 闭卷自测
<details class="qa-box">
<summary>1. 为什么 WER 相同也可能体验差异很大？</summary>
<p>错一个字可能是姓名或否定，影响完全不同；还要看关键词错误、延迟、分段、时间和置信度。</p>
</details>
<details class="qa-box">
<summary>2. 流式 ASR 如何减少延迟？</summary>
<p>按块增量解码并允许修正，但需管理重传、断句与尾延迟；不能把临时文本当最终确认。</p>
</details>
<details class="qa-box">
<summary>3. 声纹相似度能证明本人授权吗？</summary>
<p>不能。合成可欺骗相似度，授权应由可验证身份流程记录，输出标识和滥用防护另行设计。</p>
</details>

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

1. 识别率下降时，先检查音频采样率/声道/前置静音（统一 `16kHz 单声道 16-bit PCM`）与 VAD 静音切段，避免把包含大段空白的录音直接送入模型诱发幻觉复读。
2. 实时对话体验由端到端流式决定：VAD 端点检测 + 流式 ASR + LLM 首句短切送流式 TTS + 随时可打断（Barge-in）并立即清空本地播放缓冲区。
3. 严守合规红线：未经本人书面授权不得克隆他人声音，对外发布须显著标识 AI 合成语音。

### 二、常见事故复盘与排查顺序

> 典型事故：采样率搞混（16kHz 与 48kHz 错配）、双声道通话强行丢单轨漏掉一半对话、VAD 截断过激吞掉句尾字、未获本人授权克隆声音触发法律与诈骗风险。排查顺序：① `ffprobe` 校验采样率/声道/位深；② Audacity 检视波形与声道分离状态，调宽 VAD padding；③ 涉及声纹与克隆必须留存本人书面授权凭证。

### 三、随身工具箱与组合用法

- **`faster-whisper` / `FunASR`**：开源高速离线与流式中英文 ASR 工具
- **`Silero VAD`**：轻量级人声活动检测，过滤长静音并防幻觉
- **`Audacity` + `FFmpeg`**：波形检视、降噪拆轨与 `16kHz` 格式统一

> **组合用法口诀**：输入音频统一 `ffprobe` 验格式 → `ffmpeg` 重采样与响度归一 → VAD 留足首尾缓冲 → 除 WER/CER 外单独验收金额、否定词与热词 → 实时链路持续监控 TTFB 首包延迟。


### 精通级毕业验收项目与交付标准（语音 AI 工程：ASR 识别、TTS 合成与实时语音对话）

- **综合实战任务**：完成一次从数据切分、基线模型、训练/对齐/量化到离线评测与显存吞吐记录的实验闭环。要求用大白话准确解释本课核心概念并能独立演示。
- **安全与边界红线**：优先 `.safetensors` 权重，拒跑来源不明 `.pkl/.ckpt`。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 给出可复现随机种子、基线对比与误差分析（不只是刷单一高分） | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 数据泄漏导致指标虚高，或忽略上线推理显存/P99 延迟约束 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
