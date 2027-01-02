# TypeScript 零基础到类型体操与工程实战

> **一分钟学习坐标**
> - **现行基线**：使用当前稳定 TypeScript 与 Node.js LTS；新项目开启 strict，并在运行时仍做输入校验。
> - **主线范围**：类型检查链路 → 结构化类型 → 泛型与条件类型

> **前置知识与本课定位**：前置课程 [《HTML5 + CSS3 + JavaScript 前端全链路》](../html-css-js-foundation/HTML_CSS_JS_零基础到实战教程.html)。掌握纯净 TS 后，衔接 React / Vue / Node.js / 小程序 / Cocos / 鸿蒙 ArkTS 均无语言门槛。
>
> **版本基线**：`TypeScript 5.x（编译选项、类型推导增强、Node.js 原生类型擦除支持与新语法随主版本演进，以官方最新文档为准）`；官方文档：https://www.typescriptlang.org/docs/
>
> **主流开发工具 / IDE**：**VS Code**（内置 TS 语言服务，推荐搭配 ESLint / Prettier 扩展）或 **WebStorm**，配合 **Node.js LTS + pnpm + Vite**。勿用系统记事本编写代码。














## 第一部分：理解 TS 本质与基础类型

### 第 1 课 TS 是编译期消失的类型护栏

零基础导读：TypeScript 是在 JavaScript 上增加静态类型检查的语言，用接口、联合、泛型和收窄在运行前说明数据可能长什么样。它像物流发货前的检验闸门，包裹若少了必需字段或形状不符就在装车前报警，但闸门不保证里面的事实永远正确。

接接口时把返回数据写清为“成功结果或带错误码的失败结果”，先缩小分支再读取字段，就能少掉一串 undefined 报错。把变量全写成 any 只是关掉警报，不会让数据变安全；通过编译也不代表服务器、JSON 或用户输入已经可信。

#### 0. 零基础先装环境（Node.js + VS Code + TypeScript）

TypeScript（`.ts`）浏览器**不能直接运行**，必须先由编译器 `tsc` 翻译成普通 JavaScript（`.js`）才能跑。动手前先装好 **Node.js 22 LTS** 和免费编辑器 **VS Code**（自带最佳 TS 补全）。

```bash
# Windows（PowerShell）
winget install OpenJS.NodeJS.LTS

# macOS（Homebrew）
brew install node@22

# Linux（Ubuntu / Debian 建议用 nvm 或 NodeSource 装 22 LTS）
node -v && npm -v

# 在英文路径新建练习文件夹并初始化 TypeScript
mkdir ts-demo && cd ts-demo
npm init -y
npm install -D typescript
npx tsc --init
npx tsc --version
```

- **验证方式**：终端打印出 `Version 5.x.x` 且目录里生成 `tsconfig.json`，说明环境就绪；在 VS Code 打开 `ts-demo` 文件夹，写错类型就会立刻出现红色波浪线。
- **最常见报错**：Windows PowerShell 运行 `npx` 报“禁止运行脚本” → 改用普通 `cmd` 命令提示符，或在管理员 PowerShell 执行 `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser`。

#### 1. 类型护栏：概念来路与适用边界

##### 1.1 类型护栏：版本与演进

**TypeScript** 是 Microsoft 在 2012 年发布的 JavaScript 超集，由 Anders Hejlsberg 主导设计。

它在 JavaScript 语法上加入静态类型、接口、泛型和模块检查。

名字里的 Type 指类型系统，Script 仍指脚本语言。

##### 1.2 类型护栏：运行机制与判断

浏览器不会直接运行 `.ts` 文件：`tsc` 先把类型擦除并生成 `.js`，运行时依然是 JavaScript。

| 年份 | 版本能力 | 当下用途 |
| :--- | :--- | :--- |
| 2012 | 1.0 发布 | 给大型 JavaScript 项目补编译期约束 |
| 2018–2020 | 条件类型、映射类型、`satisfies` 前后演进 | 类型库、框架与 SDK 成为主流 |
| 2026 | 5.x 稳定线与原生编译器演进并行 | 新项目锁定编译器版本、CI 与编辑器一致 |

##### 1.3 类型护栏：做法、误区与边界

TypeScript 管编译期，Zod、Valibot 等运行时校验管外部输入。

两者职责不同：把接口响应只写成 `interface`，并不能阻止后端真的返回空值。

#### 2. 第一个类型检查

创建 `src/price.ts`，明确定义输入和返回值：

```ts
type Money = { cents: number; currency: "CNY" | "USD" };

export function addCoupon(price: Money, discount: Money): Money {
  if (price.currency !== discount.currency) {
    throw new Error("currency mismatch");
  }
  return { cents: price.cents - discount.cents, currency: price.currency };
}
```

在新项目中开启严格模式并做无输出检查：

```bash
npx tsc --init
npx tsc --noEmit --strict src/price.ts
```

**验证点**：把 `currency` 改成 `"EUR"` 或在 `addCoupon` 中漏掉 `currency`，编译器应立即拒绝，而不是等页面运行时才出错。

#### 3. 类型层、编译层与运行层

| 层次 | 例子 | 何时消失或执行 |
| :--- | :--- | :--- |
| **类型层** | `type`、`interface`、泛型参数 | 编译后擦除 |
| **语法层** | 枚举替代方案、模块导入、可选链 | 编译为目标 JS |
| **运行层** | `if` 判断、Schema 解析、异常处理 | Node.js 或浏览器真正执行 |

类型越贴近数据边界越有用。

公共函数适合写精确输入输出；内部临时变量不必堆满复杂类型。

类型体操只解决编译期推导问题，不能替代测试、日志和运行时校验。

#### 4. 常见报错与排查

- **`TS2322: Type 'string' is not assignable to type 'number'`**：先查值的来源和单位，不要把 `any` 当修复；必要时显式转换并验证范围。
- **`TS2339: Property ... does not exist`**：多为联合类型没有收窄。先写类型守卫或 `switch`，再访问成员。
- **`Cannot find module`**：确认 `moduleResolution`、路径别名、`baseUrl` 与构建器解析规则一致；还要检查类型声明是否被包含进 `tsconfig.json`。

**大白话定义**：TypeScript 不是在全新虚拟机里运行的独立语言，而是给 JavaScript 加上的**施工质检仪**，在写代码和打包前，编译器把拼错的属性名、传错的参数类型、未处理的空值标红拦截；编译输出为浏览器/Node.js 执行的 JS 时，**全部类型标注被完全擦除，零运行时性能损耗**。

| 维度 | 静态类型（TS 编译期） | 动态运行（JS 运行期） |
| :--- | :--- | :--- |
| **检查时机** | 编辑与 `tsc` 构建阶段 | 代码真正执行到该行时 |
| **是否拦截后端脏 JSON** | **否**（类型已被擦除） | 必须靠 Zod / 手写守卫校验 |
| **重命名字段重构安全性** | 全局精确引用定位与报错 | 依赖文本搜索，极易漏改 |
| **运行时体积开销** | 零（`interface`/`type` 完全消失） | 无额外开销 |

```ts
// 编译前（TS 源码）
interface Greeting {
  text: string;
}
function greet(name: string): Greeting {
  return { text: `你好，${name.toUpperCase()}` };
}
console.log(greet("alice").text); // 预期输出：你好，ALICE
// greet(123); // TS2345: Argument of type 'number' is not assignable to parameter of type 'string'.
```

```js
// 编译后（输出的纯 JS ， 所有 interface 与 :string/:Greeting 彻底消失）
function greet(name) {
  return { text: `你好，${name.toUpperCase()}` };
}
console.log(greet("alice").text);
```

```bash
# TypeScript 零基础到类型体操与工程实战
pnpm init
pnpm add -D typescript tsx
npx tsc --init          # 生成 tsconfig.json
npx tsx src/hello.ts    # 直接执行单个 TS 文件验证逻辑
npx tsc --noEmit        # 全项目类型门禁检查
```

**错误写法 vs 正确写法**：给 `fetch("/api/user")` 返回值强写 `: Promise<User>` 并不具备运行时防护力；后端若意外返回 `age: null`，线上仍会崩溃。外部接口响应必须在入口边界执行运行时校验。

#### 5. TypeScript 编译架构与运行时关系

```text
源码 (.ts / .tsx) ──► tsc 类型检查（编译期拦截错误）
                            │
                            ▼
                擦除全部类型注解 ──► 输出纯 JS (.js) ──► 浏览器 / Node.js 运行
                                                            │
                                                            ▼
                                     外部 JSON / 表单输入 ──► Zod / 类型守卫（运行期防线）
```

#### 5 分钟跟练小任务（亲眼看 TypeScript 抓错）

- 1. 在刚建好的 `ts-demo` 里新建 `demo.ts`，写入：`let age: number = 18; age = "十八";`。
- 2. 终端执行 `npx tsc --noEmit`。
- 3. 把 `"十八"` 改回 `20` 再跑一次。
- **预期输出**：第一次报错 `Type 'string' is not assignable to type 'number'`；第二次**零报错安静退出**。

### 第 2 课 开启 `strict: true` 与 `tsconfig.json` 基线

`tsconfig.json` 决定编译器严格度与模块解析规则。

新项目从第一天开启 **`"strict": true`**（同步启用 `strictNullChecks`、`noImplicitAny`、`strictFunctionTypes`、

- `strictBindCallApply` 等）及 **`"noUncheckedIndexedAccess": true`**（数组/字典索引访问结果自动包含 `undefined`）。

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "ESNext",
    "moduleResolution": "Bundler",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "verbatimModuleSyntax": true,
    "noImplicitOverride": true,
    "isolatedModules": true,
    "skipLibCheck": true,
    "noEmit": true
  },
  "include": ["src"]
}
```

| 常用 `compilerOptions` | 作用与取舍 |
| :--- | :--- |
| `strict: true` | 打开核心严格检查家族，杜绝隐式 `any` 与忽略 `null/undefined` |
| `noUncheckedIndexedAccess: true` | `arr[99]` 或 `dict[key]` 类型含 `undefined`，防越界崩溃 |
| `exactOptionalPropertyTypes: true` | 区分“属性未传”与“显式传 `undefined`”（高严格库推荐，老项目谨慎启用） |
| `verbatimModuleSyntax: true` | 强制纯类型使用 `import type` / `export type`，契合 Vite/esbuild |
| `isolatedModules: true` | 确保每个文件可被单文件转译器（Babel/SWC/esbuild）安全编译 |
| `skipLibCheck: true` | 跳过 `node_modules/**/*.d.ts` 内部冲突报错，显著加速 `tsc` |
| `noEmit: true` | 仅做全量类型检查，产物交由 Vite / Next.js 等工具链输出 |

**多端工程常见拆分**：大型前端仓库通常将配置拆为 `tsconfig.base.json`（公共严格项）、`tsconfig.app.json`（含 `DOM` lib，覆盖 `src/`）与 `tsconfig.node.json`（不含 `DOM`，覆盖 `vite.config.ts` 与脚本）。

```bash
# TypeScript 零基础到类型体操与工程实战
npx tsc --noEmit
```

**易踩坑**：关闭 `strict` 虽然初期少看红线，但后续补齐时会一次性涌出成百上千处空值隐患；改完公共类型后若未跑 `npx tsc --noEmit`，其他未打开文件里的报错会直接阻断构建。

#### 1. 开启 strict：概念来路与适用边界

TypeScript 5.x 已成为长期使用基线，2026 年还要关注 **TypeScript 6 与 TypeScript 7** 的演进：

官方路线会把编译器与语言服务性能、模块解析和配置兼容作为重点，但具体新特性、默认开关和发布状态变化很快，必须以 typescriptlang.org 的 release notes 与项目实际安装版本为准。

不要把网上文章里的 `6.x.y`、`7.x.y` 补丁号抄进课程或 `package.json`，也不要假设 TypeScript 7 与所有 ESLint、Vite、测试框架和旧 `.d.ts` 包天然兼容。

项目应把 `typescript` 固定在 `devDependencies` 或锁文件里，用 `npx tsc --version` 查看实际编译器；`tsconfig.json` 的 `strict`、`target`、`moduleResolution` 与 `types` 要逐项审查。

升级 6/7 时先让类型检查在 CI 中通过，再处理新诊断、废弃选项、构建工具链和编辑器语言服务差异；大型 monorepo 可以先按包分批启用，而不是一次性全仓切换。

类型正确性最终靠编译器、测试和运行时校验共同证明，版本号本身不提供安全保障。

### 第 3 课 基础类型与 `unknown` 替代 `any`

| 类型 | 含义 | 常见误区 |
| :--- | :--- | :--- |
| `string` / `number` / `boolean` | 小写原始类型 | 误用大写包装对象 `String` / `Number` / `Boolean` |
| `bigint` / `symbol` | 大整数 / 唯一键 | `bigint` 与普通 `number` 不能直接混算 |
| `null` / `undefined` | 显式空值 / 未初始化或缺失 | `strictNullChecks` 下不可赋给 `string` |
| `object` | 任意非原始值（数组、对象、函数） | 无法直接访问具体属性，需配合收窄 |
| `{}` | 除 `null`/`undefined` 外的**几乎所有值**（含数字 `42`！） | 常被误解为“空对象”；空对象应写 `Record<string, never>` |
| `any` | 禁用所有类型检查并向下游传染 | 令重命名、补全与安全防线全部失效 |
| `unknown` | 安全顶层类型，使用前必须先收窄 | 最适合承接 `JSON.parse`、`catch (err)` 与外部响应 |

```ts
// 错误：使用 any，运行时传数字直接抛出 raw.trim is not a function
function badUpper(raw: any): string {
  return raw.trim().toUpperCase();
}

// 正确：使用 unknown + 类型收窄
function safeUpper(input: unknown): string {
  if (typeof input === "string") {
    return input.trim().toUpperCase();
  }
  return "非字符串输入";
}
console.log(safeUpper("  hello ")); // 预期：HELLO
console.log(safeUpper(404));        // 预期：非字符串输入

// 正确：catch 子句默认即为 unknown（useUnknownInCatchVariables 随 strict 开启）
function formatError(err: unknown): string {
  if (err instanceof Error) return err.message;
  if (typeof err === "string") return err;
  return "未知错误";
}
```

**工程规则**：除极少数底层互操作代码并附说明注释外，业务层一律**用 `unknown` 替代 `any`**。

### 第 4 课 `type` vs `interface` 与结构化类型系统

| 能力 | `interface` | `type` |
| :--- | :--- | :--- |
| 描述对象形状与类实现（`implements`） | 支持 | 支持 |
| 原始类型别名 / 联合 `A | B` / 元组 `[number, string]` | 不支持 | **支持** |
| 映射类型 / 条件类型 / 模板字面量类型 | 不支持 | **支持** |
| 同名自动合并（Declaration Merging） | 支持（易引发意外合并） | 不支持（重名立即报错） |

**核心机制：结构化类型（Structural Typing / 鸭子类型）**：

TS 按“形状是否兼容”判定类型，而非类名或接口名是否相同：

```ts
interface Point2D { x: number; y: number }
interface Coord { x: number; y: number; z?: number }

function distance(p: Point2D): number {
  return Math.hypot(p.x, p.y);
}

const c: Coord = { x: 3, y: 4, z: 12 };
console.log(distance(c)); // 合法！c 满足 Point2D 所需全部属性

// 额外属性检查（Excess Property Checking）：直接传对象字面量会拦截拼写错的多余键
// distance({ x: 3, y: 4, z: 12 }); // TS2353: 'z' does not exist in type 'Point2D'.
```

```ts
interface User {
  readonly id: string; // 只读主键，防止业务层误修改
  name: string;
  email?: string;      // 可选属性
}
type Role = "admin" | "member" | "guest";
type UserWithRole = User & { role: Role };

const u: UserWithRole = { id: "u1", name: "周明", role: "admin" };
console.log(u.name, u.role); // 预期：周明 admin
```

**团队约定**：对象契约与需扩展第三方声明（如扩展 `Window`）用 `interface`；其余场景统一用 `type`（重名即报错，更易排查）。

### 第 5 课 联合类型、可辨识联合与 `satisfies`

避免使用“全可选布尔袋”表达互斥状态，否则会出现 `{ loading: true, error: "超时", data: user }` 等非法组合：

```ts
// 错误：允许同时出现 loading、error、data，处处都要猜哪个字段有效
interface BadState<T> {
  loading: boolean;
  error?: string;
  data?: T;
}

// 正确：可辨识联合（Discriminated Union），用固定字面量字段区分互斥分支
type ApiRes<T> =
  | { status: "loading" }
  | { status: "success"; data: T }
  | { status: "error"; message: string };

function renderUser(res: ApiRes<{ name: string }>): string {
  if (res.status === "loading") return "加载中";
  if (res.status === "success") return `用户：${res.data.name}`;
  return `错误：${res.message}`;
}
console.log(renderUser({ status: "success", data: { name: "陈林" } })); // 预期：用户：陈林
```

**`satisfies` 操作符（既验形状又保精确字面量推导）**：

```ts
type ThemeToken = string | [number, number, number];
// 若直接写 const palette: Record<string, ThemeToken> = ...，会丢失键名补全与具体值类型
const palette = {
  primary: "#2563eb",
  muted: [100, 116, 139],
} satisfies Record<string, ThemeToken>;

console.log(palette.primary.toUpperCase()); // 编译器确知它是 string，无需额外收窄
console.log(palette.muted[0]);              // 编译器确知它是 number[]
```

**关键条件**：判别字段必须使用**字面量类型**（如 `"loading"` / `true` / `false`），写成宽泛的 `string` 无法触发自动收窄。

### 第 6 课 类型断言 `as`、非空 `!` 与安全 `JSON.parse`

`as Target` 和 `obj!.prop` **只关闭编译器告警，不改变运行时真实值**。

如果目标节点不存在或字段缺失，生产环境立即抛出 `TypeError`。

```ts
// 错误：非空断言与盲目强转，DOM 变动时直接白屏
// const btn = document.querySelector("#submit")! as HTMLButtonElement;
// btn.disabled = false;

// 正确：运行时 instanceof 收窄，零断言
function bindSubmit(el: Element | null): void {
  if (!(el instanceof HTMLButtonElement)) {
    console.warn("未找到提交按钮，跳过绑定");
    return;
  }
  el.disabled = false;
}

// 实用封装：标准库 JSON.parse 返回 any，外包一层强制返回 unknown 堵住漏网之鱼
function parseJsonSafe(raw: string): unknown {
  return JSON.parse(raw) as unknown;
}
```

**高危警报**：双重断言 `x as unknown as Target` 仅限底层桥接且须写明契约依据，业务代码禁止使用。

## 第二部分：函数、泛型与类型收窄

### 第 7 课 函数签名、重载、`void` 与 `never`

- **`void`**：函数不返回有效业务值（调用方不应依赖返回值）。
- **`never`**：函数永远不会正常结束（必抛异常 / 死循环），或 `switch` 分支已全部穷尽后的剩余类型。

```ts
type OrderStatus = "pending" | "paid" | "cancelled";

function labelOf(s: OrderStatus): string {
  switch (s) {
    case "pending":   return "待支付";
    case "paid":      return "已支付";
    case "cancelled": return "已取消";
    default: {
      const _exhaustive: never = s; // 新增状态如 "refunded" 漏改此处，编译即报错
      return _exhaustive;
    }
  }
}
console.log(labelOf("paid")); // 预期：已支付
```

**函数重载 vs 联合参数**：仅当“不同入参组合严格决定不同返回值类型”时才使用重载，其余场景优先联合参数：

```ts
// 重载示例：传 string 返回 string，传 string[] 返回 number
function measure(input: string): number;
function measure(input: readonly string[]): number[];
function measure(input: string | readonly string[]): number | number[] {
  return typeof input === "string" ? input.length : input.map((s) => s.length);
}
const len = measure("ts");         // 精确推导为 number
const lens = measure(["a", "bb"]); // 精确推导为 number[]
console.log(len, lens);            // 预期：2 [1, 2]
```

**规则**：可选参数（`a?: number`）必须位于必填参数之后；对外导出的公共函数建议显式标注返回类型，防止内部修改意外波及调用方。

### 第 8 课 类型收窄 5 招：`typeof`、`in`、`instanceof`、`is` 与 `asserts`

| 收窄方式 | 适用场景 | 示例 |
| :--- | :--- | :--- |
| `typeof` | 原始类型 | `typeof v === "string"`（注意 `typeof null === "object"`） |
| `instanceof` | 类与内置对象实例 | `err instanceof Error`、`el instanceof HTMLInputElement` |
| `in` | 按独有属性区分对象联合 | `"bark" in pet` |
| 类型谓词 `v is T` | 外部 JSON / 复杂结构运行时验证 | `function isUser(v: unknown): v is User` |
| 断言函数 `asserts v is T` | 条件不满足直接抛错，后续代码自动缩窄 | `assertNonNull(user, "用户不存在")` |

```ts
interface Cat { meow(): void }
interface Dog { bark(): void }

function isCat(pet: unknown): pet is Cat {
  return (
    typeof pet === "object" &&
    pet !== null &&
    "meow" in pet &&
    typeof (pet as Record<string, unknown>).meow === "function"
  );
}

function assertNonEmpty(val: string | null | undefined, label: string): asserts val is string {
  if (!val || val.trim() === "") throw new Error(`${label} 不能为空`);
}

function play(pet: Cat | Dog | string): void {
  if (typeof pet === "string") return console.log("名字:", pet);
  if (isCat(pet)) return pet.meow();
  pet.bark();
}
play("橘猫"); // 预期：名字: 橘猫
```

**真值收窄陷阱**：`if (count)` 会把合法的数字 `0` 和空字符串 `""` 一并排除。

判断可选数字/字符串是否存在时，优先显式写 `if (count !== undefined)`。

自定义类型守卫返回 `true` 时编译器无条件采信，必须逐项核验字段类型。

### 第 9 课 泛型基础（一次编写，保留完整类型）

泛型 `<T>` 是类型层的参数：输入决定输出类型，避免为不同数组/响应体重复编写逻辑或退化为 `any`。

```ts
// 单参数泛型
function firstItem<T>(list: readonly T[]): T | undefined {
  return list[0];
}
const n = firstItem([10, 20, 30]); // 自动推导为 number | undefined
const s = firstItem(["ts", "js"]); // 自动推导为 string | undefined
console.log(n, s?.toUpperCase());  // 预期：10 TS

// 泛型接口与默认类型参数：分页响应标准建模
interface PageResult<T = unknown> {
  items: T[];
  total: number;
  page: number;
}
function mapPage<T, U>(page: PageResult<T>, fn: (item: T) => U): PageResult<U> {
  return { ...page, items: page.items.map(fn) };
}
const numPage: PageResult<number> = { items: [1, 2, 3], total: 3, page: 1 };
console.log(mapPage(numPage, (x) => x * 10)); // 预期：{ items: [10, 20, 30], total: 3, page: 1 }
```

**实践要点**：绝大多数场景交由编译器自动推导 `<T>`；仅在空数组 `firstItem<string>([])` 或显式限定返回结构时手写类型实参。

#### 1. 一次编写，保留完整类型：核心结构与关键关系

`keyof T` 提取对象类型的所有合法键联合；`K extends keyof T` 将 `K` 限制在 `T` 的真实属性名集合内；索引访问类型 `T[K]` 与 `Arr[number]` 则提取属性或数组元素的精确类型：

```ts
function getProp<T, K extends keyof T>(obj: T, key: K): T[K] {
  return obj[key];
}
const book = { title: "TS 实战", pages: 320 };
const pages = getProp(book, "pages"); // 精确推导为 number
// getProp(book, "pagse"); // TS2345: Argument of type '"pagse"' is not assignable
console.log(pages + 10); // 预期：330

// 从只读数组字面量直接提取元素联合类型（零重复定义）
const ROLES = ["admin", "editor", "viewer"] as const;
type Role = (typeof ROLES)[number]; // "admin" | "editor" | "viewer"

interface User { id: string; role: Role; tags: string[] }
type UserTag = User["tags"][number]; // string
```

**概念区分**：泛型约束里的 `A extends B` 含义是 **“A 可赋值给 B（至少满足 B 的结构）”**，不等同面向对象类继承。

#### 2. 内置工具类型全景与 `StrictOmit`

从单一源模型派生 DTO，避免复制多份 `interface` 导致字段失步：

| 工具类型 | 含义 | 典型用途 |
| :--- | :--- | :--- |
| `Partial<T>` / `Required<T>` | 全可选 / 全必填 | 局部更新 PATCH / 补全默认选项 |
| `Readonly<T>` | 全部属性只读 | 不可变状态快照 |
| `Pick<T, K>` / `Omit<T, K>` | 挑选 / 剔除指定属性 | 摘要卡片 / 对外 DTO 隐藏 `passwordHash` |
| `Record<K, V>` | 键值映射字典 | 状态文案表 / 计数 Map |
| `Exclude<T, U>` / `Extract<T, U>` | 从联合中剔除 / 保留成员 | 从 `"a" | "b" | "c"` 中筛掉 `"c"` |
| `NonNullable<T>` | 剔除 `null` 与 `undefined` | 清洗可空返回值 |
| `Parameters<F>` / `ReturnType<F>` | 提取函数参数元组 / 返回类型 | 包装高阶函数与复用返回结构 |
| `Awaited<T>` | 递归解包 `Promise` | 提取 `async` 函数最终结果类型 |

```ts
interface User { id: string; name: string; passwordHash: string; age: number }

// 修复 Omit 拼错键名不报错的暗坑：约束 K 必须是 keyof T 的子集
type StrictOmit<T, K extends keyof T> = Omit<T, K>;

type PublicUser = StrictOmit<User, "passwordHash">;
// type Bad = StrictOmit<User, "password">; // 立即报错！杜绝敏感字段意外泄露
type UpdateUserDTO = Partial<Pick<User, "name" | "age">>;
type RoleCountMap = Record<"admin" | "member", number>;

const patch: UpdateUserDTO = { name: "新昵称" };
const stats: RoleCountMap = { admin: 2, member: 18 };
console.log(patch, stats);
```

### 第 10 课 运行时校验搭档：Zod（含 Valibot / TypeBox 选型）

一份 Zod Schema 同时充当**运行时输入/接口防火墙**与**编译期 TS 静态类型源**（通过

`z.infer<typeof Schema>`

生成，消除双份维护）：

```ts
// 安装：pnpm add zod（提交 lockfile，定期运行 pnpm audit）
import { z } from "zod";

const RegisterSchema = z
  .object({
    email: z.string().email("邮箱格式不正确"),
    password: z.string().min(8, "至少 8 位"),
    confirmPassword: z.string(),
    age: z.coerce.number().int().min(18, "需满 18 岁"), // 表单字符串自动转数字
  })
  .strict() // 拒绝未知多余字段，防参数污染
  .refine((data) => data.password === data.confirmPassword, {
    message: "两次密码不一致",
    path: ["confirmPassword"],
  });

type RegisterInput = z.infer<typeof RegisterSchema>;

const EventSchema = z.discriminatedUnion("type", [
  z.object({ type: z.literal("click"), x: z.number(), y: z.number() }),
  z.object({ type: z.literal("scroll"), top: z.number() }),
]);

const parsed = RegisterSchema.safeParse({
  email: "dev@example.com",
  password: "strong-password-1",
  confirmPassword: "strong-password-1",
  age: "22",
});
if (parsed.success) {
  const input: RegisterInput = parsed.data;
  console.log("校验通过:", input.email, input.age);
}
```

| 校验库 | 定位 | 适用场景 |
| :--- | :--- | :--- |
| **Zod** | 生态最成熟、API 直观 | 全栈通用表单、Server Action、API 边界 |
| **Valibot** | 模块化可摇树、体积小 | 对前端首屏 bundle 极其敏感的项目 |
| **TypeBox** | 兼容 JSON Schema | Fastify/OpenAPI 等标准 Schema 互通场景 |

**错误写法 vs 正确写法**：表单与 HTTP 入口优先用 **`safeParse()`** 返回可辨识联合 `{ success: true/false }`，而非裸调 `parse()`（直接抛异常）。

## 第三部分：工程化与实战

### 第 11 课 条件类型、映射类型、`infer` 与模板字面量

高阶类型工具四件套：

- **条件类型**：`T extends U ? X : Y`。注意**分布式特性**：当 `T` 是裸类型参数且传入联合时会自动逐个分发；用 `[T] extends [U]` 可关闭分发。
- **映射类型 + 键重映射（`as`）**：批量改造属性名与修饰符。
- **`infer`**：在条件类型内捕获内部子类型（如解包 `Promise<Inner>`）。
- **模板字面量类型**：约束动态字符串键名（如事件名 `` `on${Capitalize<K>}` ``）。

```ts
type Unwrap<T> = T extends Promise<infer Inner> ? Inner : T;
type A = Unwrap<Promise<string>>; // string

// 分布式对比
type ToArrayDist<T> = T extends unknown ? T[] : never;
type ToArrayWrap<T> = [T] extends [unknown] ? T[] : never;
type R1 = ToArrayDist<string | number>; // string[] | number[]
type R2 = ToArrayWrap<string | number>; // (string | number)[]

// 键重映射 + 模板字面量：自动生成只读 getter 类型
type Getters<T> = {
  [K in keyof T as `get${Capitalize<string & K>}`]: () => T[K];
};
type UserGetters = Getters<{ name: string; age: number }>;
// 等价于 { getName: () => string; getAge: () => number }
```

**克制原则**：日常业务以“队友 3 秒读懂”为准。

仅封装全项目高频复用的通用工具类型；嵌套超过 3 层的递归体操会显著拖慢 IDE 提示并产出晦涩报错。

#### 1. 条件类型：概念来路与适用边界

`.d.ts` 只描述类型签名，不包含运行时实现。纯 JS 三方库安装 `@types/<pkg>` 补齐类型；静态资源模块、构建期常量与全局对象扩展放进 `src/env.d.ts`：

```ts
// src/env.d.ts
export {}; // 确保本文件是模块作用域，避免意外泄漏局部类型到全局

declare module "*.svg" {
  const src: string;
  export default src;
}
declare const __APP_VERSION__: string;

// 扩展全局宿主接口（如浏览器 Window）必须包在 declare global 内
declare global {
  interface Window {
    __RELEASE_ENV__?: "dev" | "staging" | "prod";
  }
}
```

```bash
pnpm add -D @types/node   # 补齐 Node.js 内置模块（fs / path / process）类型
```

**安全与规范**：`.d.ts` 禁止写入函数体或执行语句；`@types/*` 仅装在 `devDependencies`，注意核对与对应运行时主包的大版本一致。

#### 2. `import type` 与 ESM / CJS 模块解析

| `moduleResolution` | 适用场景 | 相对路径写法 |
| :--- | :--- | :--- |
| `"Bundler"` | Vite / Next.js / Webpack / esbuild 前端项目 | 可省略后缀（`./utils`） |
| `"NodeNext"` | 纯 Node.js 原生 ESM 服务端/CLI 项目 | 相对导入需写输出后缀（`./utils.js`） |

配合单文件转译器时，给纯类型导入/重导出显式标注 `type`，确保构建器零歧义剔除：

```ts
import type { User, Role } from "./models";
import { formatUser, type FormatOptions } from "./utils"; // 也支持行内 type 修饰

const opts: FormatOptions = { showRole: true };
const demo: User = { id: "1", name: "孙宁" };
console.log(formatUser(demo, opts));

export type { User, Role };
```

**报错根因**：开启 `verbatimModuleSyntax` 或 `isolatedModules` 时，漏写 `type` 会导致浏览器报 `does not provide an export named 'User'`。

### 第 12 课 老 JS 项目渐进迁移 TS 策略

存量大型 JS 项目禁用“一次性批量改后缀重写”。稳妥四步走：

1. `tsconfig.json` 开启 `"allowJs": true`（允许 `.js`/`.ts` 共存）。
2. 新功能与新工具文件一律使用 `.ts`/`.tsx`。
3. 优先迁移核心**数据模型、API 边界与公共 `utils`**。
4. **严格度按阶梯收紧**：`noImplicitAny` → `strictNullChecks` → `strict: true` → `noUncheckedIndexedAccess: true`，每次 PR 要求零新增错误。

```js
// 暂未改后缀的老 .js 文件：顶部加一行注释即可享受静态检查
// @ts-check
/** @param {number} a @param {number} b */
export function add(a, b) {
  return a + b;
}
```

**抑制注释铁律**：临时绕过第三方类型缺陷时，用 **`@ts-expect-error 原因说明`** 而非 `@ts-ignore`，将来上游修复后，`@ts-expect-error` 会自动报错提醒删掉过时抑制注释。

#### 1. TypeScript 零基础到类型体（第 12 课）：常见误判与修正办法

| 生态 | 常用类型入口 | 衔接课程 |
| :--- | :--- | :--- |
| **Vue 3** | `defineProps<{ title: string }>()`、`ref<User | null>(null)`、`defineEmits<{ save: [id: string] }>()` | [《Vue 3 实战》](../typescript-vue3-course/TypeScript_Vue3_工程化求职教程.html) |
| **React 19 + Next.js** | `ComponentPropsWithoutRef<"button">`、`useState<User | null>(null)`、`React.ChangeEvent<HTMLInputElement>` | [《React 19 + Next.js》](../react-nextjs-echarts-course/React19_Nextjs与ECharts全栈教程.html) |
| **Node.js** | `@types/node` + 路由入参 Zod 校验 + `unknown` 错误捕获 | 通用后端规范 |
| **HarmonyOS ArkTS** | 更严格的静态约束（禁止 `any`、禁用运行时动态增删对象属性） | [《HarmonyOS ArkTS》](../harmonyos-arkts-course/HarmonyOS鸿蒙ArkTS零基础到原生应用实战教程.html) |

```ts
// 无需死背框架事件类型：在编辑器将鼠标悬停于回调参数 e 上即可查看精确类型
interface SearchProps {
  placeholder?: string;
  onSearch: (keyword: string) => void;
}
const defaults: Required<Pick<SearchProps, "placeholder">> = {
  placeholder: "输入关键词...",
};
console.log(defaults.placeholder);
```

#### 2. 常见 TS 编译报错速译

读 TS 嵌套报错的原则：**先看最末 1–2 行**，根因几乎都在底部。

| 错误码 / 提示关键词 | 人话翻译 | 修复方式 |
| :--- | :--- | :--- |
| `TS2322`: `Type 'string | undefined' is not assignable to 'string'` | 未处理空值分支 | 卫语句早返回或补 `?? ""` |
| `TS2339`: `Property 'x' does not exist on type '{}'` | 空对象初始化未声明类型 | 改为 `const map: Record<string, number> = {}` |
| `TS7053`: `expression of type 'string' can't be used to index type` | 拿宽泛 `string` 索引固定对象 | 键名收窄为 `keyof T` |
| `TS18046` / `unknown is not assignable` | `unknown` 未经收窄直接使用 | 先做 `typeof` / `instanceof` / 守卫 |
| `TS7006`: `Parameter 'x' implicitly has an 'any' type` | 函数参数缺类型标注 | 补明参数类型（禁止补 `any`） |
| `TS2532` / `TS18048`: `Object/x is possibly 'undefined'` | 可空/越界未判空 | `if (!x) return`（勿用 `!` 掩盖） |
| `TS1484`: `must be imported using a type-only import` | 开启 `verbatimModuleSyntax` 后未标 `type` | 改为 `import type { ... }` |

```ts
const user = { id: 1, name: "赵磊" };
const key: keyof typeof user = "name";
console.log(user[key]); // 预期：赵磊
```

### 第 13 课 实战封装：零 `any` 类型安全 API 客户端

综合可辨识联合 `ApiRes<T>`、`unknown` 入口隔离、严格运行时守卫 `validate` 与 `AbortSignal.timeout` 超时保护：

```ts
type ApiErrorCode = "HTTP" | "NETWORK" | "TIMEOUT" | "INVALID_DATA";

type ApiRes<T> =
  | { ok: true; data: T }
  | { ok: false; code: ApiErrorCode; status?: number; message: string };

async function requestJson<T>(
  url: string,
  validate: (raw: unknown) => raw is T,
  timeoutMs = 5000,
): Promise<ApiRes<T>> {
  try {
    const res = await fetch(url, { signal: AbortSignal.timeout(timeoutMs) });
    if (!res.ok) {
      return { ok: false, code: "HTTP", status: res.status, message: `HTTP ${res.status}` };
    }
    const raw: unknown = await res.json(); // 先接为 unknown，禁用 any
    if (!validate(raw)) {
      return { ok: false, code: "INVALID_DATA", message: "响应结构不符合预期" };
    }
    return { ok: true, data: raw };
  } catch (err) {
    if (err instanceof DOMException && err.name === "TimeoutError") {
      return { ok: false, code: "TIMEOUT", message: `请求超过 ${timeoutMs}ms` };
    }
    const msg = err instanceof Error ? err.message : "未知网络错误";
    return { ok: false, code: "NETWORK", message: msg };
  }
}

interface Todo { id: number; title: string }
const isTodo = (v: unknown): v is Todo => {
  if (typeof v !== "object" || v === null) return false;
  const t = v as Record<string, unknown>;
  return typeof t.id === "number" && Number.isFinite(t.id) && typeof t.title === "string";
};

function formatTodoResult(res: ApiRes<Todo>): string {
  if (res.ok) return `#${res.data.id} ${res.data.title}`;
  switch (res.code) {
    case "HTTP": return `服务端返回错误（${res.status ?? "?"}）`;
    case "TIMEOUT": return "请求超时，请稍后重试";
    case "INVALID_DATA": return "数据格式异常";
    case "NETWORK": return `网络异常：${res.message}`;
    default: {
      const _exhaustive: never = res.code;
      return _exhaustive;
    }
  }
}
// 验收：isTodo({ id: 123 }) → false；isTodo({ id: 123, title: "写作业" }) → true
// const result = await requestJson("/api/todos/1", isTodo);
// console.log(formatTodoResult(result));
```

**错误写法 vs 正确写法**：

- 写成 `async function request<T>(url: string): Promise<T> { return (await fetch(url)).json() as T; }` 属于伪类型安全，服务端字段变更时依然静默放行并引发下游白屏。

#### 1. TypeScript 零基础到类型体（第 13 课）：操作顺序与验收点
**做什么**：在终端跑通一个零 `any` 的报价 API 客户端，亲眼看到合法响应、脏字段、超时和 `429` 都走同一套可判别 `Result`，而不是把异常丢给页面。

**Lv1｜零基础最小版**

**要求**：Node.js 24+（可直接执行仅含可擦除类型的 `.ts`），或 TypeScript 5.4+；先建目录：

```powershell
mkdir ts-quote-client
cd ts-quote-client
```

把下面保存为 `quote-client.ts`。本段只有类型、解析和一次请求，先不引入框架：

```ts
type Result<T> =
  | { ok: true; data: T }
  | { ok: false; code: "BAD_JSON" | "BAD_SHAPE" | "TIMEOUT" | "RATE_LIMIT" };

interface Quote {
  sku: string;
  priceCents: number;
  currency: "CNY" | "USD";
}

function parseQuote(value: unknown): Quote | null {
  if (typeof value !== "object" || value === null) return null;
  const row = value as Record<string, unknown>;
  if (typeof row.sku !== "string" || row.sku.length === 0) return null;
  if (!Number.isSafeInteger(row.priceCents) || (row.priceCents as number) < 0) return null; // 金额必须是非负安全整数，边界处就挡住浮点分和小数分
  if (row.currency !== "CNY" && row.currency !== "USD") return null;
  return {
    sku: row.sku,
    priceCents: row.priceCents as number,
    currency: row.currency,
  };
}

async function loadQuote(fetcher: typeof fetch, url: string): Promise<Result<Quote>> {
  try {
    const response = await fetcher(url, { signal: AbortSignal.timeout(800) }); // 每次报价请求硬设 800 ms 超时，防止一个慢供应商拖垮整个聚合
    if (response.status === 429) return { ok: false, code: "RATE_LIMIT" };
    if (!response.ok) return { ok: false, code: "BAD_SHAPE" };
    const raw: unknown = await response.json(); // 外部 JSON 先收口为 unknown，禁止未经校验就断言成业务 Quote
    const quote = parseQuote(raw);
    return quote ? { ok: true, data: quote } : { ok: false, code: "BAD_SHAPE" };
  } catch (error) {
    if (error instanceof SyntaxError) return { ok: false, code: "BAD_JSON" }; // 只把 JSON 语法损坏归为 BAD_JSON，网络和超时另走对应分支
    return { ok: false, code: "TIMEOUT" };
  }
}

const fakeFetch = async () =>
  new Response(JSON.stringify({ sku: "A-01", priceCents: 1990, currency: "CNY" }), {
    status: 200,
    headers: { "content-type": "application/json" },
  });

console.log(await loadQuote(fakeFetch, "https://example.invalid/quote"));
```

**运行**：

```powershell
node quote-client.ts
```

**预期输出**：

```text
{ ok: true, data: { sku: 'A-01', priceCents: 1990, currency: 'CNY' } }
```

**真实报错**：若直接写 `const quote = (await response.json()) as Quote`，接口把 `priceCents` 改成字符串后页面会出现

`TypeError: quote.priceCents.toFixed is not a function`。

原因是 `as` 只在编译期骗过编译器，不会验证网络输入。

**修法**：把 `response.json()` 的结果声明为 `unknown`，只允许 `parseQuote` 收窄后进入业务层。

**Lv2｜进阶升级**

**目录**（每个文件只承担一件事，后续换请求库不得改业务）：

```text
ts-quote-client/
├── src/contracts/quote.ts
├── src/transport/http.ts
├── src/policies/retry.ts
├── src/client/quote-client.ts
└── fixtures/quote-cases.json
```

在 `src/policies/retry.ts` 增加有限重试、抖动和 `Retry-After` 解析。

关键增量如下，最多重试 2 次，只重试幂等 `GET`：

```ts
export interface RetryPolicy {
  maxAttempts: number;
  baseDelayMs: number;
  maxDelayMs: number;
}

const sleep = (ms: number) => new Promise<void>((resolve) => setTimeout(resolve, ms));

export async function withRetry<T>(
  operation: (attempt: number) => Promise<T>,
  shouldRetry: (value: T) => boolean,
  policy: RetryPolicy,
): Promise<T> {
  let lastValue = await operation(1);
  for (let attempt = 2; attempt <= policy.maxAttempts; attempt += 1) {
    if (!shouldRetry(lastValue)) return lastValue; // 业务成功或不可重试错误立即返回，不能让重试掩盖语义失败
    const backoff = policy.baseDelayMs * 2 ** (attempt - 2); // 指数退避逐次摊开重试压力，避免限流时再次同步打爆上游
    const jitter = Math.floor(Math.random() * 80); // 加入抖动，避免多个客户端在同一毫秒一起重放请求
    await sleep(Math.min(policy.maxDelayMs, backoff + jitter)); // 用 maxDelayMs 给等待时间封顶，防止重试链路无限拉长
    lastValue = await operation(attempt);
  }
  return lastValue;
}

export function retryAfterMs(header: string | null): number {
  if (!header) return 0;
  const seconds = Number(header);
  if (Number.isFinite(seconds) && seconds >= 0) return seconds * 1000;
  return 1000;
}
```

把 `loadQuote` 中的响应头交给 `retryAfterMs`：

`RATE_LIMIT` 返回时携带 `retryAfterMs`，调用方只在 `GET` 场景调用 `withRetry`；`400/401/403/404` 永不重试。

`src/contracts/quote.ts` 用 discriminated union 暴露

`ok/code`，业务层不得再用 `as Quote`。

**Lv3｜准上线加固**

- 用 `.env.example` 只声明 `QUOTE_BASE_URL` 与 `QUOTE_TIMEOUT_MS`，把真实密钥、Cookie、Token 放 `.gitignore` 与密钥管理器；日志只打 `request_id`、状态码、耗时和脱敏后的 SKU。
- 每次请求生成 `request_id` 并透传 `traceparent`；`429`、超时、脏响应按类型计数，日志输出 JSON，字段禁止包含完整响应体。
- 客户端设置连接与总请求超时；单实例最多保留 3 次有限重试，`Retry-After` 超过 10 秒直接返回业务层，禁止无限退避拖垮线程池。
- `QUOTE_BASE_URL` 只允许 `https://`，拒绝用户可控 URL；响应体限制 64 KiB，校验字段长度与整数范围，服务端入参同样做白名单校验，错误码不泄露上游堆栈。
- 门禁固定执行 `tsc --noEmit`、禁止新增 `any`、禁止未处理的 `catch` 吞错；提交锁文件并记录 Node 与 TypeScript 版本，发布包保留上一版以便秒级回滚。
- **验收 1**：在 fixture 中混入缺字段、负价格、非 JSON、超时和 `429`，五类响应均返回明确 `code`，业务层 `any` 出现次数为 0。**验收 2**：连续 20 次 `429` 模拟仅重试 2 次且总等待时间有上限，`GET` 外的请求重试次数为 0。
- **简历**：为前端 API 层设计零 `any` 的运行时边界校验与有限重试机制，将 5 类异常统一为可判别 `Result`，降低上游抖动导致的页面白屏和重复请求。
