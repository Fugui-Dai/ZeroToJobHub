# 车载互联投屏开发（Android Auto / CarPlay / CarLife+ / HiCar）优化提示词

> 将用户的口语化需求优化为查重清晰、概念准确、严守驾驶安全与官方准入红线的 ZeroToJobHub 课程建设规范。

---

## 一、原始需求（保留原话）

> “再加上Android Auto、CarPlay、Carlife、Hicar车载投屏的开发。 我不太会描述，请你优化提示词，然后按照提示词去执行。”

---

## 二、优化后的完整执行提示词

```text
请以 ZeroToJobHub 全能教授身份，严守只读 scratch、官网直链写进课程正文（不建独立栏目）、
不捏造未核实 SDK 参数/认证费用/政策，新增 1 门零基础到进阶的车载互联投屏开发课程：

课程 slug：car-projection-dev-course
归类：dev-client-game（移动与游戏，紧邻现有 Android 与 Apple/iOS 开发课程），并串联进 mobile-client 路线
规模：22 课 + 2 附录 + 1 个 100% 离线交互工具 car_projection_matrix.html（四大平台对比与选型器）

必须讲透的关键认知与安全/合规红线：
1. 纠偏常见混淆：Android Auto（手机投屏）vs Android Automotive OS（AAOS 原生车机系统）；
   CarPlay（官方模板受控投屏）vs 普通镜像投屏（行车场景严禁播放分散注意力的视频/游戏！）；
2. 覆盖四大生态全景与开发流程：
   - Google Android Auto（Android for Cars App Library、模板体系、DHU 桌面仿真器测试、Google Play 车载审核）
   - Apple CarPlay（CarPlay Entitlement 权限申请、CarPlay Framework 模板、Xcode Simulator 测试、App Store 规范）
   - 百度 CarLife+（国内常见车机互联协议、接入方式与开发者合作门槛、生命周期与音频焦点）
   - 华为 HiCar（HarmonyOS / HiCar 生态、官方开发者平台准入、分布式硬件协同与模板规范）
3. 工程通用核心：车载 UX 驾驶防分心设计（大字高对比/少步骤/语音优先）、音频焦点抢占与打断恢复、
   USB / 无线 Wi-Fi+BT 连接与断线重连、车机横竖屏与旋钮/触控焦点适配、隐私与行车安全合规；
4. 安全与合规红线：
   - 严禁教逆向破解车机协议、绕过行驶中视频限制或非法修改车辆 CAN/网关！
   - 涉及官方 SDK、Entitlement、认证周期、设备兼容列表与上架细则一律标注“以各平台最新官方文档为准”。

完成后构建 HTML/MD、更新 manifest/index.html/AGENTS.md/README.md/DESIGN.md/PLAN.md、
跑通结构审计（L=22、A=['A','B']、h1=1、<details> 平衡、dup_ids=[]、w=1、node --check）、
build_catalog.py、verify_hub.py（69/69）、HTTP 69/69 UTF-8 检查并提交 Git。
```
