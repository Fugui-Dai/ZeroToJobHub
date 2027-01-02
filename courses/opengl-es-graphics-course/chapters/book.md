# OpenGL 与 OpenGL ES 跨平台图形开发实战

> **官方规范与权威学习文档**：[Khronos OpenGL 规范](https://www.khronos.org/opengl/) · [OpenGL ES 官方文档](https://www.khronos.org/opengles/) · [LearnOpenGL（经典神站）](https://learnopengl.com/) · [Android OpenGL ES 指南](https://developer.android.com/develop/ui/views/graphics/opengl/about-opengl) · [RenderDoc 抓帧调试](https://renderdoc.org/)

> *定位说明：衔接 [《实时图形渲染与 Shader》](../graphics-shader-webgl-course/实时图形渲染与Shader编程入门_WebGL_GLSL_Vulkan教程.html)（侧重数学与片元创意），本课专门分步拆解 **工程里的 OpenGL 3.3+ Core Profile 状态机、跨平台 C++ 窗口加载与 Android OpenGL ES 3.x / EGL / 视频相机纹理实战！**

> **前置知识与本课定位**：请先掌握 [《C++ 基础》](../cpp-zero-to-job/cpp_full_course.html)（或 Android Kotlin/Java）、[《数理逻辑桥接课》](../cs-math-logic-foundation/程序员与AI零基础数理逻辑桥接课.html) 与 [《Shader 与图形渲染》](../graphics-shader-webgl-course/实时图形渲染与Shader编程入门_WebGL_GLSL_Vulkan教程.html)。

### 第 1 课 OpenGL 不是软件库，而是一套“状态机规范”！

零基础导读：OpenGL ES 用缓冲和状态管理顶点、纹理、着色器与离屏帧缓冲；Android 还涉及 EGL 上下文和 SurfaceTexture。它像一条传送带，先把模型和纹理放对工位，再通知显卡按当前状态绘制；状态没复位或对象没解绑，下一批料就会用错模具。

设置 VAO、VBO 与 EBO 绘制三角形后，用 FBO 做离屏效果并检查纹理；Android 上把上下文、线程和 Surface 生命周期对应清楚。API 调用看起来简单，实际会同步或校验；每帧重建对象、过度切换状态和读回像素很慢，版本扩展也不能假定所有设备都有。

#### 1. 状态机规范：概念来路与适用边界

##### 1.1 状态机规范：版本与演进

桌面 OpenGL 太过庞大，难以塞进早期低功耗手机芯片；Khronos 联盟精简打造 OpenGL ES，成为移动端与车机渲染二十余年的通用语言。

**关键节点**：

- **2003**：OpenGL ES 1.0 发布，开启手机 3D 时代
- **2007**：ES 2.0 引入可编程管线，沿用范围极广
- **2012**：ES 3.0 增强阴影、实例化与纹理压缩
- **2020s**：逐步与 Vulkan/Metal 并行，存量设备基数巨大

**2. 三端窗口与函数加载（GLFW + GLAD + CMake）**

OpenGL 自己**不负责建窗口、收键盘鼠标、也不直接暴露所有高版本函数地址**，

##### 1.2 状态机规范：运行机制与判断

工程里标准搭档是 **GLFW（建窗口与上下文）+ GLAD（运行时加载驱动函数指针）+ CMake（跨平台构建）**。

- **自检动作**：创建窗口后立刻打印 `glGetString(GL_VENDOR)`、`GL_RENDERER`、`GL_VERSION`，确认你真的拿到了期望的显卡硬件加速上下文。

<hr class="ztjh-merge-sep" />

**衔接：第一帧清屏与双缓冲（Double Buffering）**

**1. 第一帧清屏与双缓冲（Double Buffering）**

如果程序一边往屏幕上擦掉旧画面、一边一笔一笔往同一块显存画新画面，肉眼就会看到惨烈的 **“画面撕裂与频闪”**！

##### 1.3 状态机规范：做法、误区与边界

**双缓冲** 就像舞台剧的两块幕布：
- **前台缓冲（Front Buffer）**：正在显示器上稳稳给观众看的完整一帧；
- **后台缓冲（Back Buffer）**：你在背后偷偷调用 `glClearColor` + `glClear` + `glDraw*` 绘制的下一帧；
- **交换瞬间（`glfwSwapBuffers`）**：整帧画完后瞬间对调前后台，再配合 **`glfwSwapInterval(1)` 开启垂直同步（VSync）**，防止跑出 2000 FPS 白白烧烤显卡且出现横向断层撕裂。
- **常见翻车**：只写死循环 `glClearColor(1,0,0,1)` 却忘了每帧调 **`glClear(GL_COLOR_BUFFER_BIT)`** 和 **`glfwPollEvents()`** → 窗口直接白屏“未响应”卡死！

#### 2. OpenGL / OpenGL ES 可编程渲染管线全景：OpenGL 不是软件库

```text
顶点数据 (VBO/VAO) ──► 顶点着色器 (Vertex Shader) ──► 图元装配与光栅
  化 ──► 片元着色器 (Fragment Shader) ──► 混合与深度测试 ──► 帧缓冲
  (FBO/屏幕)

```

#### 3. 底层结构：OpenGL 不是软件库

**1. OpenGL 不是软件库，而是一套“状态机规范”！**

OpenGL 本身只是一份由 Khronos 发布的 **API 接口标准**，
真正把像素画到屏幕上的驱动代码写在显卡厂商（NVIDIA / AMD / Intel / 高通 Adreno / ARMMali）的动态库里。
- **状态机心智模型**：你可以把 OpenGL 想成一台带 100 个旋钮的大型控制台，**先拨动绑定开关（`glBind*`），再按下干活按钮（`glDraw*`）**。忘了拨回开关，下一个画图指令就会误用上一个物体的材质、颜色或缓冲。
- **现代 Core Profile vs 老旧兼容模式**：**Core Profile（3.3+ 核心模式）** 彻底抛弃了慢而僵化的 `glBegin/glEnd` 固定管线，要求一切绘制都走 **可编程 Shader + GPU 缓冲对象**。学新项目直接从 Core Profile / ES 3.0 起步，别被十几年前老教材带沟里。
-

| 平台 | 环境准备要点 | 必踩坑点 |
| :--- | :--- | :--- |
| **Windows** | CMake + MSVC/MinGW + GLFW + GLAD | **先 `glfwMakeContextCurrent(win)`，再调 `gladLoadGLLoader`！** 顺序反了直接空指针崩。 |
| **Linux** | `sudo apt install libgl1-mesa-dev libglfw3-dev libx11-dev` | 虚拟机里可能只有软件渲染（llvmpipe），高版本特性受 Mesa 版本影响 |
| **macOS** | Xcode CLI + Homebrew `glfw` | **Apple 已冻结并弃用 OpenGL 在 `4.1 Core Profile`！** 建窗必须设 `GLFW_OPENGL_FORWARD_COMPAT = GL_TRUE`；现代苹果原生新项目建议转 **Metal** |

**2. 核心对象状态机速查器（VBO / VAO / EBO / FBO / EGL）**

新手学 OpenGL 最容易被一堆三个字母缩写绕晕，先用一张表把 **5 大核心对象** 一次性认清，再点下方互动实验室亲手拨一遍状态开关。

| 对象缩写 | 一句话大白话 | 存什么 / 管什么 |
| :--- | :--- | :--- |
| **`VBO`** | 显存里的原材料仓库 | 真正的顶点字节数组（位置、法线、UV 坐标） |
| **`VAO`** | 说明书 / 装配清单 | 记录“哪个 `VBO` 每隔多少字节取哪几个 float 给 Shader” |
| **`EBO`** | 顶点编号索引表 | 让矩形复用 4 个顶点画 2 个三角形，省下 33% 内存。 |
| **`FBO`** | 离屏帧缓冲（用于滤镜/后处理） | 不直接画上屏幕，先画进纹理做模糊/美颜/阴影再贴出来 |
| **`EGL`** | 移动/嵌入式胶水层 | 在 Android/Linux 嵌入式里把 OpenGL ES 上下文粘到屏幕 `Surface` 上 |

#### 4. 停手条件：OpenGL 不是软件库

<!-- WIDGET:opengl_state_lab -->

### 第 2 课 标准化设备坐标（NDC）

#### 1. 标准化设备坐标：核心要点与使用条件

不管用户拿的是 1080p 手机、4K 显示器还是 16:9 车机带鱼屏，顶点着色器最终输出的裁剪坐标除以 `w` 后，
**只有落在 `X, Y, Z ∈ [-1.0, +1.0]` 立方体里的点才会被留下来画到屏幕上！**
- **坐标方向死记**：`(-1, -1)` 在**左下角**、`(+1, +1)` 在**右上角**、`(0, 0)` 在正中心，超过 `1.0` 的部分会被 GPU 硬件免费裁剪掉。
- **映射到真实像素**：靠 **`glViewport(0, 0, width, height)`** 把 `[-1, 1]` 拉伸到窗口像素。一旦窗口被用户拖大或手机横竖屏旋转，**必须在回调里更新 `glViewport` 与投影矩阵 `aspect` 宽高比**，否则画面会被压扁拉长或只剩左下角一小块。
-

#### 2. VBO、VAO 与属性布局（stride / offset）

屏幕上画不出来图形，一半新手是因为 **`stride`（步长）** 和 **`offset`（起始偏移）** 算歪了！ 假设每个顶点交

错存 5 个 `float`：`[x, y, z, u, v]`（共 `20` 字节）：

假设每个顶点交错存 5 个 `float`：`[x, y, z, u, v]`（共 `20` 字节）：

```cpp
// 1. 先绑 VAO（它会把后面所有的属性配置和缓冲绑定全录下来！）
glBindVertexArray(vao);
glBindBuffer(GL_ARRAY_BUFFER, vbo);
glBufferData(GL_ARRAY_BUFFER, sizeof(verts), verts, GL_STATIC_DRAW);

// location=0 位置属性 (3个float，从第 0 字节起，步长 5*4=20 字节)
glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 5 * sizeof(float), (void*)0);
glEnableVertexAttribArray(0);

// location=1 纹理 UV 属性 (2个float，从第 3*4=12 字节起！)
glVertexAttribPointer(1, 2, GL_FLOAT, GL_FALSE, 5 * sizeof(float), (void*)(3 * sizeof(float)));
glEnableVertexAttribArray(1);

```

- **致命提醒**：**Core Profile 强制必须绑定 VAO！** 如果忘了 `glGenVertexArrays`/`glBindVertexArray`，`glDrawArrays` 会直接静默什么都不画。

<hr class="ztjh-merge-sep" />

**衔接：EBO` 索引复用与 `glDrawElements**

#### 3. EBO` 索引复用与 `glDrawElements

画一个矩形由 2 个三角形拼成（6 个顶点），其中对角线 2 个顶点被重复用了两次；画一个 10 万面人物模型时重复率更是惊人！
**`EBO`（Element Buffer Object）** 就是只存一份不重复顶点，
再用 `unsigned int indices[] = {0, 1, 2, 2, 3, 0}` 指定连接顺序。
- **生死顺序口诀**：**① 先绑 `VAO` → ② 再绑 `EBO` 并上传索引 → ③ 最后先解绑 `VAO`，绝不要在 `VAO` 还绑着时执行 `glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, 0)`！**
  *(原因：VAO 会忠实记录你对 `EBO` 的解绑动作，画图时索引缓冲就变空了，直接崩溃或全黑)*
- **调用切换**：用 **`glDrawElements(GL_TRIANGLES, 6, GL_UNSIGNED_INT, 0)`** 替代 `glDrawArrays`，并确认索引类型（`UNSIGNED_INT` vs `UNSIGNED_SHORT`）与数组类型严丝合缝。

#### 4. 编译、链接 `Shader Program` 与打印错误日志

新手黑屏 80% 是 GLSL 里少写了一个分号、拼错了一个变量名，**却没检查编译/链接返回值**！

OpenGL 编译出错不会像 C++ 那样弹弹窗报错，它会**安安静静给你一片纯黑**。

```cpp
// 务必把这段日志检查封装成 helper 函数，从第 1 天养成好习惯！
GLint ok = 0;
glGetShaderiv(shader, GL_COMPILE_STATUS, &ok);
if (!ok) {
    char log[1024];
    glGetShaderInfoLog(shader, sizeof(log), nullptr, log);
    fprintf(stderr, "Shader 编译失败:\n%s\n", log);
}
// 链接 Program 后同样必查 glGetProgramiv(prog, GL_LINK_STATUS, &ok) + glGetProgramInfoLog！

```

- **高频报错**：① `#version 330 core` / `#version 300 es` 前面不小心多了空行或注释；② 顶点 `out vec2 vUV` 与片元 `in vec2 vUv` 大小写不一致导致链接失败。

#### 5. Uniform 全局变量与动态动画

`Uniform` 是 **CPU 每帧往 GPU 着色器里塞参数的遥控器**（例如时间 `uTime`、变换矩阵 `uMVP`、色调tint、纹理槽位编号），同一次 `glDraw*` 里所有顶点和像素拿到的 `Uniform` 值都一模一样。
- **使用前必须记住 3 条规则**：
  1. **先 `glUseProgram(prog)` 再 `glUniform*`！** 没激活程序就设值会触发 `GL_INVALID_OPERATION` 且静默无效；
  2. **把 `glGetUniformLocation(prog, "uTime")` 缓存在初始化阶段**，别在每帧循环里重复按字符串查表浪费 CPU；
  3. **返回值是 `-1` 的两种原因**：① 名字拼错了；② 你在 Shader 里声明了这个变量却没真正用它算输出，GLSL 编译器直接把它优化删掉了。
- **动态动画最小体验**：把 `float pulse = 0.5f + 0.5f * sin(glfwGetTime());` 传给片元着色器控制亮暗，你的三角形就活起来了。

### 第 3 课 纹理加载、环绕、过滤与上下翻转坑

#### 1. 纹理加载：核心要点与使用条件

想给 3D 箱子或矩形贴照片，用轻便的单头文件库 **`stb_image.h`** 读出像素数组，
再走 `glGenTextures →

glBindTexture → glTexImage2D → glGenerateMipmap`

上传显存。
- **3 个必踩坑点**：
  1. **贴图倒着显示！** 常规 PNG/JPG 坐标原点在**左上角**，OpenGL 纹理 `UV (0,0)` 在**左下角** → 加载前一行加 **`stbi_set_flip_vertically_on_load(true)`** 瞬间摆正。
  2. **画面斜切拉花条纹！** OpenGL 默认按 **4 字节行对齐** 读取内存；遇到宽度不是 4 倍数的 RGB 3 通道图片时，必须先调 **`glPixelStorei(GL_UNPACK_ALIGNMENT, 1)`**。
  3. **过滤与环绕配对**：远看闪烁锯齿 → 开启 `GL_LINEAR_MIPMAP_LINEAR`（缩小过滤）与 `GL_LINEAR`（放大过滤）；UV 超出 `[0,1]` 边缘出黑边 → 设为 `GL_CLAMP_TO_EDGE`。

#### 2. 多纹理单元（`GL_TEXTURE0` / `sampler2D`）

一张材质经常同时需要 **漫反射底图 + 法线凹凸图 + 高光/水印贴图**，怎么同时绑给同一个 Shader 而不互相覆盖？ 靠 **纹理单元槽位（`GL_TEXTURE0 .. GL_TEX TURE15`）**。

靠 **纹理单元槽位（`GL_TEXTURE0 .. GL_TEXTURE15`）**。

```cpp
// ① 激活槽位 0 并绑底图  ② 激活槽位 1 并绑水印图
glActiveTexture(GL_TEXTURE0);
glBindTexture(GL_TEXTURE_2D, texBase);
glActiveTexture(GL_TEXTURE1);
glBindTexture(GL_TEXTURE_2D, texWatermark);

// ③ 告诉着色器里的两个 sampler2D 各自去几号槽位取值（只需传整数 0 和 1！）
glUseProgram(prog);
glUniform1i(locBase, 0);
glUniform1i(locWatermark, 1);

```

- **常见翻车**：只调了 `glBindTexture` 忘了 `glActiveTexture`，结果两张图全都覆盖到默认的 0 号槽位上，水印把底图吞没了。

#### 3. 3D 摄像机（`glm：lookAt` + `perspective`）

别手写 4×4 透视投影矩阵给自己找罪受，直接上 C++ 图形标准数学库 **`GLM`**（纯头文件，拷进工程就能用），牢记 **MVP 三步左乘链**：
- **`Model`（模型矩阵）**：把物体摆到世界里哪儿、转多少度、放多大（顺序：`缩放 → 旋转 → 平移`）；
- **`View`（视图矩阵）**：`glm::lookAt(eye, target, up)`，本质是把整个世界反着移到眼睛前面。
- **`Projection`（投影矩阵）**：`glm::perspective(glm::radians(45.0f), w/(float)h, 0.1f, 100.0f)`，制造“近大远小”！
- **深度精度坑**：`near` 近裁剪面**不要设为 `0.0001f`**； 深度缓冲在近处是非线性分布的，`near` 设太小会让远处墙面疯狂闪烁打架（**Z-Fighting**），一般取 `0.1f` 最稳妥。

<hr class="ztjh-merge-sep" />

**衔接：深度测试（`GL_DEPTH_TEST`）、面剔除与透明混合**

#### 4. 深度测试（`GL_DEPTH_TEST`）、面剔除与透明混合

3D 物体一转起来“后面的人穿到前面脸上了”？三个状态开关一次搞定：
1. **深度测试**：初始化调 `glEnable(GL_DEPTH_TEST)`，**且每帧清屏必写 `glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)`！**（漏清深度缓冲，第二帧全黑或新画面全被挡死）；
2. **背面剔除**：`glEnable(GL_CULL_FACE)`，GPU 直接跳过背对镜头的面，**白省一半渲染算力！**（前提：全部模型顶点统一逆时针 `CCW` 绕序，否则正面全被剔透明）；
3. **Alpha 透明混合**：`glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);`，**铁律：先画完所有不透明物体，再把透明物体按“从远到近”排序绘制**，否则半透明玻璃后面会错误镂空！

#### 5. 离屏渲染 `FBO`：滤镜、水印、后处理与阴影贴图

做美颜相机、直播特效、高斯模糊、HDR 泛光和车载 360° 全景环视（AVM）的核心武器就是 **多 Pass `FBO`（Framebuff er Object）乒乓渲染**。
- **标准构建 4 步**：`glGenFramebuffers` → 创建一张空 `GL_TEXTURE_2D` 挂成 **`GL_COLOR_ATTACHMENT0`** → 若需画 3D 物体再挂一个 `RBO` 深度模板缓冲 → **必查 `glCheckFramebufferStatus(GL_FRAMEBUFFER) == GL_FRAMEBUFFER_COMPLETE`**。
- **为什么叫“乒乓渲染”？** 例如高斯模糊要分“横向模糊”和“纵向模糊”两趟，Pass 1 从原图画进 `FBO_A`，Pass 2 拿 `FBO_A` 当输入画进 `FBO_B`，最后再画到屏幕默认帧缓冲 `0`！（绝不能同一个 Pass 里既读又写同一张纹理，那是未定义花屏行为）

#### 6. 光照基础：Blinn-Phong 与法线矩阵

想让冷冰冰的纯色几何体瞬间像金属、陶瓷或磨砂塑料？
**Blinn-Phong 模型** 把每像素光线拆成三份加法：

`环境光 Ambient + 漫反射 Diffuse + 镜面高光 Specular`。
- **关键坑点，法线矩阵**：如果给一个球体做了 **非均匀缩放**（比如 `scale(1, 3, 1)` 拉成橄榄球），直接拿 `Model` 矩阵乘顶点法线会让法线不再垂直于表面，高光方向全歪！**正确公式**：在 CPU 预算出 **`mat3(transpose(inverse(model)))`** 传进着色器，再 `normalize(uNormalMat * aNormal)`。
- **Gamma 校正提醒**：最终显示颜色建议留意线性空间 vs sRGB 输出（暗部泛死黑常是忘了 Gamma 转换）。
- **常见翻车**：忘记把 `viewPos` 和 `lightPos` 统一到同一坐标系（世界空间或观察空间），导致绕着物体转一圈高光居然跟着眼睛乱跑。

### 第 4 课 OpenGL ES 3.x 和桌面 OpenGL 有啥区别？

#### 1. OpenGL ES 3.x：常见误判与修正办法

OpenGL ES 是专门面向手机、车机与嵌入式 GPU 精简优化的子集，写跨平台渲染引擎时，最容易在这 3 处栽跟头：
1. **GLSL 首行与浮点精度**：桌面写 `#version 330 core`，ES 3.x 必须写 **`#version 300 es`** 且片元着色器**必须显式声明 `precision mediump float;`**（漏写必编译失败）；
2. **输出变量**：彻底淘汰老 ES 2.0 的 `gl_FragColor`，统一用自己声明的 **`out vec4 outColor;`** 与 **`texture()`** 替代 `texture2D()`；
3. **移动端硬件特性**：高通/Mali/苹果多为 **TBDR（分块延迟渲染）** 架构，**极端讨厌频繁 `glReadPixels` 读回 CPU、跨 FBO 来回切换与过重透明 Overdraw**；大图优先用 **`ETC2`（ES 3.0 必支持）/ `ASTC`** 硬件压缩纹理。

#### 2. GLSurfaceView vs 自建 EGL + 渲染线程

Android 上跑 GL 渲染有两条主流路线，选错会让后期接播放器/录像苦不堪言：

| 方案 | 优缺点 | 最适合场景 |
| :--- | :--- | :--- |
| **`GLSurfaceView`** | 官方封装好 EGL + 独立线程；但灵活性差、多窗口共享纹理麻烦 | 简单 3D 展示、静态滤镜预览（静态图务必设 `WHEN_DIRTY` 省电） |
| **自建 `EGLThread` + `SurfaceView`/`TextureView`** | 完全掌控上下文创建/共享、帧节奏与 **`eglPresentationTimeANDROID`** 时间戳 | **视频播放器、相机预览录屏、美颜直播、车机多屏共享纹理！** |

- **生死铁律**：一个 `EGLContext` 同一时刻只能绑定（`eglMakeCurrent`）到一个线程！**绝不要在 Android 主线程（UI 线程）直接调 `glBindTexture` / `glDrawArrays`**，轻则静默无效，重则画面撕裂闪退。

#### 3. 相机/视频零拷贝利器：SurfaceTexture + samplerExternalOESAndroid CameraX / Camera2 或 `MediaCodec` 硬解出来的视频帧，多半是硬件私有的 YUV 格式，
如果傻乎乎每帧转 RGB 拷贝回 CPU 再 `glTexImage2D` 上传，4K 视频直接卡死发烫。
- **正道零拷贝链路**：创建绑定 **`GL_TEXTURE_EXTERNAL_OES`** 的纹理 → 构造 `SurfaceTexture` → 交给相机/解码器输出 → 每帧在 GL 线程调 **`updateTexImage()`** + 取 **`getTransformMatrix(mtx)`**（**漏乘这个矩阵视频画面会倒立或拉伸错位！**）；
- **着色器必写扩展头**：

```glsl
  #version 300 es
  #extension GL_OES_EGL_image_external_essl3 : require
  precision mediump float;
  uniform samplerExternalOES sTex; // 绝不能写成普通 sampler2D。

```

<hr class="ztjh-merge-sep" />

**衔接：生命周期坑：退后台 EGL Context Lost（全黑）**

#### 4. 生命周期坑：退后台 EGL Context Lost（全黑）

在桌面 Windows 上最小化窗口，你的 GL 纹理和 Shader 稳稳躺在显存里；
但在 Android 手机上，**用户按 Home 键切回微信、锁屏或来电话时，系统随时可能回收销毁你的 EGL 上下文！**

- **防全黑 3 条规范**：
  1. 在 `onPause()` 及时暂停渲染循环、释放不需保活的重资源，防止后台白白耗电发热被系统杀进程；
  2. **保存好重新创建全部 GL 资源（Shader / VBO / 纹理）所需的状态描述**，回到前台触发 `onSurfaceCreated()` 时干净重建（**注意老的纹理整数 ID 已彻底作废，绝不能拿旧 ID 继续画！**）；
  3. **销毁顺序严格在 GL 线程内完成**：`deleteProgram/Textures → eglDestroySurface → eglDestroyContext → eglTerminate`。

#### 5. 衔接 JNI/NDK（C++ 跨平台渲染内核）

大型音视频 App、美颜 SDK 与智能座舱 HMI 的标准架构都是 **“壳薄核厚”**：
- **上层 Kotlin/Java 壳**：管权限申请、Activity 生命周期、触摸手势与 `Surface` 传递（通过 `ANativeWindow_fromSurface` 交出物理画布指针）；
- **底层 C++ 核心**（链接 `libGLESv3.so` + `libEGL.so` + `libandroid.so`）：承载全部矩阵数学、多 Pass 滤镜链、文字图集与着色器管线，**同一套核心 C++ 渲染代码稍作平台胶水适配，就能同时跑 Android、iOS（借助 ANGLE/Metal）、Windows 与车机 Linux！**
- **跨安全边界**：记得在 JNI 里释放 `ANativeWindow_release(win)` 并防主线程销毁窗口与 GL 线程正在 `eglSwapBuffers` 发生竞态崩溃（加互斥锁或等待 GL 线程确认退出）。

### 第 5 课 常用调试：glGetError()、KHR_debug 与 RenderDoc

#### 1. 常用调试：常见误判与修正办法

图形 bug 最折磨人的地方是“黑屏不报错”，但老手从不瞎猜改数字，按这 **3 层调试梯子** 秒定位：
1. **每次关键调用后查 `glGetError()`**（或开启桌面/ES 3.2 `GL_DEBUG_OUTPUT` 回调，报错瞬间自动打印出错行号与原因）；
2. **用免费神级抓帧器 [RenderDoc](https://renderdoc.org/) 截 1 帧**：逐个 `Draw Call` 回放查看顶点输入网格、变换后位置、绑定纹理、深度缓冲、Uniform 数值与单像素着色的每一步演变，效率直接翻 10 倍。
3. **查真实 GPU 瓶颈**：Android 真机配合 **Android GPU Inspector (AGI)**，区分到底是“顶点/Draw Call 太多”还是“像素 Overdraw / 纹理带宽打爆”！
- **小习惯**：调试构建宏包裹错误检查，发布前别在热循环每帧狂打 `glGetError()` 同步等待流水线。

#### 2. 离屏双 Pass 黑白/暖色滤镜播放器练习

按下面 4 步做完这个最小闭环作品，就算真正把 OpenGL 工程管线打通了：
1. 画一个全屏带图片纹理的矩形（`VBO + VAO + EBO` + 修正翻转与对齐）；
2. 创建 **`FBO` + 颜色附件纹理**，Pass 1 将原图渲染进 `FBO`（并检查 `GL_FRAMEBUFFER_COMPLETE`）；
3. Pass 2 解绑回默认屏幕帧缓冲 `0`，把 `FBO` 纹理绑到 `GL_TEXTURE0`，在片元着色器里加上可切换的 **黑白灰度（`dot(rgb, vec3(0.299, 0.587, 0.114))`）** 或 **暖色暗角（`vignette`）** 滤镜输出到屏幕；
4. 用 **`RenderDoc`** 截 1 帧，亲眼核验 Pass 1 附件图与 Pass 2 最终屏显图，并制造一次漏绑 VAO 黑屏后用日志精准修复。

#### 3. 毕业最小交付

只做窗口、深度测试、顶点/索引缓冲、一张自有纹理与最小 shader，先显示无纹理网格，再加资源。

故意使着色器编译失败并验证错误日志，然后注入上下文丢失/恢复，记录所有对象重建。

只做窗口、深度测试、顶点/索引缓冲、一张自有纹理与最小 shader，先显示无纹理网格，再加资源。 故意使着色器编译失败并验证错误日志，然后注入上下文丢失/恢复，记录所有对象重建。 核对材料包括属性布局、uniform、索引类型、清理顺序、帧时间与内存、GPU 对象计数、失败日志、不同 DPR 与最小目标设备结果；不只截一张成功画面。

不只截一张成功画面。
