#!/usr/bin/env python3
"""Idempotently append the iOS deep-dive extension without rebuilding the mirror course."""

from __future__ import annotations

import html as html_lib
import re
import sys
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
COURSE_DIR = SCRIPT_DIR.parent
HUB_DIR = COURSE_DIR.parents[1]
HTML_PATH = COURSE_DIR / "apple_dev_course.html"

V2_START = "<!-- ZTJH_IOS_V2_START -->"
V2_END = "<!-- ZTJH_IOS_V2_END -->"
META_MARKER_START = "<!-- ZTJH_IOS_V2_META_START -->"
META_MARKER_END = "<!-- ZTJH_IOS_V2_META_END -->"
STORAGE_KEY = "apple_dev_course_v1_state"

REQUIRED_TOKENS = [
    "../../assets/course-runtime/unified-theme.css",
    "../../assets/course-runtime/illus.css",
    "../../assets/course-runtime/illus.js",
    "ZTJH_MASTER_END_START",
    "ZTJH_MASTER_END_END",
    "ZTJH_IOS_CV_START",
    "ZTJH_IOS_CV_END",
    "ZTJH_META_PANEL_START",
    "ZTJH_META_PANEL_END",
    "../../assets/course-runtime/lesson_order_badges.js",
    STORAGE_KEY,
]

PRESERVED_ASSETS = [
    "01-ios-safe-area-island.webp",
    "02-swiftui-declarative-cards.webp",
    "01-calayer-shadow-clip-tree.webp",
    "02-vector-bezier-coregraphics.webp",
]

REQUIRED_KEYWORDS = [
    "Strict Concurrency", "AsyncStream", "withCheckedContinuation", "typed throws", "Macro",
    "NavigationSplitView", "NavigationPath", "matchedGeometryEffect", "PhaseAnimator",
    "KeyframeAnimator", "MeshGradient", "ScrollPosition", "ContainerRelativeFrame",
    "Layout protocol", "EnvironmentKey", "CompositionalLayout", "DiffableDataSource",
    "ActivityKit", "Dynamic Island", "TipKit", "Passkeys", "ASAuthorizationController",
    "CoreBluetooth", "HealthKit", "MapKit", "Push Notifications", "BackgroundTasks",
    "CryptoKit", "Biometric", "LocalAuthentication", "Face ID", "LAContext",
    "Required Reason API", "Certificate Pinning", "App Transport Security", "Jailbreak",
    "App Attest", "DeviceCheck", "MetricKit", "OSLog", "Signpost", "OSSignposter",
    "Mach-O", "Static Framework", "XCFramework", "Tuist", "Bazel", "XCUITest",
    "Snapshot Testing", "RTL", "watchOS", "visionOS",
]


def fail(message: str) -> None:
    print(f"[FAIL] {message}", file=sys.stderr)
    raise SystemExit(1)


def inline(text: str) -> str:
    escaped = html_lib.escape(text, quote=False)
    escaped = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda match: (
            f'<a href="{match.group(2)}" target="_blank" rel="noopener noreferrer">'
            f"{match.group(1)}</a>"
        ),
        escaped,
    )
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)


def render_blocks(blocks: list[tuple]) -> str:
    out: list[str] = []
    for block in blocks:
        kind = block[0]
        if kind == "h4":
            out.append(f"<h4>{inline(block[1])}</h4>")
        elif kind == "p":
            out.append(f"<p>{inline(block[1])}</p>")
        elif kind in {"ul", "ol"}:
            items = "".join(f"<li>{inline(item)}</li>" for item in block[1])
            out.append(f"<{kind}>{items}</{kind}>")
        elif kind == "code":
            code = html_lib.escape("\n".join(block[2]), quote=False)
            out.append(
                "<div class=\"code-block\"><div class=\"code-head\">"
                f"<span>{html_lib.escape(block[1])}</span></div>"
                f"<pre><code class=\"language-{html_lib.escape(block[1])}\">{code}</code></pre></div>"
            )
        elif kind == "ascii":
            diagram = html_lib.escape("\n".join(block[1]), quote=False)
            out.append(f"<div class=\"iosv2-ascii\"><pre>{diagram}</pre></div>")
        elif kind == "table":
            head = "".join(f"<th>{inline(cell)}</th>" for cell in block[1])
            rows = "".join(
                "<tr>" + "".join(f"<td>{inline(cell)}</td>" for cell in row) + "</tr>"
                for row in block[2]
            )
            out.append(
                "<div class=\"table-wrap iosv2-table\"><table>"
                f"<thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>"
            )
        elif kind == "callout":
            out.append(f"<div class=\"callout\"><p>{inline(block[1])}</p></div>")
        elif kind == "details":
            out.append(
                "<details class=\"qa-box\"><summary>"
                f"{inline(block[1])}</summary><div class=\"qa-body\"><p>{inline(block[2])}</p></div></details>"
            )
        else:
            fail(f"unsupported block type: {kind}")
    return "\n".join(out)


LESSONS = [
    {
        "num": 93,
        "title": "【进阶精通】Swift 6 严格并发、AsyncStream 与 Macro",
        "tag": "进阶精通",
        "blocks": [
            ("h4", "一句话大白话"),
            ("p", "Swift 6 的 `Strict Concurrency` 不是多背几个关键字，而是让编译器检查“这个值能不能跨隔离域”。UI 归 `@MainActor`，共享状态归 `actor`，跨域只传 `Sendable` 值；旧回调用 `withCheckedContinuation` 桥接，持续事件用 `AsyncStream`，错误类型可用 `typed throws` 表达。"),
            ("ascii", [
                "MainActor（UI）          actor Store（后台）",
                "View / ViewModel  ──Sendable 值──▶  mutate state",
                "      ▲                              │",
                "      └──── AsyncStream / async result ┘",
                "",
                "旧 completion ──withCheckedContinuation──▶ async",
            ]),
            ("table", ["场景", "正确隔离", "常见错误"], [
                ["改 @State / UILabel", "@MainActor", "后台 Task 直接触碰 UI"],
                ["共享缓存 / 计数器", "actor", "普通 class + 无锁并发读写"],
                ["传值模型", "struct/enum 遵守 Sendable", "传可变引用却在两侧同时改"],
                ["同步无状态计算", "nonisolated func", "为了绕过检查随意标 nonisolated"],
            ]),
            ("code", "swift", [
                "import Foundation",
                "",
                "enum StoreError: Error { case closed }",
                "",
                "actor CounterStore {",
                "    private var value = 0",
                "    func increment() -> Int { value += 1; return value }",
                "}",
                "",
                "@MainActor",
                "final class CounterViewModel: ObservableObject {",
                "    @Published private(set) var text = \"0\"",
                "    private let store = CounterStore()",
                "    func refresh() async { text = String(await store.increment()) }",
                "}",
                "",
                "func loadInt(_ work: @escaping (Int) -> Void) async -> Int {",
                "    await withCheckedContinuation { continuation in",
                "        // 旧回调必须且只能 resume 一次",
                "        work { continuation.resume(returning: $0) }",
                "    }",
                "}",
                "",
                "func ticks() -> AsyncStream<Int> {",
                "    AsyncStream { continuation in",
                "        continuation.yield(1)",
                "        continuation.finish()",
                "    }",
                "}",
            ]),
            ("p", "`TaskGroup` 用于结构化的并行子任务：每个子任务的生命周期都被父作用域管理，结果按完成顺序回收。不要在任务组里无限制创建网络请求，应配合限流；取消也要传给底层 URLSession 或工作循环，否则只是“界面不等了”，后台仍在烧电。"),
            ("p", "`Macro` 在编译期生成代码，`@Observable` 与 SwiftData 的 `#Predicate` 都是典型例子。宏不是运行时魔法，也不应拿来隐藏危险副作用：先确认展开结果、访问控制和增量编译成本，再把可复现的样板代码交给宏。"),
            ("callout", "**踩坑点**：continuation 忘 resume 会让任务永久挂起，resume 两次会触发运行时错误；`@MainActor` 只约束 Swift 任务，不自动把所有 Objective-C 回调搬回主线程；把可变 class 强标 `@unchecked Sendable` 等于用编译期逃生门承担数据竞争。"),
            ("p", "版本提示：`typed throws`、严格并发检查和宏能力会随 Swift/Xcode 版本细化，具体语法与诊断以 Apple 官方最新文档及当前 SDK 为准。"),
            ("details", "自测：为什么“给所有类型都加 @unchecked Sendable”看似能编译，却不是并发修复？", "它只是关闭该类型的编译期检查，并未建立锁、actor 或值语义；运行时仍可能并发写同一内存。正确做法是缩小状态归属，使用 actor/锁或不可变值，并让编译器验证边界。"),
        ],
    },
    {
        "num": 94,
        "title": "【进阶精通】SwiftUI 深度架构：多栏导航、Layout protocol 与高级动效",
        "tag": "进阶精通",
        "blocks": [
            ("h4", "一句话大白话"),
            ("p", "复杂 SwiftUI 不是把 `VStack` 嵌套五层，而是让状态、导航和布局各自可推理。`NavigationSplitView` 负责桌面/平板多栏结构，`NavigationPath` 存放类型擦除的导航值；自定义 `Layout protocol` 掌握尺寸协商，`EnvironmentKey` 下发配置，`PreferenceKey` 从子视图向上传几何信息。"),
            ("table", ["模型", "观察粒度", "适用场景"], [
                ["Observation / @Observable", "读取到的属性级追踪", "现代 SwiftUI 局部刷新、状态模型"],
                ["ObservableObject + @Published", "对象变更通知", "兼容旧 Combine 代码"],
                ["@State + 值类型", "视图局部状态", "短暂输入、展开状态"],
            ]),
            ("code", "swift", [
                "import SwiftUI",
                "@Observable final class LibraryModel {",
                "    var selectedID: UUID?",
                "    var items: [Book] = []",
                "}",
                "",
                "struct LibraryView: View {",
                "    @State private var model = LibraryModel()",
                "    @State private var path = NavigationPath()",
                "    @Namespace private var cardSpace",
                "",
                "    var body: some View {",
                "        NavigationSplitView {",
                "            List(model.items, selection: $model.selectedID) { item in",
                "                NavigationLink(value: item.id) { Text(item.title) }",
                "            }",
                "        } detail: {",
                "            NavigationStack(path: $path) {",
                "                Text(\"请选择内容\")",
                "                    .containerRelativeFrame(.horizontal) { length, _ in length * 0.82 }",
                "            }",
                "        }",
                "        .navigationDestination(for: UUID.self) { id in",
                "            BookDetail(id: id).matchedGeometryEffect(id: id, in: cardSpace)",
                "        }",
                "    }",
                "}",
            ]),
            ("p", "`NavigationPath` 的值应当是可编码、可重建的导航状态，不要把整个 View 或闭包塞进去。多栏 UI 要处理选中项被删除后的回退，也要把深链解析成相同的 value 栈，避免“点进去和分享进来是两个页面状态”。"),
            ("p", "动效要表达状态因果，而不是堆时长。`matchedGeometryEffect` 适合共享元素转场；`PhaseAnimator` 适合离散阶段循环；`KeyframeAnimator` 适合需要时间曲线的精确关键帧。`ContainerRelativeFrame` 用父容器比例参与尺寸计算，但不能替代滚动裁剪；用 `ScrollPosition` 管理滚动定位，用 `MeshGradient` 做轻量背景时要限制网格数量和刷新频率。"),
            ("code", "swift", [
                "struct FlowLayout: Layout {",
                "    var spacing: CGFloat = 8",
                "    func sizeThatFits(proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize {",
                "        let width = proposal.width ?? 320",
                "        var x: CGFloat = 0, y: CGFloat = 0, rowHeight: CGFloat = 0",
                "        for subview in subviews {",
                "            let size = subview.sizeThatFits(.unspecified)",
                "            if x + size.width > width { x = 0; y += rowHeight + spacing; rowHeight = 0 }",
                "            x += size.width + spacing; rowHeight = max(rowHeight, size.height)",
                "        }",
                "        return CGSize(width: width, height: y + rowHeight)",
                "    }",
                "    func placeSubviews(in bounds: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) {",
                "        var x = bounds.minX, y = bounds.minY, rowHeight: CGFloat = 0",
                "        for subview in subviews {",
                "            let size = subview.sizeThatFits(.unspecified)",
                "            if x + size.width > bounds.maxX { x = bounds.minX; y += rowHeight + spacing; rowHeight = 0 }",
                "            subview.place(at: CGPoint(x: x, y: y), proposal: ProposedViewSize(size))",
                "            x += size.width + spacing; rowHeight = max(rowHeight, size.height)",
                "        }",
                "    }",
                "}",
            ]),
            ("p", "`EnvironmentKey` 适合全局但低耦合的上下文，如主题、日志器或功能开关；`PreferenceKey` 适合把子布局的尺寸、坐标回传给祖先。不要把业务数据藏进环境；环境值变化会让依赖它的子树重新求值，滥用会制造难察觉的全树刷新。"),
            ("callout", "**踩坑点**：把 `@Observable` 对象放进 `@State` 后又在每个子视图重复创建，会失去共享；`NavigationPath` 里混入不同类型却不注册 destination 会点击无响应；自定义 Layout 忘遵守 `bounds.minX/minY`，父容器一加 padding 子项就整体跑偏。"),
            ("p", "版本提示：MeshGradient、滚动位置和动画 API 与系统版本相关，部署目标、可用性修饰符和实际行为以 Apple 官方最新文档为准。"),
            ("details", "自测：Observation 为什么能让 SwiftUI 只刷新读取了变化属性的视图？", "@Observable 宏为属性访问生成追踪记录，SwiftUI 在求值 body 时发现某视图实际依赖哪些属性；属性变化时只让这些依赖视图失效，而不是把整个关联对象一概视为变化。"),
        ],
    },
    {
        "num": 95,
        "title": "【进阶精通】UIKit 现代双栈：CompositionalLayout、DiffableDataSource 与 SwiftUI 互操作",
        "tag": "进阶精通",
        "blocks": [
            ("h4", "一句话大白话"),
            ("p", "UIKit 的现代写法重点不是“新控件名字”，而是组合布局、数据快照和托管生命周期。`CompositionalLayout` 用 section、group、item 组合复杂页面；`DiffableDataSource` 把数据变更为标识符快照，避免 `reloadData` 导致的闪屏和越界崩溃；SwiftUI 混排时，要明确谁是宿主、谁持有状态、谁负责释放。"),
            ("ascii", [
                "Section",
                " ├─ orthogonalScrollingBehavior → 横滑区",
                " ├─ NSCollectionLayoutGroup.horizontal",
                " │    ├─ item(.flexible)",
                " │    └─ item(.fixed)",
                " └─ boundarySupplementaryItems → Header",
            ]),
            ("table", ["组件", "关键约束", "排查点"], [
                ["CompositionalLayout", "section/group/item 尺寸", "嵌套层级、estimated 高度、滚动方向"],
                ["DiffableDataSource", "Hashable 的 item id", "同一快照内 id 重复、后台线程 apply"],
                ["UIHostingController", "SwiftUI 根视图", "父子控制器关系、强引用与重复 addChild"],
                ["UIViewRepresentable", "updateUIView 幂等", "Coordinator 漏解绑、尺寸循环更新"],
            ]),
            ("code", "swift", [
                "enum Section: Hashable { case main }",
                "struct Item: Hashable { let id: UUID; let title: String }",
                "",
                "func makeLayout() -> UICollectionViewLayout {",
                "    let item = NSCollectionLayoutItem(layoutSize: .init(widthDimension: .fractionalWidth(0.5),",
                "                                                       heightDimension: .estimated(120)))",
                "    let group = NSCollectionLayoutGroup.horizontal(layoutSize: .init(widthDimension: .fractionalWidth(1),",
                "                                                       heightDimension: .estimated(120)),",
                "                                                   subitems: [item, item])",
                "    let section = NSCollectionLayoutSection(group: group)",
                "    section.orthogonalScrollingBehavior = .continuous",
                "    return UICollectionViewCompositionalLayout(section: section)",
                "}",
                "",
                "let dataSource = UICollectionViewDiffableDataSource<Section, Item>(collectionView: collectionView) {",
                "    collectionView, indexPath, item in",
                "    let cell = collectionView.dequeueReusableCell(withReuseIdentifier: \"cell\", for: indexPath)",
                "    cell.contentConfiguration = UIHostingConfiguration { Text(item.title) }",
                "    return cell",
                "}",
                "",
                "var snapshot = NSDiffableDataSourceSnapshot<Section, Item>()",
                "snapshot.appendSections([.main])",
                "snapshot.appendItems(items, toSection: .main)",
                "dataSource.apply(snapshot, animatingDifferences: true)",
            ]),
            ("p", "快照中的 `item` 标识符必须稳定，不要用 indexPath 或每次变化的随机值，否则动画会退化成整页闪烁。数据更新在串行队列或 actor 内先算好新快照，再切回主线程 apply；如果在后台修改 `CollectionView`，UIKit 仍会报主线程访问错误。"),
            ("p", "SwiftUI 嵌入 UIKit：`UIHostingController` 作为子控制器时要 `addChild`、添加 view、设置约束并 `didMove(toParent:)`，移除时反向执行。 UIKit 包 SwiftUI 时可优先使用 `UIHostingConfiguration`；SwiftUI 包 UIKit 时 `UIViewRepresentable` 必须可重复调用 `updateUIView`，不能每次创建代理。" ),
            ("callout", "**踩坑点**：`DiffableDataSource` 用对象地址或 indexPath 当 id，删除插入后会产生重复标识；`UIHostingController` 只 add 了 view 没建立父子关系，旋转与转场生命周期会错位；`Coordinator` 强捕获父 View 会形成 SwiftUI/UIKit 双向强引用环。"),
            ("p", "版本提示：`UIHostingConfiguration`、组合布局与部分 SwiftUI 互操作 API 的部署版本不同，请以 Apple 官方最新文档和项目最低系统版本为准。"),
            ("details", "自测：为什么 DiffableDataSource 比手工维护 indexPath 数组更安全？", "它把“页面行号”换成可比较的 item identifier，由系统计算差异并校验唯一性；插入删除时不再靠手改索引，从而减少越界、重复 cell 和动画错位。"),
        ],
    },
    {
        "num": 96,
        "title": "【进阶精通】系统生态与实时体验：灵动岛、推送、后台任务与外设",
        "tag": "进阶精通",
        "blocks": [
            ("h4", "一句话大白话"),
            ("p", "系统能力不是“申请权限就完事”，每条链路都有清楚的状态机。实时活动用 `ActivityKit` 与 `Live Activities` 驱动 `Dynamic Island`；App 入口用 `App Intents`；新手提示用 `TipKit`；通知走 APNs 的 `Push Notifications`；定时任务用 `BackgroundTasks` 与 `BGTaskScheduler`。"),
            ("ascii", [
                "服务器 ──APNs token/push──▶ 设备通知中心",
                "App ──Activity.request──▶ 锁屏 / 灵动岛",
                "系统调度 ──BGTaskScheduler──▶ 后台任务回调",
                "外设 ──CoreBluetooth / Location / HealthKit──▶ 权限与委托",
            ]),
            ("table", ["能力", "关键约束", "失败排查"], [
                ["ActivityKit", "Live Activity 生命周期与更新预算", "Activity 未启用、推送 token 失败、更新过频"],
                ["Push Notifications", "APNs 证书或 Token、payload 与 topic", "环境 sandbox/production 错配、静默推送节流"],
                ["BackgroundTasks", "注册 identifier、系统决定何时执行", "未在启动早期注册、超时或电量策略拒绝"],
                ["CoreBluetooth", "状态恢复、扫描与连接分离", "蓝牙权限、后台模式、委托队列"],
                ["HealthKit / MapKit", "授权粒度和隐私用途说明", "未请求对应类型、模拟器能力缺失"],
            ]),
            ("code", "swift", [
                "import ActivityKit",
                "import BackgroundTasks",
                "",
                "struct DeliveryAttributes: ActivityAttributes {",
                "    struct ContentState: Codable, Hashable {",
                "        var status: String",
                "    }",
                "    var orderID: String",
                "}",
                "",
                "let attributes = DeliveryAttributes(orderID: \"order-42\")",
                "let content = DeliveryAttributes.ContentState(status: \"准备出发\")",
                "let activity = try Activity<DeliveryAttributes>.request(",
                "    attributes: attributes,",
                "    content: .init(state: content, staleDate: Date().addingTimeInterval(300)),",
                "    pushType: .token",
                ")",
                "",
                "BGTaskScheduler.shared.register(forTaskWithIdentifier: \"com.example.refresh\",",
                "                               using: nil) { task in",
                "    // 在有限时间内完成工作，并调用 setTaskCompleted",
                "    task.setTaskCompleted(success: true)",
                "}",
            ]),
            ("p", "`App Intents` 把动作暴露给系统快捷指令、Siri 与聚焦搜索，参数必须可序列化、结果要清晰；`TipKit` 只提示尚未掌握的操作，出现频率受系统约束。不要用提示框替代可用性设计，也不要为了“实时”无限刷新 Activity。"),
            ("p", "定位、蓝牙、健康与地图都涉及最小权限：先判断能力与授权状态，再启动扫描或读取；`CoreLocation` 要按精度选择授权级别，`CoreBluetooth` 扫描必须设置明确服务 UUID 并及时停扫，`HealthKit` 只请求业务真正需要的类型，`MapKit` 还要处理隐私遮挡与离线失败。"),
            ("callout", "**踩坑点**：APNs 的 sandbox 与 production token 混用，Debug 正常而 TestFlight 收不到；静默推送并非保证送达；后台任务不是定时器，系统可延后或拒绝；CoreBluetooth 在后台无限扫描会快速耗尽电量。"),
            ("p", "版本提示：Live Activities、灵动岛布局、后台任务与各框架授权 API 受系统版本和 entitlement 影响，以 Apple 官方最新文档与能力检查为准。"),
            ("details", "自测：为什么“能收到普通推送”不代表静默推送一定能唤醒后台？", "普通可见通知由系统展示，不保证应用后台获得长执行时间；静默推送受节流、电量、用户设置和 payload 限制，唤醒后也必须快速结束并正确回调。"),
        ],
    },
    {
        "num": 97,
        "title": "【进阶精通】安全、生物识别与反篡改：CryptoKit、Passkeys 与 App Attest",
        "tag": "进阶精通",
        "blocks": [
            ("h4", "一句话大白话"),
            ("p", "移动端安全要把“证明用户是谁”“证明设备可信”“保护传输与本地密钥”分开。`CryptoKit` 提供 AES-GCM、哈希与签名；`LocalAuthentication`、`Biometric`、`Face ID`、`LAContext` 负责生物识别体验，但业务授权必须绑定 Keychain 访问控制，不能只信一个布尔回调；`Passkeys` 通过 `ASAuthorizationController` 完成无密码登录。"),
            ("ascii", [
                "用户 ──Biometric/Face ID──▶ LAContext",
                "                              │ policy result",
                "Keychain item ◀─SecAccessControl─┘",
                "App ──ASAuthorizationController──▶ 服务器 Passkeys challenge",
                "设备 ──App Attest/DeviceCheck──▶ 服务端验签与风控",
            ]),
            ("table", ["防线", "正确用法", "错误用法"], [
                ["App Transport Security", "HTTPS + 合理例外", "全局关闭 ATS"],
                ["Certificate Pinning", "SPKI 哈希、双指纹轮换", "只钉一张永不更新的证书"],
                ["Jailbreak 检测", "风险信号与降级策略", "把它当绝对安全证明"],
                ["App Attest / DeviceCheck", "服务端验签、防重放", "客户端自行宣布可信"],
            ]),
            ("code", "swift", [
                "import CryptoKit",
                "import LocalAuthentication",
                "",
                "func seal(_ data: Data, key: SymmetricKey) throws -> Data {",
                "    // 每次使用新 nonce，密文与认证标签一起保存",
                "    try AES.GCM.seal(data, using: key).combined!",
                "}",
                "",
                "func verifyOwner() async throws -> Bool {",
                "    let context = LAContext()",
                "    var error: NSError?",
                "    guard context.canEvaluatePolicy(.deviceOwnerAuthenticationWithBiometrics,",
                "                                    error: &error) else { return false }",
                "    return try await context.evaluatePolicy(",
                "        .deviceOwnerAuthenticationWithBiometrics,",
                "        localizedReason: \"确认敏感操作\"",
                "    )",
                "}",
            ]),
            ("p", "仅返回 `verifyOwner()` 的 true 不等于密钥已解锁。更稳妥的做法是创建带 `.biometryCurrentSet` 或用户 presence 控制的 Keychain 项，让系统在读取密钥时执行认证；生物识别模板变化后旧访问控制会失效。服务端仍要校验会话、权限和操作参数，防止客户端被调试或重放。"),
            ("code", "swift", [
                "import AuthenticationServices",
                "let provider = ASAuthorizationPlatformPublicKeyCredentialProvider(",
                "    relyingPartyIdentifier: \"example.com\"",
                ")",
                "let request = provider.createCredentialAssertionRequest(challenge: challengeData)",
                "let controller = ASAuthorizationController(authorizationRequests: [request])",
                "controller.performRequests()",
                "",
                "import DeviceCheck",
                "let attest = DCAppAttestService.shared",
                "if attest.isSupported {",
                "    attest.generateKey { keyID, error in",
                "        // 将 keyID 与 attestation 交给服务端校验，不能只存在本地",
                "    }",
                "}",
            ]),
            ("p", "`App Transport Security` 应保持 HTTPS 与证书校验，例外只针对确有必要且受控的域名。`Certificate Pinning` 降低中间人风险，但必须准备备用指纹、远程配置和发版窗口，否则证书轮换会把线上用户全部锁死。`Jailbreak` 检测只能作为风险信号，越狱设备环境复杂，不能宣称“检测到就绝对安全”。"),
            ("callout", "**踩坑点**：把公钥哈希写死且只留一张，证书轮换即全量断网；把 `LAContext` 成功结果当永久会话；把 Passkeys 私钥导出到应用；把 App Attest 令牌在客户端自判，服务端不验 challenge、签名和重放。"),
            ("p", "版本提示：Passkeys、App Attest、DeviceCheck 与 Keychain 访问控制受系统版本、App ID 和服务端协议影响，以 Apple 官方最新文档和实际 entitlement 为准。"),
            ("details", "自测：为什么“生物识别成功”仍不足以保护一个本地密钥？", "认证结果只证明本次用户验证通过；攻击者可能绕过调用路径。把密钥访问绑定到 Secure Enclave/Keychain 的访问控制，才能在读取时由系统再次要求认证并阻止离线复制。"),
        ],
    },
    {
        "num": 98,
        "title": "【进阶精通】启动与底层真相：Mach-O、dyld、XCFramework 与工程化大仓",
        "tag": "进阶精通",
        "blocks": [
            ("h4", "一句话大白话"),
            ("p", "启动慢不能只看 `main()`。可执行文件是 `Mach-O`，系统加载器 `dyld` 要先完成映射、符号绑定、初始化器与动态库加载，进入 main 之前就可能超时。工程规模扩大后，需要 `Static Framework`、动态库或 `XCFramework` 做边界，再用 `Tuist`、`Bazel` 或 SPM 管理 `Modular` 大仓与 `Dependency Injection`。"),
            ("ascii", [
                "Mach-O",
                " ├─ Header（magic / CPU / file type）",
                " ├─ Load Commands（__TEXT / __DATA / 动态库依赖）",
                " ├─ Segments & Sections",
                " └─ Symbol / Rebase / Bind tables",
                "          ↓",
                "dyld → 映射 → 修复绑定 → initializer → main",
            ]),
            ("table", ["方案", "优点", "代价 / 边界"], [
                ["Static Framework", "启动少一次动态加载", "二进制体积增长、更新需重链"],
                ["Dynamic Framework", "模块隔离、可独立更新/懒加载", "动态加载与签名成本"],
                ["XCFramework", "真机+模拟器多架构统一分发", "构建与验证矩阵更复杂"],
                ["Tuist / Bazel", "声明式工程与缓存", "迁移成本、团队学习曲线"],
                ["SPM", "依赖与模块边界自然", "复杂构建规则需补充"],
            ]),
            ("code", "swift", [
                "protocol Clock { func now() -> Date }",
                "struct SystemClock: Clock { func now() -> Date { Date() } }",
                "",
                "@MainActor",
                "final class OrdersViewModel: ObservableObject {",
                "    private let clock: Clock",
                "    init(clock: Clock = SystemClock()) { self.clock = clock }",
                "    func stamp() -> Date { clock.now() }",
                "}",
                "",
                "#if DEBUG",
                "let viewModel = OrdersViewModel(clock: FakeClock())",
                "#endif",
            ]),
            ("code", "bash", [
                "xcodebuild -create-xcframework \\",
                "  -framework build/iphoneos/AppCore.framework \\",
                "  -framework build/iphonesimulator/AppCore.framework \\",
                "  -output build/AppCore.xcframework",
            ]),
            ("p", "冷启动优化按阶段拆：先看 `dyld` 加载与 `+load`/静态初始化，再看 main 后的依赖注入、数据库迁移、首屏网络。`Static Framework` 减少动态库数量，但会让链接体积增加；`XCFramework` 解决多架构分发，不自动解决二进制兼容和 API 语义。用 `Mach-O` 工具检查 `otool -L`、符号表和加载命令，才能解释“为什么多了一个库”。"),
            ("p", "`Tuist` 适合把 Xcode 工程文件生成变为声明式配置，`Bazel` 适合超大仓和跨语言远程缓存；`SPM` 则负责 Swift 包边界。`Modular` 不是每个文件都建模块，而是按稳定业务边界拆分；`Dependency Injection` 通过协议、容器或环境注入，不要把全局单例伪装成依赖注入。"),
            ("p", "架构选型：`Coordinator` 把导航从 ViewController 拆出，适合 UIKit 大页面；`TCA` 用 reducer/state/action 约束状态流，适合强测试团队；两者都不是“上架构就自动解耦”，要先定义模块所有权、状态边界和测试方式。"),
            ("callout", "**踩坑点**：把所有代码塞进一个动态库会让冷启动同时加载更多镜像；XCFramework 只包真机架构而漏模拟器，CI 在 Intel/Apple Silicon 上会失败；协议注入但默认参数直接 new 单例，测试仍然替换不了；`dyld` 的 initializer 里做网络或大文件 IO，会把冷启动拖到不可控。"),
            ("p", "版本提示：Mach-O 加载命令、dyld 诊断工具与 Xcode 构建设置会随工具链变化，请以 Apple 官方最新文档和实际 `otool`/Instruments 结果为准。"),
            ("details", "自测：XCFramework 和 Universal Framework 的区别是什么？", "Universal Framework 通常把多架构合并为一个 Mach-O；XCFramework 是容器，可同时包含真机、模拟器、不同平台和多套 framework，更适合现代 Apple 多平台分发。"),
        ],
    },
    {
        "num": 99,
        "title": "【进阶精通】性能与可观测性精通：Instruments、MetricKit、OSLog 与 OSSignposter",
        "tag": "进阶精通",
        "blocks": [
            ("h4", "一句话大白话"),
            ("p", "性能优化必须从“可观测证据”出发。Xcode Instruments 看本机调用栈、分配与挂起；`MetricKit` 收集线上冷启动、挂起、内存和耗电；`OSLog` 提供隐私分级日志，`Signpost` 与 `OSSignposter` 把关键阶段写进 Instruments 时间线；`Sentry` 或 Crashlytics 负责崩溃聚合。"),
            ("table", ["工具", "回答什么问题", "关键动作"], [
                ["Instruments", "CPU、分配、泄漏、主线程卡顿", "先圈定轨迹，再对照符号与火焰图"],
                ["MetricKit", "线上真实用户冷启动/挂起趋势", "按版本、设备和地区比较分位数"],
                ["OSLog / OSSignposter", "关键阶段耗时与隐私日志", "稳定 subsystem/category，打点成对"],
                ["Sentry / Crashlytics", "崩溃聚类与版本回归", "上传 dSYM 并做好符号化与版本过滤"],
            ]),
            ("code", "swift", [
                "import OSLog",
                "import MetricKit",
                "",
                "@MainActor",
                "final class LaunchMetrics: NSObject, MXMetricManagerSubscriber {",
                "    private let logger = Logger(subsystem: \"com.example.app\", category: \"launch\")",
                "    private let signposter = OSSignposter()",
                "",
                "    func begin() -> OSSignpostIntervalState {",
                "        signposter.beginInterval(\"ColdStart\")",
                "    }",
                "",
                "    func end(_ state: OSSignpostIntervalState, userID: String) {",
                "        signposter.endInterval(\"ColdStart\", state)",
                "        logger.info(\"launch finished user=\\(userID, privacy: .private)\")",
                "    }",
                "",
                "    func didReceive(_ payloads: [MXMetricPayload]) {",
                "        for payload in payloads {",
                "            // 持久化聚合指标，禁止把隐私数据原样上传",
                "            _ = payload.applicationLaunchMetrics",
                "        }",
                "    }",
                "}",
            ]),
            ("p", "`Signpost` 打点必须成对，且名称稳定，才能跨版本比较；`OSLog` 的字符串插值默认可能暴露隐私，用户 ID、订单号、文件路径应标 `privacy: .private` 或公开前先脱敏。线上 `MetricKit` 是系统聚合数据，不代表某一条请求的完整调用栈；排查单次卡顿仍要靠 Instruments/Perfetto 式时间线与日志关联。"),
            ("p", "崩溃上报要上传 dSYM 才能把地址还原为函数和行号；`Sentry`/Crashlytics 的聚类规则要区分版本、构建号和设备。关注启动时间、卡顿比例、峰值内存、能耗和用户取消率五类指标，不能只看平均值；长尾分位数才是真实体验。"),
            ("callout", "**踩坑点**：只记录“耗时 800ms”却没有开始/结束配对，无法知道卡在哪个阶段；把日志级别、subsystem/category 当装饰，导致线上无法过滤；盲信 Crashlytics 的“崩溃已修复”，却没有上传匹配的 dSYM；把用户定位、手机号和 token 写入公开日志。"),
            ("p", "版本提示：`MetricKit` payload 字段、OSLog 隐私插值和 Instruments 模板随系统/Xcode 更新，以 Apple 官方最新文档及当前工具版本为准。"),
            ("details", "自测：为什么平均值正常也可能代表线上体验糟糕？", "少量用户可能遭遇冷启动 10 秒或主线程挂起，平均值会被大量正常样本稀释；应按 P50/P90/P99、系统版本、机型和网络分桶观察长尾。"),
        ],
    },
    {
        "num": 100,
        "title": "【进阶精通】自动化测试与全球化：XCUITest、Snapshot Testing、String Catalog 与 RTL",
        "tag": "进阶精通",
        "blocks": [
            ("h4", "一句话大白话"),
            ("p", "测试不是只写“成功路径”。Swift Testing 或 XCTest 验证业务逻辑，`XCUITest` 验证真实点击与导航，`Snapshot Testing` 捕捉视觉回归；全球化则把文案集中到 `String Catalog`（`.xcstrings`），同时验证 `Dynamic Type`、VoiceOver 与 `RTL` 镜像布局。"),
            ("table", ["层", "代表工具", "证明什么"], [
                ["单元/并发", "Swift Testing、XCTest", "算法、状态机和 actor 边界"],
                ["UI 流程", "XCUITest", "按钮、输入、权限后的真实页面路径"],
                ["视觉", "Snapshot Testing", "不同主题、字号和方向不回归"],
                ["分发", "Xcode Cloud、Fastlane", "构建、测试、签名与 TestFlight 可重复"],
            ]),
            ("code", "swift", [
                "import Testing",
                "@Test(\"订单金额不超过预算\")",
                "func orderWithinBudget() {",
                "    let result = OrderEngine().quote(items: [Item(price: 30), Item(price: 20)])",
                "    #expect(result.total == 50)",
                "}",
                "",
                "import XCTest",
                "final class LoginUITests: XCTestCase {",
                "    func testLoginButtonExists() {",
                "        let app = XCUIApplication()",
                "        app.launch()",
                "        XCTAssertTrue(app.buttons[\"login\"].waitForExistence(timeout: 2))",
                "    }",
                "}",
            ]),
            ("p", "Snapshot 不是“截图存档”，而是对内存渲染结果做稳定比较；必须固定字体、系统版本、主题和模拟器像素密度，敏感阈值只用于容忍必要抗锯齿差异。`String Catalog` 用 key 而不是把中文文案直接当 key，新增语言时检查复数、性别、长度和占位符；`.xcstrings` 是 Xcode 管理的本地化源，不要手改生成产物。"),
            ("p", "全球化的 UI 验收必须包含从左到右与从右到左：用语义 leading/trailing 代替固定 left/right，图片和箭头做方向镜像，数字、货币、日期格式化交给 Locale。`Dynamic Type` 不是把字号放大一次，而是在最大辅助字号下仍能读到主操作；VoiceOver 要有正确 label、value、hint 和阅读顺序。"),
            ("p", "提审前回看 `Privacy Manifest` 与 `Required Reason API`：文件时间戳、磁盘空间、启动时间等系统 API 可能要求声明用途，`PrivacyInfo.xcprivacy` 必须与真实代码一致。此处衔接 [《App 与 PC 软件上架实战》](../app-pc-store-publishing-course/App与PC软件上架发布全流程实战_GooglePlay_AppStore_华米OV_Win_macOS教程.html)。"),
            ("callout", "**踩坑点**：Snapshot 在不同 Xcode/模拟器版本直接比像素，会把环境差异当代码回归；XCUITest 依赖中文文案或固定坐标，换语言就碎；只测 LTR 漏掉 RTL 镜像；隐私清单写“未使用”但代码调用了 Required Reason API，会被静态扫描和审核追问。"),
            ("p", "版本提示：Swift Testing、String Catalog 与新隐私清单规则依赖 Xcode/系统版本，章节写法以 Apple 官方最新文档与真实工程工具输出为准。"),
            ("details", "自测：为什么全球化测试不能只翻译字符串？", "翻译只改变文字，布局方向、日期/货币格式、字体宽度、复数规则和阅读顺序也会改变；必须在真实 Locale、RTL、Dynamic Type 和 VoiceOver 下验证。"),
        ],
    },
    {
        "num": 101,
        "title": "【进阶精通】苹果全生态延伸：iPadOS、watchOS、visionOS 与跨平台对比",
        "tag": "进阶精通",
        "blocks": [
            ("h4", "一句话大白话"),
            ("p", "Apple 平台不是把手机界面等比放大。`iPadOS` 要处理分栏、指针、键盘与多窗口；`watchOS` 要处理小屏、抬腕与独立连接；`visionOS` 以空间窗口和 RealityKit 实体为核心。共享 Swift 代码时，先抽象纯逻辑与数据层，再按平台组合 UI。"),
            ("table", ["平台/路线", "擅长", "不适合生搬硬套"], [
                ["iOS / iPadOS", "触控与多任务、成熟生态", "把手机单栏页面直接拉宽"],
                ["watchOS", "轻量状态、复杂表盘与快捷动作", "把完整长页面塞进手腕"],
                ["visionOS", "空间窗口、沉浸式 RealityKit", "只把 2D 页面贴到空间里"],
                ["Flutter / KMP", "跨端共享业务与设计系统", "所有平台原生能力都能零成本一致"],
            ]),
            ("code", "swift", [
                "import SwiftUI",
                "struct CrossPlatformHome: View {",
                "    var body: some View {",
                "        #if os(watchOS)",
                "        Text(\"在手表上只保留一个主操作\")",
                "        #else",
                "        NavigationSplitView {",
                "            Text(\"侧栏\")",
                "        } detail: {",
                "            Text(\"内容\")",
                "        }",
                "        #endif",
                "    }",
                "}",
                "",
                "#if os(visionOS)",
                "import RealityKit",
                "let panel = ModelEntity(mesh: .generateBox(size: 0.08),",
                "                        materials: [SimpleMaterial(color: .blue, isMetallic: false)])",
                "#endif",
            ]),
            ("p", "跨平台选型不要只问“复用率多少”，还要问团队能力、平台体验、调试成本和发布周期。`Flutter` 适合 UI 复用优先、愿意维护 Dart 设计系统的团队；KMP 适合业务逻辑和网络层共享、控件仍由 SwiftUI/UIKit 或 Compose 原生实现的团队。Apple 只接受原生工程真机/审核闭环，跨端不会消除签名、隐私和系统权限工作。"),
            ("p", "可点击衔接 [《Flutter 与 Dart 3》](../flutter-dart-course/Flutter与Dart3跨平台应用开发实战教程.html) 与 [《Android 应用开发》](../android-app-zero-to-pro/Android应用开发入门到JetpackCompose实战教程.html)。面向车机/跨设备时，再把连接协议、后台限制与账号体系纳入设计，不要让“同一套代码”变成“同一套体验假设”。"),
            ("callout", "**踩坑点**：在 watchOS 复制 iPhone 导航栈，用户无法单手完成；visionOS 只放 2D 窗口却不设计深度和焦点；KMP 共享层返回平台特定对象，Swift 侧类型擦除一团糟；跨平台工程忘了每个平台独立的隐私清单、权限文案和真机测试。"),
            ("p", "版本提示：visionOS 的 RealityKit API、watchOS 生命周期与平台可用性会随版本变化，功能实现以 Apple 官方最新文档和部署目标为准。"),
            ("details", "自测：为什么跨平台共享层不应该依赖 SwiftUI 或 UIKit 类型？", "共享层一旦依赖某平台 UI 框架，就无法在另一平台编译或被独立测试；把它限制在值类型、协议、网络和领域逻辑，UI 层再分别映射，才能保持边界清晰。"),
        ],
    },
    {
        "num": 102,
        "title": "【求职考证】iOS 资深 / 架构师面试 12 连问",
        "tag": "求职考证",
        "blocks": [
            ("h4", "答题总纲"),
            ("p", "把每道题拆成“现象 → 机制 → 证据 → 取舍”：先说结论，再画内存/线程/时间线，最后补上如何验证与回滚。不要只说“用 weak”或“用 actor”，要能解释为什么它能解决问题，以及会引入什么成本。"),
            ("table", ["题组", "核心证据", "常见追问"], [
                ["内存与并发", "引用环图、隔离域图、编译器诊断", "为什么 weak 不够？何时可 unowned？"],
                ["UI 与架构", "刷新范围、diff 标识、状态归属", "MVVM、Coordinator、TCA 如何取舍？"],
                ["启动与性能", "dyld/Instruments 时间线、线上指标", "如何证明是本次改动带来的回归？"],
                ["安全与交付", "服务端验签、隐私清单、灰度结果", "密钥轮换、灾备和失败降级怎么做？"],
            ]),
            ("code", "swift", [
                "final class DetailViewModel {",
                "    var onChanged: (() -> Void)?",
                "    func bind(_ view: DetailView) {",
                "        // 错：view.onChanged = { self.reload() }",
                "        view.onChanged = { [weak self] in self?.reload() }",
                "    }",
                "    func reload() {}",
                "}",
                "",
                "actor Cache {",
                "    private var values: [String: Data] = [:]",
                "    func put(_ data: Data, for key: String) { values[key] = data }",
                "}",
            ]),
            ("details", "1. ARC 如何处理闭包循环引用？", "闭包捕获 self 默认是强引用；若对象又持有闭包就成环。用 `[weak self]` 或明确 `unowned` 的寿命前提打破环，并用 Memory Graph/Leaks 验证，而不是只在 deinit 打印。"),
            ("details", "2. Swift 6 的 Strict Concurrency 如何定位数据竞争？", "先找可变共享状态，再为 UI 标 @MainActor、为共享状态建 actor；跨域值遵守 Sendable，连续回调用 AsyncStream，避免用 @unchecked Sendable 遮住问题。"),
            ("details", "3. Observation 与 ObservableObject 的刷新差异是什么？", "Observation 追踪属性访问，视图只依赖读取属性；ObservableObject 以对象发布变化为粒度，容易扩大失效范围，但旧 Combine 生态兼容。"),
            ("details", "4. 为什么 DiffableDataSource 能减少列表崩溃？", "它用稳定、唯一的 item identifier 计算差异，避免手改 indexPath 造成越界与重复；标识符不稳定仍会导致动画错误或崩溃。"),
            ("details", "5. 冷启动的 Mach-O 与 dyld 阶段怎么优化？", "用 Instruments/启动日志拆分 pre-main、动态库加载、绑定、initializer 和 main 后工作；减少动态库和静态初始化，延迟非首屏依赖，并用版本对比验证。"),
            ("details", "6. Certificate Pinning 如何灾备？", "固定 SPKI 哈希并准备至少两个备用指纹，灰度更新与远程配置要经过签名校验；只钉单张证书会在轮换时把线上全部锁死。"),
            ("details", "7. App Attest 与 DeviceCheck 服务端怎么用？", "客户端生成 key/attestation 后交给服务端校验 challenge、签名、环境与重放；DeviceCheck 保存设备级位标记用于风控，不能把客户端结果直接当可信。"),
            ("details", "8. PrivacyInfo.xcprivacy 和 Required Reason API 有什么关系？", "前者是隐私清单文件，后者是系统对文件时间、磁盘空间、启动时间等 API 的用途声明要求；清单必须与真实调用一致，不能照抄模板。"),
            ("details", "9. 怎么设计可扩展的 Modular 工程？", "按稳定业务边界拆模块，公共协议放依赖方向的下游，使用 Dependency Injection 连接实现；SPM/XCFramework 只是打包工具，不能替代依赖边界。"),
            ("details", "10. Coordinator、TCA 与 MVVM 如何选？", "看团队测试与状态复杂度：Coordinator 解耦 UIKit 导航，TCA 强约束状态与 reducer，MVVM 适合 SwiftUI/UIKit 渐进演进；都要控制状态归属和副作用边界。"),
            ("details", "11. 线上卡顿如何从 MetricKit 追到代码？", "先按版本/设备看冷启动、挂起与长尾，再用 Sentry/Crashlytics 聚合同类崩溃，配合 OSSignposter 时间线和 Instruments/日志定位；最后用灰度数据验证改善。"),
            ("details", "12. iPadOS、watchOS、visionOS 的架构如何共享？", "共享纯 Swift 领域逻辑、网络与数据模型，各平台分别实现窗口、表盘、空间焦点和权限体验；跨平台框架只解决部分复用，不替代平台适配与审核。"),
            ("callout", "**面试追问陷阱 / 踩坑点**：只背“weak、async/await、MVVM”没有证据。每次回答都补一句：怎么复现、看什么指标、如何防回归、边界失败怎么降级。"),
            ("p", "版本提示：并发诊断、MetricKit 字段、隐私清单与平台能力均随 Xcode/iOS 更新，面试和工程落地都应以 Apple 官方最新文档与当前项目证据为准。"),
        ],
    },
]


IOSV2_CSS = r"""
.iosv2-wrap{
  --iosv2-bg:#f5f8fc;--iosv2-card:#ffffff;--iosv2-soft:#eef4fb;--iosv2-text:#172033;
  --iosv2-muted:#536176;--iosv2-border:#cbd7e6;--iosv2-accent:#0b63ce;
  --iosv2-accent-soft:#e5f0ff;--iosv2-code-bg:#111827;--iosv2-code-head:#1e293b;
  --iosv2-code-text:#e8f0fb;--iosv2-warn-bg:#fff5df;--iosv2-warn-text:#744500;
  --iosv2-shadow:0 14px 38px rgba(15,23,42,.08);
  box-sizing:border-box;width:calc(100% - 32px);max-width:980px;margin:34px auto 42px;padding:24px 26px;
  border:1px solid var(--iosv2-border);border-radius:18px;background:var(--iosv2-bg);color:var(--iosv2-text);
  font-family:system-ui,-apple-system,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;line-height:1.75;
}
:root,html[data-theme="light"]{
  --iosv2-bg:#f5f8fc;--iosv2-card:#ffffff;--iosv2-soft:#eef4fb;--iosv2-text:#172033;
  --iosv2-muted:#536176;--iosv2-border:#cbd7e6;--iosv2-accent:#0b63ce;
  --iosv2-accent-soft:#e5f0ff;--iosv2-warn-bg:#fff5df;--iosv2-warn-text:#744500;
}
html[data-theme="sepia"]{
  --iosv2-bg:#f8f1e2;--iosv2-card:#fffaf0;--iosv2-soft:#efe4ce;--iosv2-text:#2b241a;
  --iosv2-muted:#655545;--iosv2-border:#cdbb9b;--iosv2-accent:#8a4b12;
  --iosv2-accent-soft:#f4dfbf;--iosv2-warn-bg:#fde7bd;--iosv2-warn-text:#663900;
}
html[data-theme="dark"],html.dark{
  --iosv2-bg:#111827;--iosv2-card:#172131;--iosv2-soft:#1e2a3c;--iosv2-text:#e8eef8;
  --iosv2-muted:#a9b8cc;--iosv2-border:#34445c;--iosv2-accent:#77b6ff;
  --iosv2-accent-soft:#17345d;--iosv2-warn-bg:#3a2a12;--iosv2-warn-text:#ffd58a;
  --iosv2-shadow:0 16px 44px rgba(0,0,0,.34);
}
body.theme-dark{
  --iosv2-bg:#111827;--iosv2-card:#172131;--iosv2-soft:#1e2a3c;--iosv2-text:#e8eef8;
  --iosv2-muted:#a9b8cc;--iosv2-border:#34445c;--iosv2-accent:#77b6ff;
  --iosv2-accent-soft:#17345d;--iosv2-warn-bg:#3a2a12;--iosv2-warn-text:#ffd58a;
  --iosv2-shadow:0 16px 44px rgba(0,0,0,.34);
}
@media (prefers-color-scheme:dark){
  html:not([data-theme]){
    --iosv2-bg:#111827;--iosv2-card:#172131;--iosv2-soft:#1e2a3c;--iosv2-text:#e8eef8;
    --iosv2-muted:#a9b8cc;--iosv2-border:#34445c;--iosv2-accent:#77b6ff;
    --iosv2-accent-soft:#17345d;--iosv2-warn-bg:#3a2a12;--iosv2-warn-text:#ffd58a;
    --iosv2-shadow:0 16px 44px rgba(0,0,0,.34);
  }
}
.iosv2-hero{padding:20px 22px;border:1px solid var(--iosv2-border);border-left:5px solid var(--iosv2-accent);
  border-radius:14px;background:var(--iosv2-accent-soft);margin-bottom:22px}
.iosv2-hero h2{margin:0 0 8px;font-size:24px;line-height:1.35;color:var(--iosv2-text)}
.iosv2-hero p{margin:0;color:var(--iosv2-text)}
.iosv2-kicker{display:inline-block;margin-bottom:8px;padding:2px 10px;border-radius:999px;
  background:var(--iosv2-accent);color:#fff;font-size:12px;font-weight:800;letter-spacing:.03em}
.iosv2-card{margin:20px 0;padding:22px;border:1px solid var(--iosv2-border);border-radius:14px;
  background:var(--iosv2-card);color:var(--iosv2-text);box-shadow:var(--iosv2-shadow)}
.iosv2-card-head{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-bottom:14px}
.iosv2-no{font-size:13px;font-weight:800;color:var(--iosv2-accent)}
.iosv2-tag{padding:2px 9px;border-radius:999px;background:var(--iosv2-accent-soft);
  color:var(--iosv2-accent);font-size:12px;font-weight:800}
.iosv2-card h3{margin:0;font-size:20px;line-height:1.45;color:var(--iosv2-text)}
.iosv2-card h4{margin:17px 0 6px;font-size:16px;color:var(--iosv2-accent)}
.iosv2-card p,.iosv2-card li{color:var(--iosv2-text)}
.iosv2-card code{padding:1px 5px;border-radius:5px;background:var(--iosv2-soft);
  color:var(--iosv2-text);font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:.92em}
.iosv2-table{overflow-x:auto;margin:14px 0;border:1px solid var(--iosv2-border);border-radius:10px}
.iosv2-table table{width:100%;border-collapse:collapse;min-width:620px}
.iosv2-table th,.iosv2-table td{padding:9px 11px;border-bottom:1px solid var(--iosv2-border);
  text-align:left;vertical-align:top;color:var(--iosv2-text)}
.iosv2-table th{background:var(--iosv2-soft);font-weight:800}
.iosv2-table tr:last-child td{border-bottom:0}
.iosv2-wrap .code-block{margin:14px 0;border:1px solid #30435f;border-radius:10px;overflow:hidden;
  background:#111827}
.iosv2-wrap .code-head{padding:7px 11px;background:#1e293b;color:#dbeafe;font-size:12px;font-weight:800}
.iosv2-wrap pre{margin:0;padding:14px 16px;overflow-x:auto;background:#111827;color:#e8f0fb;line-height:1.62}
.iosv2-wrap .code-block code{padding:0;background:transparent;color:#e8f0fb;font-size:13px}
.iosv2-ascii{margin:14px 0;padding:13px 15px;border:1px dashed var(--iosv2-accent);border-radius:10px;
  background:var(--iosv2-soft)}
.iosv2-ascii pre{margin:0;padding:0;overflow-x:auto;background:transparent;color:var(--iosv2-text);
  font-family:ui-monospace,SFMono-Regular,Consolas,monospace;line-height:1.55}
.iosv2-wrap .callout{margin:14px 0;padding:12px 14px;border-left:4px solid var(--iosv2-accent);
  border-radius:8px;background:var(--iosv2-warn-bg);color:var(--iosv2-warn-text)}
.iosv2-wrap .callout p{margin:0;color:inherit}
.iosv2-wrap details{margin:12px 0 0;padding:10px 13px;border:1px solid var(--iosv2-border);
  border-radius:9px;background:var(--iosv2-soft);color:var(--iosv2-text)}
.iosv2-wrap summary{cursor:pointer;font-weight:800;color:var(--iosv2-text)}
.iosv2-wrap details p{margin:8px 0 0;color:var(--iosv2-text)}
.iosv2-wrap a{color:var(--iosv2-accent);font-weight:700;text-decoration:underline;text-underline-offset:2px}
.iosv2-wrap a:hover{text-decoration-thickness:2px}
.iosv2-appendix{margin-top:22px;padding:18px 20px;border:1px solid var(--iosv2-border);border-radius:12px;
  background:var(--iosv2-soft);color:var(--iosv2-text)}
.iosv2-appendix h3{margin:0 0 8px;color:var(--iosv2-text)}
.iosv2-ladder{margin:0 12px 10px;padding:10px;border:1px solid var(--iosv2-border);border-radius:11px;
  background:var(--iosv2-soft);color:var(--iosv2-text)}
.iosv2-ladder-title{display:block;margin-bottom:7px;font-size:11.5px;font-weight:800;color:var(--iosv2-muted);
  letter-spacing:.04em}
.iosv2-ladder-grid{display:flex;flex-wrap:wrap;gap:5px}
.iosv2-level-btn{appearance:none;border:1px solid var(--iosv2-border);border-radius:999px;padding:4px 9px;
  background:var(--iosv2-card);color:var(--iosv2-text);font:inherit;font-size:11.5px;font-weight:800;
  line-height:1.3;cursor:pointer;white-space:nowrap}
.iosv2-level-btn:hover,.iosv2-level-btn:focus-visible{border-color:var(--iosv2-accent);
  background:var(--iosv2-accent-soft);color:var(--iosv2-text);outline:none}
.iosv2-level-btn.is-active{border-color:var(--iosv2-accent);background:var(--iosv2-accent);color:#fff}
@media (max-width:720px){
  .iosv2-wrap{width:calc(100% - 20px);margin:20px auto 28px;padding:15px;border-radius:13px}
  .iosv2-card{padding:16px}
  .iosv2-hero{padding:16px}
  .iosv2-hero h2{font-size:21px}
  .iosv2-card h3{font-size:18px}
}
@media print{
  .iosv2-ladder{display:none!important}
  .iosv2-wrap{width:100%;max-width:none;margin:20px 0;padding:0;border:0;background:#fff;color:#111}
  .iosv2-card,.iosv2-hero{break-inside:avoid;box-shadow:none}
}
"""


V2_SCRIPT = r"""
(function () {
  'use strict';
  var buttons = document.querySelectorAll('[data-iosv2-target]');
  var jumpMap = {
    'stage-1': { stage: 1 },
    'stage-3': { stage: 3 },
    'stage-4': { stage: 4 },
    'ios-cv': { id: 'ztjh-ios-cv' },
    'ios-v2': { id: 'ztjh-ios-v2' }
  };

  function revealStage(stageNum) {
    var selector = '#toc .stage-group[data-stage="' + stageNum + '"]';
    var group = document.querySelector(selector);
    if (!group) {
      var allFilter = document.querySelector('.filter-pill[data-filter="all"]');
      if (allFilter && !allFilter.classList.contains('active')) allFilter.click();
      group = document.querySelector(selector);
    }
    if (group && !group.classList.contains('open')) {
      var toggle = group.querySelector('[data-toggle-stage="' + stageNum + '"]');
      if (toggle) toggle.click();
      group = document.querySelector(selector);
    }
    if (group) {
      group.scrollIntoView({ behavior: 'smooth', block: 'start' });
      return true;
    }
    return false;
  }

  function clearActive() {
    for (var i = 0; i < buttons.length; i += 1) buttons[i].classList.remove('is-active');
  }

  for (var j = 0; j < buttons.length; j += 1) {
    buttons[j].addEventListener('click', function (event) {
      var key = this.getAttribute('data-iosv2-target');
      var target = jumpMap[key];
      if (!target) return;
      clearActive();
      this.classList.add('is-active');
      if (target.stage) {
        revealStage(target.stage);
        return;
      }
      var section = document.getElementById(target.id);
      if (section) section.scrollIntoView({ behavior: 'smooth', block: 'start' });
      event.preventDefault();
    });
  }
})();
"""


LADDER_HTML = """<div id="iosv2-ladder" class="iosv2-ladder" aria-label="五级分层直达">
  <span class="iosv2-ladder-title">五级分层直达</span>
  <div class="iosv2-ladder-grid">
    <button type="button" class="iosv2-level-btn" data-iosv2-target="stage-1">零基础</button>
    <button type="button" class="iosv2-level-btn" data-iosv2-target="stage-3">入门</button>
    <button type="button" class="iosv2-level-btn" data-iosv2-target="stage-4">进阶</button>
    <button type="button" class="iosv2-level-btn" data-iosv2-target="ios-cv">深入</button>
    <button type="button" class="iosv2-level-btn" data-iosv2-target="ios-v2">精通</button>
  </div>
</div>"""


META_LINKS_HTML = (
    '<a class="ztjh-chip" href="#ztjh-ios-v2">深水区精通（L93–102）↓</a>'
    '<a class="ztjh-chip" href="ios_concurrency_perf_lab.html">并发与性能实验室</a>'
)


META_ANCHOR = (
    '<a class="ztjh-chip" href="ios_frame_bounds_lab.html">'
    "frame/bounds 模拟器</a>"
)


def build_v2_html() -> str:
    parts = [
        "<style>",
        IOSV2_CSS.strip(),
        "</style>",
        '<section class="iosv2-wrap" id="ztjh-ios-v2" aria-label="iOS 深水区精通专章（第 93–102 课）">',
        '<div class="iosv2-hero">',
        '<span class="iosv2-kicker">深水区精通 · 第 93–102 课</span>',
        "<h2>从能写页面，到能守住并发、性能、安全与交付边界</h2>",
        "<p>本专章在前 66 课主修和 26 课自定义 View 专章之上继续下潜：Swift 6 严格并发、SwiftUI 与 UIKit 高级架构、系统生态、安全反篡改、启动与构建、线上可观测性、测试全球化、全生态选型及资深面试。每课都给出可验证的证据与失败边界，不把框架名当答案。</p>",
        "</div>",
    ]

    for lesson in LESSONS:
        num = lesson["num"]
        parts.extend(
            [
                f'<article class="iosv2-card" id="iosv2-lesson-{num}" data-lesson="{num}">',
                '<div class="iosv2-card-head">',
                f'<span class="iosv2-no">第 {num} 课</span>',
                f'<span class="iosv2-tag">{html_lib.escape(lesson["tag"])}</span>',
                f'<h3>{inline(lesson["title"])}</h3>',
                "</div>",
                render_blocks(lesson["blocks"]),
                "</article>",
            ]
        )

    parts.extend(
        [
            '<section class="iosv2-appendix" id="iosv2-appendix" aria-label="深水区专章附录">',
            "<h3>附录：把“知道 API”变成“能证明正确”</h3>",
            "<p>学习每课都按“现象 → 隔离/时序图 → 最小验证 → 失败降级”留一条证据链。涉及 Xcode、Swift、iOS、iPadOS、watchOS、visionOS 的可用性与行为，以 Apple 官方最新文档和项目实际部署目标为准；网络、签名和隐私结论以真机、服务端日志与提审材料的可复核结果为准。</p>",
            '<p>配套离线实战入口：<a href="ios_concurrency_perf_lab.html">Swift 6 并发隔离与 120Hz 性能/隐私清单实验室</a>。实验室完全离线，用来演示隔离域、掉帧预算与 Required Reason API 的排查思路；真实工程仍需在 Xcode、真机和 Instruments 中验证。</p>',
            "</section>",
            "<script>",
            V2_SCRIPT.strip(),
            "</script>",
            "</section>",
        ]
    )
    return "\n".join(parts)


def upsert_marked_block(
    text: str,
    start_marker: str,
    end_marker: str,
    content: str,
    anchor: str,
    *,
    after: bool,
) -> str:
    starts = text.count(start_marker)
    ends = text.count(end_marker)
    block = f"{start_marker}\n{content}\n{end_marker}"
    if starts or ends:
        if starts != 1 or ends != 1:
            fail(f"marker pair is not unique: {start_marker} start={starts} end={ends}")
        pattern = re.compile(
            re.escape(start_marker) + r".*?" + re.escape(end_marker),
            re.DOTALL,
        )
        return pattern.sub(lambda _match: block, text, count=1)

    if text.count(anchor) != 1:
        fail(f"insertion anchor is not unique: {anchor!r} count={text.count(anchor)}")
    position = text.index(anchor)
    if after:
        position += len(anchor)
        return text[:position] + "\n\n" + block + text[position:]
    if not after and anchor.startswith("      "):
        return text[:position] + block + "\n\n" + text[position:]
    return text[:position] + block + "\n" + text[position:]


def validate_preserved(text: str) -> None:
    for token in REQUIRED_TOKENS:
        if token not in text:
            fail(f"missing preserved token: {token}")
    for asset in PRESERVED_ASSETS:
        if asset not in text:
            fail(f"missing preserved illustration: {asset}")
    ios_cv_ids = re.findall(r'id="ioscv-lesson-\d+"', text)
    if len(ios_cv_ids) != 26 or len(set(ios_cv_ids)) != 26:
        fail(f"ZTJH_IOS_CV lesson count changed: {len(ios_cv_ids)} ids, {len(set(ios_cv_ids))} unique")


def validate_v2(text: str, v2_block: str) -> None:
    validate_preserved(text)
    for lesson in LESSONS:
        marker = f'id="iosv2-lesson-{lesson["num"]}"'
        if text.count(marker) != 1:
            fail(f"lesson marker is not unique: {marker}")
    for keyword in REQUIRED_KEYWORDS:
        if keyword not in v2_block:
            fail(f"required keyword missing from ZTJH_IOS_V2: {keyword}")
    if len(re.findall(r'<details class="qa-box">', v2_block)) < 10:
        fail("fewer than 10 self-check details blocks")
    if text.count('id="iosv2-ladder"') != 1:
        fail("five-level ladder is not unique")
    for label in ("零基础", "入门", "进阶", "深入", "精通"):
        if f">{label}</button>" not in text:
            fail(f"ladder level missing: {label}")
    if text.count('href="#ztjh-ios-v2"') < 1:
        fail("meta panel link to ZTJH_IOS_V2 missing")
    if text.count('href="ios_concurrency_perf_lab.html"') < 1:
        fail("meta panel link to concurrency lab missing")


def apply_patch() -> bool:
    if not HTML_PATH.is_file():
        fail(f"course HTML not found: {HTML_PATH}")
    raw_bytes = HTML_PATH.read_bytes()
    had_bom = raw_bytes.startswith(b"\xef\xbb\xbf")
    if had_bom:
        raw_bytes = raw_bytes[3:]
    newline = "\r\n" if b"\r\n" in raw_bytes else "\n"
    original = raw_bytes.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
    validate_preserved(original)

    v2_content = build_v2_html()
    ladder_content = "\n".join("      " + line for line in LADDER_HTML.splitlines())

    updated = upsert_marked_block(
        original,
        "<!-- ZTJH_IOS_V2_LADDER_START -->",
        "<!-- ZTJH_IOS_V2_LADDER_END -->",
        ladder_content,
        '      <div id="search-count" class="search-count" style="display:none;"></div>',
        after=False,
    )
    updated = upsert_marked_block(
        updated,
        V2_START,
        V2_END,
        v2_content,
        "<!-- ZTJH_IOS_CV_END -->",
        after=True,
    )
    updated = upsert_marked_block(
        updated,
        META_MARKER_START,
        META_MARKER_END,
        META_LINKS_HTML,
        META_ANCHOR,
        after=True,
    )

    validate_v2(updated, v2_content)
    output = updated.replace("\n", newline)
    output_bytes = output.encode("utf-8")
    if had_bom:
        output_bytes = b"\xef\xbb\xbf" + output_bytes
    changed = output_bytes != HTML_PATH.read_bytes()
    if changed:
        HTML_PATH.write_bytes(output_bytes)
    return changed


def main() -> None:
    changed = apply_patch()
    state = "updated" if changed else "already up to date"
    print(f"[OK] {HTML_PATH.name}: {state} (L93-L102/52 keywords/5-level ladder)")


if __name__ == "__main__":
    main()

