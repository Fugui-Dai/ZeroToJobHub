# Unity 3D 零基础到求职实战 · 完整 52 课教程手册（终极典藏版）

> **写给零基础的你**：这是一本**不需要任何编程或 3D 经验**就能从第一页读到最后一页的实战教材。  
> 全书共 **8 大阶段、52 课必修 + 5 大拓展附录**，把 **Unity 3D 核心技术、C# 编程与面试底层、计算机基础、实用数学、光照烘焙与后处理、英语报错查文档、美术策划黑话、UGUI 深度优化、读老项目代码、安全/埋点/SDK、红点/引导/音频混音、团队工作流与版权常识、上架与 Game Jam、3 个完整项目源码蓝图、高频面试题库、每课作业参考答案** 全部整合在一起。  
> **HTML 交互版**还内置了 **6 个可拖拽/可点击的可视化交互实验**（3D 坐标、生命周期模拟器、点乘/叉乘视野扇形、UGUI 锚点自适应、栈/堆与 GC 卡顿演示、A* 寻路动态演示），零外部依赖，手机电脑离线双击即用！

---

## 使用指南：怎么学才最容易学会、真正能找到工作？

1. **不要只用眼睛看**：每学完一课，关掉教程亲手把“通关作业”敲一遍或做一遍，**做完再点开下方的「参考答案」对照**。
2. **善用 HTML 交互实验与勾选框**：每课的完成状态会自动保存在浏览器本地，下次打开进度还在；遇到抽象概念（3D 坐标、点乘、锚点、GC、A*）先动手拖一拖。
3. **把 AI 当私人老师，不要当枪手**：遇到看不懂的报错或术语，可以把那一段粘贴给 AI 说“请用零基础能听懂的大白话给我解释”；但不要让 AI 直接替你写完整个作业。
4. **遇到卡壳先看附录**：书末附有 **高频英文词与报错速查表**、**快捷键表**、**12 大隐形暗坑与上班工作流** 和 **求职自检清单**，随时翻阅。

---

## 真实时间与水平里程碑

| 里程碑 | 完成位置 | 真实能力水平 | 全职学习参考 | 业余学习（1.5～2h/天） |
| :--- | :--- | :--- | :--- | :--- |
| **正式入门** | 第 1～29 课 | 能独立做出 3D 小游戏并打包（`.exe` / `.app` / `.x86_64`）给朋友玩 | 1.5～2.5 个月 | 3～5 个月 |
| **可投初级岗** | 第 1～42 课 + 第 48～52 课（43～47 按方向侧重） | 拥有 2～3 个完整作品 + 量化优化数据 + 面试问答熟练 | 6～9 个月 | 12～18 个月 |
| **中高级/精通** | 全部 52 课 + 真实商业项目历练 | 能主导模块架构、性能调优、联机或渲染专项 | +1～3 年工作经验 | +1～3 年工作经验 |

---

## 24 周业余学习节奏表（每天 1.5～2h，全职可压缩一半时间）

> **不知道每课该花多久？按下面这张表打卡最稳！** 周末留出 2 小时专门“不看教程重写一遍本周作业”。

| 周次 | 学习范围 | 本周核心产出 |
| :--- | :--- | :--- |
| **第 1～2 周** | 阶段一（第 1～6 课） | 装好 Unity 6、跑通 3D 坐标实验、搭出带泛光/雾效的小场景 |
| **第 3～6 周** | 阶段二（第 7～15 课） | 啃完 C# 基础与面试细节，能用断点独立修好 5 个报错 |
| **第 7～10 周** | 阶段三（第 16～26 课） | 掌握生命周期、物理/射线、数学点乘叉乘、UGUI 锚点与优化、动画、混音 |
| **第 11～12 周** | 阶段四（第 27～29 课） | 完成 **项目 1《滚动小球吃金币》** 并打包发给朋友试玩！ |
| **第 13～15 周** | 阶段五（第 30～36 课） | Git 规范上云、手写对象池、Addressables、DOTween/UniTask、小工具、读老项目 |
| **第 16～18 周** | 阶段六（第 37～42 课） | URP 降 DrawCall、溶解/护盾 Shader、GC 优化与 Profiler 截图、打包抓日志 |
| **第 19～20 周** | 阶段七前半（第 43～47 课） | 联机 Demo 体验、画热更流程图、顿帧函数、手算并跑通 A* 寻路 |
| **第 21～22 周** | 第 48 课 | 完成 **项目 2《俯视角生存射击》**（含完整对象池与 `WaveSpawner`） |
| **第 23～24 周** | 阶段八（第 49～52 课） | 启动 **项目 3 王牌 Demo**（完成后再投简历；边做边刷 12 道面试题 + itch.io 上架） |

*(提示：项目 3《王牌 3D Demo》如果打磨得比较精致，可以额外再留 4～6 周专心优化和修 Bug——**宁可小而精，别赶工交半成品！**)*

---

## 不同求职方向的课程倾斜建议

没有人能一次精通所有分支，主干打牢后根据目标岗位重点死磕：

| 目标岗位方向 | 必须死磕的核心课 | 可以先懂概念的课 |
| :--- | :--- | :--- |
| **常规业务 / UI / 玩法客户端（最适合零基础切入）** | 第 7～25、30～36、39～42、48～52 课 | 第 38（手写 HLSL）、第 46（DOTS） |
| **战斗 / 动作系统开发** | 第 18～20、24、31、45、47 课 | 第 44（热更新先懂原理） |
| **网络 / 联机开发** | 第 31、43、44、46～47 课 | 第 38（复杂 Shader） |
| **技术美术（TA / 渲染向）** | 第 5～6、19～20、26、37～40 课 + 额外补建模/HLSL | 第 43～44（网络/热更） |
| **VR / AR / 工业数字孪生（入门友好）** | 第 5～25、30～32、37～41 课 + XR 工具包 | 第 44～45（手游热更/复杂战斗） |

---

## 新手最容易踩的 4 个大坑（贴在桌边提醒自己）

1. **教程地狱**：连看几十小时视频、一直照抄，自己打开空白工程大脑一片空白。→ *解法*：每课立刻做通关作业，做完再看参考答案。
2. **跳过 C# 直接硬学 Unity**：改一点小功能都要到处复制粘贴。→ *解法*：老老实实啃完阶段二（第 7～15 课）。
3. **入门就死磕数学证明和底层源码**：直接劝退。→ *解法*：先会用、拖着交互图玩明白，有需求再深挖。
4. **完全不练口头表达**：写得出功能但面试时一问“为什么用对象池”就卡壳。→ *解法*：每学完一个重点，用自己的话讲 1 分钟（痛点 → 方案 → 效果）。

---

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

---

# 阶段二：C# 编程零基础入门（第 7～15 课）

> **阶段目标**：就算以前从未写过一行代码，也能彻底读懂并写出控制游戏的 C# 脚本，吃透面试高频 C# 机制（`struct/class`、闭包陷阱、`const/readonly`、`static` 残留、`ref/out`、属性、`.asmdef`），并掌握独立 Debug 找 Bug 能力。  
> **C# 怎么读**：读作 **“C Sharp”**，是 Unity 官方默认使用的编程语言。

---

## 第 7 课：什么是写代码？变量与常用数据类型

**编程本质**：就是用极其精确、不会产生歧义的句子，给电脑下达一步步指令。

### 1. 变量 = 贴了标签的小盒子

```csharp
// 格式：类型 变量名 = 值;   ← 注意每一句结尾都有英文分号 ;
int hp = 100;             // 整数（没有小数点）：血量、金币、等级
float speed = 5.5f;       // 小数（C# 里数字后面要加小写 f）：速度、时间、坐标
bool isAlive = true;      // 布尔值（真/假，只有 true 或 false）：是否活着
string playerName = "勇者"; // 字符串（必须用英文双引号）：名字、对话
```

### 2. 常用运算与打印日志

```csharp
int coin = 50;
int potionPrice = 15;
coin = coin - potionPrice;  // 计算右边，再放回左边的盒子里（现在 coin = 35）
coin += 10;                 // 简写：相当于 coin = coin + 10（现在 coin = 45）

// 在 Unity 的 Console 窗口打印一行话，方便我们检查结果
Debug.Log("当前金币还剩：" + coin);
```

### 3. 三条铁律（新手 90% 的编译错误都在这）
1. **所有标点符号必须用英文半角**（`;` `()` `{}` `""`），中文逗号、中文分号一定报错！
2. **大小写严格区分**：`Debug.Log` 不能写成 `debug.log`。
3. **双斜杠 `//` 开头的是注释**：电脑会跳过不看，专门留给人看笔记的。

> **通关作业**：写出 4 个变量表示你的角色（名字、等级、暴击率 `0.25f`、是否中毒），再算出 100 金币买 2 瓶 18 块血药后还剩多少，并 `Debug.Log` 打印出来。

<details>
<summary>💡 查看第 7 课参考答案与常见翻车提示</summary>

```csharp
string heroName = "阿星";
int level = 1;
float critRate = 0.25f;
bool isPoisoned = false;

int coin = 100;
int price = 18;
coin -= price * 2;
Debug.Log($"{heroName}(Lv.{level}) 暴击率:{critRate} 中毒:{isPoisoned} 剩余金币:{coin}");
// 打印结果：剩余金币:64
```
- **常见报错**：`float critRate = 0.25;` 忘记写末尾的 `f`，C# 会把它当 `double` 报类型不匹配错！

</details>

---

## 第 8 课：做决定（判断）与重复干活（循环）

### 1. `if / else`（如果……否则……）

```csharp
int hp = 30;

if (hp <= 0)
{
    Debug.Log("你阵亡了！");
}
else if (hp < 40)
{
    Debug.Log("血量危险，快喝药！");
}
else
{
    Debug.Log("状态良好");
}
```
常用比较符号：`==`（等于！**注意两个等号，一个等号是赋值**）、`!=`（不等于）、`>`、`<`、`>=`、`<=`、`&&`（并且）、`||`（或者）、`!`（取反）。

### 2. `switch`（精准多选一）

```csharp
string weapon = "Sword";
switch (weapon)
{
    case "Sword":
        Debug.Log("挥砍！");
        break; // 记得写 break 跳出
    case "Bow":
        Debug.Log("射箭！");
        break;
    default:
        Debug.Log("空手出拳！");
        break;
}
```

### 3. `for` 循环与 `while` 循环（让电脑替你重复干活）

```csharp
// for (开始; 继续条件; 每次怎么变)
for (int i = 1; i <= 5; i++)
{
    Debug.Log("生成第 " + i + " 只史莱姆");
}

// while：只要条件成立就一直循环（小心死循环让 Unity 卡死！）
int count = 3;
while (count > 0)
{
    Debug.Log("倒计时：" + count);
    count--; // 等价于 count = count - 1
}
```

> **通关作业**：输入一个 `score`（0～100），输出 `S`（≥90）、`A`（≥80）、`B`（≥60）、`C`（<60）；再用 `for` 循环算出 `1 + 2 + ... + 10` 的总和。

<details>
<summary>💡 查看第 8 课参考答案与常见翻车提示</summary>

```csharp
int score = 85;
if (score >= 90) Debug.Log("S");
else if (score >= 80) Debug.Log("A");
else if (score >= 60) Debug.Log("B");
else Debug.Log("C");

int sum = 0;
for (int i = 1; i <= 10; i++)
{
    sum += i;
}
Debug.Log("1到10的总和 = " + sum); // 输出 55
```
- **常见大坑**：`if (hp = 0)` 少写一个等号；或者 `while (true)` 忘记改退出条件，导致 Unity 编辑器卡死无响应（只能任务管理器强退！）。

</details>

---

## 第 9 课：把动作打包成“函数/方法” + 挂到物体上

### 1. 方法（Method / Function）= 打包好的动作按钮

```csharp
// 格式：返回值类型 方法名(原材料参数) { 要做的事 }
// void 表示“干完活不用交回结果”
void SayHello(string targetName)
{
    Debug.Log("你好呀，" + targetName);
}

// 返回 int 表示“干完活交回一个整数”
int Add(int a, int b)
{
    return a + b;
}

// 调用它们：
SayHello("小明");
int total = Add(10, 20); // total 等于 30
```

### 2. 把第一个 C# 脚本挂到 Unity 物体上！

1. 在 `Project` 窗口的 `_Scripts` 文件夹里右键 → `Create` → `MonoBehaviour Script`（旧版 `C# Script`），起名 **`CubeSpin`**（**文件名必须和代码里的类名一模一样！**）。
2. 双击打开，改成下面这段代码并保存（`Ctrl + S`）：

```csharp
using UnityEngine; // 引入 Unity 工具箱

public class CubeSpin : MonoBehaviour
{
    // public 会让这个变量直接出现在 Unity 右侧 Inspector 面板上，方便随时调数字！
    public float rotateSpeed = 90f;

    // 游戏开始时执行 1 次
    void Start()
    {
        Debug.Log("我开始转啦！");
    }

    // 每一帧都执行 1 次（每秒约 60 次）
    void Update()
    {
        // Time.deltaTime = 上一帧到这一帧花了多少秒，乘上它保证快慢电脑转速一致！
        transform.Rotate(0, rotateSpeed * Time.deltaTime, 0);
    }
}
```
3. 切回 Unity 等右下角编译完，把 `CubeSpin` 拖到场景里的正方体上，点 **▶ Play**——你会看到它丝滑地转起来了！

> **通关作业**：选中正方体，把 `Rotate Speed` 改成 `180`（甚至 `-90`）观察变化；再自己加一个 `public float moveSpeed = 1f;` 让正方体边转边往上飞。

<details>
<summary>💡 查看第 9 课参考答案与常见翻车提示</summary>

```csharp
public float rotateSpeed = 90f;
public float moveSpeed = 1f;

void Update()
{
    transform.Rotate(0, rotateSpeed * Time.deltaTime, 0);
    transform.position += Vector3.up * moveSpeed * Time.deltaTime;
}
```
- **拖脚本时提示 `Can't add script` 怎么办？** 检查 2 点：① 文件名 `CubeSpin.cs` 与 `class CubeSpin` 是否完全一致（区分大小写）；② Console 里有没有其他编译红错没修！

</details>

---

## 第 10 课：装很多东西的盒子（数组、List、Dictionary）

一个变量只能装一个值。想管理 100 个敌人或整个背包，就需要**容器**。

| 容器 | 生活比喻 | 特点 | 常见场景 |
| :--- | :--- | :--- | :--- |
| **数组 `int[]`** | 固定 5 格的鸡蛋盒 | 长度创建后**不能改**，速度最快 | 固定 4 个技能栏 |
| **`List<T>` 列表** | 能随时拉长的储物袋 | 能随时 `Add` / `Remove` | 背包物品、当前存活怪物列表 |
| **`Dictionary<K,V>` 字典** | 通讯录 / 字典 | 通过“键（Key）”**秒查**对应“值（Value）” | 根据物品 ID 查物品信息 |

```csharp
using System.Collections.Generic; // 使用 List 和 Dictionary 必须引入！

// 1. 数组（编号永远从 0 开始！）
string[] skills = new string[] { "火球", "冰冻", "闪现" };
Debug.Log(skills[0]); // 输出：火球

// 2. List 列表
List<string> bag = new List<string>();
bag.Add("红药水");
bag.Add("铁剑");
bag.Remove("红药水");
Debug.Log("背包数量：" + bag.Count);

// foreach 遍历（把盒子里每个东西挨个拿出来看）
foreach (string item in bag)
{
    Debug.Log("背包里有：" + item);
}

// 3. Dictionary 字典
Dictionary<string, int> itemPrice = new Dictionary<string, int>();
itemPrice["红药水"] = 15;
itemPrice["铁剑"] = 100;
if (itemPrice.TryGetValue("铁剑", out int price)) // 查一次就能安全拿到值，推荐！
{
    Debug.Log("铁剑价格：" + price);
}
```

> **通关作业**：用 `List<string>` 写一个简易背包测试，往里面加 3 件道具，删掉第 1 件，然后用 `foreach` 打印剩下道具。

<details>
<summary>💡 查看第 10 课参考答案与常见翻车提示</summary>

```csharp
List<string> bag = new List<string> { "钥匙", "木盾", "红药水" };
bag.RemoveAt(0); // 删除第 1 件（下标从 0 开始！）
foreach (string item in bag)
{
    Debug.Log("剩下：" + item); // 输出：木盾、红药水
}
```
- **经典报错大坑**：**不能在 `foreach` 遍历一个 `List` 的同时往里面 `Add` 或 `Remove`**，会报 `InvalidOperationException`！要删元素请用倒序 `for (int i = list.Count - 1; i >= 0; i--)`。

</details>

---

## 第 11 课：面向对象核心（类、对象、封装、继承、多态）

**一句话理解面向对象**：先画一张**设计图纸（类 `class`）**，再按图纸批量造出**真实物体（对象）**。

```csharp
// 图纸：怪物基类
public class Monster
{
    public string Name;
    private int hp; // 封装：private 表示外面不能乱改，必须走专门方法

    public void SetHp(int value)
    {
        hp = value < 0 ? 0 : value; // 防止血量变成 -999
    }

    // virtual = 允许子类重写这个方法
    public virtual void Attack()
    {
        Debug.Log(Name + " 发动了普通撞击！");
    }
}

// 继承：Goblin（哥布林）自动拥有 Monster 的一切属性和方法
public class Goblin : Monster
{
    // 多态：override 重写“攻击”行为，同是喊 Attack()，效果不同！
    public override void Attack()
    {
        Debug.Log(Name + " 扔出了一把短刀！");
    }
}
```

**看懂 Unity 脚本开头**：`public class Player : MonoBehaviour` 的意思就是——“我写的 `Player` 类**继承**了 Unity 官方的 `MonoBehaviour` 图纸，所以它天生能挂在物体上、天生拥有 `Start`、`Update`、`transform` 这些能力！”

> **通关作业**：再写一个 `Dragon : Monster` 子类，重写 `Attack()` 打印“喷出火焰！”，并把 `Goblin` 和 `Dragon` 都放进同一个 `List<Monster>` 里统一调用 `Attack()`。

<details>
<summary>💡 查看第 11 课参考答案与常见翻车提示</summary>

```csharp
public class Dragon : Monster
{
    public override void Attack()
    {
        Debug.Log(Name + " 喷出烈焰！");
    }
}

// 调用演示（多态的威力！）：
List<Monster> list = new List<Monster>
{
    new Goblin { Name = "小绿" },
    new Dragon { Name = "红龙" }
};
foreach (Monster m in list)
{
    m.Attack(); // 同样喊 Attack()，小绿扔短刀，红龙喷烈焰！
}
```
- **封装 / 继承 / 多态口诀**：封装 = 藏好细节只留安全按钮；继承 = 少写重复代码；多态 = 同一个指令，不同对象做出不同反应。

</details>

---

## 第 12 课：让代码不打架的进阶工具（接口、抽象类、委托与事件）

### 1. 接口 `Interface`（能力合同）

继承只能有一个“亲爹”，但可以签无数份“能力合同”：

```csharp
// 合同：凡是能被砍碎的东西都签这份合同
public interface IDamageable
{
    void TakeDamage(int amount);
}

// 木箱和敌人八竿子打不着，但都能签同一个合同！
public class WoodenBox : MonoBehaviour, IDamageable
{
    public void TakeDamage(int amount) { Debug.Log("木箱裂开了！"); }
}
```

### 2. 委托 `Delegate / Action` 与事件 `event`（广播解耦神器！）

没有事件时，主角代码里必须写“改血条、改音效、弹死亡面板”——代码全粘成一团麻花。  
用事件后，主角只负责大喊一声 **“我掉血了！”**，谁关心谁自己来订阅：

```csharp
using System;
using UnityEngine;

public class PlayerHealth : MonoBehaviour
{
    // 定义一个带 int 参数的广播频道（event 防止外面乱清空别人订阅）
    public event Action<int> OnHpChanged;
    private int hp = 100;

    public void Hurt(int damage)
    {
        hp -= damage;
        // 注：OnHpChanged 是纯 C# 事件，用 ?.Invoke 完全安全！
        OnHpChanged?.Invoke(hp);
    }
}

// UI 血条脚本：只需要订阅！
public class HealthUI : MonoBehaviour
{
    public PlayerHealth player;
    void OnEnable()  { if (player != null) player.OnHpChanged += RefreshBar; }
    void OnDisable() { if (player != null) player.OnHpChanged -= RefreshBar; } // 记得退订，防内存泄漏！
    void RefreshBar(int newHp) { Debug.Log("UI 更新血条为：" + newHp); }
}
```

> **通关作业**：思考——如果 `HealthUI` 物体被销毁时忘记在 `OnDisable()` 里写 `-= RefreshBar`，会发生什么？

<details>
<summary>💡 查看第 12 课参考答案与常见翻车提示</summary>

- **后果**：`PlayerHealth` 的事件列表里依然死死抓着已经销毁的 `HealthUI` 对象引用 → ① 内存无法被 GC 回收（**内存泄漏**）；② 下次主角掉血广播时，可能会触发已销毁物体的报错（`MissingReferenceException`）！
- **记住**：`OnEnable` 订阅（`+=`），`OnDisable` 必须成对退订（`-=`）。

</details>

---

## 第 13 课：泛型、协程、异步与异常处理

### 1. 泛型 `<T>`（通用占位符）
比如 `List<int>`、`List<string>`、`GetComponent<Rigidbody>()`，尖括号里的 `T` 就像“先空着，用的时候你告诉我是啥类型”。

### 2. 协程 `Coroutine`（Unity 里做“等 2 秒再执行”的利器）

```csharp
using System.Collections;
using UnityEngine;

public class DoorTimer : MonoBehaviour
{
    void Start() => StartCoroutine(OpenDoorAfterDelay());

    IEnumerator OpenDoorAfterDelay()
    {
        Debug.Log("3");
        yield return new WaitForSeconds(1f); // 暂停 1 秒，不卡死整个游戏！
        Debug.Log("2");
        yield return new WaitForSeconds(1f);
        Debug.Log("1，开门！");
    }
}
```

### 3. `async / await`（含 Unity 6 原生 `Awaitable`）与 `try / catch`（防崩溃兜底）
- `async / await` 常用于等待、读文件、下载网络资源，不会卡死界面。
- **Unity 6 原生新增 `Awaitable`**：不需要装任何插件就能做接近零开销的异步等待（例如 `await Awaitable.WaitForSecondsAsync(1f, destroyCancellationToken);` 或 `await Awaitable.NextFrameAsync();`）。做更复杂项目（`WhenAll/WhenAny`、`Async LINQ`、`UniTask Tracker`）再配合 **UniTask**（见第 34 课）。
- `try / catch` 用来包住“可能失败但不能让游戏闪退”的操作（如读取损坏存档）：

```csharp
try { /* 尝试读存档 */ }
catch (System.Exception e)
{
    Debug.LogWarning("存档读取失败，改用默认存档：" + e.Message);
}
```

> **通关作业**：写一个协程，实现“物体每隔 0.5 秒闪烁（隐藏/显示 `MeshRenderer`）一次，一共闪烁 5 次”。

<details>
<summary>💡 查看第 13 课参考答案与常见翻车提示</summary>

```csharp
IEnumerator BlinkRoutine()
{
    MeshRenderer mr = GetComponent<MeshRenderer>();
    WaitForSeconds wait = new WaitForSeconds(0.5f); // 提前缓存，减少 GC！
    for (int i = 0; i < 5; i++)
    {
        mr.enabled = false;
        yield return wait;
        mr.enabled = true;
        yield return wait;
    }
}
```
- **常见翻车**：把 `gameObject.SetActive(false)` 挂在脚本自己身上隐藏——**物体一关，跑在它自己身上的协程立刻会被强制终止，再也醒不过来！** 所以闪现/闪烁要开关 `MeshRenderer.enabled`，或者由父物体/管家跑协程！

</details>

---

## 第 14 课：【新增必修】C# 面试高频底层细节（全覆盖！）

> 很多零基础转行能写出 Demo，但一到面试就被下面这些经典机制问倒——一次吃透，面试领先一半新人！

### 1. `struct`（结构体）vs `class`（类）
- `class` 是**引用类型**（给朋友家里地址，改家具改的是同一套房），住“堆”里，需要 GC 回收。
- `struct` 是**值类型**（复印一份文件，改副本不影响原件），通常住“栈”里，轻巧无 GC。Unity 的 `Vector3`、`Color` 就是 `struct`！
- **深拷贝 vs 浅拷贝**：浅拷贝只复制“地址”，两个变量还指向同一个对象（改一个另一个跟着变！）；深拷贝连内部对象也完整克隆一份新的。

### 2. `string` 拼接坑 vs `StringBuilder`
C# 里 `string` **不可变**！循环里写 `s += "a"` 会狂产废旧字符串触发 GC 卡顿；高频拼接一律用 **`StringBuilder`**！

### 3. `for` 循环闭包陷阱（新手 100% 踩雷！）
```csharp
// ❌ 错误写法：循环结束时 i 变成了 5，5 个按钮点下去全打印 "点击了按钮 5"！
for (int i = 0; i < 5; i++)
{
    buttons[i].onClick.AddListener(() => Debug.Log("点击了按钮 " + i));
}

// ✅ 正确写法：每次循环存一份局部拷贝！
for (int i = 0; i < 5; i++)
{
    int index = i;
    buttons[index].onClick.AddListener(() => Debug.Log("点击了按钮 " + index));
}
```

### 4. `const` vs `readonly`、`static` 残留、属性与 `ref/out`
- **`const`（编译期常量）**：写死不能改（如 `const float PI = 3.14f`），只能存基础类型/字符串。
- **`readonly`（运行期只读）**：只能在声明时或构造函数里赋一次值，以后不能改（更灵活！）。
- **`static`（静态字段）残留大坑**：静态变量**不会随切换场景自动清零！** 玩家点“重新开始”发现金币还是上局的 999，多半就是忘了在重开时重置 `static` 变量（或少用静态字段）。
- **属性 `{ get; set; }` vs 字段**：属性像带安检的门，外面写 `player.Hp = -50` 时你可以在 `set` 里自动拦截成 `0`（注意 Unity Inspector 默认不直接序列化属性）。
- **`ref` vs `out`**：都是传引用直接改外部变量；`ref` 进门前必须已初始化，`out` 保证出门前一定会被赋值（典型例子：`Physics.Raycast(ray, out RaycastHit hit)`）。
- **`IDisposable` 与 `using` 块**：读写文件流、网络连接时写 `using (var fs = ...) { }`，离开大括号自动关闭释放，绝不忘记！

### 5. 特性 `Attribute`、反射、`LINQ` 与程序集 `.asmdef`
- **特性**：方括号说明书，如 `[SerializeField]`、`[Header("参数")]`、`[Range(0, 100)]`。
- **反射**：运行时动态翻阅自己的类/字段/方法（慢，避免在 `Update` 用）。
- **`LINQ`**：写起来极爽（`.Where().ToList()`），但在战斗每帧循环里容易偷偷产 GC 掉帧，**编辑器工具随便用，高频战斗慎用！**
- **Assembly Definition（`.asmdef` 程序集定义）**：把代码按模块拆包（如 `Core.asmdef`、`UI.asmdef`）。好处：① 大项目改一行 UI 代码只重新编译 UI 模块，**编译时间从 30 秒降到 2 秒**；② 配合 HybridCLR 热更新划分热更代码必用！

> **通关作业**：用 3 句话口头回答：① 为什么 `for` 循环给按钮绑事件会全部打印同一个数字？② `const` 和 `readonly` 区别？③ 为什么建议大项目建 `.asmdef`？

<details>
<summary>💡 查看第 14 课参考答案与常见翻车提示</summary>

1. **闭包捕获的是变量 `i` 本身（地址）而不是那一刻的数值**，等玩家真正点按钮时循环早已结束，`i` 已经是最终值 `5`；在循环体内部声明 `int index = i;` 即可让每个按钮捕获各自的副本。
2. `const` 在编译期确定、隐式静态、只能是基元类型/字符串；`readonly` 可在构造函数运行时赋值、可以是对象类型，更灵活。
3. `.asmdef` 把脚本隔离成独立编译单元，改局部代码只需重编对应模块（极大缩短编译等待），同时明确模块依赖方向、防止代码乱引用，也是 HybridCLR 热更框架的标准前提。

</details>

---

## 第 15 课：新手保命课——看懂报错堆栈 & 打断点 Debug

### 1. 必背 5 大红色报错翻译表

| 红色报错英文 | 大白话翻译 | 第一时间查哪 |
| :--- | :--- | :--- |
| **`NullReferenceException`** | **空引用！**你试图让“空气”干活 | 哪个变量没拖进 Inspector？`GetComponent` 没找到？ |
| **`IndexOutOfRangeException`** | **数组越界！**盒子里只有 3 格你却拿第 5 格 | 循环条件是不是把 `<` 写成了 `<=`？ |
| **`KeyNotFoundException`** | 字典里没这个 Key | 查询前改用 `TryGetValue()` |
| **`CS1002: ; expected`** | 语法错：漏了英文分号 `;` | 看报错行号和**它的上一行** |
| **`CS0103: does not exist`** | 名字拼错了或没引入命名空间 | 检查大小写、有没有 `using` |

### 2. ⚠️ Unity 独有的“假 null”坑（极易踩雷！）
Unity 的 `GameObject` 和 `Component` 继承自 `UnityEngine.Object`，它重写了 `==` 运算符！
- 当物体被 `Destroy` 销毁，或在 Inspector 留空时：**`if (target != null)` 返回 `false`（正确！）**
- 但 C# 的空条件运算符 **`target?.SetActive(false)`** 或 **`target ?? fallback`** **不会走 Unity 重写的 `==`**，有可能绕过判空直接报 `MissingReferenceException`！
- **铁律**：纯 C# 对象/事件（如 `OnHpChanged?.Invoke()`）可以放心用 `?.`；**凡是继承 `UnityEngine.Object` 的物体或组件，老实用 `if (obj != null)`！**

### 3. 打断点 Debug（告别瞎猜！）
1. 在 Visual Studio / Rider 代码行号最左边灰条上点一下，出现**红点（断点）**。
2. 点顶部 `Attach to Unity`（连接到 Unity）。
3. 回 Unity 点 `▶ Play`——程序一跑到红点就会**定格**！悬停鼠标看变量真值，按 `F10` 单步往下走。

> **通关作业**：故意制造一次 `NullReferenceException`（声明 `public Rigidbody rb;` 不赋值，在 `Start` 写 `rb.useGravity = false;`），看懂 Console 红字、双击跳转出错行，再改成 `if (rb != null)` 修复。

<details>
<summary>💡 查看第 15 课参考答案与常见翻车提示</summary>

- **读堆栈秘诀**：看 Console 报错信息**最顶部第一行自己的脚本名和行号**（如 `at PlayerMove.Start () [0x00001] in Assets/_Scripts/PlayerMove.cs:12`），双击它会自动跳到第 12 行！别被下面一长串 `UnityEngine...` 吓到。
- **提醒**：`rb.useGravity = false` 如果 `rb` 没赋值，报错是 `NullReferenceException`；如果是 `Destroy(obj)` 之后再访问，则是 `MissingReferenceException` 或 `UnassignedReferenceException`（没在面板拖物体）。

</details>

---

# 阶段三：Unity 核心系统 + 实用数学 + 美术常识（第 16～26 课）

> **阶段目标**：掌握开发 3D 游戏最常用的 80% 核心系统，补齐真正能用的数学、物理避坑、资源导入与 `AudioMixer`、TMP 中文字体、跨职能美术/策划黑话，并拿下客户端日常 50% 工作量所在的 **UGUI 深度优化**。

---

## 第 16 课：Unity 生命周期全解析 + 时间暂停陷阱

Unity 会按严格顺序自动调用脚本里的这些方法，记住它们就等于掌握了物体的“一生”：

<!-- WIDGET:lifecycle -->

```text
出生：Awake（最先执行，做自身初始化）
  ↓
启用：OnEnable（每次被激活时触发，适合订阅事件）
  ↓
开跑：Start（第一帧前执行一次，适合拿别人组件引用）
  ↓
循环：FixedUpdate（固定时间间隔默认0.02s，专管物理 Rigidbody！）
  ↓
      Update（每帧一次，管输入、普通移动、计时）
  ↓
      LateUpdate（每帧最后一次，专管摄像机跟随防抖动！）
  ↓
停用：OnDisable（取消事件订阅）
  ↓
销毁：OnDestroy（彻底销毁前做清理）
```

### ⚠️ `Time.timeScale = 0`（游戏暂停）陷阱！
很多人做暂停界面直接写 `Time.timeScale = 0f;`——游戏世界确实定格了，但 **`Time.deltaTime` 也会变成 `0`，`WaitForSeconds` 和默认 UI 动画全会跟着死掉！**
- 需要“暂停时依然能动”的 UI 倒计时/按钮动画：
  - 代码计时改用 **`Time.unscaledDeltaTime`**；
  - 协程等待改用 **`WaitForSecondsRealtime`**；
  - `Animator` 的 `Update Mode` 改成 **`Unscaled Time`**；
  - `DOTween` 动画加上 **`.SetUpdate(true)`**！

> **通关作业**：在一个脚本里写出以上 8 个生命周期方法并各 `Debug.Log` 一句，运行游戏再停下来观察 Console 顺序；再想想：如果把 `Time.timeScale` 设成 `0`，`FixedUpdate` 和 `Update` 哪个还会继续执行？

<details>
<summary>💡 查看第 16 课参考答案与常见翻车提示</summary>

- **打印顺序**：`Awake → OnEnable → Start → FixedUpdate / Update / LateUpdate（循环）→ OnDisable → OnDestroy`。
- **`Time.timeScale = 0` 时**：`Update()` 和 `LateUpdate()` **依然每帧执行**（只是里面的 `Time.deltaTime == 0`！）；**`FixedUpdate()` 停止执行**！
- **常见大坑**：两个脚本都在 `Awake` 里找对方引用，偶尔因执行顺序不定报空——把找别人的逻辑放 `Start`，必要时在 `Project Settings → Script Execution Order` 显式指定顺序。

</details>

---

## 第 17 课：输入系统（新 Input System）与 UI 穿透防误触

Unity 现代项目推荐使用 **`Input System`** 包（`Window` → `Package Manager` → 搜索 `Input System`；在 `Project Settings` → `Player` → `Active Input Handling` 选 `Input System Package (New)` 或 `Both`）。

### 1. 最简移动脚本示例

```csharp
using UnityEngine;
using UnityEngine.InputSystem;

public class SimpleMove : MonoBehaviour
{
    public float speed = 5f;

    void Update()
    {
        Vector2 input = Vector2.zero;
        var kb = Keyboard.current;
        if (kb != null)
        {
            if (kb.wKey.isPressed) input.y += 1;
            if (kb.sKey.isPressed) input.y -= 1;
            if (kb.aKey.isPressed) input.x -= 1;
            if (kb.dKey.isPressed) input.x += 1;
        }

        Vector3 dir = new Vector3(input.x, 0, input.y).normalized;
        transform.Translate(dir * speed * Time.deltaTime, Space.World);
    }
}
```

### 2. ⚠️ 新手 100% 踩的坑：点 UI 按钮时同时开了枪！
想防止鼠标点击暂停/背包按钮时穿透到 3D 场景触发射击或移动，开枪前必须加这一句判断：
```csharp
using UnityEngine.EventSystems;

if (Mouse.current.leftButton.wasPressedThisFrame)
{
    // 如果鼠标正停在 UI 上，直接跳过，不开枪！
    if (EventSystem.current != null && EventSystem.current.IsPointerOverGameObject())
        return;

    Shoot();
}
```

> **通关作业**：给胶囊体挂上 `SimpleMove` 测试斜着按 `W+D` 是否匀速移动，并思考为什么第三人称鼠标旋转镜头时要限制上下仰俯角度（例如 `-30° ~ 60°`）。

<details>
<summary>💡 查看第 17 课参考答案与常见翻车提示</summary>

- **斜向速度**：如果不加 `.normalized`，`W+D` 合成的向量长度为 `√(1²+1²) ≈ 1.414`，斜着跑会比直着跑快 41%！
- **镜头角度夹紧（`Mathf.Clamp`）**：如果不限制俯仰角，玩家一直往上抬鼠标，摄像机就会**翻到脑袋顶后面倒立旋转**，画面彻底崩掉！用 `pitch = Mathf.Clamp(pitch, -30f, 60f);` 即可稳稳锁住。

</details>

---

## 第 18 课：3D 物理世界实战（含角色控制器与穿模全解）

### 1. 碰撞检测 vs 触发检测
- **物理碰撞（弹开、挡住）**：双方都有 `Collider`，至少一方有 `Rigidbody`（未勾 `Is Trigger`）→ `OnCollisionEnter(Collision col)`。
- **触发感应（穿透、通知）**：至少一方勾上 `Is Trigger` → `OnTriggerEnter(Collider other)`。

### 2. 做 3D 角色移动选 `CharacterController` 还是 `Rigidbody`？

| 方案 | 特点 | 最适合 |
| :--- | :--- | :--- |
| **`CharacterController`（角色控制器）** | 自带走斜坡、自动上楼梯、防被推飞、手感干脆好调 | **90% 的 RPG / FPS / 第三人称人型主角！**（注意：要自己写重力下落 `velocity.y += gravity * Time.deltaTime`） |
| **`Rigidbody`（刚体）** | 真实物理滚动、碰撞弹飞、惯性滑行 | 滚球游戏、赛车、箱子、布娃娃物理 |

- **地面检测（Ground Check，防无限连跳！）**：除了 `cc.isGrounded`，更稳的做法是在脚底用 `Physics.CheckSphere(feetPos, 0.25f, groundLayer)` 检测有没有踩到 `Ground` 图层，只有踩在地上才允许按空格跳跃！

### 3. 物理性能与防穿模 3 大必知开关
1. **高速子弹穿墙（隧穿）**：把子弹 `Rigidbody` 的 `Collision Detection` 从 `Discrete` 改成 **`Continuous`**（CCD 连续碰撞检测），或干脆用 **射线检测**！
2. **Layer 碰撞矩阵（Collision Matrix）**：去 `Edit` → `Project Settings` → `Physics` 最底下，**取消勾选不需要碰撞的图层交叉格**（比如 `Bullet` 绝不撞 `Bullet`、`Player` 不撞自己发射的 `PlayerBullet`），省性能又省 `if` 判断！
3. **⚠️ 性能大坑：别移动没挂 `Rigidbody` 的静态 `Collider`！** 移动纯静态碰撞体会逼迫物理引擎每帧重建碰撞空间树；如果门/移动平台要动，给它挂上 **`Rigidbody` 并勾选 `Is Kinematic`（运动学刚体，不受重力但能被代码合法移动）**。

### 4. 射线检测 `Raycast`（FPS 射击、点击拾取核心）

```csharp
Ray ray = Camera.main.ScreenPointToRay(Mouse.current.position.ReadValue());
if (Physics.Raycast(ray, out RaycastHit hit, 100f))
{
    Debug.Log("鼠标点中了：" + hit.collider.name + "，位置：" + hit.point);
    // 注：hit.rigidbody 是 UnityEngine.Object，用 != null 更安全！
    if (hit.rigidbody != null)
        hit.rigidbody.AddForce(Vector3.up * 300f);
}
```

> **通关作业**：做一个“鼠标左键点场景中带刚体的方块，方块就被向上弹飞”的小功能；并在 `Project Settings → Physics` 里新增 `Enemy` 和 `Bullet` 两个 Layer，关闭 `Bullet ↔ Bullet` 碰撞。

<details>
<summary>💡 查看第 18 课参考答案与常见翻车提示</summary>

- **点不到物体排查清单**：① 物体必须有 `Collider`；② `Camera.main` 要求主摄像机 Tag 必须是 `MainCamera`；③ 射线距离 `100f` 够不够长？
- **为什么两个 `Rigidbody` 碰撞没触发 `OnCollisionEnter`？** 检查双方是否都不小心勾上了 `Is Trigger`，或者它们所在的 Layer 在碰撞矩阵里被取消勾选了！

</details>

---

## 第 19 课：游戏实用数学第 1 讲（向量、三角函数与坐标转换）

**不推导公式证明，只讲在游戏里立刻能用的东西！**

### 1. 向量 `Vector3` = 方向 + 长度
- **算目标方向**：`Vector3 dir = target.position - self.position;`（记住口诀：**终点减起点**！）
- **算两点距离**：`float dist = Vector3.Distance(self.position, target.position);`
- **归一化 `dir.normalized`**：把方向箭头长度强行缩成 `1`，保证各方向同速！

### 2. 三角函数 `sin` / `cos`（漂浮平台与绕圈运动）
```csharp
// 让金币或浮空平台像呼吸一样上下漂浮
float y = startY + Mathf.Sin(Time.time * 2f) * 0.3f;
transform.position = new Vector3(transform.position.x, y, transform.position.z);
```

### 3. 3D ↔ 2D 屏幕坐标转换（怪物头顶飘血条！）
```csharp
// 把怪物头顶世界坐标转成屏幕像素坐标，让 UI 血条死死跟着走！
Vector3 screenPos = Camera.main.WorldToScreenPoint(enemyHead.position);
// 只有 z > 0 时敌人才在摄像机前方（避免背对敌人时血条倒映在屏幕上！）
hpBarUI.gameObject.SetActive(screenPos.z > 0);
hpBarUI.position = screenPos;
```
*(另外：`transform.TransformPoint(localPos)` 把局部坐标变世界坐标，`InverseTransformPoint` 反过来，做“枪口位置/判定箱”很常用。)*

> **通关作业**：用 `Mathf.Cos` 和 `Mathf.Sin` 让一颗小球绕着 `(0, 1, 0)` 点匀速做半径为 `3` 的圆周运动。

<details>
<summary>💡 查看第 19 课参考答案与常见翻车提示</summary>

```csharp
public float radius = 3f;
public float speed = 2f;

void Update()
{
    float x = Mathf.Cos(Time.time * speed) * radius;
    float z = Mathf.Sin(Time.time * speed) * radius;
    transform.position = new Vector3(x, 1f, z);
}
```
- **为什么用 `x = cos, z = sin`？** 因为 `cos² + sin² 永远 = 1`，乘以 `radius` 后到圆心的距离永远等于 `3`！

</details>

---

## 第 20 课：游戏实用数学第 2 讲（点乘、叉乘、插值、四元数）

### 1. 点乘 `Vector3.Dot`（判断在前面还是后面）
两个长度为 `1` 的方向做点乘，结果在 `-1 ~ 1` 之间：`> 0` 在前方，`== 0` 在正侧方，`< 0` 在背后！

### 2. 叉乘 `Vector3.Cross`（判断在左边还是右边）
在 Unity 左手坐标系中，`Vector3.Cross(transform.forward, toEnemy).y`：`> 0` 表示敌人在你**右侧**，`< 0` 表示在**左侧**！

<!-- WIDGET:dotcross -->

```csharp
Vector3 toEnemy = (enemy.position - transform.position).normalized;
float dot = Vector3.Dot(transform.forward, toEnemy);
// 大于 cos(60°/2) = 0.866，说明敌人在前方 60° 扇形视野里！
if (dot > Mathf.Cos(30f * Mathf.Deg2Rad))
    Debug.Log("发现敌人！");
```

### 3. 插值 `Lerp` 与四元数 `Quaternion`
- **`Lerp`（平滑过渡）**：相机柔和跟随、血条缓扣：`Mathf.Lerp(a, b, t)`。
- **`Quaternion`（四元数）**：避免欧拉角万向节死锁。记住 3 招：`LookRotation(dir)`（朝向目标）、`Euler(0, 90, 0)`（角度转四元数）、`Slerp(a, b, speed * Time.deltaTime)`（丝滑转身）。

> **通关作业**：在上方交互图拖着敌人绕一圈亲眼验证点乘和叉乘正负号，然后写出代码：“敌人在前方 90° 视野内且距离 < 8 米时打印警戒”。

<details>
<summary>💡 查看第 20 课参考答案与常见翻车提示</summary>

```csharp
Vector3 offset = enemy.position - transform.position;
offset.y = 0; // 忽略高度差
float dist = offset.magnitude;
float dot = Vector3.Dot(transform.forward, offset.normalized);

// 90° 总视野 = 左右各 45°，cos(45°) ≈ 0.707
if (dist < 8f && dot > Mathf.Cos(45f * Mathf.Deg2Rad))
{
    Debug.Log("警戒！发现敌人！");
}
```
- **高频错误**：忘记把 `offset` 先 `.normalized`，导致点乘值不是 `-1~1` 而是乘上了距离，视野判断全错！

</details>

---

## 第 21 课：Prefab 预制体进阶与多场景切换

### 1. 预制体进阶：嵌套与变体
- **嵌套（Nested Prefab）**：“房子预制体”里包含“门预制体”和“灯预制体”。改了门，所有房子里的门同步更新。
- **变体（Prefab Variant）**：基于“普通史莱姆”派生“火焰史莱姆”，只改颜色和血量；以后给普通史莱姆加新受击音效，变体自动继承！
- **代码动态生成**：`Instantiate(coinPrefab, spawnPos, Quaternion.identity);`

### 2. 多场景切换与异步加载
1. 先把所有场景加进 **`File` → `Build Profiles`（旧版 `Build Settings`）→ `Scene List`**！
2. 切换代码：
```csharp
using UnityEngine.SceneManagement;

SceneManager.LoadScene("Level1");                 // 普通切换
AsyncOperation op = SceneManager.LoadSceneAsync("Level1"); // 异步加载（配合进度条）
```
3. **跨场景保留**：全局音乐/数据管家物体调用 `DontDestroyOnLoad(gameObject);`（**注意防止重复返回主菜单时生成第二个管家！**）。

> **通关作业**：建两个场景 `Menu`（放一个“开始游戏”按钮）和 `Game`，点击按钮异步切换到 `Game` 场景。

<details>
<summary>💡 查看第 21 课参考答案与常见翻车提示</summary>

- **最常见报错**：`Scene 'Game' couldn't be loaded because it has not been added to the build settings`。→ 打开 `File → Build Profiles`，把 `Menu` 和 `Game` 都拖进去（排在最上面的 `0` 号就是打包后最先打开的启动场景！）。

</details>

---

## 第 22 课：UI 系统（UGUI 全家桶 + 中文字体方块避坑！）

1. 右键 → `UI` → `Canvas`（画布）。
2. **`Canvas Scaler` 必设**：`UI Scale Mode` → **`Scale With Screen Size`**，`Reference Resolution` → `1920 x 1080`。
3. **RectTransform 锚点（Anchor）**：把血条钉在左上角、技能按钮钉在右下角，换竖屏/带鱼屏都不会跑偏！

<!-- WIDGET:ugui_anchor -->

4. **常用组件**：`Image`、`TextMeshPro`（高清文字）、`Button`、`Slider`、`Scroll View`。

### ⚠️ 中文项目必踩坑：TextMeshPro 中文显示成“口口口”方块！
默认 TMP 字体只有英文字母，打汉字全变白框！解决 3 步：
1. 下载一款可免费商用的中文字体（如 **思源黑体 / Noto Sans SC** 的 `.ttf/.otf` 文件）拖进 `Assets/Fonts/`。
2. 顶部菜单 `Window` → `TextMeshPro` → **`Font Asset Creator`**，选中刚才字体，`Atlas Resolution` 选 `2048 x 2048`（动态模式或常用 3500 汉字集），点击 `Generate Font Asset` → `Save`。
3. 把生成的 TMP 字体资产拖进文字组件的 `Font Asset` 栏（或在 `TMP Settings` 设成默认字体），**中文立刻丝滑高清！**

> **通关作业**：做好“左上角血条（Slider）+ 右上角中文分数（TMP）+ 中间暂停弹窗”，用上面交互图对比“错放中心锚点”和“贴角锚点”在竖屏下的区别。

<details>
<summary>💡 查看第 22 课参考答案与常见翻车提示</summary>

- **按钮点不动 3 大原因**：① 场景里不小心删掉了 `EventSystem` 物体；② 上面盖着一张看不见的透明 `Image` 且勾了 `Raycast Target`；③ `Canvas` 上少了 `Graphic Raycaster` 组件。
- **动态 TMP 中文字体小贴士**：开发期先用 `Dynamic` 模式最省事，正式上线前再按项目实际用到的汉字导出静态精简图集，省几十 MB 包体和内存！

</details>

---

## 第 23 课：【新增必修】UGUI 深度优化、虚拟列表与业务 3 大常客

### 1. UGUI 四大核心优化原则（面试必考！）
1. **Canvas 动静分离**：只要 Canvas 里有一个元素每帧变化，**整个 Canvas 都会重新合并网格（Rebuild）**！把静态背景和动态血条/倒计时拆成不同的子 Canvas。
2. **关掉多余 `Raycast Target`**：纯装饰图、静态文字全取消勾选！
3. **优先用 `RectMask2D` 代替 `Mask`**：矩形列表裁剪一律用 `RectMask2D`，更省 DrawCall。
4. **打图集（Sprite Atlas）**：同一界面几十张小图标拼进一张大图。

### 2. 虚拟列表（无限循环滚动列表）核心原理
1000 件道具绝不创建 1000 个格子！屏幕一次只看得见 10 个，就只创建 **12 个格子** 循环复用——滚出顶部的瞬间挪到底部并刷新成新数据！

### 3. 上班天天写的业务 UI 三大常客
- **红点系统（Red Dot）**：用一棵树（如 `主城 → 背包 → 装备 → 新武器`）管理小红点数量：子节点有红点，父节点自动亮起，打开查看后数量 `-1` 逐级熄灭！
- **新手引导遮罩**：全屏半透明黑色遮罩，用挖洞 Shader 或反向遮罩只露出“点击开始按钮”那个洞，屏蔽其它所有地方点击。
- **通用弹窗 / Toast 飘字**：写一个全局 `ToastManager.Show("金币不足！")` 搭配对象池 + DOTween 上飘淡出，全项目随处一行调用！

> **通关作业**：把第 22 课 UI 里所有纯装饰图和文字取消 `Raycast Target`，并将动态分数栏拆出独立子 `Canvas`。

<details>
<summary>💡 查看第 23 课参考答案与常见翻车提示</summary>

- **子 Canvas 坑**：给子物体加了 `Canvas` 组件后，如果这个子 Canvas 里面有 **Button 按钮**，**必须同时加上 `Graphic Raycaster` 组件**，否则按钮会点不动！
- **面试话术**：“1000 件道具用虚拟列表，只实例化可视区域 + 缓冲的十几个 Item，滚动时复用位移并刷新数据，内存和 Rebuild 消耗都是 O(1) 常数级。”

</details>

---

## 第 24 课：角色动画系统（Animator + FBX/人形/根运动坑）

1. **Animator Controller**：状态卡片（`Idle` / `Run` / `Attack`）+ 参数（`Float/Bool/Trigger`）+ 连线条件。
2. **Blend Tree（融合树）**：按速度在待机→慢走→快跑间平滑过渡。
3. **Animation Event（动画事件）**：挥刀挥到 `0.35s` 帧才调 `DealDamage()`。
4. **IK（反向动力学）**：让脚贴合斜坡、头看向敌人。

### ⚠️ 导入 3D 模型与动画必知 3 个参数！
1. **FBX 缩放坑（`0.01` / `100`）**：从 Blender/Maya 导入的模型有时比正方体大 100 倍或小 100 倍 → 选中 `.fbx` 文件，在 `Model` 页签调 **`Scale Factor`** 或让美术导出前统一厘米/米单位！
2. **`Humanoid`（人形重定向）**：在 `.fbx` 的 `Rig` 页签把 `Animation Type` 改成 **`Humanoid`**——以后在 Mixamo 等网站下的任何免费跑步/挥剑动作，**都能直接套给你的所有不同体型人型角色共用！**
3. **`Root Motion`（根运动）**：动画自带位移（如前冲斩往前跨 2 米）。想让动画精准带动角色位移就勾 `Apply Root Motion`；想完全由代码掌控移动速度（多数多人/爽游）就**关掉它**，避免角色“原地滑步”或“莫名飞走”！

> **通关作业**：给一个方块用 `Animation` 窗口录制“放大”和“抖动”两个小动画，通过 `Animator` 状态机和空格键 `Trigger` 切换。

<details>
<summary>💡 查看第 24 课参考答案与常见翻车提示</summary>

- **为什么按空格攻击动作要等 1 秒才播出来？** 选中连线箭头，**取消勾选 `Has Exit Time`** 并把 `Transition Duration` 调小到 `0.05`！这样就能“随按随挥刀”，动作手感立刻变脆！

</details>

---

## 第 25 课：声音（含 AudioMixer）、粒子、智能镜头与过场

- **Audio 基础**：`AudioListener`（全场景唯一耳朵）+ `AudioSource`（喇叭）+ `PlayOneShot()`（可叠加短音效）。
- **`AudioMixer`（音频混音器，设置面板必备！）**：
  - `Project` 右键 `Create` → `Audio Mixer`，分出 `Master` → `BGM` 和 `SFX` 两条轨道，把对应 `AudioSource` 的 `Output` 连过去。
  - **滑块换算公式（面试/实战常踩！）**：滑块值是线性的 `0.0001 ~ 1`，但音量分贝 dB 是对数！一定要写：
    ```csharp
    audioMixer.SetFloat("SFXVol", Mathf.Log10(Mathf.Clamp(sliderVal, 0.0001f, 1f)) * 20f);
    ```
- **Particle System（粒子特效）**：爆炸、火花、下雨、剑气。
- **Cinemachine 3.x（智能镜头，Unity 6 默认）**：第三人称跟随、防穿墙、受击震屏（Impulse）。**⚠️ 照抄 2.x 老教程必看改名**：命名空间改为 **`using Unity.Cinemachine;`**；`CinemachineVirtualCamera` / `CinemachineFreeLook` 统一改为 **`CinemachineCamera`**（不再有隐藏的 `cm` 子物体，改为直接挂普通组件）；防穿墙 `CinemachineCollider` 改为 **`CinemachineDeoccluder`**。
- **Timeline（过场演出）**：类似剪辑软件时间轴编排剧情与 Boss 登场。

> **通关作业**：创建一个粒子烟花效果，并用一个 `AudioMixer` 做出能同时调节所有音效大小的小滑块。

<details>
<summary>💡 查看第 25 课参考答案与常见翻车提示</summary>

- **为什么滑块拖到 0 报错或变 `NaN`？** 因为 `Mathf.Log10(0)` 是负无穷！所以上面代码里一定要用 `Mathf.Clamp(sliderVal, 0.0001f, 1f)` 兜底！
- 记得在 `AudioMixer` 面板右键 `Volume` 选择 **`Expose 'Volume' to script`** 并改名成 `SFXVol`，代码里才能搜到它。

</details>

---

## 第 26 课：跨职能沟通课——看懂美术与策划的“黑话”

### 美术高频黑话
- **面数 / 三角面（Tris）**：越多越精细但越吃显卡。
- **UV 展开**：把 3D 盒子剪开摊平，决定贴图怎么铺到模型上。
- **法线贴图（Normal Map）**：蓝紫色图，**不加面数**却让平面看起来凹凸有致。
- **PBR 材质**：基于物理渲染标准（BaseColor / Metallic / Smoothness）。
- **骨骼绑定（Rigging）**：给模型装虚拟骨头方便做动作。
- **LOD（多细节层次）**：远低近高，自动切换模型面数省性能。
- **贴图 `Read/Write Enabled` 大坑**：在贴图导入面板误勾这个选项，会让贴图在内存和显存里**各存一份（双倍吃内存！）**——除非代码真要读像素，否则**永远别勾！**

### 策划高频黑话
- **核心循环（Core Loop）**：玩家反复在干的事（如打怪 → 掉装 → 变强 → 打更强怪）。
- **打击感三要素**：动画节奏 + **顿帧（Hitstop）** + 声画反馈（音效/粒子/闪白/震屏）。
- **权重随机**：按各奖励权重区间掷骰子（总权重求和 → 随机 `0~总和` → 扣减找命中格）。

> **通关作业**：用大白话写下“法线贴图”、“LOD”和“取消勾选 `Read/Write Enabled`”各自省了什么资源。

<details>
<summary>💡 查看第 26 课参考答案与常见翻车提示</summary>

- **法线贴图**：用贴图光影欺骗眼睛模拟凹凸细节，**省模型面数（GPU 顶点开销）**。
- **LOD**：远处物体换低面数版本，**省渲染三角形开销**。
- **关闭 `Read/Write Enabled`**：无需让 CPU 在系统内存里保留第二份贴图副本，**直接省一半该贴图的内存占用**！

</details>

---

# 阶段四：AI 寻路、数据与第一个完整小游戏（第 27～29 课）

> **阶段目标**：补齐寻路和存档（含 `JsonUtility` 和安卓路径大坑避雷），并手把手完成 **保姆级实战项目 1《滚动小球吃金币》+ 打包 `.exe`**，彻底打破“教程地狱”！

---

## 第 27 课：让敌人自己绕路追你（NavMesh 自动寻路）

### 3 步快速实现（Unity 6 使用 AI Navigation 包）
1. 在 `Package Manager` 确认安装了 **`AI Navigation`**。
2. 给地面加上 **`NavMeshSurface`** 组件，点 **`Bake`（烘焙）**——可行走区域会覆盖半透明蓝色，障碍物周围自动留出空隙。
3. 给敌人挂载 **`NavMeshAgent`** 组件，写 3 行代码：

```csharp
using UnityEngine;
using UnityEngine.AI;

public class EnemyChase : MonoBehaviour
{
    public Transform player;
    private NavMeshAgent agent;

    void Start() => agent = GetComponent<NavMeshAgent>();

    void Update()
    {
        if (player != null)
            agent.SetDestination(player.position); // 敌人自动绕墙追你！
    }
}
```

> **提示**：动态开关的门可以挂 **`NavMeshObstacle`** 并勾上 **`Carve`**，门一关敌人就会自动重新绕远路！

> **通关作业**：摆几面墙做成简单迷宫，烘焙后运行测试敌人是否会聪明绕墙追到你；再给一扇门加 `NavMeshObstacle (Carve)` 试试挡路。

<details>
<summary>💡 查看第 27 课参考答案与常见翻车提示</summary>

- **烘焙完没出现蓝色区域怎么办？** 检查 `NavMeshSurface` 的 `Collect Objects`（默认 `All`），确保地面有 `Mesh Renderer` 或 `Collider` 且缩放正常（`Plane` 默认可用）。
- **敌人贴墙卡住？** 检查 `NavMeshAgent` 的 `Radius`（半径）是不是比门洞还宽！

</details>

---

## 第 28 课：游戏存档与配置数据（避开 JsonUtility & 安卓路径大坑！）

### 1. `PlayerPrefs`（零碎设置：音量、最高分）
```csharp
PlayerPrefs.SetInt("HighScore", 999);
PlayerPrefs.Save();
int best = PlayerPrefs.GetInt("HighScore", 0);
```

### 2. JSON 文件读写 + ⚠️ 两大商业必知陷阱！
```csharp
using System.IO;
using UnityEngine;

[System.Serializable] // 必须加，否则转成 "{}"！
public class SaveData
{
    public int level = 1;
    public int gold = 100;
}

public static class SaveHelper
{
    static string PathFile => Path.Combine(Application.persistentDataPath, "save.json");

    public static void Save(SaveData data) => File.WriteAllText(PathFile, JsonUtility.ToJson(data, true));
    public static SaveData Load() => File.Exists(PathFile)
        ? JsonUtility.FromJson<SaveData>(File.ReadAllText(PathFile))
        : new SaveData();
}
```
- **陷阱 1：`JsonUtility` 不支持 `Dictionary` 和顶层数组！** 直接传 `Dictionary` 会静默存出空对象！解决方案：包一层 `class Wrapper { public List<...> items; }`，或者在商业项目里通过 Package Manager 安装官方提供的 **`com.unity.nuget.newtonsoft-json`（`Newtonsoft.Json`）**！
- **陷阱 2：跨平台路径区别！**
  - `Application.persistentDataPath`：**可读写**，适合存玩家存档（PC/手机都能用 `File.WriteAllText`）。
  - `Application.streamingAssetsPath`：**只读**，打包后在 **Android APK 压缩包内部**，**绝不能用 `File.ReadAllText` 直接读！** 必须走 **`UnityWebRequest`** 异步读取！

### 3. `ScriptableObject`（像资料卡片一样存武器/怪物配置）
```csharp
[CreateAssetMenu(fileName = "NewWeapon", menuName = "GameData/Weapon")]
public class WeaponData : ScriptableObject
{
    public string weaponName;
    public int damage;
    public float attackSpeed;
}
```

> **通关作业**：写“按 K 保存金币、关掉重开后按 L 读取”，并打印 `Application.persistentDataPath` 亲自打开生成的 `save.json` 看一眼。

<details>
<summary>💡 查看第 28 课参考答案与常见翻车提示</summary>

- 如果打开 `save.json` 发现只有 **`{}`** 空括号：99% 是忘了给 `SaveData` 类加 **`[System.Serializable]`**，或者里面字段写成了 `private` 且没加 `[SerializeField]`！
- 如果用 `UnityWebRequest.Get(path)` 读 Android 的 `StreamingAssets`，不需要自己加 `file://`（`streamingAssetsPath` 在安卓自带 `jar:file://` 前缀）。

</details>

---

## 第 29 课：【实战项目 1】保姆级 3D《滚动小球吃金币》+ 打包 `.exe`

**🎉 恭喜走到第一个里程碑！** 下面给你**完整层级树 + 精确参数 + 4 份可直接复制运行的完整脚本**，照着一步步做，100% 能跑通并打包给朋友玩！

### 第 1 步：新建场景与搭场地（对照 Hierarchy 树摆放）

```text
RollBallScene
 ├── Main Camera         → Pos (0, 10, -10), Rot (45, 0, 0), 挂 CameraFollow
 ├── Directional Light   → Rot (50, -30, 0)
 ├── Ground (Plane)      → Pos (0, 0, 0), Scale (2, 1, 2)  [20×20米]
 ├── Walls (空物体)
 │    ├── Wall_N (Cube)  → Pos (0, 0.5, 10),  Scale (20, 1, 0.5)
 │    ├── Wall_S (Cube)  → Pos (0, 0.5, -10), Scale (20, 1, 0.5)
 │    ├── Wall_E (Cube)  → Pos (10, 0.5, 0),  Scale (0.5, 1, 20)
 │    └── Wall_W (Cube)  → Pos (-10, 0.5, 0), Scale (0.5, 1, 20)
 ├── Player (Sphere)     → Pos (0, 0.5, 0), Tag 设为 "Player", 加 Rigidbody, 挂 BallController
 ├── Coins (空物体)       → 摆 10 个 Coin 预制体
 ├── GameManager (空物体) → 挂 GameManager + AudioSource (放一个清脆音效)
 └── Canvas (UI)         → Canvas Scaler 改 Scale With Screen Size (1920x1080)
      ├── ScoreText (TMP)   → 锚点右上角，初始文本 "金币：0 / 10"
      └── WinPanel (Panel)  → 初始取消勾选左上角 Active！内含"恭喜通关！"和"再来一局"Button
```

### 第 2 步：制作金币预制体（Coin Prefab）
1. 创建 `Cylinder`，命名为 `Coin`，`Scale = (0.8, 0.08, 0.8)`，`Rotation = (90, 0, 0)`，给它穿上黄色材质。
2. 删除它自带的 `Capsule Collider`，改为添加 **`Sphere Collider`**，并**勾选 `Is Trigger`！**
3. Tag 设为 **`Coin`**（在 Inspector `Tag → Add Tag...` 里新建）。
4. 挂上下面的 `CoinRotate.cs`，然后拖进 `Assets/Prefabs/` 文件夹做成模具，再复制摆满 10 颗！

### 第 3 步：4 份完整可运行脚本（放进 `Assets/_Scripts/`）

**① `CoinRotate.cs`（挂在金币预制体上）**
```csharp
using UnityEngine;

public class CoinRotate : MonoBehaviour
{
    public float rotateSpeed = 120f;
    void Update() => transform.Rotate(0, rotateSpeed * Time.deltaTime, 0, Space.World);
}
```

**② `CameraFollow.cs`（挂在 `Main Camera` 上，把 `Player` 拖进 `Target`）**
```csharp
using UnityEngine;

public class CameraFollow : MonoBehaviour
{
    public Transform target;
    private Vector3 offset;

    void Start()
    {
        if (target != null) offset = transform.position - target.position;
    }

    // 摄像机跟随放 LateUpdate，防画面抖动！
    void LateUpdate()
    {
        if (target != null)
            transform.position = Vector3.Lerp(transform.position, target.position + offset, 10f * Time.deltaTime);
    }
}
```

**③ `GameManager.cs`（挂在空物体 `GameManager` 上，拖好 UI 和音效）**
```csharp
using TMPro;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

public class GameManager : MonoBehaviour
{
    public static GameManager Instance { get; private set; }

    public int totalCoins = 10;
    public TMP_Text scoreText;
    public GameObject winPanel;
    public Button restartBtn;
    public AudioSource audioSource;
    public AudioClip coinClip;

    private int collected = 0;

    void Awake() => Instance = this;

    void Start()
    {
        RefreshUI();
        if (winPanel != null) winPanel.SetActive(false);
        if (restartBtn != null) restartBtn.onClick.AddListener(Restart);
    }

    public void AddCoin()
    {
        collected++;
        if (audioSource != null && coinClip != null)
            audioSource.PlayOneShot(coinClip);
        RefreshUI();

        if (collected >= totalCoins && winPanel != null)
            winPanel.SetActive(true);
    }

    void RefreshUI()
    {
        if (scoreText != null) scoreText.text = $"金币：{collected} / {totalCoins}";
    }

    public void Restart()
    {
        // 注意：重新加载当前场景会自动重置所有非 static 状态！
        SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex);
    }
}
```

**④ `BallController.cs`（挂在 `Player` 小球上）**
```csharp
using UnityEngine;
using UnityEngine.InputSystem;

[RequireComponent(typeof(Rigidbody))]
public class BallController : MonoBehaviour
{
    public float moveForce = 12f;
    private Rigidbody rb;
    private Vector3 moveInput;

    void Start() => rb = GetComponent<Rigidbody>();

    void Update()
    {
        float x = 0, z = 0;
        var kb = Keyboard.current;
        if (kb != null)
        {
            if (kb.wKey.isPressed || kb.upArrowKey.isPressed) z += 1;
            if (kb.sKey.isPressed || kb.downArrowKey.isPressed) z -= 1;
            if (kb.aKey.isPressed || kb.leftArrowKey.isPressed) x -= 1;
            if (kb.dKey.isPressed || kb.rightArrowKey.isPressed) x += 1;
        }
        moveInput = new Vector3(x, 0, z).normalized;
    }

    void FixedUpdate() => rb.AddForce(moveInput * moveForce);

    void OnTriggerEnter(Collider other)
    {
        if (other.CompareTag("Coin"))
        {
            other.gameObject.SetActive(false); // 或 Destroy(other.gameObject)
            if (GameManager.Instance != null) GameManager.Instance.AddCoin();
        }
    }
}
```

### 第 4 步：打包成独立可执行文件（Windows / Mac / Linux）
1. 打开 `File` → `Build Profiles`（旧版 `Build Settings`），确认 `RollBallScene` 在 `Scene List` 里。
2. 选择当前电脑对应的平台（`Windows` / `macOS` / `Linux`）→ 点 **`Build`**，选纯英文空文件夹（如 `D:\Builds\RollBall\` 或 `~/Builds/RollBall/`）。
3. 运行成品发给朋友试玩：
   - **Windows**：双击 `RollBall.exe`；
   - **Mac**：打开 `RollBall.app`（首次被拦时右键 → 打开）；
   - **Linux**：终端执行 `chmod +x RollBall.x86_64 && ./RollBall.x86_64`（若未安装对应平台模块，先回 Unity Hub 添加 Build Support）。

> **通关作业**：完整跑通并打出当前系统的独立安装包（`.exe` / `.app` / `.x86_64`）；再挑战给自己加一个功能——**“倒计时 30 秒，时间到了还没吃完 10 颗就弹出失败面板！”**

<details>
<summary>💡 查看第 29 课参考答案与常见翻车提示</summary>

- **30 秒倒计时参考思路**：在 `GameManager` 加 `public float remainTime = 30f;`、`private bool isGameOver;`；在 `Update` 里 `if (isGameOver) return; remainTime -= Time.deltaTime;`；刷新 UI 显示 `Mathf.CeilToInt(remainTime)`；归零时弹 `losePanel` 并设 `isGameOver = true;`（吃满 10 颗同样设 `isGameOver = true;`）。
- **高频翻车排查**：① 撞到金币没反应 → 检查金币 Collider 是否勾 `Is Trigger`、Tag 是否拼成 `Coin` 区分大小写；② 小球按 WASD 不动 → 确认 `Active Input Handling` 已启用新版 Input System、`Player` 挂了 `Rigidbody`、没有 `winPanel` 报错中断！

</details>

---

# 阶段五：公司级工程化、老项目与常用插件（第 30～36 课）

> **阶段目标**：补齐“自己写着玩”和“进公司写商业项目”之间最大的鸿沟，学会团队协作、常用架构设计模式、资源管理、工业插件、编辑器工具、以及**怎么快速看懂公司几十万行的老代码**。

---

## 第 30 课：Git 版本控制与团队协作

**Git = 游戏开发界的无限后悔药 + 多人合作神器。** 永远别再存 `MyGame_最终版_真的最终版_改2.zip`！

### 1. 必记 6 个命令（也可以配合 GitHub Desktop / Sourcetree 可视化用）

```bash
git init                  # 初始化仓库
git status                # 看哪些文件改了
git add .                 # 把改动放进暂存区
git commit -m "新增金币系统" # 拍一张存档快照！
git checkout -b feat-ui   # 新建一条分支开发 UI，不搞坏主分支
git merge feat-ui         # 开发测试完合并回主分支
```

### 2. Unity 项目 Git 三大铁律
1. **必须配 Unity 专用 `.gitignore`**：忽略 `Library/`、`Temp/`、`Obj/`、`Logs/`、`Builds/` 等几十 G 的自动生成缓存（**提示**：万一 `Library/` 损坏，直接删掉它重开 Unity 就能自动重新生成，只是要等几分钟！）。
2. **必须提交 `.meta` 文件**：Unity 靠 `.meta` 里的唯一编号（GUID）记住材质/脚本挂在谁身上！丢了 `.meta` 全场景变粉红色、脚本全部 `Missing`！
3. **防止场景文件冲突**：`Project Settings` → `Editor` 把 `Asset Serialization Mode` 设为 `Force Text`；**多个人不要同时改同一个 `.unity` 场景**，多拆成独立的 `Prefab` 分工改！

> **通关作业**：注册 GitHub 或 Gitee，把第 29 课的《滚动小球》用正确的 Unity `.gitignore` 推送上去。

<details>
<summary>💡 查看第 30 课参考答案与常见翻车提示</summary>

- **怎么确认 `.gitignore` 生效了？** 执行 `git status` 时**不应该看到 `Library/`、`Temp/` 或 `.exe` 打包目录**！如果已经误传了，用 `git rm -r --cached Library` 从追踪列表移除（本地文件不会删！）。
- **别人拉了我的工程发现满地粉红/Missing？** 99% 是你没提交 `.meta` 文件！

</details>

---

## 第 31 课：游戏高频设计模式实战

设计模式不是炫技，而是**前人总结的“怎么写代码以后好改、不崩”的固定套路**。先吃透这 5 个最常用的：

| 模式 | 一句话人话 | 游戏里最常在哪用 |
| :--- | :--- | :--- |
| **单例 Singleton** | 全游戏保证只有 1 个总管家，随处都能叫到它 | `AudioManager`、`GameManager`（切勿滥用！） |
| **观察者 / 事件中心** | A 只管喊话，B/C/D 各自订阅反应（解耦！） | 击杀怪物通知任务系统、成就系统、UI |
| **有限状态机 FSM** | 角色同一时刻只能处于 1 个状态，规则清晰 | 玩家：待机 ↔ 跑 ↔ 跳 ↔ 攻击 ↔ 死亡 |
| **对象池 Object Pool** | 子弹/伤害数字/小怪用完**隐藏回收**，下次复用 | 射击游戏高频发子弹，彻底消灭卡顿！ |
| **MVP / MVC 分离** | 界面只管显示，数据只管算，中间人负责传话 | 复杂背包、商店、排行榜界面 |

### 精简版对象池核心代码（面试高频手写！）

```csharp
using System.Collections.Generic;
using UnityEngine;

public class SimplePool : MonoBehaviour
{
    public GameObject prefab;
    private readonly Queue<GameObject> pool = new Queue<GameObject>();

    public GameObject Get(Vector3 pos)
    {
        GameObject obj = pool.Count > 0 ? pool.Dequeue() : Instantiate(prefab);
        obj.transform.position = pos;
        obj.SetActive(true);
        return obj;
    }

    public void Release(GameObject obj)
    {
        obj.SetActive(false);
        pool.Enqueue(obj);
    }
}
```
*(Unity 2021+ 也内置了 `UnityEngine.Pool.ObjectPool<T>`，可以直接用！)*

> **通关作业**：用 `SimplePool` 改写一个“按空格连发小球，2 秒后自动回收”的测试，思考对象回收时如果不重置速度 **`rb.linearVelocity = Vector3.zero`**（Unity 6 起替代旧版 `rb.velocity`）会发生什么。

<details>
<summary>💡 查看第 31 课参考答案与常见翻车提示</summary>

- **“脏数据残留”经典 Bug**：上次发射的子弹/小球还带着残余速度、旧血量、旧中毒状态或拖尾粒子 `TrailRenderer` 痕迹；下次 `Get()` 拿出来瞬间会朝奇怪方向飞走！→ **铁律：在 `Get()` 或 `Release()` 时必须重置位置、速度、血量、计时器和特效轨迹（`trail.Clear()`）！**

</details>

---

## 第 32 课：UI 框架与 Addressables 资源管理

### 1. 简单好用的“UI 栈”管理思路
打开界面 A → 再弹设置面板 B → 再弹确认框 C：把打开的面板依次压进 `Stack<BasePanel>`（栈），玩家按 **`ESC` / 手机返回键** 时，自动弹出并关闭最顶层的 C → B → A，永远不会点错！

### 2. 为什么商业项目不乱用 `Resources` 文件夹？
- `Resources` 里的东西不管用不用**都会全塞进初始安装包**，拖慢启动速度、撑大包体。
- 不方便后续做**热更新**（不重下安装包替换资源）。

### 3. Addressables（Unity 官方现代资源管理系统，Unity 6 使用 `2.x`）
Addressables 2.x 升级了二进制资源目录（Catalog）与内存追踪。给预制体/贴图勾上 `Addressable` 并起个名字（如 `"Enemy_Slime"`），统一异步加载与释放：
```csharp
using UnityEngine.AddressableAssets;

var handle = Addressables.LoadAssetAsync<GameObject>("Enemy_Slime");
await handle.Task;
Instantiate(handle.Result);

// 不用时释放内存！（成对出现，防泄漏！）
Addressables.Release(handle);
```

> **通关作业**：在 `Package Manager` 安装 `Addressables`，把一个预制体标记为 Addressable，并在代码里通过名字加载它。

<details>
<summary>💡 查看第 32 课参考答案与常见翻车提示</summary>

- **重要提醒**：`Addressables.Release(handle)` 应该在你 **不再需要该实例或场景卸载时** 调用，**千万别刚 `Instantiate` 完还没用就把材质贴图所在的 `handle` 给卸载了**（否则会导致物体丢失材质变粉红！）。

</details>

---

## 第 33 课：商业配表与多语言（数据驱动）

### 1. 商业配表标准流程
策划在 **Excel 表格**里填好怪物血量、道具价格 → 用导表工具（国内开源界最流行 **`Luban`**，或简易 Python 脚本）一键导出成 JSON / 二进制 → 游戏启动时自动读进字典。

### 2. 多语言（Localization）核心思路
界面文字**绝不直接写死中文 `"开始游戏"`**，而是存 Key `"ui_btn_start"`，运行时查语言字典动态替换；同时注意英文/德文比中文长很多，UI 按钮要留出宽度缓冲或启用 `Auto Size`！

> **通关作业**：写一张简单 CSV/JSON 表包含 3 件道具（`id, name, price`），启动时读进 `Dictionary<int, ItemConfig>` 并打印出 `ID = 2` 的道具名。

<details>
<summary>💡 查看第 33 课参考答案与常见翻车提示</summary>

```csharp
[System.Serializable]
public class ItemConfig { public int id; public string name; public int price; }
[System.Serializable]
public class ItemTable { public ItemConfig[] items; } // JsonUtility 不能直接解析顶层数组，必须包一层！

// json 内容示例：{ "items": [ {"id":1,"name":"红药","price":15}, {"id":2,"name":"铁剑","price":100} ] }
var table = JsonUtility.FromJson<ItemTable>(jsonText);
var dict = new Dictionary<int, ItemConfig>();
foreach (var it in table.items) dict[it.id] = it;
Debug.Log(dict[2].name); // 输出：铁剑
```

</details>

---

## 第 34 课：工业级高频插件实战（DOTween + UniTask）

### 1. DOTween（丝滑动画神器，几乎每个 Unity 项目都有！）
```csharp
using DG.Tweening;

// 弹窗从 0 弹到 1，带 Q 弹回弹；加 .SetUpdate(true) 让暂停时照样能播！
panel.localScale = Vector3.zero;
panel.DOScale(1f, 0.35f).SetEase(Ease.OutBack).SetUpdate(true);

transform.DOMove(new Vector3(0, 5, 0), 1f);
```
*(避坑：物体销毁前在 `OnDestroy` 里调用 `transform.DOKill()` 或 `panel.DOKill()`，避免回调报错！)*

### 2. Unity 6 `Awaitable` vs `UniTask`（高性能零 GC 异步）
- **Unity 6 原生 `Awaitable`**：零外部依赖，适合写简单等待、下一帧、通用插件库（`await Awaitable.NextFrameAsync();`）。
- **`UniTask`（商业项目首选）**：`Awaitable` 的全面加强版，支持 `WhenAll / WhenAny`、超时控制、`Async LINQ` 与 `UniTask Tracker` 泄漏追踪窗口，且两者可通过 `.AsUniTask()` 互通：

```csharp
using Cysharp.Threading.Tasks;

async UniTaskVoid ShowTipAsync()
{
    tipObj.SetActive(true);
    // 传入 destroyCancellationToken，物体销毁时自动取消异步等待，杜绝空引用！
    await UniTask.Delay(2000, cancellationToken: this.GetCancellationTokenOnDestroy());
    if (tipObj != null) tipObj.SetActive(false);
}
```

> **通关作业**：接入免费版 DOTween，给“打开/关闭暂停弹窗”加上 Q 弹缩放动画，并确保 `Time.timeScale = 0` 时动画依然流畅播放。

<details>
<summary>💡 查看第 34 课参考答案与常见翻车提示</summary>

- 如果暂停弹窗卡在原地不动，99% 是忘了加 **`.SetUpdate(true)`**！
- **别忘授权**：DOTween 安装后必须先点一次弹出的 `Tools → Demigiant → DOTween Utility Panel → Setup DOTween...` 才能编译通过！

</details>

---

## 第 35 课：Unity 编辑器工具开发（面试大加分！）

把编辑器脚本放进名为 **`Editor`** 的文件夹里，打包时 Unity 会自动排除。

```csharp
using UnityEditor;
using UnityEngine;

public class BatchRenameWindow : EditorWindow
{
    private string prefix = "Prop_";

    [MenuItem("Tools/批量重命名工具")]
    static void Open() => GetWindow<BatchRenameWindow>("批量重命名");

    void OnGUI()
    {
        prefix = EditorGUILayout.TextField("前缀名称：", prefix);
        if (GUILayout.Button("重命名当前选中的所有物体"))
        {
            var objs = Selection.gameObjects;
            for (int i = 0; i < objs.Length; i++)
            {
                Undo.RecordObject(objs[i], "Batch Rename"); // 支持 Ctrl+Z 撤销！
                objs[i].name = $"{prefix}{i + 1:D2}";
            }
        }
    }
}
```
- 顺带了解 **`Gizmos`**：在 `OnDrawGizmosSelected()` 里写 `Gizmos.DrawWireSphere(transform.position, 5f)`，让策划一眼看见怪物警戒圈！

> **通关作业**：复制上面代码放进 `Assets/Editor/BatchRenameWindow.cs`，一口气把 5 个 Cube 改成 `Wall_01` ~ `Wall_05`。

<details>
<summary>💡 查看第 35 课参考答案与常见翻车提示</summary>

- **打包时报错 `The type or namespace name 'UnityEditor' could not be found`？** 一定是你把编辑器脚本放错文件夹、没放在 **`Editor`** 文件夹里（或者没用 `#if UNITY_EDITOR ... #endif` 包起来）！

</details>

---

## 第 36 课：【新增必修】怎么读懂别人写的“几十万行老项目”

### 读陌生项目的 5 步侦探法
1. **先跑起来当玩家玩**：从 `Build Profiles` 第 0 个启动场景点进去，摸清模块与界面。
2. **只抓主干目录**：优先看 `Scripts/Core`、`Managers`、`UI`、`Gameplay`、`Configs`，绕开 `Plugins`、`ThirdParty`。
3. **从“现场证据”倒推**：查按钮点完干啥 → 看 Inspector `OnClick` 绑了谁，或拿面板文字 `Ctrl + Shift + F` 全局搜索！
4. **善用 IDE 两大神技**：**`F12`（转到定义）**、**`Shift + F12`（查找所有引用）**——改函数前先查清全项目有几处在调用！
5. **小步安全修改**：改前先看 `Git Blame` 搞懂前人意图，绝不顺手乱删“看起来没用”的老代码！

> **通关作业**：从 GitHub 克隆一个开源 Unity 3D 小项目（如官方 `StarterAssets` 或任意 MIT 协议示例），用上面 5 步理清“按按键 → 角色移动 → 播动画”的完整调用链并画张简图。

<details>
<summary>💡 查看第 36 课参考答案与常见翻车提示</summary>

- **进阶诀窍**：读不懂一个超大函数时，先在关键入口打一个断点跑起来，看 `Call Stack（调用堆栈）` 面板——它直接把“是谁调了谁、一层一层怎么走到这里的”完整清单列在你眼前，比肉眼翻代码快十倍！

</details>

---

# 阶段六：渲染、性能、安全与多平台上线（第 37～42 课）

> **阶段目标**：啃下初中级面试必问的渲染/合批/Shader 渲染队列/GC/Profiler 优化（含 **栈 vs 堆 GC 可视化互动实验**），并补上商业项目必碰的 **游戏安全、数据埋点与 SDK 接入认知**。

---

## 第 37 课：URP 渲染管线与渲染优化

### 1. 画面是怎么从代码变成像素的？（简化版）
1. **CPU 准备阶段**：剔除视野外/被遮挡物体，打包材质与网格，向 GPU 喊话 **“把这一批画出来！”** —— 每喊一次叫 1 次 **`DrawCall`**！
2. **GPU 渲染阶段**：顶点着色器 → 光栅化 → 片元着色器 → 输出屏幕。

### 2. 三大渲染管线选型
- **Built-in**：老旧内置管线。
- **URP（Universal Render Pipeline）**：**当下绝对主流！** 手机、PC、VR、独立游戏通吃。
- **HDRP**：超高画质电影级 PC/主机写实管线，吃显卡。

### 3. 面试必问：怎么降低 DrawCall？
1. **SRP Batcher（URP 默认开启）**：使用**相同 Shader**（就算材质参数不同），CPU 也能极速提交！
2. **静态合批（Static Batching）**：静止物体勾 `Static` 合并画完（微增内存）。
3. **动态合批 / GPU Instancing**：几百棵一样的树/草/石头，勾材质球 `Enable GPU Instancing` 一次画 1000 棵！
4. **Sprite Atlas 图集** + **Occlusion Culling 遮挡剔除**（被墙挡住的不画）。

> **通关作业**：打开 Game 窗口右上角 **`Stats`** 面板，记下 `Batches`、`SetPass calls`、`Tris`，把几面静止墙勾 `Static` 观察数字变化。

<details>
<summary>💡 查看第 37 课参考答案与常见翻车提示</summary>

- **为什么我勾了 `Static`，`Batches` 还是没降？** 常见原因：那几个物体用了**不同材质**、缩放含有**负值（如 `-1`）**，或开启了 **SRP Batcher** 后 Stats 面板统计方式变成了 `SRP Batch`（此时去 **Frame Debugger** 里看真正合并了没有最准！）。

</details>

---

## 第 38 课：Shader 零基础入门（含渲染队列与深度缓冲）

### 1. 用 Shader Graph 做“溶解消失效果”
1. 右键 `Create` → `Shader Graph` → `URP` → `Lit Shader Graph`（`SG_Dissolve`）。
2. 连线：`Simple Noise`（云朵噪点）→ `Step` 节点（配合 `_DissolveAmount` 滑块）→ 连到 `Alpha`，打开 `Alpha Clipping`！
3. 边缘加亮橙色 `Emission` → 敌人死后像烧成灰烬！

### 2. 认个脸熟：HLSL 代码长什么样
```hlsl
half4 frag(Varyings IN) : SV_Target
{
    half4 tex = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, IN.uv);
    return tex * _BaseColor;
}
```

### 3. ⚠️ 解决半透明特效“互相穿插/闪烁”的 3 个渲染概念
- **渲染队列（RenderQueue）**：Unity 先画 **`Opaque`（不透明，2000）**，再从远到近画 **`Transparent`（半透明，3000）**。
- **深度缓冲（Z-Buffer）**：屏幕每个像素记住“离摄像机最近物体的距离”。
- **`ZTest`（深度测试）与 `ZWrite`（深度写入）**：半透明玻璃/烟雾通常 **`ZWrite Off`**（不挡住后面物体写入深度），否则后面的物体会神秘消失！但两张大面积半透明图重叠时容易因先后排序晃动而闪烁，尽量控制叠加层数。

> **通关作业**：在 Shader Graph 做出一个“边缘发光（`Fresnel Effect` 节点连到 `Emission`）”的科技护盾球体材质，并记住不透明和半透明哪个先画。

<details>
<summary>💡 查看第 38 课参考答案与常见翻车提示</summary>

- **先画谁？** 先画 **`Opaque`（不透明物体）**，再按**从远到近**顺序画 **`Transparent`（半透明物体）**！
- **小提示**：做完护盾后记得打开 `Global Volume` 的 `Bloom` 泛光，能量护盾瞬间帅十倍！

</details>

---

## 第 39 课：内存管理、GC 卡顿与资源规范

### 1. 栈（Stack）vs 堆（Heap）与 GC（垃圾回收）
- **栈**：整齐盘子摞，放得快、用完自动收走（存值类型 `int/float/struct/Vector3`）。
- **堆**：大仓库，存引用类型（`class/string/数组/List`）。垃圾堆满时 **GC 大扫除会暂停游戏几十毫秒 → 突然卡一下！**

<!-- WIDGET:stack_heap -->

### 2. 平时写代码最容易触发 GC 的 5 个坏习惯
1. 在 `Update()` 里疯狂 `new` 对象 / 数组 / `List`。
2. 在 `Update()` 里用 `+` 拼字符串或用 `LINQ`。
3. **装箱拆箱**：把 `int` 塞进 `object`（偷偷在堆上分配内存）。
4. 频繁调用 `GetComponent` 或老旧的 `gameObject.tag == "Player"`（改用缓存引用 + **`CompareTag("Player")`**！）。
5. 协程里每次都 `new WaitForSeconds(1f)`（提前存成字段复用！）。

### 3. 资源规范
- **贴图压缩**：Android 用 **ASTC**；UI 图关掉 `Generate Mip Maps`（省 1/3 内存）；**关掉不需要的 `Read/Write Enabled`（省一半内存）**。
- **音频加载**：短音效选 `Decompress On Load`；长 BGM 选 `Streaming`（边播边读）。

> **通关作业**：去上面交互图点几次“模拟 Update 坏习惯”，亲眼看堆爆满触发红色 GC 卡顿；再检查自己旧脚本改掉 `GetComponent` 和 `tag ==`。

<details>
<summary>💡 查看第 39 课参考答案与常见翻车提示</summary>

- **隐藏 GC 刺客**：`Debug.Log("血量:" + hp)` 忘记打包发布前删掉也会产生字符串拼接 GC！商业项目通常会写一个带 `[Conditional("UNITY_EDITOR")]` 标记的日志封装，正式包里彻底零开销。

</details>

---

## 第 40 课：Profiler 性能剖析实战

**优化第一铁律：永远先测量，不要靠猜！**

### 四大官方侦探工具
1. **Profiler**（`Window → Analysis → Profiler`）：盯 CPU 耗时尖峰和 **`GC.Alloc`** 列！
2. **Memory Profiler**：拍两张内存快照对比，抓“退出关卡后谁没释放”。
3. **Frame Debugger**：一步步回放这一帧每个 DrawCall，抓出合批被打断原因。
4. **Overdraw（过度绘制）**：检查半透明特效是否把同一像素叠画 10 层。

> **通关作业**：故意在 `Update` 里用 `+` 循环拼 3000 次字符串，用 Profiler 截出 `GC.Alloc` 尖峰，改成 `StringBuilder` 后再对比柱状图。

<details>
<summary>💡 查看第 40 课参考答案与常见翻车提示</summary>

- **测量铁律**：在 Unity Editor 里测的耗时包含编辑器界面本身开销（如 `EditorLoop`），**真正靠谱的性能数据一定要勾选 `Development Build + Autoconnect Profiler` 打到目标设备/独立包上测！**

</details>

---

## 第 41 课：多平台打包与真机调试

### 1. Mono vs IL2CPP（面试高频！）
- **Mono**：打包快、适合开发测试。
- **IL2CPP**：先把 C# 转 C++ 再编成原生机器码。**运行快、防反编译强、iOS/Google Play 上线必选！**

### 2. 包体瘦身 4 板斧
1. 查看打包后 `Editor.log` 的资源占比报告，从大到小砍。
2. 压缩贴图（ASTC）和音频（降采样率/压缩）。
3. 删无用资源与超大冗余字体（TMP 精简中文字集）。
4. 合理开启 Managed Stripping Level 代码裁剪（注意保留反射/JSON 类防被误删！用 `link.xml` 保护）。

### 3. 全平台崩溃与运行日志路径（朋友测崩了秒定位！）
- **Windows 打包成品日志**：`C:\Users\你的用户名\AppData\LocalLow\<CompanyName>\<ProductName>\Player.log`（上一局日志叫 `Player-prev.log`）。发给朋友测试闪退时，让他把这个文件发你，拉到最底部看红色堆栈就能直接定位！
- **macOS 打包成品日志**：`~/Library/Logs/<CompanyName>/<ProductName>/Player.log`。
- **Linux 打包成品日志**：`~/.config/unity3d/<CompanyName>/<ProductName>/Player.log`（上一局叫 `Player-prev.log`；`~/.config` 为隐藏目录，文件管理器按 `Ctrl + H` 可显示）。
- **Android 真机抓日志**：装 `Android Build Support` + 开手机 USB 调试，打 `Development Build` 包，用 `Android Logcat` 包或 `adb logcat` 实时抓红色报错与 Crash 堆栈！

> **通关作业**：尝试把项目 1 打成 `WebGL`（网页版）或 `Android APK`，记录一次打包过程中遇到的最大体积文件是啥；如果是桌面端包，顺手打开本地 `Player.log` 看一眼里面记录了什么。

<details>
<summary>💡 查看第 41 课参考答案与常见翻车提示</summary>

- **IL2CPP 打包闪退或报 `MissingMethodException`？** 90% 是 **Managed Stripping Level** 把通过反射/JSON 动态用到的类裁掉了 → 放一份 `Assets/link.xml` 声明保留对应程序集或类即可！

</details>

---

## 第 42 课：【新增必修】基础游戏安全、数据埋点与 SDK 接入认知

### 1. 安全第一铁律：**“永远不要信任客户端！”**
- **单机**：存档加简单 MD5/SHA 校验签名 + 轻度加密，防小白直接记事本改 JSON。
- **网游**：客户端只发请求和播表现，**扣钱、掉装、伤害、抽奖必须服务器算！**

### 2. 数据埋点（Analytics）
封装统一接口 `TrackEvent("level_fail", params)` 记录流失关卡、按钮点击，供策划调优。

### 3. SDK 接入认知（登录 / 支付 / 广告 / 隐私合规）
商业手游必接渠道登录、支付、激励视频广告与**首次启动隐私协议弹窗**。通信本质：Unity C# ↔ 安卓 Java/Kotlin（`AndroidJavaClass`）或 iOS OC/Swift（`DllImport`）双向回调。

> **通关作业**：用 1 分钟口头回答：“为什么抽奖概率和扣钻石逻辑绝不能只写在 Unity 客户端里？”

<details>
<summary>💡 查看第 42 课参考答案与常见翻车提示</summary>

- **核心答法**：客户端运行在玩家可控的手机/电脑上，可以通过反编译代码、内存修改器（CE/GG）、抓包重放攻击篡改血量、钻石和概率结果；只有服务器权威校验扣费与随机发奖，才能保证经济系统不被刷崩。

</details>

---

# 阶段七：高薪进阶专题与计算机内功（第 43～48 课）

> **阶段目标**：补齐科班核心内功（网络、多线程、数据结构与算法，含 **A* 寻路交互演示**）与国内大厂高频考点（热更新、战斗系统），并用 **完整源码版项目 2《俯视角生存射击》** 融会贯通！

---

## 第 43 课：网络基础与联机开发

### 1. 必懂 5 个网络词
- **IP & 端口（Port）**：IP 是大楼地址，端口是房间号（`127.0.0.1:7777` = 本机 7777 号）。
- **HTTP**：请求-响应（登录、公告、排行榜）。
- **TCP**：可靠不丢包按序到达，略慢（聊天、回合制、交易）。
- **UDP**：超快低延迟，可能丢包（射击/MOBA 实时对战，常配 KCP 可靠 UDP）。
- **Protobuf**：比 JSON 更省流量、更快的二进制序列化格式。

### 2. 联机两大同步架构（面试必考！）

| 架构 | 核心原理 | 优点 | 缺点 | 代表游戏 |
| :--- | :--- | :--- | :--- | :--- |
| **状态同步** | 服务器算好所有位置/血量，定期广播 | 公平、防外挂强、易重连 | 服务器压力大、流量高 | MMO、吃鸡、射击 |
| **帧同步（Lockstep）** | 服务器只转发“操作指令”，各端自己算 | 极省流量、回放小 | 需**确定性计算**（防浮点误差）、怕外挂 | MOBA、格斗、RTS |

### 3. 动手体验联机
推荐 **`Netcode for GameObjects`（`2.0+` 新增了分布式权威 Distributed Authority 拓扑）** 或 **`Mirror`**（开源老牌）：开 Host + Client，给玩家挂 `NetworkObject` 与 `NetworkTransform`，5 分钟跑通双人同步移动。

> **通关作业**：能用 1 分钟脱口对比“状态同步 vs 帧同步”各自适合什么游戏；并思考为什么帧同步不能直接用普通 `float` 随便算。

<details>
<summary>💡 查看第 43 课参考答案与常见翻车提示</summary>

- **浮点误差灾难**：不同 CPU/操作系统对 `float` 乘除三角函数的最后一位小数舍入可能微弱不同，10 分钟后两边战局彻底分叉（“不同步”）。所以帧同步通常采用 **定点数（Fixed-Point）** 数学库保证 100% 一致结果！

</details>

---

## 第 44 课：热更新核心原理（国内手游高频考点）

```text
玩家打开 App → 请求服务器对比版本号
  → 有新版本？下载最新资源包（AssetBundle / Addressables）和热更代码
  → 本地加载新资源和新代码覆盖旧玩法 → 无缝进入最新活动！
```

### 两大主流方案对比
- **xLua（Lua 脚本热更）**：老牌稳定、iOS 合规极佳；缺点是要维护 C# + Lua 双语言。
- **HybridCLR（原生 C# 热更，原名 huatuo）**：近几年国内 Unity 圈主流！**直接用纯 C# 写热更代码**（配合 `.asmdef` 划分热更程序集），性能好、开发爽！`v9.0+` 已正式支持 Unity 2022.3 与 Unity 6000.x LTS（注意避开 6000.5 等非 LTS 实验版）。

> **通关作业**：合上教程画出热更新启动流程图，并说出 `xLua` 和 `HybridCLR` 的核心区别。

<details>
<summary>💡 查看第 44 课参考答案与常见翻车提示</summary>

- **一句话区别**：`xLua` 是通过内嵌 Lua 虚拟机跑脚本逻辑热更（双语言）；`HybridCLR` 是在 IL2CPP 运行时扩展出原生 C# 补充元数据与解释执行能力（纯 C# 单语言）。

</details>

---

## 第 45 课：战斗与动作系统进阶

1. **技能框架**：用配置表 / `ScriptableObject` 定义 **前摇 → 判定 → 后摇**、冷却 CD、消耗、范围形状、动画与特效。
2. **Buff / 状态系统**：每个 Buff 实现 `OnAdd`、`OnTick`（持续中毒掉血）、`OnRemove`、叠加层数与互斥。
3. **打击感三件套**：**顿帧（Hitstop）**（短暂停住用真实时间恢复！）+ **受击闪白/击退** + **震屏/音效/粒子**。
4. **行为树（Behavior Tree）**：比多层嵌套 `if/else` 更清晰地编排 Boss AI。

> **通关作业**：用 `StartCoroutine` + `WaitForSecondsRealtime(0.06f)` 写一个“砍中瞬间顿帧，防止连砍时 `timeScale` 永远卡在 0.05”的安全函数。

<details>
<summary>💡 查看第 45 课参考答案与常见翻车提示</summary>

```csharp
private Coroutine hitstopCo;

public void DoHitstop(float duration = 0.06f, float slowScale = 0.05f)
{
    if (hitstopCo != null) StopCoroutine(hitstopCo); // 防连砍叠加卡死！
    hitstopCo = StartCoroutine(HitstopRoutine(duration, slowScale));
}

IEnumerator HitstopRoutine(float duration, float slowScale)
{
    Time.timeScale = slowScale;
    yield return new WaitForSecondsRealtime(duration);
    Time.timeScale = 1f;
    hitstopCo = null;
}
```
- **致命坑**：如果用了 `WaitForSeconds(0.06f)` 而不是 **`WaitForSecondsRealtime`**，时间变成 `0.05` 倍速后它要卡住整整 `1.2 秒` 才能恢复，手感稀烂！

</details>

---

## 第 46 课：多线程、锁与 DOTS/ECS 概览

- **进程 / 线程 / 锁（`lock`）**：防多个线程同时修改同一数据算错（线程安全）。
- **⚠️ Unity 铁律**：`transform`、`Instantiate`、`GameObject` 等绝大多数 API **只能在主线程调用！** 子线程只算纯数学/解析文件，结果放回队列交主线程应用。
- **DOTS / ECS 概览**：当同屏有 **10,000+ 丧尸/弹幕** 时，使用 **ECS（连续内存数据布局）+ Job System（吃满多核）+ Burst Compiler（极致编译加速）**。普通 3D/UI 项目不需要强上！

> **通关作业**：说清“为什么不能在 `Task.Run()` 子线程里直接写 `transform.position = ...`”。

<details>
<summary>💡 查看第 46 课参考答案与常见翻车提示</summary>

- **原因**：Unity 引擎底层 C++ 核心非线程安全，为了避免竞争崩溃，引擎在 API 内部加了主线程校验（直接抛异常 `can only be called from the main thread`）。

</details>

---

## 第 47 课：数据结构与算法实战（含 A* 寻路互动实验！）

面试高频清单：
- **线性结构**：数组 O(1) 访问、链表插删快、**栈**（后进先出 → UI 管理/撤销）、**队列**（先进先出 → 对象池/消息队列）。
- **哈希表 `Dictionary`**：平均 **O(1)** 秒查。
- **树与图**：二叉树、堆/优先队列（A* 必备！）、BFS / DFS 遍历。
- **经典算法**：二分查找 O(log n)、快排/归并排序 O(n log n)。
- **游戏专属两大算法**：
  1. **A*（A 星）寻路**：核心公式 `f(n) = g(n) + h(n)`（`g` = 已走步数，`h` = 曼哈顿估价离终点步数，每次从开放列表挑 `f` 最小格子往外扩！）。
  2. **四叉树 / 八叉树**：按空间划分网格，只检测相邻物体碰撞，告别 `N×N` 暴力计算！

<!-- WIDGET:astar -->

> **通关作业**：在上方交互演示里点格子造一堵 U 型墙，再点「运行 A*」观察它如何绕路找到终点；并试着口头讲出 `g`、`h`、`f` 各自含义。

<details>
<summary>💡 查看第 47 课参考答案与常见翻车提示</summary>

- **`g(n)`**：从起点**已经实际走过**的代价；
- **`h(n)`**：从当前格到终点的**预估剩余**代价（常用曼哈顿距离 `|dx| + |dz|`）；
- **`f(n) = g(n) + h(n)`**：总估价，越小说明这条路越有希望优先探索！
- **如果把 `h` 全设成 `0`**：A* 就退化成标准的 **Dijkstra（迪杰斯特拉）算法**（盲目向四周均匀扩散）。

</details>

---

## 第 48 课：【实战项目 2】3D《俯视角生存射击》（完整核心源码版！）

把 **阶段三～七** 的对象池、射线瞄准、NavMesh 寻路、波次刷怪、DOTween、JSON 最高分存档一次性练成肌肉记忆！

### 1. Hierarchy 层级树 Blueprint

```text
ShooterScene
 ├── Main Camera         → 正交或高空俯视角 Pos (0, 16, -9), Rot (60, 0, 0)
 ├── Directional Light
 ├── Ground (Plane)      → Scale (3, 1, 3), Layer = "Ground", 挂 NavMeshSurface 并 Bake！
 ├── Obstacles (空物体)   → 若干 Cube 障碍物（一起 Bake 进 NavMesh）
 ├── Player (Capsule)    → Tag = "Player", 挂 CharacterController / Rigidbody + PlayerAimShoot
 │    └── FirePoint (空) → 放在枪口前方 Pos (0, 0.5, 0.8)
 ├── Systems (空物体)
 │    ├── BulletPool     → 挂 BulletPool (拖入 Bullet 预制体)
 │    └── WaveSpawner    → 挂 WaveSpawner (拖入 Enemy 预制体 + 4 个出生点 Transform)
 └── Canvas              → 血量 Slider / 波次 / 击杀数 / 最高分 / GameOver 面板
```

### 2. 核心 4 份可运行脚本（放 `Assets/_Scripts/Shooter/`）

**① `BulletPool.cs` + `Bullet.cs`（零垃圾子弹池！）**
```csharp
using System.Collections.Generic;
using UnityEngine;

public class BulletPool : MonoBehaviour
{
    public static BulletPool Instance { get; private set; }
    public Bullet bulletPrefab;
    public int prewarmCount = 30;
    private readonly Queue<Bullet> pool = new Queue<Bullet>();

    void Awake()
    {
        Instance = this;
        for (int i = 0; i < prewarmCount; i++) CreateOne();
    }

    Bullet CreateOne()
    {
        Bullet b = Instantiate(bulletPrefab, transform);
        b.gameObject.SetActive(false);
        pool.Enqueue(b);
        return b;
    }

    public Bullet Spawn(Vector3 pos, Quaternion rot)
    {
        if (pool.Count == 0) CreateOne();
        Bullet b = pool.Dequeue();
        b.transform.SetPositionAndRotation(pos, rot);
        b.ResetState();
        b.gameObject.SetActive(true);
        return b;
    }

    public void Recycle(Bullet b)
    {
        b.gameObject.SetActive(false);
        pool.Enqueue(b);
    }
}
```
```csharp
using UnityEngine;

public class Bullet : MonoBehaviour
{
    public float speed = 22f;
    public float lifeTime = 2f;
    public int damage = 25;
    private float timer;

    public void ResetState() => timer = lifeTime;

    void Update()
    {
        transform.position += transform.forward * speed * Time.deltaTime;
        timer -= Time.deltaTime;
        if (timer <= 0f) BulletPool.Instance.Recycle(this);
    }

    void OnTriggerEnter(Collider other)
    {
        if (other.CompareTag("Enemy") && other.TryGetComponent(out ShooterEnemy enemy))
        {
            enemy.TakeDamage(damage);
            BulletPool.Instance.Recycle(this);
        }
        else if (other.CompareTag("Wall"))
        {
            BulletPool.Instance.Recycle(this);
        }
    }
}
```

**② `PlayerAimShoot.cs`（WASD + 鼠标射线瞄准 + 防 UI 穿透 + 射速冷却）**
```csharp
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;

public class PlayerAimShoot : MonoBehaviour
{
    public float moveSpeed = 6f;
    public float fireInterval = 0.16f;
    public Transform firePoint;
    public LayerMask groundMask;

    private float nextFireTime;
    private Camera mainCam;

    void Start() => mainCam = Camera.main;

    void Update()
    {
        // 1. 移动
        float x = 0, z = 0;
        var kb = Keyboard.current;
        if (kb != null)
        {
            if (kb.wKey.isPressed) z += 1;
            if (kb.sKey.isPressed) z -= 1;
            if (kb.aKey.isPressed) x -= 1;
            if (kb.dKey.isPressed) x += 1;
        }
        Vector3 moveDir = new Vector3(x, 0, z).normalized;
        transform.position += moveDir * moveSpeed * Time.deltaTime;

        // 2. 鼠标指向地面旋转朝向
        var mouse = Mouse.current;
        if (mouse != null && mainCam != null)
        {
            Ray ray = mainCam.ScreenPointToRay(mouse.position.ReadValue());
            if (Physics.Raycast(ray, out RaycastHit hit, 100f, groundMask))
            {
                Vector3 lookDir = hit.point - transform.position;
                lookDir.y = 0;
                if (lookDir.sqrMagnitude > 0.01f)
                    transform.rotation = Quaternion.LookRotation(lookDir);
            }

            // 3. 防点击 UI 误开枪 + 射速控制
            bool overUI = EventSystem.current != null && EventSystem.current.IsPointerOverGameObject();
            if (!overUI && mouse.leftButton.isPressed && Time.time >= nextFireTime)
            {
                nextFireTime = Time.time + fireInterval;
                BulletPool.Instance.Spawn(firePoint.position, transform.rotation);
            }
        }
    }
}
```

**③ `ShooterEnemy.cs`（NavMesh 寻路追击 + 受击扣血）**
```csharp
using System;
using UnityEngine;
using UnityEngine.AI;

[RequireComponent(typeof(NavMeshAgent))]
public class ShooterEnemy : MonoBehaviour
{
    public int maxHp = 50;
    private int hp;
    private Transform player;
    private NavMeshAgent agent;
    public static event Action OnAnyEnemyKilled; // 通知波次和 UI！

    public void Init(Transform target)
    {
        player = target;
        hp = maxHp;
        if (agent == null) agent = GetComponent<NavMeshAgent>();
    }

    void Update()
    {
        if (player != null && agent != null) agent.SetDestination(player.position);
    }

    public void TakeDamage(int dmg)
    {
        hp -= dmg;
        if (hp <= 0)
        {
            OnAnyEnemyKilled?.Invoke();
            Destroy(gameObject); // 进阶作业：把敌人也改成对象池！
        }
    }
}
```

**④ `WaveSpawner.cs`（波次刷怪 + 事件订阅退订 + UI 计分）**
```csharp
using System.Collections;
using TMPro;
using UnityEngine;

public class WaveSpawner : MonoBehaviour
{
    public ShooterEnemy enemyPrefab;
    public Transform player;
    public Transform[] spawnPoints;
    public TMP_Text waveText;
    public TMP_Text killText;
    public float nextWaveDelay = 2f;

    private int currentWave = 0;
    private int aliveCount = 0;
    private int totalKills = 0;
    private bool isWaitingNextWave = false;
    private WaitForSeconds waitDelay;

    void Awake() => waitDelay = new WaitForSeconds(nextWaveDelay);

    // 成对订阅与退订 static 事件，防止切场景报错或内存泄漏！
    void OnEnable() => ShooterEnemy.OnAnyEnemyKilled += HandleEnemyKilled;
    void OnDisable() => ShooterEnemy.OnAnyEnemyKilled -= HandleEnemyKilled;

    void Start()
    {
        RefreshUI();
        StartNextWave();
    }

    void StartNextWave()
    {
        if (enemyPrefab == null || player == null || spawnPoints == null || spawnPoints.Length == 0)
        {
            Debug.LogWarning("WaveSpawner 缺少预制体、玩家或出生点引用！");
            return;
        }

        currentWave++;
        int spawnCount = 5 + currentWave * 3;
        aliveCount = spawnCount;

        for (int i = 0; i < spawnCount; i++)
        {
            Transform pt = spawnPoints[i % spawnPoints.Length];
            if (pt == null) continue;
            ShooterEnemy e = Instantiate(enemyPrefab, pt.position, pt.rotation);
            e.Init(player);
        }
        RefreshUI();
    }

    void HandleEnemyKilled()
    {
        totalKills++;
        aliveCount = Mathf.Max(0, aliveCount - 1);
        RefreshUI();

        if (aliveCount == 0 && !isWaitingNextWave && isActiveAndEnabled)
            StartCoroutine(WaitAndSpawnNextWave());
    }

    IEnumerator WaitAndSpawnNextWave()
    {
        isWaitingNextWave = true;
        yield return waitDelay;
        isWaitingNextWave = false;
        StartNextWave();
    }

    void RefreshUI()
    {
        if (waveText != null) waveText.text = $"波次：{currentWave}";
        if (killText != null) killText.text = $"击杀：{totalKills}";
    }
}
```

> **通关作业**：搭建好场景并挂上以上 5 份脚本跑通波次刷怪，把项目推进 GitHub，再挑战把 `ShooterEnemy` 也改成类似 `BulletPool` 的对象池！

<details>
<summary>💡 查看第 48 课参考答案与常见翻车提示</summary>

- **敌人改对象池关键点**：回收时不要 `Destroy(gameObject)`，而是调用 `enemyPool.Recycle(this)` 并重置 `hp = maxHp` 与 `agent.Warp(spawnPos)`（**注意**：用 `NavMeshAgent` 的物体不能只改 `transform.position`，瞬移必须用 `agent.Warp()` 才不会卡飞！）。
- **别忘了 Layer 设置**：`Ground` 的 Layer 必须设成 `Ground` 并在 `PlayerAimShoot` 的 `Ground Mask` 勾选，否则角色不会跟着鼠标转！
- **再次提醒 `static event`**：重启关卡前确认所有订阅者已在 `OnDisable` 退订，避免回调打到上一局已销毁物体上。

</details>

---

# 阶段八：王牌作品、上架与求职冲刺（第 49～52 课）

> **阶段目标**：做出一个让面试官眼前一亮的王牌作品、获得真实的对外发布链接或 Game Jam 经历、练熟高频面试问答，顺利拿到 Offer 并稳过试用期！

---

## 第 49 课：【实战项目 3】就业王牌 3D Demo 架构蓝图（二选一）

**千万记住：作品宁可“小而精”，不要“大而烂”！** 1 个精致关卡 + 工程化目录 + 真实优化对比报告，足以秒杀大多数初级候选人。

### 推荐商业级目录结构（打开仓库就显得专业！）
```text
Assets/
 ├── _Project/
 │    ├── Scripts/
 │    │    ├── Core/         # 单例基类、事件中心、对象池、FSM
 │    │    ├── Gameplay/     # Player/Enemy/Skill/Buff
 │    │    ├── UI/           # UI栈管理器、各面板View/Presenter
 │    │    ├── Config/       # ScriptableObject / 配表解析
 │    │    └── Editor/       # 自定义效率小工具
 │    ├── Prefabs/
 │    ├── Materials/
 │    ├── Shaders/
 │    ├── Scenes/
 │    └── Audio/
 └── ThirdParty/             # DOTween / UniTask 等第三方库单独隔离
```

### 选项 A：小型 3D ARPG 核心骨架（FSM 状态机代码模板）
```csharp
public interface IState
{
    void OnEnter();
    void OnUpdate();
    void OnExit();
}

public class StateMachine
{
    private IState current;
    public void ChangeState(IState next)
    {
        if (current == next) return;
        current?.OnExit();
        current = next;
        current?.OnEnter();
    }
    public void Tick() => current?.OnUpdate();
}
```
- **亮点组合**：FSM 驱动玩家（Idle / Move / Attack3 / Roll / Hurt / Dead）+ 可配 `SkillData` 与 2 个 Buff（中毒/护盾）+ 溶解 Shader + 虚拟列表背包 + Addressables 异步加载！

### 选项 B：小型多人联机对战 Demo
- **亮点组合**：创建/加入房间、Lobby 倒计时、Mirror/Netcode 位置/动画/射击同步、计分板与断线重连提示、服务器权威伤害校验防作弊。

### 王牌杀手锏：附上 1 张真实 Profiler 优化对比表

| 指标（同屏 50 敌人战斗） | 优化前 | 优化措施 | 优化后 |
| :--- | :---: | :--- | :---: |
| DrawCall / Batches | 填写实测值（如 186） | Static Batching + 图集 + SRP Batcher | 如 42 |
| 每帧 `GC.Alloc` | 如 3.2 KB | 对象池 + `StringBuilder` + 缓存引用 | 0 B |
| 平均帧率（目标机） | 如 38 FPS | 以上全部 + UI 动静分离 | 60 FPS |

> **通关作业**：选定选项 A 或 B 搭出目录树并跑通 `StateMachine` 至少 3 个状态切换；最终务必修到 **Console 0 红色报错** 并填好上面这张真实实测表！

<details>
<summary>💡 查看第 49 课参考答案与常见翻车提示</summary>

- **怎么防作品做烂尾？** 用 **MVP（最小可行产品）思维**砍需求！先花 3 天只用白盒方块跑通核心战斗手感，确认好玩后再替换模型、特效、音效、UI；**严禁第一周就沉迷捏脸和调菜单！**
- **重要诚实原则**：优化对比表里的数字必须是你自己用 **Profiler / Stats 实测出来并截图留底**的，面试官一定会追问你是怎么测的！

</details>

---

## 第 50 课：【新增必修】作品重构、文档包装与真实上架 / Game Jam

1. **GitHub 门面整理**：规范命名（类 `PascalCase`、私有字段 `_camelCase`）、删掉废弃 `Debug.Log`、画 1 张清爽系统架构图放 `README.md`、剪辑 **1～2 分钟高燃演示视频（前 15 秒立刻放最爽高光！）**。
2. **真实上架发布**：
   - **itch.io（最简单免费）**：打成 `WebGL` 压缩包上传，**点开链接浏览器直接试玩！**
   - **TapTap / 微信小游戏（国内高含金量）**：走通构建 → 真机测试 → 上传发布全流程。
3. **参加 1 次 48 小时 Game Jam**（如 Global Game Jam / CiGA）：和陌生美术、策划组队做出能玩的创意 Demo，白嫖真实跨职能合作 + Git 协作 + 面试绝佳聊资！

> **通关作业**：把项目 1 或项目 2 打成 WebGL 上传到 itch.io（或生成可分享安装包链接），并写好一篇带 GIF 和架构图的 `README.md`。

<details>
<summary>💡 查看第 50 课参考答案与常见翻车提示</summary>

- **WebGL 打包常见坑**：① 打包后中文显示方块 → 检查第 22 课 TMP 中文字体；② itch.io 加载报错 `Unable to parse Build/*.gz` → 在 Unity `Player Settings → Publishing Settings` 里把 `Compression Format` 改成 **`Disabled`**，或者在 itch.io 勾选 `Decompression Fallback`！

</details>

---

## 第 51 课：高频面试八股文与手写代码题库

### 万能答题公式
> **一句话定义 → 它解决什么痛点 → 底层原理/常见坑 → 我在自己项目里怎么用的。**

### 精选 12 道必背面试题（附人话核心答案）
1. **`Awake` vs `Start`**：`Awake` 最先跑（物体激活即跑）做自身初始化；`Start` 第一帧前且脚本启用时跑一次，拿别人引用。
2. **`Update` / `FixedUpdate` / `LateUpdate`**：每帧逻辑输入 / 固定间隔物理 / 每帧最后相机跟随防抖。
3. **`class` vs `struct`**：引用类型存堆上需 GC / 值类型通常存栈上无 GC（如 `Vector3`）。
4. **GC 来源与优化**：对象池、缓存引用、`StringBuilder`、`CompareTag`、少在 `Update` 用 `LINQ`/装箱/`new WaitForSeconds`。
5. **DrawCall 与降批**：SRP Batcher、静态合批、GPU Instancing、图集、遮挡剔除。
6. **UGUI 优化**：动静分离、关 `Raycast Target`、`RectMask2D` 替 `Mask`、图集、虚拟列表。
7. **`Resources` / AB / `Addressables`**：全进包难热更 / 底层热更包但管依赖累 / 封装 AB 异步按名加载释放。
8. **Mono vs IL2CPP**：开发快 / 转 C++ 原生码运行快、防反编译、上架必选。
9. **状态同步 vs 帧同步**：服务器算广播防外挂 / 只转指令各端算省流量需确定性。
10. **为何子线程不能改 GameObject**：底层 API 非线程安全，同时读写会崩。
11. **协程是多线程吗？**：**不是！** 主线程上的迭代器状态机。
12. **高频手写题**：单例 / 对象池 / 观察者事件 / 二分查找 / 链表反转 / 字符串反转 / A* 伪代码。

> **通关作业**：不看答案，对着手机录音把上面 12 题逐题讲一遍，每题控制在 40～90 秒。

<details>
<summary>💡 查看第 51 课参考答案与常见翻车提示</summary>

- **经典追问防御**：“你说你用了对象池，那**如果池子一直扩充涨到 5000 个对象怎么办？**” → 答：设置最大容量上限（`maxSize`），超出的直接销毁不再入池；或切关卡时定期收缩池子！
- **手写二分查找记住防溢出**：`int mid = left + (right - left) / 2;`（别写 `(left + right) / 2`！）。

</details>

---

## 第 52 课：简历、投递策略、团队工作流与职场准备

### 1. 一页好简历的黄金结构
- **抬头**：姓名 + 城市 + 电话/邮箱 + **GitHub + 在线视频/试玩链接**
- **技能**：按“熟练 / 熟悉 / 了解”分级——**绝不乱写“精通”给自己挖坑！**
- **项目（60% 篇幅）**：STAR 法则写清**难点 + 方案 + 量化数据**（如帧率从 38 → 60 FPS）。
- **加分项**：Game Jam / 上架链接 / 开源贡献 / 技术博客。

### 2. 进公司后的真实一天工作流（提前心里有底！）
```text
接到策划案（PRD） → 拆解技术需求并评审边界
  → 估算工时排期（预留 20% 联调与修 Bug 缓冲！）
  → 切分支写代码 + 自测边界情况
  → 提测给 QA（测试同学） → 在 Jira/飞书修 Bug 单
  → Code Review 通过 → 合并主干并参与打测试包！
```

### 3. 开源与素材版权红线 + AI 协作边界
- **素材/代码版权**：商业项目**严禁直接拷贝来路不明的免费模型/字体（小心商用侵权罚钱！）**，也绝不把 **`GPL` 传染性协议** 的代码直接抄进闭源商业工程（优先选 **`MIT` / `Apache-2.0` / `CC0`**，字体确认可免费商用如思源黑体）。
- **AI 合规**：绝不把公司**未公开源码、美术素材、核心数值表**粘贴到外部公共 AI 平台！
- **求职去向**：中小厂、VR/数字孪生、小游戏团队都很适合零基础拿第一份商业经验跳板；完成第 49 课就可以**边投边面**查漏补缺！

> **通关作业**：按“抬头 + 技能 + 2～3 个项目 STAR 描述”写出你自己的 1 页简历初稿，并确认每个素材/字体来源都允许商用展示。

<details>
<summary>💡 查看第 52 课参考答案与常见翻车提示</summary>

- **简历自查红线**：① 文件名别叫 `新建文档.pdf`，要叫 **`姓名-Unity3D客户端开发-经验/应届.pdf`**；② 所有视频和试玩链接务必用无痕浏览器自己点开测一遍，确保免登录直接能看！

</details>

---

# 附录：拓展认知、12 大暗坑与终极速查手册

> 收录 **4 大拓展认知**、**高频英文词/报错表**、**快捷键表**、**求职自检清单**，以及新手上线前必看的 **附录 E：Unity 12 大高频隐形暗坑防爆总表**！

---

## 附录 A：认个脸熟的 4 大加分拓展

### A1. Unity 转微信 / 抖音小游戏（WebGL 生态）
- 本质是打成 **WebGL** + 官方小游戏转换插件，首包体限制严（多放 CDN 按需加载），重点盯内存上限、IL2CPP 代码裁剪和纹理压缩。

### A2. 常见开源框架认知
- **`QFramework`**：轻量、中文文档友好，适合中小型/独立游戏学架构。
- **`GameFramework`**：老牌商业全功能模块框架。
- **`ET` 框架**：国内著名的 C# 全栈热更联网框架。

### A3. 基础 2D 兼容知识
- `Sprite` / `Sprite Renderer`、`Sorting Layer` 与 `Order in Layer`、`Rigidbody2D`、`BoxCollider2D`、`Tilemap`。**3D 与 2D 物理互不碰撞，别混搭！**

### A4. CI/CD 自动化打包、单元测试、音频中间件、UI Toolkit & VR/XR
- **CI/CD（Jenkins / GitHub Actions）**：每晚自动拉代码出包发测试群。
- **Unity Test Framework**：自动验证伤害公式、背包逻辑等核心代码。
- **Wwise / FMOD**：大厂专业动态音频中间件。
- **UI Toolkit**：类似 HTML/CSS（UXML + USS）风格的现代 UI 系统。在 Unity 6.x（含 6.7 LTS）中已支持数据绑定、场景内编辑与动画/Timeline 集成，官方新项目推荐；但国内大量存量项目仍用 UGUI，求职最稳策略是 **吃透 UGUI + 会看 UI Toolkit**。
- **XR Interaction Toolkit（VR / AR / 工业数字孪生方向）**：打算投 VR 展馆、工业仿真、Meta Quest / Pico 岗位时，主干学完后在 `Package Manager` 安装官方 `XR Interaction Toolkit`（配合 `OpenXR`），练会手柄射线抓取、瞬移移动和 3D UI 交互即可上手。

---

## 附录 B：Unity 高频英文词 & 报错速查表

| 英文词 / 报错 | 中文意思 | 场景提示 |
| :--- | :--- | :--- |
| `GameObject / Component` | 游戏物体 / 组件零件 | 一切物体的积木构成 |
| `Transform (Pos/Rot/Scale)` | 变换（位置/旋转/缩放） | 每个物体必带 |
| `Hierarchy / Inspector` | 层级窗口 / 检查器面板 | 找物体 / 改参数 |
| `Prefab` | 预制体模板 | 批量生成 & 统一修改 |
| `Material / Texture / Shader` | 材质 / 贴图 / 着色器 | 外观三件套 |
| `Rigidbody / Collider / Trigger` | 刚体 / 碰撞体 / 触发器 | 物理三大件 |
| `Instantiate / Destroy` | 生成实例化 / 销毁 | 高频使用建议改对象池 |
| `SerializeField` | 序列化字段 | 让 `private` 显示在面板 |
| `Coroutine / yield return` | 协程 / 暂停等待 | 延迟执行、倒计时 |
| `Raycast` | 射线检测 | 枪械射击、鼠标点选 |
| `DrawCall / Batching` | 绘制调用 / 合批 | 渲染优化核心词 |
| `GC (Garbage Collection)` | 垃圾回收 | 突然掉帧卡顿常见元凶 |
| `NullReferenceException` | 空引用报错 | 没拖对象 / 没找到组件 |
| `IndexOutOfRangeException` | 下标越界报错 | 访问了不存在的数组格子 |
| `Missing (Mono Script)` | 脚本丢失 | 改名/删文件/丢了 `.meta` |
| `CS1002 ; expected` | 缺少英文分号 | 检查报错行和上一行 |
| `CS0103 does not exist` | 名称不存在 | 拼写、大小写或少 `using` |

---

## 附录 C：Unity 高频快捷键速查表（Windows / Linux / Mac）

| Windows / Linux 快捷键 | Mac 快捷键 | 功能 | 说明 |
| :--- | :--- | :--- | :--- |
| `Q / W / E / R` | `Q / W / E / R` | 抓手 / 移动 / 旋转 / 缩放 | Scene 视图四大金刚 |
| `F` | `F` | 聚焦选中物体 | 物体找不到时按一下 |
| `右键 + WASD` | `右键/双指按住 + WASD` | 自由漫游飞行 | 搭配 `Shift` 加速 |
| `Ctrl + S` | `Cmd + S` | 保存当前场景 | 随时按，养成肌肉记忆 |
| `Ctrl + D` | `Cmd + D` | 原地复制物体 | 摆道具超快 |
| `Ctrl + P` | `Cmd + P` | 运行 / 停止游戏 | Play 模式切换 |
| `Ctrl + Shift + C` | `Cmd + Shift + C` | 打开 Console 控制台 | 快速查报错 |
| `Edit → Preferences` | `Cmd + ,` / `Unity → Settings` | 打开偏好设置 | 调 `Playmode tint` / 编辑器 |
| `F12`（IDE 里） | `F12` / `Cmd + 左键` | 跳转到定义 | 看源码实现 |
| `Shift + F12`（IDE 里） | `Shift + F12` / `Option + F7`（Rider） | 查找所有引用 | 改老项目保命神技 |

---

## 附录 D：从 0 到入职终极自检清单

- [ ] 电脑里有全英文路径 `UnityProjects` 目录与规范 GitHub 账号
- [ ] 能不看教程独立写出 C# 变量、循环、方法、容器、类/接口、委托事件、避开闭包坑
- [ ] 能靠打断点 + 堆栈 + 查官方手册独立解决 `NullReferenceException` 等常见报错
- [ ] 熟练使用 `CharacterController`/`Rigidbody`、射线、新 Input System、`Animator`、UGUI（含 TMP 中文字体与优化）
- [ ] 掌握向量、点乘/叉乘、`Lerp`、`Quaternion`、屏幕坐标转换与基础光照/后处理
- [ ] 至少掌握并亲手写过单例、事件中心、FSM 状态机、对象池、MVP/MVC
- [ ] 会用 Profiler 和 Frame Debugger 找出掉帧/GC/DrawCall 问题并产出实测对比表
- [ ] 拥有 **1 个入门小游戏 + 1 个完整射击 Demo + 1 个含优化数据的王牌 3D Demo**
- [ ] 至少有 **1 个可在线试玩或下载的发布链接**（itch.io / TapTap / 微信小游戏 / Game Jam）
- [ ] 备好 1 页简历 + 1～2 分钟高燃视频，能脱口讲清 12 道高频面试题

---

## 附录 E：Unity 12 大高频隐形暗坑防爆总表（贴桌边！）

| # | 隐形暗坑 | 惨痛后果 | 一句话防爆解法 |
| :---: | :--- | :--- | :--- |
| 1 | Play 模式下改参数 | 退出运行全部白干 | 调 `Playmode tint` 醒目变色提醒自己 |
| 2 | `UnityEngine.Object` 用 `?.` / `??` | 绕过假 null 报 `MissingReference` | Unity 物体/组件老实用 `if (obj != null)` |
| 3 | 移动无 `Rigidbody` 的静态碰撞体 | 每帧重建物理树暴卡 | 挂 `Rigidbody` 并勾 `Is Kinematic` |
| 4 | `JsonUtility` 存 `Dictionary`/顶层数组 | 静默存成 `{}` 空文件 | 外包 Wrapper 或用 `Newtonsoft.Json` |
| 5 | 安卓上用 `File.ReadAllText` 读 `StreamingAssets` | 直接找不到文件报错 | 改用 `UnityWebRequest` 异步读取 |
| 6 | `for` 循环给按钮绑 Lambda 捕获 `i` | 所有按钮点出来全是最大值 | 循环体内先存 `int idx = i;` |
| 7 | `foreach` 遍历 `List` 时增删元素 | 运行时抛异常崩逻辑 | 改用倒序 `for` 循环删除 |
| 8 | 物体 `SetActive(false)` 杀掉自身协程 | 闪烁/延迟再也醒不过来 | 开关 `MeshRenderer.enabled` 或交管家跑 |
| 9 | 暂停时 `Time.timeScale = 0` | 协程、UI 动画全冻住 | 用 `unscaledDeltaTime`/`Realtime`/`.SetUpdate(true)` |
| 10 | `static` 变量重开游戏不清零 | 上局金币/得分残留到下局 | 少用静态字段，重开时显式重置 |
| 11 | 贴图误勾 `Read/Write Enabled` | 内存/显存双倍占用 | 非代码读像素一律取消勾选 |
| 12 | 提交 Git 漏掉 `.meta` 文件 | 队友拉完满地粉红、`Missing` | 必须配 Unity `.gitignore` 并提交所有 `.meta` |

> **照抄老视频（2021/2022 版）最常见的 Unity 6 改名报错**：  
> - `Rigidbody.velocity` / `Rigidbody2D.velocity` → 已改为 **`linearVelocity`**；  
> - `FindObjectOfType<T>()` / `FindObjectsOfType<T>()` → 已改为 **`FindFirstObjectByType<T>()`** / **`FindObjectsByType<T>(FindObjectsSortMode.None)`**；  
> - Cinemachine 2.x → 3.x：`using Cinemachine;` → **`using Unity.Cinemachine;`**，`CinemachineVirtualCamera` → **`CinemachineCamera`**，`CinemachineCollider` → **`CinemachineDeoccluder`**。
