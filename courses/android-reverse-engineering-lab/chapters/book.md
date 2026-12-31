# Android App 逆向实战实验课：从 APK 解剖到 Frida 动态分析


> [!WARNING]
> 全部实验对象仅限三类：**本人编写的演示 App**、**本人公司拥有源码与授权的 App**、**明确开源许可的 App**。严禁分析未授权第三方商业 App、绕过付费/DRM 授权或制作外挂。所有未知样本仅可在**断网、禁用共享、已拍快照的隔离虚拟机/模拟器**内处理。

> **主流开发与分析工具**：Android Studio（AVD / SDK Build-Tools / APK Analyzer）、`jadx`、`apktool`、`frida-tools`、`mitmproxy` + VS Code（编写 Frida JS 与 Python 辅助脚本）。下载官方开源工具后先校验 Releases 公布的 `SHA256`（参数与版本特性以官方最新文档为准）。

## 阶段一：零基础先把一个 APK 拆开（第 1–6 课）

### 第 1 课 逆向一个 App 到底在看什么？先把 3 个问题写在纸上 `【零基础必修】`

打开 jadx 漫无目的地翻几万行混淆代码极易迷失方向。每次分析自有或授权 APK，只需按顺序回答 3 个核心问题：

| 核心问题 | 要找的答案 | 首选分析手段 | 对应章节 |
| :--- | :--- | :--- | :--- |
| 1. 怎么打包的？ | 原生 Java/Kotlin、Flutter、RN、Unity 还是加壳 | `unzip -l`、文件魔数、`lib/` 目录与 `apkid` | 第 3、13 课 |
| 2. 关键东西放哪？ | 配置地址、硬编码风险、权限暴露、Java 还是 `.so` 层 | `aapt2`、`jadx` 全局搜索与 XREF | 第 4、5、11 课 |
| 3. 怎么跑起来的？ | 入口 Activity、实际参数构造、运行时返回分支 | `adb logcat`、Frida 动态 Hook、抓包复核 | 第 14–20 课 |

```text
标准授权分析工作流（静动结合，每步留产物）
APK 到手（先算 sha256sum 留指纹）
 ├─ 1. 摸底：file / unzip -l / aapt2 dump badging     → 打包形态、包名、ABI、入口、权限
 ├─ 2. 静态：jadx / apktool / Manifest / strings      → 「功能 → 类 → 方法」定位草图
 ├─ 3. 动态：隔离 AVD 安装、adb logcat、Frida 打点      → 验证草图与真实入参/返回值
 └─ 4. 闭环：复核风险 → 编写 OWASP MASVS 修复建议      → 可复现审计报告
```

#### Android 逆向核心名词速查（仅限合法授权分析）

- **`APK`**：本质是 ZIP 压缩包，内含 `classes*.dex`、`AndroidManifest.xml`、`resources.arsc`、`res/`、`assets/`、`lib/<ABI>/*.so` 与 `META-INF/` 签名目录。
- **`DEX / Smali`**：ART/Dalvik 虚拟机字节码（`.dex`）及其可读可编文本表示（`.smali`）。
- **`JNI / .so`**：Java/Kotlin 调用 C/C++ 原生代码的桥接机制与共享库。
- **`DBI / Frida`**：动态二进制插桩框架，在自有测试进程运行时挂载 JS 脚本观测调用与数据。

### 第 2 课 零风险实验室：模拟器、快照与一张授权清单 `【零基础必修】`

| 组件 | 推荐方案 | 工程理由 |
| :--- | :--- | :--- |
| 分析宿主机 | 独立虚拟机（VMware/VirtualBox）+ 快照 `clean-base` | 与个人日常凭据隔离，异常一键回滚 |
| 测试 Android 环境 | Android Studio AVD（如 x86_64 Android 11/12 可调试镜像） | 便于使用 `adb root`、测试网络配置与 Frida |
| 真机（可选） | 闲置专用测试机（无个人微信/网银数据） | 验证真机 ARM64 ABI、硬件 Keystore 与性能 |

```bash
# 1. 记录样本 SHA256 与授权清单（笔记首页固定字段：对象名/来源/授权方式/目的/日期）
sha256sum demo.apk

# 2. 校验 Android Platform-Tools 与工具链版本
adb version
jadx --version
apktool --version
```

> [!TIP]
> 最佳实践是在 Android Studio 新建专用靶标工程，自行写入 `isVip`、`checkLicense()`、示例 AES/HMAC 封装与 `network_security_config.xml`，在有源码对照的前提下练透全流程。

### 第 3 课 第一刀：`unzip` 加目录解剖，30 秒判断打包形态 `【核心必学】`

```bash
# 先验证真实文件格式，不盲信 .apk 后缀
file demo.apk

# 列出 APK 内部结构骨架
unzip -l demo.apk | head -n 45
```

#### APK 标准目录结构与安全审计意义

| 条目 | 实际格式 | 作用 | 安全/审计看点 |
| :--- | :--- | :--- | :--- |
| `AndroidManifest.xml` | 二进制 XML（AXML） | 组件、权限、入口、导出属性 | `exported`、`debuggable`、`allowBackup` |
| `classes.dex`、`classes2.dex`… | DEX 字节码 | Java/Kotlin 业务逻辑 | 多 dex 说明代码量较大；极小且配可疑 so 提示加壳 |
| `resources.arsc` | 编译资源索引表 | 多语言文案、主题、ID 映射 | 明文提示语、URL、第三方 AppKey 高发地 |
| `res/` | 编译 XML 与图片 | 布局、图标、`network_security_config` | 核查是否错误放行明文 HTTP 或信任用户证书 |
| `assets/` | 原始未编译文件 | 离线 H5、模型、RN bundle、证书 | 检查是否内嵌私钥 `.p12`/`.jks` 或明文配置 |
| `lib/<ABI>/*.so` | ELF 共享库 | 原生 C/C++ 代码与 SDK | 核查 ABI、16KB 页对齐及 JNI 导出函数 |
| `META-INF/` | 签名文件（v1） | 旧版 JAR 签名摘要与证书 | 现代 APK 签名主体位于 v2/v3 签名块中 |

#### 主流跨端/打包形态指纹表

| 目录特征 | 识别形态 | 审计主战场 |
| :--- | :--- | :--- |
| `lib/*/libflutter.so` + `libapp.so` | Flutter（Dart AOT） | Dart 逻辑编译在 `libapp.so`（非 Java 层） |
| `assets/index.android.bundle` | React Native | Hermes 字节码或 JS Bundle |
| `lib/*/libil2cpp.so` + `global-metadata.dat` | Unity IL2CPP | C# 元数据与原生机器码 |
| `assets/www/index.html` | Cordova / Capacitor / H5 混合 | 重点审计 WebView `addJavascriptInterface` 与 JS |
| 极小 `classes.dex` + `libjiagu.so` / `libshell*.so` | 商业加固/壳 | 先确认自有或授权范围（见第 13 课） |

### 第 4 课 `AndroidManifest.xml`：二进制 XML 怎么读，一行命令看全组件 `【核心必学】`

```bash
# 1. 输出包名、版本号、启动入口、ABI、targetSdk 与权限列表
aapt2 dump badging demo.apk | head -n 40

# 2. 将二进制 AndroidManifest.xml 还原为可读结构树
aapt2 dump xmltree demo.apk --file AndroidManifest.xml | head -n 80

# 3. 仅导出权限清单
aapt2 dump permissions demo.apk
```

#### `AndroidManifest.xml` 高风险配置核查表（自有 App 发版必检）

| 属性 / 标签 | 风险值 | 潜在安全隐患 | 正确加固建议 |
| :--- | :--- | :--- | :--- |
| `android:debuggable` | `"true"` | 允许附加调试器与 `run-as` 读取私有目录 | Release 包必须为 `"false"`（默认） |
| `android:allowBackup` | `"true"` | 部分场景可备份导出应用私有数据 | 敏感应用设为 `"false"` 或配 `dataExtractionRules` |
| `android:usesCleartextTraffic` | `"true"` | 允许明文 HTTP，易受窃听与篡改 | 设为 `"false"`，仅必要调试域名在 debug 覆盖 |
| `android:exported` | `"true"` 且无 `permission` | 其他 App 可随意拉起 Activity/Service/Provider | 仅入口页等确需暴露项设 `true`，内部组件一律 `false` |
| `FileProvider` `<paths>` | 含 `<root-path>` | 过度共享文件范围导致路径越界泄露 | 严格限定子目录并设置最小 `grantUriPermissions` |
| `<meta-data>` | 敏感凭证值 | 硬编码私钥或高权限服务端 Key | 仅保留公开客户端标识，高权密钥移至服务端 |

### 第 5 课 jadx 上手：把 dex 变成能读的 Java，搜索比通读重要 100 倍 `【核心必学】`

```bash
# CLI 反编译输出源码便于在 VS Code 全局检索
jadx -d out_jadx --show-bad-code --deobf demo.apk
```

| `jadx` CLI 参数 | 作用 | 使用时机 |
| :--- | :--- | :--- |
| `-d <dir>` | 指定输出目录 | 批量离线存档并在 VS Code 中阅读 |
| `-r` | 跳过资源导出 | 仅关注 Java/Kotlin 代码以加速反编译 |
| `--show-bad-code` | 保留反编译失败方法体（不隐藏） | 定位异常控制流方法，防漏看关键逻辑 |
| `--deobf` | 自动对极短混淆名做可读重命名 | 处理开启基础 R8 混淆的包（配合 mapping 更准） |
| `--threads-count <N>` | 控制并发线程数 | 大包分析防内存吃满 |

GUI 高效四快捷键：`Ctrl+Shift+F`（全局搜代码/资源/字符串）、`右键 → Find Usages`（交叉引用 XREF）、`Ctrl+左键`（跳声明）、`N` / `右键 → Rename`（重命名混淆类/方法）。

> 自审提示：审计**你自己公司**的 Release 包时，优先向构建系统取回对应的 **`R8/ProGuard mapping.txt`**，可瞬间将混淆后的 `a.b.c()` 精准还原为原始类名与行号。

### 第 6 课 apktool 上手：反编译成 smali 加资源，还要能编回去 `【核心必学】`

```bash
# 解包 APK（默认同时解码资源与 smali）
apktool d demo.apk -o demo_src
# 仅需文本资源：apktool d -s demo.apk -o demo_res
# 仅需 smali 代码：apktool d -r demo.apk -o demo_smali

# 回编译（产物未签名，须走第 10 课对齐与签名）
apktool b demo_src -o demo_patched.apk
```

常见回编译报错排查表：

| 报错关键词 | 常见原因 | 修复方式 |
| :--- | :--- | :--- |
| `brut.androlib.AndrolibException: brut.common.BrutException` / aapt 资源报错 | 新版资源属性与旧版 `aapt` 不兼容 | 升级最新版 `apktool` 并尝试 `--use-aapt2` |
| `Invalid register` | 修改 smali 时使用超出 `.registers` 声明数量的寄存器 | 调大 `.registers` 或复用已有临时寄存器 |
| 仅改了代码却卡在资源编译 | 不必要地解码重编了 `res/` | 解包加 `-r` 保留原始编译资源 |

## 阶段二：读 smali、改一处、再装回去（第 7–13 课）

### 第 7 课 smali 十条指令速成：只看这十个就够读 80% 的代码 `【核心必学】`

#### Smali 类型描述符速查表（读方法签名的钥匙）

| 描述符 | Java/Kotlin 类型 | 说明 |
| :--- | :--- | :--- |
| `Z` / `B` / `S` / `C` | `boolean` / `byte` / `short` / `char` | 基本类型（注意 `Z` 是布尔不是 `B`） |
| `I` / `J` | `int` / `long` | **`J`（long）与 `D`（double）占 2 个连续寄存器！** |
| `F` / `D` | `float` / `double` | 浮点类型 |
| `V` | `void` | 无返回值 |
| `Ljava/lang/String;` | `String` | 引用类型以 `L` 开头、`/` 分隔、`;` 结尾 |
| `[I` / `[Ljava/lang/String;` | `int[]` / `String[]` | 前缀 `[` 代表数组维度 |

方法签名示例：`check(Ljava/lang/String;J)Z` 等价于 `boolean check(String a, long b)`。

常用指令族速查：

```smali
# 寄存器规则：v0..vN 局部变量，p0..pN 参数（实例方法 p0 = this；静态方法 p0 = 第 1 实参）
const/4 v0, 0x1                  # 4 位小整数常量（boolean true = 1, false = 0）
const-string v1, "hello"         # 字符串常量
invoke-virtual {p0, v1}, Lcom/example/Demo;->log(Ljava/lang/String;)V
invoke-static {v1}, Lcom/example/Util;->hash(Ljava/lang/String;)Ljava/lang/String;
move-result-object v2            # 接住上一条 invoke 的引用返回值（基本类型用 move-result）
iget-boolean v0, p0, Lcom/example/Demo;->vip:Z   # 读实例字段（静态字段用 sget/sput）
if-eqz v0, :cond_else            # 若 v0 == 0 跳 :cond_else（if-nez 为 != 0）
goto :goto_end                   # 无条件跳转
return v0                        # 返回基本类型（对象用 return-object，无返回用 return-void）
```

### 第 8 课 Java 一行对 smali 五行：把 `Toast` 拆开看 `【核心必学】`

```java
Toast.makeText(this, "欢迎回来", Toast.LENGTH_SHORT).show();
```

```smali
const/4 v0, 0x0
const-string v1, "欢迎回来"
invoke-static {p0, v1, v0}, Landroid/widget/Toast;->makeText(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast;
move-result-object v2
invoke-virtual {v2}, Landroid/widget/Toast;->show()V
```

#### 其他常见控制流对应 Smali 形态

- **`try { ... } catch (Exception e) { ... }`**：在方法体内通过 `:try_start_0` / `:try_end_0` 标签区间配合 `.catch Ljava/lang/Exception; {:try_start_0 .. :try_end_0} :catch_0` 声明。
- **匿名内部类 / Lambda 回调**：编译后生成 `MainActivity$1.smali` 或合成 `$$ExternalSyntheticLambda*` 类，定位按钮事件时注意顺着 `setOnClickListener` 的参数类型跳过去。
- **阅读主旋律**：找常量锚点 → 看 `invoke-*` 实参寄存器 → 看 `move-result*` 接收值 → 看紧随其后的 `if-*` 分支去向。

### 第 9 课 改一个开关：把 `if (isVip)` 改成恒真（自建演示 App） `【核心必学】`

仅在**本人编写并拥有源码著作权**的演示 App 中验证静态逻辑改动效果：

```java
public void onClick(View v) {
    if (isVip()) {
        toast("会员专享内容已解锁");
    } else {
        toast("请先开通会员");
    }
}
```

两种教学对比改法：
1. **改分支跳转**：找到 `if-eqz v0, :cond_else` 并注释或改为 `goto` 强制进入目标块。
2. **改方法返回值**：将 `isVip()Z` 方法体替换为 `const/4 v0, 0x1` 与 `return v0`。

> [!WARNING]
> 本实验严禁用于任何他人商业 App。对非授权应用执行反编译修改、重打包或破坏技术保护措施存在明确民事侵权与刑事合规风险。

### 第 10 课 重打包必须重签名：`zipalign` 加 `apksigner` 标准流程 `【核心必学】`

```bash
# 1. 生成本地测试签名密钥（仅限实验，严禁把私钥提交进 Git 仓库）
keytool -genkeypair -v -keystore my_debug.keystore -alias demo -keyalg RSA -keysize 2048 -validity 10000

# 2. 先对齐再签名！（-p 保障未压缩 .so 页对齐；注意现代 Android 15+ 关注 16KB 页对齐要求）
zipalign -p -f 4 demo_patched.apk demo_aligned.apk

# 3. 使用 apksigner 签名（自动适配 v1/v2/v3）
apksigner sign --ks my_debug.keystore --ks-key-alias demo --out demo_signed.apk demo_aligned.apk

# 4. 核验签名方案与证书摘要
apksigner verify --verbose --print-certs demo_signed.apk

# 5. 安装（若与设备旧包签名不同，需先 adb uninstall <pkg>）
adb install -r demo_signed.apk
```

#### Android APK 签名方案对比表

| 方案 | 覆盖范围 | 引入版本 | 安全与兼容说明 |
| :--- | :--- | :--- | :--- |
| `v1`（JAR） | 按 ZIP 条目单独摘要 | Android 1.0 | 曾受 Janus 漏洞影响，现代高 targetSdk 单独使用会被拒装 |
| `v2`（Full APK） | 整包二进制块哈希 | Android 7.0+ | 防 ZIP 结构篡改，`targetSdk ≥ 30` 强制要求至少 v2 |
| `v3` | 在 v2 基础上支持密钥轮转 | Android 9.0+ | 记录新旧证书链，便于长期演进 |
| `v4` | 独立 `.idsig` 增量签名 | Android 11+ | 加速 ADB 大包流式安装 |

**顺序铁律**：必须**先 `zipalign`，后 `apksigner sign`**；反序执行会破坏 v2/v3 整包哈希导致拒装。

### 第 11 课 资源与字符串：`resources.arsc` 是密钥的高发地 `【核心必学】`

```bash
# 1. 查看明文字符串资源与网络配置
cat demo_src/res/values/strings.xml | head -n 30
cat demo_src/res/xml/network_security_config.xml

# 2. 扫描 native 库中的明文 URL 与键名
strings -n 6 demo_src/lib/arm64-v8a/libnative.so | grep -Ei "http|key|token|secret"

# 3. 全局检索 jadx 输出代码中的 URL
grep -rn --include="*.java" -E "https?://[a-zA-Z0-9./_-]+" out_jadx | head -n 25
```

#### 误报甄别表：区分“正常公开客户端标识” vs “真正高危泄露密钥”

| 字符串示例 | 风险等级 | 判断依据 |
| :--- | :--- | :--- |
| `https://api.example.com/v1` | 低（公开端点） | 接口地址本身不是秘密，安全靠服务端鉴权 |
| 第三方统计/推送公开 `AppID` / Firebase 客户端配置 | 低–中 | 需核查是否绑定包名+签名 SHA1 白名单与限流规则 |
| 云服务 `AK/SK`、数据库密码、JWT（自带签名的电子通行证令牌） 对称签名私钥、支付商户私钥 | **严重** | 绝不可出现在客户端 APK/SO 中，须立即吊销并迁回服务端 |
| 测试/预发布内网域名（`dev-admin.internal`） | 中 | 易暴露内部拓扑，发布前应通过构建风味剔除 |

### 第 12 课 原生层 `.so`：什么时候必须离开 Java 世界 `【核心必学】`

看到 `System.loadLibrary("native")` 或 `native` 修饰方法时，关键实现已转入 ELF 格式 `.so` 库。JNI 注册存在两种方式：
1. **静态注册**：导出固定命名符号 `Java_包名_类名_方法名`（下划线转义为 `_1`），可用 `nm -D` 直接定位。
2. **动态注册**：库加载时执行 `JNI_OnLoad`，调用 `env->RegisterNatives(...)` 绑定函数指针表（符号名常被隐藏，需在 Ghidra 里跟入 `JNI_OnLoad` 查看传入的 `JNINativeMethod` 结构体数组）。

```bash
# 查看 .so 架构、动态依赖、16KB 页对齐（LOAD Align >= 0x4000）与 JNI 导出函数
file lib/arm64-v8a/libnative.so
readelf -d lib/arm64-v8a/libnative.so | grep NEEDED
readelf -l lib/arm64-v8a/libnative.so | grep -A1 LOAD
nm -D --defined-only lib/arm64-v8a/libnative.so | grep -E "Java_|JNI_OnLoad"
```

> **Ghidra 分析提示**：打开 ARM64 `.so` 时选择 `AARCH64:LE:64:v8A`，在 `Data Type Manager` 导入 `jni.h` 类型库并把首参设为 `JNIEnv *`，伪代码中的 `(*param_1 + 0x538)` 会自动还原为清晰的 `FindClass` / `GetStringUTFChars`。

### 第 13 课 为什么有的 APK 里没有代码？加固与脱壳认知 `【核心必学】`

加固壳通过代理 `Application` 类在运行时将加密 DEX 解密加载至内存，静态 `jadx` 仅可见壳引导代码。

```bash
# 用 APKiD 快速识别壳、编译器与混淆特征
apkid demo.apk
```

| 保护级别 | 典型特征 | 合规分析策略 |
| :--- | :--- | :--- |
| 代码混淆（R8 / ProGuard） | 类/方法变为 `a.b.c()`，但控制流正常 | 有源码时用 `mapping.txt`；授权评估时用 XREF+日志+Frida |
| 商业加壳 / DEX 加密 | `classes.dex` 极小，出现 `libjiagu`/`libDexHelper` 等 | 确认仅限自有或书面授权范围后做兼容性与风险认知分析 |
| Native 控制流平坦化 / VMP | `.so` 内大量 `switch` 状态机或自定义字节码解释器 | 评估成本，优先转向黑盒合规抓包与动态接口审查 |

> [!WARNING]
> 本课仅建立识别壳与评估投入的技术认知，不提供针对他人商业加壳软件的绕过或成品脱壳脚本。

## 阶段三：动态分析：让 App 自己把答案说出来（第 14–20 课）

### 第 14 课 adb 五件套：不写一行代码也能看清 App 在干什么 `【核心必学】`

```bash
# 基础状态与信息采集
adb devices -l                                          # 列出设备及连接状态
adb shell getprop ro.build.version.release              # 查看 Android 版本
adb shell pm list packages | grep demo                  # 定位包名
adb shell pm path com.example.demo                      # 查看 APK 安装路径
adb shell dumpsys package com.example.demo | head -n 50 # 权限、组件、targetSdk、签名摘要
adb shell am start -n com.example.demo/.MainActivity    # 拉起指定 Activity

# 查看当前前台焦点 Activity 与精确进程日志
adb shell dumpsys activity activities | grep -E "mResumedActivity|topResumedActivity"
adb shell pidof com.example.demo
adb logcat -c && adb logcat --pid=$(adb shell pidof com.example.demo)
```

排障提示：分析自有 App 时同时检查日志中是否误打了 Token、手机号、完整请求体或异常堆栈路径（属常见移动安全缺陷）。

### 第 15 课 Frida 入门：装好、连上、跑起第一段 5 行脚本 `【核心必学】`

> **大白话类比**：**Frida** 的 Hook（钩子）就像给正在运行的 App 函数接上**“三通听诊器”**——不用改源码重打包，就能在授权调试自己的演示包时，实时看到某个函数收到了什么参数、返回了什么值。

```text
宿主机 (frida CLI / VS Code)
   │  USB / adb forward (TCP 27042)
   ▼
Android 模拟器/测试机 (/data/local/tmp/frida-server, 版本须与宿主机严格一致!)
   │  注入 GumJS 运行时 (QuickJS/V8)
   ▼
目标 App 进程 (自有演示包，可 Hook Java/Kotlin 方法与 Native .so 函数)
```

```bash
# 1. 宿主机安装并确认版本号
pip install frida-tools
frida --version

# 2. 从官方 GitHub Releases 下载完全同版本同架构 frida-server，校验 SHA256 后推送启动
adb push frida-server /data/local/tmp/
adb shell "chmod 755 /data/local/tmp/frida-server"
adb shell "su -c /data/local/tmp/frida-server &"

# 3. 确认可见应用清单（测试完毕后立即 kill frida-server 并清理）
frida-ps -Uai
```

```javascript
// first.js —— 仅注入本人演示包，确认脚本已挂载到 ART 运行时
Java.perform(function () {
  console.log("[*] Frida attached successfully");
  var Demo = Java.use("com.example.demo.Demo");
  console.log("[*] Found class: " + Demo.$className);
});
```

```bash
# Spawn 模式拉起（可在 Application.onCreate 前介入）
frida -U -f com.example.demo -l first.js
```

### 第 16 课 Hook Java 方法：打印参数、改返回值、看清调用栈 `【核心必学】`

```javascript
// hook_java.js —— 覆盖重载、构造方法、返回观测与调用栈打印（仅限自有演示包）
Java.perform(function () {
  var Demo = Java.use("com.example.demo.Demo");

  // 1. 观测无参方法返回值（务必调用原方法，避免逻辑断裂或递归错误）
  Demo.isVip.implementation = function () {
    var ret = this.isVip();
    console.log("[isVip] ret=" + ret);
    return ret;
  };

  // 2. 重载方法必须显式指定 overload 参数类型列表
  Demo.formatToken.overload("java.lang.String", "int").implementation = function (s, n) {
    console.log("[formatToken] in=" + s + ", " + n);
    var out = this.formatToken(s, n);
    console.log("[formatToken] out=" + out);
    return out;
  };

  // 3. 打印 Java 调用栈定位上游调用者
  var Log = Java.use("android.util.Log");
  var Throwable = Java.use("java.lang.Throwable");
  Demo.checkLicense.implementation = function () {
    console.log(Log.getStackTraceString(Throwable.$new()));
    return this.checkLicense();
  };

  // 4. 在堆内存中检索已存活对象实例（仅读取状态）
  Java.choose("com.example.demo.UserSession", {
    onMatch: function (inst) { console.log("[instance] " + inst.toString()); },
    onComplete: function () { console.log("[*] heap scan done"); }
  });
});
```

Hook 未生效排查顺序：① 类名/方法名被 R8 混淆（用 `Java.enumerateLoadedClasses` 确认真实名）；② 方法签名重载未匹配；③ 函数位于 Native `.so` 而非 Java 层；④ Spawn 时机过晚（改用 `-f` 模式）。

### 第 17 课 Hook native 函数：`Interceptor.attach` 的用法与边界 `【核心必学】`

```javascript
// hook_native.js —— 仅挂载本人演示包的导出 JNI 函数
var modName = "libnative.so";
var symName = "Java_com_example_demo_Native_checkLicense";
var addr = Module.findExportByName(modName, symName);

if (addr === null) {
  console.log("[!] Export not found (可能被 strip 或动态注册)");
} else {
  Interceptor.attach(addr, {
    onEnter: function (args) {
      // ARM64/JNI 约定：args[0]=JNIEnv*, args[1]=jobject/jclass, args[2..]=真实参数
      this.arg2 = args[2];
      console.log("[native] enter arg2=" + args[2]);
    },
    onLeave: function (retval) {
      console.log("[native] leave retval=" + retval);
    }
  });
}
```

安全操作要点：
- **指针判空**：读取字符串（`Memory.readUtf8String`）或 `hexdump` 前确认指针非 `0x0`，防止直接引发 `SIGSEGV` 崩溃。
- **跨回调传递状态用 `this`**：在 `onEnter` 将入参缓冲地址存到 `this.buf`，在 `onLeave` 安全读回输出值（线程独立，不会串扰）。
- **高频函数避免重逻辑打印**：在 `malloc`/`strcmp` 这类热路径全量打日志会瞬间卡死 ANR。

### 第 18 课 objection 一把梭：常见动作一条命令 `【核心必学】`

`objection` 封装了高频 Frida 只读枚举与自测动作（仅对自有/授权测试包使用）：

| 命令 | 用途 | 审计价值 |
| :--- | :--- | :--- |
| `android hooking list activities` | 枚举当前包全部 Activity | 与 Manifest 清单交叉核对 |
| `android hooking watch class_method <Cls.M> --dump-args --dump-return` | 实时观测指定方法入参出参 | 无需手写 JS 即可验证调用 |
| `android heap search instances <Cls>` | 查找堆中活跃实例 | 检查退出登录后敏感会话对象是否仍驻留 |
| `android keystore list` | 查看本 App 在 Android Keystore 的别名 | 核实敏感密钥是否由系统硬件保护 |
| `env` | 打印应用私有目录路径（`files`/`cache`/`databases`） | 检查自有 App 是否明文存储敏感缓存 |

```bash
pip install objection
objection -g com.example.demo explore
```

### 第 19 课 抓包三件套：mitmproxy 加系统证书加证书固定绕过 `【核心必学】`

从 Android 7.0（API 24）起，App 默认只信任系统预置 CA 证书，不再默认信任用户安装的 CA 证书。

**推荐给自有调试包的零侵入方案（无需 root 或修改系统分区）**：在 Android 源码 `src/debug/res/xml/network_security_config.xml` 中配置 `<debug-overrides>`——**仅 Debug 构建生效，Release 构建完全不受影响**：

```xml
<!-- 仅放在 src/debug/ 下！严禁直接写入 src/main/ 影响正式发版 -->
<network-security-config>
    <base-config cleartextTrafficPermitted="false" />
    <debug-overrides>
        <trust-anchors>
            <certificates src="system" />
            <certificates src="user" />
        </trust-anchors>
    </debug-overrides>
</network-security-config>
```

在隔离模拟器中使用 `mitmproxy`：

```bash
# 1. 启动本地代理（默认 8080）
mitmproxy -p 8080

# 2. 设置模拟器代理指向宿主机（10.0.2.2），调试完立即清除
adb shell settings put global http_proxy 10.0.2.2:8080
# 清理代理：
adb shell settings put global http_proxy :0
```

> [!WARNING]
> 仅可抓取本人账号与本人开发/授权测试 App 的流量。严禁在生产 Release 包中开启信任用户证书或禁用主机名校验（空 `X509TrustManager`）。

### 第 20 课 从抓包到重放：把「一次请求」变成「一个可复现的实验」 `【核心必学】`

在自有测试接口抓到请求后，排查签名与防重放设计：

```bash
# 在 mitmproxy 导出 curl 命令复现本人测试账户请求（仅限自有测试环境）
curl -X POST 'https://api-dev.example.com/v1/demo' \
  -H 'Content-Type: application/json' \
  -H 'X-Timestamp: 1735490000' \
  -H 'X-Nonce: a1b2c3d4' \
  -H 'X-Sign: <test_hmac>' \
  -d '{"item":"demo"}'
```

#### 客户端签名设计防御核查要点

- 客户端内嵌固定字符串做 `MD5(params + "static_salt")` **不等于真正身份认证**（本地算法与盐值均可被提取复现）。
- 正确设计：依赖 **TLS 1.2/1.3 加密信道** + 服务端签发短期 Bearer/OAuth2 Token + 关键写操作附加 **`timestamp + nonce` 服务端防重放窗口** + 限流风控。

## 阶段四：对抗认知、工程化与毕业实战（第 21–24 课）

### 第 21 课 反调试、反 Frida、root 检测：常见手段与「为什么防不住」 `【进阶精通】`

| 常见客户端检测项 | 检测对象 | 为何只能作为“辅助抬成本” |
| :--- | :--- | :--- |
| `Debug.isDebuggerConnected()` | JDWP 调试附加状态 | 本地运行时状态可被控制 |
| `/proc/self/maps` / `27042` 端口扫描 | 内存映射与默认端口特征 | 特征本身非固定不变 |
| `su` 路径 / Magisk 包名探测 | 常见 Root 环境痕迹 | 易产生正常开发者/定制 ROM 误报 |
| APK 签名哈希自校验 | 运行时对比 `GET_SIGNING_CERTIFICATES` | 仅提升静态重打包门槛，核心仍依赖服务端验签 |

- 对照行业标准 **OWASP MASVS v2** 八大安全控制域建立移动安全全貌：**STORAGE（本地存储）、CRYPTO（密码学）、AUTH（认证会话）、NETWORK（网络传输）、PLATFORM（组件与 WebView）、CODE（代码质量与签名）、RESILIENCE（抗篡改辅助）、PRIVACY（隐私最小化）**。
- 客户端检测属于 `RESILIENCE` 辅助层，绝不能替代前六层的架构防线。
### 第 22 课 加固 App 的分析路线图：先判断，再决定要不要啃 `【进阶精通】`
**一句话：面对加固 App，先判断目标再做选择，而不是默认“先脱壳”。**

1. 用 `apkid` 与 `unzip -l` 判定是否存在加壳、混淆或重型 Native 保护。
2. 确认授权边界与投入产出：日常学习、合规审计优先用自有工程源码或开源项目。
3. 若审计自家已加固包发现疑似误报或崩溃，应优先在 CI 中留存**未加固测试变体与完整符号表（`mapping.txt` + `.so` unstripped 符号）**对照定位。
4. 遇到高强度虚拟化保护的第三方闭源组件，如无书面授权与源码支撑，及时终止深入拆解并记录已知边界。

- 面对加固 App，先判断目标再做选择，而不是默认“先脱壳”。
- 第一步看 APK 的 manifest、包名、证书、SDK/框架、是否存在加壳厂商特征、native 库、反调试/root 检测、证书固定和资源混淆；第二步明确授权：只分析自己开发、获得书面授权的测试包或公开教学样本，禁止绕过真实应用的付费、认证、DRM、隐私数据或支付安全。
- 第三步选路线：如果只是做防御审计，可用静态检查、官方调试构建、日志和网络观测；如果必须动态观察，在隔离设备上用授权测试包、可调试构建和受控 Hook，记录原始证据与限制，不对生产账号和真实用户数据操作。

- 面对多层加固，优先采用“外围证据”而不是无限对抗：检查 manifest 导出组件、WebView、存储、日志、证书固定和网络明文；对 native 库看符号、导入、字符串和打包特征；对反调试/root 检测判断是否造成误报或影响企业合规。
- 动态分析前备份设备、关闭真实账号、限制网络；使用 Frida/objection 等工具时只附加授权测试进程，不编写窃取凭据、绕过支付或破坏他人系统的脚本。 分析结果写成修复建议：移除无用导出、收紧网络安全配置、加密敏感存储、修正证书固定、减少调试日志。
- 验收产出是一份“静态发现 → 动态验证 → 合法性检查 → 防御修复”报告，明确未验证项和未绕过的高风险保护。
### 第 23 课 工程化：apkid、MobSF 与一条批量体检流水线 `【核心必学】`

```bash
# 1. 本地 Docker 启动开源 MobSF（仅上传自有或授权测试包，严禁传往不明公网平台）
docker run --rm -p 127.0.0.1:8000:8000 opensecurity/mobile-security-framework-mobsf

# 2. CI 发版静态自检示例脚本（检查 APK 签名、壳特征、明文开关与 16KB 页对齐）
for f in build/*.apk; do
  echo "=== $f ==="
  apksigner verify --verbose "$f" | grep -E "Verifies|v1|v2|v3"
  apkid -r "$f" | grep -E "packer|obfuscator|anti_"
done
```

CI 门禁推荐必检项：
- `android:debuggable="false"` 与 `usesCleartextTraffic="false"`；
- `v2/v3` 签名校验通过；
- 无未声明的高危权限新增、无新增明文密钥命中（secret scanner）；
- 面向现代 Android 的 Native `.so` 检查 `LOAD` 段对齐满足 `0x4000`（16KB 页对齐要求，具体以 Google Play 最新文档为准）。

### 第 24 课 毕业实战：给你的 App 写一份「逆向视角」的分析报告 `【求职考证】`

#### Lv1｜零基础最小版（保留本节原实战）

以下原有代码、命令和验收标准继续作为 Lv1 主证据；保留原文不重复堆一套。

```markdown
# 《自有 Android App 安全审计与逆向复盘报告》

1. 目标与授权：包名、版本号、Git Commit、APK SHA256、授权类型（自建/开源/内部授权）。
2. 包体画像：体积、ABI 列表、minSdk/targetSdk、签名方案（v1/v2/v3）、跨端框架识别。
3. 静态发现：Manifest 高风险组件表（exported/debuggable/cleartext）、资源/代码硬编码核查、第三方 SDK 清单。
4. 动态验证：adb logcat 敏感信息检查、mitmproxy 合规冷启动抓包、Frida 挂载观测记录（脱敏）。
5. 风险评级与加固建议：按 OWASP MASVS 分域定级（高/中/低），逐条给出文件/行号级修复方案。
6. 附录：使用工具版本与 SHA256、复现命令清单。
```

验收标准：另一位开发者按报告记录可在 2 小时内独立复现关键证据并完成修复复验。

> **配套实战工程**：[binary-app-auditor](../../projects/binary-app-auditor/README.md) 可直接运行。建议动手：只审自有 APK 的权限、清单和残留文件，不绕过授权。


##### 运行与验收补全：Lv1 清单基线门禁

原报告模板继续作为交付骨架；下面补充一个只读的 App 清单核查脚本，用自建示例数据检查 `debuggable`、明文流量、`targetSdk`、导出组件保护、硬编码密钥命中与样本哈希。脚本不接触真实 APK，也不执行任何 Hook 或注入。

```bash
mkdir -p android-audit && cd android-audit
python --version
cat > app_inventory_gate.py <<'PY'
import hashlib

# 自建示例 App 的合成清单，不包含任何真实包名、签名或用户数据
APK_BYTES = b"own-synthetic-apk-fixture-v1"
MANIFEST = {
    "package": "com.example.ownlab",
    "version": "1.0.0",
    "sha256": hashlib.sha256(APK_BYTES).hexdigest(),
    "min_sdk": 26,
    "target_sdk": 35,
    "debuggable": False,
    "cleartext": False,
    "allow_backup": False,
    "secret_hits": 0,
    "exported": [
        {"name": ".MainActivity", "permission": None, "intent_safe": True},
        {"name": ".SyncService", "permission": "com.example.ownlab.permission.SYNC", "intent_safe": True},
        {"name": ".FileProvider", "permission": "com.example.ownlab.permission.FILE", "intent_safe": True},
    ],
}

def audit(manifest: dict) -> list[str]:
    problems = []
    # 发布包不得保留 debuggable 或明文流量开关，这两项会直接暴露调试面
    if manifest.get("debuggable"):
        problems.append("debuggable_true")
    if manifest.get("cleartext"):
        problems.append("cleartext_true")
    # targetSdk 门槛随商店政策调整，这里以示例 34 为底线，上线前再核对官方要求
    if manifest.get("target_sdk", 0) < 34:
        problems.append("target_sdk_too_low")
    if manifest.get("secret_hits", 0) > 0:
        problems.append("hardcoded_secret_hits")
    # 除桌面入口 MainActivity 外，导出组件缺少权限保护一律阻断
    for item in manifest.get("exported", []):
        if item.get("permission") is None and item["name"] != ".MainActivity":
            problems.append(f"unprotected_export:{item['name']}")
    # 报告哈希必须能对应到唯一 APK 样本，便于他人复现
    if len(manifest.get("sha256", "")) != 64:
        problems.append("bad_sha256")
    return problems

problems = audit(MANIFEST)
unpermissioned = sum(1 for item in MANIFEST["exported"] if item.get("permission") is None)
print(
    f"APP_GATE={'PASS' if not problems else 'FAIL'} exported={len(MANIFEST['exported'])} "
    f"unpermissioned_safe={unpermissioned} secrets={MANIFEST['secret_hits']} target_sdk={MANIFEST['target_sdk']}"
)
assert not problems, problems
PY
python app_inventory_gate.py
```

预期输出：

```text
APP_GATE=PASS exported=3 unpermissioned_safe=1 secrets=0 target_sdk=35
```

**故意改错看坑**：把 `.FileProvider` 的 `permission` 改成 `None` 后重跑，输出 `APP_GATE=FAIL` 并抛出 `AssertionError: ['unprotected_export:.FileProvider']`。原因是除桌面入口外，该组件没有权限保护却对外导出；修法：恢复签名级权限、改为 `exported=false`，或收窄为只接受显式且校验调用方的 Intent。

#### Lv2｜进阶升级（正规大厂分层结构）

```text
android-audit-workspace/
├── samples/own-app/          # 自有 APK、版本与 SHA256 清单
├── evidence/manifest/        # aapt2/apkanalyzer 导出与组件表
├── evidence/runtime/         # logcat、授权抓包与脱敏记录
├── scripts/apk_profile.py    # 哈希、ABI、签名与残留文件检查
├── scripts/masvs_gate.py     # 组件/权限/存储基线门禁
├── configs/tooling.lock      # 工具版本与官方下载哈希
├── reports/                  # 授权声明、风险分级与修复复验
└── runbooks/                 # 复现失败、误报与回滚流程
```

| 分层 | 职责 | 失败边界 |
| --- | --- | --- |
| `scripts/apk_profile.py` | 离线读取 APK 清单、ABI、签名痕迹与误打包文件 | 缺少样本哈希或超出授权范围即拒绝出报告 |
| `scripts/masvs_gate.py` | 校验导出组件、权限、明文存储与 targetSdk 基线 | 无权限导出组件未说明即阻断 |
| `reports/` + `runbooks/` | 记录授权声明、风险分级、误报与修复复验 | 无复验证据不得关闭风险项 |

`scripts/apk_profile.py` 使用标准库读取 APK/ZIP 目录，清点 ABI、v1 签名痕迹与误打包的敏感文件，作为后续 MASVS 人工审查的机器预检：

```python
import hashlib, io, zipfile
# 构造只含占位字节的合成 APK，用于离线演示，不包含可运行代码或真实签名
def build_fixture() -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        stamp = (2026, 1, 1, 0, 0, 0)
        entries = {
            "AndroidManifest.xml": b"synthetic-binary-xml",
            "classes.dex": b"dex-placeholder",
            "lib/arm64-v8a/libdemo.so": b"elf-placeholder",
            "lib/armeabi-v7a/libdemo.so": b"elf-placeholder",
            "META-INF/CERT.RSA": b"signature-placeholder",
        }
        for name, data in entries.items():
            info = zipfile.ZipInfo(name, date_time=stamp)
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, data)
    return buffer.getvalue()
def profile(blob: bytes) -> dict:
    abis = set()
    suspicious = []
    with zipfile.ZipFile(io.BytesIO(blob)) as archive:
        names = archive.namelist()
        for name in names:
            parts = name.split("/")
            # lib/<abi>/ 目录反映安装包支持的 ABI，旧架构是否保留需结合商店要求评估
            if len(parts) == 3 and parts[0] == "lib":
                abis.add(parts[1])
            # 发布包不应携带源码仓库的环境文件或密钥库
            if name.endswith((".env", ".p12", ".keystore", ".jks")):
                suspicious.append(name)
        signed = any(n.startswith("META-INF/") and n.endswith((".RSA", ".DSA", ".EC")) for n in names)
    return {"sha256": hashlib.sha256(blob).hexdigest(), "abis": sorted(abis),
            "signed": signed, "suspicious": suspicious}
info = profile(build_fixture())
# 这里只清点 v1 签名痕迹，现代发布仍需用 apksigner 核验 v2/v3 方案
print(
    f"APK_PROFILE=PASS abis={len(info['abis'])} signed={str(info['signed']).lower()} "
    f"suspicious={len(info['suspicious'])} sha256_len={len(info['sha256'])}"
)
assert set(info["abis"]) == {"arm64-v8a", "armeabi-v7a"} and info["signed"] and not info["suspicious"]
```

预期输出：

```text
APK_PROFILE=PASS abis=2 signed=true suspicious=0 sha256_len=64
```

#### Lv3｜准上线加固清单（Production Readiness Gate）

- [ ] **授权与边界**：只审计自建、开源或取得书面授权的 App；不绕过应用授权、不做未授权注入或抓包；所有样本写清包名、版本、SHA256 与授权类型，演示只用合成或脱敏数据。
- [ ] **配置隔离**：签名密钥、平台账号与抓包 CA 证书不进入仓库或报告，配置只保留 `.env.example` 与占位符；自建 App 的调试开关、日志开关与测试账号在发布构建中关闭。
- [ ] **可观测**：证据记录工具版本、命令、样本哈希、时间与复核人；`logcat`、抓包与 Frida 观测日志先脱敏手机号、令牌、Cookie 与账号；审计记录不保存完整敏感正文。
- [ ] **稳定性**：优先静态检查与离线分析，动态步骤仅在隔离测试设备执行并设超时；工具链版本固定，解析失败保留原始错误摘要，避免因环境差异得出错误结论。
- [ ] **安全底线**：`debuggable`、明文流量、无权限导出组件、备份暴露、硬编码密钥与危险 WebView 配置按 OWASP MASVS 分域定级；高危项未修复或未复核前不得标为关闭。
- [ ] **交付与回滚**：每条风险给出文件或清单位置、最小修复、回归验证与残余风险；修复失败可回退上一版构建，复验记录附在同一份报告并可由同事独立复现。

**可测验收**：① `apk_profile.py` 在合成 APK 上稳定输出 `abis=2 signed=true suspicious=0 sha256_len=64`，误打包 `.env` 或密钥库时可疑计数变为 1；② 修改 `app_inventory_gate.py` 中任意一项为 `debuggable=True`、`cleartext=True` 或无权限导出组件，脚本均返回非零并定位到具体字段。

简历量化表述：完成 1 份自有 Android App 逆向复盘与 MASVS 基线门禁，覆盖 3 类组件与存储核查，并把无权限导出组件风险 100% 提前拦截。

## 附录与自测

### 附录 A：官方文档与合法工具入口 `【核心必学】`

| 工具 / 标准 | 用途 | 官方入口 |
| :--- | :--- | :--- |
| jadx | DEX → Java 反编译 | https://github.com/skylot/jadx |
| apktool | APK 反编译与回编译 | https://apktool.org/ |
| Frida | 动态插桩（仅限授权包） | https://frida.re/docs/home/ |
| objection | Frida 常用操作封装 | https://github.com/sensepost/objection |
| mitmproxy | HTTPS 调试代理与重放 | https://mitmproxy.org/ |
| APKiD | 编译器/壳/混淆识别 | https://github.com/rednaga/APKiD |
| MobSF | 移动 App 静态/动态自检平台 | https://github.com/MobSF/Mobile-Security-Framework-MobSF |
| Android 官方 Tools | `aapt2`/`adb`/`apksigner`/`zipalign` | https://developer.android.com/tools |
| OWASP MASVS | 移动应用安全验证标准 | https://mas.owasp.org/MASVS/ |

### 附录 B：高频名词速查与自测 10 问 `【核心必学】`

| 名词 | 一句话释义 |
| :--- | :--- |
| DEX | Android 可执行字节码文件（一个 APK 可含多个 `classes*.dex`） |
| Smali | DEX 的文本汇编表示，可直接阅读与修改 |
| AXML | 二进制 XML 格式（如编译后的 `AndroidManifest.xml`） |
| ARSC | 编译后的资源索引表（`resources.arsc`） |
| XREF | 交叉引用，定位“哪些方法或类引用了目标元素” |
| Pinning | 证书固定，App 仅信任指定公钥/证书指纹 |
| DBI | 动态二进制插桩（如 Frida 运行时挂载） |
| Packer | 运行时解密加载真实代码的外层壳 |
| ABI | CPU 指令集与二进制约定（`arm64-v8a`/`x86_64`） |
| Zipalign | 优化未压缩资源与 `.so` 边界对齐（提升加载效率并满足页对齐） |

#### 10 道核心概念核查问答

1. **为什么不能用普通文本编辑器直接打开 APK 里的 `AndroidManifest.xml`？**  
   APK 内的是编译后的二进制 XML（AXML），须用 `aapt2 dump xmltree` 或 `apktool d` 解码为可读文本。
2. **重打包时先执行 `apksigner` 再执行 `zipalign` 会怎样？**  
   `zipalign` 会修改包内偏移布局，导致已生成的 v2/v3 整包签名校验失效，安装被系统拒绝。正确顺序永远是先对齐后签名。
3. **Smali 中 `J`（long）和 `D`（double）类型为什么容易引发寄存器错误？**  
   这两种 64 位基本类型各占用 **2 个连续寄存器**，若 `.registers` 总数估算不足或覆盖了邻近寄存器会触发校验失败。
4. **为什么从 Android 7.0 起测试代理装了用户 CA 依然抓不到自有 App 的 HTTPS 流量？**  
   API 24+ 默认仅信任系统预置 CA。自有项目应在 `src/debug/res/xml/network_security_config.xml` 配置 `<debug-overrides>` 放行用户证书，切勿修改 Release 配置。
5. **在 APK 的 `lib/` 中发现 `libflutter.so` 和 `libapp.so`，意味着什么？**  
   该应用基于 Flutter 开发，核心 Dart 业务逻辑编译于 `libapp.so` 原生库中，Java 层主要承担平台桥接。
6. **Frida 启动报错无法连接 `frida-server` 的头号常见原因是什么？**  
   宿主机 `frida-tools` 版本与模拟器/测试机端 `frida-server` 版本不一致，或 CPU 架构（`arm64` vs `x86_64`）选错。
7. **`android:exported="true"` 且未加 `permission` 的组件存在什么风险？**  
   设备上任何其他第三方 App 均可通过显式或隐式 Intent 唤起该组件，可能引发越权操作或数据泄露。
8. **客户端内置固定盐值做 `MD5` 请求签名，能否替代服务端鉴权？**  
   不能。本地算法与固定盐值可被静态或动态分析获取，安全边界必须依靠 TLS、短期服务端 Token 与防重放控制。
9. **审计自有 Release 混淆包时，哪份文件能最高效还原原始类名和行号？**  
   构建时归档保存的 `R8/ProGuard mapping.txt`（以及原生 `.so` 的未剥离符号文件）。
10. **OWASP MASVS 中客户端反调试与 root 检测处于什么定位？**  
    属于 `RESILIENCE` 纵深辅助层，用于提高篡改成本；绝不能替代 `STORAGE`、`CRYPTO`、`AUTH`、`NETWORK` 与服务端鉴权等根本控制。

#### R3 定向补强 · android-reverse-engineering-lab

##### 反适用边界：什么时候不要用
- 只分析自己构建的 APK、CTF 合规靶场或取得书面授权的应用；不要绕过付费、DRM、身份验证、反作弊或窃取他人数据，也不要修改公司真实设备系统分区，需要接口数据时改用官方 API 或供应商授权。 APK 重新打包和签名校验能跑不代表操作合法，证书 pinning 的目标是应用与服务器边界，不是供任意中间人截密的关卡。
- Frida 脚本只在授权测试设备，敏感 hook 和日志会读到账户信息。 静态反编译丢失的名称与重构代码不能当原设计；Smali 改动若未验证 ABI、权限和资源返回，可能让正常用户陷入无法升级。

##### 最小实践闭环：分析自己的导出包
- 做一个只对本机测试服务读取公开 JSON 的小 Android 应用，分别发布 debug 与 release 包。 先用官方 APK Analyzer/manifest 查看权限、组件导出、证书与网络配置；用 jadx/apktool（以其官方资料为准）核对类、资源与 native 库，再在模拟器观察自有网络请求。
- 完成证据包括 APK 哈希与包名、每项权限理由、导出组件和 intent 直入、证书/网络安全配置、数据存储、第三方 SDK 去向、调试开关、重打包后的安装/升级与卸载验证；对 Frida 只演示定位自己函数，不绕过远程授权。 给出最小修复并验证旧用户数据迁移，所有测试对象归你所有。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

- **先搜字符串与 Manifest，再跟代码**：`strings.xml`、URL、权限与导出组件是最快定位核心业务与风险面的入口。
- **单变量验证并保留基线**：每次修改或 Hook 只验证一个假设，记录输入/输出证据与对应哈希。
- **构建脚本化与 CI 门禁**：把签名核验、明文开关检查、`apkid` 与密钥扫描固化到发布流水线。

### 二、新人常见失误与排障顺序

| 现象 | 常见真因 | 排查顺序 |
| :--- | :--- | :--- |
| `INSTALL_FAILED_UPDATE_INCOMPATIBLE` | 新旧包签名证书不一致 | 确认测试数据可清理后 `adb uninstall <pkg>` → 重新安装 |
| Frida 连不上或闪退 | `frida-server` 版本/架构不匹配 | 核对 `frida --version` 与设备 `getprop ro.product.cpu.abi` |
| Hook 不生效 | 类名混淆、重载写错或逻辑在 `.so` | 枚举已加载类与方法签名 → 检查是否含 `native` 声明 |
| 抓包只见 `CONNECT` 隧道 | 未配置调试信任用户 CA 或触发 Pinning | 检查 `src/debug/` 网络安全配置与代理 IP `10.0.2.2:8080` |
| 回编译后安装闪退 | smali `.registers` 不足或签名方案缺 v2 | 对照原方法寄存器数 → 确认先 `zipalign` 后 `apksigner` |

### 三、随身工具箱

`jadx` · `apktool` · `frida-tools` · `objection` · `mitmproxy` · `APKiD` · `MobSF` · `adb` · `aapt2` · `apksigner` · `zipalign` · `Ghidra` · `VS Code` · 隔离快照 AVD。

### 四、动手验收标准

对本人编写且无源码参照的演示 APK，能在 60 分钟内完成：① 包体结构、ABI、签名与 Manifest 暴露清单；② 定位一处硬编码测试配置；③ 用 Frida 观测关键方法入参返回值并附命令输出；④ 输出 3 条对应 OWASP MASVS 的加固修复项。

## 新增互动实验与配图说明

- 本课保留原 24 课正文结构不变，新增 APK 结构签名、导出组件与明文流量、隐私权限最小化三合一线下核对。 工具只用于本人或书面授权应用，不提供签名绕过、重打包规避或未授权测试步骤。 课堂配图：后续新增豆包占位图 `P-307` 对应 APK 目录、清单权限、DEX、原生库和签名文件审计要点，见页面底部占位卡。

<!-- WIDGET:apk_manifest_lab -->


### 精通级毕业验收项目与交付标准（Android App 逆向实战实验课：从 APK 解剖到 Frida 动态分析）

- **综合实战任务**：仅在授权样本/自有程序上完成「静态结构梳理 → 动态/流量取证 → 防护加固建议」闭环。要求用大白话准确解释本课核心概念并能独立演示。
- **安全与边界红线**：严格遵守授权范围与离线隔离分析，禁作外挂或破解商业软件。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 结论必须有地址、字节、报文或日志证据支撑，区分事实与推断 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 凭工具猜结果就下结论，跳过哈希保全与环境隔离 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
