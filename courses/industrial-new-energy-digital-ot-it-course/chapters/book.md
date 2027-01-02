# 工业与新能源数字化：PLC 对接、边缘网关与 OT/IT 实战（15 课）

<!-- WIDGET:pne_plc_ne_overview_lab -->

> **课程定位**：15 课把原新能源课程附录 A–O 转成独立正课，面向软件工程师和设备集成人员，系统讲解工厂与电站的 IT/OT 差异、现场安全、PLC 数据、采集握手、OPC UA、边缘缓存、MQTT Sparkplug B、时序库、MES、HIL 与跨界项目设计。

> **先修与互链**：建议先了解 [《新能源电气工程实战：光伏、储能 BMS/PCS 与直流快充桩（30 课）》](../new-energy-solar-bms-ev-charger-course/新能源电气工程实战_光伏储能BMS与直流快充桩教程.html) 的设备对象；协议工程可并行学习 [《工业物联网 IIoT 与边缘网关实战：RS-485、Modbus RTU/TCP、OPC UA 与断网续传（12 课）》](../iiot-modbus-rs485-opcua-gateway-course/工业物联网IIoT与边缘网关实战_RS485_Modbus_OPCUA与断网续传教程.html)。

> **安全边界**：软件调试坚持只读优先，任何写入、控制、重启或参数修改都必须经授权、评审与可回滚方案；不得用采集程序绕过现场 LOTO、电气隔离或设备保护。

## 第一部分：软件与工业现场、安全与岗位地图

### 第 1 课 软件工程师看懂工厂与新能源电站与IT 与 OT 的本质代沟

零基础导读：OT/IT 集成把 PLC、现场总线和网关数据送到 MES、时序库与分析平台，重点在安全分区、只读采集、协议转换、时间与数据语义。它像一座双层桥，生产层车辆优先，办公室数据只能沿受控通道观察；若分析系统能直接写阀门，网络延迟或错误报表就可能变成现实动作。

先画设备、PLC 扫描周期与关键点位，网关隔离采集并以只读方式发 MQTT；统一时间戳、质量和单位，断网缓存后在 HIL 测试写入防护。能连通 Modbus 或 OPC UA 不等于集成完成，更多数据也不代表决策更准；忽略采样周期、坏点质量、时钟、写权限和 OT 补丁窗口，会制造假实时。

#### 1. 软件工程师看懂工厂：概念来路与适用边界

##### 1.1 软件工程师看懂工厂：核心概念与背景

早期产线改变动作要满柜子重接线；1968 年通用汽车催生了可编程逻辑控制器（PLC），如今它与光伏、储能、充电桩共同驱动绿色工业。

##### 1.2 软件工程师看懂工厂：版本与演进

演进线索：锂电、光伏与储能电站催生新型能源控制需求；工业以太网与 OT 安全隔离成为产线新重点。

关键节点：1968：Modicon 推出早期 PLC，取代繁琐继电器硬接线；

##### 1.3 软件工程师看懂工厂：做法、误区与边界

1990s：IEC 61131-3 统一梯形图等工业编程语言；2010s+：锂电、光伏与储能电站催生新型能源控制需求；

当下：工业以太网与 OT 安全隔离成为产线新重点

#### 2. 动手核验：软件工程师看懂工厂与新能源电站与IT 与 OT 的本质代沟

- 场景 B（工商业 2MW/4MWh 储能站防逆流）：某厂区变压器容量 `2500 kVA`，合同约定严禁向电网倒送电（否则触发逆功率保护跳闸，整厂停电）。 正午光伏出力突然飙升 `800 kW`，EMS 需要在 `≤ 500 ms` 内下发指令让 PCS 增大充电功率吸收多余光伏。

#### 3. 核心内容：软件工程师看懂工厂与新能源电站与IT 与 OT 的本质代沟

**① 跨界破冰：为什么写惯了 Web CRUD 的程序员进工厂会“失语”？**

- 你在互联网公司里熟悉的系统模型是“浏览器/App → 网关 → 微服务 → 数据库”，请求失败了大不了前端弹一个“网络开小差，请重试”。
- 但走进一座汽车焊装车间或一座 100MW/200MWh 储能电站，你会发现软件不再只操作数据库里的余额，它通过一根根网线、RS-485 线和光纤，直接连着正在以 1500rpm 旋转的电机、1500V DC 的电池簇和每小时发数万度电的逆变器。

为了防止“业务系统一个慢查询把产线冲床卡死”，国际自动化学会制定了 **ISA-95（IEC 62264）普渡五层架构**，把工厂和新能源场站按**实时性、安全等级与数据粒度**清晰切分为 L0 到 L4 五层。

**② ISA-95 五层架构对照与软件工程师落位**

| 层级 | 标准名称 | 典型硬件与系统 | 响应周期；典型协议 / 接口；跨界软件工程师主要落位 |
| :--- | :--- | :--- | :--- |
| `L0` | 物理过程层（Field） | 传感器、电表、断路器、伺服电机、光伏组串、电芯模组 | 微秒～毫秒；`4–20mA`、`24V DI/DO`、`CAN`、`RS-485`；读懂接线与信号语义，不直接碰强电 |
| `L1` | 基本控制层（Control） | PLC、DCS、PCS（储能变流器）、BMS 主控、充电桩主控板 | `1 ms – 50 ms`；`PROFINET`、`EtherCAT`、`Modbus RTU`、`GB/T 27930`；读懂点表与梯形图/ST，协同联调握手位 |
| `L2` | 监控与边缘层（SCADA/EMS） | 工业上位机、HMI、SCADA、边缘网关、站级 EMS | `100 ms – 5 s`；`Modbus TCP`、`S7`、`OPC UA`、`IEC 104`；**跨界主战场一**：采集、监控、报警、本地策略 |
| `L3` | 制造运营层（MOM/MES） | MES、WMS、QMS、场站集控与充电运营平台（CSMS） | 秒～分钟；`OPC UA`、`MQTT Sparkplug B`、`OCPP`、`REST/gRPC`；**跨界主战场二**：工单、追溯、计量结算、调度 |
| `L4` | 企业计划层（ERP/Cloud） | SAP/ERP、财务结算、碳资产平台、集团大数据中台 | 分钟～天；`HTTPS REST`、`Kafka`、`SQL/数仓`；报表、排产、电力交易与经营分析 |

- 把工厂和新能源场站横向对齐，你会立刻开窍：**储能电站的 PCS + BMS 对应工厂的 L1 PLC；站级 EMS 对应工厂的 L2 SCADA + 本地控制器；新能源集控云平台 / 充电 CSMS 对应工厂的 L3 MES**。
- 只要抓住“越往下越强调硬实时与物理安全，越往上越强调业务编排与全局优化”，你拿到任何工业需求文档都不会迷路。

**③ 工程落地算例：一次“跨层直连”是如何酿成产线停机的**

- 某锂电模组厂曾让 L4 ERP 报工服务直接开长连接去轮询 L1 西门子 S7-1500 PLC 的 60 个 DB 块（每 200ms 拉一次，12 个微服务实例同时并发）。
- 结果 PLC 通信资源池（Connection Resource）被占满，连旁边的 HMI 触摸屏都连不上，现场操作工按“暂停”无响应，被迫拍硬急停导致整条焊接线报废 8 块模组（损失超 4 万元）。

- 正确解耦链路是严格的**逐层收敛**：`PLC (L1) → 1 台边缘采集网关/上位机 (L2，单连接汇聚) → 时序库 + 消息总线 → MES (L3) → ERP (L4)`。
- 如果产线有 20 台 PLC，L2 网关只与每台 PLC 保持 1～2 条受控连接，把 20 台设备的数据统一转换成 OPC UA 或 MQTT 话题再喂给上层 50 个消费服务，彻底消除“上游业务扩缩容打垮底层 PLC”的灾难。

**④ 故障排查（症状 → 根因 → 排查 → 防呆）**

- **症状**：MES 上线新报表功能后，车间 PLC 通信频繁超时，HMI 画面卡顿 3 秒以上。
- **根因**：违反 ISA-95 分层隔离，多个 IT 应用直连 PLC 网卡，且查询未走缓存或边缘网关。
- **排查**：在交换机抓包或查 PLC 诊断缓冲区的“通信负载占比”与活跃 TCP 连接数，定位非白名单源 IP。

**① 跨界核心认知：IT 追的是“平均吞吐”，OT 守的是“最坏延迟与物理连续性”**

- 互联网后端工程师面试常聊 QPS 10 万、P99 延迟 150ms、灰度发布重启 Pod。 可在工业自动化（OT，Operational Technology）现场，如果你对电气主管说一句“我刚给上位机升了个版本，顺便重启了一下，大概断了 8 秒”，对方可能会立刻把你的权限收走。
- 原因不是对方守旧，而是 **IT 与 OT 的失效代价模型完全不同**。

**② IT 与 OT 核心工程指标逐项对比**

| 维度 | 传统 IT 系统（Web/SaaS/互联网） | OT 工业与新能源系统（PLC/SCADA/EMS） | 跨界软件工程师必须改掉的习惯 |
| :--- | :--- | :--- | :--- |
| **安全优先级（CIA 排序）** | **C > I > A**（机密性第一，宁可停服维修也不泄密） | **A > I > C**（可用性与物理安全第一，绝不能随意停机） | 禁止无窗口期热重启、禁止在线跑全表扫描拖死工控机 |
| **延迟诉求** | 平均响应快、高吞吐（允许偶发 GC 停顿 500ms） | **确定性（Determinism）**：抖动必须可控，最坏延迟有硬上限 | 关键采集/控制循环避开不可控大 GC，设看门狗与超时降级 |
| **生命周期** | 1～3 年快速迭代，操作系统与依赖频繁升级 | **10～25 年超长服役**，老设备跑着十年前的固件不能随便打补丁 | 做好协议向后兼容，绝不对生产工控机乱点 Windows Update |
| **故障后果** | 请求报错、页面白屏、资损可对账回滚 | **物理不可逆**：撞机、废品、变压器过载跳闸、电池热失控 | 所有写指令加前置互锁、上下限夹紧与人工复核 |
| **离线能力** | 断网即不可用，强依赖云端数据库与鉴权 | **断网自治（Local Autonomy）**：外网断 7 天产线和储能照常安全运行 | 核心联锁、防逆流、保护阈值必须下沉本地，云端仅下发策略 |

**③ 算例复盘：一次“GC 停顿 + 盲目重启”引发的百万级真实推演**

- **场景 A（化工/锂电涂布产线）**：涂布机以 `60 m/min`（即 `1 m/s`）的速度连续涂布极片，上位机负责按视觉相机反馈动态修正模头闭环参数。
- 如果上位机因为内存泄漏触发一次 `2.5 s` 的 Full GC 或崩溃重启 `15 s`，短短 `15 s` 就会报废 `15 m` 以上高价值正极浆料与铜箔/铝箔，整卷判定降级甚至停机洗模头 2 小时，单次事故轻松超过 10 万～50 万元。

#### 4. 核查与边界：软件工程师看懂工厂与新能源电站与IT 与 OT 的本质代沟

- **防呆**：在 L2 与 L3 之间强制设立工业网关与 DMZ，PLC 网卡侧配置 IP 白名单，仅允许指定上位机/采集网关访问。

**自查：如果老板让你用 Spring Boot 后端直接连接车间 30 台三菱 PLC，再把端口映射到公网方便手机看数据，按照 ISA-95 架构哪两处设计是致命错误？**
第一处致命错误是“跨层直连”：

L3/L4 业务微服务不应直接轮询 L1 PLC，容易因并发连接、重启重连风暴或网络抖动拖垮控制周期，
必须经 L2 边缘网关/SCADA 统一采集解耦。

第二处致命错误是“公网暴露 OT 设备”：PLC 协议大多无鉴权或弱加密，
把 PLC 端口映射公网严重违反 IEC 62443 隔离红线，必须经 DMZ 单向/反向代理与鉴权中台只读出图，严禁外网直达控制层。

---

> **主流开发工具 / IDE**：推荐使用 **西门子 TIA Portal（博图）/ 汇川 AutoShop** 或对应厂商 IDE，**勿用系统记事本编写控制逻辑**。

<hr class="ztjh-merge-sep" />

**衔接：IT 与 OT 的本质代沟：为什么“重启试试”在产线和储能站会造成百万事故（实时性、确定性与 7×24 可用性）**

- 若 EMS 服务此时刚好在做 Docker 容器自动更新重启（耗时 `12 s`），变压器出口逆功率继电器在 `2 s` 后直接跳闸，全厂注塑机与空压机瞬间失电，模具卡料报废损失过百万。

**④ 工程防呆准则（给软件工程师的 4 条 OT 保命铁律）**

1. **控制权分级下沉**：毫秒级保护永远归硬接线继电器 / BMS / PCS / PLC 自己管；秒级本地优化归站级 EMS；分钟级以上调度与报表归云端。
2. **禁止在生产窗口盲目重启**：任何上位机/边缘网关升级必须先确认产线处于“检修/停机”状态，或走主备双机热切（Active-Standby），且必须先备份配置与历史缓存。
3. **写代码先想“超时与断连后设备怎么办”**：如果上位机死机了，PLC 是应该保持当前设定值、平滑停机还是切回本地默认配方？这必须在联调前和电气工程师白纸黑字写进接口协议里。
4. **可预测的资源占用**：工控机上禁止开启自动系统更新、杀毒全盘扫描和无上限日志写入；内存与句柄必须压测 72 小时无增长。

**自查：为什么说“IT 安全排序是 CIA，而 OT 安全排序往往是 AIC（且物理安全凌驾于三者之上）”？举一个储能电站里的具体例子。**
在 IT 系统中，如果怀疑数据库有漏洞，运维常选择“立即停机断网打补丁”（保机密性 C 牺牲可用性 A）。

但在运行中的储能电站里，
如果在满负荷放电期间贸然重启正在执行防逆流与温控联动的本地 EMS/消防监控主机，会直接丧失对热失控告警和逆功率越限的实时响应（可用性 A 丧失引发物理事故）。
因此 OT 侧必须优先保证安全连续运行，补丁与维护必须安排在计划停机窗口或通过冗余热备无扰切换执行。

---

### 第 2 课 工业与新能源现场安全红线：LOTO 上锁挂牌、强电/1500V DC 隔离与“软件只读优先”原则

#### 1. 工业与新能源现场安全红线：常见误判与修正办法

**一句话：LOTO 上锁挂牌、强电/1500V DC 隔离与“软件只读优先”原则。**

**① 为什么软件工程师也要强行投入 LOTO？**

- **很多转行来的程序员觉得**：“我只背着笔记本去现场连网线调试，又不动螺丝刀，安全规程跟我没关系。 ”这是最危险的错觉！
- 在配电室、光伏逆变器舱和储能集装箱里，**你的一个错误 Modbus 写指令就能在百米外远程合闸或启动大功率设备，直接威胁正在柜内检修的电工生命**；反过来，如果你自己手欠去拔插强电柜内的网线、没看清直流母线残压就碰端子，1500V DC 直流电弧可以在 0.1 秒内造成致命烧伤。

**② 强电与新能源三类隐蔽风险（程序员必记）**

| 危险源 | 为什么比想象中更致命 | 软件工程师的绝对禁区 |
| :--- | :--- | :--- |
| `1000V / 1500V DC` 光伏直流 | **只要有太阳光（哪怕阴天），光伏板就带致命高压**，且直流没有过零点，一旦拉弧极难自行熄灭 | 严禁带载拔插 MC4 光伏插头；严禁无证打开汇流箱/逆变器直流门 |
| 储能电池簇与 PCS 直流电容 | 锂电池簇本身是**无法彻底“断电”的能量源**；PCS 停机后内部大电容仍可带数百伏残压长达 5–15 分钟 | 严禁拆解电池模组、严禁短接端子、**严禁通过上位机工具修改/放宽 BMS 过压/过温保护阈值** |

#### 2. 工业 PLC、变频伺服、SCADA 与新能源全景｜工业与新能源现场安全红线：核查与边界

| 远程软件指令（遥控/遥调） | 现场电工以为断了开关，却没打到“就地”，软件端一个测试脚本把电机或接触器远程吸合了 | **软件急停绝不能替代硬接线急停**；联调期间必须确认设备打到“就地/测试隔离”，严格执行只读优先 |

**③ LOTO（Lockout / Tagout，上锁挂牌）标准 6 步与新能源扩展 10 项**

LOTO 的核心思想只有一句话：

**谁进危险区，谁亲自把能量隔离点锁死，并把唯一钥匙揣在自己兜里**（一人一锁一牌，绝不代锁、绝不代开）。
在新能源场站，必须扩展到完整的 10 项核对（已在上方交互实验室 Tab 3 中做成可勾选清单）：
1. 作业票与特种作业持证（高压/低压电工证、登高证）核验；
2. 核对全部多源拓扑（市电 + 光伏组串 + 储能电池 + UPS + 柴油机反送电路径）；
3. 按规程停机并物理分断交、直流隔离点；
4. 挂个人专用安全锁与警示牌（写明姓名、电话、时间）；
5. 静置等待变频器/PCS 直流母线电容按说明书放电完毕；
6. 用合规同电压等级验电器执行 **“有电→无电→有电”三步验电**（先在确认带电处测验电器是好的→测作业点无电→再回带电处复核验电器没坏）；
7. 按“先接地端、后导体端”挂设临时接地线并确认绝缘；
8. 核查 BMS 告警、热失控气体/温度监测与逃生通道畅通；
9. **软件侧必查**：确认现场“远方/就地”旋钮已切换至“就地/检修”，SCADA/EMS/云平台侧已挂“检修闭锁”牌；
10. PPE 绝缘防护（绝缘鞋、绝缘手套、护目镜）与专职监护人双人签字到位。

**④ 软件工程师的“只读优先（Read-Only First）”联调铁律**

当你带着电脑第一次接入陌生工厂 PLC 或新能源储能 EMS 时，必须遵守以下四步软件安全准入流：
1. **阶段 1（只读采集）**：先在代码配置里全局锁定 `ALLOW_WRITE = False`，只跑 `FC01/02/03/04`（只读功能码）或 OPC UA 只读会话，把所有遥信、遥测读通、核对字节序和量纲无误。
2. **阶段 2（仿真验证写逻辑）**：所有写指令（`FC05/06/15/16`、IEC 104 遥控、OCPP RemoteStart）先在本地模拟器把越界校验、防抖、二次确认测透。
3. **阶段 3（空载/脱耦验证）**：与持证电气工程师并肩，在断开主回路负载（仅保留控制电源）的空载状态下验证单点写入。
4. **阶段 4（带载联调 + 双人唱票）**：每次下发功率设定值或启停指令前，口头向电气负责人“唱票”（“准备向 1# PCS 下发充电 20kW，确认执行？”），收到明确回复再点下发，全程留审计日志（操作人、时间、旧值、新值、设备响应）。

**自查：为什么验电必须执行“有电→无电→有电”三步法，而不是只测一次目标母排没电就开工？**
如果验电器本身电池耗尽、内部断线或档位选错，直接去测带电的 380V/1500V 母排也会显示“无电”，导致作业人员误判触电身亡。
先在已知带电点测确认仪器正常响/亮，再测目标作业点确认无电，最后再回已知带电点复核仪器在刚才测量过程中没有损坏，才能形成无盲区的物理证据链。

---

### 第 3 课 一张图读懂智能工厂与光储充微电网的软件岗位地图（上位机/SCADA/MES/EMS/充电云平台）

#### 1. 一张图读懂智能工厂：对比项与选择依据

**一句话：一张图读懂智能工厂与光储充微电网的软件岗位地图（上位机/SCADA/MES。**

**① 选对细分赛道，比埋头刷八股文重要十倍**

同样叫“工业软件工程师”或“新能源软件工程师”，不同岗位的技术栈、出差频率、薪资上限和成长曲线天差地别。

把智能制造工厂和“光储充一体化微电网”拆成 5 个典型软件岗位，一眼看清最适合你当前背景的切入点。

**② 工业自动化与新能源 5 大核心软件岗位对比矩阵**

| 岗位名称 | 所处层级 | 主流技术栈 | 核心交付物；出差强度；谁最容易跨界切入 |
| :--- | :--- | :--- | :--- |
| **工业上位机开发**（产线/设备配套） | `L1–L2` | `C# (WPF/WinForms)`、`Qt C++`、少量 Python | 设备控制界面、PLC 通信、视觉/扫码联动、本地配方与数据落盘；较高（交付期常驻厂联调）；桌面端开发、C#/C++ 后端、嵌入式转应用 |
| **SCADA / 边缘网关开发** | `L2` | `Go`、`C++`、`C#`、`Rust`、`Node.js/Vue` | 多协议采集引擎（Modbus/S7/OPC UA/104）、边缘规则引擎、断网续传；中等（首套交付出差，稳定后远程运维）；后端工程师、中间件/物联网开发者 |
| **MES / MOM 开发** | `L3` | `Java (Spring Boot)`、`C# (.NET)`、Vue/React、PostgreSQL/Oracle | 工单排程、过站防呆、条码追溯、OEE 报表、ERP/WMS 对接；中低（驻厂调研+远程开发）；**Web 全栈 / Java 后端最快切入赛道** |
| **新能源 EMS 工程师**（储能/微电网） | `L2–L3` | `C++ / Go / Python`（嵌入式 Linux 边缘端）+ Web 监控 | 站级能量管理、防逆流/需量控制/削峰填谷算法、IEC 104 调度对接；中高（电站并网验收期出差）；后端/物联网/算法工程师，薪资与行业景气度高 |
| **充电桩运营平台（CSMS）后端** | `L3–L4` | `Java / Go`、Netty/WebSocket、Kafka、Redis、MySQL/TDengine | OCPP 网关集群、启停鉴权、分时电价清分结算、有序充电调度、OTA；**极低**（几乎纯互联网式办公）；**互联网高并发后端最平滑的转型入口** |

**③ 一条数据在“光储充微电网”里的完整旅程（把 5 个岗位串起来）**

想象一个装有 `500 kWp 光伏 + 1MWh 储能 + 10 台 120kW 直流快充桩` 的工业园区：
1. 正午一辆重卡插枪充电，直流桩主控板通过 **CAN / GB/T 27930** 与车辆 BMS 握手，确认车端允许最大电流 `200 A`；
2. 充电桩通过 **4G/以太网 + OCPP 2.0.1 WebSocket** 向 **充电运营平台（CSMS）** 请求鉴权并开启订单；
3. 充电负荷瞬间拉高 `120 kW`，园区总表功率逼近变压器 `800 kVA` 需量红线；
4. **站级边缘网关 / EMS** 通过 **Modbus TCP / RS-485** 在 `200 ms` 内读到总表功率与光伏实时出力，策略引擎瞬间计算出需要储能放电 `80 kW` 削峰，并通过本地 Modbus/CAN 下发给 PCS；
5. PCS 与 BMS 的电压、温度、SOC、电表读数通过 **MQTT Sparkplug B / IEC 104** 汇聚到 **SCADA 监控大屏与时序库**，同时同步到云端资产运营平台生成峰谷套利收益报表。

**④ 跨界定位建议（避开误区）**

- 如果你是 **Java / Go 互联网后端**，不想天天背着电脑下车间闻机油味：优先瞄准 **充电桩 CSMS 平台、新能源云边协同中台、MES 核心引擎、时序数据平台**，同时把本课的 PLC/Modbus/OPC UA/IEC 104 补齐，你立刻拥有“既懂高并发分布式，又懂现场协议”的稀缺护城河。
- 如果你是 **C# / C++ / Python 开发者**，喜欢软硬结合、亲眼看到代码驱动真实设备运转：优先瞄准 **锂电/半导体/光伏设备上位机、站级储能 EMS、工业边缘网关**，现场工程经验积累 2–3 年后极难被纯 CRUD 程序员替代。

**自查：为什么纯互联网背景的程序员直接去面“储能站级 EMS”或“锂电产线上位机”容易被拒，而补齐哪些具体能力就能翻盘？**
#### 2. 工业 PLC、变频伺服、SCADA 与新能源全景｜一张图读懂智能工厂与光储充微电网的软件岗位地图：核查与边界

容易被拒的核心原因不是不会写业务 CRUD，而是缺乏“确定性与物理现场思维”：

没处理过串口粘包与大小端字节序、不懂 PLC 扫描周期与握手防重入、不知道断网自治和品质位判废、也不了解 LOTO 安全边界。 只要你能拿出一个用真实模拟器跑通的“边缘采集 + 字节序解析 + 心跳/断网续传 +

削峰/防逆流策略状态机”项目，再清晰讲出异常降级与安全闭环，就能在面试中直接拉开身位。

容易被拒的核心原因不是不会写业务 CRUD，而是缺乏“确定性与物理现场思维”：

没处理过串口粘包与大小端字节序、不懂 PLC 扫描周期与握手防重入、不知道断网自治和品质位判废、也不了解 LOTO 安全边界。 只要你能拿出一个用真实模拟器跑通的“边缘采集 + 字节序解析 + 心跳/断网续传 +

削峰/防逆流策略状态机”项目，再清晰讲出异常降级与安全闭环，就能在面试中直接拉开身位。

---

<hr class="ztjh-merge-sep" />

**衔接：程序员的硬件常识补齐：RS-485 串口、工业以太网、CAN 总线与干接点/湿接点信号**

#### 3. 工业 PLC、变频伺服、SCADA 与新能源全景｜一张图读懂智能工厂与光储充微电网的软件岗位地图：核心内容

**一句话：RS-485 串口、工业以太网、CAN 总线与干接点/湿接点信号。**

**① 现场排障的一半时间，实际上花在分清“是代码 Bug 还是线接反了”**

跨界软件工程师不需要自己压线鼻子、算电缆载流量，但你必须听懂电气工程师嘴里的“485 A/B 反了”“没加 120 欧终端电阻”“这是无源干接点”“CAN 波特率不

匹配”。 听懂这四个物理层常识，你就能在 10 分钟内甩掉不属于软件的锅，精准定位真故障。

听懂这四个物理层常识，你就能在 10 分钟内甩掉不属于软件的锅，精准定位真故障。

**② 四大工业现场物理接口速查表**

| 物理介质 / 信号 | 核心电气特性 | 典型速率与距离 | 拓扑与终端要求；程序员最常遇到的坑 |
| :--- | :--- | :--- | :--- |
| **RS-485（两线半双工）** | 差分信号 `A(+)/B(-)`，抗共模干扰强 | `9600–115200 bps`，理论最远 `1200 m`（高速变短） | **手拉手菊花链**，两端各并 `120 Ω` 终端电阻；忌星型乱拉；`A/B` 接反导致全乱码；半双工没等发完就切收丢尾字节；单总线挂超 32 台不加中继 |
| **RS-232** | 单端电平（`±3V ~ ±15V`），全双工 | 常见 `9600–115200 bps`，`≤ 15 m` | 点对点一对一（`TX/RX/GND`）；`TX/RX` 未交叉对接；长距离受变频器干扰大量 CRC 错 |
| **工业以太网** | 抗震动 M12/屏蔽 RJ45、宽温导轨交换机、支持环网自愈（MRP/RSTP） | `100 Mbps / 1 Gbps`，铜缆 `≤ 100 m`，光纤数公里 | 星型或光纤自愈环网；把普通家用百元交换机塞进配电柜，夏天高温死机；环网没开协议导致广播风暴瘫痪 |
| **CAN 总线** | 差分 `CAN_H / CAN_L`，多主非破坏性优先级仲裁 | 常见 `125 / 250 / 500 kbps`（GB/T 27930 固定 `250 kbps`） | 直线总线，两端 `120 Ω` 终端电阻（万用表断电测得 `≈ 60 Ω`）；波特率/采样点配错直接 Bus-Off；忘了共地或屏蔽层单端接地导致频繁错误帧 |

**③ 干接点（Dry Contact）vs 湿接点（Wet Contact），别把 24V 烧进采集卡！**

- **干接点（无源开关）**：就像你家墙上还没通电的纯机械开关，里面只有一对金属触点，**自身不带电压**，只提供“通（闭合）”和“断（断开）”两种状态。典型设备：急停按钮触点、温控开关、断路器辅助触点、继电器输出端（Relay Out）。采集端需要自己提供 `24V DC` 检测电源去感知通断。
- **湿接点（有源信号）**：触点本身**自带电压输出**（常见 `24V DC` 或 `220V AC`），例如 NPN/PNP 光电开关输出端、带源报警信号口。如果电气把 `220V AC` 湿接点直接怼进了 `24V DC` 干接点采集模块，模块瞬间冒烟报废。
#### 4. 工业 PLC、变频伺服、SCADA 与新能源全景｜一张图读懂智能工厂与光储充微电网的软件岗位地图：核查与边界（续1）

- **NPN vs PNP（选型核对常识）**：亚洲日系/国产设备常见 `NPN`（低电平有效，输出拉低到 `0V`），欧系/西门子系常见 `PNP`（高电平有效，输出拉高到 `+24V`）。两者接错时，PLC 的 DI 指示灯死活不亮，软件工程师无论怎么改代码都读不到 `1`。

**④ 现场 3 分钟物理层自证清单（不动强电，用眼睛和工具查）**

1. **看指示灯**：串口服务器/网关的 `TX`（发送）灯闪、`RX`（接收）灯完全不闪 → 90% 是 `485 A/B` 接反、从站地址设错、波特率/校验位（如 `9600-8-N-1` vs `9600-8-E-1`）不一致或从站未通电。
2. **用串口抓包工具看原始 Hex**：发 `01 03 00 00 00 02 C4 0B` 后若收到一串 `FF FE 00 80` 毫无规律的乱码，先查 `A/B` 极性与波特率/停止位，再查屏蔽层和共地（三线 `A/B/GND`）。
3. **查网口与链路**：`ping` 不通 PLC 别急着怀疑协议代码，先查本机网卡是否和 PLC 在同一子网（如 `192.168.0.x/24`）、交换机端口是否被 VLAN 隔离、以及 Windows 防火墙是否拦了端口。

**自查：现场一条 300 米长的 RS-485 总线挂了 10 台电表，用串口调试助手发送标准 Modbus RTU 读命令后，`TX` 闪但 `RX` 有时收到正确报文、有时收到残缺乱码，且越靠近变频器的电表错得越厉害。请列出至少 3 个物理层排查点。**
1. 检查是否使用带屏蔽层的双绞线，且屏蔽层是否做单端可靠接地、是否与变频器动力电缆同槽并行敷设（强电磁干扰）；2. 检查总线拓扑是否为规范菊花链而非星型分支，并在总线最远两端核实是否接入 `120 Ω` 终端匹配电阻（消除信号反射）；3. 检查 RS-485 共地参考（GND/SG）或隔离型 485 转换器，避免长距离地电位差导致共模电压超限引起误码。

---

## 第二部分：PLC 扫描、字节序、握手与采集开发

### 第 4 课 跨界必懂 PLC 扫描周期与看门狗：为什么上位机轮询太快或握手不当会丢信号

#### 1. 跨界必懂 PLC 扫描周期与看门狗：操作顺序与验收点

**一句话：跨界必懂 PLC 扫描周期与看门狗：为什么上位机轮询太快或握手不当会丢信号。**

**① PLC 不是事件回调框架，它是一个永不停歇的“大 `while(1)` 循环”**

- 写惯了 Node.js / Spring Boot / Qt 信号槽的软件工程师，第一次对接 PLC 时最常问：“电气大哥，零件到位的时候你能不能给我的 HTTP 接口发个回调？ ”答案通常是：“不行，PLC 是按扫描周期循环跑的。
- ”理解 **PLC 扫描周期（Scan Cycle）**，就能瞬间明白 80% 的信号丢失与状态闪烁问题。

一个标准 PLC 主循环（OB1）严格按 4 个阶段周而复始地执行，典型单周期耗时 `1 ms ~ 20 ms`：
1. **输入采样（Read Inputs）**：一次性把物理接线端子上的所有 DI/AI 电平锁存进“过程映像输入区（PII）”。注意：在本周期程序跑完前，哪怕外部光电开关瞬间通了又断，PII 里的值也不会变！
2. **用户程序执行（Execute Program）**：按从上到下、从左到右的顺序执行梯形图（LD）或结构化文本（ST），所有读写都操作内存映像区。
3. **输出刷新（Write Outputs）**：程序跑完后，一次性把“过程映像输出区（PIQ）”的值批量刷到物理继电器/晶体管输出端子。
4. **系统维护与通信服务（System & Comms）**：处理 HMI/上位机读写请求、诊断日志，并**喂硬件看门狗（Watchdog）**。

**② 看门狗（Watchdog）与通信负载红线**

- PLC 里有一只铁面无私的硬件定时器叫 **扫描周期看门狗**（典型上限 `150 ms`）。
- 如果某段 ST 代码写了死循环，或者上位机开了 16 个线程以 `10 ms` 间隔持续轰炸读写寄存器，把通信时间片吃满导致单次扫描超过 `150 ms`，PLC 会立刻触发看门狗超时故障（SF 红灯常亮），直接停机（STOP）并切断全部安全输出。

**③ 算例剖析：为什么上位机总是“漏采”PLC 的脉冲信号？**

假设某包装线 PLC 扫描周期 `T_scan = 10 ms`，每当一件产品通过传感器，
PLC 把标志位 `DonePulse` 置 `1` 持续 `3 个扫描周期 = 30 ms` 后自动清零。

而你的上位机轮询周期是 `T_poll = 200 ms`。
- 根据采样定理与时间窗口覆盖分析，一个宽度 `30 ms` 的脉冲落入 `200 ms` 轮询盲区的概率高达 `(200 - 30) / 200 = 85%`！你 10 个产品里会漏掉 8 个。
- **反面修法**：有人把上位机轮询周期硬压到 `10 ms` ， 结果把 PLC 通信 CPU 占满、网口拥塞，其他点位大面积超时。
- **工业正统修法（置位锁存 + 握手清零，或累加计数器）**：
  1. **累加器法（最稳）**：PLC 不给布尔脉冲，而是每过一件产品把无符号 32 位整数 `PartCounter` 自增 `1`（`0 → 4,294,967,295` 回绕）。上位机哪怕 `1 s` 读一次，只需算 `Delta = (NewCount - OldCount) & 0xFFFFFFFF`，哪怕偶尔断网 `5 s` 也绝不丢件。
  2. **握手锁存法**：PLC 把 `ReqFlag` 置 `1` 后**一直保持为 `1`**，直到上位机读完业务数据并回写 `AckFlag = 1`（或把 `AckSeq` 改成等于 `ReqSeq`），PLC 才复位 `ReqFlag`。

**④ 故障排查（症状 → 根因 → 排查 → 防呆）**

- **症状**：西门子 S7-1200 在上位机上线后偶发报 `Cycle time exceeded` 停机，或者气缸动作节拍忽快忽慢。
- **根因**：上位机按“每个变量单独发一条请求”的方式高频轮询，每轮发上百个小包，把 PLC 通信负载推过 50%。
- **排查**：在 TIA Portal 在线诊断中查看 `Cycle Time (Min / Current / Max)` 与通信负载百分比；用 Wireshark 统计每秒发往 PLC 的包数（PPS）。
#### 2. 工业 PLC、变频伺服、SCADA 与新能源全景｜跨界必懂 PLC 扫描周期与看门狗：核查与边界

- **防呆**：所有同周期点位打包进**连续 DB 块或连续寄存器段**一次批量读；上位机单连接串行轮询，PLC 侧通信负载预算不超过 `20%`。

**自查：如果 PLC 端坚持只给你一个维持 50ms 的 `AlarmPulse` 布尔位，而你的上位机轮询间隔是 500ms，不改上位机频率的前提下，你应该怎么向电气工程师提需求变更？**
有两种零丢信号的标准改法：

一是请求电气工程师把瞬时脉冲改为“锁存告警位 + 复位握手位”（上位机读到并记录告警后，再给复位确认，或由现场复位按钮清零）；
二是对于计数类事件，要求 PLC 提供单调递增的事件序列号/计数器（`UINT32`）配合环形事件缓冲区（FIFO），上位机按序列号差值拉取，即使偶发通信抖动也能完整恢复。

---

### 第 5 课 PLC 内存布局与字节序大坑：大小端（Big/Little Endian）、高低字交换（ABCD/CDAB）与 IEEE-754 浮点数解码

#### 1. ABCD/CDAB：常见误判与修正办法

**一句话：PLC 内存布局与字节序大坑。**

**① 跨界第一血案：为什么电表里的 `230.5 V` 被你解析成了 `-1.42 × 10^28`？**

软件工程师进工厂写下的第一版采集程序，90% 都栽在 **字节序（Endianness）** 和 **字序（Word Order）** 上。原因很残酷：

原因很残酷：
- **网络字节序 & 经典西门子/Modbus 规范** 采用 **大端（Big-Endian）**（高字节在低地址）；
- **x86/ARM 工控机 & 现代 Modbus 从站里的 32 位寄存器拼接** 却五花八门，有的厂商把高 16 位放前面（`ABCD`），有的厂商为了适配 x86/单片机 DMA，把低 16 位字放前面、字内仍是大端（`CDAB`），甚至还有 `DCBA`（纯小端）和 `BADC`（字节交换）。

**② 四种工业 32 位字节序全景对照表（以浮点数 `123.45` 为例）**

十进制浮点数 `123.45` 按 **IEEE-754 单精度（32-bit Float）** 编码的 4 个标准

字节为：
- `A = 0x42`，`B = 0xF6`，`C = 0xE6`，`D = 0x66`（十六进制 `0x42F6E666`）。
- 当它被放进 Modbus 两个连续 16 位寄存器 `Reg[0]`、`Reg[1]` 里传输时，4 种厂商变体如下：

| 字节序代号 | 常见称呼 | `Reg[0]` (16-bit) | `Reg[1]` (16-bit)；4 字节序列；典型遇到场景 |
| :--- | :--- | :--- | :--- |
| **`ABCD`** | Big-Endian（大端高字在前） | `0x42F6` | `0xE666`；`42 F6 E6 66`；西门子 S7 DB 块、标准大端仪表、SunSpec 光伏逆变器 |
| **`CDAB`** | Big-Endian Word Swap（低字在前，工业最常见坑） | `0xE666` | `0x42F6`；`E6 66 42 F6`；**Modicon 老 PLC、大量国产电表/温控器/PCS** |
| **`DCBA`** | Little-Endian（纯小端） | `0x66E6` | `0xF642`；`66 E6 F6 42`；部分 x86 软 PLC、倍福 TwinCAT、直接拷贝 C 结构体的单片机 |
| **`BADC`** | Little-Endian Word Swap（字内交换） | `0xF642` | `0x66E6`；`F6 42 66 E6`；少数日系/特殊嵌入式仪表 |

**③ 实战可复用 Python 解码函数 + 西门子 DB 块内存对齐陷阱**

```python
import struct
from typing import Literal

ByteOrder = Literal["ABCD", "CDAB", "DCBA", "BADC"]

def decode_float32_from_regs(reg0: int, reg1: int, order: ByteOrder = "ABCD") -> float:
    """将两个 16 位 Modbus 无符号寄存器按指定 4 字节序解码为 IEEE-754 浮点数"""
    # 每个寄存器先按网络大端拆成高字节、低字节
    b0, b1 = (reg0 >> 8) & 0xFF, reg0 & 0xFF
    b2, b3 = (reg1 >> 8) & 0xFF, reg1 & 0xFF
    mapping = {
        "ABCD": bytes([b0, b1, b2, b3]),
        "CDAB": bytes([b2, b3, b0, b1]),
        "DCBA": bytes([b3, b2, b1, b0]),
        "BADC": bytes([b1, b0, b3, b2]),
    }
    raw = mapping[order]
    return struct.unpack(">f", raw)[0]

# 验证算例：某国产电表读回 Reg[0]=0xE666, Reg[1]=0x42F6
val_wrong = decode_float32_from_regs(0xE666, 0x42F6, "ABCD")  # ≈ -1.0879e+23（错！）
val_right = decode_float32_from_regs(0xE666, 0x42F6, "CDAB")  # ≈ 123.45（正确！）

```

除了字节序，还要警惕 **内存对齐与有符号补码** 两大坑：
1. **有符号整数溢出成“天价电量/功率”**：储能 PCS 充电功率为 `-50.0 kW`（`INT16` 存 `-500`，补码十六进制为 `0xFE0C`）。如果你错按 `UINT16` 解析，它会变成 `65036 × 0.1 = +6503.6 kW`！上位机界面瞬间显示一个 100kW 的小储能发出了 6.5MW 功率，防逆流策略直接疯掉。
2. **西门子非优化 DB 块字节对齐**：在 `DB10` 中，偏移 `0.0` 放一个 `BOOL`（占 1 bit），偏移 `0.1` 放第二个 `BOOL`，下一个 `INT`（2 字节）不会从字节 `1` 开始，而是**强制偶数字节对齐到偏移 `2.0`**；同理 `REAL/DINT` 也要注意与电气核对 TIA Portal 自动生成的 `Offset` 列，绝不要人肉心算结构体大小。

**④ 现场 1 分钟盲测字节序绝招**

- 拿到一份没写字节序的野鸡仪表说明书？
- 找一个现场液晶屏上能直接看到的**非零、非对称小数**（比如电网频率 `50.02 Hz` 或相电压 `231.4 V`），把原始两个寄存器打印成 Hex，放进上面的函数把 `ABCD / CDAB / DCBA / BADC` 四种组合全算一遍，只有一种能精准命中 `231.4`，其余三种通常会炸成 `1e-38` 或 `1e+25` 级别离谱数，一秒定乾坤。

**⑤ 故障排查（症状 → 根因 → 排查 → 防呆）**

- **症状**：某产线把原来的 16 位整型温度传感器换成高精度 32 位浮点型后，上位机大屏偶发显示 `NaN` 或把相邻两个温区的数据读串行了。
- **根因**：旧配置里按 1 个寄存器（2 字节）读步进，换成 `FLOAT32` 后占 2 个连续寄存器（4 字节），既没更新读取长度又没核对起始地址对齐，导致把温区 1 的低 16 位和温区 2 的高 16 位硬拼成了一个非法浮点数。
- **排查**：直接打印原始寄存器数组与原厂点表逐位比对，核实每个 32 位或 64 位字段（如 `DOUBLE` 累计总电量占 4 个寄存器）的起止偏移。
#### 2. 工业 PLC、变频伺服、SCADA 与新能源全景｜PLC 内存布局与字节序大坑：核查与边界

- **防呆**：在点表解析器启动阶段加入静态地址冲突检查，若任意两个测点的字节区间有重叠或越界，直接拒绝启动并高亮报错行号，防止带病上线。

**自查：某光伏逆变器功率寄存器为 16 位有符号整数（缩放系数 `0.1 kW`），现场读到十六进制 `0xFF38`。请问按 `INT16` 解析是多少 kW？如果误按 `UINT16` 解析会变成多少 kW？**
`0xFF38` 作为 16 位有符号补码，最高位为 1 表示负数，补码取反加一为 `0x00C8 = 200`，即 `-200`，乘以缩放系数 `0.1` 得到 `-20.0 kW`（例如夜间待机耗电或反向功率）。若误按无符号 `UINT16`

解析，则为 `65336 × 0.1 = +6533.6 kW`，会严重污染发电统计与控制逻辑。

`0xFF38` 作为 16 位有符号补码，最高位为 1 表示负数，补码取反加一为 `0x00C8 = 200`，即 `-200`，乘以缩放系数 `0.1` 得到 `-20.0 kW`（例如夜间待机耗电或反向功率）。若误按无符号 `UINT16`

解析，则为 `65336 × 0.1 = +6533.6 kW`，会严重污染发电统计与控制逻辑。

---

### 第 6 课 PLC 与上位机/MES 的经典握手协议设计：防重入、心跳包（Heartbeat）、序列号与断网续传状态机

#### 1. Heartbeat：形成机制与判断依据

**一句话：防重入、心跳包（Heartbeat）、序列号与断网续传状态机。**

**① 为什么工业界绝不把“写一个布尔位 `Start=1`”当成业务接口？**

假设一条动力电池模组产线，PLC 扫码枪扫完一个电芯条码，需要请求上位机/MES 校验：“这个电芯在上道工序合格吗？

放行（OK）还是踢到 NG 滑道？
”如果双方草率约定“PLC 把 `Req` 置 1，上位机写 `Result=1`”，上线第一天就会出三大灾难：
1. **重复过站（重入事故）**：上位机处理完 `Req=1`，PLC 还没来得及清零，上位机下一个 `100 ms` 扫描又看到 `Req=1`，同一个电芯被记了 2 次过站记录。
2. **脏读半包（撕裂读）**：PLC 正在把 20 字节条码写入 DB 块，写到第 10 字节时上位机刚好发起读取，读出一半旧条码+一半新条码。
3. **死锁卡线**：上位机在回写 `Result` 前刚好断网，PLC 傻等 30 分钟不放行，整条产线堵死，工人也不知道到底卡在 PLC 还是 MES。

**② 工业级“心跳 + 序列号四步握手（Sequence Handshake）”黄金设计**

把整个交互拆成两个独立区域：

**PLC → PC 只读区（PLC 写，PC 只读）** 与 **PC → PLC 只写区（PC 写，PLC 只读）**。 **严禁双方共同修改同一个寄存器（避免竞态覆盖）！**

**严禁双方共同修改同一个寄存器（避免竞态覆盖）！**

| 区域与字段 | 类型 | 谁写 / 谁读 | 作用与铁律 |
| :--- | :--- | :--- | :--- |
| `PLC_Heartbeat` | `UINT16` | PLC 写 / PC 读 | PLC 每 `1 s` 自增 `1`（`1..65535` 跳过 `0`），PC 连续 `5 s` 见其不变判定 PLC 离线 |
| `PC_Heartbeat` | `UINT16` | PC 写 / PLC 读 | PC 每 `1 s` 自增 `1`（或回显 `PLC_Heartbeat`），PLC 连续 `5 s` 见其不变判定上位机离线并声光报警 |
| `PLC_ReqSeq` | `UINT16` | PLC 写 / PC 读 | **请求序列号**：PLC 必须先填完条码与工艺参数，**最后一步再把 `PLC_ReqSeq` 加 1**（彻底杜绝撕裂读） |
| `PLC_Barcode` | `String[32]` | PLC 写 / PC 读 | 业务负载数据（条码、重量、电压、内阻等） |
| `PC_AckSeq` | `UINT16` | PC 写 / PLC 读 | **应答序列号**：PC 算完结果先写 `PC_Result`，**最后一步把 `PC_AckSeq = PLC_ReqSeq`** |
| `PC_Result` | `UINT16` | PC 写 / PLC 读 | `0=未就绪`，`1=OK放行`，`2=NG剔除`，`3=系统异常/重扫` |

**③ 完整四步状态机与超时自愈流程**

1. **IDLE（空闲态）**：初始满足 `PLC_ReqSeq == PC_AckSeq`。上位机只监控，不触发业务。
2. **REQ_PENDING（请求就绪）**：电芯到位 → PLC 先写完 `PLC_Barcode` 和测量值，延迟 `1` 个扫描周期（确保内存可见）再执行 `PLC_ReqSeq := PLC_ReqSeq + 1`（回绕时跳过 `0`）。
3. **PROCESSING（上位机处理）**：上位机轮询发现 `PLC_ReqSeq != PC_AckSeq`，**先做本地幂等查重（用 `StationID + PLC_ReqSeq + Barcode` 做幂等键）**，调用 MES 接口完成过站校验。
4. **ACK_COMMIT（结果提交）**：上位机先写入 `PC_Result`（1=OK / 2=NG），确认写入成功后**再单独写入 `PC_AckSeq = PLC_ReqSeq`**。PLC 发现 `PC_AckSeq == PLC_ReqSeq` 立即读取 `PC_Result` 执行放行或剔除，回归 IDLE。
5. **断网续传与超时兜底**：若 PLC 发出请求后 `T_timeout = 3 s` 内未等到 `PC_AckSeq == PLC_ReqSeq`，PLC 不会无限死锁，而是触发“MES 响应超时”黄灯告警；若业务允许离线缓存（如纯数采上传工站），上位机把数据落入本地 SQLite/RocksDB WAL 队列，先回放行信号，待外网恢复后按原时间戳顺序续传 MES！

**④ 为什么“先写负载，最后写 Seq”能根治撕裂读？**

#### 2. 工业 PLC、变频伺服、SCADA 与新能源全景｜PLC 与上位机/MES 的经典握手协议设计：核查与边界

- 因为 Modbus TCP / S7 协议多帧传输或 PLC 异步扫描之间没有跨字段 ACID 事务。 把 `Seq` 作为**内存屏障（Commit Flag）**：接收方只有看到 `Seq` 变化才去消费负载，发送方永远在所有负载字节落稳之后才递交 `Seq`。 这个思想和数据库 WAL 提交记录、无锁环形队列的写指针推进一模一样。

**自查：如果因为工厂突然断电重启，上位机重新连接 PLC 时发现 `PLC_ReqSeq = 42` 而上位机内存刚启动 `last_seq = 0`，此时上位机直接把 42 当新请求处理会导致什么问题？应该怎么初始化？**
会导致把停电前已经处理过一次的老电芯（序号 42）又重复上报 MES 一次！
正确做法是：上位机重启首次连上 PLC 时，先同时读取 `PLC_ReqSeq` 和 `PC_AckSeq`。
如果两者相等（如都是 `42`），说明该笔事务已闭环，直接同步本地状态进入 IDLE；

如果不等（如 `PLC_ReqSeq = 42, PC_AckSeq = 41`），
先查本地持久化幂等表看序号 `42` 是否已处理，已处理则直接补回原结果与 `PC_AckSeq = 42`，未处理再走正常流程。

---

### 第 7 课 实战编程一：用 Python / C# 编写稳健的工业 Modbus TCP 采集与心跳监控客户端（含超时重试与异常降级）

#### 1. 含超时重试与异常降级：操作顺序与验收点

**一句话：实战编程一：用 Python / C# 编写稳健的工业 Modbus。**

**① 教科书 Demo 和工业现场代码的鸿沟在哪里？**

- 网上搜到的 Modbus 教程通常只有 10 行：`client.connect(); res = client.read_holding_registers(0, 10); print(res.registers)`。 把这种代码扔进 7×24 运行的工厂或储能站，撑不过 2 小时就会死于以下 4 种常见事故：
1. **半开 TCP 僵尸连接**：交换机拔插网线后，Socket 没收到 FIN 包，死等默认 60 秒操作系统超时；
2. **无退避死循环重连**：PLC 断电维护时，代码每秒狂打 1000 次 `connect()` 把工控机句柄和磁盘日志瞬间写爆；
3. **异常吞没冒充好值**：读失败返回 `None` 后外层代码取了默认值 `0`，把电表电压 `230 V` 存成 `0 V` 触发全站停电误报；
4. **心跳未联动与写指令无护栏**：通信断了还继续按旧数据执行控制，或误写越界功率值。

**② 生产级 Python 工业 Modbus TCP 采集与心跳客户端骨架（含品质位 + 指数退避 + 写保护）**

```python
import logging
import struct
import time
from dataclasses import dataclass
from enum import IntEnum
from typing import Optional
from pymodbus.client import ModbusTcpClient
from pymodbus.exceptions import ModbusException

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

class Quality(IntEnum):
    GOOD = 192
    BAD_COMM_FAIL = 0
    BAD_STALE = 64

@dataclass
class TelemetryPoint:
    tag: str
    value: Optional[float]
    quality: Quality
    ts_ms: int

class RobustModbusPoller:
    def __init__(self, host: str, port: int = 502, unit_id: int = 1, allow_write: bool = False):
        self.host = host
        self.port = port
        self.unit_id = unit_id
        self.allow_write = allow_write  # 遵循“只读优先”安全开关
        self.client = ModbusTcpClient(host=host, port=port, timeout=1.5, retries=1)
        self._fail_count = 0
        self._backoff_sec = 1.0
        self._last_plc_hb: Optional[int] = None
        self._hb_stale_since: float = time.monotonic()
        self._pc_hb: int = 1

    def _ensure_connected(self) -> bool:
        if self.client.connected:
            return True
        if self.client.connect():
            logging.info("Connected to PLC %s:%d", self.host, self.port)
            self._fail_count = 0
            self._backoff_sec = 1.0
            return True
        return False

    @staticmethod
    def decode_cdab_float(reg0: int, reg1: int) -> float:
        raw = struct.pack(">HH", reg1, reg0)  # CDAB: 低字在前转标准大端
        return struct.unpack(">f", raw)[0]

    def poll_once(self) -> dict[str, TelemetryPoint]:
        now_ms = int(time.time() * 1000)
        if not self._ensure_connected():
            return self._mark_all_bad(now_ms, "TCP connect failed")

        try:
            # 批量一次读取 10 个连续保持寄存器（减少 PLC 通信负载）
            rr = self.client.read_holding_registers(address=0, count=10, slave=self.unit_id)
            if rr.isError():
                raise ModbusException(f"Modbus error frame: {rr}")

            regs = rr.registers
            plc_hb = regs[0]
            voltage_v = regs[1] * 0.1
            # INT16 有符号功率（支持正负充放电）
            raw_power = struct.unpack(">h", struct.pack(">H", regs[2]))[0]
            power_kw = raw_power * 0.1
            energy_kwh = self.decode_cdab_float(regs[4], regs[5])

            # 校验 PLC 心跳是否卡死（区分“TCP活着但PLC处于STOP态”）
            if plc_hb != self._last_plc_hb:
                self._last_plc_hb = plc_hb
                self._hb_stale_since = time.monotonic()
            hb_ok = (time.monotonic() - self._hb_stale_since) < 5.0
            q = Quality.GOOD if hb_ok else Quality.BAD_STALE

            # 仅在显式授权写权限时回写上位机心跳
            if self.allow_write:
                self._pc_hb = 1 if self._pc_hb >= 65535 else self._pc_hb + 1
                self.client.write_register(address=100, value=self._pc_hb, slave=self.unit_id)

            self._fail_count = 0
            return {
                "PLC.Heartbeat": TelemetryPoint("PLC.Heartbeat", float(plc_hb), q, now_ms),
                "Meter.VoltageV": TelemetryPoint("Meter.VoltageV", round(voltage_v, 2), q, now_ms),
                "PCS.ActivePowerKW": TelemetryPoint("PCS.ActivePowerKW", round(power_kw, 2), q, now_ms),
                "Meter.TotalEnergyKWh": TelemetryPoint("Meter.TotalEnergyKWh", round(energy_kwh, 3), q, now_ms),
            }
        except Exception as exc:
            self._fail_count += 1
            logging.warning("Poll error (%d): %s", self._fail_count, exc)
            if self._fail_count >= 3:
                self.client.close()  # 主动断开僵死半开连接，强制重连
            return self._mark_all_bad(now_ms, str(exc))

    def safe_write_power_kw(self, target_kw: float, min_kw: float = -100.0, max_kw: float = 100.0) -> bool:
        """带只读开关、上下限夹紧与回读核验的安全写指令"""
        if not self.allow_write:
            logging.error("BLOCKED write: client is in READ-ONLY mode")
            return False
        if not (min_kw <= target_kw <= max_kw):
            logging.error("BLOCKED write: %.2f kW out of safe bounds [%.1f, %.1f]", target_kw, min_kw, max_kw)
            return False
        scaled = int(round(target_kw * 10))
        reg_u16 = struct.unpack(">H", struct.pack(">h", scaled))[0]
        wr = self.client.write_register(address=101, value=reg_u16, slave=self.unit_id)
        return not wr.isError()

    def _mark_all_bad(self, ts_ms: int, reason: str) -> dict[str, TelemetryPoint]:
        logging.debug("Degraded to BAD_COMM_FAIL: %s", reason)
        return {
            tag: TelemetryPoint(tag, None, Quality.BAD_COMM_FAIL, ts_ms)
            for tag in ("PLC.Heartbeat", "Meter.VoltageV", "PCS.ActivePowerKW", "Meter.TotalEnergyKWh")
        }

    def run_forever(self, interval_sec: float = 1.0) -> None:
        while True:
            t0 = time.monotonic()
            snapshot = self.poll_once()
            if snapshot["PLC.Heartbeat"].quality == Quality.BAD_COMM_FAIL:
                # 指数退避，防止离线风暴（1s -> 2s -> 4s -> 最大 15s）
                time.sleep(self._backoff_sec)
                self._backoff_sec = min(self._backoff_sec * 2.0, 15.0)
                continue
            elapsed = time.monotonic() - t0
            time.sleep(max(0.05, interval_sec - elapsed))

```

**③ C# (.NET 8) 工业上位机等价核心实践要点**

如果你做的是 Windows 工业上位机（C# WPF / WinForms + `NModbus` 或

`TouchSocket`），上述逻辑只需把握 4 个等价工程习惯：
- 用 `PeriodicTimer` 搭配 `CancellationToken` 取代 `System.Timers.Timer`（防止上一次采集还没返回、下一次定时回调又重入导致串口/Socket 并发打架）；
- 所有 I/O 操作严格传 `ReadTimeout = 1500` 与 `WriteTimeout = 1500`，并用 `SemaphoreSlim(1, 1)` 保证单设备同一时刻只有一个在飞请求；
- **UI 刷新与采集线程解耦**：采集线程把最新 `TelemetrySnapshot` 写入无锁或低频合并的 `Channel<T>`，WPF 界面以 `4–5 Hz` 节流刷新，防止高频 `PropertyChanged` 把 UI 线程卡死；
#### 2. 工业 PLC、变频伺服、SCADA 与新能源全景｜实战编程一：核查与边界

- **写指令独立审计**：把操作员账号、源值、目标值、设备返回码写入本地 SQLite 审计表，事故复盘有据可查。

**④ 工业采集客户端的 5 项上线前自测清单**

在你把这套 Python 或 C# 客户端交到现场联调之前，请务必对照以下 5 项在本地逐一过关：
1. **断线拔网线测试**：运行过程中拔掉网线静置 3 分钟再插回，确认程序既不崩溃抛未捕获异常，也不出现日志持续刷屏，插回后 15 秒内自动恢复 `GOOD` 品质位；
2. **只读保护测试**：在 `allow_write = False` 状态下故意调用写接口，确认被 100% 拦截且没有任何写功能码数据包发到网卡上；
3. **负值与越界测试**：分别传入 `-50.5 kW`、`+100.0 kW` 与超限值 `+150.0 kW`，确认负功率补码编码正确且超限值在发包前被拒绝；
4. **单通道独占测试**：同时发起 10 个并发读/写调用，确认经过互斥锁串行化后无 Transaction ID 错乱串包；
5. **长稳资源压测**：连接模拟器以 `500 ms` 周期持续运行 12 小时，监控内存占用（RSS）和 TCP 连接数保持水平直线无泄漏。

**自查：在上面 Python 代码里，为什么已经成功读回了 `regs`（TCP 和 Modbus 都没报错），还要专门检查 `plc_hb` 是否在 5 秒内变化，否则把品质位降级为 `BAD_STALE`？**
因为很多 PLC 在进入 `STOP` 停机态，或者经过中间网关/协议转换器缓存时，底层的 Modbus TCP 服务进程依然活着并能正常返回寄存器里的“最后静态值”。
如果不校验由 PLC 用户程序（OB1）自增的心跳计数器，上位机就会把早已停机冻结的历史数据误当成实时正常数据，导致控制策略与大屏监控双双失明。

---

## 第三部分：OPC UA、边缘网关、Sparkplug B 与时序库

### 第 8 课 OPC UA 工业统一架构入门：节点地址空间、订阅发布（Pub/Sub）、证书鉴权与替代传统 DCOM 的原因

#### 1. Pub/Sub：操作顺序与验收点

**一句话：OPC UA 工业统一架构入门。**

**① 为什么老工程师一提 OPC DA / DCOM 就血压升高？**

- 在 2010 年代以前，工厂上位机跨品牌读 PLC 主要靠 **OPC DA（Classic）**，它底层绑死了微软的 **Windows COM/DCOM**。 只要跨机器通信，运维就得在两台 Windows 上折腾半天用户组权限、防火墙随机高端口（`1024–65535` 全部放行，安全重大风险）、且完全跑不了 Linux 容器！

为了彻底终结这种折磨，OPC 基金会推出了跨平台、面向对象、原生安全的 **OPC UA（IEC 62541）**，它已经内置在西门子 S7-1500、倍福 TwinCAT、汇川、施耐德等新一代 PLC 中，也是工业 4.0 的北向事实标准。

**② OPC UA 核心四件套（跨界软件工程师的快速映射）**

| OPC UA 概念 | 互联网软件类比 | 工程落地关键点 |
| :--- | :--- | :--- |
| **地址空间（AddressSpace）与 NodeId** | 面向对象的图数据库 / REST（按资源路径操作的常见接口风格） 资源树 | 不再猜 `40001` 偏移！直接按语义节点访问，如 `ns=3;s="DB_Line1"."MotorSpeed"`，自带单位、工程量限值与数据类型 |
| **订阅发布（Subscription & MonitoredItem）** | WebSocket 推送 + 服务端变更过滤 | 客户端只需告诉 PLC“每 `500 ms` 采样一次，变化超过死区 `0.5` 再打包推给我”，大幅降低轮询网络开销 |
| **安全通道（SecurityPolicy + X.509 证书）** | 双向 mTLS + RBAC（基于角色的权限控制） 权限 | 默认端口 `4840`，支持 `Basic256Sha256` + `SignAndEncrypt`，双方互信证书后才能建连（彻底告别明文 Modbus） |
| **Pub/Sub（OPC UA Part 14）** | 基于 UDP/TSN 或 MQTT 的发布订阅 | 适合一对多广播（1 台 PLC 数据同时喂给 10 个边缘分析节点，不增加 PLC TCP 会话数） |

**③ Python `asyncua` 订阅模式核心代码（对比盲目轮询的代差）**

```python
import asyncio
from asyncua import Client, ua

class SubHandler:
    def datachange_notification(self, node, val, data):
        # OPC UA 原生携带 SourceTimestamp 与 StatusCode（品质位）
        dv = data.monitored_item.Value
        status = dv.StatusCode.name
        ts = dv.SourceTimestamp
        print(f"[{ts}] {node} = {val} (status={status})")

async def main():
    url = "opc.tcp://192.168.10.20:4840"
    client = Client(url=url, timeout=4.0)
    # 生产环境务必启用加密证书，避免 SecurityPolicy=None 裸奔
    await client.set_security_string(
        "Basic256Sha256,SignAndEncrypt,client_cert.der,client_key.pem"
    )
    async with client:
        node_temp = client.get_node('ns=3;s="DB_Oven"."Zone1Temp"')
        sub = await client.create_subscription(period=500, handler=SubHandler())
        # 设置绝对死区 0.2℃，温度波动小于 0.2℃ 时服务端不推送，省带宽
        flt = ua.DataChangeFilter(
            Trigger=ua.DataChangeTrigger.StatusValue,
            DeadbandType=ua.DeadbandType.Absolute,
            DeadbandValue=0.2,
        )
        await sub.subscribe_data_change(node_temp, data_change_filter=flt)
        await asyncio.sleep(60)

# asyncio.run(main())

```

**④ 故障排查（症状 → 根因 → 排查 → 防呆）**

- **症状**：现场用 UaExpert 或自研程序连西门子 S7-1500 OPC UA，报 `BadSecurityChecksFailed` 或 `BadCertificateUntrusted`。
- **根因**：① 客户端自签证书未被 PLC/服务端加入“信任列表（Trusted Certificates）”；② 工控机与 PLC 系统时间相差超过证书有效期范围（例如新装 PLC 内部时钟停在 1970 年或 2012 年！）。
- **排查**：核对两端时钟（先做 NTP 对时）；在服务端 `Rejected` 证书文件夹把客户端证书移入 `Trusted` 目录；检查证书里的 `ApplicationURI` 与客户端配置是否完全一致。
#### 2. 工业 PLC、变频伺服、SCADA 与新能源全景｜OPC UA 工业统一架构入门：核查与边界

- **防呆**：建立厂内私有 CA 签发设备/上位机证书，上线清单把“NTP 时间同步 + 证书到期日巡检”列为必检项。

**⑤ 性能调优实战：订阅节点破万时怎么不把 PLC 的 OPC UA Server 拖垮？**

很多工程师刚从 Modbus 转到 OPC UA 时，觉得“订阅很省资源”，
于是把 PLC 里 8,000 个变量全设为 `SamplingInterval = 100 ms` 一股脑注册进订阅。
结果西门子 S7-1500 CPU 负载瞬间飙到 90%！记住三条工业级调优口诀：
1. **按业务冷热拆订阅组**：安全联锁与关键功率放 `250–500 ms` 快订阅组，环境温度与累计电量放 `2–5 s` 慢订阅组，版本与配置参数改为启动时按需读取一次；
2. **善用死区过滤与结构体打包**：对模拟量设置合理绝对死区（如 `0.2℃` 或 `0.5 kW`）或百分比死区；对于上百个同节拍工站参数，在 PLC 侧封装为自定义 `UDT` 结构体节点一次性整体读取，通信开销可直降 80%；
3. **会话重建自愈**：网络闪断超过 `SessionTimeout` 后，旧 `SubscriptionId` 会在服务端失效，客户端重连后必须自动重新创建订阅并重注册全部 `MonitoredItem`，绝不能只重连 TCP 了事。

**自查：既然 OPC UA 这么好用，为什么光伏逆变器、智能电表和多轴伺服里依然大量使用 Modbus 和 EtherCAT，没有被 OPC UA 一统天下？**
两头受限：

往底层（L0/L1 硬实时运动控制）看，常规基于 TCP 的 OPC UA 达不到 EtherCAT/PROFINET 亚毫秒级确定性抖动要求；
往廉价仪表（如 200 元一只的 485 智能电表）看，MCU 只有几十 KB RAM，根本跑不动 X.509 加密与 OPC UA 复杂节点树，
只能跑极简 Modbus RTU。

因此现代工业采用的是“底层 Modbus/PROFINET/EtherCAT + 汇聚层边缘网关转 OPC UA”的

黄金分层架构。

---

### 第 9 课 工业边缘网关（Edge Gateway）设计：多协议驱动解耦、点表配置化、断网缓存（Store-and-Forward）与变化上送（RBE）

#### 1. RBE：核心要点与使用条件

**一句话：工业边缘网关（Edge Gateway）设计。**

**① 工业边缘网关：软件工程师把混乱现场变成整洁数据流的“转接头”**

- 走进一家真实工厂或工商业光储电站，你会同时面对：16 台 Modbus RTU 逆变器、4 台 S7-1500 PLC、2 套 CAN 接口 BMS、1 台 IEC 104 远动主机。 如果把这些驱动全部写死在业务代码里，每换一个品牌电表就得重新发版。
- 优秀的工业软件架构核心，就是在 L2 层建立 **配置驱动的工业边缘网关（Edge Gateway）**（开源生态参考 NeuronEX / EdgeX Foundry / Apache PLC4X，或自研 Go/C++/Rust 轻量网关）。

**② 边缘网关四层解耦架构**

1. **南向驱动插件层（Southbound Drivers）**：Modbus RTU/TCP、S7、OPC UA、CAN、IEC 104、DL/T 645 各自实现统一接口 `Connect() / ReadGroup() / WriteTag() / Health()`，把设备差异彻底隔离在插件内部。
2. **统一数据总线与点表映射层（Tag Engine）**：通过 YAML/JSON 点表把“寄存器 `40012`、类型 `INT32`、字节序 `CDAB`、系数 `0.01`、偏移 `0`、死区 `0.5`”动态映射成标准内部四元组 `(Tag, Value, Quality, Timestamp)`。换厂家电表时**零代码修改，只换一份点表模板！**
3. **本地规则与断网缓存层（Store-and-Forward）**：外网（4G/光纤）中断时，北向发送器自动把数据按时间片批量压缩写入本地嵌入式 WAL 存储（SQLite WAL / BadgerDB / RocksDB），支持设置最大磁盘配额（如 `2 GB` 环形覆盖，绝不撑爆闪存）；网络恢复后按低优先级限速补传（同时不阻塞最新实时数据优先上报）。
4. **北向输出适配层（Northbound Apps）**：将清洗后的数据以 MQTT Sparkplug B、OPC UA Server、HTTP/gRPC 或时序库直写的方式发往 SCADA / MES / 云平台。

**③ 配置化点表 + 变化上送（RBE, Report by Exception）实操样例**

```yaml
device: "INV_01"
protocol: "modbus_tcp"
endpoint: "192.168.10.31:502"
unit_id: 1
poll_groups:
  - name: "fast_telemetry"
    interval_ms: 1000
    tags:
      - name: "INV01.AcPowerKW"
        addr: 40010          # 驱动层按 device.base_offset=40001 自动减 1
        dtype: "int32"
        byte_order: "CDAB"
        scale: 0.001
        rbe_deadband: 0.5    # 变化 >= 0.5 kW 才立即上送
        heartbeat_sec: 60    # 即使没变化，每 60s 强制上送一次证明存活
      - name: "INV01.FaultCode"
        addr: 40020
        dtype: "uint16"
        rbe_deadband: 0      # 状态/故障字零死区：只要变 1 bit 立即上送

```

**④ 带宽节省手算算例（全量定时上报 vs RBE 变化上送）**

假设某园区有 `5,000` 个测点，每秒全量 JSON 上报（平均每点 `80 B`）：
- **全量流量**：`5,000 × 80 B = 400 KB/s ≈ 3.2 Mbps`，一个月 4G 物联网卡流量高达 **`1,036 GB/月`**，不仅流量费天价，还会打爆云端 Broker。
- 开启 **RBE（死区过滤 + 60s 心跳强制刷新）+ Protobuf 二进制压缩** 后，通常 90% 以上的温度/状态点在 1 秒内无超死区变化，且 Protobuf 体积压缩至 JSON 的 `1/4`：平均有效上行降至约 `10–15 KB/s`，月流量骤降到 **`26–39 GB/月`**（下降 **96%+**），而且故障变位依然毫秒级直达。

**⑤ 故障排查（症状 → 根因 → 排查 → 防呆）**

- **症状**：边缘网关上线后，某路逆变器数据偶尔 5 分钟才更新一次，大屏误以为设备卡死了，但现场看逆变器一切正常。
- **根因**：点表里给功率点配置了过大的 `rbe_deadband = 20 kW` 且忘记配 `heartbeat_sec` 强制刷新周期！阴天光伏出力长时间在 `15–25 kW` 小幅波动，始终没冲破 `20 kW` 死区，网关一声不吭，上层超时检测就把它判死离线了。
- **排查**：核对 RBE 死区配置是否超过设备额定值的 `0.5%–1%`，以及是否启用了全量兜底心跳（通常 `30–60 s`）。
#### 2. 工业 PLC、变频伺服、SCADA 与新能源全景｜工业边缘网关：核查与边界

- **防呆**：在网关配置校验器里强制规定，凡开启 `rbe_deadband > 0` 的测点，必须同时显式配置 `heartbeat_sec`（且严格小于上层平台的离线判定阈值的一半），同时对所有开关量/故障码强制锁死 `rbe_deadband = 0`。

**自查：为什么断网恢复后，边缘网关的 Store-and-Forward 补传模块必须做“实时流高优先级 + 历史补传限速”双通道设计，而不是把断网 6 小时积压的 200 万条记录一口气全速冲向云端？**
如果恢复瞬间把 200 万条历史缓存全速灌向云端，一方面会占满现场 4G 上行带宽和 MQTT Broker 消费队列，
导致此刻正在发生的最新实时告警被堵在历史数据后面延迟几十分钟才弹出（引发“实时失明”）；另一方面可能触发云端时序库写入限流或 OOM 雪崩。
正确设计是双队列：

最新实时数据走高优先级通道优先送达，历史断点数据在后台以受控速率（如 `500–2000 pts/s`）按时间窗平滑回补。

---

### 第 10 课 MQTT Sparkplug B 在工业物联网（IIoT）中的落地：出生/遗嘱报文（NBIRTH/NDEATH）解决设备在线状态难题

#### 1. NBIRTH/NDEATH：概念来路与适用边界

**一句话：出生/遗嘱报文（NBIRTH/NDEATH）解决设备在线状态难题。**

**① 为什么直接用裸 MQTT 做工业项目，后期一定会演变成“JSON 地狱”？**

- 几乎所有物联网跨界开发者都会用 MQTT，但裸 MQTT 规范只管传输字节流，**不管 Topic 命名、不管 Payload 格式、也不管设备上下线后点位状态一致性**。
- 于是车间 A 的外包写了 `/factory/line1/plc1` 发自定义 JSON，光伏场站 B 的外包写了 `pv/inv/data` 发逗号分隔字符串，最致命的是：**边缘网关突然断电后，云端 SCADA 上那 500 个点位依然停留在断电前的数值上，谁也不知道它早就死了！**

**Eclipse Sparkplug B** 就是建立在标准 MQTT 3.1.1/5.0 之上的工业开源规范，它只用三招就彻底解决了工业 IIoT 的难点：
1. **统一 Topic 命名空间**：`spBv1.0/<group_id>/<message_type>/<edge_node_id>[/<device_id>]`，全厂任何新设备接入，平台无需人工配规则即可自动发现。
2. **统一 Protobuf 二进制载荷 + 别名（Alias）压缩**：第一次上线（BIRTH）把点位名和短整数 `alias` 绑定，后续数据（DATA）只发 `alias + value + timestamp`，带宽再降 70%。
3. **带状态的生命周期机制（NBIRTH / NDEATH / DBIRTH / DDEATH）**：这是 Sparkplug B 最核心的灵魂。

**② Sparkplug B 完整状态机与“死后自动标废”原理**

| 报文类型 | 全称与触发时机 | 谁发 / 发什么 | 解决什么工业核心难点 |
| :--- | :--- | :--- | :--- |
| **`NBIRTH`** | Node Birth（网关上线出生证） | 网关连上 Broker 后立即发送，包含自身所有指标、版本号与 `bdSeq`（出生序列号） | 让上游 SCADA/EMS 自动发现网关和所有测点元数据（零手工建点） |
| **`DBIRTH`** | Device Birth（子设备上线） | 网关确认下方 1# PLC / 1# PCS 通信正常时发出，列出该设备全部点位和初始值 | 区分“网关活着但某台 PLC 掉线” |
| **`NDATA` / `DDATA`** | 变化数据（RBE） | 仅发送发生超死区变化的点位（`alias + value + source_ts`） | 极低流量下维持高频实时刷新 |
| **`DDEATH`** | Device Death（子设备离线） | 网关检测到某台逆变器连续超时后主动发出 | SCADA 瞬间把该逆变器全部点位品质位切为 `BAD_COMM_FAIL` 变灰告警 |
| **`NDEATH`** | Node Death（网关遗嘱报文） | **提前注册在 MQTT Connect 的 LWT（Last Will and Testament）里**！一旦网关断电/拔网线，Broker 检测到 KeepAlive 超时自动代发 `NDEATH` | **根治“僵尸数值”！**Broker 代发遗嘱后，上层所有订阅者秒级将该网关下全部设备置为离线 |
| **`NCMD` / `DCMD`** | 下行控制命令 | 主应用（Primary Host）下发给网关或子设备的控制指令或 `Rebirth` 请求 | 支持双向受控写操作（须叠加权限与本地安全互锁） |

**③ `bdSeq` 防乱序与“重连重播（Rebirth）”实战细节**

- 现场 4G 网络闪断时，旧连接的 `NDEATH` 有时比新连接的 `NBIRTH` 晚到 500 毫秒！ 如果平台盲目按到达顺序处理，就会把刚刚重连成功的新网关误判为离线！
- Sparkplug B 用单调递增的 **`bdSeq`（0–255）** 优雅破解：网关建立新 TCP 连接前，把同一个 `bdSeq = 17` 同时写进本次连接的 `LWT(NDEATH)` 和紧接着发的 `NBIRTH`。

如果平台已经收到 `bdSeq = 18` 的新 `NBIRTH`，随后才迟到一条 `bdSeq = 17` 的旧 `NDEATH`，直接丢弃忽略。

**④ 工业 MQTT Broker 选型与主应用状态（STATE）协同**

- 落地 Sparkplug B 时，边缘端和云端常配合 **EMQX / Mosquitto / HiveMQ** 作为消息代理，必须开启 TLS 1.2/1.3 加密传输和客户端证书鉴权（每台边缘网关独立凭证，严禁全厂几百台网关共用一个账号密码！）。
#### 2. 工业 PLC、变频伺服、SCADA 与新能源全景｜MQTT Sparkplug B 在工业物联网：核查与边界

- 此外，Sparkplug B 规范还定义了主应用状态主题 `spBv1.0/STATE/<host_id>`：当云端 SCADA/EMS 主消费程序重启或失联时，Broker 通过主应用的 LWT 通知所有边缘网关，边缘网关立刻知道“云端消费端挂了”，自动把数据切入本地 Store-and-Forward 缓存队列，等收到主应用重新上线的 `ONLINE` 通知后再主动发送一份新的 `NBIRTH/DBIRTH` 完成全量元数据同步，真正做到双向状态严丝合缝。

**自查：如果某车间边缘网关通过 MQTT Sparkplug B 连着云端，某天 3 号配电柜的 RS-485 线被叉车刮断了，但边缘网关本身网线和电源都正常。此时网关应该发出 `NDEATH` 还是 `DDEATH`？为什么？**
应该仅发出针对 3 号配电柜子设备的 `DDEATH`（Device Death），绝不能发 `NDEATH` 或断开 MQTT 连接。
因为边缘网关自身及其他 15 个配电柜依然在线正常工作；
发 `DDEATH` 可以精准通知 SCADA 仅将 3 号柜的所有点位品质位降级为 `BAD` 并弹出通信断线告警

，而其余设备数据流完全不受影响。

---

### 第 11 课 工业时序数据库（InfluxDB / TDengine / TimescaleDB）选型：十万点位每秒写入、降采样与压缩策略

#### 1. 十万点位每秒写入、降采样与压缩策略：核心要点与使用条件

**一句话：十万点位每秒写入、降采样与压缩策略。**

**① 别再把每 100 毫秒采集一次的 PLC/BMS 数据硬塞进 MySQL 了！**

- 许多转行软件工程师接手新能源或工厂数采项目时，习惯性在 MySQL 里建一张 `telemetry_log(id, device_id, tag, val, created_at)`。
- **我们来算一笔残酷的账**：一座 100MWh 储能电站约有 `40,000` 个电池单体电压/温度、PCS、空调、电表测点，按平均 `1 s` 采集一次，每天就是 **`34.56 亿行`**！

MySQL B+ 树索引不出 3 天就会因为随机页分裂和磁盘 IO 爆炸彻底写死，查一条 7 天温度曲线直接超时崩溃。 工业海量大并发写入必须上 **时序数据库（TSDB / Historian）**。

工业海量大并发写入必须上 **时序数据库（TSDB / Historian）**。

**② 工业与新能源三大主流时序库选型对照表**

| 数据库 | 核心底层架构 | 写入吞吐与压缩比 | 生态与 SQL 友好度；最适配的跨界场景 |
| :--- | :--- | :--- | :--- |
| **TDengine** | **“一个设备一张表” + 超级表（STable）** + 列式存储 + Delta/Gorilla 压缩 | 单节点轻松 `10万–50万` 点/秒，压缩比常达 `10:1 ~ 20:1` | 标准 SQL 扩展（`INTERVAL` 滑动窗口、插值），国产工业/新能源生态极强；**新能源光伏/储能场站、充电桩大数据、国产边缘工控机** |
| **TimescaleDB** | 基于 PostgreSQL 的 Hypertable（时间分区块） + 列压缩 | 写入略低于纯专用 TSDB，但支持完整关系型 `JOIN` 与事务 | **100% PostgreSQL 生态**（业务元数据、工单与时序同库关联极爽）；**MES 追溯系统、中小规模工厂 SCADA（需关联工单/批次查曲线）** |
| **InfluxDB (v2/v3)** | TSM/Apache Arrow + Parquet 列存 | 高吞吐、成熟轻量 | Grafana 天生绝配（v3 全面拥抱 SQL + InfluxQL）；边缘轻量监控、DevOps + IIoT 混合监控体系 |

**③ 工程建模与存储容量手算算例（TDengine 超级表实战）**

在新能源储能项目中，不要把所有电池簇混成一张大宽表而不区分设备！

在 TDengine 中按设备建子表，利用“同设备时间严格递增 + 列式连续块”吃满压缩红利：

```sql
-- 1. 创建储能电池簇超级表（动态采集列 + 静态设备标签 TAGS）
CREATE STABLE IF NOT EXISTS ess_cluster_telemetry (
    ts TIMESTAMP,
    pack_voltage FLOAT,
    pack_current FLOAT,
    soc FLOAT,
    max_cell_v SMALLINT,   -- 单位 mV，整型压缩比远高于浮点
    min_cell_v SMALLINT,
    max_cell_t SMALLINT,   -- 单位 0.1℃，如 325 代表 32.5℃
    quality TINYINT
) TAGS (
    station_id BINARY(32),
    cluster_id BINARY(16),
    vendor BINARY(16)
);

-- 2. 按 5 分钟窗口降采样查询某簇压差与最高温趋势（毫秒级返回）
SELECT _wstart AS win_start,
       AVG(soc) AS avg_soc,
       MAX(max_cell_v - min_cell_v) AS max_delta_mv,
       MAX(max_cell_t) / 10.0 AS peak_temp_c
FROM ess_cluster_telemetry
WHERE station_id = 'ST_SUZHOU_01'
  AND ts >= NOW - 7d
  AND quality = 192
INTERVAL(5m);

```

**容量规划手算**：假设场站 `100,000` 个测点、每秒 `1` 次写入、要求原始高频数据保存 `90 天`：
- **原始未压缩估算**：每点（8B 时间戳 + 4B 值 + 1B 品质位 = `13 B`），每天 `100,000 × 86,400 × 13 B ≈ 112.3 GB/天`，90 天高达 **`10.1 TB`**。
- 采用 **RBE 变化过滤（削减 70% 冗余写入）+ TSDB 列式压缩（典型 `10:1` 压缩比）** 后：实际落盘仅约 `10.1 TB × 0.3 / 10 ≈ 303 GB`！一块 `1 TB` 企业级工业 SSD 就能轻松扛住 90 天高频原始数据 + 留足 3 倍余量。
- **冷热分层（Rollup / Retention Policy）**：原始秒级数据保留 `30–90 天` 用于故障回溯；通过流式任务自动聚合出 `1 分钟 / 15 分钟` 降采样表（存 `min / max / avg / last`，注意**避免只存 `avg`，否则瞬时尖峰过压会被平均抹平！**），保存 `5–10 年` 用于电池 SOH 衰减与发电收益审计。

**④ 故障排查（症状 → 根因 → 排查 → 防呆）**

- **症状**：某光伏云平台选了 InfluxDB，上线 2 个月后内存占用飙到 `64 GB` 并频繁 OOM 崩溃。
- **根因**：发生了经典的 **高基数灾难（High Cardinality Explosion）**！开发同学把会不断变化的 `order_id`、`session_uuid` 甚至高精度温度值误设成了索引 `Tag`，导致时间线组合数（Series Count）暴涨到上千万条，把倒排索引内存彻底撑爆。
- **排查**：检查时序库的 `Series Cardinality` 指标，核查所有 `TAG` 列是否都是有限、静态、低基数的设备属性（如 `station_id`、`device_id`、`cluster_id`）。
#### 2. 工业 PLC、变频伺服、SCADA 与新能源全景｜工业时序数据库：核查与边界

- **防呆**：建立严格建模评审铁律，只有静态设备标识和分组维度进 `TAGS`；一切动态测量值、流水号、故障描述一律进 `FIELDS/COLUMNS`，写入网关侧批量攒包（每批 `500–2000` 行）并开启乱序写入窗口保护，防历史补传打乱热分片压缩率。

**自查：在给储能电池簇的“单体最高电压”做 15 分钟降采样归档时，为什么必须保存 `MAX`（以及 `MIN`）而不能只保存 `AVG`？**
因为电芯过压保护或瞬时拉弧/电压跌落可能只持续 2–3 秒。

如果 15 分钟（900 秒）降采样表只记录平均值 `AVG`，
这 2 秒的致命过压尖峰（例如冲到 `3.75 V`）会被其余 898 秒的正常值（`3.35 V`）完全平均抹平为

`3.351 V`，
事后做电池健康分析与质保追责时会完全丢失关键证据。

---

## 第四部分：MES、HIL、排障运维与综合项目

### 第 12 课 MES 制造执行系统核心接口

#### 1. 工业 PLC（第 17 课）：操作顺序与验收点

**一句话：工单下发、条码过站防呆、配方参数校验、设备 OEE 采集与全生命周期追溯。**

**① MES 到底在管什么？一句话讲透“人、机、料、法、环、测”**

- ERP 只知道“这个月要生产 10,000 套电池包”，它不管车间里具体哪台设备在拧第 3 颗螺丝、拧紧扭矩是不是达标。 **MES（Manufacturing Execution System）** 就是把 ERP 的生产计划落到车间每一道工位、每一个零件条码上的执行大脑。
- 软件工程师做 MES 与产线 PLC/上位机集成，90% 的核心代码都围绕以下 5 个高频接口。

**② MES ↔ 产线（上位机/PLC）5 大标准业务闭环**

1. **工单与工艺配方下发（Work Order & Recipe Download）**：换型生产时（比如从 A 型号电芯切到 B 型号），MES 通过接口把目标工艺参数包（焊接电流、压装压力上下限、拧紧扭矩范围）下发给上位机，上位机写入 PLC 并做**回读校验（Read-Back Verify）**与 CRC 签名核对，**只有逐字核对完全一致，才允许解除产线互锁启动！** 严防“换了物料没换配方”导致整批报废。
2. **进站防呆（Check-In / Route Validation）**：工件流到工位 3，PLC 触发扫码枪读出 SN 条码 → 经第 12 课序列号握手传给上位机 → 调 MES `POST /api/v1/wip/checkin`。MES 强制校验四件事：① 该条码是否属于当前正在生产的工单（防混料）；② 上一道工序（工位 2）是否已完成且结果是 `OK`（防漏工序/跳站）；③ 该条码是否处于锁料/报废/重复返工超限状态；④ 本工位关键物料批次（如焊丝、导热胶保质期）是否合法在有效期。任何一项不通过，MES 返回 `NG + 明确原因码`，PLC 拒绝夹紧加工并弹出防呆提示。
3. **出站过站与质量数据绑定（Check-Out & Genealogy）**：加工完成，上位机把 PLC 采集的真实过程曲线/结果（如拧紧扭矩 `12.4 N·m`、转角 `78°`、气密泄漏值 `1.2 Pa/s`）连同子零件条码一并打包上传 `POST /api/v1/wip/checkout`，生成不可篡改的**正反向追溯树（Genealogy）**，未来哪怕 3 年后某辆新能源车电池包出问题，输一个成品码 3 秒内就能查出它是哪天几点、由哪位操作员、在哪台设备、用哪批电芯、以多大焊接电流造出来的。
4. **设备 OEE（全局设备效率）自动采集与计算**：靠 PLC 暴露的设备状态字（`0=停机/故障, 1=运行, 2=待料/空闲, 3=换型维护`）+ 良品数 + 总产出数自动算账，杜绝人工填假报表。

**③ OEE 真实手算算例（面试必考公式）**

`OEE = 时间开动率 (Availa

bility) × 性能开动率 (Performance) × 良品率 (Quality)`

某模组装配线一个白班计划工作 `480 分钟`（已扣除计划午休），理论设计节拍 `Cycle Time = 30 秒/件`（即理论产能 `2 件/分钟`）：
- 本班因机械手报警停机 `36 分钟` + 换型调机 `24 分钟`，实际运行时间 `= 480 - 60 = 420 分钟` → **时间开动率** `A = 420 / 480 = 87.5%`；
- 在这 `420 分钟` 里共生产了 `756 件`（包含次品），理论应产 `420 × 2 = 840 件` → **性能开动率** `P = 756 / 840 = 90.0%`；
- 最终检出 `18 件` 不良品，良品 `738 件` → **良品率** `Q = 738 / 756 = 97.62%`；
#### 2. 工业 PLC、变频伺服、SCADA 与新能源全景｜MES 制造执行系统核心接口：核查与边界

- **综合 OEE** `= 0.875 × 0.900 × 0.9762 = 76.87%`（也可以直接用 `良品总理论耗时 / 计划时间 = (738 × 0.5) / 480 = 369 / 480 = 76.875%` 一秒交叉验算）。

**自查：某汽车零部件厂的 MES 过站接口平时响应 80ms，但每天整点执行复杂 ERP 财务汇总报表时，MES 数据库锁表导致进站校验超时 8 秒，整条高速产线停线堵车。你会如何重构架构解决这一难点？**
核心原则是“产线实时过站（OLTP）与报表分析（OLAP）彻底物理隔离 + 边缘自治缓存”：

1. 数据库读写分离，所有 ERP/BI 报表强制走只读从库或独立数仓，
绝不碰 MES 生产主库；
2. 引入车间级轻量 Edge-MES 节点（或在上位机侧缓存当前工单白名单与工艺配方），短时主 MES 抖动时支持按配置策略本地防呆并暂存出站记录待网络恢复续传；
3. 严格限制过站接口超时上限（如 `1.5 s` 快速失败），避免线程堆满雪崩。

---

<hr class="ztjh-merge-sep" />

**衔接：工业上位机技术栈选型（C# WPF/WinForms vs Qt C++ vs Web SCADA + Python/Go）与现场部署运维**

#### 3. 工业 PLC、变频伺服、SCADA 与新能源全景｜MES 制造执行系统核心接口：核心内容

**一句话：工业上位机技术栈选型（C# WPF/WinForms vs Qt C++。**

**① 别陷入语言宗教战争，工业选型只看“驱动生态、工控机环境与交付成本”**

跨界工程师常纠结：“我该学 C#、Qt C++、还是用 Go/Python + Vue 写 Web 上位机？

”在真实工业与新能源项目里，不同技术栈有极其明确的势力版图：

| 技术栈 | 核心优势 | 明显短板 | 工业/新能源绝对主战场 |
| :--- | :--- | :--- | :--- |
| **C# (.NET 8 + WPF / WinForms)** | 视觉相机 SDK（海康/大恒/Basler）、运动控制卡（固高/雷赛/倍福）、S7/Modbus 库**95% 首选 C#**；开发效率极高 | 主要绑定 Windows 工控机（虽然 .NET 8/Avalonia 跨平台渐成熟，但厂内老 SDK 仍依赖 Windows DLL） | **3C、锂电、光伏、半导体非标自动化单机/产线上位机绝对霸主** |
| **Qt (C++ / QML)** | 原生跨 Windows + 工业 Linux（ARM/x86 无授权费），性能极致、无 GC 抖动、内存可控 | 人才贵、开发周期长、第三方商务/报表生态不如 .NET 与 Web | **嵌入式储能本地 EMS 触摸屏、医疗/精密仪器、车载/特种控制器、高频波形示波软件** |
| **Go / Rust / C++ 后端 + Web SCADA (Vue/React + Canvas/SVG)** | **零客户端安装**（浏览器打开即看）、跨平台部署在 Linux 工控机/Docker、高并发采集稳如泰山 | 难以直接调用仅提供 Windows C++ DLL 的本地硬件板卡；离线极端复杂实时波形略逊原生 | **新能源光伏/储能场站集控监控、工厂 SCADA、充电云平台、工业边缘网关** |

#### 4. 工业 PLC、变频伺服、SCADA 与新能源全景｜MES 制造执行系统核心接口：核查与边界（续1）

| **Python + FastAPI / PySide6** | 算法集成（AI 视觉缺陷检测、储能光功率/负荷预测、快速协议原型）天下第一 | GIL 与动态类型在大型长期桌面工程中维护成本较高，打包分发体积大 | **AI 质检算法微服务、EMS 优化策略脚本、自动化 HIL 测试与离线数据分析工具** |

**② 工业现场部署运维 6 条血泪铁律（跟云服务器完全两码事）**

在阿里云上跑 Docker 习惯了的程序员，第一次把软件装到工厂车间工控机上，一定会遭遇灵魂暴击：
1. **现场绝对没有外网！** `pip install`、`npm install`、`docker pull` 全部不可用！所有安装包必须提前制作成**完全离线自包含镜像 / 单文件安装包**（如 .NET `self-contained`、Go 静态二进制、离线 Docker tar 镜像包）。
2. **禁止裸机直接拉电源导致数据库损坏**：车间拉闸断电是家常便饭。工控机优先配小型 UPS，文件系统与 SQLite 必须开启 `WAL + synchronous=NORMAL/FULL` 并做好定时备份；Linux 边缘盒子推荐只读根文件系统 + 独立数据分区。
3. **杀死 Windows 自动更新与休眠**：Windows 10/11 IoT LTSC 必须彻底关闭自动更新重启、关闭休眠/睡眠、关闭 USB 选择性暂停（否则半夜 USB 转 485 串口自动休眠断连）。
4. **看门狗守护进程（Supervisor / Windows Service / Systemd）**：应用必须注册为开机自启系统服务，异常退出 `3 s` 自动拉起，同时配置主进程心跳喂硬件工控机看门狗（WDT），整机卡死自动硬复位。
5. **严格的日志滚动与磁盘配额**：每天把 `DEBUG` 级别原始 Modbus 帧全打盘，2 周必把 `128 GB` 工业 SSD 写满导致系统崩溃。强制配置日志按大小切分（如单文件 `20 MB`、最多保留 `20` 个归档、生产默认 `INFO` 级）。
6. **版本与点表可追溯**：程序启动首行日志必须打印 `Git Commit Hash + 构建时间 + 点表 MD5 校验值`，否则现场三台工控机跑着三个版本，排障直接变猜谜。

**自查：某工厂现场工控机（Windows 10 专业版）用 USB-to-RS485 转换器采集 8 台电表，白天跑得完美，可每天早上 8 点一上班就发现凌晨 2 点后所有串口数据全部卡死。除了程序 Bug 外，最该优先检查哪两项 Windows 现场配置？**
第一项：
- 检查 Windows 电源管理里的“USB 选择性暂停设置（USB Selective Suspend）”以及设备管理器里 USB Root Hub / 串口芯片的“允许计算机关闭此设备以节约电源”，
夜班无人操作电脑时系统自动把 USB 串口休眠断电了。

第二项：检查 Windows Update 是否在凌晨自动下载补丁并触发了计划重启，而上位机程序未配置开机自启服务。

---

### 第 13 课 离线仿真与硬件在环（HIL）联调：Modbus Slave、OPC UA 模拟器、OCPP 仿真桩与零现场风险测试法

#### 1. HIL：核心要点与使用条件

**一句话：离线仿真与硬件在环（HIL）联调。**

**① 真正厉害的跨界工程师，80% 的 Bug 在去现场之前就已经在笔记本上杀光了**

- **新手最怕接工业项目的原因是**：“我手里既没有两万块的西门子 PLC，也没有两百万的储能集装箱，怎么写代码、怎么验证？
- ”老手心里门儿清：**真正的生产现场不是给你打断点调 Bug 的试验田！** 在去现场插网线前，必须搭建一套完整的 **全协议离线仿真与故障注入环境（Software-in-the-Loop / Hardware-in-the-Loop）**。

**② 跨界软件工程师全套免费/主流离线仿真工具矩阵**

| 对接对象 | 零硬件成本本地仿真工具 | 你应该在本地模拟测透哪些核心场景 |
| :--- | :--- | :--- |
| **Modbus RTU / TCP 设备** | `pymodbus` 异步仿真器、`Modbus Slave`、`diagslave` + 虚拟串口对（`com0com` / `socat`） | 4 种字节序（ABCD/CDAB/DCBA/BADC）、异常响应码 `0x83/02`、从站随机延迟 `800 ms`、断线重连退避 |
| **西门子 S7 PLC** | 西门子 `PLCSIM Advanced` 或 `snap7` Server 模拟器 | 非优化 DB 块读写、String[32] 2 字节头处理、序列号四步握手防重入与心跳冻结检测 |
| **OPC UA 服务端** | `Prosys OPC UA Simulation Server`、`open62541` / Python `asyncua` Server | X.509 双向证书拒信排查、死区订阅过滤、网络断连后自动重建 Subscription |
| **IEC 60870-5-104 电站** | `lib60870` 示例从站、`iec104-simulator` / Python `c104` | `STARTDT` 启动、总召唤 `TI=100`、`k/w` 滑动窗口 S 帧确认、SOE `TI=30` 时标解析与遥控两步法 |
| **储能微电网 / BMS CAN** | Python 物理仿真脚本 + Linux `vcan0`（虚拟 CAN 网卡）+ `cantools` | 正午云遮挡光伏阶跃跌落 `300 kW` 防逆流震荡测试、单体压差突增告警、关口表断线品质位降级归零 |
| **充电桩 OCPP 1.6J/2.0.1** | Python `ocpp` 开源库、`Steve`、Docker 批量起 `100` 台仿真充电桩 | 弱网断连 `offline` 补传幂等对账、跨峰谷整点电表切分、`SetChargingProfile` 有序充电限流 |

**③ 故障注入测试清单（比“正常通了”重要 10 倍！）**

上线前，用仿真器主动制造以下 6 类“工业灾难”，看着你的程序优雅扛过去，才算真正达到交付标准：
1. **断网闪断**：用 `tc netem` 或脚本每 60 秒丢包 30%、断链 15 秒，验证重连不泄漏 Socket 句柄、Store-and-Forward 补传零丢数据零乱序；
2. **僵尸冻结**：让仿真 Modbus Server 保持 TCP 连接在线，但停止自增 `PLC_Heartbeat`，验证上位机 `5 s` 内把品质位切 `BAD_STALE` 并停止策略下发；
3. **边界值与脏数据**：向电表寄存器注入 `NaN`（`0x7FC00000`）、`-32768`、跳变 `10 倍` 功率尖峰，验证后端不崩、不把 `NaN` 写入时序库、不被单点毛刺带偏防逆流；
4. **高频并发写压测**：在模拟产线每秒触发 20 次扫码过站，中间故意随机 kill 上位机进程重启，验证序列号握手无重复过站、无死锁；
5. **满盘演练**：把日志目录挂载到一个 `50 MB` 的小内存盘里狂跑，验证日志轮转正常且磁盘写满时不拖死核心控制线程；
6. **本地优先验证**：在 EMS 仿真中掐断“云端 MQTT 连接”，确认站级防逆流、需量控制与分时计划表连续 24 小时自治零偏差。

**④ 从 SIL 到 HIL 再到现场的三级递进联调门禁**

工业与新能源项目最忌讳“笔记本写完直接飞去电站插实机”。

成熟团队严格执行三级门禁（Gate 1 → Gate 2 → Gate 3）：
- **Gate 1（SIL 纯软件仿真）**：用 Docker Compose 拉起协议模拟器与虚拟物理模型，在 CI 流水线中自动跑通 24 小时加速仿真（把一天压成 5 分钟跑完），验证字节序、状态机、算法收敛性与 6 类故障注入 100% 绿灯；
- **Gate 2（HIL 桌面台架硬件在环）**：在实验室把真实边缘网关/工控机、真实的工业 USB-485/CAN 卡和真实的测试 PLC（或小型测试逆变器通信板）接成桌面闭环，不带强电主回路负载，重点排查真实串口芯片丢包、硬件看门狗复位与真实驱动兼容性；
#### 2. 工业 PLC、变频伺服、SCADA 与新能源全景｜离线仿真与硬件在环：核查与边界

- **Gate 3（现场分阶段受控联调）**：带着通过 Gate 1/2 的冻结镜像去现场，严格执行“只读采集核对点表 → 持证电工 LOTO 安全确认 → 空载单点测试 → 带载双人唱票”，把现场出差排障时间压缩 70% 以上！

**自查：在 Linux 环境下没有实体 CAN 卡和实体 BMS，你怎样只用 3 条系统命令就在本机跑通真实 `python-can` + `cantools` 的 BMS 报文收发联调？**
利用 Linux 内核原生自带的虚拟 CAN 驱动 `vcan`：

1. `sudo modprobe vcan` 加载内核模块；
2. `sudo ip link add dev vcan0 type vcan` 创建虚拟总线接口；
3. `sudo ip link set up vcan0` 拉起接口。随后一个进程用 `cantools` 编码 BMS 帧发往 `vcan0`，
你的采集程序用 `python-can` 监听 `vcan0`（与真实物理 `can0` 代码 100% 相同，只需改通道名），就能实现零硬件风险的完整联调与故障注入。

---

### 第 14 课 工业与新能源跨界高频排障实录与高可用边缘集群与运维可观测性

#### 1. 新能源跨界高频排障实录：核心要点与使用条件

**一句话：工业与新能源跨界高频排障实录。**

**① 纸上谈兵一百遍，不如解剖 4 起真实百万级现场故障案**

这 4 个案例全部来自一线智能工厂、光伏电站与储能项目的高频实录。

背下它们的“症状→根因→抓包证据→根治方案”，你在现场排障和面试复盘时就能明显优势。

**② 实战案例 1：RS-485 半双工粘包与“幽灵 CRC 错”**

- **现场症状**：边缘网关通过 RS-485 轮询 12 台光伏逆变器，单台测试 100% 成功，一旦 12 台一起轮询，每轮总有 3～4 台报 `CRC Check Error` 或收到 `17` 字节奇怪长帧。
- **抓包根因**：用串口监听线抓 Raw Hex 发现，1 号逆变器响应慢了 `25 ms`，网关超时后不等总线静默就立刻发出了查 2 号逆变器的请求，结果 **1 号迟到的响应尾巴撞上了 2 号的新请求帧**，或者两帧粘在同一个串口接收缓冲区里被当成一帧读出。
- **根治防呆**：① 串口超时必须严格大于最慢设备的最大响应时间（如 `300–500 ms`）；② 每次发送新请求前强制 `flush_input_buffer()` 清空残留脏字节，并留足至少 `≥ 15–20 ms` 的帧间静默期（超过 3.5 字符时间）；③ 绝不凭 `serial.read(100)` 一把吞，必须严格按“地址 + 功能码 + ByteCount + CRC”状态机精确拆帧。

**③ 实战案例 2：字节序 + 无符号回绕算成“昨夜发电 -2.1 亿度电”**

- **现场症状**：某分布式光伏集控平台早上给投资方发日报邮件，赫然写着“2# 站昨日发电 `-214,748,364.8 kWh`”，直接惊动集团领导。
- **排查根因**：两重叠加坑！第一，换了一批新批次电表，累计电量 `UINT32` 字节序从 `ABCD` 变成了 `CDAB`；第二，后端算日发电量直接写 `today_kwh = last_val - first_val`，遇到某台表断线归零或重启清零，或者溢出变成巨大负数，没做单调递增与物理上限合理性校验，直接入库发报表。
- **根治防呆**：① 累计电量类（Counter）计算差值必须加**合理性守卫**：`0 <= delta <= RatedPowerKW × Δt_hours × 1.3`（例如 100kW 逆变器 1 小时物理上绝不可能发出超过 `130 kWh`！）；② 发生归零或换表时自动走分片累加（跳过异常跳变点并生成人工复核工单），严禁把脏差值直接展示给财务结算！

**④ 实战案例 3：时钟漂移导致变电站/储能 SOE 因果颠倒**

- **现场症状**：某储能电站跳闸后，运维打开 SCADA 事故追忆表，发现“09:00:01.200 逆变器交流失电”竟然排在“09:00:05.840 主断路器跳闸”前面整整 4.6 秒，导致厂家和设计院互相推诿扯皮三天！
- **排查根因**：并网柜综保装置走站内 GPS/北斗对时（NTP/PTP 精准），而 PCS 与边缘网关忘记配对时服务，晶振跑慢了 `4.6 秒`！两者各自打上本地 `CP56Time2a` 时标上报，拼在同一张 SOE 表里因果彻底颠倒。
- **根治防呆**：所有厂区/场站 OT 设备统一指向站内本地 **北斗/GPS 授时服务器（NTP / PTP IEEE 1588）**；在监控大屏加入 **“设备时钟偏移监控（Clock Skew > 500 ms 报 P2 告警）”**，把时间漂移消灭在事故发生之前。

**⑤ 实战案例 4：多线程无锁并发把 PLC 写死机**

- **现场症状**：某装配线上位机新加了“看板实时刷新 + MES 扫码过站 + 工程师手动点动调试”三个模块，各自起了一个 `ModbusTcpClient` 甚至共用一个客户端并发读写同一台 S7-1200，上线半天 PLC 频繁断连重启，工位动作错乱。
- **排查根因**：① 多个模块共用同一 TCP 连接并发发包，导致 Transaction ID 串包（A 线程收到了 B 线程的寄存器值，拿温度当配方写回 PLC！）；② 连接数超限占满 PLC 通信资源槽位（S7-1200 默认开放连接槽很有限）。
#### 2. 工业 PLC、变频伺服、SCADA 与新能源全景｜工业与新能源跨界高频排障实录与高可用边缘集群与运维可观测性：核查与边界

- **根治防呆**：实行 **“单设备单 Actor / 单通道串行队列”架构**，每台 PLC 在上位机里只有唯一一个 `DeviceWorker` 独占连接；所有读轮询、低频慢采、高优先级写指令全部塞进同一个带优先级的无锁队列（写指令插队优先于常规读），彻底根除串包与资源耗尽。

**自查：某电表累计电量每小时正常增加约 `50 kWh`，今天 14:00 读数是 `12,450 kWh`，14:05 因现场电工更换新电表，读数突然变成 `0.2 kWh`，15:00 变成 `46.2 kWh`。如果你的统计代码直接算 `15:00 读数 - 14:00 读数` 会发生什么？正确的 Counter 分段统计逻辑应该怎么写？**
直接相减会算出 `46.2 - 12450 = -12,403.8 kWh` 的巨额负电量灾难！

正确逻辑是按相邻采样点逐段累加 `ΔE`：
当 `val[i] >= val[i-1]` 且 `ΔE <= 物理功率上限 × Δt` 时，累加 `val[i] - val[i-1]`；
一旦检测到 `val[i] < val[i-1]`（换表清零或 32 位寄存器回绕），将本次跳变记为换表/重置事件并告警，
当前段增量按 `val[i]`（新表从 0 起计）或回绕差值

`MAX_VAL - val[i-1] + val[i]` 计算，保证全天汇总曲线连续准确。

---

<hr class="ztjh-merge-sep" />

**衔接：高可用边缘集群与运维可观测性：看门狗自愈、日志落盘防写爆 SD 卡/SSD、灰度升级与回滚预案**

#### 3. 工业 PLC、变频伺服、SCADA 与新能源全景｜工业与新能源跨界高频排障实录与高可用边缘集群与运维可观测性：核心内容

**一句话：看门狗自愈、日志落盘防写爆 SD 卡/SSD、灰度升级与回滚预案。**

**① 为什么偏远戈壁滩上的光伏/储能边缘盒子，3 个月就莫名其妙“变砖”？**

- 互联网服务器坏了，机房驻场工程师 5 分钟就能换一块盘。 可新能源电站建在海拔 3000 米的青海戈壁、或者无人值守的工业园区屋顶配电房，派人飞过去插一次 U 盘重装系统，差旅费就花掉 5,000 块！ 把边缘软件做到 **“3 年无人值守不死机、不写死闪存、升级绝不变砖”**，靠的是 4 项硬核运维工程设计。

**② 闪存写入寿命手算：别用日志和 SQLite 把工业 SD 卡/SSD 活活写穿！**

假设你在一台 ARM 边缘网关（插着 `32 GB` 普通工业 eMMC/SD 卡，标称耐久约 `3,000 P/E`，
即总写入量 `TBW ≈ 32 GB × 3000 / WAF(3) ≈ 32 TB`，廉价卡甚至只有 `5–10 TB`）上跑采集服务：
- 如果每次 `100 ms` 采集都把原始数据直接刷盘一次 `4 KB`（SQLite 默认页大小，且不合并事务），每秒写入 `10 × 4 KB = 40 KB/s`？错！加上 WAL 日志、索引页重写和文件元数据更新，写放大常达 `5–10 倍`，实际写入达 `400 KB/s` → 每天 `34.5 GB` → 1 年 `12.6 TB`！如果再加上未限流的 `DEBUG` 文本日志 `200 KB/s`，**不到 4 个月闪存颗粒就会报废变只读，整机彻底变砖！**
- **防写爆 4 板斧**：
  1. **内存聚合批量落盘**：热数据先在内存环形缓冲攒满 `5–10 秒` 或 `2000 条` 再做**单次事务批量写入**，写入次数直降 `99%`；
  2. **常规日志走 `tmpfs`（内存盘）+ 仅错误/审计落磁盘**：用 `journald` 限制内存占用 `50 MB`，只把 `WARN/ERROR` 与控制审计日志轮转落盘（总配额封顶 `500 MB`）；
  3. **挂载选项加 `noatime`**：杜绝每次读文件都改写磁盘访问时间戳；
  4. **监控 SSD SMART 健康度（Wear Leveling / Available Spare）**：剩余寿命 `< 20%` 提前半年预警更换。

**③ 双重看门狗自愈与无砖化灰度回滚架构**

| 高可用层级 | 核心机制 | 典型配置与动作 |
| :--- | :--- | :--- |
| **进程级自愈** | Linux `systemd` + `WatchdogSec=30` | 业务采集主循环每 `10 s` 发一次 `sd_notify("WATCHDOG=1")`；若主线程死锁超过 `30 s`，`systemd` 强制 `SIGKILL` 并自动拉起（`Restart=always`） |
| **整机硬件级自愈** | 工控机硬件 `/dev/watchdog` | 若操作系统内核 Panic 或 OOM 彻底卡死，`60 s` 未喂硬件狗，主板直接硬复位重启恢复 |
| **双机热备（关键储能站/产线）** | `Keepalived (VRRP)` + 虚拟漂移 IP (`VIP`) + 仲裁心跳 | 主备两台 EMS 工控机同时只读采集，仅持有 `VIP` 的主节点拥有对 PCS/PLC 的写控制权（**防双主脑裂同时写控制指令！**）；主节点宕机 `3 s` 内备机无缝接管 |
| **A/B 双分区安全升级** | 类似 Android/Mender 的 `RootFS_A / RootFS_B` 或容器双版本标签 | 新版本启动后必须在 `120 s` 内通过“核心采集健康 + 通信连通”自检并标记 `boot_ok`；一旦新版本启动崩了，看门狗自动切回旧分区秒级回滚。 |

**④ 工业可观测性最小黄金面板（5 个必看指标）**

#### 4. 工业 PLC、变频伺服、SCADA 与新能源全景｜工业与新能源跨界高频排障实录与高可用边缘集群与运维可观测性：核查与边界（续1）

- 在边缘网关内置轻量 Prometheus Exporter（或随心跳上报），运维只需盯紧 5 个指标，就能提前 90% 发现隐患：① **南向轮询周期 P95 & 超时率**（识别 485 干扰/设备劣化）；② **断网缓存队列积压量 & 磁盘占用率**；③ **进程 RSS 内存与文件描述符 FD 趋势**（揪出慢内存泄漏与 Socket 泄漏）；④ **设备时钟偏移 Clock Skew**；⑤ **近 24 小时看门狗重启次数**（重启 > 0 必查根因，严禁靠“自动重启掩盖崩溃”！）。

**自查：某双机热备储能 EMS 系统中，主备两台工控机通过 Keepalived 互发心跳。某天连接主备机之间的局域网交换机端口坏了，导致备机收不到主机心跳，误以为“主机死了”并立刻接管成为第二个主节点（脑裂 Split-Brain），同时向 PCS 下发功率指令！如何从架构上防止脑裂导致双主并发写 PCS？**
必须引入 **第三方仲裁（Quorum / Fencing）与租约锁**，不能仅靠两机直连心跳互猜！
具体做法：1. 配置主备双物理冗余心跳链路（业务网口 + 专用直连网线/串口心跳）；
2. 引入第三方仲裁目标（如核心交换机网关 + PCS/网关自身状态校验），失去仲裁连接的一方强制自我降级为只读（Self-Fencing），主动释放写控制权；
3. 在底层 PLC/协议转换网关侧配合“写主站 IP 独占租约”，同一时刻仅接受一个活跃主节点的写会话。

---

### 第 15 课 综合跨界项目设计：从零架构一套“工商业光储充微电网 EMS 采集监控与 OCPP 充电网关”系统

#### 1. 工业 PLC（第 25 课）：对比项与选择依据

**一句话：综合跨界项目设计。**

**① 把前 30 课全部串成一套可直接写进简历、经得起架构师拷问的旗舰级系统**

假设你拿到一份真实工业园区项目需求：
- **场站规模**：`500 kWp` 屋顶光伏（8 台组串式逆变器，Modbus RTU）、`500 kW / 1000 kWh` 液冷储能一体柜（1 台 PCS + 4 簇 BMS + 1 台液冷机组 + 消防主机，Modbus TCP + CAN）、`1` 台关口防逆流电表（高速 RS-485）、`6` 台 `120 kW` 双枪直流快充桩（OCPP 2.0.1），园区变压器容量 `1,000 kVA`（合同最大需量 `800 kW`，严禁向电网倒送电）。
- **核心业务目标**：① 站内毫秒/百毫秒级防逆流与变压器需量保护；② 峰谷两充两放经济套利；③ 充电高峰时动态协调“储能放电支撑 + 充电桩有序限流”；④ 断网 7 天本地自治不宕机，外网恢复自动补传对账；⑤ 符合 IEC 62443 安全隔离与 LOTO 联调规范。

**② 系统分层架构设计蓝图**

```text
[L4/L3 云端运营层 - 经 IDMZ 防火墙 / TLS 双向认证接入]
  ├── 能源云平台 (MQTT Sparkplug B Broker + TDengine 集群 + 分时电价/报表)
  └── 充电运营平台 CSMS (OCPP 2.0.1 WebSocket 集群 + 支付结算 + OTA)
                         ▲ (TLS 1.3 / 断网自治，不参与本地防逆流闭环)
=========================[ IDMZ / 工业防火墙边界 ]=========================
                         ▼
[L2 站级边缘 EMS 与本地网关（双机热备工控机 / Linux + systemd 看门狗）]
  ├── 1. 南向多协议采集池（每通道独立协程 + 品质位 TVQ 模型）
  │     ├── 高速 485 口1 (19200bps): 关口电表 (200ms 轮询)
  │     ├── 485 口2/3 (9600bps): 8 台光伏逆变器 (每口 4 台，1s 轮询)
  │     ├── 工业以太网 VLAN10: PCS (200ms) + 消防/液冷/气象站 (1s)
  │     └── 隔离 CAN 口 (250kbps): 4 簇 BMS DBC 实时解码 + ΔV/ΔT 预警
  ├── 2. 本地实时内存快照 + 安全互锁仲裁器（消防/急停/品质 BAD -> 强制归零）
  ├── 3. 多目标能量策略引擎（250ms 闭环：防逆流 > 需量保护 > 充电协同 > 峰谷套利）
  ├── 4. 本地 OCPP 代理/负荷协调器（代理 6 台桩：云在线透传鉴权，并叠加本地 SetChargingProfile 限流）
  ├── 5. 本地存储与断网续传（SQLite WAL 审计与缓存 + TDengine 边缘版 30 天存储）
  └── 6. 本地 Web SCADA 运维界面（ISA-18.2 分级报警 + 检修挂牌闭锁 + 离线配置导出）

```

**③ 关键容量与实时性工程核验（面试官最爱追问的硬数字）**

1. **为什么把 8 台光伏逆变器拆成 2 条 485 口，而不是和关口电表挂在同一条 485 线上？**
   - 关口电表需要 `200 ms` 高速刷新来喂给防逆流算法；如果把 `9600 bps` 慢速逆变器混在一条线上，单台逆变器一帧就要 `180 ms`，直接把电表刷新拖慢到 `2 s` 以上引发跳闸！因此 **高速关口表独占一路独立高速 485 口（或以太网直采）** 是光储 EMS 的铁律。
2. **充电桩高峰并发撞上变压器需量红线如何联动？**
   - 假设午高峰园区工厂负荷 `500 kW`、光伏突发云遮挡降至 `50 kW`，6 台快充桩同时来车需求 `500 kW` → 总需求 `950 kW`，超过 `800 kW` 需量红线 `150 kW`。
   - **EMS 策略引擎分两级平滑化解**：**一级先调储能放电**（只要 SOC > 15%，先放 `+180 kW` 把关口稳在 `770 kW` 以下，车主满速快充零感知）；**二级当储能 SOC 耗尽或故障退出时**，本地 OCPP 负荷协调器在 `2 s` 内通过 `SetChargingProfile` 将 6 台快充桩总功率上限动态收窄至 `330 kW`（按车端优先级或均摊限流），**保变压器绝不跳闸、保需量绝不被罚款**。
3. **存储与安全验收边界**：
   - 本地测点约 `4,000` 个，经 RBE + TDengine 压缩，日增磁盘 `< 40 MB`，一块 `256 GB` 工业 SSD 可稳存数年；
#### 2. 工业 PLC、变频伺服、SCADA 与新能源全景｜综合跨界项目设计：核查与边界

   - 云端仅接收 Sparkplug B 遥测与下发次日计划表，**不拥有直接越过本地安全仲裁器写 PCS/断路器的权限**；所有调试严格按“离线 HIL 仿真 → 现场只读联调 → 持证电工 LOTO 核验 + 空载验证 → 带载双人唱票”推进。

**自查：在这套光储充综合系统设计中，如果有一天园区 4G/光纤外网彻底断了，同时恰好来了 3 辆大功率电动车插枪充电，系统里的哪三项核心功能必须依然正常工作，而哪项业务会合理降级？**
必须继续正常自治运行的三项本地核心功能：

1. 站内防逆流与变压器需量控制（由本地 EMS 250ms 闭环持续守护，绝不依赖云端）；
2. BMS/PCS/消防本地硬件保护与站内储能分时充放电计划（按本地预存计划表执行）；
3. 已启动的充电订单与本地 OCPP 负荷限流（按本地断网默认限流曲线持续安全供电，电表事件缓存在本地 Flash 队列待复网对账）。

会合理降级的业务是：

新扫码在线实时微信/支付宝鉴权（外网恢复前无法调云端支付接口，但可支持本地白名单刷卡/VIN 离线鉴权）。

---
