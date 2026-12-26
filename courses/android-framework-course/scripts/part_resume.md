## 附录八：可直接填空的 1 页纸简历模板（校招应届版 + App 转岗社招版）

> **排版铁律**：控制在 **1 页 A4 PDF**；所有经历按 **「做了什么问题 → 用什么工具定位 → 根因是什么 → 怎么改 → 量化结果（%/ms/万分率）」** 写；**别只堆“熟悉/了解”！**

### 模板 A：应届生 / 校招版（Android Framework / 车机 AAOS 方向）

```markdown
# 【姓名】
📱 手机：138-xxxx-xxxx ｜ ✉️ 邮箱：xxx@xxx.com ｜ 🔗 GitHub / 博客：github.com/xxx
🎯 求职意向：Android Framework 开发工程师（应届/校招，方向：通用系统 / 车机座舱 / OEM）

## 教育背景
**XX 大学** ｜ 计算机科学与技术（本科/硕士） ｜ 2023.09 – 2027.06
- 相关课程：操作系统、计算机网络、数据结构与算法、C/C++ 程序设计 ｜ GPA / 获奖：XX（选填）

## 专业技能
- **Android 系统**：理解开机流程（init→Zygote→SystemServer）、Binder 一次拷贝与 AIDL、Handler 同步屏障、ATMS/AMS/PMS/WMS 协作及 `BLASTBufferQueue` / `SurfaceFlinger` / Input 主链路。
- **编程语言与基础**：熟悉 Java（集合/JMM/并发）、Kotlin（协程/Flow）、够用级 C/C++（`sp/wp` 智能指针、锁、JNI）；掌握 Linux 进程/内存/`epoll`、TCP/IP 及常见算法（LeetCode 高频 150 题）。
- **调试与工程工具**：熟练使用 `adb`、`logcat`、`dumpsys`、`Perfetto`、`traces.txt`、`Tombstone`/`addr2line`、Python 日志脚本，了解 `Repo/Gerrit`、`RRO`、`SELinux`、`atest`。

## 核心项目经历
### 1. 基于 AOSP 的系统级性能监控服务（PerfOverlayService） ｜ 个人自研项目 ｜ 2026.xx – 2026.xx
- **项目内容**：在模拟器/Pixel AOSP 中从零实现运行于 `SystemServer` 的自定义系统服务，提供 `AIDL` 接口与 `SystemUI` 快捷开关联动。
- **关键实现**：配置 `signature|privileged` 特权权限与最小权限 **SELinux** `.te` 规则（零 `avc: denied`）；利用 `Binder.clearCallingIdentity` 与原子锁保证并发安全，并编写 `JUnit` 用例通过 `atest` 验证。
- **成果沉淀**：产出完整架构图、跨进程调用时序图与演示录像（附 GitHub 链接）。

### 2. Android 系统稳定性故障复现与深度排查实战 ｜ 2026.xx – 2026.xx
- **死锁 ANR**：构造双锁顺序反转死锁触发输入超时 ANR，通过 `events` 日志与 `traces.txt` 定位 `Blocked` 循环等待链并验证统一加锁顺序修复。
- **Native Crash**：构造空指针偏移解引用引发 `SIGSEGV`（`fault addr 0x10`），使用 `ndk-stack`/`addr2line` 还原符号精确定位至 `.cpp` 行号。
- **流畅度调优**：利用 **`Perfetto`** 对照 `VSync` / UI 线程 / `RenderThread` 泳道定位主线程阻塞，优化后滑屏掉帧率由 **XX% 降至 XX%**（附前后对比截图）。

## 其他 / 校园经历（可选，简短 2 行）
- XX 竞赛 / 实验室 / 开源技术博客（累计 XX 篇 AOSP 源码笔记，阅读量 XX）
```

---

### 模板 B：App 开发转 Android Framework 社招版

```markdown
# 【姓名】
📱 手机：138-xxxx-xxxx ｜ ✉️ 邮箱：xxx@xxx.com ｜ 🔗 GitHub / 博客：github.com/xxx
🎯 求职意向：Android Framework / 性能优化 / 智能座舱系统开发（X 年经验）

## 个人优势（3 句话让 HR 秒看懂！）
- X 年 Android 开发与底层性能优化经验，熟悉从 App UI 到 Framework/Native 的全链路排查。
- 具备线上 **ANR / Crash / 卡顿 / 内存 / 冷启动** 治理闭环能力，善用 `Perfetto`、`Simpleperf`、`traces.txt`、`Tombstone` 拿数据说话。
- 已完成 AOSP 自定义 `SystemService`（含 `AIDL` / SELinux / `RRO` / `atest`）端到端实践，可直接无缝切入系统级研发。

## 工作经历
### **XX 科技有限公司** ｜ Android 高级开发工程师 ｜ 202x.xx – 至今
- **冷启动与流畅度专项**：通过 `Perfetto` 拆解冷启动主线程阻塞与 `doFrame` 耗时，引入 `Baseline Profile` + `IdleHandler` 懒加载并减少过度绘制；**冷启动 P90 从 XXXXms 降至 XXXXms（-XX%），核心列表掉帧率降至 X.X%**。
- **稳定性（ANR/Crash）治理**：建立 `traces.txt` 与 `Tombstone` 排查 SOP，治理主线程同步 Binder 阻塞与锁竞争问题；**线上 ANR 率下降 XX%，Native Crash 率下降 XX%**。
- **内存与功耗优化**：借助 `dumpsys meminfo` / `hprof` / `heapprofd` 排查 Bitmap 与 JNI 引用泄漏，**峰值 PSS 下降 XX MB**。
- **工程提效**：编写 Python 自动化脚本批量解析多维度日志与输出对比报告，将单次压测复盘耗时从 2 小时缩短至 5 分钟。

## 系统级项目 / AOSP 实战
### 【同模板 A 的 PerfOverlayService 或你的业务定制项目，重点突出与目标岗位（车机 AAOS / 手机 OEM / APM）的契合点！】

## 专业技能
- **Framework 主干**：`ATMS/AMS/PMS/WMS`、`Binder`（`mmap`/线程池/`oneway`）、`Handler` 同步屏障、`BLASTBufferQueue` / `SurfaceFlinger` / `InputDispatcher`、`ART` GC 与混合编译、`AIDL HAL`、`SELinux`、`RRO`。
- **语言与工程**：精通 Java/Kotlin（协程/Flow）；熟练掌握 C/C++ 智能指针与 JNI；熟悉 Linux/Git/Repo/Gerrit 流程，Windows（WSL2）、macOS 与 Linux 三平台调试环境。
```

---
