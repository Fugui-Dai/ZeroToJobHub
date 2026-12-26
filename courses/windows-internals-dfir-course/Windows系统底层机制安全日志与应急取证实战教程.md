# Windows 系统底层机制、安全日志与应急取证实战

> **合法与防御边界声明**：本课程严格服务于**Windows 桌面运维排障、企业蓝队 SOC 告警研判、数字取证与应急响应（DFIR）以及自有主机安全加固**。所有排查命令均针对你本人所有或获得正式书面授权的 Windows 主机与隔离实验虚拟机执行。

## 阶段一：Windows 系统核心架构（零基础透视，第 1–6 课）

### 第 1 课 为什么蓝队和安全岗必学 Windows 底层？ `【零基础必修】`
- **大白话类比**：Linux 统治了机房里的服务器，而 **Windows 统治了全球绝大多数办公电脑、财务终端、医院工作站与企业 AD 域内网**。如果把网络安全比作守城，不懂 Windows 底层机制，就等于连自家 85% 的大门、窗户和监控探头在哪都不知道！
- **你学完这门课能直接对标哪些面试题**：
  - “发现一台 Windows 终端疑似异常外连，给你一台干净的排障机，你前 10 分钟怎么排查？”
  - “`svchost.exe` 为什么同时跑十几个？怎么判断其中有没有伪装进程？”
  - “Windows 常见持久化驻留点有哪些？怎么通过 Event Log 和 Sysmon 画出攻击时间线？”
- **老师傅避坑**：学 Windows 底层千万别死记硬背几百个枯燥 API 名字！抓住 **“进程 → 权限 → 注册表/持久化 → 日志/取证”** 四条主线，结合你面前的 Windows 电脑边看边查，一周就能建立专业级直觉。

### 第 2 课 用户态（User Mode）vs 内核态（Kernel Mode）与系统调用流程 `【零基础必修】`
- **大白话类比**：把 Windows 想象成一家大银行：
  - **用户态（Ring 3）**：大厅营业区——浏览器、微信、记事本都在这里运行，每个程序有自己独立的内存隔间，就算记事本闪退了，也不会把整家银行搞垮；
  - **内核态（Ring 0）**：金库与总控室——`ntoskrnl.exe`（Windows 内核）和硬件驱动程序在这里拥有最高权限，一旦这里写出内存错误，就会触发全系统保护性停机——也就是大家熟悉的**蓝屏（BSOD）**！
- **一次文件读取背后走了哪些关卡**：你的程序调用 Win32 API `CreateFileW`（`kernel32.dll`）→ 转交底层桥接层 `ntdll.dll` 的 `NtCreateFile` → 通过 `syscall` 指令跨进内核态 `ntoskrnl.exe` → 内核检查权限无误后操作磁盘驱动返回句柄（Handle）。
- **老师傅避坑**：正因为 `ntdll.dll` 是所有正常 Windows 程序进入内核的必经总闸，理解 `kernel32.dll → ntdll.dll → ntoskrnl.exe` 这三层调用关系，以后读崩溃堆栈和监控日志就不会云里雾里！

### 第 3 课 透视 Windows 核心系统进程：从 `System` 到 `svchost.exe` `【核心必学】`
- **大白话类比**：医院急诊科医生必须先知道健康人的正常心率长什么样，才能一眼发现心电图异常。蓝队看一台 Windows 机器的第一眼，就是核对**核心系统进程的“出身、父进程、路径和账号”是否正常**！
- **新手必背的 6 个“合法居民户口本”**：

| 进程名 | 正常父进程 | 唯一合法目录 | 典型职责 |
| :--- | :--- | :--- | :--- |
| `smss.exe` | `System` (PID 4) | `C:\Windows\System32\` | 会话管理器，引导系统会话 |
| `csrss.exe` | 由早期 `smss.exe` 启动后父退 | `C:\Windows\System32\` | 客户端/服务器运行时子系统 |
| `wininit.exe` / `winlogon.exe` | `smss.exe` | `C:\Windows\System32\` | 启动服务核心与用户登录界面 |
| `services.exe` | `wininit.exe` | `C:\Windows\System32\` | 服务控制管理器（SCM），拉起后台服务 |
| `lsass.exe` | `wininit.exe` | `C:\Windows\System32\` | 本地安全认证子系统（严禁异常读取其内存！） |
| `svchost.exe` | **只能是 `services.exe`** | `C:\Windows\System32\` | 承载系统 DLL 服务的通用宿主（必带 `-k` 参数） |

- **老师傅避坑**：记住面试最经典送分题——看到名为 `svch0st.exe`（数字 0）、位于 `C:\Users\Public\` 下、或者父进程竟然是 `cmd.exe` / `explorer.exe` 而不是 `services.exe` 的 `svchost.exe`，99.9% 是伪装异常进程！

### 第 4 课 进程、线程、句柄（Handle）与内存虚拟地址空间 `【核心必学】`
- **大白话类比**：
  - **进程（Process）**：一套独立公寓，分配了专属虚拟内存门牌和权限身份，但房子本身不会自己干活；
  - **线程（Thread）**：住在公寓里真正干活的工人（CPU 调度的最小单位），一个进程里可以有几十个线程并行干活；
  - **句柄（Handle）**：公寓里贴的“寄存牌编号”（如 104 号牌对应打开的 `notes.txt`、208 号牌对应一个互斥量 Mutex）。程序不直接拿内核对象地址，只拿句柄找内核办事。
- **蓝队为什么要看句柄（Handles）？**：
  - 很多恶意软件为了防止自己重复运行两份，启动后会创建一个独特名字的**互斥量句柄（Mutex）**——查看可疑进程的句柄列表，往往能直接捞出极佳的 YARA/IOC 特征！
- **老师傅避坑**：文件删不掉提示“文件正在被另一个程序占用”时，用官方 Sysinternals **Process Explorer** 按 `Ctrl+F` 搜文件名，一秒就能揪出究竟是哪个进程握着它的文件句柄！

### 第 5 课 安全令牌（Access Token）、SID、ACL 与 UAC 权限机制 `【核心必学】`
- **大白话类比**：走进公司大楼，每个员工脖子上挂的工牌就是 **安全令牌（Access Token）**，上面印着：
  - **SID（安全标识符）**：你的唯一身份证号（例如内置管理员末尾常为 `-500`，最高系统权限 `NT AUTHORITY\SYSTEM` 为 `S-1-5-18`）；
  - **所属组与特权（Privileges）**：比如是否属于 `Administrators`，是否拥有调试特权 `SeDebugPrivilege`；
  - **完整性级别（Integrity Level）**：分低（Low，如浏览器沙箱）、中（Medium，普通程序）、高（High，右键“以管理员身份运行”）、系统（System）。
- **UAC（用户账户控制）的真相**：即使你登录的是管理员账号，日常打开的程序默认也只拿“中完整性”降权令牌；只有点击 UAC 弹窗同意后，系统才会发放完整的高权限令牌。
- **本机合法查看自己当前令牌**：
```powershell
whoami /all
```
- **老师傅避坑**：企业加固铁律——日常办公账号应设为**标准用户（非管理员）**，运维特权操作按需提权，绝不要为了图省事把 UAC 滑块拉到最底关闭！

### 第 6 课 注册表（Registry）五大根键与文件落盘位置 `【核心必学】`
- **大白话类比**：Linux 把配置分散写在 `/etc/` 下的文本文件里，而 Windows 把全系统配置、硬件信息、软件偏好和用户设置统一收进了一座超大型分层数据库——**注册表（Registry）**。
- **五大根键速记（其实底层主要存为几个 Hive 磁盘文件）**：
  - **`HKLM`（HKEY_LOCAL_MACHINE）**：整台电脑全局生效（对应磁盘 `C:\Windows\System32\config\` 下的 `SYSTEM`、`SOFTWARE`、`SAM`、`SECURITY`）；
  - **`HKCU`（HKEY_CURRENT_USER）**：仅对当前登录用户生效（对应 `C:\Users\<用户名>\NTUSER.DAT`）；
  - **`HKU` / `HKCR` / `HKCC`**：所有用户映射、文件关联快捷视图与当前硬件配置。
- **离线取证意义**：哪怕机器关机了，蓝队取证人员只要把磁盘镜像里的 `SYSTEM`、`SOFTWARE` 和 `NTUSER.DAT` 导出来离线解析，就能精准还原这台电脑曾经插过什么 U 盘、装过什么软件、设过什么开机启动项！
- **老师傅避坑**：修改自己电脑注册表前，务必先右键该项点**导出（`.reg`）做备份**；排查陌生主机时只做只读查询（`reg query` / `Get-ItemProperty`），切忌边查边改破坏证据时间戳！

## 阶段二：微软官方神器 Sysinternals 与持久化全景排查（第 7–12 课）

### 第 7 课 Sysinternals 全家桶第一站：Process Explorer 深度查进程 `【核心必学】`
- **大白话类比**：Windows 自带任务管理器像普通体温计，只能看个发不发烧；微软官方免费出品的 **Sysinternals Process Explorer** 则是三甲医院的高清核磁共振，一眼看穿父子进程树、完整启动命令行、数字签名真伪、加载的 DLL 和当前网络连向哪里！
- **蓝队用 Process Explorer 排查的 4 个黄金设置**：
  1. 勾选 `Options → Verify Image Signatures`：让工具自动校验每个进程可执行文件的数字签名，没有合法签名（`Not Verified`）的异常后台进程瞬间现形；
  2. 勾选 `View → Select Columns` 添加 **Command Line**、**Image Path**、**Verified Signer** 与 **Integrity Level**；
  3. 看进程颜色与树状缩进：检查是否有可疑的“Word/Excel → `cmd.exe` → `powershell.exe`”异常父子链；
  4. 按 `Ctrl+D` 看该进程加载的全部 DLL，按 `Ctrl+H` 看打开的全部文件/注册表句柄。
- **老师傅避坑**：**务必只从微软官网（`learn.microsoft.com/en-us/sysinternals/`）下载 Sysinternals Suite**，官方工具体积小巧、免安装、自带微软数字签名，带一只干净 U 盘拷上就能做应急响应！

### 第 8 课 一网打尽开机自启：Autoruns 全面排查持久化 `【核心必学】`
- **大白话类比**：病毒和流氓软件最怕用户一重启电脑自己就没了，所以一定会想方设法把自己塞进开机自动运行的角落（这叫 **持久化 Persistence**）。Windows 里能藏开机自启的地方超过 50 处，靠人肉翻注册表必漏项——微软官方 **Autoruns** 一键把全部入口汇总在一张表里！
- **排查老手必开的 2 个过滤勾选**：
  - 打开 `Options → Hide Microsoft Entries` + `Hide Windows Entries` + `Verify Code Signatures`！
  - 瞬间滤掉几百条正常的微软系统原生项，屏幕上只剩下第三方软件和可疑项，重点盯防：**无签名项**、**路径落在 `C:\Users\<用户>\AppData\` 或 `C:\ProgramData\` 或 `C:\Windows\Temp\` 的项**、以及调用 `powershell -enc` / `mshta` / `rundll32` 的异常脚本项！
- **老师傅避坑**：用 Autoruns 做排查时，如果暂时拿不准某条自启项是不是正常办公软件组件，**先取消勾选（禁用）并记录导出 `.arn` 快照，不要上来就永久 Delete**，方便必要时秒级回滚。

### 第 9 课 四大高频持久化入口精讲（Run 键 / 服务 / 计划任务 / WMI） `【核心必学】`
- **大白话类比**：坏人进屋后总爱在四个地方留备用钥匙，蓝队巡检每天都盯着这四个地方看：
  1. **注册表 Run / RunOnce 键**：`HKLM\...\CurrentVersion\Run` 与 `HKCU\...\CurrentVersion\Run`（最常见，用户登录即拉起）；
  2. **Windows 服务（Services）**：随系统启动甚至拥有 `SYSTEM` 权限，可用 PowerShell 列出所有非系统目录服务；
  3. **计划任务（Scheduled Tasks）**：定时或触发事件（如解锁屏幕、联网时）悄悄运行；
  4. **WMI 永久事件订阅（WMI Event Subscription）**：较隐蔽的进阶持久化，把触发条件和执行动作直接存进 WMI 仓库，普通任务管理器里完全看不到！
- **只读只查不改的 PowerShell 巡检命令（自有本机练习）**：
```powershell
# 1. 查看当前用户开机启动项
Get-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run"
# 2. 查看启用状态且非微软自带的计划任务
Get-ScheduledTask | Where-Object { $_.State -ne 'Disabled' -and $_.TaskPath -notlike '\Microsoft\*' } | Select-Object TaskName, TaskPath, State
```
- **老师傅避坑**：发现可疑计划任务或服务时，先记录它的**创建时间、创建者账号与指向的可执行文件哈希**，再动手清理——否则直接删掉任务却没找到母体和入口漏洞，10 分钟后它又会被重新建回来！

### 第 10 课 实时系统透视镜：Process Monitor（ProcMon）与 TCPView `【核心必学】`
- **大白话类比**：Process Explorer 是拍“此刻的静态照片”，而 **Process Monitor（ProcMon）** 是 1000 帧/秒的高速摄像机，能把电脑里每一毫秒发生的**文件读写、注册表增删改、进程线程创建与网络动作**全录下来；**TCPView** 则是实时刷新的网络连接大屏。
- **新手驾驭 ProcMon 不被日志淹没的 3 步法则**：
  1. 启动后先按 `Ctrl+E` 暂停捕获，清空屏幕（`Ctrl+X`）；
  2. 按 `Ctrl+L` 打开过滤器，只保留你想观察的进程名（例如 `Process Name is MyDemoApp.exe then Include`）；
  3. 按 `Ctrl+E` 开始捕获并运行你自己的测试程序，操作完立刻再按 `Ctrl+E` 暂停，再勾选顶栏 4 个分类图标（注册表 / 文件 / 网络 / 进程）逐类精读！
- **老师傅避坑**：千万别在服务器上一开 ProcMon 就挂着跑半小时不管——如果不加过滤且不限制内存后台文件，它能瞬间吃光几十 GB 内存！养成**随抓随停、先设 Drop Filtered Events** 的好习惯。

### 第 11 课 Windows 网络状态排查：从 `netstat -ano` 到防火墙审计 `【核心必学】`
- **大白话类比**：检查家里有没有陌生人偷接水管，最直接的就是查水表总阀清单。Windows 自带命令行几秒就能把所有监听端口（`LISTENING`）和外连会话（`ESTABLISHED`）对应到具体进程 PID：
```powershell
# 查看所有对外活跃 TCP 连接及对应进程名与完整路径
Get-NetTCPConnection -State Established | ForEach-Object {
    $p = Get-Process -Id $_.OwningProcess -ErrorAction SilentlyContinue
    [PSCustomObject]@{ LocalPort=$_.LocalPort; RemoteIP=$_.RemoteAddress; RemotePort=$_.RemotePort; PID=$_.OwningProcess; Process=$p.ProcessName; Path=$p.Path }
} | Format-Table -AutoSize
```
- **老师傅避坑**：看到大量发往 `443` 端口的连接别慌，正常浏览器和系统更新也走 443；排查重点是**非浏览器/非系统进程**连向陌生裸 IP（无正常域名）、非常规高位端口、或者呈现出**极其规律的心跳间隔**（如每隔精确 60 秒发一次小包）的异常连接！

### 第 12 课 PowerShell 蓝队防线：脚本块日志（4104）与受限语言模式 `【进阶精通】`
- **大白话类比**：PowerShell 是 Windows 运维的瑞士军刀，正因为它太强大且系统自带，防御团队必须给它装上“全程执法记录仪”：
  - **Module Logging（模块日志，Event 4103）** 与 **Script Block Logging（脚本块日志，Event 4104）**：即便遇到多层编码或字符串拼接混淆的脚本，PowerShell 引擎在真正执行前必须先在内存里解出明文，而 **Event 4104 正好会把解码后的真实脚本文本原封不动记录进日志**！
  - **执行策略与 Constrained Language Mode**：配合 AppLocker / Windows Defender Application Control（WDAC）限制未签名陌生脚本运行。
- **老师傅避坑**：很多人以为把 `ExecutionPolicy` 设为 `Restricted` 就能当安全防线——其实微软官方文档早已明确说明 ExecutionPolicy 只是防止管理员误双击的安全提示，真正的安全控制依赖 **签名白名单（WDAC/AppLocker）+ 4104 审计日志 + AMSI 防病毒接口**！

## 阶段三：Windows 安全事件日志与 Sysmon 黄金溯源（第 13–18 课）

### 第 13 课 Windows 事件查看器（Event Log）与 `.evtx` 离线分析 `【核心必学】`
- **大白话类比**：飞机失事靠黑匣子，Windows 安全事件溯源靠 **`C:\Windows\System32\winevt\Logs\`** 下的一排 `.evtx` 日志文件。蓝队最常盯的 4 本核心账簿是：
  1. **`Security.evtx`**：登录成败（4624/4625）、账号增删改（4720/4732）、进程创建（4688）、日志清空（1102）；
  2. **`System.evtx`**：系统开关机、驱动加载、新增系统服务（7045）；
  3. **`Microsoft-Windows-PowerShell%4Operational.evtx`**：PowerShell 脚本块真实执行记录（4104）；
  4. **`Microsoft-Windows-TaskScheduler%4Operational.evtx`**：计划任务创建与执行（106/200）。
- **用 PowerShell 快速按事件号检索本地日志**：
```powershell
# 查看最近 10 条新服务安装记录（System 7045）
Get-WinEvent -FilterHashtable @{LogName='System'; Id=7045} -MaxEvents 10 | Select-Object TimeCreated, Message
```
- **老师傅避坑**：Windows 默认的 `Security.evtx` 日志容量上限只有区区 **20 MB**，在繁忙服务器上可能几个小时就被新日志滚掉覆盖！企业生产主机务必把安全日志容量调大至 **512 MB – 1 GB 以上**，并实时外发到集中式 SIEM（如 ELK / Wazuh / Splunk）防本地篡改或覆盖！

### 第 14 课 读懂登录事件 4624 / 4625：9 种 Logon Type 一眼识别异常 `【核心必学】`
- **大白话类比**：酒店前台登记表不仅记了“谁几点进门”，还记了“是从大堂正门刷卡进的、还是从地下车库进的”。`Security 4624` 里最关键的字段就是 **Logon Type（登录类型）**：
  - **Type 2（Interactive）**：人坐在电脑屏幕前亲自敲键盘登录；
  - **Type 3（Network）**：通过网络访问共享文件夹（SMB）或远程认证（内网横向排查高频关注点！）；
  - **Type 7（Unlock）**：锁屏后重新解锁；
  - **Type 10（RemoteInteractive）**：通过 **远程桌面（RDP, 3389 端口）** 登录！
- **蓝队速判场景**：如果某台财务电脑在凌晨 3 点连续爆发 500 条 `4625` 失败后紧接着 1 条来自陌生公网 IP 的 `4624 (Logon Type 10)`，几乎可以立刻锁定为 RDP 弱口令被撞开！
- **老师傅避坑**：如果电脑因为业务需要必须开放远程桌面，**绝对禁止把 3389 端口直接裸露在公网上**！必须套在内网 VPN / 零信任堡垒机后面，并开启 NLA（网络级身份验证）与多因素认证（MFA）。

### 第 15 课 蓝队核武器：Sysmon 部署与核心事件（1 / 3 / 11 / 13 / 22） `【核心必学】`
- **大白话类比**：原生 Windows 日志像标清监控，有时看不清“到底哪个进程发起了网络请求、这个可执行文件的 SHA256 是什么”。微软官方免费的 **Sysmon（System Monitor）** 就像给主机装上 4K 超清行车记录仪，一举补齐蓝队溯源最渴求的 5 大超高清事件：
  - **Event ID 1（Process Create）**：完整命令行 + 进程 SHA256 哈希 + 完整父进程链；
  - **Event ID 3（Network Connect）**：直接把目标 IP/端口精确关联到发起进程；
  - **Event ID 11（FileCreate）**：监控可执行文件/脚本在临时目录与启动目录的落地；
  - **Event ID 13（RegistryEvent）**：监控持久化注册表键值修改；
  - **Event ID 22（DNSEvent）**：记录每个进程发出的域名解析请求（揪出隐藏恶意域名一绝！）。
- **老师傅避坑**：安装 Sysmon 时切忌无配置裸跑（会产生海量磁盘噪声）！行业最佳实践是结合社区成熟精简配置模板（如 SwiftOnSecurity / Olaf Hartong 的开源 `sysmonconfig`）按企业环境裁减后再部署。

### 第 16 课 Sigma 通用检测规则：把 Windows 取证经验沉淀成自动化告警 `【进阶精通】`
- **大白话类比**：前门课学过 **YARA** 用来扫描“静态文件”，而 **Sigma** 则是全球蓝队通用的“**日志检测规则标准语言**”——用简单的 YAML 写好一条异常行为特征（例如“Office 办公软件异常拉起命令行”），就能一键转换成 Elasticsearch / Splunk / Wazuh 等各种 SIEM 平台的查询语句！
- **标准防御性 Sigma 规则示例**：
```yaml
title: Office Application Spawning Command Shell
status: experimental
description: Detects suspicious child shell spawned by Microsoft Office apps
logsource:
  category: process_creation
  product: windows
detection:
  selection_parent:
    ParentImage|endswith:
      - '\WINWORD.EXE'
      - '\EXCEL.EXE'
      - '\POWERPNT.EXE'
  selection_child:
    Image|endswith:
      - '\cmd.exe'
      - '\powershell.exe'
  condition: selection_parent and selection_child
level: high
```
- **老师傅避坑**：求职蓝队 SOC / 安全运营岗时，简历里能写清楚 **“用 YARA 管文件特征 + 用 Sigma 管日志行为 + 用 Sysmon 补遥测视野”**，面试官一听就知道你是懂现代检测工程的实在人！

### 第 17 课 Windows 痕迹取证三宝：Prefetch、ShimCache 与浏览器/LNK 痕迹 `【进阶精通】`
- **大白话类比**：哪怕可疑程序运行完之后把自己从硬盘删得干干净净，Windows 为了提升用户体验和兼容性，依然会在系统角落留下好几本“脚印账本”：
  - **Prefetch（`C:\Windows\Prefetch\*.pf`）**：记录程序最后运行时间、总运行次数以及运行期间访问过的目录文件；
  - **Amcache（`Amcache.hve`）与 ShimCache**：保留历史上曾存在于本机并执行过的可执行文件路径、修改时间甚至 SHA1 哈希；
  - **Jump Lists 与 LNK 快捷方式**：记录用户近期打开过的文档、远程共享路径与移动存储盘符。
- **老师傅避坑**：在做主机取证时，记得把所有采集到的时间全部统一换算成 **UTC 零时区** 再拼时间线——跨时区服务器、防火墙与办公电脑混排本地时间极易把先后因果完全看反！

### 第 18 课 交互实验室：高频 Event ID 速查与单机应急排查 8 步向导 `【核心必学】`
- **动手提示**：在下方交互面板中检索练习高频 Event ID（如 `4624`、`7045`、`Sysmon`、`4104`），并切到第二标签页逐项演练标准蓝队单机应急响应 8 步流程。
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `win_dfir_triage`。
- **老师傅避坑**：遇到疑似安全事件，**第一条铁律永远是“断网隔离不关机”**——一拔电源重启，内存里的无文件载荷、活跃网络连接和未落盘日志瞬间灰飞烟灭！

## 阶段四：内存取证、应急响应 SOP 与企业安全基线加固（第 19–24 课）

### 第 19 课 内存取证入门：为什么硬盘删干净了，内存里还留着真相？ `【进阶精通】`
- **大白话类比**：有些高级威胁只把核心载荷解密加载在内存里运行（所谓“无文件 / 内存驻留”），硬盘上几乎不留可执行文件。但在物理内存（RAM）里，正在运行的进程、隐藏命令行、明文配置和活跃套接字全都无处遁形！
- **正规蓝队内存取证标准流程（概念与工具链）**：
  1. **只读内存采集**：在受控应急现场使用微软官方 LiveKd / WinPmem / FTK Imager 等合规取证工具将物理内存导出到外置大容量只读介质；
  2. **离线分析平台（开源 Volatility 3）**：在干净离线取证工作站对镜像跑核心插件：
     - `windows.pslist` / `windows.pstree`（还原进程树）；
     - `windows.cmdline`（还原完整启动参数）；
     - `windows.netscan`（还原网络连接与残留套接字）；
     - `windows.malfind`（扫描同时具备可读可写可执行 `PAGE_EXECUTE_READWRITE` 异常属性的内存页）。
- **老师傅避坑**：采集内存镜像时，**绝对不要把几十 GB 的 `.raw` 镜像直接写到被感染主机自己的 C 盘里**——那样不仅会覆盖硬盘上尚未回收的已删除痕迹，还可能把目标盘撑爆！必须写到独立外置移动硬盘或受控取证网络共享。

### 第 20 课 勒索软件与主机失陷应急响应 6 阶段（PICERL 模型） `【核心必学】`
- **大白话类比**：消防队出警绝不是冲进火场乱喷水，而是严格按指挥手册协同作战。全球应急响应（IR）通用标准是 **SANS PICERL 六阶段模型**：
  1. **Preparation（准备）**：平时配齐 Sysmon、集中日志、3-2-1 离线不可变备份与应急联系人清单；
  2. **Identification（研判）**：核实告警真伪，定级影响面，确定初始入侵时间点；
  3. **Containment（遏制）**：立刻网络隔离受控终端、封禁恶意出口 IP/域名、冻结异常高权账号；
  4. **Eradication（根除）**：彻底清理持久化项、补上初始漏洞（如弱口令/未打补丁组件）、全量重置凭据；
  5. **Recovery（恢复）**：从干净离线备份重建业务并持续强化监控观察 14–30 天；
  6. **Lessons Learned（复盘）**：沉淀新 YARA/Sigma 检测规则与流程改进项。
- **老师傅避坑**：面对勒索软件加密事件，**切忌私下轻信“付赎金就能安全解密”**——既助长犯罪又毫无兑现保障！唯一真正能救命的底牌，是平时就验证过恢复演练的 **离线不可变备份（Immutable Offline Backup）**！

### 第 21 课 Windows 终端与办公环境十大安全加固基线 `【核心必学】`
- **大白话类比**：事后救火再帅，也不如事前把防盗门、烟雾报警器和灭火器配齐。给个人和企业 Windows 终端落地的 10 条高性价比基线：
  1. 启用并保持 **Windows Defender / 企业 EDR** 与系统月度安全补丁及时更新；
  2. 开启 **BitLocker 全盘加密**（防笔记本丢失直接拆盘读数据）；
  3. 禁用老旧高危协议 **SMBv1** 与不必要的公网 **RDP 3389 / 445** 暴露；
  4. 启用 Windows 防火墙并对入站连接默认拒绝；
  5. 账号遵循**最小权限原则**（日常非管理员 + 强密码 + 开启登录失败锁定阈值）；
  6. 开启 **Security 4688 命令行审计** + **PowerShell 4104 脚本块日志** + **Sysmon**；
  7. 限制普通办公宏文档自动执行（禁止来自互联网的 Office 宏一键运行）；
  8. 启用 **Credential Guard / LSA 保护（RunAsPPL）** 守护 `lsass.exe` 凭证进程；
  9. 定期对关键业务数据执行 **3-2-1 异地离线备份**；
  10. 部署统一日志外发与异常告警值班机制。
- **老师傅避坑**：别忘了检查公司内网里那些“没人敢动的老旧测试机和打印机服务器”——真实攻防演练里，90% 的突破口都不是正面最坚固的堡垒，而是角落里三年没打补丁、挂着弱口令的边缘主机！

### 第 22 课 如何写出一份让面试官眼前一亮的《蓝队应急取证分析报告》？ `【求职考证】`
- **大白话类比**：干完一顿满汉全席，如果盛在破塑料袋里端上桌，客户也看不出你的专业度。企业领导和面试官最看重的，是你能不能用 **5 个清晰模块** 讲明白一次事件：
  1. **执行摘要（给管理层看，3 句话）**：发生了什么、影响了哪几台机器、当前是否已彻底遏制；
  2. **攻击/异常时间线（UTC 精确到秒）**：初始入口 → 落地文件 → 进程执行 → 持久化 → 网络外连；
  3. **核心证据与技术根因**：附关键 Event ID 截图/日志片段、进程链与文件 SHA256；
  4. **可落地 IOC 与检测规则**：可直接导入防火墙的 IP/域名、文件哈希及配套 YARA / Sigma 规则；
  5. **短期止血与长期加固建议**：给出带负责人和截止时间的具体改法。
- **老师傅避坑**：报告里切忌把“推测”写成“事实”！有日志/哈希证据支撑的写“确认”，缺少中间日志的诚实写“基于现有日志推断，待补充防火墙流日志进一步核实”——严谨诚实才是安全专家的立身之本。

### 第 23 课 从单机排查到企业级 SOC / EDR 运营视野 `【进阶精通】`
- **大白话类比**：学会看 1 台电脑的日志叫单兵技能，管好全公司 5,000 台电脑的告警叫体系作战。在企业 SOC（安全运营中心）里，你今天学的每一项技能都会精准对号入座：
  - **EDR 终端探针** = 自动化放大版 Process Monitor + Sysmon；
  - **SIEM（ELK / Splunk / Wazuh）** = 集中收纳几千台机器的 `.evtx` 并跑 Sigma 规则；
  - **SOAR 编排剧本** = 自动把确认失陷的终端隔离断网并触发工单。
- **老师傅避坑**：刚进 SOC 做一线告警研判（Tier 1）千万别满足于“每天机械点几百个误报关单”！每天挑 1 条有意思的真告警顺着源码、系统原理和日志挖到底、顺手优化一条减噪规则，半年就能甩开同龄人一大截！

### 第 24 课 毕业演练：为你自己的 Windows 实验虚拟机完成一次全流程基线体检与日志溯源 `【求职考证】`
- **动手闭环清单（100% 针对你自己的个人电脑或本地隔离 Windows 虚拟机）**：
  1. 用 `whoami /all` 与 Process Explorer 核查本机系统进程树与签名状态；
  2. 用官方 Autoruns（开启隐藏微软项 + 校验签名）导出当前完整开机自启基线清单；
  3. 故意在本地创建一条无害的测试计划任务（例如定时运行 `cmd /c echo test`），在事件查看器里亲手找到对应的创建日志并立刻清理该测试任务；
  4. 按第 22 课的 5 段式结构，写出你的第一份《Windows 单机安全基线体检与演练复盘报告》。

## 附录与自测

### 附录 A：官方权威文档与合法工具入口
- Microsoft Sysinternals 官方工具与文档：`https://learn.microsoft.com/en-us/sysinternals/`
- Microsoft Sysmon 官方下载与事件 ID 说明书：`https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon`
- Microsoft Windows 安全审计事件百科：`https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/basic-security-audit-policies`
- Sigma 开源通用日志检测规则规范与规则库：`https://github.com/SigmaHQ/sigma`
- Volatility 3 官方开源内存取证框架：`https://github.com/volatilityfoundation/volatility3`

### 附录 B：高频自测问答
<details><summary>自测 1：看到一个名为 `svchost.exe` 的进程，蓝队最快用哪 3 条特征判断它是否正常？</summary>
① 可执行文件路径必须是 `C:\Windows\System32\svchost.exe`（64 位）；② 父进程必须是 `services.exe`；③ 带有合法微软数字签名且启动命令行包含 `-k <服务组名>`。任意一条不符即高度可疑！
</details>

<details><summary>自测 2：为什么应急响应发现疑似失陷 Windows 主机时，严禁直接拔电源或重启？</summary>
重启会瞬间销毁物理内存中的无文件载荷、当前活跃网络连接、未落盘日志和进程树现场，导致无法查明初始入口和影响范围；正确做法是先做网络隔离（拔网线/隔离 VLAN），采集易失性证据与日志后再行处置。
</details>

<details><summary>自测 3：原生 Windows 4688 进程日志和 Sysmon Event ID 1 的主要区别是什么？</summary>
原生 4688 默认不记录命令行（需额外开启组策略），且不含可执行文件哈希和签名信息；Sysmon Event ID 1 开箱即记录完整命令行、父进程命令行、文件 SHA256 哈希与产品描述，大幅加速蓝队研判与关联溯源。
</details>

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. **看任何 Windows 机器先看“签名 + 路径 + 父进程”三件套**：Autoruns 和 Process Explorer 打开“验证签名 + 隐藏微软原生项”，90% 的异常驻留 3 分钟内自动浮出水面。
2. **应急响应铁律——先易失、后持久化，全程统一 UTC 时间**：优先保全网络/进程/内存，再导 `.evtx` 日志，所有证据按 UTC 时间排成一条因果链，汇报逻辑绝不乱。
3. **平时就把日志容量和 4688/4104/Sysmon 配到位**：真正出事那天再想起来“哎呀当时没开命令行日志，Security 日志只有 20MB 早被冲没了”，神仙也查不出真相！

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：新人接到中毒报修冲上去直接重启电脑，或者没查清持久化母体就只删掉桌面的一个可疑文件，结果 5 分钟后计划任务又把它拉起来，并且把最关键的内存和网络连接线索彻底毁掉。救火顺序：① 立即网络隔离主机并暂停无关人工操作；② 用干净只读工具采集进程树、网络连接与 `.evtx` 日志副本；③ 用 Autoruns 全面排查 Run 键/服务/计划任务/WMI 后再彻底根除、轮换凭据并从干净备份恢复。

### 三、随身工具箱与老手组合口诀
- 微软官方 Sysinternals 三件套：Process Explorer + Autoruns + Process Monitor（ProcMon）
- 蓝队遥测与规则双引擎：Sysmon + Sigma 开源规则库
- 离线深度取证工具：PowerShell `Get-WinEvent` + Volatility 3（内存镜像分析）

> **组合用法口诀**：先断网留现场 → 进程签名查户口 → Autoruns 扫自启 → Sysmon/Event 串时间线 → Sigma 固化防复发。

### 四、「一招验真」带徒弟自检
- **通关动作**：不看笔记，口头准确说出 `4624（区分 Type 2/3/10）`、`4625`、`4688`、`7045`、`1102`、`4104` 和 `Sysmon 1/3/22` 各自代表什么事件，并用官方 Autoruns 对自己的电脑完成一次完整的启动项签名核验。
