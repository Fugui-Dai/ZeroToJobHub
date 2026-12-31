# Linux 内核与 Android 驱动开发实战：字符设备 / DTS / I2C / SPI / 屏显与 HAL（40 课 + 3 附录）


> **实验与安全红线**：所有模块加载、内核配置修改、设备树覆盖和调试命令只允许在 QEMU、隔离虚拟机或个人学习开发板上执行，禁止直接在生产服务器或主力工作机上加载未经审查的模块。CAN 与车载总线只能在隔离 `vcan` 或断电的个人实验台验证，严禁接入真实道路车辆安全网关，也不提供实车报文注入方法。基础可先衔接 [《C 语言》](../c-zero-to-job/index.html)、[《Linux Ubuntu》](../linux-ubuntu-course/Linux_Ubuntu_零基础到求职完整教程.html)、[《Framework》](../android-framework-course/android_framework_course.html)、[《AOSP/RK/全志》](../android-aosp-bsp-rk-allwinner/Android_AOSP源码编译_刷机与瑞芯微RK_全志BSP实战教程.html)、[《系统移植与 OTA》](../android-aosp-bsp-rk-allwinner/Android_AOSP源码编译_刷机与瑞芯微RK_全志BSP实战教程.html) 与 [《AAOS》](../android-automotive-aaos-course/Android_Automotive_OS_AAOS车载座舱系统开发实战教程.html)。内核接口与 Android KMI 规则会随版本变化，应以目标内核分支和官方文档为准。

## 阶段一：零基础破冰——内核全景、实验台与首个 `.ko`（第 1–6 课）

### 第 1 课 `【零基础必修】` 驱动到底是什么？用户态、内核态与 Android 分层
**一句话：驱动是操作系统管理硬件资源与向其他内核或用户态组件提供统一接口的一层软件。**

- 应用通常不直接读写寄存器，而是通过 Framework、HAL、系统调用、设备节点、sysfs 或标准子系统接口表达需求；内核再结合设备树、总线、时钟、电源、中断与 DMA 控制器完成操作。

- 理解这条链路后，才能判断问题属于应用、系统服务、HAL、内核驱动还是电路板。

| 层 | 典型职责 | 出问题时常见证据 |
| :--- | :--- | :--- |
| App / Framework | 用户功能、权限、生命周期与 API | 应用日志、权限拒绝、服务连接失败 |
| AIDL HAL / Vendor 服务 | 把硬件能力包装成稳定接口 | `lshal`、Binder 调用错误、HAL 启动失败 |
| Kernel 子系统 | 字符设备、输入、IIO、V4L2、DRM、网络等框架 | `/dev`、sysfs、`dmesg`、trace、子系统状态 |
| 驱动核心 | `probe()`、寄存器、IRQ、锁、DMA、电源管理 | 驱动日志、Oops、lockdep、寄存器与波形 |
| 硬件 | SoC、总线、传感器、屏幕、电源芯片与 PCB | 供电、时钟、复位、上拉、引脚复用与信号波形 |

- “写驱动”并不等于把所有逻辑塞进内核。 稳定算法、网络协议、界面和复杂业务优先放在用户态。 只有当功能需要直接硬件访问、低延迟中断、DMA、内核子系统接入或 Android 既有硬件抽象链路时才引入内核模块。 模块位于最高权限层，一个越界写就可能破坏整个系统，因此安全编码、可回滚实验和最小权限比“功能先跑起来”更重要。

- 驱动也有多种形态：字符设备暴露字节流和 ioctl，miscdevice 适合单实例小设备，platform_driver 绑定 SoC/板级资源，I2C/SPI 驱动访问总线外设，IIO、Input、V4L2、DRM、ALSA 与网络驱动接入标准子系统。
- 选择框架时应先问用户态需要什么统一模型，而不是重新发明一组只有自己会用的 ioctl。

- Android 又增加 GKI/KMI、Vendor Module、AIDL HAL、init rc、SELinux 与 VINTF 约束。 内核驱动能被 Linux 编译并不代表能通过 Android 兼容性要求；从第一天就要把 DTS、Kconfig、日志、错误处理和权限写进验收，而不是量产前补包装。

> **主流开发工具 / IDE**：推荐使用 **Android Studio + CLion / VS Code**（C/C++/Java/Kotlin/AIDL/SEPolicy 联合编辑），**勿用系统记事本编写代码**。
### 第 2 课 `【零基础必修】` 搭建零风险实验台：QEMU、开发板、U-Boot 与 FIT

驱动错误可能造成死机、文件系统损坏或硬件异常。最安全的学习顺序是先在 QEMU/隔离虚拟机中验证模块编译、注册、并发与日志，再把经过审查的版本部署到个人学习开发板。生产服务器、云端实例和日常办公主机不适合加载实验模块；即使有 root，也不等于可以跳过备份、快照与物理隔离。

| 环境 | 适合验证 | 优点与限制 |
| :--- | :--- | :--- |
| QEMU `virt` + 自编内核 | 字符设备、platform、DTS、并发与 Oops | 可快照恢复，硬件寄存器模型有限 |
| 隔离 Linux 虚拟机 | 外部模块编译流程、设备模型与日志 | 与宿主机隔离，不能验证真实总线电气 |
| 个人 `RK3588`/全志开发板 | I2C（双线短距芯片通信总线）、SPI、GPIO、IRQ、显示与 Android 启动 | 可测真实引脚，但必须核对板卡电源与电平 |
| 串口、逻辑分析仪与示波器 | 启动日志、时序、电平和波形 | 比只看 printk 更接近硬件事实 |

- 个人板通常从 `U-Boot` 启动。 U-Boot 可用 `FIT` 镜像封装内核、设备树与资源，并通过签名摘要校验镜像完整性；它负责初始化必要硬件并把控制权交给内核，但每一级启动链、分区和镜像格式都以具体平台为准。
- 学习时应先备份原厂镜像和串口日志，确认串口电平匹配 USB-TTL，再准备可恢复启动介质，不把“能烧录”当作“能安全调试”。

```bash
# 仅在实验环境记录版本与启动信息；命令是否可用取决于内核与发行版
uname -a
cat /proc/cmdline
ls -l /boot
dmesg | head
# QEMU 启动示例只用于本课程演示，镜像与架构需按实验环境替换
qemu-system-aarch64 -M virt -cpu cortex-a72 -nographic \
  -kernel Image -initrd rootfs.cpio.gz \
  -append "console=ttyAMA0 rdinit=/init"
```

实验前写清“目标内核源码/配置、交叉编译器、rootfs、dtb、启动介质、恢复方式和串口参数”。每次改动只引入一个变量，例如先只加载空模块，再增加 platform probe，最后接中断。失败后优先从串口与 pstore 取证，不在未知状态下反复断电刷写。

### 第 3 课 `【零基础必修】` 写出并加载第一个 `.ko`：编译、加载、卸载与日志
**一句话：内核模块是与当前内核版本、符号和配置匹配的 ELF 对象，不是普通用户态动态库。**

- 先为实验内核准备源码或头文件、正确 `.config` 与交叉编译器，再写最小 `module_init`/`module_exit`，声明 `MODULE_LICENSE("GPL")`。

- 缺少 GPL 许可和作者等信息会导致签名、模块元数据或符号导出行为不符合预期。

```c
#include <linux/init.h>
#include <linux/module.h>
#include <linux/kernel.h>

static int __init hello_init(void)
{
        pr_info("hello_drv: loaded on %s\n", utsname()->release);
        return 0;
}

static void __exit hello_exit(void)
{
        pr_info("hello_drv: unloaded\n");
}

module_init(hello_init);
module_exit(hello_exit);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("Minimal QEMU learning module");
```

在隔离环境中用内核构建系统生成 `.ko`，检查 `modinfo`、依赖和 vermagic。加载前只使用 `insmod` 指向明确路径，或把模块放入实验 rootfs 的标准目录后由 `modprobe` 解析依赖；`lsmod` 看引用计数，`rmmod` 仅在无使用者时卸载，`dmesg` 核对成功或失败。

`modprobe` 若找不到模块，应先查 `/lib/modules/$(uname -r)`、`modules.dep` 与实验环境，而不是修改运行中主机的系统目录。

```makefile
obj-m += hello_drv.o
```

```bash
# 必须在已配置好的目标内核源码/构建输出目录中执行
make -C /path/to/target-kernel M=$PWD modules
modinfo ./hello_drv.ko
# 以下仅在 QEMU/个人实验环境操作
sudo insmod ./hello_drv.ko
lsmod | grep hello_drv
sudo rmmod hello_drv
dmesg | tail -n 20
```

最初练习的目标不是让屏幕出现一句话，而是建立可重复闭环：备份配置、编译、校验 vermagic、加载、观察日志、卸载、再次加载并确认无泄漏。任何 Oops、WARNING、锁告警或异常引用计数都应停止，保存串口日志与模块哈希后分析。
### 第 4 课 `【零基础必修】` 内核编程五条铁律：内存、上下文、栈、错误与可回滚

用户态经验不能直接照搬到内核。内核没有完整 C 标准库，没有 `malloc` 与 `printf`，不能随意浮点运算，栈通常很小，许多函数只能在可睡眠上下文调用。更重要的是，内核错误会影响整机与所有进程，因此每条路径必须考虑资源释放、并发、错误返回和退出顺序。

| 规则 | 原因 | 正确习惯 |
| :--- | :--- | :--- |
| 不用 `malloc`/`printf` | 内核使用 `kmalloc`、`kzalloc`、`vmalloc` 与 `printk`/`dev_*` | 分配前校验大小与返回值，日志带设备名 |
| 分清 `GFP_KERNEL` 与 `GFP_ATOMIC` | 前者可能睡眠，后者可在原子上下文使用但更易失败 | 中断路径不调用可能睡眠的函数 |
| 控制栈占用 | 内核任务栈空间有限 | 大缓冲放堆、预分配区域或拆小函数，不在栈上放几 KB 数组 |
| 不随意用浮点 | 内核态保存/恢复浮点上下文成本高且场景受限 | 定点、整数比例或放在用户态处理 |
| 失败可逆 | probe 中途失败必须释放已申请资源 | `goto` 逆序清理或优先使用 `devm_*` |

上下文比“当前函数叫什么”更重要。中断禁止睡眠，自旋锁持有期间不可调用可能调度的函数，RCU 读侧临界区也不能阻塞。即使代码在桌面虚拟机测试通过，错误上下文在真实中断到来时仍会触发 `BUG: scheduling while atomic`。因此先画清调用上下文，再决定锁与内存标志。

- 日志也要克制。 `pr_info`、`dev_err`、`ratelimited` 应能定位错误但有助避免刷屏；用户提供的字符串不要原样当作格式串，使用 `%s` 输出。 所有 copy 长度、整数乘法与数组索引先验证，失败返回负错误码，不用日志代替错误传播。 可回滚、可测试、能在 QEMU 重现，是零基础阶段要养成的核心习惯。

### 第 5 课 `【零基础必修】` 内核基础积木：container_of、list_head、kfifo 与日志

驱动代码经常从框架传入的成员指针找回外层对象，使用链表管理多个设备，或通过无锁环形缓冲传递数据。Linux 提供成熟基础结构，正确使用比自己发明宏和并发队列更可靠。`container_of` 利用成员偏移计算父结构地址，只有成员确实嵌在目标结构中、类型与生命周期一致时才安全。

```c
struct demo_device {
        struct device *dev;
        struct list_head node;
        struct kfifo fifo;
        int id;
};

struct list_head *pos = &demo->node;
struct demo_device *found = container_of(pos, struct demo_device, node);
```

`list_head` 是双向循环链表节点，先 `INIT_LIST_HEAD`，再在明确锁或串行化规则下 `list_add`/`list_del`，遍历时使用内核提供的安全宏；删除后不得再次操作旧节点。多个线程可能并发遍历时，需要锁、RCU 或所有权转移设计，不能假设链表会自己同步。

`kfifo` 提供单生产者单消费者环形缓冲的常用实现：创建时校验元素大小与乘积溢出，生产/消费者必须遵守其约定；满或空时的行为由 API 返回决定，不能忽略。跨越用户态的数据仍要做安全检查，kfifo 只解决内核内部缓冲，不是权限校验。

- 日志建议在 `probe` 获得 `struct device *` 后优先 `dev_info/dev_err/dev_dbg`，便于日志显示设备名。 `printk` 还要理解日志等级、Ring Buffer 与 `dmesg` 读取；高频日志会掩盖真正第一现场。
- 验收时用 QEMU 创建、删除多个链表节点与 fifo 元素，并在并发测试后确认无泄漏、无 use-after-free。
### 第 6 课 `【零基础必修】` Kconfig、Makefile、EXPORT_SYMBOL_GPL 与 Android GKI/KMI
**一句话：Kconfig、Makefile、EXPORT_SYMBOL_GPL 与。**

- 驱动能否编译、编成内置还是模块、依赖哪些配置，由 `Kconfig` 与 Kbuild 决定；函数能否被另一个模块调用，由 `EXPORT_SYMBOL` 或 `EXPORT_SYMBOL_GPL` 等导出机制决定。 Android GKI 场景又限制供应商模块可使用的内核符号，形成 KMI 兼容边界。
- 把“能调用内部函数”当作跨版本稳定 ABI 是常见错误。

| 机制 | 作用 | 风险 |
| :--- | :--- | :--- |
| `Kconfig` | 声明配置符号、依赖、默认值与帮助文本 | 依赖写错导致组合无法编译或用不到 |
| Kbuild `obj-m`/`obj-y` | 生成模块或编入内核 | 目标名与源文件不一致、配置未启用 |
| `EXPORT_SYMBOL_GPL` | 向符合许可要求的模块导出符号 | 滥用内部符号破坏模块边界 |
| GKI | Android 通用内核镜像提供 vendor 无关核心 | 供应商改动与核心树混淆、升级困难 |
| `KMI` | 定义供应商模块可依赖的稳定符号/结构接口约束 | 直接使用非列表符号、改结构布局导致兼容失败 |

```makefile
obj-$(CONFIG_DEMO_DRIVER) += demo_driver.o
```

```text
config DEMO_DRIVER
        tristate "Demo learning driver for QEMU"
        depends on OF && HAS_IOMEM
        help
          Educational driver used only in an isolated lab kernel.
```

内核通常用 `EXPORT_SYMBOL_GPL(foo)` 导出给 GPL 兼容模块，但它不是公开 API 的替代品。Android GKI 设备应查目标分支的 KMI symbol list、ABI 规则和模块签名要求，供应商模块只依赖允许列表；不要为通过编译而把内部符号加入导出表或修改核心 ABI。

- 模块签名用于校验加载者与构建来源，Android 还结合 `init`、分区、dm-verity 与 GKI 启动链。 学习时在 QEMU 配置最小 Kconfig 与模块，理解 `make menuconfig`、`.config`、`modules.order`、`modules.dep` 的关系，再讨论签名与 DLKM。
- 任何 Android 镜像改动只针对个人开发板，并保留原厂启动与恢复路径。
## 阶段二：入门——字符设备、并发、中断与设备树（第 7–14 课）

### 第 7 课 `【核心必学】` 字符设备完整骨架：cdev、设备节点与 file_operations

- 字符设备通过设备号与 `file_operations` 提供 open/read/write/ioctl/release 等操作。 现代驱动优先在 `probe()` 内注册设备、在 `remove()` 内逆序注销，并用 `devm_*` 托管内存与部分资源。 设备节点只是用户入口，真正的状态机、并发保护与权限检查仍由驱动承担。

| 组成 | 常见 API | 责任 |
| :--- | :--- | :--- |
| 设备号 | `alloc_chrdev_region`、`register_chrdev_region` | 动态/固定主次设备号并最终释放 |
| `cdev` | `cdev_init`、`cdev_add`、`cdev_del` | 把设备号关联到 `file_operations` |
| 设备类 | `class_create`、`class_destroy` | 给 udev 创建设备节点提供分类 |
| 设备对象 | `device_create`、`device_destroy` | 名称、父设备与属性 |
| 操作表 | `.open/.read/.write/.unlocked_ioctl/.release` | 实现用户请求与资源生命周期 |
| `miscdevice` | `misc_register`、`misc_deregister` | 单实例、简化设备号管理的场景 |

```c
static const struct file_operations demo_fops = {
        .owner          = THIS_MODULE,
        .open           = demo_open,
        .read           = demo_read,
        .write          = demo_write,
        .unlocked_ioctl = demo_ioctl,
        .release        = demo_release,
};

static int __init demo_init(void)
{
        int ret;

        ret = alloc_chrdev_region(&demo_devt, 0, 1, "demo_char");
        if (ret)
                return ret;
        cdev_init(&demo_cdev, &demo_fops);
        ret = cdev_add(&demo_cdev, demo_devt, 1);
        if (ret)
                goto err_region;
        return 0;

err_region:
        unregister_chrdev_region(demo_devt, 1);
        return ret;
}
```


真实驱动应在 `probe` 内保存每设备私有结构，不把多个实例共享到同一个全局变量。`open` 获取引用，`release` 逆序释放；移除模块时必须确保没有新打开与新请求，可使用锁、原子计数、`completion` 或框架注销顺序。`copy_to_user/copy_from_user` 必须检查返回长度与错误码。

- 用户态通过 `/dev/name` 访问时，节点权限由设备管理器与 SELinux/权限策略决定，不能随手 `chmod 777`。 Uevent、sysfs 与 ioctl 的命名和返回码要稳定、文档化。 先用 QEMU 验证重复 open、并发 read/write、卸载时仍有句柄等路径，再把这些资源接入标准子系统。

### 第 8 课 `【核心必学】` 安全数据交互与异步 I/O：copy、ioctl、mmap、poll、epoll、fasync

用户态指针来自不可信边界，内核不能直接解引用。`copy_from_user` 与 `copy_to_user` 会返回未完成字节数，必须和请求长度比较；指针可能无效、进程可能被信号打断，内核还要检查长度溢出、对象范围与并发变化。`ioctl` 的 `cmd`、参数结构体和版本要明确，不能把未知命令当内部特权操作。

| 接口 | 适用场景 | 必查安全点 |
| :--- | :--- | :--- |
| `copy_to_user` / `copy_from_user` | 普通缓冲区拷贝 | 返回未拷贝字节数，失败返回 `-EFAULT` |
| `unlocked_ioctl` | 控制、状态查询、模式设置 | `_IOC_TYPE/NR/SIZE` 与兼容结构 |
| `mmap` | 大缓冲共享、DMA/图形帧 | 只映射允许页、范围、cache 与释放生命周期 |
| `poll` / `epoll` | 等待可读可写或事件 | 正确 `poll_wait` 与事件掩码、可取消 |
| `fasync` | 异步信号通知 | 锁保护 `fasync_struct`，关闭时清理 |

```c
if (len > buffer_size)
        return -EINVAL;
if (copy_from_user(buffer, user_arg, len))
        return -EFAULT;
```


- `poll` 把驱动等待队列挂到 `poll_table`，返回 `EPOLLIN/EPOLLOUT/EPOLLERR` 等掩码；上层可经 `epoll` 同时监听多个 fd。 等待队列不等于自动保证数据安全：唤醒后要在锁下重新检查条件，处理虚假唤醒与 `-ERESTARTSYS`。
- `fasync` 适合少量进程异步通知，不应在中断中执行复杂工作或无限制分配。

`mmap` 要把物理页或 DMA-BUF 与 VMA 生命周期绑定，设置合适的 `vm_ops`；进程退出、设备移除和缓冲回收必须协调。映射用户态可写区域时还要考虑 cache 一致性、权限与 TOCTOU。先用 QEMU 测试零长度、超大长度、负偏移、非法用户指针与并发关闭，安全边界比功能更早验收。

### 第 9 课 `【核心必学】` 内核内存分配选型：kmalloc、vmalloc、dma_alloc_coherent

- 内核分配方法性能与约束不同。 `kmalloc`/`kzalloc` 适合较小、物理连续的对象；`vmalloc` 适合较大、只要求虚拟地址连续的区域，访问可能经过更多页表且不能在原子上下文使用；`devm_kzalloc` 把生命周期绑定到设备；DMA 则需要显式的设备可访问地址、cache 属性和 IOMMU 约束。

| API | 连续性 | 上下文与用途 | 释放 |
| :--- | :--- | :--- | :--- |
| `kmalloc` / `kzalloc` | 物理连续 | 可睡眠上下文、小到中等对象 | `kfree` |
| `devm_kzalloc` | 物理连续 | probe 中设备私有数据，自动回收 | 设备解除绑定时由 devres 释放 |
| `vmalloc` | 虚拟连续 | 大块非 DMA 缓冲，可能睡眠 | `vfree` |
| `dma_alloc_coherent` | 设备 DMA 可见 | 共享 DMA 缓冲与总线地址 | `dma_free_coherent` |
| page allocator / `kvmalloc` | 依策略 | 页级或自适应大小 | 对应 free/kvfree |

`GFP_KERNEL` 可以睡眠，适合进程上下文和设备 probe；`GFP_ATOMIC` 不睡眠但更可能失败，只用于已确认的原子上下文；组合 `__GFP_NOWARN` 等标志要非常谨慎，不能有消灭日志的倾向。中断里不能调用 `vmalloc`、普通 `kmalloc(GFP_KERNEL)` 或等待内存回收。

- DMA 内存不是“把 kmalloc 的指针交给硬件”那么简单。 映射散列表、cache 维护、IOMMU/SMMU 与 DMA API 必须匹配，不能混用物理地址、内核虚拟地址与 DMA 地址。
- 设备移除后继续访问缓冲会触发 IOMMU fault 或 use-after-free；探测先用小缓冲和自研虚拟设备确认生命周期，再接触真实相机/显示等高带宽链路。

### 第 10 课 `【核心必学】` 内核并发与同步终极对照：从 atomic 到 RCU、completion
**一句话：选择同步原语先看上下文、临界区是否能睡眠、读写比例与是否需要等待。**

- `spin_lock_irqsave` 关本地中断并抢自旋锁，临界区必须短且不可睡眠；`mutex_lock` 可睡眠，适合进程上下文长时间互斥；`rwlock` 支持共享读/独占写，但写者可能饥饿且不适合长临界区；`atomic_t` 只保护单个整数的原子操作，不自动保护多个相关字段。

| 机制 | 能否睡眠 | 上下文与场景 | 常见误区 |
| :--- | :---: | :--- | :--- |
| `atomic_t` | 否 | 计数、状态位、简单无锁更新 | 以为保护两个字段的整体一致性 |
| `spin_lock_irqsave` | 否 | 进程与硬中断共享的短临界区 | 在锁内 copy_to_user、分配或调用睡眠 API |
| `mutex_lock` | 是 | probe、ioctl、文件操作串行化 | 硬中断/softirq 中使用 |
| `rwlock` | 否 | 多读少写、不能睡眠的场景 | 读锁长时间持有阻塞写者 |
| `RCU` | 读侧不等同通用睡眠 | 读多写少、指针替换与宽限期回收 | 删除节点后立即 `kfree`，忽视 grace period |
| `completion` | 可等待 | 等待一次事件完成 | 多事件计数或竞争状态处理错误 |
| `wait_queue` | 可等待 | 可取消、条件重复检查的阻塞等待 | 忘记循环判断条件与唤醒丢失 |

- `completion` 适合同步“某个操作已经结束”，`wait_queue` 更适合可读数、可写空间等状态等待。 RCU 读侧用 `rcu_read_lock/rcu_read_unlock`，写者替换指针后等待 `synchronize_rcu()` 再释放旧对象，或使用引用计数与合适 API。 `kfree_rcu` 也需理解回调时机。

锁顺序、持锁期间的调用与注销路径比 API 名称更重要。先用 lockdep 建最小多线程测试：证明不持锁时检查、更新与唤醒都一致，反向锁顺序会报可能死锁，中断注入与进程 ioctl 同时存在时不出现 `scheduling while atomic`。这些测试只放在 QEMU 或受控开发板。
### 第 11 课 `【核心必学】` 硬件中断 IRQ：request_irq、顶半部与 tasklet、workqueue
**一句话：request_irq、顶半部与 tasklet、workqueue。**

- 硬件中断在原子上下文执行，目标是快速确认设备、清除或禁止中断源、保存最小状态并唤醒底半部。 长时间处理、睡眠、互斥锁、DMA 回收与 copy 用户数据都不适合放在硬中断。
- 传统顶/底半部模型可用 `tasklet`、workqueue 或 threaded IRQ；现代新驱动通常优先 threaded IRQ，因为线程上下文语义清楚、可用互斥锁，也便于按实时性调线程优先级。

| 方式 | 上下文 | 适合场景 | 注意点 |
| :--- | :--- | :--- | :--- |
| 硬中断 handler | 原子上下文 | 取状态、清 IRQ、记时间戳 | 快进快出，不能睡眠 |
| `tasklet` | softirq | 短小、不可睡眠的延迟工作 | 不适合现代长任务，不能调用 mutex |
| workqueue | 进程上下文 | 可睡眠、可取消的异步工作 | 管理 pending、取消与设备移除 |
| Threaded IRQ | 内核线程 | 需要 I2C/SPI 读寄存器、互斥与唤醒 | 顶半部只做最小确认，明确 IRQF_ONESHOT 条件 |

- `request_irq` 需要核对 IRQ 号、flags、shared 共享条件与释放。 `devm_request_threaded_irq` 能简化 probe 错误路径，但 remove/关闭仍要处理并发中断与工作项。
- 设备关闭时必须屏蔽 IRQ、同步线程和工作队列，再释放可能被中断访问的资源；仅 `free_irq` 不保证尚未排队的工作已经结束。

```c
static irqreturn_t demo_thread_fn(int irq, void *data)
{
        struct demo_device *d = data;
        u32 status;

        status = demo_read_status(d);
        if (status & DEMO_IRQ_DATA)
                wake_up_interruptible(&d->waitq);
        return IRQ_HANDLED;
}
```

先用 QEMU 的可注入中断或虚拟设备验证：中断风暴被限流、关闭时不会唤醒已释放队列、remove 后不再访问设备寄存器。上下文是否允许睡眠是最先需要检查的约束，不能依赖“测试时没崩”。
### 第 12 课 `【核心必学】` 互动实验室：上下文锁合规与 DTS Probe 诊断
**一句话：互动实验室：上下文锁合规与 DTS Probe 诊断。**

本课的离线工具把两个最容易混淆的问题变成可重复推演：某操作能否在指定上下文执行，以及 platform 设备的 `probe()` 为什么没有运行或设备没有正常工作。工具不连接真实硬件、不发送内核命令，只用于学习规则与准备排查顺序。

<!-- WIDGET:kernel_driver_lab -->

- 第一个标签页选择上下文与操作，例如进程上下文执行 `kmalloc(GFP_KERNEL)`、硬中断执行 `mutex_lock`、softirq 使用 `msleep`、workqueue 调用 `copy_from_user` 或 RCU 读取。 工具给出“可做/需改设计/必然错误”的判断、典型症状与替代方案。
- 真实驱动还需结合目标内核版本、配置与锁持有状态确认。

- 第二个标签页选择 `status="okay"`、`compatible` 匹配、pinctrl 引脚冲突、regulator 供电、clock 使能、`CONFIG_xxx=y/m` 与 `avc: denied` 等条件，模拟 probe 停在何处，并提示 `/sys/bus/platform/devices`、`dmesg`、`i2cdetect` 与设备树信息等下一步命令。
- 工具不会替代原理图、示波器和官方文档。

验收时应能用工具解释三种现象：为什么硬中断里不能获取 mutex；为什么 compatible 完全相同也未必 probe；为什么 `avc: denied` 说明内核/用户态访问被 SELinux 策略拒绝。所有实验设备仍是 QEMU 或个人开发板，严禁把工具判断直接用于生产内核热加载。
### 第 13 课 `【核心必学】` 设备树 DTS/DTSI、dtc、of_* 与 platform_driver
**一句话：设备树 DTS/DTSI、dtc、of_ 与 platform_driver。**

- 设备树把板级拓扑、地址、中断、时钟与引脚等不可自动枚举信息交给内核，驱动则实现通用行为。 DTS 源文件经 `dtc` 编译为 DTB，U-Boot 或启动加载器选择正确 DTB 并传给内核。
- `compatible` 是驱动匹配的核心线索，但只有在节点 `status = "okay"`、驱动已编译并注册、依赖资源可得时才可能成功 probe。

```dts
demo_sensor: sensor@48 {
        compatible = "example,demo-sensor-v1";
        reg = <0x48>;
        interrupts-extended = <&gpio0 12 IRQ_TYPE_EDGE_FALLING>;
        interrupt-parent = <&gpio0>;
        clocks = <&cru CLK_I2C_DEMO>;
        vdd-supply = <&vcc_3v3>;
        pinctrl-names = "default";
        pinctrl-0 = <&i2c_demo_pins>;
        status = "okay";
};
```

- `platform_driver` 通过 `.driver.of_match_table` 匹配节点，`probe(struct platform_device *pdev)` 中获得 `pdev->dev`，再用 `of_property_read_*` 或遍历子节点读取参数。
- 资源获取失败要返回真实错误码，例如 `-EPROBE_DEFER` 表示依赖的时钟/regulator 尚未就绪，内核可在后续重试；把所有失败都返回 `-ENODEV` 会丢失重试机会。

```c
static const struct of_device_id demo_of_match[] = {
        { .compatible = "example,demo-sensor-v1" },
        { }
};
MODULE_DEVICE_TABLE(of, demo_of_match);

static struct platform_driver demo_driver = {
        .probe = demo_probe,
        .remove = demo_remove,
        .driver = {
                .name = "demo-platform-sensor",
                .of_match_table = demo_of_match,
        },
};
```

- 排查时先确认正确 DTB 真被启动，再看 `/sys/firmware/devicetree/base`、`/sys/bus/platform/devices`、驱动绑定状态与 `dmesg`。 不要仅因为“改了 DTS 文件”就认为板子用了新 DTB；镜像分区、FIT、U-Boot 环境和设备树覆盖都可能导致加载旧版本。
### 第 14 课 `【核心必学】` Pinctrl、gpiod、CCF 时钟、Regulator 与 reset_control
**一句话：Pinctrl、gpiod、CCF 时钟、Regulator 与。**

- 外设 probe 前需要引脚复用、供电、时钟与复位就绪。
- Pinctrl 把 SoC 引脚切换到 I2C/SPI/UART 功能并设置上下拉与驱动强度；GPIO descriptor API 用 `gpiod_get`/`gpiod_set_value_cansleep` 等避免旧全局 GPIO 号的冲突；Common Clock Framework（`CCF`）管理时钟树，驱动用 `clk_prepare_enable` 与匹配的 disable；Regulator 框架确保电压域开启；`reset_control` 控制硬件复位时序。

| 资源 | 常见获取方式 | 失败后的行为 |
| :--- | :--- | :--- |
| Pinctrl | 设备树 `pinctrl-0` 与默认状态 | 引脚被其他设备复用，通信无响应或总线冲突 |
| GPIO | `devm_gpiod_get_optional` | 方向/初始值错误，或使用已冲突的全局号 |
| Clock | `devm_clk_get`、`clk_prepare_enable` | `-EPROBE_DEFER`、寄存器访问挂起或总线超时 |
| Regulator | `devm_regulator_get`、`regulator_enable` | 外设不上电，I2C/SPI 可能 NACK 或信号异常 |
| Reset | `devm_reset_control_get`、`reset_control_deassert` | 芯片仍在复位，寄存器读回固定值或 probe 超时 |

```c
ret = devm_clk_get(dev, "core");
if (IS_ERR(clk))
        return dev_err_probe(dev, PTR_ERR(clk), "get clock\n");
ret = clk_prepare_enable(clk);
if (ret)
        return ret;
```

- 资源释放应按相反顺序，优先使用 `devm_*` 并在 remove 时处理异步 IRQ 与工作。 若 probe 返回 `-EPROBE_DEFER`，日志应说明缺哪项依赖；不要手工在 late init 强行注册绕过时钟/电源顺序。
- QEMU 可用 DT 与简单虚拟 GPIO/时钟验证语义，真实频率、电压与上升时间仍以个人开发板、示波器和原理图为准。
## 阶段三：进阶——常用总线、传感器与板级子系统（第 15–22 课）

### 第 15 课 `【核心必学】` I2C 驱动实战：i2c_client、i2c_transfer 与传感器排障
**一句话：I2C 是引脚少、速度中等、适合传感器与 PMIC 的两线总线。**

- 驱动会收到 `i2c_client`，通过 `i2c_transfer`、`i2c_smbus_*` 或 regmap 访问寄存器；地址、从机寄存器宽度、字节序、重复起始与时钟频率必须从数据手册核对。

- I2C 控制器可能在传输期间睡眠，不能在硬中断直接访问，也不能把总线锁在长时间循环里。

| 环节 | 要确认什么 | 常见错误 |
| :--- | :--- | :--- |
| 设备树 | bus、地址、compatible、supply、interrupt | 地址八位/七位混用，节点 status 关闭 |
| 电气 | 3.3V/1.8V、上拉、时钟、复位 | 用错电压域、上拉缺失或引脚复用冲突 |
| 传输 | `i2c_transfer` 返回消息数、错误码、超时 | 忽略部分传输失败或重复释放 `i2c_msg` 缓冲 |
| 并发 | 多调用者针对同一设备的状态与寄存器顺序 | 一次写配置被另一个线程的交错事务打断 |
| 诊断 | `i2cdetect` 只在确认无副作用时扫描；读 `dmesg` | 对已有内核驱动占用的地址盲扫，误判 NACK 为地址问题 |

```c
static int demo_read_reg(struct i2c_client *client, u8 reg, u8 *value)
{
        struct i2c_msg msgs[2] = {
                { .addr = client->addr, .flags = 0,
                  .len = 1, .buf = &reg },
                { .addr = client->addr, .flags = I2C_M_RD,
                  .len = 1, .buf = value },
        };
        int ret = i2c_transfer(client->adapter, msgs, 2);

        return ret == ARRAY_SIZE(msgs) ? 0 : (ret < 0 ? ret : -EIO);
}
```

- 读多字节时要确认设备是否自动递增寄存器地址，写入配置后是否需要固定延时。 带电源和 GPIO 的设备应先让 regulator/gpiod 就绪，若芯片还在内部复位，任何读寄存器都会失败。 `i2c_transfer` 成功只说明控制器完成事务处理，仍需检查返回值；实际是否 ACK、信号是否完整要用逻辑分析仪与示波器核验。
### 第 16 课 `【核心必学】` SPI 驱动实战：spi_device、spi_sync 与 regmap
**一句话：SPI 驱动实战：spi_device、spi_sync 与 regmap。**

- SPI 使用时钟、MOSI、MISO 和片选，通常比 I2C 快但寄存器协议没有统一寻址。 `spi_device` 描述从机，控制器驱动完成传输；设备驱动用 `spi_sync`/`spi_write_then_read` 等接口访问，并通过 mode、max frequency、片选极性核对数据手册。
- 高吞吐场景可使用异步传输、DMA 或专用协议驱动，但必须处理完成回调、取消与设备移除。

| 要素 | 设备树属性或 API | 排查重点 |
| :--- | :--- | :--- |
| 时钟与模式 | `spi-max-frequency`、CPOL/CPHA | 采样边沿不对，读回全 0 或移位 |
| 片选 | `reg` 或 GPIO chip select | 极性错误、同总线地址冲突 |
| 数据宽度 | bits per word、字节序 | 8/16 位转换或大端顺序错误 |
| 传输 | `spi_sync`、`spi_message` | 忘记加锁导致多消息交错 |
| 寄存器 | `regmap`、`regmap_config` | 可读/可写寄存器表、volatile 与 cache 设置错误 |

```c
static int demo_spi_read(struct spi_device *spi, u8 reg, u8 *val)
{
        u8 tx[2] = { reg | 0x80, 0 };
        u8 rx[2] = { 0 };
        struct spi_transfer xfer = {
                .tx_buf = tx, .rx_buf = rx,
                .len = sizeof(tx), .speed_hz = 1000000,
        };
        struct spi_message msg;
        int ret;

        spi_message_init(&msg);
        spi_message_add_tail(&xfer, &msg);
        ret = spi_sync(spi, &msg);
        if (!ret)
                *val = rx[1];
        return ret;
}
```

- `regmap` 适合有大量寄存器且顺序访问的器件：配置寄存器位宽、值位宽、可读/可写范围、最大寄存器、volatile 寄存器与缓存策略，再由 regmap 负责 I2C/SPI 传输。 不要把易变状态错误缓存，也不要让寄存器表与数据手册不一致。 调试时降速、抓四路波形、检查片选是否在消息间正确拉高，再逐步提高频率。
### 第 17 课 `【核心必学】` UART（双线异步串口通信）、TTY、serdev 与 IIO 传感器框架
**一句话：UART 驱动可以分为控制器驱动和外围协议驱动。**

- 控制器的字节流通过 `TTY` 层成为 `/dev/tty*`；若外设固定挂在某个 UART 上并遵循协议（如 GPS、蓝牙或传感器），设备树可用 `serdev` 描述，让设备驱动直接管理串口收发，避免用户态抢走控制字节。

- 选择 `/dev/tty` 还是 serdev 取决于是否已有专用内核子系统与并发协议需求。

```dts
&uart3 {
        status = "okay";
        demo_sensor_uart: sensor {
                compatible = "example,uart-sensor";
                current-speed = <115200>;
        };
};
```

`serdev` 驱动在 probe 注册设备，按协议解析 framing、校验与超时；关闭时必须取消接收/写回调和定时器，避免回调访问已释放结构。TTY 的 termios、流控、break、超时与 tty_port 生命周期复杂，不要为了一个传感器协议自己重写整个串口栈。

- `IIO` 是传感器与转换器常用子系统，能统一暴露原始值、比例、采样频率、触发和缓冲。 `iio_info` 描述通道，`iio_triggered_buffer` 支持数据流；用户态通过 `/sys/bus/iio/devices` 或 IIO 字符设备读取。
- 驱动要正确映射通道的 `scan_index`、endianness、timestamp 与缩放信息，不能在无效时伪造数值。 用 `iio_info`、设备树与示波器确认通信，再用标准工具读取属性。

- 带缓冲的 IIO 驱动还要区分采样触发、数据入队与用户读取三个时刻。 trigger 到达后，线程化处理读取硬件，按 scan layout 填入缓冲并推送 watermark；队列满时按框架策略处理，不能在中断中无限等待。 remove 或关闭缓冲前先禁用触发源、停止采样并唤醒等待者，保证没有回调引用已释放队列。
- 测试时分别验证单次原始值、连续采样时间戳、丢样统计与 suspend 恢复，不能只看到 sysfs 有一个数字就宣布成功。
### 第 18 课 `【核心必学】` Input 输入子系统：input_dev、evdev 与触摸屏
**一句话：Input 输入子系统：input_dev、evdev 与触摸屏。**

- 键盘、按键、鼠标、遥控器与触摸屏通过 Input 子系统向 Android、Wayland 或普通 Linux 报告事件。
- 驱动分配 `input_dev`，声明支持的事件类型和键位，使用 `input_report_key`、`input_report_abs`、`input_sync` 报告；上层通过 `evdev` 读取统一事件，不需要为每个硬件发明新 ioctl。

| 事件类型 | 常见 API | 关键约定 |
| :--- | :--- | :--- |
| 按键 | `input_report_key` | `INPUT_PROP_BUTTONPAD`、重复策略与键码 |
| 绝对坐标 | `input_set_abs_params`、`input_report_abs` | X/Y 最大最小值、分辨率与 fuzz |
| 多点触控 | `input_mt_*` | slot 生命周期、SYN_MT_REPORT/input_sync |
| 同步 | `input_sync` | 一次完整帧结束后上报 |

```c
input_set_capability(input, EV_KEY, KEY_POWER);
input_set_abs_params(input, ABS_X, 0, TOUCH_XMAX, 0, 0);
input_report_abs(input, ABS_X, x);
input_report_abs(input, ABS_Y, y);
input_report_key(input, BTN_TOUCH, down);
input_sync(input);
```

- 触摸屏需处理按下、抬起、多指 slot、坐标范围和重复帧，错误 slot 会造成“粘手指”或触点跳变。 设备树中的 `compatible`、中断 GPIO、regulator 与复位要与硬件一致。 QEMU/开发板上用 `getevent -lt` 观察原始事件，若只有第一帧再补帧完整性检查，而不是在上层偷偷过滤。
### 第 19 课 `【核心必学】` PWM（脉宽调制调速/调压）、LED、power_supply、fuel gauge 与 Thermal
**一句话：PWM（脉宽调制调速/调压）、LED、power_supply、fuel。**

- 板级子系统把常见电源与外设能力标准化。 PWM/背光/LED 负责亮度与状态；`power_supply` 汇总 charger、battery 与 `fuel gauge` 电量计状态；Thermal 框架让传感器温度、温控 trip point 与 cooling device 协作。
- 驱动职责是准确上报与响应事件，不是把异常电量或过温值改得“看起来正常”。

| 子系统 | 常见对象 | 关键属性与风险 |
| :--- | :--- | :--- |
| PWM / Backlight | PWM channel、backlight device | 极性与频率、关闭顺序、亮度范围 |
| LED | `led_classdev` | 名称、亮度、闪烁与默认触发策略 |
| `power_supply` | battery/charger/usb | 电压、电流、容量、健康、状态变化通知 |
| `fuel gauge` | 电量算法或库仑计 | 温度补偿、采样周期、校准与异常上报 |
| `Thermal` | thermal zone、trip、cooling | 阈值越界、冷却策略与防误关设备 |

- Thermal 驱动需要与硬件数据手册的阈值和采样频率匹配，读取失败不能上报一个任意“安全值”掩盖问题。 电量计驱动通常通过 I2C/SPI 周期读取寄存器，使用 delayed work 或框架轮询，注意 suspend/resume 与 `power_supply_changed`。
- QEMU 可用虚拟设备验证状态机，真实温升与电流只能在限压限流、有人看护的个人开发板验证。

- 电源与热管理的难点是跨驱动协调。 充电器、电量计和电池驱动可能分别注册 `power_supply`，上层通过属性匹配形成供电拓扑；每个驱动只能声明自己真实掌握的数据，缺失项以框架约定表示不可用。
- 温度越界时 Thermal core 决定降频或关断，驱动需要正确注册 trip 与 cooling 能力并处理更新失败，而不能自行把最高温锁死在阈值以下。

调试时记录每次采样、状态变化与调用来源，检查 suspend 后 delayed work 是否被错误冻结，以及 remove 时是否取消通知，避免向已释放的框架对象推送状态。
### 第 20 课 `【核心必学】` 存储与高速总线：MMC/eMMC、UFS 与 PCIe 全景
**一句话：存储与高速总线：MMC/eMMC、UFS 与 PCIe 全景。**

- eMMC 使用 MMC 子系统，UFS 使用 SCSI/UFS 协议栈，PCIe 则有自己的配置空间、枚举、BAR 与 MSI/MSI-X 中断。 三者复杂度不同：普通外设驱动通常复用平台控制器与标准块/总线框架，不应直接重写枚举算法。
- 理解由设备树交给内核的资源、控制器驱动与上层块设备之间的关系，才能定位“盘不在、链路没有、枚举失败还是上层 IO 错误”。

| 总线/存储 | 典型层级 | 先检查 |
| :--- | :--- | :--- |
| MMC/eMMC | host controller + MMC core + block | 供电、时钟、CMD/CLK/DAT、相位与 DTS |
| `UFS` | UFS host + SCSI + block | 供电时序、参考时钟、lane、PHY 配置与链路状态 |
| `PCIe` | host bridge/controller + PCI core + device driver | 复位、时钟、供电、BAR、链路训练与 MSI/MSI-X |

- PCIe 控制器通常通过设备树描述 ranges、interrupt-map、复位 GPIO 与 PHY；设备驱动在 `probe` 映射 BAR，启用设备，申请 MSI 并注册字符/网络/媒体设备。 BAR 地址必须经内核映射 API 使用，不能把总线地址当 CPU 可解引用指针。
- 大型 DMA 与 IOMMU 映射在第 23 课继续。

- `UFS` bring-up 先确认 regulator 与参考时钟严格按数据手册时序上电，再释放 reset、等待 PHY 锁定并读取链路状态。 如果控制器能看到但 SCSI 扫描不到设备，要区分 lane 配置、设备供电、固件加载与超时；如果块设备出现但 IO 报错，再检查队列、DMA 与电源模式切换。
- PCIe 枚举先看根端口链路是否 training、配置空间能否读取，再看 BAR 映射和 MSI 是否生效。 不要绕过内核 PCI/UFS 核心自行猜测设备，否则会破坏电源管理与资源互斥。

量产排查要保留启动早期 controller 日志、链路训练状态、供电时序和芯片复位波形。不要在不确认 `suppress-boot`/`ASPM`/lane 映射前盲改大量参数。对 eMMC/UFS，分区与固件操作只在可恢复开发板进行，禁止对生产数据介质试验。
### 第 21 课 `【核心必学】` USB Gadget、FunctionFS、Type-C PD 与 CAN / SocketCAN
**一句话：USB Gadget、FunctionFS、Type。**

- USB `Gadget` 让 SoC 作为 USB 设备连接主机，UDC 提供设备控制器，Gadget function 组合存储、网络、串口或自定义端点。 `FunctionFS` 允许用户态通过标准文件接口实现自定义 USB function，同时仍要处理描述符、端点、枚举与断开恢复。
- `Type-C` PD/角色切换涉及 TCPM、PD controller 与供电协议，驱动应与系统策略配合，不能仅靠一个 GPIO 强行“切角色”。

| 主题 | 关键概念 | 安全边界 |
| :--- | :--- | :--- |
| USB Gadget | UDC、configfs、function、复合设备 | 端点 buffer 与断开/重连生命周期 |
| FunctionFS | descriptors、ep0、endpoint 文件 | 用户态服务异常时内核清理 |
| Type-C PD | 数据/供电角色、协商、过流保护 | 供电策略由合规硬件与系统服务控制 |
| `CAN` / `SocketCAN` | netdevice、队列、错误帧与过滤 | 只在隔离 `vcan` 或个人实验台验证 |
| 车载网络 | CAN FD、网关、诊断与安全域 | 严禁向真实道路车辆安全网关注入报文 |

```bash
# 只在隔离 Linux/QEMU 或完全断开的个人实验环境创建虚拟 CAN 接口
sudo modprobe vcan
sudo ip link add dev vcan0 type vcan
sudo ip link set dev vcan0 up
ip -details link show vcan0
# 只查看隔离接口流量；不要连接真实车辆或生产网络
candump vcan0
```

- SocketCAN 驱动把收发帧交给内核网络栈与 can-dev 核心，错误计数、bus-off、恢复与收发锁必须正确。 学习阶段只用 `vcan` 或断开总线的 CAN 收发器实验板，不提供任何实车网关、安全控制器或道路车辆的注入步骤。 Type-C 与 CAN 都涉及功能安全，不能因为引脚电平看似正确就忽略保护与规范。
### 第 22 课 `【核心必学】` 网络设备驱动：MDIO、PHY、net_device、NAPI 与 sk_buff
**一句话：MDIO、PHY、net_device、NAPI 与 sk_buff。**

- 以太网/车载以太网 PHY 通常通过 `MDIO` 管理寄存器，MAC 驱动注册 `net_device`，通过 NAPI 在中断与轮询之间取包，再以 `sk_buff` 交给网络栈。
- 中断只通知“有待处理事件”，NAPI poll 有预算地收包并重新调度；驱动必须正确管理 RX/TX ring、DMA 映射、watchdog、carrier 与统计。

| 对象 | 作用 | 错误后果 |
| :--- | :--- | :--- |
| `MDIO` / `PHY` | 读 PHY ID、链路状态、协商与寄存器 | 链路不 up，误报 1G/100M |
| `net_device` | 注册网络接口、ops、能力与队列 | 接口不存在、统计异常、MTU/feature 错误 |
| `NAPI` | 中断后按预算轮询收包 | 中断风暴、丢包、调度预算失控 |
| `sk_buff` | 网络包元数据与数据引用 | 泄漏、越界、错误 ownership |
| DMA ring | 设备与内存共享描述符/缓冲 | cache 不一致、重复回收、UAF |

先验证 `ethtool -S` 统计、`ip link` 状态与中断计数，再分析 NAPI 预算和 ring。`sk_buff` 分配要检查返回值，传给上层后不能再释放或改写；DMA 映射长度与方向要与硬件描述符一致。QEMU 的网络设备或虚拟 PHY 可验证大部分状态机，真实信号完整性仍需个人开发板和仪器。

- 收发路径必须明确缓冲 ownership。 RX 阶段设备 DMA 写入的 slot 在完成信息到达前不能被 CPU 重用；NAPI 获得 budget 后逐个确认描述符，映射或同步数据，构造 `sk_buff` 并交给协议栈，最后才把 slot 归还硬件。
- TX reclaim 要在确认设备已完成 DMA 后才能解除映射与释放对象，遇到 queue stop、link down 或 remove 时还要唤醒等待者并清理残留请求。

统计 counters 应与驱动状态一致，carrier 只在真实链路建立后开启；通过注入丢包、超时与重复中断验证不会重复访问同一缓冲。
## 阶段四：深入——多媒体、DMA、HAL、安全与内核排障（第 23–32 课）

### 第 23 课 `【进阶精通】` DMA 引擎、scatterlist、DMA-BUF 与 IOMMU/SMMU
**一句话：高带宽外设常需要让设备直接读写内存。**

- `dma_alloc_coherent` 提供 CPU 与设备一致的 DMA 映射；流式映射用 `dma_map_single`/`dma_map_sg` 配合 `scatterlist` 描述不连续物理页；DMA-BUF 则让多个设备与用户态共享缓冲。

- `IOMMU`/`SMMU` 把设备可见地址转换到物理内存并施加权限，既能支持不连续映射，也能限制错误设备访问。

```c
ret = dma_map_sg(dev, sgt->sgl, sgt->nents, DMA_FROM_DEVICE);
if (!ret) { /* handle mapping failure */ }
/* 将返回的 DMA segments 写入设备描述符 */
dma_unmap_sg(dev, sgt->sgl, sgt->nents, DMA_FROM_DEVICE);
```

| 概念 | 解决的问题 | 关键约束 |
| :--- | :--- | :--- |
| `scatterlist` | 物理不连续页组成一次 DMA | 方向、映射数量、同步与解除映射 |
| DMA-BUF | 跨设备/进程共享缓冲 | exporter/importer 契约、引用计数、cache 同步 |
| IOMMU / `SMMU` | 设备虚拟地址转换与隔离 | 页表、domain、fault 记录与 StreamID |
| cache maintenance | CPU 与设备视角一致 | map/unmap 方向、非一致性设备与屏障 |

- DMA-BUF 不是普通指针传递，attach、map、begin/end_cpu_access 与 release 必须按框架执行；缓冲在显示、相机、编解码器间流转时，所有权和 fence 决定何时可以写。 SMMU fault 往往暴露错误的 IOVA、生命周期过期或设备越界，不要通过不断加大映射范围掩盖越界。

先在 QEMU 虚拟设备与 trace 中验证 scatter-gather 生命周期，再在个人开发板上用高带宽用例观察 cache 一致性。任何 DMA 缓冲在你释放后仍被硬件引用，都可能破坏无关内存；remove、suspend、进程退出与错误路径都要完整清理。
### 第 24 课 `【进阶精通】` 显示子系统：DRM/KMS、MIPI-DSI、eDP 与 HDMI
**一句话：显示子系统：DRM/KMS、MIPI-DSI、eDP 与 HDMI。**

- DRM/KMS 管理显示控制器、CRTC、plane、connector 与 encoder，用户态通过 atomic modeset 提交帧与显示状态。 面板驱动常接 MIPI-DSI，eDP/HDMI 还有各自链路、EDID、HPD 与音频能力。
- 点屏不是只发一个初始化序列，而是供电、复位、时钟、lane、面板时序、背光与连接器检测全部满足后才出图。

| 对象 | 责任 | 黑屏常见原因 |
| :--- | :--- | :--- |
| DRM/KMS | atomic commit、plane 合成与模式设置 | 状态冲突、格式不支持、plane 未启用 |
| MIPI-DSI | 命令/视频模式、lane、时序 | lane/clock 配置错、时序与屏参不符 |
| eDP / HDMI | link training、EDID、HPD | HPD 未触发、训练失败、转接器问题 |
| Backlight | PWM 亮度与供电 | 图像存在但背光未开 |

驱动错误必须回滚未完成的 modeset，正确处理连接器热插拔与 suspend。调试时保存完整启动 DRM 日志、连接器状态与模式表，必要时在个人开发板测电源、背光 EN、PWM 与 DSI 时钟。不要无依据地修改通用 KMS core；优先核对面板数据手册与板级 DTS。

QEMU 的 `virtio-gpu` 或简单虚拟显示可验证 DRM 框架流程，但不能替代真实 DSI 信号。显示异常还应确认系统是否选择了正确 DTB、panel compatible 是否匹配、pinctrl 与 regulator 是否成功、时钟频率是否在面板允许范围。

- atomic commit 时先验证所有 plane、format、connector 状态组合是否合法，再把修改提交给硬件；任何一步失败都要恢复旧状态，不能留下只切换了一半的时钟或电源。
- 连接器 detect 与 HPD 可能在任意时刻发生，需要锁、pending 状态和去抖；remove 时注销 connector、清理工作并停止扫描。

测试应覆盖无显示器启动、热插拔、分辨率切换、suspend/resume 和进程异常退出，并同时查看 KMS 状态与示波器上的 lane/背光时序。
### 第 25 课 `【进阶精通】` 音频子系统：ALSA、ASoC 与 DAPM 动态电源路径
**一句话：音频子系统：ALSA、ASoC 与 DAPM 动态电源路径。**

- ALSA 提供 PCM、control、DAPM 与声卡注册，ASoC 把 SoC 侧 Platform/CPU DAI、Codec 与板级 Machine 链接起来。
- Machine 驱动描述 DAI link、时钟、位宽、格式与路由；`DAPM` 根据使用中的 mixer/route 动态开关 codec 内部电源，避免听筒、扬声器或麦克风路径错误耗电或无声。

- 音频 bring-up 的顺序是供电、复位、MCLK/BCLK/LRCLK、Codec probe、DAI link、路由与 DAPM widget、PCM 格式/采样率。
- `tinymix`、`tinypcminfo`、`tinyplay`/`tinycap` 与 `dmesg` 可帮助定位是 DAPM 路由不对、时钟未开、I2S 格式不匹配还是 codec 寄存器未写。

调试路由时不要一次性打开所有 widget，而应沿着实际播放/录音路径逐项检查。多声卡、多 PCM 与 suspend 后的路由恢复要在个人板测试；热插拔耳机检测要 debounce，避免中断抖动造成状态来回切换。驱动日志可多，但寄存器 dump 不得包含用户录音内容或密钥。

- ASoC Machine 驱动要让时钟、Codec、CPU DAI 与板级连接一一对应；DAI link 的 format、rate 与 channel 约束必须与硬件能力一致。 `DAPM` route 不是装饰信息，它决定路径上的 mixer、电源和偏置何时开启，漏掉一条 route 常表现为录音全零或播放无输出。

排查时先检查声卡注册和 PCM 参数，再按 DAPM 状态逐节点核对，同时用时钟计数与寄存器读回证明 Codec 确实上电。停止 PCM 后要恢复低功耗状态，避免麦克风偏置或功放长期开启。
### 第 26 课 `【进阶精通】` V4L2、videobuf2、media controller 与 Camera ISP
**一句话：V4L2、videobuf2、media controller 与。**

- V4L2 是视频采集/输出子系统，`videobuf2` 管理 MMAP、USERPTR、DMABUF 等缓冲队列，`media controller` 描述传感器、CSI receiver、ISP、scaler 与 video node 的 pad/link 拓扑。
- 相机链路常见问题不是单个驱动崩溃，而是链路没有 enable、格式不匹配、buffer fence 不满足或 ISP 输出节点未配置。

| 层 | 设计责任 | 排障证据 |
| :--- | :--- | :--- |
| Sensor | I2C 寄存器、曝光/增益、CSI 输出 | sensor probe、时钟/复位、i2c 与 lane |
| MIPI-CSI/ISP | 物理 lane、像素格式、管线拓扑 | media link、format、CSI/ISP error |
| `videobuf2` | 缓冲申请、排队、状态转换 | queue state、DMA-BUF 引用与 fence |
| V4L2 nodes | 格式协商、streamon/off | `v4l2-ctl`、dmesg、timeout |

- 使用 `media controller` 拓扑图与 `v4l2-ctl` 读取连接、格式和队列状态，再逐步启动 sensor、CSI、ISP 与输出节点。 驱动必须保证 stop/remove 时停止硬件并回收缓冲，失败后不留半启动状态。
- 高分辨率与高帧率会放大 DMA/cache 问题，先在个人开发板低分辨率验证，再逐步增加负载和监控 SMMU fault。

- `videobuf2` 队列中的每个 buffer 都有明确状态，驱动不能在用户仍持有或硬件仍写入时提前归还。 start streaming 要按 pipeline 顺序启用各节点并确认每一步成功；任何节点失败都按逆序关闭，同时取消已排队的 buffer。
- 帧完成时记录 sequence、timestamp 与错误标志，丢帧和超时要可统计，不能用旧帧冒充新帧。

关闭相机后检查 DMA-BUF 引用、fence 与 IRQ 是否全部释放，并在低内存和客户端突然退出时重复验证。
### 第 27 课 `【进阶精通】` 从 /dev 到 AIDL HAL：VINTF、SELinux、CTS 与 VTS
**一句话：VINTF、SELinux、CTS 与 VTS。**

- 普通 Linux 应用可能直接访问 `/dev`，Android 则强调稳定 HAL 接口与权限隔离。 Vendor 驱动通过 AIDL HAL 暴露给 Framework/系统服务，HAL 由 init 启动并受 VINTF 清单/矩阵约束；SELinux 决定进程、设备节点、Binder 与属性访问。
- 看到 `avc: denied` 时不能直接把系统设为 permissive，更不能放宽 `neverallow` 规则，而要确认访问者、目标类型、class 与是否违反分区策略。

```text
// AIDL 接口结构示例，实际包名、方法签名和版本按项目设计
interface IDemoLed {
    boolean setBrightness(int level);
    int getBrightness();
}
```

```text
# 只在个人开发板审阅策略差异；不要直接复制到量产 neverallow
adb shell dmesg | grep 'avc: denied'
adb shell getenforce
adb shell dumpsys android.hardware.demo.IDemoLed/default
```

- HAL 服务要处理 binder death、多客户端并发、权限校验与资源重置；AIDL 返回类型和 callback 要有生命周期约束。 VINTF manifest 声明提供的接口，framework compatibility matrix 决定允许范围。
- `CTS` 检查 Android 兼容性，`VTS` 检查 vendor/HAL 与系统接口，两者都不能替代驱动自身的并发和故障注入测试。

- 策略变更应写最小 domain、type transition、binder call、device 与 sysfs 访问规则，并用 audit2allow 仅作分析参考，最终人工审阅。 不要为跑通一次测试关闭 SELinux、增加宽泛 `permissive` 域或删除 neverallow；量产合规依赖最小权限。
### 第 28 课 `【进阶精通】` sysfs、debugfs 与 procfs：调试界面与权限边界
**一句话：sysfs、debugfs 与 procfs：调试界面与权限边界。**

- 用户态与内核交互常用 sysfs、debugfs 与 `procfs`。 sysfs 表示设备、属性和稳定 ABI，适合少量状态与配置；debugfs 面向开发调试，默认权限应严格、不承诺长期稳定接口；procfs 适合进程/全局内核统计，但新驱动不应随意创造大量 proc 文件。
- 三者都不能绕过 copy、锁、输入校验与并发保护。

```c
static ssize_t demo_value_show(struct device *dev,
                               struct device_attribute *attr, char *buf)
{
        struct demo_device *d = dev_get_drvdata(dev);
        int value;

        mutex_lock(&d->lock);
        value = d->value;
        mutex_unlock(&d->lock);
        return sysfs_emit(buf, "%d\n", value);
}
```

`sysfs_emit` 负责安全格式化到 PAGE_SIZE 缓冲，读取时仍需锁保护数据；写属性要解析边界、避免 TOCTOU，并在设备移除时清理属性组。debugfs 文件权限、目录创建与递归删除要匹配生命周期，不能把敏感寄存器或用户数据永久暴露。

检查路径时应明确 ABI：sysfs 属性名变更可能破坏用户态；debugfs 可随内核变化，但也要避免滥用。工具可写 `/sys/class/...`、`/sys/kernel/debug/...`，但 Android 需同时考虑 SELinux 与厂商分区规则。先做最小只读观测，再开放受控写操作。

- 三种接口都要处理“文件仍打开但设备已 remove”的情况。 属性 show/store 从 device 取私有数据时必须有清晰的注销顺序：先让新访问不可达，再取消异步工作并同步，最后释放对象；单独的 kref 或框架生命周期不足以自动保护你自定义的锁与缓冲。
- 写接口还应在复制并解析完整输入后一次性更新状态，不能边解析边修改硬件。 验收时并发执行读写、unbind、进程被杀和 suspend，观察是否出现 UAF、死锁或返回半更新结果。
### 第 29 课 `【进阶精通】` 动态追踪：dynamic_debug、tracepoint、kprobe、eBPF 与 perf
**一句话：动态追踪：dynamic_debug、tracepoint、kprobe。**

- 驱动日志适合记录事件，但高吞吐路径不能无限打印。 dynamic_debug 可按文件/函数/模块动态开启 pr_debug；`tracepoint` 是内核定义的稳定追踪点；ftrace 能视图中断关闭、调度、函数与延迟；`kprobe` 可临时探测函数或返回点；`eBPF` 可在受限验证器与程序模型下聚合统计。
- `perf` 适合性能事件与采样分析。

```bash
# 以下只在实验虚拟机/个人开发板；按目标内核实际 debugfs 路径调整
echo 'module demo_driver +p' | sudo tee /sys/kernel/debug/dynamic_debug/control
ls /sys/kernel/debug/tracing/events
echo function_graph | sudo tee /sys/kernel/debug/tracing/current_tracer
```

追踪前先定义问题：是中断风暴、长时间关中断、调度延迟、锁等待还是 DMA 超时。先低开销记录事件，再逐步扩大字段。kprobe/eBPF 不应在生产直接打补丁式执行未知脚本；需要 load 权限、符号和内核配置，且事件回调不能阻塞或访问已释放对象。

Perfetto 可将 ftrace、进程、内存与系统服务时间轴对齐，定位驱动延迟是否传导到应用。追踪输出中可能包含路径、进程名与寄存器内容，应按敏感数据管理。任何动态追踪实验先确认目标系统允许，生产必须经变更审批和最小范围限制。

- 做性能实验先记录无观测时的基线，再逐项开启事件，比较中断次数、调度延迟、锁等待和吞吐变化。 若怀疑中断耦合，可用 ftrace irq 事件确认进入/退出与耗时，再结合频率和温度排除功耗降频；若怀疑锁竞争，启用 lockdep 与锁事件，不要仅凭采样火焰图猜锁。
- eBPF 程序要限制 map 大小、聚合频率与读取范围，并在目标内核验证器能接受后再运行。 所有追踪结果都与版本、配置、CPU 亲和性和负载脚本一起归档，否则不同轮次数字没有可比性。
### 第 30 课 `【进阶精通】` Oops、Kernel Panic、KASAN、KCSAN、lockdep 与 crash
**一句话：Oops、Kernel Panic、KASAN、KCSAN、lockdep。**

- 内核错误工具解决不同问题。 WARNING 表示检测到异常但系统可能继续；`WARN_ON` 常配合条件检查，`BUG_ON` 会让系统进入严重错误路径，现代代码应不要把可由用户触发的无效输入变成 BUG。 Oops 常由空指针、非法地址或越界触发；Kernel Panic 是系统无法安全继续。
- `KASAN` 检测越界/use-after-free，`KCSAN` 检测数据竞争，lockdep 检测锁顺序与上下文错误，`crash`/kdump 类工具保存转储供离线分析。

| 工具 | 检测目标 | 代价与场景 |
| :--- | :--- | :--- |
| `WARN_ON` / `BUG_ON` | 代码不变量 | 不应被不可信输入随意触发或频繁刷屏 |
| `KASAN` | 内存越界/释放后访问 | 运行成本高，调试内核与测试机 |
| `KCSAN` | 数据竞争 | 调度/时间开销，需专用调试内核 |
| `lockdep` | 锁顺序、IRQ 上下文错误 | 打开后跟踪所有锁，调试必开 |
| `crash` | Panic 转储离线分析 | 配置 kexec/kdump 与保留内存 |

```text
# 保存第一现场，不要只截最后一行
dmesg -wH
# 若实验内核启用 pstore/ramoops，重启后优先读取 persistent RAM
cat /sys/fs/pstore/console-ramoops-0
```

- KASAN 报错要沿 first bad access 与 call stack 找最先发生的错误，不要只修后续崩溃点。 KCSAN 报告提示竞态，但需结合锁和 memory ordering 判断。 lockdep 可能报告尚未真实触发的循环锁顺序，这是设计缺陷，不是“误报”。
- 崩溃转储要按版本和 ABI 保存未 strip 符号，且限制访问。

- 排障时先固定可复现程序与内核 hash，再判断错误属于访问、并发、资源还是硬件。
- KASAN 报告中的 access size、shadow 对应对象和 free stack 要一起读；KCSAN 要确认两个访问是否至少一个为普通写，以及同步是否被优化器或屏障遗漏；lockdep 要列出每条已持锁路径，寻找真实反向顺序。

修复后用同一负载回归，而不是换成更慢的时间延迟来“避开”。若只有一次随机崩溃，先加强 pstore 与串口抓取，保留现场后再尝试缩小变量。
### 第 31 课 `【进阶精通】` pstore/ramoops、kgdb、JTAG 与逻辑分析仪/示波器
**一句话：pstore/ramoops、kgdb、JTAG 与逻辑分析仪/示波器。**

- 日志在死机后可能消失。 `pstore` 可在重启后读取保存的 console、dmesg 或 panic 记录，`ramoops` 使用预留 RAM 作为后端；它们依赖内核配置、设备树 reserved-memory 与持久保留策略。 `kgdb` 允许通过串口/网络在断点暂停内核，但会停止系统，只适用于本地实验。
- `JTAG` 能查看 CPU 寄存器、内存和暂停指令，适合早期启动与无法打印的阶段。

- 硬件仪器提供软件看不到的事实。 `logic analyzer` 可确认 I2C 地址、ACK、SPI 模式、片选与 UART 波特率；`oscilloscope` 适合检查电源纹波、复位时序、时钟质量和信号边沿。 先用低带宽/低电压探头正确接地，不把逻辑分析仪当示波器测量模拟质量，也不要把探针短接到不确定电压。

| 仪器 | 能证明什么 | 不能替代什么 |
| :--- | :--- | :--- |
| 串口/UART | 启动日志与早期错误 | 高速总线时序与模拟质量 |
| `logic analyzer` | 数字协议与帧内容 | 电压完整性、上升时间和模拟噪声 |
| `oscilloscope` | 模拟波形、供电/时钟/复位 | 大量软件状态与持续采样 |
| `JTAG` / `kgdb` | CPU 暂停、寄存器、内存与断点 | 正常量产部署与无侵入观测 |

```bash
# QEMU/个人开发板上的只读配置检查；kgdb 具体入口依内核与串口配置
zcat /proc/config.gz 2>/dev/null | grep -E 'PSTORE|RAMOOPS|KGDB|KASAN' || true
ls -la /sys/fs/pstore 2>/dev/null || true
```

调查顺序通常是先保存串口与 pstore，再用 trace/符号定位软件，最后用逻辑分析仪/示波器验证硬件。不要在未确认目标目录前执行会停止 CPU 的 kgdb 或 JTAG 操作；这些工具只用于个人开发板。
### 第 32 课 `【进阶精通】` Rust for Linux：类型安全驱动与 bindgen 工具边界
**一句话：Rust for Linux：类型安全驱动与 bindgen 工具边界。**

- Rust for Linux 在特定内核分支和子系统提供 Rust 模块基础设施，利用所有权和 Send/Sync 约束减少缓冲区、锁与 RAII 错误。 它不是“重写整个内核”，也不是所有驱动子系统都已有稳定 Rust 抽象。
- 学习重点是理解 Rust 模块与 C 内核 ABI 的边界、FFI 类型布局、引用生命周期与 unsafe 审计。

- `bindgen` 是常见的 C 头文件到 Rust FFI 绑定生成工具名称；课程检索词 `bind_gen` 是非官方常见拼写，不能把它当标准工具名。 生成绑定只是声明 C 接口，不自动证明生命周期、锁规则或指针有效性，unsafe 块仍要人工审查。
- Rust 模块的 API、宏与目标内核版本高度相关，示例应以目标树文档为准。

| 方案 | 优势 | 仍需承担 |
| :--- | :--- | :--- |
| C 驱动 | 子系统成熟、资料多 | 手动管理所有权、错误清理与并发 |
| Rust for Linux | 类型系统和所有权减少部分内存错误 | unsafe/FFI、版本适配、驱动生态不足 |
| 用户态 Rust 服务 | 内存安全与开发效率高 | 上下文切换、访问硬件需内核接口或 UIO/VFIO |

- Rust 驱动仍必须遵守内核上下文规则：不能在原子上下文睡眠，DMA 缓冲生命周期必须与硬件一致，不能因为使用 Rust 就跳过 KASAN、lockdep 与硬件测试。 初学者可把 Rust 用于用户态协议解析、测试数据生成或受支持的 char/platform 驱动，并通过保留 C ABI 边界与既有工具链集成。

- FFI 边界是审计重点：C 结构体的 layout、对齐与整数宽度要与 Rust 侧一致，不能把裸指针安全性寄托在命名相似上；从 C 回调进入 Rust 时必须验证对象存活，返回给内核的引用不能泄露为静态生命周期。
- 需要处理错误的 C 函数返回值要映射成明确结果，panic 跨越 FFI 边界可能终止内核，应使用目标树支持的异常策略并避免在原子路径做可能分配或 panic 的操作。

代码评审同时检查 Rust 业务逻辑与 unsafe 适配层，任何 `unsafe` 都要说明由谁满足前置条件。
## 阶段五：精通——量产点亮 SOP、安全编码与毕业实战（第 33–40 课）

### 第 33 课 `【进阶精通】` 量产板级 Bring-up SOP：从原理图到屏触音摄
#### 核心内容

**一句话：量产板级 Bring-up SOP：从原理图到屏触音摄。**

- 量产 bring-up 的目标不是“碰巧亮一次”，而是用可重复的证据把最小系统逐层推进。 拿到板子后先冻结硬件版本、BOM、原理图页码、SoC 料号、DDR 容量、启动介质和拨码方式；把串口、电源输入、烧录口、复位键与测试点位置标在接线图上。
- 每次只改一个变量，并记录镜像 hash、DTB hash、模块版本、接线与结果，不要把电源、线序和软件同时变化的偶然成功误当成稳定方案。

| 阶段 | 进入条件 | 必须通过的证据 | 失败时先看 |
| :--- | :--- | :--- | :--- |
| 安全供电 | 输入限流、极性确认 | 各电源轨电压/纹波/上电时序正常 | 短路、EN、反馈、负载开关 |
| 时钟复位 | 主电源稳定 | 晶振起振、复位释放顺序正确 | 32K/24M 波形、复位脚、看门狗 |
| 启动介质 | 时钟复位通过 | 串口有 ROM/SPL/U-Boot 连续日志 | 拨码、启动头、介质焊接 |
| UART/控制总线 | U-Boot 可交互 | 串口收发、I2C 扫描、GPIO 状态可复现 | 电平、TX/RX、上拉、地址 |
| 屏触音摄 | 基础供电与时钟通过 | 单项 probe、供电时序、枚举与数据流正确 | DTS、pinctrl、regulator、时钟/复位 |

- 先在个人开发板确认输入电源限流与极性，再打开可调电源，禁止把未知板卡直接接入高电流电源。 上电前检查 3.3 V、1.8 V 等器件耐压与 UART 电平；USB-TTL 的 TX/RX 交叉、共地和电压域必须先核实。
- 万用表只能证明静态电压，示波器才能确认上电斜率、复位释放和启动瞬间掉压；逻辑分析仪用于 I2C/SPI 数字帧，不能代替电源完整性测量。

- 启动链通常从 SoC 内部 ROM 到 SPL、U-Boot、内核、ramdisk 与 Android。 `U-Boot` 阶段先确认串口、DDR、eMMC/UFS 与网络/USB 下载；`FIT` 镜像把内核、DTB、ramdisk 等装入带校验的容器，打包后应核对配置节点和镜像 hash，而不是只改文件名。

若日志停在 DDR，优先查电源、主时钟与 DDR training，不要先怪 Android HAL。若 U-Boot 能进但内核无日志，核对 bootargs、加载地址、FIT 配置、串口节点与 earlycon。

- 点亮屏、触、音、摄时遵循“控制器 probe → 供电与时钟 → 复位 → 总线探测 → 子系统节点 → 用户态组件”的顺序。 屏幕先核对背光和视频时序，触摸先读芯片 ID 与中断，音频先看 DAI/Codec 路由和时钟，相机先确认 sensor ID、MIPI lane 与 media link。
#### 核查与边界

- 每步保存原始日志、原理图网络名、DTS 提交和示波器/逻辑分析仪截图，最终形成可交给测试团队的版本化 SOP。

```bash
# 在个人开发板的调试镜像中保存最小证据包；具体路径按平台调整
uname -a
cat /proc/device-tree/compatible
zcat /proc/config.gz 2>/dev/null | grep -E 'CONFIG_I2C|CONFIG_SPI' | head
dmesg | grep -Ei 'probe|defer|i2c|panel|codec|sensor'
```

阶段出口不是“九张照片都亮”，而是任何人按记录都能复现，且能说明每项异常属于供电、启动、总线、驱动还是用户态。稳定后再进入功耗、热、休眠唤醒、长稳与温循；先让一个子系统通过，再叠加第二个，出现回归时可快速缩小变量。
### 第 34 课 `【进阶精通】` 常见点亮翻车矩阵：从 I2C NACK 到 SELinux
#### 核心内容

**一句话：驱动现场最浪费时间的做法，是看到 probe failed 就盲目改代码。**

驱动现场最浪费时间的做法，是看到 `probe failed` 就盲目改代码。正确方法是把错误拆成“设备没被枚举、资源没拿到、驱动匹配失败、通信失败、运行时访问被拒绝”五类，再为每类选择最小证据。下表只用于隔离实验环境，量产板修改前仍要评审硬件和功能安全影响。

| 现象 | 高概率根因 | 第一证据 | 正确修复方向 |
| :--- | :--- | :--- | :--- |
| I2C `NACK` | 地址、上拉、供电、总线复用或器件未出复位 | 逻辑分析仪看地址/ACK、量电源与复位 | 先修硬件时序与 DTS，再查 `i2c_transfer` 返回值 |
| platform probe 从未进入 | `compatible` 不匹配、节点 disabled、driver 未编入 | `/sys/bus/platform/drivers`、DTB decompile | 对照绑定文档统一字符串并确认 `status="okay"` |
| 偶发首包失败 | 时钟/复位未完成就访问寄存器 | probe 时序、仪器波形、返回码 | 先使能时钟与 reset，必要时加有界等待 |
| `-EPROBE_DEFER` 循环 | supplier 驱动未注册或依赖成环 | dmesg defer 顺序、DTS phandle | 去掉环、确保 provider 与依赖真实存在 |
| 休眠后死机或丢锁 | suspend 顺序、IRQ 唤醒、work 残留 | lockdep、冻结日志、唤醒 IRQ 计数 | 停队列/定时器与 IRQ，保存状态后按逆序恢复 |
| DMA 花屏/随机丢帧 | cache ownership、映射长度或 SMMU 越界 | DMA API 审计、KASAN、SMMU fault | 按 map/unmap 规则同步，修正生命周期与边界 |
| HAL 打开设备被拒 | SELinux label、discretionary 权限或 Binder 接口 | `avc: denied` 完整 AVC、`ls -Z` | 最小化 type/allow，禁止 permissive 或放宽 neverallow |

- I2C NACK 要先确认控制器已经产生合法 SCL/SDA 波形。 地址 7 位与驱动 API 表示方式混用、广播地址、10 位地址、复用器未切换、器件掉电或复位脚悬空，都可能表现成“代码问题”。
- `i2cdetect -y BUS` 只在个人实验台、且确认不会误访问关键电源器件时使用；某些芯片写任意寄存器会触发不可逆配置，扫描前必须读数据手册。 驱动返回 `-ETIMEDOUT` 与硬件 ACK 缺失也不是同一结论，应保留传输错误码。

- DTS `compatible` 要从驱动匹配表、绑定文档与 DTB 三处交叉确认。 把 DTB 反编译到临时目录，检查目标节点是否真被打包、phandle 是否指向正确 supplier、pinctrl 默认状态是否存在。
- 不要只比较源码文件名；多个 DTSI 叠加、overlay 未应用或 bootloader 加载了旧 DTB，都会让源码看起来正确而上板不生效。

- 休眠问题必须区分系统 suspend、runtime PM 与设备单独 reset。 先禁止新请求、停止定时器与工作队列、同步在途 IRQ，再逐项保存寄存器并关闭时钟/regulator；恢复严格反向执行。
#### 核查与边界

- 不要在持 mutex 时等待 completion，也不要在原子上下文睡等；用 lockdep、`dmesg -wH`、唤醒源统计和最短复现脚本证明顺序。

DMA 问题则先确认缓冲区在 CPU 与设备写入阶段之间的所有权，再核对 IOMMU 映射、fence 与 CPU cache 同步，不能靠扩大延时掩盖竞态。
### 第 35 课 `【进阶精通】` 上游合入、checkpatch 与 ABI/KMI 长期维护
**一句话：可维护驱动不是“我的板能跑”就结束。**

- 上游代码要绑定清晰、错误路径完整、无魔法寄存器、遵守内核编码风格，并能在不同配置下编译。 提交前先按子系统 MAINTAINERS 找维护者与邮件列表，再运行 `checkpatch.pl` 和静态检查。

- checkpatch 只检查可见风格和部分模式，不证明并发正确；KASAN、lockdep、稀疏检查、交叉编译、绑定文档校验与实际设备测试仍需分别完成。

```bash
# 仅在准备提交的本地源码树运行；不要对生产系统执行
./scripts/checkpatch.pl --strict path/to/my_driver.c
make O="$BUILD" ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- W=1 my_driver.o
```

- 一个合格补丁应把“为什么需要、硬件行为是什么、如何测试、失败路径如何处理”写清楚。 寄存器字段以位定义和宏表达，所有硬件访问使用正确屏障；资源优先使用 `devm_*`，但 devm 只解决正常解绑时的释放，不能替代运行时停止硬件、同步 DMA、吊销用户态引用与撤销 sysfs。
- 错误路径用 `goto` 标签逐层回滚，标签名称说明动作，避免多份释放逻辑。

- Android GKI 通过稳定 `KMI` 让供应商模块与不同 GKI 内核版本兼容，同时受内核 ABI 符号、类型布局、模块签名和 vendor hook 约束。 供应商模块不能依赖未导出的内部符号，也不能随意改变跨模块可见结构体。
- 升级 GKI 时要看 symbol list、CRC、ABI 报告、CTS/VTS 与真实模块加载日志。 KMI 稳定不等于永不变化；仍要遵循版本规则、正确声明依赖并在发布矩阵中验证。

- 安全补丁回溯比功能合入更考验维护。 先确认 CVE/修复覆盖的分支和受影响调用路径，再评估厂商改动与补丁冲突；没有上游 commit 号时不得编造来源。 补丁要有复现条件、风险说明与回归测试。
- 长期维护台账至少记录内核基线、KMI 版本、供应商补丁集、模块签名策略、已回移安全补丁和每版 CTS/VTS 结果，使下次升级可追踪。

| 检查层级 | 目标 | 通过证据 |
| :--- | :--- | :--- |
| 风格与绑定 | 接口清楚、dt-schema 可验证 | checkpatch 与 binding 校验结果 |
| 构建 | 多配置/交叉编译无警告 | W=1 构建日志 |
| 动态 | 并发、内存与资源生命周期 | KASAN、lockdep、故障注入结果 |
| Android | GKI/KMI 与策略兼容 | 模块加载、CTS/VTS 摘要 |
| 发布 | 可回溯与可回滚 | 补丁台账、签名、镜像 hash |

代码评审中最有价值的问题是“移除设备、进程被杀、用户传入极端长度、suspend 与 IRQ 同时发生时怎么办”。把这些边界写进提交说明和测试记录，比增加无关抽象更能提升质量。不要为了追最新内核 API 而同时重构业务；先最小修复，再单独提交机械式 API 迁移，便于二分和回滚。
### 第 36 课 `【进阶精通】` RK3588、全志与高通座舱的平台差异
**一句话：平台差异不等于复制另一套驱动。**

- 应用和硬件抽象应尽量通过标准子系统、DTS 与 HAL 隔离；SoC 专属部分封装在 clock、reset、power-domain、pinctrl、PHY 或厂商固件接口后面。

- 比较平台时看启动链、设备树模型、时钟/电源域、DMA/IOMMU、显示音频相机管线、内核分支和 Android 合规接口，而不是只记 GPIO 编号。

可衔接 [《AOSP/RK/全志》](../android-aosp-bsp-rk-allwinner/Android_AOSP源码编译_刷机与瑞芯微RK_全志BSP实战教程.html) 与 [《AAOS》](../android-automotive-aaos-course/Android_Automotive_OS_AAOS车载座舱系统开发实战教程.html)。

| 维度 | `RK3588` 常见学习视角 | 全志常见学习视角 | 高通座舱常见视角 |
| :--- | :--- | :--- | :--- |
| 启动链 | U-Boot、`FIT`、RK 平台烧录工具 | Boot0/SPL/U-Boot 与固件打包 | XBL/UEFI/ABL 与签名的供应商链 |
| 内核与模块 | 厂商 BSP 分支与 GKI 适配 | 厂商长期分支差异较大 | 厂商内核树、GKI 与外挂模块体系 |
| 时钟电源 | 设备树 clock/reset/power-domain 较常见 | 多类 CCU、SRAM/电源域 | RPMh/子系统通信与资源代理更复杂 |
| 多媒体 | V4L2/DRM/ALSA 与专用 ISP/编解码 | 平台媒体管线与厂商库 | 相机、显示、音频 DSP 与厂商 HAL 深耦合 |
| Android 边界 | AIDL HAL、SELinux、VTS 与 BSP 衔接 | 同样需要 VINTF/SELinux/CTS | 强调厂商分区、QNX/Android 多虚拟化边界 |

- `RK3588` 是学习 DTS、CCF、Pinctrl、V4L2 与 DRM 的好平台，`U-Boot`/FIT 便于理解镜像配置和校验，但厂商 BSP 与上游接口仍有差异。 全志平台的 CCU、SRAM、显示与启动打包有自己的历史实现，读代码前要先确认内核版本和 BSP 文档。
- 高通座舱常涉及资源代理、子系统通信、DSP/显示/相机专用链路及虚拟化，许多资源不由 Linux 独占管理，照搬普通 platform 驱动的“直接写寄存器”会破坏资源所有权。

- 车载开发还要区分 Android 座舱域与车辆控制域。 信息娱乐系统可以运行 Android，但制动、转向、气囊等安全关键功能由独立安全域和合规总线控制。 学习资料只在 `vcan`、断开车身的个人台架或 QEMU 验证 CAN/车载以太网；严禁把课程命令用于在路车辆、安全网关或未知 CAN 总线。
- 需要整车数据时使用获授权的台架、标准诊断接口、只读采集与安全评审流程。

平台适配的可复用方法是建立能力矩阵：列出标准接口 API、厂商扩展、固件版本、资源所有权、电源时序和验证工具。把可移植逻辑留在通用子系统，把 SoC 差异压到最小平台层。遇到厂商闭源库时明确边界、版本与许可证，不臆造寄存器或调用协议；通过上游绑定文档、厂商发布说明和个人实验板证据确认。
### 第 37 课 `【进阶精通】` 驱动安全编码红线：从用户指针到整数溢出
**一句话：内核接收的用户态输入天然不可信。**

- 用户指针只能通过 `copy_from_user`/`copy_to_user` 访问，不能直接解引用；复制前验证总字节数、每条记录长度、乘法和加法是否溢出，复制后再次检查语义和范围。

- `ioctl` 命令号必须包含方向、类型、序号和结构大小，数组长度与元素大小要分别限界，禁止让用户态传入内核指针再由驱动改写。

| 风险 | 攻击方式 | 最低防线 |
| :--- | :--- | :--- |
| 用户指针直解 | 传伪造地址或竞态改页表 | access_ok 语义由 copy API 正确使用，失败必回滚 |
| 整数溢出 | 极大 count × 元素大小绕过分配 | 显式上限、溢出检查与 `check_mul_overflow` 思维 |
| TOCTOU | 校验后再从用户内存读取 | 先复制到内核私有副本，再校验并使用 |
| 越界读写 | 索引/长度缺少边界 | 所有环形队列、寄存器数组和 DMA 描述符双重校验 |
| 权限过宽 | world-writable 调试节点 | 最小权限、capable 检查与 SELinux type |
| 信息泄漏 | 未初始化 padding 或寄存器数据 | 零初始化、白名单字段、日志脱敏 |

- 长度上限同时要防止分配器整数溢出和过大的不可信内存压力。 `kmalloc_array` 类接口能检查乘法，但业务仍要限制“合理最大值”，不能把内核变成任意大分配入口。 栈变量必须控制大小；内核栈紧张时，大数组应动态分配。
- 使用 `copy_struct_from_user` 一类尺寸兼容模式时仍需审查 padding 与新增字段，不能让旧结构中的垃圾字节参与权限判断。

- 竞态会把“校验正确”变成错误。 一个线程先检查对象存在，另一个线程同时 remove 并释放，随后第一个线程再访问就是 UAF。 对象生命周期用引用计数和锁/RCU 组合保护，用户态文件私有数据在 release 后不能继续被异步回调持有。
- ioctl 若只是查询状态，复制到栈上的返回值应零初始化，避免填充字节泄漏内核栈内容。

- 权限检查不能只看节点 mode。 `CAP_SYS_ADMIN` 是很强能力，能少用则少用；更细的设备 capability 或系统服务授权通常更安全。 Android 上还要依赖 SELinux domain、binder 调用者身份与 HAL 接口权限。
- 驱动日志可能打印 DMA 地址、密钥、序列号或用户数据，默认不应输出；debugfs 的只读也不等于无风险。

- 安全验收应覆盖超长 count、负值/最大整数、对象移除与 ioctl 并发、进程被杀时有未完成异步操作、DMA 失败、suspend 中访问和错误注入。 KASAN 能抓越界和 UAF，KCSAN 能提示竞态，但都不能替代威胁建模。
- 发现漏洞后先提供最小复现、影响版本与修复，再按项目安全流程披露，不把可工作的利用代码公开当作“证明”。
### 第 38 课 `【进阶精通】` Oops、Kernel Panic 与 lockdep 日志逐行解读
**一句话：崩溃日志先看第一现场，而不是最后黑屏。**

- 典型 Oops 应记录触发时间、CPU、内核版本、PC/LR、调用栈、寄存器、模块列表与完整 fault 信息。

- 把地址减去模块加载基址，或用同版本未 strip 的 `vmlinux` 与 `System.map` 查符号；地址随机化、内联和优化会让源码行不完全精确，不能只凭一个函数名宣布根因。

```text
BUG: unable to handle page fault for address: 00000000000000d0
#PF: supervisor read access in kernel mode
CPU: 2 PID: 318 Comm: demo_app Tainted: G O
RIP: 0010:demo_read+0x3c/0x80 [demo_driver]
Call Trace:
 vfs_read
 ksys_read
```

- 这段日志表明内核态读 0xD0 附近地址发生页错误，访问常常来自空基址加结构体成员偏移；`demo_read+0x3c` 是当前模块附近的主要线索，下一步应在个人实验环境用对应 `ko` 反汇编和源码确认是哪个指针为空。
- 还要注意 `O` 等 taint 标志可能意味着外部模块或非标准环境已污染内核；先还原精确镜像、模块 hash 与复现步骤，再判断是否真是驱动自身错误。

- `sleeping function called from invalid context` 表示某条可睡眠函数在原子上下文被调用，常见于硬中断/tasklet/spinlock 临界区里执行 `msleep`、互斥锁、同步等待或某些分配。
- 日志会给出上下文标志和调用栈；修复不是换一个更粗的锁，而是重新设计工作边界：硬中断只确认事件并调度线程化 IRQ/workqueue，把 I2C、DMA 等待和睡眠操作放到可睡眠上下文，并用 lockdep 验证依赖。

- lockdep 的循环依赖报告按“每个 CPU 持有哪些锁、每个 CPU 等待哪些锁、以及 hardirq/softirq 偏移”阅读。 即使两个路径从未真实并发，只要锁顺序形成环就是未来死锁。 修复应统一锁顺序或减少冲突临界区，必要时拆分锁，而不是关闭 lockdep。
- `WARN_ON`/`BUG_ON` 要结合触发条件；来自用户输入的边界错误不应让生产内核 panic，优先返回错误并记录受控日志。

- Kernel Panic 可能发生在中断、RCU stall、内存耗尽、关键任务失败或内存破坏之后。 先保存串口、pstore/ramoops、kdump/crash 与最后模块事件，再从第一次异常看起。
- 若 KASAN 先报告“use-after-free”，后面由该坏内存导致的页错误只是次生崩溃；若 KCSAN 报告数据竞争，需证明同步协议与内存次序；若仅看到随机花屏，则回到 DMA、cache、电源或硬件信号。

- 团队排障模板应固定记录：可复现输入、完整启动日志、内核与 DTB hash、加载模块、命令序列、串口原始输出、是否启用 KASAN/lockdep、最小化结果。 没有这些证据就贸然改代码，很容易把时序变化当成修复。 最终补丁要解释根因、为何不会引入 UAF/死锁，以及新增的保护由哪个测试或静态证据覆盖。
### 第 39 课 `【进阶精通】` 毕业项目：DTS、regmap、双接口 HAL 与零告警验收
**一句话：毕业项目：DTS、regmap、双接口 HAL 与零告警验收。**

- 毕业项目在个人开发板或 QEMU 虚拟设备上实现一个温湿度/环境光传感器驱动，目标是打通标准硬件描述、总线、内核接口、Android HAL 与诊断。 器件可换成逻辑分析仪能验证的简单 I2C 芯片；若使用真实传感器，只接隔离实验台，先确认 3.3 V/1.8 V 电平与上拉。
- 不得把项目接到车辆或生产设备，也不要伪造不存在的硬件读数。

| 验收层 | 必须交付 | 通过标准 |
| :--- | :--- | :--- |
| DTS | 节点、compatible、reg、pinctrl、clk/regulator | `dtc`/绑定检查通过，probe 可匹配 |
| I2C/regmap | 读 chip ID、配置采样、错误处理 | NACK/超时能干净回滚，不越界访问 |
| 内核接口 | IIO 标准通道 + 字符控制口 | 单位、格式、权限、并发和 poll 语义清楚 |
| Android HAL | AIDL 接口、init、VINTF、SELinux | binder 调用成功，策略最小且 CTS/VTS 不回归 |
| 稳定性 | KASAN/lockdep、suspend/resume、移除 | 压测零报告，无泄漏/UAF/死锁 |

- 驱动先用 `platform_driver` 匹配 DTS，通过 regmap 封装 I2C 寄存器访问。 probe 依次取得 regulator、clock、GPIO、reset、mutex 与 IRQ，只有全部依赖成功后注册接口；任何一步失败都使用 devm 或显式 `goto` 回滚。
- 读数据时锁住状态机，控制路径和采样路径共享同一寄存器缓存时避免 TOCTOU。 休眠前停止采样与 IRQ，保存配置，恢复后重新确认 chip ID 并恢复寄存器。

- IIO 适合输出带单位/比例的标准测量值，字符设备可提供模式切换、校准与原始寄存器读取。 字符 ioctl 只复制固定大小结构，长度与枚举值在复制后校验；poll 相关等待队列在 remove 时唤醒并返回明确状态。
- 不要同时让 IIO 和字符口各自持有一套不一致的缓存；它们可以共享同一私有设备对象，但所有修改经统一锁与状态机。

- Android 侧定义版本化 AIDL 接口，例如打开/关闭采样、读取最近有效值与订阅回调。 HAL 服务由 init 启动，设备节点使用专用 SELinux type，VINTF 清单声明接口。
- 回调必须考虑客户端死亡与多订阅者，进程退出时释放文件描述符并取消内核异步持有；不能把内核指针或裸 fd 跨 binder 进程传递。

看到 `avc: denied` 时补充最小 allow 并复核 `neverallow`，绝不将系统切到 permissive。

- 最终演示给出四份证据：一是 DTS 与寄存器时序波形；二是 `/sys/bus/iio`、字符节点与 Android HAL 的真实读数；三是 KASAN、lockdep、并发/suspend/remove 压测日志；四是故障注入结果，包括拔掉电源、制造 NACK、杀死 HAL 客户端与重复加载卸载。
- 若读数无效，接口应返回错误或标为不可用，不能输出伪造的“正常值”。 通过后再整理成一页架构图、运行步骤和已知限制，便于评审复现。

#### Lv1｜零基础最小版：I2C 环境传感器驱动先跑通探测

**做什么**：在 QEMU 或个人授权开发板上，让内核按设备树匹配传感器，读取固定芯片 ID；地址不对或器件未上电时必须干净返回 `-ENODEV/-ENXIO`，不能假装读到数据。

最低基线：目标开发板对应 Linux LTS/Android GKI 内核版本及匹配交叉编译器，以板卡 BSP 的官方构建文档为准；先在隔离实验台确认传感器供电为 3.3 V 或 1.8 V 且双方电平一致。建目录并保存 `env_sensor.c`：

```powershell
python -c "from pathlib import Path; Path('linux-env-driver').mkdir(exist_ok=True)"
```

```c
#include <linux/i2c.h>
#include <linux/module.h>
#include <linux/mutex.h>
#include <linux/regmap.h>

#define ENV_CHIP_ID_REG 0x0F
#define ENV_CHIP_ID     0x60

struct env_sensor {
    struct device *dev;
    struct regmap *regmap;
    struct mutex lock;
    u8 chip_id;
};

static const struct regmap_config env_regmap_config = {
    .reg_bits = 8,
    .val_bits = 8,
    .max_register = 0x7F,
};

static int env_sensor_probe(struct i2c_client *client)
{
    struct env_sensor *sensor;
    unsigned int chip_id;
    int ret;

    sensor = devm_kzalloc(&client->dev, sizeof(*sensor), GFP_KERNEL);
    if (!sensor)
        return -ENOMEM;
    sensor->dev = &client->dev;
    sensor->regmap = devm_regmap_init_i2c(client, &env_regmap_config);
    if (IS_ERR(sensor->regmap))
        return PTR_ERR(sensor->regmap);
    mutex_init(&sensor->lock);
    i2c_set_clientdata(client, sensor);

    ret = regmap_read(sensor->regmap, ENV_CHIP_ID_REG, &chip_id); // 为什么：探测阶段固定读 ID，先证明总线和地址正确
    if (ret)
        return ret;
    if (chip_id != ENV_CHIP_ID) {
        dev_err(sensor->dev, "unexpected chip id: 0x%02x\n", chip_id);
        return -ENODEV;
    }
    sensor->chip_id = (u8)chip_id;
    dev_info(sensor->dev, "env sensor ready id=0x%02x\n", sensor->chip_id); // 为什么：留下可检索日志，现场能快速定位供电或地址问题
    return 0;
}

static const struct of_device_id env_of_match[] = {
    { .compatible = "demo,env-sensor" },
    { }
};
MODULE_DEVICE_TABLE(of, env_of_match);

static struct i2c_driver env_driver = {
    .driver = { .name = "demo-env-sensor", .of_match_table = env_of_match },
    .probe = env_sensor_probe,
};
module_i2c_driver(env_driver);
MODULE_LICENSE("GPL");
```

在 BSP 的交叉构建目录执行：

```bash
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- M=$PWD modules
```

**预期输出**：

```text
MODPOST Module.symvers
LD [M]  env_sensor.ko
```

**真实报错与修法**：器件未上电或地址错误时，`dmesg` 常见 `i2c i2c-2: probe with driver demo-env-sensor failed with error -121`。原因是 I2C 地址无 ACK；修法是先确认 3.3 V/1.8 V 电平、上拉、接线和设备树 `reg`，修复总线后再重载模块，禁止通过跳过 ID 校验掩盖硬件故障。

#### Lv2｜进阶升级：IIO/HAL 分层与统一锁边界

```text
linux-env-sensor/
├── drivers/iio/humidity/             # regmap 与 IIO channels
├── drivers/char/                     # 可选校准控制口，复用同一私有对象
├── include/uapi/linux/               # 固定大小 ioctl 结构与公开常量
├── arch/arm64/boot/dts/              # bus、reg、pinctrl 与 irq
├── android/hardware/env/             # AIDL HAL、VINTF 清单与 init rc
├── sepolicy/private/                 # 设备节点、服务域最小策略
└── tooling/{dt,smoke,fault}/          # dtc、并发、suspend 与拔线注入
```

| 边界 | 应做什么 | 不能做什么 |
|---|---|---|
| 内核读路径 | 在 `mutex` 内读寄存器并校验 | 直接暴露未校验寄存器 |
| IIO 接口 | 输出有单位、比例和可用性的标准样本 | 用任意浮点量冒充标准单位 |
| Android HAL | 版本化 AIDL、读写最小属性 | 跨 binder 传递裸内核指针或 fd 所有权 |

`env_read_raw` 把“采样—换算—错误回滚”放进锁内，防止控制路径与读取路径争同一缓存：

```c
static int env_read_raw(struct iio_dev *indio_dev,
                        struct iio_chan_spec const *chan,
                        int *value, int *value2, long mask)
{
    struct env_sensor *sensor = iio_priv(indio_dev);
    u8 raw[2];
    int ret;

    if (mask != IIO_CHAN_INFO_RAW)
        return -EINVAL;
    mutex_lock(&sensor->lock);
    ret = regmap_bulk_read(sensor->regmap, 0x00, raw, sizeof(raw)); // 为什么：同一事务读取高/低字节，避免跨样本撕裂
    mutex_unlock(&sensor->lock);
    if (ret)
        return ret;
    if (chan->type == IIO_TEMP)
        *value = ((s16)((raw[0] << 8) | raw[1]) * 1000) / 256; // 为什么：整数定点换算，避免内核缺少浮点上下文
    else
        *value = ((raw[0] << 8) | raw[1]) * 1000 / 65536;
    return IIO_VAL_INT_PLUS_MILLI;
}
```

设备树节点必须让 `compatible` 与驱动表一致，`reg`、`pinctrl-0`、`vdd-supply` 与中断资源在 probe 前可解析；suspend 时停止采样、唤醒 waitqueue，resume 后重新读芯片 ID。任何 NACK、超时或无效读数返回错误码，不输出“正常值”。

#### Lv3｜准上线加固清单

- 硬件安全：仅在低压隔离开发台或 QEMU 测试，接线前核对 3.3 V/1.8 V、共地与上拉；不得接车辆或生产设备，不绕过限流保护。
- 并发与生命周期：探测失败全部走 `devm` 或对称 `goto` 回滚；读写共享状态由锁保护；remove/suspend 唤醒等待者并拒绝新采样。
- 内核质量：编译零告警，构建检查 `sparse/smatch`；KASAN、lockdep、KFENCE 下跑并发读、拔线、NACK、重复加载与卸载。
- Android 边界：SELinux 保持 enforcing，只给 HAL 最小设备权限并复核 neverallow；VINTF 接口版本与 AIDL stability 纳入 CTS/VTS。
- 可观测与失败可见：使用 `dev_err_ratelimited` 记录错误，不清空错误和伪造缓存；用户态能读到 `ENODEV/ETIMEDOUT/EIO` 并展示“传感器不可用”。
- 交付与回滚：归档 DTS、模块及哈希、寄存器时序、KASAN/lockdep 日志和已知限制；保留上一固件槽/内核包，故障时可回退。

**验收标准**：① 正确 DTS 下 `probe` 成功且 `/sys/bus/iio` 单位与基准仪器误差在器件规格内；② 注入 NACK、拔线和 client 进程死亡后无 UAF/死锁，设备返回明确错误并可恢复。

简历量化表述：为授权 Linux/Android 开发板实现 I2C/regmap 环境传感驱动与 IIO/AIDL 边界，通过 KASAN、lockdep、NACK 与 suspend-remove 压测，并发路径零报告。

### 第 40 课 `【求职考证】` Linux / Android 驱动工程师面试 12 连问
#### 核心内容

**一句话：面试回答要有层次：先给结论，再解释机制与边界，最后补一个真实排障证据。**

面试回答要有层次：先给结论，再解释机制与边界，最后补一个真实排障证据。不要背孤立的 API 名，也不要把“看过源码”说成“负责量产”。以下 12 问覆盖上下文、并发、内存、总线、DTS、Android 与调试；每题都准备一个来自 QEMU 或个人开发板的可复现案例，并诚实说明未验证部分。

| 问题 | 答题骨架 | 常见追问 |
| :--- | :--- | :--- |
| 1. 用户态到硬件链路？ | App/Framework → AIDL HAL → driver → bus → device | binder、VINTF、SELinux 各在哪层 |
| 2. IRQ 顶半部为何短？ | 快速确认/清中断并延后耗时工作 | threaded IRQ 与 tasklet 的睡眠边界 |
| 3. GFP_KERNEL/ATOMIC 区别？ | 是否允许睡眠与回收 | 分配失败与内存压力 |
| 4. spinlock/mutex 怎么选？ | 上下文、睡眠、持锁时间 | irqsave、lockdep、死锁 |
| 5. RCU 何时读/写？ | 读者轻量、写者发布后等待宽限期 | `rcu_read_lock` 不是睡眠锁 |
| 6. `container_of`/`list_head`？ | 通过成员反推对象、侵入式链表 | 删除节点与生命周期 |
| 7. DTS probe 失败怎么查？ | compatible、status、provider、defer、log | phandle、旧 DTB、绑定文档 |
| 8. I2C NACK 怎么定位？ | 先供电/复位/电平/波形再错误码 | 地址、clock stretching、复用器 |
| 9. DMA 与 cache 如何一致？ | ownership、map/unmap、方向、IOMMU | SMMU fault、缓冲区生命周期 |
| 10. GKI/KMI 是什么？ | 稳定内核接口与兼容约束 | 模块签名、ABI、vendor hook |
| 11. Oops 怎么读？ | 第一现场、符号、寄存器、栈、版本/hash | KASAN、lockdep、pstore |
| 12. 如何证明驱动安全？ | 边界、并发、生命周期、故障注入、压测 | 用户输入、remove/suspend、UAF |

- 回答“锁选择”时可用一个具体链：硬中断处理寄存器状态，耗时 I2C 读放在 threaded IRQ；共享统计量用自旋锁的 `irqsave` 变体保护，进程上下文配置用 mutex；RCU 发布设备表时先构造完整对象，再 `rcu_assign_pointer`，释放前保证所有读者退出。
- 若面试官追问为什么不用一把大锁，应指出睡眠与原子上下文不兼容、关中断时间和扩展性问题，而不是简单说“性能好”。

- 回答 Android 题时，不要把所有 `/dev` 访问都包装成“HAL 就是调用驱动”。 HAL 是稳定、版本化、受权限控制的接口层，可能使用 AIDL、HIDL 遗留接口、共享内存、DMA-BUF 或专用服务；驱动暴露标准内核节点，HAL 负责策略与设备协议。
- 说明 SELinux 拒绝如何从 audit 的 scontext/tcontext/tclass 定位到最小策略，并强调 neverallow、CTS、VTS 与分区边界。

- 最后准备 5 分钟故障故事：问题、证据、假设、排除路径、根因、修复、验证和复盘各一段。 例如偶发 DMA 花屏，先保存 SMMU fault 与 fence 时间线，证明缓冲在设备仍写入时被 CPU 回收，再修 reference/lifetime 并通过高负载与 suspend 压测。
#### 核查与边界

- 面试中明确“这块是 QEMU 验证，真实板只做到阶段 X”，比虚构量产经验更可信。 能清楚画出数据流、锁边界与证据链，才是从 API 使用者走向驱动工程师的标志。
## 附录

### 附录 A 内核并发锁、内存、子系统与诊断命令速查表

| 场景 | 首选工具/接口 | 关键边界 | 最小验证 |
| :--- | :--- | :--- | :--- |
| 进程上下文短临界区 | mutex | 可睡眠，不能用于 IRQ/原子上下文 | lockdep + 并发压测 |
| IRQ 与进程共享短数据 | spin_lock_irqsave | 临界区短，持锁禁睡 | 关中断时间与 lockdep |
| 读多写少指针表 | RCU | 发布/释放遵守宽限期 | 读者退出与对象回收测试 |
| 等待硬件或线程 | wait_queue/completion | 检查条件、允许中断/超时、防丢唤醒 | 取消与超时路径 |
| 普通小块动态内存 | kmalloc/kzalloc | 大小有限，上下文由 flags 决定 | 失败注入、KASAN |
| 大块非连续映射 | vmalloc | 通常不在原子上下文，访问成本较高 | 缺页/释放路径 |
| 设备一致 DMA | dma_alloc_coherent | 设备生命周期与映射尺寸 | SMMU/cache 测试 |
| 分散缓冲 DMA | scatterlist + map_sg | 方向、nents、同步/解除映射 | fault 注入与边界 |
| 可睡眠串行总线 | I2C/SPI + regmap | 多数传输睡眠，原子上下文先排队 | 波形与错误回滚 |
| 标准化传感器 | IIO | 通道单位、scale、并发与缓冲 | iio_info/设备移除 |

- 常用诊断顺序是：先看串口与完整 `dmesg`，再看 `/proc/device-tree`、`/sys/bus/*/devices`、`/sys/kernel/debug`；随后用 dynamic_debug、`tracepoint`、ftrace、`kprobe` 或 eBPF 观察运行时；内存错误交给 KASAN，并发错误交给 lockdep/KCSAN，死后证据交给 pstore/ramoops 或 crash dump，硬件信号交给 `logic analyzer`/`oscilloscope`。
- 命令必须按目标内核配置调整，不在生产机盲目敲 debugfs 或 kgdb。

### 附录 B 参考问答：12 道驱动工程师基础题

<details>
<summary>1. 为什么硬中断中不能调用 msleep 或 mutex_lock？</summary>

硬中断运行在原子上下文，不能调度睡眠；msleep 依赖计时与调度，mutex 获取也可能阻塞。应清中断并记录事件，将耗时工作交给 threaded IRQ 或 workqueue，再用 spinlock、原子变量或无锁队列在两边传递最小数据。
</details>

<details>
<summary>2. GFP_KERNEL 与 GFP_ATOMIC 的取舍是什么？</summary>

GFP_KERNEL 允许睡眠和内存回收，只用于可睡眠上下文；GFP_ATOMIC 不睡眠，适合硬中断或持自旋锁路径，但不保证成功。原子路径要预分配、检查 NULL、回退或丢弃并计数，不能把 GFP_ATOMIC 当万能修复。
</details>

<details>
<summary>3. spin_lock_irqsave 为什么保存 flags？</summary>

同一把锁可能同时被进程和本 CPU 的 IRQ 获取。只有自旋锁而本地 IRQ 在持锁后重入可能死锁；irqsave 保存并关闭本地中断，释放时恢复原状态。它不替代跨 CPU 同步，锁变量仍需所有路径一致使用。
</details>

<details>
<summary>4. RCU 读者为什么不能阻塞，写者如何安全释放？</summary>

RCU 读者在宽限期内轻量访问旧对象，因此不能睡眠；写者先发布新指针，再等待所有已有读者离开后才能释放旧对象。它不是引用计数的简单别名，释放必须在宽限期之后，并防止与重新发布/对象复用混淆。
</details>

<details>
<summary>5. request_irq 成功后 remove 必须做什么？</summary>

停止设备产生新中断，禁用 IRQ，释放或 devm 回收中断，唤醒等待者，同步工作队列/定时器并停止 DMA，再注销接口。只调用 free_irq 不够，因为回调可能已进入或工作仍持有私有数据，必须设计无新提交且等待在途完成的顺序。
</details>

<details>
<summary>6. container_of 的主要风险是什么？</summary>

它按成员偏移反推外层对象，只有指针确实来自该结构且对象仍存活时有效。任意错误指针、已释放对象或错误成员类型都会生成坏地址；类型安全和生命周期由调用者保证，KASAN 与代码审查共同验证。
</details>

<details>
<summary>7. 为什么 probe 会返回 -EPROBE_DEFER？</summary>

驱动所需时钟、regulator、GPIO 或另一个 provider 尚未就绪时，内核可延迟重试。反复 defer 要检查 supplier 是否启用、compatible 是否匹配、phandle 是否成环及驱动是否编入，不能无限加打印掩盖依赖缺失。
</details>

<details>
<summary>8. I2C 传输失败时先看什么？</summary>

先核对器件供电、复位、地址、SDA/SCL 上拉和复用，再用逻辑分析仪确认地址与 ACK。区分 NACK、仲裁丢失、时钟超时和驱动自身错误；不要对不确定芯片运行可能写配置的扫描命令。
</details>

<details>
<summary>9. DMA-BUF 与 dma_alloc_coherent 有何不同？</summary>

前者用于跨设备/进程共享与导入导出，遵循 attach/map/fence/CPU access 契约；后者为单个设备提供一致映射。DMA-BUF 不自动定义可写时机，必须用所有权、同步和引用计数保证设备与 CPU 不并发踩同一缓冲。
</details>

<details>
<summary>10. 为什么 Android 驱动常通过 HAL 暴露能力？</summary>

HAL 提供稳定版本化接口、Binder 边界与策略控制，使 Framework 不直接依赖具体 `/dev` ABI。驱动仍通过标准内核接口管理硬件；HAL、VINTF、SELinux 与 init 共同约束权限和生命周期。
</details>

<details>
<summary>11. avc: denied 能否直接加 allow 了事？</summary>

不能。先读完整 scontext、tcontext、tclass 与 requested permission，确认是标签错误、接口错误还是策略缺口。加最小 allow 并审查 neverallow；不允许切 permissive、给宽泛域或 chmod 777 绕过。
</details>

<details>
<summary>12. KASAN、KCSAN、lockdep 各解决什么问题？</summary>

KASAN 抓越界、UAF 等内存访问错误；KCSAN 提示未同步的数据竞争；lockdep 检查锁顺序、IRQ 上下文和依赖环。它们互补，且都需要调试内核与可复现负载，最终仍需解释并修复根因。
</details>

### 附录 C 三套可复用驱动工程模板

模板只展示骨架，目标内核版本、子系统 API 与 DTS 绑定必须用实际源码验证。所有代码先在 QEMU 或个人开发板编译、加载与卸载，不复制到生产设备。

```c
/* 模板 1：devm + miscdevice + mutex + poll */
struct demo_dev {
        struct miscdevice misc;
        struct mutex lock;
        wait_queue_head_t wait;
        u32 value;
        bool removed;
};

static __poll_t demo_poll(struct file *file, poll_table *pt)
{
        struct demo_dev *dev = file->private_data;
        __poll_t mask = 0;

        poll_wait(file, &dev->wait, pt);
        mutex_lock(&dev->lock);
        if (dev->removed)
                mask |= EPOLLHUP;
        else
                mask |= EPOLLIN | EPOLLRDNORM;
        mutex_unlock(&dev->lock);
        return mask;
}

static const struct file_operations demo_fops = {
        .owner = THIS_MODULE,
        .open = demo_open,
        .read = demo_read,
        .poll = demo_poll,
};
```


```c
/* 模板 2：platform_driver + DTS + gpiod + threaded IRQ 骨架 */
static irqreturn_t demo_irq(int irq, void *data)
{
        struct demo_dev *dev = data;
        /* 只确认状态并唤醒可睡眠的线程化处理，不在硬 IRQ 中访问 I2C */
        return IRQ_WAKE_THREAD;
}

static irqreturn_t demo_thread(int irq, void *data)
{
        struct demo_dev *dev = data;
        bool asserted = gpiod_get_value_cansleep(dev->irq_gpio);

        if (asserted)
                return IRQ_HANDLED;
        return IRQ_NONE;
}

static int demo_probe(struct platform_device *pdev)
{
        struct demo_dev *dev;
        int ret;

        dev = devm_kzalloc(&pdev->dev, sizeof(*dev), GFP_KERNEL);
        if (!dev)
                return -ENOMEM;
        dev->irq_gpio = devm_gpiod_get(&pdev->dev, "irq",
                                       GPIOD_IN);
        if (IS_ERR(dev->irq_gpio))
                return PTR_ERR(dev->irq_gpio);
        mutex_init(&dev->lock);
        init_waitqueue_head(&dev->wait);
        ret = devm_request_threaded_irq(&pdev->dev,
                        gpiod_to_irq(dev->irq_gpio),
                        demo_irq, demo_thread,
                        IRQF_ONESHOT | IRQF_TRIGGER_FALLING,
                        dev_name(&pdev->dev), dev);
        return ret;
}
```


```c
/* 模板 3：I2C + regmap 传感器最小骨架 */
static const struct regmap_config demo_regmap = {
        .reg_bits = 8,
        .val_bits = 8,
        .max_register = 0x7f,
        .cache_type = REGCACHE_MAPLE,
};

static int demo_read_id(struct demo_dev *dev, u32 *id)
{
        int ret;

        ret = regmap_read(dev->map, DEMO_REG_ID, id);
        if (ret)
                return ret;
        if (*id != DEMO_CHIP_ID)
                return -ENODEV;
        return 0;
}

static int demo_probe(struct i2c_client *client)
{
        struct demo_dev *dev;

        dev = devm_kzalloc(&client->dev, sizeof(*dev),
                           GFP_KERNEL);
        if (!dev)
                return -ENOMEM;
        dev->map = devm_regmap_init_i2c(client, &demo_regmap);
        if (IS_ERR(dev->map))
                return PTR_ERR(dev->map);
        dev_set_drvdata(&client->dev, dev);
        return demo_read_id(dev, &dev->chip_id);
}
```


```make
# 目标内核源码树内的 Kconfig 片段示例
config DEMO_SENSOR
        tristate "Demo isolated I2C sensor"
        depends on I2C && REGMAP_I2C
        help
          Build the learning-only demo sensor driver.

# 对应 Makefile 片段：使用 Tab 缩进
obj-$(CONFIG_DEMO_SENSOR) += demo_sensor.o
```


#### R3 定向补强 · linux-android-driver-course

##### 结构图解：从引脚到应用请求
```text
┌──────────────────────────┐
│ 应用/框架：权限与业务     │
│          │               │
│          ▼               │
│ HAL 接口：设备语义        │
│          │               │
│          ▼               │
│ 内核驱动：寄存器/中断/锁  │
│          │               │
│          ▼               │
│ 总线与硬件：供电、时序    │
└──────────────────────────┘
```
- 这张图用于定位责任：应用不应直接写寄存器，驱动也不懂付费业务。 中断上半部只确认硬件并清来源，耗时处理放工作队列；共享缓冲区要写清所有权、缓存一致性、超时与取消。 休眠前后要停流、保存必要状态、释放引脚占用；设备树描述板级连接，不把频繁变化的策略散落在多个 DTS。
- SELinux 与权限决定谁可打开节点，但并非替代驱动内部长度与生命周期校验。 调试先看时钟、供电、复位、引脚复用，再查寄存器与后续管线，不把申请不到中断一律当驱动源码问题。

## 实战要点与随身工具箱

### 一、先把问题分层，再动手改代码

- 任何 bring-up 都按“电、时钟/复位、总线、驱动、用户态”顺序推进。 先量关键电源与复位时序，再确认 UART 能启动；I2C NACK 不先改 probe，而是先用逻辑分析仪确认地址和 ACK；probe 没进入就更不该怀疑寄存器读写。
- 每层都留下可重复证据，任何“改一下就好了”都要能解释改变了哪个物理量或时序，否则只是偶然成功。 一招验真：同时改变软件与接线后，必须恢复到原始硬件状态并只用已解释的最小变量复现结果，才算排除环境偶然性。

### 二、锁不是保护代码，而是保护不变量

- 写锁前先用一句话写出不变量：例如“sample 与配置在同一锁下原子更新”“设备对象在 open 到 release 间保持引用”。 再按执行上下文选锁：硬 IRQ 与进程共享用 spinlock 的 irqsave，进程长操作和可能睡眠用 mutex，读多写少指针表才考虑 RCU。
- 持锁期间不 copy_to_user、不等待硬件、不获取外层锁；lockdep 报环就调整设计，绝不静默关掉。 常见失误复盘时把调用栈、已持锁、等待锁与中断状态画在同一时间线上，通常比盯着最后一行报错更快找到环。

### 三、资源生命周期按反向栈清理

- probe/open/start 每成功一步，就在脑中登记“必须停止或释放什么”。 remove/close/error 按相反顺序执行：禁止新请求、停止硬件、关 IRQ、同步 work/timer、等 DMA、唤醒等待者、解除映射、释放对象。
- devm 能减少普通资源泄漏，但无法知道你的硬件是否仍在 DMA；因此先停止设备，再让 devm 或显式代码释放。 对 suspend 同样适用，恢复顺序必须与关闭反向且每步可失败回滚。

### 四、证据闭环：日志、工具与硬件一起说话

- 软件证据用串口全日志、`dmesg -wH`、ftrace、KASAN、lockdep 与 pstore；总线证据用 `logic analyzer`；电源和模拟质量用 `oscilloscope`；CPU 早期卡死才在个人开发板用 JTAG/kgdb。 每轮只改变一个变量并保存镜像与 DTB hash。
- 修复后用最小复现、并发/故障注入和长时间运行验证，结论写成“证据支持什么、还不能证明什么”，这样交接后别人也能复现，而不是只相信一句“已经好了”。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`DMA`** | Direct Memory Access | 直接内存访问：不占 CPU 直接外设↔内存搬数据 |
| **`HAL`** | Hardware Abstraction Layer | 硬件抽象层：屏蔽芯片差异给上层统一接口 |
| **`I2C`** | Inter-Integrated Circuit | 两根线（SDA/SCL）挂多颗传感器的短距总线 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`SELinux`** | Security-Enhanced Linux | Linux/Android 强制访问控制安全护栏 |
| **`GPIO`** | General-Purpose Input/Output | 单片机通用引脚，用来读按钮或控灯/继电器 |
| **`SPI`** | Serial Peripheral Interface | 比 I2C 更快但多用线的同步总线，屏幕/Flash 常用 |
| **`AIDL`** | Android Interface Definition Language | Android 跨进程调用服务的接口定义语言 |
| **`UART`** | Universal Async. Receiver/Transmitter | 双线串口（TX 发 / RX 收），打日志接模块必用 |
| **`SoC`** | System on Chip | 片上系统：一颗芯片集成 CPU/GPU/NPU 等模块 |
| **`CAN`** | Controller Area Network | 汽车和工业里抗干扰强、多设备共享的总线 |
| **`PWM`** | Pulse Width Modulation | 脉宽调制：靠快速开关调灯亮度/电机转速/舵机 |
| **`eBPF`** | Extended Berkeley Packet Filter | 不改内核源码就在 Linux 内核里抓监控/限流 |
| **`PCM`** | Pulse Code Modulation | 未压缩原始数字音频（最保真但体积大） |


### 精通级毕业验收项目与交付标准（Linux 内核与 Android 驱动开发实战：字符设备 / DTS / I2C / SPI / 屏显与 HAL（40 课 + 3 附录））

- **综合实战任务**：产出一条底层到上层的调试取证记录（编译产物、日志/抓包、权限策略与兼容性核验）。核心检验术语：`DMA`、`HAL`、`I2C`、`API`。
- **安全与边界红线**：涉及刷机与车载系统务必在测试台架操作，严禁影响实车行车安全。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 换版本或异常断连时能凭日志证据迅速定位属于哪一层责任 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 跳层盲改源码碰运气，破坏 CTS/VTS 或安全启动边界 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
