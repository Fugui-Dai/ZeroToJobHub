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
