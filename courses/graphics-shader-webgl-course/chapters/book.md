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
**一句话：像素着色器实时实验台（UV / SDF / 波纹）。**

无需配任何编译环境，直接在下方交互实验台切换 `UV 渐变 / SDF 圆环 / 动态波纹` 模式，亲眼看看几行数学公式怎样同时驱动整块画布的所有像素：
<!-- WIDGET:shader_preview_lab -->

- 片元着色器对屏幕上的每个片段计算颜色，输入常见有 `gl_FragCoord`、插值后的 UV、法线和 uniform，输出 RGBA。 先做一个矩形，用 `uv` 画横竖条纹，再试 `sin(uv.x*20 + time)` 的波纹；时间只作为 uniform 传入，不要把 `Date.now()` 写在 shader 里。
- `smoothstep` 适合做平滑边缘，`step` 是硬切换，`fract` 能制造重复；所有效果都从归一化坐标和明确边界开始。

- SDF 用距离描述形状，例如圆是“点到圆心的距离减半径”，`smoothstep(edge, edge+width, dist)` 可得到抗锯齿边缘；组合多个 SDF 可用 `min` 拼并集、`max` 做交集。 调参时先固定画布宽高比，否则圆会变椭圆；移动端限制循环次数、避免每像素大循环和昂贵除法。
- 验收应在不同 DPI、缩放和浏览器下看边缘是否闪烁。 错误做法是复制一段“炫酷代码”却不知道坐标范围、精度和成本，结果一换尺寸就花屏或发热。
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

- 深度测试决定同一像素的多个片段谁最终可见：片元深度小于深度缓冲中的值时通过并写入，透明物体通常不写深度且需要从后往前排序。 WebGL 中先画不透明物建立 Z-Buffer，再按距离画半透明；若先画半透明再画不透明，后面的不透明会盖住正确颜色。 深度测试可以关闭或改比较函数，但那是特殊效果，不是解决遮挡错误的万能开关。

- 透明度常见陷阱有 premultiplied alpha、颜色空间、排序振荡和深度写入。 玻璃、烟雾、粒子彼此穿插时，按物体中心排序并不精确，极端情况可用 OIT 或近似方案，但要接受成本。
- 验收用两个前后物体加一个半透明面，旋转相机和改变相机近远平面，检查穿模、闪烁、边缘黑边；同时看 Z-fighting 是否由两个共面物体或深度精度造成。 错误做法是把 `depthTest=false` 加给所有粒子，结果塔、墙和角色都失去前后关系。
### 第 8 课 `【核心必学】` 点积算明暗（Lambert 漫反射）
**一句话：点积算明暗（Lambert 漫反射）。**

> **大白话类比**：拿手电筒照一块木板——光束**垂直直射**板面时最亮，**斜着擦过去**时变暗，**照在背面**时全黑。
- **一行核心数学**：把表面朝向单位向量 `N`（法线）和指向光源的单位向量 `L` 做点积：`float diff = max(dot(N, L), 0.0);`——正对着就是 `1.0`，垂直擦边就是 `0.0`，背面被 `max(..., 0.0)` 截断为 `0.0`，再加上一点点环境光 `ambient` 防暗部死黑。

- Lambert 漫反射描述粗糙表面把光散射到各方向：`max(dot(N, L), 0)` 表示表面法线 N 与指向光源方向 L 的夹角余弦，越正对照越亮。 N 和 L 必须先在同一坐标空间，通常把法线变换到世界/视图空间后归一化；若模型没有法线，点积会像随机亮斑。
- 环境项加一个小常数可避免背光面全黑，但不要用它掩盖错误法线。 法线贴图改变的是着色法线，不是几何轮廓。

- 实现时先画球体和平面，用方向光从左上扫到右下，检查亮面是否随法线连续移动；再换点光源，比较 L 是否随片元位置变化。 线性空间计算光照，输出前做适合管线的色彩转换，别在 sRGB 纹理上继续按线性数值硬算。 验收用固定相机截取几个光照角度，并检查背光、掠射角和法线贴图方向。
- 错误做法是把 dot 结果不 clamp 导致负光、混淆法线与视线方向，或用高光纹理替代漫反射；应先让基础能量守恒和方向正确。 若表面有非均匀缩放，法线需用逆转置矩阵变换，否则球体旋转后明暗会出现方向性扭曲。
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
**一句话：Overdraw 过度绘制与移动端发热杀手。**

- **什么是 Overdraw**：同一颗屏幕像素在一帧内被先后重画了 8–10 遍（常见于全屏叠多层半透明粒子特效、大面积带透明通道的 UI 弹窗、毛玻璃模糊层）。
- **为什么手机发烫掉帧**：移动端 GPU 内存带宽远小于桌面显卡，大量无用片元反复读写帧缓冲会瞬间拉满功耗。优化招数：及时剔除透明空白区域（紧贴轮廓网格）、控制粒子叠加层数、能用半分辨率算模糊就绝不跑全屏 4K 模糊。

- Overdraw 是同一屏幕像素被多次着色，透明层、粒子、UI 叠加、全屏后处理和天空盒最容易造成。 手机上多画几层全屏 alpha 会让 GPU 带宽和发热上来，即使每层 Shader 很简单。
- 用浏览器/GPU 调试工具查看过度绘制热图，或逐个关闭层比较帧时间；先移除看不见的粒子、裁掉屏幕外物体、合并同材质、缩小透明面积，再谈更复杂的排序。

- 优化要区分填充率和顶点/提交开销：大量小物体可能卡 CPU，全屏透明层更卡像素填充。 透明粒子可用软粒子、图集和深度 fade，但要多一次深度采样；UI 可以用离屏缓存整片静态背景，动态内容再叠。 验收在同一场景和分辨率记录帧时间、overdraw 图层数与温度，不让画质靠“看起来差不多”决定。
- 错误做法是把所有 Sprite 强制合批却保留巨大透明贴图，GPU 仍然每像素处理空区域；应裁剪透明边和资源尺寸。 排序稀疏透明层时还要避免与不透明深度冲突，先按材质和空间分桶，再检查相机穿过粒子时是否突然变暗。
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

- 液态玻璃、极光、模糊卡片本质上多是“采样背景 + 扰动/混合 + 边缘高光”：先把背景纹理或离屏渲染结果作为输入，用低分辨率模糊、多个不同频率噪声或轻微 UV 偏移制造流动，再叠半透明和边缘。
- WebGL 不能像桌面后期那样随意跨页面读取任意 DOM，通常需要把场景画到 FBO、整页截图或由应用生成背景纹理；CSS 的 `backdrop-filter` 则由浏览器合成，成本和兼容性也不同。

- 视觉上要克制：噪声随时间大幅变化会干扰阅读，模糊和透明会降低文字对比；玻璃卡片的核心是层次与可读性，不是把所有元素都做成发光。 为低端设备提供降级：静态渐变、模糊强度降低、关闭动画或减少 FBO 分辨率。 验收在亮/暗背景、滚动内容、低端手机、系统降低动态效果设置下看对比度和帧率。
- 错误做法是每帧多次全屏采样、把文本也混进低频模糊，或只测桌面独显；应先保证内容可读，再让装饰退居其次。
### 第 16 课 `【核心必学】` 噪声函数（Value / Perlin / Simplex / fBm）
**一句话：噪声函数（Value / Perlin / Simplex / fBm）。**

- **为什么 `rand()` 只能画出雪花电视噪点**：纯白噪声相邻像素毫无关联；自然界的云朵、火焰、海浪、大理石纹都是**连续平滑的随机起伏**——这就是 **Perlin / Simplex 梯度噪声** 的魔力。
- **分形布朗运动（fBm）**：把同一个噪声函数按“频率翻倍、振幅减半”叠加 4–6 层（类似给大山轮廓加上小山坡再添上碎石头纹理），30 行 GLSL 就能凭空生成逼真动态云海与奇幻地形！

- 噪声是给规则网格注入可控随机：Value Noise 在格点随机、位置插值；Perlin/Simplex 用梯度点积获得更自然的山形，Simplex 在高维计算通常更省；fBm 把多个频率逐层叠加，低频决定大陆轮廓，高频提供细节。
- 实现时同一输入和 seed 必须给同一纹理，网格坐标、哈希和插值要清楚；若看到明显方块、接缝或闪烁，多半是插值不连续、整数精度或时间扰动太大。

- 做云、地形、火焰和水波前先确定尺度与频率预算：`fbm(p*2.0)` 八度只是起点，每增加一层大约多一次采样，移动端要限制 octave 或预烘焙。 噪声不是物理模拟，水面仍需方向、法线和时间一致性。 验收用固定 seed 生成多张不同频率图，检查平铺接缝、极值、重复图案和帧率；再在目标材质里看运动是否抖。
- 错误做法是每片元无约束循环几十层、用 `random()` 导致相邻像素闪白，或把低频纹理放大到明显像素块。
### 第 17 课 `【核心必学】` 调试技巧：把中间变量映射为 RGB 输出
GPU 里没有 `console.log()` 和断点单步！老手 10 秒抓 Bug 的独门秘籍是**色彩可视化调试**：
- 怀疑 UV 歪了 → `gl_FragColor = vec4(uv, 0.0, 1.0);`（正常应是左下黑、右下红、左上绿、右上黄）；
- 怀疑法线朝反了 → `gl_FragColor = vec4(normal * 0.5 + 0.5, 1.0);`（把 `[-1, 1]` 映射到 `[0, 1]` 颜色）；
- 怀疑某个数值算成负数或超过 1 → 用 `step(1.0, val)` 标成刺眼亮红色一眼锁定。

## 阶段四：深入：SDF、噪声、VFX 与线性色彩（第 18–23 课）

### 第 18 课 `【核心必学】` Compute Shader（通用 GPU 计算直觉）
**一句话：Compute Shader（通用 GPU 计算直觉）。**

- **跳出画三角形的框框**：Compute Shader 允许你直接调度成千上万个 GPU 线程读写通用数组缓冲，不再受顶点/片元管线限制。
- **高频落地**：十万颗带碰撞物理的火花粒子更新、实时图像直方图均衡/模糊后处理、游戏海量草丛视锥剔除（GPU-Driven Rendering）以及端侧轻量神经网络算子加速。

- 严格说 WebGL 着色器管线没有通用计算入口，WebGPU 才提供 compute shader；WebGL2 的 Transform Feedback 可以捕获顶点阶段输出做有限 GPGPU，通用并行计算常用“把数据放进纹理、渲染到 FBO、片元着色器计算”的 hack。
- 理解 compute 时先掌握线程组、共享内存、全局内存和 barrier：工作项并行写输出，组内同步不能乱序，竞态会产生不确定结果。 不要把 GPU 想成一千个完全独立 CPU 线程。

- 选型先看任务：图像卷积、粒子位置、矩阵运算适合 GPU；分支复杂、数据依赖强、结果要频繁回 CPU 的任务可能不值得。 上传/回读会同步等待并消耗带宽，移动端还要警惕超时。 验收用相同输入与 CPU 参考结果比对误差、时间和功耗，检查越界组、工作组大小和设备限制。
- 错误做法是把 WebGL2 fragment GPGPU 称为“原生 compute”、在 shader 里做不可控原子写或每帧读回，导致浏览器卡顿；应明确 API 能力，先做小规模正确性验证。
### 第 19 课 `【求职考证】` 技术美术（TA）与图形开发面试核心
**一句话：技术美术（TA）与图形开发面试核心。**

- **图形基础必问**：渲染管线各阶段职责、MVP 矩阵推导、点积算 Lambert 与叉积求法线、Z-Buffer 与透明物体排序原因、Mipmap 与各向异性过滤。
- **性能优化必问**：如何定位 CPU 瓶颈（Draw Call 过高）vs GPU 瓶颈（Overdraw / 带宽 / 复杂片元 ALU），如何用 **RenderDoc / Spector.js** 抓帧排查黑屏或掉帧。

- 技术美术面试常从“画面为什么坏/慢”出发：顶点、三角形、纹理、帧缓冲、透明排序、阴影、PBR、色彩空间和 GPU/CPU 瓶颈。 准备一个可讲透的项目，画一张从资源到屏幕的管线图，说明自己改了哪个阶段、用什么工具定位、结果多少。
- 图形开发还会问矩阵变换、投影、法线变换、光栅化、Z-Buffer、采样和浮点精度；回答时先说假设，再推导，不背孤立公式。

- 作品集应包含可复现实验和取舍：例如一片水体如何从 CPU 顶点动画到法线贴图，移动端如何降分辨率，透明排序如何避免错误。 面试官追问“为什么不用另一种方案”时，比较质量、成本、平台和实现复杂度；如果只是跟教程做，坦诚说明哪部分独立完成。 验收用五分钟白板讲清一个效果，再用五分钟从抓帧或统计解释一个瓶颈。
- 错误做法是堆术语和炫图，却说不清坐标系、采样成本、资源格式或性能数字；可靠答案要让对方能沿链路复现你的判断。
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

#### 常见误区

盲目堆 8 个八度再加循环，片元成本爆炸；把 FBM 结果直接当颜色不 remap，低对比度纹理看起来像脏灰。

- 程序化噪声的质量取决于频率、振幅、插值和种子。 梯度噪声为每个格点生成方向向量，通过点积和插值得到连续场；Perlin 常见于二维/三维，Simplex 在更高维度用单纯形格并避免部分人工方向。
- fBm 将 `amplitude *= gain`、`frequency *= lacunarity` 逐层叠加，gain 常取 0.5、lacunarity 常取 2，但不是固定答案：峡谷需要更锐利细节，云需要更柔和平滑。 不同实现可能坐标和尺度不同，别只按截图抄公式。

- 实现后检查连续性和一致性：相邻像素不应突然跳变；平移一个周期后应能平铺，或明确不做无缝；八度数量与屏幕像素覆盖相关，远处高频会闪烁。 可在 CPU 预计算小纹理并做缓存，但要保留 seed 与版本，改算法后缓存失效。 验收用平面法线可视化、梯度大小和性能压力看结果。
- 错误做法是每层都重复昂贵哈希、让时间参数无限放大造成精度漂移，或把噪声当真实地形物理；应把用途、范围和预算写进材质参数。
### 第 23 课 `【进阶精通】` Cel Shading 卡通渲染：连续光照如何变成可控色阶

1. 卡通渲染用离散化的 N·L 光照、阶跃/平滑阶跃阈值、轮廓线和少量高光控制画面层次
2. 阈值要按材质与场景亮度调，硬边可用抗锯齿宽度减少锯齿
3. 阴影色不等于简单乘黑，需要保持色相与可读性

**实操**：对球体和角色头部做三阶卡通光照，加入阈值、过渡宽度与阴影色参数，并对比平滑 PBR 的材质辨识度。

#### 常见误区

只写 step 得到锯齿，角色边缘与阴影脏乱；把全场景统一两阶，金属和皮肤失去材质差异。

- Cel Shading 把连续 N·L 分成几档：先算漫反射强度，再用 `smoothstep` 或阈值函数得到两到三个色带，乘以基础色；轮廓线可用法线与视线点积或膨胀法生成，但线宽会随距离和分辨率变化。 只做色阶不是全部，阴影色、受光方向、边缘高光和表情仍决定可读性。
- 角色在旋转时若色带大面积跳变，可加很窄的平滑边或调整阈值，不要直接把采样点抖动当风格。

- 卡通渲染可按目标风格选择硬阴影、屏幕空间线或几何描边，各有成本与瑕疵；硬边在高分辨率会锯齿，屏幕空间法线边缘会漏掉平滑曲面。 验收在低分辨率、缩放、远近和动画中观察线宽与色阶，并模拟移动端性能。 错误做法是只用 `floor()` 粗暴量化颜色导致噪点、轮廓法线没有归一化、或把所有物体统一阈值而不考虑材质。
- 合格结果是光照方向清楚、层次稳定，而不是画面像坏掉的八位色。 描边颜色与粗细应随距离和画质档调整，角色背光时仍要保持轮廓可辨，不能只对正面模型截图验收。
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

#### 常见误区

discard 大量使用破坏 early-z，全屏层叠让手机发热；闪白覆盖整屏且无法关闭，连续触发造成光敏不适。

- 溶解常用噪声与阈值比较，扫光常用移动条带或渐变遮罩，命中闪光则是在短暂时间窗口叠加高亮/边缘色并衰减。 三者都可由一个统一的“效果控制量”驱动：生命周期、方向、硬度、颜色和强度。
- 溶解要做 alpha clip 或 discard 时注意阴影/深度与移动端性能，扫光贴图应与 UV 方向一致，命中闪光的颜色要先在 HDR/线性空间里混合再做输出转换，避免过曝发白。

- 多个效果叠加时要控制优先级和包络：命中先闪后淡出，不要无限自发光；溶解可产生边缘色但别把整个模型染白；扫光在暂停时是否继续由设计决定。 验收录制短片段，在正常、低画质和色弱模式下看效果是否遮挡关键反馈，并用抓帧测透明和采样成本。
- 错误做法是把所有效果都加到透明粒子上、每帧生成新材质实例造成 GC/Shader 变体，或让闪光持续到玩家眼疲劳；应复用材质参数并设明确生命周期。 效果触发频率也要受战斗节奏约束，连续命中可合并亮度而不叠加无限层，既保留反馈又避免画面噪声压过动作前摇。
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


#### Lv1｜零基础最小版：一个可复现的 WebGL 渐变三角形

**做什么**：保存为单个 HTML 文件，在支持 WebGL 1.0 的浏览器中直接打开，看到从深蓝到暖橙的横向渐变；把着色器、缓存和缓冲区的最小链路先跑通。

最低基线：支持 WebGL 1.0 的现代浏览器；Node 22+ 只用于不执行图形 API 的脚本语法检查。先建目录：

```powershell
python -c "from pathlib import Path; Path('webgl-start').mkdir(exist_ok=True)"
```

把以下完整代码保存为 `gradient.html`，再双击或在本地静态服务器打开：

```html
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <style>
    html, body { margin: 0; height: 100%; background: #0b1020; overflow: hidden; }
    canvas { display: block; width: 100vw; height: 100vh; }
  </style>
</head>
<body>
  <canvas id="gl"></canvas>
  <script>
    const canvas = document.getElementById("gl");
    const gl = canvas.getContext("webgl");
    if (!gl) throw new Error("WebGL unavailable");
    function compile(type, source) {
      const shader = gl.createShader(type);
      gl.shaderSource(shader, source);
      gl.compileShader(shader);
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
        throw new Error("shader compile failed: " + gl.getShaderInfoLog(shader));
      }
      return shader;
    }
    const vertexSource = `attribute vec2 aPos;
void main() { gl_Position = vec4(aPos, 0.0, 1.0); }`;
    const fragmentSource = `precision mediump float;
uniform vec2 uRes;
void main() {
  vec2 uv = gl_FragCoord.xy / uRes;
  float band = smoothstep(0.15, 0.85, uv.x);
  gl_FragColor = vec4(band, 0.22 + 0.55 * uv.y, 1.0 - band, 1.0);
}`;
    const program = gl.createProgram();
    gl.attachShader(program, compile(gl.VERTEX_SHADER, vertexSource));
    gl.attachShader(program, compile(gl.FRAGMENT_SHADER, fragmentSource));
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
      throw new Error("program link failed: " + gl.getProgramInfoLog(program));
    }
    gl.useProgram(program);
    // 为什么：全屏三角形只要一个静态 VBO，避免每帧重复分配几何缓冲
    const buffer = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(program, "aPos");
    gl.enableVertexAttribArray(loc);
    gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    const resLoc = gl.getUniformLocation(program, "uRes");
    function render() {
      canvas.width = Math.floor(canvas.clientWidth * devicePixelRatio);
      canvas.height = Math.floor(canvas.clientHeight * devicePixelRatio);
      gl.viewport(0, 0, canvas.width, canvas.height);
      // 为什么：用实际像素尺寸换算 UV，缩放窗口后渐变不会拉伸错位
      gl.uniform2f(resLoc, canvas.width, canvas.height);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      requestAnimationFrame(render);
    }
    render();
  </script>
</body>
</html>
```

**预期输出**：画布铺满窗口，左侧偏深蓝、右侧偏暖橙，垂直方向亮度缓慢变化；控制台无 `shader compile failed` 或 `program link failed`。本机未打开浏览器验收时，必须如实标注“未做真机渲染”，不能只凭代码静态检查写“已完成渲染”。

**故意改错看坑**：删掉片元着色器第一行 `precision mediump float;`，浏览器控制台会报 `ERROR: 0:1: 'float' : No precision specified for (float)`，脚本抛出 `shader compile failed`。**修法**：片元着色器必须声明浮点精度；若要在顶点和片元间共享声明，就在两个源码中都写清楚。

#### Lv2｜进阶升级：Shader 分层、质量档位与采样预算

```text
shader-portfolio/
├── src/shaders/                     # 顶点/片元源码与精度声明
├── src/pipeline/                    # 编译、链接、uniform 与状态封装
├── src/scenes/                      # 三角形、材质球与参数面板
├── tools/profile/                   # 帧时间、分辨率与采样计数
├── docs/{design,limits}/            # 算法图、参数表与未验证边界
└── reports/                         # 三档画质截图与设备假设
```

| 档位 | 额外环层 | 适用边界 | 必须记录 |
|---|---|---|---|
| 低 | 1 层 `ring()` | 低端移动 GPU、高分辨率屏 | 分辨率与帧时间 |
| 中 | 2 层 `ring()` | 主流桌面与中端手机 | 像素采样数变化 |
| 高 | 3 层 `ring()` | 有散热余量的台式机 | 色带与过曝截图 |

下面的 `rings.frag` 把画质做成显式 `uScale` 阈值，避免所有设备都跑满层数：

```glsl
precision mediump float;
uniform vec2 uRes;
uniform float uScale;

float ring(vec2 p, float r) {
  float d = length(p) - r;
  return 1.0 - smoothstep(0.02, 0.20, abs(d));
}

void main() {
  vec2 uv = (gl_FragCoord.xy * 2.0 - uRes) / min(uRes.x, uRes.y);
  // 为什么：低档只保留一层环，先把移动端片元采样预算压到最低
  float glow = ring(uv * uScale, 0.36);
  if (uScale >= 1.0) {
    glow += 0.45 * ring(uv * uScale, 0.56);
  }
  if (uScale >= 1.5) {
    // 为什么：高档才叠加第三层，低端机不会被强制跑满计算
    glow += 0.25 * ring(uv * uScale, 0.74);
  }
  vec3 low = vec3(0.04, 0.10, 0.28);
  vec3 high = vec3(1.00, 0.58, 0.22);
  gl_FragColor = vec4(mix(low, high, clamp(glow, 0.0, 1.0)), 1.0);
}
```

**预期行为**：在控制台把 `uScale` 分别设为 `0.75`、`1.0`、`1.5`，画面依次出现 1、2、3 层同心光环；三档都应保持无编译错误，低档不出现高档才有的第三层。把中间帧与美术原图、算法图和参数表一起归档，至少保留一个失败版本（例如过曝或环太硬）。

#### Lv3｜准上线加固清单

- 作品集可复现：附 `gradient.html` 或工程启动命令、三档参数、目标浏览器/GPU 与截图；未测设备与性能写成假设，不把演示视频当全部证据。
- 采样与带宽预算：明确分辨率、每帧 draw call、纹理采样数与透明层数；能用顶点插值或查表解决的计算不堆在每像素。
- 降级与回退：通过 `uScale`、像素比上限或关闭附加环实现低档降级；检测 WebGL 丢失上下文并恢复资源，失败时显示静态降级而非黑屏。
- 色彩与一致性：检查线性/伽马、色带、透明混合与 DPR；在浅色/深色页面和不同宽高比下复核边缘与对比度。
- 素材与原创：Shader 数学、噪声、参数与失败版本写清来源；引用代码遵守许可证，不把换色作品包装成原创。
- 可观测与发布：记录编译日志、帧时间、浏览器版本与资源哈希；CI 做静态检查，发布前保留上一可运行版本并附回滚步骤。

**验收标准**：① `uScale=0.75/1.0/1.5` 三档均无 GLSL 编译错误，画面层数分别为 1/2/3 且截图可对应参数；② 窗口从 16:9 缩放到 21:9 不拉伸变形，控制台无未捕获异常。

简历量化表述：用 WebGL 与 GLSL 实现三档采样预算的响应式渐变渲染器，单帧仅 1 个 draw call，完成 3 档画质参数、分辨率适配与编译日志证据归档。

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

**三类黑块成因**

- **NPOT 纹理**：宽高不是 2 的幂时，在 WebGL1 上使用 `REPEAT` 或 mipmap 会得到不完整纹理；WebGL2 也必须满足规范。
- **未绑定 Uniform**：默认值为 `0`，矩阵可能变成全零，最终全黑。
- **除零产生 NaN**：`normalize(0)` 或 `dot(n,n)=0` 会产生 NaN，让整块像素变黑；`discard` 之后的 NaN 行为仍是未定义。

**排查与修复**

- 查 `gl.getError()`、`gl.getShaderInfoLog` 和 `checkFramebufferStatus`，逐项确认 `gl.uniformMatrix4fv` 等 Uniform 已赋值，并用 `isnan` 防住 0 归一化。
- NPOT 纹理改成 2 的幂，或设置 `CLAMP_TO_EDGE` 并关闭 mip；Uniform 必须显式赋值；分母统一加 `max(eps)`。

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

#### R3 定向补强 · graphics-shader-webgl-course

##### 反适用边界：什么时候不要用
- CPU 能保存的配置别放 shader，GPU 并行不是自动更快；小规模顶点、频繁读回结果或精度不足会让性能更差。 WebGL 不是所有浏览器/设备都支持同一扩展，未检测就依赖浮点纹理与扩展会黑屏；WebGPU 也要考虑可用性回退，需要稳定覆盖时改用 WebGL 降级路径。
- 不要每帧创建纹理/缓冲、对数百万顶点全无条件分支而不看 GPU 时间，也不能用高精度噪声把移动 GPU 烤热。 shader 数据要验证长度和范围，不让来自链接/图片的任意字节变成越界采样。

##### 官方工具清单
- **浏览器 DevTools/WebGL Inspector 类工具官方文档**：看上下文、纹理、程序与绘制调用，确认不是 CPU JS 或合成瓶颈。
- **RenderDoc 官方文档（桌面构建）**：捕获帧、看管线状态与输出，只对自有程序；移动捕获工具需设备支持。
- **Khronos 官方 GLSL/WebGL/WebGPU 规范与验证器**：核对版本、精度、扩展与着色器限制。
- **GPU 厂商/引擎官方性能指南**：记录设备与分辨率，不把开发机帧率代表所有用户。

##### 最小实践闭环：一个可降级的水面效果
- 先实现无效果基准平面，再加一个受控位移/颜色 shader，分别提供低配静态或简单节点版本。 用同一相机与测试资源比较帧时间、绘制调用、内存和视觉差异，并注入 NaN/空纹理/上下文丢失。
- 完成证据包括 shader 输入输出、版本与精度声明、边界条件、上下文恢复、扩展不可用回退、帧时间分布和输入资源许可；不能只给一张截图或最高帧率。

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
