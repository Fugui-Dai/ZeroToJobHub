# 机器人与 ROS 2 具身智能零基础到实战教程


现代机器人软件工程的通用中间件是 **ROS 2（Robot Operating System 2）**。它不是传统意义上的操作系统（如 Linux 或 Windows），而是运行在 Ubuntu Linux 等宿主系统之上的**机器人通信框架、工具链与标准生态**，用于把激光雷达、相机、IMU、导航规划、机械臂控制与底层电机驱动解耦并连接为可观测、可复用的分布式系统。

> **与项目内已有课程的衔接**：底盘电机驱动与单片机电控 → **[嵌入式全套（100 课）](../embedded-course/embedded_course.html)**；ROS 2 核心编程 → **[C++（108 课）](../cpp-zero-to-job/cpp_full_course.html)** 与 **[Python（26 课）](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html)**；网络通信 → **[网络与 OS 课](../network-os-sysdesign-course/计算机网络_OS_消息队列与系统设计深入教程.html)**。

> **机械与电气安全红线**：涉及真实大扭矩电机、机械臂、轮式底盘、激光器或锂电池的实验，必须遵守以下规范：① 现场配备触手可及的**物理红色急停开关（E-Stop）**（直接切断动力电源或驱动使能，不依赖软件）；② 首次调试**架空驱动轮离地**，设定速度与力矩软限位，清空安全半径；③ **Simulation First**：逻辑、TF、导航与控制算法优先在仿真器（Gazebo / MuJoCo / Isaac Sim）中跑通验证；④ LiPo/锂电严格防短路、防穿刺、防过充，鼓包或破损电池立即停用并按危废规范处置。

> **主流开发工具 / IDE**：推荐使用 **VS Code（安装 C/C++、CMake Tools、Python、ROS / URDF 扩展）或 CLion**，配合 **RViz2、Foxglove Studio、rqt 工具箱**；避免使用系统记事本编辑代码与 YAML 配置。版本提示：ROS 2 发行版、Gazebo 版本与依赖包名随 Ubuntu LTS 演进，具体命令参数以官方最新文档（`docs.ros.org`）为准。

---

## 阶段一：机器人构成与核心直觉（第 1–5 课）

### 第 1 课 ：机器人三件套：感知 → 决策 → 执行（Sense-Plan-Act）`【零基础必修】`

用人体系统类比机器人硬件与软件分层：
- **感知（眼睛、耳朵、前庭）**：激光雷达（LiDAR）、RGB-D 深度相机、IMU（惯性测量单元）、轮速编码器、力矩传感器。
- **决策（大脑与神经中枢）**：工控机 / NVIDIA Jetson / 树莓派运行 **ROS 2**，完成建图（SLAM）、定位、路径规划、视觉识别与任务调度。
- **执行（肌肉与骨骼）**：无刷/有刷电机、伺服舵机、机械臂关节 + 底层 MCU（STM32 / ESP32）闭环驱动器 + 物理急停回路。

#### 机器人与 ROS 2 系统分层架构

```text
+-----------------------+ +-----------------------------------+ +---
  ----------------------+
| 感知层 (Sensors) | | 中间件与决策层 (ROS 2 / Ubuntu) | | 执行层 (A
  ctuators/MCU) |
| - 2D/3D LiDAR | | - DDS 通信: Topic/Service/Action | | - 底盘/关节
  控制板 (CAN) |
| - RGB-D 深度相机 | ---> | - TF2 坐标变换树 (REP-103 右手系) | --->
  | - 电流/速度/位置 PID |
| - IMU / 轮速编码器 | | - 定位建图: SLAM / AMCL / EKF | | - 编码器
  反馈回上位机 |
| - 碰撞/超声/急停信号 | | - 规划: Nav2 / MoveIt 2 | | - 硬件 E-Stop
  切断使能 |
+-----------------------+ +-----------------------------------+ +---
  ----------------------+
```

#### 核心物理量与单位换算表（REP-103 国际标准）

| 物理量 | ROS 2 约定单位 | 常见换算与量级参考 | 常见错误 |
| :--- | :--- | :--- | :--- |
| 长度 / 位移 | 米（`m`） | `1 m = 100 cm = 1000 mm` | 把激光雷达毫米值直接当米写入 |
| 角度 | 弧度（`rad`） | `1 rad ≈ 57.2958°`；`π rad = 180°` | 把 `90°` 直接传入三角函数或四元数接口 |
| 线速度 | 米/秒（`m/s`） | 室内巡检车常用 `0.2–0.8 m/s` | 把 `km/h` 当 `m/s`（差 3.6 倍） |
| 角速度 | 弧度/秒（`rad/s`） | `1 rad/s ≈ 9.55 rpm` | 把 `deg/s` 当 `rad/s` 导致转向猛甩 |
| 时间戳 | 秒 + 纳秒（`sec, nanosec`） | 仿真须统一使用 `use_sim_time:=true` | 混用系统墙钟与仿真时钟导致 TF 过期 |

**核心概念速查（扫地机器人映射）**：感知器 = 顶部 LiDAR / 沿墙红外 / 悬崖跌落传感器 / 轮速编码器；大脑 = 嵌入式 Linux 主控跑建图与覆盖路径规划；执行器 = 左右驱动轮电机、主刷电机、边刷电机与风机。

| 典型错误 | 正确做法 |
| :--- | :--- |
| 用上位机 Python 直接高频输出 PWM（脉宽调制调速/调压） 控制电机 | 上位机 ROS 2 发 `/cmd_vel` 目标速度，底层 MCU（C/RTOS）做 1kHz 闭环 PID |
| 未做急停硬断电，仅在代码里写 `if stop: return` | 急停按钮串入电机驱动使能/供电回路，软件死机时仍可拍停 |

**实操任务**：列出目标机器人（如两轮差速巡检车）的 4 个传感器、1 个主控算力板、2 个执行器，并分别标注其接口协议（USB / Ethernet / UART / CAN）。

### 第 2 课 ：坐标系 TF 与“左右手规则”（机器人第一道必过关）`【核心必学】`

机器人身上每个部件都有独立参考系：全局地图 `map`、连续里程计 `odom`、底盘中心 `base_link`、雷达 `laser_frame`、相机 `camera_link`。**ROS 约定 REP-103 右手直角坐标系：`X` 向前、`Y` 向左、`Z` 向上**；绕轴正方向遵守右手螺旋定则（拇指指向轴正方向，四指弯曲方向为正旋转，绕 Z 轴逆时针 Yaw 为正）。

**标准 TF 坐标树链路**：
```text
map ──(SLAM / AMCL 低频修正跳跃)──► odom ──(轮速+IMU 连续平滑但会漂
  移)──► base_link
├──► laser_frame (固定静态变换)
├──► imu_link (固定静态变换)
└──► camera_link ──► camera_optical_frame (Z朝前, X朝右, Y朝下)
```
> 注意：`camera_optical_frame`（光学坐标系）遵循计算机视觉惯例：**Z 沿光轴朝前、X 朝右、Y 朝下**，与机器人机身 `X前 Y左 Z上` 相差一组固定欧拉角旋转 `(-π/2, 0, -π/2)`（`rpy`）。

**数值算例（坐标变换）**：激光雷达安装在 `base_link` 前方 `0.20 m`、上方 `0.15 m`（`xyz = (0.20, 0, 0.15)`，无旋转）。雷达扫到正前方障碍物在 `laser_frame` 下坐标为 `(1.50, 0.30, 0.00)`，则它在 `base_link` 下坐标为 `(1.70, 0.30, 0.15)`。

```bash
# 发布静态 TF 变换: base_link -> laser_frame (x=0.20, y=0.0, z=0.15, roll=0, pitch=0, yaw=0)
ros2 run tf2_ros static_transform_publisher \
  --x 0.20 --y 0.0 --z 0.15 --roll 0.0 --pitch 0.0 --yaw 0.0 \
  --frame-id base_link --child-frame-id laser_frame

# 实时查看两个坐标系之间的相对变换
ros2 run tf2_ros tf2_echo base_link laser_frame

# 导出完整 TF 树为 PDF 文件用于核查断链与频率
ros2 run tf2_tools view_frames
```

| 典型错误 | 正确做法 |
| :--- | :--- |
| 把 `map -> base_link` 与 `odom -> base_link` 同时发布，导致树出现双父节点 | 严格保持单一父节点：`map -> odom`（定位节点发），`odom -> base_link`（里程计节点发） |
| 雷达倒装但未在 TF 中设 `roll = π (3.14159)`，导致地图左右镜像 | 用 `static_transform_publisher` 或 URDF 精确填入旋转弧度，在 RViz2 核对墙面方向 |

**排障清单**：`tf2_echo` 报错 `Frame does not exist` → ① 确认 `static_transform_publisher` 是否存活；② 用 `view_frames` 查是否存在孤立子树；③ 确认节点 `use_sim_time` 参数一致。

### 第 3 课 ：PID 控制大白话（让机器人走稳、停准、不抽搐）`【核心必学】`

用“洗澡调水温”理解闭环控制公式：设定值 `r(t)`，实测反馈 `y(t)`，误差 `e(t) = r(t) - y(t)`：

`u(t) = K_p·e(t) + K_i·∫₀ᵗ e(τ) dτ + K_d·de(t)/dt`

- **P（比例）**：误差越大输出越强。仅用 P 会产生稳态误差或围绕目标来回过冲。
- **I（积分）**：累计历史微小误差以消除稳态偏差（如电机克服静摩擦或斜坡重力）。**工程必须加积分抗饱和（Anti-Windup）**：输出限幅时暂停积分或钳制 `integral` 上下限。
- **D（微分）**：按误差变化率提前阻尼“踩刹车”，抑制过冲震荡。对高频传感器噪声敏感，工程上常对微分项做低通滤波或直接对测量值求导（Derivative on Measurement）。

#### 离散位置式 PID 最小 C++ 实现（带限幅与抗积分饱和）

```cpp
struct PidController {
    double kp, ki, kd;
    double out_min, out_max;
    double integ_min, integ_max;
    double integral = 0.0;
    double prev_err = 0.0;

    double update(double target, double measured, double dt) {
        if (dt <= 1e-6) return 0.0;
        double err = target - measured;
        integral += err * dt;
        // 抗积分饱和钳制
        if (integral > integ_max) integral = integ_max;
        if (integral < integ_min) integral = integ_min;
        double deriv = (err - prev_err) / dt;
        prev_err = err;
        double u = kp * err + ki * integral + kd * deriv;
        if (u > out_max) u = out_max;
        if (u < out_min) u = out_min;
        return u;
    }
};
```

**数值算例**：轮速目标 `1.0 m/s`，实测 `0.6 m/s`（误差 `0.4`），上次误差 `0.5`，周期 `dt = 0.02 s`，参数 `Kp = 2.0, Ki = 0.5, Kd = 0.05`，当前积分累计 `0.1`：
`P = 2.0 × 0.4 = 0.80`，`I = 0.5 × (0.1 + 0.4×0.02) = 0.054`，`D = 0.05 × (0.4 - 0.5)/0.02 = -0.25`，输出 `u = 0.604`（D 项因误差快速缩小提前收力刹车）。

**工程调参步骤（先 P、再 D、最后 I）**：
1. `Ki = 0, Kd = 0`，将 `Kp` 从小逐步增大至系统响应较快并出现轻微等幅震荡。
2. 逐步增大 `Kd` 抑制超调与震荡，直至阶跃响应平稳无抖动。
3. 若存在明显稳态残差，缓慢加入小 `Ki`（通常为 `Kp` 的 1%–10%）。

| 典型错误 | 正确做法 |
| :--- | :--- |
| 在 `loop()` 里无固定周期 `dt`，用写死系数累加积分 | 使用定时器固定周期（如 100Hz/1kHz）并传入实测 `dt` |
| 轮子被堵转后积分疯狂累加，松开瞬间猛冲 | 启用积分限幅与输出限幅，或堵转检测触发急停 |

### 第 4 课 机器人常见传感器速查（LiDAR / IMU / 深度相机）等 2 个连续主题

#### 1. 机器人常见传感器速查（LiDAR / IMU / 深度相机）

| 传感器 | 测量物理量 | 优势 | 局限与盲区 | ROS 2 标准消息类型 |
| :--- | :--- | :--- | :--- | :--- |
| **2D 激光雷达（LiDAR）** | 水平截面距离与角度 | 黑暗稳定、精度高（cm 级）、算力开销小 | 漏检悬空桌面、玻璃门、深色吸光面、低矮地毯 | `sensor_msgs/msg/LaserScan` |
| **3D 激光雷达** | 三维点云 `(x,y,z,intensity)` | 全向立体障碍感知，室外强光可靠 | 价格与功耗较高，雨雾灰尘会产生噪点 | `sensor_msgs/msg/PointCloud2` |
| **IMU（6轴/9轴）** | 线加速度 + 角速度（+磁力计） | 频率高（100–1000Hz），抗瞬时遮挡 | 积分漂移明显，磁力计怕铁皮与高压线 | `sensor_msgs/msg/Imu` |
| **RGB-D 深度相机** | 彩色图 + 逐像素深度图 | 识别语义类别与悬空/低矮障碍 | 室外强光（红外结构光）失效、玻璃反光 | `sensor_msgs/msg/Image` + `CameraInfo` |
| **轮速编码器** | 电机转角与转速脉冲 | 成本极低、响应快 | 打滑、胎压变化会引发累计里程漂移 | `nav_msgs/msg/Odometry` |

**工程融合方案**：单靠轮速计转弯易打滑漂移，单靠 IMU 双重积分几秒就飞出数十米。常规移动机器人采用 **`robot_localization` 包的扩展卡尔曼滤波（EKF）** 融合轮速线速度 + IMU 角速度/航向，输出稳定平滑的 `odom -> base_link` 里程计。

**排障清单**：① 检查雷达扫描频率（`ros2 topic hz /scan` 是否达标 10Hz）；② 确认 `Imu` 静止时 Z 轴线加速度约 `+9.81 m/s²`（判断坐标系朝向与单位）；③ 深度相机需核对 `camera_info` 焦距与畸变参数非全零。

#### 2. 正运动学（FK）vs 逆运动学（IK）

- **正运动学（FK，Forward Kinematics）**：已知各关节角度 `q = [q1, q2, ..., qn]`，通过连杆变换矩阵（如 DH 参数或 URDF 链）连乘求末端执行器位姿 `T = (x, y, z, roll, pitch, yaw)`。结果**唯一且计算极快**。
- **逆运动学（IK，Inverse Kinematics）**：已知目标抓取位姿 `T_target`，反解关节角 `q`。可能出现三种情况：① **无解**（超出工作空间臂展）；② **多解**（如肘部朝上/朝下均可到达同一点）；③ **奇异点（Singularity）**（雅可比矩阵降秩，末端微小移动需关节无限大速度）。

##### 平面 2 自由度机械臂解析算例

连杆长度 `L1 = 0.3 m`, `L2 = 0.3 m`，关节角 `θ1 = 0°`, `θ2 = 90°`（`π/2 rad`）：
- **FK 计算**：
  - `x = L1 cos(0°) + L2 cos(0°+90°) = 0.3 × 1 + 0.3 × 0 = 0.30 m`
  - `y = L1 sin(0°) + L2 sin(0°+90°) = 0.3 × 0 + 0.3 × 1 = 0.30 m`
- **IK 反求** `(x, y) = (0.30, 0.30)`：
  - `cos(θ2) = (x² + y² - L1² - L2²) / (2 L1 L2) = (0.09+0.09-0.09-0.09) / 0.18 = 0` → `θ2 = +90°` 或 `-90°`（**两组解：肘下 / 肘上**）。
  - 工程中优先挑选距离当前关节角 `q_cur` 总变化量最小且远离限位的那组解，避免机械臂突然大幅甩臂。

| 典型错误 | 正确做法 |
| :--- | :--- |
| IK 求解失败未判返回值，直接下发全零或上一次脏角度 | 检查求解成功标志、关节限位与最大单步跳变阈值 |
| 忽略奇异点导致关节速度超限报错 | 使用带阻尼最小二乘（DLS）的数值求解器或 MoveIt 2 规划 |

### 第 5 课 ：环境准备与为什么选 ROS 2（告别老旧 ROS 1）`【零基础必修】`

ROS 1 已正式 EOL（停止维护），新项目一律基于 **ROS 2 LTS 发行版**（以官方最新文档为准：Ubuntu 22.04 LTS 对应 **Humble Hawksbill**，Ubuntu 24.04 LTS 对应 **Jazzy Jalisco**）。

#### ROS 1 与 ROS 2 核心差异

| 维度 | ROS 1（已 EOL） | ROS 2（当前工业与科研主流） |
| :--- | :--- | :--- |
| 通信架构 | 单点中心 `roscore`（挂掉全瘫） | 去中心化 **DDS**（自动发现、节点容错） |
| 实时性与 QoS | 无 QoS 策略，偏 TCP 易阻塞 | 原生支持 `Reliable/BestEffort`、Deadline 等 QoS |
| 平台支持 | 仅限 Linux 为主 | 原生支持 Linux、Windows、macOS 及 MCU（micro-ROS） |
| 安全机制 | 明文无鉴权 | 支持 SROS 2（DDS-Security 加密与权限） |

**环境搭建方案对比**：
- **Ubuntu 原生双系统 / 独立工控机**：GPU 直通与 USB 串口/雷达驱动最稳，推荐实战首选（预留磁盘 `≥ 30–50 GB`）。
- **Docker 容器**：依赖隔离干净、团队复现快，但需配置 GUI 转发（X11/Wayland）与 `--net=host` 才能流畅跑 RViz2 和 DDS 组播。
- **WSL2（Windows）**：入门写代码方便，但 USB 传感器透传需 `usbipd-win`，高帧率仿真性能略逊原生 Linux。

```bash
# 快速体检环境是否就绪（以 Ubuntu 22.04 Humble 为例）
source /opt/ros/humble/setup.bash
printenv | grep -E "ROS_DISTRO|ROS_VERSION|ROS_DOMAIN_ID"
ros2 doctor --report | head -n 40
```

**常用环境变量**：将 `source /opt/ros/humble/setup.bash` 和 `export ROS_DOMAIN_ID=42`（多台机器同局域网隔离调试）写入 `~/.bashrc`。

---

## 阶段二：ROS 2 核心编程与仿真（第 6–12 课）

### 第 6 课 ROS 2 计算图四大金刚（Node / Topic / Service / Action）等 2 个连续主题

#### 1. ROS 2 计算图四大金刚（Node / Topic / Service / Action）

| 机制 | 通信模式 | 适用场景 | 典型实例 |
| :--- | :--- | :--- | :--- |
| **Node（节点）** | 单一职责独立进程/组件 | 驱动、感知、规划、控制模块解耦 | `lidar_node`、`nav2_controller` |
| **Topic（话题）** | 发布/订阅（Pub/Sub，异步单向流） | 高频连续数据流，一对多/多对多 | `/scan`（10Hz）、`/cmd_vel`（20Hz）、`/imu`（100Hz） |
| **Service（服务）** | 客户端/服务端（Req/Resp） | 低频、瞬时完成的指令或查询 | `/reset_odom`、`/set_parameters`、开关继电器 |
| **Action（动作）** | Goal + Feedback + Result（可取消） | 耗时长、需进度反馈且支持中断的任务 | `/navigate_to_pose`、机械臂轨迹执行 |

```bash
# 常用计算图调试命令
ros2 node list
ros2 topic list -t
ros2 topic pub --rate 10 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.2}, angular: {z: 0.0}}"
ros2 service list -t
ros2 action list -t
```

| 典型错误 | 正确做法 |
| :--- | :--- |
| 在 Service 回调函数中 `sleep` 几十秒等机器人跑完导航 | 长耗时任务必须用 Action，避免阻塞执行器导致服务超时 |
| 把所有代码塞进一个几千行的 God Node | 按传感器驱动 / 算法 / 控制拆分节点，单点崩溃易重启隔离 |

**实操任务**：设计送餐机器人的通信接口：选出至少 2 个 Topic（如 `/battery_state`、`/scan`）、1 个 Service（如 `/clear_costmap`）与 1 个 Action（如 `/go_to_table`），并写出消息/接口类型。

#### 2. QoS 服务质量（“话题发了却收不到”头号元凶）

DDS 的 **QoS（Quality of Service）** 决定了节点之间如何投递消息。关键 4 个策略：
1. **Reliability（可靠性）**：`RELIABLE`（丢包重传，保证到达，如指令/地图） vs `BEST_EFFORT`（尽力而为，不重传保低延迟，如雷达/相机高帧率流）。
2. **Durability（持久性）**：`VOLATILE`（只收订阅之后的新消息） vs `TRANSIENT_LOCAL`（晚加入的订阅者也能收到历史最后 N 条，如 `/map` 静态地图）。
3. **History & Depth（队列深度）**：`KEEP_LAST` 保留最近 `N` 条 vs `KEEP_ALL`。
4. **Liveliness / Deadline**：监控发布者是否存活或按时发包。

##### QoS 兼容性矩阵（发布者 vs 订阅者）

| 发布者（Publisher） | 订阅者（Subscriber） | 是否连通 | 说明 |
| :--- | :--- | :---: | :--- |
| `RELIABLE` | `RELIABLE` | 通 | 控制指令、关键状态推荐 |
| `RELIABLE` | `BEST_EFFORT` | 通 | 向下兼容 |
| **`BEST_EFFORT`** | **`RELIABLE`** | **不通（静默丢弃）** | **新手最高频坑点**，无报错但零数据 |
| `TRANSIENT_LOCAL` | `VOLATILE` | 通 | 不接收历史消息 |
| **`VOLATILE`** | **`TRANSIENT_LOCAL`** | **不通** | 晚启动节点拿不到消息 |

```bash
# 查看某个话题的发布者/订阅者完整 QoS 策略，一眼定位不兼容
ros2 topic info -v /scan
```

```python
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy

sensor_qos = QoSProfile(
    reliability=ReliabilityPolicy.BEST_EFFORT,
    history=HistoryPolicy.KEEP_LAST,
    depth=5,
)
# 或直接使用内置预设：from rclpy.qos import qos_profile_sensor_data
```

### 第 7 课 ：工作空间、`colcon build` 与常用 CLI 体检命令`【核心必学】`

标准 ROS 2 工作空间目录结构：
```text
~/ros2_ws/
├── src/                # 唯一手动编写源码的目录（可放多个功能包 package）
│   └── my_robot_pkg/
│       ├── package.xml # 包名、版本与依赖声明
│       ├── setup.py    # Python 包入口点 (console_scripts) 或 CMakeLists.txt (C++)
│       ├── my_robot_pkg/
│       ├── launch/
│       └── config/
├── build/              # 编译中间产物（可随时安全删除重编）
├── install/            # 编译结果与 setup.bash 环境脚本
└── log/                # 编译与运行日志
```

```bash
# 创建并编译 Python 功能包标准流程
mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src
ros2 pkg create --build-type ament_python --license Apache-2.0 my_ro
  bot_pkg --dependencies rclpy std_msgs geometry_msgs

cd ~/ros2_ws
# --symlink-install 让 Python/launch/yaml 修改免重编直接生效
colcon build --packages-select my_robot_pkg --symlink-install

# 每次新开终端必须 source（overlay 在底层 /opt/ros 之上）
source install/setup.bash

# 录制与回放黑匣子数据包（离线复现现场问题）
ros2 bag record -o field_test /scan /odom /tf /tf_static /cmd_vel
ros2 bag info field_test
ros2 bag play field_test --clock
```

| 典型错误 | 正确做法 |
| :--- | :--- |
| 在 `src/` 目录下误执行 `colcon build`，导致目录污染 | 退回 `~/ros2_ws` 根目录执行；误建的 `build/install/log` 删净后重编 |
| 编译成功但 `ros2 run` 提示 `Package not found` | 当前终端漏了 `source install/setup.bash` |

### 第 8 课 ：用 Python (`rclpy`) / C++ (`rclcpp`) 写最小节点`【核心必学】`

工程分工规律：AI 视觉、脚本工具、高层业务调度常用 **`rclpy`**；高频闭环控制、点云滤波、路径规划与硬件驱动优先使用 **`rclcpp`**（避免 Python GIL 与 GC 抖动）。

#### Python (`rclpy`) 最小订阅+发布联动节点

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class Talker(Node):
    def __init__(self):
        super().__init__("talker")
        self.pub = self.create_publisher(String, "chatter", 10)
        self.count = 0
        self.create_timer(1.0, self.on_tick)

    def on_tick(self):
        msg = String()
        msg.data = f"hello ros2 #{self.count}"
        self.pub.publish(msg)
        self.get_logger().info(f"published: {msg.data}")
        self.count += 1

def main(args=None):
    rclpy.init(args=args)
    node = Talker()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
```

#### C++ (`rclcpp`) 对应最小发布节点

```cpp
#include <chrono>
#include <memory>
#include <string>
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

using namespace std::chrono_literals;

class TalkerCpp : public rclcpp::Node {
public:
    TalkerCpp() : Node("talker_cpp"), count_(0) {
        pub_ = create_publisher<std_msgs::msg::String>("chatter", 10);
        timer_ = create_wall_timer(1000ms, [this]() {
            std_msgs::msg::String msg;
            msg.data = "hello cpp #" + std::to_string(count_++);
            pub_->publish(msg);
        });
    }
private:
    rclcpp::Publisher<std_msgs::msg::String>::SharedPtr pub_;
    rclcpp::TimerBase::SharedPtr timer_;
    size_t count_;
};

int main(int argc, char** argv) {
    rclcpp::init(argc, argv);
    rclcpp::spin(std::make_shared<TalkerCpp>());
    rclcpp::shutdown();
    return 0;
}
```

> 关键点：发布者 `queue_size=10` 是历史队列深度；`create_timer(1.0, ...)` 表示发布频率为 `1 Hz`；Python 新建节点后需在 `setup.py` 的 `console_scripts` 注册入口并 `colcon build`。

### 第 9 课 ：Launch 启动文件与 YAML 参数管理`【核心必学】`

系统包含十余个节点时，通过 Python `*.launch.py` 一键编排启动并外置 `params.yaml` 参数文件，实现**改限速、改雷达偏移、改 PID 无需重新编译**。

#### `config/params.yaml` 示例

```yaml
drive_controller:
  ros__parameters:
    max_linear_vel: 0.50   # m/s 安全软限位
    max_angular_vel: 1.00  # rad/s
    control_rate_hz: 50
    use_sim_time: false
```

#### `launch/bringup.launch.py` 示例

```python
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    pkg_dir = get_package_share_directory("my_robot_pkg")
    params_file = os.path.join(pkg_dir, "config", "params.yaml")
    use_sim = LaunchConfiguration("use_sim_time")

    return LaunchDescription([
        DeclareLaunchArgument("use_sim_time", default_value="false"),
        Node(
            package="my_robot_pkg",
            executable="drive_controller",
            name="drive_controller",
            output="screen",
            parameters=[params_file, {"use_sim_time": use_sim}],
            remappings=[("/cmd_vel", "/diff_drive/cmd_vel")],
        ),
    ])
```

**常用运行与在线调参命令**：
```bash
ros2 launch my_robot_pkg bringup.launch.py use_sim_time:=true
ros2 param list /drive_controller
ros2 param get /drive_controller max_linear_vel
ros2 param set /drive_controller max_linear_vel 0.30
```

| 典型错误 | 正确做法 |
| :--- | :--- |
| YAML 顶层节点名与 launch 中的 `name` 不一致，参数静默落回默认值 | 保证 YAML 首行与节点名（或使用 `/**` 通配）完全一致 |
| `setup.py` / `CMakeLists.txt` 忘了 install `launch/` 和 `config/` 目录 | 确认构建规则将资源拷贝至 `share/<pkg>/` 后再执行 `colcon build` |

### 第 10 课 ：URDF / Xacro 描述机器人身材与关节`【核心必学】`

**URDF（Unified Robot Description Format）** 用 XML 描述机器人的连杆（`link`：质量、惯量矩阵、外观 `visual`、碰撞体 `collision`）与关节（`joint`：`fixed` 固定 / `continuous` 连续旋转车轮 / `revolute` 有限角度舵机 / `prismatic` 平移滑轨）。**Xacro** 在 URDF 基础上增加宏定义、变量与数学表达式，消除大规模重复 XML。

```xml
<?xml version="1.0"?>
<robot xmlns:xacro="http://www.ros.org/wiki/xacro" name="mini_bot">
  <xacro:property name="chassis_len" value="0.40"/>
  <xacro:property name="chassis_wid" value="0.30"/>
  <xacro:property name="chassis_hgt" value="0.12"/>
  <xacro:property name="mass" value="4.0"/>

  <link name="base_link">
    <visual>
      <geometry><box size="${chassis_len} ${chassis_wid} ${chassis_hgt}"/></geometry>
      <material name="gray"><color rgba="0.3 0.3 0.35 1.0"/></material>
    </visual>
    <collision>
      <geometry><box size="${chassis_len} ${chassis_wid} ${chassis_hgt}"/></geometry>
    </collision>
    <inertial>
      <mass value="${mass}"/>
      <!-- 长方体惯量公式: Ixx = m(w^2+h^2)/12 -->
      <inertia ixx="0.0348" ixy="0" ixz="0" iyy="0.0581" iyz="0" izz="0.0833"/>
    </inertial>
  </link>
</robot>
```

**常用体检命令**：
```bash
xacro my_bot.urdf.xacro > /tmp/my_bot.urdf
check_urdf /tmp/my_bot.urdf
```

| 典型错误 | 正确做法 |
| :--- | :--- |
| `<collision>` 直接引用几十万三角面的 CAD STL 文件导致仿真卡顿至 2 FPS | `<visual>` 用精细网格，`<collision>` 简化为长方体/圆柱体 |
| `<inertial>` 填写全零或负值，Gazebo 加载后模型瞬间飞天或报错消失 | 按几何体公式计算真实正质量与惯量矩阵（`ixx/iyy/izz > 0`） |

### 第 11 课 RViz2（透视机器人脑中世界）vs Gazebo（物理仿真）等 2 个连续主题

#### 1. RViz2（透视机器人脑中世界）vs Gazebo（物理仿真）

| 对比维度 | RViz2 | Gazebo / Isaac Sim / MuJoCo |
| :--- | :--- | :--- |
| 本质 | **数据可视化工具**（不模拟物理） | **物理引擎仿真器**（含重力、摩擦、碰撞） |
| 展示内容 | 点云、TF 树、代价地图、路径、机器人模型 | 虚拟世界房间、光源、真实受力与传感器模拟 |
| 交互影响 | 在里面拖障碍物不会挡住真机/仿真车 | 在世界里放箱子会真实产生激光遮挡与碰撞 |
| 常用配合 | 订阅 Gazebo 或真机发布的 Topic 与 `/tf` | 发布虚拟 `/scan`、`/odom`、`/camera/image` |

**排查要点**：RViz2 启动后全黑或模型显示白色报错 → ① 检查左侧 `Global Options -> Fixed Frame` 是否设为存在且有数据的坐标系（如 `map` 或 `odom`）；② 确认模型 `robot_state_publisher` 节点已启动并发布 `/robot_description`；③ 订阅 `/scan` 时留意 RViz2 显示项中的 Reliability QoS 与发布者匹配。

#### 2. SLAM 建图与 AMCL 定位大白话（边走边画地图）

**SLAM（Simultaneous Localization and Mapping，同步定位与建图）** 解决“鸡生蛋还是蛋生鸡”的问题：没有地图不知自己在哪，不知自己在哪就画不准地图。
- **前端里程计与帧间匹配**：用轮速计+IMU 做初始位姿预测，再用相邻两帧激光雷达点云匹配修正位移。
- **后端优化与回环检测（Loop Closure）**：绕房间一圈回到起点时，识别出相似环境特征并拉回整张地图的累计漂移。
- **2D 占用栅格地图（Occupancy Grid）**：`0` = 白色（自由可通行），`100` = 黑色（障碍物），`-1` = 灰色（未知区域）。通常保存为一对文件：`map.pgm`（灰度图像）+ `map.yaml`（记录 `resolution` 分辨率如 `0.05 m/pixel` 与 `origin` 原点）。

**建图后切换为纯定位**：使用 **AMCL（自适应蒙特卡洛粒子滤波定位）**，撒出大量位姿假设粒子，根据每帧雷达扫描与已知地图的匹配度加权收敛，最终锁定机器人在 `map` 下的 `(x, y, θ)`。常用开源建图栈：`slam_toolbox`（在线/异步建图首选）、`Cartographer`。

```bash
# 保存当前 slam_toolbox 建好的地图
ros2 run nav2_map_server map_saver_cli -f ~/maps/office_map
```

| 典型错误 | 正确做法 |
| :--- | :--- |
| 建图时原地急转或高速猛冲导致地图重影错位 | 保持低速匀速（线速 `≤ 0.3 m/s`，角速 `≤ 0.5 rad/s`）缓慢移动，多走闭环路径 |
| 长走廊特征极少，2D 雷达建图滑移缩水 | 辅助融入可靠轮速/IMU，或在两侧适当增加临时不对称特征物 |

### 第 12 课 ：Nav2 自主导航栈（全局规划 vs 局部避障）`【进阶精通】`

**Nav2（Navigation2）** 是 ROS 2 的标准自主导航框架，底层用 **Behavior Tree（行为树）** 编排任务流（规划 → 跟踪 → 失败后原地旋转/倒车/清图恢复）：

```text
目标点 Pose ──► Planner Server (全局规划: A* / NavFn / Smac) ──► 全局路径 Path
                                                                      │
动态雷达 /scan ──► Costmap 2D (静态层 + 障碍层 + 膨胀层) ◄────────────┤
                                                                      ▼
底盘 /cmd_vel ◄── Velocity Smoother ◄── Controller Server (局部避障: DWB / MPPI / RPP)
```

**关键参数速查**：
- `robot_radius` 或 `footprint`：机器人外廓尺寸（矩形车必须配精确多边形 `footprint`）。
- `inflation_radius`（膨胀半径）：必须大于机器人外接圆半径（例如机身半径 `0.22 m`，膨胀设 `0.45–0.55 m`），给路径留出安全余量，避免贴墙刮擦。
- `cost_scaling_factor`：代价随距离衰减速度，值越小机器人越倾向走通道正中。
- `transform_tolerance`：允许的 TF 延迟容忍（如 `0.2 s`），频繁报错 `Extrapolation Error` 时需排查时钟同步或 CPU 负载而非盲目调大。

| 典型错误 | 正确做法 |
| :--- | :--- |
| 机器人在门口明明能过却死活报错规划失败 | 核查 `footprint` 与 `inflation_radius` 是否大于实际门宽的一半 |
| 忽略 `Velocity Smoother` 导致局部规划器直接输出跳变速度 | 启用加速度限制与速度平滑，保护减速器与齿轮 |

---

## 阶段三：机械臂、视觉与具身智能前沿（第 13–15 课）

### 第 13 课 MoveIt 2 机械臂运动规划入门等 2 个连续主题

#### 1. MoveIt 2 机械臂运动规划入门

**MoveIt 2** 是 ROS 2 操作臂运动规划标准框架，整合了：
1. **URDF + SRDF**（语义机器人描述）：用 **MoveIt Setup Assistant** 配置规划组（`manipulator` / `gripper`）、预设姿态与**自碰撞禁用矩阵（ACM）**（跳过物理上永不碰撞的相邻关节检查以提速）。
2. **IK 求解器插件**：如 KDL（通用数值解）、TRAC-IK 或针对 6 轴构型的解析解 IKFast。
3. **采样规划器（OMPL）与轨迹平滑**：常用 `RRTConnect`、`PRM` 在关节空间快速寻找无障碍、无自碰撞轨迹，再经时间参数化满足速度/加速度约束。

```bash
# 查看 MoveIt 规划场景中已有的关节状态与控制器
ros2 control list_controllers
ros2 topic echo --once /joint_states
```

**安全边界**：真机首次下发 MoveIt 轨迹前，必须在 RViz2 中先点击 `Plan` 预览动画路径确认无穿桌与奇异翻转，速度缩放因子（`Velocity Scaling`）先调至 `0.1`（10%），确认安全后再点击 `Execute`。

#### 2. 机器人视觉与手眼标定（看得到 ≠ 抓得准）

从图像像素 `(u, v)` + 深度 `Z` 还原相机坐标系 3D 点 `(X_c, Y_c, Z_c)`（针孔相机模型）：

`X_c = ((u - c_x) · Z) ÷ (f_x), \quad Y_c = ((v - c_y) · Z) ÷ (f_y), \quad Z_c = Z`

其中 `(fx, fy, cx, cy)` 为**相机内参**（用棋盘格/Charuco 板标定得到）。得到目标在相机下的 3D 坐标后，还需通过**手眼标定**求解固定齐次变换矩阵 `T`：
- **Eye-in-Hand（眼在手上）**：相机装在机械臂末端法兰，标定求出 **`T_gripper_camera`**（相机相对于末端的固定变换），每次运动乘以当前 `T_base_gripper` 即得目标在底座坐标 `T_base_object`。
- **Eye-to-Hand（眼在手外）**：相机固定架在桌边/支架，标定直接求出 **`T_base_camera`**（相机相对于机械臂底座的变换）。

**数值算例**：内参 `fx = 600, fy = 600, cx = 320, cy = 240`，YOLO 检测杯子中心像素 `(u, v) = (440, 180)`，深度图读取 `Z = 0.50 m`：
`X_c = (440 - 320) × 0.50 / 600 = +0.10 m`（偏右 10 cm），`Y_c = (180 - 240) × 0.50 / 600 = -0.05 m`（偏上 5 cm），`Z_c = 0.50 m`。

**排查清单**：抓取偏差恒定 3–5 cm → ① 检查 depth 与 color 图是否开启硬件对齐（`align_depth.enable:=true`）；② 核查手眼标定采点是否覆盖不同俯仰/横滚姿态（至少 15–20 组）；③ 确认末端 TCP 工具偏移长度（指尖 vs 法兰中心）。

### 第 14 课 Sim-to-Real 鸿沟（仿真 100 分，真机 30 分怎么办？）等 3 个连续主题

#### 1. Sim-to-Real 鸿沟（仿真 100 分，真机 30 分怎么办？）

| 差异来源 | 理想仿真假设 | 真实物理世界表现 | 工程缓解手段 |
| :--- | :--- | :--- | :--- |
| 地面与接触 | 均匀摩擦系数、绝对刚体 | 地砖打滑、地毯阻力、轻微坡度 | 域随机化摩擦系数与质量 ±20% |
| 传感器噪声 | 精准距离与清晰 RGB | 运动模糊、反光、飞点、IMU 零偏 | 注入高斯噪声、延迟与随机丢帧 |
| 执行器与通信 | 零延迟理想力矩 | 电机死区、通信抖动 `10–40ms`、电池压降 | 动作队列延迟建模、底层电流环标定 |
| 机械结构 | 理想刚性连杆 | 齿轮背隙、线缆拉扯、零件公差 | 辨识实际惯量与系统延迟（System ID） |

**域随机化（Domain Randomization）要点**：在仿真训练（如 Isaac Gym / Isaac Lab / MuJoCo）期间随机采样物理参数、光照与外力扰动，迫使控制策略学习对环境变化不敏感的鲁棒行为，而不是过拟合单一理想环境。

#### 2. 具身智能与 VLA 大模型鸟瞰（VLM + 动作控制）

具身智能（Embodied AI）正在从传统模块化流水线演进到**分层协同架构**：
- **高层语义（VLM / VLA）**：视觉-语言-动作端到端模型理解自然语言指令（如“把蓝色马克杯放进灰色托盘”），输出目标物体位姿、子任务序列或低频动作块（Action Chunking，如 5–10 Hz）。
- **底层安全兜底（传统实时控制）**：`100–1000 Hz` 关节伺服闭环、工作空间软限位、碰撞力矩阈值保护、自碰撞检测与物理急停硬护栏。

**工程现实**：大模型存在幻觉与推理延迟（几十到数百毫秒），工业产线与家庭服务场景均采用**“AI 负责高层理解与泛化规划，确定性控制 + 安全护栏负责底层执行与兜底”**。

#### 3. 硬件调试与现场安全 SOP（必查清单）

真机联调 5 步标准作业程序（SOP）：
1. **急停就位**：按压并验证物理红色急停按钮能够真实切断电机动力供电，确保触手 1 秒可及。
2. **架空首测**：轮式底盘用垫块将驱动轮**架空离地**，确认软件下发前进/左转指令时车轮转向与编码器速度符号完全一致。
3. **低速渐进**：首测速度限制在额定值的 `10%–20%`（例如线速 `≤ 0.15 m/s`），机械臂设定 `10%` 速度缩放并单手握持示教急停。
4. **线缆防护**：动力线与信号线分束扎带固定，预留关节最大转角余量，杜绝卷入车轮或被剪断。
5. **电池合规**：LiPo 电池严禁过充/过放/穿刺；发现鼓包、异味、漏液或异常发热立即断电移至开阔防火处，按危废规范处置。

### 第 15 课 机器人与具身智能求职方向全景等 2 个连续主题

#### 1. 机器人与具身智能求职方向全景

| 岗位方向 | 核心技术栈 | 重点考察项目 |
| :--- | :--- | :--- |
| **导航与 SLAM 算法/工程** | C++、Linux、ROS 2、Nav2、`slam_toolbox`、EKF、Eigen | 真机/仿真闭环建图定位与动态避障调优、bag 复盘 |
| **运控与强化学习（RL）** | 控制理论、MPC/WBC、MuJoCo / Isaac Lab、PyTorch | 四足/双足步态训练与 Sim-to-Real 部署验证 |
| **机器人嵌入式电控** | C/C++、STM32、FreeRTOS、CAN/CANopen/EtherCAT、FOC | 无刷电机闭环驱动、底盘运动学解算与安全保护 |
| **机械臂与视觉抓取** | MoveIt 2、OpenCV、YOLO/6D 位姿估计、手眼标定 | 标定误差分析 + 无碰撞抓取成功率统计 |
| **仿真与测试工程师** | Gazebo / Isaac Sim、Python/pytest、CI 自动化回放 | 自动化回归场景库与异常日志分析工具 |

**切入策略**：根据既有基础（C++ / Python / 单片机）先深挖 1 条垂直路线，产出 **1 个可复现、有定量指标（如定位误差 cm、抓取成功率 %、帧率 Hz）的 GitHub 项目 + 演示录屏**，比同时浅尝 5 个方向更有竞争力。

#### 2. 毕业实战路线：零硬件成本跑通第一个 ROS 2 导航仿真

##### Lv1｜零基础最小版（10 分钟跑通）

做什么：只开仿真，把建图、保存地图、Nav2 导航和话题验收串成一次可复现实验；最低环境为 Ubuntu 22.04 + ROS 2 Humble，磁盘预留 `≥ 30 GB`。

1. 加载环境并确认基础包：
```bash
source /opt/ros/humble/setup.bash
ros2 doctor --report
```

2. 按四终端顺序跑通最小闭环（每条命令都要观察退出状态）：
```bash
# 设置 TurtleBot3 型号与 Gazebo 模型环境变量
export TURTLEBOT3_MODEL=waffle

# 终端 A：启动 Gazebo 仿真世界，等待 /clock 与 /scan 出现
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py

# 终端 B：查话题类型与 QoS，确认雷达不是静默断流
ros2 topic list -t
ros2 topic info -v /scan
ros2 topic hz /scan

# 终端 C：启动 slam_toolbox 在线建图（必须使用仿真时钟）
ros2 launch slam_toolbox online_async_launch.py use_sim_time:=true

# 终端 D：键盘遥控缓慢绕场建图，保存地图前先确认 TF 树完整
ros2 run tf2_tools view_frames
ros2 run turtlebot3_teleop teleop_keyboard
ros2 run nav2_map_server map_saver_cli -f ~/my_map

# 检查地图文件已落盘，再录制一次导航话题包
ls -lh ~/my_map.pgm ~/my_map.yaml
ros2 bag record -o ~/nav_run /scan /odom /cmd_vel /tf /tf_static

# 关闭建图节点后启动 Nav2，用 2D Pose Estimate 初始化再发 Nav2 Goal
ros2 launch turtlebot3_navigation2 navigation2.launch.py use_sim_time:=true map:=$HOME/my_map.yaml

# 导航结束后停止录制并检查包内话题与时长
ros2 bag info ~/nav_run
```

预期输出：`view_frames` 生成 PDF 且 `map → odom → base_link → laser` 无断链；`ros2 topic hz /scan` 持续输出约 `5–10 Hz`；`ros2 bag info` 列出 `/scan`、`/odom`、`/cmd_vel` 等话题；RViz2 中机器人能接受目标点并沿无碰撞路径到达。

故意改错：在 Nav2 终端删掉 `use_sim_time:=true`，常报 `Extrapolation into the future` 或 TF 时间戳超前。原因是节点混用了墙上时钟与 Gazebo `/clock`；修法是把所有仿真节点统一设为 `use_sim_time:=true`，并确认 `/clock` 正在发布。

##### Lv2｜进阶升级（正规大厂分层结构）

```text
ros2-nav-guard/
├── bringup/           # launch、参数与仿真/真机拓扑
├── missions/          # 航点任务与可取消状态机
├── guard/             # 速度限幅、心跳租约与超时停车
├── perception/        # 雷达/里程计 QoS 适配与健康检查
├── config/            # ROS_DOMAIN_ID 与安全阈值
├── tests/             # 仿真回归、故障注入与 bag 回放
└── docs/              # TF 树、验收记录与回滚说明
```

分层职责：`missions` 只发目标点，不直接写电机；`guard` 是所有速度命令的唯一出口；`bringup` 只做装配和参数注入，便于仿真与真机复用。

关键增量：给控制命令加“限幅 + 心跳租约 + 超时归零”，避免上层节点崩溃后小车仍按最后一条 `cmd_vel` 前进。

```python
from dataclasses import dataclass
import time


@dataclass
class GuardState:
    last_heartbeat: float
    lease_s: float = 0.5
    max_linear: float = 0.15
    max_angular: float = 0.4


def safe_cmd(state: GuardState, linear: float, angular: float, now: float) -> tuple[float, float]:
    # 心跳过期时立即输出零速，绝不沿用上一条控制命令
    if now - state.last_heartbeat > state.lease_s:
        return 0.0, 0.0
    # 对线速度和角速度分别限幅，防止上层误发大值
    return (
        max(-state.max_linear, min(state.max_linear, linear)),
        max(-state.max_angular, min(state.max_angular, angular)),
    )


if __name__ == "__main__":
    guard = GuardState(last_heartbeat=time.monotonic())
    print("active:", safe_cmd(guard, 1.2, -0.9, guard.last_heartbeat))
    print("expired:", safe_cmd(guard, 1.2, -0.9, guard.last_heartbeat + 1.0))
```

预期输出：`active: (0.15, -0.4)` 与 `expired: (0.0, 0.0)`。把 `lease_s` 改成 `-1` 后所有命令都会被拒绝，正是故意改错时应看到的保护行为。

##### Lv3｜准上线加固（Production Readiness Gate）

- 网络隔离：固定 `ROS_DOMAIN_ID`，跨机联调走隔离 VLAN；生产启用 DDS Security 与话题白名单，禁止把 DDS 发现端口无差别暴露到办公网。
- 失效安全：急停、碰撞条和电机使能使用硬件回路；软件 `guard` 只做第二层限幅，超时、丢雷达或节点退出都必须输出零速。
- 配置与密钥：ROS 参数和密钥放入 `config/` 的环境模板，仓库只提交 `.env.example`；不使用共享默认口令。
- 可观测性：记录 `node`、`topic`、QoS、TF 时间戳与 `request_id`；日志脱敏，提供 `healthz` 等价话题/节点检查与 bag 回放复现。
- 发布门禁：仿真回归覆盖断流、慢节点、坏 TF 和取消任务；版本镜像/参数可回滚，真机放行前保留低速空场验证签字。
- 验收底线：任何软件异常都不能替代物理急停；仿真通过不代表现实摩擦、打滑和延迟已经验证，真机首测仍须手扶急停并架空车轮。

可测验收：① 断开 `/scan` 后 0.5 秒内 `/cmd_vel` 归零；② bag 回放同一故障注入 3 次，保护逻辑与日志字段一致。
简历写法：完成 ROS 2 导航仿真与看门狗门禁，注入断流故障 20 次实现 20/20 次零速停车，并输出 1 份 TF/QoS 排查报告。

---

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A：ROS 2 常用排障 CLI 速查

| 命令 | 作用 |
| :--- | :--- |
| `ros2 node list` / `ros2 node info <n>` | 查看存活节点及其发布/订阅/服务列表 |
| `ros2 topic list -t` | 列出全部活跃话题及消息类型 |
| `ros2 topic info -v <t>` | 核查发布者与订阅者 **QoS 兼容性** |
| `ros2 topic hz <t>` / `bw <t>` | 实测话题频率与带宽开销 |
| `ros2 topic echo --once <t>` | 抓取单帧原始消息检查数值与 `frame_id` |
| `ros2 run tf2_tools view_frames` | 导出 TF 坐标树 PDF，核查断链与发布频率 |
| `ros2 run rqt_graph rqt_graph` | 图形化查看计算图节点连线 |
| `ros2 bag record -a` | 录制全部话题黑匣子用于离线回放 |
| `ros2 doctor --report` | 全面诊断环境、DDS、网络与版本异常 |

#### 附录 B：机器人真机联调安全 Checklist

- [ ] 物理急停开关（E-Stop）测试可用且触手可及，能直接切断动力使能
- [ ] 首测架空轮子 / 限低速（10%–20%）确认正反转方向与编码器符号
- [ ] 核对电源极性与 LiPo 电池电压，无鼓包、漏液、异常发热
- [ ] 线缆扎牢不蹭旋转件，安全半径内无无关人员与易碎品
- [ ] 传感器坐标系（`REP-103`）与 `view_frames` 树全绿无断链、无双父节点
- [ ] 大模型/AI 高层决策与底层电机之间保留速度/力矩硬限幅与超时停机（Watchdog）

---

#### R3 定向补强 · robotics-ros2-course

##### 反适用边界：什么时候不要用
ROS 2 是中间件生态，不是实时控制器保证；急停/关节限位不能只靠上层 Python 节点。DDS 发现方便，不代表所有网络都应暴露，生产需限制域、DDS Security 与话题权限。一个固定轨迹台架改用普通脚本就能完成时，不必上多机分布式和复杂行为树；仿真里程计漂亮也不证实现实没有打滑。坐标系不要在不理解时间戳时做多个 TF 拼接，旧观测不能拿来控制现在的关节。不要把 `sudo`、宽网络和共享 `/dev` 映射图省事放进机器人容器。

##### 最小实践闭环：仿真小车走一条可取消路径
用 ROS 2 官方示例或模拟器，先让 odom、激光、地图的 frame 与时间轴清楚，再写一个只向前/旋转的节点。给速度限幅、超时停车、收到取消与传感器超时就清命令；注入丢帧、里程计漂移和障碍。录制 bag 回放，检查同输入控制输出相同。完成证据包括节点/话题/QoS、TF 树、生命周期、参数、launch 与依赖锁、故障注入结果、日志、资源占用和真实硬件前检查；没有实体只做仿真并标未验证物理安全，绝不能向真实电机直接发未经限位测试的指令。

##### 闭卷自测
<details class="qa-box">
<summary>1. QoS 不匹配会发生什么？</summary>
<p>发布订阅可能不连接或丢消息。可靠性、持久性和历史深度需与传感器/控制需求匹配。</p>
</details>
<details class="qa-box">
<summary>2. 为什么 TF 要带时间？</summary>
<p>机器人部件会移动，旧变换不能与当前传感器帧直接混用；需等待/查询合适时间并处理超时。</p>
</details>
<details class="qa-box">
<summary>3. 仿真能证明部署安全吗？</summary>
<p>不能。它帮助验证逻辑，真实摩擦、延迟、传感器故障和执行器仍需台架/受控试验。</p>
</details>

## 工程要点与常用工具

### 一、3 条核心工程要点
1. ROS 2 联调收不到话题，80% 源自 3 个原因：**① `ROS_DOMAIN_ID` 不一致；② 局域网/防火墙拦截了 DDS 组播；③ QoS 不匹配（`RELIABLE` 订阅者收不到 `BEST_EFFORT` 发布者，雷达与相机最常见）**。
2. 坚持 **`Simulation First`**（Gazebo / Isaac Sim / MuJoCo 跑通逻辑再上真机）；真机首次自主运行**手悬物理急停按钮上方、低速限幅起步**。
3. TF 坐标树（`map → odom → base_link → laser_frame`）任意一环符号接反或时间戳不同步，都会引发建图重影或打转；调试先用 `view_frames` 与 `tf2_echo` 逐级核查。

### 二、常见故障复盘与排查顺序
> 常见故障：TF 父子方向接反或时间戳不同步导致障碍物出现在机器人后方、QoS 不匹配导致静默收不到话题、真机无急停失控碰撞。排查顺序：① `ros2 topic info -v` 查 QoS 与 `ROS_DOMAIN_ID`；② `view_frames` 与 `use_sim_time` 查断链和时钟源；③ 动作首测架空低速、手不离物理急停。

### 三、常用工具与排查顺序
- **Foxglove Studio**：现代化 ROS 2 3D/曲线/录像可视化调试面板，比原生 RViz2 更易复盘 `.mcap`/bag。
- **`ros2 doctor` / `ros2 topic hz` / `rqt_tf_tree`**：通信断流、掉帧与坐标异常三板斧。
- **Gazebo / Isaac Sim / MuJoCo**：低成本验证规划与控制逻辑。

> **组合用法口诀**：先 `ros2 topic list/info -v/hz` 验数据流与 QoS → RViz2/Foxglove 核查 TF 树与单位（米/弧度，右手系）→ 仿真验证通过后再低速空场真机试跑。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`YAML`** | YAML Ain't Markup Language | 靠缩进表示层级的配置文件格式（Docker/K8s/CI 常用） |
| **`PID`** | Proportional-Integral-Derivative | 自动控制经典算法（仅控制课；OS 课指进程号） |
| **`LTS`** | Long-Term Support | 长期支持稳定版，生产项目优先选它 |
| **`MCU`** | Microcontroller Unit | 单片机/微控制器（如 STM32/ESP32） |
| **`XML`** | eXtensible Markup Language | 尖括号成对标签的结构化数据格式（Android 布局常用） |
| **`VLM`** | Vision-Language Model | 视觉语言多模态模型：既能看图又能答问 |
| **`TCP`** | Transmission Control Protocol | 可靠传输协议：先握手、丢包重传，适合网页和文件 |
| **`SOP`** | Standard Operating Procedure | 标准作业程序：照着做不出错的书面操作清单 |
| **`CLI`** | Command Line Interface | 命令行界面：在黑框/终端里敲指令操作电脑或工具 |
| **`CAN`** | Controller Area Network | 汽车和工业里抗干扰强、多设备共享的总线 |
| **`UART`** | Universal Async. Receiver/Transmitter | 双线串口（TX 发 / RX 收），打日志接模块必用 |
| **`RTOS`** | Real-Time Operating System | 实时操作系统，保证关键任务准点响应 |
| **`PWM`** | Pulse Width Modulation | 脉宽调制：靠快速开关调灯亮度/电机转速/舵机 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |


### 精通级毕业验收项目与交付标准（机器人与 ROS 2 具身智能零基础到实战教程）

- **综合实战任务**：在台架完成最小硬件/仿真闭环（供电测量 → 驱动通信 → 异常看门狗 → 文档与 BOM）。核心检验术语：`YAML`、`PID`、`LTS`、`MCU`。
- **安全与边界红线**：无人机室内调试必先拆桨；强电/高压严守隔离与持证红线。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 连续运行稳定无复位，断电上电可恢复，实测关键波形/电压留痕 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 未测供电短路就直上电烧板，或忽略上拉/电平匹配/共地 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
