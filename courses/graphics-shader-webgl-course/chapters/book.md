# 实时图形渲染与 Shader 编程入门：WebGL / GLSL / Vulkan（28 课 + 2 附录）


> **权威免费学习与规范**：[The Book of Shaders（互动神站）](https://thebookofshaders.com/) · [MDN WebGL](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API) · [MDN WebGPU](https://developer.mozilla.org/en-US/docs/Web/API/WebGPU_API) · [Khronos Vulkan](https://www.vulkan.org/)
> *定位说明：打通 **游戏 TA 技术美术、Web3D、Unity/Cocos 特效与车载仪表炫酷动效** 的底层图形钥匙！*

> **前置知识与本课定位**：建议先懂 [《数理逻辑桥接课》](../cs-math-logic-foundation/程序员与AI零基础数理逻辑桥接课.html)（向量/点积/矩阵）与 [《3D 建模与 XR 空间计算》](../spatial-3d-blender-xr/空间计算_Blender3D建模与数字孪生OpenXR入门教程.html)。

> *合规与证据提醒*：Shader 性能、色彩空间和 WebGL/WebGPU 能力必须按目标设备与官方规范核对；参考代码与纹理要核对许可证。不要伪造 FPS，过强闪光效果需提供关闭选项。

**五阶学习路线**

| 阶段 | 重点 | 验收产物 |
| --- | --- | --- |
| 零基础 | 建立术语、坐标与最小闭环 | 可复现的入门练习 |
| 入门 | 掌握核心工具与表现 | 可运行/可预览小样 |
| 进阶 | 连接真实工程与调试 | 单变量优化记录 |
| 深入 | 处理边界、故障与系统协作 | 故障样本与架构说明 |
| 精通 | 发布、资产治理与作品集 | 包/资产与复盘证据 |

## 阶段一：零基础：渲染管线与片元直觉（第 1–5 课）

### 第 1 课 `【核心必学】` GPU 渲染管线全景（顶点 → 光栅化 → 片元 → 屏幕上屏）
> **大白话类比**：把 3D 渲染想象成一家流水线印刷厂——CPU 先把 3D 模型的三角纸板顶点清单送进 GPU，经过四大车间 16 毫秒内印出一张 60fps 画面：
1. **顶点着色器（Vertex Shader）**：把每个 3D 顶点搬运、旋转、投影到屏幕二维坐标系里；
2. **图元装配与光栅化（Rasterization）**：把三个顶点连成三角形，算出它覆盖了屏幕上哪几万个像素格子；
3. **片元着色器（Fragment Shader）**：GPU 几千个核心**同时并行**给每个像素格子刷上最终颜色（贴图、光照、阴影都在这里算）；
4. **深度/混合测试 → 写入帧缓冲**：决定近处物体盖住远处物体，最终送给显示器发光。

### 第 2 课 `【核心必学】` 像素着色器实时实验台（UV / SDF / 波纹）
无需配任何编译环境，直接在下方交互实验台切换 `UV 渐变 / SDF 圆环 / 动态波纹` 模式，亲眼看看几行数学公式怎样同时驱动整块画布的所有像素：
<!-- WIDGET:shader_preview_lab -->

### 第 3 课 `【核心必学】` `GLSL` 核心思维：不要写“我怎么画一条线”，要问“这个像素该是什么颜色？”
- **思维大转弯**：学 Canvas 2D 时你是拿一支画笔从 `(0,0)` 画到 `(100,100)`（串行思维）；写 Shader 时，GPU 同时雇了 **200 万个互不相识的小画工**（每个像素一个），他们拿到的唯一信息是“我站在屏幕哪个坐标 `uv` + 当前是第几秒 `u_time`”，每个人只负责回答一个问题：**“我脚下这个点该涂什么 RGB 颜色？”**
- **归一化坐标 `uv`**：把像素坐标除以分辨率映射到 `[0.0, 1.0]`，这样不管 1080P 还是 4K 屏幕效果完全一致（画正圆时别忘了乘上宽高比 `aspect` 修正拉伸）。

### 第 4 课 `【核心必学】` `MVP` 三大矩阵变换（别怕矩阵）
> **大白话类比**：拍一部电影只需要摆好三件事，每件事对应一次矩阵乘法（`gl_Position = P * V * M * vec4(pos, 1.0)`）：
- **`Model`（模型矩阵）**：把演员/杯子从工厂原点摆到片场桌子上（平移、旋转、缩放）；
- **`View`（视图矩阵）**：把摄像机架在片场哪个角度、朝哪边看（本质是把整个世界反向搬到摄像机面前）；
- **`Projection`（投影矩阵）**：决定用广角镜头还是长焦镜头——**透视投影（Perspective）**实现近大远小，**正交投影（Orthographic）**常用于 2D UI 和 CAD 工程图。

### 第 5 课 `【核心必学】` 黄金 4 函数：`mix`、`clamp`、`step`、`smoothstep`
写 Shader 最常用的 4 个内置函数，既消除锯齿又避免卡顿的 `if/else` 分支：
| 函数 | 大白话作用 | 常见用法示例 |
| --- | --- | --- |
| `clamp(x, a, b)` | 把数值死死锁在 `[a, b]` 区间内防爆出界 | `clamp(light, 0.0, 1.0)` 防颜色过曝 |
| `mix(a, b, t)` | 按比例 `t` 在颜色/数值 `a` 和 `b` 之间平滑混合 | `mix(skyColor, fogColor, dist)` 做远景雾效 |
| `step(edge, x)` | 硬阶跃：`x < edge` 返回 `0.0`，否则 `1.0` | 快速切硬边遮罩（无 `if` 分支） |
| `smoothstep(e0, e1, x)` | 在 `[e0, e1]` 间做 S 形柔滑过渡 | 画出丝滑抗锯齿圆环与柔光边缘 |

## 阶段二：入门：光照、材质与图形数学（第 6–11 课）

### 第 6 课 `【核心必学】` `SDF` 有向距离场（放大 100 倍不发虚）
> **大白话类比**：普通图片像拼豆豆，放大 10 倍全是马赛克；**SDF（Signed Distance Field）**则是给屏幕上每个点写一条数学规则：“你距离图形边缘还有多远？**在图形内部为负，边界上为 `0`，外部为正**。”
- **极简画圆公式**：`float d = length(p) - r;` → `d < 0` 在圆内！只要配合 `smoothstep(0.0, 0.01, d)`，无论放大到 8K 大屏还是做发光描边、圆角卡片、玻璃拟态辉光、高清字体（MSDF），边缘永远锐利如刀。

### 第 7 课 `【核心必学】` 深度测试（Z-Buffer）、透明混合与渲染顺序
- **深度缓冲（Z-Buffer）**：屏幕每个像素背后都配一张“最近距离登记表”。不透明物体渲染时，先比较新像素是否比登记表更近，被挡住的直接扔掉——所以**不透明物体怎么乱序画都不会穿帮**，甚至推荐从近到远画省下被遮挡像素的算力！
- **半透明混合大坑**：玻璃/烟雾需要透过自己看到后面的背景，**必须关闭深度写入（`depthMask(false)`）并按从远到近严格排序渲染**，否则先画的近处玻璃会把远处物体误判为“已被挡住”直接吃掉！

### 第 8 课 `【核心必学】` 点积算明暗（Lambert 漫反射）
> **大白话类比**：拿手电筒照一块木板——光束**垂直直射**板面时最亮，**斜着擦过去**时变暗，**照在背面**时全黑。
- **一行核心数学**：把表面朝向单位向量 `N`（法线）和指向光源的单位向量 `L` 做点积：`float diff = max(dot(N, L), 0.0);`——正对着就是 `1.0`，垂直擦边就是 `0.0`，背面被 `max(..., 0.0)` 截断为 `0.0`，再加上一点点环境光 `ambient` 防暗部死黑。

### 第 9 课 `【核心必学】` 高光反射与菲涅尔效应（玻璃/水面边缘更亮）
- **高光（Specular / Blinn-Phong）**：计算视线方向与光线方向的半程向量 `H = normalize(L + V)`，用 `pow(max(dot(N, H), 0.0), shininess)` 控制高光点大小——金属/瓷器指数大（高光锐利），木头指数小（高光发散）。
- **菲涅尔效应（Fresnel）**：低头垂直看池塘能看清池底鹅卵石，斜着望向远处湖面却像一面耀眼的镜子！几乎所有真实材质在掠射角边缘都会反射变强，用 `pow(1.0 - max(dot(N, V), 0.0), 5.0)`（Schlick 近似）就能立刻让 3D 球体、玻璃和角色轮廓拥有高级边缘光。

### 第 10 课 `【核心必学】` PBR 基于物理渲染与 HDR/Bloom 泛光
- **告别“塑料感”**：老式光照靠美工瞎调 RGB 颜色，换个场景就发假；**PBR（Physically Based Rendering）**遵守能量守恒定律（反射光绝不超过入射光），只用 **`BaseColor（反照率）+ Metallic（金属度）+ Roughness（粗糙度）`** 三个物理参数就能在任意光环境下逼真渲染。
- **HDR 与 Tone Mapping**：太阳光亮度可达 `10.0` 以上（远超屏幕上限 `1.0`），把超高亮度提取做模糊叠加就是酷炫的 **Bloom 辉光**，最后必须经过 **ACES Tone Mapping 色调映射** 温柔压回 `[0, 1]`，否则亮部直接死白一片。

### 第 11 课 `【核心必学】` `Draw Call` 瓶颈与合批（Batching / Instancing）
> **大白话类比**：搬 10,000 块砖头，如果你每拿 1 块砖就喊一次卡车司机发车（10,000 次 `Draw Call`），CPU 喊破嗓子帧率跌到 5fps，GPU 却在旁边闲得打哈欠。
- **核心解法**：1) 静态小物件合并成大网格 + 共用图集贴图（Static Batching）；2) 满屏草地、树木、弹幕粒子用 **GPU 实例化（`drawElementsInstanced`）**，CPU 只发 **1 次指令** + 一份坐标数组，GPU 一瞬间画完上万份。

## 阶段三：进阶：跨界应用与图形调试（第 12–17 课）

### 第 12 课 `【核心必学】` `Overdraw` 过度绘制与移动端发热杀手
- **什么是 Overdraw**：同一颗屏幕像素在一帧内被先后重画了 8–10 遍（常见于全屏叠多层半透明粒子特效、大面积带透明通道的 UI 弹窗、毛玻璃模糊层）。
- **为什么手机发烫掉帧**：移动端 GPU 内存带宽远小于桌面显卡，大量无用片元反复读写帧缓冲会瞬间拉满功耗。优化招数：及时剔除透明空白区域（紧贴轮廓网格）、控制粒子叠加层数、能用半分辨率算模糊就绝不跑全屏 4K 模糊。

### 第 13 课 `【核心必学】` 纹理采样、`Mipmap` 与闪烁摩尔纹
- **为什么远处的网格地板会疯狂闪烁噪点**：一张 2048×2048 的高清贴图缩到远处只占 20×20 像素时，相邻两像素采样跨度过大产生严重混叠（Aliasing / 摩尔纹），且 GPU 纹理缓存疯狂失效。
- **一键神招 `Mipmap`**：提前把贴图按 `1/2 → 1/4 → 1/8` 缩好一整套金字塔（只多占 33% 显存），远处自动采小图，既彻底消灭闪烁又大幅提升帧率！移动端记得配合压缩纹理（ASTC / ETC2）降显存占用。

### 第 14 课 `【核心必学】` `WebGL` vs `WebGPU` vs `Vulkan / Metal / DirectX 12`
一张表看清现代图形 API 怎么选：
| 图形 API | 平台生态 | 特点与适用定位 |
| --- | --- | --- |
| **WebGL 2** | 全平台浏览器 | 兼容性最稳（Three.js / Babylon.js 现役主力），缺点是不支持 Compute Shader |
| **WebGPU** | 现代 Chrome/Safari/Edge | 下一代 Web 图形标准，**原生支持 Compute Shader**，能直接在浏览器跑本地 WebLLM 与十万粒子。 |
| **Vulkan / Metal / DX12** | Android&Linux / Apple / Win | 原生底层显式控制 API，性能极限最高但代码样板极多，普通业务推荐借引擎间接驾驭 |

### 第 15 课 `【核心必学】` 2D UI 滤镜与“液态玻璃 / 极光背景”原理
别以为 Shader 只能做 3D 游戏！现代旗舰 App、车载智能座舱 HMI 与极光动效全靠 2D 片元特效：
- **极光流光背景**：3–4 个随 `u_time` 缓慢游走的柔边径向圆（`smoothstep` 衰减）叠加色相混合；
- **液态玻璃质感**：底层做轻量双边/高斯模糊 + 表面叠加微弱 `Fresnel` 边缘高光 + 极细高频颗粒噪点防色带（Color Banding）。

### 第 16 课 `【核心必学】` 噪声函数（Value / Perlin / Simplex / fBm）
- **为什么 `rand()` 只能画出雪花电视噪点**：纯白噪声相邻像素毫无关联；自然界的云朵、火焰、海浪、大理石纹都是**连续平滑的随机起伏**——这就是 **Perlin / Simplex 梯度噪声** 的魔力。
- **分形布朗运动（fBm）**：把同一个噪声函数按“频率翻倍、振幅减半”叠加 4–6 层（类似给大山轮廓加上小山坡再添上碎石头纹理），30 行 GLSL 就能凭空生成逼真动态云海与奇幻地形！

### 第 17 课 `【核心必学】` 调试技巧：把中间变量映射为 RGB 输出
GPU 里没有 `console.log()` 和断点单步！老手 10 秒抓 Bug 的独门秘籍是**色彩可视化调试**：
- 怀疑 UV 歪了 → `gl_FragColor = vec4(uv, 0.0, 1.0);`（正常应是左下黑、右下红、左上绿、右上黄）；
- 怀疑法线朝反了 → `gl_FragColor = vec4(normal * 0.5 + 0.5, 1.0);`（把 `[-1, 1]` 映射到 `[0, 1]` 颜色）；
- 怀疑某个数值算成负数或超过 1 → 用 `step(1.0, val)` 标成刺眼亮红色一眼锁定。

## 阶段四：深入：SDF、噪声、VFX 与线性色彩（第 18–23 课）

### 第 18 课 `【核心必学】` Compute Shader（通用 GPU 计算直觉）
- **跳出画三角形的框框**：Compute Shader 允许你直接调度成千上万个 GPU 线程读写通用数组缓冲，不再受顶点/片元管线限制。
- **高频落地**：十万颗带碰撞物理的火花粒子更新、实时图像直方图均衡/模糊后处理、游戏海量草丛视锥剔除（GPU-Driven Rendering）以及端侧轻量神经网络算子加速。

### 第 19 课 `【求职考证】` 技术美术（TA）与图形开发面试核心
- **图形基础必问**：渲染管线各阶段职责、MVP 矩阵推导、点积算 Lambert 与叉积求法线、Z-Buffer 与透明物体排序原因、Mipmap 与各向异性过滤。
- **性能优化必问**：如何定位 CPU 瓶颈（Draw Call 过高）vs GPU 瓶颈（Overdraw / 带宽 / 复杂片元 ALU），如何用 **RenderDoc / Spector.js** 抓帧排查黑屏或掉帧。

### 第 20 课 `【进阶精通】` 在上方实验台观察并推导 3 种片元公式
结合第 2 课互动实验台与附录 C 模板，亲手推导并验算这 3 行核心片元代码：
1. **双色渐变**：`mix(colorA, colorB, uv.y)` —— 理解线性插值；
2. **抗锯齿动态圆环**：`smoothstep(0.01, 0.0, abs(length(p) - r) - width)` —— 理解 SDF 距离场；
3. **动态扩散水波**：`0.5 + 0.5 * sin(length(p) * 24.0 - u_time * 4.0)` —— 理解极坐标距离与时间相位驱动。

### 第 21 课 `【进阶精通】` SDF 组合与抗锯齿：圆角矩形、并集、交集与平滑过渡

1. SDF 用有向距离描述形状，两个 SDF 取 min 可并集、max 可交集、绝对值可做挖空，平滑 min 还能在过渡处融合
2. 用距离场配合像素尺度 fwidth 或 smoothstep 做抗锯齿，可以任意缩放并保持锐边
3. 不要把所有形状都写成 if 逻辑

**实操**：组合出圆角矩形和环形挖孔，输出距离场灰阶与实际颜色各一版，调整抗锯齿宽度并观察 480p/1080p 差异。

**常见误区**：坐标没按宽高比修正导致圆变椭圆；抗锯齿宽度固定为 0.01，在高分屏过宽、低分屏过窄，边缘时粗时细。

### 第 22 课 `【进阶精通】` 梯度噪声、Perlin/Simplex 思路与 FBM 八度叠加

1. 梯度噪声用格点梯度与方向向量决定振幅，Simplex 降低高维网格维度
2. FBM 把多个频率翻倍、振幅衰减的噪声相加，常用于云、山、木纹和高度场
3. 八度越多细节越多但成本越高，要按移动端预算裁剪

**实操**：实现三到四个八度的 FBM 高度图，记录每增加一层的细节与估算采样/指令成本，并给低质量版本。

**常见误区**：盲目堆 8 个八度再加循环，片元成本爆炸；把 FBM 结果直接当颜色不 remap，低对比度纹理看起来像脏灰。

### 第 23 课 `【进阶精通】` Cel Shading 卡通渲染：连续光照如何变成可控色阶

1. 卡通渲染用离散化的 N·L 光照、阶跃/平滑阶跃阈值、轮廓线和少量高光控制画面层次
2. 阈值要按材质与场景亮度调，硬边可用抗锯齿宽度减少锯齿
3. 阴影色不等于简单乘黑，需要保持色相与可读性

**实操**：对球体和角色头部做三阶卡通光照，加入阈值、过渡宽度与阴影色参数，并对比平滑 PBR 的材质辨识度。

**常见误区**：只写 step 得到锯齿，角色边缘与阴影脏乱；把全场景统一两阶，金属和皮肤失去材质差异。

## 阶段五：精通：移动端预算、工程化与作品集（第 24–28 课）

### 第 24 课 `【进阶精通】` 水面涟漪：法线扰动、反射与透明边界

1. 水波常用多方向正弦波或噪声生成法线扰动，再影响反射/高光与折射近似
2. 反射强度、深浅水颜色、透明混合和波形速度决定可读性
3. 实时水面要控制高光溢出与透明 overdraw，移动端可减少层数

**实操**：做两层正弦波加一层噪声的水面，暴露 roughness、折射强度和边缘 fade 三个参数，记录每层对画面与估算成本的影响。

**常见误区**：把水写成纯透明蓝平面，没有法线变化和深度线索；采样屏幕纹理做折射却未处理 UV 越界和边缘，出现拉伸。

### 第 25 课 `【进阶精通】` 溶解、扫光与命中闪光：经典 VFX Shader 的组合方法

1. 溶解用噪声阈值裁剪或透明，边缘可加发光带与方向偏置
2. 扫光用沿空间方向的移动带控制高光和遮罩
3. 命中闪白通常是短暂提高亮部而非覆盖所有材质

**实操**：做一个带“进度、边缘宽度、方向、闪白强度”的溶解扫光 Shader，记录关闭效果、连续触发和超时恢复三条路径。

**常见误区**：discard 大量使用破坏 early-z，全屏层叠让手机发热；闪白覆盖整屏且无法关闭，连续触发造成光敏不适。

### 第 26 课 `【进阶精通】` 线性光照与 sRGB 输出：忘记转换画面为什么会发灰

1. 纹理常以 sRGB 编码存储，光照、混合与线性插值应在合适的线性空间进行，最后再编码到显示器 sRGB
2. 直接拿 sRGB 值做平方、衰减和颜色混合会让暗部过亮/发灰，贴图标记与 framebuffer 色彩空间必须匹配
3. gamma 2.2 是近似，不是所有系统的完整定义

**实操**：用同一灰阶纹理对比“sRGB 当线性、正确 sRGB→linear→光照→sRGB、重复转换”三版，写清纹理标记和输出阶段的取值。

**常见误区**：所有贴图都按 linear 读取且手动 pow，重复转换使颜色失真；在 sRGB 空间做光照后再编码，金属和阴影层次被压坏。

### 第 27 课 `【进阶精通】` 噪声预算与移动端片元性能：少算不是少写，而是少在错误阶段算

1. 片元每多一层噪声、采样或分支，全屏像素都会重复承担
2. 把与顶点/相机稳定相关的计算移到顶点阶段，用低分辨率预计算或纹理查表换取质量，动态分支能避免的用 mix/step，但也要权衡硬件与指令缓存
3. 性能判断必须以目标 GPU 指标为准

**实操**：把同一效果写三档：全屏高成本、顶点传参、低频纹理查表，记录采样数、估算像素成本和目标设备需实测的指标。

**常见误区**：在 4K 全屏进行十层 FBM、重复 texture 采样和复杂 if，桌面测试还行但手机严重降频；只看指令行数不看 overdraw，透明层数叠起来仍然爆炸。

### 第 28 课 `【求职考证】` 作品集：可读的 Shader 分解、性能边界与艺术取舍

1. 展示 Shader 时把最终效果、简化图、UV/法线/距离中间视图和参数说明放在一起，比只放漂亮录屏更能证明理解
2. 标明噪声层数、采样数、透明层、目标设备与未测风险，说明哪些计算已移到顶点或查表
3. 素材与参考必须授权

**实操**：整理一个 30 秒效果与“算法图—参数表—三档质量—性能假设—已知问题”的一页说明，至少保留一个失败版本。

**常见误区**：只放一个满屏炫光视频，无法复现参数和性能；拿网上 Shader 换色当原创，面试时解释不了数学。

## 附录
### 附录：速查表与自查清单（合并）

#### 附录 A GLSL 高频函数速查
- `dot(a,b)` 点积；`normalize(v)` 单位化；`mix(a,b,t)` 线性插值；`smoothstep(e0,e1,x)` 平滑阶跃；`length(p)` 向量长度。

#### 附录 B 5 大图形性能杀手
1. 万级小物体不合批（Draw Call 爆炸）。
2. 全屏多层透明模糊叠加（Overdraw 发热掉帧）。
3. 忘记开纹理 `Mipmap` 与压缩格式。
4. Shader 里滥用高开销 `pow`/`if` 与动态循环。
5. 不释放不再使用的纹理/缓冲造成显存泄漏。

#### 附录 C：最小可运行 GLSL 片段着色器（渐变 + 呼吸圆）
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
> **关键技巧**：`smoothstep` 是 Shader 抗锯齿与柔和光晕的灵魂函数，避免 `if (d < 0.0)` 产生的锯齿与 GPU 分支发散。

### 附录 D：可运行阶梯实验与验收指南（含失败路径）

#### D1 诚实证据边界声明

- 本附录的 **Gamma 数值、smoothstep、UV 旋转**全部只用 Python 标准库 `math`，**本机 Python 3 可实跑**（输出在下）。
- **本机没有 WebGL GPU / 浏览器 / GLSL 编译器**：未跑过 shader、没测 FPS/overdraw；`gl.getShaderInfoLog` 等 API 行为以 WebGL/OpenGL ES 官方文档为准。本课 `prereq_level=需先修`。**零原始 LaTeX**。
- 数值是概念校验，不是渲染实测。

#### D2 阶梯实验（4 个递进：Gamma → smoothstep/UV → NaN 排错 → 片元预算）

**实验 1：Gamma ↔ 线性空间转换误差——别把 sRGB 直接混进线性光照公式**

```python
import math
def s2l(c): return c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4   # sRGB→线性
def l2s(c): return c*12.92 if c<=0.0031308 else 1.055*(c**(1/2.4))-0.055 # 线性→sRGB
print('sRGB 0.5 -> linear %.4f -> back %.4f'%(s2l(0.5),l2s(s2l(0.5))))
print('proper: l2s(s2l(0.5)*s2l(0.5)) = %.4f'%l2s(s2l(0.5)**2))
print('wrong 直接乘 sRGB: 0.5*0.5 = 0.25  （应为 %.4f）'%l2s(s2l(0.5)**2))
for v in (0.05,0.2,0.5,0.8): print('v=%s s2l=%.4f'%(v,s2l(v)))
```
**预期输出**：`sRGB 0.5 -> linear 0.2140 -> back 0.5000`；proper `0.2370` vs wrong `0.25`；v=.05→.0039、.2→.0331、.5→.2140、.8→.6038（直接当 linear 的误差暗部 -92.1%）。
**失败路径**：在线性光照里直接拿 sRGB 值乘 → 暗部发脏/过亮（低值差 4–24 倍）；贴图设 `SRGBColorSpace`（three.js）/ `GL_SRGB8_ALPHA8`，输出做 gamma；`pow(color,2.2)` 近似别当精确定义。

**实验 2：UV 平铺/旋转矩阵与抗锯齿 `smoothstep` 数值验证**

```python
import math
def smoothstep(a,b,x):
    t=max(0.0,min(1.0,(x-a)/(b-a))); return t*t*(3-2*t)   # Hermite 平滑
print([(x,round(smoothstep(.45,.55,x),2)) for x in (.40,.45,.475,.50,.525,.55,.60)])
print('硬 step:',[0 if x<.5 else 1 for x in [.40,.45,.475,.50,.525,.55,.60]])
ang=math.radians(90); c=math.cos(ang); s=math.sin(ang)
def uvrot(uv): return (c*uv[0]-s*uv[1], s*uv[0]+c*uv[1])  # 2D 旋转矩阵
print('UV (1,0) 转90° ->',tuple(round(x,3) for x in uvrot((1,0))),'; tile ×(2,3) ->',(2*1,3*0))
```
**预期输出**：smoothstep [0.0,0.0,0.16,0.5,0.84,1.0,1.0]，硬 step [0,0,0,1,1,1,1]；UV (1,0)→(0,1)，tile×(2,3)→(2,0)。
**失败路径**：抗锯齿直接 `step` → 边缘锯齿（smoothstep 在 .475→.16/.525→.84 过渡）；UV 旋转用错顺序（先转再 tile vs 先 tile 再转）图变歪；tile 缩放 `fract(uv*N)` 无 mipmap → 摩尔纹。

**实验 3：WebGL 黑块三道坑：NPOT 纹理 / 未绑定 Uniform / 除零 NaN**

```python
import math
x=float('nan'); print('NaN: isnan',math.isnan(x),'x==x',x==x)
try: print(1/0)
except Exception as e: print('CPU 1/0 ->',type(e).__name__,'。GLSL 中 ÷0 = inf/NaN -> 全屏黑块')
```
**预期输出**：`NaN: isnan True x==x False`；`CPU 1/0 -> ZeroDivisionError 。GLSL 中 ÷0 = inf/NaN -> 全屏黑块`。
**失败路径**：**NPOT 纹理**（宽高非2的幂）在 WebGL1 上用 `REPEAT`/mipmap→不完整纹理黑；WebGL2 也照规范要满足；**未绑定 Uniform**默认 0 → 矩阵全零→全黑；**除零**：`normalize(0)`/`dot(n,n)=0` → NaN → 整块像素黑；`discard` 后 NaN undefined。**排查**：`gl.getError()`、`gl.getShaderInfoLog`、帧缓冲完整性 `checkFramebufferStatus`、逐项赋值 uniform/`gl.uniformMatrix4fv`、`isnan` 防 0 归一化。**修**：NPOT 改 2 的幂或 `CLAMP_TO_EDGE`+无 mip；uniform 一定 set；分母 `max(eps)`。

**实验 4：Overdraw 与片元指令预算优化清单（`pow` / `discard` / `branch` 坑）**
- **Overdraw**：透明层叠/全屏 `alpha` 越多像素 shader 跑多次；用不透明先画前→Z cull；合并；`gl.blendFunc` 少混；量 `gl.getParameter(SAMPLES)`? 用 RenderDoc/浏览器 paint flashing 看。
- **片元指令**：`pow(x,2)` 改 `x*x`（`pow` 很贵）；能顶点算就别片元算（varying 传）；`discard` 阻止 early-z 会变慢；`if (dynamic)` 分支→用 `mix/step` 无分支；`sin/cos` 每片元改查表；`textureLod` 再预计算；限制 `for` 循环次数。
- **预算**：以目标设备 GPU 的 fragment 指令数/带宽为准（用 GPU inspector 实测，未测只写经验）。
- **失败**：全屏后处理链 8 层 + 每层 `pow`→手机烫/掉帧；`discard` 在 alpha test→ early-z 失效。

#### D3 常见翻车排查表

| 症状 | 根因 | 排查方法 | 正确修复 |
|---|---|---|---|
| 画面暗部脏/过亮 | sRGB 当线性乘 | 算 s2l 0.5=.214 vs .5 | 贴图 sRGB、光照线性、输出 gamma |
| 边缘锯齿/过渡硬 | 用 step 非 smoothstep | 打印 .475=.16 .525=.84 | smoothstep(a,b,x)；dx 导数抗锯齿 |
| 纹理全黑 | NPOT 纹理+REPEAT/mip | 宽高是否2^N | 2的幂或CLAMP_TO_EDGE,无mip |
| 一片黑块 | 除零→NaN | isnan/glGetError | max(eps) 防normalize0; uniform全set |
| 全屏黑无shader错 | uniform 没绑=0 | 打印各uniform值 | gl.uniform* 设值；link后getUniformLocation |
| 手机烫/掉帧 | overdraw/片元指令 | GPU inspector | 降透明层、pow→x*x、去discard/branch |

#### D4 验收自测题（4 题，先答再看）

<details>
<summary>1. 为什么 sRGB 0.5 不能当线性 0.5 直接乘？数值多少？</summary>
sRGB 非线性：s2l(0.5)=0.2140。proper l2s(.2140²)=0.2370，而 0.5²=.25，差；暗部 v=.05→.0039 差 -92%。在线性光照中直接乘 sRGB 会暗部脏/过亮。修：贴图 sRGB、光照线性、输出 gamma。
</details>

<details>
<summary>2. smoothstep 和 step 差在哪？UV 旋转矩阵？</summary>
smoothstep:t*(3-2t) 给平滑过渡（.475=.16,.5=.5,.525=.84）；step 硬切 [0,0,0,1..] 有锯齿。UV 旋转 [[cos,-sin],[sin,cos]]： (1,0)→(0,1)，tile(scaled)算 UV=uv*N。注意旋转/tile 顺序。
</details>

<details>
<summary>3. WebGL 黑块常见三因？怎么排？</summary>
①NPOT纹理用REPEAT/mip(不完整)→2的幂或CLAMP_TO_EDGE无mip；②uniform未绑定默认0（矩阵全0）→lookup后 gl.uniformMatrix4fv 赋值并打印；③除零/ normalize(0)→NaN 全屏黑→max(eps) 防除0 + isnan + gl.getError 检查。gl.getShaderInfoLog 看编译。
</details>

<details>
<summary>4. Overdraw/片元指令优化三招？pow/discard/branch 坑？</summary>
不透明先画+Z cull；合并层少透明。pow→x*x；能顶点算的用varying；discard 阻止 early-z → 应用 alpha test 用 alphaToCoverage；动态分支用mix/step 代替。用 GPU inspector 看，不编 FPS。
</details>

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 写片段着色器 Shader **少写 `if / else` 硬分支，多用 `mix / step / smoothstep / clamp`**（抗锯齿 + 避免 GPU warp 发散减速）。
2. 调不出来黑屏别干瞪眼！**把中间变量直接当颜色输出到 `gl_FragColor = vec4(uv, 0.0, 1.0)`**——用眼睛直接“print”调试 GPU 像素值，10 秒锁定 Bug！
3. WebGL 页面切换销毁必手动 `deleteBuffer / deleteTexture / deleteProgram`，别等浏览器爆出 `CONTEXT_LOST_WEBGL`。

### 二、新人最常「交学费」常见问题与排查顺序
> ⚠️ 常见问题：片元着色器里写大循环或分支导致手机 GPU 发烫暴卡、忘做 `normalize` 或伽马/线性空间混算导致光照像塑料灰蒙蒙、WebGL 报 `context lost` 黑屏。排查顺序：① 打开 Spector.js 抓一帧看 DrawCall 与 Uniform 参数；② 查颜色空间统一（sRGB 贴图转线性算光照再输出 sRGB）；③ 复杂计算尽量移到顶点着色器或贴图查表。

### 三、随身工具箱与老手组合口诀
- Spector.js（浏览器插件，一键抓取任意网页 WebGL 每一步绘制状态）
- Shadertoy（验证灵感片段与学习全球顶级大神数学技巧）
- RenderDoc（抓帧逐像素回放调试）

> **组合用法口诀**：写 Shader 先从纯色 UV 渐变排错（红=U 绿=V）→ 用法线可视化快速定位朝向错 → 必监听 `webglcontextlost` 并做好释放。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`sRGB`** | Standard RGB | 网页和普通屏幕最通用的标准色域 |
| **`WebGL`** | Web Graphics Library | 浏览器调显卡画 3D 的标准接口 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`WebGPU`** | WebGPU | WebGL 的现代升级版，兼顾 3D 渲染和浏览器计算 |
| **`FPS`** | Frames Per Second | 每秒画面帧数：越高越顺滑（常见 30/60/120 帧） |
| **`MVP`** | Minimum Viable Product | 最小可行产品：花最少成本先做出核心能用版本去验证 |
| **`HDR`** | High Dynamic Range | 高动态范围：亮处不过曝、暗处有细节的画面标准 |
| **`HMI`** | Human-Machine Interface | 工业设备上的触摸屏人机界面 |
| **`GPU`** | Graphics Processing Unit | 图形处理器（显卡），专管画面渲染、视频编解码和 AI 并行计算 |
| **`CPU`** | Central Processing Unit | 中央处理器（电脑大脑），负责跑程序、做计算和调度任务 |


### 精通级毕业验收项目与交付标准（实时图形渲染与 Shader 编程入门：WebGL / GLSL / Vulkan（28 课 + 2 附录））

- **综合实战任务**：完成一个渲染/Shader/联机同步演示并附帧耗时或丢包延迟测试对比数据。核心检验术语：`sRGB`、`WebGL`、`API`、`WebGPU`。
- **安全与边界红线**：严格做服务端权威校验防基础作弊，遵循跨端发布规范。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 开启图形校验层/抓帧工具无致命告警，弱网/高帧率下行为可预测 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 忽略 GPU 资源屏障或只在局域网 0 延迟测联机同步 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
