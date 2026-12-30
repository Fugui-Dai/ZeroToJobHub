# C# 与 .NET 零基础到求职完整教程（Win / macOS / Linux 三端）

现代 **.NET（跨平台版）** 支持 **Windows、macOS、Linux** 三大操作系统，广泛用于 **企业 Web API、云原生微服务、工业上位机、桌面应用与 Unity 3D 游戏开发**。老资料中常见“C# 只能跑在 Windows”的说法仅适用于已停止新特性演进的 `.NET Framework 4.x`；新项目应统一采用现代跨平台 `.NET`（具体 LTS 支持周期以微软官网最新文档为准）。

> **与项目内已有课程的分工衔接**：学完本课掌握 C# 核心语法、OOP、LINQ 与异步后，可直接衔接 **[Unity 3D 游戏开发（52 课）](../unity-3d-course/Unity3D_零基础到求职完整教程.html)** 或 **[MySQL](../mysql-zero-to-job/MySQL零基础到精通完整教程.html) / [PostgreSQL](../postgresql-course/postgresql_complete_course.html)** 推进全栈与游戏求职。

## 地基准备：工程目录、工具链与核心术语表

### 典型 .NET Web API 解决方案目录树

```text
TaskLedger/
├── TaskLedger.sln                  # 解决方案总索引（或新式 .slnx）
├── .gitignore                      # 必须忽略 bin/、obj/、*.user、appsettings.Local.json
├── global.json                     # 可选：锁定团队统一 SDK 大版本
├── Dockerfile                      # 多阶段构建 Linux 容器镜像
├── src/TaskLedger.Api/
│   ├── TaskLedger.Api.csproj       # 目标框架与 NuGet 依赖清单
│   ├── Program.cs                  # 应用入口、DI 注册、中间件管道与路由
│   ├── appsettings.json            # 非敏感默认配置（密码/Key 严禁写入）
│   ├── Endpoints/                  # Minimal API 路由模块
│   ├── Models/                     # record DTO 与 EF Core 实体
│   └── Data/AppDbContext.cs        # EF Core 数据库上下文
└── tests/TaskLedger.Tests/
    ├── TaskLedger.Tests.csproj     # xUnit 测试项目
    └── DiscountServiceTests.cs     # 单元测试用例
```

### 主流 IDE 与跨平台工具

| 工具 | 适用平台与场景 | 推荐用法 |
| --- | --- | --- |
| **Visual Studio Community** | Windows（桌面 WPF / 企业后端 / Unity 首选） | 使用内置性能探查器与图形化调试器 |
| **JetBrains Rider** | Windows / macOS / Linux（全平台强重构与 Unity 支持） | 内存快照、LINQ 调试与 EF Core 插件完善 |
| **VS Code + C# Dev Kit** | 三端轻量开发、容器与远程 SSH 开发 | 配合集成终端运行 `dotnet` 命令，勿用系统记事本写代码 |
| **`dotnet-counters` / `dotnet-trace` / `dotnet-dump`** | 生产环境跨平台诊断三件套 | 监控 GC 频率、线程池饥饿、分配热点与死锁快照 |

### 核心术语对照表

| 术语 | 大白话定义 | 对应其他生态概念 |
| --- | --- | --- |
| **C#** | 强类型面向对象与函数式混合编程语言 | Java / Kotlin / TypeScript |
| **.NET SDK** | 编译、打包、测试、运行的工具包（含 `dotnet` CLI） | JDK + Maven/Gradle |
| **CLR（公共语言运行时）** | 执行中间语言（IL）、做 JIT 编译与垃圾回收（GC）的引擎 | JVM |
| **NuGet** | .NET 官方开源包管理仓库 | Maven Central / npm / PyPI |
| **`.csproj` / `.sln`** | 单个项目配置 XML / 多项目总目录夹 | `pom.xml` / 多模块聚合工程 |
| **DTO（`record`）** | 仅用于接口传参/返回的数据承载对象 | Java `record` / Pydantic |

---

## 阶段一：三端环境与第一行 C#（第 1–5 课）

### 第 1 课：C#、.NET、CLR 与 NuGet 到底是什么？`【零基础必修】`

```text
源代码 (.cs) ──► Roslyn 编译器 ──► 程序集 (.dll, 内含中间语言 IL)
                                            │
                                            ▼
                         CLR 运行时 (JIT 即时编译 + GC 自动内存回收)
                                            │
                                            ▼
                             Windows / macOS / Linux 机器指令
```

- **分工关系**：C# 是编写业务逻辑的语言；.NET SDK 提供编译器、基础类库（BCL）与 `dotnet` 命令；CLR 负责跨平台运行、类型安全校验与垃圾回收；NuGet 负责分发第三方库。
- **版本选型提示**：老教材中的 `.NET Framework 4.x` 仅限 Windows；新项目统一选择现代跨平台 **.NET 8 / .NET 10 等官方 LTS 版本**（具体生命周期以 `dot.net` 官网为准）。

**实操**：对照上方流程图，用一句话复述“C# 源码”“IL 中间语言”和“CLR”各自的职责。

### 第 2 课：Windows / macOS / Linux 三端安装 .NET 与 IDE 选择 `【零基础必修】`

- **Windows**：PowerShell 运行 `winget install Microsoft.DotNet.SDK.8`（或从 `dot.net` 下载安装器）。推荐 Visual Studio Community 或 VS Code + C# Dev Kit。
- **macOS**：`brew install --cask dotnet-sdk`；Apple Silicon 芯片注意选择 **Arm64** 构建。推荐 JetBrains Rider 或 VS Code + C# Dev Kit。
- **Linux（Ubuntu/Debian）**：`sudo apt-get update && sudo apt-get install -y dotnet-sdk-8.0`（或使用微软官方 `dotnet-install.sh`）。
- **验证**：重开终端执行 `dotnet --info`，确认 `SDKs installed` 列表包含目标版本。

<!-- WIDGET:dotnet_cli_gen -->

- **三端路径陷阱**：Linux/macOS 文件名严格区分大小写（`User.cs` ≠ `user.cs`），路径分隔符为 `/`。拼接文件路径统一使用 `Path.Combine("data", "items.json")`，避免硬编码反斜杠 `\`。

**实操**：使用上方生成器切换你的操作系统，创建并运行 `HelloApp`。

### 第 3 课：看懂 `.sln` / `.csproj` 与 `dotnet run` 生命周期 `【零基础必修】`

```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net8.0</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>
  </PropertyGroup>
</Project>
```

| 高频命令 | 作用 | 常用参数 |
| --- | --- | --- |
| `dotnet restore` | 根据 `.csproj` 拉取 NuGet 依赖包 | `--locked-mode`（CI 锁定版本） |
| `dotnet build` | 编译生成 `bin/` 与 `obj/` 产物 | `-c Release`（发布优化编译） |
| `dotnet run` | 自动构建并启动入口项目 | `--project src/App` |
| `dotnet watch run` | 文件改动后自动热重载重启（开发调试） | `--no-hot-reload` |
| `dotnet test` | 运行解决方案内所有单元测试项目 | `--no-build` |

- **Git 卫生**：初始化仓库即执行 `dotnet new gitignore`，确保 `bin/` 和 `obj/` 编译产物不进入版本控制。

**实操**：打开新建项目的 `.csproj` 文件，核验 `<TargetFramework>` 与 `<Nullable>` 是否已启用。

### 第 4 课：变量、强类型、`var`、值类型与引用类型 `【零基础必修】`

C# 是**静态强类型**语言。`var` 只是编译期类型推断（编译后类型固定不变，不同于 JS 动态变量）。

| 分类 | 常见类型 | 赋值/传参语义 | 适用场景 |
| --- | --- | --- | --- |
| **值类型** | `int`、`long`、`double`、`decimal`、`bool`、`struct` | 拷贝完整数值副本（改副本不影响原变量） | 数值、日期、轻量不可变坐标 |
| **引用类型** | `class`、`record`、`List<T>`、`Dictionary<K,V>`、`string` | 拷贝对象引用地址（注：`string` 本身不可变） | 业务实体、集合、服务对象 |

- **金额精度红线**：严禁用 `float`/`double` 表示金额或税率；二进制浮点会产生 `0.1 + 0.2 == 0.30000000000000004` 误差。货币与财务计算必须使用十进制 **`decimal`**（字面量带 `m` 后缀：`0.1m + 0.2m == 0.3m`）。

```csharp
string name = "林工";
decimal price = 19.90m;
int count = 3;
decimal total = price * count;
Console.WriteLine($"用户 {name}，合计 {total:F2} 元");
```

**实操**：在控制台分别打印 `0.1 + 0.2` 与 `0.1m + 0.2m` 对比二进制浮点与十进制精度的差异。

### 第 5 课：流程控制、数组与方法签名 `【零基础必修】`

掌握 `if/else`、模式匹配 `switch` 表达式、`for/foreach/while`，以及 `ref`/`out` 参数修饰符。

```csharp
// 现代 switch 表达式
string grade = score switch {
    >= 90 => "优秀",
    >= 60 => "及格",
    >= 0  => "待补考",
    _     => "分数非法"
};

// 安全解析外部输入（严禁直接 int.Parse 导致异常崩溃）
Console.Write("请输入数量：");
if (int.TryParse(Console.ReadLine(), out int qty) && qty > 0) {
    Console.WriteLine($"有效数量：{qty}");
} else {
    Console.WriteLine("输入无效，请输入正整数。");
}
```

- **典型错误 vs 正确做法**：

| 典型错误 | 正确做法 |
| --- | --- |
| 直接对用户输入调用 `int.Parse(raw)` | 统一使用 `int.TryParse` / `decimal.TryParse` 并校验业务范围 |
| 使用 `foreach` 遍历 `List<T>` 时直接删除元素 | 改用倒序 `for` 循环、`RemoveAll()` 或新建筛选结果集合 |

**实操**：编写一个安全读取摄氏温度并转为华氏度的控制台函数。

---

## 阶段二：面向对象、现代 C# 与防错护栏（第 6–12 课）

### 第 6 课：类、属性、构造与 `record`（少写样板代码）`【零基础必修】`

- **属性（Property）** 封装读写控制与校验逻辑；**`record`** 自动生成值相等比较（`Equals`）、`GetHashCode`、`ToString()` 与 `with` 非破坏性复制，非常适合 DTO、事件消息与配置对象：

```csharp
public record ProductDto(string Sku, string Name, decimal Price);

var p1 = new ProductDto("KB-01", "机械键盘", 299m);
var p2 = p1 with { Price = 269m };
Console.WriteLine(p1 == new ProductDto("KB-01", "机械键盘", 299m)); // True（按值相等）
Console.WriteLine(p2); // ProductDto { Sku = KB-01, Name = 机械键盘, Price = 269 }
```

- **常见失误**：将类成员全部写成 `public` 裸字段会丧失后续校验、数据绑定与序列化兼容能力。

**实操**：用 `record` 定义 `OrderItem` 并使用 `with` 语法创建一个修改数量后的新实例。

### 第 7 课：继承、多态、接口（Interface）与依赖倒置 `【核心必学】`

- **抽象类（`abstract class`）** 表达“是什么”（共享状态与公共骨架代码，单一继承）；**接口（`interface`）** 表达“能做什么”（能力契约，可多实现，便于依赖注入与单元测试替身）。

```csharp
public interface INotifier {
    Task SendAsync(string recipient, string message, CancellationToken ct = default);
}

public sealed class ConsoleNotifier : INotifier {
    public Task SendAsync(string recipient, string message, CancellationToken ct = default) {
        Console.WriteLine($"[To {recipient}] {message}");
        return Task.CompletedTask;
    }
}
```

- **设计边界**：仅在确实存在多种实现、外部依赖隔离或测试替换需求时抽接口，避免为单个纯工具函数堆叠无意义抽象层。

**实操**：为 `INotifier` 再编写一个 `EmailNotifier` 桩实现并比较调用方代码变化。

### 第 8 课：可空引用类型（Nullable）与防 `NullReferenceException` `【核心必学】`

启用 `<Nullable>enable</Nullable>` 后，编译器在编译期执行空值流分析：`string` 表示“非空契约”，`string?` 表示“可能为 `null`，使用前必须判空”。

```csharp
string? rawHost = Environment.GetEnvironmentVariable("APP_HOST");
string host = string.IsNullOrWhiteSpace(rawHost) ? "127.0.0.1" : rawHost;
int? portLen = rawHost?.Length;   // 空条件运算符
string fallback = rawHost ?? "localhost"; // 空合并运算符
```

- **典型错误 vs 正确做法**：

| 典型错误 | 正确做法 |
| --- | --- |
| 到处加 `!`（null-forgiving 运算符）压制编译警告 | 通过早返回（Guard Clause）、默认值回退或显式 `ArgumentNullException.ThrowIfNull` 消除隐患 |
| 忽略 `CS8600` / `CS8602` 警告直接上线 | 将关键 Nullable 警告视为缺陷，新项目可考虑启用 `WarningsAsErrors` |

**实操**：编写一个读取环境变量并处理空值/空白字符串的辅助方法。

### 第 9 课：泛型 `List<T>`、`Dictionary<K,V>` 与常用集合 `【核心必学】`

| 集合类型 | 查找复杂度 | 典型用途 | 并发注意 |
| --- | --- | --- | --- |
| `List<T>` | 按索引 $O(1)$，按值 `Contains` $O(n)$ | 有序动态列表 | 多线程写非线程安全 |
| `Dictionary<K,V>` | 平均 $O(1)$ | 键值映射、计数、索引缓存 | 并发写改用 `ConcurrentDictionary` |
| `HashSet<T>` | 平均 $O(1)$ | 去重与高频成员存在性检查 | 并发写需加锁或不可变集合 |
| `IReadOnlyList<T>` | — | 方法返回值/接口契约防调用方误改 | 表达只读语义 |

- **高频性能陷阱**：在十万条记录循环内调用 `existingList.Contains(id)` 会退化为 $O(n^2)$ 卡死；提前转成 `HashSet<int>` 可降至 $O(n)$。

**实操**：用 `Dictionary<string, int>`（忽略大小写 `StringComparer.OrdinalIgnoreCase`）统计一段英文文本词频。

### 第 10 课：委托、`Func`/`Action` 与 Lambda 表达式 `【核心必学】`

委托用于将方法作为参数传递。现代 C# 统一优先使用内置泛型委托：`Action<T>`（无返回值）与 `Func<T, TResult>`（有返回值），配合 Lambda 表达式 `(x) => ...`。

```csharp
static List<T> Filter<T>(IEnumerable<T> items, Func<T, bool> predicate) {
    var result = new List<T>();
    foreach (var item in items) {
        if (predicate(item)) result.Add(item);
    }
    return result;
}

var evens = Filter(new[] { 1, 2, 3, 4, 5, 6 }, n => n % 2 == 0);
```

- **闭包注意**：在 `for` 循环中把外部可变变量直接捕获进延时执行的委托时，需在循环体内声明局部副本，避免所有回调共享循环结束后的最终值。

**实操**：调用上面 `Filter` 方法筛选出长度大于 4 的字符串集合。

### 第 11 课：LINQ 集合查询（类似 SQL 处理内存数据）`【核心必学】`

```csharp
var topAdults = users
    .Where(u => u.Age >= 18)
    .OrderByDescending(u => u.Score)
    .Select(u => u.Name)
    .Take(5)
    .ToList(); // 直到 ToList()/Count()/foreach 时才真正遍历执行
```

- **延迟执行（Deferred Execution）陷阱**：对一个未物化的 `IEnumerable<T>` 在外层循环反复调用 `.Count()`、`.Any()` 与 `foreach`，每次都会重新完整计算甚至重复触发数据库/文件遍历。需要多次消费时先调用 `.ToList()` 或 `.ToArray()` 物化；判断“是否有元素”优先用 `.Any()` 而不是 `.Count() > 0`。

**实操**：用 LINQ 对一组订单 `Order(Id, Amount)` 计算均值，并筛出大于均值的前 3 笔订单。

### 第 12 课：异常处理、资源释放 `using` 与日志 `【核心必学】`

文件流、数据库连接、网络句柄等实现了 `IDisposable` 的非托管资源，统一使用 `using` 声明确保离开作用域（含抛异常分支）立即释放：

```csharp
using var reader = new StreamReader(path, Encoding.UTF8);
string? line;
while ((line = await reader.ReadLineAsync()) is not null) {
    ProcessLine(line);
}
```

- **异常处理红线**：
  - 禁止编写空的 `catch (Exception) { }` 或返回 `null` 静默吞错；
  - 仅捕获能明确恢复或需要补充上下文日志的特定异常，向上重抛保留原始堆栈时必须写 `throw;`（禁止写 `throw ex;`，否则会丢失原栈帧）。

**实操**：改写一段使用 `try/catch/finally` 手动调用 `Close()` 的文件读取代码为 `using var` 写法。

---

## 阶段三：并发、文件网络与 Web API（第 13–19 课）

### 第 13 课：`async / await` 异步编程精髓（不卡界面、高吞吐）`【核心必学】`

- **核心语义**：`async/await` 针对 **IO 密集型** 操作（数据库、HTTP、磁盘读写），在等待响应期间释放当前线程池线程去服务其他请求；它不会凭空创建新线程。**CPU 密集型**重计算才考虑 `Task.Run` 并注意限流。

```csharp
public async Task<(string A, string B)> FetchBothAsync(
    HttpClient client, CancellationToken ct) {
    Task<string> t1 = client.GetStringAsync("https://api.example.com/a", ct);
    Task<string> t2 = client.GetStringAsync("https://api.example.com/b", ct);
    await Task.WhenAll(t1, t2); // 并发等待两个 IO，总耗时约等于较慢者
    return (await t1, await t2);
}
```

- **三项关键规范**：
  1. 全链路 `async Task` 异步到底，避免调用 `.Result` / `.Wait()` 阻塞线程（UI/旧容器易死锁，高并发引发线程池饥饿）；
  2. 除 UI 事件处理器外禁止写 `async void`（未捕获异常无法被调用方 `try/catch`，直接导致进程崩溃）；
  3. 生产 `HttpClient` 严禁在每次请求中 `using var c = new HttpClient()`（导致端口耗尽 `TIME_WAIT`），统一经 **`IHttpClientFactory`** 注入复用。

- **`IHttpClientFactory` 类型化客户端规范注册**：

```csharp
// Program.cs
builder.Services.AddHttpClient<WeatherClient>(client => {
    client.BaseAddress = new Uri("https://api.example.com/");
    client.Timeout = TimeSpan.FromSeconds(5);
});

public sealed class WeatherClient(HttpClient http) {
    public Task<string> GetForecastAsync(string city, CancellationToken ct) =>
        http.GetStringAsync($"v1/forecast?city={Uri.EscapeDataString(city)}", ct);
}
```

- **典型错误 vs 正确做法**：

| 典型错误 | 正确做法 |
| --- | --- |
| `var data = GetDataAsync().Result;` 同步阻塞异步方法 | 所在方法改为 `async Task` 并一路 `await` 传递 `CancellationToken` |
| 后台队列无上限堆叠 `Task.Run(...)` | 使用有界 `System.Threading.Channels.Channel<T>` 实现背压限流 |
| 未对外部查询参数执行 `Uri.EscapeDataString` | 对拼入 URL 的动态参数做编码，防参数注入与解析报错 |

**实操**：解释 `Task.WhenAll(t1, t2)` 与依次 `await t1; await t2;` 在总耗时上的差异。

### 第 14 课：文件 IO、`System.Text.Json` 与跨平台路径 `【核心必学】`

新项目优先使用内置高性能 **`System.Text.Json`**，默认编码统一 UTF-8（无 BOM）。

```csharp
using System.Text.Json;

var options = new JsonSerializerOptions {
    WriteIndented = true,
    PropertyNamingPolicy = JsonNamingPolicy.CamelCase
};
string filePath = Path.Combine(AppContext.BaseDirectory, "products.json");
string json = JsonSerializer.Serialize(products, options);
await File.WriteAllTextAsync(filePath, json, new UTF8Encoding(false));

var loaded = JsonSerializer.Deserialize<List<ProductDto>>(
    await File.ReadAllTextAsync(filePath, Encoding.UTF8), options);
```

- **常见踩坑**：`System.Text.Json` 默认**大小写敏感**，且仅序列化公共属性（不包含裸字段）；联调前端 camelCase 字段时统一配置 `PropertyNamingPolicy = JsonNamingPolicy.CamelCase`。

**实操**：对比将 `products.json` 保存到当前工作目录与 `AppContext.BaseDirectory` 在不同启动路径下的行为差异。

### 第 15 课：ASP.NET Core Minimal API：10 行写出企业级接口 `【核心必学】`

```csharp
var builder = WebApplication.CreateBuilder(args);
builder.Services.AddProblemDetails();

var app = builder.Build();
app.UseExceptionHandler();
app.UseHttpsRedirection();
app.UseAuthentication();   // 必须位于 UseAuthorization 之前
app.UseAuthorization();

app.MapGet("/api/health", () => Results.Ok(new { status = "ok" }));
app.MapPost("/api/todos", (CreateTodoReq req) =>
    string.IsNullOrWhiteSpace(req.Title)
        ? Results.ValidationProblem(new Dictionary<string, string[]> { ["title"] = ["标题不能为空"] })
        : Results.Created("/api/todos/1", new { id = 1, req.Title }));

app.Run();
public record CreateTodoReq(string Title);
```

- **中间件管道顺序**：顺序直接决定行为。全局异常捕获放最外层，认证（`UseAuthentication`）必须在授权（`UseAuthorization`）之前；生产环境不得开启 `UseDeveloperExceptionPage()` 防止泄露源码路径与堆栈。

**实操**：列出从收到 HTTP 请求到返回响应依次经过的 5 个标准中间件节点。

### 第 16 课：依赖注入（DI）、配置系统与环境变量 `【核心必学】`

| 生命周期 | 创建时机 | 典型服务 | 风险禁忌 |
| --- | --- | --- | --- |
| **`Singleton`** | 全局唯一实例 | 只读配置、无状态工具、`MemoryCache` | 不可注入 `Scoped`/`Transient` 可变服务（Captive Dependency） |
| **`Scoped`** | 每个 HTTP 请求一份 | EF Core `DbContext`、工作单元 | 不可直接跨后台 `Task.Run` 共享，会随请求结束提前释放 |
| **`Transient`** | 每次解析新建一份 | 轻量无状态处理器 | 避免持有需长期释放的大对象 |

- **机密管理红线**：数据库密码、JWT 签名密钥与第三方 API Key 一律通过环境变量或本地 `dotnet user-secrets` 注入，严禁硬编码提交至 `appsettings.json`。

**实操**：画出 `Singleton` 服务错误持有 `Scoped` `DbContext` 时引发并发错乱与连接释放异常的链路。

### 第 17 课：EF Core（ORM）连接 SQLite / PostgreSQL / MySQL `【核心必学】`

EF Core 将 C# LINQ 翻译为参数化 SQL，天然防 SQL 注入。

```csharp
// 只读列表查询：使用 AsNoTracking() 关闭变更跟踪降低内存，Select 投影避免整行拉取
var list = await db.Orders
    .AsNoTracking()
    .Where(o => o.UserId == currentUserId)
    .OrderByDescending(o => o.CreatedAt)
    .Select(o => new OrderSummaryDto(o.Id, o.Amount, o.Status))
    .Skip((page - 1) * pageSize)
    .Take(pageSize)
    .ToListAsync(ct);
```

- **高频 N+1 陷阱**：先查 100 条订单，再在 `foreach` 里逐条读取未加载的关联表属性，会瞬间发 101 条 SQL。解决办法是使用 `.Include(...)` 预加载或直接使用 `.Select(...)` 投影所需字段。
- **迁移常用命令**：`dotnet ef migrations add InitSchema` → `dotnet ef database update`（生产库建议生成 SQL 脚本审核后执行，而非应用启动时盲目自动迁移）。

- **`AppDbContext` 实体映射与幂等 SQL 导出示例**：

```csharp
using Microsoft.EntityFrameworkCore;

public class Order {
    public long Id { get; set; }
    public long UserId { get; set; }
    public decimal Amount { get; set; }
    public DateTimeOffset CreatedAt { get; set; } = DateTimeOffset.UtcNow;
}

public class AppDbContext(DbContextOptions<AppDbContext> options) : DbContext(options) {
    public DbSet<Order> Orders => Set<Order>();

    protected override void OnModelCreating(ModelBuilder modelBuilder) {
        modelBuilder.Entity<Order>(e => {
            e.Property(x => x.Amount).HasPrecision(18, 2); // 显式十进制精度
            e.HasIndex(x => new { x.UserId, x.CreatedAt }); // 按常见筛选字段建复合索引
        });
    }
}
```

```bash
# 生成供 DBA / 代码评审检查的幂等 SQL 迁移脚本
dotnet ef migrations script --idempotent -o migrate.sql
```

**实操**：解释 `.AsNoTracking()` 为什么只适用于只读查询而不适用于需要直接修改并 `SaveChanges()` 的实体。

### 第 18 课：鉴权基础（JWT / Cookie）与参数校验 `【进阶精通】`

接口安全基线：
1. **入参校验**：采用 DataAnnotations / FluentValidation 校验长度、范围与枚举值，异常统一返回 RFC 7807 `ProblemDetails`。
2. **密码哈希**：使用 ASP.NET Core Identity PasswordHasher、Argon2 或 BCrypt（自带随机盐与慢哈希），严禁使用 MD5 / SHA-1 / SHA-256 直存密码。
3. **身份与归属校验（防 IDOR）**：仅验证 JWT 有效只证明“你是已登录用户”；更新或删除业务数据时 SQL 条件必须叠加归属主体（如 `o.Id == id && o.OwnerId == userId`）。

**实操**：对照画出“带 Bearer Token 请求 → 验签 → 读取 `Claim` 用户 ID → 校验资源归属 → 返回 403/200”五步流程。

### 第 19 课：单元测试（xUnit）与结构化日志（ILogger）`【核心必学】`

```csharp
public class DiscountTests {
    [Theory]
    [InlineData(100, 0.1, 90)]
    [InlineData(0, 0.2, 0)]
    public void ApplyDiscount_ValidInput_ReturnsExpected(decimal price, decimal rate, decimal expected) {
        var actual = Pricing.ApplyDiscount(price, rate); // Act
        Assert.Equal(expected, actual);                  // Assert
    }
}
```

- **结构化日志写法**：使用 `logger.LogInformation("User {UserId} paid {Amount}", userId, amount);` 保留字段模板，便于检索聚合与防范日志注入；避免用 `$""` 字符串插值直接拼接用户输入。
- **测试隔离原则**：单元测试不连真实公网或生产数据库，通过内存替身或接口 Fake 保证毫秒级可重复执行。

- **有界异步队列 `Channel<T>`（常见后台解耦模式）**：

```csharp
using System.Threading.Channels;

var channel = Channel.CreateBounded<string>(new BoundedChannelOptions(100) {
    FullMode = BoundedChannelFullMode.Wait // 满载时异步等待背压，防内存无限增长
});

await channel.Writer.WriteAsync("job-101", ct);
await foreach (var job in channel.Reader.ReadAllAsync(ct)) {
    // 后台 Worker 逐条消费处理
}
```

- **高频 `Span<T>` 零分配切片思路**：在日志解析、协议拆包热路径中，使用 `ReadOnlySpan<char>` 替代频繁 `string.Split()` / `Substring()` 可消除大量临时字符串堆分配：

```csharp
ReadOnlySpan<char> line = "2026-12-26|OK|42ms".AsSpan();
int sep = line.IndexOf('|');
ReadOnlySpan<char> datePart = line[..sep]; // 零额外堆内存分配
```

- **典型错误 vs 正确做法**：

| 典型错误 | 正确做法 |
| --- | --- |
| 在 `for` 循环中用 `s += item` 拼接上万次字符串 | 改用 `StringBuilder` 或 `string.Join` |
| 用 `if (list.Count() > 0)` 判断未物化 `IEnumerable<T>` | 改用 `if (list.Any())`（命中首元素即返回） |
| 生产接口把原始 `ex.ToString()` 直接返回给前端 | 服务端记完整结构化日志，客户端仅回 `ProblemDetails` 与 TraceId |

- **全局异常转 RFC 7807 `ProblemDetails` 示例**：

```csharp
using Microsoft.AspNetCore.Diagnostics;
using Microsoft.AspNetCore.Mvc;

public sealed class GlobalExceptionHandler(ILogger<GlobalExceptionHandler> logger)
    : IExceptionHandler {
    public async ValueTask<bool> TryHandleAsync(
        HttpContext httpContext, Exception exception, CancellationToken ct) {
        logger.LogError(exception, "Unhandled error traceId={TraceId}", httpContext.TraceIdentifier);
        var problem = new ProblemDetails {
            Status = StatusCodes.Status500InternalServerError,
            Title = "服务内部错误",
            Detail = "请凭请求编号联系技术支持排查。",
            Extensions = { ["traceId"] = httpContext.TraceIdentifier }
        };
        httpContext.Response.StatusCode = problem.Status.Value;
        await httpContext.Response.WriteAsJsonAsync(problem, ct);
        return true;
    }
}
```

注册方式：`builder.Services.AddExceptionHandler<GlobalExceptionHandler>();` + `app.UseExceptionHandler();`。

**实操**：为 `ApplyDiscount` 补一条负数金额抛 `ArgumentOutOfRangeException` 的测试设计。

---

## 阶段四：跨平台发布、性能与求职路线（第 20–24 课）

### 第 20 课：C# 衔接 Unity 3D 开发必知差异 `【看方向选学】`

Unity 底层使用 C#，但脚本由引擎主循环驱动：继承 `MonoBehaviour`（`Awake`/`Start`/`Update`/`OnDestroy`）。高频注意点：避免在每帧 `Update()` 内频繁 `new` 字符串、闭包或临时集合，否则引发 GC 抖动掉帧。进阶衔接 **[Unity 3D（52 课）](../unity-3d-course/Unity3D_零基础到求职完整教程.html)**。

**实操**：对比普通控制台 `Main()` 入口与 Unity `MonoBehaviour` 的对象生命周期控制方。

### 第 21 课：桌面端生态概览：WPF / WinUI / Avalonia / MAUI `【看方向选学】`

| 框架 | 支持平台 | 适用定位 |
| --- | --- | --- |
| **WPF** | 仅 Windows | 工厂上位机、存量政企桌面软件，生态最成熟 |
| **WinUI 3** | 仅 Windows 10/11 | 现代化 Windows 原生体验 |
| **Avalonia UI** | Windows / macOS / Linux | 真正三端开源桌面 GUI（语法接近 WPF） |
| **.NET MAUI** | Win / macOS / iOS / Android | 移动 + 桌面跨平台（Linux 桌面支持有限） |

需要重度跨平台工业/图形桌面 UI 时，也可横向评估 **[Qt 6 课程](../qt-cpp-gui-course/Qt6_跨平台桌面GUI零基础到求职教程.html)**。

**实操**：分别给「仅 Windows 产线串口采集器」与「Win/macOS/Linux 开源 Markdown 工具」选定 UI 技术栈。

### 第 22 课：跨平台发布（框架依赖 vs 自包含 vs Docker）`【核心必学】`

| 发布方式 | 目标机要求 | 产物大小 | 适用场景 |
| --- | --- | --- | --- |
| 框架依赖（默认） | 需预装对应 .NET 运行时 | 小（数 MB） | 统一运维底座的多服务主机 |
| 自包含单文件（`--self-contained true`） | 无需预装运行时 | 较大（数十 MB） | 客户机离线分发 CLI/小工具 |
| 多阶段 Docker 镜像 | 仅需容器运行时 | 精简可控 | 云端微服务与 CI/CD 交付 |

```dockerfile
# 多阶段构建示例 Dockerfile（以微软官方 MCR 镜像标签为准）
FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build
WORKDIR /src
COPY . .
RUN dotnet publish src/TaskLedger.Api -c Release -o /app/publish --no-self-contained

FROM mcr.microsoft.com/dotnet/aspnet:8.0 AS runtime
WORKDIR /app
USER app
COPY --from=build /app/publish .
EXPOSE 8080
ENTRYPOINT ["dotnet", "TaskLedger.Api.dll"]
```

- **发布前检查**：确认镜像与产物中不包含本地 `appsettings.Development.json`、私钥或测试数据库快照。

**实操**：检查容器内使用非 root 用户 `USER app` 运行有何安全价值。

### 第 23 课：高频面试考点与性能避坑清单 `【求职考证】`

1. 值类型 vs 引用类型、装箱拆箱（Boxing/Unboxing）带来的堆分配与 GC 压力。
2. GC 分代机制（Gen 0 / Gen 1 / Gen 2）与大对象堆（LOH，默认 ≥85000 字节）。
3. `async/await` 编译器状态机本质与“Task 不等于新开线程”。
4. DI 三种生命周期（Singleton/Scoped/Transient）及 Captive Dependency 危害。
5. EF Core 变更跟踪、`AsNoTracking()` 与 N+1 查询排查。
6. `string` 不可变特性、`StringBuilder` 与零拷贝切片 `Span<T>` / `ReadOnlySpan<char>`。

**实操**：不看笔记写出 2 个避免在高频循环中产生无意义字符串分配的办法。

### 第 24 课：毕业实战项目规划与求职作品集 `【求职考证】`

构建 **《个人任务与账单追踪 Web API》** 作为可运行作品：
- 功能闭环：用户注册/登录（安全密码哈希 + JWT）、账单 CRUD（强制 `decimal` 金额与归属权校验）、EF Core + SQLite/PostgreSQL 迁移、LINQ 分页与聚合统计、全局 `ProblemDetails` 异常拦截。
- 工程交付：xUnit 核心单测（含金额边界与越权用例）、多阶段 Dockerfile、`README.md` 附启动命令/环境变量表/接口样例与已知限制。

**实操**：列出该项目最小 MVP 的 5 个 REST 接口（方法 + 路径 + 鉴权要求）。

- **最小 MVP 接口规划样例**：

| 方法 | 路径 | 鉴权 | 核心约束 |
| --- | --- | :---: | --- |
| `POST` | `/api/auth/register` | 公开 | 校验密码强度，Argon2/Identity 哈希存储 |
| `POST` | `/api/auth/login` | 公开 | 频控防爆破，签发短期 Access Token |
| `GET` | `/api/ledgers?page=1&size=20` | Bearer JWT | 强制按 `UserId` 过滤 + `AsNoTracking()` 分页 |
| `POST` | `/api/ledgers` | Bearer JWT | 金额强制 `decimal` 且校验范围 |
| `DELETE` | `/api/ledgers/{id}` | Bearer JWT | SQL 叠加 `AND UserId = @uid` 防越权删除 |

- **上线前最小安全与质量核对清单**：

| 检查项 | 核验命令 / 方法 | 达标标准 |
| --- | --- | --- |
| 敏感凭据隔离 | 检索 `appsettings*.json` 与仓库历史 | 零明文 DB 密码、JWT 密钥与 API Key |
| 依赖已知漏洞扫描 | `dotnet list package --vulnerable --include-transitive` | 无未处置的高危/严重已知漏洞 |
| 构建与单测回归 | `dotnet build -c Release` / `dotnet test` | 零编译错误，关键边界与越权测试通过 |
| 容器最小权限 | 检查 Dockerfile `USER` 指令 | 非 root 用户运行，且镜像不含开发配置文件 |

---

## 附录

### 附录 A：三端常用命令与工具速查表

| 场景 | Windows (PowerShell) | macOS | Linux (Ubuntu) |
| :--- | :--- | :--- | :--- |
| 安装 SDK | `winget install Microsoft.DotNet.SDK.8` | `brew install --cask dotnet-sdk` | `sudo apt install -y dotnet-sdk-8.0` |
| 查环境 | `dotnet --info` | `dotnet --info` | `dotnet --info` |
| 新建 API | `dotnet new webapi -n App` | 同左 | 同左 |
| 运行 / 测试 | `dotnet run` / `dotnet test` | 同左 | 同左 |
| 环境变量 | `$env:ASPNETCORE_ENVIRONMENT="Development"` | `export ASPNETCORE_ENVIRONMENT=Development` | 同 macOS |
| 列出 SDK | `dotnet --list-sdks` | 同左 | 同左 |

### 附录 B：高频 C# / .NET 报错排查表

| 报错特征 | 常见根因 | 排查与解决 |
| :--- | :--- | :--- |
| `CS0103` 名称不存在 | 缺少 `using` 命名空间或变量拼写错误 | 补全 `using` 或核对 `ImplicitUsings` |
| `CS8602` 可能解引用 null | 开启 Nullable 后未做判空 | 添加早返回判空、`?.` 或 `??` 默认值 |
| `NullReferenceException` | 运行时访问了 `null` 成员 | 按异常堆栈行核查数据源与反序列化字段名 |
| `InvalidOperationException: Cannot consume scoped service from singleton` | DI 发生 Captive Dependency | 调整生命周期或注入 `IServiceScopeFactory` |
| `MSB` SDK 版本找不到 | `global.json` 锁定了未安装版本 | 执行 `dotnet --list-sdks` 对齐本机版本 |
| `Address already in use` | 端口被旧进程占用 | 关闭旧终端、按 PID 清理或改 `launchSettings.json` 端口 |

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

1. 异步编程全程使用 `async Task` 传递，避免 `.Result` / `.Wait()` 阻塞线程导致死锁或线程池饥饿；除事件处理器外避免使用 `async void`。
2. `HttpClient` 统一通过 `IHttpClientFactory` 复用管理，禁止在每次请求里 `using new HttpClient()` 耗尽端口 `TIME_WAIT`。
3. 启用 `<Nullable>enable</Nullable>` 并在金额计算上统一使用 `decimal`；只读查询配合 `AsNoTracking()` 与 `IReadOnlyList<T>` 降低内存与 GC 压力。

### 二、常见问题与排查顺序

> 典型问题：同步阻塞异步引发死锁、`HttpClient` 频繁新建耗尽出站端口、EF Core 循环懒加载触发 N+1 或忘关追踪吃光内存。排查顺序：① 检查全链路 `async/await` 与 `CancellationToken`；② 核验 `IHttpClientFactory` 注册；③ 开启 SQL 日志排查 N+1 与只读 `.AsNoTracking()`。

### 三、随身工具箱与组合用法

- **`dotnet-trace` / `dotnet-dump` / `dotnet-counters`**：官方跨平台生产诊断三件套
- **JetBrains Rider / Visual Studio**：强力重构与内存快照分析
- **`LINQPad` / `xUnit`**：算法快速验证与自动化回归

> **组合用法口诀**：开启 `<Nullable>enable</Nullable>` 将空引用拦在编译期 → DI 注册严格区分 `Singleton/Scoped/Transient` → 敏感配置走环境变量 → `dotnet test` 自动回归验证。


### 精通级毕业验收项目与交付标准（C# 与 .NET 零基础到求职完整教程）

- **综合实战任务**：构建一条可追溯的企业级业务链路（分层清晰、事务边界明确、异常补偿与审计日志）。要求用大白话准确解释本课核心概念并能独立演示。
- **安全与边界红线**：关键依赖版本与配置外置，留存回滚与降级开关。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 能画出调用与事务边界，模拟下游超时仍保证账/状态一致 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 把事务包住远程 HTTP 调用导致长锁拖垮连接池 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
