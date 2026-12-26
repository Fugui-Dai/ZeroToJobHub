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
