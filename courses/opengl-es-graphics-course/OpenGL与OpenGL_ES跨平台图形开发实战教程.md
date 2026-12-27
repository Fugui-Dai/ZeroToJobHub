# OpenGL 与 OpenGL ES 跨平台图形开发实战（22 课 + 2 附录）

> **官方规范与权威学习文档**：[Khronos OpenGL 规范](https://www.khronos.org/opengl/) · [OpenGL ES 官方文档](https://www.khronos.org/opengles/) · [LearnOpenGL（经典神站）](https://learnopengl.com/) · [Android OpenGL ES 指南](https://developer.android.com/develop/ui/views/graphics/opengl/about-opengl) · [RenderDoc 抓帧调试](https://renderdoc.org/)
> *定位说明：衔接 [《实时图形渲染与 Shader》](../graphics-shader-webgl-course/实时图形渲染与Shader编程入门_WebGL_GLSL_Vulkan教程.html)（侧重数学与片元创意），本课专门手把手拆解 **工程里的 OpenGL 3.3+ Core Profile 状态机、跨平台 C++ 窗口加载与 Android OpenGL ES 3.x / EGL / 视频相机纹理实战！***

> **前置知识与本课定位**：请先掌握 [《C++ 基础》](../cpp-zero-to-job/cpp_full_course.html)（或 Android Kotlin/Java）、[《数理逻辑桥接课》](../cs-math-logic-foundation/程序员与AI零基础数理逻辑桥接课.html) 与 [《Shader 与图形渲染》](../graphics-shader-webgl-course/实时图形渲染与Shader编程入门_WebGL_GLSL_Vulkan教程.html)。

## 阶段一：OpenGL 认知与 Win / macOS / Linux 环境搭建（第 1–4 课）
### 第 1 课 `【核心必学】` OpenGL 不是软件库，而是一套“状态机规范”！
OpenGL 本身只是一份 API 标准，真正干活的代码写在显卡厂商驱动（NVIDIA / AMD / Intel / 高通 / Mali）里！**Core Profile（现代核心模式）** 彻底抛弃了老旧 `glBegin/glEnd` 固定管线，一切皆 Shader + 缓冲。
### 第 2 课 `【核心必学】` 三端窗口与函数加载（GLFW + GLAD + CMake）
- **Windows**：CMake + MSVC/MinGW + GLFW + GLAD（记得先 `glfwMakeContextCurrent` 再调 `gladLoadGLLoader`！）；
- **Linux**：安装 `libgl1-mesa-dev`、`libglfw3-dev`、`libx11-dev` 等系统开发包；
- **macOS 重要提醒**：Apple 已将 OpenGL 冻结并弃用在 **`4.1 Core Profile`**（新建窗口务必设 `GLFW_OPENGL_FORWARD_COMPAT = GL_TRUE`！）；苹果生态现代原生新项目推荐转向 **Metal**。
### 第 3 课 `【核心必学】` 第一帧清屏与双缓冲（Double Buffering）
前台显示画好的画面，后台默默画下一帧，画完瞬间 `glfwSwapBuffers()` 交换——彻底消灭撕裂和闪烁！
### 第 4 课 `【核心必学】` 核心对象状态机速查器（VBO / VAO / EBO / FBO / EGL）
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `opengl_state_lab`。

## 阶段二：画出你的第一个现代三角形与矩形（第 5–9 课）
### 第 5 课 `【核心必学】` 标准化设备坐标（NDC：`-1 ~ +1`）
不管屏幕是 1080p 还是 4K，顶点着色器最终输出都映射到 `[-1, 1]` 立方体内（`Z` 轴决定谁遮挡谁）。
### 第 6 课 `【核心必学】` `VBO`、`VAO` 与属性布局（`stride` / `offset`）
别把“顶点步长 `stride`”算错！比如每顶点 `[x, y, z, u, v]` 5 个 float → `stride = 5 * sizeof(float)`，`UV` 偏移是 `(void*)(3 * sizeof(float))`！
### 第 7 课 `【核心必学】` `EBO` 索引复用与 `glDrawElements`
牢记：**先绑 VAO → 再绑 EBO → 填索引 → 最后解绑 VAO**（千万别在 VAO 仍绑定时误解绑 EBO！）。
### 第 8 课 `【核心必学】` 编译、链接 `Shader Program` 与打印错误日志
新手黑屏 80% 是 GLSL 拼错一个分号却没检查 `glGetShaderiv(..., GL_COMPILE_STATUS, ...)`！**务必封装日志打印检查函数！**
### 第 9 课 `【核心必学】` `Uniform` 全局变量与动态动画
先 `glUseProgram(prog)` 再 `glUniform...`！把 `sin(time)` 传进着色器让颜色呼吸变幻。

<details>
<summary>自测：为什么很多新手写 OpenGL 3.3 Core Profile 时屏幕一片纯黑且不报错？</summary>
三大高发原因：1) 忘了创建并绑定 VAO（Core Profile 强制要求）；2) Shader 编译/链接失败但没打印日志；3) 顶点绕序被背面剔除或忘记调用 glViewport / glUseProgram。
</details>

## 阶段三：纹理、3D 变换与帧缓冲离屏渲染（第 10–15 课）
### 第 10 课 `【核心必学】` 纹理加载、环绕、过滤与上下翻转坑
图片文件坐标原点常在**左上角**，而 OpenGL 纹理坐标原点在**左下角**——用 `stb_image` 记得加 `stbi_set_flip_vertically_on_load(true)`！同时注意 `GL_UNPACK_ALIGNMENT`（非 4 字节对齐宽度图片要设 `1` 防斜切花屏！）。
### 第 11 课 `【核心必学】` 多纹理单元（`GL_TEXTURE0` / `sampler2D`）
绑定前先 `glActiveTexture(GL_TEXTURE0 + slot)`，再把 `slot` 整数值通过 `glUniform1i` 传给着色器。
### 第 12 课 `【核心必学】` 3D 摄像机（`glm::lookAt` + `perspective`）
用开源数学库 **`GLM`** 生成 `Model / View / Projection` 矩阵，配合 `WASD` + 鼠标欧拉角实现自由漫游摄像机！
### 第 13 课 `【核心必学】` 深度测试（`GL_DEPTH_TEST`）、面剔除与透明混合
每帧清屏必写 `glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)`！忘记清深度缓冲 = 第二帧开始全黑或画不出来！
### 第 14 课 `【核心必学】` **离屏渲染 `FBO`：滤镜、水印、后处理与阴影贴图**
做美颜相机、直播特效、高斯模糊和车载全景环视（360 AVM）的核心武器就是 **多 Pass `FBO` 乒乓渲染**！
### 第 15 课 `【进阶精通】` 光照基础：Blinn-Phong 与法线矩阵
物体发生非均匀缩放时，法线必须用 **模型矩阵左上角 3×3 的逆转置矩阵** 变换，否则光照方向全歪！

## 阶段四：Android OpenGL ES 3.x 与 `EGL` 实战专题（第 16–20 课）
### 第 16 课 `【核心必学】` OpenGL ES 3.x 和桌面 OpenGL 有啥区别？
精简了冗余桌面特性，GLSL 第一行通常写 **`#version 300 es`** 且片元着色器 **必须声明默认浮点精度 `precision mediump float;`**（漏写必编译失败！）。
### 第 17 课 `【核心必学】` `GLSurfaceView` vs 自建 `EGL` + 渲染线程
- 简单渲染用 `GLSurfaceView`（自动管 EGL 与线程，默认 `RENDERMODE_CONTINUOUSLY`，静态图可改 `WHEN_DIRTY` 省电！）；
- 视频播放器/相机/多窗口共享纹理推荐用 **自建 `EGLThread` + `TextureView`/`SurfaceView`**，精准控制帧时间戳 `eglPresentationTimeANDROID`！
### 第 18 课 `【核心必学】` 相机/视频零拷贝利器：`SurfaceTexture` + `samplerExternalOES`
Android 摄像头或 `MediaCodec` 解码出来的 YUV 帧，通过 `SurfaceTexture` 直接映射成特殊扩展纹理 **`GL_TEXTURE_EXTERNAL_OES`**（无需拷贝回 CPU 转 RGB，飞快省电！）。
### 第 19 课 `【核心必学】` 生命周期坑：退后台 **EGL Context Lost（全黑！）**
手机切后台或锁屏时系统可能销毁 GL 上下文，你的纹理 ID / Shader ID 全部作废！回到前台必须在 `onSurfaceCreated` 里 **重建所有 GL 资源**，且 **`onPause` 停渲染防耗电发热！**
### 第 20 课 `【进阶精通】` 衔接 JNI/NDK（C++ 跨平台渲染内核）
用 Kotlin 管窗口/生命周期/权限，核心渲染引擎放 C++ (`libGLESv3.so` + `libEGL.so`)，一套渲染代码同时跑 Android 与桌面/车机！

## 阶段五：调试优化与通关实战（第 21–22 课）
### 第 21 课 `【进阶精通】` 调试神器：`glGetError()`、`KHR_debug` 与 **`RenderDoc`**
画面不对绝别靠瞎猜改数字！用免费神器 [RenderDoc](https://renderdoc.org/) 抓 1 帧，**逐个 Draw Call 查看输入顶点、纹理贴图、深度缓冲、Uniform 与每像素颜色演变**，排查效率提升 10 倍！
### 第 22 课 `【通关实战】` 离屏双 Pass 黑白/暖色滤镜播放器练习
画一个带纹理的矩形 → Pass 1 渲染进 FBO 纹理 → Pass 2 采样 FBO 纹理套上 `grayscale` 或 `vignette` 暗角滤镜输出到屏幕，并用 `RenderDoc` 截 1 帧核查两张 Attachment！

<details>
<summary>自测：为什么在 Android OpenGL ES 3.0 渲染线程里用 glBindTexture 处理 CameraX/MediaCodec 画面时，普通 sampler2D 会黑屏？</summary>
外部相机/解码帧绑定的是 GL_TEXTURE_EXTERNAL_OES 目标，着色器顶部必须声明 #extension GL_OES_EGL_image_external_essl3 : require 并使用 samplerExternalOES 采样。
</details>

## 附录
### 附录 A 桌面 OpenGL vs OpenGL ES 3.x 核心差异表
| 对比项 | 桌面 OpenGL 3.3+ | Android OpenGL ES 3.x |
| --- | --- | --- |
| GLSL 头 | `#version 330 core` | `#version 300 es` + `precision mediump float;` |
| 上下文管理 | GLFW / SDL / Qt | `GLSurfaceView` / `EGL` |
| 视频/相机外部纹理 | 普通 2D / 互操作 | `GL_TEXTURE_EXTERNAL_OES` |
| 演进方向 | Vulkan / DirectX 12 | Vulkan（macOS/iOS 用 Metal） |

### 附录 B 6 大 OpenGL 高频黑屏排错清单
1. 没绑 VAO（Core Profile 必黑屏）。
2. Shader 编译/链接报错未检查 `InfoLog`。
3. 忘记 `glClear(DEPTH_BUFFER_BIT)` 或深度方向配反。
4. 纹理宽高非 4 字节对齐且没设 `GL_UNPACK_ALIGNMENT=1` 导致花屏歪斜。
5. 跨线程误调 GL 函数（`EGLContext` 线程独占！）。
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


## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 黑屏排查固定 5 查：① 绑定了正确的 VAO/VBO/Shader？② `uniform` 名称拼对且启用了 `glUseProgram`？③ 面剔除（`GL_CULL_FACE`）把顶点绕序反的面全剔光了？④ 矩阵 MVP 乘反了？⑤ **循环查 `glGetError()`！**
2. 移动端 OpenGL ES 性能红线：警惕 **TBDR 架构高开销的 `glReadPixels` 回读、过度 Alpha 混合层叠、频繁 `glFlush`/切换 Shader 状态**；纹理尺寸与压缩格式优先 **`ASTC/ETC2`**。
3. 安卓切后台/旋转屏幕 EGL Context 可能丢失！渲染器必须具备完整资源重建能力。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：绑定状态机顺序错（没绑 VAO/着色器程序就 draw）导致画面全黑且静默无错、纹理解压没按 4 字节对齐斜切花屏、忘了 `glDelete*` 泄漏显存。救火顺序：① 每次核心调用后插 `glGetError()` 或开 Debug Output 回调抓第一条错误；② 用 RenderDoc 抓单帧查看顶点输入/纹理/帧缓冲每一步；③ 异常纹理补 `glPixelStorei(GL_UNPACK_ALIGNMENT, 1)`。

### 三、随身工具箱与老手组合口诀
- RenderDoc（移动/桌面 OpenGL ES 截帧第一神器）
- Android GPU Inspector (AGI)（看高通/Mali 真实 GPU Tile 与带宽瓶颈）
- GLM（C++ 标准矩阵向量数学库，别手写易错的 4×4 透视投影）

> **组合用法口诀**：把渲染封装成显式状态检查 → RenderDoc 单帧回放是排黑屏的第一神器 → Android EGL 销毁务必与上下文线程对齐。

### 四、「一招验真」带徒弟自检
- **通关动作**：用故意写错的 Uniform 名或漏绑 VAO 制造一次黑屏，然后亲手靠 `glGetError()` / Debug Output（或 RenderDoc）定位到出错那一行并修复。
