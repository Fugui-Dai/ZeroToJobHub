# 全站课程排序与零基础地基体检报告（2026-12-29）

## 一、全站排序倒置问题清单（已同步修复）

| 分类 | 原先主要倒置问题 | 调整原则 |
|---|---|---|
| `cat-backend`（后端开发） | `JavaWeb`（#7）、`MyBatis-Plus`（#8）排前面，而 `Java SE` 落在 `cat-lang-algo`；`FastAPI` 与 `Python 零基础` 隔 7 门；`NestJS` 与 `Node.js` 隔 6 门；`Serverless` 插在 `NestJS` 和 `Spring Boot` 中间 | 将 `java-core-se-course` 移入 `cat-backend` 并紧贴 `JavaWeb` 前；按「导论 → Python 系 → Node/TS 系 → Go/C#/PHP → Java 系（SE→Web→MyBatis→Spring Boot→Spring Cloud→合集）→ Serverless/Wasm」排列 |
| `cat-frontend`（前端开发） | `微信小程序`（#3）排在 `JavaScript`（#4）之前；`浏览器原理` 插在 Vue 与 React 之间；`Tailwind` 排在 Next.js 后；`移动端 H5` 排在构建工具后 | HTML → CSS → Tailwind → JS → 浏览器原理/DOM → TS → Vue 3 → React 19 → Next.js → 移动端 H5 → 微信小程序 → 跨端小程序 → Webpack → Vite/Monorepo → 性能 → 测试 |
| `cat-database`（数据库） | `向量库 / MongoDB / ClickHouse / 时序库`（#3–6）全部排在 `MySQL / PostgreSQL / Oracle`（#7–9）之前 | SQL 基础 → SQLite → MySQL → PG → Oracle → Redis → MongoDB → NoSQL/分库分表 → ClickHouse → 时序库 → 向量库 → 迁移/CDC/备份 → MQ 与搜索总览 → ES/OpenSearch → Kafka |
| `cat-ops`（运维与云） | `WireGuard 内网组网`（#1）排在 `Linux 基础`（#2）之前 | Linux 基础 → 服务器调优 → DNS/TLS/HTTPS → Nginx → Docker → WireGuard → CI/CD → 云平台 → 云架构/IaC → K8s/SRE → GitOps → 可观测性 → SELinux |
| `cat-mobile`（移动端） | `App 上架发布` 排在 **#1**（学开发前先学上架） | Android → iOS → HarmonyOS → Flutter → React Native → KMP → 离线同步/推送 → MVI/组件化/CI → 性能优化/APM → **App 上架发布** → Framework 源码（镜像） |
| `cat-embedded`（硬件嵌入式） | `STM32`、`KiCad PCB` 排在 `半导体/芯片导论` 与 `嵌入式 100 课` 之前 | 电路基础 → 芯片开发/开发板 → 嵌入式 100 课 → STM32/RTOS → KiCad PCB/EMC → FPGA/Verilog → 嵌入式 Linux/Yocto → 无人机 → 机器人 ROS 2 → 汽车电子 → QNX/Hypervisor/AUTOSAR |
| `cat-iot`（物联网智能控制） | `UV/摄像头/Android 综合项目`（#3）排在 `IoT 全链路导论`（#4）之前 | ESP32 入门 → MQTT → IoT 全链路导论 → 摄像头/UV/Android 控制 → 全屋智能 → 微信小程序 BLE → 安防 NVR → 工业 Modbus → ESP-IDF/LVGL → 蜂窝/太阳能 → 量产认证 → IoT 云平台/OTA → ESP32-CAM AI 语音 |
| `cat-lang-algo`（语言与算法） | `Java SE` 移至 `cat-backend`；`Maven/Gradle` 与 `JVM` 原本被 C/C++/Rust/正则隔开 | Kotlin → 计组/汇编 → C → C++ → Qt → Rust → Maven/Gradle → JVM 深入 → 函数式 → 正则/编译 → 数据结构与算法 → 力扣母题 → 设计模式/DDD → 计网/OS → 系统设计白板 |
| `cat-arch`（架构与支付） | `WebSocket`（#1）排在 `API 架构总览`（#2）之前 | API 架构总览 → WebSocket → 认证授权 → 第三方登录 → 业务后端 → 多租户 SaaS → 微信/支付宝 → 出海支付 → 账务对账 → 网关/Mesh → 高并发 IO → 分布式 → 高可用/混沌 → 性能调优 |
| `cat-tools-qa`（Git·SVN·测试） | `SVN` 被 `GitLab` 隔开 | Git → SVN → GitLab/Gitea 自建 → GitHub → 代码评审/协作 → 软件测试总论 → 移动端测试 → 接口/压测 → 求职面试 |
| `cat-manufacturing`（机械与电工） | `GD&T 公差` 排在模具与焊接之后 | CAD/3D → 五金/制图 → GD&T 公差测量 → 模具 → 焊接钣金 → CNC/CAM → 液压气动/机构 → 强电电工 → PLC/SCADA → PLC+新能源 → 新能源光伏储能 |
| `cat-media`（设计剪辑） | `商业布光` 远在 #12，`品牌 VI` 远在 #11 | 摄影构图 → 商业布光运镜 → 排版设计 → PS → AI → 品牌 VI/包装印刷 → 剪映 → PR → 达芬奇/LR → AE → 后期声音 → C4D/Blender → AI 视频 → 直播 → AI 直播 |
| `cat-finance`（财税与法务） | `宏观金融` 在个人税务/社保/房产之后 | 金融宏观通识 → 个人财务与个税 → 个税实务 → 社保劳动法 → 商业保险 → 买房租房法 → 资产配置 → 公司财务会计 → 财报分析估值 → 企业税务/金税四期 → 审计 → 商业合同与合规 → 合同审查与诉讼 → 业财融合/BP |
| `cat-pilates`（普拉提体态） | `功能解剖` 排在器械精通之后 | 体态仪态 → 普拉提 50 课 → **功能解剖与生物力学** → 脊柱评估 → 核心腹肌 → 孕产修复 → 颈肩腰髋专项 → 核心床 → 凯迪拉克/稳踏椅/梯桶 → 教练带课 → 馆务运营 |
| `cat-sports`（运动健身） | `运动后恢复` 与 `拉伸筋膜` 相隔 8 门；`三大球入门` 距单项球类较远 | 科学基础 → 拉伸筋膜 → 运动后恢复 → 力量/健身 → 杠铃三大项 → 徒手/HIIT → 壶铃/HYROX → 跑步 → 跳绳 → 骑行 → 游泳 → 爬山 → 抱石攀岩 → 瑜伽 → 银发防跌倒 → 格斗体能 → 球类入门 → 羽毛球 → 篮球 → 足球 |
| `cat-life`（居家生活） | `养猫/养狗` 与 `科学养宠` 分隔；`盆栽` 与 `阳台园艺` 分隔 | 急救睡眠 → 居家做饭 → 咖啡茶烘焙 → 收纳清洁 → 穿搭 → 护肤个护 → 租房验房 → 买车驾驶 → 科学养宠 → 养猫 → 养狗 → 阳台园艺 → 家庭盆栽 |
| `cat-web3-sci`（前沿科普） | `BTC/ETH/TRON` 与 `Web3` 被量子计算隔开 | 生物信息 → 合成生物 → 脑机接口 → 材料科学 → 核聚变 → 商业航天 → 量子计算 → BTC/ETH/TRON → 区块链与 Web3 |

> 注：`cat-start-office`、`cat-start-growth`、`cat-auto-sys`、`cat-game`、`cat-av`、`cat-ai-app`、`cat-ai-model`、`cat-bigdata`、`cat-civil`、`cat-biz`、`cat-ecommerce`、`cat-econ`、`cat-music`、`cat-boardgame` 经核对顺序基本合理（基础/导论均在前）。

---

## 二、全站 25 门核心基础课零基础完整度体检矩阵

| 课程 | 覆盖度 | 缺失/薄弱关键基础点 | 状态 |
|---|---|---|---|
| `android-app-zero-to-pro` | 14/23 | 系统五层架构（Linux Kernel / HAL / Zygote）、API Level 全版本演进 & Android 16、AndroidX vs Support Library 对照、`res/drawable-mdpi~xxxhdpi` 密度桶、`Bound Service` 显式小节 | **本次优先补齐** |
| `flutter-dart-course` | 11/15 | 三层架构（Embedder / Engine / Framework）、完整工程目录树 | **本次同步补齐** |
| `react-core-course` | 8/13 | 虚拟 DOM / Fiber 调和概念、工程目录树、`package.json`、受控组件显式说明 | **本次同步补齐** |
| `harmonyos-arkts-course` | 10/11 | 系统四层架构全景 | **本次同步补齐** |
| `typescript-vue3-course` | 10/12 | 工程目录树、`package.json` 说明 | **本次同步补齐** |
| `java-core-se-course` | 14/16 | JDK 版本演进（8/11/17/21/25）、标准工程目录树 | **本次同步补齐** |
| `python-zero-to-job` | 12/14 | CPython 解释器概念、标准工程目录树 | **本次同步补齐** |
| `go-backend-course` | 8/10 | Go Modules（`go.mod`/`go.sum`）与标准目录树 | **本次同步补齐** |
| `kotlin-zero-to-job` | 10/11 | 标准工程目录树说明 | **本次同步补齐** |
| `javascript-core-course` | 12/13 | JS 引擎（V8）简介 | 待补 |
| `git-zero-to-pro` | 12/13 | 明确标出“版本库（Repository）”三区关系 | 待补 |
| `sql-zero-to-pro` | 11/13 | 关系型模型与范式基础 | 待补 |
| `esp32-arduino-micropython-zero-to-master-course` | 15/16 | 芯片内部系统架构框图说明 | 待补 |
| `data-analysis-excel-bi` | 10/11 | “可视化”显式归类 | 轻微 |
| `product-manager-course` | 7/10 | 用户画像、KPI/OKR、排期协同显式章节 | 待补 |
| `java-web-servlet-course`、`html-css-js-foundation`、`css-modern-layout-course`、`electronics-circuits-foundation`、`reverse-engineering-zero-foundation`、`web-security-owasp-lab-course`、`ai-ml-zero-foundation`、`ui-ux-design-course` | **100%** | 无缺失 | 完整 |
| `nodejs-fullstack-handbook`、`c-zero-to-job` | — | 只读镜像，跳过正文改动 | 只读 |

> **诚实说明**：本轮先完成全部 32 分类排序修复 + `android-app-zero-to-pro` 及 8 门高缺口核心开发课的零基础地基补齐；其余 6 门轻微缺口课及更细粒度的其余 300+ 门课可根据本报告分批继续深化。
