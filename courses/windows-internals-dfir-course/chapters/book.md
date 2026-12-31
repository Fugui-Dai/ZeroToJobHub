# Windows 系统底层机制、安全日志与应急取证实战


> **合法与防御边界声明**：本课程严格服务于**Windows 桌面运维排障、企业蓝队 SOC 告警研判、数字取证与应急响应（DFIR）以及自有主机安全加固**。所有排查命令均针对本人所有或获得正式书面授权的 Windows 主机与隔离实验虚拟机执行。

> **主流开发与分析工具**：**VS Code**（编辑 PowerShell/Sigma/YARA 脚本）配合官方 **Sysinternals Suite / Sysmon / PowerShell / Volatility 3**（仅限授权环境）。下载官方工具后先用 `Get-FileHash` / `Get-AuthenticodeSignature` 校验官方签名与 `SHA256`（参数与版本特性以官方最新文档为准）。

## 阶段一：Windows 系统核心架构（零基础透视，第 1–6 课）

### 第 1 课 为什么蓝队和安全岗必学 Windows 底层？ `【零基础必修】`

Windows 占据全球绝大多数办公终端、财务工作站与企业 AD 域环境。掌握 Windows 底层运行机制，是桌面排障、SOC 告警研判与 DFIR 应急响应的共同基础。

学习主线收束为四条链路，避免陷入孤立 API 记忆：

```text
1. 进程与权限模型（什么是正常系统进程、谁有高权限令牌）
        │
        ▼
2. 持久化驻留机制（Run 键 / 服务 / 计划任务 / WMI 订阅）
        │
        ▼
3. 审计遥测日志（Event Log .evtx + PowerShell 4104 + Sysmon）
        │
        ▼
4. 取证溯源与加固（痕迹文件 + 内存镜像 + 基线防护 + Sigma 检测）
```

高频考核问题示例：
- “发现一台终端疑似异常外连，前 10 分钟如何做只读取证与定性？”
- “同时存在十余个 `svchost.exe`，依据哪几项字段区分正常与伪装？”
- “仅靠 Windows 事件日志与 Sysmon，如何串联进程创建、文件落地、持久化与外连时间线？”

### 第 2 课 用户态（User Mode）vs 内核态（Kernel Mode）与系统调用流程 `【零基础必修】`

```text
+-------------------------------------------------------------------+
| 用户态 User Mode (Ring 3)                                          |
|   应用程序 (chrome.exe / myapp.exe / powershell.exe)               |
|         │  调用标准 Win32 API (如 CreateFileW)                      |
|         ▼                                                         |
|   子系统 DLL (kernel32.dll / kernelbase.dll / advapi32.dll)        |
|         │  转发到底层原生接口 (如 NtCreateFile)                      |
|         ▼                                                         |
|   ntdll.dll  ──── 唯一跨界总闸 (syscall / sysenter 指令) ────       |
+-------------------------------------------------------------------+
          │  CPU 特权级切换 (Ring 3 -> Ring 0)
          ▼
+-------------------------------------------------------------------+
| 内核态 Kernel Mode (Ring 0)                                        |
|   ntoskrnl.exe (Executive / Object Manager / 安全引用监控 SRM)     |
|         │  检查 Access Token 与目标对象 ACL                        |
|         ▼                                                         |
|   I/O 管理器 ──► 文件系统/网络/硬件驱动 (.sys) ──► 物理硬件         |
+-------------------------------------------------------------------+
```

- **隔离意义**：用户态进程崩溃只终止该进程自身，不影响其他程序；内核态驱动或内核异常则会触发保护性停机（BSOD 蓝屏）。
- **排障关联**：阅读 WinDbg 崩溃调用栈时，帧序列通常从上到下经历 `myapp -> kernelbase -> ntdll -> nt`；了解这一层级能迅速定位异常发生在业务层、系统库层还是驱动层。

### 第 3 课 透视 Windows 核心系统进程：从 `System` 到 `svchost.exe` `【核心必学】`

判断进程是否可疑，先熟悉正常 Windows 终端的“基准户口本”（父进程、目录、实例数、运行身份、会话编号）：

| 进程名 | 正常父进程 | 唯一合法路径 | 正常实例数 | 典型运行账号 / 会话 |
| :--- | :--- | :--- | :--- | :--- |
| `System` (PID 4) | 无（内核启动） | 无磁盘 exe | 1 | `SYSTEM` / Session 0 |
| `smss.exe` | `System` (PID 4) | `C:\Windows\System32\` | 1（主实例） | `SYSTEM` / Session 0 |
| `csrss.exe` | 早期 `smss.exe`（已退出） | `C:\Windows\System32\` | 每会话 1（常 ≥2） | `SYSTEM` / Session 0, 1+ |
| `wininit.exe` | 早期 `smss.exe`（已退出） | `C:\Windows\System32\` | 1 | `SYSTEM` / Session 0 |
| `winlogon.exe` | 早期 `smss.exe`（已退出） | `C:\Windows\System32\` | 每交互会话 1 | `SYSTEM` / Session 1+ |
| `services.exe` | `wininit.exe` | `C:\Windows\System32\` | 1 | `SYSTEM` / Session 0 |
| `lsass.exe` | `wininit.exe` | `C:\Windows\System32\` | 1 | `SYSTEM` / Session 0 |
| `svchost.exe` | **只能是 `services.exe`** | `C:\Windows\System32\` | 多个（必带 `-k`） | `SYSTEM` / `LOCAL SERVICE` / `NETWORK SERVICE` |
| `explorer.exe` | `userinit.exe`（通常已退） | `C:\Windows\` | 每登录用户 1 | 当前登录用户 / Session 1+ |
| `conhost.exe` | 对应控制台宿主 | `C:\Windows\System32\` | 随命令行增多 | 同父进程 |

#### 误判/踩坑 vs 正确方法

| 典型误判 | 正确核查方法 |
| :--- | :--- |
| 看到十多个 `svchost.exe` 就怀疑中毒 | 正常系统承载数十项服务；逐个检查**路径、签名、父进程是否为 `services.exe` 以及是否带 `-k <服务组>`** |
| 只看进程名不看路径与拼写 | 警惕形近字（如 `svch0st.exe`、`lssas.exe`）以及落在 `Temp`/`AppData`/`Users\Public` 下的同名程序 |
| 发现 `lsass.exe` 异常 CPU 就直接结束进程 | 强杀 `lsass.exe` 会导致系统强制重启，应先只读排查签名、模块与访问它的异常句柄 |

### 第 4 课 进程、线程、句柄（Handle）与内存虚拟地址空间 `【核心必学】`

- **进程（Process）**：独立虚拟地址空间、环境变量、安全令牌与句柄表容器，不直接参与 CPU 调度。
- **线程（Thread）**：CPU 调度的最小执行单元，拥有独立寄存器上下文与调用栈。
- **句柄（Handle）**：进程内用于间接索引内核对象（文件、注册表键、事件、互斥量 Mutex、管道）的整数凭条。
- **取证价值**：某些样本通过创建固定名称的 **Mutex 互斥量** 防止重复运行；查看句柄表可提炼高辨识度 IOC。排查文件被占用删不掉时，在 Process Explorer 按 `Ctrl+F` 搜索文件名即可定位持有句柄的进程。

#### 关键内存页保护属性（与内存取证 `malfind` 直接相关）

| 保护常量 | 读/写/执行权限 | 正常常见用途 | 蓝队异常关注度 |
| :--- | :--- | :--- | :--- |
| `PAGE_READONLY` | R | 只读常量、`.rdata` | 低 |
| `PAGE_READWRITE` | R/W | 堆、栈、全局数据 `.data` | 低 |
| `PAGE_EXECUTE_READ` | R/X | 正常编译代码节 `.text` | 低 |
| `PAGE_EXECUTE_READWRITE` | **R/W/X** | 极少数 JIT 引擎（如浏览器/CLR/.NET） | **高**：非 JIT 进程出现私有未映射磁盘文件的 RWX 页需重点核查无文件载荷 |

### 第 5 课 安全令牌（Access Token）、SID、ACL 与 UAC 权限机制 `【核心必学】`

进程启动时携带一张 **Access Token（安全令牌）**，包含用户 SID、组 SID、特权列表（Privileges）以及完整性级别（Integrity Level）。

#### 常见内置 SID 与完整性级别速查

| SID | 对应主体 / 含义 | 安全意义 |
| :--- | :--- | :--- |
| `S-1-5-18` | `NT AUTHORITY\SYSTEM` | 本机最高系统特权 |
| `S-1-5-19` | `LOCAL SERVICE` | 较低特权本地服务账号 |
| `S-1-5-20` | `NETWORK SERVICE` | 较低特权网络服务账号 |
| `S-1-5-32-544` | `BUILTIN\Administrators` | 本地管理员组 |
| `S-1-5-21-...-500` | 内置 Administrator 账号 | 默认最高权限本地管理账户 |
| `S-1-16-8192` | Medium Integrity（中完整性） | 普通桌面程序与 UAC 过滤后令牌 |
| `S-1-16-12288` | High Integrity（高完整性） | 经 UAC 提权后的管理员进程 |
| `S-1-16-16384` | System Integrity（系统完整性） | 系统核心服务进程 |

#### 高风险特权（Privileges）速查

- `SeDebugPrivilege`：允许调试其他进程并读写其内存（正常仅限管理员调试器，异常进程持有并读取 `lsass` 属严重告警）。
- `SeImpersonatePrivilege` / `SeAssignPrimaryTokenPrivilege`：服务账号常见，权限滥用需防范令牌冒用。
- `SeBackupPrivilege` / `SeRestorePrivilege`：绕过常规 ACL 读写文件，需严格管控。

本机只读核查命令：

```powershell
# 查看当前用户 SID、所属组、完整性级别与已启用/禁用特权
whoami /all
```

企业加固基线：日常办公账号使用标准非管理员身份，UAC 保持开启且不降级至最低档。

### 第 6 课 注册表（Registry）五大根键与文件落盘位置 `【核心必学】`

Windows 将系统配置、驱动参数、用户设置集中存储于层级化注册表数据库，底层对应磁盘 **Hive 文件**：

| 注册表路径 | 对应磁盘 Hive 文件 | 存储核心取证信息 |
| :--- | :--- | :--- |
| `HKLM\SYSTEM` | `C:\Windows\System32\config\SYSTEM` | 启动配置、服务驱动列表、USB 插拔记录、时区与计算机名 |
| `HKLM\SOFTWARE` | `C:\Windows\System32\config\SOFTWARE` | 已安装软件、Run 启动项、网络配置文件、Windows 版本 |
| `HKLM\SAM` | `C:\Windows\System32\config\SAM` | 本地账号清单与登录统计元数据（受权限保护） |
| `HKLM\SECURITY` | `C:\Windows\System32\config\SECURITY` | 安全策略与审计配置（受权限保护） |
| `HKCU` | `C:\Users\<user>\NTUSER.DAT` | 用户个人偏好、Run 启动项、最近文档、`UserAssist` 执行痕迹 |
| `HKCU\Software\Classes` | `C:\Users\<user>\AppData\Local\Microsoft\Windows\UsrClass.dat` | Shellbags（曾浏览过的文件夹历史）与文件关联 |

> **离线取证提示**：采集中若机器处于运行中或非正常关机，务必连同对应的 **事务日志文件（`.LOG1` / `.LOG2`）** 一起提取，否则部分近期修改可能尚未刷回主 Hive 文件。

只读查询命令示例：

```powershell
# 只读查询系统版本与时区（不改任何键值）
reg query "HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion" /v ProductName
reg query "HKLM\SYSTEM\CurrentControlSet\Control\TimeZoneInformation" /v TimeZoneKeyName
```

## 阶段二：微软官方工具集 Sysinternals 与持久化全景排查（第 7–12 课）

### 第 7 课 Sysinternals 全家桶第一站：Process Explorer 深度查进程 `【核心必学】`

下载后仅认准微软官网（`learn.microsoft.com/en-us/sysinternals/`），使用前校验数字签名：

```powershell
Get-AuthenticodeSignature ".\procexp64.exe" | Format-List Status, SignerCertificate
```

Process Explorer 高效排查配置：
1. 开启 `Options → Verify Image Signatures`（检查磁盘映像数字签名；`Not Verified` 需重点复核）。
2. 开启 `View → Select Columns` 添加：**Image Path、Command Line、Verified Signer、Integrity Level、User Name**。
3. 开启下窗格（`Ctrl+D` 看加载 DLL，`Ctrl+H` 看句柄列表）。

#### 常见异常父子进程链速查表

| 可疑父进程 | 异常子进程 | 常见风险含义 |
| :--- | :--- | :--- |
| `winword.exe` / `excel.exe` / `powerpnt.exe` | `cmd.exe` / `powershell.exe` / `mshta.exe` / `wscript.exe` | 恶意文档宏或漏洞利用触发脚本 |
| `AcroRd32.exe` / `chrome.exe` | `powershell.exe` / `rundll32.exe` / `certutil.exe` | 可疑载荷落地或异常下载 |
| `wmiprvse.exe` / `mshta.exe` | 编码 PowerShell 或未知 `.exe` | WMI 远程执行或持久化触发 |
| `services.exe` | 指向 `Temp` / `ProgramData` 的未知服务 | 可疑持久化服务安装 |

### 第 8 课 全面排查开机自启：Autoruns 全面排查持久化 `【核心必学】`

Autoruns 汇总 Windows 数十处自启与加载入口。排查时固定开启三项过滤：**`Options → Hide Microsoft Entries` + `Hide Windows Entries` + `Verify Code Signatures`**。

重点审计标签页：

| 标签页 | 对应持久化位置 | 常见关注异常 |
| :--- | :--- | :--- |
| `Logon` | `Run` / `RunOnce` / 启动文件夹 | 指向 `AppData`、`Temp`、`ProgramData` 且无签名 |
| `Services` | 系统与第三方服务 | 陌生描述、非常规目录、`ImagePath` 含脚本解释器 |
| `Drivers` | 内核驱动 `.sys` | 未签名或老旧易滥用驱动 |
| `Scheduled Tasks` | 计划任务 | 触发 `powershell -enc`、`mshta`、`rundll32` 或短周期重复执行 |
| `Winlogon` | `Userinit` / `Shell` | 默认值被追加或替换为非系统程序 |
| `Image Hijacks` | `IFEO`（映像劫持） | 针对安全软件或系统工具设置異常 `Debugger` 键值 |
| `WMI` | 永久事件订阅 | 隐蔽无可见窗口的事件触发器 |

命令行只读导出基线（便于对比前后变更，不修改系统）：

```powershell
# 导出当前全部第三方自启项到 CSV（以官方最新 autorunsc64 参数为准）
.\autorunsc64.exe -a * -c -h -s -m -accepteula > .\baseline_autoruns.csv
```

排查期间拿不准某条自启项是否属于合法业务软件时，**先导出 `.arn` 快照并取消勾选禁用，避免直接永久删除**。

### 第 9 课 四大高频持久化入口精讲（Run 键 / 服务 / 计划任务 / WMI） `【核心必学】`

以下四组只读 PowerShell 命令覆盖 Windows 四大高频驻留点，均不修改任何系统状态：

```powershell
# 1. 注册表 Run / RunOnce 启动项（本机全局 + 当前用户）
Get-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run",
                 "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run",
                 "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\RunOnce" -ErrorAction SilentlyContinue

# 2. 筛选非 System32 目录的运行中/自启服务
Get-CimInstance Win32_Service |
  Where-Object { $_.PathName -and $_.PathName -notmatch 'C:\\Windows\\system32' } |
  Select-Object Name, State, StartMode, StartName, PathName | Format-Table -AutoSize

# 3. 启用状态且非微软自带的计划任务及其实际执行命令
Get-ScheduledTask |
  Where-Object { $_.State -ne 'Disabled' -and $_.TaskPath -notlike '\Microsoft\*' } |
  ForEach-Object {
    [PSCustomObject]@{
      Name   = $_.TaskName
      Path   = $_.TaskPath
      Action = ($_.Actions | ForEach-Object { "$($_.Execute) $($_.Arguments)" }) -join ' | '
    }
  } | Format-Table -AutoSize

# 4. 排查 WMI 永久事件订阅三件套（正常办公机多数为空）
Get-CimInstance -Namespace root\subscription -ClassName __EventFilter
Get-CimInstance -Namespace root\subscription -ClassName CommandLineEventConsumer
Get-CimInstance -Namespace root\subscription -ClassName __FilterToConsumerBinding
```

**处置原则**：清理持久化项前先记录创建时间、所属账号、命令行与目标文件 `SHA256`，否则只删任务未清除母体与初始入口漏洞时很快会重建。

### 第 10 课 实时系统透视镜：Process Monitor（ProcMon）与 TCPView `【核心必学】`

ProcMon 实时拦截并记录进程、文件、注册表与网络活动。无过滤启动会迅速耗尽内存，标准操作流：

1. 启动后立即按 `Ctrl+E` 暂停捕获，`Ctrl+X` 清屏。
2. 菜单 `File → Backing Files` 选择独立临时盘文件存储（避免撑爆 RAM）。
3. 勾选 `Filter → Drop Filtered Events`，按 `Ctrl+L` 添加精确条件（如 `Process Name is DemoApp.exe then Include`）。
4. 按 `Ctrl+E` 开始捕获 → 触发待观察动作 → 再次 `Ctrl+E` 暂停 → 利用顶栏图标筛选四类事件：

| 关注类别 | 核心 Operation 名称 | 取证意义 |
| :--- | :--- | :--- |
| 进程 | `Process Create`、`Load Image` | 记录子进程命令行与加载 DLL 完整路径 |
| 文件 | `CreateFile`、`WriteFile`、`SetDispositionInformationFile` | 捕获载荷释放、配置修改与自删除动作 |
| 注册表 | `RegSetValue`、`RegCreateKey` | 定位 Run 键、服务键或其他配置写入 |
| 网络 | `TCP Connect`、`UDP Send` | 确认连接的目标 IP/端口与字节数 |

TCPView 可实时显示全部活跃 TCP/UDP 端点与对应进程名，支持右键一键跳转 `Whois` 或关闭测试连接。

### 第 11 课 Windows 网络状态排查：从 `netstat -ano` 到防火墙审计 `【核心必学】`

```powershell
# 1. 枚举所有已建立对外 TCP 连接并关联进程名与可执行路径
Get-NetTCPConnection -State Established | ForEach-Object {
    $p = Get-Process -Id $_.OwningProcess -ErrorAction SilentlyContinue
    [PSCustomObject]@{
        LocalPort  = $_.LocalPort
        RemoteIP   = $_.RemoteAddress
        RemotePort = $_.RemotePort
        PID        = $_.OwningProcess
        Process    = $p.ProcessName
        Path       = $p.Path
    }
} | Format-Table -AutoSize

# 2. 查看全部本地监听端口（排查非预期开放服务）
Get-NetTCPConnection -State Listen | Select-Object LocalAddress, LocalPort, OwningProcess | Sort-Object LocalPort

# 3. 只读查看本机 DNS 解析缓存与防火墙配置状态
Get-DnsClientCache | Select-Object Entry, Data, Type | Sort-Object Entry -Unique
Get-NetFirewallProfile | Select-Object Name, Enabled, DefaultInboundAction, DefaultOutboundAction
```

排查优先级：优先核查**非浏览器/非系统更新进程**连向陌生裸 IP、非常规高位端口、或路径位于 `Temp`/`AppData`/`Users\Public` 的外连进程，结合第 3 课系统进程户口本交叉验证。

### 第 12 课 PowerShell 蓝队防线：脚本块日志（4104）与受限语言模式 `【进阶精通】`

| 机制 | 事件 ID / 配置位置 | 防御作用 | 边界与说明 |
| :--- | :--- | :--- | :--- |
| Script Block Logging | Operational `4104` | 记录执行前解码/还原后的真实脚本文本（对抗 Base64/拼接混淆） | 需防敏感明文口令意外入日志，限制日志读取权限 |
| Module Logging | Operational `4103` | 记录模块命令与管道参数细节 | 日志量较大，建议集中收集并按需过滤 |
| Transcription | 文本日志目录 | 完整记录控制台输入输出 | 适合跳板机与高敏运维终端 |
| AMSI（反恶意软件扫描接口） | 运行时内存扫描 | 在执行前把解混淆脚本送交 Defender/EDR 检测 | 需保持防护组件最新且开启 |
| WDAC / AppLocker | 应用控制白名单 | 仅允许指定签名或路径脚本运行 | 真正可防未授权脚本执行的强制边界 |
| `ExecutionPolicy` | 默认 `Restricted`/`RemoteSigned` | 仅防误双击提示 | **并非安全边界**（微软官方文档明确说明），不能单独依赖 |

## 阶段三：Windows 安全事件日志与 Sysmon 黄金溯源（第 13–18 课）

### 第 13 课 Windows 事件查看器（Event Log）与 `.evtx` 离线分析 `【核心必学】`

日志物理目录位于 `C:\Windows\System32\winevt\Logs\`。默认 `Security.evtx` 容量仅约 **20 MB**，生产终端应扩容至 **512 MB–1 GB+** 并实时外发集中 SIEM（如 Wazuh/ELK/Splunk）。

#### 蓝队核心 Windows Event ID 总表

| 日志通道 | Event ID | 事件含义 | 典型取证用途 |
| :--- | :--- | :--- | :--- |
| `Security` | `4624` / `4625` | 登录成功 / 登录失败 | 暴力破解、异常时段/IP 登录、横向移动 |
| `Security` | `4648` | 使用显式凭据登录 | 排查 `runas` 或跨主机凭据复用 |
| `Security` | `4672` | 分配特殊管理特权 | 识别高权会话创建 |
| `Security` | `4688` | 进程创建（需开启命令行审计策略） | 无 Sysmon 时追踪父子进程与启动参数 |
| `Security` | `4697` / `System 7045` | 安装新服务 | 服务类持久化与横向远程服务创建 |
| `Security` | `4698` / `TaskScheduler 106` | 创建新计划任务 | 计划任务持久化定位 |
| `Security` | `4720` / `4728` / `4732` | 创建账号 / 加入全局或本地管理组 | 排查异常后门账号与提权 |
| `Security` | `1102` / `System 104` | **安全日志 / 系统日志被清空** | 高危反取证告警 |
| `PowerShell/Operational` | `4103` / `4104` | 模块日志 / 脚本块日志 | 还原编码或混淆脚本真实内容 |
| `RDP LocalSessionManager` | `21` / `24` / `25` | RDP 会话登录 / 断开 / 重连 | 结合来源 IP 还原远程桌面时间线 |
| `Defender/Operational` | `1116` / `1117` / `5001` | 检出威胁 / 采取处置 / 实时防护被关闭 | 确认终端告警及防护 tampered 状态 |

只读检索示例：

```powershell
# 查看最近 10 条新服务安装记录（System 7045）
Get-WinEvent -FilterHashtable @{LogName='System'; Id=7045} -MaxEvents 10 |
  Select-Object TimeCreated, Message | Format-List

# 读取离线复制出来的 .evtx 文件（按事件 ID 筛选，不依赖本机实时日志）
Get-WinEvent -FilterHashtable @{Path='.\evidence\Security.evtx'; Id=4625} -MaxEvents 20 |
  Select-Object TimeCreated, @{N='User';E={$_.Properties[5].Value}}, @{N='SourceIP';E={$_.Properties[19].Value}}
```

### 第 14 课 读懂登录事件 4624 / 4625：9 种 Logon Type 一眼识别异常 `【核心必学】`

| Logon Type | 名称 | 典型触发场景 | 异常关注点 |
| :--- | :--- | :--- | :--- |
| `2` | Interactive | 本机键盘鼠标直接登录 | 非工作时间出现异常账号本地登录 |
| `3` | Network | SMB 共享、WinRM、WMI 等网络认证 | 内网横向探测高频关注；留意来源 IP 与认证包 |
| `4` | Batch | 计划任务以指定账号运行 | 排查未知批量任务 |
| `5` | Service | Windows 服务启动 | 配合 `7045` 查可疑服务身份 |
| `7` | Unlock | 锁屏解锁 | 确认物理操作时间 |
| `8` | NetworkCleartext | 明文网络认证（如部分 IIS 基础认证） | 存在凭据泄露风险，应排查改造 |
| `9` | NewCredentials | `runas /netonly` 派生新网络凭据 | 跨机操作审计关注 |
| `10` | RemoteInteractive | **远程桌面 RDP (3389)** | 公网陌生 IP 或爆发 `4625` 后紧接 `4624 Type 10` |
| `11` | CachedInteractive | 域控离线时缓存凭据登录 | 笔记本离网办公常见 |

安全加固底线：严禁将 RDP `3389` 直接暴露公网，必须置于 VPN/零信任堡垒机之后，并启用 NLA（网络级身份验证）与多因素认证（MFA）。

### 第 15 课 蓝队核武器：Sysmon 部署与核心事件（1 / 3 / 11 / 13 / 22） `【核心必学】`

Sysmon 以驱动+服务方式补充原生 Windows 日志缺少的 SHA256 哈希、父进程链、精确网络归属与 DNS 查询日志：

| Event ID | 名称 | 核心字段 | 蓝队溯源用途 |
| :--- | :--- | :--- | :--- |
| `1` | ProcessCreate | `Image`, `CommandLine`, `ParentImage`, `Hashes` | 还原完整执行链与唯一 SHA256 |
| `3` | NetworkConnect | `Image`, `DestinationIp`, `DestinationPort` | 把异常外连精准绑定到发起进程 |
| `7` | ImageLoaded | `Image`, `ImageLoaded`, `Signed`, `Signature` | 排查未签名 DLL 异常加载 |
| `8` | CreateRemoteThread | `SourceImage`, `TargetImage` | 检测跨进程注入迹象 |
| `10` | ProcessAccess | `SourceImage`, `TargetImage`, `GrantedAccess` | 监控非系统进程异常读取 `lsass.exe` |
| `11` | FileCreate | `Image`, `TargetFilename` | 追踪可执行文件/脚本在临时目录落地 |
| `12/13/14` | RegistryEvent | `EventType`, `TargetObject`, `Details` | 监控 Run 键、服务、IFEO 等持久化变更 |
| `15` | FileCreateStreamHash | `TargetFilename`, `Hash` | 捕获浏览器下载来源（Mark-of-the-Web `Zone.Identifier`） |
| `19/20/21` | WmiEvent | `Operation`, `Name`, `Destination` | 告警隐蔽 WMI 永久事件订阅 |
| `22` | DNSEvent | `Image`, `QueryName`, `QueryResults` | 精准还原“哪个进程查了哪个域名” |
| `23` / `26` | FileDelete | `Image`, `TargetFilename`, `Hashes` | 记录样本删除前的哈希轨迹 |

只读查看当前本机 Sysmon 配置与近期 DNS 事件（仅在已安装 Sysmon 的机器生效）：

```powershell
# 查看当前生效配置摘要（不修改）
sysmon64.exe -c

# 查询最近 15 条进程 DNS 解析记录（Event 22）
Get-WinEvent -FilterHashtable @{LogName='Microsoft-Windows-Sysmon/Operational'; Id=22} -MaxEvents 15 |
  Select-Object TimeCreated, @{N='Process';E={$_.Properties[4].Value}}, @{N='Query';E={$_.Properties[5].Value}}
```

部署建议：结合开源维护的配置模板（如 SwiftOnSecurity / Olaf Hartong 的 `sysmonconfig`）按业务软件做白名单裁减，避免无配置裸跑产生过量日志噪声。

### 第 16 课 Sigma 通用检测规则：把 Windows 取证经验沉淀成自动化告警 `【进阶精通】`

Sigma 采用厂商无关的 YAML 格式描述日志检测逻辑，可通过 `sigmac`/`pySigma` 转换为 Elasticsearch、Splunk、Wazuh 或 Microsoft Sentinel 查询语法。

带误报排除（`filter_*`）的生产向防御规则示例：

```yaml
title: Office Application Spawning Command Shell
id: 0f7c4a1b-9c2d-4f6a-8e31-000000000001
status: test
description: Detects suspicious command shell child process spawned by Microsoft Office applications
logsource:
  category: process_creation
  product: windows
detection:
  selection_parent:
    ParentImage|endswith:
      - '\WINWORD.EXE'
      - '\EXCEL.EXE'
      - '\POWERPNT.EXE'
      - '\OUTLOOK.EXE'
  selection_child:
    Image|endswith:
      - '\cmd.exe'
      - '\powershell.exe'
      - '\pwsh.exe'
      - '\mshta.exe'
  filter_legit_updater:
    CommandLine|contains: '\ApprovedCorporateAddon\'
  condition: selection_parent and selection_child and not filter_legit_updater
falsepositives:
  - Approved enterprise Office add-ins executing maintenance scripts
level: high
```

常用 Sigma 修饰符速查：`|endswith`（后缀匹配）、`|contains|all`（同时包含列表全部项）、`|startswith`（前缀）、`|base64offset`（覆盖不同偏移 Base64 编码形式）、`|re`（正则）。

### 第 17 课 Windows 痕迹取证三宝：Prefetch、ShimCache 与浏览器/LNK 痕迹 `【进阶精通】`

即使可执行文件运行后自行删除，操作系统兼容性、性能预读与用户便利机制仍会保留执行与访问痕迹：

| 痕迹名称 | 常见磁盘路径 | 能回答的核心问题 | 注意事项 |
| :--- | :--- | :--- | :--- |
| Prefetch (`*.pf`) | `C:\Windows\Prefetch\` | 运行次数、最后 8 次运行时间、加载的 DLL 与文件 | 桌面版默认开启，部分 Windows Server 默认关闭 |
| Amcache | `C:\Windows\AppCompat\Programs\Amcache.hve` | 曾存在的程序路径、文件大小、SHA1、发布者 | 文件存在或被查询有时也会入库，需结合多源交叉核实 |
| ShimCache | `HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\AppCompatCache` | 程序路径与修改时间（视 OS 版本） | **记录本身不等同于“必定执行过”**，须与 Prefetch/日志联动 |
| SRUM | `C:\Windows\System32\sru\SRUDB.dat` | 过去 30–60 天各进程流量收发字节数与运行时长 | 排查数据外泄体量极为有力 |
| BAM / DAM | `HKLM\SYSTEM\CurrentControlSet\Services\bam\State\UserSettings\` | 最近运行程序的完整路径与精确时间戳 | 关联用户 SID |
| LNK / JumpLists | `%APPDATA%\Microsoft\Windows\Recent\` | 打开过的文档路径、原文件时间戳、网络共享与卷序列号 | 还原攻击者翻阅或打包敏感文件轨迹 |
| `$MFT` / `$UsnJrnl` | NTFS 分区元数据 | 文件创建/改名/删除的完整文件系统变迁 | 需专用只读取证解析工具提取 |

时间线规范：全部日志、Hive 与文件时间戳在导入分析表时**统一转为 UTC 零时区**，并记录目标主机当时的时区偏移与 NTP 时钟偏差。

### 第 18 课 交互实验室：高频 Event ID 速查与单机应急排查 8 步向导 `【核心必学】`
**一句话：交互实验室：高频 Event ID 速查与单机应急排查 8 步向导。**

在下方离线交互面板中检索练习高频 Event ID（如 `4624`、`7045`、`Sysmon`、`4104`），并切至第二标签页逐项演练单机应急响应 8 步流程。

<!-- WIDGET:win_dfir_triage -->

- 高频 Windows 事件 ID 要看是否启用了对应审计策略，否则日志里没有不代表没发生。
- 常用事件：4624 登录成功（注意 Logon Type，10 是远程交互，3 是网络）、4625 登录失败、4672 特殊权限分配、4688 进程创建（需开启进程审计和命令行策略）、4720 账户创建、4728/4732 组变更、7045 服务安装、1102 审计日志被清空、4663 对象访问（需开启 SACL）、5156 Windows Filtering Platform 连接允许（默认可能未开启）。
- 事件 ID 只是线索，必须结合主机时间线、进程树、父进程、命令行、账户和网络连接判断。

- 单机应急八步：先确认范围与授权、隔离网络但尽量保留内存；记录系统时间和时区；采集易失数据（进程、网络、登录会话、内存转储）；检查持久化（Run/RunOnce、计划任务、服务、启动项、WMI 订阅）；检查账户和权限变更；收集安全/系统/PowerShell/应用日志并做时间线；分析哈希、签名、命令行和外部连接；保存证据链后再清理/恢复。
- 命令如 `Get-WinEvent -LogName Security`、`wevtutil epl`、`Get-CimInstance Win32_Process`、`tasklist /m`，只在授权环境执行；不要直接关机或删除可疑文件，先保存证据。
- 验收产出是一份事件 ID/审计前提/时间线/证据清单和演练报告，保持防御与合规视角。
## 阶段四：内存取证、应急响应 SOP 与企业安全基线加固（第 19–24 课）

### 第 19 课 内存取证入门：为什么硬盘删干净了，内存里还留着真相？ `【进阶精通】`

无文件/内存驻留样本在硬盘上可能不留明显 `.exe`，但运行期间进程结构、隐藏命令行、明文配置、活跃与残留套接字仍存在于 RAM 中。

#### 证据采集易失性顺序（Order of Volatility，参考 RFC 3227）

```text
最易失（最先采集）
  1. 活跃网络连接与路由/ARP 缓存（断网隔离前提下）
  2. 物理内存镜像 (RAM) —— 写出到外置只读/独立大容量介质，严禁写入被感染盘 C:\
  3. 进程树、句柄、登录会话与命令行快照
  4. 临时文件、交换文件 (pagefile.sys) 与剪贴板状态
  5. 磁盘持久化证据 (.evtx / Registry Hive / Prefetch / SRUM / $MFT)
  6. 外部备份与集中式 SIEM/防火墙/DNS 日志（最稳定）
```

#### 开源内存取证框架 Volatility 3 常用命令表

```bash
# 基本用法：vol -f <内存镜像> <插件名>
vol -f mem.raw windows.info              # 识别操作系统版本、内核基址与采集时间
vol -f mem.raw windows.pslist            # 遍历活跃进程双向链表（速度快）
vol -f mem.raw windows.psscan            # 物理内存池特征扫描（可发现已退出或脱链隐藏进程！）
vol -f mem.raw windows.pstree            # 树状展示父子进程关系
vol -f mem.raw windows.cmdline           # 提取每个进程完整启动命令行
vol -f mem.raw windows.netscan           # 恢复 TCP/UDP 活跃与已关闭套接字记录
vol -f mem.raw windows.malfind           # 查找可疑 RWX/未映射可执行内存页
vol -f mem.raw windows.svcscan           # 扫描内存中的 Windows 服务列表
```

`pslist` vs `psscan` 交叉对比：仅在 `psscan` 中出现而在 `pslist` 中缺失的存活进程，是排查进程隐藏或已终止短生命周期进程的重要线索。

### 第 20 课 勒索软件与主机失陷应急响应 6 阶段（PICERL 模型） `【核心必学】`

| 阶段 | 核心目标 | 关键执行动作 | 完成验收标准 |
| :--- | :--- | :--- | :--- |
| **P**reparation（准备） | 提前具备发现与恢复能力 | 配齐 Sysmon、512MB+ 集中日志、3-2-1 离线不可变备份、应急联系人 | 备份季度演练恢复通过 |
| **I**dentification（研判） | 核实真伪与影响面 | 关联告警、锁初始入侵时间点、列出涉事主机与账号范围 | 明确事件等级与受影响清单 |
| **C**ontainment（遏制） | 阻止扩散且保全现场 | 网络隔离终端（尽量不关机断电）、封禁恶意出口、冻结高权异常账号 | 无新增横向/外连告警 |
| **E**radication（根除） | 清除驻留并堵住入口 | 清理全部持久化项与载荷、修补初始漏洞/弱口令、全量轮换凭据 | 复扫无残留 IOC |
| **R**ecovery（恢复） | 安全恢复业务运行 | 从干净离线备份重建系统，加强监控观察 14–30 天 | 业务正常且零异常复发 |
| **L**essons Learned（复盘） | 防止同类事件重演 | 沉淀 YARA/Sigma 规则、更新加固基线、输出复盘报告 | 整改工单闭环 |

针对勒索加密事件：**不依赖支付赎金**（无兑现保障且助长违法行为）；业务恢复底牌始终是经过验证的**离线不可变备份（Immutable Offline Backup）**。

### 第 21 课 Windows 终端与办公环境十大安全加固基线 `【核心必学】`

| # | 加固项 | 核查/落地动作 | 验证方式 |
| :--- | :--- | :--- | :--- |
| 1 | 终端防护与补丁 | 开启 Defender/企业 EDR 与月度系统补丁 | `Get-MpComputerStatus` |
| 2 | BitLocker 全盘加密 | 防止笔记本丢失被拆盘离线读数据 | `manage-bde -status` |
| 3 | 禁用 SMBv1 与公网 445/3389 | 关闭老旧高危协议与不必要暴露端口 | `Get-SmbServerConfiguration` |
| 4 | 主机防火墙默认拒入 | 启用 Domain/Private/Public 三套配置文件 | `Get-NetFirewallProfile` |
| 5 | 最小权限与账号锁定 | 日常使用非管理员账户 + 强密码 + 失败锁定 | `whoami /groups` |
| 6 | 全链路日志遥测 | 开启 4688 命令行、PS 4104、Sysmon、扩容日志 | Event Viewer 属性与策略核查 |
| 7 | 限制互联网 Office 宏 | 默认阻止来自网络的未签名宏执行 | 组策略 / Intune 基线核查 |
| 8 | LSA 保护 / Credential Guard | 加强 `lsass.exe` 凭证内存保护（RunAsPPL） | 注册表 `RunAsPPL` 与系统信息 |
| 9 | 3-2-1 离线不可变备份 | 3 份数据、2 种介质、1 份异地离线 | 定期抽检恢复演练记录 |
| 10 | 集中外发与值班告警 | 日志实时送 SIEM，避免单机被清空失明 | SIEM 活跃心跳核查 |

### 第 22 课 如何写出一份让面试官眼前一亮的《蓝队应急取证分析报告》？ `【求职考证】`

```markdown
# 《应急取证与安全事件分析报告》

1. 执行摘要（3 句话面向管理层）：发生了什么 / 影响范围 / 当前遏制状态。
2. 时间线（UTC 精确到秒）：
   | UTC 时间 | 主机/账号 | 关键事件与证据源 (Event ID / Sysmon) | 置信度 |
   | --- | --- | --- | --- |
   | 2026-12-29 02:14:05 | PC-01 | Sysmon 1: 示例父进程拉起测试子进程 | 已确认 |
3. 核心证据与技术根因：脱敏日志片段、进程树、文件 SHA256 与持久驻留位置。
4. IOC 与检测规则：待封禁 IP/域名、哈希清单、配套 Sigma / YARA 规则（标注误报测试情况）。
5. 止血与长期整改：短期隔离措施 + 带负责人/截止时间的基线加固清单。
```

报告严谨度铁律：严格区分**“已确认（有直接日志/哈希证据）”**、**“高度怀疑（间接关联）”**与**“待补充核实（缺乏对应日志源）”**，不将推测写作既定事实。

### 第 23 课 从单机排查到企业级 SOC / EDR 运营视野 `【进阶精通】`

| 单机排查工具 | 企业级规模化对应组件 | 工程价值 |
| :--- | :--- | :--- |
| ProcMon + Sysmon | **EDR 终端探针** | 全公司数千台终端统一采集进程/文件/网络/DNS |
| `Get-WinEvent` + `.evtx` | **SIEM（Wazuh / ELK / Splunk）** | 集中抗篡改留存，跨主机关联检索并跑 Sigma 规则 |
| 手工断网/查哈希 | **SOAR 自动化编排** | 自动封禁高置信恶意 IOC、隔离失陷终端并建单 |
| 现场拷贝排查 | **Velociraptor / OSQuery** | 远程只读批量采集与全网威胁狩猎 |

一线 SOC 进阶路径：处理告警时不满足于机械关闭工单，持续把高频误报沉淀为精准 `filter_*` 减噪条件，把新发现手法沉淀为可回归的 Sigma 检测规则。

### 第 24 课 毕业演练：为你自己的 Windows 实验虚拟机完成一次全流程基线体检与日志溯源 `【求职考证】`

全部操作仅限个人电脑或本地隔离 Windows 虚拟机：
1. 使用 `whoami /all` 与 Process Explorer 核查进程树、完整性级别与数字签名状态。
2. 使用官方 `Autoruns`（隐藏微软/Windows 项 + 校验签名）导出基线 `.arn`/`.csv`。
3. 在本地创建一条无害测试计划任务（如调用 `cmd.exe /c echo dfir_lab`），在 Event Viewer（TaskScheduler `106` / Security `4698` 或 Sysmon `1`）中定位记录并随即删除该测试任务。
4. 按第 22 课 5 段式模板输出《Windows 单机安全基线体检与演练复盘报告》。

> **配套实战工程**：[binary-app-auditor](../../projects/binary-app-auditor/README.md) 可直接运行。建议动手：用自有 PE 样本观察节区熵、可执行权限和防御特征。

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：在自有 Windows 虚拟机采集进程、服务、启动项与计划任务基线，并导出可脱敏的事件时间线。

**Lv1｜零基础最小版（10 分钟跑通）**

最低版本：`PowerShell 7.4+`（Windows 11 虚拟机；仅采集自有主机，不清理日志）。

建目录（exact 命令）：

```powershell
mkdir windows-dfir; cd windows-dfir
```

完整代码 `collect_baseline.ps1`：只读采集四类启动面，写 JSON 并生成 SHA-256 清单。

```powershell
#Requires -Version 7.4
$ErrorActionPreference = 'Stop'
$caseId = "case-" + (Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ')
$caseDir = Join-Path (Get-Location).Path $caseId
New-Item -ItemType Directory -Path $caseDir | Out-Null

function Get-RunKeyRows([string]$Hive, [string]$Path) {
    # 注册表项可能不存在，先判空避免整次采集被一条错误中断
    if (-not (Test-Path -Path $Path)) { return @() }
    $props = (Get-ItemProperty -Path $Path).PSObject.Properties |
        Where-Object { $_.Name -notmatch '^PS' }
    return @($props | ForEach-Object {
        [pscustomobject]@{
            hive = $Hive; name = $_.Name; value = [string]$_.Value
        }
    })
}

$baseline = [ordered]@{
    # 使用 UTC 时间，便于与安全事件日志按同一时间轴对齐
    collected_at = (Get-Date).ToUniversalTime().ToString('o')
    host = $env:COMPUTERNAME
    os = Get-CimInstance Win32_OperatingSystem |
        Select-Object Caption, Version, BuildNumber
    processes = @(Get-Process | Sort-Object Id |
        Select-Object Id, ProcessName, Path)
    services = @(Get-CimInstance Win32_Service |
        Select-Object Name, State, StartMode, PathName)
    run_keys = @(
        Get-RunKeyRows 'HKLM' 'HKLM:\Software\Microsoft\Windows\CurrentVersion\Run'
        Get-RunKeyRows 'HKCU' 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run'
    )
    scheduled_tasks = @(Get-ScheduledTask |
        Select-Object TaskName, TaskPath, State)
}

$json = Join-Path $caseDir 'baseline.json'
# 原始基线保持只读内容，哈希写入单独摘要文件供复核
$baseline | ConvertTo-Json -Depth 6 | Set-Content -Path $json -Encoding UTF8
$hash = (Get-FileHash -Path $json -Algorithm SHA256).Hash
@(
    "host=$($baseline.host)"
    "processes=$($baseline.processes.Count)"
    "services=$($baseline.services.Count)"
    "run_keys=$($baseline.run_keys.Count)"
    "tasks=$($baseline.scheduled_tasks.Count)"
    "sha256=$hash"
    "baseline=$json"
) | Tee-Object -FilePath (Join-Path $caseDir 'summary.txt')
```

运行命令与预期输出（数量随主机变化）：

```powershell
pwsh -NoProfile -File .\collect_baseline.ps1
```

```text
host=LAB-VM
processes=84
services=286
run_keys=4
tasks=92
baseline=C:\lab\windows-dfir\case-20261231T081500Z\baseline.json
```

真实报错：直接读取不存在的启动项会出现 `Get-ItemProperty : Cannot find path 'HKLM:\Software\Microsoft\Windows\CurrentVersion\Run' because it does not exist.`。修法：读取前加 `Test-Path` 并在不存在时返回空数组，避免中断整次采集。

**Lv2｜进阶升级（正规大厂目录结构）**

```text
windows-dfir/
├── cases/2026-lab-01/baseline.json     # 原始启动面基线
├── cases/2026-lab-01/exports/          # EVTX 与 Sysmon 只读导出
├── cases/2026-lab-01/evidence/         # 哈希与保管链
├── cases/2026-lab-01/timeline.csv      # 归一化事件时间线
├── scripts/collect_baseline.ps1        # 基线采集
├── scripts/export_events.ps1           # 4624/4625/4688 导出
└── reports/                            # 观察、假设与待验证项
```

关键增量 `export_events.ps1`：只读解析关键安全事件，按时间排序并把账号/IP 做范围化脱敏。

```powershell
#Requires -Version 7.4
param(
    [int]$Hours = 1,
    [string]$OutDir = 'cases/current'
)
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$start = (Get-Date).AddHours(-$Hours)
# 只读取明确列出的事件 ID，减少私密业务载荷进入时间线
$events = Get-WinEvent -FilterHashtable @{
    LogName = 'Security'; Id = 4624, 4625, 4688; StartTime = $start
} -MaxEvents 200

$rows = foreach ($event in $events) {
    $xml = [xml]$event.ToXml()
    $data = @{}
    foreach ($node in @($xml.Event.EventData.Data)) {
        if ($null -ne $node.Name) { $data[$node.Name] = [string]$node.'#text' }
    }
    $account = [string]$data['TargetUserName']
    # 不同登录事件把账号放在不同字段，缺失时再取备用字段
    if (-not $account) { $account = [string]$data['SubjectUserName'] }
    $ip = [string]$data['IpAddress']
    if ($ip -in @('-', '127.0.0.1', '::1')) { $ip = 'local' }
    elseif ($ip -match '^(\d+\.\d+\.\d+)\.\d+$') { $ip = $Matches[1] + '.0/24' }
    # 事件 XML 转为扁平对象，只保留调查需要的列
    [pscustomobject]@{
        time_utc = $event.TimeCreated.ToUniversalTime().ToString('o')
        event_id = $event.Id
        account = $account
        source = $ip
        process = [string]$data['NewProcessName']
    }
}

$timeline = Join-Path $OutDir 'timeline.csv'
$rows | Sort-Object time_utc | Export-Csv -Path $timeline -NoTypeInformation -Encoding UTF8
$rows | ConvertTo-Json -Depth 3 | Set-Content -Path (Join-Path $OutDir 'events.json') -Encoding UTF8
Write-Output "exported=$($rows.Count) timeline=$timeline redaction=range"
```

在自有且已提权虚拟机运行：

```powershell
pwsh -NoProfile -File .\scripts\export_events.ps1 -Hours 1 -OutDir cases\2026-lab-01
```

```text
exported=18 timeline=cases\2026-lab-01\timeline.csv redaction=range
```

**Lv3｜准上线加固（Production Readiness Gate）**

- **样本与权限隔离**：只在快照虚拟机、自有设备或书面授权主机运行，普通采集不改系统；提权仅用于读取 Security 日志，导出目录 ACL 限调查组。
- **证据与追踪**：基线、事件与工具版本均记 SHA-256、采集时间、主机名与操作者；报告使用 `case_id`，隐藏真实用户名、完整 IP 与桌面路径。
- **稳定性与时限**：采集设置单命令超时与最大事件数，失败保留部分证据并标记缺失；重复采集写入新案卷，不覆盖原始 `baseline.json`。
- **安全边界**：不在宿主机运行未知样本，不先删日志或重启；进程只读取元数据，不 dump 凭据，清理加固建议在取证封存后执行。
- **CI 与回滚**：固定 PowerShell 版本与采集字段 schema，脚本用 Pester/静态检查验证；升级失败保留旧脚本与哈希清单，报告可回退重跑。
- **验收**：①基线 4 类启动面齐全且文件哈希可复核；②从 4624/4625/4688 还原的时间线按 UTC 排序、账号/IP 已脱敏且每条可定位原事件。
- **简历**：示例写法（按演练台账替换数值）：为 12 台自有 Windows 主机建安全基线，分析 18 万条事件，定位 7 个持久化点，证据哈希复核 100% 一致。

## 附录与自测

### 附录 A：官方权威文档与合法工具入口

- Microsoft Sysinternals 官方工具与文档：`https://learn.microsoft.com/en-us/sysinternals/`
- Microsoft Sysmon 官方下载与事件 ID 说明书：`https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon`
- Microsoft Windows 安全审计事件参考：`https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/basic-security-audit-policies`
- Sigma 开源通用日志检测规则库：`https://github.com/SigmaHQ/sigma`
- Volatility 3 官方开源内存取证框架：`https://github.com/volatilityfoundation/volatility3`
- Velociraptor 开源端点取证与狩猎平台：`https://docs.velociraptor.app/`

### 附录 B：高频自测问答

1. **为什么 `svchost.exe` 同时存在十几个，如何快速筛查伪装项？**  
   正常 `svchost.exe` 承载不同系统服务组。核查四项：路径是否严格为 `C:\Windows\System32\svchost.exe`、父进程是否为 `services.exe`、命令行是否带 `-k`、数字签名是否微软有效签名。
2. **发现可疑终端后为什么优先“断网隔离不关机”？**  
   关机断电会导致内存驻留载荷、活跃连接信息、未落盘日志与剪贴板等高易失证据永久消失。
3. **Windows 日志里的 `Security 4624` 中 `Logon Type 3` 和 `Type 10` 有什么区别？**  
   `Type 3` 为网络认证（SMB 共享、WMI、WinRM 等），常见于内网横向访问；`Type 10` 为远程桌面交互登录（RDP 3389）。
4. **`PowerShell ExecutionPolicy` 设为 `Restricted` 能否作为安全防线？**  
   不能。官方定位其为防误操作提示而非安全边界；实际防护依赖 WDAC/AppLocker 白名单、AMSI 与 4104 脚本块日志审计。
5. **为什么企业需要同时部署 Sysmon 与扩大 `Security.evtx` 容量？**  
   默认 20MB 安全日志极易滚动覆盖；Sysmon 补充了进程 SHA256、父进程链、精确网络发起进程与 DNS 查询（Event 22）等关键遥测字段。
6. **Event ID `1102` 和 `7045` 分别代表什么？**  
   `Security 1102` 代表安全审计日志被人为清空（高危反取证信号）；`System 7045` 代表系统安装了新的服务（持久化排查关键事件）。
7. **Volatility 3 里 `windows.pslist` 与 `windows.psscan` 交叉对比能发现什么？**  
   `pslist` 遍历活跃双向链表，`psscan` 扫描物理内存池。仅出现于 `psscan` 的条目可能是已退出或被故意脱链隐藏的进程。
8. **采集被感染主机内存镜像时，为什么禁止写入目标主机自己的 C 盘？**  
   写入几十 GB 镜像会覆盖磁盘上尚未回收的已删除取证痕迹，还可能撑爆系统盘。应导出至独立外置介质或受控只读网络共享。
9. **ShimCache 中出现某程序路径是否能百分之百证明它运行过？**  
   不能。ShimCache 主要与兼容性缓存机制有关，需结合 Prefetch、Amcache、Event Log/Sysmon 交叉印证。
10. **Sigma、YARA 与 Sysmon 三者如何分工？**  
    Sysmon 负责采集主机遥测日志；Sigma 负责对日志行为编写跨平台检测规则；YARA 负责扫描静态文件或内存中的字节/字符串特征。

#### R3 定向补强 · windows-internals-dfir-course

##### 反适用边界：什么时候不要用
- 调查不是打开客户电脑“看看任务管理器”；应先固定范围、批准、通知与保全，无法确定权限时停下。 不要在原盘运行杀软、清理工具或脚本，它们会改日志与时间戳；改用写保护/受控镜像副本。 事件日志能删除，单看缺少某条不能证明无该事件；删除文件也不代表内容立即消失。 内存采集工具会改变系统状态，先记录版本、校验与采集顺序。
- 单台可疑文件哈希不构成攻击归因，病毒扫描无毒不等于没有内存驻留；案件涉及执法或合同责任需由有权限团队处理。

##### 官方工具清单与学习方法
- **微软官方 Sysinternals、Windows Event Log/注册表和 KAPE 文档**：在隔离测试机理解进程树、Run 键、服务与日志来源；工具版本和数字签名先核对。
- **Volatility 3 官方文档**：分析授权内存镜像，列进程/连接/注入疑点并用多来源交叉验证。
- **VSS/磁盘取证工具官方说明**：记录时间线、恢复删除与 artefact，采集容器的校验与来源。
- **MITRE ATT&CK 官方行为资料**：用假设组织证据，不把一次匹配直接定案。

学习时先画“用户登录→进程创建→文件写入→外联”的假设，再找每个来源的正常解释。假学习是搜一个关键词就输出结论；应记录原始时间、时区/时钟偏差、命令与是否只读，并主动寻找反证。

##### 最小实践闭环：自有测试机事件复盘
- 在隔离虚拟机创建一个已知无害程序脚本，记录其启动、文件落地与计划任务，随后导出证据。 分析镜像/日志时先做哈希，按兼容来源定位进程父子、可执行文件和持久化；删除重建正常项作为反证。
- 完成证据包括授权范围、原始副本校验、完整时间线、正常与异常解释、被排除假设、工具版本与证据引用，以及给防御修复的最小建议；不得复制真实用户令牌、浏览器 Cookie 或把测试样本上传公共平台。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

1. **三要素速查进程**：遇到可疑进程立即核对“数字签名 + 完整路径 + 父进程关系”，配合 Autoruns 隐藏微软原生项可快速聚焦异常。
2. **先易失后持久化，全线对齐 UTC**：先隔离采集内存/连接，再提取 `.evtx`/Hive/痕迹文件，统一换算 UTC 拼出因果时间线。
3. **日志与备份平时就位**：提前扩容 `.evtx`、部署 4688/4104/Sysmon 并演练离线不可变备份，是事后可溯源、可恢复的前提。

### 二、新人常见失误与排障顺序

| 现象 | 常见真因 | 排查顺序 |
| :--- | :--- | :--- |
| 删掉桌面可疑文件后几分钟又出现 | 未排查清除持久化母体 | 暂停人工误操作 → 断网隔离 → Autoruns 全项扫描 Run/服务/计划任务/WMI → 留哈希后根除 |
| 事件查看器找不到上周攻击日志 | 默认 `Security.evtx` 仅 20MB 被覆盖 | 立即查是否已外发 SIEM → 检查 Prefetch/Amcache/SRUM 等辅助痕迹 → 后续扩容至 512MB+ |
| 内存采集工具卡死或破坏证据 | 将 `.raw` 写入目标 C 盘 | 立即终止并更换独立外置介质/网络共享采集 |
| 误杀 `lsass.exe`/`csrss.exe` 导致重启 | 未识别系统核心进程 | 严格对照第 3 课系统进程户口本，只做只读取证 |

### 三、随身工具箱

- `Sysinternals（Process Explorer / Autoruns / ProcMon / TCPView / Sigcheck）` · `Sysmon` · `PowerShell Get-WinEvent` · `Sigma` · `Volatility 3` · `Velociraptor` · `VS Code`

> **标准工作流口诀**：断网留现场 → 进程验户口 → Autoruns 扫驻留 → 日志/Sysmon 串 UTC → Sigma 固化并演练恢复。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`SIEM`** | Security Info. & Event Management | 日志集中收集与告警关联安全分析平台 |
| **`SHA256`** | Secure Hash Algorithm 256-bit | 安全哈希指纹算法，核对下载文件完整性 |
| **`EDR`** | Endpoint Detection and Response | 装在终端电脑上的行为监控与威胁响应工具 |
| **`DNS`** | Domain Name System | 域名系统（互联网电话本）：把网址翻译成 IP 地址 |
| **`UDP`** | User Datagram Protocol | 快速无连接协议：低延迟不保必达，适合音视频和游戏 |
| **`TCP`** | Transmission Control Protocol | 可靠传输协议：先握手、丢包重传，适合网页和文件 |
| **`RAM`** | Random Access Memory | 运行内存（内存条）：程序干活时的临时桌面，断电数据清空 |
| **`PID`** | Process ID | 操作系统给每个正在运行的程序分配的唯一进程编号 |
| **`DFIR`** | Digital Forensics & Incident Response | 数字取证与应急响应：保全证据、查清入侵路径 |
| **`YAML`** | YAML Ain't Markup Language | 靠缩进表示层级的配置文件格式（Docker/K8s/CI 常用） |
| **`VPN`** | Virtual Private Network | 虚拟专用网络：在公网上拉一条加密隧道连回目标内网 |
| **`SOP`** | Standard Operating Procedure | 标准作业程序：照着做不出错的书面操作清单 |
| **`SOAR`** | Security Orchestration & Response | 把安全封禁与工单流程写成剧本自动执行 |
| **`MFA`** | Multi-Factor Authentication | 多因素认证：密码+动态验证码/硬件密钥防撞库 |


### 精通级毕业验收项目与交付标准（Windows 系统底层机制、安全日志与应急取证实战）

- **综合实战任务**：仅在授权样本/自有程序上完成「静态结构梳理 → 动态/流量取证 → 防护加固建议」闭环。核心检验术语：`SIEM`、`SHA256`、`EDR`、`DNS`。
- **安全与边界红线**：严格遵守授权范围与离线隔离分析，禁作外挂或破解商业软件。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 结论必须有地址、字节、报文或日志证据支撑，区分事实与推断 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 凭工具猜结果就下结论，跳过哈希保全与环境隔离 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
