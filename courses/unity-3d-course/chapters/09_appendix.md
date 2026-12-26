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
