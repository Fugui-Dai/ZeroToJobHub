# 【总任务标题】ZeroToJobHub 第八轮自治轮询：MCU 体系 8 大实战补强与「已替代/已淘汰」标注（R8-T1 ~ R8-T8）

> 用法：直接复制下面代码块转发给 **DeepSeek**。它会按 **R8-T1 → R8-T8** 连续自治轮询 **1–2 小时**，自行核实官方资料、施工、**强制完成 3 次独立自检**，全部完成后一次性通知你找我终审。（注意：勿与 Round 6 / Round 7 并行写 `data/courses.manifest.json`。）

```markdown
# 【总任务：ZeroToJobHub 第八轮 · MCU 8 大补强 + 已替代/淘汰标注（R8-T1 ~ R8-T8 · 强制三次自检 · 零口水话）】

你是 E:\ZeroToJobHub 的执行开发（DeepSeek）。开工前必读以下 3 份文件：
1. E:\ZeroToJobHub\docs\COURSE_AUTHORING_STANDARD.md
2. E:\ZeroToJobHub\docs\DEEPSEEK_ROUND8_MCU_EXPANSION_MASTER_ORDER_2026-12-31.md（完整规格、11+ 条已替代/已淘汰清单、安全红线与 Triple-Pass 自检）
3. E:\ZeroToJobHub\docs\deepseek_round8_state.json（8 个具名任务与资产保活基线）

【执行模式：全程自治轮询 1–2 小时，严禁中途停下问我！】
唯一主修改课程：stm32-hal-rtos-baremetal-course（32 课 + 3 附录 -> 40 课 + 4 附录，共 44 节）。每节零口水话，固定结构：目的 → 原理/选型表 → 最小可运行代码/命令 → 错/对坑点表 → 已替代/已淘汰警示（如适用）→ 自查验收。ASCII 框图单行 ≤ 72 字符！每批必过 Pass 1（核实资料+施工）-> Pass 2（技术正确+11+条淘汰标注齐全+无旧技术当默认）-> Pass 3（articles=44、cards==toc==total、prereq-card=1、v20/v13 未降级、0 &lt;!-- 泄漏、inline_illus=329、origin_cards=353、ztjh-deepdive open=72、增量 ≤ 0.8 MB）：

- 【R8-T1｜前期课已替代警示补标（L2/L6/L8）+ 新增第 33 课国产替代迁移】：在 L2 标 F103/51/AVR 定位、L6 标 AC5/ST-LINK V2、L8 标 SPL 已停更；新增第 33 课覆盖 GD32/AT32/APM32/CH32(RISC-V)/RP2040-RP2350 差异与 8 大迁移坑。
- 【R8-T2｜新增第 34 课：调试与工具链进阶】：SEGGER RTT、CmBacktrace、逻辑分析仪抓 I2C/SPI、Keil MDK (AC6 替代 AC5) 与 CMake/GCC 工程对照。
- 【R8-T3｜新增第 35 课：外置存储与掉电安全】：W25Qxx SPI Flash、LittleFS、FatFS 与 FlashDB（标明 EasyFlash 已迁 FlashDB），4 回调骨架与 5 大掉电坑。
- 【R8-T4｜新增第 36 课：RTOS 横向选型】：FreeRTOS vs RT-Thread（FinSH/外设框架对照）vs Zephyr（Devicetree/west）全维比较。
- 【R8-T5｜新增第 37 课：超低功耗蓝牙 MCU】：nRF52/53/54 vs ESP32 功耗选型、CR2032 续航估算（显式标 nRF5 SDK 已替代 -> nRF Connect SDK）。
- 【R8-T6｜新增第 38 课：电机控制进阶】：FOC、SVPWM、电流采样时机、无感/编码器与防炸管安全红线（死区/BKIN/低压限流）。
- 【R8-T7｜新增第 39 课：产测、批量烧录与防抄板】：夹具测试点、CubeProgrammer CLI/J-Flash、RDP L0/L1/L2（标明 L2 不可逆锁死、明文 SWD 出厂为高风险废弃做法）与 UID 授权。
- 【R8-T8｜新增第 40 课 MISRA-C + 附录 D 已替代总表 + 标题同步与全站校验报告】：MISRA-C 10 条必背红线错对代码；原附录 A/B/C 顺延为 lesson-41..43，新增附录 D（lesson-44）汇总 11+ 条已替代/已淘汰技术总表；同步 course.json 与 manifest 标题为「40 课 + 4 附录」；重建 HTML 后跑 inject_origins.py -> build_catalog.py -> release_check.py --check-only -> verify_hub.py（PASS），写 E:\ZeroToJobHub\docs\DEEPSEEK_ROUND8_FINAL_REPORT_2026-12-31.md，最后一次性通知我「R8-T1 ~ R8-T8 全部完成并完成三次自检，请 PM 终审」。

【绝对红线（一票否决）】
1. 严禁修改 embedded-course 及全部 18 门镜像/数据驱动课与 scratch 原目录！
2. 严禁把 SPL / AC5 / nRF5 SDK / EasyFlash / 明文 SWD / 51·AVR 写成现代默认推荐！
3. 严禁 git add/commit/push/reset --hard、严禁开浏览器、严禁建测试文件、严禁降级 unified-theme.css?v=20 / reader-chrome.js?v=13、严禁产生 &lt;!-- 泄漏！
```
