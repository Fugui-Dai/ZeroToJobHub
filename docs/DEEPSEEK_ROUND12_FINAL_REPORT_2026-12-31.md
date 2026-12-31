# ZeroToJobHub 第十二轮终审报告：其余 122 门技术课三阶实战补齐

> 任务：`R12-T1 ~ R12-T12`  
> 状态：`DONE`，等待 PM 终审  
> 完成日期：`2026-12-31`  
> 范围：`122` 门原生技术课（`dev 55`、`client 21`、`ai 26`、`hw 20`）

## 一、Gate 0 与总体结论

- 已确认 `docs/DEEPSEEK_ROUND11_FINAL_REPORT_2026-12-31.md` 存在，且 R11 收口基线 `verify_hub.py = PASS`。
- 本轮完成 `R12-T1 ~ R12-T10` 的 `122 / 122` 门课程；加上 R11 已完成的 `77` 门，全站 `199 / 199` 门原生技术课已全部达到「Lv1 零基础可跑 → Lv2 正规大厂分层目录/增量 → Lv3 准上线加固门禁」标准。
- 本轮未修改 R11 的 `77` 门、17 门镜像课、`practical-english-course`、`assets/*`、`scripts/*` 及其他受保护文件；受保护文件哈希复核 `protected_changed = 0`。
- 未新增或保留 `test_*.py` / `*.test.*` / `*.spec.*` 测试文件；未打开浏览器；未执行任何 `git add / commit / push / reset --hard`。

## 二、122 门结果与缺口闭合

| 任务 | Worker | 课程数 | Lv1 主块行数 | Lv2 主块行数 | 目录树最大列宽 | Lv3 条数 | 结果 |
|---|---|---:|---:|---:|---:|---:|---|
| R12-T1 | Worker-A | 14 | 28–55 | 17–32 | 70 | 7 | 完成 |
| R12-T2 | Worker-A | 14 | 29–64 | 21–45 | 55 | 7 | 完成 |
| R12-T3 | Worker-B | 14 | 26–64 | 19–35 | 53 | 6–7 | 完成 |
| R12-T4 | Worker-B | 13 | 28–65 | 22–44 | 62 | 6 | 完成 |
| R12-T5 | Worker-C | 11 | 33–61 | 20–40 | 67 | 6 | 完成 |
| R12-T6 | Worker-C | 10 | 31–62 | 19–39 | 63 | 6 | 完成 |
| R12-T7 | Worker-D | 13 | 25–33 | 15–22 | 53 | 6 | 完成 |
| R12-T8 | Worker-D | 13 | 25–39 | 15–32 | 52 | 6 | 完成 |
| R12-T9 | Worker-E | 10 | 28–60 | 19–34 | 61 | 6 | 完成 |
| R12-T10 | Worker-E | 10 | 26–48 | 16–40 | 54 | 6 | 完成 |

### 各任务课程清单

- **R12-T1（14）**：`html-css-js-foundation`、`css-modern-layout-course`、`tailwind-design-system-components`、`javascript-core-course`、`typescript-vue3-course`、`react-core-course`、`react-nextjs-echarts-course`、`wechat-miniprogram-cloud`、`mobile-h5-course`、`webpack-build-course`、`java-web-servlet-course`、`mybatis-plus-orm-course`、`spring-cloud-alibaba-course`、`kotlin-zero-to-job`。
- **R12-T2（14）**：`backend-zero-to-first-api`、`python-zero-to-job`、`python-fastapi-django-prod`、`nestjs-prisma-trpc-fullstack`、`serverless-cloudflare-workers-edge`、`wasm-edge-computing-course`、`go-backend-course`、`csharp-dotnet-course`、`php-laravel-modern-backend`、`regex-compiler-ast-course`、`rust-systems-course`、`websocket-realtime-course`、`cross-border-payment-stripe-applepay`、`api-gateway-mesh-traffic-governance`。
- **R12-T3（14）**：`high-availability-dr-chaos-engineering`、`backend-perf-troubleshooting-course`、`network-os-sysdesign-course`、`sqlite-local-first-course`、`oracle-database-course`、`database-migration-cdc-backup-dr`、`mq-search-distributed`、`kafka-deep-dive-course`、`elasticsearch-opensearch-course`、`clickhouse-olap-realtime-analytics`、`timeseries-db-prometheus-timescale`、`vector-db-pgvector-milvus-qdrant`、`dns-cdn-tls-https-edge-network`、`linux-server-ops-networking-tuning`。
- **R12-T4（13）**：`cicd-github-actions-ansible-course`、`cloud-arch-iac-finops-course`、`kubernetes-sre-course`、`observability-prometheus-grafana-otel`、`zero-trust-wireguard-ipv6-networking-course`、`selinux-linux-android-zero-to-master-course`、`frontend-testing-playwright-vitest`、`web-security-owasp-lab-course`、`python-sec-automation-course`、`llm-ai-security-prompt-injection-defense`、`threat-modeling-sdl-supply-chain-sec`、`desktop-reverse-engineering-lab`、`android-reverse-engineering-lab`。
- **R12-T5（11）**：`android-app-zero-to-pro`、`react-native-expo-new-arch-course`、`mobile-arch-mvi-modular-cicd`、`mobile-perf-apm-crash-optimization`、`qt-cpp-gui-course`、`jni-ndk-course`、`linux-android-driver-course`、`android-aosp-bsp-rk-allwinner`、`android-automotive-aaos-course`、`automotive-cockpit-multiscreen-voice`、`game-design-economy-level-math`。
- **R12-T6（10）**：`spatial-3d-blender-xr`、`godot-4-indie-game-dev`、`unreal-engine-5-blueprint-cpp`、`graphics-shader-webgl-course`、`vulkan-metal-dx12-modern-gpu`、`game-client-platforms-course`、`game-server-netcode-sync-anticheat`、`av-ffmpeg-webrtc-course`、`audio-dsp-acoustics-course`、`video-codec-player-arch-course`。
- **R12-T7（13）**：`ai-agent-usage-guide`、`vibe-coding-course`、`n8n-dify-coze-workflow-course`、`feishu-dingtalk-wecom-dev-course`、`ai-coding-ide-cursor-claudecode-course`、`enterprise-rag-knowledge-base-course`、`mcp-a2a-agent-evals-course`、`ai-app-architecture-llmops-gateway-course`、`multimodal-ai-office-audio-music-course`、`ai-video-generation-course`、`comfyui-workflow-mastery`、`ai-video-consistency-course`、`ml-math-optimization-deep-learning-course`。
- **R12-T8（13）**：`llm-pretraining-finetuning-lora-course`、`rl-llm-alignment-course`、`local-llm-vllm-sglang-course`、`gpu-cuda-triton-infra`、`model-compression-quantization-edge-ai-course`、`recsys-search-ranking-ads-algo-course`、`leetcode-interview-patterns-course`、`data-analysis-excel-bi`、`business-analytics-metrics-user-growth-course`、`statistics-ab-testing-causal-inference-course`、`python-pandas-polars-duckdb-analytics-course`、`bi-visualization-tableau-powerbi-dashboard-course`、`data-engineering-warehouse`。
- **R12-T9（10）**：`stm32-hal-rtos-baremetal-course`、`embedded-linux-yocto-uboot-bringup-course`、`drone-uav-course`、`robotics-ros2-course`、`iot-internet-of-things-course`、`esp32-arduino-micropython-zero-to-master-course`、`led-matrix-marquee-rgb-course`、`mqtt-protocol-zero-to-master-course`、`esp32-idf-lvgl-iot-firmware-course`、`esp32-cam-ai-voice-xiaozhi-course`。
- **R12-T10（10）**：`wireless-lpwan-nfc-uwb-rf-course`、`iot-cellular-solar-lowpower-course`、`smarthome-ha-esphome-nodered-course`、`iot-wechat-miniprogram-ble-provisioning-course`、`iot-smart-control-camera-uv-android-course`、`iot-nvr-rtsp-onvif-frigate-course`、`iiot-modbus-rs485-opcua-gateway-course`、`iot-cert-mass-production-course`、`industrial-plc-newenergy`、`new-energy-solar-bms-ev-charger-course`。

### 缺口闭合

- 原有 `<pre>` 代码的 `49` 门：保留原有好代码，仅补齐缺失的 Lv2 分层目录/增量代码、Lv3 加固清单、预期输出与真坑，不重复堆砌。
- 原缺代码的 `73` 门：在目标课节原位补齐 Lv1 + Lv2 + Lv3；未新增空壳课节号。
- `122 / 122` 门均有 `25–65` 行 Lv1 主代码块、`15–45` 行 Lv2 增量主代码块、`6–7` 条 Lv3 加固项、运行/预期输出、真实报错与修法、量化简历句；目录树最大显示宽度 `70` 列，未超过 `72` 列红线。
- 主代码块语言分布：Python、TypeScript/TSX、JavaScript、Java、Kotlin、Go、C#、PHP、Rust、Bash、SQL、YAML、C/C++、GDScript、GLSL、HTML/CSS 等均与课程技术栈匹配。

## 三、Triple-Pass 三次独立检查

| 检查 | 关键证据 | 结论 |
|---|---|---|
| Pass 1 完整度与运行验证 | `122/122` 目标课节结构有效；`244` 个主代码块中 `177` 个实机运行/编译验证、`38` 个追加通过语法/静态校验、`28` 个因缺工具链/SDK/内核树未实机、`1` 个为预期外部服务不可用；`216` 个通过语法/静态校验（含实机 `177` 个），`failed_blocks = 0`。 | PASS |
| Pass 2 安全、反复制与可读性 | `invalid = 0`、`banned = 0`、`safety = 0`、`sparse_comments = 0`、`resume_placeholder = 0`、跨课完全相同代码块组 `>=2` 为 `0`、近似重复对 `>=0.72` 为 `0`、三门以上重复段落为 `0`、`protected_changed = 0`；关键行均有中文 why 注释。 | PASS |
| Pass 3 资产保活与全站门禁 | 目标课 `cards = toc = total = 3960`；目标 `inline_illus = 83` 守恒、`origin_cards = 122`、`prereq_card = 122`；全站 `inline_illus = 329`、`origin_cards = 353`、`prereq_card = 335`、`ztjh-deepdive open = 72`；目标 `ext_scripts = 0`、`comment_leak = 0`；全站 `unified-theme.css?v=20` 与 `reader-chrome.js?v=13` 未降级。 | PASS |

### QA 退回与修正记录

- 独立 QA 首轮发现 `9` 门课程 Lv2 目录树部分注释行显示宽度 `73–85 > 72`：`react-native-expo-new-arch-course`、`mobile-arch-mvi-modular-cicd`、`qt-cpp-gui-course`、`jni-ndk-course`、`linux-android-driver-course`、`android-aosp-bsp-rk-allwinner`、`android-automotive-aaos-course`、`video-codec-player-arch-course`、`embedded-linux-yocto-uboot-bringup-course`。
- 已精简这 9 门目录树注释并精准重建，保留既有内联图解；QA 复跑：`invalid_courses = 0`、`error_count = 0`、`protected_changed = []`。

## 四、运行验证与未实机工具链清单

### 已执行/已通过

- `244` 个主代码块中，`177` 个完成实机运行/编译，另有 `38` 个追加通过语法/静态校验；`28` 个因缺少工具链或外部 SDK 未实机，`1` 个为预期外部服务不可用，失败为 `0`。
- Python 主代码块在 Python 3.11 环境中 `115 / 118` 块实跑通过，另 `3` 块分别为缺 FastAPI 依赖、缺 Elasticsearch/OpenSearch 服务及有意验证的无本地模型服务错误路径；TypeScript/JavaScript 相关块通过 Node 实际执行或 `node --check` / 类型剥离语法校验。
- C/C++ 块通过本机 `gcc`/`g++` 编译运行或仅编译检查；Java 块通过 `javac` 编译（依赖缺失的 Servlet/Spring/MyBatis 块做语法检查并注明缺库）；Bash 块通过 `bash -n` 语法检查 `26` 块；YAML 块经解析器解析 `5` 块；SQL 块通过静态结构/方言检查，其中 SQLite 相关块已实际执行。
- `jni-ndk-course` 的 JNI C++ 翻译单元完成 NDK 语法-only 检查并明确标注未上真机；`python` 服务类块有 `1` 个因预期外部服务不可用按设计记录，不是失败。

### 未实机编译/运行（已在 QA 结果中逐块标注原因）

- 本机缺少编译器/运行时：Kotlin `8` 块、Go `2` 块、C# `2` 块、PHP `2` 块、Rust `2` 块、GDScript `2` 块、GLSL `1` 块、TSX `1` 块。
- 需要外部 SDK/内核树/服务：Qt 6/MOC `1` 块、Unreal Engine 5 `1` 块、Arduino/ESP-IDF/LVGL `1` 块、Linux 内核构建树 `2` 块、Oracle `2` 块、PostgreSQL/TimescaleDB `2` 块、ClickHouse `2` 块、Elasticsearch/OpenSearch `1` 块、Playwright `1` 块、k6 `1` 块、Spring/Servlet/MyBatis 外部库 `3` 块、FastAPI `1` 块等。
- 浏览器渲染/DOM 类块因题面禁止打开浏览器，仅做 HTML/CSS 平衡与 Node 语法检查（HTML `5` 块、CSS `2` 块、浏览器 DOM JS `4` 块）。

## 五、三门不同领域原文抽样（Lv1 主代码块全文）

### 1. dev 后端｜`serverless-cloudflare-workers-edge`（TypeScript，运行时已通过）

```ts
const encoder = new TextEncoder();

function toHex(buffer: ArrayBuffer): string {
  // 转十六进制保持与供应商签名头完全同构，避免大小写比较误判
  return Array.from(new Uint8Array(buffer))
    .map(byte => byte.toString(16).padStart(2, "0"))
    .join("");
}

async function sign(secret: string, timestamp: string, body: string) {
  const key = await crypto.subtle.importKey(
    "raw", encoder.encode(secret),
    { name: "HMAC", hash: "SHA-256" }, false, ["sign"],
  );
  // 时间戳参与签名，让截获的旧报文不能在数小时后重放
  const message = encoder.encode(`${timestamp}.${body}`);
  return toHex(await crypto.subtle.sign("HMAC", key, message));
}

export async function verify(
  secret: string, timestamp: string, signature: string, body: string,
  nowSeconds = Math.floor(Date.now() / 1000),
) {
  const issuedAt = Number(timestamp);
  if (!Number.isInteger(issuedAt) || Math.abs(nowSeconds - issuedAt) > 300) {
    return { ok: false, reason: "stale_timestamp" };
  }
  const expected = await sign(secret, timestamp, body);
  // 先比长度再逐字节异或累计，避免字符串提前返回泄漏匹配位置
  let diff = expected.length ^ signature.length;
  for (let index = 0; index < expected.length; index += 1) {
    diff |= expected.charCodeAt(index) ^ (signature.charCodeAt(index) || 0);
  }
  return diff === 0 ? { ok: true } : { ok: false, reason: "bad_signature" };
}

if (globalThis.process?.argv?.[1]?.endsWith("worker.ts")) {
  const body = '{"event":"payment.succeeded","id":"evt_01"}';
  const ts = "1798761600";
  const sig = await sign("demo-only-not-production", ts, body);
  console.log(await verify("demo-only-not-production", ts, sig, body, 1798761650));
  console.log(await verify("wrong-demo-secret", ts, sig, body, 1798761650));
}
```

### 2. ai 深度学习数学｜`ml-math-optimization-deep-learning-course`（Python，运行时已通过）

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

### 3. hw 嵌入式固件｜`esp32-idf-lvgl-iot-firmware-course`（C++，运行时已通过）

```cpp
#include <iomanip>
#include <iostream>

struct FramePlan {
    int width;
    int height;
    int bytes_per_pixel;
    int buffers;
    double bus_mhz;
    double protocol_efficiency;
    long psram_bytes;
};

bool check_plan(const FramePlan& p, double& fb_kb, double& frame_ms) {
    const long one_frame = static_cast<long>(p.width) * p.height * p.bytes_per_pixel;
    const long fb_bytes = one_frame * p.buffers;
    fb_kb = fb_bytes / 1024.0;
    // 按总线频率和协议有效带宽估算整帧发送耗时
    frame_ms = one_frame * p.protocol_efficiency / (p.bus_mhz * 1.0e6) * 1000.0;
    // 双缓冲必须放进PSRAM，单帧耗时必须小于16.7毫秒
    return fb_bytes <= p.psram_bytes && p.buffers >= 2 && frame_ms < 16.7;
}

int main() {
    FramePlan plan{480, 480, 2, 2, 40.0, 0.85, 8L * 1024 * 1024};
    double fb_kb = 0.0;
    double frame_ms = 0.0;
    const bool ok = check_plan(plan, fb_kb, frame_ms);
    std::cout << std::fixed << std::setprecision(2)
              << "fb=" << fb_kb << "KB frame=" << frame_ms
              << "ms " << (ok ? "PASS" : "FAIL") << "\n";
    return ok ? 0 : 2;
}
```

## 六、收口命令实测与体积

- `inject_origins.py`：首次 T12 恢复 `updated=94 / 353, missing=0`；Final-Integrator 独立幂等复跑为 `updated=0 / 353, missing=0`。
- `build_catalog.py`：`[OK] courses=353 (IT=216, hobby=137), lessons=11432, total_size=102.11MB, catalog.js=580.8KB, course-details.js=562.6KB, search-index.js=1618.8KB (17138 headings)`。
- `release_check.py --check-only`：CSS 4 文件花括号平衡，`node --check` 5 个运行时代码文件通过，`[OK] release_check --check-only passed`。
- `index.html`：`data/catalog.js?v=784c35ab` 已同步，`statTotalLessons = 11,432`。
- `courses/` 实测：`107,072,776` 字节 = `102.112556 MiB`（`build_catalog.py` 显示 `102.11MB`）；相对 R11 基线 `105,418,383` 字节，增量 `1,654,393` 字节 = `1.578 MiB`，低于 `+6.0 MB` 与绝对上限 `109.5 MB`。

### `verify_hub.py` 原样输出

```text
Verified HTML files scanned: 665
Courses: 353 (IT=216, hobby=137), Lessons=11432, Size=102.11MB
Unique done keys: 353 / 353
External scripts: 0, gstatic remnants: 0
Scratch source path absent on this Windows user (skipped); mirrored courses intact in courses/: 17/17
PASS: ZeroToJobHub static portal passed all checks!
```

## 七、边界确认

- 仅修改 R12 指定 `122` 门课程的章节 Markdown/构建 HTML，以及收口生成的 `data/catalog.js`、`data/catalog.json`、`data/course-details.js`、`data/search-index.js`、`index.html` 哈希与 `docs/deepseek_round12_state.json`、本报告。
- `17` 门镜像/数据驱动课与 R11 的 `77` 门均未改动，哈希基线复核 `protected_changed = 0`。
- 未改动 `tracks` / `order` / `roadmaps` / `course-origins.json` / `assets/*` / `scripts/*`；未打开浏览器；未执行 `git add / commit / push / reset --hard`。

R12-T1 ~ R12-T12 全部完成并完成三次自检，请 PM 终审。
