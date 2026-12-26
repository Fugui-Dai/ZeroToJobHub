## 附录六：Windows & macOS & Linux 三平台实战环境与命令对照手册

> 无论你用的是 **Windows 笔记本/台式机**、**Mac（Apple Silicon M 系列 / Intel）**，还是 **Linux（Ubuntu / Debian，官方整编 AOSP 首选！）**，都能照着这一章零阻碍练完全部课程！

### 1. 三平台能力总览（先避开最大坑！）

| 任务 | Windows | macOS（M1～M4 & Intel） | Linux（Ubuntu 22.04 / 24.04） |
| --- | --- | --- | --- |
| **看 AOSP 源码** | 浏览器 `cs.android.com` | 浏览器 `cs.android.com` | 浏览器 `cs.android.com` 或本地 `aidegen` |
| **写 App / 造 Bug / 刷算法** | 原生 **Android Studio + NDK** | 原生 **Android Studio + NDK** | 原生 **Android Studio + NDK** |
| **连手机抓日志 & `Perfetto`** | `platform-tools`（`adb`/`fastboot`） | `brew install --cask android-platform-tools` | `apt install adb fastboot` 或官方 `platform-tools` |
| **运行 Python 日志脚本** | `python` | `python3` | `python3` |
| **完整编译 AOSP 系统源码** | **WSL2 + Ubuntu**（源码放 `~/`，别放 `/mnt/c/`！）或云主机 | 官方已不再支持直接整编！请用 **云主机（推荐）** 或 **OrbStack/UTM 跑 Linux 虚拟机** | **原生完美支持！**（建议 32GB+ RAM、500GB SSD） |
| **USB 调试与 Pixel 刷机** | 装 **Google USB Driver** 后用 `fastboot` | 免驱动直接用（检查 USB-C 数据线） | 免装驱动，但需配 **`udev` 规则**（否则报 `no permissions`） |

### 2. 环境一键安装速查

#### Windows（PowerShell）
```powershell
# 1. 用 winget 一键安装常用工具（Windows 10/11 自带）
winget install Google.PlatformTools
winget install Python.Python.3.12
winget install Git.Git
winget install Google.AndroidStudio

# 2. 本地编 AOSP：装 WSL2 Ubuntu（管理员 PowerShell 执行后重启）
wsl --install -d Ubuntu-24.04

# 3. 限制 WSL2 内存防卡死：在 C:\Users\<用户名>\.wslconfig 写入：
# [wsl2]
# memory=24GB
# swap=16GB
```

#### macOS（Terminal / `zsh`）
```bash
# 1. 一键安装 adb / fastboot / Python / Git / Android Studio（需先装 Homebrew）
brew install --cask android-platform-tools
brew install --cask android-studio
brew install python git

# 2. 若提示 adb / fastboot 找不到，加入 ~/.zshrc：
echo 'export PATH="$HOME/Library/Android/sdk/platform-tools:$PATH"' >> ~/.zshrc
source ~/.zshrc

# 3. 查看 NDK 工具目录：
ls "$HOME/Library/Android/sdk/ndk"
```

#### Linux（Ubuntu 22.04 / 24.04，`bash`）
```bash
# 1. 安装基础工具与 AOSP 编译常用依赖
sudo apt update
sudo apt install -y git-core gnupg flex bison build-essential zip curl \
  zlib1g-dev libc6-dev-i386 x11proto-core-dev libx11-dev lib32z1-dev \
  libgl1-mesa-dev libxml2-utils xsltproc unzip fontconfig python3 \
  android-sdk-platform-tools-common

# 2. 把自己加入 plugdev 组，解决真机 adb 报 "no permissions"（重新登录生效）
sudo usermod -aG plugdev "$USER"
# （android-sdk-platform-tools-common 已自带常见手机 udev 规则；若仍无权限可重启 udev）
sudo udevadm control --reload-rules && sudo udevadm trigger

# 3. 调高文件描述符上限，防编译 AOSP 时报 "Too many open files"
ulimit -n 65536
```

### 3. 高频命令三平台对照表（PowerShell ↔ `zsh` ↔ `bash`）

| 干什么 | Windows PowerShell | macOS（`zsh`） | Linux（`bash`） |
| --- | --- | --- | --- |
| **查连接设备** | `adb devices` | `adb devices` | `adb devices` |
| **筛选报错日志（读文件）** | `Select-String -Path a.log -Pattern "ANR in\|FATAL" -Context 3,5` | `grep -nE -C 5 "ANR in\|FATAL" a.log` | `grep -nE -C 5 "ANR in\|FATAL" a.log` |
| **实时过滤日志** | `adb logcat -v threadtime \| Select-String "ActivityManager"` | `adb logcat -v threadtime \| grep "ActivityManager"` | `adb logcat -v threadtime \| grep "ActivityManager"` |
| **查顶层页面** | `adb shell dumpsys activity top \| Select-String "ACTIVITY"` | `adb shell dumpsys activity top \| grep ACTIVITY` | `adb shell dumpsys activity top \| grep ACTIVITY` |
| **录制 5 秒 Perfetto** | `adb shell perfetto -o /data/misc/perfetto-traces/d.trace -t 5s sched freq idle am wm gfx view binder_driver hal input; adb pull /data/misc/perfetto-traces/d.trace .` | `adb shell perfetto -o /data/misc/perfetto-traces/d.trace -t 5s sched freq idle am wm gfx view binder_driver hal input && adb pull /data/misc/perfetto-traces/d.trace .` | `adb shell perfetto -o /data/misc/perfetto-traces/d.trace -t 5s sched freq idle am wm gfx view binder_driver hal input && adb pull /data/misc/perfetto-traces/d.trace .` |
| **拉取 ANR 与墓碑** | `adb pull /data/anr/ .\anr\ ; adb pull /data/tombstones/ .\ts\` | `adb pull /data/anr/ ./anr/ && adb pull /data/tombstones/ ./ts/` | `adb pull /data/anr/ ./anr/ && adb pull /data/tombstones/ ./ts/` |
| **跑 Python 脚本** | `python parse_launch.py` | `python3 parse_launch.py` | `python3 parse_launch.py` |
| **还原 Native 崩溃** | `...\ndk\<版本>\ndk-stack.cmd -sym .\symbols -dump .\ts\tombstone_00` | `"$HOME/Library/Android/sdk/ndk/<版本>/ndk-stack" -sym ./symbols -dump ./ts/tombstone_00` | `"$HOME/Android/Sdk/ndk/<版本>/ndk-stack" -sym ./symbols -dump ./ts/tombstone_00` |
| **`llvm-addr2line` 目录** | `...\prebuilt\windows-x86_64\bin\llvm-addr2line.exe` | `.../prebuilt/darwin-x86_64/bin/llvm-addr2line` | `.../prebuilt/linux-x86_64/bin/llvm-addr2line` |
| **导出整机 `bugreport`** | `adb bugreport .\report.zip` | `adb bugreport ./report.zip` | `adb bugreport ./report.zip` |
| **进 Bootloader / 刷机** | `adb reboot bootloader; fastboot devices` | `adb reboot bootloader && fastboot devices` | `adb reboot bootloader && fastboot devices` |
| **查 `adb` 5037 端口占用** | `Get-NetTCPConnection -LocalPort 5037` | `lsof -i :5037` | `ss -tlnp \| grep 5037` |
| **查 USB 设备识别情况** | 设备管理器（看 Android Device） | `system_profiler SPUSBDataType` | `lsusb` |
| **给脚本加执行权限** | 不需要（按执行策略运行） | `chmod +x script.sh` | `chmod +x script.sh` |
| **防换行符踩坑（必设）** | `git config --global core.autocrlf input` | `git config --global core.autocrlf input` | `git config --global core.autocrlf input` |

> [!WARNING]
> **三平台头号避坑**：① **Windows** PowerShell 5.1 不支持 `&&` 连接命令，改用 `;`（或用 Git Bash）；② **macOS** 无法直接整编现代 AOSP，别在本地死磕；③ **Linux** 遇到 `adb devices` 显示 `no permissions` 时，检查 `plugdev` 用户组和 `udev` 规则，必要时 `sudo adb kill-server && adb start-server`！
