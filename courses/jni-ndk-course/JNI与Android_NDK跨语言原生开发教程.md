# JNI 与 Android NDK 跨语言原生开发：Java/Kotlin ↔ C/C++（24 课 + 2 附录）

> **官方下载、规范与权威文档直链**（适配基线：`JDK 21 JNI Spec · Android NDK · CMake` · 核验 `2026-12`）：[Oracle JNI 官方规范（JDK 21）](https://docs.oracle.com/en/java/javase/21/docs/specs/jni/index.html) · [Android NDK 官方文档](https://developer.android.com/ndk) · [NDK CMake 构建指南](https://developer.android.com/ndk/guides/cmake) · [Android Studio 官网](https://developer.android.com/studio) · [CMake 官方文档](https://cmake.org/documentation/)
> *安全与合规红线：本课程聚焦**合法自研跨语言工程、性能优化与跨平台 C/C++ 库复用**（如音视频编解码、图像处理、物理仿真），严禁用于任何软件破解、非法 Hook、反作弊绕过、盗取签名或未授权逆向他方 `.so` 库。*

> **前置知识与诚实提醒（非常重要！）**：**JNI 不是独立编程语言，也不适合纯零基础直接硬啃！** 学本课前请务必先具备：
> 1. **Java 或 Kotlin 基础**（[《Kotlin 零基础到精通》](../kotlin-zero-to-job/Kotlin_零基础到精通与跨平台实战教程.html) 或 [《Java 与 MyBatis》](../java-mybatis-handbook/Java_MyBatis_零基础到求职全套教程.html)）；
> 2. **C 或 C++ 基础**（指针、数组、内存分配与释放：[《C 语言》](../c-zero-to-job/index.html) / [《C++》](../cpp-zero-to-job/cpp_full_course.html)）；
> 3. **命令行基础**（[《命令行与环境基础》](../cli-terminal-shell-foundation/命令行终端与开发环境通用基础_Win_macOS_Linux教程.html)）。
> 如果你现在还没学过以上语言，请先点上面链接补完入门再回来！

## 阶段一：全景认知与三端构建环境（第 1–4 课）

### 第 1 课 `【核心必学】` JNI 到底是什么？什么时候该用、什么时候别用？

**生活类比**：JVM（Java / Kotlin）像住在安全写字楼里的现代白领（自带垃圾回收 GC、越界保护）；C / C++ 像拥有重型挖掘机的底层施工队（速度极快、直控硬件与内存，但**操作失误当场塌楼崩整个进程！**）。**JNI（Java Native Interface）** 就是两者之间唯一的官方对讲机与货运通道。

**纠偏盲目崇拜**：
- **适合用 JNI 的真场景**：① 复用成熟跨平台 C/C++ 库（如 FFmpeg、OpenCV、SQLite、自研音频/推理引擎）；② 极重计算热点（大批量像素/DSP/矩阵运算）；③ Android NDK 特定底层能力（AAudio / Vulkan / 传感器）。
- **绝不该滥用 JNI 的场景**：普通业务逻辑、拼字符串、发 HTTP 请求！**跨 JNI 边界调用本身是有开销的**，高频来回小调用反而比纯 Java/Kotlin 更慢，还白白增加崩溃率和维护地狱！

### 第 2 课 `【核心必学】` 桌面三端动态库差异（Windows / macOS / Linux）

同一份 C 代码编译成 JVM 能加载的动态库，在三端后缀与参数不同：

| 平台 | 产出动态库后缀 | 文件名前缀 | 加载 `System.loadLibrary("hello")` 实际查找 |
| --- | --- | --- | --- |
| **Windows** | `.dll` | 无 | `hello.dll` |
| **macOS** | `.dylib` | `lib` | `libhello.dylib` |
| **Linux / Android** | `.so` | `lib` | `libhello.so` |

**环境检查**：确认 `javac -version` 与 `cmake --version` 可用；Android 开发者在 **Android Studio → SDK Manager → SDK Tools** 中勾选安装 **NDK (Side by side)** 与 **CMake**（安装路径绝不要带中文或空格！）。

### 第 3 课 `【核心必学】` 你的第一个 JNI Hello World（从 Java/Kotlin 到 C）

Kotlin 侧声明 `external fun`（Java 侧用 `native` 关键字）：

```kotlin
class NativeBridge {
    companion object {
        init { System.loadLibrary("hello") }
    }
    external fun greet(name: String): String
}
```

用 JDK 工具一键生成精确头文件（不用手猜函数名！）：

```bash
javac -h ./native NativeBridge.java
```

C 侧最小实现（务必成对释放字符串内存！）：

```c
#include <jni.h>

JNIEXPORT jstring JNICALL
Java_com_example_NativeBridge_greet(JNIEnv* env, jobject thiz, jstring name) {
    const char* c_name = (*env)->GetStringUTFChars(env, name, NULL);
    if (c_name == NULL) return NULL;
    // 这里演示安全读取后立即释放，再返回新字符串
    (*env)->ReleaseStringUTFChars(env, name, c_name);
    return (*env)->NewStringUTF(env, "Hello from JNI!");
}
```

### 第 4 课 `【核心必学】` C vs C++ 里 `JNIEnv*` 调用写法区别

这是新手抄错代码排名第 1 的小坑：
- **在纯 C（`.c`）里**：`JNIEnv` 是二级指针，必须写 **`(*env)->NewStringUTF(env, "hi")`**；
- **在 C++（`.cpp`）里**：官方头文件做了封装，直接写 **`env->NewStringUTF("hi")`**（简洁不易错，实际 Android NDK 项目多用 C++！）。

<details>
<summary>自测：为什么绝不能把整个 App 的普通业务都塞进 JNI？</summary>
1) C/C++ 无 GC 和数组越界保护，一个小 Bug 就能触发 SIGSEGV 闪退整个进程；2) JNI 跨边界调用与字符串/数组拷贝有开销；3) 调试、打包多 ABI 体积与跨平台维护成本大幅增加。
</details>

## 阶段二：注册机制与类型签名通关（第 5–9 课）

### 第 5 课 `【核心必学】` 静态注册 vs 动态注册（`JNI_OnLoad`）

- **静态注册**：靠又臭又长的函数名规则 `Java_包名_类名_方法名` 自动匹配（改个包名或遇到混淆/下划线就容易炸！）；
- **动态注册（工程推荐！）**：库被加载时 JVM 自动回调 **`JNI_OnLoad`**，我们在里面调用 `RegisterNatives` 显式把 Java/Kotlin 方法名与 C/C++ 函数指针绑定起来——**加载更快、函数名干净、还能藏住内部符号！**

```cpp
static const JNINativeMethod kMethods[] = {
    {"add", "(II)I", reinterpret_cast<void*>(nativeAdd)},
};

JNIEXPORT jint JNICALL JNI_OnLoad(JavaVM* vm, void*) {
    JNIEnv* env = nullptr;
    if (vm->GetEnv(reinterpret_cast<void**>(&env), JNI_VERSION_1_6) != JNI_OK) return JNI_ERR;
    jclass cls = env->FindClass("com/example/NativeBridge");
    if (!cls) return JNI_ERR;
    if (env->RegisterNatives(cls, kMethods, sizeof(kMethods)/sizeof(kMethods[0])) != 0) return JNI_ERR;
    return JNI_VERSION_1_6;
}
```

### 第 6 课 `【核心必学】` 基础类型与对象引用映射表

| Java / Kotlin | JNI C/C++ 类型 | 签名描述符 | 位宽/说明 |
| --- | --- | --- | --- |
| `boolean` | `jboolean` | `Z` | 8 位无符号（`JNI_TRUE`/`JNI_FALSE`） |
| `byte` | `jbyte` | `B` | 8 位有符号 |
| `int` | `jint` | `I` | 32 位有符号 |
| `long` | `jlong` | `J` | **64 位！记住是 `J` 不是 `L`！** |
| `float` / `double` | `jfloat` / `jdouble` | `F` / `D` | 32 / 64 位浮点 |
| `void` | `void` | `V` | 无返回值 |
| `String` | `jstring` | `Ljava/lang/String;` | 必须 `/` 分隔且结尾带 `;` |
| `byte[]` | `jbyteArray` | `[B` | 数组前加 `[` |

### 第 7 课 `【核心必学】` 离线 JNI 方法签名生成器

> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `jni_type_signature_lab`。

**快捷校验技巧**：用 JDK 自带的 `javap -s -p 目标类名.class` 可以直接打印每个字段和方法的官方精准签名，永远比肉眼数分号靠谱！

### 第 8 课 `【核心必学】` 字符串操作与编码陷阱（UTF-8 vs Modified UTF-8）

- **必配对**：调 `GetStringUTFChars` 拿到 `const char*`，用完 **务必调 `ReleaseStringUTFChars`**（否则泄漏内存或锁死堆对象！）；
- **隐藏大坑**：JNI 的 `GetStringUTFChars` / `NewStringUTF` 用的是 **Modified UTF-8**——碰到 **Emoji 等 4 字节 UTF-8 字符**（代理对）或中间含 `\0` 时可能乱码甚至直接触发 `CheckJNI abort`！生产环境处理任意用户文本，推荐在 Java/Kotlin 侧转成 **`ByteArray`（标准 UTF-8）** 再传给 C++！

### 第 9 课 `【核心必学】` 数组操作与零拷贝 `Direct ByteBuffer`

- 常规数组：`GetByteArrayElements` + `ReleaseByteArrayElements`（`mode=0` 回写并释放，`JNI_ABORT` 仅释放不回写），或小数组直接 `GetByteArrayRegion`；
- **高性能音视频/图像处理秘诀**：用 Java/Kotlin `ByteBuffer.allocateDirect(size)` 分配堆外内存，C++ 侧直接 `env->GetDirectBufferAddress(buf)` 拿到裸指针实现 **零拷贝共享！**（**注意边界长度校验，绝不越界写！**）。

## 阶段三：回调 Java/Kotlin、引用表与防内存泄漏（第 10–14 课）

### 第 10 课 `【核心必学】` 在 C/C++ 里反向调用 Java/Kotlin 字段与方法

标准 4 步曲（务必每步检查返回值是否为 `nullptr`！）：
1. `GetObjectClass(obj)` 或 `FindClass("com/example/Foo")`；
2. `GetMethodID(cls, "onProgress", "(I)V")`（或 `GetFieldID`）；
3. `CallVoidMethod(obj, methodId, 50)`；
4. **高频性能窍门**：不要在每秒 1000 次的循环里反复 `FindClass` 和 `GetMethodID`——在 `JNI_OnLoad` 里提前缓存好 `jmethodID` / `jfieldID`！

### 第 11 课 `【进阶精通】` 致命隐形杀手：三大引用表与局部引用溢出

JVM 的垃圾回收器（GC）不会自动替你猜 C++ 变量里还存着哪个对象。JNI 分 3 种引用：
- **Local Reference（局部引用）**：默认每次 `FindClass`/`NewObject`/`NewStringUTF` 都往局部引用表塞 1 条；**函数返回后自动清理**，但在 **`for` 循环 10,000 次**里不手动 `env->DeleteLocalRef(ref)`，会当场触发 **Local Reference Table Overflow（常见上限 512 条直接崩！）**；
- **Global Reference（全局引用）**：想**跨函数、跨线程**长久保存 `jclass` 或回调监听器 `jobject`，**必须**用 `env->NewGlobalRef(obj)`！并且不用时务必 `env->DeleteGlobalRef(ref)`（否则永久内存泄漏！）；
- **Weak Global Reference（弱全局引用）**：不阻止 GC 回收，使用前必须先转成强引用并判空检查是否已被回收！

<details>
<summary>自测：为什么绝不能把 JNI 回调参数 jobject callback 直接存成 C++ 全局指针留给后台线程用？</summary>
callback 是局部引用，当前 JNI 函数一返回它就立刻失效变野指针！必须先用 env->NewGlobalRef(callback) 转成全局引用，且在销毁时配对调用 DeleteGlobalRef。
</details>

### 第 12 课 `【进阶精通】` C++ 对象寿命托管（`jlong` 句柄封装模式）

做真实引擎（如音频播放器/图像滤镜）时，常用标准模式：
- 在 C++ `new` 出核心对象 `Engine*`，转成 `reinterpret_cast<jlong>(engine)` 返回给 Kotlin/Java 保存；
- 每次调用把 `jlong handle` 传回 C++ 还原指针执行；
- **最关键**：实现 **`AutoCloseable` / `close()` / `release()`** 显式释放 C++ 对象并将 handle 置 `0`（防重复 `delete` 引发 Double Free！**千万别指望已弃用的 `finalize()` 兜底！**）。

### 第 13 课 `【进阶精通】` 异常处理：JNI 抛了异常并不会自动 `return`！

**全网最易踩翻车点**：在 C++ 里调了某个 Java 方法抛出异常后，**C++ 代码不会像 Java 一样自动跳到 catch 块，它会挂着“待处理异常”继续往下跑！** 然后你再调下一个 JNI 函数就会触发 **CheckJNI 致命崩溃**！

**标准防守模板**：
```cpp
if (env->ExceptionCheck()) {
    env->ExceptionDescribe();  // 调试阶段打印栈
    env->ExceptionClear();     // 先清掉才能安全调后续 JNI，或直接 return 给 Java 层！
    return;
}
```
想主动给 Java/Kotlin 抛异常，用 `env->ThrowNew(excClass, "invalid input")` 然后 **`return` 退出**。

### 第 14 课 `【进阶精通】` 多线程与 `JavaVM*` / `AttachCurrentThread`

**铁律**：
- **`JNIEnv*` 绝对不能跨线程共享使用！**（每个线程有自己独立的 `JNIEnv*`）；
- **`JavaVM*` 全局唯一，可以安全跨线程保存！**（通常在 `JNI_OnLoad` 里存下来）。

后台 C++ `std::thread` 回调 Java/Kotlin 的正确 4 步：
1. `g_vm->AttachCurrentThread(&env, nullptr)`（把当前原生线程临时接入 JVM）；
2. 执行 `env->CallVoidMethod(g_callback, ...)`（`g_callback` 必须是 **全局引用！**）；
3. 检查并处理可能出现的异常；
4. **线程退出前务必调 `g_vm->DetachCurrentThread()`**，否则导致线程资源泄漏甚至崩溃！

## 阶段四：Android NDK、CMake 与工程发布（第 15–19 课）

### 第 15 课 `【核心必学】` `CMakeLists.txt` 实战结构解析

现代 Android NDK **不再使用老旧 `ndk-build / Android.mk`**，一律推荐 **CMake**：

```cmake
cmake_minimum_required(VERSION 3.22.1)
project("nativecore")

add_library(nativecore SHARED native_bridge.cpp)
find_library(log-lib log)
target_link_libraries(nativecore ${log-lib})
```

在模块的 `build.gradle.kts` 里挂接 `externalNativeBuild { cmake { path = file("src/main/cpp/CMakeLists.txt") } }` 即可一键编译并打进 APK/AAB！

### 第 16 课 `【核心必学】` ABI 架构选型（`arm64-v8a` / `armeabi-v7a` / `x86_64`）

- **`arm64-v8a`**：现代绝大部分真机必选（64 位 ARM，主流上架硬要求）；
- **`armeabi-v7a`**：仅需兼容非常老旧的 32 位安卓设备时附加；
- **`x86_64`**：主要用于电脑 Android 模拟器调试！
- 提示：使用 Android App Bundle (`.aab`) 发布时，商店会自动只下发用户手机对应 ABI 的 `.so`，显著瘦身安装包！

### 第 17 课 `【进阶精通】` 16 KB 内存页对齐要求（新 Android 必看！）

近年 Android 15+ 与 Google Play 逐步推进支持 **16 KB 内存页设备**（传统为 4 KB）。打包自研或第三方 `.so` 时，务必使用新版 NDK / 链接选项确保 ELF LOAD 段按 **`16 KB`** 对齐，并在发布前用官方工具（如 `readelf -l` 或 Android Studio APK Analyzer）检查！

### 第 18 课 `【进阶精通】` 原生日志、R8/ProGuard 混淆防坑

- 用 `<android/log.h>` 的 `__android_log_print(ANDROID_LOG_INFO, "NativeTag", ...)` 打印日志（**Release 包务必收敛调试日志避免泄密！**）；
- **ProGuard / R8 灾难**：开启代码混淆后，Java/Kotlin 的类和方法名会被改成 `a.b()`，直接导致 **`FindClass` / `RegisterNatives` 找不到符号瞬间闪退！** 必须加 `@Keep` 注解或在 `proguard-rules.pro` 里保留含 `native/external` 方法的类和被回调的方法签名！

### 第 19 课 `【进阶精通】` JNI Crash 排查（`tombstone` 与 `addr2line` / `ndk-stack`）

看到 `SIGSEGV (signal 11)`、`SIGABRT (signal 6)` 别慌：
1. 开发期务必打开 Android **CheckJNI**（Debug 包默认开启，能第一时间揪出非法引用和脏签名！）；
2. 用 **AddressSanitizer（ASan） / HWASan** 在真机测试环境提前抓越界读写和 Use-After-Free；
3. 对线上带地址偏移的堆栈，用未 strip 符号表（`unstripped .so`——**每次发版务必归档保存！**）配合 **`ndk-stack` / `llvm-symbolizer`** 还原到精确的 `.cpp` 文件与行号！

## 阶段五：性能基准、安全红线与通关实战（第 20–24 课）

### 第 20 课 `【进阶精通】` JNI 性能优化与避坑清单

1. **批处理代替细碎调用**：别循环调 10 万次 `nativeProcessOneByte(b)`，改成 **1 次传递整个 `ByteArray` 或 Direct `ByteBuffer`**；
2. 提前缓存 `jclass`（GlobalRef）与 `jmethodID`；
3. 纯函数计算尽量在 C++ 内部闭环跑完再一次性返回结果。

### 第 21 课 `【核心必学】` C++ / JNI 安全编码红线（防崩溃与漏洞）

- **永远不信任外部长度参数**（校验 `size >= 0`、`offset + len <= total` 防整数溢出与缓冲区溢出！）；
- 用 `std::unique_ptr` / RAII 包装局部引用与释放逻辑，避免提前 `return` 漏调 `Release...`；
- **重要纠偏**：把关键 API Key 简单“藏进 `.so` 里”**并不能实现绝对保密！** 高敏密钥永远应放在自己可控的后端服务器上，客户端只做短期授权调用。

### 第 22 课 `【进阶精通】` 现代替代思路：Project Panama (FFM) 与 Kotlin/Native

了解技术演进趋势：
- **桌面/后端 JDK 22+**：Java 官方推出了更现代安全的 **FFM API（Foreign Function & Memory API，Project Panama）**，未来逐步减少手写繁琐 JNI 胶水层；
- **跨平台 Kotlin**：KMP / Kotlin/Native 可通过 `cinterop` 直接互调 C 库；
- 但在 **Android 生态**里，JNI + NDK 依然是当下最成熟核心的底座技能！

### 第 23 课 `【求职考证】` JNI / NDK 面试高频 5 连问

1. 静态注册与动态注册 `JNI_OnLoad` 各自优缺点？
2. LocalRef / GlobalRef / WeakGlobalRef 区别与防溢出方案？
3. 后台 C++ 线程如何安全回调 Java/Kotlin（必答 `JavaVM*`、`AttachCurrentThread`、`DetachCurrentThread`）？
4. Release 开混淆后 JNI 报 `NoSuchMethodError` / `ClassNotFoundException` 怎么修？
5. 大数据高频传输如何减少 JNI 拷贝开销（Direct `ByteBuffer` / 批处理）？

### 第 24 课 `【通关实战】` 毕业小项目：用 C++ 实现图像灰度/字节校验器并由 Kotlin 调用

1. 新建支持 Native C++ 的 Android（或桌面 JDK）工程；
2. 设计 Kotlin `NativeProcessor`（实现 `AutoCloseable` 安全句柄，带 `ByteBuffer` 输入）；
3. 用 `JNI_OnLoad` 动态注册 `computeChecksum` 与 `toGrayscale` 两个原生函数，做严格长度与空指针校验；
4. 用 `kotlin.test` 对比纯 Kotlin 实现与 C++ 实现结果 **分毫不差**，并实测记录 `10MB` 数据耗时对比；
5. 开启 Release 混淆 + `@Keep` 规则再次验证正常启动无闪退！

<details>
<summary>自测：为什么很多“看似本地跑得好好的” JNI App，一打 Release 正式包就立刻闪退？</summary>
三大常见元凶：1) 开启了 R8/ProGuard 混淆改掉了类名或回调方法名，忘了加 @Keep；2) 没打包真机对应 ABI（如缺 arm64-v8a）；3) Debug 下未暴露的内存越界/未清异常或 16 KB 页对齐问题在正式环境触发。
</details>

## 附录

### 附录 A JNI 方法签名符号与 `javap` 速查

| Java/Kotlin 类型 | 签名 | Java/Kotlin 类型 | 签名 |
| --- | --- | --- | --- |
| `boolean` | `Z` | `byte` | `B` |
| `char` | `C` | `short` | `S` |
| `int` | `I` | `long` | `J` |
| `float` | `F` | `double` | `D` |
| `void` | `V` | 数组 `T[]` | `[` + `T签名` |
| 类 `a.b.Foo` | `La/b/Foo;` | 方法举例 | `(ILjava/lang/String;)V` |

### 附录 B JNI 6 大高频崩溃报错排错速查

1. **`UnsatisfiedLinkError: dlopen failed`**：库名拼错、少了对应 ABI 的 `.so`、或依赖的另一个 `.so` 没一起打进包。
2. **`NoSuchMethodError` / `FindClass` 返回 null**：签名少分号 `;`、包名写成了 `.` 而不是 `/`、`long` 错写成 `L`、或 Release 被混淆了！
3. **`JNI ERROR: local reference table overflow`**：循环内创建大量对象/字符串未调用 `DeleteLocalRef`。
4. **`JNI DETECTED ERROR: use of deleted global/local reference`**：跨函数/线程偷存了局部引用，或释放后继续访问（悬空指针）。
5. **`pending exception` Abort**：调用 Java 方法抛了异常未 `ExceptionCheck` + `ExceptionClear` / `return` 就继续调用其他 JNI 函数。
6. **`accessed from thread that is not attached`**：后台原生线程直接拿别线程的 `JNIEnv*` 用，改用 `JavaVM->AttachCurrentThread`。

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. JNI 性能头号杀手：**在循环里逐像素频繁跨界调 `GetFieldID` / `CallMethod`！** 提前缓存 `jclass/jmethodID` 全局引用，一次传整块 `DirectByteBuffer` 或数组！
2. C++ 层任何 `NewGlobalRef`、`GetByteArrayElements`、`GetStringUTFChars` 都必须成对 `Delete/Release`，且调完 Java 方法立即 **`ExceptionCheck()`**（带挂起异常继续调 JNI 会直接 native 崩掉！）。
3. 排查线上 `.so` 崩溃 `SIGSEGV` 一定要归档保存**未剥离符号的 `unstripped .so`（按 ABI 与版本！）**，否则拿到的崩溃地址永远只是冷冰冰的 `0x0001a2f`。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：JNI 局部引用在循环里攒破 512 上限直接崩、C++ 层漏调用 `ExceptionCheck()` 继续调 JNI 触发 abort、线程跨层忘 `AttachCurrentThread` / `Detach` 直接崩溃。救火顺序：① 立刻用 `ndk-stack` 解析 tombstone 崩溃符号；② 开启 CheckJNI + ASan 定位第一现场；③ 循环内高频局部引用及时 `DeleteLocalRef`。

### 三、随身工具箱与老手组合口诀
- ndk-stack / llvm-symbolizer（把线上 native 堆栈地址还原成精确行号！）
- HWASan / ASan（Android 官方检出 C++ 越界与 UAF 神器）
- CMake + Android Studio Native Debugger（无缝断点穿行 Kotlin ↔ C++）

> **组合用法口诀**：CMake 统一交叉编译四架构（重点 `arm64-v8a`）→ 把 JNI 边界做成薄薄一层少跨界传小对象 → 崩溃栈保留未 strip `.so` 符号表备查。

### 四、「一招验真」带徒弟自检
- **通关动作**：编写一段循环 2000 次从 C++ 创建 Java String 的代码，验证未释放局部引用会触发 CheckJNI 告警，再用 `DeleteLocalRef` 修复并零告警通过。
