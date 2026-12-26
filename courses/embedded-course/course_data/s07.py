# -*- coding: utf-8 -*-
STAGE = {
    "id": "s7",
    "code": "阶段 7",
    "title": "进公司上班必修——工程工具、脚本与量产",
    "subtitle": "第 62～70 课 · Git、CMake、Python 脚本、调试术、CI/CD、国产选型、开源协议、量产与协作",
    "goal": "学完本阶段，你就完成了【必学主干】的职业闭环——可以直接投递初级嵌入式 MCU/RTOS 软件工程师岗位，并且入职第一天就能无缝融入团队！",
    "lessons": [
        {
            "num": 62,
            "title": "代码“时光机”——Git 版本控制",
            "tag": "必学主干",
            "minutes": 25,
            "analogy": "再也不敢把文件夹命名成 `工程_最终版_v3_绝对不改了_真最终`！**Git** 像游戏存档点，改崩了 1 秒读档，10 个同事改同一个工程还能自动合并。",
            "glossary": [
                ("仓库 Repo / Commit", "Repository / Commit", "存放整个项目历史的地方；每次 Commit 就是一个带说明文字的“存档点”。"),
                ("分支 Branch", "Branch", "开一条平行时空改新功能（如 `feat/oled`），测试通过再合并回主线 `main`。"),
                ("Conflict 冲突", "Merge Conflict", "两个人改了同一行代码，Git 不敢擅自决定，标出 `<<<<` `====` `>>>>` 等你手动选好再提交。"),
                ("`.gitignore`", "Ignore Rules", "告诉 Git 别把 `build/` 编译垃圾和 `.o` 临时文件塞进仓库！"),
            ],
            "body": r'''### 一、日常 95% 的工作只用这 8 条命令

```bash
git clone <url>                  # 1. 把远程项目下载到本地
git status                       # 2. 看看哪些文件改了（天天敲！）
git diff                         # 3. 逐行看改了什么
git add .                        # 4. 把改动放进“暂存托盘”
git commit -m "fix: 修复串口丢包" # 5. 正式存档（写清楚为啥改！）
git pull --rebase                # 6. 同步同事最新代码
git push                         # 7. 推送到 Gitee / GitHub / 公司 GitLab
git checkout -b feat/key         # 8. 新建并切换到开发分支
```

### 二、好习惯

- 每次 Commit 尽量小而独立（别把“改了 UI + 修了 Bug + 换了驱动”攒成一个大提交）。
- 学会用 VS Code Git 插件或 TortoiseGit / SourceTree 可视化看改动，更不容易手滑！
- **绝不把密码、私钥、Wi-Fi 明文、几十 MB 的编译器垃圾提交进 Git！**''',
            "pitfall": "在公司里千万别随便敲 **`git push --force`** 强推主分支 `main`！那会把同事辛辛苦苦写的代码直接覆盖消失！",
            "quiz": {
                "q": "你改代码改了半天把工程改崩了，还没 `commit`，想看一眼到底动了哪几行并一键还原某个文件 `app.c`，该敲哪两条 Git 命令？",
                "a": "用 **`git diff app.c`** 查看具体改了哪几行；用 **`git checkout -- app.c`**（或新版 `git restore app.c`）把 `app.c` 瞬间还原到上次存档的状态！"
            },
        },
        {
            "num": 63,
            "title": "命令行与跨平台打包（Linux 基础、GCC、Make/CMake）",
            "tag": "必学主干",
            "minutes": 35,
            "analogy": "Keil/IAR 点一下“小锤子”就能编译，但公司服务器没有鼠标也没界面！**Makefile / CMake** 就是一张“打包配方表”，敲一行命令在任何电脑和自动化服务器上都能编出完全一样的固件！",
            "glossary": [
                ("交叉编译", "Cross Compile", "在 x86 电脑上，使用 `arm-none-eabi-gcc` 这种专用工具编出能在 ARM 单片机上跑的机器码！"),
                ("Makefile", "Make Build File", "经典的依赖规则文件：记录“哪个 `.c` 改了就只重编哪个 `.o`，再统一链接”。"),
                ("CMake", "Cross-platform Build", "更现代的“配方生成器”，语法清爽，自动帮你生成 Makefile 或 Ninja 给 VS Code / CLion 用！"),
                ("Map 文件", ".map File", "链接器生成的**藏宝图**！清清楚楚列出每个函数和变量占了多少字节、躺在 Flash/RAM 哪个地址！"),
            ],
            "body": r'''### 一、三平台常用终端命令对照

| 作用 | macOS / Linux (zsh/bash) | Windows PowerShell |
| :--- | :--- | :--- |
| 我在哪 / 看文件 | `pwd` · `ls -la` | `pwd` · `ls`（或 `dir`） |
| 复制 / 移动 / 删除 | `cp` · `mv` · `rm` | `cp` · `mv` · `rm` |
| 看文件内容 | `cat` · `less` | `Get-Content`（简称 `cat`） |
| 全工程搜关键字 | `grep -rn "关键字" .` | `Select-String -Path *.c,*.h -Pattern "关键字"` |
| 按名找文件 | `find . -name "*.h"` | `Get-ChildItem -Recurse -Filter "*.h"` |
| 加执行权限 | `chmod +x script.sh` | 一般不需要 |

*(安装 ARM-GCC + CMake：**Ubuntu** `sudo apt install gcc-arm-none-eabi cmake ninja-build cppcheck`；**macOS** `brew install --cask gcc-arm-embedded` 并 `brew install cmake ninja cppcheck`；**Windows** MSYS2 / ST 扩展包 / Arm 官网安装包。)*

### 二、一个超短 CMake 骨架感受一下

```cmake
cmake_minimum_required(VERSION 3.16)
project(smart_fan C)

add_executable(smart_fan.elf
    app/main.c
    bsp/bsp_led.c
    bsp/bsp_fan.c
)
target_include_directories(smart_fan.elf PRIVATE bsp app)
target_compile_options(smart_fan.elf PRIVATE -Wall -Wextra -O2)
```
常用配套：`arm-none-eabi-size smart_fan.elf` 一眼查看 `text`(代码Flash)、`data`(初值RAM)、`bss`(零初值RAM) 各占了多少字节！''',
            "pitfall": "在终端敲 **`rm -rf`** 删除时没有任何回收站！按回车前眼睛务必盯三遍路径，尤其别手滑多打一个空格变成 `rm -rf /`。",
            "quiz": {
                "q": "编译突然提示 `RAM overflowed by 1200 bytes`（内存爆了），你应该打开哪类生成文件或敲什么命令，最快找出“到底是哪个数组或变量偷吃了最多 RAM”？",
                "a": "打开链接生成的 **`.map` 文件**（搜索 `.bss` 和 `.data` 段），或者运行 **`arm-none-eabi-nm --size-sort -r app.elf | head -n 20`**，按体积从大到小前 20 名大胃王变量当场现形！"
            },
        },
        {
            "num": 64,
            "title": "Python 自动化小工具脚本",
            "tag": "加分选修",
            "minutes": 30,
            "analogy": "单片机工程师天天要干“连串口发 100 次指令、从几万行日志里算平均值、把温度画成折线图”——手动抄表格要一下午，20 行 Python 脚本 3 秒钟干完！",
            "glossary": [
                ("pyserial", "Serial Library", "Python 最常用的串口库（`pip install pyserial`），几行代码收发板子数据！"),
                ("matplotlib", "Plotting Library", "把采集到的温度/PID 曲线画成直观折线图，调 PID 必备神器！"),
                ("struct.pack", "Binary Packing", "把 Python 数字按小端/大端严格打包成二进制帧发给单片机！"),
                ("自动化产测", "Auto Test Script", "插上板子运行脚本：自动测电压、测传感器、闪灯、写入序列号并输出 PASS/FAIL 报表！"),
            ],
            "body": r'''### 一、20 行实战：自动读串口温度并保存 CSV 表格

```python
import serial, csv, time, re
from serial.tools import list_ports

# 自动查看当前电脑所有可用串口（不用瞎猜！）
print("可用串口:", [p.device for p in list_ports.comports()])

# 按你的系统填：Windows "COM5" ｜ macOS "/dev/cu.usbserial-1410" ｜ Linux "/dev/ttyUSB0"
PORT = "COM5"
ser = serial.Serial(PORT, 115200, timeout=1)
with open("temp_log.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["time", "temp_c"])
    for _ in range(60):                         # 连续采集 60 行
        line = ser.readline().decode(errors="ignore").strip()
        m = re.search(r"T=([-\d.]+)", line)     # 提取形如 "T=26.5" 的数值
        if m:
            val = float(m.group(1))
            print(f"[{time.strftime('%H:%M:%S')}] {val} °C")
            writer.writerow([time.time(), val])
```
*(再配合 `struct.pack('<BBHB', 0xAA, 0x55, cmd, val)` 还能一秒写出串口协议压测脚本，连发 10,000 帧验证你的单片机到底丢不丢包！macOS/Linux 终端常用 `python3` 运行。)*''',
            "pitfall": "打不开串口报权限/占用错？**Windows** 多半是串口助手正占着 `COMx`（先关掉它）；**macOS** 确认选的是 `/dev/cu.*` 而非 `/dev/tty.*`；**Linux** 报 `Permission denied` 请执行 `sudo usermod -aG dialout $USER` 并重新登录！",
            "quiz": {
                "q": "你在调试一个 PID 温控炉，光看串口一行行滚动数字很难判断它有没有冲过头震荡。用 Python 可以花 10 分钟做什么工具来极大提升调参效率？",
                "a": "写一个 `pyserial + matplotlib` 小脚本：从串口读取时间戳和 `target, measured, pwm` 三个值，实时（或录完 CSV 后）画出目标曲线 vs 实测温度曲线！超调量、稳态误差、震荡周期一目了然。"
            },
        },
        {
            "num": 65,
            "title": "专业调试捉虫术（告别靠猜！）",
            "tag": "必学主干",
            "minutes": 30,
            "analogy": "菜鸟改 Bug 靠“删一行试试、重启试试、求神拜佛”；老手用**数据观察点**蹲点抓现行，用**二分法**一刀砍掉一半嫌疑代码！",
            "glossary": [
                ("硬件断点", "Hardware Breakpoint", "Cortex-M 芯片自带有限几个（通常 6 个），直接停在 Flash 指令地址上查看所有变量！"),
                ("数据观察点", "Watchpoint", "超级大杀器！盯住某个变量地址“**一旦有人偷偷往这里写值，立刻暂停！**”抓越界和诡异修改神器！"),
                ("Call Stack", "调用栈窗口", "一眼看出“当前停在这个函数里，是一路从哪几个上级函数调用过来的”。"),
                ("二分定位法", "Binary Search Debug", "屏蔽/跳过一半嫌疑代码，3~5 次就能把 1000 行里的 Bug 范围锁到 1 行！"),
            ],
            "body": r'''### 一、遇到“偶发玄学 Bug”时的科学 5 步破案法

1. **先稳定复现**：记录复现条件（刚上电？插拔了 USB？连跑 10 分钟？温度高？）。能复现就已经赢了一半！
2. **保护现场别急着重启**：连上调试器（Attach）看 PC 停在哪、调用栈是谁、外设寄存器报错位亮没亮。
3. **一次只改一个变量**：别同时改了时钟、又换了电阻、又改了 3 个函数——就算好了你也不知道哪个真起作用！
4. **“谁改了我的变量？”→ 上 Watchpoint！** 给那个莫名变坏的变量地址挂上 `Write Watchpoint`，一运行立刻抓出越界踩内存的真凶！
5. **写复盘笔记**：把症状、根因、修复方式记进自己的排错本——这直接就是以后面试讲得出彩的“真实踩坑故事”！''',
            "pitfall": "在开启 `-O2` 高优化编译时，单步调试会发现光标“跳来跳去”、某些局部变量显示 `<optimized out>`。**查复杂逻辑时先切到 `-O0` 或 `-Og` 调试，查完再切回 `-O2` 复测！**",
            "quiz": {
                "q": "某个全局变量 `g_mode` 正常应该永远在 0~2 之间，但某天突然莫名其妙变成了 `0x41`，而且你全局搜遍代码也没发现哪里赋过 0x41！最快抓出凶手的调试功能叫什么？",
                "a": "**数据观察点（Data Watchpoint）**！在调试器里对 `&g_mode` 设置“写入触发暂停”，一旦有隔壁数组越界或野指针踩到它，CPU 会在那一行代码处瞬间定住抓现行！"
            },
        },
        {
            "num": 66,
            "title": "写别人看得懂的代码、文档与测试",
            "tag": "必学主干",
            "minutes": 25,
            "analogy": "你写的代码，6 个月后的你自己看起来就像陌生人写的！好命名 + 简单自动测试 + 清晰文档，是区分“野路子玩家”和“靠谱工程师”的试金石。",
            "glossary": [
                ("静态代码检查", "Static Analysis", "不用跑板子，用工具（如 `cppcheck`、`-Wall -Wextra`）扫遍代码自动抓出越界、未初始化、除零、空指针隐患！"),
                ("单元测试", "Unit Test", "把纯逻辑模块（如 CRC 计算、协议解析、RingBuffer）拿到 PC 上用框架（如 `Unity`）跑几十条自动测试用例！"),
                ("防呆 / 防御性编程", "Defensive Coding", "函数入口查空指针、查参数越界、查返回值，别盲目相信调用者永远不传错数据。"),
            ],
            "body": r'''### 一、一眼清爽的命名与注释规范

- **函数名用动宾结构**：`motor_set_speed(uint8_t pct)`，别叫 `func1(int a)`。
- **消灭魔法数字**：写 `if (temp_c > OVER_TEMP_THRESHOLD_C)`，别写 `if (temp_c > 85)`。
- **注释写“为什么”，别翻译“在干嘛”**：
  - ❌ `i++; // i 加 1`（废话）
  - ✅ `HAL_Delay(5); // 手册要求复位后必须等待至少 5ms 传感器才响应 I2C`（救命！）

### 二、哪怕没板子也能测协议解析（Unity 单元测试思路）

```c
// 把协议解析纯 C 文件放在 PC 上用 gcc 编译跑测试：
void test_crc16_modbus(void) {
    uint8_t frame[] = {0x01, 0x03, 0x00, 0x00, 0x00, 0x02};
    TEST_ASSERT_EQUAL_HEX16(0x0BC4, modbus_crc16(frame, 6));  // 一键验证！
}
```
顺手学会用 Markdown + Mermaid 画架构图和通信协议表格，写完的 `README.md` 让同事和面试官一眼爱上你的项目！''',
            "pitfall": "在多分支函数里用 `goto cleanup;` 统一释放锁和资源在嵌入式 C 里其实非常整洁常用（Linux 内核到处都是），比复制粘贴 5 遍释放代码不容易漏！",
            "quiz": {
                "q": "为什么说把协议解析、状态机、环形队列等模块写得“不依赖任何 STM32 头文件”，对开发和测试有巨大好处？",
                "a": "因为可以直接在 PC 电脑上用 GCC + 单元测试框架秒级跑成千上万个边界用例（半包、粘包、错校验、超长包、溢出），**不用每次改一行都烧录半天板子**，而且未来换任何芯片都能无缝复用！"
            },
        },
        {
            "num": 67,
            "title": "CI/CD 自动化构建与 Docker 基础",
            "tag": "加分选修",
            "minutes": 25,
            "analogy": "手工编译发版容易出现“在我电脑上明明能跑，到你电脑上怎么报错了？”；**Docker** 把整个编译环境打包成一个标准集装箱，**CI/CD** 让你每次提交代码，服务器自动拉出来编译、静态检查、跑单元测试！",
            "glossary": [
                ("Docker", "Container", "轻量打包的标准化编译环境（里面固定好了同一版本的 GCC、CMake、Python），团队全员一致零折腾！"),
                ("CI (持续集成)", "Continuous Integration", "每次 `git push`，GitHub Actions / GitLab CI 自动拉起容器帮你编译固件、跑 `cppcheck` 和单元测试——改坏了立刻发邮件告警！"),
                ("CD (持续交付)", "Continuous Delivery", "打一个版本标签 `v1.2.0`，自动生成带版本号的 `.bin`/`.hex`/`.map` 发布包归档！"),
            ],
            "body": r'''### 一、一个极简 GitHub Actions 配置文件（`.github/workflows/build.yml`）

```yaml
name: Build Firmware
on: [push, pull_request]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Install ARM GCC & CMake
        run: sudo apt-get update && sudo apt-get install -y gcc-arm-none-eabi cmake ninja-build cppcheck
      - name: Static check & Build
        run: |
          cppcheck --error-exitcode=1 app/ bsp/
          cmake -B build -G Ninja
          cmake --build build
```

**求职加分妙招**：在你自己放到 GitHub/Gitee 的简历项目上挂一个绿色 **`build passing`** 徽章，HR 和面试官点进来第一眼就觉得你像在正规大厂干过！''',
            "pitfall": "在 CI 里跑静态检查时，一定要忽略第三方官方库文件夹（如 `Drivers/`），只严格检查你自己写的 `app/` 和 `bsp/`，否则会冒出几千条原厂代码的警告淹没真正的问题！",
            "quiz": {
                "q": "团队里有 5 个开发者，每个人电脑上装的 GCC 版本都不一样，导致某天发布包在 A 电脑上正常、B 电脑上编不过。用什么工具能最彻底解决这个问题？",
                "a": "使用 **Docker** 将固定版本的编译工具链（ARM-GCC、CMake、Python 等）制作成镜像，并在 **CI/CD** 流水线中统一基于该镜像执行构建与测试，彻底消灭“环境差异”！"
            },
        },
        {
            "num": 68,
            "title": "国产芯片生态、选型成本与开源协议避坑",
            "tag": "必学主干",
            "minutes": 25,
            "analogy": "做产品不是写玩具——同样能点亮屏幕，一颗芯片卖 3 块、一颗卖 30 块，量产 10 万台就是 **270 万利润差**！而且抄了一段免费开源代码乱卖，可能吃律师函！",
            "glossary": [
                ("国产替代 / RISC-V", "Domestic MCUs", "除了 STM32，国内大量用 **GD32(兆易创新)**、**CH32(沁恒，RISC-V)**、**CW32**、**HC32**、**AT32**、**ESP32(乐鑫)**。"),
                ("芯片选型 6 维", "MCU Selection", "①主频/Flash/RAM余量 ②外设接口够不够 ③功耗与温度等级 ④封装引脚 ⑤**价格与供货周期** ⑥生态资料与工具链。"),
                ("开源协议", "Open Source License", "免费代码的使用说明书！常见 **MIT / BSD / Apache 2.0**（极友好，可商用闭源） vs **GPL**（传染性！）。"),
            ],
            "body": r'''### 一、常见开源协议红绿灯（入职前必懂！）

| 协议 | 代表项目 | 能不能放进公司闭源商业产品？ | 必做要求 |
| :--- | :--- | :---: | :--- |
| **MIT** | FreeRTOS、LVGL | ✅ **绿灯（最放心）** | 保留版权声明即可 |
| **Apache 2.0** | RT-Thread、Zephyr | ✅ **绿灯** | 保留声明 + 修改说明 + 含专利授权 |
| **BSD / ISC** | lwIP | ✅ **绿灯** | 保留版权声明，不借作者名宣传 |
| **LGPL** | glibc（动态链接） | ⚠️ **黄灯（小心）** | 动态链接通常可闭源；**MCU 静态链接会传染需法务审！** |
| **GPL v2 / v3** | Linux 内核、BusyBox | ❌ **红灯（谨慎！）** | **传染性**：改了/静态链接了它，你的业务代码也必须开源！（Linux 下跑独立用户态进程通常不受传染） |

### 二、芯片选型小常识

- **Flash/RAM 一定要留 30%~50% 余量**：为未来 OTA 升级和新需求留空间！
- **买得起还要买得到**：量产怕停产或交期半年，提前选有备选兼容型号（Pin-to-Pin 兼容）的系列。''',
            "pitfall": "在 MCU 单片机项目里直接复制粘贴了一段 **GPL** 开源代码然后打包成闭源固件去卖钱，属于严重法务侵权隐患！引入任何第三方库前，**第一眼先看它的 `LICENSE` 文件！**",
            "quiz": {
                "q": "你想把一个开源算法库放进公司的闭源单片机商业固件里售卖，对比 MIT 协议和 GPL v3 协议，应该选哪个？为什么？",
                "a": "选 **MIT** 协议！MIT 属于宽松协议，只需保留版权声明即可闭源商用；而 **GPL v3** 具有强传染性，静态链接进单片机固件后要求整个衍生程序也以 GPL 开源，存在严重商业与法务风险。"
            },
        },
        {
            "num": 69,
            "title": "硬件协作、量产过检与功耗实测",
            "tag": "必学主干",
            "minutes": 30,
            "analogy": "实验室里空调房跑通 5 分钟只能算“手工模型”；真正的产品要扛住夏天暴晒、冬天干静电、电网浪涌、无线电干扰，还要让工厂大叔 10 秒钟测完一台打包发货！",
            "glossary": [
                ("BOM", "Bill of Materials", "物料清单：列清板上每颗电阻电容芯片型号、数量、单价和供应商。"),
                ("ESD / EMC", "Electrostatic / Electromag", "**ESD**=抗静电（拿几千伏静电枪打外壳不死机）；**EMC**=电磁兼容（自己不辐射干扰别人 EMI，也不怕别人干扰 EMS）。"),
                ("电源纹波", "Power Ripple", "3.3V 电源上的小波浪起伏，太大时会导致 ADC 读数乱跳、射频丢包或芯片重启。"),
                ("产测工装", "Production Test Jig", "工厂批量测试板子的专用夹具：顶针一压，自动跑完通断、电压、传感器、烧录固件并打印条码！"),
                ("功耗分析仪", "Power Profiler (e.g. PPK2)", "普通万用表太慢测不了 2ms 的无线发包尖峰电流！专业功耗仪每秒采 10 万次，精准算出平均 μA 和电池续航！"),
            ],
            "body": r'''### 一、为什么软件工程师也要懂一点 EMC 和产测？

- **软件辅助抗干扰（EMC/ESD）**：定期**重写关键外设配置寄存器**（防止静电瞬间把某个方向位打翻了）、关键变量做**双备份或 CRC**、通信全带超时和重传、开好**看门狗**！
- **写一套“产测模式”固件**：上电检测特定测试脚拉低（或收到产测命令），依次执行：全亮灯、蜂鸣器响、自检 I2C/SPI/Flash 读写 ID、输出 ADC 校准基准、保存独一无二的 **SN 序列号/校准参数**到 Flash 独立扇区！

### 二、动态电流为什么普通万用表算不准？

假设一块物联网板子：休眠 `990ms` 耗 **`10μA`**，突然醒来 `10ms` 发 Wi-Fi 耗 **`150mA`**！
- 普通万用表：每秒刷新 2 次，要么只显示 `10μA`，要么瞎跳数。
- **正确平均电流计算**：`(0.99 × 0.01mA) + (0.01 × 150mA) ≈ 1.51mA` → 用 1000mAh 电池只撑 **`662 小时` ≈ 27 天**！
- 实测必须用 **Nordic PPK2 / 电流探头示波器 / 专业电源分析仪** 抓整段波形积分！''',
            "pitfall": "在工厂做量产测试时，千万记得确认出厂前把“测试模式/调试打印”切回正常状态，而且校准数据必须独立存在不受 OTA 覆盖的扇区！",
            "quiz": {
                "q": "一个电池供电的传感器节点每 10 秒醒来一次发送数据，醒来期间持续 20ms 耗电 100mA，其余 9.98s 休眠耗电 20μA。它的平均功耗大概是多少？一块 2000mAh 电池理论上能用几天？（忽略电池自放电）",
                "a": "平均电流 = `(0.02×100 + 9.98×0.02) / 10 ≈ (2.0 + 0.2) / 10 = 0.22 mA`！理论续航 = `2000 ÷ 0.22 ≈ 9090 小时 ≈ 378 天`（实际打 7~8 折约 **9~10 个月**）！*(看出来了吧：发包时间缩短一半，续航几乎翻倍！)*"
            },
        },
        {
            "num": 70,
            "title": "需求拆解、跨部门协作与 AI 提效",
            "tag": "必学主干",
            "minutes": 25,
            "analogy": "公司不会像老师一样把题目写得清清楚楚递给你——老板只会说：“做个能联网的小温控器，下个月打样。”会拆解、早对齐、善用工具，才是职场稳稳站住的秘诀！",
            "glossary": [
                ("设计文档 (TDD)", "Technical Design Doc", "写代码前用 1~2 页把框图、引脚表、任务划分、内存估算、风险点写清楚，花 2 小时评审能省 2 周返工！"),
                ("WBS 任务拆解", "Work Breakdown", "把模糊大目标拆成“每项 0.5~2 天就能验收”的小任务，并留出 **30% 联调与踩坑缓冲时间**！"),
                ("AI 核验铁律", "Verify AI Output", "AI 是超级加速外挂，但容易“一本正经编造不存在的寄存器位”！**涉及硬件地址、引脚、电气参数，必须对照原厂 PDF 手册核实！**"),
            ],
            "body": r'''### 一、入职后和硬件 / 测试 / 产品协作的黄金习惯

1. **和硬件同事对齐“引脚分配表 (Pin Map)”**：拿到原理图第一时间核对：ADC 脚冲突没？PWM 定时器通道分得出来吗？UART/I2C 上拉加了吗？**签字确认后再让画板！**
2. **和产品明确“边界与异常”**：断网怎么办？传感器坏了显示啥？按键连按 10 下算啥？——提前问清楚省得返工扯皮！
3. **提 Bug 单写 4 要素**：版本号 + 硬件板号 + 复现步骤 + 预期 vs 实际现象（附串口日志或波形截图）。

### 二、把 AI 用成你的 24 小时嵌入式私教（正确提问法）

- **✅ 超赞用法**：解释英文手册某一段时序图、分析一段报错信息、帮你生成 Python 串口画图脚本、给你自己写的 C 函数做代码审查找越界/漏 `volatile`。
- **❌ 危险用法**：不核对 Datasheet 就直接烧录 AI 写的寄存器配置（可能写错时钟或误配电压脚烧外设！）。

> **🎉 恭喜你！完成第 1～70 课（其中必学主干约 60 课）并做出第 61 课的项目，你已经达到【初级单片机/MCU/RTOS 嵌入式软件工程师】的完整求职线！**''',
            "pitfall": "估工期时新手最爱拍胸脯说“3 天搞定”，结果联调踩坑拖了 2 周！正确估法 = **写代码时间 + 硬件联调时间 + 测试修 Bug 时间 + 30% 缓冲**，提前暴露风险比事后延期靠谱 100 倍！",
            "quiz": {
                "q": "硬件同事准备明天发出新板子打样，让你“随便扫一眼原理图”，作为嵌入式软件工程师你最应该重点核对哪 4 件事？",
                "a": "① **引脚复用与资源冲突**（TX/RX/I2C/SPI/PWM 定时器通道是否冲突、SWD 有没有被占用）；② **电平匹配**（有没有把 5V 接进非 FT 3.3V 引脚、I2C 有没有上拉电阻）；③ **启动与下载**（BOOT 脚、复位脚、下载口和预留串口调试口引出没）；④ **供电余量与共地**。"
            },
        },
    ],
}
