# TypeScript 零基础到类型体操与工程实战（22 课 + 4 附录）

> **一分钟学习坐标**
> - **现行基线**：使用当前稳定 TypeScript 与 Node.js LTS；新项目开启 strict，并在运行时仍做输入校验。
> - **主线范围**：类型检查链路 → 结构化类型 → 泛型与条件类型
> - **完成证据**：
> - **边界提醒**：

> **前置知识与本课定位**：前置课程 [《现代 JavaScript 核心》](../javascript-core-course/现代JavaScript核心编程_ES6_异步_DOM_事件循环教程.html)。掌握纯净 TS 后，衔接 React / Vue / Node.js / 小程序 / Cocos / 鸿蒙 ArkTS 均无语言门槛。
>
> **版本基线**：`TypeScript 5.x（编译选项、类型推导增强、Node.js 原生类型擦除支持与新语法随主版本演进，以官方最新文档为准）`；官方文档：https://www.typescriptlang.org/docs/
>
> **主流开发工具 / IDE**：**VS Code**（内置 TS 语言服务，推荐搭配 ESLint / Prettier 扩展）或 **WebStorm**，配合 **Node.js LTS + pnpm + Vite**。勿用系统记事本编写代码。

## 阶段一：理解 TS 本质与基础类型（第 1–6 课）

### 第 1 课 `【核心必学】` TS 是编译期消失的类型护栏

**大白话定义**：TypeScript 不是在全新虚拟机里运行的独立语言，而是给 JavaScript 加上的**施工质检仪**——在写代码和打包前，编译器把拼错的属性名、传错的参数类型、未处理的空值标红拦截；编译输出为浏览器/Node.js 执行的 JS 时，**全部类型标注被完全擦除，零运行时性能损耗**。

| 维度 | 静态类型（TS 编译期） | 动态运行（JS 运行期） |
| :--- | :--- | :--- |
| 检查时机 | 编辑与 `tsc` 构建阶段 | 代码真正执行到该行时 |
| 是否拦截后端脏 JSON | **否**（类型已被擦除） | 必须靠 Zod / 手写守卫校验 |
| 重命名字段重构安全性 | 全局精确引用定位与报错 | 依赖文本搜索，极易漏改 |
| 运行时体积开销 | 零（`interface`/`type` 完全消失） | 无额外开销 |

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
// 编译后（输出的纯 JS —— 所有 interface 与 :string/:Greeting 彻底消失）
function greet(name) {
  return { text: `你好，${name.toUpperCase()}` };
}
console.log(greet("alice").text);
```

```bash
# 最小本地运行闭环（需先安装 Node.js LTS 与 pnpm）
pnpm init
pnpm add -D typescript tsx
npx tsc --init          # 生成 tsconfig.json
npx tsx src/hello.ts    # 直接执行单个 TS 文件验证逻辑
npx tsc --noEmit        # 全项目类型门禁检查
```

**错误写法 vs 正确写法**：给 `fetch("/api/user")` 返回值强写 `: Promise<User>` 并不具备运行时防护力；后端若意外返回 `age: null`，线上仍会崩溃。外部接口响应必须在入口边界执行运行时校验。

#### TypeScript 编译架构与运行时关系

```text
源码 (.ts / .tsx) ──► tsc 类型检查（编译期拦截错误）
                            │
                            ▼
                擦除全部类型注解 ──► 输出纯 JS (.js) ──► 浏览器 / Node.js 运行
                                                            │
                                                            ▼
                                     外部 JSON / 表单输入 ──► Zod / 类型守卫（运行期防线）
```

### 第 2 课 `【核心必学】` 开启 `strict: true` 与 `tsconfig.json` 基线

`tsconfig.json` 决定编译器严格度与模块解析规则。新项目从第一天开启 **`"strict": true`**（同步启用 `strictNullChecks`、`noImplicitAny`、`strictFunctionTypes`、`strictBindCallApply` 等）及 **`"noUncheckedIndexedAccess": true`**（数组/字典索引访问结果自动包含 `undefined`）。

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
# CI 与提交前必跑：全项目类型检查（勿只看编辑器当前打开的单个文件）
npx tsc --noEmit
```

**易踩坑**：关闭 `strict` 虽然初期少看红线，但后续补齐时会一次性涌出成百上千处空值隐患；改完公共类型后若未跑 `npx tsc --noEmit`，其他未打开文件里的报错会直接阻断构建。

#### 2026 TypeScript 6/7 演进线与编译器锁定

TypeScript 5.x 已成为长期使用基线，2026 年还要关注 **TypeScript 6 与 TypeScript 7** 的演进：官方路线会把编译器与语言服务性能、模块解析和配置兼容作为重点，但具体新特性、默认开关和发布状态变化很快，必须以 typescriptlang.org 的 release notes 与项目实际安装版本为准。不要把网上文章里的 `6.x.y`、`7.x.y` 补丁号抄进课程或 `package.json`，也不要假设 TypeScript 7 与所有 ESLint、Vite、测试框架和旧 `.d.ts` 包天然兼容。

项目应把 `typescript` 固定在 `devDependencies` 或锁文件里，用 `npx tsc --version` 查看实际编译器；`tsconfig.json` 的 `strict`、`target`、`moduleResolution` 与 `types` 要逐项审查。升级 6/7 时先让类型检查在 CI 中通过，再处理新诊断、废弃选项、构建工具链和编辑器语言服务差异；大型 monorepo 可以先按包分批启用，而不是一次性全仓切换。类型正确性最终靠编译器、测试和运行时校验共同证明，版本号本身不提供安全保障。

### 第 3 课 `【核心必学】` 基础类型与 `unknown` 替代 `any`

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

### 第 4 课 `【核心必学】` `type` vs `interface` 与结构化类型系统

| 能力 | `interface` | `type` |
| :--- | :--- | :--- |
| 描述对象形状与类实现（`implements`） | 支持 | 支持 |
| 原始类型别名 / 联合 `A \| B` / 元组 `[number, string]` | 不支持 | **支持** |
| 映射类型 / 条件类型 / 模板字面量类型 | 不支持 | **支持** |
| 同名自动合并（Declaration Merging） | 支持（易引发意外合并） | 不支持（重名立即报错） |

**核心机制：结构化类型（Structural Typing / 鸭子类型）**：TS 按“形状是否兼容”判定类型，而非类名或接口名是否相同：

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

### 第 5 课 `【核心必学】` 联合类型、可辨识联合与 `satisfies`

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

### 第 6 课 `【核心必学】` 类型断言 `as`、非空 `!` 与安全 `JSON.parse`

`as Target` 和 `obj!.prop` **只关闭编译器告警，不改变运行时真实值**。如果目标节点不存在或字段缺失，生产环境立即抛出 `TypeError`。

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

## 阶段二：函数、泛型与类型收窄（第 7–13 课）

### 第 7 课 `【核心必学】` 函数签名、重载、`void` 与 `never`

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

### 第 8 课 `【核心必学】` 类型收窄 5 招：`typeof`、`in`、`instanceof`、`is` 与 `asserts`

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

**真值收窄陷阱**：`if (count)` 会把合法的数字 `0` 和空字符串 `""` 一并排除。判断可选数字/字符串是否存在时，优先显式写 `if (count !== undefined)`。自定义类型守卫返回 `true` 时编译器无条件采信，必须逐项核验字段类型。

### 第 9 课 `【核心必学】` 泛型基础（一次编写，保留完整类型）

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

### 第 10 课 `【核心必学】` 泛型约束 `extends`、`keyof` 与索引访问类型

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

### 第 11 课 `【核心必学】` 内置工具类型全景与 `StrictOmit`

从单一源模型派生 DTO，避免复制多份 `interface` 导致字段失步：

| 工具类型 | 含义 | 典型用途 |
| :--- | :--- | :--- |
| `Partial<T>` / `Required<T>` | 全可选 / 全必填 | 局部更新 PATCH / 补全默认选项 |
| `Readonly<T>` | 全部属性只读 | 不可变状态快照 |
| `Pick<T, K>` / `Omit<T, K>` | 挑选 / 剔除指定属性 | 摘要卡片 / 对外 DTO 隐藏 `passwordHash` |
| `Record<K, V>` | 键值映射字典 | 状态文案表 / 计数 Map |
| `Exclude<T, U>` / `Extract<T, U>` | 从联合中剔除 / 保留成员 | 从 `"a" \| "b" \| "c"` 中筛掉 `"c"` |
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

### 第 12 课 `【核心必学】` `enum` vs 联合字面量与 `as const`

| 方案 | 运行时产物 | Tree-shaking | 单文件转译（Vite/esbuild/Node） | 推荐度 |
| :--- | :--- | :--- | :--- | :--- |
| 数字 `enum` | 双向映射 IIFE 对象 | 差 | 支持但有隐式数字赋值隐患 | 不推荐 |
| 字符串 `enum` | 对象字面量 IIFE | 一般 | 支持 | 可用 |
| `const enum` | 编译期尝试内联 | 好 | **与 `isolatedModules` 冲突** | 禁用 |
| `as const` 对象 + 联合类型 | 纯 JS 普通对象 | **优** | **100% 原生兼容** | **首选** |

```ts
const OrderStatus = {
  Pending: "PENDING",
  Paid: "PAID",
  Shipped: "SHIPPED",
} as const;

type OrderStatus = (typeof OrderStatus)[keyof typeof OrderStatus]; // "PENDING" | "PAID" | "SHIPPED"

function canCancel(status: OrderStatus): boolean {
  return status === OrderStatus.Pending;
}
console.log(canCancel(OrderStatus.Pending)); // 预期：true
```

**易踩坑**：漏写末尾的 `as const`，对象值会被宽化为普通 `string`，整套枚举约束随之失效。

### 第 13 课 `【核心必学】` 运行时校验搭档：Zod（含 Valibot / TypeBox 选型）

一份 Zod Schema 同时充当**运行时输入/接口防火墙**与**编译期 TS 静态类型源**（通过 `z.infer<typeof Schema>` 生成，消除双份维护）：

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

## 阶段三：工程化与实战进阶（第 14–22 课）

### 第 14 课 `【进阶精通】` 条件类型、映射类型、`infer` 与模板字面量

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

**克制原则**：日常业务以“队友 3 秒读懂”为准。仅封装全项目高频复用的通用工具类型；嵌套超过 3 层的递归体操会显著拖慢 IDE 提示并产出晦涩报错。

### 第 15 课 `【核心必学】` 声明文件 `.d.ts`、`declare` 与 `@types/*`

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

### 第 16 课 `【核心必学】` `import type` 与 ESM / CJS 模块解析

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

### 第 17 课 `【核心必学】` 严格空值检查与品牌类型（Branded Types）

避免嵌套多层 `if` 或滥用 `!`，常用三招：卫语句早返回、可选链 `?.` + 空值合并 `??`（仅 `null`/`undefined` 回退，不会像 `||` 那样吞掉 `0`、`""`、`false`）、谓词过滤数组。

```ts
interface Profile { nick?: string | null; quota?: number | null }

function getDisplayNick(profile: Profile | null | undefined): string {
  if (!profile) return "未登录用户";
  const trimmed = profile.nick?.trim();
  return trimmed ? trimmed : "匿名开发者";
}

function getQuota(profile: Profile | null): number {
  return profile?.quota ?? 100; // quota 为 0 时保留 0；|| 会错改成 100
}

const raw: (string | undefined)[] = ["TS", undefined, "Node"];
const clean: string[] = raw.filter((x): x is string => x !== undefined);
console.log(getDisplayNick(null), getQuota({ quota: 0 }), clean);
```

**进阶防御：品牌类型（防同为 `string` 的 ID 传反）**：

```ts
type UserId = string & { readonly __brand: "UserId" };
type OrderId = string & { readonly __brand: "OrderId" };

const asUserId = (id: string): UserId => id as UserId;
function fetchOrder(userId: UserId, orderId: OrderId) {
  return `${userId}:${orderId}`;
}
const uid = asUserId("u-1");
const oid = "o-9" as OrderId;
fetchOrder(uid, oid); // 通过
// fetchOrder(oid, uid); // 编译期直接拦住传反参数！
```

### 第 18 课 `【核心必学】` 老 JS 项目渐进迁移 TS 策略

存量大型 JS 项目禁用“一次性批量改后缀重写”。稳妥四步走：
1. `tsconfig.json` 开启 `"allowJs": true`（允许 `.js`/`.ts` 共存）。
2. 新功能与新工具文件一律使用 `.ts`/`.tsx`。
3. 优先迁移核心**数据模型、API 边界与公共 `utils`**。
4. 严格度按阶梯收紧：`noImplicitAny` → `strictNullChecks` → `strict: true` → `noUncheckedIndexedAccess: true`，每次 PR 要求零新增错误。

```js
// 暂未改后缀的老 .js 文件：顶部加一行注释即可享受静态检查
// @ts-check
/** @param {number} a @param {number} b */
export function add(a, b) {
  return a + b;
}
```

**抑制注释铁律**：临时绕过第三方类型缺陷时，用 **`@ts-expect-error 原因说明`** 而非 `@ts-ignore`——将来上游修复后，`@ts-expect-error` 会自动报错提醒删掉过时抑制注释。

### 第 19 课 `【核心必学】` TS + Vue 3 / React / Node / ArkTS 衔接差异

| 生态 | 常用类型入口 | 衔接课程 |
| :--- | :--- | :--- |
| **Vue 3** | `defineProps<{ title: string }>()`、`ref<User \| null>(null)`、`defineEmits<{ save: [id: string] }>()` | [《Vue 3 实战》](../typescript-vue3-course/TypeScript_Vue3_工程化求职教程.html) |
| **React 19 + Next.js** | `ComponentPropsWithoutRef<"button">`、`useState<User \| null>(null)`、`React.ChangeEvent<HTMLInputElement>` | [《React 19 + Next.js》](../react-nextjs-echarts-course/React19_Nextjs与ECharts全栈教程.html) |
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

### 第 20 课 `【核心必学】` 常见 TS 编译报错速译

读 TS 嵌套报错的原则：**先看最末 1–2 行**，根因几乎都在底部。

| 错误码 / 提示关键词 | 人话翻译 | 修复方式 |
| :--- | :--- | :--- |
| `TS2322`: `Type 'string \| undefined' is not assignable to 'string'` | 未处理空值分支 | 卫语句早返回或补 `?? ""` |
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

### 第 21 课 `【求职考证】` TS 面试高频 6 问

1. **`any` vs `unknown` vs `never`**：`any` 关闭检查且传染；`unknown` 为安全顶层类型，使用前必收窄；`never` 为空集底类型，用于 `switch` 穷尽检查与不返回函数。
2. **`type` vs `interface`**：对象契约与声明合并用 `interface`；联合、元组、条件/映射类型用 `type`。
3. **类型擦除与运行时安全**：编译后类型消失，外部 JSON 与用户输入须用 Zod 或自定义守卫在边界校验；XSS 等安全风险仍需输出编码与 CSP 防护。
4. **泛型约束与 `keyof`**：`<T, K extends keyof T>(obj: T, key: K): T[K]` 保证键存在并保留精确值类型。
5. **型变直觉（协变 vs 逆变）**：返回值与只读属性是**协变**（子类型可替代父类型），函数参数位置在 `strictFunctionTypes` 下是**逆变**（接收更宽泛父类型的回调可替代接收窄子类型的回调，防止运行时读到缺失字段）。
6. **手写常见工具类型**：

```ts
type MyPick<T, K extends keyof T> = { [P in K]: T[P] };
type MyPartial<T> = { [P in keyof T]?: T[P] };
type MyReturnType<F extends (...args: never[]) => unknown> =
  F extends (...args: never[]) => infer R ? R : never;

interface Task { id: number; title: string; done: boolean }
type TaskPreview = MyPick<Task, "id" | "title">;
const preview: TaskPreview = { id: 1, title: "准备面试" };
console.log(preview); // 预期：{ id: 1, title: '准备面试' }
```

### 第 22 课 `【进阶精通】` 实战封装：零 `any` 类型安全 API 客户端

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

**错误写法 vs 正确写法**：写成 `async function request<T>(url: string): Promise<T> { return (await fetch(url)).json() as T; }` 属于伪类型安全——服务端字段变更时依然静默放行并引发下游白屏。

#### 毕业最小交付（1 个能拿出手的作品）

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

**真实报错**：若直接写 `const quote = (await response.json()) as Quote`，接口把 `priceCents` 改成字符串后页面会出现 `TypeError: quote.priceCents.toFixed is not a function`。原因是 `as` 只在编译期骗过编译器，不会验证网络输入。**修法**：把 `response.json()` 的结果声明为 `unknown`，只允许 `parseQuote` 收窄后进入业务层。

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

在 `src/policies/retry.ts` 增加有限重试、抖动和 `Retry-After` 解析。关键增量如下，最多重试 2 次，只重试幂等 `GET`：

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

把 `loadQuote` 中的响应头交给 `retryAfterMs`：`RATE_LIMIT` 返回时携带 `retryAfterMs`，调用方只在 `GET` 场景调用 `withRetry`；`400/401/403/404` 永不重试。`src/contracts/quote.ts` 用 discriminated union 暴露 `ok/code`，业务层不得再用 `as Quote`。

**Lv3｜准上线加固**

- 用 `.env.example` 只声明 `QUOTE_BASE_URL` 与 `QUOTE_TIMEOUT_MS`，把真实密钥、Cookie、Token 放 `.gitignore` 与密钥管理器；日志只打 `request_id`、状态码、耗时和脱敏后的 SKU。
- 每次请求生成 `request_id` 并透传 `traceparent`；`429`、超时、脏响应按类型计数，日志输出 JSON，字段禁止包含完整响应体。
- 客户端设置连接与总请求超时；单实例最多保留 3 次有限重试，`Retry-After` 超过 10 秒直接返回业务层，禁止无限退避拖垮线程池。
- `QUOTE_BASE_URL` 只允许 `https://`，拒绝用户可控 URL；响应体限制 64 KiB，校验字段长度与整数范围，服务端入参同样做白名单校验，错误码不泄露上游堆栈。
- 门禁固定执行 `tsc --noEmit`、禁止新增 `any`、禁止未处理的 `catch` 吞错；提交锁文件并记录 Node 与 TypeScript 版本，发布包保留上一版以便秒级回滚。
- **验收 1**：在 fixture 中混入缺字段、负价格、非 JSON、超时和 `429`，五类响应均返回明确 `code`，业务层 `any` 出现次数为 0。**验收 2**：连续 20 次 `429` 模拟仅重试 2 次且总等待时间有上限，`GET` 外的请求重试次数为 0。
- **简历**：为前端 API 层设计零 `any` 的运行时边界校验与有限重试机制，将 5 类异常统一为可判别 `Result`，降低上游抖动导致的页面白屏和重复请求。

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A 8 大内置工具类型速查

`Partial<T>`（全可选）· `Required<T>`（全必填）· `Readonly<T>`（全只读）· `Pick<T,K>`（挑字段）· `Omit<T,K>`（删字段）· `Record<K,V>`（映射字典）· `ReturnType<F>`（函数返回值）· `Awaited<T>`（解 Promise）。

#### 附录 B 5 大 TS 反模式

1. 大面积写 `any` 或 `as SomeType` 逃避检查。
2. 新项目关闭 `strict: true`。
3. 误信 TS 类型能在运行时拦截脏 JSON 或注入攻击。
4. 在普通业务代码中堆砌难读的深层递归类型体操。
5. 用 `!` 非空断言跳过 `null`/`undefined` 防御分支。

### 附录 C 工程高频 TypeScript 类型实战片段

#### 1. 判别联合类型 + `never` 穷尽检查

```ts
type ApiResult<T> =
  | { ok: true; data: T }
  | { ok: false; code: "TIMEOUT" | "UNAUTHORIZED" | "UNKNOWN"; message: string };

function handle<T>(res: ApiResult<T>): T | null {
  if (res.ok) return res.data;
  switch (res.code) {
    case "TIMEOUT": return null;
    case "UNAUTHORIZED": throw new Error("请重新登录");
    case "UNKNOWN": return null;
    default: {
      const _exhaustive: never = res.code; // 新增错误码漏处理时编译即报错
      return _exhaustive;
    }
  }
}
```

#### 2. `unknown` 严格守卫 + 派生 DTO

```ts
interface User { id: string; name: string; email: string; role: "admin" | "user" }
type UserCreateDTO = Omit<User, "id">;
type UserPatchDTO = Partial<Pick<User, "name" | "email">>;

// 逐字段校验类型，勿仅用 "id" in v 放行脏数据
function isUser(v: unknown): v is User {
  if (typeof v !== "object" || v === null) return false;
  const o = v as Record<string, unknown>;
  return (
    typeof o.id === "string" &&
    typeof o.name === "string" &&
    typeof o.email === "string" &&
    (o.role === "admin" || o.role === "user")
  );
}
```

#### 3. 推荐 `tsconfig.json` 严格基线

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "ESNext",
    "moduleResolution": "Bundler",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "verbatimModuleSyntax": true,
    "noEmit": true
  },
  "include": ["src"]
}
```

### 附录 D `tsc` 与 IDE 类型排障表

| 症状 | 常见根因 | 排查命令 / 入口 | 修复方案 |
| :--- | :--- | :--- | :--- |
| VS Code 无波浪线但 CI 构建挂掉 | 仅检查了打开文件或 IDE TS 版本与项目不一致 | 执行 `npx tsc --noEmit`；VS Code 右下角选 Workspace TS 版本 | 统一用项目本地 `typescript` 版本并跑全量检查 |
| 报错 `Cannot find module 'xxx' or its type declarations` | 缺 `@types/*` 或静态资源缺 `.d.ts` 声明 | 查 `package.json` `devDependencies` 与 `src/env.d.ts` | 安装 `pnpm add -D @types/xxx` 或补 `declare module` |
| 运行时报 `does not provide an export named 'Foo'` | 纯类型导入/重导出漏写 `type` 关键字 | 检查 `verbatimModuleSyntax` 与报错行 | 改为 `import type` / `export type` |
| 悬停变量显示类型卡顿超过数秒 | 过深递归条件类型或循环引用大泛型 | 跑 `npx tsc --noEmit --extendedDiagnostics` | 拆平嵌套类型，限制公共工具类型复杂度 |
| `Omit` 后敏感字段仍出现在对象上 | 第二参数键名拼错（`Omit` 不校验键是否存在） | IDE 悬停派生类型核对最终键集合 | 修正键名或使用 `StrictOmit<T, K extends keyof T>` |
| 线上出现 `Cannot read properties of undefined` | 使用 `as`/`!` 或后端脏 JSON 未经运行期校验 | 搜全仓 `as `、`!`、`any` 与接口层 | 边界接 `unknown` + Zod/守卫，`tsconfig` 开 `noUncheckedIndexedAccess` |
| 启用 `NodeNext` 后相对导入报红 | 缺失显式 `.js` 扩展名 | 查 `tsconfig.json` `moduleResolution` | 相对路径改写 `.js` 或前端项目改用 `"Bundler"` |

#### R3 定向补强 · typescript-language-course

##### 反适用边界：什么时候不要用
TypeScript 编译通过只证明静态类型约束通过，不证明网络返回的对象符合接口。解析 JSON 或第三方消息时先用 `unknown` 接收，再由 Schema 或手写守卫逐字段确认；一个 `as User` 只是压住编译器，不会创造字段。一次性的几行脚本可改用 JavaScript，并靠测试锁定行为；已有 JavaScript 项目若暂时无法迁移，可改用 JSDoc 加 `checkJs`，不必为了“全 TS”引入批量 `any`。高度动态的插件配置也应限制入口边界，而不是在业务核心滥用条件类型体操。

##### 闭卷自测：三次判断
<details class="qa-box">
<summary>1. `type A = { id: string }` 能直接接收 `fetch` 的返回值吗？</summary>
<p>不能。先声明 `const raw: unknown = await response.json()`，校验 `id` 是字符串后再返回 `A`。删掉一个字段、传错类型与畸形 JSON 都应进入错误分支。</p>
</details>
<details class="qa-box">
<summary>2. 为什么支付状态用可辨识联合，而不是所有字段都可选？</summary>
<p>可辨识联合把状态与必要数据绑定：`paid` 必须带交易号，`failed` 必须带原因，`pending` 可不带。分支里切换 `status` 就能获得收窄；全可选结构迫使每处重复判断字段是否为空。</p>
</details>
<details class="qa-box">
<summary>3. `keyof T`、`typeof value` 各取什么？</summary>
<p>`keyof T` 取类型 T 的公开键名联合；`typeof value` 取已有值的静态类型。二者常组合为 `keyof typeof map` 来约束配置键，但不会运行对象来验证键确实存在。</p>
</details>

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. 新项目首日开启 **`strict: true` + `noUncheckedIndexedAccess: true` + `verbatimModuleSyntax: true`**，在编码期消灭绝大部分空值与模块导入隐患。
2. 将 `any` 视作风险信号：外部 JSON 响应先接成 **`unknown`**，经 **Zod / 严格类型守卫** 校验后再进入业务强类型；同时牢记类型校验不替代 XSS 输出编码、CSRF 与服务端权限控制。
3. 控制复杂度：日常收益最高的是**可辨识联合 + `never` 穷尽检查 + `StrictOmit` + 常用工具类型**，避免过度类型体操拖累团队可读性与编译速度。

### 二、常见问题与排查顺序
高频踩坑：满屏 `any` 与 `as` 强转掩盖错误；把后端 JSON 直接当可信类型；混淆 `||` 与 `??` 吞掉数字 `0` 或空字符串；改完类型未跑全量 `tsc --noEmit`。

排查顺序：**① 先读 TS 报错最末 1–2 行定位根因 → ② `tsconfig.json` 确认严格基线已开 → ③ 把 `any`/`!` 替换为 `unknown` + 守卫/早返回 → ④ 外部边界接入 Zod `.strict()` 并跑 `pnpm audit` 保障依赖安全 → ⑤ CI 必跑 `npx tsc --noEmit`**。

### 三、随身工具箱与组合口诀
- **Zod / Valibot**：一份 Schema 同时提供 TS 类型推导与运行时边界校验。
- **TypeScript Playground**：隔离验证复杂类型推导与生成最小复现。
- **`tsc --noEmit`**：CI 类型门禁，覆盖未打开文件与重命名连锁影响。

> **组合口诀**：数据用可辨识联合，穷尽靠 `never` 兜底，边界用 `unknown` + Zod，提交前跑 `tsc --noEmit`。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`XSS`** | Cross-Site Scripting | 跨站脚本攻击：往网页塞恶意 JS 偷凭证或冒充操作 |
| **`ESM`** | ECMAScript Modules | 现代 JS 官方模块语法（`import / export`） |
| **`DOM`** | Document Object Model | 浏览器把网页 HTML 变成的节点树，JS 靠改它更新页面 |
| **`PR`** | Pull Request | 合并请求：提交代码前请队友审查改动再合入主分支 |
| **`LTS`** | Long-Term Support | 长期支持稳定版，生产项目优先选它 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`CSRF`** | Cross-Site Request Forgery | 跨站请求伪造：坏网站借已登录浏览器偷发请求 |
| **`CSP`** | Content Security Policy | 网页安全响应头，限制页面只能加载可信来源资源 |
| **`CLI`** | Command Line Interface | 命令行界面：在黑框/终端里敲指令操作电脑或工具 |
| **`CJS`** | CommonJS | Node.js 早期模块语法（`require / module.exports`） |


### 精通级毕业验收项目与交付标准（TypeScript 零基础到类型体操与工程实战）

- **综合实战任务**：独立交付一个包含表单校验、加载/空/报错态与移动端适配的小型静态/前端页面。核心检验术语：`JSON`、`IDE`、`API`、`XSS`。
- **安全与边界红线**：上线前校验资源相对路径大小写与第三方脚本依赖。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 浏览器零控制台报错，桌面与手机均无横向溢出，键盘可基本操作 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只画了“有数据”的理想图，一断网或输入空值就白屏 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |

## 专题精修：TypeScript的关键判据与可复现验收

### 现行基线

- 使用当前稳定 TypeScript 与 Node.js LTS；新项目开启 strict，并在运行时仍做输入校验。

### 版本与高风险纠偏

- 类型系统在编译期工作，不能替代 JSON、表单和网络输入的运行时校验。
- 避免滥用 any；不确定外部数据先用 unknown 再收窄。
- 不要用 as 强制断言掩盖结构不满足。

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| TS | TypeScript | JavaScript 的类型化超集 |
| AST | Abstract Syntax Tree | 抽象语法树 |
| ESM | ECMAScript Modules | ES 模块 |
| LSP | Language Server Protocol | 语言服务器协议 |
| DTO | Data Transfer Object | 数据传输对象 |
| SDK | Software Development Kit | 软件开发工具包 |

### 最小验证命令

```bash
npx tsc --version
# 预期：输出 TypeScript 编译器版本
npx tsc --noEmit
# 预期：类型检查通过，无错误输出
npm test
# 预期：运行项目测试并显示通过汇总
```

### 结构、内存与执行链图解

#### 类型检查链路

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 类型检查链路                                                                   │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] TS 源码与 tsconfig                                                      │
│                                       ▼                                        │
│ [处理] 解析/绑定/类型检查                                                      │
│                                       ▼                                        │
│ [处理] JS 输出与 source map                                                    │
│                                       ▼                                        │
│ [输出] 浏览器或 Node 运行时                                                    │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 结构化类型

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 结构化类型                                                                     │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 源对象结构                                                              │
│                                       ▼                                        │
│ [处理] 目标类型契约                                                            │
│                                       ▼                                        │
│ [处理] 属性兼容与 excess property 检查                                         │
│                                       ▼                                        │
│ [输出] 运行时边界校验                                                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 泛型与条件类型

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 泛型与条件类型                                                                 │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 类型参数                                                                │
│                                       ▼                                        │
│ [处理] 约束 extends                                                            │
│                                       ▼                                        │
│ [处理] 推断/分发                                                               │
│                                       ▼                                        │
│ [输出] 复杂类型简化与可读性                                                    │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 模块与打包

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 模块与打包                                                                     │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 模块解析策略                                                            │
│                                       ▼                                        │
│ [处理] 编译/打包器                                                             │
│                                       ▼                                        │
│ [处理] 声明文件 .d.ts                                                          │
│                                       ▼                                        │
│ [输出] 缓存与发布产物                                                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 可空与错误

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 可空与错误                                                                     │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] strictNullChecks                                                        │
│                                       ▼                                        │
│ [处理] unknown/never                                                           │
│                                       ▼                                        │
│ [处理] 判别联合                                                                │
│                                       ▼                                        │
│ [输出] 错误边界与 exhaustiveness                                               │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 异步类型

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 异步类型                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Promise<T> 与 async/await                                               │
│                                       ▼                                        │
│ [处理] 取消与超时                                                              │
│                                       ▼                                        │
│ [处理] 并发上限                                                                │
│                                       ▼                                        │
│ [输出] 错误与重试类型                                                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 工程验证

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 工程验证                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 单元测试                                                                │
│                                       ▼                                        │
│ [处理] 类型检查                                                                │
│                                       ▼                                        │
│ [处理] 构建/打包                                                               │
│                                       ▼                                        │
│ [输出] 兼容性与发布                                                            │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 边界安全

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 边界安全                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 外部输入 unknown                                                        │
│                                       ▼                                        │
│ [处理] Schema/解析器校验                                                       │
│                                       ▼                                        │
│ [处理] 密钥不打包                                                              │
│                                       ▼                                        │
│ [输出] 依赖与供应链审计                                                        │
└────────────────────────────────────────────────────────────────────────────────┘
```

> [!WARNING]
> **安全与合规边界**：
