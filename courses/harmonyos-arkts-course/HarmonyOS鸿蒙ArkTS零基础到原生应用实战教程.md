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
