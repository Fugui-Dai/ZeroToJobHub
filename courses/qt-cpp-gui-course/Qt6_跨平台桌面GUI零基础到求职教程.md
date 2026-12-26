# Qt 6 跨平台桌面 GUI 零基础到求职完整教程（Win / macOS / Linux 三端）

> **官方下载、环境安装与权威文档直链**（适配基线：`Qt 6 · C++ / QML` · 核验 `2026-12`）：[Qt 开源版下载](https://www.qt.io/download-open-source) · [CMake 官网](https://cmake.org/download/) · [CLion 官网](https://www.jetbrains.com/clion/download/) · [VS Code 官网](https://code.visualstudio.com/download)  
> *安全提示：一律从上方 `https://` 官网或官方 GitHub Releases 下载，拒绝第三方高速下载站与破解包；安装路径避免中文与空格，版本参数以官方最新文档为准。*

想做一套 **一次编写、同时跑在 Windows、macOS、Linux** 上的原生桌面软件（工业上位机、音视频工具、仪器控制台、医疗/车机界面）？**Qt 6** 是这个领域的常青树。

> **与项目内已有课程的衔接**：建议先具备基础 C++ 视野——如遇到指针、类、容器卡壳，随时回查 **[C++ 入门到求职（108 课）](../cpp-zero-to-job/cpp_full_course.html)**；本课聚焦 **Qt 6 工程化、信号槽、界面、并发、打包与求职**。

## 阶段一：三端 Qt 6 环境与 CMake 工程（第 1–5 课）

### 第 1 课：Qt 6 是什么？Widgets 与 QML 怎么选？`【零基础必修】`
用“装修房子”打比方：**Qt** 是一整套跨平台“精装积木库”（不只画按钮，还管网络、数据库、串口、多媒体、多线程）。两套 UI 路线：
- **Qt Widgets（传统桌面控件）**：像组装写字楼标准隔断——工业上位机、仪器仪表、企业后台工具首选；
- **QML / Qt Quick（声明式动画界面）**：像做现代交互展厅——车机、智能家居屏、炫酷流体动效首选。

> ⚠️ **选型与许可提醒**：商用闭源产品使用 Qt 前必须仔细核查 **LGPL v3 / GPL / 商业许可** 义务（如动态链接、可替换库等；具体以 Qt 官方最新许可条款为准）。

**5 分钟练习**：为“串口调试助手”和“车机仪表盘”各选一种 Qt UI 路线并说明理由。
<details>
<summary>自测：Qt 6 默认推荐用哪套构建工具代替老旧的 qmake？</summary>
CMake（Qt 6 已全面以 CMake 为主构建系统）。
</details>
### 第 2 课：Windows / macOS / Linux 三端安装 Qt 6 与 Qt Creator`【零基础必修】`
- **Windows**：用 Qt 官方在线安装器（或 `aqtinstall`），推荐勾选 **Qt 6 LTS + MinGW 或 MSVC 2022（二选一保持统一）+ CMake + Ninja + Qt Creator**。
- **macOS**：`brew install qt cmake ninja`（或用官方安装器配 Xcode Command Line Tools）；注意 Apple Silicon 路径通常在 `/opt/homebrew/opt/qt`。
- **Linux（Ubuntu/Debian）**：`sudo apt install -y build-essential cmake ninja-build qt6-base-dev qt6-tools-dev qtcreator`（完整 QML/多媒体按需补对应 `qml6-module-*` 包）。

> ⚠️ **Windows 编译经典坑**：MinGW 编出的库与 MSVC 编出的库**二进制不兼容**！选定 Kits（编译器套件）后，所有第三方 C++ 库都必须用同一套编译器编译。

**5 分钟练习**：在你的系统里确认 `cmake --version` 与 Qt Creator Kits 均为绿钩可用。
<details>
<summary>自测：Linux 下装了 `qt6-base-dev` 后还缺 QML 控件怎么办？</summary>
按报错包名补装对应的 Qt 6 开发包（如 `qt6-declarative-dev`）。
</details>
### 第 3 课：看懂最小 `CMakeLists.txt` 与第一个 Qt 窗口`【零基础必修】`
```cmake
cmake_minimum_required(VERSION 3.16)
project(HelloQt LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_AUTOMOC ON)
find_package(Qt6 REQUIRED COMPONENTS Widgets)
qt_add_executable(HelloQt main.cpp)
target_link_libraries(HelloQt PRIVATE Qt6::Widgets)
```
**`CMAKE_AUTOMOC ON` 是灵魂**：它会自动调用 Qt 的 **MOC（元对象编译器）**，让 `Q_OBJECT`、信号与槽魔法生效。

> ⚠️ **新手高频坑**：加了 `Q_OBJECT` 宏却忘了重新跑 CMake configure，或者把 `.cpp/.h` 写漏进 `qt_add_executable`，导致一串 `undefined reference to vtable`。

**5 分钟练习**：新建一个最小 `QApplication` + `QPushButton` 窗口并运行出“点击我”。
<details>
<summary>自测：Qt 程序里 `return app.exec();` 在干什么？</summary>
启动**事件循环**，让窗口持续活着等待鼠标、键盘、定时器与网络消息。
</details>
### 第 4 课：Qt 对象树（自动防内存泄漏）`【核心必学】`
C++ 新手最怕 `new` 了忘 `delete`。Qt 给 `QObject` 发明了**父子对象树**：创建按钮时写 `new QPushButton("OK", parentWidget)`，一旦父窗口被销毁，Qt 会**自动顺藤摸瓜 `delete` 所有子对象**！

> ⚠️ **致命踩坑**：**栈对象（局部变量）绝不能随便挂到长寿命父对象名下**，否则可能被 `delete` 两次直接崩溃！口诀：`new` 出来的交给父对象管；栈上的自己管生命周期。

**5 分钟练习**：画一棵 `MainWindow → CentralWidget → QVBoxLayout → QPushButton` 的父子所有权图。
<details>
<summary>自测：`new QLabel("Hi", this)` 需要在析构函数手动 `delete` 吗？</summary>
通常不需要，`this` 销毁时对象树会自动回收它。
</details>
### 第 5 课：信号与槽（Signals & Slots）核心机制`【核心必学】`
生活类比：门铃（Signal 信号）一响，屋里人去开门（Slot 槽）——门铃**根本不用认识**是谁来开门，这就是**低耦合事件通信**。现代 Qt 6 推荐编译期安全的函数指针写法：
```cpp
connect(btn, &QPushButton::clicked, this, &MainWindow::onBtnClicked);
// 或直接配 Lambda
connect(btn, &QPushButton::clicked, this, [this]() { label->setText("已点击"); });
```

> ⚠️ **老教程避坑**：别再抄 `SIGNAL(clicked())` / `SLOT(...)` 字符串旧写法！拼错一个字母编译不报错，运行时才静默失效。

**5 分钟练习**：把按钮 `clicked` 信号连到槽函数实现计数 +1。
<details>
<summary>自测：在 Lambda 里捕获 `this` 并传给 `connect` 第 3 参数 `context` 有什么好处？</summary>
当接收者 `this` 被销毁时，Qt 会自动断开连接，防止触发悬空指针崩溃。
</details>
## 阶段二：Widgets 布局、常用控件与数据模型（第 6–12 课）

### 第 6 课：布局管理器（Layout）告别绝对坐标`【核心必学】`
绝不要用 `move(120, 80)` 写死像素位置！换个 4K 高分屏或 macOS 字体就会挤成一团。掌握四大金刚：`QHBoxLayout`（横排）、`QVBoxLayout`（竖排）、`QGridLayout`（网格）、`QFormLayout`（表单），配 `addStretch()` 弹簧留白。

> ⚠️ **三端差异**：不同系统默认按钮高度和字体渲染宽度不同，使用 Layout + `sizePolicy` 才能在 Win/macOS/Linux 全不截断。

**5 分钟练习**：用嵌套 `QVBoxLayout` + `QHBoxLayout` 搭一个登录框，拖动窗口缩放检查不重叠。
<details>
<summary>自测：为什么在 `QMainWindow` 直接 `setLayout()` 不生效？</summary>
`QMainWindow` 必须先 `setCentralWidget(widget)`，再给那个中心部件设置布局。
</details>
### 第 7 课：常用字符串与容器（`QString`、`QByteArray`、`QList`）`【核心必学】`
- `QString`：原生 UTF-16 国际字符串，轻松处理中文与拼接 `QString("用户 %1 得分 %2").arg(name).arg(score)`；
- `QByteArray`：原始字节流，串口通信、TCP 协议、文件二进制必备；
- `QStringList`、`QMap` / `QHash`、`QDateTime`、`QElapsedTimer`。

> ⚠️ **乱码坑**：中文源码文件统一存 **UTF-8**；读取外部 GBK 文件时明确指定编码转换，避免跨平台乱码。

**5 分钟练习**：用 `QString::arg()` 拼一条带时间戳的日志行。
<details>
<summary>自测：发送二进制串口指令应该用 `QString` 还是 `QByteArray`？</summary>
`QByteArray`，避免字符编码转义破坏原始字节。
</details>
### 第 8 课：主窗口框架、菜单栏、工具栏、状态栏与对话框`【核心必学】`
熟悉 `QMainWindow` 三件套（`menuBar()`、`addToolBar()`、`statusBar()`）与常用标准弹窗：`QMessageBox`（确认/警告）、`QFileDialog`（选文件/目录）、`QInputDialog`。

> ⚠️ **体验坑**：在槽里连续弹模态对话框会打断工作流；普通状态提示优先放 `statusBar()->showMessage("已保存", 3000)`。

**5 分钟练习**：给记事本 Demo 加上“打开文件（`QFileDialog`）”和“退出前未保存确认（`QMessageBox`）”。
<details>
<summary>自测：为什么不要用 `QFileDialog` 时把路径写死为 `"C:\\Users\\..."`？</summary>
macOS 和 Linux 根本没有盘符，应使用 `QStandardPaths::writableLocation(...)` 获取各系统标准目录。
</details>
### 第 9 课：Model / View 架构（`QTableView` + 自定义模型）`【进阶精通】`
小数据（几百行）用 `QTableWidget` 很快；一旦上万行实时数据刷新，必须切 **`QAbstractTableModel` + `QTableView`**——视图只向模型要“屏幕当前看得见的那 30 行”，丝滑不卡顿。

> ⚠️ **性能坑**：每改一个单元格都发 `layoutChanged()` 会让整张表重绘；精准发 `dataChanged(topLeft, bottomRight)`！

**5 分钟练习**：简述 MVC/Model-View 中数据与界面分离的 2 个好处。
<details>
<summary>自测：展示 10 万条日志记录优先选 `QTableWidget` 还是 `QTableView`？</summary>
`QTableView` + 自定义模型（或只加载可视页）。
</details>
### 第 10 课：自定义绘制 `QPainter` 与事件过滤`【进阶精通】`
重写 `paintEvent(QPaintEvent*)` 用 `QPainter` 画波形图、仪表盘、自定义圆角卡片；理解鼠标/键盘/滚轮事件传递及 `eventFilter`。

> ⚠️ **死循环警告**：绝不要在 `paintEvent()` 里调用 `update()` 或修改触发重绘的属性！

**5 分钟练习**：画一个随进度值 `0~100` 变化颜色的自定义圆形进度环。
<details>
<summary>自测：请求控件重绘应调 `update()` 还是 `repaint()`？</summary>
常规优先 `update()`，它会合并多次刷新请求防止卡顿闪烁。
</details>
### 第 11 课：QSS 样式表与深浅色主题切换`【核心必学】`
QSS 类似简化版 CSS，可以统一给按钮、输入框、滚动条换皮肤：加载 `.qss` 文件（配合 Qt 资源系统 `qrc`）即可一键切换深浅色主题。

> ⚠️ **坑**：别在 50 个控件上各自硬编码 `setStyleSheet(...)`；集中维护一份主题文件，用 `objectName` 或动态属性 `class` 统一样式。

**5 分钟练习**：写一条圆角主按钮（含 `:hover` 与 `:pressed` 状态）的 QSS 规则。
<details>
<summary>自测：修改控件动态属性后 QSS 没立刻刷新怎么办？</summary>
调用 `style()->unpolish(w); style()->polish(w);` 重新应用样式。
</details>
### 第 12 课：配置持久化（`QSettings`）与国际化（`tr()`）`【核心必学】`
`QSettings("Org", "App")` 会自动把设置存到三端最合适的位置（Windows 注册表/INI、macOS plist、Linux `~/.config`）。界面文字养成套 `tr("保存")` 的习惯，后期配 `.ts/.qm` 即可无痛出多语言版。

**5 分钟练习**：保存并恢复窗口上次关闭时的大小与位置。
<details>
<summary>自测：想把配置直接存成随软件携带的 `config.ini` 怎么做？</summary>
构造 `QSettings("config.ini", QSettings::IniFormat)`。
</details>
## 阶段三：QML、多线程、网络与硬件通信（第 13–19 课）

### 第 13 课：QML / Qt Quick 入门（声明式 UI 与属性绑定）`【进阶精通】`
```qml
import QtQuick
import QtQuick.Controls

Window {
    width: 400; height: 240; visible: true
    property int count: 0
    Button {
        anchors.centerIn: parent
        text: "点了我 " + count + " 次"
        onClicked: count++
    }
}
```
理解“属性绑定”：`text` 自动跟着 `count` 刷新，零手动 `setText`！

> ⚠️ **常见坑**：在 QML 里写大量复杂业务算法；正确架构是 **C++ 管数据与算力，QML 专心画界面与动效**。

**5 分钟练习**：把上面按钮改成同时显示“点击次数是偶数/奇数”。
<details>
<summary>自测：QML 中把 C++ 对象暴露给界面的推荐现代宏是什么？</summary>
`QML_ELEMENT`（配合 `qt_add_qml_module`）。
</details>
### 第 14 课：多线程铁律（GUI 线程绝不能阻塞）`【核心必学】`
在按钮槽函数里 `sleep(5)` 或跑大循环，整个窗口瞬间变白显示“未响应”！**唯一铁律：只有主线程（GUI 线程）能操作界面控件；耗时任务丢给 `QThread`（推荐 `moveToThread` 模式）或 `QtConcurrent::run`，通过信号把结果发回主线程！**

> ⚠️ **致命崩溃**：在子线程里直接调用 `label->setText(...)` 属于未定义行为，轻则偶发闪退，重则必崩。

**5 分钟练习**：用 `moveToThread` 思路画出“UI 按钮发信号 → Worker 子线程执行 → 发进度信号回 UI”的时序图。
<details>
<summary>自测：`QThread` 的跨线程信号槽默认使用哪种连接类型？</summary>
`AutoConnection`（跨线程时自动转为 `QueuedConnection` 安全投递进目标线程事件队列）。
</details>
### 第 15 课：定时器、异步动画与防抖节流`【核心必学】`
掌握 `QTimer`（周期采样、单次延时 `QTimer::singleShot`）、搜索输入框防抖（停打字 300ms 再查）与实时曲线降频刷新（人眼 30–60fps 足够，别每秒重绘 5000 次）。

**5 分钟练习**：用 `QTimer` 实现一个开始/暂停/归零秒表。
<details>
<summary>自测：如果 `QTimer` 触发间隔设成 10ms 但槽函数跑了 50ms 会怎样？</summary>
主线程事件队列会持续积压导致界面卡死；需降低频率或移至后台线程。
</details>
### 第 16 课：网络编程（`QNetworkAccessManager` 与 TCP/UDP）`【核心必学】`
HTTP 请求用异步 `QNetworkAccessManager`（注意请求结束 `reply->deleteLater()` 防泄漏）；局域网设备通信用 `QTcpSocket` / `QUdpSocket`，**永远记住 TCP 是“字节流”不是“一条条完整消息”**，必须自定义包头长度或分隔符处理粘包/拆包！

**5 分钟练习**：向一个返回 JSON 的测试接口发 GET 请求并解析显示 `QJsonDocument`。
<details>
<summary>自测：TCP 接收时为什么可能一次 `readyRead()` 只收到半条 JSON？</summary>
TCP 无消息边界，数据包会被分片或合并到达，必须自己缓存并按协议头/换行拼包。
</details>
### 第 17 课：Qt SQL 与 SQLite 本地数据存储`【核心必学】`
使用 `QSqlDatabase` + `QSqlQuery` 参数绑定（`prepare` + `bindValue`），**坚决杜绝拼接 SQL 字符串防注入！** 批量插入时包裹 `transaction()` / `commit()`，速度能提升上百倍。

**5 分钟练习**：用 SQLite 存下 10 条历史日志并支持关键词模糊查询。
<details>
<summary>自测：多线程能共享同一个 `QSqlDatabase` 连接吗？</summary>
不行！Qt 规定每个连接只能在其创建的线程中使用。
</details>
### 第 18 课：串口通信（`QSerialPort`）与工业上位机套路`【看方向选学】`
Qt 上位机经典三件套：`QSerialPort` 枚举端口与收发 → **环形缓冲区**拼帧校验（CRC16）→ 后台解析数据 → 定时批量更新图表/日志。Windows 端口名形如 `COM3`，Linux 形如 `/dev/ttyUSB0`（需把用户加入 `dialout` 组），macOS 形如 `/dev/cu.usbserial-*`。

> ⚠️ **Linux 权限坑**：打开串口报 `Permission denied` 不是代码错，是当前用户没权限——`sudo usermod -aG dialout $USER` 注销重登即可。

**5 分钟练习**：列出 Win/macOS/Linux 三端串口设备命名差异。
<details>
<summary>自测：为何上位机协议里必须加帧头、长度和校验位？</summary>
防止电磁干扰、丢字节或半帧到达导致数值错位爆炸。
</details>
### 第 19 课：Qt Test 单元测试与常见内存/信号槽调试`【核心必学】`
用 `Qt::Test` 编写无界面与界面模拟测试（`QSignalSpy` 验证信号有没有按预期发出来、发了几次），结合 AddressSanitizer（ASan）在 macOS/Linux/MSVC 下抓野指针和越界。

**5 分钟练习**：为自己写的一个协议帧解析函数设计 2 条正常用例 + 2 条残缺帧用例。
<details>
<summary>自测：想验证某个类在指定操作后确实发出了信号，Qt Test 提供什么工具？</summary>
`QSignalSpy`。
</details>
## 阶段四：三端打包发布与求职进阶（第 20–24 课）

### 第 20 课：三端打包神器：`windeployqt` / `macdeployqt` / `linuxdeployqt``【核心必学】`
新手最尴尬：“在我电脑上跑得好好的，发给同事双击弹出 **找不到 `Qt6Core.dll`**！”
- **Windows**：构建 Release 后运行 `windeployqt YourApp.exe`，自动拷贝所需 DLL 与平台插件，再配 Inno Setup 做安装包。
- **macOS**：`macdeployqt YourApp.app -dmg` 生成独立 `.app` / `.dmg`（上架需签名公证）。
- **Linux**：使用 `linuxdeploy` / `AppImage` 或打包为 `.deb`。

> ⚠️ **发布铁律**：永远在**一台没装 Qt 的干净虚拟机**里双击测试打包产物！

**5 分钟练习**：确认你当前平台对应的 deploy 工具路径并跑 `--help`。
<details>
<summary>自测：为什么只发编译好的 `.exe` 给别人通常打不开？</summary>
默认动态链接了 Qt 库和 `platforms/qwindows.dll` 插件，目标机缺少这些依赖。
</details>
### 第 21 课：高分屏 DPI 缩放与三端细节打磨`【核心必学】`
Qt 6 默认开启高分屏缩放，但图标仍建议提供 **SVG 矢量图** 而不是低清 PNG；测试 100% / 125% / 150% / 200% 四档缩放与中英文字体回退。

**5 分钟练习**：检查自己的界面在 150% 缩放下是否有文字被裁切。
<details>
<summary>自测：位图 PNG 和矢量 SVG 做按钮图标哪个更抗 4K 缩放？</summary>
SVG（任意放大依然锐利清晰）。
</details>
### 第 22 课：跨平台 CI 自动编译思路（GitHub Actions）`【进阶精通】`
利用矩阵配置在云端同时编译 Windows / macOS / Linux 三个版本的 Release 产物并上传 Releases，彻底告别“手拿三台电脑分别打包”。

**5 分钟练习**：写下三端 CI 流水线的 4 个核心步骤（拉代码 → 装 Qt → CMake 构建测试 → deploy 打包）。
<details>
<summary>自测：为什么 CI 矩阵建议开启 Release 构建并跑 `ctest`？</summary>
提前暴露三端平台编译差异和未初始化变量等隐蔽问题。
</details>
### 第 23 课：Qt 高频面试题速通`【求职考证】`
重点吃透：信号槽底层原理（MOC 元对象 + `qt_metacall`）、5 种连接类型、`QObject` 对象树与线程亲和性、`event()` vs `eventFilter()`、Widgets 与 QML 选型、动态库依赖打包。

**5 分钟练习**：口头讲清“`DirectConnection` 和 `QueuedConnection` 的区别”。
<details>
<summary>自测：哪两种连接方式可以在“不阻塞发信号线程”的前提下安全更新主线程 UI？</summary>
`QueuedConnection`（以及跨线程时的 `AutoConnection`）。
</details>
### 第 24 课：毕业实战：跨平台串口/日志分析上位机`【求职考证】`
做一个能同时跑 Win/macOS/Linux 的完整项目：**数据源模拟/串口接入 + 后台线程解析 + SQLite 存历史 + `QTableView` 筛选 + 自定义 `QPainter` 实时波形 + QSS 深浅皮肤 + 一键打包**。这一个项目足矣打动绝大多数桌面/嵌入式上位机面试官！

**5 分钟练习**：画出你的上位机模块分层图（UI 层 / 业务服务层 / 通讯与存储层）。
<details>
<summary>自测：如果没有真实硬件串口，怎么开发和测试上位机？</summary>
在软件里做一个“模拟帧发生器”开关或使用虚拟串口工具联调，保证随时能演示。
</details>
## 附录

### 附录 A：三端构建与部署速查表
| 环节 | Windows | macOS | Linux (Ubuntu) |
| :--- | :--- | :--- | :--- |
| 构建生成器 | `-G Ninja`（配 MinGW/MSVC） | `-G Ninja` | `-G Ninja` |
| 打包工具 | `windeployqt` | `macdeployqt` | `linuxdeploy` / AppImage |
| 串口名示例 | `COM3` | `/dev/cu.usbserial-*` | `/dev/ttyUSB0` |
| 配置目录 | `%APPDATA%` / 注册表 | `~/Library/Preferences` | `~/.config/` |

### 附录 B：高频报错急救卡
| 报错特征 | 常见原因 | 解法 |
| :--- | :--- | :--- |
| `undefined reference to vtable` | 加了 `Q_OBJECT` 未触发 MOC | 开启 `CMAKE_AUTOMOC ON` 并重新 configure |
| `Could not find platform plugin "windows"` | 打包遗漏 `platforms/` 插件 | 用 `windeployqt` 重打包并放干净环境测试 |
| 界面卡死“未响应” | 主线程做了死循环或阻塞 IO | 耗活移入 `moveToThread` / `QtConcurrent` |

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. Qt 最常见崩溃 #1：**跨子线程直接 `setText()` 改 UI 控件**！子线程只管算完发 Signal，由主线程 Slot 更新界面（记住 `Qt::QueuedConnection`）。
2. 打包发布 Windows 千万别手拷 DLL！用官方 **`windeployqt`**（macOS 用 `macdeployqt`），并记得确认开源 **LGPL 动态链接**合规（商业闭源勿静态链 LGPL Qt！）。
3. 对象树 `QObject(parent)` 自动管理内存，避免对已有父对象的子控件再二次手动 `delete` 造成 double free；QML 性能差先查有没有在绑定表达式里写死循环。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：在子线程直接操作 UI 控件导致随机闪退、信号槽 `connect` 多次触发重复执行、Windows 打包忘跑 `windeployqt` 客户机双击报缺 DLL。救火顺序：① 子线程只发信号给主线程槽函数改 UI；② 明确 `Qt::UniqueConnection` 或检查生命周期父子树；③ 发版必用干净虚拟机实测 `windeployqt` 产物。

### 三、随身工具箱与老手组合口诀
- windeployqt / macdeployqt（一键收集运行时依赖库）
- GammaRay（Qt 官方级实时对象树/信号槽/QML 透视调试器）
- Qt Creator + CMake（标准跨平台构建调试一体化）

> **组合用法口诀**：UI 线程零耗时阻塞（重活放 `QThreadPool` / 工作线程）→ 信号槽用现代函数指针语法让编译期验签 → 对象挂父指针自动随窗体释放。

### 四、「一招验真」带徒弟自检
- **通关动作**：用信号槽连接一个后台工作线程和进度条更新 UI，验证全程主界面拖动不卡顿，并在干净目录测通打包后可执行程序直接双击运行。
