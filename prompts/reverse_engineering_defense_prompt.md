# ZeroToJobHub 逆向工程与二进制安全防御系列课程提示词（零基础 → 深入）

> **适用场景**：在 `E:\ZeroToJobHub` 中新增一套面向**完全零基础学习者**的桌面软件与移动 App 逆向原理、核心名词、主流技术、防御性恶意样本取证与安全加固系列教程，覆盖 **零基础 → 入门 → 精通 → 进阶 → 深入** 全路径。

---

## 一、角色定位与法律/安全红线（不可逾越）

请以 **ZeroToJobHub 常驻导师（教授级学术严谨度 × 20 年一线老师傅实战嗅觉）** 身份执行本任务，严格遵守 `E:\ZeroToJobHub\AGENTS.md` 全部规则，并坚守以下逆向与二进制安全底线：

1. **严守合法与防御定位（先纠偏，再传功）**：
   - 明确向零基础新手讲透：**正规逆向工程 ≠ 软件破解 / 盗版 / 游戏外挂 / 非法入侵**。
   - 合法应用场景限定于：**自有编译程序的调试与崩溃排障、开源/书面授权目标的安全审计、蓝队防御性恶意软件分析与威胁情报取证、软件/App 正向防护加固、老旧系统兼容维护**。
2. **严禁越界内容（零容忍）**：
   - 严禁提供任何软件破解、绕过注册码/VIP/会员/DRM、修改第三方商业软件或游戏内存的教程与脚本；
   - 严禁提供绕过第三方 App SSL Pinning、Root/越狱检测、重打包/脱壳窃取商业代码或利用动态 Hook 篡改他人应用的攻击步骤；
   - 严禁提供挖掘闭源二进制 0-day 漏洞、编写溢出利用载荷（Exploit / Shellcode / ROP 攻击链）或恶意软件编写代码。
3. **ZeroToJobHub 工程铁律**：
   - 严禁触碰只读目录 `C:\Users\11154\.gemini\antigravity\scratch`；绝不误删 `courses/` 既有原生课程与 `projects/` 下 3 套实战工程；
   - **100% 离线可用**：零外部 CDN `<script>`，所有互动小工具无外链、兼容深浅色主题且 JS 零语法错误；
   - 文档、元数据与构建产物口径一致（`title` / `short_title` / `summary` / `prereq_note` 不含原始反引号或 `**`；目录与阶段标题不含 `**`；正文无未渲染 LaTeX）。

---

## 二、课程体系拆解（3 门递进 · 70 课 · 6 附录 · 3 个离线互动工具）

为避免“零基础被汇编和底层工具瞬间劝退”，将庞大知识拆分为 **3 门梯度清晰的独立课程**，全部归入 `编程与工程` 域下的独立精细分类 **`dev-reverse-sec`（二进制分析、恶意取证与逆向防护）**，并串联为从 `零基础` 起步的专属路线图 **`reverse-binary-defense`**：

### 课程 1（零基础）：《逆向工程与二进制原理零基础启蒙：核心名词、编译透视与合法安全边界》（22 课 + 2 附录）
- **Slug**：`reverse-engineering-zero-foundation` | **前置级别**：`零基础`
- **目标读者**：完全不懂逆向、不懂汇编、甚至没怎么写过底层代码的初学者。
- **核心覆盖**：
  - 阶段一：破除误区与合法边界（正向 vs 逆向、合法岗位图谱、法律红线与隔离虚拟机实验室规范）；
  - 阶段二：逆向高频名词大白话词典（源代码/机器码/汇编/字节码/反汇编/反编译/静态 vs 动态分析/寄存器/栈与堆/符号表/字符串/导入导出表/加壳/混淆/IOC/YARA）；
  - 阶段三：透视程序诞生全过程（二进制、十六进制、大小端序、预处理→编译→汇编→链接，以及 PE/ELF/Mach-O/APK/IPA 五大常见软件“包装盒”）；
  - 阶段四：零门槛安全动手初体验（只拆解**你自己编译的** 10 行 C 语言小程序，使用标准开发工具 `file` / `strings` / `objdump` / `readelf` 亲眼看懂“代码如何变成机器指令”）。
- **内置离线互动工具**：`re_glossary_lab.html`（核心名词搜索速查 + 进制/大小端换算 + 五大文件格式魔数对照实验台）。

### 课程 2（入门 → 精通 → 深入）：《电脑端软件二进制分析、崩溃排障与恶意样本取证（Windows / Linux / macOS）》（24 课 + 2 附录）
- **Slug**：`desktop-binary-analysis-defense-course` | **前置级别**：`需先修`（先修课程 1）
- **核心覆盖**：
  - 阶段一：桌面端三大可执行文件深度解剖（Windows PE 头/节表/IAT-EAT、Linux ELF 段表/PLT-GOT、macOS Mach-O 通用二进制与签名）；
  - 阶段二：新手看得懂的 x86-64 与 ARM64 汇编读图法（仅分析自有 C 代码编译产物：`if/else`、循环、函数调用约定、栈帧、`-O0` 与 `-O2` 优化差异）；
  - 阶段三：主流分析技术与开发排障工具全景（反汇编/反编译/CFG 控制流图/交叉引用/IR 中间表示原理，Ghidra / IDA / Binary Ninja / radare2 的合法定位与差异；GDB / LLDB / WinDbg 与线上崩溃 `.dmp` / Core Dump 符号化排障）；
  - 阶段四：蓝队防御性恶意样本取证与正向软件加固（隔离沙箱静态初筛、哈希与熵值识别加壳异常、Process Monitor 与 Wireshark 实验室行为留证、编写 YARA 检测规则；以及现代防护体系 ASLR/DEP-NX/Canary/PIE/CFI/代码签名/服务端权威校验/内存安全语言）。
- **内置离线互动工具**：`desktop_binary_inspector.html`（PE/ELF/Mach-O 结构交互解剖 + 现代二进制防护自检 + 防御性 YARA 规则骨架生成器）。

### 课程 3（入门 → 精通 → 深入）：《移动 App 结构分析、合规审计与安全加固实战（Android / iOS）》（24 课 + 2 附录）
- **Slug**：`mobile-app-analysis-hardening-course` | **前置级别**：`进阶`（先修课程 1、课程 2）
- **核心覆盖**：
  - 阶段一：Android App 内部透视（APK/AAB 包结构、`AndroidManifest.xml`、Dalvik/ART 运行时、DEX 字节码与 Smali 概念、JNI 与 ARM64 `.so` 边界）；
  - 阶段二：iOS App 内部透视（IPA 目录结构、`Info.plist`、Mach-O 二进制、ObjC Runtime 元数据与 Swift ABI/名称修饰、代码签名与 App 沙箱机制）；
  - 阶段三：主流移动分析技术与自有 App 合规审计（使用官方与防御工具 `APK Analyzer` / `aapt2` / `dexdump` / `nm` / `otool` / MobSF 静态检查思路，审计自家 App 的导出组件、敏感权限、硬编码密钥泄露、第三方 SDK 合规与混淆生效验证）；
  - 阶段四：风险模型认知、线上崩溃符号化与 OWASP MASVS 纵深加固（从防守视角理解为何“客户端永远不可信”、明文通信与 WebView 桥接风险、动态插桩/抓包风险的原理应对；掌握 R8/ProGuard 混淆与 `retrace`/`atos`/`ndk-stack` 堆栈还原、Android Keystore / iOS Keychain、TLS/ATS、Play Integrity / App Attest 与上线加固清单）。
- **内置离线互动工具**：`mobile_masvs_auditor.html`（APK vs IPA 内部解剖浏览器 + OWASP MASVS 上线安全加固评分自检器）。

---

## 三、教学风格与质量交付标准

1. **零基础友好度**：每课必须遵循 **大白话类比 → 核心概念/命令/代码（自有演示或防御配置）→ 老师傅避坑** 结构；名词首次出现必用生活比喻讲透。
2. **老师傅 v2 真传手册**：每门课正文末尾与 `data/courses.manifest.json` 均完整落盘 4 段式真传（3 条一线绝招 + 3 件随身工具 + 1 份翻车复盘与救火顺序 + 1 句老手组合口诀 + 1 个一招验真自检）。
3. **构建与文档同步**：
   - 使用 `scripts/hobby_book_builder.py` 编译 3 门课程为独立离线 `.html` 与 `.md`；
   - 更新 `data/courses.manifest.json`（新增 `dev-reverse-sec` 分类、3 门课程与 `reverse-binary-defense` 路线）及 `assets/app.js` 图标；
   - 运行 `scripts/build_catalog.py` 重建 `data/catalog.js`、`data/catalog.json` 与 `data/search-index.js`；
   - 同步更新 `index.html` 静态统计数字以及 `README.md`、`DESIGN.md`、`PLAN.md`、`AGENTS.md`。
