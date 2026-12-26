# Flutter 与 Dart 3 跨平台应用开发实战（22 课 + 2 附录）

> **官方下载与权威文档直链**（适配基线：`Flutter 3.x · Dart 3.x` · 核验 `2026-12`）：[Flutter 官网](https://flutter.dev/) · [Flutter 官方文档](https://docs.flutter.dev/) · [Dart 官网](https://dart.dev/) · [pub.dev 包仓库](https://pub.dev/)
> *平台诚实提醒：Flutter 可在 Win/macOS/Linux 开发调试 Android、Web 与对应桌面端；**但编译签名上架 iOS App 仍必须使用 macOS + Xcode 环境！***

> **课程拆分说明**：已与 [《HarmonyOS NEXT (ArkTS)》](../harmonyos-flutter-course/跨平台移动开发_HarmonyOS_ArkTS与Flutter教程.html) 彻底拆分独立！建议先懂任一现代语言基础（如 [《Kotlin》](../kotlin-zero-to-job/Kotlin_零基础到精通与跨平台实战教程.html) 或 [《TypeScript》](../typescript-language-course/TypeScript零基础到类型体操与工程实战教程.html)）。

## 阶段一：环境与 Dart 3 语言精要（第 1–6 课）
### 第 1 课 `【核心必学】` Flutter 为什么能一套代码画出高一致性多端 UI？
自带渲染引擎（Impeller/Skia）直接逐像素绘制，不依赖老式 OEM 控件桥接！
### 第 2 课 `【核心必学】` 三端安装与 **`flutter doctor` 逐项体检**
### 第 3 课 `【核心必学】` Dart 3 基础：空安全（`? / ?? / !`）、`final` vs `const`
### 第 4 课 `【核心必学】` Dart 3 新特性：Records、模式匹配与 `sealed class`
### 第 5 课 `【核心必学】` 集合、命名参数与扩展方法
### 第 6 课 `【核心必学】` 异步：`Future / async / await`、`Stream` 与 `Isolate`
Dart 单线程事件循环，**纯重计算（如大图压缩/解析 50MB JSON）请丢进 `Isolate.run()` 防卡顿掉帧！**

## 阶段二：Widget 树、布局铁律与路由状态（第 7–15 课）
### 第 7 课 `【核心必学】` `StatelessWidget` vs `StatefulWidget` 与三棵树
`Widget`（轻量配置）→ `Element`（生命周期与 Diff）→ `RenderObject`（真正布局绘制）——**多加 `const` 节省大量重建开销！**
### 第 8 课 `【核心必学】` **Flutter 布局第一铁律**
**“Constraints go down. Sizes go up. Parent sets position.”**（约束向下传递，尺寸向上回报，父级决定摆放位置！）。
### 第 9 课 `【核心必学】` `Row / Column / Stack / Expanded / Flexible` 与防黄黑溢出
### 第 10 课 `【核心必学】` 高性能长列表：`ListView.builder` 与 `Sliver`
### 第 11 课 `【核心必学】` 表单校验、键盘遮挡与 `SafeArea` 全面屏适配
### 第 12 课 `【核心必学】` `ThemeData`、Material 3 与暗黑模式一键切换
### 第 13 课 `【核心必学】` 路由导航 **`go_router`** 与深链 Deep Link
### 第 14 课 `【核心必学】` 状态管理选型：`Provider` vs **`Riverpod`** vs `Bloc`
### 第 15 课 `【核心必学】` 网络请求（`dio`）、拦截器、JSON 序列化与本地持久化

<details>
<summary>自测：为什么在 Column 里面直接塞一个 ListView 时，Flutter 会立刻报 "Vertical viewport was given unbounded height" 红屏？</summary>
Column 给子组件传递的是无限高度约束，而 ListView 也想无限撑高产生冲突。只需用 Expanded 包住 ListView 给它明确剩余高度约束即可！
</details>

## 阶段三：原生交互、测试优化与上架（第 16–22 课）
### 第 16 课 `【进阶精通】` 与 Android/iOS 原生通信（`MethodChannel` / `Pigeon`）
### 第 17 课 `【核心必学】` 常用生态插件避坑（先看维护时间、平台支持与评分！）
### 第 18 课 `【核心必学】` DevTools 性能剖析（帧率 60/120fps 与内存排查）
### 第 19 课 `【核心必学】` 单元、Widget 与集成测试
### 第 20 课 `【核心必学】` 签名打包（Android `.aab` / iOS `.ipa`）与私钥备份红线
### 第 21 课 `【求职考证】` Flutter 面试高频 5 问
三棵树、布局约束口诀、`const` 与 `Key` 作用、Isolate 并发、`MethodChannel`。
### 第 22 课 `【通关实战】` 独立完成双主题待办 App（`go_router + Riverpod + 本地存储`）

<details>
<summary>自测：在 ListView 中动态增删或重排带输入框/状态的子项时，为什么常常需要给子项加 Key？</summary>
没有 Key 时 Element 仅按位置索引复用旧 State，增删排序会导致状态错位串行；给稳定业务 ID 套上 ValueKey 可精准绑定对应组件状态。
</details>

## 附录
### 附录 A 常见缩写与命令
- `flutter doctor` 环境体检 · `flutter pub get` 拉依赖 · `flutter build apk/appbundle` 打包 · `flutter analyze` 静态检查。

### 附录 B 5 大新手翻车
1. `Row/Column` 溢出出现黄黑斑马线（忘加 `Expanded`/`Flexible`）。
2. `Column` 套 `ListView` 未限高度。
3. 动态列表漏加 `ValueKey` 导致状态串位。
4. 把重计算放 UI 主 Isolate 掉帧。
5. 丢失发布签名密钥文件无法更新老 App。

## 附录 C：可直接运行的核心代码模板（Dart 3 + Flutter）

### 1. Dart 3 空安全、`sealed class` 与模式匹配（防漏写分支！）
```dart
sealed class LoadState {}
final class Loading extends LoadState {}
final class Loaded extends LoadState { final List<String> items; Loaded(this.items); }
final class Failed extends LoadState { final String msg; Failed(this.msg); }

String renderState(LoadState s) => switch (s) {
  Loading() => '加载中…',
  Loaded(:final items) => '共 ${items.length} 条',
  Failed(:final msg) => '失败：$msg',
};
```

### 2. Flutter 最小异步列表页面（`FutureBuilder` + 状态安全）
```dart
import 'package:flutter/material.dart';

class TodoPage extends StatefulWidget {
  const TodoPage({super.key});
  @override
  State<TodoPage> createState() => _TodoPageState();
}

class _TodoPageState extends State<TodoPage> {
  late final Future<List<String>> _future = _load();
  Future<List<String>> _load() async {
    await Future<void>.delayed(const Duration(milliseconds: 300));
    return ['检查 flutter doctor', '学会 ListView.builder', '配置 Dio 超时与拦截器'];
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('Flutter 最小异步示例')),
    body: FutureBuilder<List<String>>(
      future: _future,
      builder: (ctx, snap) {
        if (snap.connectionState != ConnectionState.done) {
          return const Center(child: CircularProgressIndicator());
        }
        if (snap.hasError) return Center(child: Text('出错：${snap.error}'));
        final items = snap.data ?? const [];
        return ListView.builder(
          itemCount: items.length,
          itemBuilder: (_, i) => ListTile(leading: Text('${i + 1}'), title: Text(items[i])),
        );
      },
    ),
  );
}
```
> **⚠️ 新手高频坑**：把 `_load()` 直接写进 `FutureBuilder(future: _load())` 里！每次 `setState` 都会重新发一次网络请求！必须在 `initState` 或 `late final` 字段里缓存 Future。

### 3. 上线前 `flutter doctor` 与构建命令速查
```bash
flutter doctor -v                     # 逐项体检 Android SDK / Xcode / Chrome
flutter test                          # 运行单元测试与 Widget 测试
flutter build apk --release           # 打包 Android APK（正式上架用 appbundle）
flutter build appbundle --release     # Google Play 标准 AAB 包
```

<details>
<summary>自测：为什么在 Flutter 里长列表（例如 1000 条商品）要用 ListView.builder 而不是 Column + map()？</summary>
Column 会一次性实例化并布局全部 1000 个 Widget，极易卡顿掉帧甚至内存飙升；ListView.builder 采用懒加载复用机制，只构建当前屏幕可见区及附近少量 Item，滑动始终保持高帧率。
</details>

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 长列表绝别用 `Column + map()`，一律上 **`ListView.builder`**；`FutureBuilder` 里的异步请求**务必缓存在 `initState` 或 `late final`**，别写在 `build()` 里导致每次刷新重发 API！
2. 想把 UI 做到丝滑 60/120fps：能加 `const` 的 Widget 全加上 `const`、拆小 `StatefulWidget` 缩小 `setState()` 重建范围，别动不动 `setState` 刷新整页！
3. Windows/Linux 能写 Flutter Android/Web，但**打包签名上架 iOS 必须 macOS + Xcode**；Android 签名 `.jks` 与 `key.properties` **绝不提交 Git 且异地双备份**（丢了再也无法更新老 App！）。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：`setState` 写在顶层导致整棵树无脑重绘掉帧、`BuildContext` 在 `await` 异步之后直接拿去弹窗报错、忘记 `dispose` `TextEditingController`/`AnimationController`。救火顺序：① 加上 `if (!context.mounted) return;`；② 打开 Flutter DevTools 的 Repaint Rainbow 与 Rebuild Stats；③ 把大 `build()` 拆成小 `const` StatelessWidget。

### 三、随身工具箱与老手组合口诀
- Flutter DevTools（Widget Rebuild 闪烁追踪、帧渲染与内存分析）
- flutter doctor -v（装环境报错第一眼看它）
- Riverpod / Dio / freezed（现代 Flutter 工程三件套）

> **组合用法口诀**：静态分析开 `flutter_lints` → 帧率必用 `--profile` 真机模式测（别拿 Debug 模式判卡顿！）→ 列表长滚统一 `ListView.builder`。

### 四、「一招验真」带徒弟自检
- **通关动作**：在 Profile 模式下打开 Performance 面板滚动你的列表页，截图/记录是否稳住 60/120fps，并检查所有 Controller 都在 `dispose()` 正确回收。
