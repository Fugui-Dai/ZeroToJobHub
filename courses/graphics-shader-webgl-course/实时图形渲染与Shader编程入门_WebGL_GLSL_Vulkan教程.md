# 实时图形渲染与 Shader 编程入门：WebGL / GLSL / Vulkan（20 课 + 2 附录）

> **权威免费学习与规范**：[The Book of Shaders（互动神站）](https://thebookofshaders.com/) · [MDN WebGL](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API) · [MDN WebGPU](https://developer.mozilla.org/en-US/docs/Web/API/WebGPU_API) · [Khronos Vulkan](https://www.vulkan.org/)
> *定位说明：打通 **游戏 TA 技术美术、Web3D、Unity/Cocos 特效与车载仪表炫酷动效** 的底层图形钥匙！*

> **前置知识与本课定位**：建议先懂 [《数理逻辑桥接课》](../cs-math-logic-foundation/程序员与AI零基础数理逻辑桥接课.html)（向量/点积/矩阵）与 [《3D 建模与 XR 空间计算》](../spatial-3d-blender-xr/空间计算_Blender3D建模与数字孪生OpenXR入门教程.html)。

## 阶段一：渲染管线与片元着色器直觉（第 1–7 课）
### 第 1 课 `【核心必学】` GPU 渲染管线全景（顶点 → 光栅化 → 片元 → 屏幕上屏）
CPU 把三角形顶点喂给 GPU → **Vertex Shader（顶点着色器）** 定位置 → **光栅化** 切成像素候选 → **Fragment Shader（片元着色器）** 并行算出每个像素最终颜色！
### 第 2 课 `【核心必学】` 像素着色器实时实验台（UV / SDF / 波纹）
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `shader_preview_lab`。
### 第 3 课 `【核心必学】` `GLSL` 核心思维：不要写“我怎么画一条线”，要问“这个像素该是什么颜色？”
Shader 是 **并行函数**：屏幕 200 万个像素同时跑同一份短代码，输入只有当前坐标 `uv` 和时间 `u_time`！
### 第 4 课 `【核心必学】` `MVP` 三大矩阵变换（别怕矩阵！）
`Model`（把杯子放到桌子上）→ `View`（架好摄像机从哪看）→ `Projection`（近大远小透视压扁到屏幕！）。
### 第 5 课 `【核心必学】` 黄金 4 函数：`mix`、`clamp`、`step`、`smoothstep`
告别卡顿的 `if/else` 分支！用 `smoothstep` 画出丝滑抗锯齿边缘。
### 第 6 课 `【核心必学】` `SDF` 有向距离场（放大 100 倍不发虚！）
圆角卡片、玻璃拟态辉光、清晰文字渲染（MSDF）背后全靠 `SDF`！
### 第 7 课 `【核心必学】` 深度测试（Z-Buffer）、透明混合与渲染顺序
不透明物体先画（靠深度缓冲省算力！），**半透明玻璃物体必须从远到近排序后画**，否则遮挡穿帮！

<details>
<summary>自测：为什么写 Shader 时老手总是尽量少写 if/else 分支，改用 mix() 或 smoothstep()？</summary>
GPU 上一个 Warp/Wavefront 的几十个像素锁步同步执行，遇到动态分支会导致两边路径都要跑一遍（分支发散）拖慢帧率；连续数学函数更利于硬件并行。
</details>

## 阶段二：光照、PBR 与性能调优（第 8–14 课）
### 第 8 课 `【核心必学】` 点积算明暗（Lambert 漫反射）
`max(dot(normal, lightDir), 0.0)`：表面法线正对着灯光就是 `1`（最亮！），背着光就是 `0`（黑影！）。
### 第 9 课 `【核心必学】` 高光反射与菲涅尔效应（玻璃/水面边缘更亮！）
斜着看水面会变成镜子一样强烈反光，正着看能透到底——这就是菲涅尔 `Fresnel`！
### 第 10 课 `【核心必学】` PBR 基于物理渲染与 HDR/Bloom 泛光
能量守恒 + 粗糙度/金属度 + 后处理 Tone Mapping 色调映射防高光死白过曝。
### 第 11 课 `【核心必学】` `Draw Call` 瓶颈与合批（Batching / Instancing）
满屏 10,000 棵草绝别发 10,000 次绘制指令（CPU 会当场卡死！）；用 **GPU 实例化（Instancing）** 1 次画完！
### 第 12 课 `【核心必学】` `Overdraw` 过度绘制与移动端发热杀手
透明特效全屏叠 10 层，每个像素算 10 遍片元着色器，手机 3 分钟烫成暖手宝！
### 第 13 课 `【核心必学】` 纹理采样、`Mipmap` 与闪烁摩尔纹
远处缩小物体必须开 `Mipmap` 预生成小贴图，既防画面闪烁又省显存带宽！
### 第 14 课 `【核心必学】` `WebGL` vs **`WebGPU`** vs `Vulkan / Metal / DirectX 12`
Web 端兼容首选 WebGL2（未来逐步转向更强支持计算着色器的 **WebGPU**）；原生极致性能看 Vulkan（Android/Linux/PC）、Metal（Apple）、DX12（Windows）。

## 阶段三：跨界应用与通关实战（第 15–20 课）
### 第 15 课 `【核心必学】` 2D UI 滤镜与“液态玻璃 / 极光背景”原理
高斯模糊 + 菲涅尔边缘高光 + 噪声扰动，前端/车载 HMI 都能复刻高级质感！
### 第 16 课 `【核心必学】` 噪声函数（Value / Perlin / Simplex / fBm）
云朵、火焰、大理石纹理、程序化地形全部由平滑随机噪声层叠而生！
### 第 17 课 `【核心必学】` 调试神器：把中间变量直接当 RGB 画出来！
Shader 没有 `print()`！想查法线或 UV 对不对，直接输出 `gl_FragColor = vec4(normal * 0.5 + 0.5, 1.0);` 一眼看破！
### 第 18 课 `【核心必学】` Compute Shader（通用 GPU 计算直觉）
粒子系统十万颗火花模拟、图像后处理、端侧 AI 算子都能走 Compute Shader！
### 第 19 课 `【求职考证】` 技术美术（TA）与图形开发面试核心
MVP 矩阵、Lambert 点积、渲染管线、Draw Call/Overdraw 优化、透明度排序、Mipmap。
### 第 20 课 `【通关实战】` 在上方实验台观察并推导 3 种片元公式
结合本课实验台，理解 `uv`、`length(p)-r` 与 `sin(dist*freq)` 三行核心表达式即可写出动态渐变/圆环/水波！

<details>
<summary>自测：为什么半透明物体（如玻璃窗）如果不按从远到近顺序渲染就会出现诡异穿透？</summary>
半透明混合需要读取后面已经画好的背景颜色；如果先画近处玻璃并写入深度缓冲，远处物体在深度测试时就会被直接丢弃画不出来。
</details>

## 附录
### 附录 A GLSL 高频函数速查
- `dot(a,b)` 点积；`normalize(v)` 单位化；`mix(a,b,t)` 线性插值；`smoothstep(e0,e1,x)` 平滑阶跃；`length(p)` 向量长度。

### 附录 B 5 大图形性能杀手
1. 万级小物体不合批（Draw Call 爆炸）。
2. 全屏多层透明模糊叠加（Overdraw 发热掉帧）。
3. 忘记开纹理 `Mipmap` 与压缩格式。
4. Shader 里滥用高开销 `pow`/`if` 与动态循环。
5. 不释放不再使用的纹理/缓冲造成显存泄漏。

## 附录 C：最小可运行 GLSL 片段着色器（渐变 + 呼吸圆）
```glsl
precision mediump float;
uniform vec2 u_resolution;
uniform float u_time;

void main() {
    vec2 uv = (gl_FragCoord.xy - 0.5 * u_resolution.xy) / min(u_resolution.x, u_resolution.y);
    float r = 0.25 + 0.04 * sin(u_time * 3.0);
    float d = length(uv) - r;
    float mask = 1.0 - smoothstep(0.0, 0.015, d); // 抗锯齿平滑边缘！
    vec3 col = mix(vec3(0.06, 0.09, 0.16), vec3(0.22, 0.74, 0.97), mask);
    gl_FragColor = vec4(col, 1.0);
}
```
> **关键技巧**：`smoothstep` 是 Shader 抗锯齿与柔和光晕的灵魂函数，避免 `if (d < 0.0)` 产生的锯齿与 GPU 分支发散！

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 写片段着色器 Shader **少写 `if / else` 硬分支，多用 `mix / step / smoothstep / clamp`**（抗锯齿 + 避免 GPU warp 发散减速！）。
2. 调不出来黑屏别干瞪眼！**把中间变量直接当颜色输出到 `gl_FragColor = vec4(uv, 0.0, 1.0)`**——用眼睛直接“print”调试 GPU 像素值，10 秒锁定 Bug！
3. WebGL 页面切换销毁必手动 `deleteBuffer / deleteTexture / deleteProgram`，别等浏览器爆出 `CONTEXT_LOST_WEBGL`！

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：片元着色器里写大循环或分支导致手机 GPU 发烫暴卡、忘做 `normalize` 或伽马/线性空间混算导致光照像塑料灰蒙蒙、WebGL 报 `context lost` 黑屏。救火顺序：① 打开 Spector.js 抓一帧看 DrawCall 与 Uniform 参数；② 查颜色空间统一（sRGB 贴图转线性算光照再输出 sRGB）；③ 复杂计算尽量移到顶点着色器或贴图查表。

### 三、随身工具箱与老手组合口诀
- Spector.js（浏览器插件，一键抓取任意网页 WebGL 每一步绘制状态！）
- Shadertoy（验证灵感片段与学习全球顶级大神数学技巧）
- RenderDoc（抓帧逐像素回放调试）

> **组合用法口诀**：写 Shader 先从纯色 UV 渐变排错（红=U 绿=V）→ 用法线可视化快速定位朝向错 → 必监听 `webglcontextlost` 并做好释放。

### 四、「一招验真」带徒弟自检
- **通关动作**：手写一个片元着色器用红/绿通道直接输出模型 UV 或屏幕渐变，然后加上可控时间 `u_time` 驱动波纹动画并确保无编译告警。
