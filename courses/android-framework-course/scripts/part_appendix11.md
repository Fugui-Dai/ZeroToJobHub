## 附录十一：开口模拟面试脚本、AOSP 版本差异表与 OJ 边界坑点清单

### 1. 开口演练：3 套完整 5 层连环追问模拟对话脚本

> 光默读答案很容易“以为自己会了”，**请遮住回答大声说出来**，卡壳的那一层就是你明天要重点补的！

#### 演练组 A：Binder 深挖线（面试官最爱连追 5 问）
- **Q1. 面试官**：你在简历里写了熟悉 Binder，先说说为什么 Android 不直接用 Linux 的管道或 Socket？
  - **参考口述**：“主要三点。第一是**性能**，传统管道和 Socket 需要两次数据拷贝，Binder 借助 `mmap` 做到一次拷贝；第二是**安全**，Binder 驱动在内核态自动附加调用方真实的 UID/PID，应用层没法伪造身份；第三是**易用**，它天然封装成 C/S 面向对象模型，配 AIDL 写跨进程调用像调本地方法一样。”
- **Q2. 面试官**：你说一次拷贝，具体是哪一次拷贝、省掉了哪一次？
  - **参考口述**：“服务端初始化时会调 `mmap`，让内核缓冲和自己用户空间的虚拟地址映射同一块物理内存页。发消息时，只需要 `copy_from_user` 把发送方数据拷进内核缓冲这一次，服务端立刻就能从映射地址里读出来，省掉了 `copy_to_user` 的第二次拷贝。”
- **Q3. 面试官**：那 Binder 能不能直接传一张 5MB 的高清图片？为什么？
  - **参考口述**：“不行，会报 `TransactionTooLargeException`。因为普通进程映射的 Binder 内核缓冲总大小约 **1MB - 8KB**，而且是该进程所有并发 Binder 事务共享的。如果方法标了 `oneway` 异步调用，异步事务更只共享一半（约 **512KB**）。大图片正确做法是写文件传 `Uri`/路径，或者用 `Ashmem`/`memfd` 共享内存只通过 Binder 传文件描述符 `fd`，实现零拷贝。”
- **Q4. 面试官**：服务端如果同时涌来 50 个同步 Binder 请求，会发生什么？
  - **参考口述**：“Binder 驱动会唤醒服务端的 Binder 线程池并行处理，Java 层普通进程默认上限是 15 个工作线程（算上主发起侧常说 16 个，`SystemServer` 会调大如 31 个）。如果所有线程都被慢任务占满，剩下的请求只能在驱动队列里排队等待；如果调用方正好在主线程发起同步 Binder，等太久就会演变成级联 ANR。”
- **Q5. 面试官**：如果让你设计一个新系统服务，怎么保证不被恶意普通 App 随便调用？
  - **参考口述**：“三道防线叠加：第一，在 **SELinux** `.te` 里只放行 `system_app`/`platform_app` 等目标域 `find`；第二，在系统服务的 `Stub` 入口校验调用方权限（如 `enforceCallingOrSelfPermission` 配合 `signature|privileged` 自定义权限）；第三，涉及系统自身身份操作时使用 `clearCallingIdentity()`，且务必在 `finally` 里 `restoreCallingIdentity()`，同时注意别抱锁做耗时或反向跨进程调用。”

#### 演练组 B：冷启动、生命周期与后台回收线
- **Q1. 面试官**：从桌面点击微信图标到首页亮起，主干经过哪些进程？
  - **参考口述**：“桌面 `Launcher` 先通过 Binder 找 `system_server` 里的 `ATMS` 申请启动；`ATMS` 向 `PMS` 校验入口和权限并通知桌面 `onPause`；发现微信进程不在，`AMS` 就走 **LocalSocket** 找 `Zygote` `fork` 出新进程；微信进 `ActivityThread.main()` 启动主线程 `Looper` 并向 `AMS` 报到；最后 `AMS/ATMS` 下发 `ClientTransaction` 驱动微信完成 `Application` 创建与首页 `onCreate → onStart → onResume` 并开始第一帧绘制。”
- **Q2. 面试官**：等一下，刚才你特意说了 `Zygote` 走 LocalSocket，为什么不用 Binder？
  - **参考口述**：“核心原因是 Linux 下对**多线程进程执行 `fork()` 容易死锁**——如果其他线程正拿着某把锁（比如内存分配锁）就被 `fork` 掉了，子进程拷贝了锁的锁定状态却没有持锁线程来解锁。Binder 机制会默认拉起多线程池，而 `Zygote` 必须保持单线程安全 `fork`，所以选了轻量的 Unix Domain Socket。”
- **Q3. 面试官**：微信被用户按 Home 切回后台后，系统怎么管理它的 CPU 和内存？
  - **参考口述**：“`OomAdjuster` 会把它的 `oom_adj` 调高到 `900～999` 缓存档；几秒后 `Cached App Freezer` 通过 `cgroup freezer` 把它冻结，不占 CPU 省电但保留内存方便秒切回；一旦整机内存紧张、Linux **`PSI`** 内存压力指标超阈值，用户态 **`LMKD`** 就会按 `oom_adj` 从大到小果断杀掉缓存进程腾内存。”
- **Q4. 面试官**：用户抱怨冷启动比竞品慢 400ms，你怎么下手定位？
  - **参考口述**：“我不会凭感觉改。先在固定测试机与常温状态下抓冷启动 **`Perfetto` Trace**，按阶段切分时间：看 `fork` 到 `bindApplication`、还是 `Application.onCreate` 里的 SDK 初始化、还是首帧 `inflate/measure/layout`、还是缺页 I/O 拖慢了。定位后常用 `Baseline Profile`、`IdleHandler`/异步懒加载、精简首页布局以及减少主线程磁盘读写，改完同条件抓 10 次对比 P50/P90 收益。”
- **Q5. 面试官**：如果系统服务卡死 60 秒以上，整台手机会怎么样？
  - **参考口述**：“`SystemServer` 里跑着 **`Watchdog` 看门狗**，定期检查核心线程（`main`/`fg`/`ui`/`io`/`display` 等）与核心锁是否响应。超过 60 秒未喂狗，`Watchdog` 会先抓全系统线程堆栈现场，然后主动杀掉 `SystemServer` 进程；`Zygote` 感知儿子死亡随之退出，最终由 `init` 拉起新的 `Zygote` 和 `SystemServer`，表现为软重启。”

#### 演练组 C：渲染、触控与 ANR 排查线
- **Q1. 面试官**：屏幕 60Hz 和 120Hz 刷新时，一帧时间预算分别是多少？超了会怎样？
  - **参考口述**：“60Hz 约 **16.6ms**，120Hz 约 **8.3ms**。`VSync` 心跳到来后，`Choreographer` 靠同步屏障 `SyncBarrier` 优先按『输入 → 动画 → 遍历绘制』调度。如果超预算没把新 Buffer 交到 `SurfaceFlinger`，屏幕只能重复显示上一帧，肉眼就会感觉到掉帧卡顿（Jank）。”
- **Q2. 面试官**：`BLASTBufferQueue`（Android 12+）到底解决什么老问题？
  - **参考口述**：“以前旧 `BufferQueue` 里，App 提交画面 Buffer 和 WMS 修改窗口位置大小走的是两条不同通道，容易在窗口缩放、旋转或分屏动画瞬间出现黑边、拉伸或闪烁。`BLASTBufferQueue` 把 Buffer 直接并进 `SurfaceControl.Transaction`，让画面内容与几何属性**原子同步**到 `SurfaceFlinger`，彻底根治这类不同步闪屏。”
- **Q3. 面试官**：视频播放场景用 `SurfaceView` 还是 `TextureView`？
  - **参考口述**：“优先评估视觉需求：全屏或常规固定播放页用 **`SurfaceView`**，它通过挖洞独占独立 `Surface`，能子线程渲染且常走 **`HWC` 硬件合成**，延迟低还省电；如果是需要圆角裁剪、旋转、透明渐变或嵌入列表快速滑动的预览小窗，选 **`TextureView`**，代价是多一次 GPU 纹理合成开销。”
- **Q4. 面试官**：手指点了下屏幕后弹了 Input ANR，完整怎么查？
  - **参考口述**：“先确认触发门槛是事件发进 `InputChannel` 后 **5 秒**未收到 `finishInputEvent` 且产生超时等待。排查按 5 步走：① 搜 `events`/`system` 日志确认 `ANR in`、时间点、Reason；② 先看 **`CPU usage`** 排除整机 CPU 飙满或 I/O 卡死；③ 读 `/data/anr/traces.txt` 里 `main` 线程状态（`Runnable` 查耗时函数、`Blocked` 顺着 `held by` 查锁/死锁、`Native talkWithDriver` 顺查同步 Binder 对端进程）；④ 若 `main` 空闲再查抓取滞后或 `system_server` Binder 线程池打满；⑤ 定位修复后同场景压测复验。”
- **Q5. 面试官**：如果一个 App 玩 20 分钟后突然变卡、帧率掉一半，除了代码泄漏还可能是什么？
  - **参考口述**：“第一时间查 **`ThermalService` 温控降频**（`adb shell dumpsys thermalservice`），看是不是机身/芯片升温触发了 CPU 限频或屏幕刷新率回落锁 60Hz。排查性能问题一定要先控制测试环境温度和电量前提。”

---

### 2. AOSP 大版本关键架构变化速查表（防被老博客带偏！）

| Android 版本 | 重大架构/机制变化 | 对读源码与找工作的影响 |
| --- | --- | --- |
| **Android 8 (O)** | `Project Treble` + `HIDL` 分离 `system/vendor`；特权权限白名单 | `privapp-permissions` 漏配直接开机崩 |
| **Android 9 (P)** | 引入 `ClientTransaction` 生命周期事务机制；隐藏非 SDK 接口限反射 | 告别老的分散 `scheduleLaunchActivity` |
| **Android 10 (Q)** | 从 AMS 拆出 **`ATMS`**；动态分区 `super.img`；分区存储 | 找页面栈调度源码要去 `server/wm/`，别只翻 `am/`！ |
| **Android 11 (R)** | `Cached App Freezer` 进程冻结；包可见性 `<queries>`；开始推 `AIDL HAL` | “杀后台/省电”与权限必考 |
| **Android 12 (S)** | **`BLASTBufferQueue`**；系统托管 **`SplashScreen`**；`AppOps`/隐私指示器 | 图形与启动屏高频新考点 |
| **Android 13 (T)** | **`Shell Transitions`**（`WMShell` 管转场动画）；预测性返回预览 | OEM 定制、折叠屏与多窗口核心 |
| **Android 14 (U)** | **`BroadcastQueueModernImpl`** 按进程分队列；前台服务类型严控 | 告别老的全局广播串行队列结论 |
| **Android 15 (V)** | **`16KB Page Size`** 对齐支持；更严后台限制；端侧 AI / Mainline 持续解耦 | 老 `.so` 需升级 NDK 按 16KB 页重编对齐 |
| **Android 16 (B, 2025)** | **`GBL`** 通用引导、`CAP` AIDL HAL、16KB TLS 省 ~8KB、Desktop Windowing、`JobScheduler` 配额调整 | 多窗适配加强；源码推进 `Trunk Stable` |
| **Android 17 (API 37, 2026-06)** | **`AppFunctions`/MCP** 智能体框架、**`MemoryLimiter`**、大屏强制自适应、后台音频加固、`VVC` 与后量子安全 | AOSP 2026 起改为半年一发（Q2/Q4），推荐跟踪 **`android-latest-release`** |
| **Android 17 QPR2 (SDK 37.2, 2026-12)** | **`MemoryBudgetManager`**（`<memory-budget>` 冷页回收/zRAM）、**`AIBinder_addFrozenStateChangeCallback`**、统一 **`eBPF`** 遥测（不破 GKI/KMI）、**彻底移除 `ION`** | 安全补丁级 `2026-12-01`；敏感快捷开关解锁保护、Tap-to-Share、早期 Auracast |

> **核对习惯**：面对公司私有仓库（国内量产常见并行 Android 12/14/15/16/17 魔改基线），行号和分支细节务必以 **手头代码 + `cs.android.com` + `source.android.com`** 为准。

---

### 3. 150 道算法 OJ 实测校验与高频边界翻车清单

> 附录九里的 **150 份 Java 参考代码**，已在本机 **JDK 17** 完成两轮实测验证：
> 1. **编译校验**：**150 / 150** 全部通过 `javac`；
> 2. **运行级用例实测**：编写统一测试桩逐题执行真实断言（覆盖空输入、单元素、负数、重复值、环、极端 `Integer.MIN/MAX` 等），**150 / 150 全部通过**，并已顺手修复 `#4`（二分求中点）、`#23` / `#347` / `#743`（比较器减法溢出改为 `Integer.compare`）共 **4 处潜在溢出隐患**。*正式冲刺仍建议亲自去 LeetCode 官网提交 AC，练手感与读题速度！*

#### 刷题 & 现场手撕最容易翻车的 8 个边界坑点
1. **比较器减法溢出**：写 `PriorityQueue` 或 `Arrays.sort` 千万别图省事写 `(a, b) -> a - b`！遇到 `-2147483648` 减 `1` 直接正负反转算错——**永远用 `Integer.compare(a, b)`！**
2. **二分求 `mid` 溢出**：写 `l + (r - l) / 2`（不要 `(l + r) / 2`），平方判断强转 `(long) m * m <= x`。
3. **空集合 / 单元素**：数组长度 `0/1`、链表 `head == null` 或只有一个节点、树 `root == null`——写完先口算这 3 种！
4. **原地去重 / `removeDuplicates` 忘排序**：三数之和、全排列 II、子集 II、组合总和 II 必须先 `Arrays.sort`。
5. **环形数组/链表与负余数**：Java 里 `(-1) % n == -1` 不是 `n - 1`！循环下标注意 `(x % n + n) % n`。
6. **最小深度 `minDepth` (#111)**：根只有右子树时不是 `1`（空左子树不是叶子！），必须沿非空子树走。
7. **字符串拼接性能**：循环里拼字符串用 `StringBuilder`，不要用 `s += ch` 退化成 `O(n²)`。
8. **图论 DFS/BFS 漏判访问**：网格泛洪或拓扑排序若忘了把当前格标 `'0'`/`'#'` 或漏入度 `vis`，直接无限死循环爆栈 `StackOverflowError`！

---
