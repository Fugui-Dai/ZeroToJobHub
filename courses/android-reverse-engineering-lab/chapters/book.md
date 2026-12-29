# Android App 逆向实战实验课：从 APK 解剖到 Frida 动态分析

> [!WARNING]
> 本课所有实验对象只有三类：**你自己写的演示 App**、**你自己公司拥有源码的 App**、**明确开源许可的 App**。不分析他人商业 App、不绕过付费与授权、不制作外挂。所有样本在**断网快照虚拟机/模拟器**里跑，出问题直接回滚。

## 阶段一：零基础先把一个 APK 拆开（第 1–6 课）

### 第 1 课 逆向一个 App 到底在看什么？先把 3 个问题写在纸上 `【零基础必修】`

新手一上来就打开 jadx 翻几万行代码，三天劝退。真正要回答的只有 3 个问题：

1. **它是怎么打包的？**（原生安卓 / Flutter / React Native / Unity / 加壳）
2. **它把关键东西放哪了？**（硬编码密钥、接口地址、开关逻辑在 Java 层还是 native 层）
3. **它怎么跑起来的？**（哪个 Activity 是入口、什么条件触发某段逻辑）

对应三条路：

| 问题 | 手段 | 主课 |
|---|---|---|
| 怎么打包的 | 看 APK 目录 + 文件魔数 + `lib/` 里有什么 | 第 3 课 |
| 关键东西放哪 | 静态搜索字符串 / 交叉引用（XREF） | 第 5、11 课 |
| 怎么跑起来的 | 动态插桩：打日志、改返回值、看调用栈 | 第 15–18 课 |

```text
# 标准工作流（每一步都有产物，别跳步）
APK 到手
 ├─ 1. 摸底：file / unzip -l / aapt2 dump badging      → 知道是什么App、什么架构
 ├─ 2. 静态：jadx 搜索关键词、看 Manifest、找入口      → 画出「功能 → 类 → 方法」的草图
 ├─ 3. 动态：装到模拟器、adb logcat、Frida 打点         → 验证草图对不对
 └─ 4. 验证：改一处 → 重打包 → 装上跑                  → 结论闭环
```

记住一句话：**静态负责「猜」，动态负责「验」**，两个都对上才叫看懂了。


#### Android 逆向核心名词速查（仅限合法授权分析）

- **`APK`**：本质是 ZIP 压缩包（含 `classes.dex`、`AndroidManifest.xml`、`resources.arsc`、`lib/*.so`、`META-INF/` 签名）；**`DEX / Smali`**：Dalvik/ART 字节码与可读汇编；**`JNI / .so`**：原生 C/C++ 动态库；**`Frida`**：运行时动态 Hook 工具。

### 第 2 课 零风险实验室：模拟器、快照与一张授权清单 `【零基础必修】`

| 角色 | 推荐 | 为什么 |
|---|---|---|
| 分析机 | 独立虚拟机（VMware/VirtualBox）+ 快照 | 中招一键回滚，不污染主力机 |
| 安卓环境 | Android Studio 自带 AVD（x86_64，Android 11 镜像） | 可 root、可写系统分区，抓包/Frida 都顺 |
| 真机（可选） | 一台闲置安卓机 | 有些 App 检测模拟器，真机更真实 |

开局三件事，少一件后面全是坑：

```bash
# 1. 关掉虚拟机网络共享，只留「NAT」或直接断网（分析陌生样本时必须断网）
# 2. 拍一张干净快照，命名 clean-base，后面每次实验前回滚
# 3. 授权清单写在笔记第一页：
#    对象名称 / 来源 / 授权方式（自建・开源・公司授权）/ 分析目的 / 日期
```

> [!TIP]
> 「我自己的 App」也建议单独建一个工程专门用来练：故意写几个 `isVip`、`checkLicense()`、`encrypt()` 之类的假逻辑，练手最安全，也不会有任何合规问题。

### 第 3 课 第一刀：`unzip` 加目录解剖，30 秒判断打包形态 `【核心必学】`

APK 本质就是一个 zip。先别急着上工具，用系统自带命令看骨架：

```bash
# 看清「是不是标准安卓包、有没有 native、有没有加固特征」
unzip -l demo.apk | head -40
# 输出里重点盯这几行：
#   classes.dex / classes2.dex ...   → Java/Kotlin 代码（可能被加固隐藏）
#   lib/arm64-v8a/*.so               → native 代码，逆向难度立刻上一个档
#   assets/                          → 资源、模型、离线网页、Flutter 的 flutter_assets
#   META-INF/                        → 签名信息（v1 签名才在这里有文件）
#   resources.arsc                   → 编译后的资源索引表
#   AndroidManifest.xml              → 二进制 XML，不是纯文本，别用记事本打开
```

三种常见形态，一眼分清：

| 现象 | 说明 | 后续动作 |
|---|---|---|
| `lib/` 里有 `libflutter.so` | Flutter 应用，Dart 代码编译进 `libapp.so` | Java 层只是壳，重点在 `libapp.so`（第 12 课思路） |
| `assets/index.android.bundle` | React Native，JS 打包成一个 bundle | 直接读 JS，比读 smali 舒服得多 |
| `classes.dex` 只有几十 KB 且名字很怪（如 `libjiagu.so`、`libshell*.so`） | 大概率加了壳 | 先做脱壳认知（第 13 课），别硬啃 |

```bash
# 顺手确认文件真实格式，别被扩展名骗了
file demo.apk
# 输出类似：Zip archive data, at least v2.0 to extract
```

### 第 4 课 `AndroidManifest.xml`：二进制 XML 怎么读，一行命令看全组件 `【核心必学】`

Manifest 决定「这个 App 有几个入口、要了哪些权限、能被谁唤起」。它是二进制 XML（AXML），要用 `aapt2` 解：

```bash
# 1. 看包名、版本、启动 Activity、支持的 ABI、权限清单
aapt2 dump badging demo.apk | head -30
# 输出里：
#   package: name='com.example.demo' versionCode='1'   → 包名，后面 adb / Frida 全靠它
#   launchable-activity: name='com.example.demo.MainActivity'  → 入口，动态分析第一个点
#   uses-permission: name='android.permission.INTERNET'        → 联网权限，说明有网络行为
#   native-code: 'arm64-v8a' 'x86_64'                          → 有哪些架构的 so

# 2. 把二进制 Manifest 打成可读 XML（能看到 exported、intent-filter、meta-data）
aapt2 dump xmltree demo.apk --file AndroidManifest.xml | head -60
```

读 Manifest 的三条铁律：

- `android:exported="true"` 的组件 = **别的 App 能直接唤起它**，这是攻击面，也是你动态调试的入口。
- `android:debuggable="true"` = 可以直接 `adb shell run-as` 拿私有目录（自己 debug 包才有）。
- `<meta-data>` 里常塞第三方 SDK 的 AppKey、渠道号，是「硬编码密钥」的高发区（第 11 课会搜）。

```bash
# 3. 只想快速列权限，用老版 aapt 更省事（装了 Android SDK 就有）
aapt dump permissions demo.apk
```

### 第 5 课 jadx 上手：把 dex 变成能读的 Java，搜索比通读重要 100 倍 `【核心必学】`

```bash
# 命令行反编译（推荐先用 CLI 出一份，方便全局 grep）
jadx -d out_jadx demo.apk
# 常用参数：
#   --show-bad-code   不隐藏「反编译失败」的方法，方便知道哪里丢了信息
#   -r                不导出资源，只要代码时更快
#   --deobf           混淆过的包自动重命名成 a/b/c 之外的可读名（效果有限但有用）
```

GUI 里真正要会的只有 4 个操作：

| 操作 | 快捷键 | 用途 |
|---|---|---|
| 全局文本搜索 | `Ctrl+Shift+F` | 搜 `http`、`token`、`password`、`isVip`，一步定位 |
| 查找用法（XREF） | 右键 → Find Usages | 「谁调用了这个方法」，逆向的主干动作 |
| 跳转声明 | `Ctrl+左键` | 从调用点跳到实现 |
| 反混淆重命名 | 右键 → Rename | 把 `a.b.c()` 改成 `checkLicense()`，越读越顺 |

新手最有效的三搜：

```text
# 在 jadx 搜索框里依次搜（搜完记得看「代码 / 资源 / 字符串」三个 tab）
1. http            → 接口地址、测试环境、内网域名
2. secret / appkey / sign / token  → 硬编码密钥与签名盐值
3. isVip / isPro / expire / trial  → 会员与试用逻辑（自建演示App里练）
```

> [!TIP]
> jadx 出来的代码有时 `// decompiled with errors`，不代表你错了，是控制流太花。遇到这种函数，直接跳到第 15 课用 Frida 打点验证，别死磕反编译结果。

### 第 6 课 apktool 上手：反编译成 smali 加资源，还要能编回去 `【核心必学】`

jadx 只能「看」，apktool 能「改」——它把 APK 拆成 smali（可编辑的字节码文本）+ 原始资源 + 可读 Manifest。

```bash
# 反编译（d = decode）
apktool d demo.apk -o demo_src
#   -f     覆盖已有目录
#   -s     不反编译 dex（只要资源时更快）
#   -r     不反编译资源（只要 smali 时更快）

# 目录结构长这样：
#   demo_src/AndroidManifest.xml     ← 现在是纯文本了，可以直接改
#   demo_src/smali/...               ← 主 dex 的 smali
#   demo_src/smali_classes2/...      ← 第二个 dex
#   demo_src/res/                    ← 资源（values/strings.xml 是明文！）
#   demo_src/apktool.yml             ← 版本与编译参数，回编译靠它

# 回编译（b = build）
apktool b demo_src -o demo_patched.apk
# 这一步出来的包「没有签名」，装不上，必须走第 10 课重签名
```

两个立刻能用的好处：

- `res/values/strings.xml` 是**明文**，所有界面文字、提示语、错误码都在里面，`Ctrl+F` 比读代码快。
- Manifest 变成纯文本后，可以临时加 `android:debuggable="true"`（**仅限你自己的 App**）来方便调试。

## 阶段二：读 smali、改一处、再装回去（第 7–13 课）

### 第 7 课 smali 十条指令速成：只看这十个就够读 80% 的代码 `【核心必学】`

smali 是 Dalvik 字节码的文本写法，常用高频指令约有 10 条：

```smali
# 寄存器：v0-v15 是本地寄存器，p0-pN 是参数寄存器（实例方法里 p0 = this）
const/4 v0, 0x1              # v0 = 1（4 位常量，最常用）
const-string v1, "hello"     # v1 = "hello"
invoke-virtual {p0, v1}, Lcom/example/Demo;->log(Ljava/lang/String;)V  # 调用实例方法
invoke-static {v1}, Ljava/lang/System;->out(Ljava/io/PrintStream;)...   # 调用静态方法
iget-object v2, p0, Lcom/example/Demo;->name:Ljava/lang/String;         # 读字段
iput-object v2, p0, Lcom/example/Demo;->name:Ljava/lang/String;         # 写字段
if-eqz v0, :cond_0           # 如果 v0 == 0 跳到 :cond_0（eqz = equal zero）
goto :goto_0                 # 无条件跳转
return v0                    # 返回 v0
return-void                  # 返回空
```

一句话记忆：**`i` 开头是「实例字段」，`s` 开头是「静态字段」，`invoke-` 后面跟的是调用类型（virtual/static/direct/interface）**。

```smali
# 完整方法长这样：public boolean isVip() { return this.vip; }
.method public isVip()Z
    .registers 2              # 本方法一共用 2 个寄存器（p0 + v0）
    iget-boolean v0, p0, Lcom/example/Demo;->vip:Z
    return v0
.end method
```

### 第 8 课 Java 一行对 smali 五行：把 `Toast` 拆开看 `【核心必学】`

```java
// Java 源码（你自己写的）
Toast.makeText(this, "欢迎回来", Toast.LENGTH_SHORT).show();
```

```smali
# 对应的 smali（节选，重点是「链式调用被拆成逐条 invoke」）
const/4 v0, 0x0                                   # LENGTH_SHORT 的值就是 0
const-string v1, "欢迎回来"                        # 字符串常量进常量池
invoke-static {p0, v1, v0}, Landroid/widget/Toast;->makeText(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast;
                                                  # 静态方法：makeText(context, text, duration) 返回 Toast 对象
move-result-object v2                             # 上一条 invoke 的返回值放进 v2
invoke-virtual {v2}, Landroid/widget/Toast;->show()V  # 再对 v2 调 show()
```

看懂这五行，你就掌握了逆向里 90% 的阅读动作：**找常量 → 看参数 → 看返回值 → 看下一步对返回值做了什么**。

练习：在 jadx 里搜 `Toast.makeText`，随便点一个结果，切到 apktool 的 smali 对照着看同一个文件，两边来回切三次，从此不再怕 smali。

### 第 9 课 改一个开关：把 `if (isVip)` 改成恒真（自建演示 App） `【核心必学】`

在自建演示 App 里写这段：

```java
// 自建演示 App：点按钮判断是不是会员
public void onClick(View v) {
    if (isVip()) {                       // ← 我们要改的就是这个判断
        toast("会员专享内容已解锁");
    } else {
        toast("请先开通会员");
    }
}
```

改法有两条路，**都能学到东西**：

```text
路线 A（改 smali，推荐先练这条）
  1. apktool d 拆包
  2. 找到 onClick 方法（搜 "会员专享" 字符串最快）
  3. 把 if-eqz / if-nez 改成无条件跳转：goto :cond_xxx
  4. apktool b 回编译 → 重签名 → 装上验证

路线 B（改返回值，更适合练逻辑）
  isVip() 方法体改成：
      const/4 v0, 0x1
      return v0
  → 无论原本什么状态，永远返回 true
```

```smali
# 改之前
iget-boolean v0, p0, Lcom/example/Demo;->vip:Z
if-eqz v0, :cond_else        # vip == 0 就跳去「请先开通」

# 改之后（路线 A：删掉判断，直接走会员分支）
iget-boolean v0, p0, Lcom/example/Demo;->vip:Z
# if-eqz v0, :cond_else      ← 注释掉这一行，就永远不跳转
```

> [!WARNING]
> 这条技能只对**你自己拥有源码和著作权的 App** 用。对别人的商业 App 做同样的动作，在我国属于修改作品、破坏技术措施，可能构成侵权甚至刑事风险，不要试。

### 第 10 课 重打包必须重签名：`zipalign` 加 `apksigner` 标准流程 `【核心必学】`

apktool 出来的包没签名，直接 `adb install` 会报 `INSTALL_PARSE_FAILED_NO_CERTIFICATES`。

```bash
# 1. 生成自己的调试签名（只需一次，后面复用）
keytool -genkeypair -v -keystore my.keystore -alias demo -keyalg RSA -keysize 2048 -validity 10000

# 2. 对齐（4 字节对齐；-p 是页对齐，targetSdk 30+ 更稳）
zipalign -p -f 4 demo_patched.apk demo_aligned.apk

# 3. 签名（v2 方案自动按 targetSdk 选择，想同时保留 v1 就加 --v1-signing-enabled true）
apksigner sign --ks my.keystore --ks-key-alias demo \
  --out demo_signed.apk demo_aligned.apk

# 4. 验证签名（顺手看看 v1/v2/v3 都开了没）
apksigner verify --print-certs demo_signed.apk

# 5. 安装（-r 覆盖安装；签名变了必须 -r 且先卸载旧版）
adb install -r demo_signed.apk
```

三个必踩的坑：

- **忘了卸载旧版**：签名不同，覆盖安装必失败，报 `INSTALL_FAILED_UPDATE_INCOMPATIBLE`。
- **先签名后对齐**：顺序反了签名会失效，必须「先对齐再签名」。
- **只签 v1**：targetSdk ≥ 30 的机器会拒装，用 `apksigner` 让它自动带 v2。

### 第 11 课 资源与字符串：`resources.arsc` 是密钥的高发地 `【核心必学】`

```bash
# 1. 反编译出明文资源（apktool 已帮你做完）
ls demo_src/res/values/
cat demo_src/res/values/strings.xml | head -20
# 常见敏感项：api_base_url、app_secret、channel_id、umeng_appkey

# 2. 直接扫二进制里的可读字符串（对 .so 也管用）
strings -n 6 lib/arm64-v8a/libnative.so | grep -Ei 'http|key|token|secret'
#   -n 6  只输出长度 ≥ 6 的字符串，过滤噪声
#   -el   读 UTF-16 编码（Windows 上偶尔用得到）

# 3. 全局正则搜（在 jadx 导出的 out_jadx 目录里）
grep -rn --include=*.java -E 'https?://[a-zA-Z0-9./_-]+' out_jadx | head -20
```

找到之后，用第 5 课的 XREF 反向确认：**这个字符串被谁用了？** 用法决定了它是「真密钥」还是「测试残留」。这一步能省掉一小时的瞎猜。

### 第 12 课 原生层 `.so`：什么时候必须离开 Java 世界 `【核心必学】`

只要看到 `System.loadLibrary("native")` 或 `native` 方法声明，逻辑就进了 C/C++：

```bash
# 1. 看 so 依赖和架构（判断是不是 Unity/Flutter 自带库）
readelf -d lib/arm64-v8a/libnative.so | head -20
file lib/arm64-v8a/libnative.so

# 2. 看导出的 JNI 函数名（Java_包名_类名_方法名 是标准命名）
nm -D --defined-only lib/arm64-v8a/libnative.so | grep Java_
# 输出：Java_com_example_demo_Native_checkLicense
#  → 直接告诉你哪个 native 方法对应哪个 JNI 实现

# 3. 用 Ghidra 打开这个 so，搜索上面的函数名，F5 反编译看逻辑
```

判断标准很简单：**关键校验写在 native 里、还加了字符串加密（`strings` 看不到明文），就说明对方在提高门槛，你该上 Ghidra 了（第 12 课到桌面课第 14–17 课继续）**。

### 第 13 课 为什么有的 APK 里没有代码？加固与脱壳认知 `【核心必学】`

加固的原理一句话：**真正的 dex 被加密藏起来，壳的 dex 先运行，在内存里解密并动态加载真 dex**。所以你用 jadx 只能看到壳。

识别特征（`apkid` 一行就能给答案）：

```bash
apkid demo.apk
# 输出示例：
#   [*] APKiD 2.x
#   [*] packer: 某某加固
#   [*] anti_vm, anti_debug, obfuscator: ...
```

脱壳的合法场景只有两类：**分析自己的 App 是否被误报/被二次打包**、**安全评估已获授权**。常用手段是内存 dump（`frida-dexdump -U -f 包名`），本质是「等壳把真 dex 解密到内存后，把它抠出来」。

> [!WARNING]
> 脱壳工具本身不违法，但**用它去获取他人未授权的代码**就是另一回事。本课只讲到「知道有这个环节、知道怎么判断有没有壳」，不提供任何绕过商业保护的成品方案。

## 阶段三：动态分析：让 App 自己把答案说出来（第 14–20 课）

### 第 14 课 adb 五件套：不写一行代码也能看清 App 在干什么 `【核心必学】`

```bash
adb devices                          # 设备连上了吗
adb shell pm list packages | grep demo   # 装了什么（找包名）
adb shell dumpsys package com.example.demo | head -40   # 版本、权限、组件、签名摘要
adb shell am start -n com.example.demo/.MainActivity     # 直接拉起指定页面
adb logcat -c && adb logcat | grep -i demo               # 清空再抓，只看自己的日志
```

2 条常用排障命令：

```bash
# 1. 看当前在最前面的 Activity（不知道点到了哪一页时用）
adb shell dumpsys activity activities | grep -E 'mResumedActivity|topResumedActivity'

# 2. 抓某个进程的所有 log（按 pid 过滤，避免刷屏）
adb shell pidof com.example.demo
adb logcat --pid=<pid>
```

### 第 15 课 Frida 入门：装好、连上、跑起第一段 5 行脚本 `【核心必学】`

```bash
# 1. 电脑端装工具（Python 3.10+）
pip install frida-tools

# 2. 手机/模拟器端要跑 frida-server（版本必须和电脑端一致！）
frida --version
# 去 GitHub releases 下同版本的 frida-server-<版本>-android-arm64
adb push frida-server /data/local/tmp/ && adb shell "chmod 755 /data/local/tmp/frida-server"
adb shell "su -c /data/local/tmp/frida-server &"    # 需要 root（模拟器一般自带）

# 3. 确认能看见进程
frida-ps -Uai          # -U 是 USB 设备，-a 只列应用，-i 带 identifier
```

```javascript
// first.js —— 最经典的「五件套」：确认注入成功
Java.perform(function () {                 // 所有 Java 层操作必须包在这里
  console.log("[*] 注入成功，开始工作");
  var Demo = Java.use("com.example.demo.Demo");   // 拿到类
  console.log("[*] 找到类：" + Demo);
});
```

```bash
# 4. 启动并注入（-f 表示由 Frida 拉起进程，能抢在界面出现前 Hook）
frida -U -f com.example.demo -l first.js
#   按 q 退出；加 --no-pause 让 App 立刻继续跑
```

### 第 16 课 Hook Java 方法：打印参数、改返回值、看清调用栈 `【核心必学】`

```javascript
// hook_java.js
Java.perform(function () {
  var Demo = Java.use("com.example.demo.Demo");

  // 1) Hook 一个普通方法：打印入参和返回值（最常用，先看清「输入什么、输出什么」）
  Demo.isVip.implementation = function () {
    var ret = this.isVip();               // 一定要先调原方法，否则会递归爆栈
    console.log("[isVip] 返回 = " + ret);
    return ret;
  };

  // 2) 有重载（同名不同参）时必须写 overload，参数类型用 JNI 签名风格的类名
  Demo.login.overload("java.lang.String", "java.lang.String").implementation = function (u, p) {
    console.log("[login] 账号=" + u + " 密码=" + p);     // 只在自己 App 上这么干
    var ok = this.login(u, p);
    console.log("[login] 结果=" + ok);
    return ok;
  };

  // 3) 想改结果就直接返回常量（配合第 9 课的静态改法做对比实验）
  Demo.isVip.implementation = function () {
    console.log("[isVip] 强制返回 true");
    return true;
  };

  // 4) 看调用栈：搞清楚「这个方法是谁在什么时候调的」
  var Throwable = Java.use("java.lang.Throwable");
  Demo.checkLicense.implementation = function () {
    console.log(Java.use("android.util.Log").getStackTraceString(Throwable.$new()));
    return this.checkLicense();
  };
});
```

> [!TIP]
> Hook 不生效的三大原因：类名写错（内部分包名被混淆）、方法被内联/protected（用 `Java.choose` 或 hook 父类）、进程有反调试（第 21 课）。

### 第 17 课 Hook native 函数：`Interceptor.attach` 的用法与边界 `【核心必学】`

```javascript
// hook_native.js —— 不依赖 Java 层，直接盯 so 里的导出函数
var addr = Module.findExportByName("libnative.so", "Java_com_example_demo_Native_checkLicense");
if (addr === null) {
  console.log("[!] 没找到导出符号，可能被 strip 或开了混淆");
} else {
  Interceptor.attach(addr, {
    onEnter: function (args) {
      // args[0] = JNIEnv*, args[1] = jobject, args[2..] = 真正的 Java 参数
      console.log("[native] 进来了，arg2 = " + args[2]);
    },
    onLeave: function (retval) {
      console.log("[native] 返回 = " + retval);   // jboolean 是 0/1
      retval.replace(1);                          // 想改结果就在这里替换
    }
  });
}
```

注意两件事：

- **符号被 strip 就找不到名字**：这时用 `Module.enumerateExports` 列一遍，或者先 `Interceptor.attach(Module.getBaseAddress("libnative.so").add(0x1234))` 按偏移打（偏移从 Ghidra 里读）。
- **native 崩溃会直接把 App 带走**，所以在模拟器里练，别在主力机上练。

### 第 18 课 objection 一把梭：常见动作一条命令 `【核心必学】`

```bash
pip install objection

# 进入交互式会话（-g 后面跟包名或 App 名）
objection -g com.example.demo explore

# 会话里最常用的几条（都在「自己的 App」上练）
android root disable                  # 关掉 root 检测（演示用）
android sslpinning disable            # 关掉证书固定（配合第 19 课抓包）
android hooking list activities       # 列出所有 Activity
android hooking watch class_method com.example.demo.Demo.isVip --dump-args --dump-return
                                      # 实时打印某方法的入参和返回值，比手写 Frida 快
android heap search instances com.example.demo.Demo   # 在堆里找对象实例
```

objection 的价值是**把常用 Frida 脚本产品化**：你不需要每次重写 Hook，但它覆盖不到的自定义逻辑，还是得回到第 16、17 课自己写。

### 第 19 课 抓包三件套：mitmproxy 加系统证书加证书固定绕过 `【核心必学】`

安卓 7.0 起，App 默认**只信任系统证书**，用户装的证书不认——这是新手抓不到包的第一原因。

```bash
# 1. 电脑上跑 mitmproxy（默认 8080 端口）
mitmproxy -p 8080
# 浏览器访问 http://mitm.it 下载 Android 证书（.pem）

# 2. 让模拟器信任这张证书（两种方式，模拟器推荐方式 A）
# A. 模拟器可写 /system 时：直接塞进系统证书目录
adb root && adb remount
adb push mitmproxy-ca-cert.pem /system/etc/security/cacerts/9a1b2c3d.0   # 文件名必须是 <hash>.0
adb shell chmod 644 /system/etc/security/cacerts/9a1b2c3d.0
adb reboot
# 证书 hash 用这条算：openssl x509 -inform PEM -subject_hash_old -in mitmproxy-ca-cert.pem | head -1

# 3. 把手机代理指向电脑（模拟器 10.0.2.2 就是宿主机）
adb shell settings put global http_proxy 10.0.2.2:8080
# 用完记得清掉：adb shell settings put global http_proxy :0
```

**如果还是抓不到**，说明撞上了证书固定（pinning）。自建 App 上做实验：

```javascript
// unpin.js —— 演示原理：把常用的证书校验入口替换成「永远通过」
Java.perform(function () {
  var X509TrustManager = Java.use("javax.net.ssl.X509TrustManager");
  // 只演示思路，实际项目请用成熟的 frida 反 pinning 脚本合集
  console.log("[*] 已挂上 TrustManager 钩子（仅限自有 App 测试环境）");
});
```

> [!WARNING]
> 抓包只能抓**你自己账号、你自己 App** 的流量。抓别人 App 的通信、解密他人数据，属于违法行为。

### 第 20 课 从抓包到重放：把「一次请求」变成「一个可复现的实验」 `【核心必学】`

抓到包只是开始，能重放才算看懂协议：

```bash
# 1. mitmproxy 里选中一条请求，按 r 重放；按 e 编辑参数再发
# 2. 导出为 curl，方便脚本化
#    在 mitmproxy 里按 : 输入 export.file 或直接右键 copy as curl

# 3. 命令行重放（把变量抽出来，方便批量试）
curl -X POST 'https://api.example.com/v1/login' \
  -H 'Content-Type: application/json' \
  -H 'X-Sign: 8f3a...' \
  -d '{"user":"demo","pass":"123456"}'
```

定位「签名参数」的标准四步：

```text
1. 改一个字段，看签名变不变 → 变了说明签名覆盖该字段
2. 在 jadx 搜字段名 / 搜 "sign" / 搜 MD5、SHA、HmacSHA256
3. 找到签名函数后，用 Frida hook 它，把入参和结果打出来对照
4. 用 Python 复现同样算法，能和 App 算出同一个值 → 协议通了
```

## 阶段四：对抗认知、工程化与毕业实战（第 21–24 课）

### 第 21 课 反调试、反 Frida、root 检测：常见手段与「为什么防不住」 `【进阶精通】`

| 检测手段 | 它在查什么 | 绕过思路（认知层面） |
|---|---|---|
| `Debug.isDebuggerConnected()` | 有没有调试器连着 | Hook 该方法返回 false |
| 检测 `/proc/self/maps` 里的 `frida`、`gum-js-loop` | 内存里有没有 Frida 痕迹 | 改端口/改名的 frida-server |
| 检测 27042 端口（Frida 默认端口） | 有没有在跑 frida-server | 启动时 `-l 0.0.0.0:1234` 换端口 |
| 检测 root（`su`、`/system/xbin/su`、Magisk 包名） | 设备是否被改过 | 用未 root 的真机 + 可调试包 |
| 完整性校验（自校验签名/文件 hash） | 包有没有被改过 | 这是最狠的一类，静态改法会失效 |

结论要记住：**客户端检测永远是「提高成本」，不是「绝对防住」**。所以做正向开发时的正确姿势是——关键逻辑放服务端，客户端只做体验优化（第 23 课的正向加固）。

### 第 22 课 加固 App 的分析路线图：先判断，再决定要不要啃 `【进阶精通】`

```text
第 1 步  apkid 判断有没有壳、什么壳、有没有反调试     → 决定难度等级
第 2 步  有壳：先跑起来，看 lib/ 下多出来的 so 是谁     → 判断壳的类型
第 3 步  合法授权前提下，用 frida-dexdump 做内存 dump  → 拿到解密后的 dex
第 4 步  拿到 dex 再回第 5 课用 jadx 读               → 进入正常流程
第 5 步  如果 so 也被加固（VMP/ollvm），老实承认「到此为止」比硬啃更专业
```

> [!NOTE]
> 行业里 80% 的「分析不动」不是因为技术不够，而是因为**目标选错了**：拿一个商业加固 App 当练手对象，注定卡死。换成自己写的 App + 一个开源 App，一天能走完全流程。

### 第 23 课 工程化：apkid、MobSF 与一条批量体检流水线 `【核心必学】`

```bash
# 1. 单包体检：apkid 看壳、看混淆、看反调试
apkid -r demo.apk

# 2. MobSF：本地起一个 Web 界面，上传 APK 自动出静态报告（仅自有/授权包）
docker run -it --rm -p 8000:8000 opensecurity/mobile-security-framework-mobsf
# 打开 http://127.0.0.1:8000 ，默认账号 mobsf/mobsf

# 3. 批量：对 build 目录下所有产物跑一遍，输出汇总
for f in build/*.apk; do
  echo "== $f"; apkid -r "$f" | grep -E 'packer|obfuscator|anti_'
done > apk_audit.txt
```

把这条流水线挂到 CI 的 release 阶段，就是**正向团队的「出厂质检」**：每次发版自动告诉你「这版有没有被误加壳、有没有引入反调试 SDK、签名配置对不对」。

### 第 24 课 毕业实战：给你的 App 写一份「逆向视角」的分析报告 `【求职考证】`

报告模板（也是面试时最能打的材料）：

```text
1. 目标与授权      自建 App / 开源项目，附仓库地址与版本号
2. 包体概况        包名、体积、ABI、minSdk、签名方案（v1/v2/v3）
3. 静态发现        Manifest 暴露组件 3 条、硬编码风险 2 条、第三方 SDK 清单
4. 动态验证        Frida hook 了哪 3 个方法、抓到了哪 2 个接口、参数如何构造
5. 结论与加固建议  按「高/中/低」分级，每条给出具体改法（不是空话）
6. 附录            命令清单、脚本、脱敏后的截图
```

评分标准（自己给自己打分）：**能不能让别人照你的报告，在 2 小时内复现出同样的结论**。能，就是合格。

## 附录与自测

### 附录 A：官方文档与合法工具入口 `【核心必学】`

| 工具 | 用途 | 入口 |
|---|---|---|
| jadx | dex → Java 反编译 | https://github.com/skylot/jadx |
| apktool | 反编译/回编译 APK | https://apktool.org/ |
| Frida | 动态插桩 | https://frida.re/docs/home/ |
| objection | Frida 的常用操作封装 | https://github.com/sensepost/objection |
| mitmproxy | 抓包与重放 | https://mitmproxy.org/ |
| apkid | 查壳/查混淆 | https://github.com/rednaga/APKiD |
| MobSF | 移动 App 静态+动态体检 | https://github.com/MobSF/Mobile-Security-Framework-MobSF |
| Android 官方 | aapt2 / adb / apksigner 文档 | https://developer.android.com/tools |

### 附录 B：高频名词速查与自测 10 问 `【核心必学】`

| 名词 | 一句话 |
|---|---|
| DEX | 安卓可执行字节码文件，一个 APK 可以有多个 |
| Smali | DEX 的文本汇编表示，可读可改 |
| AXML | 二进制 XML，Manifest 就是它 |
| ARSC | 编译后的资源索引表 |
| XREF | 交叉引用，回答「谁调用了它」 |
| Pinning | 证书固定，App 只认指定证书，防抓包 |
| DBI | 动态二进制插桩，Frida 属于这一类 |
| 壳（Packer） | 把真代码加密藏起来、运行时再解密的包装层 |
| ABI | CPU 架构，如 arm64-v8a / x86_64 |
| Zipalign | 让 APK 内资源按 4 字节对齐，提升加载效率 |

自测：

1. 拿到一个 APK，30 秒内怎么判断它是不是 Flutter？
2. `classes.dex` 只有 40KB，你会先怀疑什么？
3. `aapt2 dump badging` 里哪一行告诉你入口 Activity？
4. jadx 和 apktool 各能干什么、不能干什么？
5. apktool 回编译后为什么装不上？
6. `zipalign` 和 `apksigner` 的正确顺序？
7. Frida 里 `overload` 什么时候必须写？
8. 安卓 7 以后为什么装了用户证书还是抓不到包？
9. `Interceptor.attach` 找不到导出符号时怎么办？
10. 遇到商业加固 + VMP 的目标，专业做法是什么？

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招

- **先搜字符串，再读代码**：`"会员" "登录失败" "签名错误"` 这类提示语在 `strings.xml` 里是明文，定位速度比翻代码快 10 倍。
- **一次只验证一个假设**：改一处 → 重打包 → 装 → 看现象，四步一轮。同时改三处，出问题你永远不知道是哪一处。
- **把所有命令存成脚本**：`decompile.sh`、`repack.sh`、`hook.js` 各一份，下次换个 App 改两个变量就能跑。

### 二、新人最常「交学费」翻车复盘

| 现象 | 真因 | 救火顺序 |
|---|---|---|
| `INSTALL_FAILED_UPDATE_INCOMPATIBLE` | 签名与旧版不同 | 先 `adb uninstall 包名` 再装 |
| Frida 连不上 | frida-server 版本与电脑端不一致 | 两端版本对齐，重启 server |
| Hook 不生效 | 类名/方法名被混淆，或方法被内联 | `Java.enumerateLoadedClasses` 找真实类名 |
| 抓包全是 CONNECT | 只看到代理隧道，没解密 | 装系统证书 + 处理 pinning |
| 改完闪退 | smali 寄存器数量不对（`.registers`） | 用 `jadx` 对照原方法，或改用 hook 而非改包 |

### 三、随身工具箱

`jadx` · `apktool` · `frida-tools` · `objection` · `mitmproxy` · `apkid` · `adb` · `aapt2` · `apksigner` · `Ghidra`（啃 so 时）· 一台可回滚的模拟器。

### 四、「一招验真」带徒弟自检

> 随便给你一个自己写的 App，你能不能在没有源码的情况下，**说出它的启动流程、找到一处硬编码、并用 Frida 证明你的判断**？能，说明这套流程你真学会了。

## 新增互动实验与配图说明

本课保留原 24 课正文不变，新增 APK 结构签名、导出组件与明文流量、隐私权限最小化三合一线下核对。工具只用于本人或书面授权应用，不提供签名绕过、重打包规避或未授权测试步骤。课堂配图：后续新增豆包占位图 `P-307` 对应 APK 目录、清单权限、DEX、原生库和签名文件审计要点，见页面底部占位卡。

<!-- WIDGET:apk_manifest_lab -->
