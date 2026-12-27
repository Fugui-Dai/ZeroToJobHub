# TypeScript 零基础到类型体操与工程实战（22 课 + 2 附录）

> **官方权威文档直链**（适配基线：`TypeScript 5.x` · 核验 `2026-12`）：[TypeScript 官网](https://www.typescriptlang.org/) · [TypeScript 手册](https://www.typescriptlang.org/docs/handbook/intro.html) · [TypeScript Playground](https://www.typescriptlang.org/play)
> *定位说明：TypeScript **不是只能配 Vue！** 它是 **React、Next.js、Vue 3、Node.js、Cocos Creator 与 HarmonyOS ArkTS** 共同的编程语言底座！*

> **前置知识与本课定位**：请先掌握 [《现代 JavaScript 核心》](../javascript-core-course/现代JavaScript核心编程_ES6_异步_DOM_事件循环教程.html)。独立学通 TS，后面切 React / Vue / Node / 小程序 / Cocos 一通百通！

## 阶段一：理解 TS 本质与基础类型（第 1–6 课）

### 第 1 课 `【核心必学】` TS 只是“运行前消失的类型安全护栏”

很多新手误以为 TypeScript 是一门全新虚拟机运行的语言。大白话讲：**TS 就是给 JS 戴上的“施工安全帽 + 质检仪”**——写代码和打包前，编译器把拼错的字段名、传错的参数类型全部揪出来标红；但等真正编译出厂跑在浏览器或 Node 里时，**所有类型标注会被彻底擦除，剩下的还是纯纯的 JavaScript！**这意味着 TS 零运行时性能损耗，同时也意味着：**TS 绝不可能在运行时自动帮你拦住后端发过来的脏 JSON！**

```ts
// 编译前（TS 帮你抓错）：
function greet(name: string): string {
  return `你好，${name.toUpperCase()}`;
}
console.log(greet("alice")); // 预期输出：你好，ALICE
// greet(123); // 写代码瞬间就红线报错：Argument of type 'number' is not assignable to 'string'
```

**新手最容易踩的坑**：以为给 `fetch` 返回值写了个 `: User` 类型，上线后后端把 `age` 偷偷改成了 `null` 时 TS 会帮自己拦截。错！类型在运行前就已经消失了，外部接口和用户输入必须在边界做运行时校验。

### 第 2 课 `【核心必学】` 必开 `strict: true` 与 `tsconfig.json`

`tsconfig.json` 就像汽车的出厂安全配置单，而 **`"strict": true`** 就是主驾驶安全带！很多老教程为了让你少看红线，上来就教把 `strict` 关掉——这等于怕安全带勒脖子直接剪掉安全带，结果平时写着很爽，一上线满屏 `Cannot read properties of undefined` 翻车。开启 `strict: true` 会自动打开 `strictNullChecks`（强制处理 `null/undefined`）和 `noImplicitAny`（禁止偷偷变成 `any`），老师傅还会额外补一条 **`"noUncheckedIndexedAccess": true`**，连数组越界读取 `arr[99]` 都会标为可能 `undefined`！

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "ESNext",
    "moduleResolution": "Bundler",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noEmit": true
  },
  "include": ["src"]
}
```
```bash
npx tsc --noEmit   # 只做全项目类型检查，不产出多余 js 文件（CI 门禁必备命令）
```

**新手最容易踩的坑**：只在编辑器里看当前打开的一个文件有没有波浪线，改完公共类型后忘了跑全量 `npx tsc --noEmit`，结果别的未打开文件已经全红了，代码一推上去直接把团队构建打挂。

### 第 3 课 `【核心必学】` 基础类型与 `unknown` 完胜 `any`！

除了 `string`、`number`、`boolean` 和数组 `string[]`，TS 里有两个常被混用的“万能接收类型”：**`any`** 和 **`unknown`**。生活类比：**`any` 就像把安检门直接拔掉电源**，不管里面装的是水还是炸弹全放行，还会把免检病毒传染给下游所有变量；而 **`unknown` 是“未开箱的盲盒”**——什么东西都能先装进来，但你拆开用它之前，编译器逼你必须先做安检（`typeof` 或类型守卫），确认它是字符串后才允许调 `.trim()`！

```ts
function safeUpper(input: unknown): string {
  if (typeof input === "string") {
    return input.trim().toUpperCase(); // 经过安检，编译器确认它是 string！
  }
  return "非字符串输入";
}
console.log(safeUpper("  hello ")); // 预期：HELLO
console.log(safeUpper(404));        // 预期：非字符串输入
```

**新手最容易踩的坑**：一遇到看不懂的类型红线，顺手就贴个 `: any` 糊弄过去，结果把 TypeScript 写成了毫无意义的“AnyScript”，重命名字段时 IDE 根本找不到关联代码，上线照样全崩。日常原则：**能用 `unknown` 绝不用 `any`**。

### 第 4 课 `【核心必学】` `type` vs `interface` 实用选择

刚学 TS 最容易纠结：定义一个数据结构，到底该用 `interface`（接口）还是 `type`（类型别名）？生活比方：**`interface` 像公司的“职位说明书”**，专长是描述对象长什么样、支持 `extends` 继承，还能同名自动合并扩展（给第三方库补声明时特别香）；**`type` 则是“万能标签纸”**，不仅能贴给对象，还能给**联合类型（`A | B`）、元组（`[number, string]`）、原始类型别名和映射类型**贴标签——这些是 `interface` 干不了的。团队里选定一条统一规范即可：对象契约常用 `interface`，其余一律 `type`。

```ts
interface User {
  readonly id: string; // 只读属性，防止业务层误改主键
  name: string;
  email?: string;      // 问号代表可选属性
}
type Role = "admin" | "member" | "guest"; // 联合字面量只能用 type
type UserWithRole = User & { role: Role };

const u: UserWithRole = { id: "u1", name: "老周", role: "admin" };
console.log(u.name, u.role); // 预期：老周 admin
```

**新手最容易踩的坑**：在两个不同地方不小心写了两个同名的 `interface Config`，TS 居然不报错而是默默把它们合并到一起（Declaration Merging），导致莫名其妙多了必填字段！如果不需要合并扩展，用 `type` 反而会在重名时立刻报错提醒你。

### 第 5 课 `【核心必学】` 联合类型、字面量类型与可辨识联合

普通代码里表达接口状态，新手常写 `{ loading: boolean; error?: string; data?: User }`，结果会出现“既 `loading: true` 又有 `error` 又有 `data`”这种自相矛盾的非法状态！TS 的王牌设计模式叫**可辨识联合（Discriminated Union）**：就像快递的几个互斥状态单据，每张单据盖一个共同的标志章（如 `ok: true` 或 `ok: false`），只要用 `if (res.ok)` 分流，编译器就能精准收窄出对应分支独有的字段，绝不让你把失败态当成功态读！

```ts
type ApiRes<T> =
  | { ok: true; data: T }
  | { ok: false; error: string };

function renderUser(res: ApiRes<{ name: string }>) {
  if (res.ok) {
    return `欢迎你，${res.data.name}`; // 编译器 100% 确定这里必有 data
  }
  return `请求出错：${res.error}`;     // 编译器 100% 确定这里必有 error
}
console.log(renderUser({ ok: true, data: { name: "小陈" } })); // 预期：欢迎你，小陈
```

**新手最容易踩的坑**：把标志字段写成宽泛的 `type: string` 而不是具体的字面量 `"success" | "fail"`，编译器就无法根据 `if (res.type === "success")` 自动收窄出后续字段；记住标志章必须是**字面量类型**（如 `true/false` 或固定字符串）。

### 第 6 课 `【核心必学】` 类型断言 `as` 与非空 `!` 的危险

很多新人把 `as User` 和 `user!.name` 当成了“静音键”——只要 TS 报红线，顺手加个 `as` 或 `!` 红线就消失了。打个比方：**`as` 和 `!` 就是你在质检报告上强行签字“出了事我负责，别查了！”**它不会改变运行时数据的真实样子，只是蒙住了编译器的眼睛。万一真实运行中那个 DOM 元素没找到返回 `null`，或者接口少返回了字段，线上立刻 `TypeError` 白屏给你看！

```ts
// 危险写法（蒙蔽编译器）：const btn = document.querySelector("#submit")!;
// 安全写法（真正检查）：
function bindSubmit(el: Element | null) {
  if (!(el instanceof HTMLButtonElement)) {
    console.warn("未找到提交按钮，跳过绑定");
    return;
  }
  el.disabled = false; // 经过 instanceof 收窄，零断言、100% 安全！
}
```

**新手最容易踩的坑**：遇到类型完全不兼容时，有人甚至祭出双重强转 `x as unknown as TargetType` 硬塞过去——这是工程里最危险的红色警报之一，除非在极少数底层桥接代码并附详细注释，否则业务层严禁使用。

<details>
<summary>自测：后端返回了一个 JSON 对象，你在 fetch 后写了 const user = (await res.json()) as User;，这能保证 user.age 一定是数字吗？</summary>
不能！TypeScript 类型会在编译后被完全擦除。边界处的外部数据必须用运行时校验库（如 Zod / Valibot）或手写类型守卫验证！
</details>

## 阶段二：函数、泛型与类型收窄（第 7–13 课）

### 第 7 课 `【核心必学】` 函数签名、可选参数、默认值与 `void` / `never`

写函数类型就像定外卖订单：参数类型是食材清单，返回值类型是出餐成品。有两个容易混淆的特殊返回值：**`void`** 表示“我只管干活不关心返回值（类似 `console.log`）”；而 **`never`** 表示“**绝对不可能正常走到这里**”（例如函数必抛异常、死循环，或 `switch` 所有分支都处理完后剩下的 `default`）。在 `switch` 的 `default` 里把变量赋给 `never`，就成了最强“防漏分支警报器”——日后产品经理新增了一种订单状态，所有漏改的 `switch` 都会瞬间飘红！

```ts
type Status = "pending" | "paid" | "cancelled";

function labelOf(s: Status): string {
  switch (s) {
    case "pending":   return "待支付";
    case "paid":      return "已支付";
    case "cancelled": return "已取消";
    default: {
      const _exhaustive: never = s; // 若将来新增 "refunded" 而忘改此处，立刻编译报错！
      return _exhaustive;
    }
  }
}
console.log(labelOf("paid")); // 预期：已支付
```

**新手最容易踩的坑**：把可选参数放在了必填参数前面，例如 `function foo(a?: number, b: string)`，TS 直接编译报错！可选参数必须排在必填参数后面（或者给前面参数提供默认值）。

### 第 8 课 `【核心必学】` 类型收窄 4 招：`typeof`、`in`、`instanceof`、自定义类型守卫 `is`

拿到一个联合类型（比如 `string | number | Date`）或 `unknown` 时，怎么安全地一步步把范围缩成确切类型？这就是**类型收窄（Narrowing）**，好比海关安检的 4 道仪器：基本类型用 **`typeof`**（如 `typeof x === "string"`）；类实例用 **`instanceof`**（如 `x instanceof Date`）；区分不同对象形状用 **`in`**（如 `"email" in obj`）；而面对复杂外部 JSON，就自己写一个返回值带 **`v is User`** 的**自定义类型守卫函数**！

```ts
interface Cat { meow(): void }
interface Dog { bark(): void }

function isCat(pet: unknown): pet is Cat {
  return typeof pet === "object" && pet !== null && "meow" in pet;
}

function play(pet: Cat | Dog | string) {
  if (typeof pet === "string") return console.log("名字:", pet);
  if (isCat(pet)) return pet.meow(); // 编译器精确收窄为 Cat
  pet.bark();                        // 剩下的必然是 Dog！
}
play("橘猫"); // 预期：名字: 橘猫
```

**新手最容易踩的坑**：写自定义类型守卫 `function isUser(v: unknown): v is User` 时，如果函数体里的逻辑写太草率（比如直接 `return true`），编译器会完全信任你手写的 `v is User` 声明！所以守卫函数里的属性检查一定要实事求是。

### 第 9 课 `【核心必学】` 泛型基础（写一次，适配所有类型）

没有泛型时，你写一个“取出数组第一个元素”的函数：写死 `number[]` 就不能给 `string[]` 用，改成 `any[]` 又丢失了智能提示。**泛型 `<T>` 就像“类型世界的函数参数”**——调用时你塞进去的是 `User[]`，`<T>` 就自动变成 `User`，返回值也精准保留为 `User | undefined`！你不用写十份重复逻辑，也一丁点类型安全都不丢。

```ts
function firstItem<T>(list: readonly T[]): T | undefined {
  return list[0];
}
const n = firstItem([10, 20, 30]);       // 自动推导为 number | undefined
const s = firstItem(["ts", "js"]);       // 自动推导为 string | undefined
console.log(n, s?.toUpperCase());        // 预期：10 TS
```

**新手最容易踩的坑**：每次调用泛型函数都画蛇添足手动写 `firstItem<string>(["a"])`！其实绝大多数情况下 TS 都能从入参自动完美推导 `<T>`，只有空数组 `firstItem<string>([])` 等编译器猜不出时才需要显式指定。

### 第 10 课 `【核心必学】` 泛型约束 `extends` 与 `keyof`

有时候泛型 `<T>` 太自由了：如果你写个函数读取 `obj[key]`，随便传个不存在的 `"naem"`（拼错了 `name`！）肯定出 Bug。这时请出双子星：**`keyof T`** 能自动把对象 `T` 的所有合法属性名提取成联合字面量（如 `"id" | "name"`）；**`extends`** 给泛型加门禁约束（例如 `K extends keyof T`，意思是 `K` 必须是 `T` 身上真实存在的属性名之一）。装上这套护栏，哪怕你少打一个字母，键盘还没敲完 IDE 就立刻报警！

```ts
function getProp<T, K extends keyof T>(obj: T, key: K): T[K] {
  return obj[key]; // 返回值类型精准对应 T[K]，而不是宽泛的 union！
}
const book = { title: "TS 实战", pages: 320 };
const pages = getProp(book, "pages"); // 推导为精确的 number
// getProp(book, "pagse"); // 拼写错误瞬间红线报错！
console.log(pages + 10); // 预期：330
```

**新手最容易踩的坑**：把泛型里的 `extends` 误解成面向对象里的“子类继承”——在类型世界里，`A extends B` 的准确含义是 **“A 可以赋值给 B / A 至少满足 B 的形状约束”**，比如 `K extends keyof T` 表达的是“K 属于 T 的键集合的子集”。

### 第 11 课 `【核心必学】` 必背内置工具类型 8 剑客

业务开发里经常要从同一个 `User` 模型派生出各种变体：创建用户不需要 `id`、修改资料所有字段都可选、响应 DTO 要删掉 `password`。千万别复制粘贴出 5 份 `interface`（将来加个字段改漏一处就出 Bug）！TS 官方自带 8 个高频“类型加工模具”，**源头改一处，全项目自动联动同步**：
- `Partial<T>`（全变可选）· `Required<T>`（全变必填）· `Readonly<T>`（全变只读）
- `Pick<T, K>`（只挑几个字段）· `Omit<T, K>`（剔除敏感/多余字段）
- `Record<K, V>`（快速造字典）· `ReturnType<F>`（提取函数返回值类型）· `Awaited<T>`（拆开 Promise 拿到里层类型）。

```ts
interface User { id: string; name: string; passwordHash: string; age: number }

type PublicUser = Omit<User, "passwordHash">;            // 对外隐藏密码哈希
type UpdateUserDTO = Partial<Pick<User, "name" | "age">>;// 只允许按需改昵称或年龄
type RoleCountMap = Record<"admin" | "member", number>;  // 强类型计数字典

const patch: UpdateUserDTO = { name: "新名字" };
const stats: RoleCountMap = { admin: 2, member: 18 };
console.log(patch, stats);
```

**新手最容易踩的坑**：`Omit<User, "typoKey">` 在 TS 里如果你把要删的键名拼错了，居然不会报错！如果删的是敏感字段（比如把 `"passwordHash"` 误拼成 `"password"`），结果密码字段原样漏给了前端。重构删除敏感字段时务必把鼠标悬停在派生类型上核对最终字段清单。

### 第 12 课 `【核心必学】` 枚举 `enum` vs 联合字面量 `as const`

很多从 Java/C# 转过来的开发者习惯一上来就写 `enum OrderStatus { Pending, Paid }`。但在 JS/TS 生态里，传统数字 `enum` 有两大暗坑：一是编译后会生成奇怪的双向映射运行时代码，不利于 Tree-shaking 打包瘦身；二是数字枚举居然允许你把任意数字 `999` 直接赋值过去而不报错！因此现代 TS 团队更偏爱 **`as const` 常量对象 + 联合字面量类型**——零多余包装代码、自动补全丝滑、和原生 JS 100% 贴合！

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

**新手最容易踩的坑**：定义常量对象忘了在末尾加 **`as const`**！没加 `as const` 时，TS 会把 `OrderStatus.Pending` 宽泛地推成普通 `string`，导致上面的 `OrderStatus` 类型直接退化成 `string`，完全丧失枚举约束力。

### 第 13 课 `【核心必学】` 运行时校验好搭档：`Zod` 直觉

前面第 1 课说过，TS 的最大盲区是“编译后类型消失，挡不住线上脏 JSON”。难道我们既要手写一遍 TS `interface`，又要手写几十行 `if (typeof x.age !== "number")` 的校验代码吗？**Zod（或轻量替代 Valibot）**完美解决了这份双倍苦力：你只需写**一份 Schema（校验说明书）**，它既能在**运行时**把后端传错的数据/用户乱填的表单当场拦住，又能通过 **`z.infer<typeof Schema>`** 自动推导出 100% 同步的 TS 静态类型——一份真理，两头受益！

```ts
// 需先安装：npm i zod
import { z } from "zod";

const LoginSchema = z.object({
  email: z.string().email("邮箱格式不正确"),
  age: z.number().int().min(18, "需满 18 岁"),
});
type LoginInput = z.infer<typeof LoginSchema>; // 自动生成静态 TS 类型！

const parsed = LoginSchema.safeParse({ email: "dev@example.com", age: 22 });
if (parsed.success) {
  const user: LoginInput = parsed.data; // 运行时与编译期双重保真！
  console.log("校验通过:", user.email);
}
```

**新手最容易踩的坑**：直接用 `Schema.parse(raw)` 而没套 `try/catch`，一旦用户输入格式不对就会直接抛出未捕获异常；在接口和表单验证场景，推荐优先用 **`safeParse()`**，它返回 `{ success: true, data }` 或 `{ success: false, error }`，天然契合可辨识联合！

<details>
<summary>自测：为什么在 switch 处理联合类型时，在 default 分支写上 const _x: never = state; 能大幅降低后期改需求的 Bug 率？</summary>
当所有合法分支都被 case 覆盖时，default 里的 state 类型会被收窄成 never，编译顺利通过；一旦将来联合类型新增了新状态却忘了补充 case，state 就不再是 never，编译器会立刻报红线提醒你补全漏网分支。
</details>

## 阶段三：工程化与实战进阶（第 14–22 课）

### 第 14 课 `【进阶精通】` 条件类型、映射类型与 `infer`（点到为止！）

写基础库或组件库时，有时需要根据输入类型动态“算”出输出类型，这就是大家常听说的**类型体操**三板斧：**条件类型**像类型里的三元运算符 `T extends U ? X : Y`；**映射类型**像类型的 `for` 循环，批量遍历 `keyof T` 改属性修饰符；**`infer`** 则是“占位挖矿机”，从 `Promise<User>` 或函数返回值里把内部类型抠出来。但作为 20 年老师傅必须泼盆冷水：**日常业务代码以“队友 3 秒能看懂”为最高美德，千万别把普通 CRUD 写成 30 行嵌套递归炫技类型！**

```ts
// 实用小例子：手写简化版 Unwrap<T>，剥掉一层 Promise 外壳
type Unwrap<T> = T extends Promise<infer Inner> ? Inner : T;

type A = Unwrap<Promise<string>>; // 结果为 string
type B = Unwrap<number>;          // 结果为 number

// 映射类型：把对象所有属性都变成“字符串提示文案”
type ErrorMap<T> = { [K in keyof T]?: string };
const formErr: ErrorMap<{ name: string; age: number }> = { age: "年龄必填" };
console.log(formErr.age); // 预期：年龄必填
```

**新手最容易踩的坑**：过度沉迷复杂类型体操导致 IDE 补全卡顿 5 秒、报错信息吐出 200 行“天书”，同事改你代码时直接删掉类型改成 `any`。记住：**工具类型只封装那些全项目复用 5 次以上的通用模式**。

### 第 15 课 `【核心必学】` 声明文件 `.d.ts`、`declare` 与 `@types/*`

并不是全世界的 npm 包都是用 TS 写的，很多老牌工具库只有纯 `.js` 文件。TS 怎么知道它们有哪些函数和参数呢？靠的就是 **`.d.ts` 类型声明文件**——它就像一本“产品说明书”，里面**只有类型签名、没有实际实现代码**！社区维护了庞大的 DefinitelyTyped 仓库，遇到缺类型的纯 JS 包（比如 `lodash`），只需 `npm i -D @types/lodash` 就立刻拥有满血提示；如果是引入图片 `.svg` 或全局注入变量，自己写一份 `env.d.ts` 用 `declare` 告诉编译器即可。

```ts
// src/env.d.ts — 告诉编译器全局环境或静态资源模块长什么样
declare module "*.svg" {
  const src: string;
  export default src;
}
declare const __APP_VERSION__: string; // 例如 Vite/Webpack 构建期注入的常量
```
```bash
npm i -D @types/node   # 让 TS 认识 Node.js 内置的 process、fs、path 等 API
```

**新手最容易踩的坑**：在 `.d.ts` 文件里顺手写了普通业务执行代码（如 `console.log` 或函数体实现），或者漏写 `export {}` 导致类型意外泄漏到全局命名空间；记住 `.d.ts` 只负责“声明类型”，绝不参与运行。

### 第 16 课 `【核心必学】` `import type` 与 ESM 模块规范

在 TS 项目里导入其他文件时，你导入的东西可能有两种身份：一种是**真家伙**（函数、类、常量，编译成 JS 后必须保留），另一种是**纯图纸**（`interface`、`type`，编译后会被擦掉）。现代 TS（配合 Vite / esbuild / swc 等单文件极速编译器）强烈推荐给纯类型导入显式加上 **`import type`**！这就像快递贴“仅图纸”标签，打包器一眼就能放心地把它彻底剔除，绝不会因为残留无用的导入语句引发循环依赖或运行时 `does not provide an export` 报错。

```ts
// 推荐写法：运行时值与纯类型清晰分家
import type { User, Role } from "./models";
import { formatUser } from "./utils";

const demo: User = { id: "1", name: "小孙" };
console.log(formatUser(demo));
```
```json
// tsconfig.json 开启此项后，编译器会自动强制要求纯类型使用 import type
{ "compilerOptions": { "verbatimModuleSyntax": true } }
```

**新手最容易踩的坑**：开启 `isolatedModules` 或用 Vite 编译时，写 `export { User } from "./models"`（忘了加 `type`），结果浏览器报错找不到 `User` 导出！纯类型重导出务必写成 `export type { User } from "./models"`。

### 第 17 课 `【核心必学】` 严格空值检查下的优雅写法（`?.`、`??`）

打开 `strictNullChecks` 后，新手最常发愁：“到处都在提醒 `Object is possibly 'undefined'`，难道我要写一百层嵌套 `if` 吗？”其实学会 3 招优雅套路，代码反而比纯 JS 更短更干净：**第一招「卫语句早返回（Early Return）」**，函数开头先把空值挡掉，后面全是平坦直路；**第二招「可选链 `?.` + 空值合并 `??`」**安全读取深层属性；**第三招「过滤空值类型守卫」**，把 `(string | null)[]` 干净缩成 `string[]`（TS 5.5+ 甚至已能自动推导 `arr.filter(Boolean)` 的大部分简单谓词！）。

```ts
interface Profile { nick?: string | null; tags?: string[] }

function getDisplayNick(profile: Profile | null | undefined): string {
  if (!profile) return "未登录用户";                 // 卫语句早返回
  return profile.nick?.trim() || "匿名开发者";       // 可选链安全读取
}
const rawList: (string | undefined)[] = ["TS", undefined, "Node"];
const cleanList: string[] = rawList.filter((x): x is string => x !== undefined);
console.log(getDisplayNick(null), cleanList); // 预期：未登录用户 ['TS', 'Node']
```

**新手最容易踩的坑**：遇到空值报错就图省事直接打叹号 `profile!.nick!`！今天你觉得“这里肯定不为空”，下个月后端接口调整或用户未登录直链访问该页面时，这个 `!` 就是一颗定时白屏炸弹。

### 第 18 课 `【核心必学】` 老 JS 项目渐进迁移 TS 策略

公司里有一个跑了 3 年、几万行纯 JS 的老项目，想升级 TS 千万别搞“全员停工一个月一口气全重写”——99% 会烂尾！老师傅久经沙场的稳妥迁移路线是**渐进式四步走**：① 在 `tsconfig.json` 打开 **`"allowJs": true`**，允许 `.js` 和 `.ts` 和平共处；② 新写的功能和工具函数全部写 `.ts`；③ 优先把核心**数据模型、公共 `utils` 和 API 请求层**迁成 `.ts`，让全团队立刻享受自动补全红利；④ 旧文件每改一个模块就顺手改后缀加类型，最后再把 `strict: true` 彻底拧紧！

```json
{
  "compilerOptions": {
    "allowJs": true,
    "checkJs": false,
    "strict": true,
    "noEmit": true
  }
}
```
```js
// 暂时还没改成 .ts 的老 .js 文件，在顶部加一行注释就能提前享受 TS 检查！
// @ts-check
/** @param {number} a @param {number} b */
export function add(a, b) { return a + b; }
```

**新手最容易踩的坑**：迁移第一天就把整个老项目几百个 `.js` 批量重命名成 `.ts`，瞬间炸出 4,000 个红线报错，团队心态直接崩盘被迫回滚。记住：**小步快跑、逐个目录过关、每次 PR 零新增错误**才是正道。

### 第 19 课 `【核心必学】` TS + Vue 3 / React / Node / Cocos 衔接差异

学通纯净 TS 后，切进任何前端/大前端/跨端生态都只是换一套框架自带的“常用类型词汇”：
- **Vue 3**：核心是 `defineProps<{ title: string }>()`、`ref<User | null>(null)`，模板里自动解包，衔接 [《Vue 3 实战》](../typescript-vue3-course/TypeScript_Vue3_工程化求职教程.html)；
- **React 19 + Next.js**：核心是组件 `Props` 接口、`useState<User | null>(null)` 与事件类型 `React.ChangeEvent<HTMLInputElement>`，衔接 [《React 19 + Next.js》](../react-nextjs-echarts-course/React19_Nextjs与ECharts全栈教程.html)；
- **Node.js**：安装 `@types/node`，给 Express/Fastify 路由请求体配 Zod；
- **HarmonyOS ArkTS / Cocos**：ArkTS 是 TS 的超集/严格子集（**彻底禁止 `any` 和运行时动态改对象结构**），打好本课的强类型基础，切 [《HarmonyOS ArkTS》](../harmonyos-flutter-course/跨平台移动开发_HarmonyOS_ArkTS与Flutter教程.html) 几乎零门槛！

```ts
// 框架通用的纯 TS 状态建模思想：不依赖任何框架也能先跑通类型设计
interface SearchProps {
  placeholder?: string;
  onSearch: (keyword: string) => void;
}
const defaultProps: Required<Pick<SearchProps, "placeholder">> = {
  placeholder: "输入关键词...",
};
console.log(defaultProps.placeholder); // 预期：输入关键词...
```

**新手最容易踩的坑**：以为 React 或 Vue 的事件对象类型要死记硬背。其实把鼠标悬停在 `<input onChange={(e) => ...} />` 的 `e` 上，IDE 会直接把精确类型贴脸告诉你，需要抽成独立函数时复制过去即可！

### 第 20 课 `【核心必学】` 常见 TS 编译报错 5 秒翻译

TS 报错有时长得吓人，其实 80% 就那几句“黑话”，学会“从最后一行往上看”5 秒就能翻译成人话：
1. `Type 'string | undefined' is not assignable to type 'string'` → **你忘了处理空值！**补一个 `?? ""` 或 `if (!x) return`；
2. `Property 'x' does not exist on type '{}'` → **初始化空对象没给类型**（如 `const map = {}`），改写 `const map: Record<string, number> = {}`；
3. `Element implicitly has an 'any' type because expression of type 'string' can't be used to index type 'User'` → **拿普通 `string` 去查固定对象**，把 key 类型收窄为 `keyof User`；
4. `Argument of type 'unknown' is not assignable...` → **必须先 `typeof` 或守卫收窄**。

```ts
const user = { id: 1, name: "小赵" };
const key: keyof typeof user = "name"; // 用 keyof 约束键名，彻底消除索引报错
console.log(user[key]); // 预期：小赵
```

**新手最容易踩的坑**：遇到报错只看第一行密密麻麻的泛型展开，越看越慌；老师傅看 TS 报错**永远先拉到最底下一行**，根因（比如具体哪一个字段少传或类型不匹配）90% 都藏在最末两行！

### 第 21 课 `【求职考证】` TS 面试高频 5 问

求职前端/全栈岗位，TS 面试题几乎离不开这 5 道压箱底拷问，按下面思路答既专业又不背书：
1. **`any` vs `unknown` vs `never`**：`any` 关闭类型检查（危险）；`unknown` 是安全顶层类型，用前必须收窄；`never` 是底层不可能类型，用于 `switch` 穷尽检查；
2. **`type` vs `interface`**：对象契约与声明合并用 `interface`，联合/元组/条件映射类型必须用 `type`；
3. **类型擦除与运行时校验**：TS 类型编译后全擦除，外部接口数据必须用 Zod 或自定义类型守卫兜底；
4. **泛型与 `keyof`**：用 `<T, K extends keyof T>` 约束属性键名并返回精准 `T[K]`；
5. **内置工具类型**：随口能讲清 `Partial`、`Pick`、`Omit`、`Record`、`ReturnType` 的实战用途。

```ts
// 面试手写高频：自己实现一个简化版 MyPick<T, K>
type MyPick<T, K extends keyof T> = {
  [P in K]: T[P];
};
interface Task { id: number; title: string; done: boolean }
type TaskPreview = MyPick<Task, "id" | "title">;
const preview: TaskPreview = { id: 1, title: "准备面试" };
console.log(preview); // 预期：{ id: 1, title: '准备面试' }
```

**新手最容易踩的坑**：面试时被问“你在项目里用 TS 解决了什么实际痛点”，只干巴巴回答“给变量加了类型”；高分答法是讲具体案例——例如用**可辨识联合 + `never` 穷尽检查 + Zod 边界校验**，把线上 `undefined` 崩溃率和接口字段改名漏改率降为零。

### 第 22 课 `【通关实战】` 用 TS 写一个零 `any` 类型安全 API 客户端封装

作为本课毕业大作，我们把前 21 课的看家本领组装成一个真正能在生产复用的**零 `any` 类型安全请求客户端**：用 **`ApiRes<T>` 可辨识联合**彻底告别散落的 `try/catch`，用 **`unknown` + 运行时守卫函数 `validate`** 挡住后端脏 JSON，用 **`AbortSignal.timeout`** 防止请求挂死，并在写完后跑通 `npx tsc --noEmit` 零报错验收！

```ts
type ApiRes<T> =
  | { ok: true; data: T }
  | { ok: false; code: "HTTP" | "NETWORK" | "INVALID_DATA"; message: string };

async function requestJson<T>(
  url: string,
  validate: (raw: unknown) => raw is T,
  timeoutMs = 5000,
): Promise<ApiRes<T>> {
  try {
    const res = await fetch(url, { signal: AbortSignal.timeout(timeoutMs) });
    if (!res.ok) return { ok: false, code: "HTTP", message: `HTTP ${res.status}` };
    const raw: unknown = await res.json(); // 先接成 unknown，绝不用 any！
    if (!validate(raw)) {
      return { ok: false, code: "INVALID_DATA", message: "响应结构不符合预期" };
    }
    return { ok: true, data: raw };
  } catch (err) {
    const msg = err instanceof Error ? err.message : "未知网络错误";
    return { ok: false, code: "NETWORK", message: msg };
  }
}

// 使用示例：
interface Todo { id: number; title: string }
const isTodo = (v: unknown): v is Todo => {
  if (typeof v !== "object" || v === null) return false;
  const t = v as Record<string, unknown>;
  return typeof t.id === "number" && Number.isFinite(t.id) && typeof t.title === "string";
};
// 可复跑：isTodo({ id: 123 }) → false（只验 id 的写法会误放行）；isTodo({ id: 123, title: "写作业" }) → true
// const result = await requestJson("https://jsonplaceholder.typicode.com/todos/1", isTodo);
```

**新手最容易踩的坑**：封装请求函数时为了偷懒写成 `async function request<T>(url: string): Promise<T>` 然后直接 `return res.json() as T`——这其实是“伪类型安全”，一旦接口返回错误结构前端依然白屏；真正靠谱的客户端必须像上面一样把 `validate` 守卫（或 Zod Schema）接进边界里！（注意 `isTodo` 必须同时验 `id` 与 `title`，只验 `id` 的写法会被 `{id:123}` 骗过。）

<details>
<summary>自测：any 和 unknown 的核心区别是什么？</summary>
any 会彻底关闭类型检查让你对它做任何操作；unknown 保留类型安全，必须先经过 typeof / instanceof / 自定义守卫收窄后才能安全使用。
</details>

## 附录
### 附录 A 8 大内置工具类型速查
`Partial<T>`（全可选）· `Required<T>`（全必填）· `Readonly<T>`（只读）· `Pick<T,K>`（挑字段）· `Omit<T,K>`（删字段）· `Record<K,V>`（映射字典）· `ReturnType<F>`（函数返回值）· `Awaited<T>`（解 Promise）。

### 附录 B 5 大 TS 反模式
1. 满屏 `any` 或无脑 `as SomeType` 假装安全。
2. 关掉 `strict: true`。
3. 以为 TS 能在运行时拦住脏 JSON。
4. 在简单业务里过度堆砌晦涩类型体操。
5. 忽略 `undefined` 空值分支直接用 `!` 强行断言。

## 附录 C：工程高频 TypeScript 类型实战片段

### 1. 判别联合类型 + `never` 穷尽检查（改需求编译器自动帮你找漏网处！）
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
      const _exhaustive: never = res.code; // 新增错误码忘记处理时立刻编译报错！
      return _exhaustive;
    }
  }
}
```

### 2. `unknown` 安全校验替代 `any` + 实用工具类型
```ts
interface User { id: string; name: string; email: string; role: "admin" | "user" }
type UserCreateDTO = Omit<User, "id">;
type UserPatchDTO  = Partial<Pick<User, "name" | "email">>;

function isUser(v: unknown): v is User {
  return typeof v === "object" && v !== null && "id" in v && "email" in v;
}
```

### 3. 推荐 `tsconfig.json` 严格基线（新项目第 1 天必开）
```json
{
  "compilerOptions": {
    "target": "ES2022",
    "moduleResolution": "Bundler",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noEmit": true
  }
}
```

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 新项目第 1 天务必开 **`strict: true` + `noUncheckedIndexedAccess: true`**——现在严一点，将来线上少 90% 的 `Cannot read properties of undefined`！
2. 把 `any` 当红色警报！外部 JSON 接口响应先接成 **`unknown`**，再配合 **Zod / 类型守卫** 运行时校验后变身强类型。
3. 别为了炫技写出 8 层递归泛型让人看不懂；判别联合类型 + **`never` 穷尽检查** 才是团队 ROI 最高的日常超能力！

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：图省事满屏写 `any` 和 `as` 强转，编译器全绿上线却 `Cannot read properties of undefined`、把接口外部 JSON 直接当可信类型。救火顺序：① `tsconfig.json` 必开 `strict: true` 与 `noUncheckedIndexedAccess`；② 把 `any` 换成 `unknown` 并做类型守卫收敛；③ 外部 API 用 Zod 运行时校验。

### 三、随身工具箱与老手组合口诀
- Zod / Valibot（一份 Schema 同时得到 TS 类型与运行时接口校验）
- TypeScript Playground（在线快速测复杂类型推导并分享复现链接）
- tsc --noEmit（CI 类型门禁，比 IDE 波浪线靠谱）

> **组合用法口诀**：先定义清晰的数据联合类型（判别联合）→ 绝不用 `!` 非空断言掩盖风险 → CI 里跑 `tsc --noEmit` 做零类型错误门禁。

### 四、「一招验真」带徒弟自检
- **通关动作**：把一段接收外部 `JSON.parse()` 的 `any` 函数改成 `unknown` + 手写类型守卫（或 Zod Schema），验证传入缺失字段时会被安全拦截。
