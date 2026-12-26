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
