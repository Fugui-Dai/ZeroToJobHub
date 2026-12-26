# WebAssembly（Wasm）与边缘计算工程入门（20 课 + 2 附录）

> **官方权威文档直链**：[WebAssembly 官网](https://webassembly.org/) · [MDN WebAssembly](https://developer.mozilla.org/en-US/docs/WebAssembly) · [WASI 官方规范](https://wasi.dev/) · [Wasmtime 运行时](https://wasmtime.dev/) · [Cloudflare Workers 文档](https://developers.cloudflare.com/workers/)
> *安全提示：Wasm 是受控沙箱，但**依然要严格控制传入内存边界、CPU 执行时长与第三方插件权限**；切勿在无隔离下给不受信任 Wasm 授宿主文件/网络全权！*

> **前置知识与本课定位**：建议先懂 [《HTML/CSS/JS》](../html-css-js-foundation/HTML_CSS_JS_零基础到实战教程.html) 及 [《Rust》](../rust-systems-course/Rust与内存安全系统开发实战教程.html) 或 [《C 语言》](../c-zero-to-job/index.html)。本课讲透“为什么 Figma/Photoshop/FFmpeg 能直接搬进浏览器，以及代码怎么跑到离用户最近的边缘节点！”

## 阶段一：WebAssembly 核心真相（第 1–6 课）
### 第 1 课 `【核心必学】` Wasm 不是用来“取代 JavaScript”的！
**纠偏**：别听谣言说“有了 Wasm 就不用学 JS 了”！**Wasm 负责啃重计算（音视频解码、图像处理、CAD、PDF、密码学、本地数据库），JS/TS 继续负责 DOM、界面交互与业务胶水！**
### 第 2 课 `【核心必学】` 什么是安全沙箱与接近原生的速度？
Wasm 是一种紧凑的 **二进制栈式字节码**，启动极快（毫秒级！），内存被关在独立的线性 `ArrayBuffer` 沙箱里，越界直接 trap 拦截不伤浏览器宿主！
### 第 3 课 `【核心必学】` 浏览器里怎么跑第一个 Wasm 模块？
用 `WebAssembly.instantiateStreaming(fetch("mod.wasm"), imports)` **边下载边编译**，首屏初始化飞快！
### 第 4 课 `【核心必学】` 用 Rust（`wasm-pack`）编译出极简 Wasm
比手工写 WAT 汇编舒服一万倍：`#[wasm_bindgen]` 自动帮你生成 JS/TS 类型声明胶水！
### 第 5 课 `【核心必学】` 用 C/C++（`Emscripten`）把老库搬进网页
FFmpeg、SQLite、OpenCV、大型游戏引擎就是靠这套路径直接运行在浏览器里！
### 第 6 课 `【核心必学】` 最大的性能坑：高频跨越 JS ↔ Wasm 边界！
每次逐个字符/像素跨界传参都有序列化开销！**黄金原则：一次把整块图像/字节数组放进线性内存批处理完，再一次性返回结果！**

<details>
<summary>自测：为什么很多人把“100 行普通表单校验”改成 Wasm，速度反而没变快还把包搞大了？</summary>
因为 JS 引擎（V8）对轻量业务已经优化得极快，加上下载/编译 Wasm 运行时与跨边界拷贝数据的开销，小逻辑反而亏本！Wasm 只适合重计算、跨语言复用和隔离插件沙箱。
</details>

## 阶段二：走出浏览器——`WASI` 与安全插件（第 7–12 课）
### 第 7 课 `【核心必学】` `WASI`：让 Wasm 在服务器也能跑
没有浏览器 DOM，怎么读写文件和时钟？`WASI` 定义了一套 **基于能力（Capability-based）最小授权** 的系统接口——你不显式挂目录，它连根毛都读不到！
### 第 8 课 `【核心必学】` Wasm vs Docker 容器（谁替代谁？）
Docker 打包完整 OS 用户态（几十到几百 MB，冷启动百毫秒级）；**Wasm 只有几百 KB–几 MB，冷启动 < 1ms！** 两者互补：传统重服务继续 Docker，轻量多租户函数/插件用 Wasm！
### 第 9 课 `【进阶精通】` 用 Wasm 给 SaaS 产品做“安全第三方插件机制”
电商/监控/数据库系统允许用户上传自定义小插件，用 **Wasmtime** 跑并限制内存上限与 Fuel（CPU 步数），既灵活又防把宿主干翻！
### 第 10 课 `【进阶精通】` Wasm Component Model 与多语言互通直觉
未来让 Python/Rust/Go/JS 模块像乐高一样跨语言零胶水拼装。
### 第 11 课 `【核心必学】` 浏览器本地数据库与端侧 AI（`SQLite-Wasm` / `WebGPU`）
离线优先应用（Local-First）把数据库直接放进浏览器 OPFS 持久化，配合 `WebGPU` 还能在网页里跑轻量 AI 推理！
### 第 12 课 `【核心必学】` 体积瘦身与多线程（`Web Worker` + `SharedArrayBuffer`）
别把重计算卡死浏览器 UI 主线程——放进 **`Web Worker`** 里跑！开启多线程需配置跨域隔离响应头 `COOP/COEP`。

## 阶段三：边缘计算工程（Edge Computing）（第 13–20 课）
### 第 13 课 `【核心必学】` 什么是边缘计算？为什么不是所有东西都回中心机房！
物理光速是有极限的！把 **静态资源、鉴权路由、A/B 分流、轻计算、IoT 预过滤** 放到全球 200+ 个离用户最近的边缘节点，延迟从 200ms 压到 20ms！
### 第 14 课 `【核心必学】` Serverless Edge 运行时特点（V8 Isolates / Wasm）
零冷启动、全球分发，但 **受限于极短 CPU 时间、无长期内存状态、不能随便开传统 TCP 数据库长连接**！
### 第 15 课 `【核心必学】` 边缘计算适合 vs 不适合什么？
- **绝配**：CDN 重写、边缘鉴权 JWT、地域跳转、灰度分流、图片缩放、轻量缓存；
- **大坑**：跨洋高频查远端单个 MySQL（用户离边缘近了，但边缘每次要跑回大洋彼岸查 5 次 SQL，反而更慢！）。
### 第 16 课 `【核心必学】` 边缘缓存策略（`Cache-Control` / `stale-while-revalidate`）
用对 1 行 HTTP 缓存头，能省下 90% 源站算力费用！
### 第 17 课 `【核心必学】` 物联网/工厂里的“端-边-云”协同
工厂摄像头 100 路高清流全上传云端宽带必炸！先在工厂 **边缘盒子** 做检测过滤，只把报警截图和结构化指标传上云！
### 第 18 课 `【核心必学】` 边缘安全：DDoS 清洗、WAF 与 Rate Limit
在恶意流量还没摸到你脆弱源站前，就在边缘节点直接拦下。
### 第 19 课 `【核心必学】` 本地调试与成本防爆提醒
按请求量/流量计费的边缘函数，务必设 **预算告警与防死循环调用上限**，避免某天一个 Bug 无限自调账单爆炸！
### 第 20 课 `【通关实战】` 架构纸面演练：给你的全栈站加一层“边缘加速 + 缓存”
标出哪些接口可以缓存、哪些鉴权可下沉边缘、哪些重计算（如客户端 PDF/图像压缩）可搬进浏览器 Wasm！

<details>
<summary>自测：你的网站部署在边缘节点，但每次请求都要来回查 6 次位于另一洲的单个中心 MySQL，访问会变快还是更慢？</summary>
通常会更慢！因为 6 次跨洲数据库往返延迟远超用户到边缘省下的几十毫秒。正确做法是在边缘缓存、就近只读副本或合并接口减少往返次数。
</details>

## 附录
### 附录 A 关键概念速查
- **`Wasm`**：浏览器/沙箱紧凑二进制格式；**`WASI`**：浏览器外系统能力接口；**`V8 Isolate`**：轻量化隔离运行时；**`COOP/COEP`**：多线程共享内存必需的安全头。

### 附录 B 5 大常见误区
1. 以为 Wasm 会彻底取代 JavaScript。
2. 细碎逻辑高频跨 JS↔Wasm 边界反而拖慢速度。
3. 把重计算放主线程把网页 UI 冻住。
4. 边缘节点配远端数据库高频串行查询。
5. 忽略边缘按量计费死循环防爆预算限额。

### 附录 C：Rust `wasm-bindgen` 批量计算与浏览器调用对比模板

```rust
// src/lib.rs：一次传入整块切片在 Wasm 内算完，避免循环频繁跨 JS↔Wasm 边界
use wasm_bindgen::prelude::*;

#[wasm_bindgen]
pub fn sum_squares(nums: &[f64]) -> f64 {
    nums.iter().map(|x| x * x).sum()
}
```

```javascript
// 前端批量调用（一次跨界传 Float64Array）
import init, { sum_squares } from './pkg/my_math.js';

await init();
const buf = new Float64Array(100_000).map((_, i) => i * 0.1);
console.log(sum_squares(buf));
```

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. Wasm 不是来替代普通 CRUD JS 业务的！只有 **计算密集（音视频/图像/加解密/CAD 核）或强沙箱插件隔离** 才值得上，否则 JS ↔ Wasm 频繁跨越边界拷贝数据反而更慢！
2. 打包浏览器端 `.wasm` 体积必过 **`wasm-opt -Oz`** 瘦身并开 Brotli 压缩，能轻松砍掉 40%–60% 体积。
3. 边缘计算（Cloudflare Workers 等）冷启动虽快但受严格 CPU 毫秒与内存配额限制，数据库优先配就近只读副本或 HTTP 无连接池协议。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：把高频率小调用疯狂跨 JS ↔ Wasm 边界导致序列化开销比原生 JS 还慢、忽视边缘运行时没有 Node `fs`/长连接限制导致部署报错。救火顺序：① 先测跨界调用次数与耗时，把批量计算打包进一次 Wasm 调用；② 用 `wasm-opt -Oz` 瘦身包体积；③ 部署前核查边缘平台 API 兼容表。

### 三、随身工具箱与老手组合口诀
- wasm-pack / Binaryen (`wasm-opt`)（Rust → Wasm 构建与极致体积优化）
- wrangler（本地模拟并一键发布边缘 Worker）
- Wasmtime（服务端安全沙箱运行 Wasm 插件）

> **组合用法口诀**：CPU 密集整块丢进 Wasm、DOM/IO 留在 JS → 必测首屏加载时间与冷启动耗时 → 边缘函数严格遵守无状态与短超时约束。

### 四、「一招验真」带徒弟自检
- **通关动作**：对比同一段计算任务“每次循环跨界调 Wasm 10 万次”与“一次传入数组在 Wasm 内算完”的耗时差异，并测出 gzip 后 `.wasm` 真实体积。
