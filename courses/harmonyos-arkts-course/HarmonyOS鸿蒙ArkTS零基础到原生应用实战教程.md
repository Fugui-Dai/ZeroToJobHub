# HarmonyOS 鸿蒙 ArkTS 零基础到原生应用实战（24 课 + 2 附录）

> **权威官方文档**：[华为开发者联盟 HarmonyOS 文档中心](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/application-dev-guide) · [ArkTS 语言规范](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/introduction-to-arkts) · [ArkUI 组件参考](https://developer.huawei.com/consumer/cn/doc/harmonyos-references/arkui-declarative-comp) · [DevEco Studio 官方下载](https://developer.huawei.com/consumer/cn/deveco-studio/)
>
> **为什么把鸿蒙 ArkTS 从 Flutter 中彻底拆分独立？** Flutter 是基于 Dart 的自绘跨端引擎，而 **HarmonyOS NEXT（纯血鸿蒙）是全新独立原生操作系统（Stage 模型 + ArkTS + ArkUI + 分布式/元服务能力）**，两者技术体系、工程目录与上架规范截然不同！学过基础 [《TypeScript》](../typescript-language-course/TypeScript零基础到类型体操与工程实战教程.html) 或 [《JavaScript》](../javascript-core-course/现代JavaScript核心编程_ES6_异步_DOM_事件循环教程.html) 的新手，看本课 2 周即可上手原生鸿蒙开发。

## 阶段一：DevEco Studio 起步与 ArkTS 语言红线（第 1–5 课）

### 第 1 课 `【核心必学】` 鸿蒙生态全景与 DevEco Studio 安装避坑
- **纯血鸿蒙（HarmonyOS NEXT / API 12+）核心定位**：不再兼容安卓 APK，统一采用 **HAP / HSP / HAR** 包格式与 **Stage 应用模型**。
- **DevEco Studio 安装提醒**：从华为开发者联盟官网下载最新稳定版（自带内置 Node/Ohpm/SDK），安装路径与工程目录严禁含中文；使用官方本地模拟器（Emulator）时需在 BIOS 开启 CPU 虚拟化（Intel VT-x / AMD-V）。

### 第 2 课 `【核心必学】` ArkTS 与 TypeScript 的 5 条致命语法差异！
> **大白话类比**：ArkTS 是 TypeScript 的**“高性能严格自律版”**——为了在手机上提前静态编译、不卡顿、省电，ArkTS 砍掉了 JS/TS 里一堆运行时动态花活！

| 常见 TS 写法 | ArkTS 是否允许 | 正确改写方式 |
| --- | --- | --- |
| `let x: any = 1` | ❌ **严禁 `any` / `unknown` 滥用** | 明确声明接口 `interface` / 类 `class` 或联合类型 |
| `obj['dynamicKey'] = 1` | ❌ 禁止动态给对象增删属性 | 用 `Map<string, number>` 或固定属性类 |
| 结构类型隐式兼容 | ⚠️ 受限（对象字面量需显式类型） | 给字面量显式声明接口/类类型 |
| `...obj` 对象展开 | ❌ 受限 | 显式逐字段拷贝或构造新实例 |
| `for..in` 遍历对象 | ❌ 禁止 | 用 `for..of` 遍历数组 / `Map` |

### 第 3 课 `【核心必学】` Stage 模型工程结构与 `module.json5` 清单详解
- `AppScope/app.json5`：全局包名（`bundleName`）、版本号、应用图标与名称。
- `entry/src/main/module.json5`：模块级配置，注册 `UIAbility`、权限列表（`requestPermissions`）与路由表。
- `oh-package.json5`：鸿蒙版 `package.json`，用 `ohpm`（OpenHarmony Package Manager）管理三方库。

### 第 4 课 `【核心必学】` UIAbility 生命周期全貌（`onCreate → onWindowStageCreate → onForeground → onBackground → onDestroy`）
- `onWindowStageCreate` 里通过 `windowStage.loadContent('pages/Index')` 加载首个 ArkUI 页面。
- 切后台（`onBackground`）释放相机/定位/高刷动画，切前台（`onForeground`）按需恢复数据；单实例（`singleton`）与多实例（`multiton / specified`）启动模式按业务选择。

### 第 5 课 `【核心必学】` 资源管理（`$r`）与深浅色/多语言自动适配
文字放 `resources/base/element/string.json`、颜色放 `color.json`（并在 `dark/element/color.json` 放夜间配色），代码里统一写 `$r('app.color.card_bg')` 和 `$r('app.string.app_title')`——系统切换深色模式时整套界面**零代码自动变色**！

## 阶段二：ArkUI 声明式组件、布局与状态管理精通（第 6–12 课）

### 第 6 课 `【核心必学】` `@Entry` / `@Component` 与链式属性语法
ArkUI 用 `@Component struct MyCard { build() { ... } }` 描述界面，样式属性像串珠子一样链式写在组件后面（`.width('100%').padding(16).borderRadius(12)`），同时支持 `vp`（虚拟像素，自适应不同屏幕密度）和 `fp`（字体像素，跟随系统老人大字模式缩放！）。

### 第 7 课 `【核心必学】` 六大核心容器：`Column / Row / Stack / Flex / Grid / RelativeContainer`
- 日常 80% 页面靠 `Column`（竖排）+ `Row`（横排）+ `Stack`（层叠）+ `Blank()`（自动把两边撑开的弹簧占位组件）搞定！
- 扁平化复杂对齐用 **`RelativeContainer`**，避免套 8 层 `Column/Row` 导致渲染性能下降。

### 第 8 课 `【核心必学】` 长列表性能优化：`List` + `ForEach` vs `LazyForEach`
- 几十条静态选项用 `ForEach`（务必传第 3 个参数 `keyGenerator` 唯一键值！）。
- 上百/上千条商品或信息流**必须用 `LazyForEach` + `cachedCount(3)` + `@Reusable` 组件复用**，滑动 120Hz 满帧不丢帧！

### 第 9 课 `【核心必学】` 互动工具——ArkUI 状态装饰器选型模拟器
`@State`、`@Prop`、`@Link`、`@Provide`、`@ObservedV2/@Trace` 傻傻分不清？点下方场景一秒查清正确写法：

> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `arkts_state_sim`。

### 第 10 课 `【核心必学】` 状态管理 V1 向 V2 演进与 `@Watch` / `@Monitor` 监听
新一代状态管理 V2（`@ComponentV2` + `@Local` + `@Param` + `@ObservedV2` + `@Trace`）彻底解决了 V1 嵌套对象不刷新、无法精准到属性级更新的老大难问题，新项目强烈建议优先掌握 V2 思维！

### 第 11 课 `【核心必学】` 优雅复用 UI：`@Builder`、`@Styles`、`@Extend` 与 `AttributeModifier`
把重复的按钮、卡片骨架抽成 `@Builder` 轻量构建函数或自定义 `@Component`，保持 `build()` 方法干净可读，单文件绝不堆砌上千行面条代码。

### 第 12 课 `【核心必学】` 现代路由推荐：`Navigation` + `NavPathStack`（替代老 `router`）
官方明确推荐用 **`Navigation`** 替代旧版 `ohos.router`——天然支持手机单栏、平板/折叠屏自动分栏（Split 模式）、系统路由表按需动态加载子模块以及丝滑转场动效！

## 阶段三：数据、网络、并发与系统能力（第 13–18 课）

### 第 13 课 `【核心必学】` 网络请求：`@kit.NetworkKit`（`http` / `rcp`）与拦截封装
别忘了先在 `module.json5` 声明 `ohos.permission.INTERNET`！封装统一请求客户端（超时、Header 注入、状态码统一处理、强类型 `interface` 反序列化），绝不直接在 UI 点击事件里裸拼 `http.createHttp()`。

### 第 14 课 `【核心必学】` 本地持久化三件套：`Preferences`、`RelationalStore（RDB）` 与沙箱文件
- 轻量键值对（主题/开关）→ `Preferences`（别忘调用 `flush()` 落盘！）。
- 结构化多表查询 → `RelationalStore`（内置 SQLite 引擎，配合 [《SQL 零基础到精通》](../sql-zero-to-pro/SQL数据库查询零基础到复杂报表与窗口函数精通教程.html) 秒上手）。
- 图片/下载文件 → 写入应用沙箱路径 `context.filesDir` / `cacheDir`。

### 第 15 课 `【进阶精通】` ArkTS 并发模型：`async/await`、`TaskPool` 与 `Worker`
> **大白话类比**：网络请求等 I/O 用 `async/await` 异步不卡界面；但如果你要解析 5MB 大 JSON 或处理高清图片滤镜（纯 CPU 耗时计算），必须扔给 **`TaskPool`（轻量自动回收线程池）**，否则主线程照样掉帧卡死！

### 第 16 课 `【进阶精通】` 系统 Picker 零权限访问相册/文件与隐私合规
鸿蒙大力推崇**“系统选择器（PhotoViewPicker / DocumentViewPicker）零敏感权限理念”**——让用户在系统安全弹窗里挑 1 张照片返回给你，App 根本不用申请读取整个相册的敏感权限，审核秒过、用户更放心！

### 第 17 课 `【进阶精通】` 动效体验：`animateTo` 属性动画、共享元素转场与弹簧曲线
合理使用 `curves.springMotion()` 物理弹簧曲线，拒绝生硬线性突变；控制同屏动画元素数量保 120fps 顺滑手感。

### 第 18 课 `【进阶精通】` 混合开发与原生桥接：`Web` 组件 JSBridge 与 NDK（C/C++）入门
复杂图文/活动页用 ArkUI `Web` 组件内嵌 H5 并通过 `javaScriptProxy` 安全通信；高性能音视频/算法库通过 `Node-API (NAPI)` 接入 C/C++ 模块。

## 阶段四：一次开发多端部署、元服务与上架实务（第 19–24 课）

### 第 19 课 `【进阶精通】` 一次开发多端部署：断点系统（`sm / md / lg`）与 `GridRow` 栅格
一套 ArkTS 代码优雅同时适配直板手机（`sm`）、折叠屏展开态（`md`）和平板/2-in-1（`lg`）：监听窗口宽度断点，动态切换底部 TabBar ↔ 侧边导航栏、单列列表 ↔ 双栏列表详情！

### 第 20 课 `【进阶精通】` 桌面万能卡片（FormExtensionAbility）与元服务免安装体验
理解卡片定时刷新/定点刷新机制与内存限制，设计“不用打开 App 就能在桌面一眼看清今日待办/快递状态”的轻量化体验。

### 第 21 课 `【进阶精通】` 模块化拆分：HAP / HSP / HAR 选型指南
- **HAP**：入口可执行包。
- **HAR**（静态共享包）：编译打包进引用方，适合工具库、通用 UI 组件库。
- **HSP**（动态共享包）：多模块运行时共享一份代码和资源，适合大型 App 降包体积。

### 第 22 课 `【进阶精通】` DevEco Profiler 性能体检与冷启动优化
排查首屏白屏：延迟非首屏 SDK 初始化、主线程禁同步读大文件、长列表全上 `LazyForEach`、避免在 `build()` 里做高耗时循环计算。

### 第 23 课 `【进阶精通】` 鸿蒙签名证书（`.p12 / .cer / .p7b`）与华为应用市场（AGC）上架避坑
区分调试签名与正式发布签名；重点自检隐私政策首次启动弹窗同意前**绝不提前采集设备信息或初始化第三方统计 SDK**！

### 第 24 课 `【通关实战】` 用 ArkTS + Navigation + RDB 打造一款“多端适配个人知识笔记 App”
实现首页断点栅格列表（手机单列 / 折叠屏双栏）、新增编辑页、关键词筛选、RDB 本地落盘、自动深浅色切换，在 DevEco 本地模拟器或真机跑通全流程！

## 附录
### 附录 A 鸿蒙开发核心概念与安卓/前端对照速查
| 概念 | 前端 / Web 类比 | Android 类比 | HarmonyOS 对应 |
| --- | --- | --- | --- |
| 应用包 | Bundle | APK / AAB | HAP / APP |
| 页面入口容器 | SPA Root | Activity | UIAbility + WindowStage |
| 路由栈 | React/Vue Router | Navigation Compose | `Navigation` + `NavPathStack` |
| 包管理器 | `npm / pnpm` | Gradle | `ohpm` + `hvigor` |
| 轻量键值存储 | `localStorage` | DataStore | `Preferences` |

### 附录 B 新手必记 5 条 ArkTS 编译避坑口诀
1. 不写 `any`，数据结构先建 `interface` 或 `class`。
2. 嵌套对象要刷新，直接上 `@ObservedV2` + `@Trace`。
3. 列表超 30 条，坚决用 `LazyForEach` + 唯一 key。
4. 选照片选文件，优先调系统 Picker 少申权限。
5. 路由选 `Navigation`，别再在新项目里堆旧 `router`！

### 附录 C：可运行阶梯实验与验收指南（含失败路径）

#### C1 诚实证据边界声明

- 本附录的 **Node.js 状态心智模型小演示** 在 Node 24 实跑过、贴的是真实输出；它只演示「值拷贝 vs 引用共享」的 JS 语言语义。
- **重要边界：以下 ArkTS 代码依据华为开发者官网公开语法与教材编写，未在本机 DevEco Studio 编译运行，也未有鸿蒙真机/模拟器；API 细节、装饰器版本（V1/V2）与可编译性以华为开发者官网最新文档为准。** 绝不假装「真机跑通」或「生产性能数据」。
- 本课 `prereq_level=需先修`，不是零基础课。

#### C2 阶梯实验（4 个递进：值拷贝 vs 引用 → 严格类型 → 状态流选型 → LazyForEach）

**实验 1（Node.js 可实跑）：状态单向数据流的心智模型——值拷贝 vs 引用共享**

```javascript
// state_model.mjs — 在 Node 24 下 `node state_model.mjs` 直接跑
// 1) 基本类型：赋值的是「值」，改副本不影响原值
let a = 1; let b = a; b = 2;
console.log("primitive:", a, b);                    // 1 2
// 2) 对象：变量存的是「引用」，两个变量指向同一个对象
const s1 = { count: 0 }; const s2 = s1;
s2.count += 1;
console.log("object shared:", s1.count, s2.count);  // 1 1
// 3) 想各改各的：要浅拷贝出新对象（... 只复制第一层）
const s3 = { count: 0 }; const s4 = { ...s3 };
s4.count += 1;
console.log("shallow copy:", s3.count, s4.count);    // 0 1
// 4) 浅拷贝里嵌套对象仍共享（“深一层”的坑：@State 嵌套对象/数组常见）
const nested = { user: { name: "小明" } };
const clone = { ...nested }; clone.user.name = "小红";
console.log("nested shared:", nested.user.name);     // 小红
```

**真实输出（Node 24，实测）**

```text
primitive: 1 2
object shared: 1 1
shallow copy: 0 1
nested shared: 小红
```

**读法**：`@Prop` 是父→子的**单向值拷贝**（子改不影响父）；`@Link` 是**双向引用共享**（子改父也变）；`AppStorage` 是全局单例。**把「共享一份引用」误当成『各改各的副本』是最常见状态 bug 之源**。

**实验 2（ArkTS，静态示例·未在本机编译）：禁用 any 的严格类型写法 vs 弱类型 JS 写法**

```ts
// ✗ 弱类型 JS 写法（ArkTS 编译器会报错）：any 失去类型检查、动态增属性不行
let x: any = 1;
let obj = {};
obj["dynamicKey"] = 1;            // ✗ ArkTS 禁止给对象动态增删属性
for (const k in obj) { ... }      // ✗ for..in 禁止

// ✓ ArkTS 严格类型写法：先定接口，再写字段；字典用 Map
interface User { id: number; name: string; }
const u: User = { id: 1, name: "小明" };   // 对象字面量必须有明确类型
const score = new Map<string, number>();
score.set("小明", 98);
```

**失败路径**：写 `any`/`unknown` 滥用、`obj[动态key]`、`for..in`、对象展开 `...obj` → DevEco 编译报 `arkts-no-any-unknown` / 动态属性类错误；改 `interface`+类字段/`Map` 就好（API 与报错原文以官方文档为准）。

**实验 3（ArkTS，静态示例·未在本机编译）：@State / @Prop / @Link / AppStorage 选型矩阵**

| 装饰器 | 方向 | 谁能改 | 典型场景（选型） |
|---|---|---|---|
| `@State` | 本组件私有状态 | 只有本组件 | 本页输入框、弹窗开关；父传入初值后子改不回传 |
| `@Prop` | 父 → 子 单向（值拷贝） | 父可变，子只读 | 展示型子组件、卡片标题（子改不影响父） |
| `@Link` | 父 ↔ 子 双向（同一份） | 父与子都可改 | 子组件表单回写父状态、折叠面板 |
| `AppStorage` | 全局单例（`@StorageLink`/`@StorageProp`） | 全应用共享 | 主题、登录用户、跨页面全局设置 |
| V2 `@ComponentV2` + `@Local` / `@Param` | V2 新模型 | `@Local` 本组件可变；`@Param` 父传入只读 | 新项目优先 V2；`@ObservedV2` + `@Trace` 处理深层对象 |

```ts
// 简化示意（未在本机编译 · 以官方最新文档为准）
@Entry @Component struct Parent {
  @State count: number = 0;                      // 本组件私有状态
  build() {
    Column() {
      Text(`父: ${this.count}`)
      Child({ value: this.count, onAdd: () => { this.count++; } }) // @Param 父传入 + @Event 回调
      LinkChild({ count: $count })               // @Link 传 $count：子改父子一起变
    }
  }
}
@Component struct LinkChild {
  @Link count: number;                           // 双向绑定：子改父也变
  build() { Button("+1").onClick(() => { this.count++; }) }
}
```

**失败路径**：子组件用 `@Prop count` 改 `this.count++` → **父组件不会变**（只改了本地拷贝）；要父子同步必须换 `@Link` 或 `@Event` 回调。V1 的 `@State` 只能修饰本组件（不能 `@State` 传参）；V2 用 `@ComponentV2` + `@Local`/`@Param`，别把 V1 和 V2 装饰器混写。
**V1→V2 迁移认知**：`@Component`→`@ComponentV2`；`@State`→`@Local`；`@Prop`→`@Param`（只读）；`@Link`→`@Param`+`@Event` 或用 `@Provider/@Consumer`；`@Observed/@ObjectLink`→`@ObservedV2`+`@Trace`。以官方迁移文档为准，逐组件迁、别全仓一刀切。

**实验 4（ArkTS，静态示例·未在本机编译）：`ForEach` 全量渲染 vs `LazyForEach` 懒加载**

```ts
// ✗ 反例：10000 条数据用 ForEach 一次全建 → 首屏卡死、滚动掉帧
ForEach(this.items, (item: Item) => { ItemCard({ item: item }) })

// ✓ 正例：LazyForEach 只渲染可见项 + 数据源实现 IDataSource
class MyDataSource implements IDataSource {
  private data: Item[] = [];
  totalCount(): number { return this.data.length; }
  getData(index: number): Item { return this.data[index]; }
  registerDataChangeListener(listener: DataChangeListener): void { /* 注册 */ }
  unregisterDataChangeListener(listener: DataChangeListener): void { /* 注销 */ }
}
LazyForEach(this.dataSource,
  (item: Item) => { ListItem() { ItemCard({ item: item }) } },
  (item: Item) => item.id.toString())   // 第三个 keyGenerator：稳定 key 防复用错乱
```

**失败路径**：`ForEach` 一万条 + 每项图片 → 启动慢/掉帧；`LazyForEach` 的 `IDataSource` 没实现 `totalCount/getData/registerDataChangeListener` → 编译/运行不显示；`keyGenerator` 用 index → 数据变更后列表复用错位。**以 DevEco Profiler 的帧率/内存实测为准（本机未跑，不能编数字）**。

#### C3 常见踩坑排查表

| 症状 | 根因 | 排查命令/方法 | 正确修复 |
|---|---|---|---|
| 子组件改了数字，父组件文本不变 | `@Prop` 是单向值拷贝 | 看装饰器；打日志看 this.count | 父↔子都要改 → `@Link` 或 `@Event` 回调 |
| 改深层对象界面不刷新 | `@State` 只观察第一层；嵌套对象还是同一引用 | DevEco 日志；看是否改了嵌套字段 | 换新对象（`{...old, key:new}`）或 V2 `@ObservedV2`+`@Trace` |
| 列表 10000 条启动卡 | `ForEach` 全量渲染 | DevEco Profiler 看首帧耗时 | 换 `LazyForEach`+`IDataSource`+稳定 keys |
| 编译报 `any/unknown` 类错误 | 写了 `any`、动态增属性、`for..in` | DevEco Build 报错原文 | 显式 `interface`/类/`Map`，逐字段写 |
| 页面变量丢失/刷新回 0 | 把全局当 `@State` 放页内；没进 AppStorage | 看变量声明位置 | 全局用 `AppStorage` + `@StorageLink`；这页只留 `@State` |
| V1/V2 装饰器混写报错 | `@Component` 里用了 `@Local/@Param` | 看组件声明 | V2 用 `@ComponentV2` 配套 `@Local/@Param`，别混 |

#### C4 验收自测题（4 题，先答再看）

<details>
<summary>1. 为什么 `@State count` 里改嵌套对象的字段有时不刷新？</summary>
`@State` 只能观察第一层赋值；只改嵌套对象内部字段，引用没变 → 不触发刷新。办法：替换整个对象（`this.obj = {...this.obj, field: v}`）或用 V2 `@ObservedV2` + `@Trace`。设计取舍：浅层替换简单但大对象有成本；V2 深层观察更强。
</details>

<details>
<summary>2. 父组件传值给子组件，子组件改了要回传，`@Prop` 还是 `@Link`？</summary>
要回传必须 **`@Link`**（双向共享同一份）或 `@Event` 回调；`@Prop` 是**单向值拷贝**，子改只改本地副本，父不会变。设计取舍：@Prop 单向更可控，@Link 方便但双边耦合强，数据流向要可控。
</details>

<details>
<summary>3. 10000 条列表用 `ForEach` 卡顿，怎么改？</summary>
改 `LazyForEach` + `IDataSource`（`totalCount/getData/registerDataChangeListener`），并提供稳定 `keyGenerator`（如 item.id）；只渲染可见项。依据：本附录实验4；性能数字要自己 DevEco Profiler 实跑，不能编。
</details>

<details>
<summary>4. V1 到 V2 的 `@State` / `@Prop` 大致怎么对应？</summary>
`@Component`→`@ComponentV2`；`@State`→`@Local`；`@Prop`→`@Param`（只读）；`@Link` 可用 `@Param`+`@Event` 或 `@Provider/@Consumer`；`@Observed/@ObjectLink`→`@ObservedV2`+`@Trace`。以华为开发者官网最新迁移文档为准、逐组件迁。
</details>


## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 切忌把前端 TS 的 `any`、动态挂属性和 `...obj` 随意搬进 ArkTS——一开始就老实建 `interface` 和 `class`，编译零报错、运行时快如原生。
2. 嵌套对象属性修改导致 UI 不刷新是鸿蒙第一高频坑：新项目直接用状态管理 V2 的 `@ObservedV2 + @Trace`（搭配 `@ComponentV2/@Local`），一行彻底根治！
3. 选照片/选文档优先调系统安全 Picker（`PhotoViewPicker`），无需申请敏感全局读写权限；页面路由新项目一律用 `Navigation + NavPathStack` 替代老 `router`。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 审核与性能双坑：一是把 500 条商品列表塞进普通 `ForEach` 导致首屏卡死白屏（必须换 `LazyForEach + cachedCount + @Reusable`）；二是隐私弹窗用户还没点同意就提前初始化第三方统计 SDK 导致 AGC 审核秒拒！救火顺序：① 延迟初始化一切非首屏 SDK 至隐私同意回调后；② 列表全换 `LazyForEach` 并用 Profiler 核验帧率。

### 三、随身工具箱与老手组合口诀
- DevEco Studio（内置 Previewer 实时预览、本地 Emulator 模拟器与 ArkUI Inspector）
- ohpm & hvigor（鸿蒙官方依赖包管理与构建工具）
- DevEco Profiler（排查冷启动耗时、掉帧与内存峰值）

> **组合用法口诀**：严格静态类型建模 → Column/Row/RelativeContainer 搭骨架 → V2 @ObservedV2/@Trace 管状态 → Navigation 路由 + 断点一多适配 → 系统 Picker 保合规

### 四、「一招验真」带徒弟自检
- **通关动作**：能在模拟器中同时验证直板手机（sm）与折叠屏展开态（md）的双栏自适应布局，且用 `LazyForEach` 滑动 200 条列表满帧不卡、RDB 数据重启不丢。
