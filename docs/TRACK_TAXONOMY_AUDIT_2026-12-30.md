# 一级分类拆分与内聚度体检报告（2026-12-30）

> 原则：一级扁平无二级嵌套，单类理想容量 **`5–11` 门课程**；主题明显分叉且拆完每类均 **`≥5` 门** 才拆分，避免产生 `≤3` 门的空心碎分类，不为拆而拆。

## 一、全站 42 个原分类决策总表（最终执行：**42 → 47 个一级扁平分类**）

### A. 本轮执行拆分的 5 个大分类（`13–15` 门 → 均落入 `5–9` 门理想区间）

| 原分类（门数） | 拆分后新分类 1 | 拆分后新分类 2 | 拆分理由 |
| :--- | :--- | :--- | :--- |
| **`cat-database` (15)** | **`cat-database`｜SQL 与关系型** (6)：SQL、SQLite、MySQL、PG、Oracle、迁移/CDC/灾备 | **`cat-data-nosql`｜NoSQL·缓存·搜索·MQ** (9)：Redis、MongoDB、分片、ClickHouse、时序库、向量库、MQ/ES/Kafka | 事务型关系库与内存缓存/分析/搜索/消息队列属于两套截然不同的知识模型 |
| **`cat-lang-algo` (15)** | **`cat-lang-algo`｜系统与 JVM 语言** (8)：Kotlin、体系结构、C、C++、Qt、Rust、Maven/Gradle、JVM | **`cat-cs-algo`｜算法·编译与系统设计** (7)：FP、正则/AST、DSA、LeetCode、DDD/设计模式、OS/网络、系统设计白板 | 语言语法工具链与计算机核心内功/面试设计清晰分离 |
| **`cat-arch` (14)** | **`cat-arch`｜API·认证与支付账务** (9)：API/gRPC、WebSocket、IAM、社交登录、业务后端、多租户 SaaS、微信/支付宝、跨境支付、账务清结算 | **`cat-arch-dist`｜高并发·分布式与容灾** (5)：网关/Service Mesh、高并发 IO、分布式共识、高可用/混沌、性能排障 | 业务中台与底层分布式一致性/容灾属不同进阶台阶 |
| **`cat-iot` (13)** | **`cat-iot`｜ESP32·MQTT 与云固件** (7)：ESP32、MQTT、IoT 全链路、ESP-IDF/LVGL、蜂窝低功耗、EMQX/OTA、AI 语音小智 | **`cat-iot-apps`｜智能家居·安防·工业量产** (6)：UV/开关/Android 控端、HA/Node-RED、小程序 BLE 配网、NVR/Frigate、Modbus/OPC UA、认证量产 | 固件协议开发与场景落地/工业量产受众清晰区隔 |
| **`cat-sports-outdoor` (13)** | **`cat-sports-outdoor`｜耐力·户外与格斗** (7)：跑步、跳绳、骑行、游泳、徒步、攀岩、格斗体能 | **`cat-ball-sports`｜球类运动** (6)：球类通识、羽毛球、乒乓球、网球、篮球、足球 | 有氧耐力/户外安全与对抗球类技战术分属不同兴趣人群 |

### B. 经评估**暂不拆分、保持内聚**的大分类（`11–14` 门）

| 分类（门数） | 保留理由 | 后续触发拆分条件 |
| :--- | :--- | :--- |
| **`cat-ai-app` (14)** | 图像视频仅 3 门（Diffusion/ComfyUI/AI 视频），拆出不足 5 门会造成碎分类；与 Agent/工作流同属应用层 | 若 AI 视觉/视频再新增 ≥2 门，再拆为 `AI 图像与视频创作` |
| **`cat-ops` (13)** | 全为一条线性学习链路（Linux → Nginx → Docker → CI/CD → K8s → 云/可观测/SELinux） | 若云安全/网络再扩充 ≥3 门再考虑拆分 |
| **`cat-ai-model` (13)** | 全为连续递进的大模型与 ML 工程主线（零基础 → PyTorch → Transformer → RL → 推理量化） | 保持整体连贯性 |
| **`cat-mobile` / `cat-auto-sys` / `cat-game` / `cat-embedded` / `cat-manufacturing` / `cat-pilates` / `cat-life` (均为 11)** | 均在单类 `≤11` 的舒适区间内，主题单一清晰 | 未来任一类新增至 ≥14 门再评估 |

---

## 二、同步维护结果
- `data/courses.manifest.json`：已从 **`42` 类** 平滑升级为 **`47` 个扁平一级分类**（最小 **`5`** 门，最大 **`14`** 门，平均 **`8.6`** 门/类）。
- 全量课程 `order` 已按最新分类与前置依赖顺序重排为严格连续 **`1..404`**。
- 全部 **`60` 条学习路线图** 保持 **`404/404`** 覆盖，零断步、零孤岛。
- `README.md`、`DESIGN.md` 中相关分类数同步更新至 **`47`**。

---

## 三、二次复核升级（**47 → 49 个一级扁平分类**，2026-12-30）

| 原分类（门数） | 调整后分类 1 | 调整后分类 2 | 调整理由 |
| :--- | :--- | :--- | :--- |
| **`cat-ops` (13)** | **`cat-ops`｜Linux 与网络** (6)：Ubuntu、服务器调优、DNS/TLS/CDN、Nginx、零信任、SELinux | **`cat-cloud-k8s`｜容器·云原生与可观测** (7)：Docker、CI/CD、多云、IaC/FinOps、K8s/SRE、GitOps、Prometheus/OTel | 操作系统与网络底座 vs 容器/云原生/可观测平台分层清晰 |
| **`cat-ai-app` (14)** + `ai-video-generation-course`（自 `cat-video-live` 9→8 移入） | **`cat-ai-app`｜AI 应用与 Agent** (10)：Agent 使用、提示词、Vibe Coding、工作流、飞书钉钉、Cursor/Claude Code、RAG、AI Agent、MCP/A2A、LLMOps | **`cat-ai-media`｜AI 图像与音视频** (5)：多模态办公、Diffusion、ComfyUI、AI 视频生成、角色一致性 | 办公/开发/Agent 工作流与 AI 图像/音视频创作彻底分离，同时让 `cat-video-live` 回归纯人工后期/C4D/直播（8 门） |
| **`cat-ai-model` (13)** | 保持不变（13） | — | 零基础 → 数学 → PyTorch → Transformer → 预训练/LoRA → 对齐 → 推理量化属于连续主线，强拆会割裂多模态与推理 |

- 最新统计：**`49` 个一级扁平分类**，最小 **`5`** 门，最大 **`13`** 门，均值 **`8.24`** 门/类；严格连续 `order: 1..404`；`60` 条路线图 `404/404` 全覆盖。

---

## 四、上线前终审（**49 → 50 个一级扁平分类**，2026-12-30）

| 原分类（门数） | 调整后分类 1 | 调整后分类 2 | 调整理由 |
| :--- | :--- | :--- | :--- |
| **`cat-game` (11)** | **`cat-game`｜游戏引擎与设计** (6)：数值关卡、Blender 3D/XR、Godot 4、Cocos、Unity 3D、UE5 | **`cat-graphics-netcode`｜图形·Shader 与联机** (5)：WebGL/Shader、OpenGL ES、Vulkan/DX12/Metal、三端发布、联机同步与反外挂 | 创作设计/引擎研发与底层图形 API/联机同步清晰分叉，拆后均达 `≥5` 门 |
| **`cat-ai-model` (13)** / `cat-mobile` / `cat-auto-sys` / `cat-embedded` / `cat-manufacturing` / `cat-pilates` / `cat-life` (均 11) | 保持不变 | — | 子方向要么不足 5 门（易成碎分类），要么强拆会割裂连续进阶路径 |

- 最终统计：**`50` 个一级扁平分类**，最小 **`5`** 门，最大 **`13`** 门，均值 **`8.08`** 门/类；严格连续 `order: 1..404`；`60` 条路线图 `404/404` 全覆盖。
