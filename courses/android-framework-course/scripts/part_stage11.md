## 阶段十一：高频专项补漏、真实日志样板与环境落地（第 67～70 课）

### 第 67 课：App↔Framework 高频盲区：`Context` / `Window Token` / 启动模式 / 缓存 / `SplashScreen`
`[核心]` `[高频]`

#### 一句话大白话
很多从 App 转 Framework 的面试，面试官不会一上来问内核驱动，而是先问 4 个 App 高频题做“热身”，然后顺藤摸瓜一路追问到 `WMS`、`ATMS` 和 `Choreographer`！

#### 1. `Context` 家族全景与 `BadTokenException` 根源
```text
Context（抽象类：代表“当前运行环境”，能拿资源、启组件、查系统服务）
  ├── ContextImpl（真正干活的实现类！几乎所有方法都在这）
  └── ContextWrapper（包装壳，把调用转发给内部的 mBase = ContextImpl）
        ├── Application（全局 1 个，跟着进程同生共死）
        ├── Service（每个服务 1 个，没有界面 Token）
        └── ContextThemeWrapper（带主题样式）
              └── Activity（每个页面 1 个，唯一自带 Window Token！）
```
- **一个 App 到底有几个 `Context`？** 经典公式：`1 (Application) + Activity 个数 + Service 个数`！
- **为什么用 `Application` 弹 `Dialog` 会报 `BadTokenException`？** 因为 `WMS` 添加普通应用窗口（如 `Dialog`）时，必须验证它附带一个合法的 **`Window Token`**（对应 `ActivityRecord` 的凭证），确认“你是挂在某个正经页面上的”。`Application` 和 `Service` 没有 `Activity` 的 Token，所以被 `WMS` 当场拦截！

#### 2. `Activity` 四种启动模式 & 常见 `Intent Flag`
| 启动模式 | 大白话行为 | `ATMS` 里的真实效果 |
| --- | --- | --- |
| `standard` | 每次打开都新建一页 | 压入当前 `Task` 栈顶 |
| `singleTop` | 如果**已经在栈顶**，不重建，走 `onNewIntent()` | 复用栈顶 `ActivityRecord`（防连点双开） |
| `singleTask` | 栈里已有就**把它上面的全弹掉销毁**，回到它 | 配合 `taskAffinity` 常用于 App 主页或跨 App 唯一入口 |
| `singleInstance` | **独占一个单独的 `Task`**，不和别人混 | 早期来电、全局浮窗类页面 |

#### 3. `Fragment` / `RecyclerView` 四级缓存（面试常接 Render/Jank）
- **`Fragment`**：轻量化页面碎片，由 `FragmentManager` 管理生命周期（注意 `viewLifecycleOwner` 防止 View 重建后观察者泄漏）。
- **`RecyclerView` 四级缓存（面试常考，滑动丝滑的秘诀）**：
  1. **`mAttachedScrap / mChangedScrap`**：屏幕内临时布局变化的复用（不重走 `bind`）；
  2. **`mCachedViews`**：刚滑出屏幕的缓存（默认大小 **2**，滑回去**直接复用连 `onBind` 都免了！**）；
  3. **`mViewCacheExtension`**：开发者自定义扩展缓存（平时少用）；
  4. **`RecycledViewPool`**：按 `viewType` 存放的共享回收池（默认每种类型存 **5** 个，需重走 `onBindViewHolder`！多列表嵌套可共用一个 Pool 提速）。

#### 4. Android 12+ `SplashScreen` 启动屏机制
以前 App 自己建一个 `SplashActivity` 容易闪烁/双倍耗时；Android 12 起由系统 **`WMShell`** 在进程刚拉起时直接先画一张统一**启动窗口（StartingWindow）**，等 App 第一帧画完再做退场动画无缝交接——大幅改善冷启动视觉“白屏/黑屏”体验！

---

### 第 68 课：4 个高频系统服务补充：`IMMS` / `Accessibility` / `Thermal` / `Sensor & Location`
`[进阶]`

#### 一句话大白话
除了 AMS/WMS/PMS，做手机定制、车机、稳定性的人天天还会和下面这 4 位“专家管家”打交道：

| 系统服务 | 大白话职责 | 常见需求 / 故障场景 |
| --- | --- | --- |
| **`InputMethodManagerService` (IMMS)** | **输入法总管**（协调当前焦点窗口和搜狗/Gboard 等键盘进程） | 弹窗切页面键盘不收起、键盘遮挡输入框、分屏/小窗焦点错乱（查 `dumpsys input_method`） |
| **`AccessibilityService`（无障碍服务）** | 读屏幕控件树、代执行点击/朗读（原本服务视障人群） | 读屏/自动化测试工具；注意系统严格限制后台防滥用，且滥用会拖慢 UI 遍历性能！ |
| **`ThermalService`（温控服务）** | 盯着机身/电池/CPU 温度，分档位通知降频或限亮 | **“玩游戏/夏天车机暴晒一发烫就突然锁 60Hz 卡顿”**——别只查代码，先查 `dumpsys thermalservice` 是不是温控限频了！ |
| **`SensorService` & `LocationManagerService`** | 管陀螺仪/光感/加速度计（自动横竖屏、抬手亮屏）与 GPS/网络定位 | 旋转延迟、计步耗电、持续开高频定位不释放导致发烫掉电 |

#### 动手小练习
在手机终端执行 `adb shell dumpsys thermalservice`，看看当前设备的温度传感器等级和温控状态（`Thermal Status: 0` 表示正常，`>= 2` 往往已经开始轻微降频）。

---

### 第 69 课：真实日志样板间：逐行批注 `traces.txt` / `Tombstone` / `dumpsys`
`[核心]` `[高频]` `[实战]`

#### 一句话大白话
光讲方法不够直观，直接给你看 **3 份脱敏后的真实格式样板**，照着红色批注读一遍，以后打开真文件一眼就能直奔命门！

#### 样板 1：死锁型 ANR 日志 + `traces.txt` 关键节选
```text
# ── ① 先看 logcat -b system / events 里的 ANR 摘要 ──
ANR in com.demo.shop (com.demo.shop/.OrderActivity)
Reason: Input dispatching timed out (Waiting because no window has focus / 5000ms)
CPU usage from 5012ms to 0ms ago:
  28% TOTAL: 14% user + 10% kernel + 4% iowait   ← total 才 28%！排除整机 CPU 饱和，重点查 App 自己！

# ── ② 再打开 /data/anr/traces.txt 搜进程名和 "main" 线程 ──
"main" prio=5 tid=1 Blocked                      ← 关键状态：Blocked（卡在等锁！）
  at com.demo.shop.OrderMgr.calcTotal(OrderMgr.java:42)
  - waiting to lock <0x0a1b2c3d> (java.lang.Object) held by thread 18  ← 主线程在等 0x0a1b2c3d，被线程 18 拿着！
  - locked <0x0e5f6071> (java.lang.Object)       ← 而主线程自己手里死死攥着 0x0e5f6071！

"Worker-1" prio=5 tid=18 Blocked                 ← 立刻搜 tid=18！
  at com.demo.shop.OrderMgr.syncStock(OrderMgr.java:78)
  - waiting to lock <0x0e5f6071> (java.lang.Object) held by thread 1   ← 线程 18 在等主线程手里的锁！铁证死锁！
  - locked <0x0a1b2c3d> (java.lang.Object)
```
> **一句话破案**：`tid=1` 拿 B 等 A，`tid=18` 拿 A 等 B，形成环路死锁；修复 = 两处统一按 `A → B` 顺序加锁。

#### 样板 2：Native Crash `Tombstone` 关键节选
```text
*** *** *** *** *** *** *** *** *** *** *** *** *** *** *** ***
ABI: 'arm64'
Timestamp: 2026-08-12 14:22:08+0800
pid: 12456, tid: 12456, name: com.demo.shop  >>> com.demo.shop <<<
signal 11 (SIGSEGV), code 1 (SEGV_MAPERR), fault addr 0x0000000000000010
    ↑ SIGSEGV 段错误！fault addr=0x10（很小的地址）→ 典型“空指针结构体+偏移 16 字节”解引用！

backtrace:
      #00 pc 0000000000001b40  /data/app/.../lib/arm64/libdemo.so (DemoParser::parse+48)
      #01 pc 00000000000020a8  /data/app/.../lib/arm64/libdemo.so (Java_com_demo_Native_run+120)
# 拿未去符号表的 symbols/libdemo.so 跑：
# addr2line -f -C -e symbols/libdemo.so 00001b40  → 直接精确指出 DemoParser.cpp:88！
```

#### 样板 3：`dumpsys meminfo` 与 `dumpsys window` 速读
```text
# dumpsys meminfo com.demo.shop 关键几行：
        Pss Total(KB)   Private Dirty(KB)
  Java Heap:   42180           41900    ← Java 堆（暴涨通常查 Activity/Bitmap/静态集合泄漏）
Native Heap:   68420           68112    ← C/C++/Bitmap 底层内存（暴涨用 heapprofd 查！）
   Graphics:   51200           51200    ← 显存/GL 纹理（查大图片、SurfaceView/TextureView 未释放）
      TOTAL:  195840          172300    ← 看整机占比重点盯 TOTAL PSS（单位 KB，这里约 191MB）

# dumpsys window windows 搜关键 2 行（定位点击失灵/黑屏神技）：
  mCurrentFocus=Window{3a9b u0 com.demo.shop/com.demo.shop.MainActivity}  ← 此刻谁有键盘/输入焦点
  mFocusedApp=ActivityRecord{7c12 u0 com.demo.shop/.MainActivity t45}     ← 顶层焦点 Activity
```

---

### 第 70 课：零门槛开发 / 刷机环境落地：`WSL2` / 云主机 / `Cuttlefish` / 二手 Pixel
`[实战]`

#### 一句话大白话
很多新人不是学不会 Framework，而是被“我没有 Linux 电脑怎么练？”拦在门外。按预算和电脑配置选最省心的方案：

| 方案 | 适合谁 | 优缺点 & 注意事项 |
| --- | --- | --- |
| **方案 1：只用 `cs.android.com` + Android Studio** | 零基础/前期学习（第 1～4、7～8、15～39 课） | **零成本！** 浏览器秒搜源码，配合模拟器和自己写的 App Demo 就能练完 ANR/Tombstone/Perfetto |
| **方案 2：Windows `WSL2` + Ubuntu（推荐！）** | 有 32GB+ 内存、500GB SSD 的 Windows 电脑 | 微软官方原生支持，不用折腾双系统！注意把源码放 **Linux 内部目录 `~/`**，别放 `/mnt/c/`（慢 10 倍且大小写敏感易炸！） |
| **方案 3：短期租 Linux 云主机** | 只有轻薄本/16GB 内存，只想集中编 1～2 次 AOSP | 按小时计费几块钱一小时，编完下载镜像、不用立刻释放停费 |
| **方案 4：物理双系统 / 台式机 + `Cuttlefish` 或二手 Pixel** | 决心冲刺高薪/长期深耕 | `Cuttlefish` 是谷歌官方虚拟 Android 设备（支持几乎全套真实系统特性）；二手 Pixel（解锁方便，社区文档全）适合做真实作品录像 |

#### 二手 Pixel 解锁刷自编镜像 5 步速览（务必备份数据，解锁会清盘！）
1. 手机开启「开发者选项」→ 打开 **OEM 解锁** 和 **USB 调试**；
2. 电脑安装 `platform-tools`（含 `adb` 和 `fastboot`），执行 `adb reboot bootloader` 进引导模式；
3. 解锁（会清空全部个人数据！）：`fastboot flashing unlock`（手机音量键确认）；
4. 编译好 AOSP（带对应机型 vendor 驱动包）后，在工程目录执行：`fastboot flashall -w`；
5. 翻车救砖：随时下载 Google 官方出厂 Factory Image 运行 `flash-all` 即可恢复原厂。

> [!WARNING]
> **避坑铁律**：Linux 文件名区分大小写；编译前确保 `ulimit -n` 足够大；不要把 AOSP 源码放进 NTFS 分区或包含中文/空格的路径下。

---
