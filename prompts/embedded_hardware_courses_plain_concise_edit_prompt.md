# 「硬件嵌入式」分类文字精简与去口水话优化提示词

> 生成日期：`2026-12-29`
> 适用范围：`cat-embedded`（左侧菜单栏「硬件嵌入式」，共 10 门原生课程；跳过 1 门只读镜像 `embedded-course`）

---

## 优化版提示词（可直接复用）

> 请你以资深嵌入式系统 / 硬件电路 / FPGA / 车载电子教材编辑身份，对 `E:\ZeroToJobHub` 的 **`硬件嵌入式`（`cat-embedded`）** 全部 10 门原生课程及 `data/courses.manifest.json` 元数据执行 **「易懂、直白、零废话、去口水话」** 精修（严格跳过只读镜像 `embedded-course`）：
> 1. **去掉多余宣传语、情绪词、绕弯铺垫与口水话**：删改「老师傅」「老手」「绝招」「压箱底」「救命」「保命」「避坑」「踩坑」「排雷」「神坑」「神器」「杀手锏」「翻车」「拆穿」「交学费」「救火」「玄学」「丝滑」「无脑」「闭眼」「死磕」「抓狂」「发懵」「折腾」「千万别」「手把手」「保姆级」「大家」「同学」「咱们」「小伙伴」「甲方」「老板」「极其」「非常」「超级」「简直」「其实」「说白了」「简单来说」「带你」等口语化与夸张修饰；
> 2. **严格保留工程参数、公式、协议与安全合规红线**：完整保留低压直流/欧姆定律/MOSFET/共地 GND、Cortex-M 时钟树/HAL/LL/NVIC/DMA/FreeRTOS/HardFault/IAP、KiCad/MLCC 直流偏置/四层板阻抗/SI-PI/EMC/DFM、Verilog/SV/FSM/CDC/格雷码异步 FIFO/STA/AXI4、U-Boot SPL/TPL/FIT/Device Tree/Buildroot/Yocto/SBOM/RAUC/SWUpdate A-B OTA、PX4/ArduPilot/MAVLink、ROS 2/TF/PID/URDF/SLAM/Nav2/MoveIt 2、CAN/LIN/车载以太网/QNX/Hypervisor/AUTOSAR CP-AP/SOME-IP/DDS/ASPICE/ISO 26262，以及全部低压实验、LiPo 电池防爆、民航无人机禁飞区法规、机器人急停安全与车载功能安全红线，严禁改动围栏代码块与跨课链接；
> 3. **不破坏文件结构与资源接线**：不改动 `main_html` 文件名与相对链接；完成后重建全部 10 份原生 HTML（`hobby_book_builder.py`），并按顺序重跑 `inject_illustrations.py` → `inject_placeholders.py` → `build_catalog.py`；复查 `git diff` 确认无重复词、双重标点或空文件。
