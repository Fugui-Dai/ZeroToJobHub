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
