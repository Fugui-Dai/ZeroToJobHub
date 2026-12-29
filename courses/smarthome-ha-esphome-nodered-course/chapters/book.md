# 全屋智能与低代码 IoT 中枢：Home Assistant、ESPHome、Zigbee2MQTT、Node-RED 与 Matter 实战（26 课 + 3 附录）

> **课程衔接**：硬件接线与 MQTT 原理见 [物联网 IoT 全链路](../iot-internet-of-things-course/物联网IoT_全链路零基础到工程教程.html) 与 [智能硬件·UV·开关·Android 控制](../iot-smart-control-camera-uv-android-course/物联网智能硬件与Android手机控制实战_摄像头_紫外线_安全联锁与开关教程.html)；无线协议底层对比见 [短距与广域无线协议全景](../wireless-lpwan-nfc-uwb-rf-course/短距与广域无线协议全景_NFC_UWB_Thread_Matter_LoRa教程.html)。

## 阶段一：全屋智能架构与本地部署（第 1–6 课）

### 第 1 课 `【零基础必修】` 什么是「本地优先」？为何优先选择 Home Assistant
普通云端智能家居像“每次开卧室灯都要先打电话请示外省总部再通知灯泡”，一旦断网或厂家停服，整屋开关会失效。**本地优先（Local-First）**把大脑（Home Assistant）搬回你家小主机/NAS：拔掉宽带照样毫秒级开灯、联动门磁与空调！

先用下面这个 **100% 离线全屋智能配置实验室**体验一键生成 HA 自动化 YAML、ESPHome 节点配置和协议选型：

<!-- WIDGET:ha_automation_builder -->

**5 分钟练习**：在实验室里切到「协议选型器」，确认纽扣门磁和零火开关分别推荐什么协议。


> **主流开发工具 / IDE**：推荐使用 **VS Code（PlatformIO / ESP-IDF / YAML 扩展）** 或 **Arduino IDE / Thonny**，**勿用系统记事本编写固件与配置**。

### 第 2 课 `【零基础必修】` 主机选型对比：树莓派 vs N100 小主机 vs 群晖/NAS
| 方案 | 典型功耗 | 适合场景 | 注意事项 |
| --- | :---: | --- | --- |
| 闲置笔记本 / 旧迷你主机 | 10–25W | 零成本试水入门 | 确认关盖不休眠 |
| Intel N100 低功耗软路由/小主机 | 6–15W | **主力推荐！** 可同时跑 HA + Frigate AI + MQTT | 配 SSD，别跑老旧机械盘卡顿 |
| 树莓派 4/5 | 4–8W | 轻量入门 | **别长期把 HA 数据库狂写在劣质 TF 卡上，易写坏！** |
| NAS Docker | 按机器 | 已有 NAS 顺手部署 | 确认 USB 透传 Zigbee 协调器稳定 |

**5 分钟练习**：写下你现有的空闲设备（旧电脑/NAS/树莓派）决定先用哪种方式零成本启动。

### 第 3 课 `【核心必学】` Docker Compose 5 分钟部署 Home Assistant + Mosquitto
```yaml
services:
  homeassistant:
    image: ghcr.io/home-assistant/home-assistant:stable
    container_name: homeassistant
    network_mode: host # 方便 mDNS 自动发现 Matter/HomeKit/局域网设备
    restart: unless-stopped
    volumes:
      - ./ha_config:/config
      - /etc/localtime:/etc/localtime:ro
```
**提示**：开启 `network_mode: host` 可避免绝大多数无法发现米家/HomeKit/Matter 设备的问题。
**5 分钟练习**：检查 `volumes` 里的 `./ha_config` 路径，理解为什么升级容器镜像不会丢掉你的自动化配置。

### 第 4 课 `【核心必学】` 核心概念四件套：Integration、Device、Entity、Service
把 HA 想成一栋智能大楼：**Integration（集成）**是物业前台对接的品牌驱动；**Device（设备）**是一台物理空调；**Entity（实体）**是空调身上每个可读写的小按钮/读数（如 `climate.living_ac`、`sensor.living_ac_power`）；**Action/Service（动作）**就是“打开灯”“设 26 度”。
**5 分钟练习**：拆解一台“智能插座”，写出它通常暴露出的 3 个典型实体 ID（开关、功率、累计电量）。

### 第 5 课 `【核心必学】` `secrets.yaml` 与目录结构：别把密码贴进配置！
所有 Wi-Fi 密码、MQTT 密码、RTSP 地址、Token 一律放 `secrets.yaml`（并在 `.gitignore` 忽略），主配置里用 `!secret xxx` 引用。养成第一天就**每周自动备份 `/config` 并演练恢复一次**的习惯。
**5 分钟练习**：新建一份不含真实密码的 `secrets.example.yaml` 模板清单。

### 第 6 课 `【核心必学】` 物理双控保底原则：断网/HA 宕机，家人也要能正常开灯！
**全屋智能第一铁律**：绝不要让“重启一次软路由，全家人摸黑上厕所”！灯光开关尽量选**支持本地按键物理继电器/凌动开关**，在 ESPHome/Zigbee 层保留本地绑定（Direct Binding）兜底。
**5 分钟练习**：逐一排查家里客厅灯、走廊灯、卫生间灯在 HA 服务器拔电后还能不能用墙上开关控制。

## 阶段二：ESPHome 免写 C++ 玩转 DIY 硬件（第 7–11 课）

### 第 7 课 `【零基础必修】` ESPHome 是什么？15 行 YAML 替代 300 行 Arduino 代码
如果你只想做“温湿度计 + 雷达 + 小开关 + 屏幕”，用 **ESPHome** 写几行 YAML，它会自动编译固件、生成加密 Native API、自动发现进 Home Assistant，还能网页一键无线 OTA 升级！
**5 分钟练习**：对比 ESPHome YAML 与 Arduino 手写 Wi-Fi/MQTT 重连代码的维护成本。

### 第 8 课 `【核心必学】` ESPHome 必配安全骨架：`encryption`、`ota`、`ap` 应急热点
别忘了配 **`ap:`** 应急回退热点（路由器换密码连不上时，板子会自己开一个带密码热点给你重配 Wi-Fi），以及 **`restore_mode: ALWAYS_OFF`**（高风险开关断电来电默认关！）。
**5 分钟练习**：回到第 1 课工具里生成一个带 `relay_btn` 的 ESPHome YAML，找到 `on_press:` 本地控制字段。

### 第 9 课 `【核心必学】` 接传感器与滤波：`throttle`、`sliding_window_moving_average`
温湿度和功率传感器每隔几百毫秒乱跳 `24.1 → 24.2 → 24.1`，会快速写满 HA 数据库。在 ESPHome 端加 `filters: [sliding_window_moving_average, throttle: 30s]`，在源头就把噪声抚平。
**5 分钟练习**：设计一个“变化超过 0.5℃ 立即上报，否则每 5 分钟心跳一次”的过滤思路（`or: [delta: 0.5, heartbeat: 5min]`）。

### 第 10 课 `【进阶精通】` ESPHome `lambda` 逃生舱与本地断网自治
YAML 搞不定的复杂状态机（如 UV-C 撤离倒计时、特殊串口协议），可以在 `on_...` 里写小段 C++ `lambda: |-`，兼顾低代码开发效率与底层灵活性。
**5 分钟练习**：写出一条“当本地物理按键按下时，无论是否连接 HA 都立即关闭继电器”的逻辑。

### 第 11 课 `【进阶精通】` ESPHome 蓝牙代理（Bluetooth Proxy）扩展全屋覆盖
把几块十几块钱的 ESP32 刷成 `bluetooth_proxy`，插在各个房间插座上，立刻把角落里的蓝牙温湿度计、门锁广播信号通过 Wi-Fi 接力传回 HA，彻底解决蓝牙穿墙差！
**5 分钟练习**：画出家里两居/三居室蓝牙死角，标出 2 个适合放 Bluetooth Proxy 的插座点位。

## 阶段三：Zigbee2MQTT、Matter 与多生态互通（第 12–16 课）

### 第 12 课 `【核心必学】` Zigbee2MQTT 架构：告别品牌私有网关绑定
买一个通用 Zigbee 协调器（如基于 CC2652P/EFR32MG21），配合 **Zigbee2MQTT** 把不同品牌的传感器、开关、窗帘电机全部翻译成标准 MQTT 接入 HA——再也不用装 6 个厂家 App！
**5 分钟练习**：记住 Zigbee 组建 Mesh 的关键——**电池传感器是终端不中继，零火线开关/插座才是增强信号的路由节点！**

### 第 13 课 `【核心必学】` 2.4GHz 频段规划：Wi-Fi 与 Zigbee 信道错开表
Wi-Fi 与 Zigbee 挤在同一个 2.4GHz 频段！**最稳黄金组合**：家里路由器 2.4G 锁在 **信道 1 或 6**，Zigbee 协调器锁在 **信道 25**（且物理 USB 延长线拉离路由器至少 1 米，避开 USB 3.0 干扰！）。
**5 分钟练习**：检查你家路由器当前 2.4GHz 信道是否开了“自动乱跳”。

### 第 14 课 `【核心必学】` Matter 与 Thread：一次配网多生态共享真相
**Matter** 不是新的无线电，而是架在 Wi-Fi/以太网/Thread 之上的“智能家居普通话”。支持同一插座同时接入 Apple Home、Google Home 和 HA 里——但**买前必查**：部分品牌会把“功率统计、高级按键双击”留在自家 App，Matter 只暴露基础开关。
**5 分钟练习**：说出 Thread 与 Matter 的关系（提示：公路 vs 交通语言）。

### 第 15 课 `【进阶精通】` 接入米家/涂鸦本地化方案要点
老玩家对接国内常见家电会用社区维护的本地集成（如支持局域网协议的米家设备组件，具体维护状态以 GitHub 官方仓库为准），选购前优先认准 **支持本地控制、不强绑海外云端** 的型号。
**5 分钟练习**：购买新智能家电前，先查它有没有“本地 LAN / Matter / Zigbee”标签。

### 第 16 课 `【进阶精通】` 语音助手安全桥接（本地语音/音箱联动）
可以用 HA 暴露白名单实体给语音入口，**安全红线**：**门锁、车库门、UV-C 杀菌灯、大功率电热器具一律排除在无声纹确认的语音“一键打开”名单外**（防止室外喊一声打开门锁或误唤醒）。
**5 分钟练习**：列出家里“允许语音直接开”和“禁止纯语音打开”的两份设备清单。

## 阶段四：HA 自动化进阶与 Node-RED 可视化流编排（第 17–21 课）

### 第 17 课 `【核心必学】` HA 自动化四要素：Trigger / Condition / Action / Mode
永远分清 **Trigger（瞬时事件：门“从关变开”那一刻）** 和 **Condition（当下状态：“现在是不是晚上 11 点后”）**！还要会选 `mode`：`single`（忽略重复）、`restart`（有人重新计时）、`queued`（排队执行）。
**5 分钟练习**：解释“卫生间无人延时 3 分钟关灯”为什么一定要选 `mode: restart`。

### 第 18 课 `【核心必学】` 防抖与防反复横跳：迟滞回差（Hysteresis）
空调/除湿机/散热风扇最忌讳“28.0℃ 开、27.9℃ 关”每秒疯跳！用**回差区间**：`> 28.5℃` 开、`< 26.5℃` 关（中间 2℃ 死区保持原状），既保护压缩机又安静省电。
**5 分钟练习**：为阳台“湿度自动控制除湿机”写出开启阈值、关闭阈值与最小运行持续时间。

### 第 19 课 `【核心必学】` Node-RED 入门：像画流程图一样编排复杂 IoT 逻辑
当一个自动化有 5 个分支、3 个定时器、还要调 HTTP/发微信提醒时，YAML 越写越晕。**Node-RED** 用浏览器拖方块连线（`Inject` → `Switch` → `Delay/Trigger` → `MQTT/HA Call Service` → `Debug`），数据流向清晰直观。
```json
// Node-RED Function 节点示例：只允许白天 UV > 6 且防抖后向下游放行
const uv = Number(msg.payload?.uv_index ?? -1);
if (uv < 0) return null; // 异常读数直接丢弃
if (uv > 6) {
  msg.payload = { state: "CLOSE", reason: `UV=${uv}` };
  return msg;
}
return null;
```
**5 分钟练习**：画出“下雨传感器触发 → 若窗开着 → 关窗 + 推通知 + 等 10 分钟复查是否已关到位”的 5 节点流程图。

### 第 20 课 `【进阶精通】` Node-RED 接入 MQTT 与 HA 状态机实战
配合 `node-red-contrib-home-assistant-websocket` 插件，可以把“离家布防”“回家迎宾”“深夜节能”“漏水紧急关阀”做成四张独立的 Flow 标签页，每次改动点 `Deploy` 秒级热生效。
**5 分钟练习**：为“漏水传感器触发”设计高优先级闭环（发告警 + 关水阀 + 亮红灯提示，且不依赖云端）。

### 第 21 课 `【进阶精通】` 通知与告警防轰炸：冷却窗口与分级推送
门磁被风吹晃、温湿度临界波动时，手机 1 分钟震 50 条等于把真告警淹没！务必加 **Rate Limit（如同类告警 15 分钟内最多推 1 次）** 并区分 `INFO`（静默）和 `CRITICAL`（强提醒）。
**5 分钟练习**：设计家里 3 级告警表（低：电量 < 15%；中：门未关超 5 分钟；高：漏水/烟雾/UV-C 联锁跳闸）。

## 阶段五：看板美学、远程安全与备份运维（第 22–26 课）

### 第 22 课 `【核心必学】` Lovelace 手机端简洁仪表盘设计原则
别把 80 个温度电流曲线全糊在首页！好看板遵循 **3 秒法则**：第一屏只放「离家/回家模式 + 常用灯/空调 + 门磁/安防总览 + 高风险告警卡」，明细统计藏进二级 tab。
**5 分钟练习**：精简出你手机首页最常用的 6 张卡片，砍掉一半不常用的诊断实体。

### 第 23 课 `【核心必学】` 安全远程访问：WireGuard / Tailscale vs 裸露端口
**绝对禁止**把 `8123`（HA）和 `1880`（Node-RED）直接做路由器端口映射暴露公网！优先用 **WireGuard / Tailscale / Cloudflare Tunnel（带 Zero Trust 登录校验）** 实现加密远程访问，并强制开启 HA 的 **2FA 双因素认证**。
**5 分钟练习**：检查你的 HA 登录账号是否开启了 TOTP 2FA 验证。

### 第 24 课 `【核心必学】` 3-2-1 自动备份与安全升级（先看 Breaking Changes）
升级 HA 大版本前，先点一次 **Full Backup** 并看更新日志里的 **Breaking Changes（不兼容变更）**；把备份自动同步一份到异地云盘/另一台设备，并**每半年真正演练一次恢复**。
**5 分钟练习**：记住 “没验证过能不能恢复的备份，不叫备份”。

### 第 25 课 `【进阶精通】` 全屋能耗监测与电费异常告警
给冰箱、热水器、服务器插上带功率计量的 3C 认证插座，在 HA 的 **Energy 看板**里就能看到每日/每月耗电大户，还能加一条“冰箱功率连续 2 小时接近 0W → 推送检查跳闸提醒”！
**5 分钟练习**：想想功率监测还能做哪些生活自动化（如洗衣机功率降到 < 3W 持续 3 分钟 → 提醒晾衣服）。

### 第 26 课 `【精通实战】` 毕业实战：一套不断网也能跑的全屋智能交付方案
整合本课技能交付一套完整配置文档：`网络规划（VLAN/信道）` + `Docker Compose（HA + Mosquitto + Zigbee2MQTT + Node-RED）` + `1 个 ESPHome 节点` + `3 条防抖自动化` + `安全备份策略`，能自己家落地也能当全屋智能工程师项目案例！
**5 分钟练习**：用一页 Markdown 画出你家（或模拟两居室）的设备拓扑与断网应急方案。

## 附录

### 附录 A：核心端口与安全策略速查表
| 服务 | 默认端口 | 建议访问范围 | 安全要求 |
| --- | :---: | :---: | :--- |
| Home Assistant | `8123` | 局域网 / VPN | 强制强密码 + 2FA |
| Mosquitto MQTT | `1883` / `8883(TLS)` | 局域网 / IoT VLAN | 禁匿名、独立 ACL |
| Zigbee2MQTT Web | `8080` | 仅管理内网 | 配鉴权 Token，禁公网 |
| Node-RED | `1880` | 仅管理内网 / VPN | 开启 `adminAuth` 登录 |
| ESPHome Dashboard | `6052` | 仅管理内网 | `secrets.yaml` 隔离密钥 |

### 附录 B：全屋智能选购与施工 8 条选购与施工注意事项
- [ ] 开关底盒优先预留 **零火线**（单火开关低功率灯容易鬼火闪烁且无法作 Zigbee 路由）
- [ ] Wi-Fi 锁 1/6 信道，Zigbee 锁 25 信道，协调器用 USB 2.0 延长线
- [ ] 全部大功率与 220V 产品认准 **3C 认证**，强电接线持证施工
- [ ] 核心照明保留物理按键直控兜底
- [ ] 不把管理端口暴露公网，开启 2FA 与异地备份

### 附录 C：高频故障排查 3 板斧
1. **设备全离线**：先看 Zigbee/MQTT 容器日志 → 再查协调器 USB 路径变动（用 `/dev/serial/by-id/...` 替代会漂移的 `/dev/ttyUSB0`！）。
2. **自动化不触发**：打开 HA 的 **Trace（执行轨迹）** 一眼看到卡在 Trigger、Condition 还是 Action。
3. **重启后实体变成 `unavailable`**：检查保留消息 `Retained`、设备供电与 IP 是否因 DHCP 变更（建议给关键硬件绑静态 DHCP）。

## 工程要点与常用工具

### 一、3 条核心工程要点
1. **USB 串口设备永远写 `/dev/serial/by-id/...`**，别写 `/dev/ttyUSB0`，插拔一次 U 盘序号飘了全屋 Zigbee 设备会离线。
2. **零火开关胜过一切单火方案**，装修能拉零线就一定拉零线，后期稳定度差十倍。
3. **先画断网保底方案，再写花哨自动化**；家人觉得“稳定不添乱”的智能家居才是好系统。

### 二、常见故障复盘与排查顺序
> ⚠️ 常见故障：把 Node-RED/HA 直接端口映射公网被扫爆；TF 卡跑半年写坏配置全丢；路由器自动跳信道把 Zigbee 压成瘫痪。排查顺序：① 立即关公网端口映射并轮换全部密码/Token；② 固定 2.4G 与 Zigbee 信道并换延长线；③ 切 SSD + 启用自动备份与恢复演练。

### 三、常用工具与排查顺序
- **Home Assistant Trace**：自动化秒级可视化排错
- **MQTTX**：核验 Zigbee2MQTT 原始 JSON
- **Portainer / Dockge**：清爽管理家庭 Docker 容器栈

> **组合用法口诀**：零火底盒留余量 → `by-id` 挂协调器 → 信道错开 1/6 vs 25 → 本地按键保底 → `Trace` + `MQTTX` 定位排障！
