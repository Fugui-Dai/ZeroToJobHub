# Flutter 与 Dart 3 跨平台应用开发实战（40 课 + 3 附录）

> **一分钟学习坐标**
> - **现行基线**：以当前 Flutter stable 与 Dart 稳定版官方兼容矩阵为准；Dart 使用空安全与当前 lints，路由/状态/平台通道按项目固定版本。Flutter 升级前查看 breaking changes 与平台最低版本。
> - **主线范围**：Dart 到 Flutter 启动 → Widget 配置树 → Element 生命周期树
> - **完成证据**：静态检查/测试通过，产物可启动且权限与资源正确。
> - **边界提醒**：只从 Flutter/Dart 与各平台官方渠道安装 SDK，不用第三方镜像或来源不明驱动。API Key 与用户隐私不得放进客户端明文；平台权限最小化。逆向或抓包仅限自有/明确授权目标。

> 本课程面向零基础到高级工程师：先建立 Dart 3 语言与 Widget 布局地基，再进入状态、路由、网络、存储与并发，随后深挖三棵树、Impeller、自绘、原生桥接和 FFI，最后完成性能、测试、多环境发布与求职冲刺。易变的 SDK 版本、审核政策和社区分支均在正文提示“以官方最新文档为准”，不把示例包装成跨版本不变保证。

## 阶段一：零基础破冰——认识 Flutter 与 Dart 3 语言地基（第 1–8 课）

### 第 1 课 `【零基础必修】` Flutter 为什么能一套代码画出高一致性多端 UI

做移动 App 最头疼的，不是写不出界面，而是 Android 和 iOS 写两套代码后——改个圆角、调个行高，两边永远对不齐。**Flutter 用一套 Dart 代码直接把界面画到屏幕像素上**，让同一个页面在不同手机上看起来几乎一模一样。

#### 最小可动手步骤（1-2-3）

1. 打开官方在线沙盒 `dartpad.dev`（或本地 Flutter 工程的 `lib/main.dart`）。
2. 把下面这段最小代码粘贴进去：
   ```dart
   import 'package:flutter/material.dart';

   void main() {
     // runApp 把根 Widget 挂到平台提供的根视图上
     runApp(const MaterialApp(home: HelloPage()));
   }

   class HelloPage extends StatelessWidget {
     const HelloPage({super.key});

     @override
     Widget build(BuildContext context) {
       // build 只描述当前状态下的界面，不应在这里发起重复网络请求
       return const Scaffold(
         body: Center(child: Text('一套 Dart 代码，多端统一渲染')),
       );
     }
   }
   ```

3. 点击 **Run**（运行）。

**预期现象**：屏幕正中央会出现一行居中文字：`一套 Dart 代码，多端统一渲染`。

#### 新手最常踩的 2 个坑

- **坑 1：把“自绘”误解为“不用做平台适配”**。状态栏、返回手势、通知权限、签名上架仍要逐端在真机上验收。
- **坑 2：在 `build()` 里直接发网络请求**。`build()` 会随状态变化反复调用，接口写在这里会导致疯狂重复请求；网络请求应放进 `initState()` 或状态层。

<details class="ztjh-deepdive" open><summary>想深入了解原理 / 进阶规范（选读）</summary>

Flutter 通过自绘引擎把 `Widget`（界面配置）转换成 `LayerTree`，再交给 Skia 或 Impeller 调用 GPU 绘制。Android、iOS、Web、桌面端只负责提供窗口、输入法、GPU 上下文与原生能力入口。

**技术选型横向对比**（站内可对照 [Android 应用开发](../android-app-zero-to-pro/Android应用开发入门到JetpackCompose实战教程.html)、[Apple / iOS 开发](../apple-dev-course/apple_dev_course.html) 与 [HarmonyOS ArkTS](../harmonyos-arkts-course/HarmonyOS鸿蒙ArkTS零基础到原生应用实战教程.html)）：

| 维度 | Flutter | React Native | 原生 Android/iOS | HarmonyOS ArkTS |
| --- | --- | --- | --- | --- |
| 界面一致性 | 自绘引擎控制力强 | 平台组件与 Fabric 混合 | 各自平台最自然 | 原生 ArkUI 体系 |
| 语言与并发 | Dart 3 / Isolate | JavaScript / TypeScript | Kotlin / Swift | ArkTS |
| 原生能力 | Channel、PlatformView、FFI | Bridge / Fabric 扩展 | 直接调用系统 API | 原生系统能力 |
| 主要代价 | 引擎体积与平台适配 | 桥接边界和生态碎片 | 双团队双代码库 | 鸿蒙生态与工具链学习成本 |
| 适合场景 | 品牌一致性高、迭代快 | 前后端同栈、轻原生 | 极致平台定制 | 鸿蒙多设备协同 |

```text
你的 Dart 业务与 Widget
          │ build
          ▼
Widget Tree ──► Element Tree ──► RenderObject Tree
                                      │ paint
                                      ▼
                                 LayerTree
                                      │
                 ┌────────────────────┴────────────────────┐
                 ▼                                         ▼
          Impeller / Skia 绘制                     平台窗口与输入
                 │                                         │
                 └────────────── 屏幕像素 ◄───────────────┘
```

**Flutter 三层架构与标准工程目录结构**

```text
┌──────────────────────────────────────────────────────────┐
│ Framework 层 (Dart)      Material / Cupertino / Widgets / │
│                          Rendering / Animation / Gestures │
├──────────────────────────────────────────────────────────┤
│ Engine 层 (C/C++)        Skia/Impeller 渲染 · Dart VM ·   │
│                          文本排版 · Platform Channels     │
├──────────────────────────────────────────────────────────┤
│ Embedder 层 (平台原生)    Android (Kotlin) / iOS (Swift) / │
│                          Windows / macOS / Linux / Web    │
└──────────────────────────────────────────────────────────┘

my_flutter_app/
├── pubspec.yaml         # 依赖、版本号、字体与图片 assets 声明
├── pubspec.lock         # 依赖版本锁（应用工程应提交 Git）
├── analysis_options.yaml# 静态代码检查规则
├── lib/
│   ├── main.dart        # 程序入口 runApp()
│   ├── pages/           # 页面 Widget
│   ├── widgets/         # 复用组件
│   └── services/        # 网络请求、本地存储
├── test/                # 单元与 Widget 测试
├── assets/              # 图片、本地 JSON、字体
├── android/  ios/  web/ # 各平台原生壳工程（权限/签名/图标在此配置）
```

</details>

### 第 2 课 `【零基础必修】` 三端安装、flutter doctor 逐项体检与工程目录

装 Flutter 最容易让人泄气的，就是解完压缩包兴冲冲敲命令，终端却甩出一排红叉：`cmdline-tools component is missing`、`No devices connected`。别盲目重装，用自带的体检命令 `flutter doctor -v` 一次只修一项。

#### 最小可动手步骤（1-2-3）

1. 把解压后的 `flutter/bin` 加入系统 `PATH`（Windows/Linux 可做 Android/Web/桌面；**编译签名 iOS 必须在 macOS**），**重开终端**执行体检：
   ```powershell
   flutter --version
   flutter doctor -v
   ```

2. 创建第一个最小项目（只保留当前目标平台，减少首次排障面）：
   ```powershell
   flutter create --platforms=android,ios,web flutter_hello
   cd flutter_hello
   ```

3. 查看已连接设备/模拟器，并启动应用：
   ```powershell
   flutter devices
   flutter run -d <device-id>
   ```

**预期输出 / 现象**：

- `flutter doctor` 中你要跑的目标平台（如 Chrome 或 Android toolchain）变成绿色 `[✓]`。
- `flutter devices` 打印至少 1 台可用设备及其 ID。
- 启动后屏幕出现经典 **Flutter Demo 计数器页面**，点击右下角 `+` 按钮，中间数字从 `0` 变成 `1`。

#### 新手最常踩的 2 个坑

- **坑 1：SDK 路径含中文或空格**。例如放到 `D:\下载\Flutter 教程\` 会导致 Gradle/Dart 构建莫名失败，务必放在纯英文路径（如 `D:\dev\flutter`）。
- **坑 2：首次 `pub get` 或 Gradle 一直卡死**。国内网络可按官方文档在环境变量配置 `PUB_HOSTED_URL` 与 `FLUTTER_STORAGE_BASE_URL` 镜像（不要硬编码进业务代码）。

<details class="ztjh-deepdive" open><summary>想深入了解原理 / 进阶规范（选读）</summary>

| 体检项 | 典型问题 | 处理顺序 | 验收信号 |
| --- | --- | --- | --- |
| Flutter SDK | PATH 找不到或版本冲突 | 固定一个 SDK 目录并重开终端 | `flutter --version` 正常 |
| Android toolchain | license 未接受、JDK 不匹配 | 按 doctor 提示接受协议并选兼容 JDK | `flutter doctor` 转绿 |
| Xcode / CocoaPods | 证书、命令行工具或 Pod 缺失 | 在 macOS 安装并按提示授权 | 可构建到 iOS 模拟器 |
| 设备 | USB 调试未开、模拟器未创建 | 开启开发者选项或创建 AVD/Simulator | `flutter devices` 可见 |
| 代理与镜像 | Pub 或 Gradle 下载超时 | 同时检查 Dart、Gradle 与系统代理 | 首次构建可复现 |

```text
FlutterProject/
├── lib/
│   ├── main.dart                # 入口，只做最少装配
│   ├── app/                     # MaterialApp / Router / Theme
│   ├── features/                # 按业务切片组织页面与状态
│   └── core/                    # 网络、存储、日志、通用组件
├── android/                     # Gradle、Manifest、签名配置
├── ios/                         # Xcode 工程、Info.plist、Podfile
├── test/                        # 单元与 Widget 测试
├── integration_test/            # 真机/模拟器端到端流程
├── pubspec.yaml                 # 依赖、资源、版本号
└── analysis_options.yaml        # Lint 与静态分析规则
```

项目能运行后，记得立刻检查 `.gitignore` 是否已屏蔽签名文件与本地缓存产物，再做第一次不含密钥的代码提交。

</details>

### 第 3 课 `【零基础必修】` Dart 3 基础：空安全、late、final 与 const
**一句话：Dart 3 基础：空安全、late、final 与 const。**

- 刚从动态语言转过来的新手，写 Dart 最常撞上两面墙：一个是运行时炸出 `Null check operator used on a null value`（乱加 `!` 赌非空失败），另一个是 `LateInitializationError`（承诺“待会儿再赋值”结果忘了）。
- 搞懂这四个关键词，就能在写代码时避开 80% 的崩溃。

#### 最小可动手步骤（1-2-3）

1. 打开 `dartpad.dev`（或新建 `demo.dart` 文件）。
2. 运行下面这段代码，观察可空类型 `String?`、`??` 兜底与 `const`/`late final` 的配合：
   ```dart
   class Profile {
     const Profile({required this.id, required this.nickname});

     final String id;
     final String nickname;
   }

   String normalizeName(String? raw) {
     // 条件表达式与 trim 组合，避免对 null 直接调用方法
     return raw?.trim().isNotEmpty == true ? raw!.trim() : '未命名用户';
   }

   void main() {
     const profile = Profile(id: 'u-1', nickname: '小岚');
     late final Profile loaded;
     loaded = profile;

     // loaded 已确定初始化后再读取
     print(normalizeName(null));
     print(loaded.nickname);
   }
   ```

3. 尝试把 `loaded = profile;` 注释掉再跑一次，亲眼看看 `LateInitializationError` 长什么样。

**预期输出**：

```text
未命名用户
小岚
```

#### 新手最常踩的 2 个坑

- **坑 1：到处写 `!` 掩盖空值风险**。`!` 不是“变非空魔法”，它只是把编译器闭嘴——一旦接口真返回 `null`，App 当场闪退。优先用 `?.`、`?? '默认值'` 或显式判空。
- **坑 2：把 `late` 当“懒加载缓存”**。`late` 只表示“我保证读取前会赋值”，如果初始化可能失败或被跳过，请改用可空类型 `T?` 显式判断。

<details class="ztjh-deepdive" open><summary>想深入了解原理 / 进阶规范（选读）</summary>

`final` 是运行期只赋值一次，`const` 是编译期常量（要求所有构造参数也都能在编译期确定）。Widget 大量使用 `const` 构造，可以让相同实例被复用，减少无意义的 Element 更新。公开 API 建议显式标注类型，避免 `dynamic` 悄悄绕过检查。

| 写法 | 能否为空 | 赋值时机 | 使用边界 |
| --- | --- | --- | --- |
| `String name` | 否 | 声明或构造时 | 核心业务字段 |
| `String? name` | 是 | 可稍后设置 | 表单草稿、可缺省参数 |
| `late String name` | 按类型判断 | 首次访问前 | 依赖生命周期回调 |
| `final x` | 否 | 运行期一次 | 依赖实例/配置的值 |
| `const x` | 否 | 编译期 | 常量 Widget、静态配置 |

```text
API JSON
  │ 缺失字段
  ▼
Map<String, dynamic>
  │ 显式转换与校验
  ▼
String? 原始可空值 ── ?? '未命名' ──► 非空 String
  │
  └── 失败分支：抛 FormatException / 返回错误模型
```

</details>
### 第 4 课 `【零基础必修】` 面向对象精要：构造函数、factory、mixin 与扩展方法
#### 核心内容

**一句话：Dart 的类支持普通构造函数、命名构造函数、初始化列表与工厂构造函数。**

Dart 的类支持普通构造函数、命名构造函数、初始化列表与工厂构造函数。`factory` 与普通构造不同，它可以返回已有实例、执行缓存或根据输入选择子类型，但必须明确调用方拿到的是一个合法对象。缓存、单例和 JSON 工厂都很常见，不过缓存要设上限并考虑并发，否则就把内存泄漏伪装成了优化。

- `mixin` 用于横向复用一组行为和状态，通过 `with` 混入类，能减少“为了复用几个方法造一个奇怪父类”的问题。 `abstract` 描述不能直接实例化、需要子类补齐能力的契约。 扩展方法让团队能为第三方类型增加领域语义，但它是静态分派：同名的运行时类型不会自动改变方法解析，而且扩展不能偷偷访问私有成员。

| 机制 | 解决的问题 | 不要误用成 | 工程建议 |
| --- | --- | --- | --- |
| 命名构造函数 | 同一类型多种合法入口 | 参数顺序猜测器 | `User.fromJson` 等语义命名 |
| `factory` 构造函数 | 缓存、校验、返回子类型 | 逃避所有初始化逻辑 | 保证不返回半初始化对象 |
| `mixin` | 横向复用能力 | 万能工具杂物间 | 只放内聚行为并写冲突测试 |
| `abstract` | 定义稳定契约 | 过早抽象每一行代码 | 先有两个真实实现再抽 |
| extension | 为外部类型补领域语义 | 隐式改变全局行为 | 收敛在明确模块并写文档 |

```text
       abstract Repository
             ▲
     ┌───────┴────────┐
RemoteRepository   CacheRepository
     ▲                  ▲
     └──── with RetryMixin ───┘
             │
             ▼
        factory Repository.open()
        ├── 已登录且有缓存 → CacheRepository
        └── 其他情况       → RemoteRepository
```

```dart
abstract class Repository {
  Future<String> load(String id);
}

mixin RetryMixin on Repository {
  // 在混入类型上复用重试策略，不强行复制 load 实现
  Future<String> loadWithRetry(String id) async {
    try {
      return await load(id);
    } catch (_) {
      return load(id);
    }
  }
}

class MemoryRepository with RetryMixin implements Repository {
  final Map<String, String> _cache = <String, String>{};

  factory MemoryRepository.seeded() {
    // 工厂可返回已完成配置的实例
    return MemoryRepository().._cache['welcome'] = 'hello';
  }

  @override
  Future<String> load(String id) async => _cache[id] ?? 'missing';
}

extension BlankCheck on String {
  bool get isBlank => trim().isEmpty;
}
```

重点提醒：mixin 的线性化顺序会影响同名方法解析，多个 mixin 覆盖同一方法时要用最小复现测试锁定行为。extension 只适合领域语义补充，不要给 `String` 随意添加大量全局业务规则，否则团队会分不清方法来自 Dart SDK 还是项目内部。
### 第 5 课 `【零基础必修】` Dart 3 现代特性：Records、模式匹配、sealed 与 Extension Types
#### 核心内容

**一句话：Records、模式匹配、sealed 与 Extension Types。**

- Dart 3 让“数据形状”和“分情况处理”更贴近业务表达。 Records 是轻量的匿名组合值，适合函数返回多个结果，但跨模块稳定契约仍应使用命名类；模式匹配可以在 `if`、`switch` 与变量声明中拆解结构，减少多层 `if` 和 `as` 强转；`sealed class` 表达封闭类型族，编译器可以检查穷尽分支。

- `Extension Types` 在 Dart 中通过 `extension type` 声明，为既有表示类型提供零运行时包装的静态接口，适合 ID、单位或受约束字符串的语义区分，不能误以为它自动做完整输入校验。
- `pattern matching` 与 Records、密封类结合后，网络结果、表单状态和路由数据可以一次完成判定与解构。

| 特性 | 最适场景 | 优势 | 限制 |
| --- | --- | --- | --- |
| Record | 一次返回多个值 | 无样板、可命名字段 | 不适合复杂领域模型 |
| pattern matching | 解构、分支与校验 | 代码路径集中 | 模式过深会降低可读性 |
| `sealed class` | 有限状态/结果类型 | 可检查穷尽分支 | 子类型必须同库可见 |
#### 核查与边界

| `extension type` | 强语义 ID、单位包装 | 静态区分且通常无额外对象开销 | 不替代运行时校验 |

```text
Result<T>
 ├── Success<T>(value)
 ├── Loading
 └── Failure(code, message)
        │
        ▼
switch (result) {
  Success(:final value) → 渲染数据
  Loading                 → 骨架屏
  Failure(:final code)   → 错误页/重试
}  // 无遗漏分支
```

```dart
extension type const UserId(String value) {
  // 表示层字符串被包成强语义 ID；构造前仍应校验业务规则
  bool get looksValid => RegExp(r'^u-[0-9]+$').hasMatch(value);
}

sealed class LoadState {
  const LoadState();
}

class Loading extends LoadState {
  const Loading();
}

class Success extends LoadState {
  const Success(this.title);
  final String title;
}

class Failure extends LoadState {
  const Failure(this.message);
  final String message;
}

String describe(LoadState state) => switch (state) {
      // 模式匹配直接把分支绑定到 value，不需要先做类型强转
      Loading() => '加载中',
      Success(:final title) => '已加载：$title',
      Failure(:final message) => '失败：$message',
    };
```

重点提醒：Dart 3 的静态能力不替代输入校验。`extension type` 在运行时仍是表示类型，收到外部字符串后仍需验证格式；`sealed class` 的穷尽性是编译期约束，遇到网络状态时还要处理取消、超时和重试次数，别把五态问题硬塞进二态布尔值。
### 第 6 课 `【零基础必修】` 集合、命名参数、高阶函数与不可变建模
#### 核心内容

**一句话：集合、命名参数、高阶函数与不可变建模。**

- 界面代码经常在处理列表：过滤、排序、分组、映射成 Widget 或聚合统计。 Dart 提供 `List`、`Set`、`Map` 以及 `map`、`where`、`fold` 等高阶函数。
- 链式调用很简洁，但每一步都会产生中间集合或闭包；数据量小可以换可读性，长列表和热点路径应按需合并循环，并且绝不要在 `build` 中反复对整个列表做昂贵计算。

命名参数让公开构造器更自解释，`required` 强制关键参数，默认值避免无意义空值。不可变建模不是禁止修改，而是把“变化”收敛为创建新对象，从而便于比较、缓存和回滚。集合本身默认可变，如果对外暴露内部 List，调用方可以绕过领域对象随意增删；应返回不可修改视图或在边界复制。

| 建模选择 | 可变性 | 适用情况 | 风险 |
| --- | --- | --- | --- |
| 可变 `List` | 原地修改 | 临时缓冲、局部构建 | 共享引用被外部改动 |
| `List.unmodifiable` | 集合视图不可改 | 对外暴露只读快照 | 元素对象仍可能可变 |
| 不可变数据类 | 创建新实例 | 状态快照、撤销重做 | 需控制复制成本 |
| `Map<String, T>` | 键值索引 | ID 查找、分组 | 键冲突与隐式 null |

```text
原始记录 ──► where 过滤无效项 ──► sorted 稳定排序
                                     │
                                     ▼
                                take 前 N 条
                                     │
                                     ▼
                             map 生成只读视图
```

```dart
class Task {
  const Task({required this.id, required this.title, this.done = false});

  final String id;
  final String title;
  final bool done;

  Task copyWith({bool? done}) =>
      Task(id: id, title: title, done: done ?? this.done);
}

List<Task> visibleTasks(Iterable<Task> source, String keyword) {
  final normalized = keyword.trim().toLowerCase();
  // 命名参数明确过滤条件；where + map 形成新的不可变快照
  final rows = source.where((Task task) {
    return normalized.isEmpty || task.title.toLowerCase().contains(normalized);
  }).toList()
    ..sort((Task a, Task b) => a.title.compareTo(b.title));

  return List<Task>.unmodifiable(rows);
}

int doneCount(Iterable<Task> tasks) =>
    tasks.fold<int>(0, (int sum, Task task) => sum + (task.done ? 1 : 0));
```

重点提醒：排序比较器必须满足稳定、自反和传递性，否则不同平台的结果可能不一致。过滤后的 `List.unmodifiable` 只保护集合壳，`Task` 字段是 final 才有真正的值语义。输入校验失败应返回明确错误或 `null`，不要依赖调用方记住“这个参数永远不能为空”。
### 第 7 课 `【零基础必修】` 异步地基：Event Loop、Future、Completer 与 Zone
#### 核心内容

**一句话：异步地基：Event Loop、Future、Completer 与 Zone。**

Dart 单线程的“单线程”指每个 Isolate 的主事件循环一次执行一个事件，不是所有工作都串行阻塞。同步代码执行完后，微任务队列先清空，再处理事件队列中的定时器、I/O 回调与平台消息。

`Future` 表示未来的一次结果，`async/await` 让异步流程看起来像同步，但在 `await` 前后的代码执行时机不同，持有 `BuildContext` 时要用 `mounted` 或生命周期保护。

- `Completer` 适合把回调式 API、平台事件或取消信号桥接成 Future，必须保证每个 Completer 最终只完成一次，并处理超时与错误。 `Zone` 可以观察未捕获异步错误、绑定诊断上下文或记录日志，常见于启动期全局兜底；它不是业务异常处理器，不能把可恢复错误悄悄吞掉。
- 错误处理要区分可重试、可展示和必须上报三类。

| 阶段 | 谁先运行 | 常见任务 | 注意点 |
| --- | --- | --- | --- |
| 同步栈 | 当前调用立刻执行 | 计算、赋值 | 长循环会阻塞帧 |
| Microtask | 当前栈清空后优先 | `Future.microtask` | 不宜无限递归 |
| Event queue | 微任务清空后 | 定时器、I/O、UI 事件 | 顺序取决于调度 |
| Isolate | 独立线程/堆 | 重 CPU | 只传可发送数据 |

```text
main() 同步代码
   │
   ├── Future.microtask ──► Microtask Queue ──► 全部清空
   │
   └── I/O / Timer ───────► Event Queue ─────► 取一个再回微任务
                                  │
                                  ▼
                         await 恢复 / 回调执行
```

```dart
Future<String> waitForMessage() {
  final completer = Completer<String>();

  // 模拟外部回调：无论成功还是失败都只完成一次
  Future<void>.delayed(const Duration(milliseconds: 30), () {
    if (!completer.isCompleted) {
      completer.complete('收到消息');
    }
  });

  return completer.future.timeout(
    const Duration(seconds: 2),
    onTimeout: () => throw TimeoutException('等待消息超时'),
  );
}

Future<void> bootstrap() async {
  try {
    // await 之后不应假设旧屏幕仍然在树上
    final message = await waitForMessage();
    debugPrint('异步结果：$message');
  } catch (error, stack) {
    debugPrint('可诊断错误：$error');
    debugPrintStack(stackTrace: stack);
  }
}

void main() {
  runZonedGuarded(
    // Zone 只做全局记录和隔离，不替代每个业务分支的显式 catch
    () => bootstrap(),
    (Object error, StackTrace stack) => debugPrint('Zone 捕获：$error'),
  );
}
```

重点提醒：`await` 后屏幕可能已经返回或销毁，使用 `context` 前检查 `mounted`；`Completer` 在超时、取消和正常回调三条路径都要有终止策略；`Zone` 更不能把未处理异常变成“日志里有字就算解决”。真实项目应让错误进入统一映射，并在 UI 给出可恢复动作。
### 第 8 课 `【零基础必修】` Stream、StreamController 与单播/广播防泄漏
#### 核心内容

**一句话：Future 交付一次结果，Stream 交付 0 到多次事件。**

`Future` 交付一次结果，`Stream` 交付 0 到多次事件。单订阅 Stream 通常只能有一个监听者，适合“本页面正在加载”的任务流；`broadcast` 广播流允许多个监听者，适合登录态、设备连接和全局消息，但它不会为后来订阅者重放旧事件，而且监听者必须各自取消订阅。

`StreamController` 是生产事件的入口，要明确 `sync`、`onListen`、`onCancel` 与 `close` 的语义。

手工管理 `StreamController` 最常见的事故是页面退出后资源没释放：计时器仍向 controller 添加事件，异步 `onDone` 再更新已销毁的 State。

应该在 `initState` 绑定事件、在 `dispose` 取消 StreamSubscription、关闭 controller，并处理 `add` 前 `isClosed`。团队可以把多条数据流组合成派生流，但组合后同样需要释放上游。

| 类型 | 监听者数量 | 是否重放历史 | 典型用途 | 释放动作 |
| --- | ---: | --- | --- | --- |
| 单播 Stream | 1 | 否 | 页面请求结果 | 取消订阅 |
| `broadcast` Stream | 多 | 否 | 登录态、连接状态 | 每个订阅都 cancel |
| `StreamBuilder` | 1 | 否 | UI 响应流 | Widget 卸载自动解绑 |
| `StreamSubscription` | 手动 | 否 | 需要显式控制订阅 | `dispose` 中 cancel |

```text
数据源/连接
   │ controller.add(event)
   ▼
StreamController<T>
   ├── 单播：当前唯一 listener
   └── broadcast：listener A / B / C
          │
          ▼
       StreamBuilder
       ├── ConnectionState.waiting → 骨架屏
       ├── data → 刷新局部状态
       └── done/error → 收敛并释放订阅
```

```dart
class PriceTicker {
  final StreamController<int> _controller =
      StreamController<int>.broadcast();
  Timer? _timer;

  Stream<int> get stream => _controller.stream;

  void start() {
    // 重复 start 不应创建多个定时器
    _timer ??= Timer.periodic(const Duration(seconds: 1), (Timer timer) {
      if (!_controller.isClosed) {
        _controller.add(timer.tick);
      }
    });
  }

  Future<void> dispose() async {
    // 先停生产端，再关闭出口，防止关闭后继续 add
    _timer?.cancel();
    _timer = null;
    if (!_controller.isClosed) {
      await _controller.close();
    }
  }
}
```

重点提醒：广播流不缓存最新值，页面晚订阅时可能什么都收不到；需要当前值就用状态源或 `StreamController.broadcast` 配合显式初始快照。不要为了方便到处使用全局单一写入口，事件流一旦闭环不清，调试时很难判断谁改了状态。
## 阶段二：入门——Widget 布局、主题、表单与交互组件（第 9–15 课）

### 第 9 课 `【核心必学】` StatelessWidget、StatefulWidget 生命周期与 BuildContext
#### 核心内容

**一句话：StatelessWidget、StatefulWidget 生命周期与。**

`StatelessWidget` 只根据构造参数和继承的环境描述界面，没有可变内部状态；`StatefulWidget` 本身仍不可变，真正的可变数据放在对应的 `State` 对象中。

框架创建 Element 时调用 `createState`，随后依次经历 `initState`、`didChangeDependencies`、多次 `build`、必要时 `didUpdateWidget`，最后在节点永久移除时调用 `dispose`。

异步回调、动画和子订阅都必须在 `dispose` 取消，否则会在页面退出后继续占用资源。

- `BuildContext` 不是全局变量，而是 Element 在树上的位置句柄。 它可以向上查找 Theme、MediaQuery、Router 与 Provider，所以必须在正确作用域使用；在 `await` 之后，原来的页面可能已经被移除，先用 `if (!context.mounted) return;` 再读上下文。

把 `BuildContext` 缓存进单例或长生命周期对象是危险设计，因为对象可能比 Element 活得更久。

| 阶段 | 调用时机 | 适合做什么 | 不适合做什么 |
| --- | --- | --- | --- |
| `createState` | Widget 首次挂载 | 创建 State | 访问子树或弹窗 |
| `initState` | State 插入树后一次 | 初始化 controller、订阅 | 依赖 InheritedWidget |
| `didChangeDependencies` | 依赖变化 | 读取 Theme/MediaQuery | 每帧重复启动任务 |
| `build` | 需要描述 UI 时 | 纯计算与 Widget 组合 | 发请求、写文件 |
| `dispose` | State 永久移除前 | cancel、close、移除监听 | 再调用 setState |

```text
StatefulWidget（不可变配置）
        │ createState
        ▼
      State ── initState
        │
        ├── didChangeDependencies ──► 依赖变化可再次调用
        │
        ├── build ──► Element/Widget 子树
        │      ▲
        │      └── setState 标记脏，下一帧再 build
        │
        └── dispose ◄── 路由退出 / 父节点移除
```

```dart
class CounterPage extends StatefulWidget {
  const CounterPage({super.key});

  @override
  State<CounterPage> createState() => _CounterPageState();
}

class _CounterPageState extends State<CounterPage> {
  int _count = 0;
  Timer? _timer;

  @override
  void initState() {
    super.initState();
    // 只绑定一次资源，生命周期结束时必须对称清理
    _timer = Timer.periodic(const Duration(seconds: 1), (_) {
      if (mounted) {
        setState(() => _count++);
      }
    });
  }

  Future<void> _showTip() async {
    await Future<void>.delayed(const Duration(milliseconds: 200));
    // await 后 BuildContext 可能失效，必须先检查 mounted
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('页面仍然活跃')),
    );
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return TextButton(
      onPressed: _showTip,
      child: Text('计时：$_count'),
    );
  }
}
```

#### 核查与边界

- 重点提醒：`setState` 只应该包住状态赋值和必要的小范围逻辑，不要在回调里更新已销毁 State；`initState` 不能可靠读取依赖祖先的 InheritedWidget，需要时放到 `didChangeDependencies` 并做幂等保护。 判断生命周期问题优先看“创建与释放是否成对”，再考虑性能优化。
### 第 10 课 `【核心必学】` 布局第一铁律：约束向下、尺寸向上、父级定位置
#### 核心内容

**一句话：布局第一铁律：约束向下、尺寸向上、父级定位置。**

- Flutter 布局不是 CSS 那种“元素自己决定一切”，而是父 Widget 把 `BoxConstraints` 向下传，子组件在允许范围内选择尺寸并回报，父组件再决定把子组件放在哪里。 约束包含最小/最大宽高；当最大值是 infinity 时，某些组件无法确定尺寸就会报错。
- 理解这条因果链，比背诵“加 Expanded 就好”更能处理复杂页面。

常见的黄黑条 `RenderFlex overflowed` 表示 Row/Column 主轴的子项总尺寸超过可用空间，不是“手机太窄”这么简单。可能是固定宽过大、未换行长文本、把可滚动组件放进无界主轴，或嵌套过深。

诊断时从报错指出的 Row/Column 向下找，确认谁是固定尺寸、谁是弹性项，再决定用 `Expanded`、`Flexible`、`ConstrainedBox` 或改变滚动方向。

| 约束状态 | 典型来源 | 子组件行为 | 处理方式 |
| --- | --- | --- | --- |
| 宽高都有界 | Scaffold body、SizedBox | 可以正常布局与填充 | 关注溢出和比例 |
| 主轴无界 | Column/Row 的非弹性子项 | ListView 等需要有限尺寸 | 给高度/宽度或换父级 |
| 宽度受限、高度无界 | 垂直滚动列表 | 文本可换行、子项按内容高 | 避免无限嵌套滚动 |
| 最小/最大不相容 | 父级强约束冲突 | 约束归一化或报错 | 检查 ConstrainedBox |

```text
父 Widget 给出 BoxConstraints
   maxWidth=360, maxHeight=640
                 │
                 ▼
子 Widget 计算自身 size
   例如 Text → width 240, height 48
                 │
                 ▼
父级决定 child offset
   Stack / Row / padding 决定 x, y
                 │
                 ▼
最终 RenderBox 位置与绘制区域
```

```dart
class SafeCardRow extends StatelessWidget {
  const SafeCardRow({super.key});

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.all(16),
      child: Row(
        children: <Widget>[
          // Expanded 把剩余宽度交给卡片，避免 Row 因固定宽度溢出
          Expanded(
            child: Container(
              height: 72,
              decoration: BoxDecoration(
                color: Theme.of(context).colorScheme.primaryContainer,
                borderRadius: BorderRadius.circular(16),
              ),
              child: const Center(child: Text('自适应卡片')),
            ),
          ),
          const SizedBox(width: 12),
          const Icon(Icons.arrow_forward_ios, size: 16),
        ],
      ),
    );
  }
}
```

- 重点提醒：`Expanded` 只能在有限主轴方向上分配剩余空间；把 `ListView` 直接放进 `Column` 会触发 “Vertical viewport was given unbounded height”，应先给它有限高度或使用 `SliverFillRemaining`。
#### 核查与边界

- 修复溢出后还要用大字号、窄屏和长翻译三组数据回归，否则只是让样例凑巧通过。
### 第 11 课 `【核心必学】` Row、Column、Stack、弹性布局与 LayoutBuilder
#### 核心内容

**一句话：Row、Column、Stack、弹性布局与 LayoutBuilder。**

- `Row` 负责横向排列，`Column` 负责纵向排列，`Stack` 允许子项按定位叠放。 `Expanded` 强制占用剩余主轴空间，`Flexible` 允许子项在空间不足时收缩并保留自然尺寸；两者的 `flex` 按比例分配剩余空间，不是把页面切成固定百分比。
- `Stack` 中的子项默认按对齐方式决定位置，绝对定位时要同时考虑 SafeArea 与可点击区域。

`LayoutBuilder` 可以在布局阶段拿到父级给出的约束，然后按最大宽度选择单栏、双栏或三栏。它适合局部响应式组件，不应把业务状态偷偷写进 builder，也不要在每个列表项里放置昂贵布局计算。响应式设计应从内容可读性出发划断点，而不是机械复制某一台设备的像素值。

| Widget | 主方向 | 子项规则 | 关键风险 | 适用 |
| --- | --- | --- | --- | --- |
| `Row` | 水平 | 先放非弹性，再分配弹性 | 固定宽总和溢出 | 工具栏、行卡片 |
| `Column` | 垂直 | 同上但沿纵向 | 嵌套滚动组件无界 | 表单、详情页 |
| `Stack` | 叠放 | 定位/对齐 | hitTest 与遮挡 | 角标、遮罩、海报 |
| `Expanded` | Flex 子项 | 强制填满剩余 | 放错父级报错 | 剩余空间主区域 |
| `Flexible` | Flex 子项 | 可收缩不强填 | `fit` 语义弄反 | 可换行文本/标签 |

```text
LayoutBuilder(maxWidth)
     │
     ├── maxWidth < 600  ──► 单列：列表 + 详情入口
     ├── maxWidth < 900  ──► 双栏：列表(档位 2) + 详情
     └── maxWidth >= 900 ──► 三栏：导航 + 列表 + 详情
              │
              ▼
       只在约束跨档时重排，保留同一份业务数据
```

```dart
class AdaptiveWorkspace extends StatelessWidget {
  const AdaptiveWorkspace({super.key, required this.child});

  final Widget child;

  @override
  Widget build(BuildContext context) {
    return LayoutBuilder(
      builder: (BuildContext context, BoxConstraints constraints) {
        // 用父级真实约束做决策，而不是猜测设备型号
        final wide = constraints.maxWidth >= 720;
        return Row(
          children: <Widget>[
            if (wide) const SizedBox(width: 240, child: NavigationPanel()),
            Expanded(
              child: child,
            ),
          ],
        );
      },
    );
  }
}

class NavigationPanel extends StatelessWidget {
  const NavigationPanel({super.key});

  @override
  Widget build(BuildContext context) {
    return const SafeArea(child: Center(child: Text('导航栏')));
  }
}
```

重点提醒：`Flexible` 默认 `fit: FlexFit.loose`，允许子组件小于分配空间；`Expanded` 等于 `FlexFit.tight`，会强制填满。响应式不是每个组件都写 `LayoutBuilder`，而是让外层布局先划清容器，再让内部组件按内容自然尺寸工作，避免约束层层打架。
### 第 12 课 `【核心必学】` 高性能长列表：ListView.builder 与 Sliver 全家桶
#### 核心内容

**一句话：高性能长列表：ListView.builder 与 Sliver 全家桶。**

滚动列表一旦超过几十项，就不应把所有子 Widget 一次性塞进 `Column`。`ListView.builder` 按需构建可见项，回收屏幕外 Element；将 `itemExtent`、`prototypeItem` 或 `itemBuilder` 设计得足够稳定，可以进一步减少测量成本。

列表项要有稳定身份键，数据源变化应通知正确的插入/删除/更新范围，避免每来一条消息就全列表重建。

- `Sliver` 是可以在 `CustomScrollView` 中协同滚动的片段。 `SliverAppBar` 做折叠头部，`SliverGrid` 做网格，`SliverList`/`SliverGrid` 承接动态数据，`SliverToBoxAdapter` 放固定内容，`SliverFillRemaining` 处理空状态或底部占位。

把普通 `ListView` 嵌套到 `Column` 经常触发无界高度，改用 Sliver 能同时解决布局与视觉一体化。

| 方案 | 构建策略 | 适合 | 注意 |
| --- | --- | --- | --- |
| `ListView.builder` | 懒构建可见项 | 单一纵向列表 | 别把 builder 写成重复计算 |
| `SliverList` | 在滚动视图中懒构建 | 混合头/网格/列表 | 必须有 CustomScrollView |
| `ListView.separated` | 懒构建并插分隔 | 设置页、聊天项 | 分隔项也需稳定 |
| `Column + map` | 全量构建 | 少量固定项 | 大数据会卡死 |

```text
CustomScrollView（抢占一个滚动位置）
 ├── SliverAppBar（折叠头部）
 ├── SliverToBoxAdapter（搜索框/提示）
 ├── SliverList.builder（消息/任务）
 ├── SliverGrid.builder（图片/商品）
 └── SliverFillRemaining（无数据时的空状态）
```

```dart
class MessageList extends StatelessWidget {
  const MessageList({super.key, required this.items});

  final List<Message> items;

  @override
  Widget build(BuildContext context) {
    return CustomScrollView(
      slivers: <Widget>[
        const SliverAppBar.medium(title: Text('消息')),
        SliverPadding(
          padding: const EdgeInsets.all(12),
          sliver: SliverList.builder(
            itemCount: items.length,
            itemBuilder: (BuildContext context, int index) {
              final item = items[index];
              // key 使用稳定业务 ID，不用可变下标
              return MessageTile(key: ValueKey<String>(item.id), item: item);
            },
          ),
        ),
        if (items.isEmpty)
          const SliverFillRemaining(
            hasScrollBody: false,
            child: Center(child: Text('暂无消息')),
          ),
      ],
    );
  }
}
```

- 重点提醒：`ListView.builder` 的 builder 可能在一帧内被调用多次，必须是无副作用的纯构建逻辑；滚动位置、分页游标和去重任务放状态层。
#### 核查与边界

- 列表项使用 `Expanded` 时只能放在其内部 Row/Column，不能把 `Expanded` 直接传给 `ListView.itemBuilder`，否则会出现 ParentDataWidget 错误。
### 第 13 课 `【核心必学】` 互动实验室：约束传递、Key 复用与刷新诊断

这一课把前两节的抽象规则变成可操作的离线实验。

约束实验室让你选择四种父容器和四种子组件，系统依据父级给出的约束和子组件需求，展示是否出现 `RenderFlex overflowed`、`Vertical viewport was given unbounded height` 或 ParentDataWidget 错误，并给出最小修复代码。

不要只记结论，重点观察“父级给了什么约束、子级为什么无法完成布局”这条因果链。

- 三棵树与 Key 演练器模拟三个彩色方块的 `State` 计数。 无 Key 时交换或头部插入会暴露 Element 按位置复用，计数看似跟着位置走而不是跟着业务项走；切到 `ValueKey` 后，框架可以按 key 匹配旧节点并搬运状态。
- `GlobalKey` 不是修复这个问题的常用默认答案，它成本更高，通常只用于跨父级保留状态、访问节点或迁移整棵子树。

<!-- WIDGET:flutter_layout_lab -->

| 实验操作 | 无 Key 现象 | 有 ValueKey 现象 | 应记住的规则 |
| --- | --- | --- | --- |
| 交换两项 | State 留在原插槽，像“错位” | State 随业务项移动 | 身份键表达节点身份 |
| 头部插入 | 旧状态向后串位 | 新项从零开始，旧项保留 | key 解决匹配而非数据排序 |
| 删除中间项 | 被删位置由后项继承状态 | 未删项的 State 保持 | 列表必须稳定且唯一 |
| 重建整个页面 | 局部 State 可能按位置重建 | key 稳定则更可控 | 不是所有刷新都要换 key |

```text
没有 Key 的列表（只按类型匹配）
新 Widget: [红,绿,蓝]  ──交换──► [绿,红,蓝]
旧 Element: [E1,E2,E3]          [E1,E2,E3]
State:          [红计数,绿计数,蓝计数]
结果：颜色在 Widget 上变，State 却仍占原槽位

使用 ValueKey
新 Widget: [key=绿,key=红,key=蓝]
旧 Element: 按 key 找到并移动对应 Element 与 State
结果：每个业务项带着自己的 State 一起走
```


```dart
List<Widget> buildTiles(List<Item> items, {required bool useKey}) {
  // 故意把 key 做成开关，便于对照；生产代码应由身份决定
  return items.map((Item item) {
    return Tile(
      key: useKey ? ValueKey<String>(item.id) : null,
      color: item.color,
    );
  }).toList(growable: false);
}

class Item {
  const Item({required this.id, required this.color});
  final String id;
  final int color;
}

class Tile extends StatefulWidget {
  const Tile({super.key, required this.color});
  final int color;

  @override
  State<Tile> createState() => _TileState();
}
```


重点提醒：用工具验证预测，再回到真实代码核对约束树与 Element 日志。不要把“加 key”当万能药：状态放在全局容器里却靠 `UniqueKey` 强行保留旧节点，会制造内存泄漏和全局刷新。验收标准是你能不看答案解释一次交换为什么错位，以及 ValueKey 为什么让 State 跟随正确项。

### 第 14 课 `【核心必学】` 表单校验、键盘遮挡、SafeArea 与无障碍国际化
#### 核心内容

**一句话：表单校验、键盘遮挡、SafeArea 与无障碍国际化。**

表单不是几个 `TextFormField` 堆起来，而是输入、校验、提交、防重复、错误恢复和可访问性的完整状态机。`Form` 与 `GlobalKey<FormState>` 负责集中校验，验证器返回 `null` 表示通过、返回文案表示错误；异步提交期间按钮禁用，失败后保留用户输入并定位出错字段。

键盘弹出会压缩可用高度，长表单必须可滚动，提交按钮不能被底部手势区遮住。

- 无障碍从设计开始：给图标按钮可读语义，给文本设置足够对比度，不用颜色作为唯一状态；`Semantics` 可补充 label、hint、按钮角色与合并策略，但优先级应放在正确使用原生按钮和文本上。
- 国际化使用 `l10n` 与 `arb` 资源文件，支持 `RTL` 从右到左布局时要用 start/end 代替死板的 left/right，测试阿拉伯语等长文案能否换行。

| 风险 | 症状 | 修复 | 验证 |
| --- | --- | --- | --- |
| 键盘遮挡 | 提交按钮点不到 | 滚动视图 + 调整 padding | 小屏、软键盘、横屏 |
| 安全区 | 刘海/手势条遮挡内容 | `SafeArea` / `MediaQuery` | 异形屏与平板 |
| 无障碍缺失 | 读屏只念“image” | 语义标签、按钮角色 | TalkBack/VoiceOver |
| 国际化硬编码 | 语言切换后溢出 | `l10n` + `arb` + `RTL` | 长语言与镜像布局 |

```text
用户输入 ──► TextEditingController
                    │
                    ▼
              Form.validate()
         ┌──────────┴──────────┐
         ▼                     ▼
    通过：提交中（禁用）     失败：字段错误 + 聚焦
         │
         └── 网络失败：保留输入，给出重试

布局：MediaQuery.viewInsets.bottom + SafeArea
      └── scrollPadding / 可滚动容器承接键盘压缩
```

```dart
class LoginForm extends StatefulWidget {
  const LoginForm({super.key});

  @override
  State<LoginForm> createState() => _LoginFormState();
}

class _LoginFormState extends State<LoginForm> {
  // 表单 key、输入 controller 都由 State 拥有并在 dispose 释放
  final _formKey = GlobalKey<FormState>();
  final _email = TextEditingController();
  bool _submitting = false;

  @override
  void dispose() {
    _email.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    if (_submitting || !_formKey.currentState!.validate()) return;
    setState(() => _submitting = true);
    await Future<void>.delayed(const Duration(milliseconds: 300));
    if (mounted) setState(() => _submitting = false);
  }

  @override
  Widget build(BuildContext context) {
    return SafeArea(
      child: SingleChildScrollView(
        padding: EdgeInsets.fromLTRB(
          24,
          24,
          24,
          24 + MediaQuery.viewInsetsOf(context).bottom,
        ),
        child: Form(
          key: _formKey,
          child: Column(
            children: <Widget>[
              TextFormField(
                controller: _email,
                textInputAction: TextInputAction.done,
                decoration: const InputDecoration(labelText: '邮箱'),
                validator: (String? value) =>
                    value == null || !value.contains('@') ? '请输入有效邮箱' : null,
              ),
              Semantics(
                button: true,
                label: '提交登录表单',
                child: FilledButton(
                  onPressed: _submitting ? null : _submit,
                  child: Text(_submitting ? '提交中' : '登录'),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
```

#### 核查与边界

- 重点提醒：`TextEditingController`、`FocusNode` 和动画控制器都要释放；错误文案应来自 `arb` 而不是拼接英文。 国际化目录名、语言代码和占位符必须在资源生成命令中核验，不能凭经验猜一个 `.arb` 自动生效。 无障碍验收应使用真实读屏或 `Semantics` 检查器，而不是只看截图。
### 第 15 课 `【核心必学】` ThemeData、Material 3、Cupertino 与暗色模式
#### 核心内容

**一句话：Flutter 的主题是上下文驱动的设计令牌集合。**

- `ThemeData` 管理 Material 的颜色、字体、组件形状与状态色；Material 3 通过 `ColorScheme` 和 `useMaterial3` 统一视觉语义。

- 暗色模式不是把背景刷黑，而是同时调整对比度、图标、分割线、禁用态与图片遮罩，保证正文、次要文本和按钮在换肤后仍可读。

同一套业务可以在平台原生质感上做差异：Android/Web 多用 Material，iOS 可使用 `Cupertino` 组件或按平台定制导航与触感，但不要为了“看起来像 iOS”复制两套业务逻辑。主题应通过 `Theme.of(context)` 读取，颜色从 `colorScheme` 派生；

团队还应把品牌色、间距和圆角集中管理，避免每个页面写 `Color(0x...)`。

| 主题层 | 作用 | 推荐来源 | 常见错误 |
| --- | --- | --- | --- |
| `ColorScheme` | 主色/表面/错误/容器色 | seed 或品牌令牌 | 只改主色不管对比度 |
| `TextTheme` | 标题、正文、标签 | 统一排版比例 | 页面各自写死字号 |
| `CupertinoThemeData` | iOS 风格控件 | 局部平台适配 | 两套主题状态分裂 |
| `ThemeMode` | system/light/dark 选择 | 根应用统一注入 | 页面自行切全局主题 |

```text
AppTheme
 ├── light ColorScheme(seedColor)
 ├── dark ColorScheme(seedColor, brightness: dark)
 └── ThemeMode.system
        │
        ▼
MaterialApp(theme:, darkTheme:, themeMode:)
        │
        ▼
Theme.of(context).colorScheme
 ├── primaryContainer  → 卡片底色
 ├── onSurface         → 正文
 └── errorContainer    → 可恢复错误区
```

```dart
class FlutterTheme {
  static ThemeData light() {
    final scheme = ColorScheme.fromSeed(
      seedColor: const Color(0xFF0284C7),
      brightness: Brightness.light,
    );
    return ThemeData(
      useMaterial3: true,
      // ColorScheme 统一暗色/浅色语义，避免页面散落魔法颜色
      colorScheme: scheme,
      cardTheme: const CardThemeData(
        margin: EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      ),
    );
  }

  static ThemeData dark() {
    final scheme = ColorScheme.fromSeed(
      seedColor: const Color(0xFF0284C7),
      brightness: Brightness.dark,
    );
    return ThemeData(
      useMaterial3: true,
      colorScheme: scheme,
      scaffoldBackgroundColor: scheme.surface,
    );
  }
}

class AppRoot extends StatelessWidget {
  const AppRoot({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      theme: FlutterTheme.light(),
      darkTheme: FlutterTheme.dark(),
      themeMode: ThemeMode.system,
      home: const Scaffold(body: Center(child: Text('双主题'))),
    );
  }
}
```

重点提醒：颜色对比度、字号缩放和暗色图片要一起测；`Cupertino` 适配是体验优化，不应让路由、鉴权和数据层出现平台分叉。`ThemeMode.system` 跟随系统变化时，页面若把颜色缓存在状态里要及时响应，最佳做法是统一从上下文读取主题令牌。
## 阶段三：进阶——状态管理、路由、网络存储与并发（第 16–23 课）

### 第 16 课 `【核心必学】` 基础共享状态：InheritedWidget、InheritedModel 与监听器
#### 核心内容

**一句话：InheritedWidget、InheritedModel 与监听器。**

状态管理的起点不是第三方库，而是理解“谁持有状态、谁依赖状态、变化影响多大范围”。`InheritedWidget` 把数据放在树上，后代通过 `dependOnInheritedWidgetOfExactType` 建立依赖；父级更新后，依赖者会重建。

`InheritedModel` 进一步把依赖按 aspect 分组，适合一个大容器里只有部分字段变化；`InheritedNotifier` 则把 `Listenable` 的变化转成依赖刷新。

- `ChangeNotifier` 提供添加/移除监听和 `notifyListeners`，`ValueListenableBuilder` 只监听一个 `ValueListenable<T>`，适合局部小状态。 监听器必须在 `dispose` 或组件退出时移除。
- 共享状态越大，重建范围越难控制；先用最小所有权模型，确认确实存在跨页面同步后再引入全局容器。

| 机制 | 数据位置 | 刷新粒度 | 最适场景 | 释放责任 |
| --- | --- | --- | --- | --- |
| `InheritedWidget` | 依赖树祖先 | 依赖者重建 | 主题、权限、配置 | 由树生命周期管理 |
| `InheritedModel` | 按 aspect 依赖 | 指定方面 | 多字段共享对象 | 同上 |
| `InheritedNotifier` | Listenable 包装 | 通知后依赖者 | 控制器/协调器 | 控制器自己 dispose |
| `ChangeNotifier` | 显式对象 | 监听者集合 | ViewModel/服务局部 | `dispose` |
#### 核查与边界

| `ValueListenableBuilder` | 单个值 | 单值变化 | 开关、计数、进度 | 由值对象持有者管理 |

```text
Root
 └── AppStateScope（InheritedNotifier）
      ├── Header（只读 user）
      ├── CartBadge（依赖 cart.count）
      └── CheckoutButton（依赖 total）

更新：
changeNotifier.notifyListeners()
      └── 所有依赖 Element.markNeedsBuild()
          （粒度靠拆分 Scope / aspect 控制）
```

```dart
class CartController extends ChangeNotifier {
  final List<int> _prices = <int>[];

  int get total => _prices.fold(0, (int sum, int price) => sum + price);

  void add(int price) {
    // 只有真正改变业务状态才通知，避免重复重建
    _prices.add(price);
    notifyListeners();
  }

  @override
  void dispose() {
    _prices.clear();
    super.dispose();
  }
}

class CartBadge extends StatelessWidget {
  const CartBadge({super.key, required this.controller});
  final CartController controller;

  @override
  Widget build(BuildContext context) {
    return ValueListenableBuilder<int>(
      valueListenable: controller,
      builder: (BuildContext context, int value, Widget? child) {
        // value 变化只重绘这个很小的区域
        return Badge(label: Text('$value'), child: child);
      },
      child: const Icon(Icons.shopping_cart_outlined),
    );
  }
}
```

重点提醒：`ChangeNotifier` 本身不是线程安全容器，也不应该被当成全局单例无限堆积；每次 `notifyListeners` 都会遍历监听者。若页面只关心一个字段，把字段拆成独立 `ValueNotifier` 或使用选择器，比让整页监听整对象更稳定。
### 第 17 课 `【核心必学】` 状态管理全景选型：Provider、Riverpod 与 Bloc/Cubit
#### 核心内容

**一句话：状态管理全景选型：Provider、Riverpod 与 Bloc/Cubit。**

`Provider` 的优点是与 Flutter 树集成简单、学习成本低，但依赖 `BuildContext`，大型项目中容易形成多层嵌套和运行时找不到 Provider 的问题。

Riverpod 把依赖关系声明成 provider，可声明编译期能力、自动释放、组合与覆盖，`ConsumerWidget` 负责在 build 中订阅；`Notifier` 管理同步状态，`AsyncNotifier` 管理异步加载/提交状态。

Bloc/Cubit 则以事件或方法驱动单向数据流，适合需要严格审计状态变迁的团队。

没有“绝对最好”的库。一个页面只有局部表单，`setState` 更清晰；跨路由共享登录态和缓存，Riverpod 的依赖注入与自动释放更省心；复杂流程需要事件回放和团队规范，Bloc 的状态机更容易治理。关键是统一所有权、错误模型和测试方式，不要在同一个页面同时混用五种状态方案。

| 方案 | 心智模型 | 优点 | 代价 | 适合 |
| --- | --- | --- | --- | --- |
| `setState` | State 本地拥有 | 最直接 | 跨页面共享弱 | 局部交互 |
| Provider | 树依赖查找 | 轻量、生态成熟 | 上下文耦合 | 中小型应用 |
| Riverpod | 声明式依赖图 | 可组合、可覆盖、测试友好 | 概念需要学习 | 现代中大型 |
| Bloc / Cubit | 事件/方法 → 状态 | 可追踪、边界清晰 | 样板较多 | 强流程/大团队 |

```text
UI（ConsumerWidget）
   │ watch
   ▼
AsyncNotifierProvider
   │ state = AsyncData / AsyncLoading / AsyncError
   ▼
Repository ──► Dio / 本地缓存

状态更新只允许经过方法：
ref.read(provider.notifier).refresh()
禁止 UI 直接修改内部列表
```

```dart
final notesProvider =
    AsyncNotifierProvider<NotesNotifier, List<String>>(NotesNotifier.new);

class NotesNotifier extends AsyncNotifier<List<String>> {
  @override
  Future<List<String>> build() async {
    // 首次读取触发加载；失败由 AsyncError 统一呈现
    return <String>['欢迎笔记'];
  }

  Future<void> add(String text) async {
    final current = state.valueOrNull ?? <String>[];
    state = const AsyncLoading<List<String>>();
    state = await AsyncValue.guard<List<String>>(() async {
      // guard 把抛出异常转为 AsyncError，页面无需漏写 try/catch
      return <String>[...current, text];
    });
  }
}

class NotesPage extends ConsumerWidget {
  const NotesPage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final notes = ref.watch(notesProvider);
    return notes.when(
      data: (List<String> rows) => ListView(
        children: rows.map((String e) => ListTile(title: Text(e))).toList(),
      ),
      loading: () => const Center(child: CircularProgressIndicator()),
      error: (Object error, StackTrace stack) =>
          Center(child: Text('加载失败：$error')),
    );
  }
}
```

- 重点提醒：Riverpod 的 `ref.watch` 放在 build 中订阅，事件回调里用 `ref.read` 取一次性引用；不要为了省事把所有状态放进一个巨大的 `StateNotifier`。
#### 核查与边界

- `AsyncNotifier` 刷新时要保留旧数据的策略应由产品决定，直接把页面闪成 loading 只是最容易写，不一定是最佳体验。
### 第 18 课 `【核心必学】` go_router：StatefulShellRoute 保活与深度链接
#### 核心内容

**一句话：路由不是“页面跳转函数集合”，而是可被系统、通知、浏览器和外部链接进入的状态机。**

路由不是“页面跳转函数集合”，而是可被系统、通知、浏览器和外部链接进入的状态机。`go_router` 用声明式路由表和 `GoRouterState` 表达路径参数、查询参数与重定向。登录守卫应在 redirect 中基于统一认证状态做纯判断，避免在页面 build 里偷偷 `Navigator.push`；

外部 Deep Link（App Links / Universal Links）要验证来源、参数和未登录回跳路径。

`StatefulShellRoute` 适合底部导航的多个分支，每个分支有独立导航栈，切换 tab 时保留滚动位置和局部状态。分支 shell 应该很薄，只负责导航壳和徽标，不要把业务数据复制一份到每个 tab。Web 端还要验证 URL 刷新可恢复，不能只在内存里的 go 调用能跑。

| 路由能力 | API 关注点 | 验收 | 常见坑 |
| --- | --- | --- | --- |
| 路径参数 | `path` + 解析校验 | 非法 ID 进 404 | 把原始字符串直接查库 |
| 查询参数 | `uri.queryParameters` | 缺失/重复值可控 | 不校验页码与排序 |
| 重定向 | 统一认证状态 | 登录后回原路径 | 重定向循环 |
| 底栏保活 | `StatefulShellRoute` | 切 tab 滚动不丢 | 每个 tab 重新建数据源 |
| Deep Link | 平台域名与 intent/filter | 冷启动、热启动都可达 | 忘记处理已登录分支 |

```text
系统/浏览器 URL
   │ /orders/42?tab=items
   ▼
GoRouter.redirect
   ├── 未登录 → /login?from=%2Forders%2F42
   └── 已登录 → 进入 ShellRoute
                    ├── branch 0：首页栈
                    ├── branch 1：订单栈 [list → detail(42)]
                    └── branch 2：我的栈
返回键只在当前 branch 内 pop，根返回退出应用
```

```dart
GoRouter buildRouter(Ref ref) {
  return GoRouter(
    initialLocation: '/home',
    redirect: (BuildContext context, GoRouterState state) {
      // 只读统一认证状态，不在 redirect 里发网络请求
      final loggedIn = ref.read(authProvider).isLoggedIn;
      final onLogin = state.matchedLocation == '/login';
      if (!loggedIn && !onLogin) return '/login?from=${state.uri}';
      if (loggedIn && onLogin) return '/home';
      return null;
    },
    routes: <RouteBase>[
      StatefulShellRoute.indexedStack(
        builder: (BuildContext context, GoRouterState state,
            StatefulNavigationShell shell) {
          // 壳只负责切换分支，不复制业务状态
          return Scaffold(
            body: shell,
            bottomNavigationBar: NavigationBar(
              selectedIndex: shell.currentIndex,
              destinations: const <NavigationDestination>[
                NavigationDestination(icon: Icon(Icons.home), label: '首页'),
                NavigationDestination(icon: Icon(Icons.list), label: '订单'),
                NavigationDestination(icon: Icon(Icons.person), label: '我的'),
              ],
              onDestinationSelected: (int index) =>
                  shell.goBranch(index, initialLocation: index == shell.currentIndex),
            ),
          );
        },
        branches: <StatefulShellBranch>[
          StatefulShellBranch(routes: <RouteBase>[
            GoRoute(path: '/home', builder: (_, __) => const HomePage()),
          ]),
          StatefulShellBranch(routes: <RouteBase>[
            GoRoute(
              path: '/orders',
              builder: (_, __) => const OrdersPage(),
              routes: <RouteBase>[
                GoRoute(
                  path: ':id',
                  builder: (BuildContext context, GoRouterState state) =>
                      OrderPage(id: state.pathParameters['id']!),
                ),
              ],
            ),
          ]),
          StatefulShellBranch(routes: <RouteBase>[
            GoRoute(path: '/me', builder: (_, __) => const MePage()),
          ]),
        ],
      ),
    ],
  );
}
```

- 重点提醒：Deep Link 是不可信输入，路径 ID 也要校验长度与格式；Android intent-filter、iOS Associated Domains 和 Web 服务器回退页要在平台侧配置。
#### 核查与边界

- `StatefulShellRoute` 保活的是分支 Element/Route 状态，不代表数据永远新鲜，返回 tab 时仍应让缓存按过期策略检查。
### 第 19 课 `【核心必学】` dio 工业级封装：拦截器、Token Refresh 锁与 WebSocket
#### 核心内容

**一句话：网络层要统一处理超时、错误映射、鉴权、重试边界、取消和日志脱敏。**

- `dio` 的拦截器可以把这些横切逻辑收拢到客户端，但不要把业务判断塞进全局拦截器：401 可能需要刷新令牌，403 通常应直接提示权限不足，网络超时和服务器业务错误也要区分。

- 请求取消用 `CancelToken`，页面退出时取消未完成请求，避免旧结果覆盖新状态。

并发 401 是经典事故：十个请求同时失败，如果每个都去刷新 Token，会触发旋转失效与风暴。`Token Refresh` 必须做 single-flight 锁：第一个失败请求负责刷新，其他请求等待同一个 Future，刷新成功后重放原请求一次，失败则清理会话。

实时连接可评估 `WebSocket`，但它有独立的重连状态机与心跳，不要伪装成普通 GET；站内可衔接 [《WebSocket 实战》](../websocket-realtime-course/WebSocket实时双向通信_RFC6455到高并发集群精通教程.html)。

| 问题 | 错误做法 | 正确策略 | 验收 |
| --- | --- | --- | --- |
| 401 风暴 | 每个请求各自刷新 | 共享一个刷新 Future | 并发 20 请求仅刷新一次 |
| 过期结果 | 回调直接写状态 | CancelToken + 请求版本 | 返回旧响应不覆盖新页 |
| 重试放大 | 所有异常无限重试 | 只重试幂等/明确瞬时错误 | 最大次数与退避 |
| 日志泄密 | 打印 Authorization/密码 | header/body 脱敏 | 日志扫描无 token |
| 超时 | 连接与读取共用一个值 | connect/receive/send 分开 | 弱网行为可解释 |

```text
业务调用
  │ post(url, cancelToken)
  ▼
AuthInterceptor
  ├── 普通响应 ──► 返回
  └── 401 ──► 已有刷新？──是──► await 同一 Future
                              └──否──► 发起 refresh（加锁）
                                             │
                            ┌────────────────┴──────────────┐
                            ▼                               ▼
                       刷新成功：回写令牌           刷新失败：清会话
                       重放一次原请求               跳转登录，防循环

独立连接：WebSocket（连接/心跳/序列/重连/离线队列）
```

```dart
class AuthInterceptor extends Interceptor {
  AuthInterceptor(this.session, this.dio);

  final SessionStore session;
  final Dio dio;
  Future<String>? _refreshing;

  @override
  void onError(DioException error, ErrorInterceptorHandler handler) async {
    final shouldRefresh =
        error.response?.statusCode == 401 && error.requestOptions.extra['retried'] != true;
    if (!shouldRefresh) {
      handler.next(error);
      return;
    }

    try {
      // 并发请求共享一个刷新 Future，避免 Token Refresh 风暴
      _refreshing ??= session.refresh().whenComplete(() => _refreshing = null);
      final token = await _refreshing!;
      final options = error.requestOptions
        ..headers['Authorization'] = 'Bearer $token'
        ..extra['retried'] = true;
      final response = await dio.fetch<dynamic>(options);
      handler.resolve(response);
    } catch (refreshError) {
      await session.clear();
      handler.next(error);
    }
  }
}
```

重点提醒：刷新请求本身不能再经过同一个 AuthInterceptor，否则刷新接口返回 401 会无限递归；要设独立 Dio 或跳过标记。业务错误码即使 HTTP 200 也要统一映射，重试只对幂等请求或服务端明确可安全重放的接口开放。日志必须默认脱敏，不要靠上线前记得删 `print`。
### 第 20 课 `【核心必学】` Freezed、json_serializable、build_runner 与依赖注入
#### 核心内容

**一句话：数据模型的生产力来自“生成可维护的样板，而不是生成黑盒”。**

数据模型的生产力来自“生成可维护的样板，而不是生成黑盒”。`json_serializable` 根据类和注解生成 `fromJson/toJson`，`Freezed` 生成不可变模型、联合类型、`copyWith` 与值相等；`build_runner` 执行代码生成。

生成文件应纳入构建可复现策略，字段命名与未知字段策略要明确，外部 JSON 缺字段、类型错误不能被静默吞掉。

- 依赖注入解决“高层依赖抽象、低层提供实现”。 `GetIt` 是轻量服务定位器，`Injectable` 配合代码生成注册依赖；它们在运行时按类型取对象，边界不清晰时会隐藏依赖关系。
- UI 页面优先通过 Provider/Widget 树注入状态，网络、数据库和平台服务可在启动入口集中注册，测试用 fake 覆盖，严禁在业务深处藏全局可变单例。

| 工具 | 职责 | 生成/注册对象 | 风险控制 |
| --- | --- | --- | --- |
| `json_serializable` | JSON 映射 | 模型序列化方法 | 字段缺失与版本兼容测试 |
| `Freezed` | 不可变/联合数据 | copyWith、==、when 等 | 不把业务逻辑堆进生成类 |
| `build_runner` | 执行生成器 | `.g.dart` / `.freezed.dart` | 生成命令与生成目录约定 |
| `GetIt` | 服务定位 | 单例/工厂注册 | 入口统一注册、测试可重置 |
| `Injectable` | 注解生成注册 | `configureDependencies` | 作用域与释放顺序 |

```text
启动入口
  ├── configureDependencies()
  │     ├── Dio（单例）
  │     ├── ApiClient（工厂）
  │     └── SessionStore（单例）
  │
  └── ProviderScope
        └── Repository 通过接口取依赖

数据边界：
JSON Map ──fromJson──► 不可变模型 ──► UI State
            异常/缺字段 ──► FormatException 或错误对象
```

```dart
part 'note.g.dart';

@JsonSerializable(fieldRename: FieldRename.snake)
class NoteDto {
  const NoteDto({required this.id, required this.title, this.updatedAt});

  factory NoteDto.fromJson(Map<String, dynamic> json) => _$NoteDtoFromJson(json);
  final String id;
  final String title;
  final DateTime? updatedAt;
  Map<String, dynamic> toJson() => _$NoteDtoToJson(this);
}

// 启动入口只做装配，不放业务判断
final getIt = GetIt.instance;

Future<void> configureDependencies() async {
  // 统一注册可测试的接口实现；测试中可注册 fake 覆盖
  getIt.registerLazySingleton<SessionStore>(() => InMemorySessionStore());
  getIt.registerFactory<ApiClient>(() => ApiClient(getIt<SessionStore>()));
}
```

重点提醒：`build_runner` 生成失败时先读第一个根异常，不要连续盲跑 `build_runner delete` 把生成文件全删；生成命令应固定在工作流，不应要求每个新人靠记忆执行。`GetIt` 类型注册冲突要在启动测试就暴露，服务必须在测试 teardown 重置，避免单例污染下一组用例。
### 第 21 课 `【核心必学】` 本地持久化选型：SharedPreferencesAsync、安全存储与 sqflite
#### 核心内容

**一句话：本地持久化要按数据性质选工具。**

本地持久化要按数据性质选工具。小量偏好设置可用 `SharedPreferencesAsync`，它把旧同步 API 升级为异步读写，减少启动阻塞；密码、令牌和私钥材料应放平台安全存储，不能写普通偏好或 SQLite 明文；

结构化列表与事务查询使用 `sqflite` 或 Drift，后者提供类型安全查询与迁移，Hive/Isar 等方案需核对维护活跃度、平台支持和加密策略。

- 文件缓存要用 `path_provider` 获取应用沙箱目录，原子写入时先写临时文件再 rename，避免进程被杀产生半个 JSON。 数据库升级必须有 schema version 与顺序迁移，测试从旧版本升级；缓存要设过期、容量和清理策略，不要把服务器完整数据永久塞进设备。 敏感数据还要考虑备份与截图策略。

| 数据类型 | 推荐方案 | 事务/查询 | 安全边界 |
| --- | --- | --- | --- |
| 少量主题/开关 | `SharedPreferencesAsync` | 不需要事务 | 不存密钥 |
| Token/凭据 | `flutter_secure_storage` | 按平台安全区 | 不日志打印 |
| 关系表/离线队列 | `sqflite` / Drift | SQL 事务与索引 | 迁移/加密评估 |
| 轻量文档结构 | Hive / Isar | 键值/对象查询 | 核对维护与加密 |
| 临时附件 | `path_provider` + 文件 | 原子 rename | 容量与清理 |

```text
业务 Repository
   ├── 读：内存缓存 ── miss ──► SQLite/文件 ── miss ──► 网络
   ├── 写：先数据库事务 ──► 更新内存 ──► 通知 UI
   └── 清理：过期/容量策略 ──► 沙箱文件与索引

启动顺序：
路径解析 → 打开数据库/迁移 → 读取最小首屏状态 → 其余延迟加载
```

```dart
class NoteDatabase {
  Database? _db;

  Future<Database> open() async {
    final dir = await getApplicationSupportDirectory();
    final path = p.join(dir.path, 'notes.db');
    // version 与 onUpgrade 保持顺序，绝不跳级改表
    _db = await openDatabase(
      path,
      version: 2,
      onCreate: (Database db, int version) async {
        await db.execute(
          'CREATE TABLE notes(id TEXT PRIMARY KEY, title TEXT NOT NULL, deleted INTEGER NOT NULL DEFAULT 0)',
        );
      },
      onUpgrade: (Database db, int oldVersion, int newVersion) async {
        if (oldVersion < 2) {
          await db.execute('ALTER TABLE notes ADD COLUMN updated_at INTEGER');
        }
      },
    );
    return _db!;
  }

  Future<void> close() async {
    await _db?.close();
    _db = null;
  }
}

final prefs = SharedPreferencesAsync();
Future<void> saveTheme(bool dark) => prefs.setBool('dark_mode', dark);
```

重点提醒：`SharedPreferencesAsync` 的异步 API 不要和旧同步缓存混用同一 key；数据库事务内不要 `await` 网络或弹窗，否则锁占很久。Token 刷新后先持久化再发新请求，退出登录要按数据库、安全存储、内存缓存和后台任务顺序清除，避免残留会话。
### 第 22 课 `【核心必学】` Dart 并发进阶：Isolate、Isolate.run 与端口通信
#### 核心内容

**一句话：Dart 并发进阶：Isolate、Isolate.run 与端口通信。**

Dart 主 Isolate 承担 UI 与事件循环，重 CPU 的 JSON 解析、图片处理、加密或大规模排序会阻塞帧。`Isolate` 拥有独立内存堆和执行线程，不能共享普通对象；

`Isolate.run` 适合一次性计算，`compute` 是 Flutter 的简便入口，`SendPort` 与 `ReceivePort` 用于长期双向消息。传消息时会复制可发送对象，超大对象复制本身也昂贵，应分块、传引用路径或使用共享内存方案。

- 不要把每个小函数都扔进 Isolate。 创建和通信有固定成本，任务太短反而更慢；应先在 Profile 模式确认 UI 卡顿来自 CPU，再按任务粒度切分。 Isolate 内错误必须通过 Future/端口返回，取消要通过显式消息协议，不能让用户退出后后台还无限工作。
- Web 平台对 Isolate 的支持受浏览器能力影响，需单独验证。

| 方案 | 生命周期 | 双向通信 | 适合 | 不适合 |
| --- | --- | --- | --- | --- |
| `Isolate.run` | 一次性 | 返回单个 Future | 大 JSON/加密 | 长连接服务 |
| `compute` | 一次性简化入口 | 单输入单输出 | 简单重计算 | 复杂进度流 |
| `Isolate.spawn` | 长驻 | SendPort/ReceivePort | Worker 池 | 无边界频繁创建 |
#### 核查与边界

| 主线程 async | 与 UI 共用 | 事件循环 | I/O 等待 | CPU 密集计算 |

```text
主 Isolate（UI）                    工作 Isolate
   │ Isolate.spawn(worker, receivePort.sendPort)
   ├──────────── SendPort A ───────────►
   │                                    解析/计算
   │◄──────────── SendPort B ───────────┤
   │ 结果 ← ReceivePort.listen           │ 错误也走消息
   │                                     │
   └── 退出：发送 stop 并 await 清理 ───►
```

```dart
Future<int> parseInBackground(String payload) {
  // Isolate.run 自动创建工作 Isolate 并把结果/异常送回 Future
  return Isolate.run<int>(() {
    final decoded = jsonDecode(payload) as List<dynamic>;
    return decoded.whereType<Map<String, dynamic>>().length;
  });
}

Future<void> longLivedWorker() async {
  final receivePort = ReceivePort();
  final isolate = await Isolate.spawn<SendPort>(
    (SendPort reply) {
      final commands = ReceivePort();
      reply.send(commands.sendPort);
      commands.listen((dynamic message) {
        if (message == 'stop') {
          commands.close();
          Isolate.exit();
        }
        // 处理消息并通过另一个端口回传结果
      });
    },
    receivePort.sendPort,
  );
  final workerPort = await receivePort.first as SendPort;
  workerPort.send('ping');
  // 业务结束时显式停止，避免遗留工作 Isolate
  workerPort.send('stop');
  receivePort.close();
  isolate.kill(priority: Isolate.immediate);
}
```

重点提醒：可发送对象并非任意闭包和平台对象；测试时要用数据量与真实设备验证复制成本。`compute`/`Isolate.run` 的回调不能捕获整个 State 或 BuildContext。长驻 Worker 要有队列上限、超时、取消和退出协议，否则会把一次性能优化变成新的资源泄漏。
### 第 23 课 `【核心必学】` 生态插件避坑、WebView 安全与 Biometric 生物识别
#### 核心内容

**一句话：生态插件避坑、WebView 安全与 Biometric 生物识别。**

选插件先看它是否仍在维护、支持哪些平台、许可证和传递依赖是否可接受，再看 API 是否稳定。第三方包不是免费午餐：不透明的原生代码会增加构建失败、审核隐私和漏洞风险。引入前应检查最近发布、issue 响应、平台实现质量与安全公告，核心能力尽量封装在自有接口后面，日后替换不会污染业务层。

- `WebView` 承载不可信网页时，必须限制导航域名、禁用不需要的文件访问、谨慎暴露 JavaScript Bridge，并处理 Cookie/存储清理；外部链接尽量交给系统浏览器。
- `Biometric` 只证明“本机用户通过了生物识别”，不能单独当服务端身份；流程应是本地解锁安全存储中的短期令牌，再由服务端会话与重认证策略校验，失败回退要设计。

| 风险面 | 错误做法 | 加固动作 | 验收 |
| --- | --- | --- | --- |
| 插件供应链 | 只看下载量 | 查维护、许可证、隐私清单 | 依赖审计通过 |
| WebView 导航 | 任意 URL 都放行 | Origin/域名白名单 | 跳外域被拦截 |
| JS Bridge | 暴露任意原生读写 | 最小方法、参数校验 | 注入调用不可越权 |
| Biometric | 识别成功即永久登录 | 绑定服务端短期会话 | 换机/吊销失效 |
| 插件权限 | 一上来全量申请 | 场景触发、可拒绝 | 拒绝后功能降级 |

```text
Biometric 登录
  本地生物识别
     ├── 失败/取消 ──► 密码或恢复码（不无限重试）
     └── 成功
          └── 从安全存储取 refresh token
                └── 服务端校验设备/会话
                      └── 签发短期 access token

WebView
  navigationDelegate
     ├── allowlist 域名 → 允许
     ├── 外部普通链接 → 系统浏览器
     └── 未知 scheme/JS bridge 调用 → 拒绝并记录
```

```dart
Future<bool> canUseBiometric(LocalAuthentication auth) async {
  final available = await auth.canCheckBiometrics;
  final supported = await auth.isDeviceSupported();
  // 只报告能力；真正授权必须服务端校验会话，不把布尔值当凭据
  return available && supported;
}

Future<void> authenticate(LocalAuthentication auth) async {
  final ok = await auth.authenticate(
    localizedReason: '解锁本地保存的会话',
    options: const AuthenticationOptions(
      biometricOnly: true,
      stickyAuth: true,
    ),
  );
  if (!ok) return;
  // 从安全存储读取令牌后请求服务端刷新会话
}

bool allowedNavigation(Uri uri) {
  // WebView 只允许 HTTPS 业务域名，其他导航交给系统验证
  return uri.scheme == 'https' && uri.host == 'example.com';
}
```

重点提醒：生物识别不是密码替代品的免责牌，设备被越狱、密钥被导出或用户换手机后，服务端必须能吊销会话。WebView 的安全配置不能只靠前端拦截，原生端也要校验 bridge 参数与返回类型；插件升级要跑原生构建、权限拒绝和冷启动回归，不能只跑 Dart 单元测试。
## 阶段四：深入——三棵树、Impeller 渲染、自定义绘制与原生桥接（第 24–32 课）

### 第 24 课 `【进阶精通】` 三棵树核心原理：Widget、Element、RenderObject 与 RenderBox
#### 核心内容

**一句话：Flutter 把“配置”和“运行时实例”分开。**

- `Widget Tree` 是不可变配置树，描述你希望界面长什么样；每次父级重建都会生成新的 Widget 实例，但 Element 可以复用旧节点。 `Element Tree` 保存生命周期、上下文和子树关系，负责比较新旧 Widget 并决定更新、插入、移动或删除。


RenderObject Tree 才真正做布局、绘制和命中测试；常见的盒子协议实现是 `RenderBox`。

`Widget.canUpdate(oldWidget, newWidget)` 判断是否可以复用 Element：运行时类型相同，并且 key 相同。更新时框架把新配置交给旧 Element，而不是把整棵树销毁；只有类型或 key 不匹配才卸载旧子树并创建新子树。

理解这点就能解释为什么改变 key 会重置 State、为什么提取 `const` 子 Widget 能减少无意义更新。

| 树 | 节点性质 | 主要职责 | 生命周期 | 常见观察 |
| --- | --- | --- | --- | --- |
| `Widget Tree` | 不可变配置 | 声明 UI 与参数 | 每次 build 可能生成新实例 | Widget Inspector |
| `Element Tree` | 可变挂载节点 | diff、复用、依赖 | 与挂载位置和 key 相关 | Rebuild Stats |
| RenderObject Tree | 布局/绘制对象 | constraints、size、paint | 由 Element 创建/更新 | 调试布局/绘制 |
#### 核查与边界

| `RenderBox` | 盒模型 RenderObject | 二维 Cartesian 约束 | 布局时计算 | 溢出与尺寸问题 |

```text
build 前                          build 后
Widget Tree（旧配置）             Widget Tree（新配置）
   └── Text('A')                      └── Text('B')
          │ canUpdate?
          ▼
Element Tree ── 复用 E1，只调用 update
   └── E1（保持 State 与子节点）
          │
          ▼
RenderObject Tree ── 标记 layout/paint，必要时重算
   └── RenderParagraph

若类型或 key 改变：
canUpdate=false → 卸载旧 E1 → 创建新 Element → 新 RenderObject
```

```dart
class PriceText extends StatelessWidget {
  const PriceText({super.key, required this.value});
  final String value;

  @override
  Widget build(BuildContext context) {
    // Widget 只是配置；真正更新由 Element 完成
    return Text(value, style: const TextStyle(fontSize: 24));
  }
}

class PricePage extends StatefulWidget {
  const PricePage({super.key});

  @override
  State<PricePage> createState() => _PricePageState();
}

class _PricePageState extends State<PricePage> {
  String _value = '¥0';

  @override
  Widget build(BuildContext context) {
    return Column(
      children: <Widget>[
        const SizedBox(height: 24),
        // 类型和 key 不变时复用同一个 Element，仅更新配置
        PriceText(value: _value),
        FilledButton(
          onPressed: () => setState(() => _value = '¥99'),
          child: const Text('更新价格'),
        ),
      ],
    );
  }
}
```

重点提醒：不要试图从业务代码里“手动修改 RenderObject”来绕开框架；绝大多数问题应在 Widget/状态层解决。用 DevTools 的 Widget Rebuild Stats 和 Element 高亮观察，而不是只凭打印猜测。知道三棵树不等于能解释 Key，下一课要把复用身份讲透。
### 第 25 课 `【进阶精通】` Key 全家桶：ValueKey、ObjectKey、UniqueKey 与 GlobalKey
#### 核心内容

**一句话：Key 全家桶：ValueKey、ObjectKey、UniqueKey。**

Key 的唯一目的，是告诉 Element 在重建时“这两个 Widget 是不是同一个身份”。`ValueKey<T>` 用值相等判断身份，适合业务 ID；`ObjectKey` 用对象身份比较，适合没有稳定业务字段但对象引用稳定的场景；

`UniqueKey` 每次构造都认为不相等，会导致旧 Element 被卸载、新 Element 被创建，常用于强制重置一个短暂动画或编辑器，而不是常规列表。

`GlobalKey` 在整棵树范围内唯一，能保留跨父级移动的状态并访问 BuildContext，但成本高且让树结构更难推理。

- 常见误区是给列表加随机 `UniqueKey()`：这会让每次刷新都全量销毁重建，动画重置、TextInput 丢焦点、滚动抖动。 另一个误区是 `GlobalKey` 滥用导致重复 key 异常或跨页面挂载冲突。
- 只有确实需要“同一个 State 跨父级搬家”或“从外部触发某个全局节点动作”时才考虑 GlobalKey，并优先寻找局部状态提升方案。

| Key | 身份规则 | 是否稳定 | 主要用途 | 代价 |
| --- | --- | --- | --- | --- |
| `ValueKey` | 值相等 | 业务 ID 稳定时 | 列表项、表单行 | 键必须唯一 |
| `ObjectKey` | 对象引用身份 | 引用稳定时 | 对象实体映射 | 对象重建就失效 |
| `UniqueKey` | 每个实例不同 | 每次都不等 | 强制重建 | 状态/焦点丢失 |
| `GlobalKey` | 全树唯一 | 手动持有 | 跨父级迁移/节点访问 | 查找与复杂度高 |

```text
列表身份对照
ValueKey(item.id)      → 旧 E2 与 新 key=item.id 匹配 → 复用并移动
ObjectKey(item)        → 同一对象引用匹配 → 复用
UniqueKey()            → 新 key 永远不匹配 → 卸载重建
GlobalKey.shared       → 全局唯一实例 → 可迁移，但只能挂一处

刷新后的三条路：
1. 更新当前 Element：类型 + key 相同
2. 移动到新位置：找到匹配 key 的旧 Element
3. 卸载并新建：没有匹配身份
```

```dart
class EditableRows extends StatefulWidget {
  const EditableRows({super.key, required this.rows});
  final List<EditableRow> rows;

  @override
  State<EditableRows> createState() => _EditableRowsState();
}

class _EditableRowsState extends State<EditableRows> {
  @override
  Widget build(BuildContext context) {
    return ListView(
      children: <Widget>[
        for (final row in widget.rows)
          // 用稳定业务 ID 让输入框/State 跟着行移动
          EditableRowTile(key: ValueKey<String>(row.id), row: row),
      ],
    );
  }
}

class EditableRowTile extends StatefulWidget {
  const EditableRowTile({super.key, required this.row});
  final EditableRow row;

  @override
  State<EditableRowTile> createState() => _EditableRowTileState();
}

class EditableRowTileState extends State<EditableRowTile> {
  late final TextEditingController controller =
      TextEditingController(text: widget.row.title);

  @override
  void dispose() {
    controller.dispose();
    super.dispose();
  }
}
```

重点提醒：Key 唯一性只在同一父级列表内要求，`GlobalKey` 则在整棵树中必须唯一；复制 `GlobalKey` 或把它放进多个分支会触发框架异常。强制刷新前先问“状态是不是放错层了”，列表业务项的身份应由 ID 决定，不要用列表下标或 `DateTime.now()`。
### 第 26 课 `【进阶精通】` CustomMultiChildLayout、Offstage 与 RepaintBoundary
#### 核心内容

**一句话：CustomMultiChildLayout、Offstage 与。**

- 当 Row/Column/Stack 无法表达复杂关系时，可以用自定义布局。
- Flutter 中常用的是 `CustomMultiChildLayout` + `MultiChildLayoutDelegate`：delegate 在 `performLayout` 中通过 `layoutChild` 计算每个槽位尺寸，再用 `positionChild` 指定坐标。

这属于自定义布局协议而非随意的 class 名；`CustomLayout` 是概念称呼，写代码要使用当前 SDK 真实提供的 API 并核对版本。

`Offstage` 保留子树布局但不绘制、不命中测试，适合切换隐藏但仍想保持某些状态的元素；`Opacity(0)` 仍可能参与绘制与合成，`Visibility` 则可通过 `maintainState`、`maintainAnimation` 等参数精确控制是否保留状态、动画和语义。

`RepaintBoundary` 把子树绘制隔离到独立图层，能避免父级动画触发大范围重绘，但过多图层会增加内存和合成成本，应只包住真正高频或昂贵区域。

| 方案 | 是否布局 | 是否绘制 | 是否命中测试 | 保留 State | 适用 |
| --- | --- | --- | --- | --- | --- |
| `Offstage` | 是 | 否 | 否 | 是 | 预布局/条件显示 |
| `Opacity(opacity: 0)` | 是 | 可能参与合成 | 取决于配置 | 是 | 淡入淡出 |
| `Visibility` | 看参数 | 看参数 | 看参数 | 可配置 | 常规显隐 |
| `RepaintBoundary` | 是 | 隔离层 | 是 | 是 | 高频绘制隔离 |

```text
CustomMultiChildLayout
   │ performLayout(constraints)
   ├── layoutChild('header', looseConstraints)
   ├── layoutChild('body', constraints.copyWith(maxHeight: ...))
   ├── positionChild('header', Offset(0, 0))
   └── positionChild('body', Offset(0, headerHeight))
   │
   ▼
各槽位尺寸 + 位置都由 delegate 明确决定
误差：忘记 layoutChild 会导致子项没有 size 或断言
```

```dart
class StackedHeaderLayout extends StatelessWidget {
  const StackedHeaderLayout({super.key, required this.header, required this.body});
  final Widget header;
  final Widget body;

  @override
  Widget build(BuildContext context) {
    return CustomMultiChildLayout(
      delegate: _StackedDelegate(),
      children: <Widget>[
        LayoutId(id: 'header', child: header),
        LayoutId(id: 'body', child: body),
      ],
    );
  }
}

class _StackedDelegate extends MultiChildLayoutDelegate {
  @override
  void performLayout(Size size) {
    // 先量头部，再把剩余高度给主体；每个 child 都必须 layout
    final headerSize = layoutChild(
      'header',
      BoxConstraints(maxWidth: size.width),
    );
    positionChild('header', Offset.zero);
    final bodySize = layoutChild(
      'body',
      BoxConstraints.tightFor(width: size.width, height: size.height - headerSize.height),
    );
    positionChild('body', Offset(0, headerSize.height));
  }

  @override
  bool shouldRelayout(covariant _StackedDelegate oldDelegate) => false;
}

class PreviewPane extends StatelessWidget {
  const PreviewPane({super.key, required this.snapshot});
  final Widget snapshot;

  @override
  Widget build(BuildContext context) {
    // 只隔离高频画布区域，避免整页多出大量 Layer
    return RepaintBoundary(child: snapshot);
  }
}
```

- 重点提醒：`performLayout` 必须是纯布局计算，不要在里面发网络、读文件或创建控制器；所有子项只能布局一次，否则会触发断言或重复计算。
#### 核查与边界

- `Offstage` 不等于释放资源，隐藏子树仍然占内存；`RepaintBoundary` 不是“加了就快”，要通过 DevTools 的 raster/repaint 数据比较后保留。
### 第 27 课 `【进阶精通】` CustomPainter、CustomPaint 与 Canvas 自绘
#### 核心内容

**一句话：CustomPainter、CustomPaint 与 Canvas 自绘。**

当现成 Widget 难以表达仪表盘、波形、复杂图表或游戏化背景时，可以用 `CustomPainter` + `CustomPaint` 直接通过 `Canvas` 绘制。`paint` 负责画线、路径、圆弧和文字，`shouldRepaint` 决定旧 painter 是否必须重绘；

图片、动画和状态变化越频繁，越要控制重绘范围。绘制文字时还要处理 `TextPainter` 的布局与文本方向，不能直接假设字体宽度。

- 自绘不是越底层越好。 图表若能由可访问的 Widget、语义标签和普通布局实现，优先可维护方案；需要高性能粒子、波形或动态仪表，再把绘制集中到 painter。 `RepaintBoundary` 隔离重绘，缓存路径与 `Path`/`Picture` 时注意内存上限；颜色从主题读取，不要硬编码只在浅色模式好看的白底。

| 关注点 | 易错写法 | 推荐做法 | 验证 |
| --- | --- | --- | --- |
| `shouldRepaint` | 永远返回 true | 比较影响像素的字段 | DevTools 重绘计数 |
| 动画 | 每帧重建整棵页面 | 只驱动画布状态/repaint | 帧耗时稳定 |
| 路径 | 每帧重新构造复杂 Path | 缓存不可变路径 | 内存有上限 |
| 语义 | 画出来但读屏不可见 | 外层 Semantics 补描述 | TalkBack/VoiceOver |
| 主题 | 写死黑/白 | 从 ColorScheme 传递 | 明暗两套检查 |

```text
Widget 状态（value 0..1）
        │ notify/repaint
        ▼
CustomPaint(painter: GaugePainter(value))
        │ shouldRepaint(old)
        ├── 否 → 复用旧图层
        └── 是 → Canvas.drawArc / drawPath / drawText
                      │
                      ▼
               RepaintBoundary 局部栅格化
```

```dart
class GaugePainter extends CustomPainter {
  const GaugePainter({required this.value, required this.foreground});
  final double value;
  final Color foreground;

  @override
  void paint(Canvas canvas, Size size) {
    final center = size.center(Offset.zero);
    final rect = Rect.fromCircle(center: center, radius: size.shortestSide / 2 - 8);
    final base = Paint()
      ..color = foreground.withValues(alpha: 0.18)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 12;
    final active = Paint()
      ..color = foreground
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round
      ..strokeWidth = 12;
    // -pi/2 从顶部开始；value 限制在 0..1
    canvas.drawArc(rect, -math.pi / 2, math.pi * 2, false, base);
    canvas.drawArc(
      rect,
      -math.pi / 2,
      math.pi * 2 * value.clamp(0.0, 1.0),
      false,
      active,
    );
  }

  @override
  bool shouldRepaint(covariant GaugePainter old) {
    // 只比较真正影响像素的字段
    return old.value != value || old.foreground != foreground;
  }
}

class Gauge extends StatelessWidget {
  const Gauge({super.key, required this.value, required this.color});
  final double value;
  final Color color;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      label: '完成度 ${(value * 100).round()}%',
      child: CustomPaint(
        size: const Size.square(180),
        painter: GaugePainter(value: value, foreground: color),
      ),
    );
  }
}
```

#### 核查与边界

- 重点提醒：`shouldRepaint` 返回 false 只有在旧 painter 与新 painter 像素等价时才安全；如果 painter 依赖主题、尺寸或文本宽度，比较字段要完整。 Canvas 中大量 `save/restore` 要成对，文字与路径要测试小屏、高 DPI 和 RTL，别把无障碍与本地化留到最后补。
### 第 28 课 `【进阶精通】` Impeller、线程模型、Shader Jank 与 FragmentProgram
#### 核心内容

**一句话：渲染帧经历构建 Widget/Element、布局、绘制、合成到栅格化。**

渲染帧经历构建 Widget/Element、布局、绘制、合成到栅格化。`UI Thread` 主要处理 Dart 与框架的构建和图层生成，`Raster Thread` 把 LayerTree 真正转成 GPU 指令；两者通过线程流水线协作，但大量同步等待仍会造成一帧超时。

Skia 与 Impeller 是渲染后端的演化：Impeller 通过预编译着色器和更稳定的管线减少运行时编译抖动，iOS 与 `Impeller Android` 的默认/可用状态随版本变化，必须以当前 SDK 和官方文档核验。

`Shader Jank` 经常来自首次使用某材质或效果时现场编译着色器，表现为前几帧突然卡顿。根治思路包括升级到支持更稳定着色器管线的后端、减少不必要的 saveLayer/滤镜/复杂阴影、预热关键绘制、拆分昂贵层和用 Profile 模式确认曲线；不要拿 Debug 帧率判断。

自定义 Shader 可用 `FragmentProgram` 从资源加载 GLSL 片段程序，再以 `Shader` 设置 uniform 并绘制到 Canvas，但每个平台支持格式与限制要核对。

| 观察点 | 可能原因 | UI Thread 证据 | Raster Thread 证据 | 处理 |
| --- | --- | --- | --- | --- |
| 首帧长 | shader 编译、大图解码 | 构建/布局长 | 栅格长 | 预热/降采样/管线升级 |
| 瀑布流卡 | 每项建昂贵图层 | 构建更新过多 | saveLayer/滤镜多 | RepaintBoundary/简化 |
| 动画掉帧 | 主线程重建整页 | UI 帧超时 | 等待 UI | 缩小组件重建范围 |
| 图片切换抖 | 解码与上传 GPU | 逻辑少 | Raster 峰值 | 预缓存/目标尺寸 |

```text
UI Thread
  build/layout/paint → LayerTree ──► 提交给 Raster Thread
                                        │
Raster Thread                              ▼
  Impeller 管线：预编译 shader → 编码 GPU 指令 → 合成
                                        │
                                        ▼
                                      屏幕

Shader Jank 排查
Profile 真机 → 录帧时间线 → 找首次绘制/滤镜节点
        ├── 首次材质 → 预热或简化
        ├── saveLayer → 缩小范围/移除 blur
        └── 纹理上传 → 图片按目标尺寸解码
```

```dart
class ShaderWarmup extends StatefulWidget {
  const ShaderWarmup({super.key, required this.program});
  final FragmentProgram program;

  @override
  State<ShaderWarmup> createState() => _ShaderWarmupState();
}

class _ShaderWarmupState extends State<ShaderWarmup> {
  @override
  void initState() {
    super.initState();
    // 只做一次预热；真实项目应测量预热成本，不要无脑常驻
    final shader = widget.program.fragmentShader();
    shader.setFloat(0, 0.5);
  }

  @override
  Widget build(BuildContext context) {
    return const SizedBox(height: 12);
  }
}

Future<FragmentProgram> loadProgram() async {
  // shaders/ 资源需在 pubspec.yaml 声明，并分别真机验证平台支持
  return FragmentProgram.fromAsset('shaders/simple.frag');
}
```

- 重点提醒：Impeller 不等于“所有卡顿消失”，阴影、模糊、超采样、复杂裁剪仍会让 Raster Thread 超时。 用 Profile 模式抓帧并同时看 UI/Raster 两段，不要把 Dart 代码微优化当成渲染瓶颈的默认答案。
#### 核查与边界

- 自定义 Shader 的统一变量名与类型必须和资源程序严格匹配，缺少 uniform 会在运行时直接报错。
### 第 29 课 `【进阶精通】` 原生通道大全：MethodChannel、EventChannel 与 Pigeon
#### 核心内容

**一句话：Flutter 与原生系统通信有三类常见通道。**

Flutter 与原生系统通信有三类常见通道。`MethodChannel` 是一问一答式方法调用，适合启动原生页面、获取设备信息；`EventChannel` 是原生向 Dart 的事件流，适合传感器/状态订阅；`BasicMessageChannel` 传原始消息，适合双向协议或简单 JSON。

通道调用跨线程和编解码，不能把大文件或高频音视频帧塞进去，更不能阻塞平台主线程。

- `Pigeon` 通过代码生成类型安全的消息接口和编解码器，减少字符串方法名、手写 Maps 与类型漂移。 无论是否用 Pigeon，都要处理未实现、错误码、取消、版本不匹配和生命周期；Channel 的 name、方法名属于契约，不能随意重命名。
- 原生代码里的异常要转换为可理解的错误，不要让 Dart 只收到空指针或崩溃。

| 通道 | 调用方向 | 数据模型 | 最适场景 | 不适合 |
| --- | --- | --- | --- | --- |
| `MethodChannel` | Dart ↔ 原生 | 方法 + 参数/返回 | 单次命令 | 高频连续事件 |
| `EventChannel` | 原生 → Dart | 持续事件流 | 传感器/连接状态 | 一问一答事务 |
| `BasicMessageChannel` | 双向 | 原始消息 | 自定义协议 | 无版本约束的 JSON |
| Pigeon | 双向类型安全 | 生成接口 | 稳定跨端契约 | 快速一次性原型 |

```text
Dart 调用                          原生平台
MethodChannel.invokeMethod ──► 平台线程处理
      ▲                               │
      └──── 成功 result / error ──────┤
                                      │
EventChannel 订阅 ────────────────► 原生事件源
      ◄──── event / done / error ─────┘

Pigeon：
接口定义 → 生成 Dart + Kotlin/Swift 代码 → 类型检查 → 编解码
```

```dart
class DeviceBridge {
  static const MethodChannel _method = MethodChannel('app/device');
  static const EventChannel _events = EventChannel('app/device_events');

  Future<String> readModel() async {
    try {
      final result = await _method.invokeMethod<String>('readModel');
      // 平台可能返回 null，必须在 Dart 边界校验
      return result ?? 'unknown';
    } on PlatformException catch (error) {
      throw StateError('读取设备型号失败：${error.code}');
    } on MissingPluginException {
      throw UnsupportedError('当前平台未实现设备桥接');
    }
  }

  Stream<String> watchState() {
    // EventChannel 本身就是 Stream，页面订阅后记得 cancel
    return _events.receiveBroadcastStream().map((dynamic event) => '$event');
  }
}
```

#### 核查与边界

- 重点提醒：Channel 调用不是无成本函数，跨端往返可能阻塞 UI 帧；频繁数据要批处理、节流或改用专用平台视图/纹理。 平台异常码要分“参数错误、权限拒绝、未实现、系统失败”，Dart 侧不要把所有错误都 catch 成空字符串。 Pigeon 的生成文件与原生工程要同版本更新，避免接口契约悄悄漂移。
### 第 30 课 `【进阶精通】` PlatformView、AndroidView、UiKitView 与 Texture
#### 核心内容

**一句话：完全用 Flutter 重写地图、相机、播放器和支付 SDK 往往不划算。**

完全用 Flutter 重写地图、相机、播放器和支付 SDK 往往不划算。`PlatformView` 可以在 Flutter 树里嵌入原生视图：Android 使用 `AndroidView`/平台视图注册，iOS 使用 `UiKitView`，它们有各自的合成、手势和性能成本。

混合渲染会出现焦点、键盘、透明背景、裁剪和手势冲突，必须逐端验收，而不是只在模拟器里看到一个矩形。

- `Texture` 是另一条路线：原生侧把视频/相机帧写入外部纹理，Flutter 只绘制一个纹理 Widget。 它避免嵌入整棵原生视图，适合高帧率媒体画面，但手势、叠加 UI、生命周期和纹理释放仍由你协调。
- 选择 PlatformView 还是 Texture，要看是否需要原生控件交互、是否需要保持原生渲染精度，以及团队是否能承担双端调试成本。

| 方案 | 交互能力 | 性能边界 | 典型用途 | 主要成本 |
| --- | --- | --- | --- | --- |
| `PlatformView` | 原生控件完整交互 | 视图组合/合成成本 | 地图、支付、复杂 SDK | 双端生命周期与手势 |
| `AndroidView` | Android 原生视图 | Android 特有 | Android SDK | 平台分支 |
| `UiKitView` | iOS 原生视图 | iOS 特有 | UIKit 控件 | iOS 签名/审核 |
| `Texture` | 画面纹理叠加 | 适合高帧率帧流 | 视频、相机预览 | 纹理/手势自管 |

```text
Flutter Widget Tree
   ├── VideoSurface(Texture) ── 原生帧写入外部纹理
   ├── PlayButton（Flutter 叠加层）
   └── Caption（Flutter 文本）
            │
            ▼
     纹理释放与原生播放器生命周期必须同步

PlatformView
Flutter 树 ──► 原生视图实例 → 合成器 → 手势/焦点事件回调
   风险：销毁时机、键盘、透明/裁剪、跨平台行为差异
```

```dart
class NativeMapView extends StatelessWidget {
  const NativeMapView({super.key});

  @override
  Widget build(BuildContext context) {
    if (defaultTargetPlatform == TargetPlatform.android) {
      // viewType 必须与 Android 注册的工厂名称一致
      return const AndroidView(viewType: 'native_map');
    }
    if (defaultTargetPlatform == TargetPlatform.iOS) {
      return const UiKitView(viewType: 'native_map');
    }
    return const Center(child: Text('当前平台未注册地图视图'));
  }
}

class VideoTexture extends StatelessWidget {
  const VideoTexture({super.key, required this.textureId});
  final int? textureId;

  @override
  Widget build(BuildContext context) {
    final id = textureId;
    // textureId 尚未创建时不要绘制无效纹理
    if (id == null) return const ColoredBox(color: Colors.black);
    return Texture(textureId: id);
  }
}
```

重点提醒：PlatformView 的创建与销毁必须成对，页面退出要停止相机、播放器和传感器；Android/iOS 的合成模式与手势竞争可能在低端机放大。不要用 PlatformView 承载普通按钮或文本，那会让跨平台 UI 一致性白白付出原生桥接成本。
### 第 31 课 `【进阶精通】` dart:ffi、ffigen、jnigen、Wasm 与 OHOS 新边界
#### 核心内容

**一句话：dart:ffi、ffigen、jnigen、Wasm 与 OHOS 新边界。**

- 当 Dart Channel 吞吐或延迟不够时，`dart:ffi` 可以直接调用 C ABI 动态库，适合图像处理、算法库、硬件 SDK 的薄封装。 `ffigen` 从 C 头文件生成 Dart FFI 绑定，减少手写符号与结构体偏移的误差；`jnigen` 用于生成 Java/Kotlin 绑定，适合复用 JVM 生态。

FFI 绕过 Dart 安全边界，必须管理内存所有权、空指针、线程与异常，错误释放会造成崩溃或泄漏。

Flutter Web 可以通过 `Wasm` 目标运行 Dart 编译产物，但浏览器能力、第三方插件和 JS 互操作有边界，不能假设移动端包原样可跑。

HarmonyOS 上的 Flutter `OHOS` 生态可能来自官方或社区/厂商分支，API 对齐、引擎版本、插件维护和发布流程随项目变化，必须核对所用仓库 release 与许可证，不能把“能编译”当作长期可维护保证。

| 边界 | 入口 | 生成/封装 | 优势 | 红线 |
| --- | --- | --- | --- | --- |
| C/C++ | `dart:ffi` | `ffigen` | 低延迟调用本地库 | ABI/内存/线程 |
| Java/Kotlin | JNI/生成绑定 | `jnigen` | 复用 JVM 能力 | 版本与线程附着 |
| Web | Dart → JS/Wasm | 浏览器编译 | 接近 Web 原生 | 插件兼容 |
| HarmonyOS | `OHOS` 适配分支 | 引擎/插件仓库 | 触达鸿蒙设备 | 来源与许可核验 |

```text
Dart 业务
   │ FFI 调用（同步/Isolate）
   ▼
生成绑定（ffigen / jnigen）
   │ ABI 结构体 / 句柄
   ▼
原生库 .so / .a / JVM 类
   ├── 所有权：谁 malloc，谁 free
   ├── 错误：返回码 / 异常映射
   └── 线程：UI 线程不能做重计算

OHOS：先确认 SDK/引擎 release → 构建插件 → 真机回归 → 许可证审计
```

```dart
typedef NativeAdd = Int32 Function(Int32 a, Int32 b);
typedef DartAdd = int Function(int a, int b);

Future<int> addWithNative(int a, int b) {
  // 动态库路径/加载方式按 Android/iOS/桌面分别配置
  final library = DynamicLibrary.open('libmath_bridge.so');
  final add = library.lookupFunction<NativeAdd, DartAdd>('math_add');
  return Isolate.run(() => add(a, b));
}

// ffigen 的目标是根据头文件生成 C 类型、结构体与函数签名
// jnigen 的目标是生成 Java/Kotlin 调用边界，不要把反射字符串散落业务层
```

- 重点提醒：FFI 代码要把原生崩溃当作可能事件，先写最小 smoke test 和越界/空值负例；不要把 Dart 字符串指针直接交给原生长期保存。
#### 核查与边界

- 升级 Flutter 或 Android 16 KB 页对齐策略时，重新检查原生 `.so` 的构建产物与打包配置；OHOS 分支尤其要固定来源、版本和补丁，禁止混用不明二进制。
### 第 32 课 `【进阶精通】` Flutter 3.24/3.27/3.29 演进与 Android 16 KB 对齐
#### 核心内容

**一句话：版本演进不是背发布日期，而是理解升级会改变哪些契约。**

版本演进不是背发布日期，而是理解升级会改变哪些契约。`Flutter 3.24`、`Flutter 3.27`、`Flutter 3.29` 分别带来 Dart/框架、Impeller、平台工具链和插件兼容方面的持续变化；不同小版本的具体 API 与默认值必须看对应 release notes 和迁移指南。

生产升级应拆成“Dart/Flutter SDK、Gradle/AGP、原生插件、测试基线”四层，先在 CI 和真机矩阵验证，再切换团队锁定版本。

- Android 16 KB page size 是原生库对齐与打包适配问题，不是 Dart 层开关。
- 应用若含自定义 `.so`、FFI 或依赖原生 SDK，需要确认库的 ELF 对齐、打包配置和目标设备系统要求；16 KB 适配与兼容旧设备的策略以 Android/Flutter 官方文档为准，不能简单等同于“把 targetSdk 改大”。

同一次升级还要检查 Impeller Android、相机/地图 PlatformView、插件空安全和隐私权限。

| 升级层 | 主要风险 | 先做什么 | 验收 |
| --- | --- | --- | --- |
| Flutter/Dart SDK | breaking change、Lint 新规则 | 读 release notes + 小分支 | analyze/test 通过 |
| Gradle/AGP/JDK | 编译失败、16 KB 原生库 | 固定工具链版本 | release 包可启动 |
| 原生插件 | API/线程/权限变化 | 真机矩阵、降级开关 | 核心路径回归 |
| Impeller/渲染 | 像素差异、Shader | Golden/截图对比 | UI/Raster 帧稳定 |
| 发布签名 | 页对齐/ABI/包体 | 校验 ELF、AAB/符号表 | 商店预检通过 |

```text
升级流水线
当前锁定版本
   ├── 看官方 release notes / 迁移清单
   ├── 新建升级分支（不混业务改动）
   ├── 更新 SDK/Dart/Gradle/AGP/JDK
   ├── pub outdated + analyze + unit/widget/Golden
   ├── Profile 真机矩阵（低端/新系统/16 KB 设备）
   └── 灰度发布 + 可回滚版本
```

```dart
class RuntimeCapabilities {
  const RuntimeCapabilities({required this.os, required this.apiLevel});
  final String os;
  final int apiLevel;

  bool get useImpellerByDefault {
    // 业务只做能力开关，不把具体版本判断散落到每个页面
    // 实际默认值请以当前 Flutter release notes 为准
    return os == 'android' && apiLevel >= 31;
  }
}

String renderPolicy(RuntimeCapabilities caps) {
  if (caps.useImpellerByDefault) return '使用现代渲染路径并监控 Shader Jank';
  return '保守渲染路径，保留 Profile 回退验证';
}

// 发布 CI 至少检查：
// flutter build appbundle --release --obfuscate --split-debug-info=build/symbols
// 对含 FFI 的原生库再执行 ELF/页对齐检查，不能只验证 Dart 单元测试
```

重点提醒：升级前先锁定当前可回滚构建；不要在周五把 SDK、Gradle、插件和业务功能一起升级。版本常量与平台差异应集中在能力层，UI 不应到处写 `if (isNewVersion)`。商店与设备验收要覆盖旧系统、新系统、16 KB 设备、权限拒绝和后台恢复，报告只写实测结论，不写“理论上支持”。

#### 2026 Flutter 3.x / Dart 3.x 演进核对法

- Flutter 与 Dart 持续按稳定渠道滚动发布，课程里的 Flutter 3.24/3.27/3.29 只是演进节点；2026 年新项目应使用 **Flutter 3.x 当前 stable** 与配套 **Dart 3.x**，具体最新小版本、Impeller 平台覆盖、Android 16/16 KB 页对齐和 iOS 构建要求以 flutter.dev 与 dart.dev 官方文档为准，不在正文写死无法核实的补丁号。
- Flutter 版本与 Dart SDK 约束必须匹配，升级 Flutter 后通常要一起检查 `pubspec.yaml` 的 SDK 范围、Gradle/AGP、Xcode 与原生插件。

- Dart 3.x 的空安全、Records、模式匹配、sealed 类与 Extension Types 可以简化建模，但不要把新语法用于需要兼容旧 SDK 的团队分支；Flutter 侧的 StatefulWidget、Riverpod/Bloc、Isolate、FFI 和平台通道 API 也会随版本调整。
- 迁移前执行 `flutter --version`、`flutter doctor -v`、`flutter pub outdated`、`flutter analyze` 与 `flutter test`，再在 Android/iOS/目标桌面端做 release 构建。
- Impeller 的启用状态和渲染差异按当前平台文档核对，不要只凭模拟器截图判断；若使用第三方插件，要验证它是否支持当前 Android 16、设备页大小与目标平台，不能把旧插件的未维护状态留给上架阶段再处理。
## 阶段五：精通——性能剖析、测试工程化、多环境发布与求职（第 33–40 课）

### 第 33 课 `【进阶精通】` DevTools 性能剖析：重建、帧耗时、内存与图片
#### 核心内容

**一句话：DevTools 性能剖析：重建、帧耗时、内存与图片。**

性能优化的第一步是测量，不是把 `setState` 改小或到处加 `const`。Flutter DevTools 的 Widget Rebuild Stats 能显示某次交互哪些 Widget 重建、重建次数与耗时；Performance 页面能区分 UI 与 Raster 帧耗时；

Memory 页面可观察堆增长、快照和泄漏对象。必须用 `--profile` 在真机测核心路径，Debug 模式的断言、慢速构建和未优化编译会制造假问题。

- 帧预算随刷新率变化，60Hz 约 16.7ms，120Hz 约 8.3ms，但真正的目标不是“偶尔一帧快”，而是交互期间持续稳定。 常见根因包括列表项全量重建、图片按原图解码、动画触发整棵树重绘、主线程解析大 JSON、同步平台通道和 shader/滤镜抖动。
- 内存问题要看对象引用链与图片缓存，不要只看一次 `usedMemory` 数字。

| 指标 | 看什么 | 常见根因 | 修复 |
| --- | --- | --- | --- |
| Widget rebuild | 谁被重建/次数 | 大页面 setState、闭包不稳定 | 拆分选择器、const、局部状态 |
| UI frame | build/layout/paint | 大 JSON、复杂布局 | Isolate、缓存、懒构建 |
| Raster frame | GPU/纹理/图层 | 滤镜、阴影、大图 | 降采样、RepaintBoundary |
| Memory | 堆增长/快照 | 订阅未取消、图片缓存 | 生命周期释放、容量上限 |
#### 核查与边界

| 图片 | 解码尺寸/缓存 | 原图 4K 缩成 80px | `cacheWidth/cacheHeight` |

```text
复现步骤：进入详情 → 滚动 10 秒 → 筛选 → 返回 → 重复 5 次
        │
Flutter DevTools（Profile 真机）
  ├── Performance：UI/Raster 帧时间线
  ├── Rebuild Stats：定位重建 Widget
  ├── Memory：前后快照对比 retainers
  └── Network：请求频率/大小/并发
        │
        ▼
只改一个变量 → 复测同一路径 → 记录前后 p50/p95 与掉帧
```

```dart
class CoverImage extends StatelessWidget {
  const CoverImage({super.key, required this.url});
  final String url;

  @override
  Widget build(BuildContext context) {
    final cache = PaintingBinding.instance.imageCache;
    return Image.network(
      url,
      fit: BoxFit.cover,
      // 让解码器在目标像素附近工作，别把 4000px 原图塞进 80px 卡片
      cacheWidth: 320,
      cacheHeight: 180,
      frameBuilder: (BuildContext context, Widget child, int? frame,
          bool synchronous) {
        // 首次加载显示稳定占位，避免布局跳动
        return AnimatedOpacity(
          opacity: frame == null ? 0 : 1,
          duration: const Duration(milliseconds: 180),
          child: child,
        );
      },
      errorBuilder: (_, Object error, StackTrace stack) =>
          const ColoredBox(color: Color(0xFFE2E8F0)),
    );
  }
}
```

重点提醒：先定义用户可感知路径和数字基线，再优化；不要在生产环境启用 Repaint Rainbow 或详细调试打印。每次只改一个变量并复测，优化后检查冷启动、长列表、切后台和低端机，防止把性能问题从 UI Thread 推到内存或 Raster Thread。
### 第 34 课 `【进阶精通】` 测试金字塔：mocktail、WidgetTester、Golden Test 与集成测试
#### 核心内容

**一句话：测试金字塔：mocktail、WidgetTester、Golden。**

单元测试验证纯逻辑和状态转换，速度快、定位准；Widget 测试用 `WidgetTester` 驱动界面、点击、输入和 `pump`，断言可见文本、路由和语义；`Golden Test` 比较渲染截图，能发现布局/颜色/字体回归，但对平台字体、渲染器和基准图维护很敏感；

`integration_test` 在模拟器或真机跑完整路径，用来验证真实插件、权限和导航集成。金字塔不是禁止端到端测试，而是把大量逻辑放在更快的层。

异步 Widget 测试要用 `await tester.pump()` 推进一帧，定时器用 `pumpAndSettle` 前确认没有无限动画；图片、网络和平台通道要使用 fake。`mocktail` 通过 `when`/`verify` 替代手写 mock，重点断言行为契约，不要把实现细节全写死。

Golden 基准要按平台/渲染器分组，升级 Impeller 或字体后显式更新并人工审查 diff。

| 测试层 | 工具 | 速度 | 覆盖内容 | 失败时 |
| --- | --- | --- | --- | --- |
| 单元 | `test` + `mocktail` | 最快 | 业务规则、Repository、状态 | 定位到函数/状态 |
| Widget | `WidgetTester` | 快 | 布局、交互、路由、语义 | 定位 Widget |
| `Golden Test` | golden matcher | 中 | 像素/主题回归 | 看图片 diff |
| 集成 | `integration_test` | 慢 | 真机插件/权限/全流程 | 看设备日志 |

```text
           少量真机端到端（登录→支付→推送）
                  ▲
            集成/插件回归
                  ▲
          Widget + Golden（页面契约）
                  ▲
     单元 + mocktail（最多、最快、定位最准）
────────────────────────────────────────
越往上越真实，也越慢、越容易受环境影响
```

```dart
testWidgets('提交空标题显示错误，输入后允许保存', (WidgetTester tester) async {
  String? saved;
  await tester.pumpWidget(
    MaterialApp(
      home: NoteForm(onSave: (String value) => saved = value),
    ),
  );

  // 初始点击保存，验证 validator 的可访问错误
  await tester.tap(find.text('保存'));
  await tester.pump();
  expect(find.text('标题不能为空'), findsOneWidget);

  await tester.enterText(find.byType(TextFormField), '周报');
  await tester.tap(find.text('保存'));
  await tester.pump();
  expect(saved, '周报');
});

// Golden 测试的核心：先固定主题/尺寸/字体，再比较像素
await expectLater(
  find.byType(MaterialApp),
  matchesGoldenFile('goldens/note_form.png'),
);

// mocktail：只模拟依赖边界，不伪造被测业务本身
class FakeNotes extends Mock implements NotesRepository {}

final repo = FakeNotes();
when(() => repo.load()).thenAnswer((_) async => <String>['A']);
```

重点提醒：测试里不要依赖 `Future.delayed` 的随眠时间，使用可控 fake clock 或 `pump`；截图基准不能跨平台无条件复用。集成测试要覆盖权限拒绝、离线、返回键和冷启动，不要只测“成功路径”。每个线上 bug 修复后补一条能在旧代码上失败、在新代码上通过的回归测试。
### 第 35 课 `【进阶精通】` Flavor、--dart-define 与 Melos Monorepo
#### 核心内容

**一句话：多环境配置应在构建时注入，而不是在源码里维护一堆 if (isProd)。**

多环境配置应在构建时注入，而不是在源码里维护一堆 `if (isProd)`。`Flavor` 可以区分 dev/staging/prod 的包名、应用名、签名、图标和原生资源；`--dart-define` 适合传递非秘密的构建参数或读取 `String.fromEnvironment`。

服务端密钥绝不能硬编码进 Dart、配置文件或命令行日志；真正秘密应由后端签发短期凭据或安全通道下发，移动端只能保存最小会话材料。

- 项目变大后，多个 package 共享设计系统、网络层和领域模型，`Melos` 可以管理 `Monorepo`：统一脚本、依赖版本、变更影响范围和发布流程。 Monorepo 不是把全部代码堆进一个目录，而是明确 package 边界、依赖方向、测试矩阵和版本策略。
- 每个包应只暴露必要 API，避免从子包深层路径随意导入内部实现。

| 配置方式 | 构建期/运行期 | 适合 | 风险 | 验收 |
| --- | --- | --- | --- | --- |
| `Flavor` | 构建期 + 原生资源 | 包名/签名/图标 | 原生配置漏一套 | 三环境安装可区分 |
| `--dart-define` | 编译期 | API 基址/开关 | 不能当秘密保险箱 | 日志不含秘密 |
| 远程配置 | 运行期 | 灰度开关/文案 | 默认值与缓存 | 离线可回落 |
| `Melos Monorepo` | 开发/CI | 多包统一治理 | 边界糊成单体 | `melos bootstrap/analyze/test` |

```text
Monorepo
├── apps/
│   ├── shop_app/        # Flavor：dev / staging / prod
│   └── admin_app/
├── packages/
│   ├── design_system/   # 只依赖 foundation
│   ├── core_network/    # 接口 + Dio 封装
│   └── feature_notes/   # 依赖 core_network + design_system
└── melos.yaml           # 统一 bootstrap / analyze / test / release

禁止：feature_notes 深层 import core_network/src/internal.dart
```

```dart
class AppConfig {
  const AppConfig({required this.apiBaseUrl, required this.enableMock});

  factory AppConfig.fromEnvironment() {
    // --dart-define 只放公开构建配置；密钥应由服务端短期签发
    const url = String.fromEnvironment(
      'API_BASE_URL',
      defaultValue: 'https://api-dev.example.invalid',
    );
    const mock = bool.fromEnvironment('ENABLE_MOCK');
    if (!url.startsWith('https://')) {
      throw StateError('API_BASE_URL 必须是 HTTPS');
    }
    return const AppConfig(apiBaseUrl: url, enableMock: mock);
  }

  final String apiBaseUrl;
  final bool enableMock;
}

// iOS/Android 的 Flavor 配置和 Dart 入口必须同一份 CI 参数驱动
const config = AppConfig.fromEnvironment();
```

重点提醒：不要把 `--dart-define` 当成密钥保险箱，APK/IPA 可被逆向；即使字符串被混淆也只是增加成本，不是保密。Flavor 的包名、Bundle ID、签名、推送证书和深链域名必须成套核对，防止测试包覆盖正式包或把消息推到错误环境。Monorepo 依赖环要在 CI 直接失败。
### 第 36 课 `【进阶精通】` 包体瘦身与安全：tree-shake、混淆与延迟组件
#### 核心内容

**一句话：包体瘦身与安全：tree-shake、混淆与延迟组件。**

包体优化先看构成：图片/字体、原生 SDK、ABI、未使用图标和调试符号。Flutter 发布构建会做 `tree-shake` 消除未使用 Dart/图标分支，但动态图标映射可能让优化失效或运行期缺图标；

`--obfuscate` 与 `--split-debug-info` 能增加逆向成本并把符号表分离保存，符号表必须加密归档、按版本保留，丢失后无法准确还原线上堆栈。

- `Deferred Components` 可以把部分 Dart 代码和资源拆成按需下载的延迟组件，适合体积很大的功能包；但它增加部署、下载、更新和失败降级复杂度，且平台支持/商店政策必须核对。
- 安全不能只靠混淆：证书固定、越狱/Root 检测、密钥安全存储和服务端鉴权要组合使用，任何客户端判断都可被绕过，不能把“防逆向”当作授权安全的唯一边界。

| 手段 | 收益 | 代价 | 验收 |
| --- | --- | --- | --- |
| `tree-shake` | 去未用代码/图标 | 动态引用可能误删 | `--analyze-size` 检查 |
| `--obfuscate` | 增加逆向成本 | 堆栈需符号表 | 归档并验证还原 |
| `--split-debug-info` | 包内不带符号 | 多版本管理 | 按 build ID 保存 |
| `Deferred Components` | 按需下载大模块 | 部署/降级复杂 | 弱网/取消/重试 |
#### 核查与边界

| 资源压缩 | 图片/字体更小 | 观感与字体覆盖风险 | 目标设备视觉回归 |

```text
发布产物
├── Dart AOT / Kernel ── tree-shake 未用分支
├── 图片/字体 ── WebP/SVG/裁剪 + 字体子集
├── 原生依赖 ── ABI 拆分 / 移除未用 SDK
├── symbols ── split-debug-info 到安全归档
└── optional modules ── Deferred Components（按需）
          │
          ▼
--analyze-size 对比 → 真机冷启动/下载/失败降级 → 商店检查
```

```dart
// 动态 IconData 可能阻止 tree-shake；尽量使用 const 图标或显式保留列表
const allowedIcons = <String, IconData>{
  'home': Icons.home_outlined,
  'settings': Icons.settings_outlined,
};

class DeferredFeature {
  const DeferredFeature(this.load);
  final Future<Widget> Function() load;
}

Future<void> loadOptionalModule() async {
  try {
    // 真实延迟组件加载路径以当前 Flutter 文档为准，必须处理离线/失败
    final module = await DeferredFeatureLoader.load('editor');
    debugPrint('模块就绪：${module.runtimeType}');
  } catch (error) {
    debugPrint('按需模块不可用，保留基础编辑降级：$error');
  }
}
```

重点提醒：混淆后必须用同一份符号表验证线上堆栈还原流程，不能只把符号文件丢进某个私有目录。体积优化要报告真实下载大小、安装大小和冷启动影响，不能只看 APK 文件变小。客户端安全措施只能提高攻击成本，真正的令牌吊销、权限判断和数据保护必须在服务端闭环。
### 第 37 课 `【进阶精通】` 线上监控、推送、Shorebird 与合规红线
#### 核心内容

**一句话：线上监控、推送、Shorebird 与合规红线。**

- 上线不是结束。 `Firebase` 的 `Crashlytics`、`Sentry` 或自建平台能收集崩溃、非致命错误、版本分布与面包屑；接入前要明确隐私同意、日志脱敏、采样与数据保留，绝不能把用户输入、Token、Cookie 或设备敏感标识直接发送。
- 错误应在边界统一映射，区分可恢复失败与崩溃，上报去重并附构建号/Flavor，才能定位到具体符号表。

- 推送要区分通知权限、设备令牌刷新、通道分组、前台/后台/终止态和点击深链，不能把推送当可靠消息队列。
- `Shorebird` 等代码推送/热更新方案能在部分场景快速修复 Dart 代码，但 Apple App Store、Google Play 与各地区法规对下载可执行代码、改变功能、审核和隐私有不同限制；必须逐条核对当前商店政策，不能把“技术可下发”说成“商店允许”。

| 能力 | 关注点 | 最小合规 | 失败策略 |
| --- | --- | --- | --- |
| Crashlytics / Sentry | 崩溃、版本、脱敏 | 同意后初始化 | 不阻塞启动 |
| 推送 | 权限、令牌、深链 | 场景触发、可关闭 | 离线重试/退订 |
| 远程日志 | 数据泄露 | PII 过滤和采样 | 本地环形缓冲 |
| Shorebird | 热更新边界 | 审核/商店政策核验 | 关闭开关/版本回退 |

```text
错误发生
  ├── 可恢复：映射业务错误 → 用户重试/离线
  └── 未捕获：本地采集 → 脱敏/采样 → 上报
                        │
                        版本号 + Flavor + build ID
                        │
                        ▼
                  符号表还原堆栈

热更新决策：
技术可用？──否──► 正常商店版本
     是
商店允许当前变更？──否──► 不发
     是 → 小范围灰度 → 监控 → 可回退
```

```dart
Future<void> bootstrapMonitoring() async {
  // 先尊重隐私同意，再初始化采集 SDK
  final consent = await ConsentStore.read();
  if (!consent.analytics) return;

  FlutterError.onError = (FlutterErrorDetails details) {
    // 由 Crashlytics/Sentry 适配器负责脱敏与上报
    ErrorReporter.recordFatal(details.exception, details.stack);
  };

  PlatformDispatcher.instance.onError = (Object error, StackTrace stack) {
    ErrorReporter.recordFatal(error, stack);
    return true;
  };
}

String safeEventName(String raw) {
  // 只保留白名单字符，禁止把邮箱/Token 拼进事件名
  return raw.replaceAll(RegExp(r'[^a-zA-Z0-9_]'), '_').substring(0, 32);
}
```

#### 核查与边界

重点提醒：监控 SDK 自身也可能崩溃或耗电，初始化应延迟、采样可配置、关闭时真正停止。推送点击要验证目标 URL/路由，避免恶意 payload 打开任意页面。Shorebird 等热更新需要产品、法务和商店账号负责人共同确认当前政策，课程只给风险边界，不给规避审核的操作建议。
### 第 38 课 `【进阶精通】` 双端签名打包、密钥冷备与商店提审
#### 核心内容

**一句话：双端签名打包、密钥冷备与商店提审。**

Android 发布包是 `.aab`（Google Play 常用）或 `.apk`（分发渠道/测试），iOS 是 `.ipa`。发布前要锁定版本号/构建号、Flavor、签名配置、依赖锁文件、图标与隐私清单；

签名密钥、Keystore 密码、Apple 证书和 Provisioning Profile 不能进入 Git、日志或公开制品。密钥建议放入受控密钥管理/硬件安全模块，至少离线加密备份并明确离职交接和轮换流程。

- iOS 的 Bundle ID、签名证书、Provisioning Profile、Capabilities 与 App Store Connect 记录必须一致；Android 要检查 applicationId、签名、minSdk/targetSdk、ABI、16 KB 原生库、权限和隐私数据安全表。

跨平台 UI 一致不等于商店规则一致，提审前应逐项核对截图、隐私政策、账号注销、测试账号、权限理由和内容政策。

站内可衔接 [《App 与 PC 软件上架》](../app-pc-store-publishing-course/App与PC软件上架发布全流程实战_GooglePlay_AppStore_华米OV_Win_macOS教程.html)。

| 平台 | 产物 | 核心身份 | 必查 | 失败代价 |
| --- | --- | --- | --- | --- |
| Android | `.aab` / `.apk` | applicationId + upload key | 签名、ABI、权限、16 KB | 无法更新/审核退回 |
| iOS | `.ipa` | Bundle ID + 证书/Profile | Capabilities、隐私、图标 | 无法签名/上架 |
| 通用 | 符号表 | build ID | 脱敏归档 | 线上堆栈不可读 |
#### 核查与边界

| 商店 | 元数据 | 版本/地区/测试账号 | 截图、隐私、注销 | 延审/下架 |

```text
提交前流水线
锁文件 + Flavor + 版本号
   ├── flutter analyze/test/integration
   ├── release 构建（AAB / IPA）
   ├── 密钥与配置校验（不进仓库/日志）
   ├── 符号表归档 + 版本映射
   ├── 真机冒烟：安装/升级/登录/支付/推送/注销
   └── 商店元数据与隐私检查 → 灰度发布

失败回滚：停止灰度 → 修正配置 → 新构建号提交（不覆盖历史制品）
```

```dart
class ReleaseInfo {
  const ReleaseInfo({required this.flavor, required this.buildNumber});
  final String flavor;
  final String buildNumber;

  String get channel => switch (flavor) {
        'prod' => 'production',
        'staging' => 'staging',
        _ => 'development',
      };

  void validate() {
    if (channel == 'production' && buildNumber.isEmpty) {
      // 发布前断言只做配置防呆，不把任何秘密写进日志
      throw StateError('生产构建必须带构建号');
    }
  }
}

void main() {
  // Flavor 与版本由 CI 传入；本地开发默认不是生产通道
  const build = String.fromEnvironment('BUILD_NUMBER', defaultValue: 'local');
  const isProd = bool.fromEnvironment('IS_PROD');
  const info = ReleaseInfo(flavor: isProd ? 'prod' : 'dev', buildNumber: build);
  info.validate();
  runApp(const AppRoot(releaseInfo: info));
}
```

重点提醒：签名密钥丢失通常意味着无法给旧应用发更新，必须提前做离线备份和权限隔离；不要用聊天工具传 keystore。构建号只能递增，灰度前保留可回退的前一版。提审失败先读具体 guideline/code，不要靠重复提交碰运气；所有商店政策以提交当日官方页面为准。
### 第 39 课 `【进阶精通】` 毕业通关实战：Offline-First 记账/待办 App
#### 核心内容

**一句话：毕业项目要验证“离线可用、状态一致、双主题、可测试、可发布”五件事。**

毕业项目要验证“离线可用、状态一致、双主题、可测试、可发布”五件事。

以待办/记账 App 为例：`Riverpod` 管会话与页面状态，`go_router` 管 Shell 底栏和详情深链，`Drift` 或 `sqflite` 管本地事务，`dio` 管同步与服务端错误，`Golden Test` 固定关键页面像素，`Flavor` 区分开发/预发/生产。

所有写操作先落本地事务，再入同步队列；网络失败不丢用户输入，冲突策略可解释。

- 验收不是看首页漂亮，而是逐条演练边界：飞行模式新增、重启恢复、重复点击不重复记账、401 并发刷新只执行一次、删除后撤销、切后台恢复、权限拒绝、长列表滚动、深浅主题。 同步采用请求 ID/幂等键与版本号，服务端去重；本地队列按时间/依赖顺序处理，失败要指数退避并可手动重试。
- 不要把业务数据直接塞进 UI Widget 的 State。

| 验收域 | 操作 | 预期 | 证据 |
| --- | --- | --- | --- |
| 离线 | 断网新增/编辑 | 本地成功、入队 | 重启仍在 |
| 同步 | 网络恢复 | 按幂等键上传 | 服务端无重复 |
| 鉴权 | Token 过期多请求 | 只刷新一次 | 401 重放成功 |
| 导航 | 深链进详情 | 登录后回原页 | 冷/热启动一致 |
| 双主题 | 切换系统/页面主题 | 对比清楚 | Golden 基准 |
| 质量 | analyze/test/Golden | CI 全绿 | 报告可追溯 |

```text
UI（ConsumerWidget）
   │ 读取 AsyncNotifier
   ▼
TodoNotifier
   ├── 写：本地事务 + 同步队列（幂等键）
   └── 读：本地流 → 页面自动更新
            │
            ▼
       Repository
        ├── Drift/sqflite
        └── Dio（取消/重试/Token Refresh）

同步状态：idle → syncing → synced / retryable_error / conflict
```

```dart
class TodoRepository {
  TodoRepository(this.db, this.api);
  final AppDatabase db;
  final TodoApi api;

  Stream<List<Todo>> watchTodos() => db.watchTodos();

  Future<void> add({required String title}) async {
    final id = const Uuid().v4();
    final todo = Todo(id: id, title: title, syncState: SyncState.pending);
    // 本地事务先提交，用户立刻看到结果
    await db.upsertTodo(todo);
    try {
      await api.upsert(todo, idempotencyKey: id);
      await db.markSynced(id);
    } catch (_) {
      // 网络失败不回滚本地，留在队列等待重试
      await db.markRetry(id);
    }
  }
}

class SyncScheduler {
  SyncScheduler(this.repo, this.connectivity);
  final TodoRepository repo;
  final Stream<bool> connectivity;

  StreamSubscription<bool>? _subscription;

  void start() {
    _subscription = connectivity.listen((bool online) {
      // 只在恢复在线时触发同步，具体重试由队列幂等保障
      if (online) repo.flushPending();
    });
  }

  Future<void> dispose() => _subscription?.cancel() ?? Future<void>.value();
}
```

#### 核查与边界

重点提醒：离线优先的难点是冲突与可解释，不是 SQLite 建表；每次写操作都要能回答“本地是否成功、服务端是否确认、失败后谁重试”。Golden 测试要固定主题、字体缩放和屏幕尺寸；不要把随机 ID/时间放进截图。完成验收清单后记录一条真实失败案例的恢复链路，才能证明架构不是演示品。
### 第 40 课 `【求职考证】` Flutter 高级工程师面试 12 连问
#### 核心内容

**一句话：Flutter 高级工程师面试 12 连问。**

- 高级面试不会只问 API，而会用“一个页面为什么卡、为什么状态错位、为什么首帧抖”追问底层因果。 回答结构应是：先给结论和适用前提，再解释机制，最后给测量与修复方案。 下面 12 个问题覆盖三棵树、Key、布局、Impeller、并发、路由、原生桥接和质量门禁，建议每题用 30 秒骨架回答，再准备可复现的项目证据。

| 编号 | 高频问题 | 回答主线 | 追问防坑 |
| --- | --- | --- | --- |
| 1 | Widget/Element/RenderObject 区别 | 配置/挂载/布局绘制 | Widget 重建不等于整树重绘 |
| 2 | `ValueKey` 为何能修错位 | canUpdate 身份匹配 | 只对同父级列表 |
| 3 | 约束口诀怎么用 | 父传约束、子回尺寸、父定位置 | 解释无界约束 |
| 4 | Expanded/Flexible 差异 | tight vs loose | ParentDataWidget 限制 |
| 5 | Riverpod/Bloc 如何选 | 所有权、测试、团队规范 | 不按热度吹嘘 |
| 6 | Impeller 如何减少卡顿 | 预编译 shader/GPU 管线 | UI/Raster 都能瓶颈 |
| 7 | Isolate 与 async 区别 | CPU vs 事件循环 | 消息复制/不能传 Context |
| 8 | MethodChannel 和 Pigeon | 通用通道/类型生成 | 线程与生命周期 |
| 9 | 如何做 Token Refresh | single-flight、重放一次 | 拦截器递归与登出 |
| 10 | Golden Test 何时失效 | 平台字体/渲染器差异 | 固定环境+人工审查 |
| 11 | 如何排查内存泄漏 | 快照/retainers/subscription | 图片缓存不是唯一 |
| 12 | 多环境发布如何防错 | Flavor+CI+密钥隔离 | 秘密不进 dart-define |

```text
高级面试的证据链
问题（为什么卡/错位/崩溃）
   ▼
机制（Widget/Element/RenderObject、线程、状态边界）
   ▼
证据（Profile 帧时间线、Rebuild Stats、快照、日志）
   ▼
取舍（性能/复杂度/兼容性/可测试性）
   ▼
落地（小改动 → 回归测试 → 灰度与回滚）
```

```text
面试问题回答模板（以“列表卡顿”为例）
       S：现象与指标（滚动 p95、UI/Raster 哪边超）
       T：目标与边界（60/120Hz、低端机）
       A：拆重建/大图/主线程计算/图层
       R：一次只改一个变量并对比
       E：补回归测试、Profile 证据与灰度

不能说：加个 const 就好了 / 我猜是屏幕太小
应该说：我在 Profile 真机看到哪一帧、哪个线程、什么证据
```

```dart
class InterviewAnswer<T> {
  const InterviewAnswer({
    required this.symptom,
    required this.mechanism,
    required this.measurement,
    required this.fix,
  });

  final String symptom;
  final String mechanism;
  final String measurement;
  final String fix;

  // 用数据说明答案，而不是堆术语
  String asStory() => [
        '现象：$symptom',
        '机制：$mechanism',
        '证据：$measurement',
        '落地：$fix',
      ].join('；');
}

const listJank = InterviewAnswer<String>(
  symptom: '滚动掉帧',
  mechanism: '大 build 与整页 setState 让 Element/RenderObject 更新扩散',
  measurement: 'Profile 真机显示 UI 帧超时，Rebuild Stats 指向整页列表',
  fix: '拆分状态选择器、stable ValueKey、懒构建与局部 RepaintBoundary',
);
```

#### 核查与边界

重点提醒：面试中遇到不确定的版本细节，明确说“以项目锁定版本和官方 release notes 为准”，比编造参数更可信。准备两段真实项目复盘：一次性能定位、一次跨端发布事故，说清楚你的证据、选择和回滚。能把机制讲给新人听懂，才是高级工程师的沟通能力。
#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：做一个离线账单页，点击后更新合计金额，正确处理 `StreamSubscription` 生命周期，并用 200% 大字验证不溢出。

**Lv1｜零基础最小版（Flutter 3.24+ / Dart 3.5+；本机无 Flutter SDK，未实机编译）**

1. **建目录与最低版本**：先安装官方 Flutter stable 与 Android SDK，执行 `flutter doctor` 确认无红叉。在任意空目录执行：
   - Windows PowerShell：`flutter create --org com.example --project-name bill_demo bill_demo; New-Item -ItemType Directory -Force bill_demo\lib\feature\bill\domain,bill_demo\lib\feature\bill\data,bill_demo\lib\feature\bill\ui`
   - macOS/Linux：`flutter create --org com.example --project-name bill_demo bill_demo && mkdir -p bill_demo/lib/feature/bill/{domain,data,ui}`
2. **写入完整代码**：把 `bill_demo/lib/main.dart` 整体替换为以下 61 行：

```dart
import 'dart:async';
import 'package:flutter/material.dart';

void main() => runApp(const BillApp());

class BillApp extends StatelessWidget {
  const BillApp({super.key});

  @override
  Widget build(BuildContext context) {
    return const MaterialApp(home: BillPage());
  }
}

class BillPage extends StatefulWidget {
  const BillPage({super.key});

  @override
  State<BillPage> createState() => _BillPageState();
}

class _BillPageState extends State<BillPage> {
  final StreamController<int> _ticks = StreamController<int>.broadcast();
  StreamSubscription<int>? _subscription;
  int _count = 0;

  @override
  void initState() {
    super.initState();
    _subscription = _ticks.stream.listen((value) {
      // 异步回调可能在页面卸载后到达，先检查 mounted 再触碰 State。
      if (!mounted) return;
      setState(() => _count = value);
    });
  }

  @override
  void dispose() {
    // 先取消监听再关闭流，防止异步回调在页面销毁后调用 setState。
    _subscription?.cancel();
    _ticks.close();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('离线账单')),
      body: Center(
        child: Text(
          '合计 ${_count * 12} 元',
          textScaler: const TextScaler.linear(2),
        ),
      ),
      floatingActionButton: FloatingActionButton(
        tooltip: '新增一笔 12 元账单',
        onPressed: () => _ticks.add(_count + 1),
        child: const Icon(Icons.add),
      ),
    );
  }
}
```

3. **运行命令与预期输出**：`cd bill_demo` 后依次执行 `flutter pub get`、`flutter analyze`、`flutter run -d emulator-5554`。预期分析输出 `No issues found!`，应用显示 `合计 0 元`；点击右下角加号后变为 `合计 12 元`，把系统字号调到 200% 仍不出现黄黑溢出条。
4. **真实报错与修法**：若快速返回后报 `setState() called after dispose()`，原因是 `StreamSubscription` 未取消，订阅回调晚于页面销毁到达；修法是一行在 `dispose()` 中先执行 `_subscription?.cancel();`，并保留回调中的 `if (!mounted) return;`。

**Lv2｜进阶升级（超时重试 + 幂等去重 + 大厂分层目录）**

目录树（≤72 列）：
```text
bill_demo/
├── lib/main.dart
├── lib/core/{router,theme,network}/
├── lib/feature/bill/
│   ├── domain/bill.dart
│   ├── data/bill_repository.dart
│   └── ui/{bill_page,bill_state}.dart
├── assets/fixtures/bills.json
└── test/golden/bill_page_golden_test.dart
```

在 `bill_repository.dart` 加入 30 行关键增量，覆盖 3 次尝试与按 id 幂等去重：
```dart
import 'dart:async';

class BillRepository {
  BillRepository(this._fetch);
  final Future<List<Map<String, dynamic>>> Function() _fetch;

  Future<List<Map<String, dynamic>>> load() async {
    for (var attempt = 0; attempt < 3; attempt++) {
      try {
        // 单次请求 2 秒超时，避免弱网把页面永远卡在加载态。
        final rows = await _fetch().timeout(const Duration(seconds: 2));
        return _dedup(rows);
      } on TimeoutException {
        if (attempt == 2) rethrow;
        await Future<void>.delayed(Duration(milliseconds: 200 << attempt));
      }
    }
    throw StateError('retry exhausted');
  }

  List<Map<String, dynamic>> _dedup(List<Map<String, dynamic>> rows) {
    // 同一账单 id 只保留最后一条，重试重复回包不会重复入账。
    final byId = <String, Map<String, dynamic>>{};
    for (final row in rows) {
      byId[row['id'] as String] = row;
    }
    return byId.values.toList()
      ..sort((a, b) => (b['updatedAt'] as int).compareTo(a['updatedAt'] as int));
  }
}
```
增量验收：弱网模拟器连续重试 20 次后订阅数回到基线，200% 字号不溢出，3 条 Golden 与单元契约全绿；本机无 Flutter/Dart 工具链，未执行。

**Lv3｜准上线加固**
- **配置与密钥**：API 地址与开关由 `--dart-define=API_BASE_URL=<BASE_URL>` 注入，仓库放 `.env.example` 与 `*.g.dart` 规范，源码不写真实 Token。
- **日志、追踪与健康**：用 `developer.log` 记录 `traceId/route/durationMs`，账单号与手机号脱敏；启动页检查本地 DB 与网络配置并显示健康状态。
- **稳定性**：请求 2 秒超时、指数退避共 3 次、按账单 id 幂等去重；`dispose()` 取消订阅与 StreamController，退出时落盘未提交表单。
- **安全与设备边界**：只连 HTTPS/TLS 且校验失败直接中止；相机或通知权限按需申请、拒绝不崩溃；只在自有设备与测试账号验收，不采集他人账单。
- **CI 与回滚**：CI 执行 `flutter analyze`、Golden、依赖许可证扫描和签名构建；版本号跟构建号同步，回滚保留上一版安装包与本地迁移兼容。
- **可测验收**：弱网重试 20 次无订阅泄漏；200% 大字零溢出；3 条 Golden 与单元测试全绿，录屏证据可复核。
- **简历句**：完成 Flutter 离线账单页，3 条 Golden 全绿，20 次弱网重试零泄漏，200% 字号零溢出。

## 附录

### 附录 A Flutter 选型、Dart 3 语法、三棵树与常用 CLI 一页速查表

| 主题 | 记住什么 | 出问题时先查 | 不要误用 |
| --- | --- | --- | --- |
| 自绘引擎 | Widget 配置经 Element 到 RenderObject/LayerTree | DevTools 帧时间线 | 把自绘当“无需平台适配” |
| Dart 3 类型 | `?` 可空、`final` 一次赋值、`const` 编译期 | analyzer/编译器 | 用 `!` 掩盖外部输入 |
| 三棵树 | Widget 不可变，Element 复用，Render 负责布局绘制 | Widget Rebuild Stats | 用大量 key 强行重建 |
| 布局 | Constraints go down. Sizes go up. Parent sets position. | 溢出报错与约束树 | 用固定像素猜所有屏幕 |
| 状态 | 先局部、再共享、再服务层 | 谁拥有/谁释放/谁测试 | 全局单例包打天下 |
| 并发 | I/O 可 async，CPU 密集放 Isolate | UI 线程与 CPU profile | 每个小函数都 spawn Isolate |
| 性能 | Profile 真机、UI/Raster 分开看 | 60/120Hz 预算 | 用 Debug 帧率判断 |
| 发布 | Flavor、锁版本、符号表、密钥隔离 | CI 制品与商店预检 | 把秘密写进 Dart/日志 |

```text
Dart 3 类型速记
String     非空
String?    可空
late T     延后初始化（访问前必须赋值）
final T    运行时只赋值一次
const T    编译期常量
sealed      封闭类型族，switch 可穷尽
extension type  静态语义包装，仍需运行时校验
```


```powershell
flutter --version
flutter doctor -v
flutter pub get
flutter analyze
flutter test
flutter test integration_test
flutter run --profile -d <device>
flutter build appbundle --release --obfuscate --split-debug-info=build/symbols
flutter build ipa --release --obfuscate --split-debug-info=build/symbols
flutter pub run build_runner build --delete-conflicting-outputs
```


### 附录 B 12 道折叠自测问答（零基础到 Impeller、并发、测试与发布）

<details>
<summary>Q1：StatelessWidget 和 StatefulWidget 的本质区别是什么？</summary>

- Widget 都是不可变配置。 StatelessWidget 没有对应的可变 State；StatefulWidget 通过 createState 创建 State，状态变化用 setState 标记 Element 重建。 生命周期资源在 State 中创建和释放，异步上下文要用 mounted 保护。

</details>

<details>
<summary>Q2：为什么 ValueKey 能避免列表状态错位？</summary>

- Element 更新时用 runtimeType + key 判断 canUpdate。 没有 key 时同类型 Widget 会按位置复用，State 留在插槽；ValueKey 用稳定业务 ID 匹配旧 Element，从而把 State 随业务项移动。 GlobalKey 成本更高，不应作为普通列表默认方案。

</details>

<details>
<summary>Q3：什么是“约束向下、尺寸向上、父级定位置”？</summary>

父级通过 BoxConstraints 限制子级可用范围，子级选出自己的 Size 并回报，父级再决定偏移。无界约束会让 ListView 等需要有限尺寸的组件报错；RenderFlex overflow 是主轴子项总尺寸超过可用空间。

</details>

<details>
<summary>Q4：Expanded 和 Flexible 的区别？</summary>

两者都是 Flex 子项，按 flex 分配剩余空间。Expanded 使用 tight 约束强制填满分配空间，Flexible 默认 loose 允许子项更小。它们不能在非 Flex 父级直接使用，ParentDataWidget 会报错。

</details>

<details>
<summary>Q5：Event Loop、Microtask 与 Isolate 如何区分？</summary>

每个 Isolate 有自己的事件循环和堆。同步栈结束后先清空微任务，再处理事件队列；Future/Stream 是异步结果抽象，不会自动把 CPU 计算移走。重 CPU 工作要放 Isolate，并通过消息传递数据。

</details>

<details>
<summary>Q6：为什么 async 请求在 build 里发会出问题？</summary>

build 可以在主题变化、键盘、父级刷新、动画等时机多次执行。请求放在 build 会重复发送并可能在旧请求返回后覆盖新状态。请求应由状态层触发并缓存，响应写入前检查 mounted/页面版本，退出时取消。

</details>

<details>
<summary>Q7：Riverpod/Bloc 应该怎样选？</summary>

先看状态所有权、跨页面共享、自动释放、测试和团队规范。Riverpod 依赖图组合和覆盖方便，Bloc/Cubit 状态变迁更显式；局部表单用 setState 完全合理。选型不是越重越好，关键是统一边界和错误模型。

</details>

<details>
<summary>Q8：Token Refresh 为什么需要单飞锁？</summary>

多个并发 401 若各自刷新，会让旋转刷新令牌互相失效并制造请求风暴。用共享 Future，只允许一个刷新任务，其他请求等待后重放一次；刷新失败清会话并跳登录，刷新请求本身绕开同一拦截器避免递归。

</details>

<details>
<summary>Q9：Impeller、UI Thread、Raster Thread 是什么关系？</summary>

UI Thread 执行 Dart/框架构建并生成 LayerTree，Raster Thread 把图层转成 GPU 工作。Impeller 是渲染后端，通过预编译着色器与更稳定管线减少 Shader Jank；它不是性能魔法，模糊、阴影、纹理上传仍可能让 Raster 超时。

</details>

<details>
<summary>Q10：PlatformView 和 Texture 怎么选？</summary>

需要完整原生控件和交互时用 PlatformView（AndroidView/UiKitView）；只需要高频画面并愿意在 Flutter 叠加控件时用 Texture。两者都要处理原生生命周期、手势、线程和释放，普通 UI 不应滥用。

</details>

<details>
<summary>Q11：Golden Test 为什么在不同机器上会失败？</summary>

字体栅格化、平台抗锯齿、Impeller/Skia、设备像素比和本地化字体都会改变像素。应固定主题、字体、尺寸和渲染环境，按平台保存基准，升级引擎时人工审查 diff，不能无条件把差异当成 bug。

</details>

<details>
<summary>Q12：Flavor、--dart-define 和密钥如何管理？</summary>

Flavor 管理构建变体的原生身份与资源，--dart-define 管理公开构建参数；两者都不适合保存秘密，因为产物可被逆向。密钥留在服务端/受控 CI 密钥系统，移动端只保存最小会话材料，并记录构建号与符号表。

</details>

### 附录 C 可直接运行的核心代码模板（Dart 3 + Flutter）

#### C-1 Isolate.run 处理大 JSON

```dart
import 'dart:convert';
import 'dart:isolate';

Future<int> countRecords(String rawJson) {
  // 闭包只捕获可发送的字符串；不要捕获 State/BuildContext
  return Isolate.run<int>(() {
    final rows = jsonDecode(rawJson) as List<dynamic>;
    // 在工作 Isolate 完成重解析，主 UI 只接收整数结果
    return rows.whereType<Map<String, dynamic>>().length;
  });
}

Future<void> loadLargePayload(String rawJson) async {
  try {
    final count = await countRecords(rawJson);
    // 结果回到主 Isolate 后再更新页面状态
    print('记录数：$count');
  } catch (error, stack) {
    print('解析失败：$error');
    print(stack);
  }
}
```


#### C-2 CustomPainter 绘制进度环

```dart
import 'dart:math' as math;
import 'package:flutter/material.dart';

class ProgressPainter extends CustomPainter {
  const ProgressPainter({required this.progress, required this.color});
  final double progress;
  final Color color;

  @override
  void paint(Canvas canvas, Size size) {
    final rect = Offset.zero & size;
    final base = Paint()
      ..color = color.withValues(alpha: 0.18)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 10;
    final active = Paint()
      ..color = color
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round
      ..strokeWidth = 10;
    // 从顶部开始，progress 必须先夹到 0..1
    canvas.drawArc(rect.deflate(6), -math.pi / 2, math.pi * 2, false, base);
    canvas.drawArc(
      rect.deflate(6),
      -math.pi / 2,
      math.pi * 2 * progress.clamp(0, 1),
      false,
      active,
    );
  }

  @override
  bool shouldRepaint(covariant ProgressPainter old) =>
      old.progress != progress || old.color != color;
}

class ProgressRing extends StatelessWidget {
  const ProgressRing({super.key, required this.progress});
  final double progress;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      label: '进度 ${(progress * 100).round()}%',
      child: CustomPaint(
        size: const Size.square(120),
        painter: ProgressPainter(
          progress: progress,
          color: Theme.of(context).colorScheme.primary,
        ),
      ),
    );
  }
}
```


#### C-3 Dio Token Refresh 单飞模板

```dart
import 'package:dio/dio.dart';

class Session {
  String? accessToken;
  Future<String>? _refreshing;

  Future<String> refreshOnce(Dio authDio) {
    // 所有并发 401 共享同一个刷新 Future
    return _refreshing ??= _doRefresh(authDio).whenComplete(() {
      _refreshing = null;
    });
  }

  Future<String> _doRefresh(Dio authDio) async {
    final response = await authDio.post<Map<String, dynamic>>(
      '/auth/refresh',
      options: Options(extra: <String, dynamic>{'skipAuth': true}),
    );
    final token = response.data?['accessToken'] as String?;
    if (token == null || token.isEmpty) {
      throw StateError('刷新响应缺少 accessToken');
    }
    accessToken = token;
    return token;
  }
}

class AuthInterceptor extends Interceptor {
  AuthInterceptor(this.session, this.authDio, this.apiDio);
  final Session session;
  final Dio authDio;
  final Dio apiDio;

  @override
  void onError(DioException err, ErrorInterceptorHandler handler) async {
    final status = err.response?.statusCode;
    final retried = err.requestOptions.extra['retried'] == true;
    if (status != 401 || retried) {
      handler.next(err);
      return;
    }
    try {
      final token = await session.refreshOnce(authDio);
      final options = err.requestOptions
        ..headers['Authorization'] = 'Bearer $token'
        ..extra['retried'] = true;
      final response = await apiDio.fetch<dynamic>(options);
      handler.resolve(response);
    } catch (_) {
      handler.next(err);
    }
  }
}
```


## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

第一条是“把生命周期当账本”：谁创建 controller、StreamSubscription、定时器、原生播放器和数据库，就在同一层写出 dispose/close，并在页面离开、热重启、后台恢复三种场景复查。

第二条是“状态只允许一个写入口”：UI 事件调用 Notifier/ViewModel 方法，Repository 决定本地与远端顺序，Widget 只读状态，禁止回调里到处直接改共享对象。

第三条是“性能结论必须带证据”：保存设备型号、构建模式、滚动路径和修改前后帧数据，不拿 Debug 截图上的一句“感觉快了”交差。

### 二、新人最常「交学费」常见问题与排查顺序

- 最常见的翻车是 `await` 后直接用 `BuildContext` 弹 SnackBar，导致页面已卸载；标准救火是先写 `if (!context.mounted) return;`，再检查异步请求是否必须保留结果。
- 第二类是列表换序后输入框串行，排查顺序是确认业务 ID、加 `ValueKey`、移除随机 `UniqueKey`、回归滚动与焦点。

第三类是升级 Flutter 后相机/地图白屏或掉帧，先固定 SDK 与插件版本，复现到最小工程，记录 UI/Raster 时间线和平台日志，再决定回退还是升级插件，绝不在主分支盲改。

### 三、随身工具箱与老手组合口诀

工具箱必备清单：

- **环境与质量**：`flutter doctor -v`、`flutter analyze`、`flutter pub outdated`
- **测试与回归**：`flutter test --coverage`、`flutter test integration_test`
- **性能与发布**：DevTools（Rebuild Stats / Performance / Memory）、`--analyze-size`、符号表归档脚本与双端真机矩阵

口诀是：“先约束、后样式；先本地、后同步；先身份、后 key；先测量、后优化；先灰度、后全量。”每条口诀都要能落成一条验收命令或一个可复现案例，不是贴在墙上的装饰。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`WebSocket`** | WebSocket | 一次握手后双方随时互相发消息的双向长连接 |
| **`JDK`** | Java Development Kit | Java 开发工具包（含编译器和运行时） |
| **`Wasm`** | WebAssembly | 浏览器里接近原生速度运行的二进制代码格式 |
| **`PATH`** | 环境变量 PATH | 系统查找可执行命令的目录清单；报“找不到命令”常因没加进它 |
| **`JVM`** | Java Virtual Machine | Java 虚拟机：把字节码翻译给不同系统运行 |
| **`ELF`** | Executable and Linkable Format | Linux / Android 可执行程序与 `.so` 动态库格式 |
| **`APK`** | Android Package | Android 应用安装包（`.apk`） |
| **`JNI`** | Java Native Interface | 让 Java/Kotlin 与 C/C++ 原生库互相调用的桥梁 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`DPI`** | Dots Per Inch | 鼠标灵敏度，或印刷/图像每英寸点数 |
| **`CLI`** | Command Line Interface | 命令行界面：在黑框/终端里敲指令操作电脑或工具 |

## 专题精修：Flutter / Dart的关键判据与可复现验收

### 现行基线

- 以当前 Flutter stable 与 Dart 稳定版官方兼容矩阵为准；Dart 使用空安全与当前 lints，路由/状态/平台通道按项目固定版本。Flutter 升级前查看 breaking changes 与平台最低版本。

### 版本与高风险纠偏

- Widget 是不可变配置，不是长期可变对象；状态在 State/ViewModel/状态管理中维护。
- setState 只应触发当前 State 重建；跨页面/全局状态不要滥用 setState 或把一切塞进顶层。
- Hot Reload 保留 State，不保证重新执行 main/initState；初始化逻辑变更要用 Hot Restart 验证。
- 平台通道参数必须可序列化并处理平台异常，不能在 Dart 中假设原生调用永远成功。

### 易混概念对照

| 易混概念 A | 易混概念 B | 核心区别 | 实战取舍 |
| :--- | :--- | :--- | :--- |
| Widget | Element | Widget 是短期不可变配置 | Element 是树中持久挂载对象，负责复用与生命周期。 |
| Element | RenderObject | Element 连接配置与渲染 | RenderObject 真正计算布局、绘制和命中测试。 |
| setState | Hot Reload | setState 触发运行时重建 | Hot Reload 向运行进程注入代码并通常保留状态。 |
| Future | Stream | Future 表示一次异步结果 | Stream 表示多次事件序列，取消和背压边界要分别处理。 |
| Platform Channel | 纯 Dart API | 纯 Dart 跨平台一致 | 平台通道调用原生能力，必须处理序列化、线程、权限与异常。 |

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| Dart | Dart Language | Flutter 使用的编程语言 |
| Widget | Flutter Widget | 不可变的界面配置描述 |
| Element | Element Tree | Widget 与渲染对象之间的挂载节点 |
| RenderObject | Render Object | 负责布局、绘制与命中的渲染对象 |
| BuildContext | Build Context | 元素树中的位置与依赖上下文 |
| Hot Reload | Hot Reload | 保留状态快速注入代码变更的开发模式 |

### 最小验证命令

```bash
flutter --version
# 预期：输出 Flutter stable 与 Dart 版本
flutter doctor -v
# 预期：列出 Android/iOS/桌面工具链与异常项
flutter pub get
# 预期：依赖解析成功并生成锁文件
flutter test
# 预期：测试全部通过
flutter build apk --debug
# 预期：生成 debug APK（需平台工具链）
```

### 操作顺序与通过证据

1. **检查 Flutter 工具链**：运行 `flutter doctor -v`，按提示修复 Android SDK/JDK/Xcode/桌面编译器；只装官方工具。 通过证据：Flutter stable/Dart 版本明确，目标平台 doctor 无阻断问题。
2. **验证三棵树**：建立 StatefulWidget，在 build 打印或使用 DevTools Widget Inspector；点击按钮 setState 观察 Widget/Element/RenderObject 变化。 通过证据：配置树重建但可复用的 Element/State 保持，界面状态正确。
3. **验证异步与平台通道**：创建 Future/Stream 小样例并接 MethodChannel；模拟平台异常与取消/销毁。 通过证据：`flutter test` 通过，页面销毁后不再 setState 或泄漏订阅。
4. **构建回归**：运行 `flutter analyze`、`flutter test` 和目标平台 debug/release 构建；记录版本与产物。 通过证据：静态检查/测试通过，产物可启动且权限与资源正确。

### 工具链选择

| 工具链 | 验证动作 | 通过证据 |
| :--- | :--- | :--- |
| Flutter SDK (stable) | `flutter --version` | 输出 stable 与 Dart 版本 |
| Android 工具链 | `flutter doctor -v` | Android toolchain 正常，**JDK 与 Gradle 兼容** |
| VS Code / Android Studio Flutter | Flutter 扩展与 Device 列表 | 可运行到模拟器/自有设备 |
| DevTools | flutter run 后打开 Widget Inspector/Memory | 能观察三棵树和重建/内存 |

### 结构、内存与执行链图解

#### Dart 到 Flutter 启动

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Dart 到 Flutter 启动                                                           │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] main() 与 runApp                                                        │
│                                       ▼                                        │
│ [处理] Widget 配置树                                                           │
│                                       ▼                                        │
│ [处理] Element 挂载                                                            │
│                                       ▼                                        │
│ [输出] RenderObject 布局绘制                                                   │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Widget 配置树

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Widget 配置树                                                                  │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] MaterialApp/Root Widget                                                 │
│                                       ▼                                        │
│ [处理] 页面与布局 Widget                                                       │
│                                       ▼                                        │
│ [处理] 有状态 StatefulWidget                                                   │
│                                       ▼                                        │
│ [输出] 不可变配置参与 rebuild                                                  │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Element 生命周期树

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Element 生命周期树                                                             │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Element 挂载父节点                                                      │
│                                       ▼                                        │
│ [处理] updateChild/didUpdateWidget                                             │
│                                       ▼                                        │
│ [处理] 复用或替换子树                                                          │
│                                       ▼                                        │
│ [输出] 卸载时释放 State/监听                                                   │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### RenderObject 管线

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ RenderObject 管线                                                              │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] constraints 传入                                                        │
│                                       ▼                                        │
│ [处理] performLayout 计算尺寸                                                  │
│                                       ▼                                        │
│ [处理] paint 生成 layer/指令                                                   │
│                                       ▼                                        │
│ [输出] hitTest 处理触控                                                        │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### setState 到重绘

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ setState 到重绘                                                                │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 事件修改 State                                                          │
│                                       ▼                                        │
│ [处理] setState 标记 dirty                                                     │
│                                       ▼                                        │
│ [处理] 下一帧 rebuild Widget                                                   │
│                                       ▼                                        │
│ [输出] Element/RenderObject 按需更新                                           │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Dart 事件循环

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Dart 事件循环                                                                  │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] main isolate 启动                                                       │
│                                       ▼                                        │
│ [处理] microtask 先执行                                                        │
│                                       ▼                                        │
│ [处理] event queue 处理 I/O/定时                                               │
│                                       ▼                                        │
│ [输出] Future/Stream 回调继续                                                  │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Platform Channel

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Platform Channel                                                               │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Dart MethodChannel 编码                                                 │
│                                       ▼                                        │
│ [处理] 平台线程处理 MethodCall                                                 │
│                                       ▼                                        │
│ [处理] 返回/异常编码回 Dart                                                    │
│                                       ▼                                        │
│ [输出] 资源与线程边界清理                                                      │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 发布构建

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 发布构建                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] flutter pub get 锁依赖                                                  │
│                                       ▼                                        │
│ [处理] 资源与 AOT 编译                                                         │
│                                       ▼                                        │
│ [处理] 各平台签名与混淆                                                        │
│                                       ▼                                        │
│ [输出] 包体/崩溃/权限回归                                                      │
└────────────────────────────────────────────────────────────────────────────────┘
```

### 可运行案例：Widget/Element/RenderObject 最小三树案例

```text
class CounterPage extends StatefulWidget {
  const CounterPage({super.key});
  @override
  State<CounterPage> createState() => _CounterPageState();
}

class _CounterPageState extends State<CounterPage> {
  int count = 0;
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Center(
        child: TextButton(
          onPressed: () => setState(() => count++),
          child: Text('count = $count'),
        ),
      ),
    );
  }
}
```

**预期结果**：页面显示 count = 0；点击后 State 保留并触发 build，Widget 配置树更新，Element 复用 State，RenderObject 重新布局绘制。Widget Inspector 可观察对应树。

### 真实报错与修复

- **setState() called after dispose()**：检查异步回调与 StreamSubscription；在 dispose 取消，或改为更上层 Controller 持有状态。
- **A RenderFlex overflowed by ... pixels**：检查无界约束、Expanded/Flexible、SingleChildScrollView/ListView 与文本缩放；不要只缩小固定尺寸。
- **MissingPluginException**：重新执行平台构建并核对插件注册、目标平台实现和版本；Hot Reload 不会注册新原生插件。
- **type 'Null' is not a subtype of type ...**：启用 Dart 空安全并为平台通道/Mock 数据做运行时校验，不要用 ! 猜值。

### 老工程师的边界提醒

- Widget 配置树不是 Element 树也不是 RenderObject 树；三棵树分别解决“配置、挂载、布局绘制”。
- StatefulWidget 的 State 在 Element 生命周期内复用；Keys 用于同层子树身份识别，不是万能性能开关。
- Future/Stream 的生命周期由页面/Controller 管理；dispose 必须取消订阅，避免迟来回调。
- 平台通道的参数/返回只使用可序列化类型，原生线程与主线程边界按插件文档处理。

> [!WARNING]
> **安全与合规边界**：只从 Flutter/Dart 与各平台官方渠道安装 SDK，不用第三方镜像或来源不明驱动。API Key 与用户隐私不得放进客户端明文；平台权限最小化。逆向或抓包仅限自有/明确授权目标。
