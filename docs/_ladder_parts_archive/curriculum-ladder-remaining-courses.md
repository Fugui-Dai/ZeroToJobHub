# ZeroToJobHub 剩余待修改课程清单（2026-12-27 · 第 68 轮之后）

**依据：** `E:\ZeroToJobHub\docs\curriculum-ladder-audit.csv`、`data/catalog.json`（174 门 / 5,006 课 / 47.60 MB，verify PASS）。
**口径：** 只列「147 门有 `chapters/book.md` 的课」的字数筛查（非空白字÷标称课数）。**字数是线索、不是评级**，只用于排优先级；真正是否要改还要看可运行证据。27 门没有 chapters/book.md 的课（17 镜像 + 10 其他用平铺 md）不在本表排序里。

## 0. 一句话

上轮已补 4 门样板（cloud-arch / backend-perf / distributed / high-concurrency，仍 <400 字/课，但已有附录 D 可跑实验）。
**还剩 69 门 <400 字/课需要补**（147 门中 73 门 <400，扣掉已补 4 门）：<300 21 门、<250 8 门。**先补「求职核心主线」里的 7 门 <300 的最急。**

## 1. P0 最优先（求职核心，<300 字/课，7 门）

| 课程 | 字/课 | 为什么先补 |
|---|---:|---|
| `opengl-es-graphics-course` | 262.5 | 图形/渲染主线，22 课只有 5,775 字 |
| `ai-video-consistency-course` | 264.8 | AI 视频角色一致性，热门但只讲提示词 |
| `css-modern-layout-course` | 275.2 | 前端基础，零基础；24 课 6,606 字 |
| `harmonyos-arkts-course` | 276.6 | 鸿蒙 ArkTS 应用开发 |
| `backend-business-patterns-course` | 285.0 | 后端业务：支付对账/异步任务/租户 |
| `android-app-zero-to-pro` | 285.2 | Android 入门到 Compose；24 课 |
| `nosql-storage-sharding-course` | 291.6 | MongoDB/S3/分片/向量库 |

## 2. P1 紧接着（求职核心，300–330 字/课，4 门）

`oracle-database-course` 315.1｜`comfyui-workflow-mastery` 315.4｜`diffusion-image-ai-course` 316.2｜`bluetooth-wifi-wireless-course` 325.4

## 3. P2 求职核心 330–400 字/课（20 门）

按从薄到厚：`auth-security-iam-course` 330.8、`sql-zero-to-pro` 342.6、`cv-embodied-ai-course` 343.2、`spatial-3d-blender-xr` 345.1、`ai-ml-zero-foundation` 350.4、`webpack-build-course` 355.2、`git-zero-to-pro` 359.2、`av-ffmpeg-webrtc-course` 361.4、`n8n-dify-coze-workflow-course` 361.5、`classic-ml-xgboost-course` 366.4、`rl-llm-alignment-course` 368.2、`car-projection-dev-course` 369.1、`regex-compiler-ast-course` 374.6、`mobile-h5-course` 382.9、`graphics-shader-webgl-course` 388.1、`enterprise-secops-course` 393.2、`rust-systems-course` 393.8、`pytorch-ai-engineering-course` 394.0、`kotlin-zero-to-job` 397.7、`game-client-platforms-course` 398.4。

## 4. P2 其余非核心（按需，不优先）

- 财务：`personal-finance-tax-course` 309.9、`company-finance-accounting-course` 314.9、`business-law-ip-compliance` 346.3、`finance-macro-economics-course` 398.2、`asset-allocation-investing-basics` 388.7
- 商业/职场：`pmp-agile-presales-course` 307.4、`writing-ip-indie-global` 300.6、`workplace-comm-ppt-course` 299.4、`photo-video-editing-course` 363.6、`ai-video-generation-course` 375.0、`livestreaming-zero-to-pro` 398.5、`supply-chain-lean-qa` 381.6、`ai-livestreaming-course` 368.0（另：Adobe PS/AI/PR/AE、剪映 217–287 属“软件操作”类，若走设计岗位也优先）
- 硬件/制造：`electrician-strong-current-course` 224.0、`cnc-machining-cad-cam-course` 220.1、`hardware-fasteners-metal-course` 241.7、`mold-injection-stamping-course` 250.9、`autocad-solidworks-course` 304.5、`electronics-circuits-foundation` 323.2、`semiconductor-chip-dev-course` 374.2、`automotive-electronics-adas` 331.8、`quantum-computing-intro` 324.4、`btc-eth-tron-principles-course` 280.6
- 生活/兴趣：`poker-cards-zero-to-pro` 271.3、`zipai-paohuzi-zero-to-pro` 230.5、`mahjong-zero-to-pro` 279.0、`paodekuai-zero-to-pro` 349.9、`first-aid-cpr-sleep-health` 387.6（非就业主线，最低优先级）

## 5. 不是字数的「必修账」（上轮审计留的）

- `data-engineering-warehouse`（384 字/课）：数字已修但还没有带数据集的完整实验；
- `spring-cloud-alibaba-course`（526）、`modern-re-ecosystem-rea-course`（636）：字数及格但之前被点名「范围/承诺 > 成品」，要改的是内容深度不是字数；
- 所有 147 门都还需查「有没有可运行例子 + 测试 + 验收」；字数补上≠达标。
- 已改 4 门（301.9/353.9/342.0/372.1）仍 <400 —— 说明只是加了附录 D 样板，**还没有「达标」**；需复评。

## 6. 建议顺序

1. 先 P0 7 门 → 2. P1 4 门 → 3. P2 核心 30 门 → 4. 非核心按需。
5 门/批，每门先写「五级阶梯标准」的一页可跑实验后再重算字/课。
