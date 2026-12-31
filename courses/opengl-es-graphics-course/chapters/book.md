# OpenGL 与 OpenGL ES 跨平台图形开发实战（22 课 + 2 附录）


> **官方规范与权威学习文档**：[Khronos OpenGL 规范](https://www.khronos.org/opengl/) · [OpenGL ES 官方文档](https://www.khronos.org/opengles/) · [LearnOpenGL（经典神站）](https://learnopengl.com/) · [Android OpenGL ES 指南](https://developer.android.com/develop/ui/views/graphics/opengl/about-opengl) · [RenderDoc 抓帧调试](https://renderdoc.org/)
> *定位说明：衔接 [《实时图形渲染与 Shader》](../graphics-shader-webgl-course/实时图形渲染与Shader编程入门_WebGL_GLSL_Vulkan教程.html)（侧重数学与片元创意），本课专门分步拆解 **工程里的 OpenGL 3.3+ Core Profile 状态机、跨平台 C++ 窗口加载与 Android OpenGL ES 3.x / EGL / 视频相机纹理实战！***

> **前置知识与本课定位**：请先掌握 [《C++ 基础》](../cpp-zero-to-job/cpp_full_course.html)（或 Android Kotlin/Java）、[《数理逻辑桥接课》](../cs-math-logic-foundation/程序员与AI零基础数理逻辑桥接课.html) 与 [《Shader 与图形渲染》](../graphics-shader-webgl-course/实时图形渲染与Shader编程入门_WebGL_GLSL_Vulkan教程.html)。

## 阶段一：OpenGL 认知与 Win / macOS / Linux 环境搭建（第 1–4 课）
### 第 1 课 `【核心必学】` OpenGL 不是软件库，而是一套“状态机规范”！
OpenGL 本身只是一份由 Khronos 发布的 **API 接口标准**，真正把像素画到屏幕上的驱动代码写在显卡厂商（NVIDIA / AMD / Intel / 高通 Adreno / ARM Mali）的动态库里。
- **状态机心智模型**：你可以把 OpenGL 想成一台带 100 个旋钮的大型控制台——**先拨动绑定开关（`glBind*`），再按下干活按钮（`glDraw*`）**。忘了拨回开关，下一个画图指令就会误用上一个物体的材质、颜色或缓冲。
- **现代 Core Profile vs 老旧兼容模式**：**Core Profile（3.3+ 核心模式）** 彻底抛弃了慢而僵化的 `glBegin/glEnd` 固定管线，要求一切绘制都走 **可编程 Shader + GPU 缓冲对象**。学新项目直接从 Core Profile / ES 3.0 起步，别被十几年前老教材带沟里。
- 

#### OpenGL / OpenGL ES 可编程渲染管线全景

```text
顶点数据 (VBO/VAO) ──► 顶点着色器 (Vertex Shader) ──► 图元装配与光栅
  化 ──► 片元着色器 (Fragment Shader) ──► 混合与深度测试 ──► 帧缓冲
  (FBO/屏幕)
```

### 第 2 课 `【核心必学】` 三端窗口与函数加载（GLFW + GLAD + CMake）
OpenGL 自己**不负责建窗口、收键盘鼠标、也不直接暴露所有高版本函数地址**——工程里标准搭档是 **GLFW（建窗口与上下文）+ GLAD（运行时加载驱动函数指针）+ CMake（跨平台构建）**。

| 平台 | 环境准备要点 | 必踩坑点 |
| :--- | :--- | :--- |
| **Windows** | CMake + MSVC/MinGW + GLFW + GLAD | **先 `glfwMakeContextCurrent(win)`，再调 `gladLoadGLLoader`！** 顺序反了直接空指针崩。 |
| **Linux** | `sudo apt install libgl1-mesa-dev libglfw3-dev libx11-dev` | 虚拟机里可能只有软件渲染（llvmpipe），高版本特性受 Mesa 版本影响 |
| **macOS** | Xcode CLI + Homebrew `glfw` | **Apple 已冻结并弃用 OpenGL 在 `4.1 Core Profile`！** 建窗必须设 `GLFW_OPENGL_FORWARD_COMPAT = GL_TRUE`；现代苹果原生新项目建议转 **Metal** |

- **自检动作**：创建窗口后立刻打印 `glGetString(GL_VENDOR)`、`GL_RENDERER`、`GL_VERSION`，确认你真的拿到了期望的显卡硬件加速上下文。

### 第 3 课 `【核心必学】` 第一帧清屏与双缓冲（Double Buffering）
如果程序一边往屏幕上擦掉旧画面、一边一笔一笔往同一块显存画新画面，肉眼就会看到惨烈的 **“画面撕裂与频闪”**！**双缓冲** 就像舞台剧的两块幕布：
- **前台缓冲（Front Buffer）**：正在显示器上稳稳给观众看的完整一帧；
- **后台缓冲（Back Buffer）**：你在背后偷偷调用 `glClearColor` + `glClear` + `glDraw*` 绘制的下一帧；
- **交换瞬间（`glfwSwapBuffers`）**：整帧画完后瞬间对调前后台，再配合 **`glfwSwapInterval(1)` 开启垂直同步（VSync）**，防止跑出 2000 FPS 白白烧烤显卡且出现横向断层撕裂。
- **常见翻车**：只写死循环 `glClearColor(1,0,0,1)` 却忘了每帧调 **`glClear(GL_COLOR_BUFFER_BIT)`** 和 **`glfwPollEvents()`** → 窗口直接白屏“未响应”卡死！

### 第 4 课 `【核心必学】` 核心对象状态机速查器（VBO / VAO / EBO / FBO / EGL）
新手学 OpenGL 最容易被一堆三个字母缩写绕晕——先用一张表把 **5 大核心对象** 一次性认清，再点下方互动实验室亲手拨一遍状态开关。

| 对象缩写 | 一句话大白话 | 存什么 / 管什么 |
| :--- | :--- | :--- |
| **`VBO`** | 显存里的原材料仓库 | 真正的顶点字节数组（位置、法线、UV 坐标） |
| **`VAO`** | 说明书 / 装配清单 | 记录“哪个 `VBO` 每隔多少字节取哪几个 float 给 Shader” |
| **`EBO`** | 顶点编号索引表 | 让矩形复用 4 个顶点画 2 个三角形，省下 33% 内存。 |
| **`FBO`** | 离屏帧缓冲（用于滤镜/后处理） | 不直接画上屏幕，先画进纹理做模糊/美颜/阴影再贴出来 |
| **`EGL`** | 移动/嵌入式胶水层 | 在 Android/Linux 嵌入式里把 OpenGL ES 上下文粘到屏幕 `Surface` 上 |

<!-- WIDGET:opengl_state_lab -->

## 阶段二：画出你的第一个现代三角形与矩形（第 5–9 课）
### 第 5 课 `【核心必学】` 标准化设备坐标（NDC：`-1 ~ +1`）
不管用户拿的是 1080p 手机、4K 显示器还是 16:9 车机带鱼屏，顶点着色器最终输出的裁剪坐标除以 `w` 后，**只有落在 `X, Y, Z ∈ [-1.0, +1.0]` 立方体里的点才会被留下来画到屏幕上！**
- **坐标方向死记**：`(-1, -1)` 在**左下角**、`(+1, +1)` 在**右上角**、`(0, 0)` 在正中心——超过 `1.0` 的部分会被 GPU 硬件免费裁剪掉。
- **映射到真实像素**：靠 **`glViewport(0, 0, width, height)`** 把 `[-1, 1]` 拉伸到窗口像素。一旦窗口被用户拖大或手机横竖屏旋转，**必须在回调里更新 `glViewport` 与投影矩阵 `aspect` 宽高比**，否则画面会被压扁拉长或只剩左下角一小块。
- 
### 第 6 课 `【核心必学】` `VBO`、`VAO` 与属性布局（`stride` / `offset`）
屏幕上画不出来图形，一半新手是因为 **`stride`（步长）** 和 **`offset`（起始偏移）** 算歪了！假设每个顶点交错存 5 个 `float`：`[x, y, z, u, v]`（共 `20` 字节）：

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

### 第 7 课 `【核心必学】` `EBO` 索引复用与 `glDrawElements`
画一个矩形由 2 个三角形拼成（6 个顶点），其中对角线 2 个顶点被重复用了两次；画一个 10 万面人物模型时重复率更是惊人！**`EBO`（Element Buffer Object）** 就是只存一份不重复顶点，再用 `unsigned int indices[] = {0, 1, 2, 2, 3, 0}` 指定连接顺序。
- **生死顺序口诀**：**① 先绑 `VAO` → ② 再绑 `EBO` 并上传索引 → ③ 最后先解绑 `VAO`，绝不要在 `VAO` 还绑着时执行 `glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, 0)`！**
  *(原因：VAO 会忠实记录你对 `EBO` 的解绑动作——画图时索引缓冲就变空了，直接崩溃或全黑)*
- **调用切换**：用 **`glDrawElements(GL_TRIANGLES, 6, GL_UNSIGNED_INT, 0)`** 替代 `glDrawArrays`，并确认索引类型（`UNSIGNED_INT` vs `UNSIGNED_SHORT`）与数组类型严丝合缝。

### 第 8 课 `【核心必学】` 编译、链接 `Shader Program` 与打印错误日志
新手黑屏 80% 是 GLSL 里少写了一个分号、拼错了一个变量名，**却没检查编译/链接返回值**！OpenGL 编译出错不会像 C++ 那样弹弹窗报错，它会**安安静静给你一片纯黑**。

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

### 第 9 课 `【核心必学】` `Uniform` 全局变量与动态动画
`Uniform` 是 **CPU 每帧往 GPU 着色器里塞参数的遥控器**（例如时间 `uTime`、变换矩阵 `uMVP`、色调tint、纹理槽位编号）——同一次 `glDraw*` 里所有顶点和像素拿到的 `Uniform` 值都一模一样。
- **使用前必须记住 3 条规则**：
  1. **先 `glUseProgram(prog)` 再 `glUniform*`！** 没激活程序就设值会触发 `GL_INVALID_OPERATION` 且静默无效；
  2. **把 `glGetUniformLocation(prog, "uTime")` 缓存在初始化阶段**，别在每帧循环里重复按字符串查表浪费 CPU；
  3. **返回值是 `-1` 的两种原因**：① 名字拼错了；② 你在 Shader 里声明了这个变量却没真正用它算输出，GLSL 编译器直接把它优化删掉了。
- **动态动画最小体验**：把 `float pulse = 0.5f + 0.5f * sin(glfwGetTime());` 传给片元着色器控制亮暗，你的三角形就活起来了。

## 阶段三：纹理、3D 变换与帧缓冲离屏渲染（第 10–15 课）
### 第 10 课 `【核心必学】` 纹理加载、环绕、过滤与上下翻转坑
想给 3D 箱子或矩形贴照片，用轻便的单头文件库 **`stb_image.h`** 读出像素数组，再走 `glGenTextures → glBindTexture → glTexImage2D → glGenerateMipmap` 上传显存。
- **3 个必踩坑点**：
  1. **贴图倒着显示！** 常规 PNG/JPG 坐标原点在**左上角**，OpenGL 纹理 `UV (0,0)` 在**左下角** → 加载前一行加 **`stbi_set_flip_vertically_on_load(true)`** 瞬间摆正。
  2. **画面斜切拉花条纹！** OpenGL 默认按 **4 字节行对齐** 读取内存；遇到宽度不是 4 倍数的 RGB 3 通道图片时，必须先调 **`glPixelStorei(GL_UNPACK_ALIGNMENT, 1)`**。
  3. **过滤与环绕配对**：远看闪烁锯齿 → 开启 `GL_LINEAR_MIPMAP_LINEAR`（缩小过滤）与 `GL_LINEAR`（放大过滤）；UV 超出 `[0,1]` 边缘出黑边 → 设为 `GL_CLAMP_TO_EDGE`。

### 第 11 课 `【核心必学】` 多纹理单元（`GL_TEXTURE0` / `sampler2D`）
一张材质经常同时需要 **漫反射底图 + 法线凹凸图 + 高光/水印贴图**，怎么同时绑给同一个 Shader 而不互相覆盖？靠 **纹理单元槽位（`GL_TEXTURE0 .. GL_TEXTURE15`）**。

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

### 第 12 课 `【核心必学】` 3D 摄像机（`glm::lookAt` + `perspective`）
别手写 4×4 透视投影矩阵给自己找罪受——直接上 C++ 图形标准数学库 **`GLM`**（纯头文件，拷进工程就能用），牢记 **MVP 三步左乘链**：
- **`Model`（模型矩阵）**：把物体摆到世界里哪儿、转多少度、放多大（顺序：`缩放 → 旋转 → 平移`）；
- **`View`（视图矩阵）**：`glm::lookAt(eye, target, up)`，本质是把整个世界反着移到眼睛前面。
- **`Projection`（投影矩阵）**：`glm::perspective(glm::radians(45.0f), w/(float)h, 0.1f, 100.0f)`，制造“近大远小”！
- **深度精度坑**：`near` 近裁剪面**不要设为 `0.0001f`**； 深度缓冲在近处是非线性分布的，`near` 设太小会让远处墙面疯狂闪烁打架（**Z-Fighting**），一般取 `0.1f` 最稳妥。

### 第 13 课 `【核心必学】` 深度测试（`GL_DEPTH_TEST`）、面剔除与透明混合
3D 物体一转起来“后面的人穿到前面脸上了”？三个状态开关一次搞定：
1. **深度测试**：初始化调 `glEnable(GL_DEPTH_TEST)`，**且每帧清屏必写 `glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)`！**（漏清深度缓冲，第二帧全黑或新画面全被挡死）；
2. **背面剔除**：`glEnable(GL_CULL_FACE)`，GPU 直接跳过背对镜头的面，**白省一半渲染算力！**（前提：全部模型顶点统一逆时针 `CCW` 绕序，否则正面全被剔透明）；
3. **Alpha 透明混合**：`glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);`——**铁律：先画完所有不透明物体，再把透明物体按“从远到近”排序绘制**，否则半透明玻璃后面会错误镂空！

### 第 14 课 `【核心必学】` 离屏渲染 `FBO`：滤镜、水印、后处理与阴影贴图
做美颜相机、直播特效、高斯模糊、HDR 泛光和车载 360° 全景环视（AVM）的核心武器就是 **多 Pass `FBO`（Framebuffer Object）乒乓渲染**。
- **标准构建 4 步**：`glGenFramebuffers` → 创建一张空 `GL_TEXTURE_2D` 挂成 **`GL_COLOR_ATTACHMENT0`** → 若需画 3D 物体再挂一个 `RBO` 深度模板缓冲 → **必查 `glCheckFramebufferStatus(GL_FRAMEBUFFER) == GL_FRAMEBUFFER_COMPLETE`**。
- **为什么叫“乒乓渲染”？** 例如高斯模糊要分“横向模糊”和“纵向模糊”两趟——Pass 1 从原图画进 `FBO_A`，Pass 2 拿 `FBO_A` 当输入画进 `FBO_B`，最后再画到屏幕默认帧缓冲 `0`！（绝不能同一个 Pass 里既读又写同一张纹理，那是未定义花屏行为）

### 第 15 课 `【进阶精通】` 光照基础：Blinn-Phong 与法线矩阵
想让冷冰冰的纯色几何体瞬间像金属、陶瓷或磨砂塑料？**Blinn-Phong 模型** 把每像素光线拆成三份加法：`环境光 Ambient + 漫反射 Diffuse + 镜面高光 Specular`。
- **关键坑点——法线矩阵**：如果给一个球体做了 **非均匀缩放**（比如 `scale(1, 3, 1)` 拉成橄榄球），直接拿 `Model` 矩阵乘顶点法线会让法线不再垂直于表面，高光方向全歪！**正确公式**：在 CPU 预算出 **`mat3(transpose(inverse(model)))`** 传进着色器，再 `normalize(uNormalMat * aNormal)`。
- **Gamma 校正提醒**：最终显示颜色建议留意线性空间 vs sRGB 输出（暗部泛死黑常是忘了 Gamma 转换）。
- **常见翻车**：忘记把 `viewPos` 和 `lightPos` 统一到同一坐标系（世界空间或观察空间），导致绕着物体转一圈高光居然跟着眼睛乱跑。

## 阶段四：Android OpenGL ES 3.x 与 `EGL` 实战专题（第 16–20 课）
### 第 16 课 `【核心必学】` OpenGL ES 3.x 和桌面 OpenGL 有啥区别？
OpenGL ES 是专门面向手机、车机与嵌入式 GPU 精简优化的子集——写跨平台渲染引擎时，最容易在这 3 处栽跟头：
1. **GLSL 首行与浮点精度**：桌面写 `#version 330 core`，ES 3.x 必须写 **`#version 300 es`** 且片元着色器**必须显式声明 `precision mediump float;`**（漏写必编译失败）；
2. **输出变量**：彻底淘汰老 ES 2.0 的 `gl_FragColor`，统一用自己声明的 **`out vec4 outColor;`** 与 **`texture()`** 替代 `texture2D()`；
3. **移动端硬件特性**：高通/Mali/苹果多为 **TBDR（分块延迟渲染）** 架构，**极端讨厌频繁 `glReadPixels` 读回 CPU、跨 FBO 来回切换与过重透明 Overdraw**；大图优先用 **`ETC2`（ES 3.0 必支持）/ `ASTC`** 硬件压缩纹理。

### 第 17 课 `【核心必学】` `GLSurfaceView` vs 自建 `EGL` + 渲染线程
Android 上跑 GL 渲染有两条主流路线，选错会让后期接播放器/录像苦不堪言：

| 方案 | 优缺点 | 最适合场景 |
| :--- | :--- | :--- |
| **`GLSurfaceView`** | 官方封装好 EGL + 独立线程；但灵活性差、多窗口共享纹理麻烦 | 简单 3D 展示、静态滤镜预览（静态图务必设 `WHEN_DIRTY` 省电） |
| **自建 `EGLThread` + `SurfaceView`/`TextureView`** | 完全掌控上下文创建/共享、帧节奏与 **`eglPresentationTimeANDROID`** 时间戳 | **视频播放器、相机预览录屏、美颜直播、车机多屏共享纹理！** |

- **生死铁律**：一个 `EGLContext` 同一时刻只能绑定（`eglMakeCurrent`）到一个线程！**绝不要在 Android 主线程（UI 线程）直接调 `glBindTexture` / `glDrawArrays`**——轻则静默无效，重则画面撕裂闪退。

### 第 18 课 `【核心必学】` 相机/视频零拷贝利器：`SurfaceTexture` + `samplerExternalOES`
Android CameraX / Camera2 或 `MediaCodec` 硬解出来的视频帧，多半是硬件私有的 YUV 格式——如果傻乎乎每帧转 RGB 拷贝回 CPU 再 `glTexImage2D` 上传，4K 视频直接卡死发烫。
- **正道零拷贝链路**：创建绑定 **`GL_TEXTURE_EXTERNAL_OES`** 的纹理 → 构造 `SurfaceTexture` → 交给相机/解码器输出 → 每帧在 GL 线程调 **`updateTexImage()`** + 取 **`getTransformMatrix(mtx)`**（**漏乘这个矩阵视频画面会倒立或拉伸错位！**）；
- **着色器必写扩展头**：
  ```glsl
  #version 300 es
  #extension GL_OES_EGL_image_external_essl3 : require
  precision mediump float;
  uniform samplerExternalOES sTex; // 绝不能写成普通 sampler2D。
  ```

### 第 19 课 `【核心必学】` 生命周期坑：退后台 EGL Context Lost（全黑）
在桌面 Windows 上最小化窗口，你的 GL 纹理和 Shader 稳稳躺在显存里；但在 Android 手机上，**用户按 Home 键切回微信、锁屏或来电话时，系统随时可能回收销毁你的 EGL 上下文！**
- **防全黑 3 条规范**：
  1. 在 `onPause()` 及时暂停渲染循环、释放不需保活的重资源，防止后台白白耗电发热被系统杀进程；
  2. **保存好重新创建全部 GL 资源（Shader / VBO / 纹理）所需的状态描述**，回到前台触发 `onSurfaceCreated()` 时干净重建（**注意老的纹理整数 ID 已彻底作废，绝不能拿旧 ID 继续画！**）；
  3. 销毁顺序严格在 GL 线程内完成：`deleteProgram/Textures → eglDestroySurface → eglDestroyContext → eglTerminate`。

### 第 20 课 `【进阶精通】` 衔接 JNI/NDK（C++ 跨平台渲染内核）
大型音视频 App、美颜 SDK 与智能座舱 HMI 的标准架构都是 **“壳薄核厚”**：
- **上层 Kotlin/Java 壳**：管权限申请、Activity 生命周期、触摸手势与 `Surface` 传递（通过 `ANativeWindow_fromSurface` 交出物理画布指针）；
- **底层 C++ 核心**（链接 `libGLESv3.so` + `libEGL.so` + `libandroid.so`）：承载全部矩阵数学、多 Pass 滤镜链、文字图集与着色器管线——**同一套核心 C++ 渲染代码稍作平台胶水适配，就能同时跑 Android、iOS（借助 ANGLE/Metal）、Windows 与车机 Linux！**
- **跨边界提醒**：记得在 JNI 里释放 `ANativeWindow_release(win)` 并防主线程销毁窗口与 GL 线程正在 `eglSwapBuffers` 发生竞态崩溃（加互斥锁或等待 GL 线程确认退出）。

## 阶段五：调试优化与通关实战（第 21–22 课）
### 第 21 课 `【进阶精通】` 常用调试：`glGetError()`、`KHR_debug` 与 `RenderDoc`
图形 bug 最折磨人的地方是“黑屏不报错”，但老手从不瞎猜改数字——按这 **3 层调试梯子** 秒定位：
1. **每次关键调用后查 `glGetError()`**（或开启桌面/ES 3.2 `GL_DEBUG_OUTPUT` 回调，报错瞬间自动打印出错行号与原因）；
2. **用免费神级抓帧器 [RenderDoc](https://renderdoc.org/) 截 1 帧**：逐个 `Draw Call` 回放查看顶点输入网格、变换后位置、绑定纹理、深度缓冲、Uniform 数值与单像素着色的每一步演变，效率直接翻 10 倍。
3. **查真实 GPU 瓶颈**：Android 真机配合 **Android GPU Inspector (AGI)**，区分到底是“顶点/Draw Call 太多”还是“像素 Overdraw / 纹理带宽打爆”！
- **小习惯**：调试构建宏包裹错误检查，发布前别在热循环每帧狂打 `glGetError()` 同步等待流水线。

### 第 22 课 `【进阶精通】` 离屏双 Pass 黑白/暖色滤镜播放器练习
按下面 4 步做完这个最小闭环作品，就算真正把 OpenGL 工程管线打通了：
1. 画一个全屏带图片纹理的矩形（`VBO + VAO + EBO` + 修正翻转与对齐）；
2. 创建 **`FBO` + 颜色附件纹理**，Pass 1 将原图渲染进 `FBO`（并检查 `GL_FRAMEBUFFER_COMPLETE`）；
3. Pass 2 解绑回默认屏幕帧缓冲 `0`，把 `FBO` 纹理绑到 `GL_TEXTURE0`，在片元着色器里加上可切换的 **黑白灰度（`dot(rgb, vec3(0.299, 0.587, 0.114))`）** 或 **暖色暗角（`vignette`）** 滤镜输出到屏幕；
4. 用 **`RenderDoc`** 截 1 帧，亲眼核验 Pass 1 附件图与 Pass 2 最终屏显图，并制造一次漏绑 VAO 黑屏后用日志精准修复。

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：先在桌面 OpenGL 3.3 建一个 64×64 FBO，清屏为红色再读回中心像素，确认帧缓冲完整与无 GL 错误；进阶再给矩阵列主序上传和状态恢复增量。

**Lv1｜零基础最小版（OpenGL 3.3 + GLFW + GLEW；本机无 C++ 编译器/图形环境，未实机编译）**

1. **建目录与最低版本**：安装 C++17、GLFW 3.3+、GLEW 2.2+ 和可见/离屏图形驱动；macOS/Linux 可用 `pkg-config`，Windows 可用 vcpkg。执行：
   - Windows PowerShell：`New-Item -ItemType Directory -Force gl-fbo; Set-Location gl-fbo`
   - macOS/Linux：`mkdir -p gl-fbo && cd gl-fbo`
2. **写入完整代码**：保存为 `fbo_probe.cpp`，以下 48 行创建离屏纹理、渲染并读回 1 个 RGBA 像素：

```cpp
#include <GL/glew.h>
#include <GLFW/glfw3.h>
#include <array>
#include <cstdio>

int main() {
    if (!glfwInit()) return 1;
    glfwWindowHint(GLFW_CONTEXT_VERSION_MAJOR, 3);
    glfwWindowHint(GLFW_CONTEXT_VERSION_MINOR, 3);
    glfwWindowHint(GLFW_OPENGL_PROFILE, GLFW_OPENGL_CORE_PROFILE);
#ifdef __APPLE__
    // macOS 只提供前向兼容的 Core 上下文；缺这个提示会直接创建失败。
    glfwWindowHint(GLFW_OPENGL_FORWARD_COMPAT, GLFW_TRUE);
#endif
    glfwWindowHint(GLFW_VISIBLE, GLFW_FALSE);
    GLFWwindow* window = glfwCreateWindow(64, 64, "fbo", nullptr, nullptr);
    if (!window) return 2;
    glfwMakeContextCurrent(window);
    if (glewInit() != GLEW_OK) return 3;

    GLuint fbo = 0, texture = 0;
    glGenFramebuffers(1, &fbo);
    glBindFramebuffer(GL_FRAMEBUFFER, fbo);
    glGenTextures(1, &texture);
    glBindTexture(GL_TEXTURE_2D, texture);
    // 必须先分配不可变纹理存储，再挂到颜色附件，否则 FBO 不完整。
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, 64, 64, 0,
                 GL_RGBA, GL_UNSIGNED_BYTE, nullptr);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
    glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0,
                           GL_TEXTURE_2D, texture, 0);
    const GLenum status = glCheckFramebufferStatus(GL_FRAMEBUFFER);
    if (status != GL_FRAMEBUFFER_COMPLETE) {
        std::printf("fbo_status=0x%X\n", status);
        return 4;
    }

    glViewport(0, 0, 64, 64);
    glClearColor(1.0f, 0.0f, 0.0f, 1.0f);
    glClear(GL_COLOR_BUFFER_BIT);
    std::array<unsigned char, 4> pixel{};
    glReadPixels(32, 32, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, pixel.data());
    const GLenum error = glGetError();
    std::printf("fbo=COMPLETE pixel=%u,%u,%u,%u error=%u\n",
                pixel[0], pixel[1], pixel[2], pixel[3], error);

    glDeleteTextures(1, &texture);
    glDeleteFramebuffers(1, &fbo);
    glfwDestroyWindow(window);
    glfwTerminate();
    return error == GL_NO_ERROR ? 0 : 5;
}
```

3. **运行命令与预期输出**：在已安装开发包的 Linux/macOS 图形环境执行：
`g++ -std=c++17 fbo_probe.cpp $(pkg-config --cflags --libs glew glfw3) -o fbo_probe && ./fbo_probe`
预期输出：`fbo=COMPLETE pixel=255,0,0,255 error=0`
4. **真实报错与修法**：若输出 `fbo_status=0x8CD6`（`GL_FRAMEBUFFER_INCOMPLETE_ATTACHMENT`），原因是纹理未分配存储就挂到 FBO；修法是一行把 `glTexImage2D` 放在 `glFramebufferTexture2D` 之前并检查错误。

**Lv2｜进阶升级（状态隔离 + 列主序 MVP 上传 + 大厂目录）**

目录树（≤72 列）：
```text
gl-fbo/
├── src/{context,input,renderer,framebuffer,capture}/
├── shaders/{mesh.vert,mesh.frag}
├── assets/{texture,model}/
├── capture/{frame-0001.ppm,manifest.json}
├── evidence/{renderdoc.json,fps.json,gl-errors.log}
└── scripts/{build.sh,smoke.sh}
```

在 `renderer/draw.cpp` 增加 30 行，每帧保存并恢复 GL 状态，矩阵按列主序传给 uniform：
```cpp
#include <array>
#include <GLES3/gl3.h>

struct RenderState {
    GLboolean depth = glIsEnabled(GL_DEPTH_TEST);
    GLboolean blend = glIsEnabled(GL_BLEND);
    GLboolean cull = glIsEnabled(GL_CULL_FACE);
    ~RenderState() {
        depth ? glEnable(GL_DEPTH_TEST) : glDisable(GL_DEPTH_TEST);
        blend ? glEnable(GL_BLEND) : glDisable(GL_BLEND);
        cull ? glEnable(GL_CULL_FACE) : glDisable(GL_CULL_FACE);
    }
};

void drawFrame(GLuint program, GLint mvpLoc, GLuint vao,
               const std::array<float, 16>& columnMajorMvp) {
    // 每帧显式保存并在析构时恢复状态，绘制提前返回也不会污染后续渲染器。
    RenderState saved;
    glEnable(GL_DEPTH_TEST);
    glEnable(GL_BLEND);
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    glEnable(GL_CULL_FACE);
    glFrontFace(GL_CCW);
    glUseProgram(program);
    // GL_FALSE 表示矩阵不转置；数组已经在 C++ 端排成列主序。
    glUniformMatrix4fv(mvpLoc, 1, GL_FALSE, columnMajorMvp.data());
    glBindVertexArray(vao);
    glDrawElements(GL_TRIANGLES, 6, GL_UNSIGNED_SHORT, nullptr);
    glBindVertexArray(0);
    glUseProgram(0);
}
```
在授权设备/桌面实跑后验收 `glGetError()==0`、720p 连续 600 帧 P95 不超过 16.7ms、旋转与透明恢复正确；本机无开发库和 GPU，本段未编译。

**Lv3｜准上线加固**
- **配置与素材**：纹理、模型与 LUT 只来自自有或已授权素材，版本和哈希写清单；网络与调试开关放配置，仓库零密钥、零用户隐私。
- **日志、追踪与健康**：按帧记录 `trace_id/frame/draw_ms/gl_error`，崩溃时输出 GPU/驱动/上下文版本；健康检查覆盖上下文创建、FBO 完整与帧时间 P95。
- **稳定性**：GL 状态用 RAII 恢复，离屏目标销毁前解绑，上下文丢失可重建资源；帧队列有界并丢弃过期帧，窗口关闭幂等释放 VAO/VBO/纹理/FBO。
- **安全与渲染边界**：只运行自有或授权设备与素材，不加载来源不明 shader/贴图；禁止远程下发可执行 GLSL 或关闭驱动安全校验，渲染线程不做任意文件读取。
- **CI 与回滚**：CI 用软件/离屏环境编译 shader、跑 `fbo_probe` 与错误检查；发布保留上一版 shader/驱动组合，回归失败回滚并保留 RenderDoc 抓帧证据。
- **可测验收**：`glGetError()==0`，720p 连续 600 帧 P95 不超过 16.7ms；RenderDoc 告警 0，透明/深度/窗口恢复截图逐像素核对通过。
- **简历句**：完成跨端渲染器，600 帧 P95 ≤16.7ms，RenderDoc 告警 0，纹理与 FBO 截图逐像素核对。

## 附录
### 附录：速查表与自查清单（合并）

#### 附录 A 桌面 OpenGL vs OpenGL ES 3.x 核心差异表
| 对比项 | 桌面 OpenGL 3.3+ | Android OpenGL ES 3.x |
| --- | --- | --- |
| GLSL 头 | `#version 330 core` | `#version 300 es` + `precision mediump float;` |
| 上下文管理 | GLFW / SDL / Qt | `GLSurfaceView` / `EGL` |
| 视频/相机外部纹理 | 普通 2D / 互操作 | `GL_TEXTURE_EXTERNAL_OES` |
| 演进方向 | Vulkan / DirectX 12 | Vulkan（macOS/iOS 用 Metal） |

#### 附录 B 6 大 OpenGL 高频黑屏排错清单
1. 没绑 VAO（Core Profile 必黑屏）。
2. Shader 编译/链接报错未检查 `InfoLog`。
3. 忘记 `glClear(DEPTH_BUFFER_BIT)` 或深度方向配反。
4. 纹理宽高非 4 字节对齐且没设 `GL_UNPACK_ALIGNMENT=1` 导致花屏歪斜。
5. 跨线程误调 GL 函数（`EGLContext` 线程独占）。
6. Android 退后台切回未重建丢失的纹理/Shader 资源。

### 附录 C：可复现阶梯实验与验收指南（含失败路径）

#### C1 诚实证据边界声明

- 下面的 **4×4 矩阵 / 顶点变换 Python 脚本**是**本机 Python 3 标准库可实跑**的（真的能算、输出可对照）。
- **未在 Android/EGL 真机或 GPU 上下文运行**：GLSL ES 3.00 代码是依据 Khronos 官方规范写的静态骨架，**没有经 `glCompileShader` 实编、也没有测过 FPS**；具体 GLSL 版本/扩展语法以 Khronos 官方最新规范与设备 GPU 支持为准。不能把本页当「真机跑通」的证明。
- 本课标 `进阶`（不是零基础）。

#### C2 阶梯实验（4 个递进：矩阵验算 → GLSL 骨架 → 状态机排黑屏 → 性能预算）

**实验 1（Python 直跑）：4×4 矩阵/顶点变换验算**

```python
# mvp_check.py —— 只用 Python 标准库 math / 手写 4×4 矩阵
import math
def mul(A, B):                        # 4×4 矩阵乘法：C[i][j] = Σ A[i][k]*B[k][j]
    return [[sum(A[i][k]*B[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
def mul_vec(M, v):                    # 矩阵乘「列向量」：结果 = M × v
    return [sum(M[i][k]*v[k] for k in range(4)) for i in range(4)]
def perspective(fovy_deg, aspect, near, far):  # 标准透视投影矩阵（右手系，行主序）
    f = 1.0 / math.tan(math.radians(fovy_deg)/2)
    return [[f/aspect,0,0,0], [0,f,0,0], [0,0,(far+near)/(near-far),2*far*near/(near-far)], [0,0,-1,0]]

I = [[1 if i==j else 0 for j in range(4)] for i in range(4)]
T = [row[:] for row in I]; T[0][3]=2.0; T[1][3]=3.0; T[2][3]=-4.0  # 平移：x+2 y+3 z-4
p = [1.0, 1.0, 0.0, 1.0]
print("平移后齐次坐标:", mul_vec(T, p))
P = perspective(90, 1.0, 1.0, 10.0)
q = mul_vec(P, [1.0, 1.0, -2.0, 1.0])
print("投影后齐次:", [round(x,3) for x in q])
print("除以 w → NDC:", [round(q[i]/q[3],3) for i in range(3)])
print("在 [-1,1] 内吗？", all(-1 <= q[i]/q[3] <= 1 for i in range(3)))
print("结合律一致:", mul_vec(mul(P,T),p) == mul_vec(P,mul_vec(T,p)))
```

**预期输出（本机 Python 3 实跑）**

```text
平移后齐次坐标: [3.0, 4.0, -4.0, 1.0]
投影后齐次: [1.0, 1.0, 0.222, 2.0]
除以 w → NDC: [0.5, 0.5, 0.111]
在 [-1,1] 内吗？ True
结合律一致: True
```

**失败路径**：把投影后的 `x/w` 当像素坐标（应是 NDC 的 `[-1,1]`，不是 0–1920）；忘记除以 `w` 坐标全错；先算 `M*V` 还是 `V*M` 搞反 → 渲染空。用上面脚本逐点对答案。

**实验 2（静态 GLSL ES 3.00 最小骨架，逐行中文注释）**

```glsl
// —— 顶点着色器 vertex.glsl（#version 必须第一行，不能有空行/空格）——
#version 300 es
precision highp float;                // 顶点阶段要求声明默认浮点精度
layout(location = 0) in vec3 aPos;    // 位置属性：VBO 里每个顶点 3 个 float 的 xyz
layout(location = 1) in vec2 aUV;     // 纹理坐标属性 uv
uniform mat4 uMVP;                    // CPU 每帧算好并传入的 Model×View×Projection 矩阵
out vec2 vUV;                         // 传给片元着色器（须同名同类型）
void main() {
    gl_Position = uMVP * vec4(aPos, 1.0);   // 4×4 × 4×1 → 裁剪空间坐标，必须在 [-1,1]
    vUV = aUV;                              // 原样传给片元
}
```

```glsl
// —— 片元着色器 fragment.glsl ——
#version 300 es
precision mediump float;              // 片元阶段必须自己声明精度（否则编译报错）
in vec2 vUV;                          // 与顶点 out 同名同类型才能接上
uniform sampler2D uTex;               // 绑到纹理单元 0 的纹理采样器
out vec4 outColor;                    // ES 3.00 必须自己声明 out（不能用旧 gl_FragColor！）
void main() {
    outColor = texture(uTex, vUV);     // 用 uv 采样；整片纯红可写 vec4(1.0,0.0,0.0,1.0)
}
```

**失败路径（黑屏第一现场）**：`#version 300 es` 前有空白/注释 → 编译失败；片元里用 `gl_FragColor`（ES1 写法）→ 编译错误；`in/out` 名字类型不一致 → 链接失败；漏 `precision` → 编译报错。**必看 `glGetShaderiv(GL_COMPILE_STATUS)` 与 `glGetShaderInfoLog()`（可用 `glGetProgramInfoLog`）的编译日志，别瞎猜**。
**实验 3（状态机/VAO/VBO 最小顺序 + 常见黑屏）**：`glCreateShader→glShaderSource→glCompileShader→查日志→glCreateProgram→attach→glLinkProgram→查日志→glUseProgram→glGenVertexArrays/glBindVertexArray→glGenBuffers/glBindBuffer(GL_ARRAY_BUFFER)→glBufferData→glVertexAttribPointer(0,3,GL_FLOAT,GL_FALSE,stride,0)→glEnableVertexAttribArray(0)→每帧 glClear→glDrawArrays(GL_TRIANGLES,0,3)→swapBuffers`。
- **绕序/剔除**：默认 `GL_CCW` 为正面、`glEnable(GL_CULL_FACE)` 会剔除背面；三角形顶点顺时针写成了逆时针 → 整个被剔掉黑屏。
- **坐标超 [-1,1]**：裁剪空间之外被裁掉 → 黑屏；先设 `gl_Position = vec4(aPos,1.0)` 画个三角形。
- **VAO/VBO 漏绑**：`glVertexAttribPointer` 时没绑正确 VAO/VBO / 没 `glEnableVertexAttribArray` → 属性为空。
- **窗口/视口**：忘 `glViewport`、清屏颜色对(黑)、深度缓冲没清→不显示。

**实验 4（性能排查清单，不含实测 FPS）**：`Draw Call` 用 RenderDoc 帧计数看（合并材质/实例化）；`Overdraw` 用 GPU 调试工具（AGI）看 draw count；纹理用 **ETC2（Android GLES3 必支持）** / **ASTC** 压缩（省内存/带宽）；小图合并图集；避免每帧切换 shader/纹理状态。**没有本机实测数据，不写“跑出多少 FPS”。**

#### C3 常见翻车排查表

| 症状 | 根因 | 排查命令/方法 | 正确修复 |
|---|---|---|---|
| 全黑，无任何图形 | 顶点在裁剪空间外/漏绑 VAO/没 enable attrib | 先 `glGetError()`，用 `gl_Position=vec4(aPos,1)` 验证 | 查 MVP/坐标[-1,1]；补 VAO/VBO/Enable 顺序 |
| 报错 shader 编译失败 | `#version 300 es` 非第一行/用了 `gl_FragColor`/漏 precision | 打 `glGetShaderInfoLog` 原文 | 版本行置顶；声明 `out vec4`；补 precision |
| 三角形只剩半/背面看不见 | 顶点绕序反了 + 开了背面剔除 | 关 `GL_CULL_FACE` 试；看三角形顺逆时针 | 统一 CCW；`glFrontFace(GL_CCW)` |
| 画面拉伸/切边 | 没 `glViewport` 或 aspect 未传给投影 | 打 log 看 viewport/window 尺寸 | `glViewport(0,0,w,h)`; aspect=w/h |
| 手机大图卡顿/发热 | 未压缩纹理+overdraw高 | Android GPU Inspector / RenderDoc 的 tile/draw 计数 | ETC2/ASTC 纹理+合批+减 overdraw |
| 纹理解不出来（白/黑） | 纹理绑定单元与 sampler 不一致/没生成 mipmap | 检查 `glActiveTexture(GL_TEXTURE0)`/uniform 值 | 统一纹理单元 0，`glGenerateMipmap` 按需 |

#### C4 验收自测题（4 题，先答再看）

<details>
<summary>1. 顶点着色器输出 `gl_Position=(2,0,0,1)`，会显示吗？为什么？</summary>
不会。裁剪空间 NDC 必须在 x/y/z ∈ [-1,1]；x=2 被裁剪掉→黑屏。先 `gl_Position = vec4(aPos,1.0)` 验证，再查 MVP/坐标有没有算错。设计取舍：裁剪是 GPU 免费做的，但坐标要按裁剪空间给。
</details>

<details>
<summary>2. 片元着色器写 `gl_FragColor` 编译报错，为什么？</summary>
GLSL ES 3.00 删了 `gl_FragColor`；要 `out vec4 outColor;` 在 `main` 里赋值，并写 `#version 300 es` + `precision mediump float;`。用官方 `getShaderInfoLog` 日志确认，不要凭猜。
</details>

<details>
<summary>3. 开了背面剔除以后三角形不见了，常见原因？</summary>
顶点绕序（winding）反了：默认正面是 CCW（逆时针）；你写成了 CW，背面被剔掉。统一逆时针或用 `glFrontFace(GL_CW)`。可暂关 `GL_CULL_FACE` 验证。
</details>

<details>
<summary>4. 手机上高分辨率纹理很卡，怎么排查和优化？</summary>
先看 RenderDoc/AGI 的 draw call / overdraw；纹理改 ETC2（GLES3 必须支持）/ASTC 压缩；合批/实例化降 draw call；减少透明 overdraw。GPU 具体数据必须真机量，不能编 FPS。
</details>


#### R3 定向补强 · opengl-es-graphics-course

##### 反适用边界：什么时候不要用
只有二维界面时改用 Canvas/CSS 或引擎的 2D 管线，不必手写完整 3D 状态机。OpenGL ES 是保留状态、异步驱动执行的接口：API 返回不代表 GPU 已完成，也不能用 `glFinish` 每帧强行等来“稳定”。对象 ID 重用前先删旧资源，纹理上传与像素格式要匹配；移动端扩展与精度不统一，不把桌面 GL 函数照搬。透明物体顺序、深度预写和混合要按材质分开，不能靠“开深度测试”解决全部遮挡。上下文丢失是正常事件，必须能重建着色器、纹理与缓冲。

##### 官方工具清单
- **Khronos 官方 OpenGL ES/GLSL 规范与兼容表**、**RenderDoc/apitrace 官方文档**：核对版本、扩展开关与绘制调用；只捕获自有应用。
- **Android GPU Inspector/Xcode GPU 工具或平台官方调试器**：看 GPU 时间、管线状态与内存，版本以官方当前工具为准。
- **浏览器 WebGL 调试工具/Spector 类工具**：若走浏览器路径，观察上下文与资源，但不将浏览器差异等同原生。

##### 最小实践闭环：一个可恢复的旋转网格
只做窗口、深度测试、顶点/索引缓冲、一张自有纹理与最小 shader，先显示无纹理网格，再加资源。故意使着色器编译失败并验证错误日志，然后注入上下文丢失/恢复，记录所有对象重建。完成证据包括属性布局、uniform、索引类型、清理顺序、帧时间与内存、GPU 对象计数、失败日志、不同 DPR 与最小目标设备结果；不只截一张成功画面。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 黑屏排查固定 5 查：① 绑定了正确的 VAO/VBO/Shader？② `uniform` 名称拼对且启用了 `glUseProgram`？③ 面剔除（`GL_CULL_FACE`）把顶点绕序反的面全剔光了？④ 矩阵 MVP 乘反了？⑤ **循环查 `glGetError()`！**
2. 移动端 OpenGL ES 性能红线：警惕 **TBDR 架构高开销的 `glReadPixels` 回读、过度 Alpha 混合层叠、频繁 `glFlush`/切换 Shader 状态**；纹理尺寸与压缩格式优先 **`ASTC/ETC2`**。
3. 安卓切后台/旋转屏幕 EGL Context 可能丢失！渲染器必须具备完整资源重建能力。

### 二、新人最常「交学费」常见问题与排查顺序
> ⚠️ 常见问题：绑定状态机顺序错（没绑 VAO/着色器程序就 draw）导致画面全黑且静默无错、纹理解压没按 4 字节对齐斜切花屏、忘了 `glDelete*` 泄漏显存。排查顺序：① 每次核心调用后插 `glGetError()` 或开 Debug Output 回调抓第一条错误；② 用 RenderDoc 抓单帧查看顶点输入/纹理/帧缓冲每一步；③ 异常纹理补 `glPixelStorei(GL_UNPACK_ALIGNMENT, 1)`。

### 三、随身工具箱与老手组合口诀
- RenderDoc（移动/桌面 OpenGL ES 截帧调试工具）
- Android GPU Inspector (AGI)（看高通/Mali 真实 GPU Tile 与带宽瓶颈）
- GLM（C++ 标准矩阵向量数学库，别手写易错的 4×4 透视投影）

> **组合用法口诀**：把渲染封装成显式状态检查 → 用 RenderDoc 单帧回放排查黑屏 → Android EGL 销毁务必与上下文线程对齐。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`FPS`** | Frames Per Second | 每秒画面帧数：越高越顺滑（常见 30/60/120 帧） |
| **`MVP`** | Minimum Viable Product | 最小可行产品：花最少成本先做出核心能用版本去验证 |
| **`JNI`** | Java Native Interface | 让 Java/Kotlin 与 C/C++ 原生库互相调用的桥梁 |
| **`sRGB`** | Standard RGB | 网页和普通屏幕最通用的标准色域 |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`NDK`** | Native Development Kit | 在 Android 里编译 C/C++ 原生库的工具包 |
| **`HMI`** | Human-Machine Interface | 工业设备上的触摸屏人机界面 |
| **`HDR`** | High Dynamic Range | 高动态范围：亮处不过曝、暗处有细节的画面标准 |
| **`CLI`** | Command Line Interface | 命令行界面：在黑框/终端里敲指令操作电脑或工具 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`GPU`** | Graphics Processing Unit | 图形处理器（显卡），专管画面渲染、视频编解码和 AI 并行计算 |
| **`CPU`** | Central Processing Unit | 中央处理器（电脑大脑），负责跑程序、做计算和调度任务 |


### 精通级毕业验收项目与交付标准（OpenGL 与 OpenGL ES 跨平台图形开发实战）

- **综合实战任务**：完成一个渲染/Shader/联机同步演示并附帧耗时或丢包延迟测试对比数据。核心检验术语：`FPS`、`MVP`、`JNI`、`sRGB`。
- **安全与边界红线**：严格做服务端权威校验防基础作弊，遵循跨端发布规范。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 开启图形校验层/抓帧工具无致命告警，弱网/高帧率下行为可预测 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 忽略 GPU 资源屏障或只在局域网 0 延迟测联机同步 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
