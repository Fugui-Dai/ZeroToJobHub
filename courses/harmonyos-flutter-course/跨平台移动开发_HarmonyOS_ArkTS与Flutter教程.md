# HarmonyOS NEXT（ArkTS / ArkUI）原生开发实战

> **官方下载与权威文档直链**（适配基线：`HarmonyOS NEXT ArkTS · Flutter 3.x / Dart 3.x` · 核验 `2026-12`）：[华为开发者文档中心](https://developer.huawei.com/consumer/cn/doc/) · [Flutter 官网](https://flutter.dev/) · [Flutter 文档](https://docs.flutter.dev/) · [Dart 官网](https://dart.dev/) · [pub.dev 包仓库](https://pub.dev/)
> *安全提示：一律从上方官网下载 DevEco Studio、Flutter SDK 与依赖包；涉及签名证书 `.p12`/`.jks`/密钥文件绝不提交 Git！*

> **前置知识与本课定位**：建议先具备基础编程与界面概念（[《TypeScript + Vue 3》](../typescript-vue3-course/TypeScript_Vue3_工程化求职教程.html) 或 [《Kotlin 零基础》](../kotlin-zero-to-job/Kotlin_零基础到精通与跨平台实战教程.html)）。本课帮你同时看懂国内大热的 **HarmonyOS（鸿蒙 ArkTS）** 和全球主流跨平台框架 **Flutter**！

> **拆分导航**：本课聚焦 **HarmonyOS NEXT 原生 ArkTS / ArkUI 开发**。跨平台 Flutter 与 Dart 3 已拆分为独立姊妹课 [《Flutter 与 Dart 3 跨平台应用开发实战》](../flutter-dart-course/Flutter与Dart3跨平台应用开发实战教程.html)，两门课可按目标平台单独选修。

## 阶段一：选型全景与开发环境（第 1–4 课）
### 第 1 课 `【核心必学】` 移动开发四大路线怎么选？
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `mobile_cross_matrix`。
### 第 2 课 `【核心必学】` 声明式 UI 共通哲学（学通一个，全通！）
SwiftUI、Jetpack Compose、**ArkUI** 与 **Flutter** 底层都是同一个核心思想：**`UI = f(state)`**（你不再手动找控件改文字，而是改状态变量，框架自动高效重绘界面！）。
### 第 3 课 `【核心必学】` Flutter 三端安装（Win / macOS / Linux）
从官网解压 Flutter SDK 并加入 `PATH`，运行 **`flutter doctor`** 逐项补齐缺失项；**诚实提醒**：编译上架 **iOS App 仍需一台 macOS + Xcode 环境**（Windows 无法直接签名打包 iOS 正式包！）。
### 第 4 课 `【核心必学】` 华为 DevEco Studio 环境与鸿蒙模拟器
从 [华为开发者官网](https://developer.huawei.com/consumer/cn/doc/) 下载 **DevEco Studio**，新建 Empty Ability 跑通第一个 Previewer 预览与模拟器！

## 阶段二：HarmonyOS / ArkTS 核心通关（第 5–11 课）
### 第 5 课 `【核心必学】` ArkTS 与 TypeScript 的核心差异
ArkTS 在 TypeScript 基础上做了更严格的**静态类型约束**（禁止随手 `any`、限制动态增删对象属性等），目的就是为了提升运行性能与内存安全。
### 第 6 课 `【核心必学】` `UIAbility`、页面路由与生命周期
理解 `onCreate`、`onWindowStageCreate`、`onForeground`、`onBackground`、`onDestroy`（后台保存状态，前台恢复刷新）。
### 第 7 课 `【核心必学】` `ArkUI` 布局四剑客：`Column`、`Row`、`Stack`、`Flex`
搭配 `List` / `LazyForEach` 做高性能长列表（绝不用普通 `ForEach` 硬塞 5000 条图文！）。
### 第 8 课 `【核心必学】` 状态管理（`@State` / `@Prop` / `@Link` / V2 装饰器理念）
区分组件私有状态、父传子单向只读、父子双向绑定与跨层级共享（以最新官方 V2 状态管理文档为准）。
### 第 9 课 `【核心必学】` 网络请求、JSON 解析与本地持久化（Preferences / RDB）
封装统一 HTTP 层处理超时与错误码；敏感令牌用安全存储而非明文偏好设置！
### 第 10 课 `【核心必学】` 权限申请、隐私弹窗与“一次开发多端部署”
先弹窗说明用途再申请相机/定位等敏感权限；用断点栅格适配手机、折叠屏与平板。
### 第 11 课 `【进阶精通】` 鸿蒙 HSP/HAR 模块化与服务卡片（FormExtension）认知
把通用组件拆成共享包；用桌面卡片提供高频信息直达体验。

<details>
<summary>自测：为什么 HarmonyOS 的 ArkTS 不允许像普通 JS 那样随便写 any 或运行时动态塞属性？</summary>
严格静态类型检查可以在编译与 AOT 优化阶段提前消除类型歧义与隐藏崩溃，并显著提升移动设备上的运行效率与内存占用表现。
</details>

## 阶段三：Flutter & Dart 跨平台实战（第 12–19 课）
### 第 12 课 `【核心必学】` Dart 3 速通（空安全、模式匹配、async/await）
会 TS 或 Kotlin 的人 1 天就能上手 Dart 3：强类型、空安全 `? / !`、`final / const`、`Future / Stream`。
### 第 13 课 `【核心必学】` 一切皆 `Widget`：`Stateless` vs `Stateful`
理解 Widget（轻量配置蓝图）→ Element → RenderObject 三层树；多用 `const` 构造函数减少无谓重绘！
### 第 14 课 `【核心必学】` 布局核心约束口诀
牢记 Flutter 第一铁律：**“约束向下传递，尺寸向上回报，父组件决定位置。”**（`Row/Column` 溢出黄黑条纹常见解法就是加 `Expanded` / `Flexible`！）。
### 第 15 课 `【核心必学】` 路由导航（`go_router`）与深链 Deep Link
统一管理页面栈、参数传递与登录守卫拦截。
### 第 16 课 `【核心必学】` 状态管理选型：`ChangeNotifier/Provider`、`Riverpod`、`Bloc`
小项目用内置 `ValueNotifier`/`Provider` 足够；中大型团队项目首选 **`Riverpod`** 或 **`Bloc`**，绝不盲目套一堆复杂框架！
### 第 17 课 `【核心必学】` 网络（`dio`）、序列化与本地存储
统一拦截器注入 Token 与错误提示；用 `ListView.builder` 懒加载长列表。
### 第 18 课 `【进阶精通】` 原生桥接：`MethodChannel` 与 FFI
需要调用平台独有能力（蓝牙、车载 SDK、相机底层）时，通过 `MethodChannel` 与 Kotlin/Swift 通信。
### 第 19 课 `【进阶精通】` Flutter 性能优化与打包（DevTools）
开启 Profile 模式看帧率（60/120fps），排查主线程耗时、大图未压缩和过度 `setState` 全页重绘。

## 阶段四：共性工程、测试与上架发布（第 20–24 课）
### 第 20 课 `【核心必学】` 适配暗黑模式、字号缩放与全面屏安全区
用 `SafeArea` 避开刘海/底部指示条，避免写死像素高度导致系统大字模式下文字截断！
### 第 21 课 `【核心必学】` 自动化测试（单元 / Widget 测试）
至少覆盖核心业务纯函数与登录/表单关键 UI 状态。
### 第 22 课 `【核心必学】` 签名打包与隐私合规上架必查
核对 App 隐私政策、第三方 SDK 清单、最小权限申请理由及应用截图规范；**签名私钥离线加密备份（丢了无法覆盖更新老 App！）**。
### 第 23 课 `【求职考证】` 面试高频题与避坑
高频问：声明式 UI 原理、`@State/@Prop/@Link`、Flutter 三棵树、Constraints 规则、`const` 优化、跨端与原生通信方式。
### 第 24 课 `【通关实战】` 最小双端任务清单 App 验收
分别或任选一端完成含「列表 + 新增/完成 + 本地持久化 + 暗黑模式 + 空状态」的干净待办 App，附截图与 README 推至 GitHub！

<details>
<summary>自测：在 Windows 电脑上开发完 Flutter 项目，能不能直接打出可上架 App Store 的 iOS 正式包？</summary>
不能。iOS 编译签名与 Xcode 上传强依赖 macOS 环境（本地 Mac 或合规云端 macOS CI 构建机）。
</details>

## 附录
### 附录 A ArkTS / Flutter 常用组件对照表
| 功能 | HarmonyOS ArkUI | Flutter |
| --- | --- | --- |
| 竖向/横向布局 | `Column` / `Row` | `Column` / `Row` |
| 层叠布局 | `Stack` | `Stack` |
| 懒加载列表 | `List` + `LazyForEach` | `ListView.builder` |
| 按钮/文本 | `Button` / `Text` | `ElevatedButton` / `Text` |
| 输入框 | `TextInput` | `TextField` |

### 附录 B 5 大跨平台高频坑点
1. Flutter `Row`/`Column` 出现黄黑溢出斑马线 → 用 `Expanded` / `SingleChildScrollView` 解决。
2. 鸿蒙长列表直接 `ForEach` 渲染几千条卡顿 → 改用 `LazyForEach` 复用。
3. 忘记保存 App 发布签名密钥（丢了直接无法更新老用户 App！）。
4. 把网络/大图解码放在 UI 主线程造成掉帧。
5. 跨平台过度追求“100% 像素级共用”而忽略 Android/iOS/鸿蒙原生返回手势与权限习惯差异。

### 附录 C：HarmonyOS NEXT（ArkTS）`LazyForEach` 列表数据源最小骨架

```typescript
// 关键点：大数据列表优先用 LazyForEach + 稳定唯一键，避免一次性渲染卡顿
class SimpleDataSource implements IDataSource {
  private items: string[] = [];
  constructor(items: string[]) { this.items = items; }
  totalCount(): number { return this.items.length; }
  getData(index: number): string { return this.items[index]; }
  registerDataChangeListener(_listener: DataChangeListener): void {}
  unregisterDataChangeListener(_listener: DataChangeListener): void {}
}

@Entry
@Component
struct FastListPage {
  private data = new SimpleDataSource(Array.from({ length: 500 }, (_, i) => `任务 #${i + 1}`));

  build() {
    List({ space: 8 }) {
      LazyForEach(this.data, (item: string) => {
        ListItem() {
          Text(item).fontSize(15).padding(12).width('100%')
        }
      }, (item: string) => item) // 稳定唯一 key
    }
    .padding(16)
  }
}
```

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. HarmonyOS NEXT（ArkTS）严守**类型严格化**（禁止 `any`、禁用运行时动态改对象形状），状态管理分清 `@State / @Prop / @Link / @ObservedV2`，列表长数据必用 **`LazyForEach`**！
2. 涉及系统权限（相机/位置/蓝牙），先查 `ohos.permission.*` 与签名证书 profile，真机调试时务必在 `DevEco Studio` 里核对自动签名匹配当前设备 UDID。
3. 鸿蒙工程升级 SDK 版本常遇依赖 API 变更——锁稳 API 版本，新老特性先在空白 Demo 工程验证通再迁主业务。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：把旧版 HarmonyOS Java/JS 写法往 HarmonyOS NEXT（ArkTS）上套直接编不过、`@State` 嵌套深层对象改了属性 UI 不刷新、忘在 `module.json5` 声明权限闪退。救火顺序：① 严格锁死 API Version 与 ArkTS 严格类型检查；② 嵌套对象改 `@Observed`/`@ObjectLink` 或不可变替换；③ 查 DevEco HiLog 首个权限/异常行。

### 三、随身工具箱与老手组合口诀
- DevEco Studio（ArkUI 实时预览、ArkTS 检查与 Hilog 真机分析）
- SmartPerf（鸿蒙真机帧率、功耗与卡顿火焰分析）
- ohpm（OpenHarmony 官方包管理器）

> **组合用法口诀**：DevEco Studio 真机/模拟器联调 → 状态数据扁平化 + 合理懒加载 `LazyForEach` → 上架前核查鸿蒙隐私权限与折叠屏多设备自适应。

### 四、「一招验真」带徒弟自检
- **通关动作**：用 `LazyForEach` 渲染 1000 条列表并对比普通 `ForEach` 的滚动帧率，同时演示修改嵌套对象属性后页面实时刷新。
