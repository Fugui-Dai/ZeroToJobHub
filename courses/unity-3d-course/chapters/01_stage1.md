# 阶段一：零基础准备与 3D 通识（第 1～6 课）

> **阶段目标**：搞懂电脑和 Unity 3D 的基本规矩、装好软件、认清界面、建立 3D 空间感，学会打光烘焙与 URP 后处理，亲手搭出颜值在线的第一个 3D 小场景。

---

## 第 1 课：Unity 3D 核心世界观与名词扫盲

**本课用“搭电影片场 + 拍电影”来串起整个 Unity 3D。**

### 1. 片场与布景（宏观概念）

| 英文原词 | 一句话人话解释 | 片场比喻 |
| :--- | :--- | :--- |
| **Game Engine**（游戏引擎） | 把画面、物理、声音、代码串在一起的工具箱 | 影视基地 + 全套拍摄器材 |
| **Project**（项目） | 存放整个游戏所有文件的总文件夹 | 一整部电影 |
| **Scene**（场景） | 游戏里的一个关卡、一张地图，或一个界面 | 电影里的某一幕 / 某个片场 |
| **Assets**（资源） | 项目里的所有素材（模型、图片、声音、代码） | 片场的道具与服装仓库 |
| **Package**（包 / 插件） | 别人写好的现成功能扩展包 | 外租的专业设备 |
| **Render**（渲染） | 电脑把 3D 场景算成屏幕上 2D 画面的过程 | 摄影机洗出电影胶片 |

### 2. 舞台上的演员和道具（核心：“组件化”积木思想）

Unity 最核心的哲学：**物体本身是个空壳，想要什么功能就往上面装什么零件。**

- **GameObject（游戏物体）**：场景里看得见、看不见的一切东西本质上都是它（主角、石头、灯光、摄像机、计分管家）。
- **Component（组件）**：装在 GameObject 上的功能零件。
- **Transform（变换组件）**：每个 GameObject 天生必带、不能删的组件，管三件事：`Position`（位置）、`Rotation`（旋转）、`Scale`（缩放）。
- **Parent / Child（父子物体）**：把物体 B 拖到物体 A 下面，A 动时 B 跟着动（比如“武器”作为“主角右手”的子物体）。

### 3. 视觉系统（怎么长得好看、看得见）

- **Mesh（网格）**：3D 物体的三角形线框骨架。常见两个组件：`Mesh Filter`（存形状数据）、`Mesh Renderer`（负责把它画出来）。
- **Texture（贴图）**：平面图片（木纹、砖墙、印花）。
- **Material（材质）**：给物体穿的“衣服”，决定颜色、贴图、反光、粗糙度。
- **Shader（着色器）**：告诉显卡“光线照在这个材质上时每个像素算成什么颜色”的规则/配方（入门不用自己写）。
- **Light（灯光）**：照亮场景，`Directional Light`（平行光）类似太阳。
- **Camera（摄像机）**：决定玩家最终在屏幕上看到什么画面。

### 4. 物理系统与逻辑复用

- **Rigidbody（刚体）**：赋予物体重量、惯性和重力，装上就会往下掉、能被撞飞。
- **Collider（碰撞体）**：看不见的隐形防护罩（方块/球体/胶囊），用来判断撞没撞上。
- **Trigger（触发器）**：Collider 上勾选 `Is Trigger` 后，物体可以**穿过去**但会发通知（适合吃金币、进传送门）。
- **Script（脚本）**：你写的 C# 代码剧本，挂到物体上就成了自定义组件。
- **Prefab（预制体）**：做好的模板/模具。用它盖出 100 颗金币，以后改一次模板，100 颗金币同时跟着变。

### 5. 一张图看懂“会掉落的木箱”是怎么拼出来的

```text
GameObject（空壳：木箱）
 ├── Transform          → 站在 (0, 5, 0) 半空
 ├── Mesh Filter        → 形状是正方体
 ├── Mesh Renderer      → 画出来并穿上木头材质
 ├── Box Collider       → 隐形方块罩，防穿墙穿地
 ├── Rigidbody          → 有重量，受重力掉落
 └── MyBoxScript (C#)   → 你写的剧本：被撞到时加分
```

### 6. 三组最容易混的词

| 对比组 | 一秒分清 |
| :--- | :--- |
| **Texture vs Material vs Shader** | Texture 是图片；Material 是用图片调出来的衣服；Shader 是算光影颜色的配方 |
| **Mesh vs GameObject** | GameObject 是容器；Mesh 只是负责形状的其中一个零件 |
| **Rigidbody vs Collider** | 只有 Rigidbody 没 Collider → 会掉但穿地；只有 Collider 没 Rigidbody → 死墙不动，能托住别人（适合做地板、墙壁） |

> **通关作业**：做一个稳稳不动、能托住掉下来的苹果的“地面”，它需要 `Collider` 吗？需要 `Rigidbody` 吗？再顺便思考：给金币做“吃掉加分”，它应该勾选什么开关？

<details>
<summary>💡 查看第 1 课参考答案与常见翻车提示</summary>

- **地面**：**需要** `Collider`（挡住苹果不让它穿下去），**不需要** `Rigidbody`（否则地面自己会受重力往下掉！）。苹果则既要 `Collider` 又要 `Rigidbody`。
- **金币**：需要 `Collider`，并且勾选 **`Is Trigger`**（变成感应门，让玩家穿过去并触发通知，而不是把玩家弹飞）。
- **常见误区**：以为 `Mesh Renderer`（看得见）就等于有碰撞——外观和隐形防护罩是两回事！

</details>

---

## 第 2 课：电脑底层常识零基础（用“餐厅厨房”搞懂）

### 1. 四大核心硬件

| 硬件（英文） | 厨房比喻 | 一句话人话 | 在 Unity 里的作用 |
| :--- | :--- | :--- | :--- |
| **硬盘**（HDD / SSD） | 储藏室 / 冰箱 | 容量大、断电不丢、速度慢 | 存放工程、模型、图片、打包成品 |
| **内存**（RAM） | 灶台 / 案板 | 容量小、断电清空、超快 | 运行时把当前关卡素材搬到这里用 |
| **CPU**（中央处理器） | 总厨 | 极其聪明，适合复杂逻辑 | 跑 C# 代码、算血量/AI/物理 |
| **GPU**（显卡） | 一万个画手 | 单个笨但人多，擅长并行 | 把 3D 模型、光影、特效画成像素 |

> **什么是内存泄漏（Memory Leak）？** 就像案板上一直放新盘子从来不洗掉，最后案板堆爆，游戏闪退。

### 2. 源代码、编译、打包、0 和 1

- **源代码（Source Code）**：人看得懂的 `.cs` 菜谱。
- **编译（Compile）**：翻译官把菜谱译成电脑懂的 0 和 1。在 Unity 改完代码右下角转圈就是在重新编译；写错语法会弹红字罢工。
- **打包（Build）**：做成 `.exe`（Windows）、`.app`（Mac）、`.x86_64`（Linux）或 `.apk`（Android），没装 Unity 也能直接玩。
- **文件大小**：电脑底层只认 0 和 1（`bit` 位），8 位 = `1 Byte`（字节），大约按 1024 倍进位：`KB` → `MB` → `GB` → `TB`。记住直觉：**代码很小（几 KB），高清大图和视频很大（几十 MB）**。

### 3. 必认文件后缀与“路径大坑”

- `.cs` C# 代码 · `.unity` 场景 · `.prefab` 预制体 · `.fbx` 3D 模型 · `.png / .jpg` 图片 · `.wav / .mp3` 声音
- **新手第一大坑**：项目路径**千万不要有中文、空格，不要放桌面**！
  - 错误示例：`C:\Users\小明\Desktop\我的 第一个游戏\`
  - 推荐示例：`D:\UnityProjects\MyFirstGame\`（没有 D 盘就用 `C:\UnityProjects\MyFirstGame\`）

### 4. FPS（帧率）与卡顿三大元凶

每秒画 60 张图 = **60 FPS**，每张图最多只有 `1000 ÷ 60 ≈ 16.6 毫秒` 的计算时间！超时就掉帧卡顿，原因无非三个：**CPU 累死了**、**GPU 累死了**、**内存爆了/频繁打扫（GC 卡顿）**。

> **通关作业**：在硬盘里提前建好全英文文件夹 `D:\UnityProjects`（或 `C:\UnityProjects`），并解释：“硬盘还有 200GB 空余，但玩 3D 游戏却卡成 PPT”，最可能是什么原因？

<details>
<summary>💡 查看第 2 课参考答案与常见翻车提示</summary>

- **原因分析**：硬盘只是“储藏室”，游戏运行时真正干活的是 **CPU（逻辑计算）**、**GPU（画面渲染）** 和 **内存（运行案板）**。储藏室再空，如果画手（GPU）画不动高清阴影特效、总厨（CPU）算不过来脚本、或者案板（内存）满了频繁清理，依然会卡成 PPT。
- **常见翻车**：用 OneDrive/百度网盘同步桌面目录后把 Unity 项目放桌面，会导致文件锁定、中文路径报错、`Library` 几十 G 疯传卡死。

</details>

---

## 第 3 课：安装工具与认识 5 大核心窗口（Windows / Mac / Linux 三平台完整版）

### 1. 安装前准备（两端通用）
- **磁盘空间**：至少留出 **25～40 GB** 可用空间（Unity 编辑器 + 代码编辑器 + 后续项目缓存）。
- **内存建议**：8 GB 勉强能跑小项目，**16 GB 及以上**体验丝滑。
- **账号**：去官网 unity.com/download 下载 **Unity Hub**（管理版本和项目的管家），注册并登录免费个人版（**Unity Personal**）。

### 2. Windows 电脑安装步骤
1. **建好纯英文项目目录**：在 D 盘（没有就用 C 盘）新建 **`D:\UnityProjects\`**（避开桌面、OneDrive 同步文件夹、中文与空格）。
2. **安装 Unity 6 LTS**：打开 Unity Hub → `Installs` → `Install Editor` → 选择带 **LTS** 标签的最新 Unity 6 版本（**截至 2026 年 12 月**：新项目推荐 **`Unity 6.7 LTS`**，官方支持至 2028 年 12 月；公司老项目也常见 **`6.3 LTS`**（支持至 2027 年 12 月）与 `2022.3 LTS`；尽量避开生命周期短的中间更新版如 6.4 / 6.5）。
3. **勾选模块**：
   - 必勾：**Microsoft Visual Studio Community**（免费代码编辑器；目前配 Unity 6 最稳妥的是 **Visual Studio 2022**，可避开全新 IDE 大版本如 VS 2026 初期偶发的补全/插件兼容问题；安装界面里确认勾上 **“使用 Unity 进行游戏开发” / Game development with Unity** 工作负载！）。
   - 按需再勾：**Windows Build Support (IL2CPP)**、以后打包手机再勾 **Android Build Support**。
   - *(想让界面显示中文？可勾“简体中文语言包”，但强烈建议先用英文界面练熟，查资料最方便！)*
4. **绑定代码编辑器**：打开项目后点 `Edit` → `Preferences` → `External Tools` → `External Script Editor` 选 **Visual Studio 2022**（或 VS Code / JetBrains Rider）。
5. **创建第一个 3D 项目**：Hub → `Projects` → `New project` → 模板选 **`Universal 3D`**（URP 3D）→ `Project name` 填 `MyFirstGame` → `Location` 选 `D:\UnityProjects` → `Create project`。

### 3. Mac（macOS）电脑安装步骤
1. **先确认你的芯片类型**：点屏幕左上角 `苹果图标` → `关于本机`：
   - 看到 **M1 / M2 / M3 / M4**（Apple Silicon）→ 下载 Unity Hub 与 Unity 6 LTS 时务必选 **Arm64 / Apple Silicon** 版本，速度更快、省电不发热！
   - 看到 **Intel** 芯片 → 选 **x86_64 / Intel** 版本。
2. **建好纯英文项目目录**：打开访达（Finder）→ 前往个人主目录（按 `Cmd + Shift + H`）→ 新建 **`UnityProjects`** 文件夹（即 `~/UnityProjects/`），**千万别放“桌面”或“文稿”**（如果开了 iCloud 云盘同步桌面，Unity 项目会卡死或丢文件！）。
3. **安装代码编辑器（⚠️ 别装已停更的 Visual Studio for Mac！）**：
   - **最推荐 A**：**JetBrains Rider**（官方现已对**个人非商业学习免费**，Unity 补全与断点调试体验天花板！）。
   - **最推荐 B**：**VS Code**（安装 `.NET SDK` 后，在扩展商店装 **`C# Dev Kit`** + **`Unity`** 官方插件即可）。
4. **安装 Unity 6 LTS**：在 Hub → `Installs` → `Install Editor` 选带 **LTS** 标签的最新 Unity 6 版本（做 iOS 游戏以后再勾 `iOS Build Support` 并去 App Store 装 Xcode；学习阶段暂时不用装 Xcode，省 15 GB 空间！）。
5. **绑定代码编辑器**：进入项目后点左上角菜单 **`Unity` → `Settings...`**（Mac 的偏好设置在这里，不在 Edit 下面！）→ `External Tools` → `External Script Editor` 选 **JetBrains Rider** 或 **Visual Studio Code**。
6. **创建第一个 3D 项目**：Hub → `Projects` → `New project` → **`Universal 3D`** → 名称 `MyFirstGame` → 位置 `~/UnityProjects` → `Create project`。

### 4. Linux（以 Ubuntu 24.04 / 26.04 LTS 为例）安装步骤
1. **先确认环境要求**：**`Unity 6.7 LTS`** 官方支持 **Ubuntu 24.04 / 26.04 LTS（x64）**（更早的 Unity 6 LTS 也支持 22.04）、OpenGL 3.2+ 或 Vulkan 显卡（Nvidia 推荐官方闭源驱动，Wayland 需 Nvidia 550+；AMD 用开源 Mesa 驱动即可）。
2. **建好纯英文项目目录**：在终端或文件管理器主目录下新建 **`~/UnityProjects/`**（避免中文、空格与网盘同步目录）。
3. **安装 Unity Hub**（二选一）：Debian / Ubuntu 运行下方官方 APT 源命令（可随系统自动更新）；Fedora / Arch 等其他发行版用 Flathub：`flatpak install flathub com.unity.UnityHub && flatpak run com.unity.UnityHub`。
4. **安装代码编辑器（Linux 无 Visual Studio）**：首选 **JetBrains Rider**（个人非商业免费）；或 **VS Code**（装 `.NET SDK` + `C# Dev Kit` + `Unity` 扩展）。
5. **安装 Unity 6 LTS 并绑定编辑器**：打开 Unity Hub → `Installs` → `Install Editor` 选最新 LTS（如 **`Unity 6.7 LTS`**）；进项目后点 **`Edit → Preferences → External Tools`** 选 Rider 或 VS Code。
6. **创建第一个 3D 项目**：Hub → `Projects` → `New project` → **`Universal 3D`** → 名称 `MyFirstGame` → 位置 `~/UnityProjects` → `Create project`。

**Debian / Ubuntu 安装 Unity Hub 官方 APT 源命令（直接复制运行）：**
```bash
sudo apt update && sudo apt install -y curl
sudo install -d /etc/apt/keyrings
curl -fsSL https://hub.unity3d.com/linux/keys/public | sudo gpg --dearmor -o /etc/apt/keyrings/unityhub.gpg
sudo tee /etc/apt/sources.list.d/unityhub.sources > /dev/null << EOF
Types: deb
URIs: https://hub.unity3d.com/linux/repos/deb
Suites: stable
Components: main
Signed-By: /etc/apt/keyrings/unityhub.gpg
EOF
sudo apt update && sudo apt install -y unityhub
```

### 5. Windows vs Mac vs Linux 常用差异速查表

| 对比项 | Windows | Mac（macOS） | Linux（Ubuntu 等） |
| :--- | :--- | :--- | :--- |
| **偏好设置菜单** | `Edit → Preferences...` | `Unity → Settings...`（旧版 `Preferences...`） | `Edit → Preferences...` |
| **推荐项目路径** | `D:\UnityProjects\MyFirstGame` | `~/UnityProjects/MyFirstGame` | `~/UnityProjects/MyFirstGame` |
| **推荐免费代码编辑器** | VS 2022 Community / Rider / VS Code | JetBrains Rider（个人免费）/ VS Code | JetBrains Rider（个人免费）/ VS Code |
| **通用修饰键** | `Ctrl` | `Cmd (⌘)` | `Ctrl` |
| **打包运行文件位置** | `MyGame.exe`（双击直接跑） | `MyGame.app`（首次被拦右键 → 打开） | `MyGame.x86_64`（若无法双击先 `chmod +x`） |
| **打包日志 `Player.log`** | `%USERPROFILE%\AppData\LocalLow\公司\游戏\Player.log` | `~/Library/Logs/公司/游戏/Player.log` | `~/.config/unity3d/公司/游戏/Player.log` |

> **避坑提醒**：如果你以后想在 **Windows / Mac / Linux 之间拷同一个项目继续写**，**只用 Git 同步或拷走（去掉 `Library/`、`Temp/`、`Logs/` 等缓存文件夹）**——不要把 `Library/` 也打包来回拷，换系统重新打开 Unity 会自动干净重建！

### 6. 认识编辑器 6 个核心区域

| 窗口英文名 | 中文叫法 | 干什么用（片场比喻） |
| :--- | :--- | :--- |
| **Hierarchy** | 层级窗口 | 当前场景里所有物体（演员和道具）的**花名册** |
| **Scene** | 场景视图 | 你的**上帝视角搭建区**，可以自由飞过去摆放物体 |
| **Game** | 游戏视图 | **摄像机拍出来的最终画面**，也是玩家看到的画面 |
| **Inspector** | 检查器 | 点中某个物体后，这里显示并修改它身上的**所有组件零件** |
| **Project** | 项目窗口 | 整个游戏的**素材大仓库**（`Assets` 文件夹里的东西全在这） |
| **Console** | 控制台 | **信息与报错面板**（白字=普通提示，黄字=警告，红字=出错！） |

顶部中间还有三个关键按钮：**▶ Play（运行测试）**、**⏸ Pause（暂停）**、**⏭ Step（单帧前进）**。

> **新手致命提醒**：在 **Play（运行）状态**下修改物体的位置或参数，**退出运行后会全部恢复原样！** 改重要东西前先确认 Play 按钮是灭着的。  
> *小技巧*：Windows / Linux 点 `Edit → Preferences → Colors`，Mac 点 `Unity → Settings → Colors` → 把 **`Playmode tint`** 改成淡蓝色或淡粉色，以后一运行整个界面变色，再也不怕忘关 Play 白调半小时！

> **通关作业**：新建好 `MyFirstGame` 项目，在 `Hierarchy` 里右键 → `3D Object` → `Cube` 创建一个正方体，点一下 `▶ Play` 测试，并给 `Playmode tint` 改一个醒目的颜色；顺便打开 `External Tools` 确认代码编辑器已选好（双击任意 `.cs` 能直接打开）。

<details>
<summary>💡 查看第 3 课参考答案与常见翻车提示</summary>

- **预期现象**：`Hierarchy` 里出现 `Cube`，`Scene` 视图中心看到白色正方体，`Game` 视图也能看到（若看不到，把 Cube 位置改成 `(0, 0, 0)` 并把 `Main Camera` 放到 `(0, 1, -10)`）。
- **Windows 杀毒/权限卡住**：新建项目慢或报文件被占用，检查是否放在 OneDrive 同步目录，或把 `D:\UnityProjects` 加入安全软件白名单。
- **Mac 打开项目报“无法验证开发者”或权限弹窗**：在 `系统设置 → 隐私与安全性` 允许访问即可；VS Code 若无代码补全，确认装了 `.NET SDK` 并在 `External Tools` 点过 **`Regenerate project files`**。
- **Linux 画面花屏 / 无法启动 / 无代码补全**：先检查是否装了 Nvidia 闭源驱动（Ubuntu 24.04 下 Wayland 需 550+）或改切 X11 登录；若打包出来的 `MyGame.x86_64` 双击没反应，在终端执行 `chmod +x MyGame.x86_64 && ./MyGame.x86_64`；VS Code 同样需装 `.NET SDK` 并点 `Regenerate project files`。
- **误关了窗口怎么办**：点击顶部菜单 `Window` → `Layouts` → `Default`，一秒恢复默认布局！
- **如果打开项目一直报安全模式（Safe Mode）**：说明某个脚本有语法红错，点 `Ignore` 进编辑器后打开 `Console` 双击红字修复。

</details>

---

## 第 4 课：英语界面、报错查文档与 AI 正确学习姿势

### 1. 你不需要背四六级，先认脸熟这 20 个界面高频词

| 英文 | 中文 | 英文 | 中文 |
| :--- | :--- | :--- | :--- |
| `Create` | 创建 | `Delete` | 删除 |
| `Enable / Disable` | 启用 / 禁用 | `Apply / Revert` | 应用修改 / 还原 |
| `Reset` | 重置为默认 | `Missing` | 丢失（常见红黄警告！） |
| `Null / None` | 空的、没东西 | `Duplicate` | 复制一份 |
| `Prefab` | 预制体 | `Build` | 打包生成成品 |
| `Reference` | 引用（指向谁） | `Error / Warning` | 错误 / 警告 |
| `Frame` | 帧 | `Collider` | 碰撞体 |
| `Tag / Layer` | 标签 / 图层 | `Bake` | 烘焙（提前算好光照或寻路） |
| `Active` | 激活状态 | `Serialize` | 序列化（保存并显示在面板上） |
| `Import / Export` | 导入 / 导出 | `Settings` | 设置 |

### 2. 学会查 Unity 官方手册（权威说明书）

- **Unity Manual（手册）**：讲“概念和怎么操作”，比如灯光怎么调。
- **Scripting API（脚本手册）**：讲“代码怎么写”，每个类、方法都有小例子。
- 选中任意组件右上角的 **小问号图标 `?`**，就能直接跳转到这个组件的官方说明页面。

### 3. 向 AI 提问的“学霸公式”

别问：“帮我写一个人物移动代码。”（抄完你还是不会）  
**应该这样问**：
- “我是 Unity 零基础，请用大白话解释下面这段红色报错是什么意思，以及我该去哪个窗口检查？”
- “请给我一个最简版的物体移动代码，**每一行后面加上新手能看懂的中文注释**，并在最后留一个小练习让我自己改。”

> **通关作业**：选中主摄像机 `Main Camera`，点它 Inspector 右上角的 `?` 打开官方说明书；再把 `Transform` 的位置随便改乱，点右上角 `⋮` → `Reset` 一键还原。

<details>
<summary>💡 查看第 4 课参考答案与常见翻车提示</summary>

- `Reset` 后，`Main Camera` 的 `Position` 会变成 `(0, 0, 0)`，`Rotation` 变成 `(0, 0, 0)`，`Scale` 变成 `(1, 1, 1)`。记得手动把它往后拉回 `(0, 1, -10)`，否则摄像机钻在物体肚子里就什么都拍不到了。
- **进阶小窍门**：以后查 Unity 问题，搜 **`Unity 6 + 英文关键词`**（例如 `Unity 6 URP bloom not working`）比搜中文老文章准确十倍！

</details>

---

## 第 5 课：3D 空间直觉入门（X / Y / Z 轴与操作）

### 1. 记住 Unity 的“左手坐标系”

在 Unity 默认视角里，伸出你的**左手**（大拇指朝右、食指朝上、中指朝前）：
- **红色箭头 X 轴**：左右（正数往右，负数往左）
- **绿色箭头 Y 轴**：上下（正数往上，负数往下）
- **蓝色箭头 Z 轴**：前后（正数往前，负数往后）

> 速记口诀：**红 X、绿 Y、蓝 Z**（对应颜色 RGB = XYZ）。

### 2. 世界坐标 vs 局部坐标（Global vs Local）

- **Global（世界坐标）**：整个宇宙/地球的方向（“正北永远是正北”）。
- **Local（局部坐标）**：物体**自己面对**的方向。比如一辆车转弯了，它自己的“前方（局部 Z 轴）”跟着车头转，而世界前方不变。
- Unity 顶部工具栏有个 `Global / Local` 按钮，点一下就能切换箭头朝向！

<!-- WIDGET:coords3d -->

### 3. 场景操作黄金快捷键（记住这 6 个就起飞）

| 快捷键 | 功能 | 用途 |
| :--- | :--- | :--- |
| **Q** | 抓手工具（Hand） | 拖动画布平移 |
| **W** | 移动（Move） | 拖红绿蓝箭头改 `Position` |
| **E** | 旋转（Rotate） | 拖彩色圆环改 `Rotation` |
| **R** | 缩放（Scale） | 拖方块头改 `Scale` |
| **F** | 聚焦（Focus） | 先选中物体再按 F，镜头秒飞到它面前！ |
| **按住鼠标右键 + WASD** | 漫游飞行 | 像玩第一人称游戏一样在场景里飞 |

> **通关作业**：创建 3 个 `Cube`（正方体），**不用鼠标乱拖，只在右侧 Inspector 里修改 `Transform` 的数字**，把它们从下到上严丝合缝叠成一座小塔（提示：默认正方体边长是 `1`，中心点在正中间）。

<details>
<summary>💡 查看第 5 课参考答案与常见翻车提示</summary>

- **标准坐标**（假设地面 Plane 在 `Y = 0`）：
  - 第 1 块底座 Cube：`Position = (0, 0.5, 0)`，`Scale = (1, 1, 1)`
  - 第 2 块中间 Cube：`Position = (0, 1.5, 0)`，`Scale = (1, 1, 1)`
  - 第 3 块顶层 Cube：`Position = (0, 2.5, 0)`，`Scale = (1, 1, 1)`
- **为什么不是 `0, 1, 2`？** 因为 `Cube` 的中心点在肚子正中间！如果设 `Y = 0`，它下半截会陷进地板里 0.5 米。

</details>

---

## 第 6 课：第一次搭出 3D 场景（含光照、烘焙与 URP 后处理！）

*很多新手的 Demo 一看就“廉价”，不是模型差，而是**不会打光、没开泛光和调色**！学会下面第 5、6 步，画面颜值立刻翻倍。*

### 1. 基础搭建与材质
1. **做地面**：`Hierarchy` 右键 → `3D Object` → `Plane`，位置 `(0, 0, 0)`。
2. **整洁文件夹习惯**：在 `Assets` 下建好 `_Scripts`、`Materials`、`Prefabs`、`Textures`、`Scenes`。
3. **穿材质衣服**：在 `Materials` 右键 → `Create` → `Material`（如 `Mat_Ground`），改 `Base Map` 颜色和 `Smoothness`（光滑度），拖到地面上。
4. **放道具与灯光**：用 `Cube`、`Sphere`、`Cylinder` 拼出房子与树；旋转 `Directional Light`（太阳光）观察日落与阴影变化；在门口放一盏 `Point Light`（点光源）。

### 2. 三种灯光模式（光照烘焙入门）
选中任意灯光，看 Inspector 里的 **`Mode`**：
- **`Realtime`（实时光）**：每帧现场算光影，适合**会动的太阳、手电筒、主角技能光**；但放 20 盏实时光手机就卡！
- **`Baked`（烘焙光）**：提前把永远不动的房子、路灯的光影“烤”成一张贴图（**Lightmap 光照贴图**）贴在墙上。**运行时几乎零性能消耗，而且阴影超级柔和逼真！**（前提：不动的物体必须勾选右上角 `Static` → `Contribute GI`）。
- **`Mixed`（混合光）**：静态物体用烤好的贴图，动态角色依然有实时阴影——商业项目最常用！

*(想亲手烘焙：`Window` → `Rendering` → `Lighting` → 点 `New Lighting Settings` → 最下面 `Generate Lighting`，等进度条走完即可。)*

### 3. 一秒变高级：URP Post-Processing（后处理泛光与调色）
1. 在 `Hierarchy` 右键 → `Volume` → `Global Volume`。
2. Inspector 点 **`New`** 新建一个 Profile。
3. 点 **`Add Override`**：
   - 选 **`Tonemapping`** → Mode 改 **`ACES`**（电影感色调映射，告别过曝发白！）。
   - 选 **`Bloom`** → 勾选 `Threshold`（设为 `0.9`）和 `Intensity`（设为 `0.4`），让自发光灯光和火焰泛起柔和光晕！
   - 选 **`Color Adjustments`** → 微调 `Saturation`（饱和度 `+10`）和 `Contrast`（对比度 `+8`）。
4. **别忘了**：选中 **`Main Camera`**，确认勾选了 **`Post Processing`**！
5. **加氛围雾效**：`Window` → `Rendering` → `Lighting` → `Environment` → 勾选 **`Fog`**，远处山峰慢慢淡出，空间纵深感拉满！

### 4. 实时阴影距离调优小贴士
在 `Assets/Settings` 找到当前 URP Asset 资源，看 `Shadows` → `Max Distance`（如 `50` 米）和 `Cascades`（级联阴影：近处高清、远处模糊）。距离设太大会导致近处锯齿严重且吃显卡。

> **通关作业**：搭出“小房子 + 树 + 门口暖光灯”的小场景，加上 `Global Volume` 的 `ACES + Bloom + Fog`，把一个自发光（勾选材质 `Emission`）的灯笼挂在门口，保存场景（`Ctrl + S`）。

<details>
<summary>💡 查看第 6 课参考答案与常见翻车提示</summary>

- **为什么我加了 Bloom 却一点光晕都没有？** 90% 是漏了这 3 件事之一：
  1. 忘了在 **`Main Camera`** 的 `Rendering` 栏勾选 **`Post Processing`**；
  2. 材质的 **`Emission`（自发光）** 颜色亮度太低（点 HDR 颜色框里的 `Intensity +1` 或 `+2` 提亮！）；
  3. `Global Volume` 的 `Is Global` 没勾选。
- **为什么烘焙后影子没烤上去？** 检查地面和房子右上角有没有勾选 **`Static`**（至少包含 `Contribute GI`）。

</details>
