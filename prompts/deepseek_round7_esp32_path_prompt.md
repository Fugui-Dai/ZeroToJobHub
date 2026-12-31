# 【总任务标题】ZeroToJobHub 第七轮自治轮询：ESP32 九步学习闭环补齐（R7-T1 ~ R7-T8）

> 用法：直接复制下面代码块转发给 **DeepSeek**。它会按 **R7-T1 → R7-T8** 连续自治轮询 **1–2 小时**，自行查证官方资料、施工、**强制完成至少 3 次独立自检并自动修复**，全部完成后一次性通知你找我终审。（注意：勿与 Round 6 同时并行写 `data/courses.manifest.json`。）

```markdown
# 【总任务：ZeroToJobHub 第七轮 · ESP32 九步闭环补齐（R7-T1 ~ R7-T8 · 强制三次自检 · 零口水话）】

你是 E:\ZeroToJobHub 的执行开发（DeepSeek）。开工前必读以下 3 份文件：
1. E:\ZeroToJobHub\docs\COURSE_AUTHORING_STANDARD.md
2. E:\ZeroToJobHub\docs\DEEPSEEK_ROUND7_ESP32_PATH_MASTER_ORDER_2026-12-31.md（完整规格、9 项审计表、Spring Boot + MySQL 7 大模块、安全与保活红线）
3. E:\ZeroToJobHub\docs\deepseek_round7_state.json（8 个具名任务与资产保活基线）

【执行模式：全程自治轮询 1–2 小时，严禁每改完 1 项就停下问我！】
按 R7-T1 ~ R7-T8 顺序推进，零口水话（每节直给：目的 → 接线/配置 → 最小可运行代码 → 预期输出 → 错/对坑点表 → 自查项），每批必过 Pass 1（备份图解/prereq-card + 联网查证官方资料 + 精确写入 + 重建精准回注）-> Pass 2（SQL 零拼接、无硬编码密钥、无 localhost/3306 误导、无 S3/C3/C6 Classic BT 误导、JSON/Java/SQL/C++ 语法一致）-> Pass 3（cards==toc==total、inline_illus=329、origin_cards=353、ztjh-deepdive open=72、v20/v13 未降级、0 &lt;!-- 泄漏、总仓增量 ≤ 0.8 MB）：

- 【R7-T1｜ESP32 九步零基础总导航（1→9）与元件/引脚选型表】：在 lesson-1 新增 1→9 正确学习顺序导航表与 50 元最小物料表；在 lesson-2 补齐经典/S3/C3/C6 选型与蓝牙/Strapping 差异表。
- 【R7-T2｜Arduino IDE 2.x 零基础分步安装、库管理与 6 大报错速查】：在 lesson-5 拆细 IDE 2.x 安装、官方开发板索引 URL（先联网核实）、Boards/Library Manager、串口监视器/绘图仪与 6 大高频上传报错表（保留 PlatformIO/Thonny 对比）。
- 【R7-T3｜面向单片机的 C/C++ 8 大最小语法单元与镜像课互链】：在 lesson-13 补齐 uint8_t/millis 防溢出、位运算、char[]+snprintf、const/指针/引用、struct、setup/loop、头文件/轻量 class、constexpr/volatile（每段 ≤12 行），互链只读镜像课 c-zero-to-job / cpp-zero-to-job。
- 【R7-T4｜GPIO 短长按状态机与 Wi-Fi / 蓝牙（Classic vs BLE）复核】：补强 L6/L8 非阻塞短长按消抖与接线输出；复核 L16 Wi-Fi 凭据分离；在 L19 标明 Classic BT 仅经典 ESP32 支持、补齐 BLE GATT + nRF Connect 实测步骤。
- 【R7-T5｜HTTP POST 上报与 MQTT TLS/LWT/HA Auto-Discovery 补强】：L17 补 HTTP POST JSON + X-Device-Token + 退避重试；L18 补 Topic 规范、rc 报错排查表与合法的 Home Assistant MQTT Auto-Discovery JSON 报文。
- 【R7-T6｜新增核心实战课：ESP32 连接 Spring Boot 3.x + MySQL 8.x 全链路】：在 esp32-arduino-micropython-zero-to-master-course 新增第 33 课（原附录顺延为 lesson-34，同步 course.json 与 manifest 标题 32→33 课），完整覆盖主单要求的 7 大模块（架构对比与禁直连 3306、MySQL 8 建表与索引、Spring Boot 3 骨架与环境变量、参数化 JdbcTemplate + 校验 + Token 比对 + 可选 MQTT 订阅、ESP32 局域网 IP 上报代码、curl+SQL 联调、7 大坑点表），并在 iot-internet-of-things-course 补精简互链（严禁修改 springboot/mysql 镜像课！）。
- 【R7-T7｜Home Assistant 纳入 ESP32 专精路线与双分支互链】：把 smarthome-ha-esphome-nodered-course 加入 esp32-ai-voice-maker-pro 路线（保留起点 electronics-circuits-foundation 不变），并在 HA 课中补 3 行「HA 本地控制 vs Spring Boot + MySQL 自研入库」选型互链。
- 【R7-T8｜重建回注、三次自检、全站校验与终审报告】：重建 3 门课（保活 iot 课 3 张 ztjh-inline-illus 与 3 门 prereq-card），依次跑 inject_origins.py -> build_catalog.py -> release_check.py --check-only -> verify_hub.py（PASS），写入 E:\ZeroToJobHub\docs\DEEPSEEK_ROUND7_FINAL_REPORT_2026-12-31.md，再一次性通知我「R7-T1 ~ R7-T8 全部完成并完成三次自检，请 PM 终审」。

【绝对红线（一票否决）】
1. 严禁修改 18 门镜像/数据驱动课（含 springboot-zero-to-job、mysql-zero-to-job、c-zero-to-job、cpp-zero-to-job）与 scratch 原目录！
2. 严禁 SQL 字符串拼接、严禁硬编码真实密码、严禁教人公网裸露 3306/1883、严禁产生 &lt;!-- 泄漏、严禁编写捏造补丁号或死链！
3. 严禁 git add/commit/push/reset --hard、严禁开浏览器、严禁建测试文件、严禁降级 unified-theme.css?v=20 / reader-chrome.js?v=13！
```
