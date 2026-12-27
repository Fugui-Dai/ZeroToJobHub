# 逆向工程教学体系升级计划（2026-12-27）

> 一句话：**现有 5 门逆向课是「懂原理 + 会防守」，缺的是「手把手把一个 App / 一个 exe 真拆一遍」的实战线。本计划补两门实战大课，并把 5 级阶梯做成一条可点的路线图，配术语分层表、2026 技术地图和 REA 的模型选型结论。**

---

## 1. 现状盘点（不重复造轮子）

| 课程 | 课时 | 定位 | 视角 |
|---|---|---|---|
| 逆向工程与二进制原理零基础启蒙 | 22 | 名词 + 进制/大小端 + 编译链接 + 五大格式 | 原理启蒙 |
| 电脑端软件二进制分析、崩溃排障与恶意样本取证 | 24 | PE/ELF/Mach-O 结构 + x86-64 读图 + WinDbg/core dump + YARA | 蓝队取证 |
| 移动 App 结构分析、合规审计与安全加固 | 26 | APK/IPA 结构 + MASVS + 混淆还原 + Frida 原理 | 合规审计 |
| 安全分析与合规审计自动化（Python/YARA/CI） | 24 | 批量解析 + CI 流水线 + 作品集 | 工程化 |
| 现代多形态软件分析 + REA / Electron / .NET / Wasm | 24 | 多形态 + 固件 + BinDiff + REA 工作流 | 前沿 / AI |

已有 `dev-reverse-sec` 轨道与 `reverse-binary-defense` 路线图（8 步，混了密码学、Wireshark、Windows DFIR）。

## 2. 缺口诊断（用户原话对应）

1. **「逆向 app」没有一条能跟着敲的线**：现课讲「结构 + 合规」，不讲「jadx 怎么搜、smali 怎么改、Frida 怎么钩、抓包怎么绕」。
2. **「电脑端软件」缺调试器实战**：现课有 x64dbg/GDB 的名字，没有「设断点 → 跟到比较函数 → 看寄存器」的完整跟练。
3. **「新手看不懂」**：名词散落在各课，没有一张分层术语表告诉你「这个词属于哪一层、在第几课学」。
4. **「从零基础到深入」没有视觉化的梯子**：现有路线图 8 步跨了 4 个主题，看不出「现在是第几级、下一级学什么」。

## 3. 五级阶梯（本次落地）

| 级别 | 目标 | 课程 | 学到了能干什么 |
|---|---|---|---|
| L1 零基础 | 建立直觉与红线 | 逆向工程与二进制原理零基础启蒙（已有 22 课） | 看懂「机器码/反编译/加壳」这些词，会 file/strings/objdump |
| L2 入门 | 安卓 App 全流程拆一遍 | **Android App 逆向实战实验课（新 24 课）** | 自己把一个 APK 解开、读懂、改一处、重签名装回去 |
| L3 精通 | Windows 桌面软件跟到算法 | **Windows 桌面软件逆向实战实验课（新 24 课）** | x64dbg 断点跟到校验函数，Ghidra 还原成 C，看懂 .NET/Electron |
| L4 进阶 | 体系化 + 对抗 + 取证 | 移动 App 加固（26 课）+ 电脑端取证（24 课）（已有） | 写加固方案、做崩溃符号化、出取证报告 |
| L5 深入 | AI 协同 + 工程化 | 现代多形态 + REA（24 课）+ Python 安全自动化（24 课）（已有） | 用 REA/MCP 让 agent 出「证据 + 推论 + 未知」报告 |

> 路线图新增：`reverse-engineering-five-steps`「逆向五级阶梯：零基础 → App 实战 → 桌面实战 → 体系加固 → AI 深入」。

## 4. 新课程 A：Android App 逆向实战实验课（24 课 + 2 附录）

**定位**：全程「跟着敲」，每个阶段都有一个能跑通的产物；一律用**自己编译的演示 App** 或**开源 App**，不碰任何商业软件。

- 阶段一 先把 APK 拆开（1–6）：逆向到底在回答哪 3 个问题 / 零风险实验室与授权清单 / unzip + 目录解剖 / 二进制 Manifest 与 `aapt2 dump` / jadx 搜索与交叉引用 / apktool 反编译与回编译
- 阶段二 读代码与改代码（7–13）：smali 十条指令速成 / Java 一行对 smali 五行 / 改一个 `if (isVip)` 开关 / apksigner 重签名与 v1v2 差异 / `resources.arsc` 与硬编码密钥 / JNI `.so` 边界 / 加固与脱壳认知
- 阶段三 动态分析与协议（14–20）：adb 五件套 / Frida 入门与 5 行 Hook / Hook Java 方法（overload）/ Hook native（Interceptor）/ objection 一把梭 / mitmproxy 抓包与证书固定 / 从抓包到重放、定位签名参数
- 阶段四 对抗与工程化（21–24）：反调试与反 Frida（认知 + 自建对抗）/ 加固 App 分析路线图 / apkid + MobSF 批量体检 / 毕业：完整逆向报告 + 加固建议
- 附录 A 工具与文档入口；附录 B 名词速查 + 自测 10 问；老师傅压箱底四段

## 5. 新课程 B：Windows 桌面软件逆向实战实验课（24 课 + 2 附录）

**定位**：从「看界面」到「看指令」，主线是**跟到一个注册校验函数并把它还原成 C**，全部对自有程序演练。

- 阶段一 认识目标（1–6）：四层观察法（行为/字符串/汇编/内存）/ 实验室与红线 / PE 结构（PE-bear 实操）/ strings + DIE 查壳查编译器 + Sigcheck / 语言指纹（C++/.NET/Go/Rust/Electron/PyInstaller）/ PEStudio 指标面板 + dumpbin
- 阶段二 调试器上手（7–13）：x64dbg 六个窗格 / 硬件断点 vs 内存断点 vs 消息断点 / 字符串断点跟到密码比较 / cmp-test-jz 与 strcmp 现场 / 改内存 vs 打补丁（含校验和）/ 循环与校验算法还原（异或、累加和）/ 反调试手段与绕过思路
- 阶段三 反编译器与高级静态（14–19）：Ghidra 导入到重命名全流程 / IDA Free 与商业版差异 / 函数边界与调用约定还原 / C++ this 指针与虚表 / .NET dnSpy 与 ConfuserEx / Electron asar 与 PyInstaller pyc、Go 的 gopclntab
- 阶段四 真实场景与加固（20–24）：授权与试用逻辑的典型写法（自有）/ 网络校验 + 内存搜索定位 token / UPX 脱壳与 VMProtect·Themida 认知 / 正向加固设计（反调试 + 完整性 + 服务端校验）/ 毕业报告
- 附录 A 工具清单；附录 B 名词速查 + 自测 10 问；老师傅压箱底四段

## 6. 名词体系（分四层，每层一节速查表）

| 层 | 名词 | 在哪学 |
|---|---|---|
| 文件与格式层 | PE / ELF / Mach-O / APK / DEX / Smali / IL / ASAR / PYC / Wasm / ARSC / SO | L1 第 17 课，L2 第 3–6 课，L3 第 3–5 课 |
| 分析动作层 | 反汇编 / 反编译 / 静态 / 动态 / XREF / CFG / 符号表 / 字符串 / 导入导出表 / 断点 / 单步 / 栈帧 | L1 第 6–12 课，L2 第 5–6 课，L3 第 7–16 课 |
| 对抗层 | 混淆 / 加壳 / 虚拟化保护 / 反调试 / 反虚拟机 / 反 Frida / 完整性校验 / 证书固定 / root 检测 | L2 第 13、19、21 课，L3 第 13、18、22 课 |
| 生态与工程层 | Ghidra / IDA / x64dbg / jadx / apktool / Frida / objection / mitmproxy / YARA / MobSF / REA / MCP | L2、L3 全篇 + L5 REA 课 |

## 7. 2026 主流技术地图（写进两门课的「生态地图」小节）

- 静态：Ghidra（免费首选）/ IDA Pro + Hex-Rays / Binary Ninja / jadx / apktool / dnSpy·ILSpy / CFF·PE-bear
- 动态：x64dbg / WinDbg / GDB·LLDB / Frida / objection / r2·rizin
- 协议：mitmproxy / Charles / Wireshark / r0capture（证书固定场景）
- 对抗：UPX / VMProtect / Themida / 各家加固（360、梆梆、腾讯乐固）——只做认知与合规评估
- AI 协同：REA（MCP + CLI）、MCP 生态、证据账本工作流

## 8. REA 与「调用什么模型」（回答用户问题）

**结论：REA 自己不选模型，模型是宿主 agent 的。**

1. REA（morluto/rea）本质是把逆向能力（反汇编/反编译/Frida 插桩/抓包取证）包成 **MCP 工具 + CLI**，交给 Claude Code、Codex、Cursor 这类 coding agent 调用；它本身不训练也不带推理模型。
2. 所以「用什么模型」=「你用哪个 agent」。选型看三件事：**工具调用稳不稳、上下文够不够长（反编译产物动辄几万行）、会不会自己写脚本验证**。
3. 推荐档位：
   - 日常跟练 / 读小函数：中档旗舰（Claude Sonnet 级、GPT 中档、Gemini Flash 级以上）足够，便宜快。
   - 大型二进制 / 跨文件追数据流：上顶配（Claude Opus 级、GPT 顶配、Gemini Pro 级），长上下文能一次吞下整份反编译输出。
   - 敏感样本 / 不能出网：本地开源模型（Qwen、Llama 系）跑 REA CLI，能力打折但数据不出机器。
4. 不要用的：纯聊天小模型、不支持工具调用的模型——它只能「猜」，而逆向最怕猜。
5. 与现有课的关系：L5 的 REA 课（第 19–24 课）已覆盖安装、`doctor` 诊断、CLI 证据流、三层证据账本；本计划只在计划层把「模型怎么选」讲清楚，不重复造课。

## 9. 视觉与 UI 规范

- 封面：明亮日系动漫场景、**不出现人物**，与门户现有 169 张封面同风格；1200×675。
- 配色：Android 课 `#16a34a`（绿，安卓机器人色系）；桌面课 `#2563eb`（蓝，调试器色系）。
- 交互：沿用 builder 的「复制按钮 / 已学完勾选 / 深浅色主题」，不新增依赖。

## 10. 落地步骤（本次已执行）

1. 写本计划 → 2. 写两门课 `chapters/book.md` → 3. `course.json` → 4. `python scripts\hobby_book_builder.py courses\<slug>` → 5. 生成两张封面落 `assets/covers/by-course/` → 6. 登记 `data/courses.manifest.json`（两门课 + 五级阶梯路线图）→ 7. `python scripts\build_catalog.py` → 8. 浏览器逐页验收 → 9. 更新 `PLAN.md`。

## 11. 验收标准

- 两门课各 24 课 + 2 附录，代码块 100% 带中文注释，无外链脚本（离线可用）。
- 门户卡片出现两门新课程与封面；路线图页出现「逆向五级阶梯」并能点进每一级。
- 搜索索引能搜到 `jadx`、`x64dbg`、`Frida`、`apktool`、`Ghidra` 等关键词。
- 全程不出现「破解商业软件 / 绕过授权」的可操作步骤，一律以自建程序与开源项目为对象。

## 12. 合规红线（写进每门课开头）

只分析**自己写的、开源的、明确获授权的**程序；不碰商业软件破解、外挂、他人账号数据；所有样本在断网快照虚拟机内处理；分享截图/日志前脱敏。
