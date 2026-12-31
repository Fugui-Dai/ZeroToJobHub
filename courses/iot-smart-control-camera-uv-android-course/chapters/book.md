# 物联网智能硬件与 Android 手机控制实战：摄像头图传、紫外线监测、UV-C 安全联锁与智能开关（28 课 + 3 附录）


> **课程衔接导航**：如果你还没摸过万用表与电路，建议搭配 [低压电子电路基础](../electronics-circuits-foundation/电子电路与电工基础_芯片单片机物联网无人机必修.html) 与 [ESP32 零基础到精通](../esp32-arduino-micropython-zero-to-master-course/ESP32零基础到精通_Arduino与MicroPython双栈创客实战教程.html)；深入摄像头图传与语音可衔接 [ESP32-CAM 视觉图传与 AI 语音小智](../esp32-cam-ai-voice-xiaozhi-course/ESP32_CAM视觉图传与AI语音智能体_小智类实战精讲教程.html)；系统学 Android 界面与底层权限请同步阅读 [Android 应用开发零基础到精通](../android-app-zero-to-pro/Android应用开发入门到JetpackCompose实战教程.html) 与 [物联网 IoT 全链路](../iot-internet-of-things-course/物联网IoT_全链路零基础到工程教程.html)。

> **四条生命与合规红线（开课必读，绝不妥协）**
> 1. **220V 交流强电红线**：新手**严禁**在桌面或面包板上裸接 220V 市电！所有开关实验优先在 **5V/12V 低压直流 LED 或演示灯** 上完成；控制家用交流电器优先选用 **3C 认证成品智能插座**；确需弱电控强电时必须采用带光耦隔离的合规封闭箱体、保险丝、漏电保护器（RCD），并由持有应急管理部特种作业操作证的专业电工接线验收。
> 2. **UV-C 紫外辐射安全红线**：`254 nm`（或 `222 nm` 受控）UV-C 杀菌灯会对**眼睛和皮肤造成急性灼伤**。**严禁直视亮起的裸露灯管**，**严禁只用手机/软件开关去控制裸露 UV-C 灯**！真实设备必须采用「**门磁微动开关硬件串联切断线圈 + 人体感应雷达/PIR 秒断 + 撤离倒计时蜂鸣 + 硬件看门狗超时强制关断**」双重联锁。
> 3. **摄像头隐私与合法边界**：仅限监控自己拥有或经明确告知授权的家庭/实验空间，**严禁偷拍、窃听或未经授权接入他人摄像头**；严禁使用默认弱口令或将未加密 MJPEG/RTSP 端口裸露到公网。
> 4. **凭证与指令防重放安全**：Wi-Fi 密码、MQTT 账号密码、TLS 证书与 API Token 严禁硬编码进公开 Git 仓库或明文写死在 Android APK 中；危险执行器控制指令（如启动 UV-C）必须设置 **`Retained = false`**，并附带时间戳与 `ttl_s` 防重放过期时间。

## 阶段一：全景概念与安全红线（第 1–5 课）

### 第 1 课 `【零基础必修】` 这到底是不是物联网？用「智能消毒监控盒」一图看懂四层架构

实现**查看摄像头画面、采集紫外线强度、通过手机 App 控制开关**的完整链路，就属于典型物联网（IoT）应用。

**答案是肯定的：这不仅叫物联网（IoT，Internet of Things），而且是物联网最经典、最完整、最容易做成求职作品集的端到端形态！**

我们可以用人体来类比这套系统：
- **眼睛与皮肤（感知层 / 传感器）**：摄像头（采集画面）、紫外线传感器（测量 UV 强度）、门磁与人体雷达（判断有没有人靠近/箱门关没关）。
- **手和脚（执行层 / 开关）**：MOS 管开关、光耦继电器、固态继电器（SSR）、智能插座——负责真正把灯、风扇或紫外线灯打开/关掉。
- **大脑（端侧主控）**：ESP32 / ESP32-S3 / ESP32-CAM，负责读取传感器、执行安全联锁逻辑、连 Wi-Fi/蓝牙。
- **神经与传话筒（网络与协议层）**：局域网 Wi-Fi、BLE 蓝牙、MQTT 消息队列、HTTP/WebSocket。
- **遥控器与仪表盘（应用层）**：Home Assistant 网页看板、微信小程序，以及本课后半程要构建的 **Android 手机控制 App（Kotlin + Jetpack Compose）**。

在正式接第一根线之前，可先运行下面的 **100% 离线安全仿真实验室**，测试流程：启动 UV-C 倒计时 → 模拟“开门”或“有人闯入”→ 观察系统立即锁定断开 → 切换不同负载查该用哪种开关 → 生成一条规范的 Android Kotlin MQTT 控制指令。

<!-- WIDGET:iot_uv_switch_sim -->

> **主流开发工具 / IDE**：推荐使用 **Android Studio / IntelliJ IDEA**（官方推荐 Kotlin 开发环境），**勿用系统记事本编写代码**。

### 第 2 课 `【零基础必修】` 零基础硬件采购最小清单（百元低压沙盒版）

搭建前应**先用 5V/12V 安全低压器件跑通软件与安全联锁逻辑**，再考虑合规封装或成品插座联动，不要直接采购裸露 220V 模块和灯管。

| 模块角色 | 推荐低压实验件 | 大概参考价（以电商实时为准） | 选型注意事项 |
| --- | --- | --- | --- |
| 主控与摄像头 | `ESP32-S3-Sense` 或 `ESP32-CAM（带 PSRAM）` | 30–65 元 | **必选带 PSRAM 版本**，否则抓拍/图传极易爆内存 |
| 紫外线采集 | `LTR-390` 或 `VEML6075`（3.3V I2C） | 12–28 元 | 新手优先 I2C 数字口，比模拟口抗干扰强得多 |
| 模拟 UV-C 灯 | **5V 紫色 LED + 限流电阻**（实验替身） | 几元 | 写逻辑、做联调时绝对安全，绝不伤眼 |
| 人体存在感知 | `HC-SR501`（PIR）或 `LD2410`（24GHz 毫米波） | 8–22 元 | 静坐不动时 PIR 会漏检，**安全联锁优选毫米波雷达** |
| 门磁开关 | 有线磁控门磁（常闭 NC 型优先） | 3–8 元 | 常闭型更安全：电线被剪断/脱落时等同于“门打开”立即停机 |
| 低压开关执行 | 3.3V 触发光耦继电器模块 / N-MOS 模块 | 5–12 元 | 确认支持 **3.3V 高/低电平触发**，有些老 5V 继电器用 3.3V 推不动 |
| 调试与手机 | 一台 **Android 8.0+ 真机** + 数据线 | 自备 | 虚拟机测不了真实 BLE 蓝牙扫描和局域网联调 |


### 第 3 课 `【零基础必修】` 紫外线 UVA / UVB / UV-C 大白话科普（别买错传感器和灯）

“紫外线”不是单一的一种光，而是波长比紫光更短、肉眼看不见的电磁波，工程上最常按波长分成三段：

| 波段 | 波长范围 | 生活中的典型来源 | 对人体的影响 | 常见工程用途 |
| --- | :---: | --- | --- | --- |
| **UVA** | `315–400 nm` | 太阳光（约占抵达地面紫外线的 95%）、验钞灯、诱蚊灯 | 晒黑、皮肤光老化 | 固化胶水、美甲灯、植物补光 |
| **UVB** | `280–315 nm` | 正午太阳光（部分被臭氧层吸收） | 晒伤、红肿 | 户外防晒 UV 指数计算 |
| **UV-C** | `100–280 nm`（常用 `254 nm`） | 低压汞灯 / UV-C LED 消毒灯 | **极高风险：数秒可致电光性眼炎与皮肤灼伤** | 封闭式空气/表面/水体杀菌 |

**常见选型错误：拿测太阳 UV 指数的 `VEML6075` 去测 `254 nm` UV-C 消毒灯管。**
普通防晒紫外传感器主要对着 `315–400 nm`（UVA）和 `280–315 nm`（UVB）做响应，**遇到 `254 nm` 的 UV-C 几乎是“瞎的”**。所以你必须先分清目标：
- 做**阳台防晒监测、智能窗帘/晾衣架** → 选 `LTR-390` 或 `VEML6075`。
- 做**消毒柜 UV-C 灯管点亮确认/衰减提醒** → 必须核对 datasheet 光谱曲线，选对 `254 nm` 敏感的 SiC / 窄带 UV-C 光电二极管传感器，而且记住它只做“辅助监测”，不能替代门磁安全联锁！


### 第 4 课 `【核心必学】` 电气与功能安全总则：什么是「Fail-Safe（故障导向安全）」？

做普通智能彩灯，程序卡死了最多灯不亮；做**加热棒、电动卷帘门、UV-C 杀菌灯、大功率水泵**，程序卡死或者继电器粘连就可能酿成事故。

**Fail-Safe（故障导向安全）原则**：断电、死机、断网或传感器脱落时，系统仍必须自动回到断开（OFF）状态。

设计任何控制开关前，问自己 5 个“万一”：
1. **万一 ESP32 上电启动时引脚抖动？** → 控制继电器的引脚绝不能选启动会乱闪的 Strapping 脚，必要时加外置下拉/上拉电阻让上电默认状态为 **OFF**。
2. **万一 Wi-Fi 断了或 MQTT 服务器挂了？** → 不能“永远等云端发关闭指令”！端侧必须有本地定时器、硬超时自动关断与硬件看门狗。
3. **万一传感器线松了、返回 `NaN` 或 `0`？** → **程序里遇到无效读数必须判定为“不安全 → 关灯”**，绝不能跳过检查。
4. **万一继电器触点烧结粘死？** → 高风险设备（如真实 UV-C 或电热）采用**双极/冗余切断**或门磁微动开关直接串联切断主回路。
5. **万一手机发出的“打开”指令在网络里堵了 2 分钟才送到？** → 协议里加 `ts`（时间戳）和 `ttl_s`（有效期 15 秒），**过期指令直接丢弃，不执行**。


### 第 5 课 `【核心必学】` 隐私、局域网隔离与设备端安全基线

给家里装上自己 DIY 的联网摄像头和开关之前，花 10 分钟守住三条最容易被忽略的“防黑客底线”：

1. **绝不把设备裸露公网**：不要在路由器里傻傻把 ESP32-CAM 的 `80` / `81` 端口或 Mosquitto 的 `1883` 端口做公网端口映射！远程访问请走 **Tailscale / WireGuard 私人组网** 或正规云厂商 TLS 双向认证 IoT 平台。
2. **关掉“全员通用密码”**：每台设备独立账号 + ACL（访问控制列表），确保 `cam-01` 只能往 `home/iot/cam-01/#` 发消息，不能去偷发 `home/iot/uv-box-01/cmd/uv_start`。
3. **物理遮蔽与指示灯**：摄像头开机推流或抓拍时亮起醒目 LED 指示灯，让家人一眼知道它正在工作；实验结束随手断电或盖镜头盖。


## 阶段二：紫外线监测与环境传感器实战（第 6–11 课）

### 第 6 课 `【零基础必修】` I2C 总线彻底通关：两根线挂起 UV 传感器与温湿度

`I2C` 是物联网最省脚的总线——只要两根信号线（`SDA` 数据线 + `SCL` 时钟线），再加 `3.3V` 和 `GND`，就能同时串联 `LTR-390`（紫外线）、`SHT30`（温湿度）和 `OLED` 小屏幕。每个设备有独立的 **7 位地址**（如 `0x53`），谁就举手报数。

**排查 I2C 不通的万能第一招：先跑 20 行扫描脚本！**

```cpp
// Arduino (ESP32) I2C 地址扫描示例：默认以 S3/经典款常见引脚为例，接线请核对你的开发板丝印
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22); // ESP32 经典款常用 SDA=21, SCL=22；S3 请改用板子空余安全脚如 8, 9
  delay(200);
  Serial.println("Scanning I2C bus...");
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.printf("Found device at 0x%02X\n", addr);
    }
  }
}
void loop() {}
```

**注意事项**：
- 扫不到地址，90% 是 `SDA/SCL` 接反、忘记共地 `GND`，或者模块供电要求 `3.3V` 你错接了虚接孔。
- 长导线（超过 30 cm）容易让 I2C 信号变形丢包，I2C 只适合**板内或短线连接**，远距离传输应换 RS-485 或直接无线组网。


### 第 7 课 `【核心必学】` 读取 LTR-390 / VEML6075：把原始计数值变成标准 UV 指数

拿 `LTR-390` 举例：芯片内部把紫外光转化成数字计数 `raw_uvs`，你要根据**增益（Gain）**和**积分时间/分辨率（Resolution）**，按数据手册的灵敏度换算公式得出标准 **UV Index（UVI，0～11+）**。

**写给零基础的工程习惯**：不要把芯片手册里的系数随手瞎猜或硬编码散落在 5 个文件里；用结构体或配置常量集中声明，并且**在真实室外阴天 vs 正午晴天做一次对比校验**（例如对照天气预报的当地 UV 指数）。

```cpp
// 伪代码/参考结构（使用 Adafruit_LTR390 官方库时请以当前安装版本 API 为准）
float computeUvi(uint32_t rawUvs, float uvSensitivity, float windowFactor) {
  if (uvSensitivity <= 0.0f) return -1.0f;
  // windowFactor 用于补偿石英/保护膜透射损耗，无窗片时约为 1.0
  return (static_cast<float>(rawUvs) / uvSensitivity) * windowFactor;
}
```

**UV 指数分级与自动策略表（可用于联动智能窗帘/手机提醒）**：

| UV 指数 | 风险等级 | 典型自动化联动建议 |
| :---: | :---: | :--- |
| `0–2` | 低 | 适合晾晒/通风，手机界面显示绿色 |
| `3–5` | 中等 | 推送温和防晒提醒，阳台帘按需半遮 |
| `6–7` | 高 | 自动拉下防晒纱帘 + 手机提醒避免正午直晒 |
| `8–10` | 很高 | 强提醒收起对紫外线敏感的户外物品 |
| `11+` | 极高 | 红色高亮警示，减少户外停留 |


### 第 8 课 `【核心必学】` 模拟量 UV 传感器（GUVA-S12SD）与 ESP32 ADC（模拟电压转数字读数） 滤波要点

很多便宜套件给的是 `GUVA-S12SD` 这类 **3 脚模拟量（VCC/GND/OUT）** 模块：紫外线越强，输出电压越高（通常 `0~1V` 左右）。

接 ESP32 时注意两个问题：
1. **ADC2 与 Wi-Fi 冲突**：在 ESP32 经典款上，**只要打开了 Wi-Fi，ADC2 引脚就不能读模拟电压**！必须把模拟传感器接到 **ADC1 引脚**（经典款 `GPIO32~39`）。
2. **噪声毛刺**：直接 `analogRead()` 一次跳变很大，通常采用 **“掐头去尾中值平均滤波”**（采样 11 次，排好序扔掉最大最小各 2 个，剩下 7 个求平均）。

```cpp
int readStableAdcMv(int pin) {
  const int N = 11;
  int buf[N];
  for (int i = 0; i < N; i++) {
    buf[i] = analogReadMilliVolts(pin); // 优先使用 ESP32 校准后的毫伏 API
    delay(4);
  }
  // 简单插入排序
  for (int i = 1; i < N; i++) {
    int k = buf[i], j = i - 1;
    while (j >= 0 && buf[j] > k) { buf[j + 1] = buf[j]; j--; }
    buf[j + 1] = k;
  }
  long sum = 0;
  for (int i = 2; i < N - 2; i++) sum += buf[i];
  return static_cast<int>(sum / (N - 4));
}
```


### 第 9 课 `【核心必学】` 人体存在感知：PIR 红外 vs 24GHz 毫米波雷达怎么选？

在控制灯光和 UV-C 安全联锁时，误判“没人”存在安全风险。把两种常见传感器放一起对比：

| 对比维度 | PIR 热释电红外（如 HC-SR501） | 24GHz 毫米波雷达（如 LD2410） |
| --- | --- | --- |
| 原理 | 检测人体移动引起的红外热量变化 | 发射微功率无线电波，检测反射多普勒与微动 |
| 人站着不动/睡觉 | **容易漏检误判“无人”！** | 能检测呼吸起伏级别的静坐存在 |
| 穿普通薄塑料/亚克力外壳 | 不行（需菲涅尔透镜开孔） | **可隐藏在非金属塑料壳内部** |
| 误触发源 | 空调暖风、宠物、阳光直射突变 | 转动风扇、窗帘剧烈摆动、金属强反射 |
| 适用场景 | 普通走廊灯自动亮灭、预算极低 | **卫生间静坐控灯、UV-C 联锁安全检测首选** |

**工程秘诀**：高安全场景可以做 **“或（OR）逻辑保守策略”**——只要 PIR **或** 毫米波雷达**任意一个**认为“有人”，就立刻判定为**有人（严禁开 UV-C）**；只有两者都连续稳定报告“无人”超过一定保持时间（如 10 秒）才允许进入撤离倒计时。


### 第 10 课 `【核心必学】` 门磁开关接线与机械按键消抖（硬件上拉 + 软件防抖）

门磁开关本质上就是一个“靠磁铁吸合/断开的弹簧片开关”。它不像芯片那样输出干净的 `0` 或 `1`——每次吸合或弹开的几毫秒里，金属片会抖动产生十几次假通断，这就是**抖动（Bounce）**。

处理办法（硬件 + 软件双保险）：
1. **接线**：一端接 `GND`，一端接 ESP32 GPIO（开启内部上拉 `INPUT_PULLUP`）。
   - 对于常闭（NC）门磁：门关紧 → 引脚被拉到 `GND`（读 `LOW` = 安全）；门打开或线断了 → 被上拉电阻拉到 `3.3V`（读 `HIGH` = 危险）。
2. **非对称快速消抖**（安全工程精髓）：
   - **变危险（门开 `HIGH`）**：**0 毫秒立即响应断电**！
   - **变安全（门关 `LOW`）**：必须**连续稳定 300 ms 都是 `LOW`** 才认为门真关紧了。


### 第 11 课 `【进阶精通】` 传感器数据统一 JSON 模型与本地自检心跳

到了这一步，你手里已经同时有 UV 指数、温湿度、门磁、雷达、开关状态、摄像头在线态。不要只发 `23.5`、`true` 等裸值；使用**带时间戳与健康状态的 JSON 契约**，接入 Home Assistant 和 Android App 更稳妥。

```json
{
  "device_id": "uv-box-01",
  "ts": 1766998200,
  "uptime_s": 1420,
  "uv_index": 0.2,
  "uv_sensor_ok": true,
  "door_closed": true,
  "person_present": false,
  "radar_ok": true,
  "relay_on": false,
  "fsm_state": "IDLE",
  "remaining_s": 0,
  "cam_online": true,
  "rssi_dbm": -54
}
```

**工程建议**：给 `ts` 和 `uv_sensor_ok` / `radar_ok` 留好位置，Android 界面就能直观区分“**UV 真的是 0**”还是“**传感器坏了没读到**”——这两种情况在 UI 上绝不能长成一个样子！


## 阶段三：开关全家族与 UV-C 安全联锁（第 12–17 课）

### 第 12 课 `【零基础必修】` 控制开关全家族：MOS 管、机械继电器、SSR、智能插座对比

“控制开关”听起来简单，但选错器件轻则哒哒响、重则烧毁或触点黏连。一张表彻底看懂四大主角：

| 器件类型 | 适合负载 | 优点 | 致命短板 / 坑 | 推荐场景 |
| --- | --- | --- | --- | --- |
| **N-MOSFET**（逻辑电平如 `IRLZ44N`） | 低压直流（5V/12V/24V） | 静音、寿命极长、支持高频 PWM（脉宽调制调速/调压） 调光 | 不能直接通 220V 交流电 | LED 灯带调光、直流风扇/水泵 |
| **光耦隔离机械继电器** | 直流或交流低频开关 | 物理触点隔离、耐压直观、便宜 | 有机械“咔哒”声、怕高频开关、触点会老化粘连 | 常规照明、间歇启停、演示实验 |
| **固态继电器（SSR，过零触发）** | 220V 交流阻性负载 | 无触点噪音、适合频繁通断 | 导通有压降发热（大电流需散热片）、击穿易呈**常通** | 电热/恒温 PID 控制 |
| **3C 成品智能插座（Wi-Fi/Zigbee/Matter）** | 家用 220V 插电电器 | **零裸线风险、自带外壳与安规认证** | 不适合高危 UV-C 的毫秒级硬件联锁 | **新手控台灯/风扇/加湿器第一选择！** |


### 第 13 课 `【核心必学】` 感性负载保护：续流二极管与反峰电压吸收

当你关断**继电器线圈、直流电机、小水泵或电磁阀**时，它里面的铜线圈会释放出远高于电源电压的“反冲高压”（反向电动势，可能飙到几十甚至上百伏），专门击穿驱动芯片和 MOS 管！

**标准保护做法**：在直流线圈或直流电机两端**反向并联一颗续流二极管（如 `1N4007` 或快恢复/肖特基 `SS34`）**——平时它不导通，断电时它给反冲电流提供一条安全泄放环路。

- 买现成继电器模块时，肉眼检查板上三极管旁边通常已经焊好一颗黑色贴片或直插二极管。
- **自己用 MOS 管拖直流电机/水泵时，漏焊这一颗就是 100% 烧管预定！**


### 第 14 课 `【核心必学】` 光耦隔离与低电平/高电平触发陷阱

使用“5V 单路继电器模块”接 ESP32 时，常见两类故障：
1. **代码写 `HIGH` 灯反而灭了，写 `LOW` 反而吸合！** → 因为很多模块是**低电平有效（Active-LOW）**，上电时若先 `pinMode(OUTPUT)` 后设 `HIGH`，继电器就会先“咔哒”误吸合一下！**正确顺序永远是先 `digitalWrite(PIN, OFF_LEVEL)`，再 `pinMode(PIN, OUTPUT)`。**
2. **用 3.3V GPIO 推 5V 光耦继电器推不动，或者指示灯亮了线圈吸不住！** → 必须把 `JD-VCC` / `VCC` 独立供 5V（满足线圈电流约 70mA/路），且核对模块是否兼容 3.3V 信号触发。

```cpp
// 防止上电瞬间误吸合的初始化写法
constexpr int RELAY_PIN = 18;
constexpr int RELAY_ON  = LOW;   // 按实际模块确认：低电平有效还是高电平有效
constexpr int RELAY_OFF = HIGH;

void initRelaySafe() {
  digitalWrite(RELAY_PIN, RELAY_OFF); // 先写安全电平到输出寄存器
  pinMode(RELAY_PIN, OUTPUT);         // 再切换为输出模式
}
```


### 第 15 课 `【进阶精通】` 核心安全设计：UV-C 杀菌灯「硬件 + 软件」双重联锁架构

这是整门课含金量最高的一张设计图纸。如果你以后要设计任何带风险的智能硬件（UV-C、加热、电动机构、激光），都可以直接套用这套**四道防线纵深防御模型**：

1. **第一道（物理硬件硬联锁 · 不依赖软件！）**：常闭门磁微动开关直接串联在继电器线圈供电回路上（专业产品用双通道安全继电器）。**箱门一开，物理断电，就算 ESP32 当场死机灯也必须熄灭！**
2. **第二道（双传感器实时监护）**：ESP32 以非阻塞方式高速轮询门磁引脚与毫米波雷达/PIR，**发现异常 0 ms 切回 `RELAY_OFF` 并进入 `FAULT_LOCK` 锁定态**。
3. **第三道（撤离倒计时 + 声光预警）**：收到启动命令后绝不立刻开灯！先蜂鸣/语音倒计时（如 15～30 秒），倒计时归零时**二次复核**门磁与雷达状态，依然安全才吸合。
4. **第四道（硬超时 + 硬件看门狗）**：固件写死最大单次运行时长上限（如 30 分钟，就算手机发了 `99999` 秒也强行截断）；同时开启 ESP32 硬件任务看门狗（TWDT），主循环卡死自动重启并回到 `IDLE/OFF`。


### 第 16 课 `【进阶精通】` 完整可运行 ESP32 UV-C 安全状态机代码（低压演示版）

下面这份代码用 **非阻塞 `millis()` + 有限状态机（FSM）** 实现第 15 课的完整逻辑——你可以先在桌面上接一颗 **5V 蓝色/紫色普通 LED** 当“模拟灯管”、一个按键当“门磁”、一个按键当“人体雷达”，0 风险跑通工业级安全状态机！

```cpp
// 低压演示状态机：严禁在无硬件联锁与持证验收情况下直连 220V UV-C 灯管！
enum class FsmState { IDLE, COUNTDOWN, RUNNING, FAULT_LOCK };

constexpr int PIN_SIM_LAMP = 18; // 低压 LED 或符合 3.3V 安全隔离的演示继电器
constexpr int PIN_DOOR_NC  = 19; // 常闭门磁接 GND + INPUT_PULLUP -> LOW 表示门关紧
constexpr int PIN_RADAR    = 23; // 模拟 HIGH 表示检测到有人

constexpr unsigned long COUNTDOWN_MS   = 5000;   // 演示 5 秒，真实场景建议 15000~30000
constexpr unsigned long MAX_RUN_MS     = 600000; // 端侧硬上限 10 分钟
constexpr unsigned long DOOR_STABLE_MS = 300;    // 关门稳定确认 300ms

FsmState state = FsmState::IDLE;
unsigned long stateStartMs = 0;
unsigned long targetRunMs  = 15000;
unsigned long doorSafeSince = 0;
String faultReason = "";

void setLamp(bool on) {
  digitalWrite(PIN_SIM_LAMP, on ? HIGH : LOW); // 若为低电平有效继电器请按实际反转
}

bool isDoorClosedSafe() {
  if (digitalRead(PIN_DOOR_NC) == HIGH) {
    doorSafeSince = 0; // 开门：0ms 立即判不安全
    return false;
  }
  if (doorSafeSince == 0) doorSafeSince = millis();
  return (millis() - doorSafeSince) >= DOOR_STABLE_MS;
}

bool isPersonPresent() {
  return digitalRead(PIN_RADAR) == HIGH;
}

void tripFault(const char* reason) {
  setLamp(false);
  state = FsmState::FAULT_LOCK;
  faultReason = reason;
  Serial.printf("[SAFETY TRIP] %s -> FAULT_LOCK\n", reason);
}

bool requestStart(unsigned long requestedMs) {
  if (state != FsmState::IDLE) return false;
  if (!isDoorClosedSafe() || isPersonPresent()) {
    Serial.println("[DENY] Pre-check failed (door open or person present)");
    return false;
  }
  targetRunMs = min(requestedMs, MAX_RUN_MS);
  state = FsmState::COUNTDOWN;
  stateStartMs = millis();
  Serial.printf("[COUNTDOWN] Starting in %lu ms\n", COUNTDOWN_MS);
  return true;
}

void loopSafetyFsm() {
  unsigned long now = millis();
  if (state == FsmState::COUNTDOWN || state == FsmState::RUNNING) {
    if (!isDoorClosedSafe()) { tripFault("DOOR_OPEN"); return; }
    if (isPersonPresent())   { tripFault("PERSON_DETECTED"); return; }
  }
  if (state == FsmState::COUNTDOWN && (now - stateStartMs >= COUNTDOWN_MS)) {
    state = FsmState::RUNNING;
    stateStartMs = now;
    setLamp(true);
    Serial.println("[RUNNING] Lamp ON (simulation)");
  } else if (state == FsmState::RUNNING && (now - stateStartMs >= targetRunMs)) {
    setLamp(false);
    state = FsmState::IDLE;
    Serial.println("[DONE] Auto shutoff complete");
  }
}
```


### 第 17 课 `【进阶精通】` 硬件看门狗（Watchdog）与重启自恢复审计

万一由于极端电磁干扰或内存越界，ESP32 卡在某个死循环里了怎么办？开启官方 **`esp_task_wdt`** 硬件看门狗：主循环每圈“喂一次狗”（`esp_task_wdt_reset()`），如果超过设定秒数（如 5 秒）没喂狗，芯片会**强制硬件复位**，且因为 `initRelaySafe()` 默认把继电器拉成 `OFF`，设备重启后会安全停在 `IDLE` 并往 MQTT 上报一次 `last_reset_reason`。

**工程原则**：重启后**绝不允许自动恢复“开灯继续消毒”！** 断电再来电、看门狗重启后一律回到安全的 `OFF / IDLE` 状态，并推送一条手机通知告诉用户“设备曾发生异常重启，已自动关闭”。


## 阶段四：摄像头控制、通信协议与后端中枢（第 18–22 课）

### 第 18 课 `【核心必学】` ESP32-CAM / S3-Sense 抓拍与 MJPEG 局域网实时流

控制摄像头在物联网里通常有两种模式，按带宽和需求选，别傻乎乎一直推高清流：
1. **单帧抓拍模式（`/capture`）**：省电、不发热、带宽极低！适合**事件触发**（比如“门被打开”“倒计时启动前确认无人”“Android 点一下抓拍”）。
2. **MJPEG 连续图传模式（`:81/stream`）**：本质上是 HTTP 长连接里源源不断发送一张张 JPEG 图片（`multipart/x-mixed-replace`），延迟低、手机 WebView/浏览器原生就能看，适合局域网临时查看。

**三条注意事项**：
- `ESP32-CAM` 无限重启提示 `Brownout detector was triggered`，99% 是供电电流不够！务必用独立 **`5V / 2A`** 电源配短粗线。
- 抓拍完或发送完帧缓冲区后，必须成对调用 **`esp_camera_fb_return(fb)`**，漏掉一次几秒就内存耗尽崩盘。
- 局域网 HTTP 端口务必加 Basic Auth/Token 校验，且**严禁在未加密的公网直接开放**。


### 第 19 课 `【核心必学】` HTTP vs WebSocket vs MQTT：三选一不纠结指南

新手做手机控硬件最爱问：“到底用 HTTP、WebSocket 还是 MQTT？”用寄快递打比方：

| 协议 | 生活类比 | 擅长场景 | 不适合的场景 |
| --- | --- | --- | --- |
| **HTTP REST（按资源路径操作的常见接口风格）** | 寄一封信并等回信 | 抓拍单张图片 `/capture`、拉取历史记录、配置参数 | 设备主动每秒向手机推送实时告警 |
| **WebSocket** | 打通一通双向电话 | 局域网手机与单台设备高速双向实时互动（低延迟） | 几十上百台设备弱网重连、一对多订阅转发 |
| **MQTT** | 邮局订阅报纸信箱 | **物联网绝对主角！** 一对多通信、断线重连、遗嘱离线通知（LWT） | 传超大视频流（视频仍走 HTTP/RTSP/WebRTC） |

**黄金组合拳（工业与个人项目最香架构）**：
- **控制指令 + 传感器状态 + 在线心跳** → 走 **MQTT**（轻量、稳健、能同时服务 Home Assistant 和 Android App）。
- **摄像头画面预览与抓拍** → 走 **HTTP MJPEG / JPEG**（按需打开，不堵 MQTT 消息总线）。


### 第 20 课 `【核心必学】` MQTT Topic 规范、QoS、Retained 与 LWT 遗嘱消息

设计好 Topic（主题），整个系统干净一半。推荐采用统一的层级命名：

```text
home/iot/{device_id}/telemetry        # 设备定期上报传感器 JSON（QoS 0, Retained=false）
home/iot/{device_id}/state            # 设备最新开关/状态机快照（QoS 1, Retained=true，方便手机一打开就看到！）
home/iot/{device_id}/online           # 设备在线状态 + LWT 遗嘱 offline（QoS 1, Retained=true）
home/iot/{device_id}/cmd/{action}     # 手机/HA 下发控制指令（QoS 1, Retained=false!!）
home/iot/{device_id}/event/safety     # 安全联锁触发告警（QoS 1, Retained=false）
```

> ⚠️ **关键禁忌：`cmd/*` 严禁开启 `Retained = true`。**
> 如果你在 `cmd/uv_start` 上误开了保留消息，那么每当 ESP32 断电重启重新连上 MQTT 时，服务器会立刻把那条旧的“启动 UV”指令再灌给它一遍，**设备半夜突然自己亮灯！** 所有动作指令一律 **`Retained = false` + `ts` + `ttl_s` 有效期校验**。


### 第 21 课 `【进阶精通】` 用 Docker 秒搭本地 Mosquitto MQTT Broker（带账号密码与 ACL）

不要用公开测试服务器（如 `broker.hivemq.com`）控你自己的真硬件——全世界任何人都能看到和发送指令！在家里电脑或树莓派上用 Docker 2 分钟就能跑一个带密码和权限隔离的私有 Mosquitto：

```yaml
# docker-compose.yml（示例，仅监听局域网；暴露公网前必须配置 TLS 8883 证书）
services:
  mosquitto:
    image: eclipse-mosquitto:2
    container_name: iot-mosquitto
    restart: unless-stopped
    ports:
      - "1883:1883"
    volumes:
      - ./mosquitto/config:/mosquitto/config
      - ./mosquitto/data:/mosquitto/data
      - ./mosquitto/log:/mosquitto/log
```

关键配置 `mosquitto/config/mosquitto.conf`：
```text
listener 1883
allow_anonymous false
password_file /mosquitto/config/passwd
acl_file /mosquitto/config/acl.conf
persistence true
persistence_location /mosquitto/data/
```

使用 `mosquitto_passwd` 创建**独立设备账号**与 **Android App 账号**，并在 `acl.conf` 中严格限制每台设备只能读写自己名下的主题。


### 第 22 课 `【进阶精通】` 接入 Home Assistant 一键看板与「联动抓拍」自动化

把设备连上本地 MQTT 之后，接入开源家居中枢 **Home Assistant（HA）** 几乎是顺手白赚：
1. 在 HA 里配置一个 **MQTT Sensor** 订阅 `home/iot/uv-box-01/telemetry`（`value_template: "{{ value_json.uv_index }}"`）。
2. 配置一个 **MQTT Camera** 指向局域网抓拍地址或实时上报的图片帧。
3. 写一条自动化规则：**当 `door_closed` 由 `true` 变为 `false` 且处于 `RUNNING` → 立即发送手机通知 + 触发摄像头抓拍保存审计留痕。**

这样你同时拥有了两套入口：**Home Assistant 家庭大屏（电脑/平板）** + 下一阶段我们要自己写的 **定制化 Android 原生控制 App**。


## 阶段五：Android 手机 App 远程控制实战（Kotlin + Jetpack Compose，第 23–28 课）

### 第 23 课 `【零基础必修】` Android 控制端架构：为什么选 Kotlin + Jetpack Compose + MVVM？

想做一个能连蓝牙配网、看摄像头、发 MQTT 控制指令的现代 Android App，别再去学早就淘汰的 Java + 老式 XML 杂糅写法了！当前官方推荐组合如下：

- **语言**：Kotlin（简洁安全，不容易空指针闪退）。
- **UI 界面**：Jetpack Compose（像拼乐高一样写声明式界面，改个状态灯颜色只要 1 行代码）。
- **状态管理**：`ViewModel` + `StateFlow`（转屏、切后台再回来，开关状态和 UV 读数不会丢）。
- **网络与协议**：MQTT 客户端（如 HiveMQ MQTT Client / Eclipse Paho 的兼容维护分支，具体版本以 Maven Central 最新说明为准）+ OkHttp（抓拍 JPEG/拉配置）+ 原生 `BluetoothLeScanner` / `BluetoothGatt`（BLE 近场配网与直连）。

> **完整 Android 分层流向**：
> `Compose 按钮点击` → `IoTViewModel.requestUvStart()` → **弹出安全二次确认弹窗** → `MqttRepository.publish(cmd)` → `ESP32 执行并回传 state JSON` → `StateFlow 更新` → `UI 状态灯/倒计时自动刷新`。


### 第 24 课 `【核心必学】` Android 权限清单与安全合规（Android 12–15 适配）

Android App 点击“扫蓝牙”闪退，常见原因是漏声明或未申请 **Android 12+ 动态运行时权限**。在 `AndroidManifest.xml` 里按需声明最小权限：

```xml
<uses-permission android:name="android.permission.INTERNET" />
<!-- 仅在本地局域网调试 HTTP 时谨慎配置 networkSecurityConfig，生产一律 HTTPS/MQTTS -->
<uses-permission android:name="android.permission.POST_NOTIFICATIONS" />

<!-- Android 12+ (API 31+) BLE 扫描与连接 -->
<uses-permission
    android:name="android.permission.BLUETOOTH_SCAN"
    android:usesPermissionFlags="neverForLocation" />
<uses-permission android:name="android.permission.BLUETOOTH_CONNECT" />
```

**注意事项**：
1. 如果你只是用 BLE 给 ESP32 配网而不是搞室内定位，一定要加上 `android:usesPermissionFlags="neverForLocation"`，减少向用户索要定位权限的隐私阻力。
2. Android 13+（API 33+）发告警通知必须先动态请求 `POST_NOTIFICATIONS`，否则安全联锁弹窗悄悄静音。
3. 局域网 `http://192.168.1.x` 明文请求在 Android 9+ 默认会被拦截，如需调试局域网设备，用 `network_security_config.xml` **仅放行内网/指定本地 IP**，严禁粗暴开启全局 `usesCleartextTraffic="true"`。


### 第 25 课 `【核心必学】` BLE 近场发现与 Wi-Fi 配网（无云也能近场控制）

新买回的 ESP32 还没有家里 Wi-Fi 密码，怎么告诉它？主流商业方案是 **BLE 配网**：
1. 手机打开 App → 扫描包含特定 Service UUID 的蓝牙广播（如 `UV-Box-Setup-A1B2`）。
2. 建立 `BluetoothGatt` 连接 → 通过加密特征值（或配网会话校验）写入家庭 Wi-Fi 的 SSID 与密码。
3. ESP32 连上路由器后通过 BLE 特征值返回自己的 `device_id` 与本地局域网 IP。
4. **安全关键**：配网成功且绑定完毕后，**自动关闭配网模式广播**，避免邻居或路人重新配网劫持你的设备。

**加分玩法**：断网时，你还能保留一个极简的 BLE GATT **近场状态查询 / 急停开关特征值**——哪怕家里路由器坏了，手机靠近也能紧急停机。


### 第 26 课 `【进阶精通】` Kotlin 双向 MQTT 服务与 Jetpack Compose 安全控制面板

下面是一段结构清晰、可直接嵌入你 Android 工程的 **Compose 控制面板核心状态与按钮交互骨架**（重点看安全确认弹窗、真实回传状态展示、离线禁用逻辑）：

```kotlin
// 数据模型：严格映射第 11 课的设备上报 JSON
data class DeviceUiState(
    val online: Boolean = false,
    val uvIndex: Float? = null,
    val uvSensorOk: Boolean = false,
    val doorClosed: Boolean = false,
    val personPresent: Boolean = true, // 默认保守值：未收到真实数据前视为“有人”
    val relayOn: Boolean = false,
    val fsmState: String = "UNKNOWN",
    val remainingSec: Int = 0,
    val showConfirmDialog: Boolean = false
)

// Compose 关键交互：不满足安全条件直接禁用启动按钮；急停永远醒目且一键直达
@Composable
fun SafetyControlCard(
    ui: DeviceUiState,
    onRequestStart: () -> Unit,
    onConfirmStart: () -> Unit,
    onEmergencyStop: () -> Unit,
    onSnapCamera: () -> Unit
) {
    val canStart = ui.online && ui.doorClosed && !ui.personPresent && ui.fsmState == "IDLE"
    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Text("状态：${if (ui.online) ui.fsmState else "设备离线"}  |  UV：${if (ui.uvSensorOk) ui.uvIndex else "故障/未知"}")
        Text("门磁：${if (ui.doorClosed) "已关紧" else "未关"}  |  人员：${if (ui.personPresent) "有人/未知" else "无人"}")
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Button(onClick = onRequestStart, enabled = canStart) { Text("启动消毒") }
            Button(onClick = onEmergencyStop) { Text("急停关闭") }
            OutlinedButton(onClick = onSnapCamera, enabled = ui.online) { Text("抓拍") }
        }
    }
    if (ui.showConfirmDialog) {
        AlertDialog(
            onDismissRequest = { /* 关闭弹窗 */ },
            title = { Text("安全二次确认") },
            text = { Text("请再次肉眼确认箱门/房门已关紧、无人员与宠物滞留。") },
            confirmButton = { TextButton(onClick = onConfirmStart) { Text("确认倒计时启动") } },
            dismissButton = { TextButton(onClick = { /* 取消 */ }) { Text("取消") } }
        )
    }
}
```

**实现细节**：
- 注意 `personPresent` 的默认初始值是 **`true`**（未收到设备状态前默认“有人”禁用启动按钮）——这就是前端与移动端同步贯彻 **Fail-Safe** 的好习惯！
- 急停按钮**永远不设二次确认弹窗**，点下去立刻发指令。


### 第 27 课 `【进阶精通】` Android 端摄像头预览：JPEG 轮询抓拍 vs MJPEG 流与断线重连

在 Android App 里展示 ESP32-CAM 画面，有两条最实用的路：
1. **最稳轻量方案（OkHttp 拉取单帧 JPEG）**：按需要点击“刷新/抓拍”，或者前台页面开启低帧率（1–2 FPS）定时拉取 `BitmapFactory.decodeByteArray`，**极度省电、不会因为后台切出造成视频连接泄漏**。
2. **流畅视频方案（MJPEG 流 / AndroidView）**：在 Compose 里用 `AndroidView` 包裹定制视图或轻量 HTTP 流解析器按 boundary `--frame` 切出每一帧 JPEG，**离开页面时在 `DisposableEffect` 的 `onDispose` 里务必立即断开流**。

**安全与隐私检查**：
- **切后台立刻停拉流**：结合 `LifecycleEventObserver` 监听 `ON_STOP` 断流、`ON_START` 恢复，别把 ESP32-CAM 烤发烫。
- **鉴权头**：通过 `Authorization: Bearer <token>` 传递会话凭证，不要把密码明文拼在 URL `?pwd=123` 里，防止被日志或代理记录。


### 第 28 课 `【精通实战】` 毕业大作业：打包成能写进简历的全栈 IoT 作品集

把上面 27 课串起来，你就拥有了一个**硬件 + 嵌入式 + 协议 + 服务端 + Android 原生 App** 五位一体的硬核作品集：**《安全联锁智能消毒与环境监控系统（低压沙盒版）》**。

**作品集标准展示目录（零基础也能照着整理进 GitHub README）**：
1. `docs/architecture.md`：四层系统架构图、UV-C 双重安全联锁流程图、MQTT Topic 与 JSON 契约表。
2. `firmware/esp32_safety_box/`：ESP32 安全状态机 + I2C UV/门磁/雷达读取 + 看门狗（**不含真密码，提供 `secrets.example.h`**）。
3. `backend/mosquitto/`：`docker-compose.yml` + ACL 模板 + Home Assistant 配置示例。
4. `android/IoTSafetyController/`：Kotlin + Jetpack Compose + BLE 配网 + MQTT 控制面板 + 摄像头抓拍预览。
5. **1 分钟演示视频**（低压安全 LED 演示）：手机确认启动 → 倒计时 → 模拟灯亮 → 拉开门磁秒断锁死 + Android 秒弹告警 + 抓拍留痕。


#### Lv1｜零基础最小版（10 分钟跑通）

做什么：在低压 LED 沙盒里用 Python 3.12+ 跑通 UV-C 安全状态机：门磁断开或雷达检测到人立即跳闸并锁存，故障复位后还需冷却才能再次点亮。

1. 建文件并确认版本：
```powershell
mkdir uv-safety-lab
cd uv-safety-lab
python --version
```

2. 保存 `uv_interlock.py`：
```python
from dataclasses import dataclass


@dataclass
class UvState:
    running: bool = False
    latched_fault: bool = False
    on_since: float = 0.0
    max_on_s: float = 900.0
    cooldown_until: float = 0.0


def evaluate(state: UvState, door_closed: bool, radar_clear: bool,
             over_temp: bool, now: float) -> str:
    # 门开、检测到人或过温时立即熄灭并锁存故障
    if not door_closed or not radar_clear or over_temp:
        if state.running:
            state.running = False
            state.cooldown_until = now + 60.0
        state.latched_fault = True
        return "FAULT_LATCHED"
    # 达到最长点亮时间强制熄灭，防止无人值守超时
    if state.running and now - state.on_since >= state.max_on_s:
        state.running = False
        state.cooldown_until = now + 60.0
        return "TIMEOUT_COOLDOWN"
    return "ON" if state.running else "READY"


def start(state: UvState, door_closed: bool, radar_clear: bool,
          now: float) -> bool:
    # 故障未复位、冷却未结束或安全条件不满足都禁止点亮
    if state.latched_fault or now < state.cooldown_until:
        return False
    if not (door_closed and radar_clear):
        return False
    state.running = True
    state.on_since = now
    return True


state = UvState()
started = start(state, True, True, 0.0)
fault = evaluate(state, False, True, False, 10.0)
restart = start(state, True, True, 20.0)
state.latched_fault = False
after_reset = start(state, True, True, 75.0)
print(f"start={started} fault={fault} restart={restart} reset={after_reset}")
```

3. 运行：
```powershell
python uv_interlock.py
```

预期输出：`start=True fault=FAULT_LATCHED restart=False reset=True`。门开触发故障后立即锁存，20 秒时仍拒绝重启，复位且满 60 秒冷却后才允许再次点亮。

故意改错：删掉 `start()` 里的 `now < state.cooldown_until` 判断，把 `after_reset` 改为 20 秒调用，会看到 `restart=True`，门刚关上就能重新点亮。原因是冷却门禁缺失；修法是恢复冷却和故障锁存，并让真实 UV-C 灯的硬件联锁独立于软件，不能只靠这段程序。

#### Lv2｜进阶升级（正规大厂分层结构）

```text
iot-uv-safety-suite/
├── firmware/      # ESP32 安全状态机、门磁、雷达与 WDT
├── backend/       # MQTT 接入、规则引擎与审计日志
├── android/       # Kotlin Compose 控制、告警与抓拍
├── protocol/      # Topic、JSON 契约与命令签名
├── config/        # 阈值、冷却时间与密钥模板
├── tests/         # 低压 LED 沙盒与故障注入
└── docs/          # 联锁证明、隐私与安全验收
```

职责边界：固件负责最后一道本地联锁和故障锁存，后端只管鉴权、审计与通知，Android 只做人机交互；云端断线时本地门磁、雷达和硬件定时器仍必须能切断灯管。

关键增量：远程启停命令加 HMAC 签名、时间窗和 nonce 去重，防旧指令重放；签名密钥放服务端/设备安全存储，不进 App 包。

```python
import hashlib
import hmac


class CommandGate:
    def __init__(self, secret: bytes, max_age_s: int = 5) -> None:
        self.secret = secret
        self.max_age_s = max_age_s
        self.seen_nonce: set[str] = set()

    def verify(self, body: bytes, nonce: str, ts: int,
               signature: str, now: int) -> bool:
        # 拒绝过期、未来或已使用过的 nonce，阻断旧命令重放
        if abs(now - ts) > self.max_age_s or nonce in self.seen_nonce:
            return False
        material = body + nonce.encode() + str(ts).encode()
        expected = hmac.new(self.secret, material, hashlib.sha256).hexdigest()
        # 使用常量时间比较，避免签名比对泄漏时序信息
        if not hmac.compare_digest(expected, signature):
            return False
        self.seen_nonce.add(nonce)
        return True


secret = b"demo-only-not-a-real-key"
body = b'{"cmd":"start"}'
gate = CommandGate(secret)
now = 1000
sig = hmac.new(secret, body + b"n1" + str(now).encode(), hashlib.sha256).hexdigest()
print(gate.verify(body, "n1", now, sig, now))
print(gate.verify(body, "n1", now, sig, now))
print(gate.verify(body, "n2", now - 10, sig, now))
```

预期输出：依次为 `True`、`False`、`False`；第二次因 nonce 重放被拒，第三次因时间戳过期被拒。若把 `abs(now - ts)` 改成 `now - ts`，未来时间戳会被误放行，修法是保留双向窗口并定期清理过期 nonce。

#### Lv3｜准上线加固（Production Readiness Gate）

- UV-C 硬件联锁：254nm 灯管必须由常闭门磁硬件串联切断供电线圈，叠加 24GHz 存在检测、启动倒计时和独立硬件定时器；门开、断线、传感器故障、超时都要落在“不亮”状态，软件故障锁存不能替代硬接线。
- 强电与光安全：220V/380V 侧由持证电工按 LOTO 流程施工和检修，灯管与电源固定可靠、接地与漏保合规；调试只使用 5V/12V 低压模拟灯，严禁用皮肤或眼睛测试 UV-C，维护前断电并确认无可视光与残压。
- 摄像头与隐私：抓拍只在用户明确触发时进行，预览流加鉴权头，Android 切后台通过 Lifecycle 立即停拉流并释放资源；视频和截图按最小保留期加密存储，日志不输出画面地址中的凭据。
- 云端与鉴权：MQTT 使用 TLS `8883`、独立账号和每设备 ACL，禁止匿名或把 `1883` 暴露公网；远程启动命令必须短 TTL、HMAC 签名、nonce 防重放并记录审计，失败默认拒绝。
- 可观测与可靠性：日志记录 `request_id`、设备号、门磁/雷达状态与故障锁存时间，异常字段脱敏；提供 `/healthz` 和心跳，设备失联超过阈值自动本地锁死并告警，看门狗复位后必须重新确认安全状态。
- 发布与验收：固件签名 OTA、配置可回滚，CI 覆盖门开、雷达有人、过温、断网、重放和冷却边界；上线前用低压沙盒完成 100 次故障注入并保存记录，再在授权现场逐步验证硬件联锁。

可测验收：① 模拟门磁断开 20 次，软件与硬件通道均实现 20/20 次立即断电且无法自动重启；② 重放旧启动命令 50 次全部被拒，审计日志可定位 nonce 与时间戳。
简历写法：完成全栈 UV-C 安全联锁作品集，低压沙盒注入 100 次门开/雷达/过温故障实现 100% 切断，远程命令重放拦截率 100% 并输出 1 份联锁验收报告。

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A：核心器件与传感器选型速查表

| 类别 | 常见型号 | 接口/电平 | 主要用途 | 核心注意 |
| --- | --- | --- | --- | --- |
| 主控（常规） | `ESP32-S3` / `ESP32-WROOM-32` | `3.3V` | 传感器、继电器、MQTT、BLE | 避开 Strapping 脚与 ADC2 冲突 |
| 主控（视觉） | `ESP32-S3-Sense` / `ESP32-CAM` | `3.3V`（需 `5V/2A` 供电） | 抓拍、MJPEG 图传 | 必选带 PSRAM 版本 |
| 紫外线（户外） | `LTR-390` / `VEML6075` | `I2C / 3.3V` | UVA/UVB 与 UV 指数 | 不可拿来直测 `254 nm` UV-C |
| 紫外线（UV-C） | 窄带 `254nm` SiC/光电二极管 | 模拟/运放 | 消毒灯管点亮/衰弱确认 | 核对光谱曲线，配石英窗片 |
| 人体存在 | `LD2410`（24GHz 毫米波） | `UART/OUT` | 静坐/呼吸存在监测 | 安全联锁优于普通 PIR |
| 门磁 | 常闭（NC）磁控开关 | 开关量 | 硬件串联+软件检测 | 断线即视为“门开”更安全 |
| 低压开关 | 逻辑电平 N-MOSFET | `3.3V` 栅极 | 直流 LED/风扇/PWM | 感性负载必并续流二极管 |
| 交流控制 | 3C 智能插座 / 光耦继电器 | 隔离控制 | 照明/家用电器 | 新手禁裸接 220V |

#### 附录 B：真实设备通电前 12 条安全自检清单

- [ ] 1. 已在低压沙盒（5V/12V LED）完整跑通全部状态机与故障分支
- [ ] 2. 3.3V 主控所有 GPIO 输入均确认未接入 5V 信号
- [ ] 3. 继电器初始化前已先写入安全关断电平 `RELAY_OFF`
- [ ] 4. 直流电机/水泵/继电器线圈两端均已具备反向续流二极管
- [ ] 5. **若涉及真实 UV-C：常闭门磁已硬件串联切断继电器线圈电源**
- [ ] 6. **若涉及真实 UV-C：配备物理遮光罩、防直视警示标与撤离倒计时蜂鸣**
- [ ] 7. 固件已设置单次运行时长硬上限与硬件看门狗（TWDT）
- [ ] 8. 异常重启/断电复电后设备默认停留在安全 `IDLE/OFF` 状态
- [ ] 9. **若涉及 220V 市电：已采用全封闭绝缘壳体、保险丝、漏电保护并由持证电工验收**
- [ ] 10. MQTT 已关闭匿名登录、启用独立账号 ACL，控制主题 `cmd/*` 确认 `Retained = false`
- [ ] 11. 摄像头未暴露未鉴权公网端口，抓拍与推流具备醒目工作指示灯
- [ ] 12. 仓库与 Android APK 中零硬编码真实 Wi-Fi/MQTT 密码或管理员凭证

#### 附录 C：Android ↔ ESP32 MQTT 协议契约与面试 4 问速答

| Topic 模式 | 方向 | QoS | Retained | 用途 |
| --- | :---: | :---: | :---: | :--- |
| `home/iot/{id}/telemetry` | 设备 → 端 | 0 | `false` | 周期传感器数值与健康位 |
| `home/iot/{id}/state` | 设备 → 端 | 1 | `true` | 最新开关/状态机快照 |
| `home/iot/{id}/online` | 设备/LWT → 端 | 1 | `true` | 在线/离线遗嘱 |
| `home/iot/{id}/cmd/{action}` | 手机 → 设备 | 1 | `false` | 控制指令（带 `cmd_id`、`ts`、`ttl_s`） |
| `home/iot/{id}/event/safety` | 设备 → 端 | 1 | `false` | 联锁跳闸/异常告警 |

- **Q1：控制指令丢了或重复发了怎么办？** → `QoS 1` 保证至少送达一次，设备端用 `cmd_id` 做短期去重实现**幂等**，用 `ts + ttl_s` 丢弃过期旧指令。
- **Q2：怎么判断设备是卡死还是真在线？** → 结合 MQTT LWT 遗嘱消息 + 周期 `telemetry` 心跳超时双判据；超时前端标“离线”并禁用高风险按钮。
- **Q3：UV-C 这种危险负载最大的工程风险是什么？** → 单点失效（软件死机、传感器掉线、MOS/继电器黏连）和误照射；必须用硬件串联门磁 + 双传感器保守 OR 逻辑 + 倒计时 + 硬超时纵深防御。
- **Q4：Android App 怎么避免“假状态”误导用户？** → 不做乐观 UI 改写；发送指令后只转圈等待，严格以设备端回传的真实 `state` 快照驱动页面渲染。

#### R3 定向补强 · iot-smart-control-camera-uv-android

##### 学习方法：把用户可见状态先画出来
不要先写通信协议，先列“待机、预览、录像、语音、检测、离线、正在升级”。假学习是看到摄像头亮就认为工作；应让手机在锁屏/切后台、网络断、权限拒绝、存储满时预测画面和声音，再在自有设备验证。每个状态都要有退出和资源释放，不能让隐私指示被遮或后台静默录。

##### 结构图解：控制命令必须经状态机
```text
┌────────────────────────┐
│ 手机意图 → 身份/授权   │
│          │             │
│          ▼             │
│ 状态机：条件/模式切换   │
│          │             │
│          ▼             │
│ 摄像头/继电器/传感器    │
│          │             │
│          ▼             │
│ 确认回执→超时/安全态    │
└────────────────────────┘
```

##### 最小实践闭环：摄像头与一个继电器
用自有开发板与模拟摄像头搭建只读预览和限时继电器；不接紫外灯/激光等危险执行器，若课程讨论 UV，必须先做断电、门联锁和物理遮挡，禁止人眼/皮肤暴露，软件不能替代硬件联锁。实现权限、绑定、命令 ID、一次确认、超时回执和离线策略；做隐私遮罩，明确谁能看录像及何时删除。完成证据包括状态/JTAG 或串口日志、错误码、弱网/重连、手机横竖屏、后台录音/相机停止、凭据轮换与解绑删除；没有硬件只做状态机和模拟开关，不操作真实灯具。

#### R3 定向补强 · iot-smart-control-camera-uv-android

##### 学习方法：把用户可见状态先画出来
不要先写通信协议，先列“待机、预览、录像、语音、检测、离线、正在升级”。假学习是看到摄像头亮就认为工作；应让手机在锁屏/切后台、网络断、权限拒绝、存储满时预测画面和声音，再在自有设备验证。每个状态都要有退出和资源释放，不能让隐私指示被遮或后台静默录。

##### 结构图解：控制命令必须经状态机
```text
┌────────────────────────┐
│ 手机意图 → 身份/授权   │
│          │             │
│          ▼             │
│ 状态机：条件/模式切换   │
│          │             │
│          ▼             │
│ 摄像头/继电器/传感器    │
│          │             │
│          ▼             │
│ 确认回执→超时/安全态    │
└────────────────────────┘
```

##### 最小实践闭环：摄像头与一个继电器
用自有开发板与模拟摄像头搭建只读预览和限时继电器；不接紫外灯/激光等危险执行器，若课程讨论 UV，必须先做断电、门联锁和物理遮挡，禁止人眼/皮肤暴露，软件不能替代硬件联锁。实现权限、绑定、命令 ID、一次确认、超时回执和离线策略；做隐私遮罩，明确谁能看录像及何时删除。完成证据包括状态/JTAG 或串口日志、错误码、弱网/重连、手机横竖屏、后台录音/相机停止、凭据轮换与解绑删除；没有硬件只做状态机和模拟开关，不操作真实灯具。

## 工程要点与常用工具

### 一、3 条核心工程要点
1. **先用 5V 小 LED 把整个系统跑顺，最后才碰真实负载**——95% 的逻辑 Bug、联锁漏洞、Android 断线重连和 MQTT `Retained` 坑都能在绝对安全的低压桌面上抓光。
2. **危险开关一定要把 `Retained = false` + `ttl_s` + 硬件常闭串联当铁律**：永远假设网络会乱序重发、假设 MCU 会随时死机、假设人会忘记关门。
3. **摄像头走 HTTP 按需抓拍，状态与控制走 MQTT，初始配网走 BLE**——各司其职，整套系统既省电又稳定，还绝不会把控制通道堵死。

### 二、常见故障复盘与排查顺序
> ⚠️ 常见故障：买了 `VEML6075` 当 UV-C 传感器测 254nm 灯管读数永远为 0；ESP32-CAM 接电脑弱 USB 口无限 `Brownout` 重启；MQTT `cmd/*` 错开 `Retained = true` 导致停电复电后半夜自动亮灯；Android 12+ 漏申运行时蓝牙权限一点扫描就闪退。排查顺序：① 先核对供电（独立 `5V/2A`）与器件光谱/触发电平；② 用 `MQTTX` 独立抓包验证主题与 `Retained`；③ Android 用 Logcat 看 `SecurityException` 和网络明文策略；④ 所有安全条件未确认前一律维持 `OFF`。

### 三、常用工具与排查顺序
- **MQTTX**：调试 MQTT Topic、核验 `Retained` 标志与模拟设备端上报 JSON
- **nRF Connect for Mobile**（Android 免费官方工具）：在自己写 Kotlin BLE 代码前，先用它扫蓝牙 UUID、手动读写配网特征值
- **Android Studio Logcat + WireGuard/Tailscale**：定位蓝牙/权限报错与实现安全的家庭私有远程访问

> **组合用法口诀**：低压沙盒先跑通 → `nRF Connect` 验 BLE → `MQTTX` 验主题与 `Retained=false` → 硬件门磁+雷达双联锁 → Android 严格等设备真实回传状态。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`MQTT`** | Message Queuing Telemetry Transport | 物联网最常用的超轻量发布/订阅协议，省电省流量 |
| **`BLE`** | Bluetooth Low Energy | 低功耗蓝牙：手环、门锁、小程序配网常用 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`I2C`** | Inter-Integrated Circuit | 两根线（SDA/SCL）挂多颗传感器的短距总线 |
| **`S3`** | Simple Storage Service | 对象存储协议标准，用来存图片、视频和备份 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`GND`** | Ground（地线 / 0V） | 电路参考零电位，模块互联常需共地 |
| **`WebSocket`** | WebSocket | 一次握手后双方随时互相发消息的双向长连接 |
| **`SSR`** | Server-Side Rendering | 服务端渲染：服务器先拼好 HTML 再下发，首屏快利 SEO |
| **`GPIO`** | General-Purpose Input/Output | 单片机通用引脚，用来读按钮或控灯/继电器 |
| **`UUID`** | Universally Unique Identifier | 随机生成的全局唯一编号，多机生成也不易撞车 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`RTSP`** | Real Time Streaming Protocol | 安防摄像头常用实时拉流协议 |
| **`PWM`** | Pulse Width Modulation | 脉宽调制：靠快速开关调灯亮度/电机转速/舵机 |


### 精通级毕业验收项目与交付标准（物联网智能硬件与 Android 手机控制实战：摄像头图传、紫外线监测、UV-C 安全联锁与智能开关（28 课 + 3 附录））

- **综合实战任务**：交付一份面向真实场景的配网、自动化联动、告警与维护交付清单（含故障应急退回）。核心检验术语：`MQTT`、`BLE`、`HTTP`、`I2C`。
- **安全与边界红线**：涉及摄像头/门锁严格保护家庭隐私与局域网隔离。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 非技术人员按图册可独立完成重启恢复与常见故障初步排查 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只依赖单一公网云端，断外网家里灯/门禁/监控全瘫痪 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
