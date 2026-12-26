## 附录三：面试高频 100 题自测题库（10 大模块 · 含精炼参考答案）

### 模块 1：操作系统与计算机网络（10 题）
- **Q1. 进程和线程的本质区别是什么？**
  A：进程是系统**资源分配**的基本单位（拥有独立虚拟地址空间、文件描述符表）；线程是 **CPU 调度**的基本单位（共享所属进程的内存与资源，只独享栈、寄存器和 PC）。
- **Q2. 什么是死锁？必须同时满足哪 4 个条件？**
  A：多个线程互相持有对方需要的资源且僵持不下。条件：①互斥；②占有并等待；③不可剥夺；④循环等待。工程上最常用**统一加锁顺序**打破循环等待。
- **Q3. 虚拟内存和缺页中断是什么？**
  A：OS 给每个进程提供独立的连续虚拟地址假象，经页表映射到物理内存（4KB/16KB 页）。访问尚未调入物理内存的页时触发缺页中断，由内核从磁盘读入并建立映射。
- **Q4. Linux `fork()` 为什么很快？什么是写时复制（COW）？**
  A：`fork()` 刚结束时父子进程共享同一批只读物理内存页，不立刻全量拷贝；只有任一方试图修改某页时内核才复制那一页。Zygote 正是靠它秒开 App。
- **Q5. `select`、`poll`、`epoll` 的区别？**
  A：`select/poll` 每次把所有 fd 传进内核线性轮询，`select` 还有默认 1024 上限；`epoll` 在内核用红黑树存关注集合、回调就绪链表，只返回真正活跃的事件，海量监听极高效。
- **Q6. 什么是上下文切换？为什么线程不是越多越好？**
  A：CPU 切换执行线程时需保存旧寄存器/栈并加载新状态（还可能弄脏 CPU 缓存/TLB）。线程过多会让 CPU 浪费大量时间在切换和锁竞争上。
- **Q7. TCP 为什么需要三次握手而不是两次？**
  A：确认双方收发能力都正常，并防止网络中滞留的旧 `SYN` 请求迟到导致服务端单方面误开连接浪费资源。
- **Q8. TCP 四次挥手中 `TIME_WAIT` 等 `2MSL` 的作用是什么？**
  A：① 确保最后的 `ACK` 若丢失能收到对方重发的 `FIN` 并再次确认；② 让本次连接残留的旧报文彻底消失，不污染后续同端口新连接。
- **Q9. TCP 和 UDP 怎么选？**
  A：要求数据完整不丢（接口、登录、下载、HTTP）用 TCP；追求超低延迟容忍偶发丢包（实时语音、视频会议、游戏同步、DNS）用 UDP。
- **Q10. HTTPS 为什么安全且性能好？**
  A：通过 **CA 证书 + 非对称加密**安全验证身份并协商临时对称密钥，后续传输全部走速度极快的**对称加密**，同时带完整性校验防篡改。

### 模块 2：Java 基础、集合与并发 JMM（10 题）
- **Q11. JDK 8 中 `HashMap` 底层结构和扩容机制？**
  A：数组 + 链表 + 红黑树。默认容量 16、负载因子 0.75；链表长度 ≥ 8 且数组容量 ≥ 64 时转红黑树，退到 ≤ 6 转回链表；每次扩容翻倍。
- **Q12. `ConcurrentHashMap` 怎么保证线程安全？**
  A：JDK 8 放弃老分段锁，改用 **`CAS` + `synchronized` 锁单个哈希桶头节点**，并发度高；且禁止 `null` 键值防止并发歧义。
- **Q13. Android 的 `SparseArray` / `ArrayMap` 为什么比 `HashMap` 省内存？**
  A：`SparseArray` 直接用 `int[]` 当 key 避免 `Integer` 装箱；`ArrayMap` 用两个小数组存储 hash 和 kv，省掉 `Node` 对象开销（适合千条以内数据，大集合仍用 `HashMap`）。
- **Q14. Java 强、软、弱、虚四种引用区别？**
  A：强引用永不回收；软引用内存不足才收；弱引用下一次 GC 即收；虚引用随时可能收，需配 `ReferenceQueue` 追踪销毁并清理堆外资源。
- **Q15. `volatile` 能保证原子性吗？它到底保证什么？**
  A：**不能**保证原子性（`i++` 仍会竞争出错）。它保证**可见性**（写后刷主内存、读前失效缓存）和**有序性**（插内存屏障防重排序）。
- **Q16. 双重检查单例（DCL）为什么必须加 `volatile`？**
  A：防止 `new` 的“分配内存 → 初始化 → 赋值引用”第 2、3 步重排，避免其他线程拿到非空但未初始化完成的半成品对象。
- **Q17. `synchronized` 和 `ReentrantLock` 对比？**
  A：`synchronized` 隐式加解锁简单高效；`ReentrantLock` 显式加解锁（放 `finally`），额外支持可中断、超时 `tryLock`、公平锁和多 `Condition` 等待队列。
- **Q18. `ThreadPoolExecutor` 7 个参数和任务提交流程？**
  A：核心数 → 队列 → 最大数 → 拒绝策略（另含存活时间、单位、线程工厂）。先填满核心线程 → 再进队列 → 队列满再开非核心线程 → 达最大数走拒绝策略。
- **Q19. `ThreadLocal` 原理和内存泄漏原因？**
  A：每个 `Thread` 内部维护 `ThreadLocalMap`，key 是 `ThreadLocal` 的弱引用、value 是强引用。若 `ThreadLocal` 回收但线程长期存活（如线程池），value 会残留泄漏；用完应显式 `remove()`。
- **Q20. `equals` 和 `hashCode` 为什么必须一起重写？**
  A：哈希集合先按 `hashCode` 找桶，再按 `equals` 对比。若两对象 `equals` 为真但 `hashCode` 不同，放入 `HashMap`/`HashSet` 会落入不同桶导致查不到或重复存。

### 模块 3：C / C++、Linux 与 JNI（10 题）
- **Q21. 指针和引用的区别？**
  A：指针存地址、可为空、可重新指向别人；引用是别名、声明必须绑定且不可改绑。
- **Q22. 什么是野指针和释放后误用（UAF）？**
  A：指针指向已 `free/delete` 或未初始化的无效内存，读写会引发静默踩内存或 `SIGSEGV` 崩溃；释放后应及时置 `nullptr`。
- **Q23. `std::move` 干了什么？它真的移动了内存数据吗？**
  A：`std::move` 本身只是类型转换（转成右值引用），让接收方的移动构造/赋值函数把内部指针“过户”过来，避免深拷贝。
- **Q24. AOSP 中 `sp<T>` 和 `wp<T>` 解决什么问题？**
  A：`sp` 是强智能指针自动管理引用计数释放内存；`wp` 是弱指针用于**打破循环强引用泄漏**，使用前须调用 `promote()` 原子升级为 `sp` 判空防并发释放。
- **Q25. 为什么多线程 C++ 里常用 `std::lock_guard`？**
  A：基于 RAII 思想，构造加锁、析构自动解锁，即使中途早退或抛异常也绝不漏解锁。
- **Q26. `condition_variable::wait` 为什么要用 `while` 而不是 `if`？**
  A：防止操作系统层面的**虚假唤醒（spurious wakeup）**或条件刚被别的消费者抢走，醒来必须重新校验条件是否真成立。
- **Q27. JNI 静态注册与动态注册区别？**
  A：静态按长规则函数名首次懒匹配；动态在 `JNI_OnLoad` 通过 `JNINativeMethod` 映射表一次性注册，AOSP 基本全用动态（启动快、函数名干净）。
- **Q28. `JNIEnv*` 能不能跨线程共享？**
  A：**绝对不行！** `JNIEnv*` 绑定当前线程；跨线程回调 Java 需缓存全局 `JavaVM*`，在新线程里调 `AttachCurrentThread()` 获取专属 `JNIEnv*`。
- **Q29. JNI 局部引用和全局引用有什么坑？**
  A：循环内大量创建 LocalRef 不释放会撑爆引用表崩溃；GlobalRef 不手动 `DeleteGlobalRef` 会造成永久内存泄漏。
- **Q30. 为什么 AOSP 开始引入 Rust？**
  A：通过编译期所有权与借用检查，在**零 GC 开销**下根治 C/C++ 的越界、UAF 和数据竞争等高危内存漏洞（用于蓝牙、安全组件、Binder 等）。

### 模块 4：开机流程、分区、SELinux 与量产定制（10 题）
- **Q31. 简述 Android 从按下电源键到看到桌面的主流程？**
  A：`BootROM` → `Bootloader` → `Linux Kernel` → `init (PID 1)` → 拉起 `servicemanager/vold/SurfaceFlinger/HAL/Zygote` → `Zygote` `fork` 出 `SystemServer` → 三阶段启 100+ 系统服务 → `AMS.systemReady()` 拉起 `SystemUI` 和 `Launcher`。
- **Q32. `init` 进程主要干哪几件事？**
  A：挂分区建节点、加载启用 SELinux、启属性服务、解析 `init.rc` 拉起守护进程、回收僵尸进程并监控关键服务重启。
- **Q33. `Zygote` 为什么要提前 `preload()` 类和资源？**
  A：利用 Linux `fork()` 写时复制，所有新 App 只读共享同一份系统类/资源物理页，兼顾极速冷启动与大幅省 RAM。
- **Q34. `AMS` 通知 `Zygote` 创建新 App 进程为什么用 Socket 而非 Binder？**
  A：Binder 依赖多线程池，而在 Linux 下 `fork` 多线程进程极易把其他线程持有的锁冻死在子进程里造成死锁；`Zygote` 必须保持单线程等待，故用 `LocalSocket`。
- **Q35. `SystemServer` 挂掉手机会发生什么？**
  A：父进程 `Zygote` 感知其死亡会主动退出，`init` 随即重拉 `Zygote` 和 `SystemServer` 与所有上层 App（表现为**软重启/黑屏重回开机动画**，不重启内核）。
- **Q36. `SystemProperties` 为什么读很快？`ro.` / `persist.` / `ctl.` 前缀含义？**
  A：基于共享内存映射免 Binder 直读；`ro.` 只读不可改，`persist.` 写磁盘重启保留，`ctl.start/stop` 触发 `init` 启停服务。
- **Q37. 看到 `avc: denied` 日志怎么排查和修复？**
  A：说明被 **SELinux** 拦截。读清 `scontext`（谁）、`tcontext`（目标）、`tclass`（类型）、动作 `{...}`；先 `setenforce 0` 验证是否为门禁所致，正式版本按**最小权限**补 `.te` 规则，绝不关闭 SELinux！
- **Q38. `user` / `userdebug` / `eng` 编译版本区别？**
  A：`user` 正式出厂不可 `adb root`；`userdebug` 可 `root` 用于日常开发与性能测试；`eng` 日志最全且关部分优化用于早期板卡调试。
- **Q39. OEM 定制为什么优先用 `RRO` 而不直接改 AOSP XML？**
  A：解耦上游代码、降低升级合并冲突、支持动态皮肤/SKU 切换，也更容易通过 Google CTS 检查。
- **Q40. `Virtual A/B` 与动态分区 `super.img` 解决什么问题？**
  A：动态分区灵活调配 `system/vendor/product` 空间防爆盘；Virtual A/B 让 OTA 后台无感写入、重启切槽位、失败自动回滚，同时用 Snapshot COW 节省一半槽位空间。

### 模块 5：Binder 与 IPC 通信（10 题）
- **Q41. 为什么 Android 选 Binder 而不是 Pipe/Socket？**
  A：① 性能：只拷贝 **1 次**；② 安全：内核自动附带真实 UID/PID 防伪造；③ 易用：面向对象 RPC 模型。
- **Q42. Binder 怎么做到“一次拷贝”？**
  A：接收方用 `mmap` 让同一块物理页同时映射进内核空间与自身用户空间；发送方只需 `copy_from_user` 拷贝一次到内核缓冲区，接收方立即可读。
- **Q43. `ServiceManager` 在 Binder 里扮演什么角色？句柄号是多少？**
  A：相当于通讯录/DNS 总机，固定句柄为 **`0`**；Server 先 `addService` 登记，Client 先 `getService` 查出代理对象。
- **Q44. `Binder` / `BinderProxy` 和 Native 层 `BBinder` / `BpBinder` 的关系？**
  A：`Binder`（Java 服务端）对应 `BBinder`（C++）；`BinderProxy`（Java 客户端句柄代理）对应 `BpBinder`（C++），中间由 JNI 桥接。
- **Q45. `TransactionTooLargeException` 根因及解决办法？**
  A：进程映射的 Binder 缓冲总大小约 **1MB-8KB** 且由该进程所有并发事务共享。解决：不传大图/大列表，改传 `Uri`/文件路径，或用 `Ashmem`/`memfd` 共享内存传 `fd`、分页拉取。
- **Q46. `oneway` 关键字有什么效果和隐藏限制？**
  A：标记为异步单程调用，发送方不等返回直接往下跑（仅限 `void` 方法）。隐藏限制：**所有异步事务共享总缓冲区的一半（约 512KB）**，且同一节点发太猛仍会报错或丢包。
- **Q47. Binder 线程池默认上限是多少？被打满会怎样？**
  A：Java 层默认 `15` 个工作线程（算上发起端线程上限通常称 16）；`SystemServer` 等会调大（如 31）。全被慢调用占满后，后续同步请求无限排队，直接引发级联 **ANR**！
- **Q48. `DeathRecipient`（死亡通知）有什么用？**
  A：当远端 Server 进程意外崩溃时，Binder 驱动通知 Client 的 `binderDied()` 回调，便于清理脏缓存或自动重连服务（如 WMS 监测到 App 死了自动摘除其窗口）。
- **Q49. 如何在跨进程时校验调用方权限？**
  A：服务端通过 `Binder.getCallingUid()` / `getCallingPid()`（内核填入不可伪造！）配合 `enforceCallingPermission()` 校验；若需临时用系统自身身份办事需 `clearCallingIdentity()` 并在 `finally` 中 `restoreCallingIdentity()`！
- **Q50. 传递 5MB 大图片，除了文件路径还有哪种 IPC？**
  A：用匿名共享内存 **`Ashmem / memfd`**，把数据写进共享内存后仅通过 Binder 传递它的 **文件描述符（`fd`）**，做到 **0 次数据拷贝**！

### 模块 6：Handler、设计模式与核心系统服务（10 题）
- **Q51. 主线程 `Looper.loop()` 死循环为什么不卡死、不耗电？**
  A：没消息时 `MessageQueue.next()` 阻塞在 Linux `epoll_wait`（`nativePollOnce`）让出 CPU 睡眠；真正卡死的是单条消息耗时太久或主线程等锁。
- **Q52. 同步屏障（`SyncBarrier`）是什么？怎么用？**
  A：`target == null` 的特殊消息节点；遇到它时队列跳过所有普通同步消息，**优先放行异步消息**（主要是 `Choreographer` 的 `VSync` 绘制回调），用完必须及时移除！
- **Q53. `IdleHandler` 的执行时机和经典用途？**
  A：当队列暂时为空或队头定时消息未到点时执行；适合把非首屏关键初始化（埋点/预加载）挪到主线程空闲期做，降低冷启动耗时。
- **Q54. 如何正确避免 `Handler` 内存泄漏？**
  A：使用 `static` 内部类（或独立类）+ `WeakReference<Activity>`，并在 `onDestroy()` 调用 `removeCallbacksAndMessages(null)`。
- **Q55. AOSP 里你见过哪 5 种以上设计模式？**
  A：代理（Binder Stub/Proxy）、单例（`ActivityThread`/`WindowManagerGlobal`）、观察者（`ContentObserver`/`Broadcast`）、责任链（事件分发）、模板方法（`View.draw`）、建造者（`Transaction.Builder`）、状态机（Wi-Fi/蓝牙 `StateMachine`）。
- **Q56. Android 10 以后 `AMS` 和 `ATMS` 怎么分工？**
  A：`ATMS` 负责 Activity、Task、TaskFragment、多窗口栈调度与生命周期；`AMS` 专注进程生命周期、内存调整（`OomAdjuster`）、Service、Broadcast、Provider。
- **Q57. `Activity` 冷启动流程里 `ClientTransaction` 起什么作用？**
  A：将原本零散的生命周期调用统一打包为“事务回调项 + 期望目标状态”，由 `ActivityThread.H` 切主线程交 `TransactionExecutor` 按状态机严格推进，消除生命周期错乱。
- **Q58. Android 14 广播队列 `BroadcastQueueModernImpl` 改进了什么？**
  A：把过去“全局单队列串行”改为“按接收进程分队列调度并合理并发”，彻底避免一个卡死慢 App 阻塞所有其他 App 收广播。
- **Q59. 系统怎么决定先杀哪个后台进程？（`oom_adj` / `Freezer` / `LMKD`）**
  A：`OomAdjuster` 动态打分（越小越重要，前台 0、缓存 900～999）；进后台先经 `Cached App Freezer` 冻结省电，内存压力 **`PSI`** 超标时由 `LMKD` 按分数从大到小果断查杀。
- **Q60. `Watchdog`（看门狗）触发重启的机制是什么？**
  A：定期往 `SystemServer` 关键线程（`main`/`fg`/`ui`/`io`/`display` 等）派发检测任务并监测核心锁；超过 60 秒未喂狗则导出全系统线程快照后杀掉 `SystemServer` 软重启。

### 模块 7：View、事件分发、WMS 与图形渲染（10 题）
- **Q61. 为什么 `Application` 的 `Context` 不能用来弹 `Dialog`？**
  A：`WMS` 添加应用窗口需核验合法的 `Window Token`（归属 `ActivityRecord`）；`Application` 和 `Service` 无 `Activity` Token，强行弹会报 `BadTokenException`。
- **Q62. `requestLayout()` 和 `invalidate()` 区别？**
  A：`requestLayout()` 逐级上报重新触发 `measure → layout`（视情况 `draw`）；`invalidate()` 一般只标记脏区重走 `draw`。
- **Q63. 子线程一定不能更新 UI 吗？为什么会崩？**
  A：`ViewRootImpl.checkThread()` 会拦截非创建 UI 树的线程抛异常（UI 树非线程安全）；虽极早期 `onCreate` 里 `ViewRootImpl` 尚未生成时偶发没拦住，但仍属严重隐患绝不该这么写。
- **Q64. 触摸事件分发三部曲和 `ACTION_CANCEL` 出现时机？**
  A：`dispatchTouchEvent` → `onInterceptTouchEvent`（仅 ViewGroup）→ `onTouchEvent`。当子 View 已接手 `DOWN`，但父容器后续半路 `intercept` 抢走事件时，系统向子 View 补发 `ACTION_CANCEL`。
- **Q65. 说出 `WMS` 现代 `WindowContainer` 树的核心层级？**
  A：`RootWindowContainer` → `DisplayContent` → `DisplayArea / TaskDisplayArea` → `Task` → `ActivityRecord` → `WindowState`。
- **Q66. `Shell Transitions`（Android 13+）相比旧转场架构优势？**
  A：把动画逻辑下放到 `SystemUI` 的 **`WMShell`** 独立进程，减轻 `system_server` 负担，动画衔接更丝滑且方便 OEM 与 `Launcher3` 定制。
- **Q67. `View`、`Window`、`Surface`、`Canvas` 怎么区分？**
  A：`View` 是控件逻辑树；`Window` 是窗口抽象（管样式焦点层级）；`Surface` 是后台连着显存的画布；`Canvas` 是往画布上涂像素的画笔 API。
- **Q68. `BLASTBufferQueue`（Android 12+）解决了什么老痛点？**
  A：旧版 `BufferQueue` 中 App 提交画与 WMS 改大小分开走通道易闪烁/黑边；`BLASTBufferQueue` 将 `GraphicBuffer` 塞进 `SurfaceControl.Transaction`，确保画面与几何位置**原子同步**到 `SurfaceFlinger`。
- **Q69. `SurfaceView`、`TextureView` 和普通 `View` 本质区别？**
  A：`SurfaceView` 靠“挖洞”独占独立 `Surface`（可子线程画、常走 HWC 硬件合成省电，但裁圆角/动画受限）；`TextureView` 底层是纹理画在宿主窗口内（可随便圆角旋转动画，但多一次 GPU 合成）；普通 `View` 共享窗口 `Surface`。
- **Q70. `SurfaceFlinger` 中 GPU 合成与 `HWC` 硬件合成区别？双/三缓冲目的？**
  A：规则图层直接走 **`HWC` 显示芯片叠加**极省电；复杂效果/超层数退回 **GPU 合成**。双缓冲防画一半上屏导致撕裂；三缓冲减少偶发画慢导致的干等掉帧（代价是微增显存与至多 1 帧延迟）。

### 模块 8：Input、ART、HAL 与安全（10 题）
- **Q71. 描述一次手指点击从硬件到按钮 `onClick()` 的全链路？**
  A：`/dev/input/eventX` → `EventHub` → `InputReader` → `InputDispatcher`（查 WMS 窗口表）→ `InputChannel (SocketPair)` → `ViewRootImpl` → 事件分发三部曲 → `onClick()`。
- **Q72. Input ANR 准确在什么情况下弹出？**
  A：事件写入 `InputChannel` 后默认计时 **5 秒**，App 一直未发回 `finishInputEvent` 完成回执且发生后续等待超时。
- **Q73. 为什么 `InputChannel` 用 `SocketPair` 而不是 Binder？**
  A：输入事件要求极低延迟全双工通信，且没有 1MB 缓冲/线程池排队风险，用一对本机 `Unix SocketPair` 更轻量确定。
- **Q74. ART 混合编译（解释 + JIT + AOT）和 `Baseline Profile` 是什么？**
  A：装时快速解释执行，使用时 JIT 记录热点 Profile，闲时充电再做 AOT；`Baseline Profile` 直接随安装包/商店预置热点函数清单，让首装冷启动就飞快！
- **Q75. `.dex`、`.odex`、`.vdex`、`.art` 各存啥？**
  A：`.dex` 原始字节码；`.odex` 编译出的机器码；`.vdex` 预校验字节码；`.art` 预初始化热点类/字符串映像。
- **Q76. 类加载双亲委派机制的作用？**
  A：先交父 `ClassLoader` 查找，防止恶意篡改核心系统类（如假 `java.lang.String`）并避免重复加载。
- **Q77. ART GC 怎么降低掉帧卡顿？**
  A：采用 **Concurrent Copying (CC)** 和 **`Userfaultfd` CMC 并发压缩回收**，将对象拷贝整理放到与业务线程并发执行，极大缩短 STW 暂停时间。
- **Q78. `Project Treble` 和 `AIDL HAL` 的意义是什么？**
  A：解耦 Google `system` 框架与芯片 `vendor` 实现，加速大版本升级。新版本用统一的 **`AIDL HAL`**（配合 `VINTF` 兼容性矩阵）取代老 `HIDL`。
- **Q79. Android 文件级加密 `FBE` 中 DE 与 CE 的区别？**
  A：**DE（设备加密）**开机即可解密（支撑闹钟、电话、锁屏）；**CE（凭据加密）**须输入锁屏密码后才解密（保护相册、聊天记录隐私）。
- **Q80. APK 签名 v1 / v2 / v3 / v4 核心区别？**
  A：v1 逐文件 JAR 签（易被插改未签区）；v2/v3 整包哈希防篡改（v3 支持密钥轮换）；v4 流式签名支撑增量边下边装。

### 模块 9：ANR、Crash、Perfetto 与优化实战（10 题）
- **Q81. 四类 ANR 的默认触发时间是多少？**
  A：Input **5s**；Broadcast 前台 **10s** / 后台 **60s**；Service 前台 **20s** / 后台 **200s**；Provider publish 约 **10s**。
- **Q82. 排查 ANR 时第一步、第二步分别看什么？**
  A：① 看 `events`/`system` 日志确认 `ANR in` 时间点、原因和 **`CPU usage`**（先排除整机 CPU 满载/IO 卡死）；② 读 `/data/anr/traces.txt` 里 `main` 线程状态（`Runnable` / `Blocked` / `Native talkWithDriver` 等）。
- **Q83. 如果 `traces.txt` 里 `main` 主线程看起来是空闲的，可能是什么原因？**
  A：抓堆栈比卡顿晚了一拍（阻塞刚刚结束）；或 `system_server` 忙/Binder 线程池满了；或整机 CPU 被抢没调度上。
- **Q84. 怎么看懂 Native Crash `Tombstone` 并定位到具体源码行？**
  A：先看 `signal`（如 `SIGSEGV`、`SIGABRT`）和 `fault addr`（如 `0x0`/`0x10` 多为空指针），再拿未去符号的 `symbols/` 用 `ndk-stack` 或 `addr2line` 还原 `backtrace` 的 `pc` 偏移。
- **Q85. `Perfetto` 查掉帧必看哪 5 条泳道？**
  A：`VSync` 节拍、App `UI 主线程`（`doFrame`）、`RenderThread`（GPU 负担）、`SurfaceFlinger` 合成泳道、以及 **CPU 调度状态**（区分 `Running` / `Runnable` 等核 / `D` 状态等 IO）。
- **Q86. `Simpleperf` 火焰图怎么读？**
  A：纵轴是调用栈深度，**横轴宽度代表采样占比（CPU 耗时）**；找最宽的平顶山头即可定位热点函数。
- **Q87. `VSS` / `RSS` / `PSS` / `USS` 各自适合看什么？**
  A：`VSS` 虚拟内存参考意义小；`RSS` 含完整共享库；**`PSS` 按比例摊共享内存，评估整机占用最准**；**`USS` 独占内存，抓泄漏最准**。
- **Q88. 冷启动慢常见 5 个优化手段？**
  A：主线程 SDK 异步/延迟/`IdleHandler` 初始化、精简首屏布局层级、使用 `Baseline Profile`、移走主线程 I/O、系统级启动提频绑大核（Boost）。
- **Q89. 排查待机掉电过快先查什么？**
  A：用 `dumpsys batterystats` / Battery Historian 查长期持有的 **`WakeLock`**、高频唤醒 `Alarm`/扫描、后台未冻结进程、屏幕亮度和 GPU 过度合成。
- **Q90. 手机“一玩久/暴晒就突然变卡”，除了 App 代码还可能是什么？**
  A：**温控降频（`ThermalService`）**！执行 `dumpsys thermalservice` 查温度等级是否限制了 CPU 频率或锁了刷新率。

### 模块 10：方向专精（车机/OEM/APM）与工程场景设计（10 题）
- **Q91. 车机 AAOS 中汽车信号怎么传到中控 App？**
  A：ECU/CAN 总线 → **`VHAL` (AIDL HAL)** → **`CarService`** → `CarPropertyManager` → 车机 App。
- **Q92. 车机 `Hypervisor`（如 QNX + Android）解决了什么问题？**
  A：一芯多系统隔离：让安全要求极高的仪表盘/倒车警示跑实时系统（QNX），娱乐导航跑 Android，互不影响故障隔离。
- **Q93. 车机倒车影像为什么要做 `EVS` 快启？**
  A：法规要求点火后极短时间内出画面，等不及 `SystemServer` 启动；EVS 用轻量 Native 守护进程直通摄像头和屏幕抢先渲染。
- **Q94. `SystemUI` 与 `Launcher3` 的 `Quickstep` 是怎么协同的？**
  A：全面屏上滑手势由 `SystemUI`/`Launcher3` 的 `Quickstep` 配合 `WMShell`、`Shell Transitions` 与 `ATMS` 实时接管窗口缩略图动效。
- **Q95. `RecyclerView` 四级缓存分别是哪四级？哪级免走 `onBindViewHolder`？**
  A：`mAttachedScrap/mChangedScrap`、`mCachedViews`（默认 2，**免 rebind！**）、`mViewCacheExtension`、`RecycledViewPool`（默认每类 5，需 rebind）。
- **Q96. 字节码插桩（ASM）与 `PLT/GOT Hook`、`Inline Hook` 的核心区别？**
  A：ASM 在**编译期**改 `.class` 无侵入加代码；`PLT/GOT` 运行时改动态库导入表跳转指针（稳妥低风险）；`Inline Hook` 运行时直接改写函数头指令（强但复杂度高）。
- **Q97. `Jetpack Compose` 与 `Flutter` 渲染链路本质差别？**
  A：Compose 是声明式 UI 智能重组，最终仍跑在原生 Android View/RenderNode/Skia 管线上；Flutter 自带 Dart 与 Impeller/Skia 引擎直接画进 `Surface`/`Texture`，绕开原生控件体系。
- **Q98. 改完 AOSP 代码提交前，怎么证明没改坏？**
  A：本地先跑 **`atest`** 单元测试，涉及兼容性模块再针对性跑单条 **`CTS/VTS`** 用例，提交 Gerrit 后等 CI 自动编译验证通过。
- **Q99. 手机/车机升级支持 `16KB Page Size` 要注意什么？**
  A：以前按 4KB 对齐编的老旧 Native `.so` 动态库会加载失败崩溃，必须升级 NDK 并按 16KB 页对齐重新编译验证。
- **Q100. 给你一个“全局下滑掉帧率从 8% 降到 2%”的需求，你怎么推进？**
  A：先明确 KPI 与复现机型/温控前提 → 用 `Perfetto` + `gfxinfo` 抓出真实瓶颈（主线程 / RenderThread / CPU 调度 / GC / HWC）→ 设计改动方案评估内存与功耗副作用并留回滚开关 → 改后同条件压测对比量化收益与 CTS 回归。

---
