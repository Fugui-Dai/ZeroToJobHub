## 附录一：5 大核心主干「源码级逐行走读 + 时序图」

> 这一部分带你跨越「懂概念 → 真看懂 AOSP 代码」的门槛。代码为对应 AOSP 版本的**精简真实骨架 + 逐行中文注释**（省去参数校验与日志分支，方便一口气看穿主脉络；你随时可在 `cs.android.com` 按文件路径查看完整原版）。

### 走读 1：开机主干（`init` → `ZygoteInit` → `SystemServer`）

**关键路径**：
- `system/core/rootdir/init.zygote64.rc`
- `frameworks/base/core/java/com/android/internal/os/ZygoteInit.java`
- `frameworks/base/services/java/com/android/server/SystemServer.java`

```text
init (PID=1) ──exec──→ app_process64 --zygote --start-system-server
                            │
                            ▼
                  ZygoteInit.main()
                    ├── preload()                  ← 预加载常用类/资源（COW 共享省内存）
                    ├── new ZygoteServer()         ← 建 LocalSocket 等 AMS（保持单线程！）
                    ├── forkSystemServer()         ← fork 出长子 SystemServer！
                    │         │
                    │         ▼ (子进程分支)
                    │   SystemServer.run()
                    │     ├── createSystemContext()
                    │     ├── startBootstrapServices()  (ATMS/AMS/PMS/DMS/Power)
                    │     ├── startCoreServices()       (Battery/UsageStats)
                    │     ├── startOtherServices()      (WMS/Input/Notification/Watchdog)
                    │     └── AMS.systemReady() → 拉起 SystemUI + Launcher 桌面
                    │
                    └── zygoteServer.runSelectLoop() ← 父进程死循环守着 Socket 等造新 App
```

```java
// ZygoteInit.java 核心骨架
public static void main(String[] argv) {
    ZygoteServer zygoteServer = null;
    try {
        // 1. 建立本地 Socket（不是 Binder！因为 fork 前必须避免多线程死锁）
        zygoteServer = new ZygoteServer(isPrimaryZygote);
        // 2. 预加载几千个高频类与主题资源（以后 fork 出来的 App 靠写时复制只读共享）
        preload(bootTimingsTraceLog);
        // 3. 启动后紧接着 fork 出 SystemServer 超级大管家
        if (startSystemServer) {
            Runnable r = forkSystemServer(abiList, zygoteSocketName, zygoteServer);
            // fork 返回两次：子进程(SystemServer)拿到非空 Runnable，直接 run()！
            if (r != null) {
                r.run();   // → 最终反射调用 SystemServer.main()
                return;
            }
        }
        // 4. 父进程(Zygote 本体)进入 epoll/select 循环，等待 AMS 喊它生新 App
        caller = zygoteServer.runSelectLoop(abiList);
    } finally { ... }
    // 子进程(新 App)会退出循环并拿到 caller.run()，反射调用 ActivityThread.main()！
    if (caller != null) { caller.run(); }
}
```

---

### 走读 2：Binder 主干（`ServiceManager` 注册 / 查找 & 一次 `transact` 调用）

**关键路径**：
- `frameworks/base/core/java/android/os/Binder.java`
- `frameworks/native/libs/binder/IPCThreadState.cpp`
- `frameworks/native/cmds/servicemanager/ServiceManager.cpp`

```text
Server (MyService extends Stub)        ServiceManager (handle=0)         Client (App)
  │ addService("my_svc", this)                 │                              │
  ├────────────── Binder (mmap 1次拷贝) ───────→│ 存入 map["my_svc"]=ref       │
  │                                            │←── getService("my_svc") ─────┤
  │                                            ├── 返回代理句柄 → BinderProxy ─→│
  │                                                                           │
  │◄────────── 内核唤醒 Server Binder 线程 ─────── mRemote.transact(CODE,data) ─┤
  │ onTransact(code, data, reply, flags)                                      │
  │   → 解包执行 add(a, b) → 写入 reply ───────────────────────────────────────→│ 解包返回 int
```

```java
// AIDL 生成的 Stub 与 Proxy 核心骨架（一看就懂没有魔法！）
public static abstract class Stub extends Binder implements IMyDemo {
    // 服务端收到内核送来的包裹时触发
    @Override
    protected boolean onTransact(int code, Parcel data, Parcel reply, int flags) {
        switch (code) {
            case TRANSACTION_add: {
                data.enforceInterface(DESCRIPTOR);     // 校验“接头暗号”防调用错接口
                int a = data.readInt();                // 从 Parcel 拆出参数
                int b = data.readInt();
                int result = this.add(a, b);           // ← 真正执行你的业务逻辑！
                reply.writeNoException();
                reply.writeInt(result);                // 把返回值写回 reply 包裹
                return true;
            }
        }
        return super.onTransact(code, data, reply, flags);
    }

    // 客户端手里拿到的“替身 Proxy”
    private static class Proxy implements IMyDemo {
        private IBinder mRemote;  // 底层就是 BinderProxy，指向内核句柄
        @Override
        public int add(int a, int b) throws RemoteException {
            Parcel data = Parcel.obtain();
            Parcel reply = Parcel.obtain();
            try {
                data.writeInterfaceToken(DESCRIPTOR);
                data.writeInt(a);
                data.writeInt(b);
                // 同步调用：当前线程阻塞进内核，直到服务端 onTransact 写完 reply 返回！
                // （如果方法标了 oneway，最后一个参数传 FLAG_ONEWAY，发完立刻返回）
                mRemote.transact(TRANSACTION_add, data, reply, 0);
                reply.readException();
                return reply.readInt();
            } finally {
                reply.recycle();
                data.recycle();
            }
        }
    }
}
```

---

### 走读 3：`Activity` 冷启动主干（`ATMS` → `ClientTransaction` → `ActivityThread`）

**关键路径**：
- `frameworks/base/services/core/java/com/android/server/wm/ActivityTaskManagerService.java`
- `frameworks/base/services/core/java/com/android/server/wm/ActivityStarter.java`
- `frameworks/base/core/java/android/app/ActivityThread.java`

```text
Launcher ──startActivity()──→ ATMS ──→ ActivityStarter.execute()
                                           ├── 查 PMS 解析目标 Activity & 权限
                                           ├── 创建 ActivityRecord + Task
                                           └── 通知 Launcher onPause()
                                                    │
Launcher pause 完成 ──activityPaused()──→ ATMS 发现微信未运行
                                           └── AMS 经 LocalSocket 找 Zygote fork 新进程
                                                    │
微信进程 ActivityThread.main() ◄────────────────────┘
  ├── Looper.prepareMainLooper()
  ├── thread.attach(false, ...) ──Binder──→ AMS.attachApplication(mAppThread)
  │                                               │
  │                                    构造 ClientTransaction（指令单）：
  │                                      • Callbacks: [LaunchActivityItem]
  │                                      • LifecycleState: ResumeActivityItem
  │◄──────── scheduleTransaction() ───────────────┤
  ├── ActivityThread.H (Handler) 切到主线程
  └── TransactionExecutor 顺序执行：
        handleLaunchActivity() → onCreate() → onStart() → onResume()！
```

```java
// ActivityThread.java 核心骨架（每个 App 的真正入口！）
public static void main(String[] args) {
    Looper.prepareMainLooper();          // 1. 给主线程装上 Looper + MessageQueue
    ActivityThread thread = new ActivityThread();
    thread.attach(false, startSeq);      // 2. 向 AMS 报到，递上 ApplicationThread 遥控器
    Looper.loop();                       // 3. 开启消息死循环（永不主动退出，没活时 epoll 睡觉）
}

// 收到服务端发来的 LaunchActivityItem 后真正实例化 Activity：
public Activity handleLaunchActivity(ActivityClientRecord r, ...) {
    WindowManagerGlobal.initialize();
    // 反射 new 出目标 Activity，创建 ContextImpl，并依次回调 attach() → onCreate() → onStart()
    Activity a = performLaunchActivity(r, customIntent);
    return a;
}
```

---

### 走读 4：`Handler / Looper / MessageQueue` 与 `SyncBarrier` 逐行走读

**关键路径**：
- `frameworks/base/core/java/android/os/Looper.java`
- `frameworks/base/core/java/android/os/MessageQueue.java`

```java
// Looper.java 核心 loop()
public static void loop() {
    final Looper me = myLooper();
    final MessageQueue queue = me.mQueue;
    for (;;) {
        // 没消息就阻塞在 nativePollOnce(epoll_wait)，释放 CPU 不耗电！
        if (!loopOnce(me, ident, thresholdOverride)) {
            return;
        }
    }
}

// MessageQueue.java 核心 next() —— 最常被问“同步屏障在哪生效？”
Message next() {
    int nextPollTimeoutMillis = 0;
    for (;;) {
        // ① 先让 Linux epoll 等消息（-1 无限睡，0 不睡，>0 最多睡这么多毫秒等定时消息）
        nativePollOnce(ptr, nextPollTimeoutMillis);
        synchronized (this) {
            final long now = SystemClock.uptimeMillis();
            Message prevMsg = null;
            Message msg = mMessages;
            // ② 关键！如果队头是“无 target 的同步屏障（SyncBarrier）”
            if (msg != null && msg.target == null) {
                // 跳过所有普通同步消息，一直往后找第一条“异步消息（如 VSync 渲染！）”！
                do {
                    prevMsg = msg;
                    msg = msg.next;
                } while (msg != null && !msg.isAsynchronous());
            }
            if (msg != null) {
                if (now < msg.when) {
                    // 还没到点，算出还需要睡多久，下一轮去 epoll 接着睡
                    nextPollTimeoutMillis = (int) Math.min(msg.when - now, Integer.MAX_VALUE);
                } else {
                    // 到点了！把 msg 从链表摘出来，立刻返回给 Looper 去执行！
                    if (prevMsg != null) prevMsg.next = msg.next;
                    else mMessages = msg.next;
                    msg.next = null;
                    return msg;
                }
            } else {
                nextPollTimeoutMillis = -1; // 空箱子，安心无限睡
            }
            // ③ 队列空或暂时没到点 → 顺手执行登记的 IdleHandler！
            ...
        }
    }
}
```

---

### 走读 5：渲染与触控主干（`Choreographer` → `ViewRootImpl` → `SurfaceFlinger` / `Input`）

**关键路径**：
- `frameworks/base/core/java/android/view/Choreographer.java`
- `frameworks/base/core/java/android/view/ViewRootImpl.java`
- `frameworks/native/services/surfaceflinger/SurfaceFlinger.cpp`

```text
── 渲染线（每隔 16.6ms 或 8.3ms 一次 VSync）──
VSync-app 到达 → Choreographer.doFrame(frameTimeNanos)
  ├── doCallbacks(CALLBACK_INPUT)           ← 1. 处理积累触摸
  ├── doCallbacks(CALLBACK_ANIMATION)       ← 2. 算动画帧
  ├── doCallbacks(CALLBACK_INSETS_ANIMATION)← 3. 键盘/状态栏动画
  └── doCallbacks(CALLBACK_TRAVERSAL)       ← 4. 调用 ViewRootImpl.performTraversals()
        ├── performMeasure()                ← 量尺寸
        ├── performLayout()                 ← 排位置
        └── performDraw() → 录 DisplayList 交 RenderThread (GPU) 画进 GraphicBuffer
              └── BLASTBufferQueue 把 Buffer 放进 Transaction 提交 SurfaceFlinger
                    └── SurfaceFlinger 收到 VSync-sf → HWC/GPU 合成 → 刷屏显示！

── 触控线（异步并行于渲染）──
/dev/input/eventX → EventHub → InputReader → InputDispatcher (查 WMS 窗口表)
  → InputChannel (SocketPair) → App 主线程 WindowInputEventReceiver
  → DecorView.dispatchTouchEvent() → onInterceptTouchEvent() → onTouchEvent()
  → 处理完发 finishInputEvent 回执（超过 5 秒未回且超时 → 弹 Input ANR！）
```

```java
// ViewRootImpl.java 的“每次刷新都要先贴同步屏障！”关键逻辑
void scheduleTraversals() {
    if (!mTraversalScheduled) {
        mTraversalScheduled = true;
        // 往主线程 MessageQueue 插一张 VIP 同步屏障，防止绘制被普通慢消息堵住！
        mTraversalBarrier = mHandler.getLooper().getQueue().postSyncBarrier();
        // 向 Choreographer 登记“下一个 VSync 来时请叫我跑 mTraversalRunnable”
        mChoreographer.postCallback(Choreographer.CALLBACK_TRAVERSAL, mTraversalRunnable, null);
    }
}

void doTraversal() {
    if (mTraversalScheduled) {
        mTraversalScheduled = false;
        // 务必及时撤掉同步屏障！不然普通消息永远饿死！
        mHandler.getLooper().getQueue().removeSyncBarrier(mTraversalBarrier);
        performTraversals();  // 依次触发 measure / layout / draw
    }
}
```

---
