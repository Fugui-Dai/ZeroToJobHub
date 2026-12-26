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
