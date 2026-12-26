# TypeScript 零基础到类型体操与工程实战（22 课 + 2 附录）

> **官方权威文档直链**（适配基线：`TypeScript 5.x` · 核验 `2026-12`）：[TypeScript 官网](https://www.typescriptlang.org/) · [TypeScript 手册](https://www.typescriptlang.org/docs/handbook/intro.html) · [TypeScript Playground](https://www.typescriptlang.org/play)
> *定位说明：TypeScript **不是只能配 Vue！** 它是 **React、Next.js、Vue 3、Node.js、Cocos Creator 与 HarmonyOS ArkTS** 共同的编程语言底座！*

> **前置知识与本课定位**：请先掌握 [《现代 JavaScript 核心》](../javascript-core-course/现代JavaScript核心编程_ES6_异步_DOM_事件循环教程.html)。独立学通 TS，后面切 React / Vue / Node / 小程序 / Cocos 一通百通！

## 阶段一：理解 TS 本质与基础类型（第 1–6 课）
### 第 1 课 `【核心必学】` TS 只是“运行前消失的类型安全护栏”
TS 最终会被编译/擦除成纯 JS 运行——**记住：TS 类型只在编译期检查，绝不会自动校验后端运行时返回来的真实 JSON 脏数据！**
### 第 2 课 `【核心必学】` 必开 `strict: true` 与 `tsconfig.json`
关掉 `strict` 等于买车不系安全带；核心开关：`strictNullChecks`、`noImplicitAny`。
### 第 3 课 `【核心必学】` 基础类型与 **`unknown` 完胜 `any`！**
- `any`：直接关闭类型检查（污染全项目！）；
- **`unknown`**：代表“还不知道是什么”，使用前 **强制先做类型收窄**（最安全的万能接收类型！）。
### 第 4 课 `【核心必学】` `type` vs `interface` 实用选择
定义对象形状/对外扩展契约常用 `interface`；联合类型、映射类型、元组必用 `type`。
### 第 5 课 `【核心必学】` 联合类型、字面量类型与可辨识联合
```ts
type ApiRes<T> =
  | { ok: true; data: T }
  | { ok: false; error: string };
```
配合 `if (res.ok)` 自动精准收窄出 `res.data`！
### 第 6 课 `【核心必学】` 类型断言 `as` 与非空 `!` 的危险
别动不动 `data as User` 骗编译器——骗过了编译器，线上 `undefined.name` 照样崩！

<details>
<summary>自测：后端返回了一个 JSON 对象，你在 fetch 后写了 const user = (await res.json()) as User;，这能保证 user.age 一定是数字吗？</summary>
不能！TypeScript 类型会在编译后被完全擦除。边界处的外部数据必须用运行时校验库（如 Zod / Valibot）或手写类型守卫验证！
</details>

## 阶段二：函数、泛型与类型收窄（第 7–13 课）
### 第 7 课 `【核心必学】` 函数签名、可选参数、默认值与 `void` / `never`
`never` 在穷举检查 `default: const _x: never = state;` 里是防漏分支神器！
### 第 8 课 `【核心必学】` 类型收窄 4 招：`typeof`、`in`、`instanceof`、自定义类型守卫 `is`
### 第 9 课 `【核心必学】` 泛型基础（写一次，适配所有类型）
`function first<T>(arr: T[]): T | undefined { return arr[0]; }`
### 第 10 课 `【核心必学】` 泛型约束 `extends` 与 `keyof`
`function pickProp<T, K extends keyof T>(obj: T, key: K): T[K]` — 再也不怕属性名拼错！
### 第 11 课 `【核心必学】` 必背内置工具类型 8 剑客
`Partial` / `Required` / `Readonly` / `Pick` / `Omit` / `Record` / `ReturnType` / `Awaited`。
### 第 12 课 `【核心必学】` 枚举 `enum` vs 联合字面量 `as const`
现代 TS 圈越来越推荐 **`as const` 对象 + 联合字面量类型**（零额外运行时代码、Tree-shaking 更干净！）。
### 第 13 课 `【核心必学】` 运行时校验好搭档：`Zod` 直觉
一份 Schema 同时获得 **运行时防脏校验 + 编译期静态类型 `z.infer<>`**！

## 阶段三：工程化与实战进阶（第 14–22 课）
### 第 14 课 `【进阶精通】` 条件类型、映射类型与 `infer`（点到为止！）
**导师提醒**：业务代码以“**队友 3 秒能看懂**”为最高标准，别把普通 CRUD 写成 20 行炫技类型体操！
### 第 15 课 `【核心必学】` 声明文件 `.d.ts`、`declare` 与 `@types/*`
### 第 16 课 `【核心必学】` `import type` 与 ESM 模块规范
### 第 17 课 `【核心必学】` 严格空值检查下的优雅写法（`?.`、`??`）
### 第 18 课 `【核心必学】` 老 JS 项目渐进迁移 TS 策略
先开 `allowJs: true` + 从核心数据模型和工具函数逐步改 `.ts`。
### 第 19 课 `【核心必学】` TS + Vue 3 / React / Node / Cocos 衔接差异
衔接 [《Vue 3 实战》](../typescript-vue3-course/TypeScript_Vue3_工程化求职教程.html)、[《React 19 + Next.js》](../react-nextjs-echarts-course/React19_Nextjs与ECharts全栈教程.html) 与 [《HarmonyOS ArkTS》](../harmonyos-flutter-course/跨平台移动开发_HarmonyOS_ArkTS与Flutter教程.html)。
### 第 20 课 `【核心必学】` 常见 TS 编译报错 5 秒翻译
`Type 'string | undefined' is not assignable to 'string'`、`Property 'x' does not exist on type '{}'`、索引签名问题。
### 第 21 课 `【求职考证】` TS 面试高频 5 问
`any` vs `unknown` vs `never`、`type` vs `interface`、类型擦除与边界校验、泛型 `keyof`、`Partial/Pick/Omit`。
### 第 22 课 `【通关实战】` 用 TS 写一个零 `any` 类型安全 API 客户端封装
含 `ApiRes<T>` 可辨识联合、超时取消、错误窄化与 `tsc --noEmit` 零报错验收！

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
