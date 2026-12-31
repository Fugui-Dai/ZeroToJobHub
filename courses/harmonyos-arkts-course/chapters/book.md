# HarmonyOS 鸿蒙 ArkTS 原生开发全链路深挖（40 课 + 4 附录）

> **一分钟学习坐标**
> - **现行基线**：HarmonyOS NEXT/API 12+ 以纯 Stage 模型 + ArkTS/ArkUI 为主线，FA 模型只作历史背景。DevEco Studio 只从华为开发者官网 https://developer.huawei.com/consumer/cn/deveco-studio/ 获取，不采用 hmxt.org 或第三方镜像。
> - **主线范围**：Stage 应用启动链路 → ArkUI 声明式构建 → 状态驱动渲染
> - **完成证据**：生成 HAP，页面生命周期、通知与权限行为符合预期。
> - **边界提醒**：只从华为官网安装 DevEco Studio 和 SDK；不填真实账号密码、AppSecret、签名口令到教程源码。通知、位置、网络等权限遵循最小必要并尊重用户拒绝；不得发布未充分测试的签名包。

>
> **阅读方法**：先看架构图和对照表，再敲代码，最后用“踩坑与验证”检查边界。不要只背装饰器名称，要能说清楚状态归属、刷新范围、线程隔离和失败后的降级路径。

## 阶段一：零基础破冰——认识 HarmonyOS 生态、环境与 ArkTS 第一课（第 1–6 课）

### 第 1 课 `【零基础必修】` HarmonyOS NEXT / HMOS 全景：纯血鸿蒙与兼容安卓时代有何不同
**一句话：纯血鸿蒙与兼容安卓时代有何不同。**

#### 核心讲解
- HarmonyOS NEXT（常与 HMOS 生态语境一起出现）不是“在安卓上换一层桌面”，而是以 ArkTS、ArkUI、Stage 模型、方舟编译器和分布式软总线为核心的原生应用体系。
- 它不再把旧安卓 APK 当成目标产物，而用 HAP、HSP、HAR 组成模块化工程，通过 UIAbility 与 WindowStage 承载界面，通过元服务、万能卡片和实况窗延伸到系统入口。

对初学者来说，首先要把“系统、应用模型、语言、界面框架、分发形态”分开理解，别把 ArkTS 当成普通 TypeScript，也别把 HarmonyOS 的 Ability 直接等同于安卓 Activity。

- 与 Android、iOS、Flutter 比较时，要避免“谁绝对更好”的口号。 Android 的 Java/Kotlin 生态成熟、设备覆盖广；iOS 的 Swift/SwiftUI 与硬件系统整合紧密；Flutter 擅长一套 Dart 代码复用界面。
- HarmonyOS ArkTS 的优势在于原生 Stage 模型、分布式数据对象、跨端接续与鸿蒙设备协同，但团队要承担新的 SDK、签名、审核和设备测试成本。

做选型时应按目标用户、团队技能、原生能力依赖和长期维护成本打分。可对照站内 [Android 应用开发](../android-app-zero-to-pro/Android应用开发入门到JetpackCompose实战教程.html) 与 [Apple / iOS 开发](../apple-dev-course/apple_dev_course.html)。

| 维度 | HarmonyOS 原生 | Android 原生 | iOS 原生 | Flutter |
| :--- | :--- | :--- | :--- | :--- |
| 主语言 | ArkTS | Kotlin / Java | Swift | Dart |
| 界面体系 | ArkUI 声明式 | Jetpack Compose / View | SwiftUI / UIKit | Widget 自绘 |
| 应用入口 | UIAbility + WindowStage | Activity / Service | App / Scene | FlutterEngine |
| 包与模块 | HAP / HSP / HAR、App Pack | APK / AAB、Gradle 模块 | App、Framework | AOT 产物 |
| 跨设备重点 | 分布式软总线、接续、卡片 | 多设备适配 | 苹果生态连续互通 | 一套 UI 多端复用 |

```text
用户点击桌面图标
        │
        ▼
  App Pack 安装与签名校验
        │
        ├── UIAbility ──► WindowStage ──► ArkUI 页面
        │                     │
        │                     └── 窗口 / 状态栏 / 沉浸式
        ├── 元服务 / 万能卡片 / 实况窗
        └── 分布式软总线 / 接续
```

#### ArkTS 示例
```typescript
// pages/Index.ets：最小可运行页面，先建立“声明式 UI”直觉。
@Entry
@Component
struct Index {
  @State message: string = '你好，HarmonyOS NEXT';

  build() {
    Column({ space: 16 }) {
      Text(this.message)
        .fontSize(24)
        .fontWeight(FontWeight.Bold)
      Button('点我换一句')
        .onClick(() => {
          this.message = '这是一次状态驱动的界面刷新';
        })
    }
    .padding(24)
    .width('100%')
  }
}
```

#### 踩坑与验证
- 不要把“兼容安卓”当成 HarmonyOS NEXT 的默认能力；项目从第一天就按 Stage 模型、HAP 模块与 ArkTS 规则设计。
- 看到 `any`、动态属性或对象展开报错时，先补类型模型，不要用忽略规则掩盖问题。
- 验证闭环：DevEco Previewer 能看布局，本地 Emulator 能验证交互，真机还要验证签名、权限和系统版本差异。

#### HarmonyOS 四层系统架构全景

```text
┌──────────────────────────────────────────────────────────┐
│ 4. 应用层        UIAbility / 元服务 / 万能卡片 / 你的应用 │
├──────────────────────────────────────────────────────────┤
│ 3. 框架层        ArkUI 声明式框架 / 多语言 API / Stage 模型│
├──────────────────────────────────────────────────────────┤
│ 2. 系统服务层    分布式软总线 / 窗口管理 / 权限 / 媒体 / 网络│
├──────────────────────────────────────────────────────────┤
│ 1. 内核层        Linux/LiteOS/鸿蒙微内核 · 驱动框架 HDF    │
└──────────────────────────────────────────────────────────┘
```
### 第 2 课 `【零基础必修】` DevEco Studio 安装、模拟器、真机签名与 ohpm / hvigor 工程目录
**一句话：DevEco Studio 安装、模拟器、真机签名与 ohpm。**

#### 核心讲解
- DevEco Studio 是鸿蒙开发的一站式 IDE，内含编辑器、Previewer、Emulator、ArkUI Inspector、Profiler、SDK 与签名向导。 安装路径、SDK 路径和工程路径尽量只用英文、数字、短横线，避免中文、空格与超深层目录。
- 首次打开工程时，工具会通过 `ohpm` 解析依赖，通过 `hvigor` 执行构建、打包与多模块编排；二者分别类似 npm 和 Gradle，但配置语法与任务模型并不相同。

遇到同步失败，应先检查 SDK 版本、ohpm 仓库地址、网络代理和 `oh-package-lock.json5` 是否一致，而不是反复删除整个工程。

| 目录或文件 | 作用 | 新手易错点 |
| :--- | :--- | :--- |
| `AppScope/app.json5` | 应用级身份、版本与图标 | 上架后随意改包名 |
| `entry/src/main/module.json5` | 模块、Ability、权限声明 | 权限 reason / usedScene 漏填 |
| `entry/src/main/ets/` | ArkTS 源码与页面 | 所有代码都堆在一个文件 |
| `resources/` | 字符串、颜色、图片与多语言 | 把文案和颜色写死在代码里 |
| `oh-package.json5` | ohpm 依赖声明 | 锁文件不入版本控制 |
| `hvigorfile.ts` | 构建任务与模块配置 | 把构建脚本写成不可复现的本机路径 |

```text
HarmonyOSProject/
├── AppScope/
│   └── app.json5
├── entry/                       # 主 HAP 模块
│   ├── src/main/
│   │   ├── module.json5
│   │   ├── ets/
│   │   │   ├── entryability/EntryAbility.ets
│   │   │   ├── pages/Index.ets
│   │   │   ├── components/
│   │   │   └── services/
│   │   └── resources/
│   └── oh-package.json5
├── build-profile.json5
└── oh-package-lock.json5
```

#### ArkTS 示例
```typescript
// entry/src/main/ets/pages/Index.ets
@Entry
@Component
struct Index {
  // 页面状态：把下一步操作提示讲清楚
  @State buildHint: string = '由 hvigor 构建，由 ohpm 管理依赖';

  build() {
    Column({ space: 12 }) {
      Text('工程目录已就绪')
        .fontSize(22)
      Text(this.buildHint)
        .fontColor('#475569')
      Button('检查模拟器')
        .onClick(() => {
          this.buildHint = '下一步在 Device Manager 启动本地模拟器';
        })
    }
    .padding(24)
  }
}
```

#### 踩坑与验证
- Previewer 正常不代表真机权限、签名和后台能力正常；模拟器也不等于所有厂商设备。
- 依赖升级后要提交锁文件，并在干净机器上重新执行构建，确认不是本机缓存“碰巧成功”。
- 真机调试前检查设备信任、调试证书和 Profile 是否覆盖当前设备；失败时先看构建日志第一条错误。
### 第 3 课 `【零基础必修】` app.json5 与 module.json5 清单逐项拆解
**一句话：app.json5 与 module.json5 清单逐项拆解。**

#### 核心讲解
- `app.json5` 描述整个应用，`module.json5` 描述某一个 HAP/HSP/HAR 模块，两者不是重复配置。 应用级字段负责 `bundleName`、版本、图标、应用名称等全局身份；模块级字段负责模块名、类型、设备类型、入口 abilities、权限 `requestPermissions`、页面入口与路由表。

一个工程可以有 `entry` 主模块、若干 `features/*` 业务模块和 `commons/*` 基础模块，但每个模块都要清楚自己暴露什么、依赖什么、能不能被其他应用拉起。清单里最危险的是过度声明权限、把 `exported` 打开却没有校验调用方，以及把敏感信息硬编码成常量。

| 文件 | 必看字段 | 设计检查 |
| :--- | :--- | :--- |
| `AppScope/app.json5` | `bundleName`、`versionCode`、`versionName`、`icon` | 包名发布前确定，版本号单调递增 |
| `module.json5` | `name`、`type`、`deviceTypes`、`abilities` | 模块职责单一，设备范围不虚报 |
| `abilities` | `name`、`srcEntry`、`exported`、`launchType` | 只有确需外部拉起才导出 |
| `requestPermissions` | `name`、`reason`、`usedScene` | 权限与真实功能逐项对应 |
| `pages` | 页面路径列表 | 页面改名同步更新，避免运行时找不到 |
| `routerMap` | 路由表与目标页面 | 动态路由与静态页面保持一致 |

```text
AppScope/app.json5
  └── bundleName: com.example.notes
        │
        ▼
entry/module.json5
  ├── type = entry
  ├── abilities = [EntryAbility]
  ├── requestPermissions = [INTERNET]
  └── pages = [pages/Index, pages/Detail]
        │
        ▼
features/editor/module.json5
  └── 依赖 commons/model、commons/storage
```

#### ArkTS 示例
```typescript
// EntryAbility.ets：从上下文读取应用与模块信息，便于启动日志和排障。
import { UIAbility } from '@kit.AbilityKit';
import { hilog } from '@kit.PerformanceAnalysisKit';

export default class EntryAbility extends UIAbility {
  onCreate(want: Want): void {
    const appName = this.context.applicationInfo.name;
    const moduleName = this.context.abilityInfo.moduleName;
    hilog.info(0x0000, 'HarmonyDemo', 'app=%{public}s module=%{public}s',
      appName, moduleName);
  }
}
```

#### 踩坑与验证
- `bundleName` 是应用身份，不是显示名称；上架后随意修改会影响升级、签名与服务端绑定。
- `exported: true` 的 Ability 必须校验 `want` 参数和调用来源；不要让任意应用传入路径或命令直接执行。
- 修改清单后同时验证 Previewer、模拟器和真机安装；仅编辑器无红线不代表打包配置完全正确。
### 第 4 课 `【零基础必修】` ArkTS 语法零基础速通：变量、函数、类、interface、空安全与报错读法
**一句话：变量、函数、类、interface、空安全与报错读法。**

#### 核心讲解
- ArkTS 的语法与 TypeScript 相似，但强调静态类型、显式结构和可预测的运行时行为。 变量先声明类型再使用，函数参数与返回值要可推断或明确标注，`interface` 描述数据契约，`class` 封装行为和状态，联合类型用来表达有限分支，空值必须在使用前收窄。
- 读编译错误时先找第一条根因：`Cannot find name` 往往是拼写或导入错误，`Type ... is not assignable` 是数据契约不一致，`Property does not exist` 是接口缺字段，`Object is possibly 'null'` 则是空安全没有处理。
- 不要看到第一条红线就去找最后一条，后面的错误常是连锁反应。

| 语法 | 推荐写法 | 不要这样写 |
| :--- | :--- | :--- |
| 变量 | `let count: number = 0` | 依赖隐式 `any` |
| 对象结构 | `interface User { id: string; name: string }` | 对象字面量到处临时拼 |
| 空值 | `function read(id: string \| null)` 后收窄 | 直接访问可能为空的字段 |
| 分支 | `type LoadState = 'idle' \| 'loading' \| 'ready'` | 用魔法字符串散落各处 |
| 类 | 构造函数初始化字段并校验 | 依赖未初始化成员 |
| 错误处理 | `try/catch` 记录上下文并返回可恢复状态 | 空 `catch` 吞掉异常 |

```text
接口定义（interface）
      │ 约束字段与类型
      ▼
函数输入校验 ──► 业务分支 ──► 明确返回类型
      │                │
      └── 空值收窄 ◄───┘
      │
      ▼
编译器提前发现字段缺失、类型不匹配和漏判空值
```

#### ArkTS 示例
```typescript
// 用一个可验证的数据模型练习接口、空安全与错误处理。
interface Note {
  id: string;
  title: string;
  tags: string[];
}

function normalizeTitle(value: string | null): string {
  const text = value?.trim() ?? '';
  return text.length === 0 ? '未命名笔记' : text;
}

function findNote(notes: Note[], id: string): Note | null {
  return notes.find((item: Note) => item.id === id) ?? null;
}

const notes: Note[] = [
  { id: 'n-1', title: 'ArkTS 入门', tags: ['基础'] }
];
const target = findNote(notes, 'n-1');
if (target !== null) {
  target.title = normalizeTitle(target.title);
}
```

#### 踩坑与验证
- 变量未初始化就参与计算，会被 ArkTS 的严格检查拦住；先定义默认值或在分支中完整赋值。
- `null` 与 `undefined` 不要混用；接口中明确字段是否可选，再在使用前统一收窄。
- 用 Previewer 验证空列表、空标题和中文长文本三个边界，别只运行“刚好成功”的输入。
### 第 5 课 `【零基础必修】` ArkTS 与 TypeScript 致命语法差异红线
**一句话：它们不是“编译器故意为难你”，而是在要求数据结构和类型边界提前写清楚。**

#### 核心讲解
- TypeScript 允许很多运行时灵活写法，ArkTS 为了让编译期优化、内存布局和跨设备性能更可控，放宽了许多动态行为。
- 最常见的红线包括 `arkts-no-any-unknown`（禁止滥用 any/unknown）、`arkts-no-obj-literals`（对象字面量与类型声明要显式可检查）、`arkts-no-destruct`（解构赋值限制）、禁止 `for..in` 遍历对象、禁止动态增删属性、禁止用未初始化成员逃避构造校验。

它们不是“编译器故意为难你”，而是在要求数据结构和类型边界提前写清楚。站内 [《TypeScript 零基础到类型体操与工程实战》](../typescript-language-course/TypeScript零基础到类型体操与工程实战教程.html) 可以补足接口、泛型和联合类型基础，但迁移到 ArkTS 时必须重新过一遍规则。

| TS 常见写法 | ArkTS 处理 | 推荐改写 |
| :--- | :--- | :--- |
| `let value: any = data` | `arkts-no-any-unknown` | 定义 `interface`、`class` 或联合类型 |
| 临时对象当类型 | `arkts-no-obj-literals` | 显式声明类型并逐字段校验 |
| 解构参数 `const { id } = user` | `arkts-no-destruct` | `const id = user.id` |
| `for (const key in map)` | 禁止对象枚举 | 用 `Map`、`entries()` 或明确数组 |
| `record[dynamicKey] = 1` | 动态属性不可控 | 用 `Map<string, number>` 或建类 |
| 字段未初始化再赋值 | 严格初始化检查 | 构造函数中初始化全部非可选字段 |

```text
TypeScript 的“先跑起来再说”
            │
            ├── 动态属性 / any / 解构 / 隐式对象
            │
            ▼
ArkTS 编译检查：类型、字段、初始化、结构必须可静态证明
            │
            ▼
先建模 ──► 再写函数 ──► 编译器帮你排除运行时惊喜
```

#### ArkTS 示例
```typescript
// 错误示范：动态对象和 any 会让 ArkUI 状态边界变得不可追踪。
// const bad: any = { id: 1 };
// bad[name] = '临时标题';

// 正确写法：先定义契约，再创建显式实例。
interface Profile {
  id: string;
  displayName: string;
  active: boolean;
}

class ProfileModel {
  readonly id: string;
  displayName: string;
  active: boolean;

  constructor(id: string, displayName: string, active: boolean) {
    this.id = id;
    this.displayName = displayName;
    this.active = active;
  }
}

const profile: Profile = new ProfileModel('u-1', '小林', true);
const label: string = profile.active ? profile.displayName : '已停用';
```

#### 踩坑与验证
- 不要用 `// @ts-ignore`、`any` 或“万能断言”越过 ArkTS 诊断；它们只会把问题推迟到运行时。
- 从 TS 迁移时建立一张“错误规则 → 数据模型 → 正确写法”映射表，逐文件消除问题。
- 提交前触发完整构建与严格模式检查，确认不是只在 Previewer 的单页环境里通过。
### 第 6 课 `【零基础必修】` 资源系统 $r、深浅色模式、多语言国际化与 Hello 卡片闭环
**一句话：资源系统 $r、深浅色模式、多语言国际化与 Hello 卡片闭环。**

#### 核心讲解
- 资源系统的作用是把界面文案、颜色、尺寸和图片从业务代码里分离。 默认资源放在 `resources/base`，深色模式放 `resources/dark`，英文放 `resources/en_US`，不同限定词目录使用同名资源 key 时，系统会按当前语言、深浅色和屏幕能力自动选择。
- 代码用 `$r('app.string.xxx')`、`$r('app.color.xxx')` 引用，而不是到处硬编码 `#FFFFFF` 或中文文案。

一个“Hello 卡片”虽然简单，却包含完整闭环：资源声明 → 页面引用 → 深浅色切换 → 多语言文字长度适配 → Previewer/模拟器验证。

| 资源类型 | 目录示例 | ArkUI 引用 | 适配合规 |
| :--- | :--- | :--- | :--- |
| 字符串 | `element/string.json` | `$r('app.string.welcome')` | 支持翻译、复数与无障碍朗读 |
| 颜色 | `element/color.json` | `$r('app.color.card_bg')` | 深浅色同名 key 自动切换 |
| 图片 | `media/hello_icon.png` | `$r('app.media.hello_icon')` | 用多密度资源或矢量资源 |
| 尺寸 | `element/float.json` | `$r('app.float.card_radius')` | 避免字体放大后卡片被截断 |
| 阿拉伯语等 RTL | `zh_CN` / `en_US` / `ar_EG` | 自动按 Locale 选择 | Margins、对齐与镜像布局 |

```text
代码：$r('app.string.welcome')
                 │
                 ▼
资源管理器按系统上下文匹配
  ├── 语言：base / zh_CN / en_US / 其他 Locale
  ├── 亮度：base / dark
  ├── 屏幕：base / 特定设备目录
  └── 密度：media / 高分辨率资源
                 │
                 ▼
ArkUI 页面自动显示对应资源
```

#### ArkTS 示例
```typescript
// pages/Index.ets：所有文案、颜色和圆角都来自资源。
@Entry
@Component
struct Index {
  @State tip: ResourceStr = $r('app.string.welcome_message');

  build() {
    Column({ space: 12 }) {
      Image($r('app.media.hello_icon'))
        .width(64)
        .height(64)
        .accessibilityText($r('app.string.app_name'))
      Text(this.tip)
        .fontSize($r('app.float.title_size'))
        .fontColor($r('app.color.text_primary'))
        .maxLines(2)
      Text($r('app.string.dark_mode_hint'))
        .fontColor($r('app.color.text_secondary'))
    }
    .padding($r('app.float.card_padding'))
    .backgroundColor($r('app.color.card_bg'))
    .borderRadius($r('app.float.card_radius'))
    .width('100%')
  }
}
```

#### 踩坑与验证
- `color.json` 中同名 key 只在对应限定词目录中生效；缺 key 会出现编译或资源查找错误。
- 英文、德文长文案与最大字号会撑爆固定高度卡片；给容器使用最小高度、换行和弹性布局。
- 最终检查三种上下文：默认浅色中文、深色中文、深色英文；再打开 TalkBack/无障碍朗读检查语义。
## 阶段二：入门——Stage 模型、ArkUI 基础布局与高频组件（第 7–13 课）

### 第 7 课 `【核心必学】` Stage 模型三剑客：AbilityStage、UIAbility、WindowStage 与 EntryAbility 生命周期
**一句话：Stage 模型三剑客。**

#### 核心讲解
- Stage 模型把应用进程、Ability 与窗口舞台分层：`AbilityStage` 是模块级生命周期入口，`UIAbility` 是一次可被系统调度的能力实例，`WindowStage` 是窗口与页面内容的承载者。
- 用户点击图标时，系统依次走 `onCreate`、`onWindowStageCreate`、`onForeground`，切到后台走 `onBackground`，退出时走 `onWindowStageDestroy` 与 `onDestroy`。

- 单实例被再次拉起时会触发 `onNewWant`，而不是重新创建整个 Ability；因此聊天、支付回调、深链跳转必须在 `onNewWant` 中解析新参数并做幂等处理。 窗口创建后可用 `window.getLastWindow` 获取当前窗口，设置沉浸式布局、状态栏颜色或避让键盘，但窗口能力受系统版本与设备形态限制。

| 回调 / API | 触发时机 | 适合做的事 |
| :--- | :--- | :--- |
| `onCreate` | Ability 首次创建 | 读取轻量配置、记录启动来源 |
| `onNewWant` | 单实例 Ability 再次被拉起 | 解析新深链、切换页面、幂等刷新 |
| `onWindowStageCreate` | 窗口舞台就绪 | `loadContent`、设置沉浸式与窗口监听 |
| `onForeground` | 进入前台 | 恢复轮询、动画与前台定位 |
| `onBackground` | 进入后台 | 暂停视频、释放相机、取消定时器 |
| `onWindowStageDestroy` | 窗口舞台销毁 | 清理窗口监听与页面级资源 |
| `onDestroy` | Ability 销毁 | 关闭数据库、取消订阅、保存草稿 |
| `window.getLastWindow` | 需要当前窗口对象 | 设置状态栏、全屏与软键盘避让 |

```text
系统创建 Ability
      │
      ▼
onCreate ──► onWindowStageCreate ──► loadContent('pages/Index')
      │                 │
      │                 ▼
      │            onForeground ◄──── 切回前台
      │                 │
      │                 ▼
      │            onBackground ────► 释放相机/暂停动画
      │                 │
      └──── onNewWant ──┘（单实例再次被拉起）
                        │
                        ▼
             onWindowStageDestroy ──► onDestroy
```

#### ArkTS 示例
```typescript
// EntryAbility.ets：加载首个页面，并监听窗口尺寸与前台状态。
import { AbilityConstant, UIAbility, Want } from '@kit.AbilityKit';
import { window } from '@kit.ArkUI';

export default class EntryAbility extends UIAbility {
  onWindowStageCreate(windowStage: window.WindowStage): void {
    windowStage.loadContent('pages/Index');
    window.getLastWindow(this.context).then((currentWindow: window.Window) => {
      // 沉浸式布局由系统版本和设备决定，异常时保留安全区。
      currentWindow.setWindowLayoutFullScreen(true).catch(() => {});
      currentWindow.setWindowSystemBarProperties({
        statusBarColor: '#00000000',
        navigationBarColor: '#00000000'
      });
    });
  }

  onNewWant(want: Want, launchParam: AbilityConstant.LaunchParam): void {
    // 单实例收到新 Want：先校验参数，再通知当前页面刷新。
    const targetId = typeof want.parameters?.noteId === 'string'
      ? want.parameters?.noteId
      : '';
    AppStorage.setOrCreate('pendingNoteId', targetId);
  }
}
```

#### 踩坑与验证
- 不要在 `onCreate` 里做网络请求阻塞首屏；把它放进页面的 loading 状态，保证冷启动可交互。
- `onBackground` 必须成对释放前台资源，否则视频、相机、定位与定时器会耗电或被系统回收。
- 测试 `onNewWant`：给 Ability 设置 `singleton` 后，从外部再次拉起同一 Ability，确认不会丢参数或重复压栈。
### 第 8 课 `【核心必学】` Want 显式与隐式跳转、跨应用拉起与参数安全校验
**一句话：Want 显式与隐式跳转、跨应用拉起与参数安全校验。**

#### 核心讲解
- `Want` 是 Ability 之间传递意图的数据对象。 显式 Want 明确给出 `bundleName` 和 `abilityName`，适合应用内部或已知目标；隐式 Want 通过 `action`、`entities` 与 `uri` 表达能力需求，由系统匹配可处理的 Ability。
- 跨应用拉起看似一行代码，实际涉及 `exported`、权限、签名与参数边界：外部应用可以构造任意 `want.parameters`，因此接收方必须把参数当成不可信输入，做长度、枚举、路径和归属校验，不能直接拼接 SQL、文件路径或路由名。 返回值也只用明确协议，异常要回退到安全页面。

| 方式 | 关键字段 | 适用场景 | 风险控制 |
| :--- | :--- | :--- | :--- |
| 显式 Want | `bundleName`、`abilityName` | 应用内 Ability 或已知应用 | 校验目标与参数 |
| 隐式 Want | `action`、`entities`、`uri` | 打开浏览器、分享等通用能力 | 检查匹配结果与权限 |
| `startAbility` | `Want`、可选 `StartOptions` | 拉起另一个 UIAbility | 防重复触发与参数污染 |
| `startAbilityForResult` | 结果码与返回 Want | 需要返回数据的选择流程 | 校验结果码与空值 |
| 参数传递 | `parameters` | 传 id、类型、非敏感配置 | 禁止传 token、密码与大对象 |

```text
调用方（不可信输入）
        │
        ▼
构造 Want → 校验 bundle/ability/uri
        │
        ├── 应用内页：NavPathStack + 参数模型
        ├── 跨应用：startAbility + 权限/exported 检查
        └── 拒绝：未知 action、超长参数、非法路径
                         │
                         ▼
                明确错误码并安全回退
```

#### ArkTS 示例
```typescript
import { common, Want } from '@kit.AbilityKit';

interface DetailQuery {
  noteId: string;
}

function readQuery(want: Want): DetailQuery | null {
  const id: Object | undefined = want.parameters?.noteId;
  if (typeof id !== 'string' || !/^[a-zA-Z0-9_-]{1,64}$/.test(id)) {
    return null;
  }
  return { noteId: id };
}

async function openDetail(context: common.UIAbilityContext, raw: Want): Promise<void> {
  const query = readQuery(raw);
  if (query === null) {
    // 非法参数不进入业务页面，回到安全的首页。
    return;
  }
  const target: Want = {
    bundleName: 'com.example.notes',
    abilityName: 'DetailAbility',
    parameters: { noteId: query.noteId }
  };
  await context.startAbility(target);
}
```

#### 踩坑与验证
- 不要传递完整数据库对象、图片二进制或登录凭证；用短 id 和受控字段重新查询。
- 隐式跳转可能没有匹配应用，必须处理拒绝、用户取消和异常分支，不能让按钮永久 loading。
- 用不同外部调用构造超长字符串、路径穿越、空值与重复点击，检查页面不会崩溃或越权读取。
### 第 9 课 `【核心必学】` @Entry / @Component、声明式 build() 规则与链式属性顺序坑
**一句话：@Entry / @Component、声明式 build()。**

#### 核心讲解
- `@Entry` 标记页面入口，一个页面文件通常只有一个入口组件；`@Component` 声明可复用的结构组件。 `build()` 里只能写可描述的 UI 结构，不应直接发网络请求、写复杂循环、创建大对象或修改全局状态。
- 组件的状态字段由装饰器声明，界面通过数据变化自动重建；局部状态尽量留在组件内部，跨层状态再用 `@Provide/@Consume` 或 V2 的 Provider/Consumer。

链式属性并非“想写哪就写哪”：组件属性、通用属性、事件和子组件内容要按 API 文档的顺序与作用域使用，事件放在合理的属性链末尾，避免把业务逻辑藏进构造参数。

| 元素 | 作用 | 常见误区 |
| :--- | :--- | :--- |
| `@Entry` | 注册页面入口 | 在多个组件上重复标记 |
| `@Component` | 声明可复用组件 | 把整页逻辑都塞进一个组件 |
| `build()` | 描述 UI 结构 | 在 build 内发请求、写文件或死循环 |
| `struct` | 组件结构体 | 认为它是普通 class 可有任意可变字段 |
| 状态字段 | 驱动刷新 | 变化后仍在旧对象上读旧值 |
| 属性链 | 声明尺寸、样式与事件 | 事件与业务副作用混在一起 |

```text
页面文件 Index.ets
  └── @Entry @Component struct Index
        ├── build()：只描述树
        ├── 状态字段：改变后驱动重绘
        ├── 子组件：接收参数与事件
        └── 点击事件：调用异步服务，再更新状态
                 │
                 ▼
         界面由状态计算结果，而非手动改 DOM
```

#### ArkTS 示例
```typescript
@Entry
@Component
struct Index {
  @State loading: boolean = false;
  @State title: string = '初始标题';

  private async refresh(): Promise<void> {
    this.loading = true;
    try {
      // 假设 fetchTitle 是已定义的服务函数。
      this.title = await Promise.resolve('加载完成');
    } finally {
      this.loading = false;
    }
  }

  build() {
    Column({ space: 12 }) {
      Text(this.title)
        .fontSize(24)
        .maxLines(2)
      Button(this.loading ? '加载中...' : '刷新')
        .enabled(!this.loading)
        .onClick(() => {
          this.refresh();
        })
    }
    .padding(24)
  }
}
```

#### 踩坑与验证
- `build()` 应保持纯描述；网络、文件、定位和权限申请都放到事件处理函数或服务层。
- 事件里调用 `async` 方法时，注意异常捕获与 `loading` 状态，否则用户会重复点击。
- 调整组件链式顺序后逐项回归：点击区域、禁用状态、字体换行、深色颜色与屏幕旋转。
### 第 10 课 `【核心必学】` 六大基础容器与 GridCol 栅格：Column、Row、Stack、Flex、GridRow/GridCol、RelativeContainer
**一句话：六大基础容器与 GridCol 栅格。**

#### 核心讲解
- 布局先选主轴：`Column` 竖排、`Row` 横排、`Stack` 层叠、`Flex` 弹性排列，`RelativeContainer` 用锚点关系描述复杂定位，`GridRow` 与 `GridCol` 提供响应式栅格。
- `GridRow` 声明屏幕宽度对应的列数，`GridCol` 声明某个子项在不同断点占几列，从而让卡片在手机、折叠屏和平板间自动重排。

布局时要区分“内容尺寸”和“容器约束”：固定宽高最容易在长文案与字体放大时被裁剪，合理使用百分比、弹性权重、最小尺寸和换行比堆固定数值更可靠。`Stack` 的层级顺序尤其重要，后放入的子项在上层，遮罩不能挡住主操作。

| 容器 | 主轴 / 关系 | 常见用途 | 关键属性 |
| :--- | :--- | :--- | :--- |
| `Column` | 竖向 | 表单、卡片内容 | `space`、`alignItems` |
| `Row` | 横向 | 顶部栏、按钮组 | `justifyContent` |
| `Stack` | Z 轴层叠 | 图片上浮徽标 | `alignContent` |
| `Flex` | 弹性折行 | 标签流 | `wrap`、`justifyContent` |
| `GridRow/GridCol` | 响应式列 | 多端卡片栅格 | `columns`、`span` |
| `RelativeContainer` | 锚点关系 | 复杂对齐与浮层 | `alignRules` |

```text
手机 sm（4 列）            平板 lg（12 列）
┌───────────────┐          ┌──────┬──────┬──────┐
│ 卡片 A (span 4)│          │ A(4) │ B(4) │ C(4) │
├───────────────┤          └──────┴──────┴──────┘
│ 卡片 B (span 4)│          同一个 GridRow/GridCol
└───────────────┘          随屏幕约束自动重排
```

#### ArkTS 示例
```typescript
@Entry
@Component
struct Dashboard {
  @State cards: string[] = ['任务', '日程', '收藏'];

  build() {
    // 同一份栅格声明在 sm / md / lg 下自动换列
    GridRow({
      columns: { sm: 4, md: 8, lg: 12 },
      gutter: { x: 12, y: 12 }
    }) {
      ForEach(this.cards, (title: string) => {
        GridCol({ span: { sm: 4, md: 4, lg: 4 } }) {
          Column({ space: 8 }) {
            Text(title).fontSize(18).fontWeight(FontWeight.Bold)
            Text('点击进入详情').fontSize(12)
          }
          .padding(16)
          .backgroundColor('#ffffff')
          .borderRadius(12)
        }
      }, (title: string) => title)
    }
    .padding(16)
    .width('100%')
  }
}
```

#### 踩坑与验证
- 给 `Text` 固定高度，长文案或大字号会直接裁剪；优先让文本决定高度，容器只限制最大宽度。
- `Stack` 中的全屏遮罩必须放在最后并正确设置 `hitTestBehavior`，否则会挡住底层按钮。
- 在 Previewer 切换 sm/md/lg 和横竖屏，确认栅格真的重排，而不是只改了设备像素宽度。
### 第 11 课 `【核心必学】` 高频交互组件、Tabs 导航框架、TextInput 键盘适配与无障碍语义
**一句话：高频交互组件、Tabs 导航框架、TextInput 键盘适配与无障碍语义。**

#### 核心讲解
- Tabs 适合把同一信息架构下的几个入口并列，但不要把系统级主导航、详情页返回和表单步骤全部塞进 Tabs。 `TextInput` 要处理键盘类型、输入法回车、焦点、错误提示和提交防抖；长表单使用 `TextInput`/`TextArea` 时，必须保证键盘弹出后页面还能滚动到当前字段。
- 无障碍不是“上架前补几行文案”：按钮要有可读文本，图片要有替代文本，交互区域足够大，颜色不能作为唯一状态提示，屏幕阅读器要能按逻辑顺序读完页面。 组件的事件回调要保持窄而清晰，业务逻辑交给服务层。

| 组件 / 能力 | 场景 | 关键设置 | 无障碍 / 适配 |
| :--- | :--- | :--- | :--- |
| `Tabs` + `TabContent` | 同级页面分段 | `barPosition`、`index` | Tab 标题可朗读，当前项可感知 |
| `TextInput` | 单行字段 | `type`、`maxLength` | 标签、错误、焦点清晰 |
| `TextArea` | 长文本 | `maxLength`、`enterKeyType` | 键盘避让、滚动可达 |
| `Button` | 主操作 | `enabled`、`onClick` | 文字或 `accessibilityText` |
| `Image` | 信息图片 | `objectFit` | `accessibilityText` / 装饰图隐藏 |
| `focusControl` | 表单焦点 | `requestFocus` | 不抢占弹窗焦点 |

```text
Tabs 页面
├── TabContent 1：摘要
├── TabContent 2：编辑表单
│     TextInput ──聚焦──► 键盘抬起
│       └── 滚动容器避让 ──► 当前字段仍在可视区
└── TabContent 3：审阅
      ├── 语义标签：按钮/输入/图片
      └── 状态：错误文案 + 颜色 + 图标
```

#### ArkTS 示例
```typescript
@Entry
@Component
struct EditPanel {
  @State name: string = '';
  @State error: string = '';

  build() {
    Tabs({ barPosition: BarPosition.Start }) {
      TabContent() {
        Scroll() {
          Column({ space: 12 }) {
            Text('名称')
              .fontSize(14)
              .fontWeight(FontWeight.Bold)
            TextInput({ placeholder: '请输入名称', text: this.name })
              .maxLength(40)
              .type(InputType.Normal)
              .onChange((value: string) => {
                this.name = value;
                this.error = value.trim().length === 0 ? '名称不能为空' : '';
              })
              .accessibilityText('名称输入框')
            if (this.error.length > 0) {
              Text(this.error).fontColor('#b91c1c')
            }
            Button('保存')
              .enabled(this.error.length === 0)
              .onClick(() => {
                // 保存逻辑放到服务层，此处只校验状态。
              })
          }
          .padding(20)
        }
      }.tabBar('编辑')
    }
  }
}
```

#### 踩坑与验证
- `Tabs` 的 `index` 与业务状态要同步；切换 Tab 后不要把表单草稿重置。
- 输入事件可能高频触发，网络搜索要防抖并取消过时请求，保存按钮要有防重复提交。
- 打开系统读屏和大字号模式，检查每个输入框、错误提示和主按钮都能被读到。
### 第 12 课 `【核心必学】` 长列表基石：List + ForEach、LazyForEach、IDataSource 与稳定 key
**一句话：长列表基石：List + ForEach、LazyForEach。**

#### 核心讲解
- 短列表可以直接 `List + ForEach`，但商品流、聊天记录和搜索结果可能有上千条。 ArkUI 的 `LazyForEach` 只创建当前可视区附近的子项，配合 `IDataSource` 的数据变更通知实现增量刷新。 关键设计有三件事：稳定且唯一的 `key`、正确的 `cachedCount`、数据源变更时只通知受影响范围。

`key` 用索引会导致删除或排序后组件身份错乱、输入框内容串行；`cachedCount` 太小会滚动空白，太大又失去内存收益。列表项要尽量轻，避免在 `build()` 里做排序、格式化日期或创建大对象。

| 方案 | 创建时机 | 适用规模 | 主要风险 |
| :--- | :--- | :--- | :--- |
| `ForEach` | 首次全部创建 | 小列表、固定少量项 | 数量大时首屏卡顿 |
| `LazyForEach` | 进入可视区附近时创建 | 长列表、分页流 | 数据源通知错误会不刷新 |
| `cachedCount` | 预创建可视区外项目 | 提升滚动稳定性 | 过大增加内存 |
| 稳定 `key` | 识别同一业务项 | 增删、排序、更新 | 用 index 导致状态错位 |
| 局部刷新 | 数据源通知变更 | 单条更新、插入、删除 | 每次通知全量重绘 |

```text
IDataSource（真实数据数组）
   │ totalCount / getData
   ▼
LazyForEach
   ├── 视口前缓存 cachedCount
   ├── 当前可见项 ──► ItemCard（按稳定 key 复用）
   └── 视口后缓存
   ▲
   │ 插入/删除/更新只通知 listener
数据变化（listener.onDataReloaded / onDataAdd / onDataDelete）
```

#### ArkTS 示例
```typescript
interface TaskItem {
  id: string;
  title: string;
}

class TaskDataSource implements IDataSource {
  // 数据源只在增删时通知监听器，避免全量重建
  private items: TaskItem[] = [];
  private listeners: DataChangeListener[] = [];

  totalCount(): number {
    return this.items.length;
  }

  getData(index: number): TaskItem {
    return this.items[index];
  }

  registerDataChangeListener(listener: DataChangeListener): void {
    this.listeners.push(listener);
  }

  unregisterDataChangeListener(listener: DataChangeListener): void {
    this.listeners = this.listeners.filter((item: DataChangeListener) => item !== listener);
  }

  add(item: TaskItem): void {
    this.items.push(item);
    this.listeners.forEach((listener: DataChangeListener) => {
      listener.onDataAdd(this.items.length - 1);
    });
  }
}

@Entry
@Component
struct TaskList {
  private source: TaskDataSource = new TaskDataSource();

  build() {
    List({ space: 8 }) {
      LazyForEach(this.source, (item: TaskItem) => {
        ListItem() {
          Text(item.title).padding(14)
        }
      }, (item: TaskItem) => item.id)
    }
    .cachedCount(4)
    .width('100%')
  }
}
```

#### 踩坑与验证
- 用索引作为 key 时，删除第 1 条后原第 2 条可能复用错组件；始终用业务 id。
- 数据源修改后没有通知 listener，界面会“数据变了但不刷新”；反之全量重载会丢滚动位置。
- 用 1,000 条数据滚动测试：首屏时间、内存峰值、上下抖动、快速删除与旋转屏幕都要检查。
### 第 13 课 `【核心必学】` WaterFlow 瀑布流与新一代 Repeat 懒加载复用实战

#### 核心讲解
`WaterFlow` 适合图片高度不一致的瀑布流、推荐流和卡片墙，每个子项由 `FlowItem` 包裹，可通过列模板控制不同宽度下的列数。`Repeat` 是面向高性能复用场景的新声明式迭代能力，通过 `each` 生成节点、`key` 标识身份、`templateId` 配合模板复用，减少频繁创建与销毁。

`WaterFlow` 和 `Repeat` 解决的是不同层次的问题：前者负责布局，后者负责节点复用；具体 API 组合在不同 API 版本下有差异，必须按项目 SDK 与华为官方最新文档核对。不要把 `Repeat` 当成“语法更短的 ForEach”，没有稳定 key 和正确数据源时，同样会出现错位刷新。

| 能力 | 解决什么问题 | 关键点 | 边界 |
| :--- | :--- | :--- | :--- |
| `WaterFlow` | 不等高卡片自动降列 | `columnsTemplate`、`FlowItem` | 极端高卡片会让列失衡 |
| `FlowItem` | 瀑布流子项容器 | 宽高由内容决定 | 不要把大量逻辑塞进每项 |
| `Repeat` | 高性能节点复用 | `each`、`key`、`templateId` | 数据身份必须稳定 |
| 懒加载数据源 | 不在首屏创建全部数据 | 分页与预取 | 网络失败要可重试 |
| 模板复用 | 降低重复节点创建成本 | 模板参数与状态分离 | 状态要跟 item id 绑定 |

```text
WaterFlow（3 列 / 2 列 / 1 列随断点变化）
├── FlowItem(key=card-1) 高度 180
├── FlowItem(key=card-2) 高度 260
├── FlowItem(key=card-3) 高度 140
│       ▲
│       └── Repeat 只保留窗口附近节点，按 key 复用模板
└── FlowItem(key=card-4) ...
```


#### ArkTS 示例
```typescript
interface PhotoCard {
  id: string;
  title: string;
  ratio: number;
}

@Entry
@Component
struct PhotoFeed {
  @State photos: PhotoCard[] = [
    { id: 'p-1', title: '晨光', ratio: 1.2 },
    { id: 'p-2', title: '山路', ratio: 1.6 }
  ];

  build() {
    WaterFlow() {
      ForEach(this.photos, (photo: PhotoCard) => {
        FlowItem() {
          Column({ space: 8 }) {
            // 示例用色块表示图片，真实项目使用 Image + 占位图。
            Row().height(120 * photo.ratio).backgroundColor('#cbd5e1')
            Text(photo.title).fontSize(14).maxLines(1)
          }.padding(8)
        }
      }, (photo: PhotoCard) => photo.id)
    }
    .columnsTemplate('1fr 1fr 1fr')
    .columnsGap(10)
    .rowsGap(10)
    .padding(12)
  }
}

// Repeat 的推荐思路：稳定 key 决定身份，模板只负责外观。
// Repeat<PhotoCard>(this.photos).each((item: PhotoCard) => {
//   FlowItem() { PhotoCardView({ data: item }) }
// }).key((item: PhotoCard) => item.id)
```


#### 踩坑与验证
- `WaterFlow` 的列宽变化时检查最宽卡片是否被压缩变形；图片使用固定宽高比或占位图。
- `Repeat` 的 `key` 必须跨刷新保持稳定；分页追加时不要重新生成所有 id。
- 用 500 张不等高卡片配合快速滑动、切到后台再回来，观察是否出现空白、错位或内存持续增长。

## 阶段三：进阶——状态管理 V1/V2、导航路由、数据网络与并发（第 14–22 课）

### 第 14 课 `【核心必学】` 状态管理 V1：@State、@Prop、@Link、@Provide/@Consume、@Observed/@ObjectLink 与 @Watch

#### 核心讲解
- 状态管理 V1 用装饰器表达数据归属：`@State` 是组件自己的状态，`@Prop` 是父到子的单向拷贝，`@Link` 是父子双向共享的引用，`@Provide` 与 `@Consume` 用于跨多层透传，`@Observed + @ObjectLink` 监听被观察类实例的属性变化，`@Watch` 在状态变化时执行副作用。

使用 V1 时最重要的是明确“谁能修改这份状态”：子组件只应该通过事件请求父组件改变数据，跨层共享不要把业务对象当全局变量。`@Watch` 回调应当轻量，避免在监听里再次同步修改被监听字段导致循环刷新；需要防抖、异步请求或校验时，把动作放到服务层并记录最后一次请求序号。

| 装饰器 | 数据方向 | 初始化 / 约束 | 典型场景 |
| :--- | :--- | :--- | :--- |
| `@State` | 组件内部 | 本地初始化 | 展开、输入、加载 |
| `@Prop` | 父 → 子 | 子组件本地拷贝 | 标题、只读配置 |
| `@Link` | 父子双向 | 通过引用绑定 | 选中项、开关 |
| `@Provide/@Consume` | 祖先 → 深层后代 | key 对应，支持别名 | 主题、当前用户 |
| `@Observed` | 类实例深层观察 | 与 `@ObjectLink` 配对 | 列表项对象 |
| `@Watch` | 变化后回调 | 只能监听可观察状态 | 联动校验、保存草稿 |

```text
Parent（拥有数据）
  ├── @State count ──► Child @Prop：单向复制
  ├── @State selected ─► Child @Link：共享引用
  └── @Provide theme ─► Grandchild @Consume：跨层读取

ObservedUser（@Observed）
  └── Child @ObjectLink：对象属性改变后局部刷新
        │
        ▼
   @Watch('onCountChanged') 只做轻量副作用
```


#### ArkTS 示例
```typescript
@Observed
class UserCardModel {
  name: string;
  @Watch('onNameChanged')
  score: number;

  constructor(name: string, score: number) {
    this.name = name;
    this.score = score;
  }

  onNameChanged(): void {
    // 轻量副作用，避免再同步修改 score 形成循环。
  }
}

@Component
struct ScoreChild {
  @Link score: number;
  @Prop title: string = '';

  build() {
    Row({ space: 12 }) {
      Text(this.title)
      Button('+1').onClick(() => {
        this.score += 1; // @Link 会同步回父组件的 @State。
      })
    }
  }
}

@Entry
@Component
struct ParentPage {
  @State count: number = 1;

  build() {
    Column() {
      Text(`当前：${this.count}`)
      ScoreChild({ title: '积分', score: $count })
    }.padding(20)
  }
}
```


#### 踩坑与验证
- `@Prop` 的修改只在子组件本地生效，不会回写父组件；需要双向同步时明确使用 `@Link` 或把事件抛给父组件。
- `@State` 默认只观察第一层赋值，嵌套对象深层变化在 V1 下需要 `@Observed/@ObjectLink`。
- 给 `@Watch` 回调加请求序号或防抖，并用调试日志确认不会出现无限刷新和重复保存。

### 第 15 课 `【核心必学】` 状态管理 V2：@ComponentV2、@Local、@Param、@Once、@Event、Provider/Consumer、@ObservedV2、@Trace、@Computed、@Monitor
**一句话：状态管理 V2：@ComponentV2、@Local、@Param。**

#### 核心讲解
- 状态管理 V2 把“可观察属性、参数、事件、派生值和监听”拆得更细：`@ComponentV2` 声明 V2 组件，`@Local` 管理组件内部状态，`@Param` 接收父组件参数，`@Once` 让参数只在首次接收时同步，`@Event` 声明回调，`@Provider/@Consumer` 跨层共享，`@ObservedV2 + @Trace` 标记可观察类及属性，`@Computed` 缓存派生值，`@Monitor` 监听一个或多个属性变化。

V2 的优势是依赖追踪更细，视图读取哪个属性就只订阅哪个属性；但它不是“把 V1 装饰器逐个换名”那么简单，参数是否可变、对象由谁持有、事件是否触发刷新都要重新设计。迁移时优先从新页面或独立模块开始，不要一次性重写全工程。

| 场景 | V1 常见写法 | V2 推荐写法 | 迁移重点 |
| :--- | :--- | :--- | :--- |
| 组件内部状态 | `@State` | `@Local` | V2 字段默认有明确初始化 |
| 单向参数 | `@Prop` | `@Param` | 参数不可直接当作父状态 |
| 只读首帧参数 | 无不完全对应 | `@Param @Once` | 后续父变化不重复覆盖 |
| 子请求父修改 | 回调 prop | `@Event` | 事件签名显式 |
| 跨层共享 | `@Provide/@Consume` | `@Provider/@Consumer` | key 与类型成对 |
| 深层对象 | `@Observed/@ObjectLink` | `@ObservedV2/@Trace` | 属性级追踪 |
| 派生值 | 计算函数 | `@Computed` | 依赖变化自动重算并缓存 |
| 变化监听 | `@Watch` | `@Monitor` | 可监听多字段组合变化 |

```text
@ComponentV2 父组件
  ├── @Local draft
  ├── @Param user（@Once 只做首帧同步）
  ├── @Event onSave
  └── @Computed get remaining()
          │
          ▼
   @ObservedV2 UserProfile
     ├── @Trace name
     └── @Trace score
          │
          ▼
   子组件 @Param / @Consumer 只订阅真正读取的属性
```

#### ArkTS 示例
```typescript
@ObservedV2
class NoteModel {
  @Trace title: string = '';
  @Trace completed: boolean = false;
}

@ComponentV2
struct NoteCard {
  @Param @Once noteId: string = '';
  @Param model: NoteModel = new NoteModel();
  @Event onToggle: () => void = () => {};

  @Computed
  get statusText(): string {
    return this.model.completed ? '已完成' : '待完成';
  }

  @Monitor('model.completed')
  onCompletedChanged(): void {
    // 只做记录或埋点，不要在这里同步改回无关状态。
  }

  build() {
    Row({ space: 12 }) {
      Text(this.model.title)
      Text(this.statusText)
      Toggle({ type: ToggleType.Switch, isOn: this.model.completed })
        .onChange(() => {
          this.model.completed = !this.model.completed;
          this.onToggle();
        })
    }
  }
}

@Entry
@ComponentV2
struct NotePage {
  @Local current: NoteModel = new NoteModel();

  build() {
    NoteCard({
      noteId: 'n-1',
      model: this.current,
      onToggle: () => {
        // 父组件收到子事件后决定是否保存。
      }
    })
  }
}
```

#### 踩坑与验证
- `@Once` 只解决“首帧外部参数”，不要把它当成“永远不更新”的借口；需要持续同步时去掉 `@Once`。
- `@Computed` 里不要发网络请求或写状态，它应只根据依赖返回纯计算结果。
- `@Monitor` 可能在一次操作中触发多次，保存和埋点要幂等，并用日志确认没有重复副作用。
### 第 16 课 `【核心必学】` 互动实验室——ArkUI 状态选型、V1→V2 迁移与 ArkTS 严格语法纠错台
**一句话：互动实验室——ArkUI 状态选型、V1→V2 迁移与 ArkTS。**

#### 核心讲解
- 本课的互动工具把“会背装饰器”推进到“看到场景能选对方案”。 第一部分覆盖 8 个状态场景：局部状态、单向参数、双向同步、跨多层共享、嵌套深层对象、全局内存、全局持久化和计算衍生，并列给出 V1 写法、V2 推荐写法与迁移坑点。
- 第二部分列出 6 类 TypeScript 到 ArkTS 编译必报错写法：`any`、对象字面量当类型、解构赋值、`for..in`、动态增加属性和未初始化成员，点击即可看到错误写法、正确写法、规则名与原因。 工具全部离线运行，选择场景后即时显示对照结果，适合作为迁移评审的随手检查表。

| 工具标签页 | 输入 | 输出 | 学习目标 |
| :--- | :--- | :--- | :--- |
| 状态选型与迁移 | 8 个业务场景 | V1、V2、避坑说明 | 建立状态归属判断 |
| 严格语法纠错 | 6 类错误代码 | 正确写法、规则名、原因 | 把编译错误变成迁移清单 |
| 离线使用 | 本地按钮与代码块 | 无网络也能演示 | 不依赖 CDN 与在线服务 |

```text
选择“嵌套深层对象”
        │
        ├── V1：@Observed + @ObjectLink（结构重、容易漏）
        └── V2：@ObservedV2 + @Trace（属性级追踪）
                 │
                 ▼
       判断：对象由谁持有？谁修改？谁只读？
```

<!-- WIDGET:arkts_state_sim -->

#### ArkTS 示例
```typescript
// 工具的代码范式：不要靠字符串拼 HTML，只更新文本节点。
interface StateAdvice {
  name: string;
  v1: string;
  v2: string;
}

@ComponentV2
struct StateHint {
  @Param advice: StateAdvice = { name: '局部', v1: '@State', v2: '@Local' };

  build() {
    Column({ space: 6 }) {
      Text(this.advice.name).fontWeight(FontWeight.Bold)
      Text(`V1：${this.advice.v1}`)
      Text(`V2：${this.advice.v2}`)
    }
  }
}
```

#### 踩坑与验证
- 以“数据所有权”为第一判断，不要因为 V2 更新就直接把所有装饰器替换。
- 工具只给出选型建议，最终仍要检查父组件是否传引用、子组件是否越权修改和监听是否重入。
- 将 6 类语法错误逐个复制到 DevEco 构建，确认报错规则名与工具展示一致。
### 第 17 课 `【核心必学】` 应用级与页面级状态：LocalStorage、AppStorage、AppStorageV2、PersistentStorage 与 PersistenceV2

#### 核心讲解
页面内状态解决一个页面的交互，应用级状态解决跨页面共享。V1 中 `LocalStorage` 属于页面或 UIAbility 范围，`AppStorage` 是进程内全局，`PersistentStorage` 把选定键持久化；V2 中对应考虑 `AppStorageV2` 与 `PersistenceV2`。

选型先问三个问题：数据需要跨页面吗？杀进程后还要保留吗？它是否能被多个页面并发修改？内存级状态适合选中项、临时草稿；持久化状态适合用户偏好、上次阅读位置等可序列化数据。不要把大列表、凭据或数据库连接对象塞进全局状态，更不要在多个页面直接修改同一份复杂对象。

| 能力 | 生命周期 | 适用数据 | 风险 |
| :--- | :--- | :--- | :--- |
| `LocalStorage` | 页面 / Ability 范围 | 页面级共享配置 | 作用域搞错会读到旧实例 |
| `AppStorage` | 进程内存 | 当前主题、临时选择 | 杀进程丢失 |
| `AppStorageV2` | V2 进程内共享 | 可观察对象与跨页状态 | API 连接与初始化需核对 |
| `PersistentStorage` | 应用持久化 | 少量偏好与标记 | 存大对象会拖慢启动 |
| `PersistenceV2` | V2 持久化对象 | 可序列化且可观察的模型 | 不能替代数据库事务 |

```text
页面 A ──修改──► AppStorageV2（进程内共享）──读取──► 页面 B
                         │
                         └──显式保存──► PersistenceV2 / Preferences
                                         │
杀进程重启 ──────────────────────────────┘
      └── 需要的少量偏好仍在，复杂数据回到数据库查询
```


#### ArkTS 示例
```typescript
import { AppStorageV2, PersistenceV2 } from '@kit.ArkUI';

@ObservedV2
class SessionState {
  @Trace theme: string = 'light';
}

@ComponentV2
struct SettingsPage {
  @Local session: SessionState =
    AppStorageV2.connect(SessionState, () => new SessionState()) as SessionState;

  build() {
    Column({ space: 12 }) {
      Text(`当前主题：${this.session.theme}`)
      Button('切换主题').onClick(() => {
        this.session.theme = this.session.theme === 'light' ? 'dark' : 'light';
      })
      Button('记住这个偏好').onClick(() => {
        // PersistenceV2 的 connect 签名在不同 API 版本需核对官方文档。
        PersistenceV2.connect(SessionState, () => new SessionState());
      })
    }.padding(20)
  }
}
```


#### 踩坑与验证
- `AppStorage` 只活在进程里；需要重启保留时用持久化能力，并在首次启动处理缺省值。
- 持久化对象要小、可序列化、可迁移，字段变化要提供版本兼容或清理策略。
- 不要在多个页面同时无协调地修改同一个嵌套对象；封装写操作并记录冲突与失败状态。

### 第 18 课 `【核心必学】` UI 复用全家桶：@Builder、@LocalBuilder、@BuilderParam、WrappedBuilder、@Styles、@Extend 与 AttributeModifier
**一句话：UI 复用全家桶。**

#### 核心讲解
- UI 复用不是把所有代码塞进一个巨大的 `build()`。
- `@Builder` 把一段 UI 结构封装成可调用函数，`@LocalBuilder` 更强调组件内部的局部构建，`@BuilderParam` 接收父组件传入的插槽，`WrappedBuilder` 用于跨组件传递构建器，`@Styles` 与 `@Extend` 用于复用样式，`AttributeModifier` 可把动态属性变化集中管理。

复用的判断标准是“结构是否稳定、状态是否独立、事件是否清晰”：只抽样式时用样式工具，抽一段卡片时用 builder，需要父组件决定内容时用 BuilderParam，不要把交互逻辑偷偷藏在通用样式里。

| 工具 | 复用对象 | 适用场景 | 注意点 |
| :--- | :--- | :--- | :--- |
| `@Builder` | UI 结构 | 卡片头、空状态 | 参数变化与刷新范围 |
| `@LocalBuilder` | 组件局部结构 | 本组件内部复用 | 不要把状态外泄 |
| `@BuilderParam` | 插槽内容 | 通用容器、弹窗壳 | 默认内容要可替换 |
| `WrappedBuilder` | 跨组件构建器 | 动态卡片、架构解耦 | 核对 API 版本用法 |
| `@Styles/@Extend` | 样式片段 | 统一间距、边框 | 不处理业务状态 |
| `AttributeModifier` | 动态属性 | 主题与交互态 | 属性顺序和覆盖关系 |

```text
CardShell（通用壳）
├── @BuilderParam header：父组件决定标题区
├── build()：统一边框、圆角、间距
└── @Builder body：子内容
        │
        ├── @Styles：静态布局样式
        ├── @Extend：组件专属属性
        └── AttributeModifier：运行时动态属性
```

#### ArkTS 示例
```typescript
// 空状态是跨页面可复用的 Builder
@Builder
function EmptyTip(text: string) {
  Text(text)
    .fontColor('#64748b')
    .fontSize(14)
}

@Component
struct CardShell {
  @BuilderParam header: () => void = this.defaultHeader;

  @Builder
  defaultHeader() {
    Text('默认标题').fontWeight(FontWeight.Bold)
  }

  build() {
    Column({ space: 12 }) {
      this.header()
      EmptyTip('这里是可复用的空状态')
    }
    .padding(16)
    .borderRadius(12)
    .backgroundColor('#ffffff')
  }
}

@Entry
@Component
struct ReusePage {
  build() {
    CardShell({
      header: () => {
        Row({ space: 8 }) {
          Text('自定义标题').fontSize(18)
          Button('编辑')
        }
      }
    })
  }
}
```

#### 踩坑与验证
- Builder 参数是对象时要注意引用与刷新；父组件传入新对象才会触发相应更新。
- `@BuilderParam` 的默认内容和外部内容都要测试，避免插槽为空时布局塌陷。
- 抽取复用后对比代码量、刷新次数与可读性；不能为了“看起来高级”增加无意义封装。
### 第 19 课 `【核心必学】` 现代路由体系：Navigation、NavPathStack、NavDestination、拦截器与返回栈治理
**一句话：路由参数要可序列化、可重建，不要把 View、函数闭包和数据库游标塞进路径。**

#### 核心讲解
- 新项目优先使用 `Navigation + NavPathStack + NavDestination`，而不是继续堆旧式全局 `router`。
- `Navigation` 是导航容器，`NavPathStack` 管理路径与参数，`NavDestination` 描述具体目的页；二者配合可以实现栈式跳转、分栏、返回回调、转场动画和拦截逻辑。

路由参数要可序列化、可重建，不要把 View、函数闭包和数据库游标塞进路径。深链、通知与外部拉起也应该先映射为同一套路径和参数模型，再进入导航栈，避免“点击进入是一套页面、分享进入是另一套状态”。返回栈治理要明确首页、详情、编辑、确认页的层级，处理重复点击和登录失效回退。

| 对象 / 方法 | 职责 | 建议 |
| :--- | :--- | :--- |
| `Navigation` | 导航容器 | 全应用共享一套路由模型 |
| `NavPathStack` | 路径与参数栈 | 注册 destination、集中管理别名 |
| `NavDestination` | 目的页容器 | 标题、返回键、生命周期在这里处理 |
| `pushPathByName` | 入栈跳转 | 校验 name 与参数类型 |
| `pop` / `popToName` | 返回或回到指定页 | 避免无限压栈与重复首页 |
| 拦截器 / 转场 | 登录、权限、动画 | 失败时留在安全页并提示 |

```text
首页 stack: [home]
点击详情 → pushPathByName('detail', { id }) → [home, detail]
点击编辑 → [home, detail, edit]
保存成功 → popToName('detail') → [home, detail]
登录失效 → 拦截 → 清栈到 login（参数携带 returnPath）
```

#### ArkTS 示例
```typescript
@Entry
@Component
struct Index {
  // 路由名到页面内容的映射表
  private stack: NavPathStack = new NavPathStack();

  @Builder
  pageMap(name: string) {
    if (name === 'detail') {
      NavDestination() {
        Column({ space: 12 }) {
          Text('笔记详情')
          Button('返回').onClick(() => this.stack.pop())
        }.padding(20)
      }
      .title('详情')
    } else if (name === 'edit') {
      NavDestination() {
        Text('编辑页').padding(20)
      }.title('编辑')
    }
  }

  build() {
    Navigation(this.stack) {
      Column({ space: 12 }) {
        Text('知识库首页').fontSize(24)
        Button('打开详情').onClick(() => {
          this.stack.pushPathByName('detail', { id: 'note-1' });
        })
      }.padding(20)
    }
    .navDestination(this.pageMap)
  }
}
```

#### 踩坑与验证
- 跳转前校验路由名与参数；不存在 destination 时不要让页面静默空白。
- 连续点击按钮会重复压入相同页面，入栈前做防抖或检查栈顶。
- 测试系统返回键、手势返回、深链直达、登录失效清栈与横竖屏切换，保证返回行为一致。
### 第 20 课 `【核心必学】` 网络通信三件套：ohos.net.http、rcp 拦截封装与 WebSocket 实时链路
**一句话：ohos.net.http、rcp 拦截封装与 WebSocket 实时链路。**

#### 核心讲解
- 普通请求优先用 `@kit.NetworkKit` 的 `ohos.net.http`，它支持 GET/POST、超时、请求头和响应码；中大型项目需要统一拦截器、重试、鉴权、取消和日志时，可以评估 `rcp`（Remote Communication Kit）并核对当前 SDK 提供的能力。
- 实时聊天、协同编辑和行情推送则考虑 `WebSocket`，它需要连接状态机、心跳、断线重连、消息排序和幂等处理，不能把 socket 当成“永不失败的函数调用”。

无论哪种方式，都要明确超时、TLS、证书校验、隐私授权和取消策略，避免请求在页面退出后仍更新 UI。协议细节可衔接 [《WebSocket 实时双向通信》](../websocket-realtime-course/WebSocket实时双向通信_RFC6455到高并发集群精通教程.html)。

| 能力 | 适合场景 | 必做控制 | 常见坑 |
| :--- | :--- | :--- | :--- |
| `ohos.net.http` | 请求-响应型 API | 超时、取消、响应码、错误体 | 只判断“无异常”不判断状态码 |
| `rcp` | 统一拦截、重试与可观测封装 | 核对 API 版本、请求生命周期 | 把重试用于非幂等接口 |
| `WebSocket` | 双向实时消息 | 鉴权、心跳、重连、退避 | 断线后丢消息或重复消费 |
| JSON 边界 | 服务端数据映射 | 显式 interface、字段校验 | 直接把未知 JSON 当对象 |
| 错误处理 | 网络/权限/服务端错误 | 分层映射、可重试标记 | 把 token、正文打进日志 |

```text
页面请求 → Repository 边界
   ├── http / rcp：超时、Headers、响应码、取消
   ├── JSON 校验 → 领域模型
   └── WebSocket：连接中 → 已连接 → 重连中 → 关闭
                         │
                         ├── 心跳与序号
                         └── 幂等消费 / 断点补拉
```

#### ArkTS 示例
```typescript
import { http } from '@kit.NetworkKit';

interface NoteDto {
  id: string;
  title: string;
}

async function loadNotes(): Promise<NoteDto[]> {
  const client = http.createHttp();
  try {
    const response = await client.request('https://api.example.invalid/notes', {
      method: http.RequestMethod.GET,
      header: { 'Accept': 'application/json' },
      connectTimeout: 8000,
      readTimeout: 8000
    });
    if (response.responseCode !== 200) {
      throw new Error(`HTTP ${response.responseCode}`);
    }
    // 生产代码需显式解析并校验每个字段，不能直接断言未知 JSON。
    return JSON.parse(String(response.result)) as NoteDto[];
  } finally {
    client.destroy();
  }
}

// WebSocket 需维护状态机：CONNECTING / OPEN / CLOSING / CLOSED，
// 并在断开后按指数退避重连；消息协议必须服务端与客户端共同定义。
```

#### 踩坑与验证
- 超时、404、500、断网与用户取消是不同状态；UI 不能全部显示“加载失败”。
- WebSocket 重连后要从服务端确认最后消息序号并做幂等去重，不能盲目重发写操作。
- 检查日志已脱敏：Authorization、Cookie、手机号、正文和完整 URL 查询参数都不应明文落盘。
### 第 21 课 `【核心必学】` 本地持久化全家桶：Preferences、RelationalStore/RdbStore、KVStore/DistributedKVStore 与 FileIo

#### 核心讲解
持久化先分层：少量键值偏好用 `Preferences`；结构化查询、事务和索引用 `RelationalStore`，通过 `RdbStore` 执行 SQL；跨设备同步的键值数据可评估 `KVStore` 与 `DistributedKVStore`；大文件、导出包和附件用应用沙箱内的 `FileIo`。

- 选择前要明确数据量、查询方式、一致性要求、是否需要跨设备以及隐私级别。 用户偏好可以丢失后重建，但账本、草稿和同步游标必须有一致性策略。 不要把 token 明文写 Preferences，不要在主线程做大数据写入；数据库升级要有版本迁移和失败回滚，文件写入应采用临时文件加原子替换，防止崩溃留下半个文件。

| 方案 | 数据形态 | 适合内容 | 关键边界 |
| :--- | :--- | :--- | :--- |
| `Preferences` | 小键值 | 主题、首次引导 | 不适合大列表与复杂查询 |
| `RelationalStore` / `RdbStore` | 表、索引、事务 | 笔记、消息、账本 | 版本迁移与 SQL 注入 |
| `KVStore` | 键值 | 简单本地缓存 | 一致性、容量与并发 |
| `DistributedKVStore` | 分布式键值 | 多设备小状态同步 | 冲突与隐私、设备授权 |
| `FileIo` | 文件字节流 | 图片、导出包、缓存 | 路径校验、原子写、空间不足 |

```text
偏好（少量） ──► Preferences
结构化业务 ──► RdbStore（事务 / 查询 / 索引）
跨端小状态 ──► DistributedKVStore（冲突策略）
附件 / 导出 ──► FileIo（沙箱临时文件 → rename）
                          │
                          ▼
崩溃后校验：数据库能恢复、文件不半个、同步游标不丢
```


#### ArkTS 示例
```typescript
import { relationalStore } from '@kit.ArkData';
import { common } from '@kit.AbilityKit';

interface NoteRow {
  id: string;
  title: string;
}

async function openNotes(context: common.UIAbilityContext): Promise<relationalStore.RdbStore> {
  // 首次启动先建表，后续打开复用同一个 RDB
  const config: relationalStore.StoreConfig = {
    name: 'notes.db',
    securityLevel: relationalStore.SecurityLevel.S1
  };
  const store = await relationalStore.getRdbStore(context, config);
  await store.executeSql(
    'CREATE TABLE IF NOT EXISTS notes (id TEXT PRIMARY KEY, title TEXT NOT NULL)'
  );
  return store;
}

async function saveNote(store: relationalStore.RdbStore, note: NoteRow): Promise<void> {
  const bucket: relationalStore.ValuesBucket = { id: note.id, title: note.title };
  await store.insert('notes', bucket, relationalStore.ConflictResolution.ON_CONFLICT_REPLACE);
}
```


#### 踩坑与验证
- 所有 SQL 都用参数绑定或 ValuesBucket，不把外部字符串直接拼进 SQL。
- 数据库升级要写版本迁移；失败时保留旧数据并回退，不要静默删库。
- 文件写入先写临时文件、校验长度再原子重命名；磁盘满、权限拒绝和进程被杀都要能恢复。

### 第 22 课 `【核心必学】` ArkTS 并发编程：async/await、TaskPool、Worker、@Sendable、use shared 共享模块与 collections
**一句话：ArkTS 并发编程。**

#### 核心讲解
- ArkTS 的 `async/await` 解决异步编排，但不在主线程做重 CPU 计算。 `TaskPool` 适合一次性的可取消任务，`Worker` 适合长生命周期、需要独立消息循环的线程；跨线程对象要遵守 `@Sendable` 规则，共享模块中的可变状态需要更严格的隔离。
- `use shared` 是共享模块语境下的声明方式，`collections` 提供适合共享环境的高性能容器；不同 SDK 版本的支持范围与线程模型需按华为官方最新文档核对。

并发设计的目标不是“把所有事都丢后台”，而是把解码、压缩、索引构建等重任务移走，把 UI 状态更新留在 ArkUI 主线程，并用背压、超时和取消防止任务堆积。

| 机制 | 适合任务 | 生命周期 | 风险 |
| :--- | :--- | :--- | :--- |
| `async/await` | I/O 编排、接口组合 | 跟随调用栈 | 误以为自动开线程 |
| `TaskPool` | 一次性重计算、可取消 | 任务级 | 参数不可发送、任务堆积 |
| `Worker` | 长连接、持续计算 | 线程级 | 消息协议与资源释放 |
| `@Sendable` | 跨线程对象约束 | 对象级 | 不要绕过可变共享检查 |
| `use shared` | 共享模块语境 | 模块级 | 需要确认版本支持与同步边界 |
| `collections` | 共享容器 | 任务/线程级 | 不能替代业务层同步策略 |

```text
ArkUI 主线程
  ├── 读取 UI 状态 / 提交弹窗 / 更新列表
  └── 发起 TaskPool 任务（参数必须是可发送值）
                  │
                  ▼
        TaskPool 工作线程
          ├── 解析大 JSON / 压缩 / 计算摘要
          ├── @Sendable 结果对象
          └── 返回结果 → 主线程再更新 UI

持续任务：Worker 消息循环 ──► 主线程只处理结果与进度
```

#### ArkTS 示例
```typescript
import { taskpool } from '@kit.ArkTS';

@Concurrent
function sumPrices(prices: number[]): number {
  // 只在工作线程做纯计算，不访问 UI 对象。
  return prices.reduce((total: number, value: number) => total + value, 0);
}

@Sendable
class PriceSnapshot {
  total: number;
  constructor(total: number) {
    this.total = total;
  }
}

async function calculateTotal(): Promise<PriceSnapshot> {
  const task = new taskpool.Task(sumPrices, [12.5, 20, 8]);
  const value = await taskpool.execute(task);
  return new PriceSnapshot(Number(value));
}
```

#### 踩坑与验证
- 不要把网络请求包装成 TaskPool 任务来“省事”；I/O 走异步 API，重计算才交给工作线程。
- 给任务设置取消、超时与并发上限，避免列表滚动时创建几千个任务。
- 用 Profiler 对比主线程耗时、任务队列长度和内存峰值，确认优化真的减少了卡顿而不是转移了压力。
## 阶段四：深入——自定义布局、多端分布式、多媒体、原生桥接与质量安全（第 23–32 课）

### 第 23 课 `【进阶精通】` 动效与手势精通：animateTo、弹簧曲线、共享元素转场、Gesture 组合与滑动冲突
**一句话：animateTo、弹簧曲线、共享元素转场、Gesture 组合与滑动冲突。**

#### 核心讲解
- 动效的目标是解释状态变化，不是让界面“看起来很忙”。 `animateTo` 适合显式状态过渡，弹簧曲线适合有物理感的回弹，共享元素转场把同一个对象的身份从列表带到详情，`Gesture` 组合可以处理点击、长按、拖拽、缩放与旋转。
- 复杂手势要明确竞争关系：外层列表负责垂直滚动，内层卡片负责横向拖拽时，需要通过识别优先级、并发或互斥策略决定谁先响应，并给用户明确反馈。

动画时长与幅度要尊重系统“减少动态效果”选项，避免高频动画占用主线程；对不可中断的转场要处理返回键和快速切换，使用状态机记录起点、目标与取消。

| 能力 | 典型用途 | 关键约束 | 失效场景 |
| :--- | :--- | :--- | :--- |
| `animateTo` | 展开、显隐、尺寸变化 | 状态变化要可追踪 | 状态被同帧覆盖 |
| 弹簧曲线 | 面板回弹、拖拽释放 | 刚度与阻尼适中 | 过度回弹导致误触 |
| 共享元素转场 | 列表到详情 | 身份 id 稳定 | 返回时目标节点已销毁 |
| `Gesture` 组合 | 拖拽 + 缩放 | 明确优先级与并发关系 | 内外层滚动冲突 |
| 手势反馈 | 拖动阈值、取消区 | 及时反馈、可撤销 | 松手后卡在中间态 |

```text
触摸按下 ──► 手势识别
   ├── 点击：命中测试 → 触发事件
   ├── 拖拽：记录起点 → 位移阈值 → 更新预览
   ├── 缩放：双指中心 → scale 更新
   └── 失败/取消：恢复起始状态，不留下幽灵节点
                     │
                     ▼
状态机：idle → tracking → settling → idle
```

#### ArkTS 示例
```typescript
@Entry
@Component
struct MotionCard {
  @State expanded: boolean = false;
  @State offsetX: number = 0;

  build() {
    // 展开尺寸与拖拽位移分别由状态驱动
    Column({ space: 16 }) {
      Row() {
        Text('可展开卡片').fontSize(18)
      }
      .height(this.expanded ? 220 : 88)
      .width('100%')
      .backgroundColor('#e2e8f0')
      .onClick(() => {
        animateTo({
          duration: 260,
          curve: Curve.FastOutSlowIn
        }, () => {
          this.expanded = !this.expanded;
        });
      })

      Row() {
        Text('左右拖动后松手回弹').fontSize(14)
      }
      .translate({ x: this.offsetX })
      .gesture(
        PanGesture({ direction: PanDirection.Horizontal })
          .onUpdate((event: GestureEvent) => {
            this.offsetX = event.offsetX;
          })
          .onEnd(() => {
            animateTo({ duration: 220, curve: Curve.SpringMotion }, () => {
              this.offsetX = 0;
            });
          })
      )
    }.padding(20)
  }
}
```

#### 踩坑与验证
- 在同一帧连续多次 `animateTo` 修改同一属性，最后一次可能覆盖前面目标；用状态机控制动画归属。
- 共享元素转场的 id 必须稳定；列表刷新重建节点时，旧 id 不能继续指向不存在的目标。
- 用慢速动画、快速返回、旋转屏幕和读屏模式测试，确认手势不会阻塞滚动与系统返回。
### 第 24 课 `【进阶精通】` 自定义布局与底层节点：CustomLayout、onMeasureSize、onPlaceChildren、UIContext、NodeContainer 与 XComponent

#### 核心讲解
当 `Column/Row/Grid` 无法表达特殊排列时，使用 `CustomLayout` 接管测量与放置：`onMeasureSize` 根据父约束和子项测量尺寸返回自身大小，`onPlaceChildren` 决定每个子项的位置；二者必须遵守父容器的 padding、边界与可用约束，不能只假定屏幕原点。

- `UIContext` 提供组件上下文、字体缩放与窗口相关信息，`NodeContainer` 用于挂载节点树，`XComponent` 则是渲染画布、OpenGL/游戏或自定义绘制的入口。
- 底层接口能力更强，也更容易产生布局泄漏、坐标错乱与生命周期问题：节点创建后要释放，绘制循环要随页面前后台暂停，自定义布局要用小数据单元测试测量边界。

| 入口 | 作用 | 输入 / 输出 | 风险 |
| :--- | :--- | :--- | :--- |
| `CustomLayout` | 自定义布局容器 | 测量子项、返回尺寸、放置子项 | 忽略父约束与 padding |
| `onMeasureSize` | 计算布局尺寸 | 自身与子项约束 → 尺寸 | 在测量阶段写状态 |
| `onPlaceChildren` | 放置子项 | 自身尺寸与子布局信息 | 坐标越界、重叠 |
| `UIContext` | 获取 UI 上下文 | 字体、窗口、资源能力 | 跨页面持有导致泄漏 |
| `NodeContainer` | 挂载节点树 | 创建/释放节点 | 未释放造成内存增长 |
| `XComponent` | 原生渲染入口 | Surface/画布生命周期 | 后台仍渲染浪费电量 |

```text
父布局约束（宽 / 高 / padding）
        │
        ▼
CustomLayout.onMeasureSize
  ├── 测量每个子项
  ├── 计算自身尺寸
  └── 返回给父布局
        │
        ▼
onPlaceChildren
  ├── 根据 bounds.minX/minY 计算坐标
  ├── 处理间距、换行、对齐
  └── 只放置不再测量
```


#### ArkTS 示例
```typescript
@Entry
@Component
struct CustomFlowDemo {
  @Builder
  private flow() {
    CustomLayout() {
      Text('A').width(64).height(32).backgroundColor('#bae6fd')
      Text('B').width(96).height(32).backgroundColor('#bbf7d0')
      Text('C').width(72).height(32).backgroundColor('#fde68a')
    }
    .onMeasureSize((selfSize: Size, childConstraint: ConstraintSizeOptions): Size => {
      // 示例：按父宽度折行估算高度；真实实现要逐个测量子项。
      const width = childConstraint.maxWidth ?? 300;
      return { width, height: 96 };
    })
    .onPlaceChildren((selfSize: Size, children: Array<LayoutInfo>): void => {
      let x = 0;
      let y = 0;
      children.forEach((child: LayoutInfo) => {
        const size = child.measure(selfSize);
        if (x + size.width > selfSize.width) {
          x = 0;
          y += 40;
        }
        child.layout({ x, y, width: size.width, height: size.height });
        x += size.width + 8;
      });
    })
  }

  build() {
    Column() {
      this.flow()
    }.padding(16).width('100%')
  }
}
```


#### 踩坑与验证
- 测量阶段只计算尺寸，不启动网络、定时器或动画；否则布局阶段会产生不可预测的重入。
- 自定义布局从 `bounds.minX/minY` 开始放置，父容器有 padding 时不能从 `(0,0)` 硬算。
- 在 1 个子项、100 个子项、极窄屏和动态字体下测试；XComponent 切后台要停止绘制并在前台恢复。

### 第 25 课 `【进阶精通】` 一次开发多端部署（Multi-device）：Breakpoint 断点、sm/md/lg、折叠屏与平板适配
**一句话：Breakpoint 断点、sm/md/lg、折叠屏与平板适配。**

#### 核心讲解
- Multi-device 不是把手机页面简单拉宽，而是根据窗口宽度、方向、设备形态和输入方式改变信息架构。 `Breakpoint` 断点把可用宽度分为 `sm`（小屏）、`md`（中屏/折叠屏展开）、`lg`（平板/桌面），再驱动 `GridRow/GridCol`、导航分栏和卡片列数。
- 断点应由“内容需要多少空间”决定，而不是只判断设备型号；同一个设备旋转、分屏或连接外设后，布局要能动态切换。

适配验收要覆盖手机竖屏、横屏、折叠屏开合、平板分栏、字体放大与键鼠焦点，不要只看 Previewer 的一个截图。

| 断点 | 常见窗口宽度 | 布局策略 | 交互原则 |
| :--- | :--- | :--- | :--- |
| `sm` | 窄屏 | 单栏、底部操作 | 主操作始终可达 |
| `md` | 中等宽度 | 双栏、侧栏可折叠 | 避免信息过载 |
| `lg` | 宽屏 | 多栏、固定导航 | 键盘焦点与悬停反馈 |
| 折叠切换 | 状态变化 | 保持滚动位置与选中项 | 避免页面重建丢状态 |
| 多窗口 | 任意 | 用窗口约束而非屏幕尺寸 | 支持拖拽缩放 |

```text
WindowStage 可用宽度
        │
        ▼
Breakpoint（sm / md / lg）
  ├── sm：Navigation 单栏 + GridCol 4 列
  ├── md：侧栏 + 详情双栏 + GridCol 8 列
  └── lg：固定导航 + 多列卡片 + GridCol 12 列
        │
        └── 窗口变化时只重排布局，尽量保留业务状态
```

#### ArkTS 示例
```typescript
@Entry
@Component
struct AdaptivePage {
  @State currentBreakpoint: string = 'sm';

  build() {
    Column({ space: 12 }) {
      Text(`当前断点：${this.currentBreakpoint}`).fontSize(18)

      GridRow({
        columns: { sm: 4, md: 8, lg: 12 },
        breakpoints: {
          value: ['320vp', '600vp', '840vp'],
          reference: BreakpointsReference.WindowSize
        },
        // 窗口宽度变化时刷新断点，而不是写死设备类型
        onBreakpointChange: (value: string) => {
          this.currentBreakpoint = value;
        }
      }) {
        GridCol({ span: { sm: 4, md: 4, lg: 4 } }) {
          Text('卡片一').padding(16)
        }
        GridCol({ span: { sm: 4, md: 4, lg: 4 } }) {
          Text('卡片二').padding(16)
        }
        GridCol({ span: { sm: 4, md: 4, lg: 4 } }) {
          Text('卡片三').padding(16)
        }
      }.width('100%')
    }.padding(16)
  }
}
```

#### 踩坑与验证
- 用设备品牌判断断点会在分屏、折叠屏和旋转时失真；以窗口实际尺寸为准。
- 折叠开合导致页面重建时，要保留选中项、滚动位置和编辑草稿。
- 测试字体放大到最大、横屏、多窗口与键盘操作，确认没有固定宽度被截断或按钮被遮挡。
### 第 26 课 `【进阶精通】` 权限与隐私安全红线：requestPermissionsFromUser、ACL 权限、系统 Picker 与零 SDK 初始化

#### 核心讲解
- 权限申请必须遵循最小必要：能用系统 `PhotoViewPicker`、`DocumentViewPicker` 等零权限选择器完成的，不申请全盘或全相册权限；必须使用相机、麦克风、定位等能力时，在 `module.json5` 说明用途并通过 `requestPermissionsFromUser` 在用户操作上下文中申请。

`ACL` 权限属于受限能力，需要额外声明、理由与审核边界，普通应用不能靠写一个权限名直接越过系统限制。隐私合规（Privacy）的核心是数据最小化、目的明确、用户可撤回和日志脱敏；第三方 SDK 必须等隐私弹窗获得同意后再初始化，不能一启动就把设备标识上传。权限被拒后要解释影响并提供降级路径。

| 场景 | 推荐方式 | 权限边界 | 用户拒绝后的降级 |
| :--- | :--- | :--- | :--- |
| 选一张照片 | `PhotoViewPicker` | 不需要全相册读取 | 保持原图或提示重选 |
| 选文件 | `DocumentViewPicker` | 只拿用户选中的 URI | 允许取消并返回页面 |
| 拍照 | `Camera` + `requestPermissionsFromUser` | 运行时申请相机权限 | 提供相册入口或手动输入 |
| 定位 | 位置能力 | 前台/后台范围不同 | 用手动城市与本地缓存 |
| 跨应用敏感能力 | `ACL` 权限申请 | 需声明理由与审核 | 不开放越权接口 |
| 第三方分析 | 隐私同意后初始化 | 数据最小化、可撤回 | 匿名模式或关闭分析 |

```text
用户点击“拍照”
  ├── 权限已授予 ──► 打开 Camera
  └── 未授予 ──► requestPermissionsFromUser
                       ├── 同意 ──► 打开 Camera
                       └── 拒绝 ──► 说明影响 + 降级入口

应用启动
  └── 不初始化 SDK ──► 展示隐私说明 ──► 用户同意 ──► 再初始化
```


#### ArkTS 示例
```typescript
import { abilityAccessCtrl, common, Permissions } from '@kit.AbilityKit';

async function ensureCamera(context: common.UIAbilityContext): Promise<boolean> {
  const manager = abilityAccessCtrl.createAtManager();
  const permissions: Array<Permissions> = ['ohos.permission.CAMERA'];
  const result = await manager.requestPermissionsFromUser(context, permissions);
  const granted = result.authResults.length > 0 && result.authResults[0] === 0;
  if (!granted) {
    // 应展示清晰说明，并提供相册选择或手动输入，不反复弹窗骚扰。
  }
  return granted;
}
```


#### 踩坑与验证
- 权限申请要绑定用户动作和具体目的；启动即索要相机、定位、通讯录会严重影响审核体验。
- `ACL` 不是“万能白名单”，必须有真实业务、最小范围和审核材料；具体声明方式以华为官方最新文档为准。
- 测试拒绝、永久拒绝、撤销权限、隐私撤回与后台恢复，确认不会崩溃或继续上传数据。

### 第 27 课 `【进阶精通】` Web / WebView 混合容器与 javaScriptProxy 桥接安全
**一句话：页面退出时要解除代理、停止加载并释放回调，防止泄漏。**

#### 核心讲解
- `Web` 组件可以在 ArkUI 中承载网页，适合协议页面、活动页或已有 Web 系统；它也能通过 `javaScriptProxy` 向页面暴露受控的 ArkTS 对象。 桥接是安全边界，不是“网页随便调用原生一切”。
- 必须限制可加载的 Origin 白名单，禁止任意 URL 跳转、文件协议访问和未过滤的 `evaluateJavaScript`；暴露给 JavaScript 的方法只接受最小参数，逐项校验并在主线程处理 UI，耗时任务转交服务层。

页面退出时要解除代理、停止加载并释放回调，防止泄漏。日志与监控要区分白屏、网络错误、证书错误和 JS 异常，不要用 `about:blank` 掩盖真实失败。

| 风险 | 攻击面 | 防护动作 |
| :--- | :--- | :--- |
| 任意 URL | 钓鱼页、外链跳转 | Origin 白名单与跳转拦截 |
| JS 桥接过宽 | 网页调用敏感原生能力 | 白名单方法、参数校验、权限检查 |
| 注入脚本 | 拼接用户文本执行 JS | 参数编码，禁止字符串拼脚本 |
| 资源泄漏 | 退出后代理仍被引用 | `onPageEnd`/销毁时释放 |
| 混合认证 | Cookie 泄漏、跨域 | 独立会话、最小权限、HTTPS |
| 调试残留 | WebView 远程调试暴露 | 发布包关闭调试与日志 |

```text
ArkUI Web 组件
  ├── URL 拦截 ──► Origin 白名单（拒绝未知域）
  ├── javaScriptProxy ──► 最小方法集
  │        ├── 校验参数与调用者
  │        └── 回调只返回必要结果
  └── 生命周期：onPageBegin → onPageEnd → onDestroy
                         │
                         └── 释放代理、定时器与监听
```

#### ArkTS 示例
```typescript
@Entry
@Component
struct SecureWebPage {
  private controller: webview.WebviewController = new webview.WebviewController();

  build() {
    Web({ src: 'https://example.invalid/help', controller: this.controller })
      .javaScriptAccess(true)
      .domStorageAccess(false)
      .onLoadIntercept((event: OnLoadInterceptEvent) => {
        // 仅允许明确白名单的域名，其余跳转拦截并回到安全页。
        const allow = event.data.getRequestUrl().startsWith('https://example.invalid/');
        return !allow;
      })
      .onPageEnd(() => {
        // 页面结束时可按需执行受控脚本；不要在发布环境暴露调试桥。
      })
  }
}
```

#### 踩坑与验证
- 不要用 `evaluateJavaScript` 拼接未转义的用户输入；任何跨边界数据都要编码和校验。
- `javaScriptProxy` 只暴露必要方法，敏感操作必须在 ArkTS 侧再次校验权限与来源。
- 用恶意 URL、重定向、断网、缩放字体和前后台切换测试，确认不会跳出白名单或泄漏页面。
### 第 28 课 `【进阶精通】` 相机与音视频：Camera 预览拍照、AVPlayer、AudioRenderer 与后台焦点管理
**一句话：相机与音视频：Camera 预览拍照、AVPlayer。**

#### 核心讲解
- 相机链路包含权限、设备枚举、预览会话、拍照/录像和资源释放；音视频播放包含媒体源、状态机、缓冲、音画同步、字幕与后台焦点。
- `Camera` 能力需要用户授权与合适的前后台策略，进入后台通常应停止预览和采集；`AVPlayer` 适合播放视频/音频，要监听准备、播放、暂停、完成和错误状态；`AudioRenderer` 更适合自己生产 PCM 数据或低延迟音频。

设备切换、耳机拔出、来电打断、网络缓存不足都要有明确状态转换，不能只在 `onClick` 里写一个 `play()`。

| 能力 | 典型用途 | 必做状态 | 释放动作 |
| :--- | :--- | :--- | :--- |
| `Camera` | 预览、拍照、录像 | 权限 → 设备 → 会话 → 拍摄 | 停预览、关设备、释放 surface |
| `AVPlayer` | 视频/音频播放 | idle → prepared → playing → ended | 释放播放器与监听 |
| `AudioRenderer` | PCM 音频输出 | create → write → drain | stop、release |
| 音频焦点 | 来电/视频冲突 | 申请、暂停、恢复 | 失焦立刻暂停 |
| 后台策略 | 音频/会议场景 | 核对允许的后台模式 | 退后台停相机与无效动画 |

```text
打开相机
 权限检查 → 枚举设备 → 创建预览会话 → 绑定 Surface
       │                                   │
       ├── 拍照：capture → 保存 → 释放资源   ├── 切后台：停预览
       └── 拒绝：提示降级                  └── 回前台：重新申请/恢复

AVPlayer：idle → prepared → playing → paused/ended/error
```

#### ArkTS 示例
```typescript
import { media } from '@kit.MediaKit';

class AudioController {
  private player: media.AVPlayer | null = null;

  async prepare(url: string): Promise<void> {
    this.player = await media.createAVPlayer();
    this.player.on('stateChange', (state: string) => {
      // playing / paused / completed 等状态分别更新 UI，不用布尔值猜测。
    });
    this.player.on('error', (error: Error) => {
      // 记录错误码并给用户重试入口，避免静默黑屏。
    });
    this.player.url = url;
    await this.player.prepare();
  }

  release(): void {
    if (this.player !== null) {
      this.player.release();
      this.player = null;
    }
  }
}
```

#### 踩坑与验证
- 相机预览 Surface 在页面退出或切后台没有释放，会导致下一次黑屏、耗电或系统拒绝。
- 播放器只维护一个 `isPlaying` 布尔值无法覆盖缓冲、准备和错误状态；用状态机驱动按钮。
- 测试耳机拔出、来电打断、弱网缓冲、后台回来与连续拍照，确保焦点和资源能恢复。
### 第 29 课 `【进阶精通】` 后台任务、通知与推送：BackgroundTasks、WorkScheduler、notificationManager、实况窗与 Push Kit
**一句话：后台任务、通知与推送。**

#### 核心讲解
- 后台能力必须按系统规则使用：`BackgroundTasks`/任务调度能力适合用户可感知且被允许的短时任务，`WorkScheduler` 适合满足约束条件的延迟工作，`notificationManager` 负责本地通知与通知渠道，`Live View`（实况窗）用于持续展示配送、出行等用户正在关注的状态，`Push Kit` 负责服务端经华为通道下发通知或数据。

后台执行不是“把 App 永驻后台”，系统会根据电量、网络、用户使用频次和权限限制任务。通知要有明确渠道、可关闭和去重；推送 payload 不能携带敏感明文，客户端要校验消息来源与过期时间。

| 能力 | 触发方式 | 适合场景 | 约束 |
| :--- | :--- | :--- | :--- |
| `BackgroundTasks` | 前台任务转入短时后台 | 上传/下载收尾 | 受时长与系统策略限制 |
| `WorkScheduler` | 条件满足时调度 | 延迟同步、周期清理 | 不保证准时，不能替代服务端任务 |
| `notificationManager` | 本地通知 | 提醒、完成状态 | 渠道、权限、频率与去重 |
| `Live View` / 实况窗 | 持续状态更新 | 外卖、出行、赛事 | 需要系统能力与审核边界 |
| `Push Kit` | 服务端推送 | 远程提醒、同步信号 | Token、签名、过期与隐私 |

```text
前台业务 ──► BackgroundTasks（允许的短时收尾）
延迟任务 ──► WorkScheduler（网络/电量/时间条件）
服务端事件 ──► Push Kit ──► 通知 / 数据消息 ──► 客户端校验
持续状态 ──► Live View / 实况窗 ──► 用户可感知更新
                     │
                     └── 所有入口都要去重、过期判断和隐私脱敏
```

#### ArkTS 示例
```typescript
import { notificationManager } from '@kit.NotificationKit';

async function publishReminder(title: string, content: string): Promise<void> {
  const request: notificationManager.NotificationRequest = {
    id: 1001,
    content: {
      notificationContentType: notificationManager.ContentType.NOTIFICATION_CONTENT_BASIC_TEXT,
      normal: { title, text: content }
    }
  };
  await notificationManager.publish(request);
}

// 实况窗与 Push Kit 的启动、更新和结束 API 依版本变化较大，
// 应以当前 SDK 的 Live View Kit / Push Kit 官方文档为准。
```

#### 踩坑与验证
- 不要靠后台常驻定时器追求“秒级同步”；遵守系统调度边界，必要时由服务端推送唤醒。
- 通知 id、渠道和去重策略要稳定；重复推送不能把用户通知栏刷屏。
- 测试杀进程、重启设备、无网络、通知权限关闭和实况窗结束状态，确认不会出现幽灵任务。
### 第 30 课 `【进阶精通】` 鸿蒙杀手锏：万能卡片、元服务、DistributedDataObject、Continuity 与 Handoff
**一句话：鸿蒙杀手锏：万能卡片、元服务、DistributedDataObject。**

#### 核心讲解
- HarmonyOS 的差异化能力围绕“服务直达、多端协同、状态接续”展开。 万能卡片由 `FormExtensionAbility` 和卡片 UI 组成，用户在桌面直接看到摘要并完成轻量操作；元服务（Atomic Service）强调免安装或轻量触达，但受系统入口与审核规则约束。
- `DistributedDataObject` 让受信任的多设备对象保持同步；`Continuity`/`Handoff` 实现跨设备接续，让用户在手机上开始的任务在平板或智慧屏继续。

分布式能力不是“自动魔法”：设备必须登录同一账号或完成可信组网，权限、数据范围、冲突合并、离线恢复和隐私提示都要设计。

| 能力 | 作用 | 同步对象 | 关键边界 |
| :--- | :--- | :--- | :--- |
| `FormExtensionAbility` | 提供桌面卡片生命周期 | 卡片数据 | 更新频率、尺寸与数据最小化 |
| 元服务 | 轻量服务入口 | 服务场景 | 免安装能力受系统规则限制 |
| `DistributedDataObject` | 多设备数据对象同步 | 小型可序列化状态 | 冲突、离线与设备授权 |
| `Continuity` / 接续 | 任务上下文流转 | 页面、草稿、播放位置 | 目标设备能力差异 |
| `Handoff` | 跨端继续 | 会话与用户意图 | 身份验证与过期控制 |
| `Multi-device` | 多端布局与交互 | 窗口与输入形态 | 每端都要可独立完成主任务 |

```text
手机：开始编辑笔记（draftId + cursor）
         │ DistributedDataObject / Handoff
         ▼
平板：恢复同一 draftId、光标与草稿
         │
         ├── 冲突：以版本号/时间戳合并，不能覆盖新内容
         ├── 离线：保留本地变更，恢复后增量同步
         └── 撤销授权：立即停止同步并清除可见数据
```

#### ArkTS 示例
```typescript
import { distributedDataObject } from '@kit.ArkData';

interface DraftData {
  title: string;
  content: string;
  revision: number;
}

function createDraftObject(context: Context): distributedDataObject.DataObject {
  const initial: DraftData = { title: '未命名', content: '', revision: 1 };
  const object = distributedDataObject.create(context, initial);
  object.on('change', (change: distributedDataObject.ChangeInfo) => {
    // 只同步允许的字段；收到远端变更时更新本地 UI 并做版本冲突检查。
  });
  return object;
}
```

#### 踩坑与验证
- 不要把所有本地对象都丢进分布式同步；只同步用户明确允许、体积小且可合并的状态。
- 接续不是复制屏幕：目标设备要能重新建立页面、权限与资源，不能假设 surface 可直接迁移。
- 模拟断网、两台设备同时编辑、退出账号、撤销授权和屏幕尺寸差异，验证冲突与隐私边界。
### 第 31 课 `【进阶精通】` 原生开发与跨平台衔接：N-API / Node-API、16 KB 对齐意识、ArkUI-X 与 KMP
**一句话：原生开发与跨平台衔接。**

#### 核心讲解
- 需要复用 C/C++ 库、接入硬件或做高性能计算时，可以通过 NDK 和 N-API（Node-API）把原生能力暴露给 ArkTS。 桥接层要设计清晰的类型、错误码、内存所有权和线程边界：ArkTS 对象不能随意在工作线程持有，C 侧分配的内存要明确释放，回调不能跨页面生命周期泄漏。
- 原生库的 ABI、页面大小和打包架构要跟随目标平台和工具链；`16 KB` 是 Android NDK/系统兼容中常见的页大小意识，在 HarmonyOS 项目中应作为原生库对齐与依赖审计主题客观理解，具体强制要求以华为最新官方文档和设备工具链为准。

跨平台层面，`ArkUI-X` 面向 ArkUI 生态跨平台复用，`KMP`（Kotlin Multiplatform）适合共享 Kotlin 业务逻辑；它们与 Flutter 一样都需要评估 UI、插件、调试和发布成本。

| 路线 | 复用内容 | 适合团队 | 主要代价 |
| :--- | :--- | :--- | :--- |
| `N-API` / NDK | C/C++ 高性能模块 | 已有原生库或硬件能力 | 内存、线程、ABI 与构建复杂 |
| `ArkUI-X` | ArkUI 页面与部分能力 | 以 ArkUI 为主的多端产品 | 平台能力与插件仍需适配 |
| `KMP` | Kotlin 业务逻辑 | 已有 Kotlin/Android 团队 | Swift/ArkTS 互操作与生态成本 |
| Flutter | Dart 自绘 UI | UI 复用优先团队 | 原生能力插件与设计系统成本 |
| 各端原生 | 平台体验上限 | 多端差异大且预算足 | 人力与一致性成本最高 |

```text
ArkTS 页面
  └── 薄桥接层（类型、错误、生命周期）
           │ N-API / Node-API
           ▼
       C/C++ 原生库
         ├── 明确内存所有权
         ├── 线程安全队列
         ├── ABI / 架构打包
         └── 16 KB 页对齐审计（以官方要求为准）

ArkUI-X / KMP / Flutter：按“共享逻辑还是共享 UI”做取舍
```

#### ArkTS 示例
```typescript
// ArkTS 侧：把原生能力封装成有边界、可测试的服务。
import native from 'libentry.so';

class NativeDigest {
  static sha256(input: string): string {
    if (input.length > 1024 * 1024) {
      throw new Error('输入过大');
    }
    try {
      return native.sha256(input);
    } catch (error) {
      // 原生错误转换为业务可理解的错误，不把底层指针或路径暴露给调用方。
      throw new Error('原生计算失败');
    }
  }
}
```

#### 踩坑与验证
- N-API 回调要确认页面仍存活，退出页面后取消任务并释放原生引用，避免悬空指针。
- 每个原生库都要核对支持架构、ABI、页对齐与许可证；不要把某平台规则错误套成所有平台强制规则。
- 画一张选型表并做小原型：比较包体、启动耗时、调试链路与团队维护成本，不靠框架口号决策。
### 第 32 课 `【进阶精通】` 模块化工程与安全混淆：HAP/HSP/HAR、App Pack、ArkGuard 与 obfuscation
**一句话：模块化工程与安全混淆。**

#### 核心讲解
- 工程变大后要按稳定业务边界拆模块：`entry` 只做壳与装配，`features/*` 承载业务，`commons/*` 提供网络、数据库、设计和基础模型。 HAP 是可安装的业务包，HSP 是运行时共享的动态包，HAR 是静态共享包；它们不能互相替代，拆分前要评估依赖方向、包体、版本兼容与团队协作成本。
- `App Pack` 是面向分发与上架的应用包集合，具体打包命令与产物结构以当前 DevEco 版本为准。

发布阶段使用 `ArkGuard`（命令行与规则语境常写作 `arkguard`）做代码混淆（`obfuscation`），要保留反射、序列化、路由名、JNI/N-API 和系统回调所需名称；混淆不是加密，不能替代签名、传输安全和最小权限。

| 模块形态 | 何时复用 | 运行方式 | 适用场景 |
| :--- | :--- | :--- | :--- |
| HAP | 业务可独立安装/入口 | 应用模块 | 主入口、独立功能模块 |
| HSP | 运行时共享 | 动态共享包 | 多 HAP 共用较大代码/资源 |
| HAR | 编译期引用 | 静态共享包 | 公共模型、工具、设计系统 |
| `App Pack` | 分发集合 | 上架产物 | 多模块整体交付 |
| `ArkGuard` | 发布阶段 | `obfuscation` 规则 | 缩小体积、增加逆向成本 |
| 混淆保留规则 | 反射/桥接 | keep 名单 | 避免运行时找不到类或方法 |

```text
entry（壳 + 页面装配）
  ├── features/notes ──► commons/model
  ├── features/editor ──► commons/storage、commons/ui
  └── commons/network（不反向依赖 features）

构建：源码 → 模块依赖图 → HAP/HSP/HAR → App Pack
发布：ArkGuard / obfuscation → 真机验收 → AppGallery Connect
```

#### ArkTS 示例
```typescript
// commons/model/Note.ets：公共模块只放稳定模型与纯逻辑。
export interface Note {
  id: string;
  title: string;
  updatedAt: number;
}

// features/notes/NoteService.ets：依赖方向只能向内，不能反向引用外壳。
import { Note } from '../../commons/model/Note';

export class NoteService {
  filterRecent(notes: Note[], minTime: number): Note[] {
    return notes.filter((note: Note) => note.updatedAt >= minTime);
  }
}
```

#### 踩坑与验证
- 循环依赖会让构建与测试变慢，公共层不能反向依赖入口层。
- 混淆后真机回归注册 Ability、路由名、JSON 字段、N-API 符号和 WebView 桥接，不能只看构建成功。
- 记录模块边界、公开 API 和依赖图；每月检查包体增量，防止 `commons` 变成新的“万能仓库”。
## 阶段五：精通——自动化测试、性能剖析、上架发布与求职冲刺（第 33–40 课）

### 第 33 课 `【进阶精通】` 可观测与排障工具箱：HiLog、HiTrace、HiAppEvent 与 ArkUI Inspector
**一句话：可观测与排障工具箱。**

#### 核心讲解
- 线上问题不能靠“再点一次看看”。 `HiLog` 负责结构化日志，`HiTrace` 负责跨调用链的时间片段，`HiAppEvent` 负责应用事件与异常上报，ArkUI Inspector 负责看真实节点树、属性和布局边界。
- 日志要分级、带模块与请求 id，并严格脱敏；Trace 要根据耗时阈值采样，避免每帧都打点拖慢性能；AppEvent 要记录可聚合的事件码而不是整段用户正文。

排障时先建立时间线：用户操作 → 页面生命周期 → 网络/数据库 → UI 刷新，再用节点树确认是数据没变、变了没刷新，还是布局把内容裁掉。UIAbility 的窗口事件和应用前后台事件也要进入统一时间线，才能区分慢业务、慢渲染和系统调度。

| 工具 | 回答什么问题 | 数据粒度 | 使用边界 |
| :--- | :--- | :--- | :--- |
| `HiLog` | 发生了什么、参数是什么 | 日志级别 + 模块 + 公开字段 | 不记录 token/正文 |
| `HiTrace` | 哪个阶段耗时、跨线程关系 | trace 名称 + 时间区间 | 采样与开关控制 |
| `HiAppEvent` | 线上事件分布与异常 | 事件类型 + 参数 | 可控上报、隐私同意 |
| ArkUI Inspector | 节点、属性、边界、刷新 | 运行期节点树 | 开发和测试环境使用 |
| 前后台监听 | 卡顿是否发生在切后台 | 时间点 | 与业务 Trace 对齐 |

```text
一次“打开笔记”操作
  ├── HiLog：route=detail id=n-1（脱敏）
  ├── HiTrace：navigation → loadDb → render
  ├── HiAppEvent：detail_open / error_code
  └── Inspector：Text 节点宽度、裁剪、是否重建
          │
          ▼
定位：慢在 DB、慢在网络、状态未刷新，还是布局裁剪
```

#### ArkTS 示例
```typescript
import { hiAppEvent, hilog, hiTraceMeter } from '@kit.PerformanceAnalysisKit';

async function openNote(id: string): Promise<void> {
  // 用 trace 串起异步调用，并在 finally 中结束
  const traceId = 1001;
  hiTraceMeter.startTrace('open_note', traceId);
  hilog.info(0x0000, 'NoteApp', 'open note id=%{public}s', id);
  try {
    await Promise.resolve();
    hiAppEvent.write({
      eventType: 'note_open',
      params: { result: 'success' }
    });
  } catch (error) {
    hilog.error(0x0000, 'NoteApp', 'open note failed');
    throw error;
  } finally {
    hiTraceMeter.finishTrace('open_note', traceId);
  }
}
```

#### 踩坑与验证
- 只在失败分支打日志会缺少上下文；记录 id、版本、阶段和结果，但不记录隐私明文。
- Trace 名称要短且稳定，方便聚合；不要把每次列表绘制的每个节点都打成线上事件。
- 用 Inspector 比较刷新前后的节点数量与边界，确认问题属于状态、布局还是渲染。
### 第 34 课 `【进阶精通】` DevEco Profiler 深度调优：冷启动、掉帧、内存泄漏与并发线程竞争
**一句话：DevEco Profiler 深度调优：冷启动、掉帧、内存泄漏与并发线程竞争。**

#### 核心讲解
- 性能优化要先用证据定位瓶颈，再决定改代码。 冷启动拆成进程创建、Ability 创建、窗口与首个页面、首屏数据和首帧；掉帧要看主线程长任务、布局层级、图片解码、离屏与阴影；内存泄漏看对象增长、事件监听未注销、页面销毁后仍被闭包持有；线程竞争看任务数量、队列堆积、锁等待与主线程同步等待。
- Profiler 的时间线要配合业务 Trace 标记，否则只有一串函数名无法判断哪个用户场景最严重。

优化要设基线和目标，例如首屏 2 秒、滑动 P95 16.7ms、峰值内存下降 20%，每次只改一个变量并做前后对比。

| 症状 | 先看指标 | 常见原因 | 修复方向 |
| :--- | :--- | :--- | :--- |
| 冷启动慢 | 首帧时间线 | 初始化 SDK、同步 I/O、首屏过多组件 | 延迟初始化、懒加载、拆分页面 |
| 滑动掉帧 | 主线程长任务 | 每项创建、图片解码、布局过深 | LazyForEach、图片降采样、简化布局 |
| 内存上涨 | 堆快照对比 | 监听未释放、页面闭包、缓存无上限 | 生命周期清理、LRU、取消请求 |
| 线程竞争 | TaskPool 队列 | 任务过多、锁粒度过大 | 合并任务、限流、不可变数据 |
| 耗电高 | 后台与定位采集 | 定时器、相机、定位未停止 | 前台恢复、按场景降采样 |

```text
建立基线
  │
  ├── 冷启动：启动 → 首帧 → 可交互
  ├── 滚动：帧时间 / 主线程长任务 / 卡顿分布
  ├── 内存：操作前后快照与对象保留链
  └── 线程：任务队列、同步等待、锁竞争
              │
              ▼
只改一个关键变量 → 同设备、同数据、同网络复测
```

#### ArkTS 示例
```typescript
// 可测试的加载策略：先显示骨架，再并行取缓存与网络，并限制缓存大小。
interface CacheEntry {
  id: string;
  payload: string;
  savedAt: number;
}

class RecentCache {
  private entries: CacheEntry[] = [];
  private readonly limit: number = 20;

  put(entry: CacheEntry): void {
    this.entries = this.entries.filter((item: CacheEntry) => item.id !== entry.id);
    this.entries.unshift(entry);
    if (this.entries.length > this.limit) {
      this.entries.splice(this.limit);
    }
  }
}
```

#### 踩坑与验证
- 不要用“感觉更流畅”当结案证据；记录设备、系统、数据量、构建类型和复测结果。
- Release 与 Debug 的优化结果可能不同，图片、日志和调试器都会影响测量。
- 优化后回归功能与电量：减少一帧动画不能换来后台常驻或错误的缓存一致性。
### 第 35 课 `【进阶精通】` 自动化测试实战：ohosTest 框架与 Hypium 单元测试 / UI 测试金字塔
**一句话：ohosTest 框架与 Hypium 单元测试 / UI 测试金字塔。**

#### 核心讲解
- `ohosTest` 模块承载设备/模拟器上的测试入口，`Hypium` 提供 describe、it、expect 等测试组织能力，可覆盖纯逻辑、服务层和 UI 流程。 测试金字塔底层应是快速、稳定的纯函数与状态机，中层是数据源、ViewModel 与路由参数校验，顶层才是少量关键 UI 路径。
- 不要把网络、时间、数据库和系统权限混在一个难以重跑的用例里：用接口和内存实现替换外部依赖，固定时间与 id，检查结果也检查失败路径。 UI 测试优先用语义标识定位，避免依赖中文文案和绝对坐标；异步等待要有条件与超时，不能睡眠两秒碰运气。

| 层级 | 测什么 | 运行速度 | 稳定性重点 |
| :--- | :--- | :--- | :--- |
| 单元测试 | 类型模型、算法、状态机 | 快 | 纯输入输出、固定时钟 |
| 数据源测试 | 插入/删除/刷新通知 | 中 | 稳定 key、监听注销 |
| 路由测试 | 参数校验、回退、拦截 | 中 | 无重复压栈、深链可达 |
| UI 流程 | 主操作、错误与空状态 | 慢 | 语义定位、条件等待 |
| 设备测试 | 权限、窗口、后台切换 | 慢 | 模拟器与真机各跑一次 |

```text
        +--------------------------+
        | 少量真机 / 系统能力测试  |
        +--------------------------+
                    |
             +------+------+
             | UI 关键流程 |
             +------+------+
                    |
          ViewModel / 路由 / 数据源
                    |
              纯逻辑单元（最多）
────────────────────────────────────
越往下数量越多、越快、越可重复
```

#### ArkTS 示例
```typescript
// ohosTest/ets/test/NoteService.test.ets
import { describe, expect, it } from '@ohos/hypium';

class TitlePolicy {
  // 纯逻辑先做单元测试，真机只覆盖关键系统流程
  normalize(value: string): string {
    const text = value.trim();
    return text.length === 0 ? '未命名' : text;
  }
}

export default function noteServiceTest(): void {
  describe('TitlePolicy', () => {
    it('trimsAndFallsBack', 0, () => {
      const policy = new TitlePolicy();
      expect(policy.normalize('  周报  ')).assertEqual('周报');
      expect(policy.normalize('   ')).assertEqual('未命名');
    });
  });
}
```

#### 踩坑与验证
- 只写“成功路径”会漏掉空值、重复点击、权限拒绝、断网和数据迁移失败。
- UI 测试不要用绝对坐标或易变的中文文案定位；使用稳定的组件 id/语义标识。
- 每次构建在 `ohosTest` 中执行，并检查测试日志与覆盖率趋势；不要因偶发失败反复重跑掩盖竞态。
### 第 36 课 `【进阶精通】` API 12 / 13 / 14 / 15 演进要点与版本兼容性迁移指南
**一句话：API 12 / 13 / 14 / 15 演进要点与版本兼容性迁移指南。**

#### 核心讲解
- HarmonyOS 的 API 版本演进会带来新能力、行为调整、权限变化和废弃替代，不能把“在 Previewer 能运行”当成全版本兼容。
- 项目要先确定 `compileSdkVersion`、`compatibleSdkVersion` 和目标设备版本，再把新 API 封装在能力检测与适配层：旧版本走稳定路径，新版本启用增强能力。

- API 12/13/14/15 的具体新增项会随 SDK Release Notes 变化，本课只训练迁移方法，不把未经当前工具验证的接口硬编码成承诺。 迁移步骤包括盘点 API、收集警告、替换废弃接口、升级清单权限、跑回归与真机灰度；引入新 API 时还要准备降级开关，避免用户升级系统后旧功能突然不可用。

| 迁移环节 | 需要核对 | 证据 | 失败处理 |
| :--- | :--- | :--- | :--- |
| API 12 基线 | 基础组件、状态、网络能力 | 构建日志、设备日志 | 保留稳定实现 |
| API 13 | 新能力与行为变化 | 官方 Release Notes | 特性开关 |
| API 14 | 权限、窗口、后台策略 | 真机测试 | 降级或提示 |
| API 15 | 新 SDK 与工具链 | CI 构建与灰度 | 版本分流 |
| `canIUse` / 版本判断 | 当前设备是否支持 | 运行时能力检测 | 使用旧路径 |
| 废弃 API | 替代方案 | 静态扫描与人工复核 | 记录迁移截止时间 |

```text
业务层
  └── CapabilityGate（版本 / 能力检测）
        ├── API 12：稳定基线实现
        ├── API 13/14：渐进增强
        └── API 15：新能力与观测
              │
              ▼
       兼容测试矩阵：低版本、新版本、权限关闭、模拟器、真机
```

#### ArkTS 示例
```typescript
interface FeatureFlags {
  liveView: boolean;
  newNavigationAnimation: boolean;
}

class VersionGate {
  // 把能力判断收口到门禁，界面只消费稳定结果
  private readonly apiLevel: number;

  constructor(apiLevel: number) {
    this.apiLevel = apiLevel;
  }

  flags(): FeatureFlags {
    return {
      liveView: this.apiLevel >= 13,
      newNavigationAnimation: this.apiLevel >= 14
    };
  }
}

function renderLiveView(gate: VersionGate): string {
  return gate.flags().liveView ? '启用增强实况窗路径' : '使用普通通知降级';
}
```

#### 踩坑与验证
- 不要只在最新模拟器测试；至少保留一个最低支持版本设备或镜像跑主流程。
- API 新增不等于所有设备都支持，版本判断与运行时能力检测要同时考虑。
- 迁移说明必须引用当前官方 Release Notes 与真实构建结果，不能凭经验号（例如 `API 15` 的占位能力）写死承诺。

#### 2026 鸿蒙版本演进：以 developer.huawei.com 最新 API 为准

- HarmonyOS 的学习基线不等于“记住某个 API 编号”。
- 教材前半部分覆盖 HarmonyOS NEXT 与 API 12–15 的 Stage 模型、ArkTS、ArkUI、ohpm 与 hvigor；2026 年继续出现了 **HarmonyOS 5/6 代际与后续 API Level** 的演进，具体版本名称、API 等级、DevEco Studio 配套、SDK 下载地址和废弃接口必须以 **developer.huawei.com 官方文档**为准，不应从二手博客抄一个补丁号或猜 API 编号。

- 新项目先确认目标设备与系统版本，再选匹配的 `compileSdkVersion`/API Level、DevEco Studio、hvigor、ohpm 和签名 Profile；ArkUI 状态管理、Stage 生命周期、权限模型、后台任务和包结构在不同版本可能新增或调整。
- 迁移时按“最小可运行工程 → 单页面回归 → 权限/通知/网络/存储 → 真机签名与上架”的顺序验证，不要一次性替换全部 API。 看到旧教程里的兼容安卓工程、旧状态管理或非官方 SDK 源时，应标为历史对照并切回官方文档；源码和依赖不要包含真实账号、签名口令或 AppSecret。
### 第 37 课 `【进阶精通】` 签名证书、Profile 与 AppGallery Connect（AGC）提审避坑全流程
**一句话：签名证书、Profile 与 AppGallery。**

#### 核心讲解
- 上架链路从应用身份、签名证书、Profile、App Pack、隐私清单/权限说明、测试账号到 AppGallery Connect（AGC）提审逐步闭环。
- `.p12` 是签名密钥载体，`.cer` 是证书，`.p7b` 是证书链，Profile 把证书、设备与能力绑定；团队要托管密钥、限制下载权限并安排离职交接，不能把私钥提交仓库。

提审前用发布构建验证安装、升级、崩溃、权限拒绝、隐私弹窗、账号注销和测试账号；应用图标、名称、隐私政策、权限理由与真实行为必须一致。站内 [《App 与 PC 软件上架》](../app-pc-store-publishing-course/App与PC软件上架发布全流程实战_GooglePlay_AppStore_华米OV_Win_macOS教程.html) 可对照多平台审核差异，但 HarmonyOS 的 Profile 与 AGC 字段仍以华为官方页面为准。

| 对象 / 阶段 | 作用 | 常见拒绝原因 | 自检动作 |
| :--- | :--- | :--- | :--- |
| `.p12` / `.cer` / `.p7b` | 签名身份与证书链 | 证书过期、设备不匹配 | 托管密钥并验证有效期 |
| Profile | 绑定设备与能力 | 设备 UDID、权限不一致 | 重新生成并真机安装 |
| App Pack | 发布包集合 | 模块缺包、版本不递增 | CI 产物校验 |
| AGC 提审 | 分发与审核 | 权限、隐私、测试账号失败 | 使用审核账号完整走查 |
| 权限 / 隐私 | 合规边界 | 启动即弹窗、SDK 提前初始化 | 延迟初始化与说明对应 |
| 灰度发布 | 降低风险 | 一次性全量、不可回滚 | 小比例灰度与监控 |

```text
签名密钥（.p12）
  ├── 证书（.cer）→ 证书链（.p7b）
  └── Profile（设备 / 能力 / 包名 / 证书）
            │
            ▼
发布构建 → App Pack → AppGallery Connect
                                 │
        ┌────────────────────────┼────────────────────────┐
        ▼                        ▼                        ▼
   隐私与权限自检            审核账号走查             灰度与崩溃监控
```

#### ArkTS 示例
```typescript
import { bundleManager } from '@kit.AbilityKit';

async function showBuildInfo(): Promise<string> {
  const info = await bundleManager.getBundleInfoForSelf(
    bundleManager.BundleFlag.GET_BUNDLE_INFO_WITH_APPLICATION
  );
  // 页面只显示版本和构建号，不展示签名密钥、设备秘密或完整路径。
  return `${info.versionName} (${info.versionCode})`;
}
```

#### 踩坑与验证
- 私钥、密码和 Profile 原件不能进 Git、日志或截图；交接要有托管与撤销流程。
- 审核账号必须能登录、有数据、能完成主流程，且不能依赖仅内网可访问的服务。
- 每次提交前从干净机器安装 App Pack，验证冷启动、权限拒绝、注销、深链与低网速。
### 第 38 课 `【进阶精通】` 架构复盘：大型鸿蒙商业 App 多模块分层模板
**一句话：架构复盘：大型鸿蒙商业 App 多模块分层模板。**

#### 核心讲解
- 大型项目不建议把所有页面、网络、数据库都塞进 `entry`。
- 可按“入口壳 + 业务 features + 公共 commons + 可选能力 adapters”拆分：`entry` 只做初始化与页面装配，`features/notes`、`features/editor` 各自维护页面和用例，`commons/model` 放稳定领域类型，`commons/network` 封装请求与拦截，`commons/storage` 封装 RdbStore/Preferences，`adapters` 包住系统能力。

依赖方向只能从外层指向内层，公共层不能引用具体 feature；跨 feature 通过明确接口或路由参数协作。架构不是目录游戏，要有构建约束、接口测试和代码评审规则，否则很快退化成多个“垃圾抽屉”。

| 层 | 职责 | 允许依赖 | 禁止依赖 |
| :--- | :--- | :--- | :--- |
| `entry` | Ability、窗口、装配 | features、commons | 业务 SQL、具体页面逻辑 |
| `features/*` | 页面、用例、状态 | commons/model、接口 | 其他 feature 的内部实现 |
| `commons/model` | 领域类型与纯逻辑 | 无或基础工具 | UI、网络、数据库 SDK |
| `commons/network` | 请求、拦截、错误映射 | model | 页面组件 |
| `commons/storage` | RdbStore、Preferences | model | 页面组件 |
| `adapters` | 系统 Picker、相机、推送 | 对外接口 | 全局可变单例 |

```text
          entry / pages / Ability
             │              │
      features/notes  features/editor
             │              │
             └──────┬───────┘
                    ▼
          commons/model（稳定契约）
              ▲              ▲
      commons/storage  commons/network
              ▲
          adapters（系统能力适配）
```

#### ArkTS 示例
```typescript
// commons/model/NoteRepository.ets：接口定义在稳定层，实现向外层注入。
export interface NoteRepository {
  list(): Promise<Note[]>;
  save(note: Note): Promise<void>;
}

// features/notes/NoteUseCase.ets：用例只依赖仓库接口，方便替换数据库和测试。
import { Note, NoteRepository } from '../../commons/model/NoteRepository';

export class LoadRecentNotes {
  private readonly repository: NoteRepository;

  constructor(repository: NoteRepository) {
    this.repository = repository;
  }

  async execute(minTime: number): Promise<Note[]> {
    const notes = await this.repository.list();
    return notes.filter((note: Note) => note.updatedAt >= minTime);
  }
}
```

#### 踩坑与验证
- 公共模块不要依赖具体业务，否则模块会变成“知道一切”的上帝对象。
- 每个模块的公开入口要小，内部文件通过目录约定和评审保护，避免随手跨层引用。
- 用构建时间、包体、循环依赖和单页替换成本验证架构；架构分数不能只看目录数量。
### 第 39 课 `【进阶精通】` 毕业通关实战：ArkTS + V2 状态 + Navigation + RdbStore + 断点 + 实况窗 / 卡片「多端个人知识笔记 App」
**一句话：毕业通关实战：ArkTS + V2 状态 + Navigation +。**

#### 核心讲解
- 毕业项目不追求功能数量，而是把关键边界连起来：`@ComponentV2` 与 `@ObservedV2/@Trace` 管笔记状态，`Navigation/NavDestination` 管首页、编辑、详情返回栈，`RdbStore` 保存结构化笔记，`Preferences` 保存主题，`Breakpoint` 在手机单栏和平板双栏间切换，卡片与实况窗展示“正在编辑/同步中”的轻量状态。

需求先写验收单：新增、编辑、删除、搜索、离线打开、杀进程恢复、权限拒绝降级、深色和大字号、折叠屏重排、卡片刷新与失败提示。每个功能都要有失败路径，不能只做“点一下成功”。

| 里程碑 | 交付物 | 验收证据 | 失败路径 |
| :--- | :--- | :--- | :--- |
| M1 模型与存储 | Note 模型、RdbStore 迁移 | 重启后数据还在 | 数据库升级失败保留旧库 |
| M2 状态与路由 | V2 页面、NavDestination | 编辑返回不丢草稿 | 重复点击不压栈 |
| M3 多端布局 | Breakpoint + GridCol | 手机/平板自动重排 | 折叠开合保留选中项 |
| M4 卡片与实况窗 | 卡片摘要、状态更新 | 状态与数据一致 | 权限/能力不足降级通知 |
| M5 质量与上架 | 测试、Trace、发布包 | 冷启动与崩溃达标 | 灰度可回退 |

```text
首页（Breakpoint 单栏/双栏）
  ├── V2 状态：选中笔记、加载、错误、草稿
  ├── Navigation：详情 / 编辑 / 搜索
  ├── RdbStore：分页查询与事务保存
  ├── Preferences：主题与上次位置
  └── 卡片 / 实况窗：只展示最小摘要
          │
          ▼
验收：离线可用、重启不丢、切后台恢复、失败可见、无明文日志
```

#### ArkTS 示例
```typescript
@ObservedV2
class NoteDraft {
  @Trace id: string = '';
  @Trace title: string = '';
  @Trace body: string = '';
  @Trace dirty: boolean = false;
}

@ComponentV2
struct EditorPage {
  // 只订阅草稿的字段变化，保存动作通过事件回传
  @Param draft: NoteDraft = new NoteDraft();
  @Event onSave: () => void = () => {};

  build() {
    Column({ space: 12 }) {
      TextInput({ placeholder: '标题', text: this.draft.title })
        .onChange((value: string) => {
          this.draft.title = value;
          this.draft.dirty = true;
        })
      TextArea({ placeholder: '正文', text: this.draft.body })
        .height(220)
        .onChange((value: string) => {
          this.draft.body = value;
          this.draft.dirty = true;
        })
      Button('保存草稿')
        .enabled(this.draft.dirty)
        .onClick(() => this.onSave())
    }.padding(16)
  }
}
```

#### 踩坑与验证
- 不要用卡片或实况窗承载完整正文；它们只展示最小状态，数据仍以主库为准。
- 网络同步失败不能把本地草稿覆盖掉；用 revision/updatedAt 和冲突提示避免静默丢数据。
- 最终验收覆盖：1,000 条笔记、断网、强杀进程、折叠屏开合、深色、大字号、权限拒绝和升级安装。
### 第 40 课 `【求职考证】` 鸿蒙高级工程师高频面试 12 连问
**一句话：鸿蒙高级工程师高频面试 12 连问。**

#### 核心讲解
- 高级面试不会只问“会不会用某个装饰器”，而是追着你解释数据竞争、生命周期、刷新范围、存储一致性、性能证据和上架合规。 回答采用“现象 → 机制 → 取舍 → 证据”四步：先给结论，再说明系统或语言层原因，最后补上如何验证、失败时怎么降级。
- 遇到不确定的 API 版本，直接说明需要核对当前 SDK Release Notes，比编造签名更专业。

下表的 12 个问题覆盖 ArkTS、ArkUI、Stage、状态、列表、并发、网络、持久化、性能、安全和分布式，建议每题准备一张图、一段代码和一次真实排查记录。

| 序号 | 面试问题 | 答题骨架 | 追问陷阱 |
| :--- | :--- | :--- | :--- |
| 1 | ArkTS 与 TypeScript 最大差异？ | 静态类型、禁动态属性、编译器优化 | 只说“语法更严格” |
| 2 | V1 与 V2 状态如何迁移？ | 数据归属、参数/事件、`@ObservedV2` | 全部机械替换装饰器 |
| 3 | UIAbility/WindowStage 生命周期？ | 创建、前台、后台、销毁与 `onNewWant` | 在 `onBackground` 不释放资源 |
| 4 | 为什么列表要用 LazyForEach？ | 节点复用、稳定 key、增量通知 | 用 index 当 key |
| 5 | CustomLayout 如何测量与放置？ | `onMeasureSize` 与 `onPlaceChildren` 分工 | 忽略父约束和 padding |
| 6 | TaskPool 与 Worker 如何选？ | 一次性任务 vs 长生命周期线程 | 把 UI 对象跨线程 |
| 7 | 如何设计网络错误状态机？ | 超时、重试、幂等、取消 | 把 500 当空数据 |
| 8 | RdbStore 如何保证一致性？ | 事务、迁移、参数绑定 | 外部字符串拼 SQL |
| 9 | 冷启动如何优化与验证？ | 分解时间线、证据、基线对比 | 只说“延迟初始化” |
| 10 | 权限与隐私红线？ | 最小必要、Picker、同意后 SDK、ACL | 启动即申请一切 |
| 11 | 分布式冲突如何处理？ | 版本/时间、合并、离线、撤销 | 假设永远在线 |
| 12 | 如何证明可上架？ | 发布构建、真机矩阵、灰度、回滚 | 只贴 Previewer 截图 |

```text
面试回答闭环
问题 → 结论 → 机制图 → 取舍 → 证据
                         ├── 日志 / Trace / Profiler
                         ├── 测试 / 真机矩阵
                         └── 失败降级与回滚
```

#### ArkTS 示例
```typescript
// 被追问“为什么这样拆分”时，用接口说明取舍，而不是只背名词。
interface Clock {
  now(): number;
}

interface DraftStore {
  save(id: string, content: string, updatedAt: number): Promise<void>;
}

class SaveDraft {
  constructor(
    private readonly store: DraftStore,
    private readonly clock: Clock
  ) {}

  async run(id: string, content: string): Promise<void> {
    await this.store.save(id, content, this.clock.now());
  }
}
```

#### 踩坑与验证
- 准备一个真实失败案例：讲清楚现象、如何定位、修复了什么、如何证明没有回归。
- 不要背版本号当作能力证据；说清楚当前项目支持版本、检测方式和降级路径。
- 面试前把 12 题各录一遍 90 秒回答，检查是否包含取舍与验证，而不是只列 API 名。
#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：在自有 HarmonyOS 设备或模拟器做一个离线收藏页，重启后恢复计数，并给出 1000 条收藏走 RDB 查询的工程骨架。

**Lv1｜零基础最小版（DevEco Studio 5.x、HarmonyOS NEXT API 12+；本机无鸿蒙 SDK，未实机编译）**

1. **建目录与最低版本**：先用 DevEco Studio 新建 Empty Ability 工程，Bundle 名设为 `com.example.offlinefav`，确认 `compileSdkVersion >= 12`。在工程根目录执行：
   - Windows PowerShell：`New-Item -ItemType Directory -Force entry\src\main\ets\pages`
   - macOS/Linux：`mkdir -p entry/src/main/ets/pages`
2. **写入完整代码**：覆盖 `entry/src/main/ets/pages/Index.ets`：

```arkts
import { preferences } from '@kit.ArkData';
import { common } from '@kit.AbilityKit';

@Entry
@Component
struct Index {
  @State count: number = 0;

  // Preferences 只存轻量偏好，页面显示前先读回上次值。
  private async openStore(): Promise<preferences.Preferences> {
    const ctx = this.getUIContext().getHostContext() as common.UIAbilityContext;
    return preferences.getPreferences(ctx, { name: 'fav_prefs' });
  }

  async aboutToAppear(): Promise<void> {
    const store = await this.openStore();
    this.count = Number(await store.get('fav_count', 0));
  }

  // 先更新 UI，再落盘并 flush，避免重启后丢最后一次点击。
  private async save(next: number): Promise<void> {
    this.count = next;
    const store = await this.openStore();
    await store.put('fav_count', next);
    await store.flush();
  }

  build() {
    Column({ space: 16 }) {
      Text(`离线收藏：${this.count}`)
        .fontSize(28)
      Button('收藏 +1')
        .onClick(() => { this.save(this.count + 1); })
      Button('清空')
        .onClick(() => { this.save(0); })
    }
    .width('100%')
    .padding(24)
  }
}
```

3. **运行命令与预期输出**：连接已授权真机或启动本地模拟器后执行：
`hvigorw assembleHap --mode module -p product=default -p buildMode=debug`
`hdc install -r entry/build/default/outputs/default/entry-default-signed.hap`
`hdc shell aa start -a EntryAbility -b com.example.offlinefav`
预期终端最后出现 `BUILD SUCCESSFUL`、`install bundle successfully`、`start ability successfully`；页面显示 `离线收藏：0`，点两次 `收藏 +1` 后显示 `离线收藏：2`，杀进程重开仍为 `2`。
4. **真实报错与修法**：若出现 `Cannot find module '@kit.ArkData' or its corresponding type declarations.`，原因是 API 版本过低或复制了旧 FA 工程；修法是一行把工程的 `compileSdkVersion` 升到 API 12+ 并保留 `import { preferences } from '@kit.ArkData';`。

**Lv2｜进阶升级（收藏列表迁 RDB + 参数化 upsert）**

目录树（≤72 列）：
```text
offline-fav/
├── AppScope/app.json5
├── entry/src/main/ets/
│   ├── pages/Index.ets
│   ├── features/favorites/{repo,viewmodel,pages}/
│   └── commons/storage/FavRdb.ets
├── entry/src/main/module.json5
└── oh-package.json5
```

把结构化列表从 Preferences 拆到 RDB，以下是 `FavRdb.ets` 的 32 行关键增量：
```arkts
import { relationalStore } from '@kit.ArkData';

export class FavRdb {
  constructor(private readonly store: relationalStore.RdbStore) {}

  // 以主键 id 做幂等 upsert，网络重试不会插入重复收藏。
  async upsert(id: string, title: string): Promise<void> {
    await this.store.executeSql(
      'INSERT INTO favorite(id, title, updated_at) VALUES (?, ?, ?) ' +
      'ON CONFLICT(id) DO UPDATE SET title=excluded.title, updated_at=excluded.updated_at',
      [id, title, Date.now()]
    );
  }

  // LIMIT 使用参数绑定，并把上限夹在 1..200，避免一次拉爆页面。
  async latest(limit: number): Promise<Array<string>> {
    const safeLimit = Math.max(1, Math.min(limit, 200));
    const rs = await this.store.querySql(
      'SELECT title FROM favorite ORDER BY updated_at DESC LIMIT ?',
      [safeLimit]
    );
    const rows: Array<string> = [];
    try {
      while (rs.goToNextRow()) {
        rows.push(rs.getString(rs.getColumnIndex('title')));
      }
    } finally {
      rs.close();
    }
    return rows;
  }
}
```
增量验证：在授权设备写入 1000 条后重开应用，`latest(200)` 返回 200 行且首屏渲染小于 200ms；该指标需真机复测，本机未编译执行。

**Lv3｜准上线加固**
- **密钥与配置**：签名证书、口令和 AppSecret 只放本机 `local.properties`/CI Secret，仓库提交 `.env.example` 与签名配置模板，源码零密钥。
- **日志与追踪**：HiLog 输出结构化 `traceId/event/durationMs`，收藏标题与设备标识脱敏；启动自检 RDB 可打开、表与索引存在并记录 `health=ok`。
- **稳定性**：网络请求设 3 秒超时；RDB 主键幂等、页面销毁后取消回写；Preferences 写完必须 `flush`，迁移失败保留旧表并回滚版本号。
- **安全与权限**：只申请收藏所需最小权限，用户拒绝通知权限仍可离线使用；接口仅走 HTTPS/TLS，只在自有设备或模拟器装包，不写入真实用户隐私。
- **CI 与回滚**：CI 执行 `hvigorw clean assembleHap`、签名校验和依赖许可证扫描；保留上一版 HAP 与数据库版本号，异常时先回退应用再执行迁移回滚。
- **可测验收**：杀进程重开收藏恢复率 100%；指定授权真机 1000 条 RDB 首屏小于 200ms，通知拒绝路径 3/3 不崩溃。
- **简历句**：用 ArkTS 完成离线收藏与设置页，恢复率 100%，1000 条 RDB 首屏小于 200ms，权限拒绝路径 3/3 通过。

## 附录

### 附录 A ArkTS 严格模式、ArkUI V1→V2 与 HAP/HSP/HAR 一页速查表

#### A1 ArkTS 严格模式速查

| 规则 | 禁止 / 限制 | 正确替代 |
| :--- | :--- | :--- |
| `arkts-no-any-unknown` | 滥用 any / unknown | 明确 interface、class、联合类型 |
| `arkts-no-obj-literals` | 临时对象当类型 | 先声明类型再创建实例 |
| `arkts-no-destruct` | 解构赋值限制 | 显式逐字段读取 |
| 动态属性 | 给对象临时加字段 | `Map` 或固定字段类 |
| 循环遍历 | `for..in` 枚举对象 | `for..of`、数组、`Map.entries()` |
| 初始化 | 成员可能未赋值 | 构造函数初始化或明确可选 |

#### A2 V1 → V2 迁移速查

| 场景 | V1 | V2 |
| :--- | :--- | :--- |
| 局部状态 | `@State` | `@Local` |
| 单向参数 | `@Prop` | `@Param` |
| 首帧只读参数 | 无直接等价 | `@Param @Once` |
| 父回调 | 回调属性 | `@Event` |
| 跨层共享 | `@Provide/@Consume` | `@Provider/@Consumer` |
| 深层对象 | `@Observed/@ObjectLink` | `@ObservedV2/@Trace` |
| 派生值 | 方法/手动缓存 | `@Computed` |
| 变化监听 | `@Watch` | `@Monitor` |

#### A3 HAP / HSP / HAR / App Pack 速查

| 名称 | 典型用途 | 运行期 | 注意事项 |
| :--- | :--- | :--- | :--- |
| HAP | 入口与独立业务模块 | 安装后运行 | 控制入口职责与包体 |
| HSP | 多模块共享动态包 | 运行时加载 | 版本匹配与发布一致性 |
| HAR | 公共模型、工具、UI 库 | 编译期引用 | 避免依赖反向和循环 |
| App Pack | 分发集合 | 上架产物 | 包名、版本、签名与模块齐全 |

### 附录 C 4 个完整实验手册与常见报错排障表

#### C1 实验一：状态刷新——V1 引用与 V2 属性追踪

- 目标：构造一个父组件、一个嵌套对象和一个只改深层字段的按钮，对比 V1 需要 `@Observed/@ObjectLink`、V2 使用 `@ObservedV2/@Trace` 的刷新差异。
- 验收点：只改变 `profile.settings.dark` 时，依赖该字段的文本更新，其他卡片不重建；返回页面、旋转屏幕和杀进程后状态归属仍然清晰。 实验记录要包括节点数量、刷新日志与复现步骤，不能只看“肉眼好像变了”。

```typescript
@ObservedV2
class ProfileSettings {
  @Trace dark: boolean = false;
}

@ComponentV2
struct ThemeBadge {
  @Param settings: ProfileSettings = new ProfileSettings();

  build() {
    Text(this.settings.dark ? '深色' : '浅色')
      .onClick(() => {
        this.settings.dark = !this.settings.dark;
      })
  }
}
```


#### C2 实验二：LazyForEach——1,000 条数据的稳定 key 与增量刷新

- 目标：用 `IDataSource` 管理 1,000 条数据，执行首屏渲染、滚动、删除第 1 条、追加一条和重排；观察列表项输入框内容、内存与帧时间。 验收点：删除后身份不串行、只触发受影响监听、滚动过程中不创建全部节点。
- 失败时检查 `key` 是否使用 id、listener 是否注册/注销、`cachedCount` 是否过大，以及有没有在 build 中做排序。

```typescript
interface RowModel { id: string; title: string; }

class RowSource implements IDataSource {
  private rows: RowModel[] = [];
  totalCount(): number { return this.rows.length; }
  getData(index: number): RowModel { return this.rows[index]; }
  registerDataChangeListener(listener: DataChangeListener): void {}
  unregisterDataChangeListener(listener: DataChangeListener): void {}
}
```


#### C3 实验三：Navigation——深链、重复点击与返回栈

- 目标：建立 `NavPathStack`，从首页进入详情、编辑和确认页；测试连续点击、系统返回、深链直达、登录失效清栈与保存后 `popToName`。 验收点：任何时候返回栈唯一且首页可达，参数经过类型校验，目的页找不到时有错误页。
- 排障时记录每次 push/pop 的 name、参数和栈长度，检查是否在点击事件里重复创建 stack。

```typescript
class RouteGuard {
  canEnter(name: string, loggedIn: boolean): boolean {
    if (name === 'edit' || name === 'confirm') return loggedIn;
    return name === 'home' || name === 'detail' || name === 'login';
  }
}
```


#### C4 实验四：RdbStore + TaskPool——保存、事务与并发计算

目标：用 RdbStore 创建笔记表并事务保存，把摘要计算放进 TaskPool，完成后回主线程刷新列表；模拟磁盘满、数据库升级、任务取消和页面退出。验收点：主线程不被重计算阻塞，页面销毁后不更新 UI，数据库失败能回滚，杀进程重启后数据仍在。

```typescript
@Concurrent
function countWords(text: string): number {
  return text.trim().length === 0 ? 0 : text.trim().split(/\s+/).length;
}

async function previewWords(text: string): Promise<number> {
  const task = new taskpool.Task(countWords, text);
  return Number(await taskpool.execute(task));
}
```


#### C5 常见报错排障表

| 报错 / 现象 | 优先检查 | 常见修复 |
| :--- | :--- | :--- |
| `arkts-no-any-unknown` | 输入是否被标成 any | 定义接口/类或联合类型 |
| `arkts-no-destruct` | 是否使用解构 | 显式逐字段访问 |
| 页面不刷新 | 状态归属与装饰器 | V1 对象用 Observed，V2 加 Trace |
| 列表错位 | key 与数据源通知 | 用业务 id、只通知变化范围 |
| 路由空白 | destination 名称/参数 | 注册页面并校验参数 |
| 构建找不到模块 | ohpm 依赖/路径 | 检查 oh-package 锁文件与依赖方向 |
| 真机安装失败 | 签名、Profile、设备 | 重建签名并核对设备与有效期 |
| 权限申请失败 | 清单、ACL、用户拒绝 | 声明理由、最小权限、降级路径 |

### 附录 D ArkTS 与 Flutter 常用组件对照（已自原合集课并入）

| 功能 | HarmonyOS ArkUI | Flutter |
| :--- | :--- | :--- |
| 竖向 / 横向布局 | `Column` / `Row` | `Column` / `Row` |
| 层叠布局 | `Stack` | `Stack` |
| 懒加载列表 | `List` + `LazyForEach` | `ListView.builder` |
| 按钮 / 文本 | `Button` / `Text` | `ElevatedButton` / `Text` |
| 输入框 | `TextInput` | `TextField` |
| 路由导航 | `Navigation` + `NavPathStack` | `Navigator` / `go_router` |
| 状态管理 | V1/V2 装饰器与可观察模型 | `setState` / Provider / Riverpod |

> 深入学习 Flutter 与 Dart 3 请前往独立姊妹课 [《Flutter 与 Dart 3 跨平台应用开发实战教程》](../flutter-dart-course/Flutter与Dart3跨平台应用开发实战教程.html)。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

1. 新项目先画“模块依赖 + 状态归属 + 数据流”三张图，再写页面；ArkTS 不允许的 `any`、动态字段和对象展开，一律用显式接口与类替代。
2. 状态管理先从 V2 选型：局部 `@Local`、参数 `@Param`、事件 `@Event`、深层对象 `@ObservedV2/@Trace`；V1 只在维护历史模块时渐进迁移。
3. 选图、选文件优先系统 Picker，网络、相机、存储、推送都按“权限最小化 + 隐私同意后初始化 + 失败降级”设计。

### 二、新人最常「交学费」常见问题与排查顺序

- 常见问题：把 1,000 条数据塞进 `ForEach`，首屏卡死；把 `@State` 嵌套对象直接改深层字段，界面不刷新；把相机、定位和第三方 SDK 放在启动阶段，导致耗电与审核退回。
- 排查顺序：① 用 Inspector 和 Profiler 定位首屏与刷新问题；② 列表改用 `LazyForEach`/`Repeat` 与稳定 key；③ 按状态归属切换 V2 装饰器；④ 延迟 SDK、权限按用户动作申请并补齐降级页。

### 三、随身工具箱与老手组合口诀

- DevEco Studio：Previewer、Emulator、ArkUI Inspector、Profiler、签名向导。
- ohpm 与 hvigor：依赖锁定、构建任务、多模块打包与 CI 复现。
- HiLog / HiTrace / HiAppEvent：日志、时间线和线上事件分开使用。
- `ohosTest` + Hypium：单元、数据源和关键 UI 流程的离线自动化验证。

> **组合用法口诀**：显式类型建模 → `GridRow/GridCol` 立骨架 → V2 管状态 → `Navigation` 管路由 → `LazyForEach` 保列表 → Profiler 找证据 → 权限隐私先过关 → 发布灰度再放量。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`WebSocket`** | WebSocket | 一次握手后双方随时互相发消息的双向长连接 |
| **`NDK`** | Native Development Kit | 在 Android 里编译 C/C++ 原生库的工具包 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`PCM`** | Pulse Code Modulation | 未压缩原始数字音频（最保真但体积大） |
| **`APK`** | Android Package | Android 应用安装包（`.apk`） |
| **`URI`** | Uniform Resource Identifier | 统一资源标识符（URL 是最常见的一种） |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`P95`** | 95th Percentile Latency | 95% 的请求都比它快，比平均值更能暴露卡顿 |
| **`LRU`** | Least Recently Used | 最近最少使用缓存淘汰策略 |
| **`JNI`** | Java Native Interface | 让 Java/Kotlin 与 C/C++ 原生库互相调用的桥梁 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`HTTPS`** | HTTP Secure | 加了 TLS 锁的加密网页协议，防窃听防篡改 |


### 精通级毕业验收项目与交付标准（HarmonyOS 鸿蒙 ArkTS 零基础到原生应用实战（40 课 + 4 附录））

- **综合实战任务**：交付一个含列表/详情/离线缓存/权限降级与错误重试的最小可用移动端功能模块。核心检验术语：`API`、`SDK`、`WebSocket`、`NDK`。
- **安全与边界红线**：遵循各平台商店审核、隐私弹窗与敏感数据加密要求。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 在真机或模拟器验证前后台切换、旋转/弱网、权限被拒不崩溃 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只在模拟器 Wi-Fi 下测一遍，真机弱网或拒绝权限就闪退 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |

## 专题精修：HarmonyOS / ArkTS的关键判据与可复现验收

### 现行基线

- HarmonyOS NEXT/API 12+ 以纯 Stage 模型 + ArkTS/ArkUI 为主线，FA 模型只作历史背景。DevEco Studio 只从华为开发者官网 https://developer.huawei.com/consumer/cn/deveco-studio/ 获取，不采用 hmxt.org 或第三方镜像。

### 版本与高风险纠偏

- DevEco Studio 下载地址只能是华为开发者官网 `developer.huawei.com`，严禁写 hmxt.org 等非官方站点。
- HarmonyOS NEXT 新项目使用纯 Stage 模型；FA 只用于老项目背景，不与 Stage 生命周期混讲。
- ArkUI 状态变更必须走 @State/@Prop/@Link/@Provide/@Consume 或状态管理 v2 的对应装饰器，不要直接改未观测对象。
- 应用密钥、账号标识与用户数据不要写进 ArkTS 源码；网络请求使用官方 HTTP/WebSocket 能力并加强证书与权限边界。

### 易混概念对照

| 易混概念 A | 易混概念 B | 核心区别 | 实战取舍 |
| :--- | :--- | :--- | :--- |
| Stage | FA | Stage 是 HarmonyOS NEXT 当前应用模型 | FA 是历史模型，不应把两者生命周期混用。 |
| Preferences | RDB | Preferences 适合少量配置键值 | RDB 适合结构化查询、事务和关系数据。 |
| @State | 普通对象字段 | 被装饰的状态才能触发 UI 依赖更新 | 普通字段变化不保证重渲染。 |
| ArkTS | TypeScript | ArkTS 在 TypeScript 基础上增加 HarmonyOS 约束和类型能力 | 浏览器/Node 的任意动态写法不能直接照搬。 |
| HAP | 第三方安装包 | HAP 必须按官方签名和发布流程构建 | 不从非官网下载工具或安装来路不明的包。 |

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| ArkTS | Ark TypeScript | HarmonyOS 应用开发语言 |
| ArkUI | Ark User Interface | 声明式 UI 框架 |
| Stage | Stage Model | HarmonyOS NEXT 应用模型 |
| UIAbility | UI Ability | 承载用户界面的 Ability 组件 |
| Preferences | Preferences | 轻量键值持久化 |
| RDB | RelationalStore Database | 本地关系型数据库 |

### 最小验证命令

```bash
DevEco Studio → Create Project → Stage
# 预期：生成 Stage 模型 ArkTS 工程
hvigorw --version
# 预期：输出当前工程 Hvigor 版本
hvigorw assembleHap
# 预期：编译成功并生成 .hap（命令以工程 wrapper/文档为准）
DevEco Previewer/模拟器/自有设备运行
# 预期：页面可交互，日志无未捕获异常
```

### 操作顺序与通过证据

1. **安装官方 DevEco Studio**：从 `developer.huawei.com` 官网下载对应系统版本，完成 SDK/Node 环境初始化。 通过证据：DevEco 启动无 SDK 缺失提示，API 版本与工程匹配。
2. **创建 Stage 工程**：选择 ArkTS Stage 模板，打开 EntryAbility 与 Index.ets，确认 @Entry/@Component 结构。 通过证据：Previewer 显示初始页面，工程能 Sync/Build。
3. **连接状态、网络与持久化**：用 Mock 数据跑通 ArkUI 状态；再接 HTTP 和 Preferences/RDB，失败路径清晰提示。 通过证据：点击按钮状态更新，重启后设置仍在，网络错误不崩溃。
4. **构建与真机验证**：用工程 wrapper 执行 `hvigorw assembleHap`，在自有设备/模拟器安装并核对权限弹窗。 通过证据：生成 HAP，页面生命周期、通知与权限行为符合预期。

### 工具链选择

| 工具链 | 验证动作 | 通过证据 |
| :--- | :--- | :--- |
| DevEco Studio | Help/About 与 SDK Manager | 版本来自 developer.huawei.com，SDK/API 匹配 |
| Hvigor Wrapper | `hvigorw --version` | 工程版本与 DevEco 兼容 |
| Previewer | Previewer 启动 @Preview | 无需真机即可检查 ArkUI 状态变化 |
| 签名工具 | DevEco 自动签名或官方签名配置 | 自有设备安装成功，证书不入库 |

### 结构、内存与执行链图解

#### Stage 应用启动链路

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Stage 应用启动链路                                                             │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] EntryAbility onCreate                                                   │
│                                       ▼                                        │
│ [处理] onWindowStageCreate 加载页面                                            │
│                                       ▼                                        │
│ [处理] ArkUI 根组件构建                                                        │
│                                       ▼                                        │
│ [输出] onForeground/onBackground 切换                                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### ArkUI 声明式构建

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ ArkUI 声明式构建                                                               │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] build() 描述 UI                                                         │
│                                       ▼                                        │
│ [处理] 组件树创建                                                              │
│                                       ▼                                        │
│ [处理] 状态变量被读取并建立依赖                                                │
│                                       ▼                                        │
│ [输出] 状态变化触发最小重渲染                                                  │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 状态驱动渲染

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 状态驱动渲染                                                                   │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 事件修改 @State/状态模型                                                │
│                                       ▼                                        │
│ [处理] 依赖该状态的组件失效                                                    │
│                                       ▼                                        │
│ [处理] ArkUI 重新计算差异                                                      │
│                                       ▼                                        │
│ [输出] 界面更新并保留可复用组件                                                │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Preferences 轻量存取

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Preferences 轻量存取                                                           │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] getPreferences 打开命名空间                                             │
│                                       ▼                                        │
│ [处理] put/get 字符串或基础值                                                  │
│                                       ▼                                        │
│ [处理] flush 持久化                                                            │
│                                       ▼                                        │
│ [输出] 启动恢复 UI 设置                                                        │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### RDB 关系数据

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ RDB 关系数据                                                                   │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] getRdbStore 打开数据库                                                  │
│                                       ▼                                        │
│ [处理] 执行建表/版本迁移                                                       │
│                                       ▼                                        │
│ [处理] 参数化 insert/query/update                                              │
│                                       ▼                                        │
│ [输出] 事务与资源释放                                                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### HTTP/WebSocket 网络

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ HTTP/WebSocket 网络                                                            │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] UI 发起异步请求                                                         │
│                                       ▼                                        │
│ [处理] HTTP/WebSocket 连接池与鉴权                                             │
│                                       ▼                                        │
│ [处理] 解析响应并校验业务状态                                                  │
│                                       ▼                                        │
│ [输出] 取消/超时后更新 UI                                                      │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 通知链路

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 通知链路                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 用户授权通知权限                                                        │
│                                       ▼                                        │
│ [处理] 构造 NotificationRequest                                                │
│                                       ▼                                        │
│ [处理] publish 投递通知                                                        │
│                                       ▼                                        │
│ [输出] 点击回调跳转并清理生命周期                                              │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 签名与 HAP 发布

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 签名与 HAP 发布                                                                │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] DevEco 配置应用签名                                                     │
│                                       ▼                                        │
│ [处理] Hvigor 编译与打包 HAP                                                   │
│                                       ▼                                        │
│ [处理] 真机安装验证权限与能力                                                  │
│                                       ▼                                        │
│ [输出] AppGallery Connect 合规提交                                             │
└────────────────────────────────────────────────────────────────────────────────┘
```

### 可运行案例：Stage + ArkUI 状态 + Preferences

```text
@Entry
@Component
struct Index {
  @State count: number = 0

  build() {
    Column({ space: 12 }) {
      Text(`count = ${this.count}`)
        .fontSize(24)
      Button('加 1')
        .onClick(() => { this.count += 1 })
    }
    .width('100%')
    .padding(24)
  }
}
```

**预期结果**：Previewer/模拟器显示 count = 0；每次点击按钮文本递增。将 count 接入 Preferences 后，重启应用可恢复上次值；网络/RDB 示例应使用 Mock 或测试数据并处理错误。

### 真实报错与修复

- **Cannot find module '@ohos...' 或 API 不存在**：核对工程 API 版本、HarmonyOS NEXT SDK 与 import；不要照抄旧 API 9/FA 示例。
- **Property change does not trigger UI update**：确认状态变量用了正确装饰器且对象层级的可观察性符合当前状态管理版本；不要直接改未观测嵌套字段。
- **permission denied for notification / network**：核对 module.json5 权限声明与运行时用户授权，最小权限申请并解释用途。
- **RdbStore SQL execution failed**：先核对表结构/版本迁移与参数化 SQL，再检查数据库关闭、事务和设备存储；不要拼接用户输入。

### 老工程师的边界提醒

- 把 ArkUI 看成“状态 → build 依赖 → 局部重渲染”，不要用命令式 DOM 思维频繁手动改控件属性。
- Preferences 只存轻量设置；用户列表、消息和查询条件放 RDB 并做版本迁移。
- 网络与 RDB 都放异步任务/数据层，UI 只渲染状态和错误；不要在主线程阻塞。
- DevEco 下载、SDK 与签名资料只走华为官方渠道；非官网链接和来源不明的自动化工具全部视为供应链风险。

> [!WARNING]
> **安全与合规边界**：只从华为官网安装 DevEco Studio 和 SDK；不填真实账号密码、AppSecret、签名口令到教程源码。通知、位置、网络等权限遵循最小必要并尊重用户拒绝；不得发布未充分测试的签名包。
