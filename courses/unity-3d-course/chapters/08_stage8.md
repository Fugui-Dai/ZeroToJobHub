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
