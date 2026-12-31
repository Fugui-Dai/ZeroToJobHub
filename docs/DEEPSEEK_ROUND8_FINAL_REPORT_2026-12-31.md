# ZeroToJobHub 第八轮终审报告：STM32 40 课 + 4 附录与 MCU 生态补强

> 执行人：DeepSeek  
> 日期：2026-12-31  
> 结果：`R8-T1 ~ R8-T8` 全部完成；课程为 **40 课 + 4 附录 = 44 个 article**；`release_check.py --check-only` 与 `verify_hub.py` 最终均为 `PASS`。

## 1. 八项任务前后对照

| 任务 | 施工前 | 本轮完成后 | 证据位置 |
| --- | --- | --- | --- |
| R8-T1 前期警示 + 国产迁移 | 第 2/6/8 课未集中标明旧平台与旧工具链状态；无国产迁移课 | 补 F103、51/AVR、AC5、ST-LINK V2 克隆、SPL 的现状/替代/边界；新增第 33 课，含 GD32/AT32/APM32/CH32/RP2040/RP2350 选型、8 大迁移坑与 10 项清单 | `book.md:24`、`175`、`240`、`934` |
| R8-T2 调试与工具链 | 缺 RTT、CmBacktrace、PulseView 与 AC6/GCC 工程互转闭环 | 新增第 34 课，给 RTT 最小接入、CmBacktrace/`addr2line`、I2C/SPI/UART 抓波步骤与 AC6/CMake 对照 | `book.md:1009` |
| R8-T3 外置存储与掉电安全 | 缺 SPI NOR 分区、LittleFS 与 FlashDB 工程链路 | 新增第 35 课，给 W25Q64 4 KB 扇区/256 B 页约束、LittleFS 四回调、FlashDB KV/TSDB 分区、EasyFlash 迁移与 5 类掉电/写放大坑 | `book.md:1090` |
| R8-T4 RTOS 横向选型 | 以 FreeRTOS 为主，缺 RT-Thread/Zephyr 对比 | 新增第 36 课，给三套 RTOS 全维表、FreeRTOS→RT-Thread 概念映射、RT-Thread 与 Zephyr 最小任务代码及选型边界 | `book.md:1191` |
| R8-T5 低功耗蓝牙 MCU | 缺 nRF 与 ESP32 的场景/电流口径 | 新增第 37 课，给 nRF52840/nRF5340/nRF54L15 与 ESP32-C3/C6/S3 选型、Datasheet 条件化电流、CR2032 算式、PPK2 流程与 NCS 迁移警示 | `book.md:1287` |
| R8-T6 电机控制进阶 | 缺 FOC/SVPWM 采样时序与功率级保护链 | 新增第 38 课，给方波/正弦/FOC 对比、≤72 字符信号流、Clarke/Park 最小代码、PWM 中点采样、位置方案和死区/`BKIN`/母线泄放/低压限流红线 | `book.md:1351` |
| R8-T7 产测/批烧/防抄板 | 缺测试夹具、RDP 生命周期与 UID 挑战-应答 | 新增第 39 课，给夹具测试点与 JSON 结果、CubeProgrammer CLI、RDP L0/L1/L2（L2 不可逆）、明文 SWD 风险、UID+HMAC 与密钥边界 | `book.md:1448` |
| R8-T8 MISRA-C + 附录 D + 元数据 | 缺 10 组错/对代码、淘汰总表和 40 课口径 | 新增第 40 课 10 组反例/正例；新增附录 D 共 14 条状态表；修 `ISR` 错译；同步 40 课 + 4 附录并完成重建校验 | `book.md:1527`、`1802`、`1886` |

## 2. 关键技术与安全口径

- **淘汰不等于立即失效**：SPL、AC5、F103 默认新设计、51/AVR、nRF5 SDK、EasyFlash、ST-LINK V2 克隆、无保护 SWD、ISR 阻塞 `printf`、SPI NOR 高频裸写、C89 隐式写法、无签名 OTA、纯软件死区均明确给出状态、替代方案与遗留兼容边界。
- **RDP Level 2 为不可逆红线**：正文明确研发禁用；Level 1 的回归行为按具体 STM32 系列核对；RDP 不被误写成安全启动或固件签名。
- **FOC 安全顺序**：先限压限流、验证六路互补波形与硬件死区，再接电机；`TIMx_BKIN` 由硬件过流比较器触发，软件轮询不替代硬件刹车。
- **掉电安全边界**：配置/高频日志默认采用 LittleFS + FlashDB，而不是让 FatFS 直接在 SPI NOR 上无事务写入；LittleFS 挂载失败不得自动格式化。
- **授权边界**：96-bit UID 不是秘密；设备只持按 UID 派生的密钥，主密钥留在服务器/HSM，挑战-应答防静态重放，不宣称对侵入式/故障注入绝对安全。
- **MISRA-C 边界**：10 项均为“错误示例（仅作反例）+ 正确示例”；规则版本、豁免和工具映射以 MISRA 官方及项目质量计划为准，不把 C11 等同于自动合规。

## 3. 官方资料核验

本轮只读检索并使用官方资料口径，未引入新的外部 CDN、脚本或依赖。核验页包括：

| 来源 | 核验用途 |
| --- | --- |
| ST 官方 STM32CubeProgrammer/STM32CubeMX 与读保护资料 | CLI 烧录/校验、选项字节、RDP Level 0/1/2 生命周期 |
| Arm 官方 AC5→AC6 migration 文档 | `armcc` 与 `armclang` 迁移、汇编与链接脚本核对 |
| Nordic 官方 Product Specification：nRF52840、nRF5340、nRF54L15 | 睡眠与 RX/TX 典型电流、nRF5 SDK Legacy 与 NCS 关系 |
| Espressif 官方 ESP32-C3 Datasheet | Deep-sleep、Wi-Fi 峰值与 BLE 协议差异；模组值仍需实测 |
| FlashDB 与 littlefs 官方仓库/文档 | KVDB/TSDB、四回调与块/页约束 |
| RT-Thread 官方文档、Zephyr 官方文档 | 设备框架、FinSH/MSH、Devicetree/Kconfig/west |
| MISRA 官方网站 | 规则版本、许可与合规边界说明 |

公开电流数字均写为“典型/Datasheet 条件”，并明确它们不是模组或 CR2032 整机寿命承诺。

## 4. 文件与体积

| 类型 | 文件 | 实测 |
| --- | --- | --- |
| 课程正文 | `courses/stm32-hal-rtos-baremetal-course/chapters/book.md` | 158,958 bytes；40 课 + 4 附录 |
| 课程元数据 | `courses/stm32-hal-rtos-baremetal-course/course.json` | 标题、短标题、副标题同步 40 课 + 4 附录 |
| 课程 HTML | `courses/stm32-hal-rtos-baremetal-course/STM32裸机_HAL_LL与FreeRTOS固件开发精通教程.html` | 283,882 bytes；44 article；`.prereq-card=1`、挂件 `1`、起源卡 `1` |
| 清单 | `data/courses.manifest.json` | 仅目标课 title/short_title/summary/lessons/meta_tag 同步；未改 tracks/order/roadmaps/prereq_level |
| 目录生成物 | `data/catalog.js`、`data/catalog.json`、`data/course-details.js`、`data/search-index.js` | `build_catalog.py` 生成；353 门、11,432 节 |
| 首页同步 | `index.html` | 仅 `statTotalLessons=11,432` 与 `catalog.js?v=21c69fb0` |
| 检查点 | `docs/deepseek_round8_state.json` | `DONE`，8 项 done 与 Triple-Pass 指标已留痕 |
| 本报告 | `docs/DEEPSEEK_ROUND8_FINAL_REPORT_2026-12-31.md` | 当前文件 |

测量时课程目录增量为 **138,734 bytes（0.132 MB）**；含本报告写入后的全仓增量约为 **151,955 bytes（0.145 MB）**，均低于 `0.8 MB` 红线。课程 HTML 未增加内联 WebP 图，原有全局 329 张图解保持。

## 5. Triple-Pass 自检

### Pass 1：施工与结构

- 源文章计数：`lessons=40`、`appendices=4`、`total=44`。
- HTML 的 `cards=toc=total=44`，`.prereq-card=1`，`stm32_rtos_lab` 挂件 `1`，目标课 `&lt;!--` 泄漏 `0`。
- 8 节均含：目的、核心原理/选型、最小代码/命令、错/对坑点、淘汰/版本警示、自查验收；代码围栏成对。
- 第 33–40 课连续，旧附录 A/B/C 自然顺延为 `lesson-41..43`，附录 D 为 `lesson-44`。

### Pass 2：技术准确与安全

- Appendix D 表体 `14` 行，覆盖任务单要求的 `11+` 条；每行都有状态、原因、现代替代、遗留建议、核验日期。
- 第 40 课 `错误示例（仅作反例）=10`、`正确示例=10`；没有把错误示例当推荐代码。
- ASCII 框图最大有效行宽 `55` 字符，满足 `≤72`。
- 全文未出现真实账号、密钥、私钥、可执行凭据；无 `TODO/TBD/以后讲/待补`。
- 只读 18 门镜像/数据驱动课的 **398 个文件 SHA-256 变化 = 0**。

### Pass 3：资产、运行时与全站门禁

| 检查项 | 最终值 |
| --- | ---: |
| 全站 `ztjh-inline-illus` | 329 |
| 全站起源卡 | 353 |
| 全站默认展开 `ztjh-deepdive` | 72 / 72 |
| `unified-theme.css?v=20` | 353 个课程页，0 降级 |
| `reader-chrome.js?v=13` | 353 个课程页，0 降级 |
| 目标课可见注释泄漏 | 0 |
| 目标课 `.prereq-card` / 挂件 | 1 / 1 |
| 只读镜像课变化 | 0 |
| 课程目录体积增量 | 138,734 bytes（0.132 MB） |
| 全仓体积增量 | 约 151,955 bytes（0.145 MB，含本报告） |
| `release_check.py --check-only` | PASS |
| `verify_hub.py` | PASS |

## 6. 最终命令与原始输出

内容冻结后的实际收尾顺序：

```powershell
python -B -X utf8 E:\ZeroToJobHub\scripts\inject_origins.py
python -B -X utf8 E:\ZeroToJobHub\scripts\build_catalog.py
python -B -X utf8 E:\ZeroToJobHub\scripts\release_check.py --check-only
python -B -X utf8 E:\ZeroToJobHub\scripts\verify_hub.py
```

```text
[OK] inject_origins: updated=0 / 353, missing=0
[OK] courses=353 (IT=216, hobby=137), lessons=11432, total_size=98.6MB, catalog.js=580.8KB, course-details.js=562.6KB, search-index.js=1593.4KB (17138 headings)
[OK] CSS brace balance verified (4 files)
[OK] JS syntax verified (5 files)
[OK] release_check --check-only passed
```

首次 `verify_hub.py` 仅报首页静态 `statTotalLessons` 未同步；按收尾规则同步总课数和目录哈希后，最终输出为：

```text
Verified HTML files scanned: 665
Courses: 353 (IT=216, hobby=137), Lessons=11432, Size=98.6MB
Unique done keys: 353 / 353
External scripts: 0, gstatic remnants: 0
Scratch source path absent on this Windows user (skipped); mirrored courses intact in courses/: 17/17
PASS: ZeroToJobHub static portal passed all checks!
```

## 7. 未实测边界与声明

- 本报告只证实静态构建、结构、资产守恒与全站门禁；未执行真实 STM32/nRF/电机功率板烧录、示波器差分测量、PPK2 电流测量或 RDP 不可逆实机演练。代码是最小教学片段，落地必须按具体料号数据手册、参考手册与勘误表验证。
- 未打开浏览器或网页；仅用命令行只读获取公开官方资料。
- 未新建或保留任何测试文件。
- **未执行 `git add`、`git commit`、`git push`、`git reset --hard`。**

R8-T1 ~ R8-T8 全部完成并完成三次自检，请 PM 终审
