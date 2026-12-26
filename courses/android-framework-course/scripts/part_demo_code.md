## 附录七：拿来就能跑的实战 Demo 代码包（3 个 Bug 复现 + 自定义系统服务）

### 包 1：第 46 课「故意造 3 个经典 Bug」Android Studio 最小工程模板

> 新建 Android Studio → **Empty Views Activity**（或勾选 Native C++），把以下 4 个核心文件拷进去即可分别复现 **① 死锁型 ANR ② Native `SIGSEGV` 崩溃 ③ 主线程掉帧卡顿**！（注意：**仅用于自己学习调试！**）

#### 1. `app/src/main/java/com/demo/buglab/MainActivity.java`
```java
package com.demo.buglab;

import android.os.Bundle;
import android.os.SystemClock;
import android.widget.Button;
import android.widget.LinearLayout;
import androidx.appcompat.app.AppCompatActivity;

public class MainActivity extends AppCompatActivity {
    static { System.loadLibrary("buglab"); }
    private static native void triggerNativeCrash();

    private final Object lockA = new Object();
    private final Object lockB = new Object();

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);

        Button btnAnr = new Button(this);
        btnAnr.setText("1. 触发死锁型 ANR（点完后连续点屏幕 5 秒）");
        btnAnr.setOnClickListener(v -> triggerDeadlockAnr());

        Button btnCrash = new Button(this);
        btnCrash.setText("2. 触发 Native SIGSEGV 崩溃（生成 Tombstone）");
        btnCrash.setOnClickListener(v -> triggerNativeCrash());

        Button btnJank = new Button(this);
        btnJank.setText("3. 模拟主线程掉帧卡顿（配合 Perfetto 录制）");
        btnJank.setOnClickListener(v -> simulateJank());

        root.addView(btnAnr);
        root.addView(btnCrash);
        root.addView(btnJank);
        setContentView(root);
    }

    // Bug 1：子线程先拿 A 等 B；主线程先拿 B 等 A → 经典环路死锁！
    private void triggerDeadlockAnr() {
        new Thread(() -> {
            synchronized (lockA) {
                SystemClock.sleep(200);
                synchronized (lockB) { /* 永远进不来 */ }
            }
        }, "Worker-Deadlock").start();

        SystemClock.sleep(100);
        synchronized (lockB) {
            SystemClock.sleep(200);
            synchronized (lockA) { /* 主线程卡死在这里！ */ }
        }
    }

    // Bug 3：每次点击故意在主线程连卡 6 帧（每帧约 60ms，远超 16.6ms！）
    private void simulateJank() {
        for (int i = 0; i < 6; i++) {
            SystemClock.sleep(60);
        }
    }
}
```

#### 2. `app/src/main/cpp/native-lib.cpp`
```cpp
#include <jni.h>
#include <cstdint>

struct FakeNode {
    int64_t a;
    int64_t b;
    int32_t value; // 偏移 0x10（16 字节），典型 Tombstone fault addr 0x10！
};

static volatile int32_t gSink = 0;

extern "C" JNIEXPORT void JNICALL
Java_com_demo_buglab_MainActivity_triggerNativeCrash(JNIEnv*, jclass) {
    FakeNode* node = nullptr;   // 故意空指针
    gSink = node->value;        // 触发 SIGSEGV (SEGV_MAPERR), fault addr 0x10
}
```

#### 3. `app/src/main/cpp/CMakeLists.txt`
```cmake
cmake_minimum_required(VERSION 3.22.1)
project("buglab")
add_library(buglab SHARED native-lib.cpp)
# 保留调试符号，方便用 ndk-stack / llvm-addr2line 精确还原到 native-lib.cpp 行号！
target_compile_options(buglab PRIVATE -g -O0)
```

#### 4. `app/build.gradle.kts` 关键片段
```kotlin
android {
    defaultConfig {
        externalNativeBuild { cmake { cppFlags += "" } }
    }
    externalNativeBuild {
        cmake { path = file("src/main/cpp/CMakeLists.txt") }
    }
}
```

#### 5. 三平台取证命令（点完对应按钮立刻跑）
- **Windows PowerShell**：
```powershell
adb pull /data/anr/ .\anr\ ; Select-String -Path .\anr\* -Pattern "waiting to lock|held by"
adb logcat -d -b crash > crash.txt
# 带符号 .so 位于 app\build\intermediates\cxx\Debug\...\obj\arm64-v8a\
adb shell dumpsys gfxinfo com.demo.buglab | Select-String "Janky frames"
```
- **macOS（`zsh`）& Linux（`bash`）**：
```bash
adb pull /data/anr/ ./anr/ && grep -nE "waiting to lock|held by" ./anr/*
adb logcat -d -b crash > crash.txt
# Linux NDK 符号还原工具目录含 linux-x86_64；macOS 含 darwin-x86_64（详情见附录六）
adb shell dumpsys gfxinfo com.demo.buglab | grep "Janky frames"
```

---

### 包 2：第 64 课「自定义系统服务 `PerfOverlayService`」完整 AOSP 模板

> 涵盖 **AIDL + 系统服务 + `SystemServer` 注册 + SELinux 最小权限 + `atest` 单元测试** 的完整闭环！

#### 1. `frameworks/base/core/java/android/os/IPerfOverlayManager.aidl`
```aidl
package android.os;

/** @hide */
interface IPerfOverlayManager {
    void setEnabled(boolean enabled);
    boolean isEnabled();
    String getSnapshot();
}
```

#### 2. `frameworks/base/services/core/java/com/android/server/perf/PerfOverlayService.java`
```java
package com.android.server.perf;

import android.content.Context;
import android.os.Binder;
import android.os.IPerfOverlayManager;
import android.os.SystemClock;
import com.android.server.SystemService;
import java.util.concurrent.atomic.AtomicBoolean;

public class PerfOverlayService extends SystemService {
    public static final String SERVICE_NAME = "perf_overlay";
    private final AtomicBoolean mEnabled = new AtomicBoolean(false);
    private final Object mLock = new Object();
    private long mLastToggleMs = 0L;

    public PerfOverlayService(Context context) {
        super(context);
    }

    @Override
    public void onStart() {
        publishBinderService(SERVICE_NAME, mBinder);
    }

    private final IPerfOverlayManager.Stub mBinder = new IPerfOverlayManager.Stub() {
        private void enforcePermission() {
            // 仅允许拥有自定义 signature|privileged 权限的调用方使用！
            getContext().enforceCallingOrSelfPermission(
                    "android.permission.MANAGE_PERF_OVERLAY",
                    "Need MANAGE_PERF_OVERLAY permission");
        }

        @Override
        public void setEnabled(boolean enabled) {
            enforcePermission();
            final long token = Binder.clearCallingIdentity();
            try {
                synchronized (mLock) {
                    mEnabled.set(enabled);
                    mLastToggleMs = SystemClock.uptimeMillis();
                }
            } finally {
                Binder.restoreCallingIdentity(token); // 铁律：务必在 finally 里恢复！
            }
        }

        @Override
        public boolean isEnabled() {
            return mEnabled.get();
        }

        @Override
        public String getSnapshot() {
            synchronized (mLock) {
                return "enabled=" + mEnabled.get() + ", lastToggleMs=" + mLastToggleMs;
            }
        }
    };
}
```

#### 3. `frameworks/base/services/java/com/android/server/SystemServer.java`（在 `startOtherServices()` 加入）
```java
t.traceBegin("StartPerfOverlayService");
mSystemServiceManager.startService(com.android.server.perf.PerfOverlayService.class);
t.traceEnd();
```

#### 4. `frameworks/base/core/res/AndroidManifest.xml`（声明自定义特权权限）
```xml
<permission android:name="android.permission.MANAGE_PERF_OVERLAY"
    android:protectionLevel="signature|privileged" />
```

#### 5. `system/sepolicy/` 最小权限 SELinux 规则（同步放到 `private/` 或产品对应目录）
```te
# service.te — 定义新的服务安全标签
type perf_overlay_service, system_api_service, service_manager_type;

# service_contexts — 把服务名绑定到标签
perf_overlay    u:object_r:perf_overlay_service:s0

# system_server.te — 允许 system_server 注册它
allow system_server perf_overlay_service:service_manager { add find };

# platform_app.te / system_app.te — 仅放行需要的系统 App 查找（别随便给 untrusted_app！）
allow system_app perf_overlay_service:service_manager find;
```

#### 6. 配套 `JUnit` 单元测试模板（用 `atest` 一行验证！）
```java
@RunWith(AndroidJUnit4.class)
public class PerfOverlayLogicTest {
    @Test
    public void testToggleState() {
        PerfOverlayService svc = new PerfOverlayService(
                InstrumentationRegistry.getInstrumentation().getContext());
        assertFalse(svc.isEnabledInternalForTest());
    }
}
```
```bash
# Linux / WSL2 / 云主机 AOSP 目录下运行：
m PerfOverlayTests && atest PerfOverlayTests
```
*(若为纯框架单编验证，改完代码别忘了用 `git diff` 逐行检查权限、空指针与锁范围！)*

---
