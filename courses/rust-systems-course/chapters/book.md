# Rust 与内存安全系统开发实战（24 课 + 2 附录）

> **前置知识与本课定位**：建议先完成 [《命令行与环境基础》](../cli-terminal-shell-foundation/命令行终端与开发环境通用基础_Win_macOS_Linux教程.html)，具备基础 [《C 语言》](../c-zero-to-job/index.html) 或 [《Python》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html) 经验更顺手。Rust 的核心定位是编写 **高性能、无 GC 停顿、编译期保证内存安全** 的系统工具、网络代理、数据库引擎、AI 基础设施、WebAssembly 与嵌入式固件。工具链版本与特性细节以 [Rust 官方文档](https://doc.rust-lang.org/book/) 为准。
> **主流开发工具 / IDE**：VS Code（搭配 `rust-analyzer`、`CodeLLDB`、`Even Better TOML`）或 **RustRover**（勿用系统记事本编写代码）。

## 阶段一：全景与三端环境搭建（第 1–4 课）

### 第 1 课 `【核心必学】` 为什么 Rust 既快又安全？（无 GC 零开销抽象）

**大白话类比**：C/C++ 像不带护栏的 F1 赛车，性能上限高但野指针与越界随时引发崩溃或安全漏洞；Java/Go 像自带跟车清洁工（GC 垃圾回收）的商务车，开发省心但存在 GC 停顿与额外内存占用；**Rust 在编译期用所有权与借用检查器提前排除绝大多数内存安全与数据竞争问题**，运行时既无 GC 开销，又保持原生机器码性能。

#### 主流系统与后端语言横向对照

| 维度 | C / C++ | Go / Java | Rust |
| --- | --- | --- | --- |
| 内存管理 | 手动 `malloc/free` 或智能指针 | 运行时 GC 自动回收 | 编译期所有权 + 作用域自动 `Drop` |
| 内存安全 | 依赖开发者自律（UB/释放后使用） | 运行时安全（但有空指针或竞争风险） | 安全子集内编译期拦截悬空/双重释放 |
| 运行时开销 | 无 GC，极致可控 | 存在 GC 暂停与额外内存余量 | 无 GC、无隐藏运行时（零开销抽象） |
| 典型场景 | 内核、驱动、游戏引擎、音视频 | 业务微服务、中间件、云平台 | CLI 工具、代理网关、数据库、AI 底层、Wasm |

#### 核心术语速查表

| 术语 | 大白话定义 |
| --- | --- |
| Crate（箱） | Rust 的最小编译单元（库 crate 或二进制可执行 crate） |
| Ownership（所有权） | 每个堆值在任意时刻只归唯一变量掌管，离开作用域自动释放 |
| Borrow（借用） | 通过 `&T` 或 `&mut T` 临时访问值而不转移所有权 |
| Lifetime（生命周期 `'a`） | 向编译器证明引用存活范围不短于使用范围的约束标记 |
| Trait（特征） | 定义共享行为契约，类似其他语言的接口（Interface） |
| Monomorphization（单态化） | 编译期为每种泛型实参生成专属机器码，消除运行时虚表开销 |
| UB（未定义行为） | 违反语言契约导致编译器优化结果不可预测（仅 `unsafe` 可能触发） |

### 第 2 课 `【核心必学】` Win / macOS / Linux 三端安装 `rustup` 与 `cargo`

- **Windows**：从 [rustup.rs](https://rustup.rs/) 下载 `rustup-init.exe`。默认选用 `msvc` 工具链，需先安装 **Visual Studio Build Tools**（勾选“使用 C++ 的桌面开发”，提供 `link.exe` 链接器与 Windows SDK）；项目目录避免中文和空格。
- **macOS / Linux**：执行官方 `rustup` 安装脚本后重启终端（macOS 需先安装 Xcode Command Line Tools：`xcode-select --install`；Ubuntu 需 `build-essential`）。

```bash
# 安装后验证工具链与组件
rustc --version
cargo --version
rustup component add clippy rustfmt rust-analyzer
rustup update          # 后续升级工具链
```

### 第 3 课 `【核心必学】` Cargo 工程管家与 `Cargo.toml`

`Cargo` 集包管理、构建、测试、静态体检与格式化于一体。标准工程结构如下：

```text
my-rust-app/
├── Cargo.toml         # 项目清单（名称、Edition、依赖、编译 profile）
├── Cargo.lock         # 精确依赖版本锁（二进制应用提交 Git；纯库通常不提交）
├── src/
│   ├── main.rs        # 二进制入口
│   ├── lib.rs         # 库入口（便于拆分逻辑与编写集成测试）
│   └── bin/           # 额外可执行目标（可选）
├── tests/             # 对外黑盒集成测试
└── benches/           # 基准测试（可选）
```

```toml
[package]
name = "log_scanner"
version = "0.1.0"
edition = "2021"       # 2024 edition 等最新默认项以官方最新文档为准

[dependencies]
serde = { version = "1", features = ["derive"] }
anyhow = "1"

[profile.release]
lto = true             # 链接时优化：减小体积、提升性能
codegen-units = 1      # 提升优化效果（编译耗时略有增加）
strip = true           # 移除符号表减小发布体积
```

**常用命令**：`cargo new app`（建工程）、`cargo check`（仅做类型与借用检查，反馈最快）、`cargo run -- --help`（带参数运行）、`cargo build --release`（生产优化构建）、`cargo clippy`、`cargo fmt`、`cargo test`。

### 第 4 课 `【核心必学】` 默认不可变、`let mut`、遮蔽与基础类型

- **默认不可变**：`let count = 10;` 默认禁止重新赋值；仅在需要变动处显式声明 `let mut count = 10;`，便于审查数据流。
- **遮蔽（Shadowing）**：允许用同名 `let` 创建新绑定并变换类型（如 `let input = "42"; let input: i32 = input.parse()?;`），不同于 `mut` 修改原变量内存。
- **整数溢出与金额安全**：Debug 模式下整数溢出会 `panic`，Release 模式下默认回绕（wrapping）。需明确语义时使用 `checked_add`、`saturating_add`、`wrapping_add`。**金融金额严禁用 `f32`/`f64`**，须使用最小单位整数（如 `i64` 分）或十进制库（如 `rust_decimal`）。

```rust
fn main() {
    let raw = " 120 ";
    let qty: u32 = raw.trim().parse().expect("有效正整数"); // 遮蔽转换类型
    let price_cents: i64 = 1990; // 19.90 元存为 1990 分
    let total_cents = price_cents.checked_mul(qty as i64).expect("金额未溢出");
    println!("合计: {}.{:02} 元", total_cents / 100, total_cents % 100);
}
```

## 阶段二：彻底攻克所有权、借用与生命周期（第 5–9 课）

### 第 5 课 `【核心必学】` 所有权三大铁律（Move vs Copy）

**栈与堆内存模型（以 `String::from("rust")` 为例）**：

```text
栈（Stack，固定大小）              堆（Heap，动态长度）
┌─────────────────┐               ┌───┬───┬───┬───┐
│ ptr  ───────────┼──────────────►│ r │ u │ s │ t │
│ len: 4          │               └───┴───┴───┴───┘
│ cap: 4          │
└─────────────────┘
```

1. 每个值有且仅有一个所有者（owner）。
2. 同一时刻只能有一个所有者。
3. 所有者离开作用域 `}` 时，Rust 自动调用 `Drop` 释放其堆内存。

**Move vs Copy**：`String`、`Vec<T>`、`Box<T>` 等持有堆资源的类型赋值或传参默认执行 **Move（移动所有权）**，避免两个变量退出作用域时重复释放同一块堆内存（Double Free）；纯栈固定大小类型（`i32`、`f64`、`bool`、`char`、只含 Copy 字段的元组/数组）实现 **`Copy` trait**，赋值时按位复制，原变量仍有效。

<!-- WIDGET:rust_ownership_lab -->

### 第 6 课 `【核心必学】` 引用与借用：`&T` 与 `&mut T`

**借用核心规则（编译器内建读写锁直觉）**：同一作用域内（以 **NLL 非词法生命周期** 的最后一次使用点为界），要么允许任意多个不可变借用 `&T`，要么只允许恰好 1 个可变借用 `&mut T`，二者不可同时活跃。

```rust
fn main() {
    let mut nums = vec![1, 2, 3];
    let first = &nums[0];        // 不可变借用开始
    println!("首元素: {first}");  // 不可变借用在此最后一次使用并结束（NLL）
    nums.push(4);                // 合法：无活跃不可变借用，避免扩容悬空指针
    println!("新长度: {}", nums.len());
}
```

**常见错误 vs 正确做法**：遍历集合时直接修改集合（如 `for x in &v { v.push(*x); }`）会触发 E0502；应先收集待追加元素或改用索引/保留副本后批量写入。

### 第 7 课 `【核心必学】` 切片（`&str` vs `String`、`&[T]` vs `Vec<T>`）

| 类型 | 是否拥有所有权 | 可否增删扩容 | 内存表示 | 典型用途 |
| --- | --- | --- | --- | --- |
| `String` | 是（堆） | 可增长 | `(ptr, len, cap)` | 结构体字段、需长期持有/修改文本 |
| `&str` | 否（借用） | 只读视图 | `(ptr, len)` | 函数入参、字符串字面量、零拷贝切片 |
| `Vec<T>` | 是（堆） | 可增长 | `(ptr, len, cap)` | 动态列表所有者 |
| `&[T]` | 否（借用） | 只读视图 | `(ptr, len)` | 函数入参，兼容数组/`Vec`/子切片 |
| `Cow<'a, str>` | 按需借用或持有 | 写入时克隆 | 枚举 `Borrowed/Owned` | 大多数只读、少数需修改的场景 |

**入参最佳实践**：函数无需夺取所有权时，优先接收 `&str` 与 `&[T]` 而非 `&String` 或 `&Vec<T>`，借助解引用强制转换（Deref Coercion）可同时兼容字面量、所有者引用与子区间。

```rust
fn sum_slice(nums: &[i32]) -> i32 {
    nums.iter().sum()
}

fn main() {
    let arr = [1, 2, 3];
    let v = vec![4, 5, 6];
    println!("{} {} {}", sum_slice(&arr), sum_slice(&v), sum_slice(&v[1..]));
}
```

### 第 8 课 `【进阶精通】` 生命周期注解 `'a` 的真实含义

生命周期注解 `'a` **不会延长任何变量的存活时间**；它只是一份给编译器校验的约束关系：告诉调用方返回引用的有效寿命不超过相关输入引用中最短的那个。

**3 条生命周期省略规则（无需手写 `'a` 的常见情况）**：
1. 每个引用参数各自获得独立生命周期；
2. 若仅有 1 个输入引用参数，其生命周期自动赋给所有输出引用；
3. 若参数含 `&self` 或 `&mut self`（方法），`self` 的生命周期自动赋给所有输出引用。

```rust
// 两个输入引用且返回引用 → 需显式标注关联关系
fn longest<'a>(x: &'a str, y: &'a str) -> &'a str {
    if x.len() >= y.len() { x } else { y }
}
```

**易错点**：结构体若想持有引用字段需标注 `<'a>`，会向调用链逐层传播约束；业务模型与入门阶段直接存储拥有所有权的 `String` / `Vec<T>` 最清晰稳妥。

### 第 9 课 `【进阶精通】` 智能指针速懂：`Box`、`Rc`、`Arc`、`RefCell`、`Mutex`

| 智能指针 | 所有权 / 可变性模型 | 线程安全 | 典型用途 |
| --- | --- | --- | --- |
| `Box<T>` | 单一所有权，数据放堆上 | 随 `T` | 递归树/链表节点、大对象避免栈溢出 |
| `Rc<T>` | 单线程共享只读（引用计数） | 否 | 单线程 DAG/GUI 共享节点 |
| `Arc<T>` | 原子引用计数，跨线程共享只读 | 是（要求 `T: Send + Sync`） | 多线程共享配置、缓存、状态 |
| `RefCell<T>` | 单线程运行时借用检查（内部可变） | 否 | 与 `Rc<T>` 组合，违规借用会运行时 panic |
| `Mutex<T>` / `RwLock<T>` | 跨线程互斥/读写锁（内部可变） | 是（要求 `T: Send`） | 常与 `Arc` 组合为 `Arc<Mutex<T>>` |

```rust
use std::sync::{Arc, Mutex};
use std::thread;

fn main() {
    let counter = Arc::new(Mutex::new(0));
    let handles: Vec<_> = (0..4).map(|_| {
        let c = Arc::clone(&counter);
        thread::spawn(move || {
            let mut num = c.lock().expect("锁未被污染");
            *num += 1;
        })
    }).collect();
    for h in handles { h.join().expect("子线程成功"); }
    println!("结果: {}", *counter.lock().unwrap()); // 4
}
```

## 阶段三：结构体、枚举与无崩溃错误处理（第 10–14 课）

### 第 10 课 `【核心必学】` `struct`、`impl` 与方法

- `impl Type` 中放关联函数（如 `User::new(...)`）与实例方法。
- 接收者三选一：`&self`（只读查看）、`&mut self`（原地修改）、`self`（消费对象并转移所有权，常用于 Builder 链式调用或防误用状态机）。

```rust
#[derive(Debug)]
struct DraftOrder { id: u64, amount_cents: i64 }
#[derive(Debug)]
struct PaidOrder { id: u64, amount_cents: i64 }

impl DraftOrder {
    fn pay(self) -> PaidOrder { // 消费 DraftOrder，调用后原变量不可再被重复支付！
        PaidOrder { id: self.id, amount_cents: self.amount_cents }
    }
}
```

### 第 11 课 `【核心必学】` `enum` 与 `match` 穷举匹配

Rust 的 `enum` 是**代数数据类型（标签联合体）**，每个变体可携带不同数据结构；`match` 强制覆盖全部变体，新增业务状态时编译期会标出所有漏处理分支。仅关心单个分支时可用 `if let` 或 `let ... else`。

```rust
enum Event {
    Ping,
    Click { x: i32, y: i32 },
    Text(String),
}

fn describe(ev: &Event) -> String {
    match ev {
        Event::Ping => "心跳".into(),
        Event::Click { x, y } => format!("点击 ({x}, {y})"),
        Event::Text(s) => format!("文本: {s}"),
    }
}
```

### 第 12 课 `【核心必学】` 告别 `null` 与异常：`Option<T>` 与 `Result<T, E>`

- 可能无值用 `Option<T>`（`Some(v)` / `None`）；可能失败用 `Result<T, E>`（`Ok(v)` / `Err(e)`）。
- **`?` 运算符**：遇 `Err`/`None` 自动提前向上返回，避免层层嵌套 `match`。
- **生产红线**：避免随意调用 `.unwrap()`（遇错直接 `panic` 终止当前线程或进程）。应用层推荐 `anyhow`（附带 `.context("上下文")`），库作者推荐 `thiserror`（定义强类型错误枚举）。

```rust
fn parse_port(raw: Option<&str>) -> Result<u16, String> {
    let s = raw.ok_or_else(|| "缺少端口配置".to_string())?;
    let port: u16 = s.parse().map_err(|e| format!("非法端口 {s}: {e}"))?;
    if port == 0 {
        return Err("端口不能为 0".into());
    }
    Ok(port)
}
```

### 第 13 课 `【核心必学】` `Trait` 接口与泛型（零成本多态）

| 分发方式 | 语法示例 | 运行时开销 | 适用场景 |
| --- | --- | --- | --- |
| 静态分发（泛型） | `fn run<T: Handler>(h: &T)` 或 `impl Handler` | 零（编译期单态化） | 性能敏感、编译期类型确定（体积略增） |
| 动态分发（Trait 对象） | `Vec<Box<dyn Handler>>` | 一次虚表指针间接调用 | 运行期异构集合、插件系统 |

使用 `#[derive(Debug, Clone, PartialEq, Eq, Default)]` 可让编译器自动生成常见标准 Trait 实现。

### 第 14 课 `【核心必学】` 集合、迭代器与闭包（`map/filter/collect`）

高频集合：`Vec<T>`、`HashMap<K, V>`、`HashSet<T>`、`BTreeMap<K, V>`（有序）、`VecDeque<T>`（双端队列）。

```rust
use std::collections::HashMap;

fn word_count(text: &str) -> HashMap<&str, usize> {
    let mut map = HashMap::new();
    for w in text.split_whitespace() {
        *map.entry(w).or_insert(0) += 1; // entry API 避免二次哈希查找
    }
    map
}
```

迭代器是**惰性**的，不接终止算子（`collect`、`sum`、`count`、`for_each`）不会执行；链式 `iter().filter(...).map(...).sum()` 经 LLVM 内联优化后通常与手写循环性能相当。

## 阶段四：测试、并发与异步 Tokio（第 15–19 课）

### 第 15 课 `【核心必学】` 内置单元/集成测试与基准测试

- **单元测试**：放在源码同文件底部 `#[cfg(test)] mod tests { ... }`，可直接测私有函数。
- **集成测试**：放在根目录 `tests/*.rs`，仅通过公开 API 测试库行为。
- **文档测试（Doc Test）**：`///` 注释中的代码围栏会被 `cargo test` 编译并执行，防止文档代码示例过期。
- 运行单条测试：`cargo test test_name -- --nocapture`（显示 `println!` 输出）。

### 第 16 课 `【进阶精通】` 无畏并发：`std::thread`、`Send`/`Sync` 与 Channel

- **`Send`**：值的所有权可安全跨线程转移。
- **`Sync`**：不可变引用 `&T` 可安全在多线程间共享（等价于 `&T: Send`）。
- 编译器自动阻止将非线程安全类型（如 `Rc<T>`、`RefCell<T>`）传入 `thread::spawn`。共享状态优先考虑消息传递（`std::sync::mpsc::channel` 或 `crossbeam-channel`），缩小锁临界区降低死锁概率。

```rust
use std::sync::mpsc;
use std::thread;

fn main() {
    let (tx, rx) = mpsc::channel();
    for id in 0..3 {
        let tx = tx.clone();
        thread::spawn(move || { let _ = tx.send(id * 10); });
    }
    drop(tx); // 释放原始发送端，否则接收循环永不结束！
    for val in rx { println!("收到: {val}"); }
}
```

### 第 17 课 `【进阶精通】` 异步 `async/await` 与 `Tokio` 运行时

`async/await` 适用于 **IO 密集型** 高并发服务（API 网关、反向代理、长连接、LLM 流式代理）。`Future` 在 Rust 中是惰性的，须由运行时（如 `Tokio`）驱动轮询。

**两条必守并发规则**：
1. 禁止在异步任务里直接运行阻塞操作（`std::thread::sleep`、大文件同步读盘、重 CPU 计算）：定时器换 `tokio::time::sleep`，阻塞任务丢进 `tokio::task::spawn_blocking`。
2. **禁止将 `std::sync::MutexGuard` 跨 `.await` 持有**：释放锁前先结束作用域或拷贝数据；确需跨 `.await` 持锁时改用 `tokio::sync::Mutex`。

```rust
// 错误：guard 跨越 .await，可能死锁或编译报 !Send
// let guard = state.lock().unwrap();
// do_async_io().await;

// 正确：最小化锁作用域，先取值再 drop guard
let snapshot = {
    let guard = state.lock().unwrap();
    guard.clone()
};
do_async_io(snapshot).await;
```

### 第 18 课 `【进阶精通】` 用 `axum` + `serde` 写现代高性能 Web API

`serde` 提供编译期派生序列化/反序列化，`axum`（Tokio 生态）借助类型化提取器（`State`、`Path`、`Query`、`Json`）在编译期验证路由参数签名（API 版本细节以官方最新文档为准）：

```rust
use axum::{routing::get, Json, Router};
use serde::Serialize;

#[derive(Serialize)]
struct Health { status: &'static str }

async fn health() -> Json<Health> {
    Json(Health { status: "ok" })
}

// 绑定端口请仅在需要时暴露到指定地址，生产环境配合 TLS 与鉴权
pub fn app() -> Router {
    Router::new().route("/health", get(health))
}
```

### 第 19 课 `【进阶精通】` `unsafe` 的正确打开方式

`unsafe` **不会关闭借用检查器**，它仅开放 5 项需要人工担保内存不变量的能力：
1. 解引用裸指针（`*const T` / `*mut T`）；
2. 调用 `unsafe` 函数或 C/C++ FFI；
3. 访问或修改 `static mut` 变量；
4. 实现 `unsafe trait`（如手动声明 `Send`/`Sync`）；
5. 访问 `union` 字段。

**工程规范**：将 `unsafe` 严格封装在最小私有模块内，对外暴露安全 API；每块顶部注明 `// SAFETY: ...` 前置不变量；配合 **`cargo +nightly miri test`** 检测未定义行为与悬空指针。

## 阶段五：跨界生态与求职实战（第 20–24 课）

### 第 20 课 `【进阶精通】` 用 `PyO3` 给 Python 写百倍加速原生扩展

现代 Python/AI 工具链（如 `ruff`、`uv`、`polars`、`pydantic-core`、`tokenizers`）广泛采用“Python 接口 + Rust 核心”。借助 **`PyO3` + `maturin`**：

```rust
use pyo3::prelude::*;

#[pyfunction]
fn sum_squares(n: u64) -> u64 {
    (1..=n).map(|x| x * x).sum()
}

#[pymodule]
fn fast_math(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(sum_squares, m)?)?;
    Ok(())
}
```

开发调试执行 `maturin develop --release`，即可在 Python 中直接 `import fast_math`。需注意 GIL 释放（重 CPU 计算配合 `py.allow_threads(...)`）以及 Python/Rust 边界频繁拷贝的开销。

### 第 21 课 `【核心必学】` Rust 与 WebAssembly / 嵌入式 / CLI

| 方向 | 常用生态组合 | 典型价值 |
| --- | --- | --- |
| 高速 CLI | `clap` + `rayon` + `indicatif` | 单文件分发、多核并行处理大文件 |
| 浏览器 WebAssembly | `wasm-bindgen` + `wasm-pack` | 前端执行音视频/压缩/密码学热路径 |
| 现代嵌入式 | `embassy` / `embedded-hal`（`no_std`） | 无 OS 异步驱动 STM32 / ESP32 |
| 跨平台桌面 | `Tauri` | Rust 后端 + 系统原生 WebView，安装包小 |

### 第 22 课 `【核心必学】` 依赖审计与供应链安全

- **版本锁定**：二进制应用提交 `Cargo.lock` 保证可复现构建；开源库一般不提交。
- **漏洞与许可证检查**：CI 中定期运行 **`cargo audit`**（扫描 RustSec 漏洞库）与 **`cargo deny`**（校验许可证、禁止重复版本与恶意源）。
- **轻量安全容器构建**：多阶段 Docker 构建 + `musl` 静态链接或 `distroless` 运行镜像，降低镜像体积与攻击面。

```dockerfile
FROM rust:1-alpine AS builder
RUN apk add --no-cache musl-dev
WORKDIR /app
COPY . .
RUN cargo build --release

FROM scratch
COPY --from=builder /app/target/release/my_app /my_app
ENTRYPOINT ["/my_app"]
```

### 第 23 课 `【求职考证】` Rust 面试高频题与学习避坑

- **高频考点**：所有权三原则与 Move/Copy、借用规则与 NLL、`String` vs `&str`、生命周期省略、`Option`/`Result` 与 `?`、`Rc/Arc/RefCell/Mutex` 选型、`Send`/`Sync`、`dyn` vs 泛型、`async` 跨 `.await` 持锁风险。
- **推进策略**：原型期若遇复杂借用报错超过 15 分钟，可先用拥有所有权类型或 `.clone()` 跑通语义与测试，再依据性能测量与 `cargo clippy` 提示逐步改为零拷贝借用。

### 第 24 课 `【进阶精通】` 毕业小项目：并发日志关键词检索器（`minigrep` 进阶版）

```text
命令行参数 (clap) ──► 遍历文件 (walkdir) ──► 多核并行检索 (rayon) ──► 安全输出 (BufWriter)
```

验收要求：
1. 支持 `--pattern`、`--path`、`--ignore-case` 参数及清晰的 `--help` 输出；
2. 非 UTF-8 文件或无权限目录用 `Result` 优雅跳过并向 `stderr` 打印原因（零 `.unwrap()` 崩溃）；
3. 至少 5 条单元测试覆盖大小写、空文件、无命中、正则/字面匹配与错误路径；
4. 通过 `cargo clippy --all-targets -- -D warnings` 与 `cargo fmt --check`。

## 附录

### 附录 A Rust 核心类型与工具速查表

| 符号/工具 | 用途 |
| --- | --- |
| `String` / `&str` | 堆上拥有所有权文本 / 借用只读切片 |
| `Vec<T>` / `&[T]` | 动态数组 / 数组只读视图 |
| `Option<T>` / `Result<T, E>` | 可空与错误处理建模 |
| `Arc<Mutex<T>>` | 多线程安全共享可变状态 |
| `cargo check` / `cargo clippy` | 快速类型借用检查 / 静态体检建议 |
| `cargo fmt` / `cargo test` | 自动格式化 / 单元、集成、文档测试 |
| `cargo audit` / `cargo deny` | 依赖安全漏洞与许可证审计 |

### 附录 B 新手 6 大高频编译报错速查

1. **`E0382 value borrowed here after move`**：前面已转移所有权，改传 `&val` 或 `.clone()`。
2. **`E0499 / E0502 cannot borrow as mutable`**：缩减不可变/可变借用作用域，或先读完再改。
3. **`E0596 cannot borrow as mutable`**：漏写 `let mut`。
4. **`E0106 missing lifetime specifier`**：返回引用未关联输入引用生命周期 `'a`（或改返回 `String`）。
5. **Windows `linker link.exe not found`**：安装 Visual Studio C++ Build Tools（MSVC）。
6. **运行时 `panic`**：排查 `.unwrap()` / 数组越界，改用 `?`、`match`、`get()`。

## 附录 C：可直接用 `cargo run` 验证的 Rust 核心模板

### 1. 所有权、借用与 `Result` `?` 错误传播

```rust
use std::fs;
use std::io;

fn count_non_empty_lines(path: &str) -> Result<usize, io::Error> {
    let content = fs::read_to_string(path)?;
    Ok(content.lines().filter(|l| !l.trim().is_empty()).count())
}

fn main() {
    match count_non_empty_lines("Cargo.toml") {
        Ok(n) => println!("有效行数: {n}"),
        Err(e) => eprintln!("读取失败: {e}"),
    }
}
```

### 2. `enum` + `match` 状态机

```rust
enum Job { Pending, Done(u32), Failed(String) }

fn summarize(j: &Job) -> String {
    match j {
        Job::Pending => "排队中".into(),
        Job::Done(ms) => format!("完成，耗时 {ms}ms"),
        Job::Failed(err) => format!("失败：{err}"),
    }
}
```

### 3. 日常 Cargo 检查命令

```bash
cargo check           # 快速检查类型与借用
cargo clippy          # 静态代码质量建议
cargo fmt             # 自动统一官方格式
cargo test            # 执行全部单测与文档测试
```

### 附录 D：可运行阶梯实验与验收指南（含失败路径）

#### D1 诚实证据边界声明

- **本机探测：`rustc` / `cargo` 均 NOT FOUND → 本附录 Rust 代码是依据 Rust 官方公开语法编写的静态示例，未在本机编译运行**。错误码 `E0382`/`E0499`/`E0502`/`E0106` 与具体文案以 Rust 官方文档和 `rustc --explain` 为准。
- 未伪造编译输出或 `cargo test` 结果；安装工具链后可运行 `rustc --explain E0382` 查看完整解释。本课 `prereq_level=需先修`。零原始 LaTeX。

#### D2 阶梯实验（4 个递进：Move → 借用冲突 → 生命周期 → Result/?）

**实验 1：所有权 Move 报错 `E0382`**

```rust
fn main() {
    let s = String::from("hello");
    let t = s;                       // 所有权从 s 移到 t
    println!("{}", s);               // ✗ error[E0382]: borrow of moved value: `s`
    println!("{}", t);
}
```

**修复方向**：① `let t = s.clone();`（深拷贝堆数据）；② `let t = &s;`（只读借用）；③ 函数参数改为 `&str`/`&String` 不夺取所有权。
**失败路径**：循环内消费 `Vec` 下一轮继续使用会触发同错；数值/布尔等 `Copy` 类型不会 Move。

**实验 2：可变/不可变借用冲突 `E0499` / `E0502`**

```rust
// E0499: 同一时刻不可存在两个活跃可变借用
fn main() {
    let mut s = String::from("hello");
    let r1 = &mut s;
    let r2 = &mut s;                 // ✗ error[E0499]
    println!("{}, {}", r1, r2);
}
```

```rust
// E0502: 不可变借用活跃时不可可变借用
fn main() {
    let mut s = String::from("hello");
    let r1 = &s;
    s.push_str(" world");            // ✗ error[E0502]
    println!("{}", r1);
}
```

**修复方向**：缩短借用作用域，先读完再改；单线程内部可变场景可评估 `RefCell`（有运行时 panic 风险）；遍历集合同时修改可改为收集后统一写入。

**实验 3：生命周期标注 `E0106`**

```rust
// ✗ 返回引用来源不明确
fn longest(x: &str, y: &str) -> &str {      // error[E0106]: missing lifetime specifier
    if x.len() > y.len() { x } else { y }
}
// ✓ 标注 'a：返回引用寿命不超过 x 与 y 中较短者
fn longest<'a>(x: &'a str, y: &'a str) -> &'a str {
    if x.len() > y.len() { x } else { y }
}
```

**失败路径**：返回局部变量引用会触发悬空错误 `E0515`（不可靠 `'static` 强行绕过）；若无需返回借用，直接返回拥有所有权的 `String`。

**实验 4：`Result<T, E>` / `?` 错误传播 vs `.unwrap()` panic**

```rust
use std::num::ParseIntError;

fn parse_add_one(s: &str) -> Result<i32, ParseIntError> {
    let n: i32 = s.parse()?;       // 出错自动返回 Err(e)
    Ok(n + 1)
}

fn main() {
    match parse_add_one("abc") {
        Ok(v) => println!("{}", v),
        Err(e) => eprintln!("错误: {}", e),
    }
    let _n: i32 = "abc".parse::<i32>().unwrap(); // ✗ 运行时 panic
}
```

**失败路径**：使用 `?` 的函数须返回 `Result`/`Option`（否则 `E0277`）；不可随意 `let _ = res;` 静默吞错。

#### D3 常见翻车排查表

| 症状 | 根因 | 排查方法 | 正确修复 |
| --- | --- | --- | --- |
| `E0382 borrow of moved value` | 赋值/传参发生 Move | 查看编译器 `value moved here` | 改借用 `&`/`&mut` 或 `.clone()` |
| `E0499` 多重可变借用 | 同时活跃两个 `&mut` | 查两个引用的最后使用点 | 缩小作用域，顺序使用 |
| `E0502` 读写借用冲突 | `&` 活跃期间发生 `&mut` | 查 `println!` 等读点位置 | 先完成读取再写入 |
| `E0106 missing lifetime` | 返回引用无来源约束 | 检查函数签名 | 显式 `<'a>` 或返回 `String` |
| 输入异常即 `panic` | 滥用 `.unwrap()` | 全仓检索 `.unwrap()` | 改 `?`、`match`、`unwrap_or_default` |
| `?` 报类型不兼容 | 返回类型非 `Result`/`Option` | 检查函数返回签名 | 改为 `Result<T, E>` 或 `Option<T>` |

#### D4 验收问答（4 题，先想再展开）

<details>
<summary>1. `let s=String::from("hi"); let t=s; println!("{}",s);` 报什么错？怎么修？</summary>
报 <code>E0382 borrow of moved value</code>（<code>String</code> 赋值发生 Move）。可改 <code>s.clone()</code>、借用 <code>&s</code> 或将函数入参改为 <code>&str</code>。<code>i32</code> 等 <code>Copy</code> 类型不会 Move。
</details>

<details>
<summary>2. `E0499` 和 `E0502` 的触发条件与核心规则是什么？</summary>
<code>E0499</code> 为同一时刻两个 <code>&mut</code>；<code>E0502</code> 为已有活跃 <code>&</code> 时又发起 <code>&mut</code>。核心规则：同一作用域只允许多个只读借用或单一可变借用，互斥共存。
</details>

<details>
<summary>3. 为什么 `fn longest(x:&str,y:&str)->&str` 触发 `E0106`？</summary>
返回引用可能来自 <code>x</code> 或 <code>y</code>，省略规则无法自动推断，须显式加 <code>&lt;'a&gt;</code> 声明返回引用寿命不超过较短输入。生命周期不延长存活期。
</details>

<details>
<summary>4. `?` 与 `.unwrap()` 差异及 `?` 使用条件？</summary>
<code>?</code> 遇错提前向调用方返回 <code>Err/None</code>；<code>.unwrap()</code> 直接 panic。<code>?</code> 仅可用于返回兼容 <code>Result</code>/<code>Option</code> 的函数内。
</details>

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. **先通语义再抠零拷贝**：初学遇复杂借用冲突时，先用拥有所有权类型或 `.clone()` 跑通测试，确认热点后再优化为借用。
2. **错误传播与异步安全**：生产代码严控 `.unwrap()`，应用层配 `anyhow`、库配 `thiserror`；`async` 中严禁让 `std::sync::MutexGuard` 跨 `.await`。
3. **借力官方静态检查**：每次提交前执行 `cargo clippy --all-targets` 与 `cargo fmt --check`。

### 二、常见问题排查顺序
1. 借用报错 → 看编译器标出的首次借用点与最后使用点 → 调整作用域或拆分函数；
2. 异步卡死 → 搜索 `.await` 前持有的同步锁与 `std::thread::sleep`；
3. 生产崩盘 → 全局检索 `unwrap(`、`expect(` 与直接下标 `[i]`（改 `.get(i)`）。

### 三、随身工具箱
- `cargo clippy` + `cargo fmt`（静态建议与格式化）
- `cargo-nextest` / `cargo-audit` / `cargo-deny`（并行测试与供应链审计）
- `cargo-flamegraph` / `miri`（性能火焰图与 `unsafe` UB 检测）

> **组合口诀**：清晰建模所有权与状态枚举 → 编译前过 `clippy` → `test` + `audit` +（含 `unsafe` 时）`miri` 把关。


### 精通级毕业验收项目与交付标准（Rust 与内存安全系统开发实战）

- **综合实战任务**：用本课语言实现一个小型可编译、可测、带清晰内存/错误边界的命令行工具。要求用大白话准确解释本课核心概念并能独立演示。
- **安全与边界红线**：锁定工具链版本并记录跨平台差异。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 开启严格编译/静态检查零高危告警，能解释关键数据结构与复杂度代价 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只抄语法片段能跑就行，遇到空指针、越界或并发竞争就崩 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
