# C# 与 .NET 零基础到求职完整教程（Win / macOS / Linux 三端）

> **官方下载、环境安装与权威文档直链**（适配基线：`.NET 8/9 LTS · C#` · 核验 `2026-12`）：[.NET SDK 官网](https://dotnet.microsoft.com/download) · [Visual Studio 官网](https://visualstudio.microsoft.com/) · [Rider 官网](https://www.jetbrains.com/rider/download/) · [VS Code 官网](https://code.visualstudio.com/download)  
> *安全提示：一律从上方 `https://` 官网或官方 GitHub Releases 下载，拒绝第三方高速下载站与破解包；安装路径避免中文与空格，版本参数以官方最新文档为准。*

你以前可能听过“C# 只能在 Windows 上写”，那是十多年前的老黄历了。今天的 **.NET（现代跨平台版）** 不仅能跑在 **Windows、macOS、Linux** 三大系统上，还是 **Unity 3D 游戏引擎、工业上位机、企业 Web API、云服务与桌面应用** 的主力语言之一。

> **与项目内已有课程的分工衔接**：学完本课掌握 C# 核心语法、OOP、LINQ 与异步后，可直接衔接 **[Unity 3D 游戏开发（52 课）](../unity-3d-course/Unity3D_零基础到求职完整教程.html)** 或 **[MySQL](../mysql-zero-to-job/MySQL零基础到精通完整教程.html) / [PostgreSQL](../postgresql-course/postgresql_complete_course.html)** 推进全栈与游戏求职。

## 阶段一：三端环境与第一行 C#（第 1–5 课）

### 第 1 课：C#、.NET、CLR 与 NuGet 到底是什么？`【零基础必修】`
用“造车厂”打个比方：**C#** 是你写的图纸语言；**.NET SDK** 是全套施工工具箱（编译器 + 运行库 + 命令行 `dotnet`）；**CLR** 是让代码在 Win/macOS/Linux 上安全跑起来的“通用发动机”（自带垃圾回收 GC，不用像 C/C++ 手动 `free`）；**NuGet** 是现成零件商店（类似 npm / pip）。

> ⚠️ **防误导提醒**：老教程满屏的 `.NET Framework 4.x` 仅限 Windows 且已停止新特性演进；新项目请一律认准现代跨平台 **.NET 8 / .NET 9 / .NET 10 LTS**（版本以微软官网最新 LTS 为准）。

**5 分钟练习**：用一句话复述“C# 语言”和“.NET 运行时”的关系。
<details>
<summary>自测：为什么现代 C# 程序能同时部署到 Linux 服务器？</summary>
因为现代 .NET 提供跨平台 CLR 运行时，代码编译成中间语言 IL 后由对应平台的运行时执行，也可发布为自包含原生文件。
</details>
### 第 2 课：Windows / macOS / Linux 三端安装 .NET 与 IDE 选择`【零基础必修】`
- **Windows**：PowerShell 运行 `winget install Microsoft.DotNet.SDK.8`（或去 `dot.net` 下载官方安装包）。IDE 首选 Visual Studio Community（桌面/Unity 最强）或 VS Code + C# Dev Kit。
- **macOS**：`brew install --cask dotnet-sdk`；Apple Silicon 芯片注意下载 **Arm64** 版本。IDE 推荐 VS Code + C# Dev Kit 或 JetBrains Rider。
- **Linux（Ubuntu/Debian）**：`sudo apt-get update && sudo apt-get install -y dotnet-sdk-8.0`（或使用微软官方 `dotnet-install.sh` 脚本）。
- 验证：重开终端输入 `dotnet --info` 看到 SDK 版本即成功。

> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `dotnet_cli_gen`。

> ⚠️ **路径陷阱**：Linux/macOS 文件名**严格区分大小写**（`User.cs` ≠ `user.cs`），且路径分隔符用 `/`，代码中尽量用 `Path.Combine("dir", "file.txt")` 实现三端兼容。

**5 分钟练习**：使用上方生成器切换你的系统，创建并跑通 `HelloApp`。
<details>
<summary>自测：在 Windows 上装完 SDK 提示 `dotnet` 不是命令怎么办？</summary>
重开终端刷新 `PATH` 环境变量，若仍无效则检查安装目录是否加入系统 `PATH`。
</details>
### 第 3 课：看懂 `.sln` / `.csproj` 与 `dotnet run` 生命周期`【零基础必修】`
一个现代 `.csproj` 只有几行 XML，记录目标框架（如 `<TargetFramework>net8.0</TargetFramework>`）和 NuGet 依赖包。`.sln`（或新式 `.slnx`）只是把多个项目捆在一起的“总目录夹”。高频 4 命令：`dotnet restore`（下依赖）→ `dotnet build`（编译）→ `dotnet run`（运行）→ `dotnet test`（跑测试）。

> ⚠️ **Git 卫生**：永远把 `bin/` 和 `obj/` 写进 `.gitignore`！它们是编译垃圾，提交进仓库会让体积暴涨且三端冲突。

**5 分钟练习**：查看 `HelloApp/HelloApp.csproj` 与 `Program.cs` 的内容。
<details>
<summary>自测：删除 `bin/` 和 `obj/` 后代码会丢吗？</summary>
不会，重新执行 `dotnet build` 即可完整再生。
</details>
### 第 4 课：变量、强类型、`var`、值类型与引用类型`【零基础必修】`
C# 是**静态强类型**语言：变量好比贴死标签的收纳盒。常用类型：`int`、`long`、`double`、`decimal`（**钱/金额必须用 `decimal` 防浮点误差！**）、`bool`、`string`。`var` 不是“动态类型”，而是让编译器帮你自动推导出确切类型（一旦定型不能乱改）。
- **值类型**（`int`/`struct`）：拷贝的是“复印件”，改副本不动原件；
- **引用类型**（`class`/`string` 不可变/`List<T>`）：拷贝的是“门牌号”，两个变量指同一份对象。

> ⚠️ **踩坑警告**：永远别用 `double` 算工资或商品价格！`0.1 + 0.2 == 0.30000000000000004` 会导致对账差一分钱；写 `0.1m + 0.2m` 才精确。

**5 分钟练习**：声明姓名、年龄、余额（`decimal`）并输出插值字符串 `$"你好 {name}，余额 {balance:C}"`。
<details>
<summary>自测：`var x = 10; x = "hi";` 能否通过编译？</summary>
不能。`var` 在编译期已把 `x` 确定为 `int`。
</details>
### 第 5 课：流程控制、数组与方法签名`【零基础必修】`
掌握 `if / else`、现代 `switch` 表达式、`for / foreach / while`，以及方法参数修饰符（默认按值传，`ref`/`out` 需显式标注，如 `int.TryParse(text, out var num)` 是最安全的用户输入解析姿势）。

```csharp
string grade = score switch {
    >= 90 => "优秀",
    >= 60 => "及格",
    _ => "待补考"
};
```

> ⚠️ **防崩铁律**：别直接 `int.Parse(userInput)` 处理外部输入，一输字母就抛异常崩溃；改用 `int.TryParse`。

**5 分钟练习**：写一个控制台温度转换器，用 `double.TryParse` 安全读取用户输入。
<details>
<summary>自测：`TryParse` 的返回值代表什么？</summary>
`bool`，表示字符串是否成功转换；转换结果通过 `out` 参数带回。
</details>
## 阶段二：面向对象、现代 C# 与防错护栏（第 6–12 课）

### 第 6 课：类、属性、构造与 `record`（少写样板代码）`【零基础必修】`
C# 把字段封装成 **属性（Property）**：`public string Name { get; set; } = "";`。如果是只传数据的模型（DTO/配置），现代 C# 强烈推荐 **`record`**：一行搞定不可变、值相等比较与友好打印：`public record UserDto(int Id, string Name);`。

> ⚠️ **常见坑**：把所有字段都设成 `public` 裸字段会破坏封装、后续无法加校验逻辑或适配序列化框架。

**5 分钟练习**：用 `record` 定义一个商品 `Product(string Sku, decimal Price)` 并打印对比两个同值实例。
<details>
<summary>自测：`record` 和普通 `class` 做 `==` 比较时有何不同？</summary>
`record` 默认按内容值比较，`class` 默认按内存引用地址比较。
</details>
### 第 7 课：继承、多态、接口（Interface）与依赖倒置`【核心必学】`
生活类比：**抽象类**像“交通工具”半成品；**接口**像“能充电”“能飞”的技能证书（一个类只能认一个亲爹继承，但可以考很多本接口证书）。面向接口编程（如依赖 `IPaymentService`）是写出可测试、可替换企业代码的核心。

> ⚠️ **过度设计提醒**：别为了“显得架构牛”给只会有 1 个实现的小工具类硬套 3 层抽象接口；在需要解耦、换实现或写单元测试的地方再抽接口。

**5 分钟练习**：定义 `INotifier` 接口与 `EmailNotifier` / `ConsoleNotifier` 两个实现。
<details>
<summary>自测：C# 支持多继承类吗？</summary>
不支持类的多继承，但支持同时实现多个接口。
</details>
### 第 8 课：可空引用类型（Nullable）与防 `NullReferenceException``【核心必学】`
开启 `<Nullable>enable</Nullable>` 后，`string` 默认不该为 `null`，可能为空必须显式写 `string?`。配合空合并 `name ?? "匿名"` 与空条件 `user?.Address?.City`，能把传说中的“十亿美元空指针异常”消灭在编译阶段。

> ⚠️ **偷懒大忌**：到处写感叹号 `!`（空宽容运算符）只是捂住编译器嘴巴，运行时照样炸！

**5 分钟练习**：写一段读取配置字符串并在为空时回退默认值的安全代码。
<details>
<summary>自测：`a?.Length ?? 0` 在 `a` 为 `null` 时返回什么？</summary>
返回 `0`，不会抛异常。
</details>
### 第 9 课：泛型 `List<T>`、`Dictionary<K,V>` 与常用集合`【核心必学】`
泛型 `<T>` 就是“带防呆插槽的集装箱”——放进 `List<string>` 的东西取出来保证是 `string`，不用强转、不怕塞错。查重/计数用 `HashSet<T>` / `Dictionary<K,V>`（查找 O(1)），别在万级数据里拿 `List.Contains` 反复线性扫。

> ⚠️ **线程陷阱**：标准 `Dictionary` 非线程安全，多线程并发写入请用 `ConcurrentDictionary`。

**5 分钟练习**：统计一句话中每个单词出现的次数（`Dictionary<string, int>`）。
<details>
<summary>自测：`Dictionary` 查键不存在时直接 `dict[key]` 会怎样？</summary>
抛 `KeyNotFoundException`；应优先使用 `TryGetValue`。
</details>
### 第 10 课：委托、`Func`/`Action` 与 Lambda 表达式`【核心必学】`
**委托**就是“把函数当变量传来传去”。现代 C# 很少手写旧式 `delegate`，直接用内置的 `Action`（无返回值）与 `Func<T, TResult>`（有返回值），再配 Lambda `(x) => x * 2`——这也是理解事件、LINQ 和 Unity 回调的钥匙。

> ⚠️ **闭包坑**：在 `for` 循环中把循环变量捕获进 Lambda 延时执行时，确保理解变量作用域，必要时拷贝局部副本。

**5 分钟练习**：写一个接受 `Func<int, bool>` 的过滤方法筛选偶数。
<details>
<summary>自测：`Action<string>` 与 `Func<string, int>` 的区别？</summary>
前者接收 `string` 无返回值；后者接收 `string` 返回 `int`。
</details>
### 第 11 课：LINQ 查询神器（像写 SQL 一样处理内存数据）`【核心必学】`
```csharp
var topNames = users
    .Where(u => u.Age >= 18)
    .OrderByDescending(u => u.Score)
    .Select(u => u.Name)
    .Take(5)
    .ToList();
```
记住 **延迟执行（Deferred Execution）**：写完 `.Where()` 并没有真的跑遍历，直到 `.ToList()` / `.Count()` / `foreach` 才执行。

> ⚠️ **性能坑**：把同一个未物化的 `IEnumerable<T>` 在循环里遍历 10 次会重复算 10 遍；需多次使用时先 `.ToList()`。

**5 分钟练习**：用 LINQ 找出大于均值的订单并按金额降序取前 3。
<details>
<summary>自测：`First()` 和 `FirstOrDefault()` 的区别？</summary>
没找到时 `First()` 抛异常，`FirstOrDefault()` 返回默认值（如 `null` 或 `0`）。
</details>
### 第 12 课：异常处理、资源释放 `using` 与日志`【核心必学】`
文件句柄、数据库连接、HTTP 响应流都是稀缺非托管资源，必须用 **`using var stream = File.OpenRead(path);`** 确保离开作用域自动释放（实现了 `IDisposable`）。异常只捕获你能处理的特定类型，**别写空 `catch {}` 吞错！**

> ⚠️ **底线**：绝不在生产代码里用 `catch (Exception) { return null; }` 假装一切正常，这会让线上故障彻底隐身。

**5 分钟练习**：用 `using` 与 `StreamReader` 安全逐行读取一个 UTF-8 文本文件。
<details>
<summary>自测：`using` 语句底层本质上翻译成什么？</summary>
`try { ... } finally { obj?.Dispose(); }`，保证就算中途抛错也能释放资源。
</details>
## 阶段三：并发、文件网络与 Web API（第 13–19 课）

### 第 13 课：`async / await` 异步编程精髓（不卡界面、高吞吐）`【核心必学】`
生活类比：同步像“点完外卖死盯门缝啥都不干”；`await` 像“下完单先去做别的事，门铃响了再回来接着干”。**IO 密集（查库、调 HTTP、读文件）用 `async/await` 释放线程；CPU 密集重计算才考虑 `Task.Run`。**

> ⚠️ **死锁与丢错大忌**：① 尽量避免 `task.Result` / `.Wait()` 阻塞等待（易死锁）；② 除事件处理器外，**永远返回 `Task` 而不是 `async void`**（否则异常抓不住直接崩进程）。

**5 分钟练习**：用 `HttpClient` + `await GetStringAsync` 并发请求 2 个接口并配合 `Task.WhenAll`。
<details>
<summary>自测：为什么不建议每次发请求都 `new HttpClient()`？</summary>
易耗尽系统端口（Socket Exhaustion）；推荐复用单例或使用 `IHttpClientFactory`。
</details>
### 第 14 课：文件 IO、`System.Text.Json` 与跨平台路径`【核心必学】`
使用 `File.ReadAllTextAsync`、`Path.Combine` 与内置高性能 `System.Text.Json`（`JsonSerializer.Serialize/Deserialize`）完成配置与数据持久化，注意三端默认编码统一用 UTF-8（无 BOM 优先）。

> ⚠️ **兼容性坑**：旧教程常用 `Newtonsoft.Json` 也能用，但新项目优先内置 `System.Text.Json`（零额外依赖、性能更优）。

**5 分钟练习**：把一个 `List<Product>` 序列化为美化 JSON 写入本地再读回验证。
<details>
<summary>自测：哪个属性可把 C# 帕斯卡命名转为 JSON 小驼峰命名？</summary>
`new JsonSerializerOptions { PropertyNamingPolicy = JsonNamingPolicy.CamelCase }`。
</details>
### 第 15 课：ASP.NET Core Minimal API：10 行写出企业级接口`【核心必学】`
```csharp
var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();
app.MapGet("/api/health", () => Results.Ok(new { status = "ok" }));
app.Run();
```
理解核心管道：**中间件（Middleware）**像安检通道（日志 → 异常处理 → 认证 → 路由 → 响应），顺序非常关键！

> ⚠️ **安全红线**：`app.UseAuthentication()` 必须在 `app.UseAuthorization()` 之前；生产环境切勿把详细堆栈 `DeveloperExceptionPage` 暴露给公网。

**5 分钟练习**：基于 `dotnet new webapi` 增加一个带参数校验的 `POST /api/todos` 接口。
<details>
<summary>自测：Minimal API 和传统 Controller API 怎么选？</summary>
微服务/轻量 API 用 Minimal API 极清爽；大型多团队分层企业项目两者均可，按团队规范统一。
</details>
### 第 16 课：依赖注入（DI）、配置系统与环境变量`【核心必学】`
记住三大生命周期：**`Singleton`**（全局一份，如只读缓存配置）、**`Scoped`**（每次 HTTP 请求一份，如 EF Core `DbContext`）、**`Transient`**（每次要都新建一份轻量服务）。API Key/数据库密码一律放环境变量或 User Secrets，绝不写死进 `appsettings.json` 提交 Git！

> ⚠️ **经典炸雷**：千万别把 `Scoped` 服务（如数据库上下文）注入到 `Singleton` 里，这叫 Captive Dependency，会导致严重并发错乱。

**5 分钟练习**：注册一个 `ITodoStore` 服务并在接口参数中自动注入。
<details>
<summary>自测：`appsettings.Development.json` 和环境变量谁的优先级更高？</summary>
默认配置加载中，环境变量优先级高于 JSON 文件，方便容器部署覆盖。
</details>
### 第 17 课：EF Core（ORM）连接 SQLite / PostgreSQL / MySQL`【核心必学】`
EF Core 是 .NET 官方 ORM（类比 Java 的 MyBatis-Plus / Hibernate）：写 C# LINQ 自动翻译成 SQL。掌握 `DbContext`、`DbSet<T>`、`dotnet ef migrations add` 与 `AsNoTracking()`（只读查询提速）。

> ⚠️ **N+1 查询坑**：循环里访问关联导航属性会狂发几十条 SQL；记得用 `.Include(...)` 或直接 `.Select(...)` 投影需要的字段。

**5 分钟练习**：用 SQLite + EF Core 完成一次建表迁移与增删改查。
<details>
<summary>自测：只读列表查询加上 `.AsNoTracking()` 有什么好处？</summary>
跳过 EF Core 变更跟踪快照，显著减少内存占用与查询耗时。
</details>
### 第 18 课：鉴权基础（JWT / Cookie）与参数校验`【进阶精通】`
接口防线三件套：入参校验（DataAnnotations / FluentValidation）、统一异常响应（`ProblemDetails`）、身份鉴权（JWT Bearer 或 Cookie）+ 角色策略。密码哈希一律用成熟库（如 ASP.NET Core Identity / BCrypt / Argon2），**绝不手写 MD5！**

> ⚠️ **越权漏洞提醒**：验证了“你是登录用户”不等于“你能删别人的订单”！每个写操作必须校验资源归属权（防 IDOR）。

**5 分钟练习**：画一张从“前端发带 Token 请求 → 中间件验签 → 查归属权 → 响应”的 4 步流程图。
<details>
<summary>自测：为什么绝不能用 `MD5(password)` 存用户密码？</summary>
MD5 计算太快且无盐，彩虹表与 GPU 几秒即可批量撞破；应使用带随机盐的慢哈希算法。
</details>
### 第 19 课：单元测试（xUnit）与结构化日志（ILogger）`【核心必学】`
掌握 AAA 三段式（Arrange 准备 / Act 执行 / Assert 断言）与 `[Theory]` 参数化测试；用 `dotnet test` 一键回归。日志使用 `logger.LogInformation("User {UserId} paid {Amount}", id, amt)` 结构化占位符，别用字符串拼接（利于检索与防日志注入）。

> ⚠️ **常见坑**：测试里连真实外网或真实生产库会让测试慢、脆且危险；用内存实现或 Mock 隔离外部依赖。

**5 分钟练习**：为自己写的一个折扣计算方法补 3 个边界用例（0 元、负数、正常折扣）。
<details>
<summary>自测：`Assert.Equal` 验证小数金额为什么推荐用 `decimal`？</summary>
避免浮点精度微小差异导致断言误报失败。
</details>
## 阶段四：跨平台发布、性能与求职路线（第 20–24 课）

### 第 20 课：C# 衔接 Unity 3D 开发必知差异`【看方向选学】`
Unity 使用的是 C# 语言，但生命周期和库略有不同：脚本继承 `MonoBehaviour`（`Awake`/`Start`/`Update`）、尽量避免在每帧 `Update()` 中频繁 `new` 字符串或集合制造 GC 卡顿。详见本项目 **[Unity 3D（52 课）](../unity-3d-course/Unity3D_零基础到求职完整教程.html)**。

> ⚠️ **高频踩坑**：把普通 .NET `async/await` 混用进 Unity 场景切换时要注意对象销毁与主线程约束，先熟悉 `Coroutine` 与 Unity 推荐异步模式。

**5 分钟练习**：对比控制台 `Main()` 入口与 Unity `MonoBehaviour` 生命周期触发方式。
<details>
<summary>自测：为什么 Unity 避免在 `Update()` 里每帧拼接大量字符串？</summary>
会持续分配堆内存并触发 GC 垃圾回收，造成画面掉帧卡顿。
</details>
### 第 21 课：桌面端生态概览：WPF / WinUI / Avalonia / MAUI`【看方向选学】`
- **仅 Windows 企业上位机**：WPF 生态最成熟；
- **真正三端桌面 GUI（Win/macOS/Linux）**：**Avalonia UI**（开源跨平台，手感像 WPF）或衔接本项目 **[Qt 6 课程](../qt-cpp-gui-course/Qt6_跨平台桌面GUI零基础到求职教程.html)**；
- **移动+桌面跨平台**：.NET MAUI（主要覆盖 Win/macOS/iOS/Android）。

> ⚠️ **选型提醒**：需要支持 Linux 桌面时别选 WPF 或 WinForms（只跑 Windows）；直接评估 Avalonia 或 Qt 6。

**5 分钟练习**：针对“工厂 Windows 上位机”与“三端开源小工具”各选一个合适的 UI 框架。
<details>
<summary>自测：哪款开源 .NET UI 框架原生同时支持 Windows、macOS 与 Linux？</summary>
Avalonia UI。
</details>
### 第 22 课：跨平台发布（框架依赖 vs 自包含 vs Docker）`【核心必学】`
```bash
# 发布到 Linux x64 自包含单文件（目标机不用预先装 .NET）
dotnet publish -c Release -r linux-x64 --self-contained true -p:PublishSingleFile=true
```
也可以直接用官方 `mcr.microsoft.com/dotnet/aspnet:8.0` 镜像构建多阶段 Dockerfile，体积小、三端行为 100% 一致。

> ⚠️ **安全提醒**：发布前检查没有把本地调试用 `appsettings.Development.json` 或私钥打进镜像层！

**5 分钟练习**：对比“框架依赖发布”与“自包含发布”各自的包体大小和部署前提。
<details>
<summary>自测：使用 Docker 多阶段构建最大的好处是什么？</summary>
最终运行镜像只含轻量 runtime 与编译产物，不含臃肿的 SDK 和源码，更小更安全。
</details>
### 第 23 课：高频面试考点与性能避坑清单`【求职考证】`
准备 6 组必问：① 值类型 vs 引用类型、装箱拆箱；② GC 代际（Gen 0/1/2）与大对象堆；③ `async/await` 状态机与线程区别；④ DI 三种生命周期与 Captive Dependency；⑤ EF Core 跟踪与 N+1；⑥ `String` 不可变与 `StringBuilder` / `Span<T>`。

> ⚠️ **求职提醒**：背八股不如拿一个真能跑、带 `dotnet test` 和 Dockerfile 的小 API 项目放上 GitHub。

**5 分钟练习**：口述一遍“`Task` 和线程是不是一回事？”
<details>
<summary>自测：高并发循环拼接 10,000 段字符串该用 `+` 还是 `StringBuilder`？</summary>
`StringBuilder`，避免产生近万个临时不可变字符串对象。
</details>
### 第 24 课：毕业实战项目规划与求职作品集`【求职考证】`
建议做一个 **《个人任务与账单追踪 Web API》**：包含用户注册登录（JWT）、`decimal` 金额记录、EF Core + SQLite/PostgreSQL、分页筛选（LINQ）、xUnit 测试与三端 Docker 运行脚本。README 附启动命令、接口清单与已知限制，即是一份扎实的求职敲门砖。

> ⚠️ **底线**：简历写到的每个设计都要能脱稿画图讲清“为什么这样选、出过什么坑”。

**5 分钟练习**：列出你的毕业项目最小 MVP 的 5 个接口路径。
<details>
<summary>自测：作品集 README 最该先写哪三项？</summary>
一句话功能定位、本地一键运行步骤、核心测试/验证截图与目录说明。
</details>
## 附录

### 附录 A：三端常用命令与工具速查表
| 场景 | Windows (PowerShell) | macOS | Linux (Ubuntu) |
| :--- | :--- | :--- | :--- |
| 安装 SDK | `winget install Microsoft.DotNet.SDK.8` | `brew install --cask dotnet-sdk` | `sudo apt install -y dotnet-sdk-8.0` |
| 查环境 | `dotnet --info` | `dotnet --info` | `dotnet --info` |
| 新建 API | `dotnet new webapi -n App` | 同左 | 同左 |
| 运行 / 测试 | `dotnet run` / `dotnet test` | 同左 | 同左 |
| 环境变量 | `$env:ASPNETCORE_ENVIRONMENT="Development"` | `export ASPNETCORE_ENVIRONMENT=Development` | 同 macOS |

### 附录 B：高频 C# 排障急救表
| 报错特征 | 常见原因 | 10 秒排查 |
| :--- | :--- | :--- |
| `CS0103` 名称不存在 | 少 `using` 命名空间或变量拼错 | 看报错行上方补 `using` |
| `NullReferenceException` | 访问了 `null` 对象的属性/方法 | 开启 Nullable，检查 `?.` 与数据源 |
| `MSB` SDK 版本找不到 | `global.json` 锁了未安装的版本 | 运行 `dotnet --list-sdks` 对齐 |
| `Address already in use` | 端口被旧进程占用 | 改端口或关掉旧 `dotnet run` 终端 |

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 异步编程铁律：**`async Task` 一路异步到底，绝不要写 `.Result` / `.Wait()` 同步阻塞**（在旧版 ASP.NET 或 UI 线程必死锁，高并发下引发线程池饥饿！）；库方法慎用 `async void`（异常直接炸进程）。
2. `HttpClient` 不要放 `using` 里每次请求 `new` 一个（会迅速耗尽端口 `TIME_WAIT`！），一律通过 `IHttpClientFactory` 复用管理。
3. 开启 `<Nullable>enable</Nullable>` 让编译器帮你提前消灭大半 `NullReferenceException`；集合只读展示善用 `Span<T>` / `IReadOnlyList<T>` 降 GC 压力。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：在 ASP.NET Core / 桌面端里用 `.Result` / `.Wait()` 阻塞异步导致经典死锁、`HttpClient` 每次 `new` 耗尽端口进入 `TIME_WAIT`、EF Core 忘关追踪吃光内存。救火顺序：① 全链路贯彻 `async/await` 到底；② 改成 `IHttpClientFactory` 复用连接；③ 只读查询挂 `.AsNoTracking()`。

### 三、随身工具箱与老手组合口诀
- dotnet-trace / dotnet-dump / dotnet-counters（官方跨平台生产诊断三件套）
- Rider / Visual Studio（强力重构与内存快照分析）
- LINQPad / xUnit + Verify（快速验算法与快照测试）

> **组合用法口诀**：开启 `<Nullable>enable</Nullable>` 把空引用问题拦在编译期 → DI 注册严格区分 `Singleton/Scoped/Transient` 生命周期 → `dotnet test` 自动回归。

### 四、「一招验真」带徒弟自检
- **通关动作**：写出一段故意把 `Scoped` 服务注入 `Singleton` 的代码，观察 ASP.NET Core 启动时抛出的作用域验证异常，再说明正确解法。
