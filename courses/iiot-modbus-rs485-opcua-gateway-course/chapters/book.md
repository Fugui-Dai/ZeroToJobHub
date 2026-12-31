# 工业物联网 IIoT 与边缘网关实战：RS-485、Modbus RTU/TCP、OPC UA 与断网续传（15 课 + 3 附录）


> **工业与强电安全红线**：
> - **未经工厂设备管理员明确书面授权与安全交底，严禁向真实产线 PLC、电表、变频器或阀门执行 Modbus 写入指令（`0x05 / 0x06 / 0x0F / 0x10`）**；实验一律先在本地软件模拟器或离线沙盒完成。
> - `220V / 380V` 强电配电柜接线与改造须由持应急管理部特种作业操作证人员执行，严格遵循“停电 → 验电（先验好笔→测无电→复测笔）→ 接地 → 挂牌上锁（LOTO）→ 防护”。涉及版本变更的工具参数与协议细节以各官方最新文档为准。

> **课程衔接**：电气控制与 PLC 编程见 [工业自动化 PLC、变频伺服与 SCADA](../industrial-plc-newenergy/工业自动化PLC与新能源_光伏储能BMS充电桩全景教程.html)；云端集群接入衔接 [IoT 云平台、EMQX 与安全 OTA](../mqtt-protocol-zero-to-master-course/MQTT协议零基础到精通_QoS_MQTT5_TLS与四端实战教程.html)。

## 阶段一：工业现场与 RS-485 物理层规范（第 1–4 课）

### 第 1 课 `【零基础必修】` 工业物联网（IIoT）和智能家居有什么不同？

智能家居断网或灯泡重启通常只影响短暂体验；工业现场存在强电磁干扰（变频器、大功率电机）、粉尘油污、温差变化与 24×7 连续生产要求，同时生产网严禁随意直连互联网。因此 IIoT 采用抗干扰差分总线（RS-485）、标准工业协议（Modbus RTU/TCP、OPC UA）和具备缓存能力的边缘网关，先可靠采集现场数据，再单向加密转发至内网平台或云端。

**生活类比**：智能家居像“小区微信群喊一声开灯”；IIoT 像“车间对讲机按编号点名报数（Modbus），班长核对无误记入台账（边缘网关 SQLite），再每分钟加密汇总发往总部调度室（MQTT/OPC UA）”。

#### 工业物联网边缘网关四层架构

```text
[现场层 · OT] [接入与解析层 · 边缘网关] [网络隔离 · DMZ] [平台层 · I
  T/云]
三相电表 / 温控仪 / PLC ──RS-485──► 采集调度 (退避/批量读)
(Modbus RTU/TCP) 点表解码 (字节序/倍率/死区) ──► SQLite WAL 断网缓存
  ──MQTTS 8883──► EMQX / Sparkplug B
本地告警 (仅辅助，非急停) TDengine / SCADA
```

#### 核心术语与协议对照表

| 术语 | 大白话定义 | 典型指标/端口 |
| :--- | :--- | :--- |
| **RS-485** | 只用两根双绞线（A/B）传电压差的抗干扰串行物理总线 | 半双工、经验可达数百至 `1200 m`（低波特率） |
| **Modbus RTU** | 跑在 RS-485 串口上的极简主从二进制协议，末尾带 CRC-16 | `9600 8N1` / `9600 8E1` |
| **Modbus TCP** | 给 Modbus 帧换上 TCP 外壳与 7 字节 MBAP 头 | 默认端口 `502`（无加密无认证） |
| **OPC UA** | 带树状信息模型、单位语义与 TLS 证书认证的现代工业协议 | 默认端口 `4840` |
| **Sparkplug B** | 规范化 MQTT 主题与 Protobuf 载荷的工业上云标准 | `spBv1.0/...` + 出生/死亡通知 |
| **点表（Tag Map）** | 把寄存器地址翻译成业务测点名、类型、字节序与单位的配置文件 | JSON / YAML / CSV |

#### 主流开发与调试工具

| 工具 | 用途 | 使用场景 |
| :--- | :--- | :--- |
| **VS Code / PyCharm** | 编写 Python/Go 边缘采集服务与点表 YAML | 主力开发环境 |
| **Modbus Poll / Slave** | 图形化主站轮询与从站模拟器（商业工具，也有开源替代） | 联调阶段单点核验报文与字节序 |
| **UaExpert** | OPC UA 官方常用调试客户端 | 浏览信息模型、信任证书与订阅测点 |
| **Wireshark** | 抓包分析 Modbus TCP（`502`）与 OPC UA（`4840`） | 排查连接超时、MBAP 头与重传 |
| **隔离型 USB 转 RS-485** | 带电源隔离、信号隔离与 TVS 防浪涌的调试线 | 保护笔记本 USB 口不被现场电位差击穿 |

先打开下面这个 **100% 离线 Modbus RTU 帧与 CRC-16 实时计算器**，亲手拼一条电表/温湿度读取报文：

<!-- WIDGET:modbus_frame_calculator -->

**实操**：在计算器里将从站地址设为 `2`、功能码选 `0x03`、起始地址 `0`、读取数量 `2`，记录末尾 2 字节 CRC-16（低字节在前）。

### 第 2 课 RS-485 差分信号原理与「手拉手」接线铁律等 2 个连续主题

#### 1. RS-485 差分信号原理与「手拉手」接线铁律

RS-485 使用一对双绞线 **`A (D+)`** 与 **`B (D-)`** 传输两线电位差（典型判别门限：`|VA - VB| > 200 mV`）。变频器或电机产生的共模电磁干扰会同时耦合到两根线上，接收端做减法 `(VA + noise) - (VB + noise)` 时噪声抵消。

##### 正确菊花链 vs 错误星型接线

```text
正确（手拉手菊花链）：
[网关]──[120Ω]──A/B──►[仪表1]──►[仪表2]──►[仪表3]──[120Ω]

错误（星型分叉，长支线产生信号反射）：
              ┌──►[仪表1]
[网关]────────┼──►[仪表2]   <-- 阻抗不连续导致报文畸变、CRC 错
              └──►[仪表3]
```

**布线四项规范**：
1. **手拉手（菊花链）拓扑**：支线长度尽量短（工程上通常控制在 `1 m` 以内），避免长距离星型或 T 型分叉。
2. **120Ω 终端电阻**：仅在总线物理**最首端与最末端**两台设备上并联 `120Ω`（匹配屏蔽双绞线特征阻抗），中间设备不加。
3. **屏蔽层单端接地**：双绞屏蔽线（常见 RVSP `2×0.75 mm²` 或 `2×1.0 mm²`）的铝箔/编织网只在控制柜一端可靠接保护地，防止两端地电位差形成地环流。
4. **强弱分离**：与 `380V` 动力电缆、变频器输出线分槽敷设（平行间距尽量 ≥ `30 cm`），必须交叉时垂直交叉。

**常见错误 vs 正确做法**：
- 错误：发现通信偶发乱码后，在总线上每台电表端子上都并一颗 `120Ω` 电阻，总线等效负载跌破 `20Ω` 导致驱动器拉不动电平。
- 正确：先断开所有终端电阻用万用表测量 A/B 间静态阻值，确认无短路后仅在首尾两端接入 `120Ω`（并联等效约 `60Ω`）。

**实操**：打开第 1 课实验室的第 3 个 Tab「RS-485 现场排障清单」，逐条核对 6 个高频物理层故障点。

#### 2. 半双工与 `DE/RE` 收发方向切换

RS-485 同一时刻只能由一个节点驱动总线（**半双工**）。主站问、从站答，如果两个节点同时处于发送态，会产生总线冲突，波形畸变。

使用 MCU（ESP32 / STM32）外接 `MAX485`、`SP3485` 等收发器时，需要控制 **`DE`（发送使能，高有效）** 与 **`RE#`（接收使能，低有效）**：
- 若程序在 `UART` 发送缓冲区刚写完最后一个字节就立刻拉低 `DE/RE`，但此时移位寄存器里最后 1–2 个停止位还没发完，尾部的 CRC 字节就会被截断。
- **正确做法**：等待硬件发送完成标志（如 STM32 的 `USART_FLAG_TC`，而非 `TXE`；ESP-IDF 调用 `uart_wait_tx_done()`），再延时 1–2 个字符时间后切回接收态；或者在工业网关侧直接选用带 **硬件自动收发换向** 的隔离 485 模块。

**常见故障排查顺序（发得出收不到）**：
1. 测 A/B 极性：部分厂家丝印 `A+/B-` 与 `485+/485-` 命名相反，调换一次验证。
2. 查换向时序：用示波器或逻辑分析仪核对 `DE` 下降沿是否在最后一字节停止位结束之后。
3. 查空闲偏置（Fail-Safe Bias）：总线空闲无人驱动时，若模块未内置上下拉偏置电阻，可能误判出乱码起始位。

**实操**：核查手头 USB 转 RS-485 调试器的芯片型号（常见 CH340/FT232/CP2102 + 收发芯片），确认是否具备隔离电源与 A/B 丝印标识。

### 第 3 课 波特率、校验位与停止位：全总线参数一致原则等 2 个连续主题

#### 1. 波特率、校验位与停止位：全总线参数一致原则

同一条 RS-485 物理总线上所有设备必须配置完全一致的串口参数，且每台从站的 **站地址（Slave ID：`1–247`）唯一**（`0` 为广播地址，仅用于部分写指令，从站不回响应）。

| 参数 | 常见取值 | 现场常见陷阱 |
| :--- | :--- | :--- |
| **波特率（Baud）** | `4800 / 9600 / 19200 / 38400 / 115200` | 老电表常默认 `9600`；长距离布线不宜强行拉到 `115200` |
| **数据位（Data Bits）** | `8`（RTU 固定 8 位） | Modbus ASCII 才是 7 位 |
| **校验位（Parity）** | `N`（无）/ `E`（偶）/ `O`（奇） | 部分施耐德/西门子/ABB 仪表出厂为 **`8E1` 偶校验**，误配 `8N1` 直接无响应 |
| **停止位（Stop Bits）** | `1` 或 `2` | 按标准，无校验 `N` 常配 2 停止位（`8N2`）或兼容 `8N1`；奇偶校验配 1 停止位（`8E1`） |

**常见错误 vs 正确做法**：新购 5 块同款电表未经预配置全部同时接入总线，默认站地址都是 `1`，主站查询 `01` 时 5 块表同时回包发生总线碰撞。正确做法是：**逐台单独接上配置工具修改站地址为 `1..5` 并贴标签后再并入总线**。

**实操**：根据某项目配置要求（12 块 `9600 8E1` 电表 + 3 台 `9600 8N1` 温控器），说明为什么它们不能直接混挂在同一条网关 RS-485 端口上（需分两路串口或统一改参）。

#### 2. 隔离与防雷浪涌：保护网关与电脑串口

工厂不同配电柜的地线电位在大型感性负载启停时可能瞬间相差数伏到数十伏。如果直接用无隔离小板接通两处地电位，地环流与瞬态浪涌（ESD / EFT / 雷击感应）会瞬间击穿网关 `UART` 芯片，甚至顺着 USB 线烧毁笔记本主板。

**工业隔离 485 接口三级防护**：
1. **电源隔离**：使用隔离 DC-DC（典型隔离耐压 `1500–2500 Vrms`）给 485 侧单独供电。
2. **信号隔离**：光耦或数字磁耦隔离 `TX / RX / DE` 信号线。
3. **前端浪涌保护**：气体放电管（GDT）+ 自恢复保险丝（PPTC）+ **TVS 瞬态抑制二极管**（如 SM712 专用于 RS-485 非对称耐压保护）。

| 场景 | 推荐硬件 | 风险等级 |
| :--- | :--- | :---: |
| 桌面两块低压开发板对测 | 普通 TTL 转 485 模块（3.3V） | 低 |
| 现场配电柜调试电表/PLC | **工业隔离型 USB-485 + TVS 防护** | 必要 |
| 跨楼宇/户外长距离总线 | 工业隔离网关 + 外置 485 防雷器 | 高 |

**实操**：核查项目 BOM 表，明确 RS-485 通信口是否具备电源/信号双隔离与 TVS 标识。

### 第 4 课 `【核心必学】` 无真表也能练：用 Python `pymodbus` 搭建本地模拟从站

离线开发阶段不需要采购真实 PLC 与三相电表，可以用 Python 启动一个本地 Modbus TCP 从站模拟器，完整验证寄存器读取、浮点解码、异常码处理与断网缓存逻辑。*注：`pymodbus` 3.x API 随小版本演进，具体参数名以官方最新文档为准。*

```python
# sim_slave.py — 本地只读实验用 Modbus TCP 模拟从站 (监听 127.0.0.1:5020)
import struct
from pymodbus.datastore import ModbusSequentialDataBlock, ModbusSlaveContext, ModbusServerContext
from pymodbus.server import StartTcpServer

# 把电压 220.5V 按 IEEE-754 float32 (ABCD 大端) 拆成 2 个 16-bit 寄存器
v_hi, v_lo = struct.unpack(">HH", struct.pack(">f", 220.5))

# 40001..40005 对应 0-based 偏移 0..4
# [0]=温度×10 (253 -> 25.3℃), [1]=湿度×10 (580 -> 58.0%), [2..3]=电压float, [4]=运行状态(1)
hr_values = [253, 580, v_hi, v_lo, 1] + [0] * 15

store = ModbusSlaveContext(
    hr=ModbusSequentialDataBlock(0, hr_values),
    zero_mode=True,
)
context = ModbusServerContext(slaves={1: store}, single=False)

if __name__ == "__main__":
    print("Modbus TCP mock slave listening on 127.0.0.1:5020 (unit=1)")
    StartTcpServer(context=context, address=("127.0.0.1", 5020))
```

**实操**：规划模拟器的 6 个业务寄存器映射（地址、类型、缩放系数、单位），并标记哪些可被模拟异常（如地址越界触发 `0x02`）。

## 阶段二：Modbus RTU / TCP 协议与字节解码（第 5–8 课）

### 第 5 课 Modbus 的 4 张数据表与地址偏移等 2 个连续主题

#### 1. Modbus 的 4 张数据表与地址偏移

Modbus 协议将设备数据抽象为 4 个独立地址空间：

| 存储区 | 读写权限 | 数据位宽 | 常见手册习惯编号（1-based） | 读功能码 | 写功能码（禁擅自对产线使用） |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **线圈（Coil）** | 读写 | 1 bit | `00001–09999` | `0x01` | `0x05`（单）/ `0x0F`（多） |
| **离散输入（Discrete Input）** | 只读 | 1 bit | `10001–19999` | `0x02` | 不支持 |
| **输入寄存器（Input Register）** | 只读 | 16 bit | `30001–39999` | `0x04` | 不支持 |
| **保持寄存器（Holding Register）** | 读写 | 16 bit | `40001–49999` | `0x03` | `0x06`（单）/ `0x10`（多） |

**“差 1”陷阱（0-based vs 1-based）**：
设备说明书写着“温度在寄存器 `40001`”，这是 **Modicon 惯例编号**（第一位 `4` 表示保持寄存器，后四位从 `0001` 起算）；而真正放进报文协议帧的起始地址是 **0-based 偏移 `0x0000`**。另一类厂家直接给十六进制偏移地址（如 `0x0100`），这时就不需要减 1。

**典型错误 vs 正确做法**：看到手册写 `40001` 就往报文填 `0x0001`，结果读到了相邻寄存器（错位 1 格或报 `0x02` 越界）。正确做法是先核对手册第一页说明（标注 `0-based / Protocol Address` 还是 `PLC Address`），并用已知特征值（如 `220V`、`50.0Hz`）交叉验证。

**实操**：按“读位用 `01/02`，读字用 `03/04`，最常用 `03` 保持寄存器”分类以下 4 个测点：急停反馈（只读开关量）、运行指令位、功率读数（只读浮点）、温度设定值。

#### 2. 逐字节拆解一帧 Modbus RTU 请求与响应

以读取站号 `01`、从协议地址 `0x0000` 起连续 `2` 个保持寄存器为例：

```text
请求帧（8 字节）：
  01      03      00 00      00 02      C4 0B
  │       │       └───┘      └───┘      └───┘
站地址   功能码  起始地址   寄存器数   CRC-16（低字节在前：0xC4 先发，0x0B 后发）

正常响应帧（9 字节）：
  01      03      04      00 FA      01 90      xx xx
  │       │       │       └───┘      └───┘      └───┘
站地址   功能码  字节数  reg[0]=250 reg[1]=400 CRC-16

异常响应帧（5 字节，功能码最高位置 1，0x03 | 0x80 = 0x83）：
  01      83      02      xx xx
  │       │       │       └───┘
站地址  错误码   异常码  CRC-16（0x02 = Illegal Data Address）
```

若厂家手册注明“温度倍率 `0.1 ℃`，湿度倍率 `0.1 %RH`”，则 `0x00FA = 250 → 25.0 ℃`，`0x0190 = 400 → 40.0 %RH`。如果数值代表有符号负数（如冷库 `-12.5 ℃`），必须按 **补码有符号 16 位整数（`int16`）** 解码（`0xFF83 = -125 → -12.5 ℃`），不能当 `uint16` 读成 `6541.1 ℃`。

**实操**：把十六进制值 `0xFF38` 分别按 `uint16` 和 `int16`（缩放 `0.1`）换算，验证负数温度解码差异。

### 第 6 课 CRC-16/MODBUS 校验实现与帧边界判断等 2 个连续主题

#### 1. CRC-16/MODBUS 校验实现与帧边界判断

RS-485 传输容易受脉冲干扰翻位，**CRC-16/MODBUS**（多项式反转 `0xA001`，初值 `0xFFFF`，结果 **低字节在前**）用于快速检错。

```python
def crc16_modbus(data: bytes) -> bytes:
    """计算 Modbus RTU CRC-16，返回低字节在前的 2 字节"""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x0001:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    return crc.to_bytes(2, byteorder="little")

frame_body = bytes.fromhex("01 03 00 00 00 02")
print((frame_body + crc16_modbus(frame_body)).hex(" ").upper())
# 输出: 01 03 00 00 00 02 C4 0B
```

**接收帧切分原则**：
- 理论上 RTU 依靠 `3.5 个字符时间` 静音间隔分帧；但在 Linux 串口缓冲、USB 转 485 或高负载下容易出现粘包/拆包。
- 健壮采集器应在接收后 **先按响应类型计算预期长度**（如 `0x03` 响应长度为 `5 + byte_count`，异常响应为 `5`），**最后校验 CRC-16**，校验失败直接丢弃该帧并累加 `crc_error_count` 监控指标。

**实操**：修改示例输入中的任意 1 位，运行或手算观察 CRC-16 是否完全改变；在顶部工具验证 `01 03 00 00 00 02` 对应校验码为 `C4 0B`。

#### 2. 大小端与字节序：`ABCD / CDAB / BADC / DCBA

一个保持寄存器为 16 位（2 字节），而工业仪表中的有功电量、电压、功率常用 **IEEE-754 32 位浮点数（`float32`）** 或 32 位整数（`int32/uint32`），占用连续 **2 个寄存器（4 字节：`A B` 与 `C D`）**。

```python
import struct

def decode_float32(reg_hi: int, reg_lo: int, order: str = "CDAB") -> float:
    raw = reg_hi.to_bytes(2, "big") + reg_lo.to_bytes(2, "big")  # [A, B, C, D]
    a, b, c, d = raw[0:1], raw[1:2], raw[2:3], raw[3:4]
    mapping = {
        "ABCD": a + b + c + d,  # 大端（高字在前，高字节在前）
        "CDAB": c + d + a + b,  # 字交换（工控电表与 PLC 最常见）
        "BADC": b + a + d + c,  # 字节交换
        "DCBA": d + c + b + a,  # 小端
    }
    return struct.unpack(">f", mapping[order])[0]

# 示例验证（220.5V 的 ABCD 寄存器为 0x435C, 0x8000；CDAB 存放为 0x8000, 0x435C）
print(decode_float32(0x8000, 0x435C, "CDAB"))  # 220.5
```

**现场快速定位法**：当解析出 `2.3e-41`、`1.8e+38`、`NaN` 或极大乱数时，先检查两项：① 起始地址是否错位 1 个寄存器（拼到了前一个值的低字和后一个值的高字）；② 依次尝试 `ABCD / CDAB / BADC / DCBA` 对比已知现场量级（如市电电压约 `220V`、频率约 `50Hz`）。

**实操**：针对寄存器 `[0x8000, 0x435C]` 分别用 4 种字节序解码，确认只有一种落在合理市电电压区间。

### 第 7 课 Modbus TCP vs Modbus RTU（MBAP 报文头与端口安全）等 2 个连续主题

#### 1. Modbus TCP vs Modbus RTU（MBAP 报文头与端口安全）

Modbus TCP（默认端口 **`502`**）直接复用 TCP 的可靠性校验，因此去掉了末尾 2 字节 CRC-16，并在 PDU 前面加上 **7 字节 MBAP 头**：

```text
|  事务 ID (2B)  | 协议 ID (2B: 00 00) | 长度 (2B) | 单元 ID (1B) | 功能码 (1B) | 数据 (NB) |
|<-------------------- 7 字节 MBAP 头 ---------------------->|<--------- PDU --------->|
```

- **事务 ID**：由主站递增填写，从站原样带回，用于在同一 TCP 连接上匹配请求与响应（避免乱序串包）。
- **单元 ID（Unit ID）**：直连 TCP PLC 时通常为 `0x01` 或 `0xFF`；经 **Modbus TCP-to-RTU 串口网关** 转发时，用于指定挂在背后 RS-485 上的具体站地址。

**安全红线**：Modbus TCP **原生无加密、无账号密码、无权限区分**。任何能连上 `502` 端口的客户端都可直接读取全表甚至写控制寄存器。因此 `502` **严禁暴露至公网或办公 Wi-Fi**，必须限制在 OT 内网 VLAN 或经 VPN/防火墙白名单访问。

**实操**：比对 RTU 帧与 TCP 帧的差异字节，画出二者分别在串口与以太网上的封装结构。

#### 2. Python `pymodbus` 工业只读采集器与批量合并读

频繁单点读取会给 PLC 通信口与 RS-485 总线带来极高开销。将相邻寄存器合并为一次批量读（单次 `0x03` 协议上限通常为 **125 个寄存器**），吞吐可提升数倍。

```python
# collector_readonly.py — 只读批量采集与异常分类示例（pymodbus 3.x）
import time
from pymodbus.client import ModbusTcpClient
from pymodbus.exceptions import ModbusException

def read_batch_safe(client: ModbusTcpClient, start: int, count: int, unit: int = 1):
    # 严格只读接口；注意不同 pymodbus 3.x 小版本中参数名为 slave 或 device_id，以安装版本为准
    rr = client.read_holding_registers(address=start, count=count)
    if rr.isError():
        raise RuntimeError(f"Modbus exception response: {rr}")
    return rr.registers

def main():
    client = ModbusTcpClient("127.0.0.1", port=5020, timeout=2.0, retries=1)
    if not client.connect():
        raise ConnectionError("Cannot connect to Modbus TCP endpoint")
    try:
        for _ in range(3):
            try:
                regs = read_batch_safe(client, start=0, count=5, unit=1)
                print({"temp_c": regs[0] / 10.0, "humi_pct": regs[1] / 10.0, "run": regs[4]})
            except (ModbusException, RuntimeError, OSError) as exc:
                print(f"read failed: {exc}")
            time.sleep(1.0)
    finally:
        client.close()

if __name__ == "__main__":
    main()
```

**常见错误 vs 正确做法**：
- 错误：为了读地址 `0, 2, 4, 8, 12` 连续发 5 次单点请求；或跨过一段设备不支持的空洞地址导致整批返回 `0x02`。
- 正确：根据点表与手册“可读连续块”分组，最大空洞允许阈值（如 ≤ 10 寄存器且确认允许读）内合并读取，超出上限（125 字）自动拆批。

**实操**：设计合并分组逻辑：若待读地址为 `0–5`、`8–12`、`200–204`，且允许最大空洞为 `10`，应分成几批发起请求？

### 第 8 课 `【进阶精通】` 串口轮询调度：超时、离线降级与慢设备隔离

一条 RS-485 总线上挂 15 台电表时，若 3 号表断电检修而采集器对每台都死等 `timeout=2s` 且 `retries=3`，仅 3 号表就会阻塞整条总线 `6 秒`，拖垮其余 14 台正常电表的实时性。

**健康度退避调度策略**：
- 为每台从站维护状态 `{fail_count, next_poll_ts, state: ONLINE | DEGRADED}`。
- 连续失败达到阈值（如 `3` 次）后，切入 `DEGRADED` 状态，将轮询周期从 `1s` 退避至 `30s`（或 `60s`）。
- 一旦某次探活成功，立即清零 `fail_count` 并切回 `ONLINE`。
- 同一次轮询间保留 **帧间静默（如 20–50 ms）**，避免慢速老仪表尚未释放总线就被下一帧打断。

```python
import time

class DeviceScheduler:
    def __init__(self, slave_id: int, normal_interval=1.0, degraded_interval=30.0):
        self.slave_id = slave_id
        self.normal_interval = normal_interval
        self.degraded_interval = degraded_interval
        self.fail_count = 0
        self.next_poll = 0.0

    def due(self, now: float) -> bool:
        return now >= self.next_poll

    def record_result(self, ok: bool, now: float):
        if ok:
            self.fail_count = 0
            self.next_poll = now + self.normal_interval
        else:
            self.fail_count += 1
            interval = self.degraded_interval if self.fail_count >= 3 else self.normal_interval
            self.next_poll = now + interval
```

**实操**：按单帧通信 + 超时估算：10 台表正常轮询一圈需 `0.5s`，1 台离线且采用 `timeout=0.5s, retries=1` 无退避 vs 有退避，分别计算正常表的最差刷新周期。

## 阶段三：OPC UA 与 MQTT Sparkplug B（第 9–11 课）

### 第 9 课 为什么现代工厂从 Modbus 升级到 OPC UA？等 2 个连续主题

#### 1. 为什么现代工厂从 Modbus 升级到 OPC UA？

| 维度 | Modbus RTU/TCP | OPC UA |
| :--- | :--- | :--- |
| 数据语义 | 无语义（只有 `40001 = 253`） | 树状信息模型（名称、类型、工程单位、描述、访问权限） |
| 通信机制 | 仅主站轮询（低效） | 支持 **订阅（Subscription）与变化上报（MonitoredItem）** |
| 原生安全 | 无加密、无认证 | X.509 证书双向认证 + `SignAndEncrypt` TLS 级加密 |
| 跨平台互操作 | 需人工维护大量 CSV 点表 | 支持配套规范（Companion Specs，如 PLCopen、Euromap） |
| 硬件开销 | 极小（8 位单片机可跑） | 较重（通常需 Linux/工控机或中高端 PLC） |

**工程定位**：老电表、温控仪与传感器继续用 Modbus 采集（南向成本低），边缘网关完成语义建模后统一向上暴露 **OPC UA Server** 或转发 **Sparkplug B**，供 SCADA/MES/ERP 消费。

**实操**：举出 2 个“新厂产线 PLC 优先直接开 OPC UA，而不优先导出几百个 Modbus 寄存器”的维护原因。

#### 2. OPC UA 安全策略与证书管理要点

OPC UA 默认端口为 **`4840`**，生产环境应选择 **`Basic256Sha256` + `SignAndEncrypt`** 安全模式并配独立用户名/密码或证书登录。

**初次对接常见报错排查顺序**：
1. `BadSecurityChecksFailed` / 证书不受信任：检查客户端与服务端各自证书目录中的 `rejected/` 与 `trusted/`，确认对端公钥证书（含有效期、URI / SAN 主机名匹配）后显式移入信任库。
2. `BadUserAccessDenied`：核查账号对目标 NodeId 是否具备只读浏览权。
3. 发现 Endpoint URL 指向内网不可达主机名：PLC 常返回机器内部主机名而非网关可见 IP，需在客户端配置地址覆盖或 DNS/hosts 映射。

**安全红线**：生产环境禁用 `SecurityPolicy#None` + `Anonymous` 裸奔配置；`4840` 端口禁止直接暴露至互联网。

**实操**：用 UaExpert（或开源 `asyncua`）连接本地测试服务端，演练一次“先拒绝陌生证书 → 核对指纹 → 加入 Trusted List → 建立加密订阅”的流程。

### 第 10 课 MQTT Sparkplug B：给工业 MQTT 装上规范骨头等 2 个连续主题

#### 1. MQTT Sparkplug B：给工业 MQTT 装上规范骨头

传统自定义 MQTT 主题缺乏统一命名、上下线契约和元数据描述，导致多个平台对接时需要逐一协商 JSON 格式。**Sparkplug B** 在 MQTT 之上定义了工业级规范：

- **统一主题格式**：`spBv1.0/{group_id}/{message_type}/{edge_node_id}/{device_id}`
- **核心消息类型**：
  - `NBIRTH` / `DBIRTH`：网关/设备上线时发送“出生证明”，完整宣告测点名称、数据类型与初值。
  - `NDATA` / `DDATA`：正常运行期间仅发变化的测点值（Protobuf 二进制压缩，大幅省带宽）。
  - `NDEATH` / `DDEATH`：利用 MQTT **LWT 遗嘱消息** 在掉线时自动宣告离线（附 `bdSeq` 防旧遗嘱覆盖新上线状态）。
  - `NCMD` / `DCMD`：云端向网关/设备下发受控指令。

**典型错误 vs 正确做法**：使用普通 MQTT 时，设备掉线后上位机依然显示最后一次 `25℃`；Sparkplug B 通过强制的 `NDEATH` 遗嘱机制让 SCADA/历史库能精确标记该时段数据质量为 **Bad/Stale**。

**实操**：对照 `spBv1.0/factory_a/DDATA/gw_01/meter_03`，标出主题各字段的职责。

#### 2. 点表配置化（JSON/YAML/CSV）：换厂不改代码

工业项目通常面临“每家工厂仪表品牌与寄存器地址都不同”。将协议解析与业务代码解耦，全部驱动由 **点表（Tag Map）** 完成：

```csv
device_id,slave_id,tag,fc,addr,dtype,byte_order,scale,unit,deadband_pct,heartbeat_s
meter_01,1,voltage_a,3,0,float32,CDAB,1.0,V,0.5,60
meter_01,1,current_a,3,2,float32,CDAB,1.0,A,1.0,60
meter_01,1,active_power,3,4,float32,CDAB,0.001,kW,1.0,60
meter_01,1,temp_c,3,10,int16,ABCD,0.1,C,0.5,120
```

**点表版本治理**：
- 点表随现场改造纳入 Git 管理并包含 `schema_version` 与 `updated_at`。
- 网关启动时先做严格 Schema 校验（检查重复 `tag`、非法 `fc`、`scale == 0`、`addr` 越界），校验不通过拒绝加载并回退至上一份健康点表。

**实操**：补充两行 CSV 点表：一个无符号累计电能（`uint32`，`ABCD`，倍率 `0.01 kWh`）和一个运行状态位（`fc=1`，`bool`）。

### 第 11 课 `【进阶精通】` 数据清洗与变位上报（Deadband 死区）

传感器在稳态运行时会产生微幅底噪（例如 `10.01A ↔ 10.02A`）。若每次轮询都上云，不仅浪费 4G 流量，也会让时序库充满低价值冗余点。

**变位上报 + 心跳兜底规则（Report by Exception）**：
- **模拟量**：`|new_val - last_reported_val| >= deadband`（绝对死区或量程百分比死区），立即上报。
- **开关量/故障位**：任何状态翻转（`0→1` 或 `1→0`）**零死区立即上报**。
- **心跳保活**：即使值完全不变，超过 `heartbeat_s`（如 60–300s）也强制补报 1 条，用于确认采集链路存活。
- **脏值拦截**：拦截明显越限值（如室温报 `9999℃` 或 `NaN`），打质量戳 `quality=BAD` 而不覆盖业务曲线均值。

**实操**：分别为“锅炉压力（量程 0–1.6 MPa）”“车间电表累计电量（单调递增）”“安全门状态”设定死区与心跳策略。

## 阶段四：边缘网关架构、断网续传与网络安全（第 12–14 课）

### 第 12 课 边缘网关核心架构：采集线程 → 本地库 → 上报线程等 2 个连续主题

#### 1. 边缘网关核心架构：采集线程 → 本地库 → 上报线程

将南向采集与北向网络上报通过本地持久化队列彻底解耦：

```text
[采集线程] ──读 RS-485/TCP──► [清洗与死区] ──批量写──► [SQLite WAL
  环形缓存] ──批量读+限速──► [上报线程] ──MQTTS 8883──► [云端]
▲ │
└────────── ACK 成功才标记已传 ◄────────┘
```

##### SQLite 缓存建表与 WAL 配置示例

```sql
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;

CREATE TABLE IF NOT EXISTS telemetry_queue (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts_ms INTEGER NOT NULL,
    device_id TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    uploaded INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_queue_uploaded ON telemetry_queue(uploaded, id);
```

**容量粗算**：假设每秒产生 `50` 个测点，按 JSON 压缩/聚合后每条记录约 `200 B`，每天约 `50 × 200 × 86400 ≈ 864 MB`（若按 5–10s 批量攒包或死区过滤，往往仅需 `50–150 MB/天`）。工业网关预留 `4–8 GB` 专用数据分区即可稳定缓存数天到数周断网数据。

**实操**：按自己拟对接工厂的设备数、采集频率与死区估算 72 小时断网所需的本地磁盘空间。

#### 2. 断网补传与边缘存储保护（延长 eMMC/SD 寿命）

工控盒子常使用 eMMC、SD 或工业级 SLC/pSLC Flash，频繁小事务 `fsync` 会加速写放大与寿命衰减，磁盘打满则会导致系统无法写入日志与重启故障。

**四项存储保护机制**：
1. **内存攒批落盘**：采集数据先入内存队列，攒满 `100 条` 或每 `5 秒` 用单个 SQLite 事务批量写入。
2. **补传限速**：网络恢复后按 `FIFO`（先旧后新）或“最新优先 + 历史低速补传”发往云端，例如限速 `50–200 msg/s`，避免瞬间灌爆刚恢复的 4G 带宽或云端 Broker。
3. **容量水位线保护**：定期检测剩余磁盘空间（如 `> 80%` 先清理已上传记录并执行增量回收；`> 90%` 按策略淘汰最旧未传历史并上报告警，**绝不写崩根分区**）。
4. **分区隔离**：操作系统只读或独立根分区，缓存队列与日志独立挂在 `/data` 分区。

**实操**：对比“断网恢复后优先传最新实时值（让大屏先恢复）+ 后台低速补历史”与“死等按旧序补传完再发新数据”的业务体验差异。

### 第 13 课 IT / OT 网络分区与工业防火墙（普渡模型简版）等 3 个连续主题

#### 1. IT / OT 网络分区与工业防火墙（普渡模型简版）

工厂办公电脑收发的邮件、浏览器下载与外部 U 盘是高风险攻击入口，绝不能与产线 PLC 共用同一扁平交换网段。

```text
[Level 4 · 企业 IT/云端]   MES / ERP / BI / 云平台
         ▲ (仅允许 DMZ 单向出站 TLS/MQTTS 8883，拒外部入站直连 OT)
         │  [工业防火墙 / ACL]
[Level 3 · DMZ 边缘层]     双网卡边缘网关 / Jumpbox 堡垒机
         ▲ (仅放行白名单 PLC IP 的只读 502/4840)
         │  [网闸 / VLAN 防火墙]
[Level 1-2 · OT 产线网]    PLC / SCADA / HMI / 智能电表 (严禁访问互联网)
```

**三条基本原则**：
1. 物理或严格 VLAN + ACL 隔离 OT 产线网与办公 IT 网。
2. 边缘网关采取 **双网卡隔离**（禁开内核 `ip_forward` 路由转发），由 OT 口只读采集、由 IT/DMZ 口仅向外发起加密出站连接。
3. 遵循最小权限：业务上仅需监测采集的工厂，防火墙策略只放行读方向且网关不配置任何写指令点位。

**实操**：核查一张工厂拓扑草图，标记哪些跨网通信端口属于危险直通（例如从办公 Wi-Fi 直连 PLC `502` 端口）。

#### 2. 边缘计算规则：断网本地辅助与硬件安全边界

边缘网关可以在本地运行轻量规则（如检测超温后触发警示灯、记录故障前后 30 秒高密快照、计算设备开机率 OEE），即便断网也可就地响应。

**安全功能边界（不可逾越）**：

| 功能类别 | 正确承载层 | 原因 |
| :--- | :--- | :--- |
| 急停按钮、安全光栅、双手按钮、安全门互锁 | **硬接线安全继电器 / 安全 PLC** | 确定性毫秒级失效安全（Fail-Safe） |
| 过压、过流、过温硬件跳闸保护 | **断路器 / 热继电器 / PLC 联锁** | 不依赖操作系统调度与软件稳定性 |
| 能耗超限预警、维护提醒、趋势统计 | **Linux 边缘网关 / SCADA / 云端** | 允许秒级延迟、偶发重启不影响人身安全 |

**实操**：举出 1 个误将保护逻辑放进网关 Python 脚本可能导致后果的例子（如进程 OOM 崩溃或 GC 停顿时无法触发关断）。

#### 3. 工业现场 NTP 对时：统一事件因果时序

当车间多台网关与 PLC 的时钟偏差超过几十秒，跳闸故障复盘时根本无法分辨“是先过压报警还是先冷却水中断”。另外，TLS/X.509 证书有效期校验也依赖大致准确的系统时间。

**离线内网时间同步方案**：
1. 在厂区核心机房/IT 侧部署 **本地 NTP 服务器**（推荐 `chrony`，允许同步上级 GPS/北斗授时或企业时钟源）。
2. 全厂网关配置指向内网 NTP IP，并携带 **硬件 RTC 纽扣电池**，保证无外网断电重启后时间不回退到 `1970-01-01`。
3. 采集与存储层面统一采用 **UTC 毫秒时间戳（`ts_ms`）**，仅在前端大屏/报表展示层按当地时区（`Asia/Shanghai`）转换。

```bash
# 查看网关 chrony 时间同步偏移状态
chronyc tracking
chronyc sources -v
```

**实操**：列出若网关时间错误停留在 `2020-01-01`，对 MQTTS TLS 连接和时序数据库 TTL 清理分别会造成什么异常。

### 第 14 课 `【进阶精通】` 网关远程运维、日志轮转与监控指标

面对跨地区部署的数十台边缘网关，不能依赖每次故障都出差现场接串口线。需要建立三层可观测体系：

1. **结构化日志 + `logrotate`**：限制单日志文件上限与保留份数（如单文件 `20 MB`、保留 `5` 份压缩），防止异常重连循环刷爆磁盘。
2. **远程安全运维通道**：通过 **WireGuard / VPN + 堡垒机 + 证书 SSH 登录** 访问，严禁把 `22` 端口直接暴露公网。
3. **网关健康自检指标**（随心跳上报）：`cpu_pct`、`mem_pct`、`disk_used_pct`、`sqlite_queue_depth`、`last_success_read_ts`、`crc_error_rate`、`timeout_count`、`ntp_offset_ms`。

**实操**：为远程排查“3 号配电柜数据断流 10 分钟但网关在线”选出最先要查看的 3 个网关指标。

## 阶段五：综合案例与现场交付清单（第 15 课）

### 第 15 课 综合实战：把 10 块智能电表接入云端能耗大屏等 2 个连续主题

#### 1. 综合实战：把 10 块智能电表接入云端能耗大屏

完整端到端工程链路与职责划分：

```text
10 块三相智能电表 (站号 1–10，手拉手 RVSP 屏蔽双绞，首尾 120Ω，9600 8N1)
      │  RS-485 隔离接口
工业边缘网关 (点表 CSV 驱动 + 批量读 + CDAB 浮点解码 + 死区过滤 + SQLite WAL 断网缓存)
      │  MQTTS 8883 (TLS + 一机一密 / Sparkplug B)
EMQX 集群 + 规则引擎 (异常过滤 + 路由)
      │  批量 Bulk Insert
TDengine / TimescaleDB (原始 30 天 + 15min/日降采样)
      │
峰谷平电费统计与需量预警看板
```

**可复用性设计**：若后续扩展为“空压机 + 空调 + 温湿度 + 水表”，只需新增对应设备的 CSV 点表与死区参数，网关采集框架、缓存补传、TLS 上云与数据库入库流水线 100% 复用。

**实操**：写出电表“正向有功总电量”与“实时三相电流”在死区规则与聚合统计函数（`LAST/MAX-MIN` 差值 vs `AVG`）上的区别。

#### 2. 工厂现场实施交付与验收清单

现场调试前做好工器具与文档准备，可避免反复返工：

| 类别 | 必备物品 |
| :--- | :--- |
| **硬件调试工具** | 工业隔离型 USB-485 调试器 ×2、120Ω 精密电阻包、万用表、便携网线与转接头、标签机、压线钳与冷压端子 |
| **软件环境** | 离线 Python/`pymodbus` 采集与模拟器、Modbus Poll/UaExpert/Wireshark、内网 NTP/SSH 客户端 |
| **受控文档** | 经业主签字确认的《点表与只读边界确认单》、现场接线拓扑图、设备站地址台账 |

**现场施工单步验收法**：
1. 断电确认与安全交底（强电柜由持证电工配合）。
2. 先拆下干线，用隔离 USB-485 **单台测试**站号 1 仪表（验证参数、地址、读数、倍率、字节序），拍照留档（仪表设置页 + A/B 端子线序）。
3. 依次并入第 2..N 台仪表，每并入一台观察总线 CRC 错误率与单圈轮询耗时。
4. 切回边缘网关验证断网缓存（拔网线 5 分钟 → 恢复后确认队列清空且时间戳连续）。
5. 交付配置备份、回滚方案、密码/证书清单与运维联系人。

**实操**：编制一页属于自己的《IIoT 现场实施调试包与单台联调验收记录表》。

##### Lv1｜零基础最小版（10 分钟跑通）

做什么：用 Python 3.12+ 标准库计算 Modbus RTU 帧 CRC、拼出读保持寄存器请求，并正确解码带符号温度寄存器，先把现场最常见的字节序和负数坑跑通。

1. 建文件并确认版本：
```powershell
mkdir modbus-rtu-lab
cd modbus-rtu-lab
python --version
```

2. 保存 `modbus_rtu.py`：
```python
import struct


def crc16_modbus(data: bytes) -> int:
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            # 多项式0xA001是Modbus CRC16的反射表示
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc & 0xFFFF


def read_holding_request(unit: int, start: int, count: int) -> bytes:
    # 功能码03读取保持寄存器，地址与数量用大端序
    body = struct.pack(">BBHH", unit, 0x03, start, count)
    return body + struct.pack("<H", crc16_modbus(body))


def decode_signed_16(high: int, low: int, scale: float = 0.01) -> float:
    # 温度寄存器是有符号16位，不能按无符号解释
    raw = struct.unpack(">h", bytes([high, low]))[0]
    return raw * scale


request = read_holding_request(unit=1, start=0, count=2)
temp = decode_signed_16(0xFE, 0x0C)
print(f"request={request.hex()} temp={temp:.2f}C signed_ok={temp < 0}")
```

3. 运行：
```powershell
python modbus_rtu.py
```

预期输出：`request=010300000002c40b temp=-5.00C signed_ok=True`。请求帧末尾 `c40b` 是小端 CRC，`0xFE0C` 按有符号数解释为 `-500`，乘倍率 0.01 得到 `-5.00°C`。

故意改错：把 `struct.unpack(">h", ...)` 改成 `">H"`，输出变成 `temp=650.36C`。报错现象是负温度被读成 650°C 高温，原因是把有符号寄存器当无符号；修法是按设备手册确认有符号/无符号、字节序和倍率，并用负值样例做点表验收。

##### Lv2｜进阶升级（正规大厂分层结构）

```text
iiot-edge-gateway/
├── drivers/       # RS-485、串口超时、重试与隔离
├── protocol/      # Modbus RTU/TCP 点表与字节序
├── points/        # 只读点表、倍率与品质位
├── gateway/       # OPC UA 暴露与 MQTT 上云
├── cache/         # SQLite WAL 断网续传队列
├── security/      # 写操作白名单、审计与证书
└── docs/          # 现场验收、LOTO 与回滚手册
```

职责边界：`drivers` 只管串口时序，`protocol` 只编解码，`points` 保存经业主签字的点表；默认只读，任何写操作必须经 `security` 白名单、量程夹紧和审计后才允许下发。

关键增量：给写寄存器加默认只读、地址白名单、上下限夹紧和审计日志，避免误把调试脚本接到生产 PLC 改坏设定值。

```python
class WriteGuard:
    def __init__(self, limits: dict[tuple[int, int], tuple[int, int]],
                 read_only: bool = True) -> None:
        self.limits = limits
        self.read_only = read_only
        self.audit_lines: list[str] = []

    def write_register(self, unit: int, address: int, value: int) -> bool:
        # 默认只读，未登记在点表中的地址一律拒绝写入
        key = (unit, address)
        if self.read_only or key not in self.limits:
            return False
        low, high = self.limits[key]
        # 写入前按点表上下限夹紧，并记录审计日志
        safe_value = max(low, min(high, value))
        self.audit_lines.append(f"unit={unit} addr={address} value={safe_value}")
        return True


readonly = WriteGuard({(1, 40001): (18, 26)})
print(readonly.write_register(1, 40001, 99))
guard = WriteGuard({(1, 40001): (18, 26)}, read_only=False)
print(guard.write_register(1, 40002, 20))
print(guard.write_register(1, 40001, 99))
print(guard.audit_lines[-1])
```

预期输出：依次为 `False`（默认只读）、`False`（地址未登记）、`True`（白名单内允许写）和审计行 `unit=1 addr=40001 value=26`，说明超限值被夹紧到 26 而不是原样写入。

##### Lv3｜准上线加固（Production Readiness Gate）

- 物理层：RS-485 采用手拉手菊花链，禁止星型分支，首尾各并 120Ω 终端电阻，屏蔽层单端接地；调试器与网关做电气隔离，长距离现场核查 A/B 极性、共地与浪涌保护。
- 协议与轮询：统一波特率、数据位、校验位和站号，单条串口总线严格串行轮询，超时后释放总线再发下一帧；点表标明功能码、寄存器地址基准、字节序、倍率、单位、只读/可写和量程。
- 写入护栏：默认只读；写操作必须有业主签字白名单、上下限夹紧、防重入、二次确认和审计日志，禁止把调试用的批量写脚本带进生产，220V/380V 柜内作业须持证电工按 LOTO 流程执行。
- 北向安全：OPC UA 启用 TLS、证书信任链和 RBAC，Modbus TCP `502`、OPC UA `4840` 只监听受控内网；禁止把 PLC/网关端口映射到公网，日志脱敏并限制访问来源。
- 断网与品质位：断线、超时、CRC 错误和传感器无效值都要写品质位 `BAD`，安全策略按设计归零；SQLite WAL 缓存设容量上限并按原始时间戳补传，过期控制命令直接丢弃。
- 验收与回滚：单台仪表先验收再加入总线，记录 CRC 错误率、轮询周期、带宽占用和断网补传结果；配置、证书和点表版本化并可回滚，交付点表字典、拓扑图和故障排查手册。

可测验收：① 并入第 8 台仪表后 24 小时轮询 CRC 错误率低于 0.1%，断网 5 分钟恢复后数据时间戳连续；② 向未授权地址写入 20 次全部被拒，超限值被夹紧且审计日志可按时间检索。
简历写法：交付 8 台仪表 RS-485/Modbus 网关与 OPC UA 上云，实现默认只读与写入白名单，断网 5 分钟补传零丢失、未授权写入拦截率 100%。

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A：Modbus 常见异常码速查

| 异常码 | 名称 | 常见原因与排查方向 |
| :---: | :--- | :--- |
| `0x01` | Illegal Function | 从站不支持该功能码（如读输入寄存器误用 `0x03`，改试 `0x04`） |
| `0x02` | Illegal Data Address | 地址越界或 0-based/1-based 差 1；批量读跨越了不支持的空洞地址 |
| `0x03` | Illegal Data Value | 读取数量超协议上限（常见 125 个保持寄存器）或写入值越界 |
| `0x04` | Slave Device Failure | 从站内部硬件/传感器故障或正在处理耗时操作 |
| `0x06` | Slave Device Busy | 从站忙于上一条指令，需加大帧间隔后重试 |

#### 附录 B：RS-485 与工业协议默认基准速查

- **常用串口默认参数**：`9600 8N1`、`9600 8E1`（西门子/施耐德部分型号常见偶校验）或 `19200 8E1`。
- **常用端口**：Modbus TCP **`502`**，OPC UA **`4840`**，MQTTS **`8883`**，SSH **`22`**（均禁公网直曝）。
- **经验线长**：低波特率（如 `9600 bps`）使用合格屏蔽双绞线时可达数百至约 `1200 m`，随波特率提升或强干扰环境显著缩短（长距或高干扰可加 485 中继器或改用光纤）。

#### 附录 C：工业安全与合规核查 6 条

- [ ] 采集默认只读；确需写控制须具备书面授权、权限隔离、量程校验与操作审计
- [ ] `502`、`4840`、`22`、`1883` 端口均禁止暴露至公网
- [ ] 产线 OT 网与办公 IT 网已做物理隔离或严格 VLAN/防火墙 ACL 隔离
- [ ] 生命安全急停与设备硬件保护保留在安全继电器/PLC 层，不交由网关软件承担
- [ ] 配电柜接线遵守停电验电、挂牌上锁（LOTO），由持证电工操作
- [ ] 网关固件、点表、TLS 证书变更均留有版本备份与回滚路径

#### R3 定向补强 · iiot-modbus-rs485-opcua-gateway-course

##### 反适用边界：什么时候不要用
Modbus 传统协议常无认证/加密且写保持寄存器可能直接改变阀门/频率，工业现场写操作必须改用锁牌、隔离台架、经授权的 PLC 模拟器和最小权限网关，严禁在学习中连真实生产线。RS-485 是物理总线，半双工下轮询与超时决定吞吐；共地、终端、屏蔽与布线错误不会靠软件修复。OPC UA 虽支持安全策略与证书，不等于设备本身可信，证书过期/时钟错误会断联；浏览所有节点不意味着读传感器，标签单位与字节序需用设备手册核对。数据网关不是急停系统的替代品，工业安全/功能安全需专业工程与标准。
实验只在模拟从站/电池供电教学装置进行：固定波特率/校验/站号，读保持寄存器并解释 16/32 位与寄存器顺序，先读后写测试；观察 CRC 错、超时、重放与网关缓存。报告写清 PLC 型号假设、变量表、权限、隔离、异常与未验证项，不以一个轮询成功截图声称可接入工厂。

## 工程要点与常用工具

### 一、3 条核心工程要点

1. **RS-485/Modbus 调不通先排 4 个源头**：A/B 线接反 → 校验位（`8N1` vs `8E1`）→ 地址差 1（`40001` vs `0`）→ CRC 低字节在前。
2. **浮点数解码异常先排两项**：起始地址错位 1 格 → 按 `ABCD / CDAB / BADC / DCBA` 依次核验已知量级（`CDAB` 最常见）。
3. **一次只变一个变量**：现场先用隔离调试器单测 1 台仪表跑通，再逐台并入总线并持续监控 CRC 错误率。

### 二、常见故障复盘与排查顺序

> 高频事故：将 20 台新表未经改址直接并线导致总线全瘫；用无隔离调试器直插配电柜烧毁笔记本主板 USB 口；将 `502` 端口映射公网引发外部扫描与误写风险。排查顺序：① 立即撤销任何外网端口映射；② 断开分叉只留 1 台最近仪表，使用隔离型 USB-485 单测；③ 逐项核对波特率/校验位/地址偏移/CRC；④ 单台稳定后逐台并入并观察 CRC 错误计数。

### 三、常用工具组合

- **隔离型 USB 转 RS-485 调试器**：带电源/信号隔离与 TVS 防浪涌，保护电脑与接口安全。
- **Modbus Poll / Slave 与 `pymodbus`**：离线模拟、报文逐字节分析与批量采集开发。
- **UaExpert**：OPC UA 模型浏览、证书信任与加密订阅验证。
- **Wireshark**：抓包解析 Modbus TCP（`502`）与 OPC UA（`4840`）通信异常。

> **落地顺序**：隔离线单台先通 → 校验 `8N1/8E1` 与 `CRC` → `CDAB` 核验浮点 → 点表死区解耦与 SQLite 落盘 → 单向 MQTTS/OPC UA 加密上云。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`Modbus`** | Modbus Protocol | 工业现场经典通信协议（常跑 RS-485 或 TCP） |
| **`RS-485`** | RS-485 | 抗干扰强的工业双绞线差分串口，可拉几百米挂多表 |
| **`TCP`** | Transmission Control Protocol | 可靠传输协议：先握手、丢包重传，适合网页和文件 |
| **`PLC`** | Programmable Logic Controller | 工厂产线耐干扰的工业控制大脑 |
| **`OPC UA`** | OPC Unified Architecture | 跨厂商工业物联网统一数据交换标准 |
| **`MQTT`** | Message Queuing Telemetry Transport | 物联网最常用的超轻量发布/订阅协议，省电省流量 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`TVS`** | Transient Voltage Suppressor | 瞬态抑制二极管：挡住接口浪涌静电的保护元件 |
| **`CSV`** | Comma-Separated Values | 逗号分隔纯文本表格，Excel 和代码都能直接读写 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`YAML`** | YAML Ain't Markup Language | 靠缩进表示层级的配置文件格式（Docker/K8s/CI 常用） |
| **`VLAN`** | Virtual Local Area Network | 虚拟局域网：用软件把交换机拆成多个隔离小网段 |
| **`SSH`** | Secure Shell | 加密远程登录协议，运维安全连进 Linux 服务器敲命令 |
| **`VPN`** | Virtual Private Network | 虚拟专用网络：在公网上拉一条加密隧道连回目标内网 |
