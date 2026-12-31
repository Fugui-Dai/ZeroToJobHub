# JNI 与 Android NDK 跨语言原生开发：Java/Kotlin ↔ C/C++（40 课 + 3 附录）

> **一分钟学习坐标**
> - **现行基线**：以当前稳定 JDK、Android Gradle Plugin 与 NDK 兼容表锁定工具链；原生模块用 CMake/ndk-build 明确 ABI，目标 Android 15 时核对 16KB page size 的对齐与依赖库兼容。
> - **主线范围**：Java/Kotlin 到 JNI 桥接 → 静态注册 → 动态 RegisterNatives
> - **完成证据**：对齐符合目标要求，APK 内 .so 齐全，应用可启动。
> - **边界提醒**：只构建和调试自有/授权应用；原生代码启用 ASan/UBSan 做自有样例检查，禁止向生产设备注入或 Hook 未授权进程。API Key/签名密钥不得写入 .so 或日志；16KB 兼容性以官方工具和目标真机验证为准。

> **前置与边界**：JNI 不是独立语言。建议先完成 [《Kotlin 基础》](../kotlin-zero-to-job/Kotlin_零基础到精通与跨平台实战教程.html)、[《C 语言》](../c-zero-to-job/index.html) 与 [《C++》](../cpp-zero-to-job/cpp_full_course.html)，写过 Android 应用后衔接 [《Android 应用开发》](../android-app-zero-to-pro/Android应用开发入门到JetpackCompose实战教程.html)。本课的 Frida、anti-debug、so 加固等内容只用于自有应用的可靠性测试、合法安全审计与产品防篡改，不用于绕过他人访问控制、制作外挂、破解商业软件或规避 DRM。

## 阶段一：零基础破冰——认识 JNI/NDK 与第一个 Native 调用（第 1–6 课）

### 第 1 课 `【零基础必修】` JNI 与 Android NDK 是什么，何时才值得用
**一句话：JNI 与 Android NDK 是什么，何时才值得用。**

- JNI（Java Native Interface）是 JVM 提供的跨语言约定，让 Java/Kotlin 可以调用 native 函数，也让 native 代码访问 Java 对象、字段和方法。
- Android NDK（Native Development Kit）则是 Android 上编译 C/C++、使用系统 native API 和打包 `.so` 的工具集合。

两者不是同义词：JNI 定义“怎么跨界调用”，NDK 定义“在 Android 上怎么编译、链接、调试和发布”。

| 方案 | 适合场景 | 不适合或高风险场景 |
| :--- | :--- | :--- |
| Kotlin/Java | 业务状态、页面、数据库、网络、普通算法 | 每帧大量超稠密计算、复用成熟 C/C++ 库且 Java 无可接受替代 |
| JNI + C/C++ / NDK | 音视频编解码、图形引擎、SIMD、传感器高频路径、工业算法库 | 小项目仅为了“快”、缺乏内存与发布维护能力的团队 |
| Rust + JNI/UniFFI | 新 native 核心、重视内存安全、愿意维护跨语言接口 | 团队完全不熟 Rust；既有 C++ 依赖需要长期 FFI 协作 |

- 是否使用 NDK 要算总成本：每次跨越 JNI 都有固定开销，逐字段/逐像素调用往往比在 Kotlin 里直接处理更慢；一个 native 崩溃可能带走整个进程；CPU 架构、STL、包体、符号与 16 KB 页对齐都要进入 CI。
- 只有计算量足够大、能整批传数据，或必须访问仅 NDK 暴露的 API 时，收益才可能覆盖成本。

- 设计边界时先问四件事：输入输出能否用稳定的 C ABI 或少量 JNI 调用表达？ 谁拥有 native 内存？ 异常如何转换为 Java 异常？ 线程从哪里创建、怎样 attach 和退出？
- 如果答案模糊，先把接口画成薄层：Kotlin 负责生命周期与业务状态，C++ 用 RAII 管理资源，JNI 只做参数校验、类型转换和错误映射。

跨语言接口还要可观察。先定义计数器、版本号和错误码，再接入原有 [《Android 应用开发》](../android-app-zero-to-pro/Android应用开发入门到JetpackCompose实战教程.html) 的页面路径；不要一开始就用 native 重写所有业务。小步验证“构建可重复、崩溃可定位、升级可兼容”，比追求一个看似神秘的“高性能”标签更重要。
### 第 2 课 `【零基础必修】` 三端环境、动态库差异与 NDK r26/r27/r28 选型
**一句话：三端环境、动态库差异与 NDK r26/r27/r28 选型。**

- 桌面动态库在 Windows 是 `.dll`，macOS 是 `.dylib`，Linux/Android 是 `.so`；导出符号、运行时库和调用约定不同。 Android 的 C++ 不能把桌面二进制直接复制进 APK，必须用 NDK 交叉编译为目标 ABI。
- 学习安装可以并行理解，但发布必须锁定一套可复现的 Android 工具链。

| 项目 | 要确认的事实 | 常见误区 |
| :--- | :--- | :--- |
| JDK / Android Studio | Gradle、AGP、SDK 与 Kotlin 版本兼容 | 只装 Android Studio 却未安装对应 SDK Platform |
| NDK | 使用项目批准的 `ndkVersion` 与许可证 | 自动下载“latest”导致不同机器产物漂移 |
| CMake / Ninja | SDK Manager 中可复现的工具版本 | 混用系统 CMake、Ninja 与 NDK toolchain |
| 目标 ABI | `arm64-v8a` 为主，按产品决定 32 位与模拟器 | 把宿主机 x86_64 `.so` 误当 Android 库 |

- `NDK r26`、`NDK r27`、`NDK r28` 是工具链代际，不是 Kotlin 版本。 项目可以因旧依赖暂时继续使用 r26/r27，但新项目应评估当前稳定版；不同版本对 CMake、libc++、编译器告警与 16 KB 页行为可能不同。
- 升级前读官方变更说明，保存 `ndkVersion`、CMake 版本、CMakePresets 或工具链哈希，并在目标 ABI 上重建、测试与扫描。

```kotlin
// module build.gradle.kts 示例：版本必须从已安装、已批准的 NDK 中选择
android {
    ndkVersion = "REPLACE_WITH_INSTALLED_NDK_VERSION"
    defaultConfig {
        externalNativeBuild {
            cmake {
                cppFlags += listOf("-std=c++20", "-Wall", "-Wextra")
            }
        }
    }
    externalNativeBuild {
        cmake {
            path = file("src/main/cpp/CMakeLists.txt")
            version = "REPLACE_WITH_APPROVED_CMAKE_VERSION"
        }
    }
}
```

- 环境验收分四步：确认 `ANDROID_NDK_HOME` 或项目配置指向预期目录；在干净构建目录编译一个最小库；用 `unzip -l` 检查 APK 内 `lib/<abi>/*.so`；在对应设备或模拟器加载并调用。
- 不要把“CMake configure 成功”当成 ABI 正确，还要检查实际 ELF 架构、依赖库和动态加载结果。
### 第 3 课 `【零基础必修】` 第一个 JNI Hello World：Kotlin external 到 C
**一句话：第一个 JNI Hello World：Kotlin external 到 C。**

- 最小闭环由四部分组成：Kotlin 声明 `external fun` 并通过 `System.loadLibrary` 加载库；C/C++ 实现固定导出符号；Gradle/CMake 编译出目标 ABI 的 `.so`；应用在正确时机加载并调用。
- 静态注册的函数名由包名、类名和方法名编码，所以重构包名或类名后必须同步更新 native 符号。

```kotlin
package com.example.jnidemo

object NativeBridge {
    init { System.loadLibrary("nativebridge") }
    external fun stringFromNative(value: Int): String
}
```

```c
#include <jni.h>

JNIEXPORT jstring JNICALL
Java_com_example_jnidemo_NativeBridge_stringFromNative(
        JNIEnv *env, jobject thiz, jint value) {
    (void)thiz;
    char buffer[32];
    snprintf(buffer, sizeof(buffer), "value=%d", (int)value);
    return (*env)->NewStringUTF(env, buffer);
}
```

- `JNIEXPORT` 保证符号可导出，`JNICALL` 匹配平台调用约定，`JNIEnv*` 是当前线程访问 JVM 的入口，`jobject thiz` 在 Kotlin `object` 静态方法和实例方法上有细微差别，需要按实际声明验证。
- `NewStringUTF` 接收 Modified UTF-8，不应拿普通 UTF-8 字符串随意越过边界；本课的简单 ASCII 输出只用于验证链路。

```cmake
cmake_minimum_required(VERSION 3.22.1)
project(nativebridge LANGUAGES C)
add_library(nativebridge SHARED nativebridge.c)
target_link_libraries(nativebridge log)
```

- 构建后常见失败依次是：库名与 `loadLibrary` 不一致、ABI 未打进 APK、符号名编码错误、启动线程没有 `JNIEnv`、或者 native 返回了无效引用。
- 先用 `nm -D`/`llvm-nm` 看导出，再用 `adb logcat` 看 `UnsatisfiedLinkError` 具体方法名，不要靠改 `System.loadLibrary` 猜测。 第一次成功的目标是“可加载、可调用、可记录错误”，不是一次写很多接口。
### 第 4 课 `【零基础必修】` C 与 C++ 的 JNIEnv* 本质区别
**一句话：C 与 C++ 的 JNIEnv 本质区别。**

- `JNIEnv*` 在 C 与 C++ 中的类型表现不同。 C 看到的是一张函数指针表，习惯写 `(*env)->Func(env, ...)`；C++ 的 `jni.h` 提供类式封装，写 `env->Func(...)`。 两者语义相同：第一个隐式“this”是环境指针。
- 错误地把 C 写法用于 C++ 或反之，会把指针层级讲错并引发编译错误。

| 场景 | C 写法 | C++ 写法 |
| :--- | :--- | :--- |
| 新建字符串 | `(*env)->NewStringUTF(env, s)` | `env->NewStringUTF(s)` |
| 检查异常 | `(*env)->ExceptionCheck(env)` | `env->ExceptionCheck()` |
| 获取数组 | `(*env)->GetByteArrayElements(env, a, 0)` | `env->GetByteArrayElements(a, nullptr)` |
| 调用 Java 方法 | `(*env)->CallVoidMethod(env, o, id)` | `env->CallVoidMethod(o, id)` |

```cpp
#include <jni.h>

extern "C" JNIEXPORT jint JNICALL
Java_com_example_jnidemo_NativeBridge_add(
        JNIEnv* env, jobject /* thiz */, jint left, jint right) {
    if (left > 1000000 || right > 1000000) {
        jclass cls = env->FindClass("java/lang/IllegalArgumentException");
        if (cls != nullptr) env->ThrowNew(cls, "input too large");
        return 0;
    }
    return left + right;
}
```

- `extern "C"` 禁止 C++ 编译器修饰导出符号，JNI 入口必须使用；内部辅助函数可以正常参与 C++ 重载与命名空间。 把 JNI 边界做成很薄的一层：入口负责转换类型和捕获 C++ 异常，核心算法接收 `std::span`、结构体或裸指针并返回明确的错误码。
- 不要让 `std::string`、`std::vector` 等 C++ ABI 对象直接跨 Java 边界，也不要让异常越过 `extern "C"` 导出函数。

C/C++ 风格只是语法入口，真正边界规则一致：所有 JNI 调用检查异常；区分局部/全局引用作用域；数组和字符串的获取必须成对释放；native 线程不能保存其他线程的 `JNIEnv*`。掌握这一层后，静态注册或动态注册都只是“入口如何找到函数”的差别。
### 第 5 课 `【零基础必修】` 基础类型、对象引用、描述符与 CheckJNI
**一句话：基础类型、对象引用、描述符与 CheckJNI。**

- JNI 的基础类型以 `j` 开头，如 `jboolean`、`jint`、`jlong`、`jfloat`、`jdouble`；对象统一以指针式句柄表达，如 `jstring`、`jobject`、`jarray`。
- C 与 C++ 的 `jboolean` 宽度、整数取值范围及字段访问顺序要显式转换，不能直接把 C++ `bool` 或 `long` 假定为 Java 同名类型。

| Java/Kotlin 类型 | JNI 类型 | JVM 描述符 | 备注 |
| :--- | :--- | :--- | :--- |
| `boolean` | `jboolean` | `Z` | 非零不等价于随意对象 |
| `int` / `long` | `jint` / `jlong` | `I` / `J` | 注意 C `long` 在平台上的宽度 |
| `float` / `double` | `jfloat` / `jdouble` | `F` / `D` | 避免多余跨边界 |
| `String` | `jstring` | `Ljava/lang/String;` | 对象描述符用 `/` 且末尾有分号 |
| `byte[]` | `jbyteArray` | `[B` | 数组在类型前加 `[` |
| 自定义类 | `jobject` | `Lcom/example/Model;` | 包路径不能写点号 |

字段和方法描述符也遵循同一规则：方法签名形如 `(参数描述符...)返回描述符`，`void` 是 `V`。错误签名通常表现为 `NoSuchMethodError`、`GetMethodID` 返回空或找不到字段；先看编译后的 Kotlin 类、混淆规则与 `javap -s` 输出，再核对包名、静态/实例、参数顺序。

- 调试时启用 CheckJNI，让运行时在异常引用、错误释放和非法 JNI 调用处尽早报错。 不同设备与构建类型行为不同，应使用官方支持的调试环境并重启应用，不要依赖线上用户设备替你检查。
- 常见日志会指出“JNI local reference table overflow”“bad JNIEnv from wrong thread”等线索，修复后再用 Debug 构建与 ASan/HWASan 交叉验证。

```bash
# 调试设备示例：先确认系统属性可写，并重启应用使检查生效
adb shell setprop debug.checkjni 1
adb shell am force-stop com.example.jnidemo
adb logcat -s checked_jni:D AndroidRuntime:E
```

不要把 CheckJNI 当成性能环境：它会额外检查、降低速度，也不保证发现所有内存错误。它的价值是快速指出边界使用错误；native 越界、UAF、数据竞争仍需要 Sanitizer、代码审查与测试。
### 第 6 课 `【零基础必修】` 互动实验室：签名、16 KB 与引用诊断
**一句话：互动实验室：签名、16 KB 与引用诊断。**

JNI 调试最常见的两类问题可以先用静态推演发现：方法描述符拼错导致找不到函数；`.so` 页对齐、STL 和局部引用处理不当导致启动崩溃或发布被拒。本课工具把这两类问题拆成两个离线标签页，所有计算只在当前页面完成，不发送网络请求，也不保存输入。

<!-- WIDGET:jni_type_signature_lab -->

- 第一个标签页选择返回值、多个参数和方法名，输出 JVM 方法描述符、C/C++ 原型与 `JNINativeMethod` 行。 它把“类文件描述符”“`JNIEnv*`/`jobject` 不进入 JVM 签名”“数组前缀 `[`”“对象以 `L...;` 表示”等规则落到实时结果，适合写 native 方法前先做契约检查。

- 第二个标签页输入 ELF `LOAD` 段对齐值，选择 STL、局部引用循环释放策略和符号表保存习惯，输出风险等级与修复方向。 `0x1000` 是传统 4 KB 页特征，`0x4000` 才是 16 KB 页相关边界；结果仍需用 `llvm-readelf`、实际链接与设备回归确认，不能把工具提示当成构建通过证明。

- 演练时故意输入错误对象路径（如 `com.example.Model` 而不是 `Lcom/example/Model;`），观察工具如何提示；再把引用循环设为“从不释放”，理解为什么 `PushLocalFrame`/`PopLocalFrame` 能收敛表增长。 最后记录“输入、输出、修复动作、验证命令”四列表，而不是只抄答案。
- 真正的发布验收仍以官方 ABI/页大小规范、CheckJNI 与 Sanitizer 日志为准。
## 阶段二：入门——注册、数据、引用、异常与多线程（第 7–14 课）

### 第 7 课 `【核心必学】` 静态注册、动态注册、JNI_OnLoad 与 JNI_OnUnload

静态注册依赖导出的 `Java_包_类_方法` 符号，编译期简单但名字受类名与方法重载影响。动态注册在 `JNI_OnLoad` 中通过 `RegisterNatives` 把 Java 方法名映射到 C/C++ 函数，适合接口多、需要版本检查或想避免长符号名的库。两条路都能工作，关键是把生命周期和失败日志写清楚。

```cpp
static jint add(JNIEnv*, jobject, jint a, jint b) { return a + b; }

static const JNINativeMethod kMethods[] = {
    {"add", "(II)I", reinterpret_cast<void*>(add)}
};

JNIEXPORT jint JNICALL JNI_OnLoad(JavaVM* vm, void*) {
    JNIEnv* env = nullptr;
    if (vm->GetEnv(reinterpret_cast<void**>(&env), JNI_VERSION_1_6) != JNI_OK)
        return JNI_ERR;
    jclass cls = env->FindClass("com/example/jnidemo/NativeBridge");
    if (cls == nullptr || env->RegisterNatives(cls, kMethods, 1) != JNI_OK)
        return JNI_ERR;
    env->DeleteLocalRef(cls);
    return JNI_VERSION_1_6;
}

JNIEXPORT void JNICALL JNI_OnUnload(JavaVM* vm, void*) {
    (void)vm;
}
```


- `JNI_OnLoad` 返回 JNI 版本，失败应记录可诊断日志并返回 `JNI_ERR`，绝不能留下未处理的挂起异常继续运行。 `JNI_OnUnload` 在库被卸载前处理全局缓存与轻量清理，但不要把它当作可靠退出钩子承担所有数据落盘。
- 动态注册表的方法签名必须与 Kotlin/Java 完全一致，失败多来自包路径、签名或函数指针类型。

| 方式 | 优点 | 维护注意点 |
| :--- | :--- | :--- |
| 静态注册 | 符号直观、无需运行时注册 | 重构类/包名后符号失效；重载需编码规则 |
| 动态注册 | 名称稳定、可集中校验接口 | `JNINativeMethod` 表与签名必须测试；注册失败难排 |

无论是哪种，启动测试都要覆盖 `System.loadLibrary` 成功/失败、重复加载、不同 ABOR 和热更新禁用场景。把所有 native 方法都叫 `nativeCall` 只会让日志难查；接口命名应表达业务和数据所有权。

### 第 8 课 `【核心必学】` 字符串、UTF-8 与 Modified UTF-8
**一句话：字符串、UTF-8 与 Modified UTF-8。**

- JNI 字符串是 UTF-16 语义的 `jstring` 句柄，不是可直接 `delete` 的 C 指针。
- `GetStringUTFChars` 得到的是 Modified UTF-8，它用两字节序列表示 NUL，且与普通 UTF-8 对补充平面字符的编码不同；只做 C API/ASCII 日志时简单，接收任意 emoji、代理对或二进制文本时应优先考虑 UTF-16，再显式转码。

| API | 适用 | 释放与边界 |
| :--- | :--- | :--- |
| `GetStringUTFChars` / `ReleaseStringUTFChars` | 短文本转 Modified UTF-8 | 必须成对；不能当普通 UTF-8 存盘 |
| `GetStringUTFRegion` | 把指定字符区间复制到确定缓冲区 | 适合尺寸可控、避免长期 pin 的场景 |
| `GetStringChars` / `ReleaseStringChars` | 获取 UTF-16 序列 | 处理补充平面与长度需按 code unit 计算 |
| `GetStringLength` | UTF-16 code unit 数 | 不等于 Unicode 码点数或 UTF-8 字节数 |

- `GetStringUTFRegion` 是隐藏的陷阱杀手：先知道字符区间长度，提供足够缓冲区，再调用；它不会像 `GetStringUTFChars` 那样返回一个需单独释放的指针。
- 即使如此，Modified UTF-8 输出仍可能与标准 UTF-8 不同，向 C++ 库（JSON、文件名、网络协议）传递前应使用明确的 UTF-16/UTF-8 转换器并验证 NUL 与替换策略。

> 内存红线：JNI 得到的所有 `Get...Chars` 指针都不是普通 C 内存；只有在对应 Release 后才完成 pin 约束。持有时不要调用可能触发死锁的 JNI/阻塞操作。native 内部缓冲区使用 RAII 管理，异常返回前确保释放。

- 测试文本应包含空串、中文、emoji、极长字符串和嵌入 U+0000 的 Java String。 最后检查边界两侧长度一致、没有越界、没有把 Modified UTF-8 当成普通 UTF-8 处理。
- 若业务只需要“传字节”，最好一开始就用 `byte[]` 或 DirectByteBuffer 约定编码，减少对象类型转换。
### 第 9 课 `【核心必学】` 数组、零拷贝、GetPrimitiveArrayCritical 与 DirectByteBuffer
**一句话：数组、零拷贝、GetPrimitiveArrayCritical 与。**

- 大批量像素/音频不能在循环里逐个创建 Java 对象。 JNI 提供普通数组 pin/copy、临界数组和直接缓冲区。
- 普通数组的 `GetByteArrayElements` 可能返回副本，写完必须 `Release...` 并告知运行时是否复制；`GetPrimitiveArrayCritical` 只在极短临界区使用，期间禁止任意 JNI 调用、阻塞和可能死锁的系统操作。

```cpp
extern "C" JNIEXPORT jint JNICALL
Java_com_example_jnidemo_NativeBuffer_sum(JNIEnv* env, jclass,
                                           jbyteArray input) {
    jsize len = env->GetArrayLength(input);
    jbyte* bytes = env->GetByteArrayElements(input, nullptr);
    if (bytes == nullptr) return 0;
    long long sum = 0;
    for (jsize i = 0; i < len; ++i) sum += bytes[i];
    env->ReleaseByteArrayElements(input, bytes, JNI_ABORT);
    return sum > INT32_MAX ? INT32_MAX : static_cast<jint>(sum);
}
```

- `DirectByteBuffer` 可把 native 地址映射为 Java 可访问缓冲区，`NewDirectByteBuffer(env, address, capacity)` 创建对象时不会替你管理 `free`，所有权必须清楚：谁分配、谁释放、Java 对象被 GC 后 native 是否还能使用。

若 native 分配并交给 Java，通常需要原生 owner 对象或 Java `Cleaner` 回调；不要返回局部数组地址。

- `GetPrimitiveArrayCritical` 可能禁用 GC，适合一两行复制或 SIMD，不适合等待 I/O、调用 Java 回调、分配另一个 JNI 对象。 临界区中若再调用 `GetStringUTFChars`/`FindClass`，死锁或运行时错误会随设备时序出现。
- 需要高频计算时，优先使用 DirectByteBuffer 或 native 分配的内存池，并明确容量、偏移、对齐和并发读写。

测试时在 Debug/CheckJNI 下覆盖空数组、负长度、超容量、重复释放与并发读写；最后用 Sanitizer 确认越界和 UAF。任何 `critical` 指针都必须在所有退出路径 Release，最好用 RAII guard 封装。
### 第 10 课 `【核心必学】` 反向调用 Java/Kotlin：FindClass、方法 ID 与缓存
**一句话：反向调用 Java/Kotlin：FindClass、方法 ID 与缓存。**

- native 反向调用 Kotlin 时，先 `FindClass`，再 `GetMethodID`/`GetStaticMethodID` 或 `GetFieldID`，最后 `Call...Method`。
- `FindClass` 在后台 native 线程可能找不到应用类，因为该线程没有 Java 调用栈和对应 class loader；常见错误是在 `JNI_OnLoad` 缓存 `jclass` 全局引用，或让 Java 传入正确类/回调对象，不要在后台线程随手搜索。

```cpp
jmethodID getTickId(JNIEnv* env, jclass bridge) {
    // 只示例：生产代码应在初始化阶段缓存并校验，不在高频循环调用
    return env->GetStaticMethodID(bridge, "tick", "(J)Ljava/lang/String;");
}

void callTick(JNIEnv* env, jclass bridge, jmethodID tick, jlong value) {
    jstring result = static_cast<jstring>(env->CallStaticObjectMethod(bridge, tick, value));
    if (env->ExceptionCheck()) {
        env->ExceptionClear();
        return;
    }
    if (result != nullptr) {
        // 使用后删除局部引用；返回值仍由 JNI 局部作用域管理
        env->DeleteLocalRef(result);
    }
}
```

- `GetStaticMethodID` 的签名必须严格区分静态与实例方法，错误签名会返回 `nullptr` 并挂起 `NoSuchMethodError`。
- 缓存 `jmethodID` 是合法优化，但 `jmethodID` 不是 JVM 对象，不需要 `DeleteLocalRef`；缓存的 `jclass`/`jobject` 若要跨调用或线程保留，则必须是 `NewGlobalRef`。 类和成员变化、插件卸载、异常返回后都不能继续使用过期状态。

- 高频回调应把多个字段打包成 primitive 数组/ByteBuffer，或只返回一个结果，而不是每个像素调用一次 Java。 若 Java 回调可能耗时、抛异常、修改容器或重入 native，必须在 C++ 层定义重入策略与锁顺序。
- 跨线程调用 Kotlin 时，检查对象是否线程安全，必要时通过 Handler/队列切回主线程；JNI 只是调用通道，不自动提供并发安全。
### 第 11 课 `【核心必学】` 三大引用表：Local、Global 与 WeakGlobal
**一句话：JNI 引用不是 C++ 指针。**

- 局部引用在 native 调用期间有效，数量过大会溢出引用表；全局引用通过 `NewGlobalRef` 创建并跨调用存活，必须成对 `DeleteGlobalRef`；弱全局引用 `NewWeakGlobalRef` 不阻止对象被 GC，使用前应通过 `IsSameObject` 与 `NewLocalRef` 检查/提升。
- 三者混用是“偶发崩溃”和泄漏的根源。

| 引用 | 生命周期 | 典型用途 | 释放 |
| :--- | :--- | :--- | :--- |
| Local | 当前 JNI 调用/线程局部作用域 | 临时类、字符串、数组 | `DeleteLocalRef` 或返回 Java 时自动清理 |
| Global | 跨调用、跨线程持续存在 | 缓存的 `jclass`/回调对象 | `DeleteGlobalRef` |
| WeakGlobal | 跨调用但不阻止 GC | 观察可回收对象/缓存 | `DeleteWeakGlobalRef` |

```cpp
extern "C" JNIEXPORT void JNICALL
Java_com_example_jnidemo_NativeBridge_makeMany(
        JNIEnv* env, jclass, jint count) {
    for (jint i = 0; i < count; ++i) {
        if (env->PushLocalFrame(8) != JNI_OK) return;
        jstring text = env->NewStringUTF("temporary");
        if (text != nullptr) {
            jref local = env->NewLocalRef(text);
            if (local != nullptr) env->DeleteLocalRef(local);
        }
        env->PopLocalFrame(nullptr);
    }
}
```

- 典型错误包括：把局部 `jclass` 保存到静态变量导致下载后失效；在循环里创建大量 `jstring` 未 `DeleteLocalRef`；把弱全局当强引用直接调用导致空/失效；全局引用只增不减形成 native leak。
- `PushLocalFrame`/`PopLocalFrame` 适合批量创建，但 frame 内的引用在 Pop 后全部失效，不能把返回值当局部引用继续使用。

- 设计缓存时把“强持有”与“弱观察”分开：需要保持回调对象就创建 `NewGlobalRef` 并登记清理；只想观察缓存可用 `NewWeakGlobalRef`，每次使用前提升。 所有创建点都要有退出路径和计数器，至少在测试构建统计 global/local 数量变化，配合 LSan/ASan 验证无泄漏、无悬挂。
### 第 12 课 `【核心必学】` C++20、RAII、smart pointer 与 jlong 句柄
**一句话：C++20、RAII、smart pointer 与 jlong 句柄。**

- C++20 的 `concept`、`span`、`bit_cast` 等工具能减少边界错误，但跨 JNI 最核心的是所有权。 `std::unique_ptr` 适合单一所有者的对象，`std::shared_ptr` 适合确需共享生命周期的资源；它们不能直接伪装成 Java 对象。
- 用 `jlong` 传 native 句柄时，类型转换、空值、重复释放和析构时机必须由 RAII 明确管理。

```cpp
#include <jni.h>
#include <memory>

struct NativeContext { int mode = 0; };
using Handle = std::shared_ptr<NativeContext>;

static jlong create(JNIEnv*, jclass) {
    auto ctx = std::make_shared<NativeContext>();
    return reinterpret_cast<jlong>(new Handle(std::move(ctx)));
}

static void release(JNIEnv*, jclass, jlong raw) {
    if (raw == 0) return;
    delete reinterpret_cast<Handle*>(raw); // 只释放自己分配且尚未释放的句柄
}
```

- `jlong` 是整数，不是引用；它不会触发 GC，也不替你清理 native 内存。 把指针 reinterpret_cast 成 `jlong` 前要确认 64 位环境与对齐；不要从 Java 端任意伪造地址传入 `release`，否则会释放任意内存。
- 生产接口应有非零校验、生命周期状态或通过 native registry 查找句柄，必要时采用 opaque token 而不是裸指针。

- RAII guard 应用于字符串、数组、global ref 和句柄：构造获取、析构释放，避免异常/提前返回遗漏。 不要在析构函数抛出异常；native 回调若需要 Java 异常，应捕获 C++ 异常并在安全点 `ThrowNew`。
- `shared_ptr` 不能解决循环引用，也不能代替线程同步；跨线程共享对象的字段仍要锁或 immutable 设计。

- 接口设计建议：Kotlin 创建/关闭一个会话，传入 `DirectByteBuffer`；native 用自有 context 保存配置与线程池；析构由明确 `close()` 触发并可幂等。 用测试验证重复 close、异常路径、进程退出、对象 GC 后的句柄有效性，避免“看起来 RAII 了，实际还泄漏/双释放”。
### 第 13 课 `【核心必学】` JNI 异常处理：检查、描述、清除与重新抛出
**一句话：JNI 异常处理：检查、描述、清除与重新抛出。**

- JNI 调用发现 Java 异常时，往往只返回默认值并挂起异常，不会自动把控制流送回 Java。 继续调用大多数 JNI 函数会触发 `JNI DETECTED ERROR IN APPLICATION` 或未定义行为。
- 正确模式是：调用后立即 `ExceptionCheck`；记录/转换；在可继续的边界 `ExceptionClear`；需要交回 Java 时 `ThrowNew`，并停止普通 JNI 调用。

```cpp
static jstring safeCall(JNIEnv* env, jobject target, jmethodID id) {
    jstring value = static_cast<jstring>(env->CallObjectMethod(target, id));
    if (env->ExceptionCheck()) {
        env->ExceptionDescribe(); // 仅调试日志，注意可能包含敏感信息
        env->ExceptionClear();
        env->ThrowNew(env->FindClass("java/io/IOException"), "native call failed");
        return nullptr;
    }
    return value;
}
```

- `ExceptionOccurred` 返回当前异常对象，需要时可提升为 local/global ref、读取类型与消息，最终 `DeleteLocalRef`；`ExceptionDescribe` 只适合本地调试，不应把完整 Java 堆栈或敏感参数写入线上日志。
- `ExceptionClear` 后可以从 JNI 默认返回值中恢复，但 Java 调用方已经收不到原因，必须设置可识别错误码或重新抛出。

- 常见错误：发现异常仍继续 `CallMethod`、在异常挂起时 `FindClass` 并覆盖原异常、构造异常时参数越界、在析构函数中抛出、在回调里吞掉所有异常导致业务静默失败。
- 对 C++ 异常额外加 `try/catch`，在导出函数边界转换为 Java 异常；不要让 `std::bad_alloc` 或自定义异常穿过 `extern "C"` 传播。

测试要覆盖 Java 方法抛异常、类/方法 ID 找不到、JNI 分配失败、用户取消和超时。把“原生错误码—Java 异常类型—用户提示—重试策略”列成表，避免桥接层把所有失败都变成空指针或 `RuntimeException`。
### 第 14 课 `【核心必学】` JavaVM、pthread、std::thread 与 atomic
**一句话：JNIEnv 是线程局部概念，不能在 A 线程获取后交给 B 线程使用。**

- 每个 native 线程若需调用 Java，要由 `JavaVM*` 调用 `AttachCurrentThread` 获取本线程 `JNIEnv*`，结束时 `DetachCurrentThread`。

- Java 调用进入的 native 线程通常已 attached，仍可用 `GetEnv` 检查；不要无条件重复 attach/detach。

| 场景 | 线程状态 | 关键动作 |
| :--- | :--- | :--- |
| Java 调用 native | 已附着 | 直接使用入参 `JNIEnv*` |
| native 新建 pthread | 未附着 | `AttachCurrentThread`，退出前 Detach |
| C++ 线程回调 Java | 未附着 | 附着、获取 local ref、处理异常、释放 |
| 跨线程共享计数 | 任意 | `atomic` 或锁，不能靠 `volatile` |

```cpp
void* worker(void* raw) {
    auto* vm = static_cast<JavaVM*>(raw);
    JNIEnv* env = nullptr;
    if (vm->AttachCurrentThread(&env, nullptr) != JNI_OK) return nullptr;
    // 只在这个线程使用 env；调用后立即检查异常
    vm->DetachCurrentThread();
    return nullptr;
}
```

- `pthread` 生命周期尤其危险：如果 `pthread_join` 前对象已销毁，或者析构时仍被后台线程执行，会触发 UAF。 用 `std::thread` 时明确 `join()`/`detach()` 策略，detach 不代表资源自动安全。
- `std::atomic` 适合计数器/标志，但“原子整数正确”不等于整个对象线程安全；多个字段需要一致快照时用 mutex、RCU 或 message passing。

所有 native worker 应支持停止信号、超时与可观测状态。不要在持有 JNI 临界数组指针时等待线程；不要在 `JNI_OnUnload` 后继续访问 JVM。用 TSan 或压力测试验证数据竞争，确保 Detach 在每条退出路径执行，并把 attach 次数与线程 ID 记录到诊断指标。
## 阶段三：进阶——CMake/NDK 构建、ABI、16 KB 对齐与发布（第 15–22 课）

### 第 15 课 `【核心必学】` CMakeLists、externalNativeBuild、ndk-build 与 Android.bp
**一句话：CMakeLists、externalNativeBuild、ndk。**

- Android 工程中最常见的是 CMake + Gradle `externalNativeBuild`，它适合应用侧多 ABI 编译和 Android Studio 原生调试。
- 旧项目仍可能使用 `ndk-build`、`Android.mk` 与 `Application.mk`；AOSP 平台工程则使用 `Android.bp`（Soong）。 不要在同一依赖树里随手混用多套构建系统，先明确产物属于 App SDK、系统模块还是预编译依赖。

| 构建入口 | 典型位置 | 文件与用途 |
| :--- | :--- | :--- |
| CMake | App/C++ 库 | `CMakeLists.txt`，IDE 与 Gradle 集成好 |
| ndk-build | 旧 App/NDK 示例 | `Android.mk`、`Application.mk`，维护依赖与 ABI |
| Soong | AOSP 平台 | `Android.bp`，系统模块/服务/共享库 |
| 混合方案 | 应用与系统交界 | 通过稳定 ABI、Prefab 或预编译包隔离，避免直接搬源码 |

```cmake
cmake_minimum_required(VERSION 3.22.1)
project(jnidemo LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
add_library(jnidemo SHARED native_bridge.cpp)
target_compile_features(jnidemo PRIVATE cxx_std_20)
target_link_libraries(jnidemo PRIVATE android log)
```

- Gradle 中用 `externalNativeBuild.cmake.path` 指向 CMake，用 `cppFlags`/`arguments` 统一配置；不要把绝对路径、个人 SDK 路径或调试开关写死在源文件。
- `ndk-build` 项目要检查 `APP_ABI`、`APP_STL`、`APP_PLATFORM` 与 `LOCAL_LDLIBS`，`Android.bp` 项目要遵守 Soong 的模块依赖和平台 ABI 规则。 切换构建系统前先保存当前产物的 ABI、符号、哈希和行为基线。

- CMake 支持 `find_package`/`target_link_libraries` 的可传递依赖，但第三方库若只提供 `.a/.so` 而没有 header、ABI 与许可证清单，就让工程变得不可复现。 先建立 `third_party/` 清单与 SHA-256，再决定源码集成还是 Prefab。
- 最后在干净环境删除 `.cxx`、`build` 后重新生成，确认不是靠本机缓存“碰巧成功”。
### 第 16 课 `【核心必学】` ABI、abiFilters、Split APK 与原生库打包
**一句话：ABI 是应用与 native 库的二进制约定。**

- `arm64-v8a` 是现代 Android 主力，`armeabi-v7a` 仍服务部分旧 32 位设备，`x86_64` 多用于模拟器和部分桌面虚拟化目标；是否同时发布取决于商店要求、设备覆盖与依赖是否提供。

- 删掉某个 ABI 会直接让对应设备无法加载库，不是“节省包体”的免费午餐。

```kotlin
android {
    defaultConfig {
        ndk {
            abiFilters += listOf("arm64-v8a", "armeabi-v7a", "x86_64")
        }
    }
    packaging {
        jniLibs {
            // 示例：按目标 AGP 与官方建议选择，二者语义不同
            useLegacyPackaging = false
            // extractNativeLibs 在清单/打包链路中的行为需按当前 AGP 校验
        }
    }
}
```

- `abiFilters` 过滤进入 Gradle 产物的 ABI，依赖 AAR 可能有自己的 native 库，最终 APK/Bundle 要对 `lib/` 下实际文件逐项检查。 `Split APK` 可按 ABI 或屏幕等维度拆分，减小单包下载；AAB 会让商店按设备分发。
- `extractNativeLibs=false` 让库以未压缩形式直接从 APK 映射，通常改善启动/加载，但会增长下载体积；`useLegacyPackaging` 与旧式解包方式相关，不应把它当成“兼容所有设备”的万能开关。

- 发布前用矩阵验证：每个 ABI 单独安装/升级、加载库、调用 JNI、检查 ELF machine、依赖 `DT_NEEDED` 是否同在包内。 不要把 x86 模拟器上能运行当成 ARM 真机正确；也不要通过删除某个 `.so` 来掩盖 `UnsatisfiedLinkError`。
- 若使用可下载模块或动态特性，确保商店交付后仍能找到对应 ABI 的 native 库，并给缺失情况准备清晰降级。
### 第 17 课 `【核心必学】` STL 冲突：libc++_shared 与 libc++_static
**一句话：STL 冲突：libc++_shared 与 libc++_static。**

- C++ 标准库不是 Android 系统稳定 ABI 的一部分，每个 native 库都要选 `STL` 打包方式。 `libc++_shared` 提供一个共享的 libc++ 运行时；`libc++_static` 把标准库静态链接进每个 `.so`。
- 单库静态看似省事，但多个 `.so` 都带一份 libc++ 会带来 RTTI、异常、分配器与全局对象隔离，跨库传 `std::string`/`std::vector` 或异常可能导致崩溃或未定义行为。

| 方案 | 优点 | 代价与适用 |
| :--- | :--- | :--- |
| `libc++_shared` | 多库共享运行时，跨库 C++ ABI 更一致 | 包内要确保只带一份并随 App 加载 |
| `libc++_static` | 单库/插件自包含，减少运行时共享依赖 | 多 `.so` 间 C++ ABI 风险、重复代码与全局状态 |
| 纯 C ABI 边界 | 最稳定，可跨语言/版本演进 | 需要结构体/句柄/内存所有权设计 |

- CMake 中 `ANDROID_STL` 可通过 Gradle `arguments` 或 toolchain 配置设置；不要在一个工程里让 A 模块 shared、B 模块 static 后让它们互相传递 C++ 对象。
- 推荐的长期边界是 C ABI：导出的函数接收基本类型、POD/opaque handle、`const uint8_t*` 与长度；若必须共享 C++ 对象，必须统一编译参数、STL 版本、RTTI/异常策略，并做 ABI 兼容检查。

- 测试时把两个 `.so` 都放到 APK，用 `readelf -d` 检查 `NEEDED`，并实际构造/传递字符串与异常。 注意 `libc++_static` 隐藏符号也不能保证跨库 dynamic_cast 安全；分配在一个 STL 容器里的内存不能交给另一个 STL 实例释放。
- 出现“只在某个 ABI/某台机崩”的问题，优先看两份 libc++、分配器不匹配和重复销毁全局对象。
### 第 18 课 `【核心必学】` 符号治理：visibility hidden、version script、strip 与 Prefab
**一句话：符号治理：visibility hidden、version script。**

- `.so` 默认可能导出大量内部 C++ 符号，增大体积、增加攻击面，也可能被依赖库误绑定。 Android 工程应将内部符号设为 `hidden`，用 `visibility` 和 version script 只导出必要入口。
- 动态注册通常主要需要 `JNI_OnLoad`；静态注册还需导出匹配的 `Java_...` 符号，先确认实际加载路径再收紧。

```cpp
__attribute__((visibility("default")))
JNIEXPORT jint JNICALL JNI_OnLoad(JavaVM* vm, void*) { return JNI_VERSION_1_6; }
```

```text
# libjnidemo.map（示例）
{
  global:
    JNI_OnLoad;
  local:
    *;
};
```

```cmake
target_compile_options(jnidemo PRIVATE -fvisibility=hidden)
target_link_options(jnidemo PRIVATE
    "-Wl,--version-script=${CMAKE_CURRENT_SOURCE_DIR}/libjnidemo.map")
```

- 发布保留两份符号信息：设备上的 stripped `.so` 用于减小包体，CI 归档的 `unstripped` `.so`/调试符号按版本、ABI、构建号保存，供 tombstone/Simpleperf 符号化。
- strip 后不能再用它做精确行号溯源；把 unstripped 文件上传公共 CDN 既泄露内部符号，也可能暴露商业逻辑。 符号归档要有访问控制、保留期限和与安装包哈希的映射。

- `Prefab` 是 AAR 分发生成式 native 依赖的机制，可用于第三方库暴露头文件、CMake 配置和预编译库。 接入前核对包内 ABI、STL、`16 KB` 对齐、license、ABI 版本与导出符号；不要用 `find_package` 找到同名系统库就误以为依赖正确。
- 符号治理的目标是“导出最小、依赖清楚、崩溃可还原、发布可审计”，而不只是把某个 `nm` 输出变短。
### 第 19 课 `【核心必学】` Android 16 KB 内存页对齐：NDK r28、max-page-size、flexpage 与 llvm-readelf
**一句话：Android 16 KB 内存页对齐。**

- 传统 Android 设备常见 4 KB 内存页，新一代设备和 Android 版本逐步要求原生库支持 16 KB 页。 典型要求是所有 ELF `LOAD` 段按 `0x4000`（16 KB）对齐，依赖库也必须匹配。
- `NDK r28` 的默认构建行为会随官方 NDK 说明变化，升级时要以当前 NDK/Android 文档和实际产物为准；NDK r27 及更早项目可能需要显式加载页参数。

```bash
# 若项目用 NDK r27/旧 CMake，可按官方说明评估启用 flexible page sizes；
# NDK r28 也应核对实际 LOAD 对齐，而不是盲信默认值。
# CMake 参数示例须结合当前工具链验证：
-DANDROID_SUPPORT_FLEXIBLE_PAGE_SIZES=ON

# 传递链接选项时可显式指定最大页大小
-Wl,-z,max-page-size=16384
```

- `flexpage` 是工具链中与 flexible page size 支持相关的术语/选项说明，并不代表任何旧库或任意链接器参数都自动安全。 `max-page-size` 只影响链接结果的一部分，压缩包、ELF 程序头、依赖 `.so`、原生库加载方式与 bundle 都必须一起检查。
- 用 NDK 自带 `llvm-readelf -lW libjnidemo.so` 查看每个 `LOAD` 段的 `Align`：若仍看到 `0x1000`，继续查 CMake 参数是否传给最终链接、是否有预编译库未替换、是否被 strip/重打包工具破坏。

```bash
$NDK/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-readelf \
  -lW app/build/intermediates/merged_native_libs/release/out/lib/arm64-v8a/libjnidemo.so
```

- 测试必须放到支持 16 KB 页的设备/模拟器与发布 ABI 上，验证启动、加载 `dlopen`、媒体/OpenGL 及第三方 SDK。 不要为通过检查把所有 `.so` 强行覆盖，也不要把 `16 KB` 仅当成商店文本要求：加载器看到的实际 ELF 才是事实。
- CI 把 `llvm-readelf` 结果、ABI 与最终 APK/Bundle 哈希归档，NDK 升级时批量扫描所有依赖。
### 第 20 课 `【核心必学】` dlopen、dlsym、RTLD_LOCAL、LD_PRELOAD 与加载救援
**一句话：应用可能在运行时加载可选 native 模块、插件或系统库。**

- `dlopen` 打开库，`dlsym` 取符号，`dlclose` 释放引用；`RTLD_LOCAL` 限制符号泄漏给后续库，`RTLD_NOW` 可在返回前解析全部符号，`RTLD_GLOBAL` 则影响进程符号可见性。

- Android 的库依赖、命名空间、APK 未压缩库与 API 版本会让行为不同于桌面 `dlopen`。

```cpp
#include <dlfcn.h>

using CreateFn = int (*)(const char*);
void* handle = dlopen("liboptional.so", RTLD_LOCAL | RTLD_NOW);
if (handle != nullptr) {
    auto create = reinterpret_cast<CreateFn>(dlsym(handle, "create_v1"));
    if (create != nullptr) create("demo");
    dlclose(handle);
}
```

- `LD_PRELOAD` 在桌面常用于注入替换库，Android 上的系统加载、应用沙箱与安全策略会限制它；安全课程只讨论自有测试环境中定位依赖和保护机制，不把预加载用于劫持他人进程。 `dlsym` 返回的函数指针类型必须与 ABI 一致，符号名带 `Java_`/动态注册语义时要查正确版本。
- `dlclose` 后代码和全局对象可能失效，任何仍存活的函数指针或对象都不能继续使用。

- `SoLoader` 和 `ReLinker` 等加载器可处理多 dex、不同设备命名空间与依赖顺序问题，但会改变加载顺序和错误提示。 使用前确认版本、初始化时机、依赖清单与权限；不要把“换加载器”当作修复错误签名的办法。
- 若库加载失败，记录 `dlerror()`、目标 ABI、已装版本和依赖哈希；可降级功能应给用户明确提示，不要无提示吞错。
### 第 21 课 `【核心必学】` 原生日志、R8/ProGuard、@Keep 与 AOSP 共享库
**一句话：原生日志、R8/ProGuard、@Keep 与 AOSP 共享库。**

- 日志是 native 调试的第一现场，但 `__android_log_print` 不能打印用户隐私、密钥、路径或大块二进制；过频日志也会放大性能抖动。 定义稳定 tag、错误码和限频策略，Debug 构建才输出详细上下文，Release 只保留汇总诊断。 不要把异常继续运行的状态仅靠日志观察，还要返回错误并触发清理。

```cpp
#include <android/log.h>
__android_log_print(ANDROID_LOG_WARN, "JniDemo",
                    "load failed code=%d abi=%s", error_code, "arm64");
```

- Kotlin/Java 侧签名、类或回调方法若被 R8/ProGuard 重命名，native 的 `FindClass`、`GetMethodID`、`GetFieldID` 与静态符号会失效。
- 保留规则要精确到需要反射/跨语言的类和方法，并同时保留参数与返回值；`@Keep` 只是工具识别入口，仍要检查最终 mapping 和实际包。 保留全部类会拖累包体和混淆效果，保留不足则线上出现 `NoSuchMethodError`。

- AOSP 平台代码共享库则使用 `Android.bp`、平台 linker namespace、VNDK/LLNDK 边界和版本化符号，不能把一个 Android app 里随意导出的 `.so` 直接塞入系统分区。 跨 App/平台分发要明确 ABI、依赖可见性、许可与符号版本；系统库升级可能移除内部 ABI。
- 回归同时覆盖安装包、DEX 混淆结果与真实设备，而不是只验证未混淆 Debug 构建。
### 第 22 课 `【核心必学】` 跨语言共享内存：mmap、ashmem 与 memfd
**一句话：大图像、音频帧和进程间队列不适合 Base64、多个数组拷贝或逐元素 JNI。**

- `mmap` 把文件或匿名内存映射到地址空间；`ashmem` 曾提供匿名共享内存，但在较新 Android 上权限与可用性受限并逐步被替代；`memfd` 是可传递的文件描述符式匿名内存，适合在支持的系统与明确 API 上做共享缓冲。

- 选择前要查目标 API 与权限，不要把旧 `ashmem` 用法复制到新系统。

```cpp
void* base = mmap(nullptr, bytes, PROT_READ | PROT_WRITE,
                  MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
if (base == MAP_FAILED) return nullptr;
// 由明确 owner 维护生命周期，使用 munmap(base, bytes) 释放
```

- 共享内存不能自动解决并发。 生产者与消费者要约定 offset、length、stride、对齐、fence/timestamp 与所有权，避免 ABA、双重 munmap、文件描述符泄漏和跨进程 UAF。
- Java `DirectByteBuffer`、`AHardwareBuffer`、媒体编解码器输出和 native 内存池可能各有锁定/释放规则；先把“谁写、谁读、何时结束”画成状态机，再选 API。

安全上不要把共享映射直接交给不受信任模块无限期使用；使用长度上限、边界检查、密钥隔离与失效回调。测试包含大尺寸、并发读写、异常关闭、进程被杀和 API 不支持时的降级。目标是减少复制而非引入隐性竞态；若数据量不大，稳定的数组/缓冲区接口更简单可维护。
## 阶段四：深入——系统 Native API、SIMD、Sanitizer 与排障（第 23–32 课）

### 第 23 课 `【进阶精通】` ANativeWindow、AHardwareBuffer、EGL、OpenGL ES 与 Vulkan
**一句话：图形/相机/视频链路的 native 边界围绕缓冲区和显示目标。**

- `ANativeWindow` 表示可提交图像的原生窗口；`AHardwareBuffer`（Java 层常称 `HardwareBuffer`）表示可被 GPU/媒体硬件共享的图形缓冲；`EGL` 连接窗口、surface 与上下文，`OpenGL ES`/Vulkan 负责渲染。

它们可以通过共享纹理、外部内存或同步 fence 交换数据，具体导入/同步 API 随版本与驱动不同，必须按官方文档验证。

| 对象 | 作用 | 所有权/同步重点 |
| :--- | :--- | :--- |
| `ANativeWindow` | 接收显示帧 | 只能在有效窗口生命周期使用，关闭后释放引用 |
| `AHardwareBuffer` | GPU/媒体/跨进程共享图像 | 格式、usage、stride、plane、fence 与释放规则 |
| EGLContext/EGLSurface | OpenGL ES 渲染环境 | 线程上下文、MakeCurrent、swap 与销毁顺序 |
| Vulkan | 低开销显式渲染 | queue、fence、image layout 与设备能力 |

- 跨图形 API 时不能只传一个裸地址。 需要明确颜色格式、宽高、stride、usage、字节对齐、mip/array/layer 与同步。
- `ANativeWindow_lock`/解锁路径与 `HardwareBuffer` 导入路径都要处理失败；不要在 UI 线程执行长 native 渲染，也不要在窗口销毁后仍向 surface 提交。 OpenGL ES 与 Vulkan 的线程规则不同，上下文通常属于特定线程，共享上下文也要创建时声明。

- 可衔接站内 [《OpenGL 与 OpenGL ES 开发》](../opengl-es-graphics-course/OpenGL与OpenGL_ES跨平台图形开发实战教程.html) 理解管线。 验收用 GPU 校验工具/读回、颜色空间测试、旋转/分辨率切换和设备矩阵；只看到“无崩溃”不足以证明图像正确。 若数据来自 `AHardwareBuffer`，还要验证 GPU 完成后才由 CPU/媒体读取，并避免同时写同一 buffer。
### 第 24 课 `【进阶精通】` AAudio、Oboe 与 AMediaCodec
**一句话：低延迟音频要控制缓冲大小、采样率、通道数、格式、回调线程与欠载/过载。**

- `AAudio` 是 Android 原生音频 API，`Oboe` 为不同 Android 版本和厂商提供更高层适配，更便于统一低延迟路径。

- `AMediaCodec` 则负责硬编解码、输入/输出缓冲、flags、时间戳与 format 变化；二者都可能与 `AHardwareBuffer`/`ANativeWindow` 联动。

```cpp
#include <oboe/Oboe.h>
// 伪代码骨架：真实项目需实现 AudioStreamDataCallback 并检查每次 open/start 结果
oboe::AudioStreamBuilder builder;
builder.setDirection(oboe::Direction::Output)
       .setPerformanceMode(oboe::PerformanceMode::LowLatency)
       .setFormat(oboe::AudioFormat::Float)
       .setChannelCount(2);
auto result = builder.openStream();
if (result) {
    // 配置回调与 start/stop 生命周期
}
```

- 音频回调应尽量无锁、无分配、无阻塞、无日志，使用预分配环形缓冲区；在回调中调用 JNI 或获取大锁会造成欠载。 媒体编解码器 buffer 大小和时间戳单位需严格核对，`INFO_OUTPUT_FORMAT_CHANGED`/`BUFFER_FLAG_END_OF_STREAM` 等状态不能忽略。
- 硬解因设备而异，需在无硬件或格式不支持时准备软件路径与清晰失败。

- Native 对象生命周期要与 Activity/Surface 分开管理：暂停、锁屏、耳机拔出、来电、分辨率变化、应用进入后台都触发 stop/flush/release。 音频焦点、麦克风权限与隐私由 Java/Kotlin 先处理，native 只接收已授权且已配置的参数。
- 验收关注延迟、欠载次数、CPU、功耗、音画同步和长时间运行稳定性，而不是只看单次播放成功。
### 第 25 课 `【进阶精通】` ACameraManager、ASensorManager、AAssetManager、ALooper 与 AInputEvent
**一句话：NDK 提供相机、传感器、资产、事件循环与输入事件等平台入口。**

- `ACameraManager` 枚举/打开相机并管理设备状态；`ASensorManager`/`ASensorEventQueue` 获取传感器事件；`AAssetManager` 读取 APK 内压缩/未压缩资产；`ALooper` 管理文件描述符和消息回调；`AInputEvent` 表达触摸/按键等输入。

使用前先判断是否真的需要 native：多数业务的 Java/Kotlin API 更易测试，native 适合已有引擎/低延迟管线。

- 资产读取要处理 `AAsset_getLength64`、分块读取、压缩资产随机访问限制与关闭。 相机要处理权限、打开失败、设备被占用、分辨率格式、旋转/时间戳、后台释放。 传感器要设置合适采样率并在 pause/stop 时注销，避免后台耗电与隐私问题。
- `ALooper` 回调线程不能执行长任务或访问已销毁窗口；fd 注册/移除必须成对，防止 epoll 泄漏。

- `AInputEvent` 是受系统分发的事件流，应用不应把自有安全控制建立在“读取所有输入”上。 对触摸/按键必须校验窗口焦点、生命周期和队列所有权，不能跨进程伪造或窃听。 复杂页面交互仍留给 Android View/Compose，native 只接收已经归一化的坐标/手势结果。
- 测试覆盖权限拒绝、前后台切换、热插拔、低内存重建和快速开关；所有 API 都查其最低 Android 版本与设备能力。
### 第 26 课 `【进阶精通】` Binder NDK 与 libbinder_ndk
**一句话：Binder NDK 与 libbinder_ndk。**

- `Binder NDK` 允许 native 服务/客户端通过稳定 C/C++ 接口使用 Binder 机制，`libbinder_ndk` 提供 `AIBinder`、`AStatus`、`AParcel` 等基础。
- 它常见于 AOSP 平台服务、供应商接口或明确需要原生进程通信的工程；普通应用若没有系统权限/平台环境，不应声称可以直接冒充系统 Binder 服务。

先参考 [《Android Framework》](../android-framework-course/android_framework_course.html) 理解 Binder 线程池与事务模型。

| 层次 | 关注点 | 红线 |
| :--- | :--- | :--- |
| 接口定义 | 稳定 AIDL/版本与类型 | 不能随意改旧字段布局 |
| 事务边界 | 参数大小、异步/同步、超时 | 不要传未经校验的大块或任意 fd |
| 生命周期 | 死亡通知、引用计数、线程 | 调用方退出后服务仍可能存活 |
| 权限 | SELinux、能力与调用者身份 | 不能用名称猜测授权，必须服务端校验 |

- Native Binder 调用不能在持有全局锁时无限等待，服务端要限制输入、避免回调用同线程死锁，并记录错误事务。 `AParcel` 读写顺序与类型必须严格一致，返回 `AStatus` 要映射为明确业务错误。
- 跨进程传递 `AHardwareBuffer`/fd 需权限、生命周期与句柄泄漏检查；不要把“性能高”当理由跳过大小上限和身份验证。

应用侧优先使用官方稳定 API/AIDL 生成绑定，只有平台或系统集成确有必要时才直接操作 `libbinder_ndk`。测试需要模拟死亡通知、超时、权限拒绝、版本不匹配和大 payload。安全加固重点是接口最小权限、内存安全和服务降级，而不是隐匿系统服务名称。
### 第 27 课 `【进阶精通】` NEON SIMD、图像灰度与 FastNative/CriticalNative

`NEON` 是 ARM 向量指令集，`arm_neon.h` 提供 intrinsics，可并行处理像素/样本。`SIMD` 的收益来自一次搬运多条数据、减少分支与提升内存局部性，不是所有循环都能“向量化快 4–8 倍”。边界条件、对齐、舍入、饱和和 NaN 语义必须与标量参考一致，否则优化会改变业务结果。

```cpp
#include <arm_neon.h>
void gray_row(const uint8_t* r, const uint8_t* g, const uint8_t* b,
              uint8_t* out, int n) {
    int i = 0;
    for (; i + 8 <= n; i += 8) {
        uint8x8_t vr = vld1_u8(r + i);
        uint8x8_t vg = vld1_u8(g + i);
        uint8x8_t vb = vld1_u8(b + i);
        // 仅为结构示例：系数与舍入须按色彩标准、位宽和测试向量确定
        uint16x8_t sum = vmull_u8(vr, vdup_n_u8(77));
        sum = vmlal_u8(sum, vg, vdup_n_u8(150));
        sum = vmlal_u8(sum, vb, vdup_n_u8(29));
        vst1_u8(out + i, vshrn_n_u16(sum, 8));
    }
    for (; i < n; ++i) out[i] = static_cast<uint8_t>((77*r[i] + 150*g[i] + 29*b[i]) >> 8);
}
```


- 示例系数不是通用色彩标准；真实灰度需确定 BT.601/709、线性/伽马、舍入、alpha 与设备色彩空间。 用随机数据、边界值、非对齐长度比较 SIMD 与标量结果，再测吞吐/耗电。 仅对 arm64/armv7 编译，x86 需要独立实现或标量 fallback，并在运行时按 ABI/CPU 能力选择。

- `@FastNative`/`@CriticalNative` 是 Android 对受控 native 方法的调用优化标注，能减少部分 JNI 边界开销，但有严格签名和运行时限制；`CriticalNative` 不能接收普通对象、不能调用 JNI、不能抛 Java 异常，且需满足目标 API/注解与调用约定。

不要把它加到普通 `JNIEnv*` 方法上“碰运气提速”。先用 Simpleperf 找出真实热点，再考虑薄接口、批量缓冲与 SIMD；否则优化只增加复杂度和兼容风险。

### 第 28 课 `【进阶精通】` ASan、HWASan、UBSan、TSan、LSan 与 GWP-ASan
**一句话：ASan、HWASan、UBSan、TSan、LSan 与 GWP-ASan。**

- Sanitizer 是给 native 内存/并发错误安装“报警器”，不是普通发布构建的默认配置。
- `ASan`（AddressSanitizer）抓越界、UAF、栈/堆错误；`HWASan` 用硬件标签在支持的 arm64 设备上检测内存安全；`UBSan` 抓未定义行为；`TSan` 抓数据竞争；`LSan` 抓泄漏；`GWP-ASan` 以低开销采样在部分线上环境捕获堆错误。
- 每种的 ABI、系统版本、运行环境和开销不同，按官方当前支持矩阵配置。

```cmake
# 仅用于独立 sanitizer 配置/调试构建，不要盲目加到所有 release
target_compile_options(jnidemo PRIVATE
    -fsanitize=address,undefined -fno-omit-frame-pointer)
target_link_options(jnidemo PRIVATE -fsanitize=address,undefined)
```

- ASan 与 HWASan 通常不能在同一进程随意叠加；TSan 与 ASan 也可能要求不同构建。 Android 工程需让 app 包装/运行库和所有 native 目标使用兼容 sanitizer 运行时；报告“只给某个 `.so` 加了 ASan”往往在加载阶段就失败。
- 提前为 sanitizer 建独立 Gradle/CMake 变体、专属设备、符号和阈值，测试结束后归档脱敏报告并定位第一处非法访问。

- Sanitizer 报警要先修根因：长度边界、所有权、释放后重用、跨线程共享与未对齐访问。 不要通过关闭优化、全局忽略或吞掉信号来“消警”。 对线上 GWP-ASan，用户同意与隐私策略应允许必要的崩溃数据收集；报告只包含定位所需信息。
- LSan 需要进程退出路径可控，TSan 压力测试需覆盖真实并发，而不是只跑单线程单元测试。
### 第 29 课 `【进阶精通】` Tombstone、ndk-stack、addr2line、llvm-symbolizer、Breakpad 与 Crashpad
**一句话：Tombstone、ndk。**

- Native 崩溃常表现为 `SIGSEGV`（非法地址）、`SIGABRT`（断言/运行时终止）、`SIGBUS`（总线/对齐）或堆栈损坏。 Tombstone 记录信号、寄存器、backtrace、映射库与线程状态；关键是取得与崩溃版本/ABI 完全一致的 unstripped `.so` 和符号。
- 没有符号的十六进制地址无法可靠还原源码行。

```bash
ndk-stack -sym path/to/unstripped/arm64 \
  -dump path/to/tombstone.txt

llvm-symbolizer --obj=libjnidemo.so <runtime_address>
llvm-addr2line -e libjnidemo.so -f -C <runtime_address>
```

- `ndk-stack` 用目录中的符号匹配栈帧，`addr2line`/`llvm-symbolizer` 可针对单个地址做内联、文件与行号还原。 要确认是 PIE/ASLR 的相对地址还是实际地址，按工具与栈格式计算偏移；版本、ABI、编译优化、LTO 与 strip 都会影响结果。
- 不要拿旧版 `.so` 解释新版崩溃，也不要把未脱敏 tombstone 上传公共问题单。

- 线上可接入 `Breakpad` 或 `Crashpad` 生成 minidump/symbol 记录，再由受控服务上传。 客户端应先取得用户授权、限制频率与大小、过滤敏感路径/令牌，并尊重商店隐私政策。 Crash 上报器自身要尽量少依赖业务状态、避免递归崩溃；启动时设置好 handler 与版本信息。
- 测试用人工可控错误或独立测试库触发真实路径，确认报告能对应符号并验证失败时不会阻塞主流程。
### 第 30 课 `【进阶精通】` LLDB、Simpleperf 与 Perfetto 联合分析

- 性能问题分为 CPU 热点、锁竞争、内存分配、掉帧和 I/O 等待。 `LLDB` 用于断点、变量、调用栈与 native crash 复现；`Simpleperf` 采样 CPU 与调用链生成火焰图；`Perfetto` 跟踪系统/应用 timeline、线程调度、binder、GPU、帧与用户自定义 trace。

三者配合：先用 Perfetto 看“什么时候慢”，再用 Simpleperf 看“哪些函数耗时”，最后用 LLDB 深入某个不可解释路径。

```bash
# 具体路径和参数以 NDK/设备版本为准
simpleperf record -p <pid> --call-graph fp -g --duration 10
simpleperf report --sort symbol --call-graph
```

采样需要在可调试或满足权限的测试构建上，Release 性能最终还要用接近发布的优化构建复测。火焰图要读“宽而深的栈”，区分单次异常与稳定热点；不要用 Debug 未优化结果决定所有 C++ 重构。LLDB attach 前确认进程生命周期、权限和会暂停线程的影响，避免在关键交互造成超时。

- Perfetto 自定义 trace 点应稳定命名、粒度适中，包含版本/ABI/线程但不包含敏感数据。 对比改动前后时固定设备、温控、网络、分辨率和输入脚本，记录 median/p95 与功耗，避免只挑一次最漂亮结果。 观察 JNI 边界次数、锁等待、GC 与 native 分配，确认优化不是把成本挪给别的层。
- 最后把结论写成“指标—假设—实验—证据”，而不是一句“感觉快了”。
### 第 31 课 `【进阶精通】` libfuzzer、Fuzzing 与解析器边界
**一句话：libfuzzer、Fuzzing 与解析器边界。**

- `Fuzzing` 用程序生成/变异输入，寻找会崩溃、越界、死循环或断言失败的路径。 `libfuzzer` 可在 LLVM 工具链中把 fuzz target 与 sanitizer 组合，适合解析二进制格式、压缩包、协议包、图像元数据和 JNI 边界输入。
- Native 接收不可信输入时，必须把长度、偏移、整型溢出和状态机当作安全检查，而不是等用户上传坏文件才暴露。

```cpp
#include <cstddef>
#include <cstdint>
extern "C" int LLVMFuzzerTestOneInput(const uint8_t* data, size_t size) {
    if (size > 1024 * 1024) return 0;
    // 调用纯 C++ 解析器；不要在此直接操作系统服务或持有全局状态
    parse_untrusted_packet(data, size);
    return 0;
}
```

- 构建 fuzz target 时与 ASan/UBSan 结合，保证目标函数可重复、无真实文件写入、无网络和私有数据；用小型 corpus 提供合法样例，再覆盖截断、长度溢出、嵌套深度、未知 tag。 运行要有时间/内存上限，崩溃输入自动保存并去重。
- Fuzzing 发现的是“可触发路径”，还要判断是否可被外部输入到达、是否影响发布，再写回归测试。

- JNI 层本身不是可靠输入校验器：`jint`/数组长度来自 Java，也可能被异常状态或并发修改影响；解析器必须再次验证边界。 不要为追求覆盖率在 fuzz 目标里调用 camera/network 等外部副作用 API。
- CI 可以按 nightly 或 PR 限制时长运行，保存最小化 crash 与符号版本；修复后用 sanitizer 重跑，而非仅加一个 `if` 掩盖根因。
### 第 32 课 `【进阶精通】` Native 安全加固与反调试的合法防御边界
**一句话：安全加固目标是降低自有 App 的内存破坏与篡改风险，并让崩溃可诊断。**

- `Stack Canary` 检测栈溢出；`RELRO` 强化 GOT/重定位只读；`FORTIFY_SOURCE` 让部分 C 库调用在编译时检查长度；`CFI`（Control Flow Integrity）限制间接调用目标；ARM 的 `PAC`、`BTI`、`MTE` 分别涉及指针认证、分支目标与内存标签。
- 它们依赖编译器、CPU、内核与系统版本，不能简单加一个 flag 就宣称全部启用。

```cmake
target_compile_options(jnidemo PRIVATE
    -fstack-protector-strong
    -D_FORTIFY_SOURCE=2)
target_link_options(jnidemo PRIVATE -Wl,-z,relro,-z,now)
```

- `JNI obfuscation` 可用于隐藏自有接口名称、降低符号泄露；`so 加固` 可能包含完整性校验、反篡改与分段保护。 它们不能替代边界检查、输入验证和密钥不进客户端。 加固后必须重新签名、验证 ABI/16 KB/符号归档，并确认异常恢复；过度混淆会让崩溃难以定位、无障碍/兼容性和性能回归也更难发现。
- 只处理自有安装包，不协助绕过他人的 license、DRM、签名或商店审核。

- `anti-debug` 与 `Frida` 只从自有应用测试与防御角度讨论：安全团队可以在受控测试包上使用调试器/Frida 验证自有接口、重放风险和数据保护措施；生产策略应评估误报、用户支持、隐私与无障碍，不要把检测结果作为唯一阻断手段。 不要提供绕过第三方检测、注入他人进程、隐藏作弊或盗版工具的方法。
- 真正防线是服务端授权、最小权限、密钥保护、代码完整性、威胁建模与安全更新。
## 阶段五：精通——Rust、工业库、端侧 AI 与工程闭环（第 33–40 课）

### 第 33 课 `【进阶精通】` Rust、UniFFI、jni-rs、Kotlin Native 与跨平台选型
**一句话：新 native 核心不一定要用 C++。**

- `Rust` 提供所有权、`Result` 和较少的内存安全类缺陷，但仍需处理 FFI 边界、panic 策略、线程、ABI 和平台库。

- `UniFFI` 用接口定义生成多语言绑定，适合 Kotlin/Swift/Python 共用逻辑；`jni-rs` 直接读写 JNI，适合已有 Android 专用接口。

`Kotlin Native` 可把 Kotlin 编译到 native，但仍要学习 C 互操作、内存模型与平台工具链。

| 方案 | 适合 | 代价与边界 |
| :--- | :--- | :--- |
| C++20 | 成熟音视频/图形库、团队已有技能 | 手工内存与 ABI 风险，需要严格 RAII/静态检查 |
| `Rust` + `jni-rs` | 新 native 核心、强调内存安全、直接 Android FFI | Android 构建、panic/allocator/ABI 与团队学习成本 |
| Rust + `UniFFI` | 多平台共享 Rust 领域逻辑 | 生成层/版本升级、跨语言类型映射需要治理 |
| `Kotlin Native` | Kotlin 团队、共享 native 核心 | 生态/内存管理/调试与平台互操作仍需专门学习 |

- Rust 导出到 JNI 时，不能把 `panic` 无控制地跨 FFI；在边界 `catch_unwind` 或设置合适的 panic 策略，把错误转成 Java 异常/错误码。 分配器、线程、`Send/Sync` 与锁顺序要明确；Java 对象引用仍需遵守 JNI local/global/weak 规则。
- Rust 的“安全”不覆盖第三方 crate、unsafe 代码、FFI 生命周期和逻辑漏洞。

- 桌面 Java 的 Project Panama（FFM）可提供更现代的 Java↔native 调用选择，但 Android 运行时未等价支持，不能把桌面示例原封不动搬进 APK。
- 选型时比较现有生态系统、团队可维护性、构建可复现、调试符号、打包体积和安全团队能力；先用最小原型测量 JNI 次数、内存拷贝与崩溃可诊断性，再决定是否长期投入。
### 第 34 课 `【进阶精通】` FFmpeg 与 OpenCV 交叉编译、瘦身与许可合规
**一句话：工业音视频/视觉项目常复用 FFmpeg 与 OpenCV。**

- `。 难点不在“能编译”，而在 Android ABI、NDK 版本、C++ STL、第三方依赖、硬件能力、许可证与包体。

- 优先使用与目标 NDK/ABI 明确匹配的官方或可信构建配置，为每个库记录源码版本、编译参数、许可证和补丁，避免从陌生博客下载预编译 `.so`。

- FFmpeg 可按业务只启用需要的 demuxer/decoder/filter，但裁剪必须跟随实际功能与许可审查；GPL 组件会带来分发义务，LGPL 动态链接/可替换性也不可忽略。 OpenCV 同样涉及 BSD 代码与可选第三方模块、专利算法和模型许可。
- 许可证不是“README 写一句开源”即可，必须把 NOTICE、源码获取、动态/静态链接方式和应用分发合同交给法务确认。

```cmake
add_library(appnative SHARED native.cpp)
target_link_libraries(appnative
    PRIVATE
      avformat avcodec avutil swresample
      opencv_core opencv_imgproc
      android log)
target_compile_options(appnative PRIVATE
    -fvisibility=hidden -fstack-protector-strong)
```

- 示例只表示目标名，不代表这些库已自动可用。 实际项目要用 `add_subdirectory`、Imported Target 或 Prefab 传入正确的 include、abi、link 选项；不同 ABI 可能使用不同 neon/x86 编译路径。
- 解码/图像输入必须检查 packet size、帧 stride、色彩格式和错误返回，OpenCV 的 Mat 与 Android Bitmap/HardwareBuffer 之间要明确拷贝与 owner。

- 瘦身先用真实功能 profile 找出未使用模块和调试符号，再裁剪 protocol/codec/filter、语言与模型；不要删除硬解 fallback 或法律要求。 测试覆盖 H.264/H.265/AAC、损坏码流、横竖屏、硬件解码器缺失、热插拔和低内存。
- 最终应用应能说明每个原生库的来源、哈希、符号归档和许可证义务，而不是只看 APK 小了。
### 第 35 课 `【进阶精通】` 端侧 AI：llama.cpp 与 ONNX Runtime
**一句话：端侧 AI：llama.cpp 与 ONNX Runtime。**

- `llama.cpp` 常用于端侧大语言模型推理，`ONNX Runtime` 覆盖多种传统与生成模型；它们都能嵌入 Android native，但都需要面对模型体积、内存峰值、线程、ABI、量化精度和许可证。
- 先明确任务延迟预算与设备下限，再决定模型大小/量化（如 Q4/Q8，仅作方案示例）和 CPU/GPU/NPU 后端，不能只追求“能在旗舰机跑”。

```cmake
# 示例：将第三方 native 目标作为 CMake 依赖，具体目标名以所选版本文档为准
add_library(appinference SHARED inference_bridge.cpp)
target_link_libraries(appinference PRIVATE llm onnxruntime android log)
```

- 推理 API 与算子支持随版本变化，必须 pin 源码/二进制版本和模型哈希。 模型权重、tokenizer、提示模板与配置是一套版本化资产；输出格式变化要使缓存兼容策略更新。 KV cache/输入 token 占用需在创建 session 时验证，超过内存预算要返回明确错误；多线程数、线程优先级、散热和功耗需实测。
- 量化可能有质量退化，建立固定评测集与最低质量门禁。

- 模型许可、训练数据合规、隐私与内容安全属于上线前置审查，不能因为“本地运行”就忽略。 用户输入若可能包含个人信息，限制日志与持久化；敏感模型/版权内容放服务端控制。
- JNI 层只传 token/张量指针与长度，避免逐 token 跨语言回调过多；用 `DirectByteBuffer`/native 内存池、取消与超时防止用户离开页面后任务继续占资源。 最后验证 ABI、`16KB` 对齐、页大小设备、符号与卸载清理。
### 第 36 课 `【进阶精通】` 车载/嵌入式/BSP：从 App NDK 到 AOSP HAL
**一句话：车载/嵌入式/BSP：从 App NDK 到 AOSP HAL。**

- App NDK 与 AOSP platform native 共享 C/C++、ABI、内存、Binder、日志与调试思想，但边界不同。 车载/嵌入式系统常要求系统分区、SELinux、HAL、VNDK/LLNDK、稳定 AIDL、启动时序、电源和安全启动。
- 把应用 `.so` 直接复制到平台目录通常缺少依赖、权限与版本契约，不能作为量产方案。

| 层次 | App NDK | AOSP/BSP 平台 |
| :--- | :--- | :--- |
| 入口 | `System.loadLibrary`/JNI | init 服务、HAL、native daemon、库 |
| ABI/依赖 | libc++、Prefab、打包 | Soong/Android.bp、VNDK、稳定接口 |
| 权限 | Android app sandbox | SELinux、binder 权限、capabilities |
| 发布 | APK/AAB、商店 | 系统镜像、OTA、供应商分区 |
| 调试 | LLDB/Sanitizer/tombstone | pstore、dmesg、ftrace、平台符号 |

- 可衔接 [《AOSP、RK 与全志 BSP》](../android-aosp-bsp-rk-allwinner/Android_AOSP源码编译_刷机与瑞芯微RK_全志BSP实战教程.html)。 先读初始化脚本、SELinux 策略与 `Android.bp` 模块，确认用户/组、依赖、`cc_library_shared` 的稳定 ABI 与清理规则；跨 Android 大版本升级时不要把内部符号当永久接口。
- 内存共享、相机/显示硬件与传感器通常需要 HAL 隔离，不能用不受控的 root 进程绕过。

验证包括冷启/休眠/断电恢复、温度与电压边界、并发服务和升级回滚。App 层逻辑迁移到车载时，实时性、功能安全与诊断要求会改变；不要把普通 JNI demo 当成车规软件。先建立最小 Binder/日志/内存基线，再做权限、签名、自动化烧录和版本追溯，保持与系统安全团队协作。
### 第 37 课 `【进阶精通】` 原生库 CI/CD 质量门禁
**一句话：原生库 CI/CD 质量门禁。**

- Native 发布流水线应能回答：从哪个源码/工具链构建、包含哪些 ABI、每个 `.so` 对齐与导出符号是什么、经过哪些 Sanitizer/回归、对应哪份符号归档。 构建矩阵至少覆盖发布 ABI、NDK/CMake 版本锁定、Debug 静态分析、ASan/HWASan 可运行环境与 16 KB 设备测试。

```bash
set -eu
for so in dist/lib/*/*.so; do
  file "$so"
  llvm-readelf -lW "$so" > "${so}.loads.txt"
  llvm-readelf -d "$so" > "${so}.dynamic.txt"
  done
sha256sum dist/lib/*/*.so > native-artifacts.sha256
```

- 门禁动作包括：拒绝缺少 NDK 版本字段的构建缓存；检查 APK/AAB 中缺失 ABI；`llvm-readelf` 找到非 `0x4000` `LOAD` 对齐即阻断或明确豁免；`nm -D` 发现意外导出内部符号；sanitizer 报告、crash/tombstone、性能基准超过阈值；unstripped 符号未按构建号上传归档。
- 豁免需要责任人、版本和到期日，不能永久忽略。

- CI 缓存要有输入哈希，禁止把包含私钥、用户数据或调试证书的目录缓存为公共制品；构建秘密只在保护环境注入，日志脱敏。 Windows/macOS/Linux runner 的路径与换行差异要固定，二进制产物按哈希而不是“最新构建”引用。
- 发布后用实际设备安装升级、调用 JNI、检查 16 KB 页和第三方 SDK；将测试结果与商店/OTA 包关联，保留可回滚的上一稳定版本和完整证据链。
### 第 38 课 `【进阶精通】` 经典线上常见失误复盘与定位顺序
**一句话：经典线上常见失误复盘与定位顺序。**

第一类翻车是 `libc++_static` 冲突：两个 `.so` 各自静态链接 STL，在边界传 `std::string` 或异常导致崩溃。修复不是简单在堆栈里找一个替罪羊，而是统一 C ABI 或共享同一 libc++，用 `DT_NEEDED`、符号和最小复现确认。

第二类是局部引用溢出：native 循环创建大量 `jstring`/`jobject` 没释放，低内存或长运行才崩溃。用 CheckJNI、`PushLocalFrame`/`PopLocalFrame` 与对象数量日志定位；全局引用则要查创建和删除计数器，弱引用要在使用前提升。

第三类是后台线程 `FindClass` 返回空或保存了失效 `jclass`：修复为在正确 class loader/初始化上下文缓存 global ref，或让 Java 传入稳定回调；不要在其他线程复用旧 `JNIEnv*` 或直接使用失效局部引用。

- 第四类是 16 KB 页/ABI 打包问题：`NDK r26/r27` 旧库没有正确 `LOAD` 对齐，或只留下一个 ABI；商店/设备升级才暴露。 用 `llvm-readelf` 和真实设备检查，替换每个依赖库，不用脚本伪造目录。
- 第五类是 rethrow 失败：JNI 异常挂起后继续调用，导致运行时 abort；在每个调用后 `ExceptionCheck`，按错误契约返回。

统一排查顺序：保护线上用户与回滚；固定版本、ABI、哈希和日志；在隔离环境复现；用 tombstone/符号化、CheckJNI、ASan/HWASan 确证第一现场；做一个最小修复；回归目标与相邻 ABI；最后补 CI 门禁和复盘文档。不要先关安全检查、扩大权限或忽略某台设备，这些会掩盖根因。
### 第 39 课 `【进阶精通】` 毕业综合实战：实时图像灰度/CRC Native SDK
#### Lv1｜零基础最小版（保留本节原实战）

以下原有代码、命令和验收标准继续作为 Lv1 主证据；再补一个可运行的最小验证脚本，不重复堆一套。

**一句话：毕业综合实战：实时图像灰度/CRC Native SDK。**

- 毕业项目实现一个可验证的 native SDK：Kotlin 输入 `DirectByteBuffer` 图像帧与长度，C++20 使用 RAII 句柄和 `std::shared_ptr`/`unique_ptr` 管理会话，NEON 路径做灰度，标量路径用于对照，结果包含灰度输出与 CRC 校验。
- 接口必须校验宽高、stride、像素格式、容量和生命周期，错误以 Java 异常/错误码返回，不允许越界访问。

```cmake
cmake_minimum_required(VERSION 3.22.1)
project(ImageNative LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 20)
add_library(imagenative SHARED image_bridge.cpp image_gray.cpp crc.cpp)
target_compile_options(imagenative PRIVATE
    -fvisibility=hidden -fstack-protector-strong -D_FORTIFY_SOURCE=2)
target_link_options(imagenative PRIVATE
    -Wl,-z,relro,-z,now
    -Wl,--version-script=${CMAKE_CURRENT_SOURCE_DIR}/imagenative.map
    -Wl,-z,max-page-size=16384)
target_link_libraries(imagenative PRIVATE android log)
```

- 验收单包括：所有 JNI 方法签名与 Kotlin 声明一致；空指针、0 长度、超长、负 stride、异常调用和重复 close 有明确结果；SIMD 与标量输出在所有边界长度一致；用 HWASan/ASan 跑损坏输入与并发；`llvm-readelf` 检查 `LOAD` 对齐，符号表只导出预期入口；真实设备矩阵验证耗时、功耗和低内存；归档 unstripped `.so`、SBOM、哈希、许可证与测试报告。

- 性能结果不要只报“快了 N 倍”。 提供平台、CPU 核、图像尺寸、线程数、是否 NEON、输入是否驻留缓存和 baseline；用 Perfetto/Simpleperf 验证瓶颈，并记录电量/发热。 安全加固不能破坏可维护性：把校验放在边界、核心算法纯函数化、输出写入有上限、异常路径清空 native 资源。
- 最后让另一名同事按 README 在干净环境重建并复跑，才算毕业。

最低基线：C++20 编译器、CMake 3.22.1+、Android NDK 与 AGP 以项目锁定的兼容矩阵为准（本样例按 C++20 编写）。上面的 CMake 构建清单作为 Lv1 的交叉编译入口保留；先建目录，再补一个可在主机上验证边界与算法的 C++20 最小内核。它不依赖 JNI 宏，先把灰度与 CRC 合同钉牢：

```powershell
python -c "from pathlib import Path; Path('image-native-sdk/core').mkdir(parents=True, exist_ok=True)"
```

```cpp
#include <array>
#include <cstddef>
#include <cstdint>
#include <iostream>
#include <span>
#include <stdexcept>

std::uint32_t crc32(const std::span<const std::uint8_t> bytes) {
    std::uint32_t crc = 0xFFFFFFFFU;
    for (std::uint8_t value : bytes) {
        crc ^= value;
        for (int bit = 0; bit < 8; ++bit)
            crc = (crc & 1U) ? ((crc >> 1U) ^ 0xEDB88320U) : (crc >> 1U);
    }
    return ~crc;
}

bool convert_rgba(const std::span<const std::uint8_t> input,
                  const std::span<std::uint8_t> output) {
    if (input.empty() || input.size() % 4 != 0 || output.size() != input.size() / 4)
        return false; // 为什么：JNI 边界必须拒绝半像素与错误 stride，而不是让 C++ 越界读取
    for (std::size_t i = 0; i < output.size(); ++i) {
        const auto offset = i * 4;
        output[i] = static_cast<std::uint8_t>(
            (input[offset] + 2U * input[offset + 1] + input[offset + 2]) / 4U); // 为什么：整数亮度公式与标量参考一致，NEON 可逐字节对齐验证
    }
    return true;
}

int main() {
    const std::array<std::uint8_t, 12> rgba{
        0, 0, 0, 255, 90, 60, 30, 255, 255, 255, 255, 255};
    std::array<std::uint8_t, 3> gray{};
    if (!convert_rgba(rgba, gray)) throw std::runtime_error("invalid frame");
    std::cout << "accepted=1 pixels=" << gray.size()
              << " crc32=" << crc32(gray) << "\n";
}
```

Linux/macOS/Windows（Clang/GCC/MinGW）运行命令：

```bash
g++ -std=c++20 -Wall -Wextra -Werror image_native.cpp -o image_native
./image_native
```

预期输出：`accepted=1 pixels=3 crc32=2712686432`。把 `rgba` 的最后一个元素删成 11 字节后，程序会返回 `invalid frame`，证明入口拦截了半像素。

**真实报错与修法**：把最后一组 RGBA 只保留 3 个字节后运行，会看到 `terminate called after throwing an instance of 'std::runtime_error' what(): invalid frame`。原因是输入不满足 `size % 4 == 0`；修法是让 JNI 入口先校验字节数与 stride 再调用算法，并在 Kotlin/Java 层把空会话映射为明确参数错误，不能用截断数组继续越界读取。

#### Lv2｜进阶升级：Native SDK 分层目录与 JNI 生命周期门禁

```text
image-native-sdk/
├── bridge/src/main/cpp/                 # JNI 导出与异常映射
├── core/{include,src}/                  # RAII 会话与 CRC 纯函数
├── core/bench/                          # 标量与 NEON 对照基准
├── app/src/main/java/demo/image/        # Kotlin 调用与缓冲区校验
├── config/abi-policy.json               # ABI、16 KB 页与符号导出清单
└── scripts/{hwasan,build,readelf}/      # 消毒、产物检查与 SBOM 归档
```

| 层 | 责任 | 安全边界 |
|---|---|---|
| `bridge` | 校验参数、创建/关闭会话、映射异常 | 不信任 Java 指针与长度 |
| `core` | 纯算法、资源所有权、结果对象 | 不调用 JNI，便于主机测试 |
| `app` | 分配 DirectBuffer、回收结果 | 不持有失效 native 地址 |

`jni_gray.cpp` 用不透明句柄把尺寸校验集中在入口，避免释放后使用：

```cpp
#include <jni.h>
#include <cstdint>
#include <memory>
#include <new>

struct Session final {
    std::size_t width;
    std::size_t height;
    std::size_t stride;
    ~Session() = default;
};

extern "C" JNIEXPORT jlong JNICALL
Java_demo_image_GrayNative_open(JNIEnv*, jobject, jint width, jint height, jint stride) {
    if (width <= 0 || height <= 0 || stride < width)
        return 0; // 为什么：返回空句柄比抛异常更容易被上层统一映射为 IllegalArgumentException
    auto session = std::make_unique<Session>();
    session->width = static_cast<std::size_t>(width);
    session->height = static_cast<std::size_t>(height);
    session->stride = static_cast<std::size_t>(stride);
    return reinterpret_cast<jlong>(session.release());
}

extern "C" JNIEXPORT void JNICALL
Java_demo_image_GrayNative_close(JNIEnv*, jobject, jlong handle) {
    if (handle != 0) delete reinterpret_cast<Session*>(handle); // 为什么：close 幂等，重复调用不会二次释放
}
```

验证重点：导出符号只包含约定 JNI 名；句柄为 `0`、重复关闭、负 stride、超长输入均应返回稳定错误；`-Wl,-z,max-page-size=16384` 用 `llvm-readelf -l` 核验所有 `LOAD` 段对齐。

#### Lv3｜准上线加固清单

- 原生边界：所有指针、容量、stride、宽高、格式与生命周期先校验；空指针/重复 close/异常路径使用 RAII，禁止异常跨 JNI。
- 内存与并发：Host 模拟跑 ASan/UBSan，授权设备再跑 HWASan；同一会话并发调用不被承诺为线程安全，调用方锁或每线程独立会话。
- 符号与发布：默认隐藏符号，仅导出 JNI 入口；启用堆栈保护、RELRO、FORTIFY 与 16 KB 页对齐；归档 unstripped `.so`、mapping、SBOM 与哈希。
- 性能证据：固定图像尺寸、ABI、CPU 核与是否 NEON，冷/热各跑至少 100 次，报告 P50/P95 与标量误差，禁止只写“快 N 倍”。
- 传感器/设备安全：只在自有授权 Android 设备测试，不接车辆或生产设备；缺帧、mapping 失败、低内存明确降级，不伪造成功结果。
- 回滚与兼容：ABI 白名单、最小系统版本与 Kotlin/Java 签名纳入 CI；发布保留上一 `.so` 与哈希，异常崩溃可一键回退。

**验收标准**：① 标量与 NEON 路径在 0、1、3、4、4095 等边界长度上灰度与 CRC 完全一致；② 16 KB 页对齐、导出符号和 `close` 幂等检查全部有原始命令输出。

简历量化表述：设计 C++20 + JNI 图像 SDK，以不透明句柄和 RAII 管理跨语言生命周期，并通过 16 KB 页对齐、符号白名单及标量/NEON 一致性验证。

### 第 40 课 `【求职考证】` JNI / Android NDK 高级工程师面试 12 连问

1. **JNIEnv 为什么不能跨线程保存？** 它是线程相关的函数表/上下文；native 线程需通过 JavaVM `AttachCurrentThread`，结束后 Detach，跨线程只传对象/global ref 与自有数据。
2. **局部、全局、弱全局引用怎么选？** 临时对象用 local 并控制循环表增长；跨调用保持用 global 并显式释放；只想观察可回收对象用 weak，使用前提升为 local/检查。
3. **`PushLocalFrame`/`PopLocalFrame` 解决什么？** 批量创建临时引用时建立局部作用域，离开后统一回收，防止引用表溢出；Pop 后旧引用不可再使用。
4. **`NewDirectByteBuffer` 的内存谁释放？** 看 native 所有者；如果 native 分配并交给 Java，需设计 owner/Cleaner 或 native registry 生命周期，不能假定 GC 会 free。
5. **为什么 `GetPrimitiveArrayCritical` 不能长用？** 它可能禁止 GC/JNI 活动，临界区内调用其他 JNI 或阻塞会死锁/崩溃；只做短复制且保证 Release。
6. **JNI 抛异常后能继续调用吗？** 不应在有挂起异常时继续普通 JNI 调用；检查/Clear 后恢复，或 ThrowNew 后停止当前路径。
7. **`libc++_shared` 与 `libc++_static` 怎么选？** 多库共享时避免多份 STL/分配器冲突；静态适合自包含单库，但跨 `.so` 传 C++ 对象风险高，优先薄 C ABI。
8. **16 KB 页要对齐什么？** ELF 的 `LOAD` 段与依赖库对齐，检查 `llvm-readelf`、打包/device/API 兼容；不是只改文案或加一个构建开关。
9. **ASan、HWASan、TSan 能同时用吗？** 通常不能；它们改变运行时和内存模型，需独立构建/设备与支持矩阵，结果归档并回退到正常发布构建。
10. **tombstone 为何必须配 unstripped 符号？** stripped `.so` 只保留运行时地址，符号化需要同版本/ABI 的 debug symbols；版本错配会还原到错误函数。
11. **`FindClass` 在 native 线程为什么会失败？** 线程可能缺少应用 class loader/调用栈；缓存正确 global class、让 Java 提供类或切回有上下文的线程处理。
12. **安全加固/反调试的合法边界是什么？** 只保护自有 App、验证自身完整性、审计自有构建；防护应与服务端授权、最小权限、隐私和更新能力结合，不绕过第三方安全或授权。

面试回答应带一个真实排障故事：现象、证据、假设、最小复现、修复与回归。能说清“为什么没踩下一个坑”和技术取舍，比背诵 API 名更有说服力。

## 附录

### 附录 A JNI 类型描述符、三大引用表、CMake 与安全编译一页速查

- 附录 A 把最容易在评审现场被追问的映射关系集中放在一页。 真正写代码时不要靠记忆猜描述符：先用第 6 课的离线实验室生成，再用 `javap -s` 对照 Kotlin/Java 编译产物。
- `JNINativeMethod` 的 `signature` 不是 C 函数原型，而是 JVM 方法描述符；对象类型用 `L包/路径/类;`，数组在元素描述符前加 `[`，方法要带参数括号与返回类型，构造方法名是 `<init>` 且返回 `V`。

包名里的点必须换成分号包围的斜杠，漏掉末尾分号会让 `RegisterNatives` 返回 `JNI_ERR`，而不是“稍微慢一点”的提示。

| JVM/Kotlin 类型 | 描述符 | JNI C/C++ 类型 | 典型签名 | 使用提醒 |
| --- | --- | --- | --- | --- |
| `void` / `Unit` | `V` | `void` | `()V` | 不能当作值传递 |
| `boolean` / `Boolean` | `Z` | `jboolean` | `(Z)Z` | 只保证 JNI_TRUE/JNI_FALSE 语义，不把任意整数都当布尔 |
| `byte` / `Byte` | `B` | `jbyte` | `([B)[B` | 字符集与符号扩展要单独约定 |
| `char` / `Char` | `C` | `jchar` | `(C)Ljava/lang/String;` | JNI 的 UTF-16 码元与 UTF-8 字节流不是一回事 |
| `short` / `Short` | `S` | `jshort` | `(S)V` | 注意窄化转换 |
| `int` / `Int` | `I` | `jint` | `(I)J` | 32 位值不要假设等于 C 的 `int` 宽度 |
| `long` / `Long` | `J` | `jlong` | `(J)J` | 64 位值用 `jlong`/`int64_t` |
| `float` / `Float` | `F` | `jfloat` | `(F)F` | 对齐和 NaN 规则按 IEEE-754 |
| `double` / `Double` | `D` | `jdouble` | `(D)D` | 不要在 JNI 边界无说明地降精度 |
| `String` | `Ljava/lang/String;` | `jstring` | `(Ljava/lang/String;)V` | 获取 UTF 字符后必须释放 |
| `ByteArray` / `byte[]` | `[B` | `jbyteArray` | `([B)I` | `Get*Elements` 与 `Release*Elements` 成对 |
| `IntArray` / `int[]` | `[I` | `jintArray` | `([II)[I` | 长度以 `GetArrayLength` 为准 |
| 自定义对象 | `Lcom/example/Foo;` | `jobject` | `(Lcom/example/Foo;)Z` | `FindClass` 失败先检查挂起异常 |
| 二维数组 | `[[I` | `jobject`/`jobjectArray` | `([[I)V` | 每一维都可以是独立对象 |

- 三大引用表要按生命周期而不是“看起来能不能用”来选。 Local 引用默认只在当前 native 调用内可靠；Global 引用跨线程、跨调用有效，但必须显式 `DeleteGlobalRef`；WeakGlobal 引用不阻止 GC，使用前必须提升成 Local/Global 并检查空值。
- 表里的“自动”仅指常规 native 调用边界，循环体、helper 深调用、线程和 `PushLocalFrame` 场景仍要主动治理。

| 引用类型 | 创建 / 释放 | 有效范围 | 何时用 | 常见错误 |
| --- | --- | --- | --- | --- |
| Local 引用 | JNI 返回值隐式创建；`NewLocalRef` 可复制；`DeleteLocalRef` 可提前释放 | 当前线程当前调用/局部帧 | 临时对象、一次调用内的 class/string/array | 循环里不删、跨线程保存、`PopLocalFrame` 后继续使用 |
| Global 引用 | `NewGlobalRef` / `DeleteGlobalRef` | 跨线程、跨调用，直到显式删除或 VM 结束 | 缓存 `jclass`、监听器对象、长期配置 | 忘记释放导致对象泄漏；误以为 GC 自动清理 |
| WeakGlobal 引用 | `NewWeakGlobalRef` / `DeleteWeakGlobalRef` | 可跨调用，但对象可被 GC 回收 | 只观察、不阻止回收的缓存 | 不检查空值就直接解引用；把弱引用当强引用 |

CMake、ABI 和发布参数要放在同一张发布检查表里。`abiFilters` 解决“打哪些 ABI”，`STL` 解决运行库所有权，`visibility` 与 `version script` 解决“导出什么”，`16 KB` 解决 ELF 装载对齐；它们不是可以互相替代的开关。

| 位置 | 关键选项 / 参数 | 作用 | 常见误判 |
| --- | --- | --- | --- |
| Gradle `defaultConfig.ndk` | `abiFilters += listOf("arm64-v8a", "armeabi-v7a", "x86_64")` | 控制打包 ABI 集合 | 以为过滤了构建目录中的库就自动清理旧 `.so` |
| CMake NDK 工具链 | `ANDROID_STL=c++_shared` 或 `c++_static` | 选择 libc++ 运行库模型 | 多个 `.so` 各带静态 STL 却跨界传 C++ 对象 |
| CMake 编译 | `-fvisibility=hidden`、`CXX_VISIBILITY_PRESET hidden`、`VISIBILITY_INLINES_HIDDEN YES` | 默认隐藏内部符号，减少 ABI 暴露 | 忘记给 `JNI_OnLoad` 或静态注册入口保留导出 |
| 链接器 | `-Wl,--version-script=${CMAKE_CURRENT_SOURCE_DIR}/exports.map`、`-Wl,--gc-sections` | 明确动态符号白名单、裁掉未用段 | version script 只写 `JNI_OnLoad` 却仍用静态注册 |
| 页对齐 | `-Wl,-z,max-page-size=16384`、检查 `LOAD` 列 | 让 `PT_LOAD` 的 p_align 兼容 16 KB 页 | 只看 NDK 版本或只查 Gradle 配置，不查最终 `.so` |
| 加固 | `-fstack-protector-strong`、`-Wl,-z,relro,-z,now`、`-D_FORTIFY_SOURCE=2` | 栈保护、立即绑定、加强 libc 边界检查 | 启用优化和加固后不回归性能、不保留符号文件 |
| 调试符号 | 发布前保存 unstripped `.so`、构建号、ABI、Git 提交 | 让 tombstone 能还原函数与行号 | 只归档应用包，崩溃后才找同版本符号 |
| 打包开关 | `extractNativeLibs`、`useLegacyPackaging` 与 AGP 版本联查 | 决定库从 APK 直接映射还是解压后加载 | 用未对齐的压缩库绕过检查或以为 `Split APK` 解决对齐 |

- 最后，安全加固的底线是“保护自有应用、验证自有构建、方便审计和更新”。 `CFI`、`PAC`、`BTI`、`MTE`、`Stack Canary`、`RELRO`、`FORTIFY_SOURCE` 属于降低内存破坏与控流风险的机制，不能替代输入校验、权限最小化、密钥管理、服务端鉴权和服务端风控。
- `JNI obfuscation`、`so 加固`、`anti-debug` 与 `Frida` 检测只能用于自有 App 的合法防御与测试，不能用来规避第三方授权、DRM、隐私保护或安全审计。

### 附录 B JNI/NDK 高频自测 12 问

**一句话：JNIEnv 属于线程；跨线程要重新获取，对象则用全局引用传递。**

<details>
<summary>1. 为什么 JNIEnv* 不能缓存到全局变量再给另一个线程用？</summary>
JNIEnv* 是线程相关入口表，不是跨线程共享句柄。每个 Java 线程有自己的 JNIEnv；native 线程要先用 JavaVM 调 AttachCurrentThread 取得当前线程的 JNIEnv，结束时 DetachCurrentThread。跨线程传递的是 jobject/global ref 或你自己的 C/C++ 数据，不是 JNIEnv。
</details>

<details>
<summary>2. FindClass 在后台 native 线程为什么可能失败？</summary>
FindClass 需要当前线程可见的 class loader/调用上下文。后台线程可能没有应用 class loader，尤其由 pthread/std::thread 创建时。应在 JVM 线程启动或 Java 入口把 jclass 缓存为 global ref，或者拦截 Java 调用上下文；失败后先 ExceptionCheck/ExceptionClear，不要继续传入空 jclass。
</details>

<details>
<summary>3. 调用 Java 方法后为什么必须检查 ExceptionCheck？</summary>
JNI 抛异常后不会像 C++ 异常那样自动跳过后续 C++ 代码。挂起的 Java 异常下继续调用普通 JNI 函数可能触发未定义行为或 abort。每条可能抛异常的 JNI 调用后检查；需要继续时先处理或 Clear，不能把空返回值当作普通结果。
</details>

<details>
<summary>4. GetStringUTFChars 与 GetStringUTFRegion 应该怎样取舍？</summary>
前者可能分配并钉住/转换字符串，要 ReleaseStringUTFChars；后者把 UTF-16 区域复制到调用方提供的缓冲区，不需要 release，适合已知长度的小段文本。两者都不等于把 JNI 的 Modified UTF-8 当普通 UTF-8；需要标准 UTF-8 时明确做编码转换并检查替换字符。
</details>

<details>
<summary>5. GetPrimitiveArrayCritical 为什么不能包住耗时逻辑？</summary>
Critical 区域可能阻止 GC、阻塞其他线程或让内存映射暂时不可重入。只做极短的复制/变换，不在区域内调用其他 JNI、阻塞、分配 Java 对象或抛出未处理异常；每条返回路径都保证 ReleasePrimitiveArrayCritical，且不要缓存区域指针。
</details>

<details>
<summary>6. NewDirectByteBuffer 传出的内存由谁释放？</summary>
要看谁分配、谁拥有。native 用 malloc/mmap 分配后交给 Java，必须约定 owner、容量、生命周期和 Cleaner/registry 释放路径；Java GC 只能回收 ByteBuffer 对象，不会替你 free 任意外部地址。关闭句柄后要拒绝再次访问，避免 UAF。
</details>

<details>
<summary>7. 循环创建 Local 引用一定会溢出吗？</summary>
普通 native 调用的 local 引用通常随调用返回回收，但 JNI 实现的临时容量有限，循环里创建大量 jstring/jobject 且不返回时，可能在调用结束前先溢出。循环内 DeleteLocalRef 或每批 PushLocalFrame/PopLocalFrame，并通过 CheckJNI 和引用计数测试验证。
</details>

<details>
<summary>8. 多 .so 为什么常选 libc++_shared？</summary>
同一进程内多个库共享一套 libc++ 运行库，避免各自静态携带 STL 导致 new/delete、异常类型、RTTI 和静态初始化各有一份。libc++_static 适合自包含单库或明确隔离的边界，但跨 `.so` 传 C++ 对象风险高；最终仍要看打包、符号和崩溃回归。
</details>

<details>
<summary>9. 怎样证明一个 .so 支持 16 KB 页？</summary>
用对应 NDK 的 `llvm-readelf -lW` 查每个 `LOAD` 行的 p_align，不能只看构建日志。`0x4000` 满足对齐要求；`0x1000` 需要改链接参数/依赖并重新构建。再检查 `DT_NEEDED` 依赖、APK 打包方式和 Android 15/16 设备/模拟器实测。
</details>

<details>
<summary>10. ASan、HWASan、TSan、UBSan 能一起开吗？</summary>
通常不能把互相改变运行时和内存模型的 sanitizer 任意叠加。按缺陷类型分别建构建变体，使用匹配的 wrap.sh/设备/API 支持，记录版本和退出码；HWASan 依赖硬件/ABI 支持，TSan 的线程模型与性能代价也不同。发布构建不携带调试 sanitizer。
</details>

<details>
<summary>11. 线上 tombstone 只有地址，没有符号怎么办？</summary>
归档每个发布版本的 unstripped.so、ABI、Build ID 和构建号，用 ndk-stack/llvm-symbolizer 在同一符号文件上符号化。stripped 库只保留装载所需信息；拿错版本或错 ABI 会把地址映到错误行。缺失符号时先补齐制品归档链，而不是猜崩溃函数。
</details>

<details>
<summary>12. anti-debug、Frida 检测和 so 加固的合法边界是什么？</summary>
只对自有应用、自有测试包和获授权的安全审计使用：目标是发现调试器、注入、篡改和完整性异常，并把结果交给服务端风控、告警或安全更新。不得开发外挂、绕过 DRM/许可、窃取他人数据或攻击第三方 App；检测失败也要有降级、隐私、可访问性和售后策略，不能把用户锁死。
</details>

### 附录 C 可直接复用的三套工业模板

以下模板是起点，不是“粘贴即验收”。把包名、方法表、版本脚本、ABI、许可证和测试数据换成项目真实值；所有错误路径都要有明确返回值与日志，所有 native 资源都要有 owner。

#### C-1 安全动态注册、RAII 与 ExceptionCheck C++20 骨架

```cpp
#include <jni.h>
#include <android/log.h>
#include <cstdint>

namespace {
constexpr char kTag[] = "JniTemplate";
jclass g_bridge = nullptr;

struct LocalRef {
    JNIEnv* env{};
    jobject ref{};
    LocalRef(JNIEnv* e, jobject r) : env(e), ref(r) {}
    ~LocalRef() {
        if (env && ref) env->DeleteLocalRef(ref);
    }
    LocalRef(const LocalRef&) = delete;
    LocalRef& operator=(const LocalRef&) = delete;
};

jboolean JNICALL native_is_positive(JNIEnv* env, jobject, jint value) {
    if (value < 0) {
        jclass ex = env->FindClass("java/lang/IllegalArgumentException");
        LocalRef guard(env, ex);
        if (ex) env->ThrowNew(ex, "value must be >= 0");
        return JNI_FALSE;
    }
    return value > 0 ? JNI_TRUE : JNI_FALSE;
}

const JNINativeMethod kMethods[] = {
    {const_cast<char*>("isPositive"), const_cast<char*>("(I)Z"),
     reinterpret_cast<void*>(&native_is_positive)},
};
}  // namespace

extern "C" JNIEXPORT jint JNICALL JNI_OnLoad(JavaVM* vm, void*) {
    JNIEnv* env = nullptr;
    if (vm->GetEnv(reinterpret_cast<void**>(&env), JNI_VERSION_1_6) != JNI_OK) {
        return JNI_ERR;
    }
    jclass local = env->FindClass("com/example/jnitemplate/NativeBridge");
    LocalRef guard(env, local);
    if (!local || env->ExceptionCheck()) {
        env->ExceptionDescribe();
        env->ExceptionClear();
        return JNI_ERR;
    }
    g_bridge = static_cast<jclass>(env->NewGlobalRef(local));
    if (!g_bridge) return JNI_ERR;
    if (env->RegisterNatives(g_bridge, kMethods,
                             static_cast<jint>(sizeof(kMethods) / sizeof(kMethods[0]))) != JNI_OK
        || env->ExceptionCheck()) {
        env->ExceptionClear();
        env->DeleteGlobalRef(g_bridge);
        g_bridge = nullptr;
        return JNI_ERR;
    }
    __android_log_print(ANDROID_LOG_INFO, kTag, "JNI_OnLoad registered %zu methods",
                        sizeof(kMethods) / sizeof(kMethods[0]));
    return JNI_VERSION_1_6;
}

extern "C" JNIEXPORT void JNICALL JNI_OnUnload(JavaVM* vm, void*) {
    JNIEnv* env = nullptr;
    if (vm->GetEnv(reinterpret_cast<void**>(&env), JNI_VERSION_1_6) == JNI_OK && env && g_bridge) {
        env->DeleteGlobalRef(g_bridge);
    }
    g_bridge = nullptr;
}
```


这段骨架故意把类缓存、局部引用清理和 `ExceptionCheck` 放在一个最小可审阅路径里。真正项目还应在 `JNI_OnUnload` 停止后台线程、释放全局引用和注册表；对 `RegisterNatives` 失败做分项日志，避免把“加载成功但方法未注册”带到运行期。

#### C-2 含 16 KB 对齐、hidden 与 version script 的 `CMakeLists.txt`

```cmake
cmake_minimum_required(VERSION 3.22)
project(jni_template LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_library(jni_template SHARED src/native_bridge.cpp)
target_compile_features(jni_template PRIVATE cxx_std_20)
target_compile_options(jni_template PRIVATE
    -Wall -Wextra -Werror=return-type
    -fvisibility=hidden -ffunction-sections -fdata-sections
    -fstack-protector-strong
    -D_FORTIFY_SOURCE=2
    -O2)
target_link_options(jni_template PRIVATE
    -Wl,-z,relro,-z,now
    -Wl,-z,max-page-size=16384
    -Wl,--version-script=${CMAKE_CURRENT_SOURCE_DIR}/exports.map
    -Wl,--gc-sections)
set_target_properties(jni_template PROPERTIES
    CXX_VISIBILITY_PRESET hidden
    VISIBILITY_INLINES_HIDDEN YES)

find_library(log-lib log REQUIRED)
target_link_libraries(jni_template PRIVATE android ${log-lib})
```


- `exports.map` 的最小动态注册白名单可以写成 `{ global: JNI_OnLoad; local: *; };`。 如果还使用 `Java_com_example_*` 静态注册，必须把这些精确入口加入 global 列表；不要把 `local:*` 误配成“所有函数都隐藏”，否则注册会失败。
- 最终以 `llvm-readelf -lW` 和 `--dyn-syms` 检查产物，不能以 CMake 选项存在作为证据。

#### C-3 `llvm-readelf` 批量校验 `.so` 的 16 KB 页对齐

```bash
#!/usr/bin/env bash
set -euo pipefail

: "${ANDROID_NDK_HOME:?请先设置 ANDROID_NDK_HOME}"
READELF="$ANDROID_NDK_HOME/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-readelf"
test -x "$READELF" || { echo "missing: $READELF"; exit 2; }

status=0
for so in "$@"; do
    test -f "$so" || { echo "MISSING $so"; status=1; continue; }
    bad=0
    while read -r align; do
        hex=${align#0x}
        value=$((16#$hex))
        if (( value < 0x4000 )); then
            echo "FAIL $so LOAD align=$align (<0x4000)"
            bad=1
            status=1
        else
            echo "PASS $so LOAD align=$align"
        fi
    done < <("$READELF" -lW "$so" | awk '$1 == "LOAD" { print $NF }')
    if (( bad == 0 )) && ! "$READELF" -lW "$so" | awk '$1 == "LOAD" { found=1 } END { exit !found }'; then
        echo "FAIL $so: no LOAD segment detected"
        status=1
    fi
done
exit "$status"
```


脚本中的阈值是 `0x4000`，并逐条检查每个 `LOAD` 段；它不替代 `zipalign`、APK/App Bundle 打包检查、依赖库检查和真机回归。CI 中建议同时保存命令输出、`.so` 的 SHA-256、ABI、NDK 版本和构建号，回归失败时才能定位究竟是哪个输入变了。

## 实战要点与随身工具箱

### 一、常见失误复盘：崩溃现场十分钟止血顺序

- 先把“现象”写成可复现事实：ABI、设备/系统版本、App 版本、是否 `extractNativeLibs`、是否带 sanitizer、触发输入和最小化步骤。
- 然后按固定顺序隔离：1）从 tombstone 取信号、线程、库名、偏移和 Build ID；2）用同版本 unstripped `.so` 做 `ndk-stack`/`llvm-symbolizer`，确认是第一现场还是二次崩溃；3）打开 CheckJNI 与 `libc++_shared` 约束，先排除引用溢出、挂起异常、跨线程 `JNIEnv`；4）用 ASan/HWASan（设备支持时）或 `MALLOC_CHECK_` 之外的工具复现 UAF/越界，TSan 单独查竞态；5）修复后用同一输入、同一边界、同一 ABI 重跑并归档。

不要只“加一个 try/catch”，JNI 的 Java 异常不会替你在 C++ 自动返回，C++ 异常也不应跨越 JNI 边界。

### 二、一招验真：JNI 性能四本账

- 第一本是**跨界账**：一次 native 调用能否传整块数据，而不是在 Kotlin 循环里逐像素调用；第二本是**查找账**：`FindClass`、`GetFieldID`、`GetMethodID`、`GetStaticMethodID` 是否在热路径里反复查找；第三本是**拷贝账**：`GetByteArrayElements`、`GetStringUTFChars`、`DirectByteBuffer`、`mmap` 哪一层发生了复制或锁页；第四本是**同步账**：锁、原子操作、线程 attach、回调 Java 是否让主线程等待。

优化前先保存 baseline 的 CPU、wall time、内存峰值、帧时间和电量，再用 Simpleperf/Perfetto 验证瓶颈。NEON 加速只占其中一格，若瓶颈是跨界或锁，向量化只会让错误更快发生。

### 三、上线前 16 KB 与 ABI 发布清单

- 先固定 ABI 矩阵与 Gradle `abiFilters`，清理陈旧 native 产物后从干净目录构建。
- 逐个检查最终 APK/AAB 中的 `.so`：`llvm-readelf -lW` 的每个 `LOAD` 对齐是否为 `0x4000`，`DT_NEEDED` 是否都能在目标设备找到，`libc++_shared` 是否只带一份且由一致的工具链生成，version script 是否只暴露白名单入口。

- 保留每个 ABI 的 unstripped 符号、`Build ID`、SHA-256、NDK/CMake/AGP 版本、许可证和 SBOM；在 Android 15/16 16 KB 设备或模拟器上做启动、相机、媒体、长稳和崩溃回归。 最后用 strip 后的发布包复测，确认“验证的是实际发布物”，不是另一份调试产物。

### 四、随身工具箱与交付记录

- 随身命令只负责取证和复现：`llvm-readelf -lW` 看段对齐，`llvm-readelf --dyn-syms` 看导出符号，`llvm-nm`/`llvm-objdump` 看符号与反汇编，`ndk-stack -sym`/`llvm-symbolizer` 还原地址，`adb shell cmd package` 与设备日志确认安装/加载路径，`simpleperf` 与 `perfetto` 记录时间线。

交付记录至少写：输入版本、ABI、NDK 版本、是否 sanitizer、结果摘要、失败样本、修复提交、回归证据和未验证边界。工具箱的目标不是把“看起来能跑”包装成结论，而是让同事在干净机器上按记录重放同一结果；如果无法重放，结论只能写成待验证风险。



### 附：JNI / NDK 跨界调用与 16 KB 产物核验链路图

```text
Kotlin / Java 层 ──(批量 Buffer / 避免循环高频跨界)──▶ JNI 桥接层（缓存 jmethodID/jfieldID）
                                                        │
                                                        ▼
                                            C/C++ Native (.so 动态库)
                                                        │
                                                        ▼
                  打包门禁：abiFilters 锁定 → llvm-readelf -lW 校验 16 KB 段对齐 → APK/AAB 交付
```



### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`JNI`** | Java Native Interface | 让 Java/Kotlin 与 C/C++ 原生库互相调用的桥梁 |
| **`NDK`** | Native Development Kit | 在 Android 里编译 C/C++ 原生库的工具包 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`APK`** | Android Package | Android 应用安装包（`.apk`） |
| **`UTF-8`** | Unicode Transformation Format 8-bit | 全球通用文字编码，保存文本和代码默认选它防中文乱码 |
| **`GC`** | Garbage Collection | 垃圾回收：自动清理无用内存，太频繁会卡顿 |
| **`JVM`** | Java Virtual Machine | Java 虚拟机：把字节码翻译给不同系统运行 |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`AOSP`** | Android Open Source Project | 谷歌开源的 Android 底层源码 |
| **`ELF`** | Executable and Linkable Format | Linux / Android 可执行程序与 `.so` 动态库格式 |
| **`SELinux`** | Security-Enhanced Linux | Linux/Android 强制访问控制安全护栏 |
| **`HAL`** | Hardware Abstraction Layer | 硬件抽象层：屏蔽芯片差异给上层统一接口 |
| **`SHA-256`** | Secure Hash Algorithm 256-bit | 安全哈希指纹算法，核对安装包是否被篡改 |
| **`AIDL`** | Android Interface Definition Language | Android 跨进程调用服务的接口定义语言 |


### 精通级毕业验收项目与交付标准（JNI 与 Android NDK 跨语言原生开发：Java/Kotlin ↔ C/C++（40 课 + 3 附录））

- **综合实战任务**：产出一条底层到上层的调试取证记录（编译产物、日志/抓包、权限策略与兼容性核验）。核心检验术语：`JNI`、`NDK`、`API`、`APK`。
- **安全与边界红线**：涉及刷机与车载系统务必在测试台架操作，严禁影响实车行车安全。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 换版本或异常断连时能凭日志证据迅速定位属于哪一层责任 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 跳层盲改源码碰运气，破坏 CTS/VTS 或安全启动边界 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |

## 专题精修：JNI / Android NDK的关键判据与可复现验收

### 现行基线

- 以当前稳定 JDK、Android Gradle Plugin 与 NDK 兼容表锁定工具链；原生模块用 CMake/ndk-build 明确 ABI，目标 Android 15 时核对 16KB page size 的对齐与依赖库兼容。

### 版本与高风险纠偏

- Ubuntu 包管理使用 apt，不要在 Ubuntu 安装 RedHat 的 yum；NDK 只装 Android SDK Manager 中的官方版本。
- JNIEnv 不能跨线程直接缓存；工作线程经 JavaVM->AttachCurrentThread 获取，退出时对称 DetachCurrentThread。
- 局部引用在 native 返回时释放，长循环创建的大对象要局部 DeleteLocalRef；长期持有对象用 NewGlobalRef 并成对 DeleteGlobalRef。
- Android 15 及新设备按官方要求验证 16KB 页对齐；不能只改一个 CMake flag 就宣称兼容，需检查所有 .so 与依赖。
- 异常不能穿过 JNI 边界任意传播；检查 ExceptionCheck，异常时清理引用并返回安全值。

### 易混概念对照

| 易混概念 A | 易混概念 B | 核心区别 | 实战取舍 |
| :--- | :--- | :--- | :--- |
| 局部引用 | 全局引用 | LocalRef 只在当前 native 调用/线程上下文有效 | 需要跨调用/跨线程长期保存时新建 GlobalRef 并成对释放。 |
| 静态注册 | 动态注册 | 静态注册依赖导出符号命名 | 动态注册由 JNI_OnLoad/RegisterNatives 显式绑定，便于控制符号与混淆边界。 |
| AttachCurrentThread | 直接使用缓存的 JNIEnv | 每个线程的 JNIEnv 不同，原生线程必须 Attach 后取得 | 缓存主线程 JNIEnv 到工作线程是未定义行为。 |
| 16KB 对齐 | 普通 4KB 对齐 | 新设备可能要求 16KB | 只改某个库仍会被另一个未对齐依赖破坏，必须逐个检查 ELF LOAD segment。 |
| CMake | ndk-build | CMake 是 Android 官方常见原生构建入口 | ndk-build 兼容旧项目，但不应混用生成流程。 |

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| JNI | Java Native Interface | Java/Kotlin 调用本地代码的接口 |
| NDK | Native Development Kit | Android 本地 C/C++ 工具链 |
| ABI | Application Binary Interface | CPU/调用约定的二进制接口 |
| JNIEnv | JNI Environment Pointer | 线程相关的 JNI 函数表 |
| CMake | Cross-platform Make | NDK 工程常见原生构建器 |
| 16 KB Page | 16 KB Memory Page Size | Android 15 新设备可要求的内存页对齐 |

### 最小验证命令

```bash
java -version
# 预期：输出 JDK LTS 版本
gradlew.bat externalNativeBuildDebug
# 预期：CMake/NDK 编译成功并生成各 ABI .so
gradlew.bat assembleDebug
# 预期：APK 打包成功且 lib/<abi>/ 下包含 .so
llvm-readelf -l app/build/intermediates/.../libxxx.so
# 预期：LOAD 段对齐显示 0x4000 或符合目标要求（16KB）
```

### 操作顺序与通过证据

1. **核对 NDK 与构建器**：在 Android Studio SDK Manager 安装与 AGP 兼容的 NDK/CMake，检查 JDK 与 Gradle。 通过证据：`gradlew.bat -v` 与 SDK Manager 中的版本一致，CMake 可执行。
2. **建立静态/动态注册样例**：声明一个 native 方法，先在 Java 侧加载 .so 并调用；再用 JNI_OnLoad 动态注册并记录签名。 通过证据：两种方式均能返回预期值；错误签名时有明确日志/异常。
3. **验证线程和引用**：创建原生线程 AttachCurrentThread，循环创建/释放引用，返回后 DetachCurrentThread；检查日志与泄漏工具。 通过证据：线程正常退出，未出现 JNI DETECTED ERROR 或引用表溢出。
4. **检查 16KB 与打包**：编译 arm64-v8a 等目标，运行 readelf 检查所有 .so 的 LOAD 对齐，并安装到模拟器/自有设备。 通过证据：对齐符合目标要求，APK 内 .so 齐全，应用可启动。

### 工具链选择

| 工具链 | 验证动作 | 通过证据 |
| :--- | :--- | :--- |
| Android Studio + SDK Manager | SDK Tools 中 NDK/CMake 版本 | 版本与 AGP 兼容 |
| CMake + Ninja | `gradlew.bat externalNativeBuildDebug` | Native build 成功生成 .so |
| LLVM readelf/nm | `llvm-readelf -l` / `llvm-nm` | 可查看 LOAD 对齐和导出符号 |
| Ubuntu 构建容器/CI | `apt --version`；不要用 yum | 能安装 NDK 依赖与官方交叉工具链 |

### 结构、内存与执行链图解

#### Java/Kotlin 到 JNI 桥接

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Java/Kotlin 到 JNI 桥接                                                        │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Java/Kotlin 声明 native 方法                                            │
│                                       ▼                                        │
│ [处理] System.loadLibrary 加载 .so                                             │
│                                       ▼                                        │
│ [处理] JNI 符号查找与动态注册                                                  │
│                                       ▼                                        │
│ [输出] JNIEnv 调用 native 实现并返回                                           │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 静态注册

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 静态注册                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Java 类/方法名与签名                                                    │
│                                       ▼                                        │
│ [处理] JNIEXPORT 导出 JNIEXPORT                                                │
│                                       ▼                                        │
│ [处理] JNIEXPORT 依赖符号命名规则                                              │
│                                       ▼                                        │
│ [输出] 匹配失败时 JNI_OnLoad/日志核对                                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 动态 RegisterNatives

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 动态 RegisterNatives                                                           │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] JNINativeMethod 方法表                                                  │
│                                       ▼                                        │
│ [处理] JNI_OnLoad 获取 JNIEnv                                                  │
│                                       ▼                                        │
│ [处理] FindClass 并 RegisterNatives                                            │
│                                       ▼                                        │
│ [输出] 返回 JNI_VERSION_1_6 或约定版本                                         │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 局部/全局引用生命周期

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 局部/全局引用生命周期                                                          │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] native 调用创建 LocalRef                                                │
│                                       ▼                                        │
│ [处理] 函数返回 JNI 自动释放 LocalRef                                          │
│                                       ▼                                        │
│ [处理] 全局缓存用 NewGlobalRef                                                 │
│                                       ▼                                        │
│ [输出] 退出/卸载时 DeleteGlobalRef                                             │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 线程 Attach/Detach

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 线程 Attach/Detach                                                             │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] JavaVM->AttachCurrentThread                                             │
│                                       ▼                                        │
│ [处理] 线程本地 JNIEnv                                                         │
│                                       ▼                                        │
│ [处理] 执行 JNI 调用                                                           │
│                                       ▼                                        │
│ [输出] Attach 过的线程 DetachCurrentThread                                     │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### JNI 异常与资源清理

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ JNI 异常与资源清理                                                             │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 调用 Java 方法后 ExceptionCheck                                         │
│                                       ▼                                        │
│ [处理] 异常分支释放局部/全局引用                                               │
│                                       ▼                                        │
│ [处理] 返回默认值或把异常留给 Java                                             │
│                                       ▼                                        │
│ [输出] 日志记录类名/方法名                                                     │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### CMake/NDK 构建

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ CMake/NDK 构建                                                                 │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] CMakeLists 配置 target 与 ABI                                           │
│                                       ▼                                        │
│ [处理] NDK 交叉编译器生成 .so                                                  │
│                                       ▼                                        │
│ [处理] Gradle 打包到 APK                                                       │
│                                       ▼                                        │
│ [输出] 符号/对齐/依赖检查                                                      │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 16KB 页对齐发布检查

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 16KB 页对齐发布检查                                                            │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 确认目标页大小要求                                                      │
│                                       ▼                                        │
│ [处理] 链接器/ELF 对齐设置                                                     │
│                                       ▼                                        │
│ [处理] 检查每个 .so 的 PT_LOAD alignment                                       │
│                                       ▼                                        │
│ [输出] 真机安装与运行验证                                                      │
└────────────────────────────────────────────────────────────────────────────────┘
```

### 可运行案例：动态注册与线程 Attach 检查

```text
static jint add(JNIEnv* env, jobject, jint a, jint b) {
    return a + b;
}

static const JNINativeMethod methods[] = {
    {"add", "(II)I", (void*) add}
};

JNIEXPORT jint JNICALL JNI_OnLoad(JavaVM* vm, void*) {
    JNIEnv* env = nullptr;
    if (vm->GetEnv(reinterpret_cast<void**>(&env), JNI_VERSION_1_6) != JNI_OK) return JNI_ERR;
    jclass cls = env->FindClass("com/example/NativeBridge");
    if (!cls) return JNI_ERR;
    if (env->RegisterNatives(cls, methods, 1) != 0) return JNI_ERR;
    return JNI_VERSION_1_6;
}
```

**预期结果**：Java/Kotlin 的 NativeBridge.add(2,3) 返回 5；JNI_OnLoad 成功注册方法，日志无 UnsatisfiedLinkError。另建原生线程时应 AttachCurrentThread，完成后 DetachCurrentThread。

### 真实报错与修复

- **JNI ERROR (app bug): accessed stale Local Reference**：不要跨 native 调用保存 LocalRef；需要持有时 NewGlobalRef，并在专用清理路径 DeleteGlobalRef。
- **JNI DETECTED ERROR IN APPLICATION: thread ... not attached**：原生线程先 AttachCurrentThread 获取 JNIEnv，退出 Detach；不要在子线程复用主线程 JNIEnv。
- **java.lang.UnsatisfiedLinkError: No implementation found for ...**：核对 `System.loadLibrary` 名称、ABI、JNIEXPORT 符号或 RegisterNatives 签名，解压 APK 检查 .so。
- **Relocation overflow / LOAD segment alignment 0x1000**：检查目标 16KB 页要求、链接器参数与所有依赖 .so；用 readelf 逐个核对，不要只看主库。

### 老工程师的边界提醒

- 把 Java 调用、JNI 符号、线程 Attach、引用生命周期、异常检查和 CMake 打包画成一条链，任何一段断开都会出现 UnsatisfiedLinkError 或崩溃。
- LocalRef 不是永久句柄；跨调用持有必须 NewGlobalRef，并安排 DeleteGlobalRef。
- JNIEnv 是线程相关的；JavaVM 可跨线程保存，但 JNIEnv 必须 Attach 后获取。
- 16KB 页对齐需要检查 APK 中每个原生库及其依赖，不只看自己的 target。

> [!WARNING]
> **安全与合规边界**：只构建和调试自有/授权应用；原生代码启用 ASan/UBSan 做自有样例检查，禁止向生产设备注入或 Hook 未授权进程。API Key/签名密钥不得写入 .so 或日志；16KB 兼容性以官方工具和目标真机验证为准。
