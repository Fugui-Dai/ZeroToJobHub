# 优化后提示词：新增《OpenGL 与 OpenGL ES》与《蓝牙/Wi-Fi 无线互联（含 Android 专题）》+ 全站 5 域 × 29 子类精细分类重构

> 对应用户原话：*“openGL加了吗？还有蓝牙、WIFI” → “全部加上吧，然后分类要重新调整下，要细一点。 Android也要加上蓝牙和WIFI哦”*

## 交付目标
1. **新增 `opengl-es-graphics-course`**（22 课 + 2 附录 + 离线工具 `opengl_state_lab.html`）：
   - 覆盖桌面 Core Profile（GLFW/GLAD，Windows/macOS 4.1 限制说明/Linux）、VAO/VBO/EBO、Shader/Uniform/Texture/FBO/深度模板混合、MVP 与摄像机、光照与 PBR；
   - 含 **Android OpenGL ES 3.x 专题**（`GLSurfaceView`、`EGL`、`SurfaceTexture` 外接相机/视频/车载画面、上下文丢失恢复、RenderDoc 排查）。
2. **新增 `bluetooth-wifi-wireless-course`**（24 课 + 2 附录 + 离线工具 `wireless_chooser_lab.html`）：
   - 覆盖 Classic Bluetooth（SPP/A2DP/HFP）vs BLE（GAP 广播/GATT Service/Characteristic/Descriptor/MTU/Notify/配对）；
   - 覆盖 Wi-Fi（802.11 2.4/5/6GHz 信道、STA/SoftAP/Wi-Fi Direct P2P、mDNS/NSD、WPA2/WPA3 安全、配网架构）；
   - **完整 Android 蓝牙与 Wi-Fi 开发专题**：Android 12+ 蓝牙运行时权限（`BLUETOOTH_SCAN`/`CONNECT`/`ADVERTISE` + `neverForLocation`）、`BluetoothLeScanner` 功耗控制、`BluetoothGatt` 串行队列防踩坑、Android Wi-Fi `WifiManager` / `WifiNetworkSpecifier` / `WifiNetworkSuggestion` / `WifiP2pManager` / `ConnectivityManager` 网络绑定，以及 Android Auto/CarPlay/HiCar 无线蓝牙握手→Wi-Fi 直连架构解析。
   - **安全合规红线**：严禁涉及 Wi-Fi 破解、未授权抓包嗅探、伪造钓鱼热点、无线电干扰/Jamming。
3. **全站精细分类重构（`4 域 × 17 子类` → `5 域 × 29 子类`）**：
   - 将原本拥挤的 `dev-client-game`（11 门）、`ai-core`（10 门）、`dev-data-ops`（9 门）、`dev-eng-qa`（9 门）、`hw-embodied`（9 门）等拆分为每类 **2–5 门** 的清晰纯净子类，新增顶级域 `client`（移动 · 图形 · 游戏），同步更新 `ICONS` 与路线图。
4. **注意**：原 `scratch` 镜像的 `android-framework-course` 保持只读不改其源文件，通过在 `client/mob-native` 与 `mob-wireless-av` 相邻展示并在 `mobile-client` 路线与前置推荐中紧密串联 Android 蓝牙/Wi-Fi 专题。
