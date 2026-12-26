# 配套可运行 C++20 练习工程（Windows / macOS / Linux）

这里收录了《零基础 C++ 108 课全本》里的小作品、附录 B 全部 6 份手写经典源码，以及 SQLite / Linux `epoll` / macOS `kqueue` 示例。

## 快速编译运行

### Windows（Visual Studio 2026，旧版 2022 亦通用）
- 图形方式：打开 Visual Studio → **打开本地文件夹** → 选择本 `exercises` 目录 → 在顶部选目标（如 `01_hello_utf8.exe`）直接点运行！
- 命令行方式（打开 **x64 Native Tools Command Prompt for VS**）：
  ```powershell
  cmake -S . -B build
  cmake --build build --config Debug
  ctest --test-dir build -C Debug --output-on-failure
  ```

### macOS（macOS 26 Tahoe / Xcode 27，Apple Silicon M1–M4 或 Intel）
```bash
xcode-select --install   # 首次安装
brew install cmake ninja # 首次安装（CMake 4.x 兼容范围已配好 3.20...4.0）
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Debug -DENABLE_ASAN=ON
cmake --build build
ctest --test-dir build --output-on-failure
```
*(自动额外编出 macOS 专属 `14_kqueue_echo_macos`！)*

### Linux / WSL2（Ubuntu 26.04 LTS / 24.04 / Debian）
```bash
sudo apt update && sudo apt install -y g++ cmake ninja-build libsqlite3-dev
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Debug -DENABLE_ASAN=ON
cmake --build build
ctest --test-dir build --output-on-failure
```
*(自动额外编出 Linux 专属 `13_epoll_echo_linux` 与 `12_sqlite_demo`！)*

## 文件清单
- `01_hello_utf8.cpp` — 跨平台 UTF-8 Hello World（第 3、5 课）
- `02_calculator.cpp` — 简易命令行计算器（第 10 课）
- `03_guess_number.cpp` — `<random>` 猜数字游戏（第 12、38 课）
- `04_todo_persistent.cpp` — 带文件永久存档的待办清单（第 16、37 课）
- `05_mystring_rule5.cpp` — 五法则完整类 `MyString` + `copy-and-swap`（附录 B1）
- `06_simple_shared_ptr.cpp` — 简化版 `SimpleSharedPtr`（附录 B2）
- `07_lru_cache.cpp` — $O(1)$ `LRUCache`（附录 B3）
- `08_thread_pool.cpp` — 跨平台线程池 `ThreadPool`（附录 B4）
- `09_async_logger.cpp` — 双缓冲异步日志库 `AsyncLogger`（附录 B5）
- `10_spsc_ring_buffer.cpp` — 无锁 SPSC 环形缓冲区（附录 B6）
- `11_binary_io_and_utils.cpp` — 二进制读写、`bitset`、`from_chars`、`<=>`、`const` 指针、信号优雅退出
- `12_sqlite_demo.cpp` — SQLite 参数化防注入 + 事务批量插入（检测到 SQLite3 自动启用）
- `13_epoll_echo_linux.cpp` — Linux `epoll` 最小 TCP 回显服务器（仅 Linux 编译）
- `14_kqueue_echo_macos.cpp` — macOS `kqueue` 最小 TCP 回显服务器（仅 macOS 编译）
- `tests/test_basics.cpp` — GoogleTest 单元测试样例（加 `-DENABLE_GTEST=ON` 开启，首次需联网拉取 `v1.18.0`，最低 C++17）
- `starters/http_static_server_posix.cpp` — Linux/macOS 迷你 HTTP 静态文件服务器骨架（加 `-DENABLE_HTTP_STARTER=ON` 编译，防 `..` 路径穿越 + 优雅退出）
- `starters/qt_worker_app/` — 跨平台 Qt6 桌面窗口 + 后台线程防卡死起步工程（需本机安装 Qt6，独立用其目录内 `CMakeLists.txt` 构建）
- `.github/workflows/ci.yml` — GitHub Actions 三平台云端自动编译与测试（Ubuntu 26.04 GCC+ASan/UBSan、macOS 26 Clang+ASan/UBSan、Windows VS 2026 Debug；使用 `actions/checkout@v7`）
- `.gitignore` / `.gitattributes` / `.clang-format` — 开箱即用的 Git 仓库规范配置

## 开启 GoogleTest 与推送到 GitHub 云端自动编译
```bash
# 本地联网跑 GoogleTest 单测样例
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug -DENABLE_GTEST=ON
cmake --build build --parallel
ctest --test-dir build --output-on-failure

# 把本 exercises 目录直接推送到你的 GitHub 仓库后，会自动触发三平台 CI 验证！
git init
git add .
git commit -m "Initial C++20 exercises"
```
