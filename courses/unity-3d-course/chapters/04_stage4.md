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
