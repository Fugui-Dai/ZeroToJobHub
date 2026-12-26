# 前沿硬科技 4 门增补与左侧导航栏改版 · 优化版提示词（可复用）

## 原始诉求 vs 优化拆解

| 你的原话 | 优化后的专业执行标准 |
| :--- | :--- |
| “加个区块链、物联网、机器人、无人机” | 按零基础到工程/开发分层新建 4 门独立课程（各 22 课 + 2 附录），归入新分类 **`it-frontier-hw`** 并新增 **“物联网、机器人与无人机路线”**；重点**衔接现有嵌入式/C++/Python 课程不重复造轮子**，并强制写入 **区块链合规防骗、IoT 设备安全、机器人急停、无人机法规/净空/锂电池防火红线**。 |
| “现在不方便看，可以在左侧加上导航栏，这样方便阅读” | 不破坏现有单页静态与 `#read=` 阅读壳架构，改造为 **桌面端可折叠左侧固定导航栏（268px） + 移动端侧滑抽屉**，支持按 17 大方向树形折叠直达任意 55 门课程、实时高亮当前分类与深浅色同步。 |
| “写个计划然后执行” | 先输出 `FRONTIER_SIDEBAR_PLAN.md`，再执行前端改造 → 建课 → 重建索引 → 全量校验 → 同步文档 → Git 提交。 |

## 可复用执行提示词

```text
请严格遵循 E:\ZeroToJobHub\AGENTS.md，先编写 FRONTIER_SIDEBAR_PLAN.md，再在不改动 scratch 原件、不删除 courses/ 内任何现有课程和 projects/ 的前提下完成以下工作：
1. 在 index.html / assets/styles.css / assets/app.js 中增加可折叠、响应式的左侧导航栏（含分组筛选、17 大方向可展开课程树、左侧快捷过滤、深浅色适配与折叠状态持久化），让 55 门课程一目了然、点击直达阅读。
2. 新增 4 门前沿硬科技课程（归入 it-frontier-hw 独立分类，每课含大白话类比、技术要点、⚠️ 安全/法规红线、5 分钟练习与多行 <details> 自测）：
   - blockchain-web3-course（区块链与 Web3 零基础到开发与合规）
   - iot-internet-of-things-course（物联网 IoT 全链路，衔接嵌入式课）
   - robotics-ros2-course（机器人与 ROS 2 具身智能，衔接 C++/Python/嵌入式）
   - drone-uav-course（无人机原理、民航合规飞行、航拍与开源飞控）
3. 更新 data/courses.manifest.json、index.html、AGENTS.md、README.md、DESIGN.md、PLAN.md；运行 hobby_book_builder.py、build_catalog.py、node --check、verify_hub.py 与 HTTP 55/55 UTF-8 验收并提交 Git。
```
