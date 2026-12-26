# -*- coding: utf-8 -*-
STAGE = {
    "id": "s8",
    "code": "阶段 8",
    "title": "高薪跃迁——嵌入式 Linux 与网络编程",
    "subtitle": "第 71～80 课 · MCU vs Linux、应用编程、网络 Socket/HTTP/MQTT、设备树驱动、systemd/A-B升级与项目二",
    "goal": "面向中大厂、路由器、智能摄像头、车机中控、机器人、物联网网关等高薪岗位，打通嵌入式 Linux 全链路！",
    "lessons": [
        {
            "num": 71,
            "title": "大芯片和小芯片的区别（MCU vs MPU 与启动四部曲）",
            "tag": "高薪进阶",
            "minutes": 30,
            "analogy": "单片机（MCU）像随身小本子，翻开就写；能跑 Linux 的主控（MPU）像一座带前台、安保和独立公寓楼的写字楼——开机要一层层叫醒管理员！",
            "glossary": [
                ("MPU", "Microprocessor Unit", "主控处理器（如 i.MX6ULL、全志、瑞芯微 RK3568，ARM Cortex-A 内核），主频几百 MHz~GHz，内存几十 MB~GB。"),
                ("MMU", "Memory Management Unit", "内存管理单元！给每个程序发“独立虚拟地址房间”，一个程序崩溃**绝不会弄死整个系统**！"),
                ("BootROM → U-Boot → Kernel → RootFS", "Linux Boot Chain", "嵌入式 Linux 开机四步曲，面试高频必背！"),
            ],
            "body": r'''### 一、嵌入式 Linux 开机四步曲（背熟！）

```
  1. BootROM (芯片出厂写死)
       │  检查拨码开关/启动介质，把 U-Boot 搬进内存
       ▼
  2. U-Boot (超级引导程序)
       │  初始化大内存 DDR、网口/串口，把内核 + 设备树搬进 DDR，传递启动参数 bootargs
       ▼
  3. Linux Kernel (内核) + DTB (设备树)
       │  初始化 CPU、内存、调度器、挂载根文件系统，加载驱动
       ▼
  4. RootFS (根文件系统 + PID 1 systemd/init)
          启动你的业务 App、网卡、Web 服务！
```

### 二、MCU vs MPU 一眼对比

| 维度 | STM32 (Cortex-M MCU) | Linux 主控 (Cortex-A MPU) |
| :--- | :--- | :--- |
| 内存/存储 | 内置（KB 级），外设全在芯片里 | 外挂 DDR 内存 + eMMC/TF 卡（MB~GB 级） |
| 是否有 MMU | 无（所有代码共享物理地址） | **有**（支持完整多进程虚拟内存隔离！） |
| 启动速度 | **几毫秒** | 几秒～十几秒 |
| 擅长场景 | 强实时控制、超低功耗、低成本 | 复杂网络、高清屏幕、音视频、AI 视觉 |''',
            "pitfall": "在带 MMU 的 Linux 系统上，普通应用程序**绝对不能像单片机那样直接写 `*(volatile uint32_t *)0x4001080C = 1`**！会被内核直接拦下发 `Segmentation fault`（段错误）杀掉！",
            "quiz": {
                "q": "嵌入式 Linux 从上电到出现登录界面，依次经历了哪 4 个阶段？U-Boot 的核心任务是什么？",
                "a": "① `BootROM` → ② `U-Boot` → ③ `Linux Kernel（+ 设备树 DTB）` → ④ `RootFS（根文件系统）`。U-Boot 负责初始化 DDR/存储/串口等基础硬件，加载并启动 Linux 内核，同时支持网络 TFTP/USB 烧录调试。"
            },
        },
        {
            "num": 72,
            "title": "Linux 常用操作与交叉编译",
            "tag": "高薪进阶",
            "minutes": 30,
            "analogy": "你不可能在小小的开发板上装一个臃肿的编译器——正确的做法是在性能强大的电脑（Ubuntu）上，用**交叉编译器**把程序编好，通过网线或 `scp` 传给开发板运行！",
            "glossary": [
                ("交叉工具链", "Cross Toolchain", "如 `arm-linux-gnueabihf-gcc` 或 `aarch64-linux-gnu-gcc`，看清命名：`目标架构-系统-ABI-工具`！"),
                ("SSH / SCP", "Secure Shell/Copy", "通过网线远程登录开发板命令行（`ssh root@192.168.1.10`）和拷贝可执行文件（`scp`）。"),
                ("NFS 挂载", "Network File System", "开发阶段神器！把电脑的文件夹直接“网盘挂载”到开发板里，改完一编译板子立刻能跑，不用天天拔插 TF 卡！"),
                ("Shell 脚本", "Bash Script", "把一堆 Linux 命令写进 `.sh` 文件自动执行（加 `chmod +x` 运行）。"),
            ],
            "body": r'''### 一、第一次在 Ubuntu 上给 ARM 开发板编程序

*(电脑系统准备：**Linux** 原生直接用；**Windows** 装 **WSL2 Ubuntu** 或 VMware/VirtualBox；**macOS** 用 **UTM / Lima / OrbStack / Docker** 跑 Ubuntu，注意别在 Mac 默认不区分大小写的 APFS 卷里直接编 Linux 内核！)*

```bash
# 1. 安装交叉编译器（Debian/Ubuntu）
sudo apt install gcc-aarch64-linux-gnu

# 2. 编译！注意用的是 aarch64 前缀的 gcc
aarch64-linux-gnu-gcc -O2 -Wall hello.c -o hello

# 3. 验证它确实是给 ARM 编的（不能在 x86 电脑直接跑！）
file hello
# 输出：ELF 64-bit LSB executable, ARM aarch64 ...

# 4. 通过网线传给开发板运行
scp hello root@192.168.1.50:/tmp/
ssh root@192.168.1.50 "/tmp/hello"
```

### 二、高频运维命令速查

`ps aux`（看进程）· `top`（看 CPU/内存）· `df -h`（看磁盘剩多少）· `free -m`（看内存）· `ip addr` / `ping`（看网络）· `tar -czf/-xzf`（打包解压）· `dmesg`（看内核日志！）。''',
            "pitfall": "把交叉编译好的程序放上开发板运行却报错 `No such file or directory`（明明文件就在那！）？通常是**动态库版本或 32/64 位硬浮点 ABI 不匹配**（`ldd` 或 `readelf -l` 查动态链接器路径即可定位）！",
            "quiz": {
                "q": "为什么在 Ubuntu 电脑上用普通 `gcc main.c -o app` 编出来的程序拷贝到 ARM Linux 开发板上无法运行？应该用什么命令检查二进制文件的目标架构？",
                "a": "因为普通 `gcc` 编出来的是 `x86_64` 指令集，ARM CPU 根本看不懂！必须使用对应的**交叉编译器**（如 `arm-linux-gnueabihf-gcc`）。用 **`file app`**（或 `readelf -h app`）一眼就能看出架构。"
            },
        },
        {
            "num": 73,
            "title": "Linux 应用编程（一）——万物皆文件",
            "tag": "高薪进阶",
            "minutes": 30,
            "analogy": "Linux 最美妙的哲学就是“**万物皆文件**”：不管你想读普通 txt 文档、控制串口、开关 LED、还是读鼠标，用的全都是 **`open / read / write / ioctl / close`** 这同一套动词！",
            "glossary": [
                ("文件描述符 (fd)", "File Descriptor", "`open()` 成功后发给你的一个小整数编号（`0`=标准输入、`1`=输出、`2`=错误，新开的从 `3` 开始）。"),
                ("`ioctl`", "IO Control", "除了纯读写数据外的“特殊指令口”，如设置串口波特率、摄像头分辨率、SPI 模式。"),
                ("`poll` / `epoll`", "I/O Multiplexing", "一个人同时盯着 100 个串口/网络连接“**谁有数据来我才处理谁**”，不用开 100 个线程浪费内存！"),
            ],
            "body": r'''### 一、用标准文件接口读写串口（`/dev/ttyUSB0` 或 `/dev/ttyS1`）

```c
#include <fcntl.h>
#include <unistd.h>
#include <stdio.h>

int main(void) {
    int fd = open("/dev/ttyUSB0", O_RDWR | O_NOCTTY);
    if (fd < 0) { perror("open fail"); return -1; }   // 永远查返回值！

    // （真实项目此处用 termios 配置波特率 115200 8N1）
    const char *msg = "hello board\n";
    write(fd, msg, 12);

    char buf[128];
    ssize_t n = read(fd, buf, sizeof(buf) - 1);       // 阻塞等数据
    if (n > 0) { buf[n] = '\0'; printf("rx: %s\n", buf); }

    close(fd);   // 忘了关会造成 fd 泄漏！
    return 0;
}
```

### 二、`open` vs `fopen` 有什么区别？

- `open / read / write / close`：Linux **系统调用（无缓冲）**，直接找内核办事，控制设备文件必备！
- `fopen / fread / fwrite / fclose`：C 标准库封装（**带用户态缓冲**），读写普通文本/大文件更快更省系统切换。''',
            "pitfall": "在 Linux 里 **`read()` 返回的字节数可能少于你请求的字节数**，而且还可能被信号打断返回 `-1` 且 `errno == EINTR`！稳健代码一定要循环收并处理 `EINTR`！",
            "quiz": {
                "q": "程序需要同时监听 20 个 TCP 客户端连接 + 1 个本地串口，既不想每路开一个线程又不想用死循环轮询浪费 100% CPU，应该用 Linux 提供的什么机制？",
                "a": "**I/O 多路复用（`poll` 或高并发首选 `epoll`）**！它把所有文件描述符放进一个监控名单里休眠等待，任意一路来数据时内核精准唤醒你处理那一路！"
            },
        },
        {
            "num": 74,
            "title": "Linux 应用编程（二）——多进程、多线程与 IPC",
            "tag": "高薪进阶",
            "minutes": 35,
            "analogy": "**进程**像各自带独立公寓的住户（互不干扰，挂了一个不影响邻居）；**线程**像住在同一间屋里的几个室友（共享家具内存，干活沟通超快，但抢厨房必须上锁！）。",
            "glossary": [
                ("进程 / `fork()`", "Process", "拥有独立虚拟地址空间，崩溃隔离性极好；父进程用 `waitpid()` 回收退出子进程防变成**僵尸进程**！"),
                ("线程 / `pthread`", "POSIX Thread", "共享同一进程的内存空间，创建和切换开销小，编译记得加 **`-lpthread`**！"),
                ("互斥锁 & 条件变量", "Mutex & CondVar", "`pthread_mutex_t` 保护共享数据；`pthread_cond_t` 实现优雅“条件没满足先睡，满足再喊醒我”。"),
                ("IPC 进程间通信", "Inter-Process Comm", "不同公寓住户怎么聊天？**管道(Pipe/FIFO)、共享内存(Shm，最快！)、消息队列、Unix Domain Socket(最灵活通用！)**。"),
            ],
            "body": r'''### 一、多线程经典加锁写法（防竞态数据错误！）

```c
#include <pthread.h>
static pthread_mutex_t g_lock = PTHREAD_MUTEX_INITIALIZER;
static int g_counter = 0;

void *worker(void *arg) {
    for (int i = 0; i < 100000; i++) {
        pthread_mutex_lock(&g_lock);
        g_counter++;                     // 临界区：若不加锁，最终结果远小于 200000！
        pthread_mutex_unlock(&g_lock);
    }
    return NULL;
}
```

### 二、面试高频：僵尸进程 vs 孤儿进程

- **僵尸进程（Zombie）**：子进程先死了，父进程却一直没调 `wait/waitpid` 帮它“收尸”，进程表里一直占着一个坑位！
- **孤儿进程（Orphan）**：父进程先挂了，子进程会被系统 `init / systemd (PID 1)` 领养收尾，一般无害。''',
            "pitfall": "在多进程/多线程工程中，如果一个函数在加锁后提前 `return -1;` 却忘了 `pthread_mutex_unlock()`，整个程序下次抢这把锁时直接**永久死锁卡死**！",
            "quiz": {
                "q": "Linux 进程间通信（IPC）里，哪一种方式传输大容量视频帧速度最快？为什么？还需要配合什么机制？",
                "a": "**共享内存（Shared Memory）**最快！因为它直接让两个进程映射到同一块物理内存，零拷贝（数据不用经内核来回搬两遍）；但本身不含同步机制，通常需配合**信号量/互斥锁**防止读写冲突！"
            },
        },
        {
            "num": 75,
            "title": "计算机网络零基础（IP、端口、TCP vs UDP）",
            "tag": "高薪进阶",
            "minutes": 30,
            "analogy": "**IP 地址**是你家小区的街道门牌号，**端口号**是你家公寓里哪个房间在收快递（比如 80 号房收网页、22 号房收 SSH）；**TCP** 像挂号信（必送达、按顺序），**UDP** 像扔传单（飞快但丢了不管）。",
            "glossary": [
                ("IP / 子网掩码 / 网关", "IPv4 Basics", "如 `192.168.1.10 / 255.255.255.0`：前 3 段是小区号（同网段直接聊），去外网必须经过**默认网关(路由器)**！"),
                ("端口 Port", "0~65535", "`22`=SSH、`80`=HTTP、`443`=HTTPS、`1883`=MQTT、`8883`=MQTTS。"),
                ("DNS", "Domain Name System", "网络通讯录：把 `api.example.com` 翻译成真正的 IP 地址。"),
                ("TCP 三次握手", "3-Way Handshake", "①客户端：“在吗？(SYN)” → ②服务端：“在，你呢？(SYN+ACK)” → ③客户端：“在！(ACK)” — 确认双方收发全通！"),
            ],
            "body": r'''### 一、TCP vs UDP 一眼对比

| 特性 | TCP（如 HTTP/MQTT/SSH） | UDP（如音视频直播/局域网发现/DNS） |
| :--- | :--- | :--- |
| 连接 | 先三次握手建立连接 | 无连接，抬手就发 |
| 可靠性 | 丢包自动重传、保序、不重复 | **可能丢包、乱序** |
| 边界特征 | **字节流**（无包边界，**会粘包/拆包！**） | 保留整条报文边界 |
| 延迟与开销 | 略高（重传+拥塞控制） | 极低、极轻量！ |

### 二、为什么 TCP 会“粘包 / 半包”？（面试超高频！）

因为 TCP 只是一条连续流动的“字节水管”，不管你 `send` 了几次！你连发两包 `"HELLO"` 和 `"WORLD"`，对方 `recv` 一次可能拿到 `"HELLOWORLD"`（粘包），也可能先拿到 `"HEL"` 下次才拿到 `"LOWORLD"`（拆包）！
**唯一正确解法**：在应用层加**协议边界**——如 **① 固定长度 ② 分隔符（`\r\n`）③ 帧头 + 长度字段（最稳推荐！）**。''',
            "pitfall": "开发板连上网线却 ping 不通外网？按顺序排查 3 层：① 网线通没/有没拿到 IP（`ip addr`）→ ② 能不能 ping 通路由器网关 → ③ 能不能 ping 通 `8.8.8.8`（通了但 ping 不通域名就是 **DNS 没配**！）。",
            "quiz": {
                "q": "为什么说“TCP 粘包”其实并不是 TCP 协议的 Bug，而是它的正常特性？在嵌入式设备通信中怎么解决？",
                "a": "因为 TCP 设计本身就是**面向字节流**（无消息边界概念）的可靠管道，内核会根据 Nagle 算法和缓冲区自由合并/拆分字节。解决办法是**在应用层定义清晰帧格式**（例如 `[帧头2B][长度2B][载荷][CRC]` 或按 `\\n` 切分），用缓冲区循环按长度解包！"
            },
        },
        {
            "num": 76,
            "title": "写一个会联网的设备——Socket、HTTP 与 MQTT",
            "tag": "高薪进阶",
            "minutes": 35,
            "analogy": "HTTP 像你不停问前台“有新快递吗？”（请求-响应）；**MQTT** 像订阅公众号（**Publish/Subscribe**）：设备订阅“开关指令”话题，云端一推送消息，1 秒内精准砸到设备脸上，省电又省流量！",
            "glossary": [
                ("Socket", "Network Endpoint", "Linux 里就是个特殊的网络文件描述符！服务端流程：`socket → bind → listen → accept → recv/send`；客户端：`socket → connect → send/recv`。"),
                ("HTTP / JSON", "REST API", "网页和手机后台最通用接口，JSON 文本格式可读性极好（如 `{\"temp\":25.3}`，C 里常用 **cJSON** 解析）。"),
                ("MQTT", "IoT Protocol", "物联网之王！极轻（报头仅 2 字节起）、自带**心跳保活 (KeepAlive)**、**遗嘱消息 (LWT，设备掉线自动通知云端！)** 和 3 级送达保障 (QoS 0/1/2)。"),
            ],
            "body": r'''### 一、MQTT 发布/订阅模型一图看懂

```
  [温湿度设备 A] ──PUBLISH "home/room1/temp"──→ ┌──────────────┐
                                                │ MQTT Broker  │
  [手机 App]     ←──(提前 SUBSCRIBE 该主题)────┤  (EMQX 云端)  │
  [手机 App]     ──PUBLISH "home/room1/cmd"───→ └──────┬───────┘
                                                       ▼
  [风扇设备 B]   ←──(提前 SUBSCRIBE 该主题)────────────┘
```
设备之间根本不需要知道对方的 IP 地址，全部只跟 **Broker（中转站）** 聊！

### 二、物联网设备联网必须做好的 4 件健壮事

1. **指数退避断网重连**：网断了别死循环每秒狂连压垮服务器，按 `1s → 2s → 4s → 8s → 最大 60s` 重试！
2. **心跳机制 (KeepAlive)**：区分“真的在线”还是“网线被拔了变成半死连接”。
3. **收发超时 (`SO_RCVTIMEO`)**：绝不能让网络卡住线程一辈子不回来。
4. **公网生产必须加密**：HTTP 升 **HTTPS**，MQTT 升 **MQTTS (TLS)**！''',
            "pitfall": "在真实项目里把 JSON 解析写死字符串查找（`strstr`）非常脆弱，多一个空格就崩！老老实实引入轻量单文件库 **`cJSON`**，记得每次 `cJSON_Parse` 后用完一定要 **`cJSON_Delete()`** 防内存泄漏！",
            "quiz": {
                "q": "做 10 万台低功耗智能门锁接入云端，为什么行业普遍首选 **MQTT** 而不是让每台门锁每秒发一次 **HTTP GET** 问云端“有人要开锁吗”？",
                "a": "HTTP 每秒轮询会产生海量无效请求，极其耗电费流量且服务器压力爆表；MQTT 基于**长连接发布/订阅 + 极简 2 字节报头**，平时几乎零流量维持心跳，有指令毫秒级推送，还能用遗嘱消息 (LWT) 实时感知掉线！"
            },
        },
        {
            "num": 77,
            "title": "Linux 驱动入门与“硬件说明书”（设备树 DTS）",
            "tag": "高薪进阶",
            "minutes": 35,
            "analogy": "以前换块板子把 LED 从 5 号脚挪到 8 号脚，驱动工程师得重新改 C 代码、重新编一遍庞大内核！**设备树（Device Tree）** 把接线信息全抽出来放进一份纯文本“硬件说明书”，换板子改说明书就行，驱动代码一行不动！",
            "glossary": [
                ("用户态 / 内核态", "User / Kernel Space", "App 住用户态（权限受限，防乱搞）；驱动住内核态（掌控硬件和全部内存，写错一个指针就会整个系统 **Kernel Panic** 蓝屏死机！）。"),
                ("字符设备驱动", "Char Device", "像串口、LED、按键这样按字节读写的驱动，核心是实现 `file_operations` 结构体（`.open / .read / .write / .ioctl`）。"),
                ("Platform 总线", "Platform Driver", "虚拟总线：让设备（硬件信息）和驱动（操作逻辑）通过 **`compatible` 字符串** 自动“相亲配对”！"),
                ("DTS / DTB", "Device Tree", "`.dts` 是人写的文本源代码 → 用 `dtc` 编成二进制 `.dtb` → 开机时由 U-Boot 喂给内核！"),
            ],
            "body": r'''### 一、一眼看懂设备树（`.dts` 片段）

```dts
my_led {
    compatible = "acme,gpio-led";           // 相亲暗号！跟驱动里一模一样就触发 probe()
    led-gpios  = <&gpio1 5 GPIO_ACTIVE_LOW>; // 接在 GPIO1 第 5 脚，低电平亮
    status     = "okay";
};
```

### 二、现代字符驱动开发骨架（`probe` 配对思想）

```c
static const struct of_device_id my_led_of_match[] = {
    { .compatible = "acme,gpio-led" },
    { /* sentinel */ }
};
MODULE_DEVICE_TABLE(of, my_led_of_match);

static int my_led_probe(struct platform_device *pdev) {
    // 1. 从设备树自动拿 GPIO: devm_gpiod_get(&pdev->dev, "led", GPIOD_OUT_LOW);
    // 2. 注册字符设备 /miscdevice，在 /dev/ 生成设备文件供用户态 App open()!
    return 0;
}
```
*(日常测试用 **`insmod xxx.ko`** 动态插进内核，用 **`rmmod`** 卸载，不用每次重编整个大内核！)*''',
            "pitfall": "在 Linux 内核态编程和用户态完全不同：**不能用标准 C 库（`printf` 改用 `printk`、`malloc` 改用 `kmalloc`）、不能乱用浮点、不能泄露任何内存！**",
            "quiz": {
                "q": "在 Linux Platform 驱动模型中，设备树（`.dts`）节点是通过哪一个关键属性与驱动代码中的 `of_device_id` 表匹配并自动触发 `probe()` 函数的？",
                "a": "**`compatible` 属性！** 两者字符串完全一致（格式通常为 `\"厂商名,设备名\"`）且设备节点 `status = \"okay\"` 时，内核就会配对成功并自动调用驱动的 `probe()`。"
            },
        },
        {
            "num": 78,
            "title": "外设驱动移植与多媒体接口认知",
            "tag": "高薪进阶",
            "minutes": 30,
            "analogy": "Linux 驱动工程师日常 80% 工作不是从零发明驱动，而是把传感器/屏幕/摄像头的官方驱动接进 **I2C/SPI/V4L2/DRM** 这些现成的“标准插座”里！",
            "glossary": [
                ("中断上下半部", "Top / Bottom Half", "Linux 中断不能耗时：**上半部**立刻清中断标志、登记任务；**下半部**(Threaded IRQ / Workqueue) 允许慢处理或休眠！"),
                ("`sysfs` / `debugfs`", "Virtual FS", "内核暴露给用户态的调试开关，在命令行直接 `echo 1 > /sys/class/leds/led0/brightness` 就能点灯！"),
                ("V4L2 / DRM / ALSA", "Multimedia Subsys", "Linux 三大标准多媒体框架：**V4L2**=摄像头采集、**DRM/KMS**=屏幕显示合成、**ALSA**=音频录音放音！"),
            ],
            "body": r'''### 一、Linux 外设调试 4 个偷懒神命令

```bash
# 1. 不用写 C 程序，直接扫描 I2C-1 总线上挂了哪些地址的设备！
i2cdetect -y 1

# 2. 查看中断触发了几次（判断硬件按键/触控到底有没有进中断！）
cat /proc/interrupts

# 3. 查看已加载内核模块
lsmod

# 4. 实时看内核打印的驱动日志
dmesg -wH
```

### 二、了解三大子系统让你面试拓宽岗位面

- **智能摄像头 / 视觉机器人岗** → 必问 **V4L2**（怎么开 `/dev/video0` 拿 YUV/MJPEG 帧 + 零拷贝 DMABUF）。
- **车机中控 / 工业大屏岗** → 必问 **DRM / Framebuffer + LVGL/Qt**。
- **智能音箱 / 语音对讲岗** → 必问 **ALSA**（声卡 PCM 采样率、I2S 硬件接口）。''',
            "pitfall": "在 Linux 内核的中断上半部里**绝对不能调用任何可能休眠的函数**（如 `msleep`、`mutex_lock`、`copy_to_user`），否则内核直接报错 `BUG: scheduling while atomic` 崩盘！",
            "quiz": {
                "q": "一块 Linux 开发板接了一颗新的 I2C 温湿度传感器，还没写驱动代码前，怎么用一条现成终端命令快速确认“接线、供电、上拉电阻和设备地址”全都是好的？",
                "a": "使用 **`i2cdetect -y <总线编号>`**（比如 `i2cdetect -y 1`）！如果屏幕上对应的十六进制地址格子亮了出来，说明硬件物理链路 100% 正常！"
            },
        },
        {
            "num": 79,
            "title": "构建最小系统与产品级运维（systemd 与 A/B 防变砖）",
            "tag": "高薪进阶",
            "minutes": 30,
            "analogy": "在开发板上跑通一次程序不算完！正式产品插上电必须**无人值守自动启动**，程序意外崩了 **3 秒内自动拉起复活**，半夜远程升级突然停电**还能自动退回旧系统不变砖**！",
            "glossary": [
                ("BusyBox", "Swiss Army Knife", "把 `ls/cp/sh/ping` 上百个 Linux 常用小命令塞进一个 1~2MB 的超级精简可执行文件里！"),
                ("Buildroot / Yocto", "System Builders", "全自动流水线工具：配置勾选你需要的功能，一键帮你编出 U-Boot + 内核 + BusyBox + Qt/Python + 你的 App 的完整可烧录系统镜像！"),
                ("`systemd`", "Service Manager", "现代 Linux 管家：管开机自启、日志收集(`journalctl`)、**崩了自动重启(`Restart=always`)** 和硬件看门狗喂狗！"),
                ("A/B 双系统升级", "A/B Seamless OTA", "磁盘分 `RootFS_A` 和 `RootFS_B` 两套系统！平时跑 A，升级静默写 B；重启试跑 B，成功才转正，**失败自动滚回 A**！（工具如 SWUpdate / RAUC）"),
            ],
            "body": r'''### 一、一个 10 行的 `systemd` 开机自启 + 崩了自动拉起配置

放在 `/etc/systemd/system/my-gateway.service`：
```ini
[Unit]
Description=Smart IoT Gateway Service
After=network-online.target

[Service]
ExecStart=/usr/local/bin/gateway --cfg /etc/gateway.json
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```
启用只需：`systemctl enable --now my-gateway.service`！看实时日志：`journalctl -u my-gateway -f`！

### 二、Buildroot vs Yocto 怎么选？

- **中小团队 / 快速上手** → 选 **Buildroot**（简单干净，半天就能编出镜像！）。
- **大厂 / 车载 / 多型号长期定制** → 选 **Yocto**（极强大，学习曲线较陡，学会很吃香！）。''',
            "pitfall": "量产 Linux 设备的根文件系统（RootFS）经常设为**只读挂载（Read-Only）**（或用 OverlayFS），防止客户直接拔电源把 ext4 文件系统弄损坏开不了机！日志和变化数据单独放一个数据分区！",
            "quiz": {
                "q": "某台挂在 20 米高灯杆上的嵌入式 Linux 网关半夜执行远程系统升级时突然停电了。采用什么分区与引导策略能确保来电后它依然能正常启动，不用派工程车去爬杆？",
                "a": "**A/B 双系统无缝升级（配合 U-Boot 启动计数器）**！新系统写入空闲的 B 分区，校验无误后设“试启动 B 一次”标志。如果中途停电或 B 启动失败未能及时在开机后置“启动成功”标记，U-Boot 重启后自动回滚到完好无损的 A 分区！"
            },
        },
        {
            "num": 80,
            "title": "Linux 排障 + 简历级综合项目二（智能物联网网关）",
            "tag": "高薪进阶",
            "minutes": 50,
            "analogy": "这是你冲刺中大厂、物联网、机器人和高薪嵌入式 Linux 岗位的**二号王牌项目**——直接把你前面学过的 STM32 下位机和 Linux 上位机彻底打通！",
            "glossary": [
                ("GDB / gdbserver", "Remote Debugger", "板子跑 `gdbserver`，电脑跑交叉 GDB 远程连上去打断点、看调用栈和 **Core Dump 崩溃快照**！"),
                ("`strace`", "Syscall Tracer", "透视镜！看程序到底调用了哪些系统函数、卡在哪个 `open/read`、报了什么 `errno`！"),
                ("Valgrind / ASan", "Memory Checkers", "专治 C/C++ 最头痛的内存泄漏、越界、释放后复用（Use-After-Free）！"),
                ("OOM Killer", "Out-Of-Memory", "内存彻底耗光时，Linux 内核会狠心挑一个吃内存最多的进程直接杀掉！"),
            ],
            "body": r'''### 一、Linux 线上 4 大故障抓手

1. **程序段错误崩了（Segfault）**：`ulimit -c unlimited` 生成 core 文件 → `gdb app core` → 敲 `bt` 一秒看到崩在哪行！
2. **疑似内存泄漏**：开发期编译加 **`-fsanitize=address`**（ASan，比 Valgrind 快得多！），或者观察 `/proc/<pid>/status` 里的 `VmRSS` 是不是一路只涨不跌。
3. **程序跑着跑着卡住没反应**：`strace -p <pid>` 一眼看它死等在哪个锁或网络 socket 上！
4. **CPU 飙 100%**：`top -H -p <pid>` 精确抓出是哪一根线程在空转！

### 二、简历级项目二架构图：多协议智能物联网网关

```
  [STM32 传感器节点] ──RS485/Modbus──┐
  [虚拟/真实 I2C 设备] ──────────────┼──→ [嵌入式 Linux 主控 (ARM)]
                                     │      ├── 线程1: 串口/Modbus 采集 + 断线重试
                                     │      ├── 线程2: 本地 SQLite 缓存 (断网不丢数据!)
                                     │      ├── 线程3: MQTT/TLS 上报云端 + 下行控制
                                     │      ├── 线程4: 轻量 HTTP/WebSocket 本地看板
                                     │      └── systemd 守护 + ASan/零泄漏压测 72h
```
*(亮眼指标：把 CPU 占用、内存曲线、断网 1 小时恢复后数据补传成功率 100% 全部测出数字写进简历！)*''',
            "pitfall": "在嵌入式 Linux 里写多线程服务器时，如果客户端突然断开你还继续 `send()`，内核默认会发一个 **`SIGPIPE`** 信号把你的整个进程悄无声息杀掉！记得在程序开头 `signal(SIGPIPE, SIG_IGN);`！",
            "quiz": {
                "q": "你部署在 Linux 开发板上的网关程序跑了 3 天后突然被系统悄无声息杀掉了，没有打印任何报错。第一时间去哪里查证是不是被 OOM Killer（内存耗尽）干掉了？怎么定位哪处泄漏？",
                "a": "敲 **`dmesg | grep -i -E 'oom|killed'`** 就能看到内核是不是因内存耗尽杀了你的 PID！确认泄漏后，在测试环境打开 **`-fsanitize=address` (ASan)** 或用 **Valgrind** 跑一遍典型业务流程，泄漏分配点的调用栈会精确打印出来。"
            },
        },
    ],
}
