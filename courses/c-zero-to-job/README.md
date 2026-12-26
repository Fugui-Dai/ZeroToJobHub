# C 语言零基础到就业完整学习包

这是一个面向**完全零基础**、直达**具备求职能力**的离线 C 语言完整学习仓库。

## 目录结构
- **[index.html](index.html)** — **主力学习入口！** 单文件离线交互式网页教程（含目录、深浅主题、搜索、筛选、本地打卡进度保存、导出/导入进度、5 张 SVG 图解、代码块复制、折叠答案）。
- **[C_Zero_To_Job_Course.md](C_Zero_To_Job_Course.md)** — 同款完整教程 Markdown 原稿（113 课 + 附录 A～I，含 Windows/macOS/Linux 三平台第一天上手卡与 3 类人群计划）。
- **[cheatsheet.html](cheatsheet.html)** — **一页打印版 C 语法速查卡**（浏览器按打印，横版 A4 刚好一张纸放桌边）。
- **[examples/](examples/)** — 10 个独立可编译运行的 C 示例 + **`build_windows.ps1`**（Windows）/ **`build_mac_linux.sh`**（macOS / Linux / WSL2）一键脚本。
- **[projects/http_server/](projects/http_server/)** — 项目 1 完整骨架：Linux/WSL2 `epoll + 线程池 + 状态机` 高并发迷你 HTTP 服务器。
- **[projects/env_monitor/](projects/env_monitor/)** — 项目 2 完整骨架：纯 C11 可在 PC 仿真的智能环境监测终端（含滤波、离线缓存、消抖、CRC16、双区 OTA 自动回滚）。
- **[docs/board_quickstart_stm32_esp32.md](docs/board_quickstart_stm32_esp32.md)** — 方向 A 专属：ESP32 与 STM32 开箱到点灯手把手步骤。

## 快速开始
1. 双击打开 `index.html`，从 **第 1 课** 开始，按 **附录 C** 配好 Windows（MSYS2 + WSL2）或 macOS（Xcode CLT + `lldb`）环境。
2. 顺手打印一张 `cheatsheet.html` 放桌边。
3. 边学边进 `examples/` 和 `projects/` 亲手编译、改代码、跑 ASan！
