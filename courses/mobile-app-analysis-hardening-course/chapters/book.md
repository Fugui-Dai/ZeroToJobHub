# 移动 App 结构分析、合规审计与安全加固实战（Android / iOS）


> **合法与防御边界声明**：本课程严格面向**自有移动 App 发版前自检、第三方 SDK 隐私合规审计、线上崩溃堆栈还原、蓝队恶意移动样本取证与 OWASP MASVS 安全加固**。严禁将任何技术用于重打包/篡改第三方商业 App、绕过付费与 DRM、绕过他人证书校验/环境检测或未经授权提取商业代码。

## 阶段一：Android App 内部结构全透视（第 1–6 课）

### 第 1 课 APK 与 AAB 到底是什么？拆开一个你自己编译的 Android 安装包 `【核心必学】`
- **大白话类比**：`.apk` 本质是标准 ZIP 压缩包，修改后缀解压后它就是一个标准 ZIP 快递箱！里面整整齐齐装着 5 样核心物件：
  1. **`AndroidManifest.xml`**：App 的“营业执照与消防清单”——写着包名、版本号、申请的权限以及对外暴露的页面和服务。
  2. **`classes.dex`（可能有多个 `classes2.dex`）**：你写的 Java / Kotlin 代码编译后的 Dalvik/ART 字节码。
  3. **`lib/arm64-v8a/*.so`**：C/C++ 通过 NDK 编译生成的原生 ARM64 ELF 动态库。
  4. **`res/` 与 `assets/`**：图片、布局、国际化文案与离线配置文件。
  5. **`META-INF/` 与签名块**：防止安装包被篡改的数字封条。
- **AAB（Android App Bundle）的区别**：Google Play 推荐上传 `.aab` 母包，商店再按每部手机的屏幕密度、语言和 CPU 架构动态下发瘦身后的分片 APK（Split APKs）。
- **常见避坑**：切忌在源码 `assets/` 或 `res/values/strings.xml` 里顺手写死后端管理密钥、云存储 AK/SK 或内部测试口令——**任何把 APK 当 ZIP 解压的人一秒就能看见它们！**

| 安装包/平台组件 | 文件形态 | 常见审计检查点 | 推荐官方/合规工具 |
| :--- | :--- | :--- | :--- |
| **Android 清单** | `AndroidManifest.xml` | `debuggable=false`、`exported` 最小化、禁用明文 HTTP | `aapt2` / `apkanalyzer` |
| **DEX 字节码** | `classes*.dex` | R8 混淆是否生效、是否残留调试日志/硬编码密钥 | `dexdump` / `jadx`（仅限自有或授权样本） |
| **Native 原生库** | `lib/arm64-v8a/*.so` | 符号隐藏（`-fvisibility=hidden`）、`strip`、`16KB` 页对齐 | `nm` / `readelf` / `llvm-objdump` |
| **签名与沙箱** | `META-INF/` + Keystore | v2/v3 签名完整性、私有目录存储、Keystore 托管密钥 | `apksigner` |

### 第 2 课 看懂 `AndroidManifest.xml`：组件暴露与权限合规第一关 `【核心必学】`
- **大白话类比**：`AndroidManifest.xml` 就像一栋大楼的门禁平面图——标明了哪几扇门对着大街敞开（`android:exported="true"`），哪几扇门只允许内部员工刷卡进出（`false`）。
- **用官方 `aapt2` 检查你自己构建的 APK**：
```bash
# 使用 Android SDK 自带 aapt2 导出自家 APK 的清单摘要与权限列表
aapt2 dump badging app-release.apk
aapt2 dump permissions app-release.apk
```
- **发版自检 4 个必查项**：
  1. `android:debuggable` 必须为 **`false`**（正式包严禁开调试！）；
  2. `android:allowBackup` 若含敏感数据应设为 **`false`** 或配置严格 `dataExtractionRules`；
  3. `android:usesCleartextTraffic` 设为 **`false`**，杜绝意外明文 HTTP；
  4. 检查每一个 `Activity` / `Service` / `BroadcastReceiver` / `ContentProvider`：除了桌面启动入口和确需外部拉起的 Deep Link，其余一律设 **`android:exported="false"`**。
- **常见避坑**：从 Android 12（API 31）起，凡含 `<intent-filter>` 的组件必须显式写明 `android:exported`，不要随意给内部组件设为 `true` 导致任意第三方 App 越权拉起。

### 第 3 课 Dalvik、ART 与 DEX 字节码（Smali 概念零基础扫盲） `【核心必学】`
- **大白话类比**：电脑上的 Java 跑在 JVM 上，吃的是 `.class` 字节码；手机电量与内存宝贵，Android 专门造了一套更紧凑的字节码叫 **DEX（Dalvik Executable）**，把成百上千个类的字符串和常量去重打包进一个共享池里，交给现代 Android 的 **ART（Android Runtime）** 通过 AOT（安装/闲时提前编译成机器码）+ JIT（运行时即时优化）高效执行。
- **什么是 Smali？**：Smali 只是 **DEX 字节码的人类可读汇编表示**（就像 x86 汇编之于机器码）。它在结构上比机器码友好得多——采用基于寄存器的写法（`v0, v1, p0`），并且保留了清晰的类路径和方法签名。
- **使用 Android SDK 官方工具检查自家 DEX 结构**：
```bash
# 查看你自己编译的 classes.dex 统计与方法摘要（验证 R8 混淆是否生效）
dexdump -f classes.dex | head -n 40
```
- **常见避坑**：因为 DEX 字节码天然比 C/C++ 原生机器码保留了更多结构语义，**发版前是否开启了 R8 混淆、是否清除了冗余日志与调试信息**，对自家 Android App 的代码资产保护至关重要。

### 第 4 课 Android 原生层（JNI / NDK `.so`）边界与跨层调用原理 `【进阶精通】`
- **大白话类比**：Java/Kotlin 层像前厅接待（开发快、生态全），C/C++ Native `.so` 层像后厨重型加工车间（适合音视频编解码、图像滤镜、物理引擎、高性能加密算法）。两者之间靠 **JNI（Java Native Interface）** 传菜窗口沟通。
- **从二进制分析视角看 `.so`**：
  - Android `.so` 本质就是上一门课学过的标准 **Linux ELF（通常是 ARM64 `aarch64`）动态库**。
  - Java 侧声明 `external fun computeHash(data: ByteArray): ByteArray` 后，Native 侧有两种绑定方式：**静态注册**（按 `Java_包名_类名_方法名` 命名导出，在 `nm -D` 中一目了然）和 **动态注册**（在 `JNI_OnLoad` 中通过 `RegisterNatives` 绑定函数表）。
- **常见避坑**：很多开发团队把关键逻辑迁进 `.so` 就以为高枕无忧，结果忘了在 CMake/Gradle 里配置符号可见性（`-fvisibility=hidden`）与 `strip`，导致 `.so` 里几百个内部辅助函数名全部明文导出。

### 第 5 课 Android 应用签名机制（v1 / v2 / v3 / v4）与完整性保护 `【核心必学】`
- **大白话类比**：早期 v1（JAR）签名只逐个文件盖章，像给快递箱里的商品分别贴防伪标，却没封死纸箱封口；现代 **APK Signature Scheme v2 / v3** 直接对整包二进制做“真空热塑封口”，哪怕改动包里任意 1 个无关字节，安装校验立刻失败！
- **使用官方 `apksigner` 核验自家发行包签名**：
```bash
apksigner verify --verbose --print-certs app-release.apk
```
- **常见避坑**：开发团队的 **Release Keystore 签名私钥** 是 App 的“传国玉玺”——一旦泄露，攻击者就能签发同包名恶意更新包；一旦丢失，老用户再也无法覆盖升级！务必启用 Google Play App Signing 或把私钥存放在严格权限控制的 HSM / CI 加密密管中，**绝不提交进 Git 仓库**！

### 第 6 课 Android 沙箱、UID 隔离与 SELinux 权限底座 `【核心必学】`
- **大白话类比**：一部 Android 手机就像一栋高层公寓，系统给**每个安装好的 App 分配独立的 Linux UID（专属门牌钥匙）**。App A 只能读写自己 `/data/data/<包名>/` 房间里的抽屉，默认绝无权偷看 App B 的房间；外加 **SELinux 强制访问控制** 做物业安保，哪怕某个进程被攻破，也会被严格关在策略笼子里。
- **开发期最容易自毁沙箱防线的 2 个坏习惯**：
  1. 把用户隐私缓存或 Token 随手写进公共外部存储（`/sdcard/Download/` 等共享目录），导致其他具备存储权限的 App 直接读走；
  2. 把内部私有文件共享给其他 App 时不用受控的 `FileProvider` 临时授权，而是粗暴开放宽泛读写权限。
- **常见避坑**：牢记最小存储边界——业务敏感文件只放 App 内部私有目录（`context.filesDir`），密钥与令牌一律交给 **Android Keystore** 托管。

## 阶段二：iOS App 内部结构全透视（第 7–12 课）

### 第 7 课 iOS IPA 包体结构、`Info.plist` 与 Entitlements 授权清单 `【核心必学】`
- **大白话类比**：iOS 的 `.ipa` 同样是标准 ZIP 压缩包，解压后核心全在 `Payload/<AppName>.app/` 目录下：
  - **主二进制文件（Mach-O ARM64）**：整个 App 编译后的原生机器码；
  - **`Info.plist`**：相当于 Android 的清单文件，声明了 Bundle ID、版本号、相机/相册/定位隐私弹窗说明，以及 **ATS（App Transport Security）** 强制 HTTPS 策略；
  - **`Frameworks/`**：内嵌动态框架与第三方 SDK；
  - **`_CodeSignature/CodeResources`**：苹果数字签名完整性清单；
  - **`embedded.mobileprovision`**：开发者证书、允许的能力（Entitlements，如推送、Keychain 共享组、iCloud）配置文件。
- **常见避坑**：上架 App Store 前务必检查 `Info.plist` 里的 `NSAppTransportSecurity`——切忌为了省事全局配置 `NSAllowsArbitraryLoads = YES` 关掉苹果默认的 HTTPS 强制保护，否则不仅降低安全性，还可能被商店审核打回。

### 第 8 课 Objective-C Runtime 元数据 vs Swift ABI 与名称修饰 `【进阶精通】`
- **大白话类比**：
  - **Objective-C** 是高度动态的“传话筒语言”——调用方法不是直接跳死地址，而是通过 `objc_msgSend(对象, 选择器名称)` 查表发消息。因此 Mach-O 二进制的 `__DATA` / `__TEXT` 段里天然保留了大量类名、方法名（Selector）与属性元数据。
  - **Swift** 则是现代静态编译语言——方法调用大量直接静态派发或走 Witness Table，性能更高、默认暴露的动态语义更少，符号采用 Swift 特有的名称修饰（以 `$s` 开头，可用 `swift demangle` 还原）。
- **合法检查自家 iOS 构建产物**：
```bash
# 在 macOS 上用 Xcode 命令行工具检查你自己编译的二进制依赖与符号状态
otool -L MyApp.app/MyApp
swift demangle '$s5MyApp10PriceUtilsC5totalyS2iF'
```
- **常见避坑**：正因为 Objective-C 运行时元信息高度可读，iOS 开发者同样**绝不能把硬编码密钥、内部风控开关或付费逻辑写在客户端本地**，而应统一收归服务端与硬件 Keychain。

### 第 9 课 iOS 代码签名链、公平加密（FairPlay）与 App 沙箱机制 `【核心必学】`
- **大白话类比**：苹果构建了从芯片启动到 App 运行的全链路信任墙：
  1. **强制签名（Code Signing）**：非越狱正常 iOS 设备上，内核 AMFI 会核验每一页待执行的代码签名，杜绝未签名代码注入或包体篡改。
  2. **App Store 分发保护**：官方商店分发的应用经过苹果加密与签名绑定（FairPlay DRM），仅受合法账户授权的设备执行。
  3. **严格容器沙箱 + 数据保护等级（Data Protection）**：每个 App 拥有独立容器目录，并可为文件设置 `NSFileProtectionComplete`（锁屏后由硬件密钥自动加密保护）。
- **常见避坑**：虽然 iOS 系统级沙箱和签名防线非常强，但绝不代表“iOS App 可以裸奔”——客户端接口越权（IDOR）、明文密钥、不安全 WebView 与弱后端鉴权，在 iOS 上一样会被正常网络请求直接打穿！

### 第 10 课 跨平台框架（Flutter / React Native / Unity / 小程序）打包后长什么样？ `【核心必学】`
- **大白话类比**：越来越多现代 App 不是纯原生写的，理解主流跨平台框架的产物形态，才能在发版审计时“查对地方”：
  - **Flutter**：发布版（Release）把 Dart 代码 AOT 编译进原生库 `libapp.so`（Android）或 `App.framework`（iOS），搭配引擎库 `libflutter.so`；切记上线编译加 `--obfuscate --split-debug-info=...` 混淆并分离符号。
  - **React Native / Electron / Hybrid**：核心业务打包在 JS Bundle（如 `index.android.bundle` 或 Hermes 字节码 `.hbc`）与本地静态资源里——最容易出现“前端环境变量把密钥打进 JS 包”的事故！
  - **Unity 移动游戏**：主流采用 **IL2CPP** 把 C# 转为 C++ 再编成 `libil2cpp.so`，配合 `global-metadata.dat` 存放类型元数据。
- **常见避坑**：做 React Native / Hybrid App 上线前，**一定拿文本搜索扫一遍打包产物里的 JS Bundle**，确认没有误把测试环境密钥、内部管理员接口地址或 `.map` SourceMap 源码映射文件一起打进了正式安装包。

### 第 11 课 移动 App 通信安全基线：TLS 1.3、证书校验与防中间人风险认知 `【核心必学】`
- **大白话类比**：手机连公共咖啡馆 Wi-Fi 就像在嘈杂广场上寄明信片。如果不走 HTTPS（TLS 加密），旁边任何控制路由器的中间人都能把账单、登录态看得一清二楚甚至中途调包。
- **Android 与 iOS 官方推荐通信加固配置**：
  - **Android `network_security_config.xml`**：显式禁止明文流量（`cleartextTrafficPermitted="false"`），正式版只信任系统受信任 CA（不信任用户手动安装的第三方根证书，防止普通用户在公共网络误装恶意描述文件导致流量被窃听）。
  - **iOS ATS（App Transport Security）**：保持默认开启 TLS 1.2+ 与强密码套件。
  - **关于证书锁定（Certificate Pinning）的架构权衡**：高敏金融/支付 App 可谨慎采用公钥固定（HPKP/Pinning）+ **主备双公钥 + 云端平滑轮换预案**；普通业务若运维不成熟盲目写死单张即将过期证书，到期瞬间会导致全网老版本 App 集体断网白屏。
- **常见避坑**：开发测试期为了用合法代理工具抓自己 App 的接口联调，常见做法是在 Android `debug` 构建变体里配独立的 `src/debug/res/xml/network_security_config.xml`，绝不把放宽证书校验的配置写进 `main` 正式分支。

### 第 12 课 客户端“永不可信”原则：从防守视角看懂动态分析与篡改风险 `【核心必学】`
- **大白话类比**：很多新手开发不理解：“我明明把 App 编译成二进制了，为什么架构师还反复强调不能在客户端算钱、不能在客户端判 VIP？”
- **用大白话讲透背后的原理（纯防御认知，不教攻击/绕过）**：
  - 无论客户端多复杂，它终究运行在**用户完全掌控的物理手机与操作系统上**。在安全威胁建模里，专业架构师默认假设攻击者可以观察手机发出的网络报文，也可以在受控测试机上观察 App 的运行内存与函数返回值（即行业常说的**动态分析 / 运行时插桩风险模型**）。
  - 因此，如果一个 App 的购买逻辑是“客户端验证通过 → 给后端发 `{isVip: true}`”，那就等于让顾客自己填购物小票金额，再怎么给客户端加厚外壳都是治标不治本！
- **唯一治本架构**：**客户端只负责采集用户意图并展示结果；一切权限判定、余额扣减、优惠券核销、防重放与风控决策，100% 放在受控后端服务器完成！**
- **常见避坑**：搞懂“客户端永不可信”这一条，你就超过了一大半只顾埋头画页面、却把致命信任边界留给客户端的普通开发者！

## 阶段三：主流移动分析技术与自有 App 合规自检实战（第 13–18 课）

### 第 13 课 Android Studio 官方利器：APK Analyzer 零门槛深度体检 `【核心必学】`
- **大白话类比**：想检查自家 Android 正式包有没有“带病上架”，根本不用到处找来路不明的第三方工具——Android Studio 官方菜单 `Build → Analyze APK...` 就是最权威、最直观的可视化 X 光机。
- **用 APK Analyzer 必做的 5 项发版体检**：
  1. **看体积占比**：揪出不小心打进去的 20MB 未压缩大图或冗余架构 `.so`（如不必要的 `x86` 模拟器库）；
  2. **查 `AndroidManifest.xml` 合并结果**：很多时候不是你自己写了危险权限，而是**某个第三方 SDK 偷偷合并进来了 `READ_PHONE_STATE` 或多余 `exported="true"` 组件**。
  3. **查 `classes.dex` 方法数与混淆效果**：点开包名确认业务类名已按 R8 规则变成 `a/b/c`，且内部测试类已被裁剪删除；
  4. **对比两个版本 APK（Compare with Previous APK）**：一眼揪出本次发版意外新增的依赖与权限变更。
- **常见避坑**：每次发版前花 2 分钟点开 `Analyze APK` 看一眼最终合并后的 `AndroidManifest.xml`（Merged Manifest），能提前拦截 80% 的应用商店隐私合规拒审。

### 第 14 课 自动化静态安全审计框架认知：MobSF（仅限自有/授权包） `【核心必学】`
- **大白话类比**：手动翻几百个配置项容易眼花遗漏。**MobSF（Mobile Security Framework）** 是全球开源社区最主流的自动化移动应用静态安全审计平台，专门帮研发和安全团队在本地 CI 里把自家刚打包好的 `.apk` / `.ipa` 自动过一遍体检报告。
- **本地断网/回环安全启动方式（仅审计你自己的包）**：
```bash
# 仅绑定本机 127.0.0.1，绝不对公网暴露审计后台！
docker run --rm -it -p 127.0.0.1:8000:8000 opensecurity/mobile-security-framework-mobsf:latest
```
- **体检报告最值得关注的 5 大类真问题**：
  - 高危清单项（`debuggable=true`、导出组件未加权限）；
  - 疑似硬编码密钥/高熵字符串（AWS Key、私有 Token、测试密码）；
  - 弱密码学调用（硬编码 AES 密钥、ECB 模式、不安全 `Random`）；
  - 不安全 WebView 配置与明文 HTTP URL 残留；
  - 二进制编译安全选项检查（PIE / Stack Canary / ARC 状态）。
- **常见避坑**：任何自动化扫描工具都有误报（False Positives）！拿到报告后必须结合自家源码逐条人工复核，切忌把工具分数当成绝对真理，也绝不要用它扫描未经授权的第三方商业软件。

### 第 15 课 第三方 SDK 隐私合规与供应链审计实战 `【核心必学】`
- **大白话类比**：现代 App 往往像“拼装车”——集成了统计、推送、支付、地图、广告、客服十几个第三方 SDK。哪怕你自己一行违规代码都没写，只要某个老版本 SDK 在用户点“同意隐私政策”之前就偷偷采集了设备序列号或剪切板，吃监管通报和下架罚单的依然是你的 App！
- **发版前 SDK 合规审查四步法**：
  1. **建全量台账**：记录每个 SDK 的准确版本号、供应商、官网隐私政策链接、声明收集的字段清单；
  2. **延迟初始化铁律**：在用户明确点击隐私弹窗“同意”按钮前，**严禁调用任何第三方 SDK 的 `init()`**；
  3. **核对 Merged Manifest 权限**：删掉无用 SDK 偷偷注入的敏感权限（必要时在 Gradle 中用 `tools:node="remove"` 显式剔除）；
  4. **锁死依赖版本与哈希校验**：定期通过 Dependency Check / Gradle Verification Metadata 排查已知 CVE 漏洞组件。
- **常见避坑**：切忌直接把网上搜来不知来源的 `.aar` / `.jar` / `.xcframework` 二进制包拖进 `libs/` 目录——所有第三方 SDK 一律从官方 Maven Central / CocoaPods / SwiftPM / 官方签名仓库引入。

### 第 16 课 WebView 与 Deep Link（URL Scheme / App Links）安全防线 `【进阶精通】`
- **大白话类比**：App 里的 **WebView** 就像在自家客厅开了一扇通往互联网的窗户；**Deep Link** 就像允许外部短信/浏览器喊一嗓子直接把用户领进 App 某个房间。如果窗户没装防盗网、门口不核对来客身份，风险就会从网页侧直接穿透进原生 App。
- **WebView 安全加固五条军规**：
  1. **白名单域控制**：仅允许自有可信 HTTPS 域名加载带原生 JSBridge 能力的页面，第三方外链一律跳系统浏览器或剥离 JSBridge；
  2. **关闭危险文件访问**：Android 显式设置 `setAllowFileAccess(false)`、`setAllowFileAccessFromFileURLs(false)`、`setAllowUniversalAccessFromFileURLs(false)`；
  3. **最小化 JSBridge 暴露**：仅向可信页面暴露必要接口，严禁暴露通用“读取本地任意文件”或“静默发任意带鉴权请求”接口；
  4. **严格校验证书错误**：`onReceivedSslError` 回调中**严禁写死 `handler.proceed()` 忽略证书错误**（这是最常见的高危扣分项）；
  5. **Deep Link 参数校验**：对所有通过 URL Scheme / Universal Links / App Links 传入的跳转 URL 和参数做严格域名白名单校验，防止开放重定向或越权触发敏感操作。
- **常见避坑**：`onReceivedSslError` 里顺手写一句 `handler.proceed()` 会让整个 WebView 的 HTTPS 加密形同虚设，而且会被 Google Play 自动化扫描直接拒审。

### 第 17 课 本地数据安全存储：Android Keystore 与 iOS Keychain 正确姿势 `【核心必学】`
- **大白话类比**：把用户的登录 Refresh Token 或加密密钥明文写进 `SharedPreferences` XML、SQLite 普通表或 `UserDefaults` plist，就像把家门备用钥匙直接压在门口脚垫底下。
- **双端官方硬件级安全存储方案**：
  - **Android**：使用 **Android Keystore System** 生成受硬件安全模块（TEE / StrongBox）保护的不可导出密钥，结合 AES-GCM 加密敏感本地数据；严禁把令牌、密码打印进 `Log.d()`（正式版用 R8 移除 `Log.v/d`）。
  - **iOS**：敏感凭据一律存入 **iOS Keychain**，按需配置合适的访问级别（如 `kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly` 防未授权设备迁移恢复）；同时注意应用切入后台时对含隐私界面的截屏做模糊遮罩（防止系统任务切换器缓存敏感页面快照）。
- **常见避坑**：日志泄露是最容易被忽略的本地数据漏洞！一定在 CI/代码评审里检查有没有把 `Authorization` Header、手机号、身份证或银行卡号随手 `print` / `NSLog` / `Log.i` 进了系统日志。

### 第 18 课 交互实验室：APK / IPA 包体解剖与 OWASP MASVS 上线安全自检 `【核心必学】`
- **动手提示**：在下方离线工具中切换「Android APK 解剖」「iOS IPA 解剖」复习核心文件职责，并进入「OWASP MASVS 上线自检」逐项打钩评估你的移动项目安全水位。
<!-- WIDGET:mobile_masvs_auditor -->
- **常见避坑**：OWASP MASVS（Mobile Application Security Verification Standard）是全球移动安全领域最权威的开源标准——把它的 L1（通用基础安全）和 L2（金融/高敏纵深安全）当成发版 Checklist，比听任何零散偏方都靠谱。

## 阶段四：线上崩溃符号化还原、DBI/Frida 防御认知与纵深安全加固（第 19–26 课）

### 第 19 课 Android R8 / ProGuard 混淆配置与实战避坑 `【核心必学】`
- **大白话类比**：Android 官方内置的 **R8** 就像一位同时干三份活的精明管家：**代码裁剪（Shrinking）** 扔掉没用的废代码、**资源压缩** 删掉没用到的图片、**名称混淆（Obfuscation）** 把清晰的业务类名/方法名改成短字母 `a/b/c`，既减小包体又大幅提升静态阅读门槛。
- **标准 `build.gradle.kts` 开启示例**：
```kotlin
buildTypes {
    release {
        isMinifyEnabled = true
        isShrinkResources = true
        proguardFiles(
            getDefaultProguardFile("proguard-android-optimize.txt"),
            "proguard-rules.pro"
        )
    }
}
```
- **常见避坑**：开启 R8 后最常见的翻车不是安全问题，而是 **JSON 序列化（Gson/Moshi）或反射类字段被混淆改名导致线上解析崩盘**！务必只给真正需要反射的数据模型加精确 `@Keep` 规则，**切忌偷懒在 `proguard-rules.pro` 里写 `-keep class com.mycompany.** { *; }` 把整个自家业务包全都排除在混淆之外**（那等于白开了）。

### 第 20 课 线上崩溃堆栈还原（De-obfuscation）：`retrace`、`ndk-stack` 与 `atos` `【核心必学】`
- **大白话类比**：正式包开启混淆和符号剥离后，线上报错发回来的崩溃日志全是天书般的 `at a.b.c(SourceFile:12)` 或裸内存地址 `0x0000000104a8c320`。只有拿出构建流水线妥善保存的“密码本”，才能一秒翻译回精准源码行号！
- **三大场景官方还原命令**：
  1. **Android Java/Kotlin（R8 `mapping.txt`）**：使用 Android SDK 自带 **`retrace mapping.txt crash_stack.txt`** 还原真实类名与行号；
  2. **Android Native `.so`（Tombstone / Crash 地址）**：使用 NDK 自带 **`ndk-stack -sym ./obj/local/arm64-v8a/ -dump crash.log`**；
  3. **iOS Mach-O（`.dSYM` 符号包）**：在 macOS 上使用 **`atos -arch arm64 -o MyApp.app.dSYM/Contents/Resources/DWARF/MyApp -l <load_address> <crash_address>`**。
- **常见避坑**：`mapping.txt`、未剥离的 `.so` 和 `.dSYM` 都与**每一次精确构建强绑定**（哪怕改了一行注释重新编译都对不上号），必须在 CI 打包成功那一刻自动按 `versionCode + buildUUID` 归档进内部监控平台。

### 第 21 课 设备与应用完整性校验：Google Play Integrity 与 Apple App Attest `【进阶精通】`
- **大白话类比**：过去很多团队喜欢在 App 里自己手写一堆土办法判断“手机是不是被改了、包是不是正版”，结果极易误杀正常用户且难以维护。如今苹果和谷歌都提供了由**手机底层安全芯片 + 官方云端背书**的权威完整性服务：
  - **Google Play Integrity API**：由 Google 服务器签发加密判定令牌，告诉你的后端“请求是不是来自未经篡改的正版安装包与通过基础完整性校验的 Android 设备”；
  - **Apple App Attest & DeviceCheck**：依托苹果 Secure Enclave 硬件安全隔区生成不可伪造密钥，由苹果官方背书证明请求确实源自合法签名的正版 iOS App 实例。
- **架构落地黄金原则**：验证令牌**必须在你的后端服务器完成验签与业务风控决策**（如对高风险请求触发二次验证或限流，绝不盲目一刀切误伤无辜老机型用户），且每次校验绑定服务端下发的一次性随机 `nonce` 防重放。
- **常见避坑**：Play Integrity 和 App Attest 是强有力的**风控加分项**，但依然不能替代基本的服务端鉴权、限流与防越权校验。

### 第 22 课 蓝队视角：可疑移动样本（恶意 APK）的合规静态取证流程 `【进阶精通】`
- **大白话类比**：个人手机或企业员工收到一条“点击下载查快递 / 查话费”的陌生 `.apk` 链接，蓝队安全分析师如何在**完全不安装到真机**的前提下，5 分钟看穿它是不是木马？
- **安全零风险静态初筛 5 步法（在隔离 Linux 虚拟机中操作）**：
  1. 计算 `SHA256` 哈希并查验签名证书信息（正规大厂 App 签名证书长期稳定一致，山寨仿冒包签名主体瞬间露馅）；
  2. 用 `aapt2 dump permissions` 核对权限是否与宣称功能严重不符（例如一个“手电筒”或“PDF 阅读器”却申请读取短信 `READ_SMS`、无障碍服务 `BIND_ACCESSIBILITY_SERVICE` 和后台开机自启）；
  3. 检查 `AndroidManifest.xml` 中是否隐藏桌面图标、注册高频短信监听或设备管理器权限；
  4. 提取 `classes.dex` 与资源中的域名、IP 和硬编码外传地址，整理为可拦截的网络 IOC；
  5. 结合威胁情报平台比对哈希并输出预警通报，提醒用户切勿安装非官方商店来源的未知包。
- **常见避坑**：日常生活中最实用的一条防骗护身符——**永远只从官方应用商店（App Store / 手机品牌官方商店 / Google Play）下载 App，绝不听信陌生客服或短信链接去关闭手机安全提醒、手动安装陌生 `.apk` 或未知企业描述文件！**

### 第 23 课 主流动态插桩技术（DBI）与 Frida 原理：架构剖析与严格合法边界 `【进阶精通】`
- **大白话类比**：平时排查自己写的 App 或桌面程序，如果想看某个函数到底被调了几次、传了什么参数，传统办法是改源码加 `print` 日志再重新编译安装，费时费力。**动态二进制插桩（DBI, Dynamic Binary Instrumentation）** 就像给自家水管临时夹上一个**外置透明流量计**——无需修改源代码重新编译，就能在自有测试进程运行时实时观测函数调用过程。**Frida** 正是目前移动安全与研发排障领域最知名的开源 DBI 工具集。
- **面试常问：Frida 核心架构长什么样？**（概念全透视）：
  1. **底层插桩引擎（Gum）**：负责在目标架构（ARM64 / x86-64）上以极低开销挂载探针；
  2. **两种合法集成方式**：
     - **`frida-gadget`（研发 QA 最推荐）**：在**你自己编译的 Debug / QA 测试包**里主动引入官方动态库，无需 Root 或越狱手机即可对自家测试 App 做只读调用观测与性能诊断；
     - **受控隔离测试机模式（`frida-server`）**：在自有/授权的独立隔离测试机或蓝队取证虚拟机中，通过 USB 与本机 Python/CLI 通信进行观测。
  3. **脚本化控制层**：通过简洁的 JavaScript / Python 接口驱动只读探针（官方自带命令行工具 `frida-trace` 开箱即可按函数名模式自动追踪调用轨迹）。
- **必须死守的法律与职业红线**：
  - **绝对禁止**把 Frida 用于任何非自有、未获书面授权的第三方商业 App 或游戏——包括但不限于：绕过他人证书校验（SSL Pinning）、绕过 Root/越狱或防作弊检测、修改会员/付费/积分返回值、或窃取他人商业算法！
  - **正当合法用途**：① 排查你自己编写的程序/App 疑难 Bug 与性能瓶颈；② 审核自家 Debug 包中第三方 SDK 是否在用户同意隐私政策前违规调用敏感系统 API；③ 蓝队在断网隔离沙箱中观察恶意样本的动态行为。
- **常见避坑**：面试官问“你了解 Frida 吗？”，不要停留在非授权破解视角。把 **DBI 底层原理 + `frida-gadget` 合规 QA 自检 + 正向架构如何防客户端被插桩篡改** 三点讲透，更符合企业工程视角。

### 第 24 课 Frida 正当工程实践与“防插桩篡改”正向架构设计 `【进阶精通】`
- **大白话类比**：就像车厂安全测试员用专业传感器测自家样车碰撞表现，再用测试结果把车身大梁焊得更结实——懂 DBI 的终极目的，是**自检自家产品合规性**与**把业务安全架构做到不怕客户端被观测**。
- **正当场景 1：用官方 `frida-trace` 对你自己编译的小程序做只读调用追踪（100% 合法自有代码）**：
```bash
# 仅针对第 1 门课你自己编译的本地演示程序 ./hello_debug（只读观察函数调用，不改任何逻辑）
frida-trace -i "add_bonus" -f ./hello_debug
```
- **正当场景 2：自家 App 上线前的“隐私合规自查”**：
  - 在自有 Android/iOS Debug 测试机上，通过只读观测确认：在用户点击隐私弹窗“同意”按钮前，App 及其集成的第三方 SDK **零调用**定位、通讯录、剪贴板或设备标识读取接口——这是国内大厂移动合规团队极高频的正规工程实践！
- **正向架构深入：面对运行时动态插桩风险，真正的防守该怎么做？**
  1. **架构治本（最重要！）**：牢记“客户端永不可信”——所有金额计算、订单状态、VIP 权益、接口鉴权与风控决策 100% 放在受控后端服务器完成，哪怕客户端内存完全透明，也无法篡改业务核心结果；
  2. **平台级硬件背书**：高敏金融/核心接口接入 **Google Play Integrity API** 或 **Apple App Attest**，由硬件安全隔区与云端联合评估客户端环境完整性，后端结合风控分级处置（如触发二次验证或限流）；
  3. **避免沉迷脆弱的纯本地猫鼠对抗**：不要把核心安全寄托在客户端堆砌一堆影响稳定性的本地检测代码上，而应以 **服务端权威校验 + 短期令牌 + 接口防重放 + 异常风控审计** 作为主防线。
- **常见避坑**：永远不要在正式上架的 Release 安装包里误留 `frida-gadget` 或调试符号！务必通过 Gradle / Xcode 的 `debugImplementation` / Debug Build Configuration 严格隔离，确保 Release 包干干净净。

### 第 25 课 从零基础到深入：构建你的合规二进制与移动安全知识树 `【核心必学】`
- **回顾三门课贯通的完整能力地图**：
  - **零基础启蒙（课程 1）**：彻底扫清黑话与法律盲区 → 懂进制、大小端、编译链接与五大文件魔数 → 会拿自有 C 程序做基础静态观察；
  - **电脑端深入（课程 2）**：吃透 PE / ELF / Mach-O 与 x86-64 / ARM64 汇编读图 → 熟练使用 Ghidra + GDB / LLDB / WinDbg 做崩溃排障与隔离沙箱恶意样本取证（YARA）→ 掌握 ASLR/DEP/Canary/CFI 现代防御体系；
  - **移动端深入（课程 3）**：吃透 Android APK/DEX/SO 与 iOS IPA/Mach-O → 用 APK Analyzer / `aapt2` / `otool` / MobSF / 合规 DBI（Frida）做自有 App 合规体检 → 落地 R8 混淆、崩溃符号化、Keystore/Keychain、TLS 与 OWASP MASVS 纵深防线。
- **持续进阶的 3 条正规深耕方向**：
  1. **系统与编译器底层工程**（深入 LLVM、OS 内核、性能与极端 Crash 根因分析）；
  2. **蓝队威胁情报与恶意软件取证**（DFIR、YARA/Sigma 狩猎、自动化沙箱工程）；
  3. **企业应用安全架构师（AppSec / Mobile Sec）**（DevSecOps 左移、SDK 供应链治理、零信任客户端与服务端联合防护）。

### 第 26 课 毕业演练：给自己的移动项目完成一次 OWASP MASVS 发版安全审计 `【求职考证】`
- **动手闭环清单（仅针对你自己编写的 Android 或 iOS 演示项目）**：
  1. 打出一个正式 Release 包（开启 R8 / 符号剥离），并独立归档 `mapping.txt` 或 `.dSYM`；
  2. 用官方 `APK Analyzer` / `aapt2`（或 `otool` / `codesign`）核验最终包体清单：`debuggable=false`、零非必要导出组件、无硬编码敏感密钥、仅信任 HTTPS；
  3. 模拟一条混淆后的崩溃堆栈，用 `retrace` 或 `atos` 结合归档符号文件成功还原出原始源码文件名与行号；
  4. 对照本课第 18 课的 OWASP MASVS 自检器，输出一份 1 页纸的《发版前安全与合规自检报告》。

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：只审计自己 App 的源码清单与资源，定位调试、明文流量、导出组件和硬编码秘密，并映射为 MASVS 发布门禁。

**Lv1｜零基础最小版（10 分钟跑通）**

最低版本：`Python 3.12+`、Android SDK `35+`（仅检查自有源码和自建测试包，不绕过第三方软件保护）。

建目录（exact 命令）：

```bash
# 本脚本只生成/检查演示目录，不触碰已安装的第三方 App
# 合成最小自有工程，目录只落在当前演练仓库内
mkdir -p mobile-hardening/app/src/main/res/values \
  mobile-hardening/app/src/main/res/xml \
  mobile-hardening/policy mobile-hardening/scripts mobile-hardening/reports
cd mobile-hardening
```

准备最小自有配置：

```bash
# Manifest 明确关闭调试、备份与明文流量，供后续静态扫描
cat > app/src/main/AndroidManifest.xml <<'XML'
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="com.example.lab">
  <uses-permission android:name="android.permission.INTERNET" />
  <application android:allowBackup="false"
      android:debuggable="false"
      android:usesCleartextTraffic="false"
      android:networkSecurityConfig="@xml/network_security_config">
    <activity android:name=".LoginActivity" android:exported="true"
        android:permission="com.example.lab.permission.INTERNAL" />
    <service android:name=".SyncService" android:exported="false" />
  </application>
</manifest>
XML
cat > app/src/main/res/values/strings.xml <<'XML'
<resources>
  <string name="app_name">Own Lab</string>
  <string name="api_base">https://api.example.invalid</string>
</resources>
XML
# 网络安全配置只允许 TLS，清单中的开关再指向该文件形成双保险
cat > app/src/main/res/xml/network_security_config.xml <<'XML'
<network-security-config>
  <base-config cleartextTrafficPermitted="false" />
</network-security-config>
XML
```

完整代码 `scripts/audit_source.py`：解析 XML、检查组件与秘密，输出纯 JSON 且不打印秘密值。

```python
from pathlib import Path
import json
import re
import sys
import xml.etree.ElementTree as ET
ANDROID = "{http://schemas.android.com/apk/res/android}"
SECRET_NAME = re.compile(r"(token|secret|password|api[_-]?key)", re.I)

def main() -> None:
    # 根目录由参数传入，默认只扫描当前自有源码树
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "app/src/main")
    findings: list[dict] = []
    manifest = ET.parse(root / "AndroidManifest.xml").getroot()
    app = manifest.find("application")
    assert app is not None, "missing application"

    if app.get(ANDROID + "debuggable") == "true":
        # 可调试包会暴露 attach 与内存检查面，发布前必须为零
        findings.append({"id": "debuggable", "severity": "high"})
    if app.get(ANDROID + "usesCleartextTraffic") == "true":
        findings.append({"id": "cleartext", "severity": "high"})
    if app.get(ANDROID + "allowBackup") == "true":
        findings.append({"id": "allow_backup", "severity": "medium"})

    for tag in ("activity", "service", "receiver", "provider"):
        for node in app.findall(tag):
            # 只有 exported=true 且没有权限保护才构成高风险入口
            exported = node.get(ANDROID + "exported") == "true"
            protected = bool(node.get(ANDROID + "permission"))
            if exported and not protected:
                findings.append({
                    "id": "exported_unprotected",
                    "severity": "high",
                    "component": node.get(ANDROID + "name"),
                })

    strings = ET.parse(root / "res/values/strings.xml").getroot()
    for item in strings.findall("string"):
        name = item.get("name", "")
        value = (item.text or "").strip()
        if SECRET_NAME.search(name) and len(value) >= 8:
            if not value.startswith("REPLACE_WITH_"):
                findings.append({
                    "id": "secret_like",
                    "severity": "high",
                    "name": name,
                })

    config = ET.parse(root / "res/xml/network_security_config.xml").getroot()
    # 同时检查显式清单开关和网络安全配置，防止只修一半
    base = config.find("base-config")
    if base is None or base.get("cleartextTrafficPermitted") != "false":
        findings.append({"id": "cleartext", "severity": "high"})

    high = sum(item["severity"] == "high" for item in findings)
    medium = sum(item["severity"] == "medium" for item in findings)
    print(json.dumps(
        {"findings": findings, "high": high, "medium": medium},
        ensure_ascii=False, separators=(",", ":"),
    ))
    if high:
        raise SystemExit(2)

if __name__ == "__main__":
    main()
```

运行命令与预期输出：

```bash
python scripts/audit_source.py app/src/main
```

```text
{"findings":[],"high":0,"medium":0}
```

真实报错：把二进制 APK 直接交给 `ET.parse` 会出现 `xml.etree.ElementTree.ParseError: not well-formed (invalid token): line 1, column 0`。修法：审计源码清单，或先用 `aapt2 dump xmltree APK --file AndroidManifest.xml` 导出可读 XML 后再解析。

**Lv2｜进阶升级（正规大厂目录结构）**

```text
mobile-hardening/
├── app/src/main/AndroidManifest.xml     # 组件与权限基线
├── app/src/main/res/xml/network_security_config.xml
├── policy/masvs_policy.json             # 控制项与阻断规则
├── scripts/audit_source.py              # 风险静态扫描
├── scripts/masvs_gate.py                # 映射、阻断与脱敏报告
└── .github/workflows/android.yml        # 静态门禁与发布阻断
```

关键增量 `masvs_gate.py`：把扫描发现映射到 5 项 MASVS 控制，生成不携秘密值的准入门禁报告。

```python
from pathlib import Path
import json
import sys

def main() -> None:
    # 策略和审计结果都来自受控 JSON，不使用动态表达式执行
    policy = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    audit = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    report_path = Path(sys.argv[3])
    findings = audit.get("findings", [])
    controls = []
    for control, rule in sorted(policy.items()):
        # 将每类发现映射到唯一 MASVS 控制，便于报告定位
        matched = [item for item in findings if item["id"] == rule["finding"]]
        blocked = bool(matched) and bool(rule["block"])
        controls.append({
            "control": control,
            "finding": rule["finding"],
            "matches": len(matched),
            "blocked": blocked,
        })
    blocked = any(item["blocked"] for item in controls)
    report = {
        "controls": controls,
        "finding_count": len(findings),
        "blocked": blocked,
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    # 报告只写控制项和数量，不回填秘密值或原始字符串
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "controls": len(controls),
        "blocked": blocked,
        "findings": len(findings),
    }, separators=(",", ":")))
    if blocked:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
```

创建策略并运行门禁：

```bash
cat > policy/masvs_policy.json <<'JSON'
{
  "MASVS-CODE-1": {"finding": "debuggable", "block": true},
  "MASVS-NETWORK-1": {"finding": "cleartext", "block": true},
  "MASVS-PLATFORM-1": {"finding": "exported_unprotected", "block": true},
  "MASVS-STORAGE-1": {"finding": "secret_like", "block": true},
  "MASVS-STORAGE-2": {"finding": "allow_backup", "block": true}
}
JSON
python scripts/audit_source.py app/src/main > reports/audit.json
python scripts/masvs_gate.py policy/masvs_policy.json reports/audit.json reports/gate.json
```

```text
{"controls":5,"blocked":false,"findings":0}
```

**Lv3｜准上线加固（Production Readiness Gate）**

- **资产与密钥隔离**：只审计自有源码、测试构建或书面授权 App；签名 keystore、真实 API Key 和客户数据不入库，CI 以掩码 Secret 注入并在报告中隐藏值。
- **可观测与追踪**：扫描输出含 `run_id`、APK/源码 SHA-256、规则版本、控制项与耗时；账号、令牌、证书指纹按需脱敏，报告只存组件名和规则 ID。
- **稳定性与超时**：XML/AAPT 解析设置文件大小上限与超时，二进制不直接按文本读取；同一提交重复扫描结果一致，缓存键包含源码哈希与规则版本。
- **安全边界**：禁止给第三方 APK 打补丁、Hook 授权/防篡改或绕过商店校验；加固只在自有源码构建，发布使用 release 签名和网络安全配置。
- **CI 与回滚**：PR 运行静态检查、单元测试与 MASVS 门禁；任一 high 阻断发布，签名包与映射文件保留版本，回退上一已审核包并重新扫描。
- **验收**：①5 项控制修复前后各复测一次，high 项从检出变为 0；②二进制包扫描确认 0 硬编码密钥，TLS 校验与导出组件拒绝路径生效。
- **简历**：示例写法（按审计台账替换数值）：完成 9 个自有移动包 MASVS 审计，修复 17 项配置/存储风险，静态检查 0 密钥残留，发布门禁拦截率 100%。

## 附录与自测

### 附录 A：官方权威标准与文档入口
- OWASP MASVS / MASTG（全球最权威移动应用安全标准与指南）：`https://mas.owasp.org/`
- Android 官方安全最佳实践与 R8 混淆文档：`https://developer.android.com/privacy-and-security/security-best-practices`
- Android Studio APK Analyzer 官方指南：`https://developer.android.com/studio/debug/apk-analyzer`
- Apple 平台安全官方白皮书（代码签名 / Keychain / 沙箱 / App Attest）：`https://support.apple.com/guide/security/welcome/web`
- MobSF 官方开源项目（本地合法静态审计框架）：`https://github.com/MobSF/Mobile-Security-Framework-MobSF`
- Frida 官方文档（开源动态插桩 DBI 框架，仅限自有/授权测试与防御研究）：`https://frida.re/docs/home/`

#### R3 定向补强 · mobile-app-analysis-hardening-course

##### 反适用边界：什么时候不要用
加壳、混淆、root/模拟器检测都不是安全边界，攻击者仍可在自有设备调试，加入过严检测还会阻止无障碍与正常老设备。关键授权与密钥判断应由服务端每次完成，客户端检测只提高成本。TLS pinning 若没有安全更新和证书轮换，会在证书到期时把全部用户锁死；改用标准网络安全配置与可控备用信任。不要把令牌硬编码进 native 库、用自写加密隐藏敏感值或反调试伪装成隐私保护。防截图不能防外部相机，敏感页面最快是别展示不必要数据。

##### 官方工具清单
- **Android Studio APK Analyzer / 官方 Network Security Config**：核对组件、权限、native 库和信任配置，发布前作用域最小。
- **OWASP MASVS/MASTG 官方指南**：以自建版本做基线审查，区分 L1 常规与高风险场景，不以检测器评分当认证。
- **MobSF 官方文档（部署于隔离环境）**：只扫自有 APK/IPA；上传第三方包可能含未公开代码和个人数据。
- **Android/iOS 官方 Keystore/Keychain、生物识别与隐私 API**：敏感值用平台保护存储，退出时清会话，失败回退不泄露。
- **崩溃/遥测官方工具**：生产符号保留受控，日志不记录令牌与原文。

##### 结构图解：分层而不靠单点隐藏
```text
┌──────────────────────────┐
│ 服务端授权/费率/签名     │
│          │               │
│          ▼               │
│ 传输：受信网络与轮换     │
│          │               │
│          ▼               │
│ 应用：最小数据/密钥存储  │
│          │               │
│          ▼               │
│ 响应检测→降级/上报/退出  │
└──────────────────────────┘
```

##### 最小实践闭环：一次自有包加固
给示例应用先做无保护基线：导出组件、备份、日志、证书 pin 与本地数据库。然后逐项最小化权限、关闭不必要导出、敏感值移平台安全存储、服务端加限流与授权，检测仅作为风险信号。完成证据包括加固前后静态与运行结果、合法无障碍/旧设备仍可用、证书轮换演练、root 设备不泄露也不误伤、权限拒绝流程、遥测不含敏感数据；不得发布针对他人应用的绕过插件。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. **每次发版前必做“解压自查 3 分钟”**：把自家最终要上架的 Release `.apk` / `.ipa` 拖进 APK Analyzer 或用 `strings` 扫一遍，专查测试域名、调试开关、硬编码密钥和 SDK 偷偷加进来的权限，能避开 90% 的低级安全与审核翻车。
2. **混淆规则切忌“一刀全放行”**：看到 R8 报错就写 `-keep class com.mycompany.** { *; }` 等于花精力开了一个空壳开关；只精准保留反射/序列化实体类，且发版完务必点开 `classes.dex` 亲眼确认混淆真的生效了。
3. **永远把敏感秘密留在服务端和硬件安全区**：客户端只存短期会话令牌并交由 Android Keystore / iOS Keychain 保管，日志上线前强制脱敏，CI 自动把 `mapping.txt` / `.dSYM` 按版本号入库留底。

### 二、新人最常「交学费」常见问题与排查顺序
> ⚠️ 常见问题：开发图省事把第三方支付商户私钥或云对象存储管理员 AK 写死在 `BuildConfig` 或 `strings.xml` 里发上了应用商店，上线不到两小时就被自动化脚本扫出密钥并刷爆账单；或者发版没留存 `mapping.txt` / `.dSYM`，大面积线上闪退后满屏 `a.b.c` 根本查不出哪行崩了。排查顺序：① 第一时间登录云控制台/支付后台**立刻吊销并轮换泄露密钥**（仅发新版本 App 没用，老包已经流在外面）；② 紧急重构架构改为后端签发短期 STS 临时凭证；③ 强制把密钥扫描（`gitleaks`）和符号表自动归档写入 CI 必经卡口。

### 三、随身工具箱与老手组合口诀
- Android 官方三件套：Android Studio APK Analyzer + `aapt2` / `apksigner` + `retrace` / `ndk-stack`
- iOS 官方三件套：Xcode Organizer + `otool` / `codesign` / `swift demangle` + `atos`
- 开源安全标准与本地自检：OWASP MASVS/MASTG 清单 + 本地回环 `127.0.0.1` MobSF

> **组合用法口诀**：清单权限先体检 → 密钥明文全清零 → 混淆签名留符号 → 权威校验归云端。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`APK`** | Android Package | Android 应用安装包（`.apk`） |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`OWASP`** | Open Worldwide App. Security Project | 权威 Web 安全组织，每年发布常见漏洞清单 Top 10 |
| **`HTTPS`** | HTTP Secure | 加了 TLS 锁的加密网页协议，防窃听防篡改 |
| **`Mach-O`** | Mach Object | macOS / iOS 可执行程序与动态库格式 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`NDK`** | Native Development Kit | 在 Android 里编译 C/C++ 原生库的工具包 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`ELF`** | Executable and Linkable Format | Linux / Android 可执行程序与 `.so` 动态库格式 |
| **`SELinux`** | Security-Enhanced Linux | Linux/Android 强制访问控制安全护栏 |
| **`JNI`** | Java Native Interface | 让 Java/Kotlin 与 C/C++ 原生库互相调用的桥梁 |
| **`AES`** | Advanced Encryption Standard | 主流对称加密标准：同一密钥加解密，速度快 |
| **`XML`** | eXtensible Markup Language | 尖括号成对标签的结构化数据格式（Android 布局常用） |


### 精通级毕业验收项目与交付标准（移动 App 结构分析、合规审计与安全加固实战（Android / iOS））

- **综合实战任务**：仅在授权样本/自有程序上完成「静态结构梳理 → 动态/流量取证 → 防护加固建议」闭环。核心检验术语：`APK`、`SDK`、`OWASP`、`HTTPS`。
- **安全与边界红线**：严格遵守授权范围与离线隔离分析，禁作外挂或破解商业软件。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 结论必须有地址、字节、报文或日志证据支撑，区分事实与推断 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 凭工具猜结果就下结论，跳过哈希保全与环境隔离 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
