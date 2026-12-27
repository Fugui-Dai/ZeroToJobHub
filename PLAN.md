# ZeroToJobHub 实施进度与后续优化计划

> **更新日期**：2026-12-28（已扩充至 **180 门 · 5,209 课 · 52.34 MB + 8 大独立域 × 55 超细分类 · 36 条全部零基础起步且零前置倒置路线图 · 专属品牌 Logo 图标 · 全站离线代码高亮 · 4 套可运行实战项目 · 纯静态免服务架构**）  
> **红线提醒**：`C:\Users\11154\.gemini\antigravity\scratch` 全程**只读不改**；`E:\ZeroToJobHub\courses\` 内 **152 门原生课程**及 `projects/` 下 **4 套实战工程**不在 `scratch` 中，任何脚本不得误删。

---

## 一、已完成里程碑（✅ 全部落地并经静态/HTTP 校验）

| 阶段 | 内容 | 核心产出 | 状态 |
| :--- | :--- | :--- | :--- |
| **Phase 0** | 盘点 17 门 IT 教程、建项目目录、架构定稿 | `README.md`、`DESIGN.md`、`PLAN.md` | ✅ 已完成 |
| **Phase 1** | 生成 9 门零基础到职业化兴趣课程（18 个离线工具/SVG）并补厚 4 门后半本篇幅与 2 处 `⚠️` / 2 份附录 | `courses/{sports,running,jump-rope,fitness,music-theory,vocal,dance,guitar,piano}`、`HOBBY_CURRICULUM.md` | ✅ 已完成 |
| **Phase 2–4** | 镜像 17 门 IT、离线化 5 个 `tw-offline.css` 部件、构建静态门户与跨课搜索 | `scripts/sync_courses.py`、`build_catalog.py`、`index.html`、`assets/*` | ✅ 已完成 |
| **Phase 5** | UTF-8 `serve_hub.py`、`start.ps1` 实例复用、增强版 `verify_hub.py`、导师规则与 `.gitignore` | `scripts/serve_hub.py`、`verify_hub.py`、`AGENTS.md`、`prompts/*` | ✅ 已完成 |
| **Phase 6** | AI 分类独立拆分 + 新增《AI Agent 与编程工具实战使用（36 课 + 4 附录）》+ 升级导师身份 | `it-ai` 与 `it-game` 拆分、`courses/ai-agent-usage-guide/`（2 个互动工具） | ✅ 已完成 |
| **Phase 7** | 11 项全能扩充（新增 15 门课程 + 6 个离线互动工具 + 查重矩阵） | `EXPANSION_PLAN.md`、`prompts/expansion_prompt.md`、15 门新课（C#/Qt/Python/Go/JavaWeb/HTML-CSS-JS/TS-Vue3/Git-Maven-Gradle/小程序云开发/游戏三端/摄影剪辑/AI视频/实用英语/GitHub神器/直播） | ✅ 已完成 |
| **Phase 8** | 新增《UI / UX 与平面视觉设计》《互联网产品经理》两门课与专属路线 | `it-design-pm`、`courses/ui-ux-design-course/`（WCAG 对比度检测器）、`courses/product-manager-course/`（RICE 优先级计算器） | ✅ 已完成 |
| **Phase 9** | 新增 AI 时代判断力核心 3 门（算法思维 / 网络·OS·MQ·系统设计 / 求职通关与 AI 作品集） | `it-cs-core`、`dsa-algorithms-course`（Big-O 对比器）、`network-os-sysdesign-course`（容量估算器）、`career-interview-ai-portfolio`（STAR+追问生成器） | ✅ 已完成 |
| **Phase 10** | 新增《电商全链路实战：选品、算账、运营、投放、跨境与合规》 | `hobby-business`、`courses/ecommerce-zero-to-pro/`（真实毛利与保本 ROI 计算器） | ✅ 已完成 |
| **Phase 11** | 对标就业班补齐 3 门硬核课 + 1 套可运行全栈毕业项目 | `spring-cloud-alibaba-course`、`react-nextjs-echarts-course`、`software-testing-automation-course`、`projects/taskhub-fullstack/` | ✅ 已完成 |
| **Phase 12** | **左侧可折叠树形导航栏 + 新增 4 门硬科技与 Web3 课程** | `FRONTIER_SIDEBAR_PLAN.md`、`prompts/frontier_sidebar_prompt.md`、`blockchain-web3-course`、`iot-internet-of-things-course`、`robotics-ros2-course`、`drone-uav-course` | ✅ 已完成 |
| **Phase 13** | **个人形象板块（气质体态 / 科学腹肌核心 / 胶囊衣橱穿搭）** | `prompts/image_style_abs_prompt.md`、`hobby-image`、`image-glow-up`、`posture-presence-course`、`abs-core-fatloss-course`（WHtR 与缺口估算器）、`wardrobe-style-course`（三色搭配器） | ✅ 已完成 |
| **Phase 14** | **课程/分类命名规范化 + 官网下载与环境配置总站（`downloads.html`）** | 修正 3 分类/2 路线/11 课程命名、`IDEA` vs `IDE` 与 `Qt` 框架纠偏、39 门课程挂载核实官网直链（阅读器菜单直达）、`downloads.html` 三端安装与 `PATH` 指南 | ✅ 已完成 |
| **Phase 15** | **新增《Vibe Coding 氛围编程实战》（第 59 门）** | `courses/vibe-coding-course/`（22 课 + 2 附录 + 需求规格与提示词生成器 `vibe_spec_builder.html`），并入 `it-ai` 与 `ai-power-user` 路线及 `downloads.html` | ✅ 已完成 |
| **Phase 16** | **补齐第 0 课先导 + 5 门 P1 通识/数据/安全/财商/职场 + 全站版本基线 & 核心三人组深化** | 新增 6 门课（共 **65 门**）、补齐最后 5 门 IT 课 `official_links`（45/45 覆盖）、全部 IT 课标明 `version_baseline` + `verified_date`、深化 `python-zero-to-job`/`ai-agent-usage-guide`/`vibe-coding-course` 实战附录 | ✅ 已完成 |
| **Phase 17** | **视觉 UI 大改版 + 4 大域 / 17 纯净分类重组 + 收藏夹 / 双视图 / 切课** | `prompts/ui_taxonomy_redesign_prompt.md`、重做 Bento Hero + SVG 环形总进度盘、毛玻璃顶栏、卡片/列表双视图、`hub_bookmarks_v1` 收藏、阅读器 `‹ 上一门 / 下一门 ›`（快捷键 `[` / `]`） | ✅ 已完成 |
| **Phase 18** | **Editorial Atelier 数字精装书房创意重设计** | `prompts/creative_editorial_ui_prompt.md`、宣纸点阵/深夜炭墨双主题、衬线+无衬线+等宽排版、期刊跨页 Hero + 精装推荐书封（换一册/随机翻一册）、SVG 单线图标 + 书脊压痕 + 朱红收藏折角丝带、**第 3 视图「▥ 实体书脊书架全景」** | ✅ 已完成 |
| **Phase 19** | **取消独立「官网总站」栏目，将官网直链全部收拢到各课程内** | 移除顶栏/侧栏/Hero/阅读器中的 `downloads.html` 独立入口并清理该文件；31 门原生课正文顶部直插核实 `https://` 官网链接并重编译（另 2 门原本已内置），17 门镜像课保留在阅读器「配套与官网 ▾」内 | ✅ 已完成 |
| **Phase 20** | **门户移动端 H5 全面屏适配 + 新增《移动端 H5 与微信 H5 开发实战》（第 66 门）** | `viewport-fit=cover`、`100dvh`、`env(safe-area-inset-*)`、16px 防 iOS 聚焦放大、横向滑动筛选栏、`mobile-h5-course`（20 课 + 2 附录 + `h5_rem_vw_calc.html` 换算器） | ✅ 已完成 |
| **Phase 21** | **实用英语升级为真正零基础起步（从 26 字母 → 30 课）** | 新增「阶段零」（26 字母大小写/易混/元辅音、名称音 vs 拼读音、自然拼读 Phonics、键盘符号缩写、50 生存词与第一句话）+ 离线点读与配对测验 `alphabet_phonics_lab.html` | ✅ 已完成 |
| **Phase 22** | **内置全 7 套主题（A–G）+ 4 种布局 + 字体/字号/密度设置中心** | `⚙ 设置` 实时切换 `A~G` 7 套视觉主题（默认 `G` 明亮流体玻璃 / 夜间 `E` 极光液态玻璃）、4 种布局（`卡片 / 分栏 / 书脊 / 列表`，`分栏` 含右侧章节实时预览）、无衬线/衬线字体、字号、简洁/详细密度及顶部欢迎栏开关（`hub_prefs_v1` 持久化并纳入备份） | ✅ 已完成 |
| **Phase 23** | **新增《公司财务与创业财税》《半导体芯片开发、FPGA 与开发板》** | `prompts/finance_chip_dev_prompt.md`、`company-finance-accounting-course`（24 课 + 2 附录 + 盈亏平衡/现金流跑道计算器）、`semiconductor-chip-dev-course`（24 课 + 2 附录 + 逻辑门半加器仿真与开发板选型器），新增 `founder-finance` 路线 | ✅ 已完成 |
| **Phase 24** | **新增《车载互联投屏开发：Android Auto / CarPlay / CarLife+ / HiCar》** | `prompts/car_projection_course_prompt.md`、`car-projection-dev-course`（22 课 + 2 附录 + 四大生态对比与选型器），并入 `mobile-client` 路线，严守官方文档与行车安全合规红线 | ✅ 已完成 |
| **Phase 25** | **全站完整度审计：新增 3 门零基础地基桥接课 + 深度升级 6 门最薄弱原生课** | `prompts/foundation_deepening_prompt.md`、新增 `cli-terminal-shell-foundation` / `cs-math-logic-foundation` / `electronics-circuits-foundation`（各 24 课 + 2 附录 + 互动工具）并接入路线图；深度扩写 `learning-pkm` / `cybersecurity-privacy` / `workplace-comm-ppt` / `personal-finance-tax` / `data-analysis-excel-bi` / `company-finance-accounting` | ✅ 已完成 |
| **Phase 26** | **全站 72 门课程命名校订 + 全覆盖前置基础标注与一键跳转** | 校订 11 门课程标题与 1 条路线名（如“电工基础”→“低压电子电路基础”、“体态矫正”→“体态优化”、“流行唱歌”→“流行演唱”、“变现”去标题党等）；全部 72/72 门课写入 `prereq_level`（零基础 33 / 需先修 21 / 进阶 18）、`prereq_note` 与可跳转 `prerequisites`，并在卡片角标、分栏预览、列表与阅读器抽屉内展示 | ✅ 已完成 |
| **Phase 27** | **新增《Kotlin 零基础到精通》《JNI 与 Android NDK 跨语言开发》** | `prompts/kotlin_jni_course_prompt.md`、`kotlin-zero-to-job`（26 课 + 2 附录 + 语法/协程对照器，标`零基础`）、`jni-ndk-course`（24 课 + 2 附录 + 签名生成器，明确标`进阶`与 Java/Kotlin/C/C++ 前置），接入 `mobile-client` 路线 | ✅ 已完成 |
| **Phase 28** | **新增 17 门社会紧缺技术、产业职能与去泡沫前沿科技课程（74 → 91 门）** | `prompts/society_hightech_17_prompt.md`、P0 六门（Rust/K8s-SRE/PyTorch-RAG/鸿蒙-Flutter/FFmpeg-WebRTC/SecOps 均配离线工具）、P1 六门（数仓/MQ-ES/PLC-新能源/汽车电子-智驾/合同知识产权合规/PMP 敏捷与技术售前）、P2 五门（CV 与具身/Blender-OpenXR/Wasm-边缘/量子去泡沫/生物信息与双碳 ESG），新增 3 条路线（共 22 条） | ✅ 已完成 |
| **Phase 29** | **新增 14 门 Transformer/HF、AI 核心栈、软件内功与社会刚需课程（91 → 105 门）** | `prompts/ai_eng_life_14_prompt.md`、纠偏“transform框架”→`Transformer + Hugging Face transformers`、新增 6 门 AI 核心（含自注意力矩阵演示器）、4 门软件内功（含 API 协议选型器/正则测试器/像素着色器实验台）、4 门刚需通识（供应链精益/非暴力沟通谈判/急救与睡眠科普/写作与独立出海 IP），新增 2 条路线（共 24 条） | ✅ 已完成 |
| **Phase 30** | **新增《OpenGL 与 OpenGL ES》《蓝牙与 Wi-Fi（含 Android 专题）》+ 5 域 × 29 精细分类重构** | `prompts/opengl_bt_wifi_taxonomy_prompt.md`、`opengl-es-graphics-course`（22 课 + 2 附录 + 状态机速查器）、`bluetooth-wifi-wireless-course`（24 课 + 2 附录 + Android 12+ 权限/GATT 串行队列/Wi-Fi API/P2P 专题 + 选型器）；全站重分为 **5 大顶级域 × 29 个精细子分类（每类 2–5 门）**、新增 `graphics-3d-xr` 路线（共 25 条）与全套 29 枚专属 SVG 图标 | ✅ 已完成 |
| **Phase 31** | **全站深度审计修复：90 处坏链清零、107/107 路线闭环与 5×37 超细分类** | `prompts/audit_closure_refine_prompt.md`、自动修正 27 份 `book.md` 内全部 90 处跨课程相对坏链并重编译（坏链 **`0`**）、补齐 `blockchain-web3-course` 路线闭环（**`107/107`**）、补齐 20 门早期课 `version_baseline` / `verified_date`、清理正文/文档旧数字、升级为 **5 大域 × 37 个超精细子分类**与 37 枚 SVG 图标 | ✅ 已完成 |
| **Phase 32** | **新增《Oracle 数据库零基础到企业级实战：23ai / 19c 与 PL/SQL》** | `oracle-database-course`（24 课 + 2 附录 + Oracle/MySQL/PG 三库 SQL 差异对照器），归入 `dev-db-mq` 并接入 `java-backend` 路线，重点纠偏 CDB/PDB、空字符串即 NULL、绑定变量与 RMAN 备份 | ✅ 已完成 |
| **Phase 33** | **顶级域拆分为 8 大独立门类（生活/财务/AI/硬件/商业各自独立）** | 拆分为 **8 大独立顶级域 × 37 子分类**：`起步与通识`(8)、`编程与工程`(38)、`移动·图形·游戏`(13)、`AI 与数据`(13)、`硬件与硬科技`(11)、`商业·产品·创作`(9)、`财务与法务`(3)、`生活与艺术`(13)；同步更新 25 条路线图分组与 `build_catalog.py` 统计口径 | ✅ 已完成 |
| **Phase 34** | **5 组跨语言/跨生态耦合课程彻底拆分（108 → 114 门）** | 保留原有 slug/进度键零丢失，新增 `java-core-se-course`、`mybatis-plus-orm-course`、`typescript-language-course`、`maven-gradle-build-course`、`flutter-dart-course`、`javascript-core-course` 6 门独立课，并更新原 5 门配对标题、前置链与路线图，**0 坏链 · 114/114 闭环** | ✅ 已完成 |
| **Phase 35** | **全站前置基础统一透出 + 4 门拆分课内页 `# H1` 同步** | 在 `hobby_book_builder.py` 单一数据源注入 `.prereq-card` 并全量重编 **97/97 原生课**（含级别徽章、基线、核验日期与一键跳转先修课链接）；门户阅读器顶栏新增 `#readerPrereqBtn` 覆盖 **114/114 门课**（含 17 门只读镜像课）；同步 4 门重定位拆分课 `course.json` / `# H1` 与姊妹课拆分导航 | ✅ 已完成 |
| **Phase 36** | **服务端后端全阶大补全（零基础 → 业务实战 → 高并发分布式深入，114 → 122 门）** | 新增 2 个精细分类（`dev-backend-arch` / `dev-distributed-perf`，共 **8 域 × 39 类**）、1 条旗舰路线 `server-backend-mastery`（共 **26 条**）及 **8 门高密度服务端课程 + 8 个离线互动工具**：`backend-zero-to-first-api`（零基础导论）、`auth-security-iam-course`（Session/JWT/OAuth 2.1/OIDC/RBAC/Passkey）、`nosql-storage-sharding-course`（MongoDB/S3・MinIO/时序/向量/分库分表）、`backend-business-patterns-course`（支付对账/异步任务/Webhook/流式导出/UTC/多租户）、`high-concurrency-net-io-course`（TCP/TLS 1.3/HTTP/3/epoll/Netty/io_uring）、`distributed-systems-consensus-course`（CAP/Raft/锁/Outbox・Saga・TCC/幂等限流熔断）、`backend-perf-troubleshooting-course`（OTel/火焰图/ZGC/pprof/慢 SQL/eBPF/复盘）、`cloud-arch-iac-finops-course`（VPC/DNS/CDN/LB/Terraform/3-2-1 容灾/FinOps） | ✅ 已完成 |
| **Phase 37** | **新增 Adobe 核心全家桶（PS / AI / PR / AE）与剪映 / CapCut（122 → 127 门）** | `prompts/adobe_jianying_prompt.md`、新增精细分类 `biz-adobe-editing`（共 **8 域 × 40 类**）与路线 `video-design-creator`（共 **27 条**）；落地 5 门双端快捷键 + 正版/字体版权红线 + 免费替代专精课与 5 个离线工具：`adobe-photoshop-course`、`adobe-illustrator-course`（纠偏矢量 AI vs 人工智能）、`jianying-capcut-course`、`adobe-premiere-pro-course`、`adobe-after-effects-course` | ✅ 已完成 |
| **Phase 38** | **新增模具、五金、CNC 数控加工与实用强电电工（127 → 131 门）** | `prompts/mold_hardware_electrician_prompt.md`、新增精细分类 `hw-mold-elec-mfg`（共 **8 域 × 41 类**）与路线 `mold-hardware-electrician`（共 **28 条**）；明确区分强电（220V/380V 特种作业证 + LOTO）与弱电 MCU，落地 4 门实业课 + 4 个离线工具：`mold-injection-stamping-course`、`hardware-fasteners-metal-course`、`cnc-machining-cad-cam-course`、`electrician-strong-current-course` | ✅ 已完成 |
| **Phase 39** | **全站多余小字精简 + 新增《ComfyUI 零基础到商业节点工作流》（131 → 132 门，突破 4,000 课！）** | 精简门户与 114 门原生 HTML 壳层多余小字；新增 `comfyui-workflow-mastery`（24 课 + 2 附录 + 节点数据流与显存选型模拟器），覆盖 `.safetensors` 安全红线、Flux/SDXL/LoRA/ControlNet/IP-Adapter、电商换背景、视频节点流与 API 批跑 | ✅ 已完成 |
| **Phase 40** | **A→B→C 全面提质进阶（132 → 140 门 · 深层检索 · 升级体检 · 后端参考工程）** | **A 提质**：给 16 门最薄核心课补充可直接运行的代码实验室 `附录 C` 并补齐 3 门课缺失的第 2 道自测；**B 门户加固**：严格区分 `先学：`（必填）vs `顺手看：`（零基础可选）并全量重编 **123/123** 原生课；标清 `java-mybatis-handbook` 老合集定位；`build_catalog.py` 新增正文高频术语索引（`520.7 KB`）；`verify_hub.py` 集成坏链/重复 ID/泄漏/小工具 JS/路线闭环/DAG 环路全自动检查；**C 扩新+实战**：新增 **8 门新课 + 8 个互动工具**（AutoCAD+SolidWorks / MCP・A2A+Evals / Ollama・vLLM・SGLang / 达芬奇+LR / Kafka 深度 / ES・OpenSearch / CI・CD+Ansible / SQLite 本地优先）及零依赖可运行工程 **`projects/backend-auth-outbox-starter/`**（8/8 断言通过） | ✅ 已完成 |
| **Phase 41** | **新增《AI 视频角色一致性、换装与动作复刻实战》（140 → 141 门）** | `ai-video-consistency-course`（22 课 + 2 附录 + 分镜提示词生成器与抽卡自检器），覆盖定妆三视图锁脸、衣服/裤子/鞋色版材锚点、IP-Adapter/LoRA 与 Mask 局部换装、I2V 首尾帧与 DWPose 动作复刻、单一运镜与双人正反打防串脸、去 AI 塑料感剪辑与肖像合规红线 | ✅ 已完成 |
| **Phase 42** | **全站 141/141 门课程注入“老师傅压箱底”绝招与随身工具箱** | `prompts/master_craftsman_tips_prompt.md`、`MASTER_TIPS_PLAN.md`；逐门定制 **423 条一线避坑/提效绝招 + 423 件随身工具**（零万金油水话）：全部 **124/124 原生 HTML** 末尾新增专属章节并重编；**17 门只读镜像课** 严格不改原文件，通过阅读器 `配套 ▾` 与 `分栏` 预览视图完整呈现（保持默认卡片网格极简清爽） | ✅ 已完成 |
| **Phase 43** | **17 门镜像副本内页注入可折叠「本课资料 · 老师傅」浮窗 + 顶栏更名** | `scratch` 原目录严格零写入；在 `scripts/sync_courses.py` 新增幂等 `inject_meta_panel()`，仅向 `E:\ZeroToJobHub\courses\` 内 **17/17 门镜像副本**注入零冲突亮暗自适应 `ZTJH_META_PANEL` 浮窗（含前置跳转、老师傅绝招、随身工具箱、独立演示页与官网直链），二度运行 `meta_panels_patched=0` 完全幂等；门户顶栏 `配套 ▾` 更名为更直白的 **`本课资料 ▾`** | ✅ 已完成 |
| **Phase 44** | **新增 Android 与 iOS 自定义 View 双专精课（141 → 143 门）** | 新增 `android-custom-view-course`（26 课 + 2 附录 + `MeasureSpec` 推演器：三大流程 / 事件分发 / 滑动冲突 / `Canvas`/`FontMetrics` / Compose 自定义 `Layout`・`Canvas`）与 `ios-custom-view-course`（26 课 + 2 附录 + `frame/bounds/anchorPoint` 模拟器：`UIView`・`CALayer` / 离屏渲染 / `CAShapeLayer` / `hitTest` 扩热区 / SwiftUI `Shape`・`Canvas`・`Layout`），均自带可运行代码与老师傅绝招并接入 `mobile-client` 路线 | ✅ 已完成 |
| **Phase 45** | **全站 143/143 门课程升级「老师傅压箱底真传手册 v2」并全部正文末尾直出** | 升级 `prompts/master_craftsman_tips_prompt.md` 与 `MASTER_TIPS_PLAN.md`（v2）；保留原有 429 条绝招与 429 件工具，逐门补齐定制 **143 份翻车复盘 & 救火顺序 + 143 句老手工具组合口诀 + 143 个「一招验真」带徒自检**（合计 **1,287 项定制干货**）；`126/126` 原生 HTML 重编直出 4 段式章节；`scripts/sync_courses.py` 幂等向 **17/17 门镜像副本**正文末尾注入可见亮暗自适应 `ZTJH_MASTER_END`（3 门 JS 重写 `<main>` 的动态镜像置于 `</main>` 外防清空，二次运行 `0` 变动，`scratch` 零写入）；同步更新 `本课资料 ▾`、`分栏` 视图与 `verify_hub.py` 强校验 | ✅ 已完成 |
| **Phase 46** | **全站深度体检与全套修复扩容（143 → 145 门 · 44 子类 · 3 套实战工程）** | **P0 全清**：修复 134 门 `app.js`/`ZTJH_META_PANEL` 原始 `**` 泄漏、49 门原生 TOC 与 4 门阶段标题 `**` 泄漏（`strip_badges()`）、29 个独立小工具嵌套 `<!doctype>` 与全局 CSS 泄漏（`normalize_widget_html()` + 全部补齐深色模式）、失效 `expandedTracks` ID、`.extras-menu` `max-width`、`Esc` 与浏览器后退关闭阅读器、搜索检索老师傅内容 + 防抖、`heroQuickList` 4 颗直达；**P2 分类重构**：`dev-db-mq` 拆为 3 类、`dev-java` 拆为 2 类（**8 域 × 44 类**），`hw` 更名 `硬件与前沿科技`，`biz-adobe-editing` 补达芬奇/LR，`mq-search-distributed` 标清全景速览，补齐最后 16 门 `official_links`（**145/145**），5 条长路线加 `coreCount` 区分必修/选修；**P1/P3 扩厚**：为 14 门软件课补齐多行 `<pre>` `附录 C`，新增 **`n8n-dify-coze-workflow-course`** 与 **`web-security-owasp-lab-course`**（含防御合规红线与 2 个主题自适应小工具）及零依赖 **`projects/ai-rag-eval-starter/`**（**12/12 断言通过**）；**P4 加固**：`search-index.js` 按需懒加载、`serve_hub.py` 补安全响应头、`verify_hub.py` 新增 5 项强回归防线 | ✅ 已完成 |
| **Phase 47** | **新增过年纯娱乐棋牌三件套：扑克 / 字牌 / 麻将（145 → 148 门 · 45 子类 · 29 路线）** | 在 `生活与艺术` 域新增子分类 **`life-board-cards`**（`棋牌/字牌/麻将` + 专属 SVG 图标）与路线图 **`newyear-cards-mahjong`**；落地 3 门纯娱乐、不玩钱、零赌博教学课程与 3 个主题自适应离线小工具：`poker-cards-zero-to-pro`（22 课 + 2 附录 + 牌型对比与家庭纯娱乐积分板）、`zipai-paohuzi-zero-to-pro`（22 课 + 2 附录 + 字牌胡息实时计算器，涵盖大小写/红二七十/绞牌/下比/重跑）、`mahjong-zero-to-pro`（24 课 + 2 附录 + 四大规则对照与安全牌助手，涵盖川麻/广东/长沙红中/国标）；均含老师傅 v2 真传手册与权威来源链接 | ✅ 已完成 |
| **Phase 48** | **小米标准精修 + 新增 Webpack 5 与 React 19 核心专精课（148 → 150 门 · 4,441 课）** | **UI/UX 精修**：移除 `file://` 提示栏与冗余文案、全 7 套主题对齐 Token 与 `color-scheme` + 暗色细滚动条、修复硬编码蓝阴影与脏青渐变、统一胶囊圆角与 `400/600/700` 字重、默认开启深浅联动 `syncTheme`、修复 `html.reading` 双滚动条、升级 `本课资料` 为右侧双 Tab 滑出抽屉（`资料 & 官网` / `老师傅真传`）、修复 `中国麻将` 等原生课 `scroll-margin-top`/瞬间定位/隐身圆形 `↑` 按钮与 `.badge-opt` 深色样式、默认折叠 45 子分类芯片并新增 `全部/在学/未开始/已学完` 筛选、`hub_history_v1` 真实最近阅读、去重 Hero 课数、优化 `路线`（隐藏 Hero、取消等高拉伸与悬空 `→` 箭头）与手机 `390×844` 两排顶栏/单行 `<select>`/单行 Toast；**新增 2 门课**：`webpack-build-course`（24 课 + 2 附录 + 流水线模拟器）与 `react-core-course`（26 课 + 2 附录 + Hooks 推演器），接入 `frontend-miniprogram` 路线（`coreCount=8`）并衔接 `react-nextjs-echarts-course` | ✅ 已完成 |
| **Phase 49** | **新增《AI 直播与数字人实战》（150 → 151 门 · 4,463 课 · 97 工具）** | 落地 `ai-livestreaming-course`（22 课 + 3 附录 + 选型/延迟/合规自检器 + 可运行弹幕防注入/违禁词双闸门 `附录 C` + 老师傅 v2 真传手册），严格坚守肖像/声音授权、AI 显式标识、拒绝无人录播黑科技与《广告法》红线，接入 `biz-media` 分类与 `creator-english-live` 路线 | ✅ 已完成 |
| **Phase 50** | **新增《BTC / 以太坊 / 波场原理与出圈真相（纯科普版）》（151 → 152 门 · 4,481 课 · 98 工具）** | 温和纠偏 `TC` → `BTC`（比特币 / Bitcoin），落地 `btc-eth-tron-principles-course`（18 课 + 2 附录 + 三链交互对比器 `chain_compare_lab.html` + 老师傅 v2 真传手册），大白话讲透账本/哈希/PoW-PoS-DPoS/智能合约/Gas/TRC-20 能量带宽与出圈原因；严守零投资建议、中国内地虚拟货币交易禁止红线及反诈提示，接入 `sci-web3` 分类与 `frontier-industry-panorama` 路线 | ✅ 已完成 |
| **Phase 51** | **全仓深度代码体检修复 + 移除本地服务与 `185.89 MB` 冗余文件** | 删除 `start.bat`、`start.ps1`、`scripts/serve_hub.py`、`cover-generations/`（`185.89 MB`）及 5 份过时阶段文档，并写入 `.gitignore`；修复 12 门镜像浮窗遮挡返回顶部（`bottom:74px`）、手机端侧栏全高防遮挡、双清除按钮、备份导入校验与内存同步、`storage` 跨标签监听、阅读器 iframe 快捷键、分栏防双渲染、表格反引号竖线、15 门课 1 级嵌套列表、`data-copy` 兜底、4 处路线前置倒置 + 7 条长路线 `coreCount`、`backend-auth-outbox-starter`（越权 Outbox / `scrypt` 锁 / 非法数字崩溃 → 11/11 PASS）、`taskhub-fullstack` 用户名小写与安全头、`ai-rag-eval-starter` 真实 BM25 排序（12/12 PASS）；升级 `verify_hub.py` 与同步全部 4 份核心文档 | ✅ 已完成 |
| **Phase 52** | **门户 UI 升级：深色动漫科技主题 + 8 域封面横幅** | 新增默认主题 **H · 暗夜竞技场**（深色游戏 UI 风：紫/青低饱和点缀、几何切面、细描边），主题总数 7 → **8**；`assets/covers/` 落地 8 大域封面横幅 `cover-<group>.jpg` + 深色几何背景 `bg-dark.jpg`（本地离线 JPG，已压缩至合计约 1 MB）；卡片视图与分栏详情按 `group` 映射接入封面横幅；修复两处前端问题：CSS 背景图相对目录解析导致的 `assets/assets/covers` 重复路径、flex 列容器内封面横幅被收缩到 2px（补 `flex-shrink:0`）；4 种布局（卡片/分栏/书脊/列表）与主题切换、阅读器开关在浏览器回归通过，`node --check assets/app.js` 通过 | ✅ 已完成（当前环境 `scratch` 只读源目录不可见，verify 第 6 项环境性跳过；课程正文与既有打卡/抽屉/路线逻辑零改动） |
| **Phase 53** | **独立拆分新增《国内电商》与《跨境电商》双专精课（152 → 154 门 · 46 子类 · 31 路线）** | 保留原有 `ecommerce-zero-to-pro` 电商通识总览并补双向导流，新增独立子分类 `biz-crossborder`（与 `biz-ecom` 国内电商彻底分开，配专属地球图标）及 2 条独立路线 `domestic-ecommerce-path` / `cross-border-ecommerce-path`；落地 `domestic-ecommerce-course`（26 课 + 2 附录 + 国内五大平台退后净利/保本 ROI 推演器，覆盖淘系/拼多多/京东/抖音/小红书/视频号/私域财税与打假防御）与 `cross-border-ecommerce-course`（26 课 + 2 附录 + 跨境单品利润/体积抛重/保本 ACOS 计算器，覆盖 Amazon FBA/PPC/TikTok Shop/Shopee/Temu/Shopify/专利 TRO/CE-EPR-FCC-CPC/9810 与合规结汇），均自带老师傅 v2 真传手册与官网直链 | ✅ 已完成 |
| **Phase 54** | **修复左侧导航栏展开后无法收缩 Bug + 全站 27 门空心课彻底补厚清零** | 修复 `assets/app.js` 侧栏渲染写死 `expandedTracks.has(t.id) || activeTrack === t.id` 导致二次点击分类与点「收起」无法收缩的 Bug，并支持直接点 `▸` 箭头切换折叠与主区芯片联动；全面修复全站全部 27 门含真正空心课的原生课程（共消灭 174 节空心课，含 Java SE / JS / TS / Maven-Gradle / SQLite / Kafka / ES / CI-CD-Ansible / Flutter / MyBatis-Plus / 达芬奇-LR / iOS & Android 自定义 View / Transformer / vLLM / MCP-Evals / React 19 / OWASP 等），逐课补齐大白话类比、可运行代码命令、避坑点与随堂自测并全量重编，`courses/` 扩厚 +1.93 MB 至 `39.56 MB` | ✅ 已完成 |
| **Phase 55** | **新增逆向原理、桌面软件取证与移动 App 安全加固系列（3 门 · 70 课 · 3 工具 · 含同步编译 7 门基础拆分课至 164 门）** | 落盘优化提示词 `prompts/reverse_engineering_defense_prompt.md`；在 `dev` 域新增独立子分类 `dev-reverse-sec`（`二进制分析、恶意取证与逆向防护`，共 **8 域 × 47 类**）与专属路线 `reverse-binary-defense`（从零基础起步，共 **32 条**）；落地 3 门严格守法合规、零基础到深入递进课程及 3 个主题自适应离线工具：`reverse-engineering-zero-foundation`（22 课 + 2 附录 + 名词/魔数/大小端实验台）、`desktop-binary-analysis-defense-course`（24 课 + 2 附录 + PE/ELF/Mach-O 防护与 YARA 生成器）、`mobile-app-analysis-hardening-course`（24 课 + 2 附录 + APK/IPA 解剖与 OWASP MASVS 自检器），同步编译已就绪的 7 门基础拆分课并重建 `catalog.js`/`search-index.js` | ✅ 已完成 |
| **Phase 56** | **全站代码审计修 Bug + 7 门零基础/拆分补课 + 28 门薄弱课全量补厚 + 32/32 路线零基础闭环 + 品牌 Logo 图标套件** | 落盘提示词 `prompts/full_audit_beginner_closure_logo_prompt.md`；**代码与小工具修 Bug**：修复 `app.js` 默认主题 `g→h` 首屏闪变、封面兜底回退、空筛选提示与「零基础直达」按钮激活态/防空轨、`.level-chips`/`.status-chips` 桌面与手机 Flex 排布、`sync_courses.py` Python 3.11 f-string 语法错、`verify_hub.py` 跨用户兼容及增强型公式/小工具转义回归防线、`build_catalog.py` 消除 139+ 封面 404、`hobby_book_builder.py` 完整离线 LaTeX 块/行内公式渲染（含 `\Longleftrightarrow`/`\Delta`/`\text{}`/`$O(n)$`/`$p=90\%$` 全清零）与全站课程 Favicon 注入、`git_rescue_sim.html` HTML 未转义吞占位符 Bug 与 `css_layout_lab.html` Grid 对齐失效 Bug；**新增与拆分 7 门课 + 7 工具**：`programming-zero-primer` / `git-zero-to-pro` / `sql-zero-to-pro` / `css-modern-layout-course` / `android-app-zero-to-pro` / `harmonyos-arkts-course` / `ai-ml-zero-foundation`，并把 **28/28 门偏薄讲义全部补厚**至 `>200` 字/课（消灭全部单句提纲课）；**全路线闭环**：**32/32** 全从 `零基础` 起步零倒置；**品牌 Logo**：设计生成并接入 `assets/logo.svg`、`logo-512.png`、`logo-192.png`、`favicon-32.png`、`favicon.ico` | ✅ 已完成 |
| **Phase 57** | **补齐蓝队取证与逆向安全求职全栈 5 大拼图（164 → 168 门 · 48 子类 · 4 套实战工程）** | 新增独立子分类 `dev-dfir-crypto`（`Windows 取证、流量抓包与实用密码学` + 专属锁形图标，全站 **8 域 × 48 类**），升级 `reverse-binary-defense` 路线为 7 门求职闭环（`coreCount=5`，零基础起步）；落地 4 门核心实战课 + 4 个主题自适应离线工具：`windows-internals-dfir-course`（24 课 + Event ID 速查与应急向导）、`wireshark-network-forensics-course`（24 课 + Wireshark 过滤器生成器）、`applied-cryptography-encoding-course`（24 课 + 编码转换与算法特征速查台）、`python-sec-automation-course`（24 课 + DevSecOps CI 安全门禁生成器）；并在 `projects/` 新增第 4 套零依赖可运行求职作品集工程 **`projects/binary-app-auditor/`**（PE/ELF/Mach-O/APK 魔数/熵值/RWX/Zip-Slip/脱敏密钥审计 + JSON/Markdown 报告与 CI 门禁退出码） | ✅ 已完成 |
| **Phase 58** | **补齐 DBI/Frida 防御认知 + 市场主流多形态软件分析、固件审计与 GitHub REA 协同工作流（168 → 169 门 · 4,889 课）** | 为 `mobile-app-analysis-hardening-course` 扩充 2 节合规 DBI/Frida 观测与防插桩架构课（24 → 26 课）；新增旗舰进阶课 **`modern-re-ecosystem-rea-course`**（24 课 + 2 附录 + 离线工具 `modern_re_selector.html` 路由决策器），系统覆盖 `.NET/IL/NativeAOT`、`Java JAR`、`Electron/ASAR`、`PyInstaller/Nuitka`、`WebAssembly`、嵌入式/IoT 固件（`Binwalk`/`Unblob`/`QEMU`）、`BinDiff` 二进制差分、`libFuzzer/ASan` 防御左移、符号执行/污点分析概念、`HAR` 脱敏审计及 GitHub 开源 **REA（`morluto/rea`）** 本地 MCP/CLI 证据驱动工作流；`reverse-binary-defense` 路线升级为 8 门全栈闭环 | ✅ 已完成 |
| **Phase 59** | **Android 课补 Kotlin / Java 双写法 + 构建课补 Groovy DSL / Kotlin DSL 双写法（169 门 · 4,889 课不变 · 附录 332 → 335）** | 给 `android-app-zero-to-pro` 新增 **附录 C《Android 里 Kotlin 写法与 Java 写法逐项对照》**（20 场景速查表 + Activity 骨架 / findViewById 与点击 / 线程与协程 / data class / 单例 / Room DAO / Compose 只能 Kotlin / 6 条互操作规则 / kapt-vs-KSP 编译配置 / 迁移决策，附双击对照代码块）与 **附录 D《Android 工程的 Gradle 双写法：build.gradle.kts 与 build.gradle 全套配置》**（`settings` / 根 build / 模块 build / `gradle.properties` / 版本目录 五个文件的取舍 + `settings` 与根 build 逐块双版本 + 模块 build 全文双版本 + 13 项差异表 + 签名 / flavor / packaging 三处翻车点 + 老式 `buildscript`/`apply plugin` 历史写法对照），以及 **附录 E《AOSP 构建与启动脚本三件套：Android.mk、Android.bp、init.rc》**（三者身份与解析器对照 + `Android.mk` 五步骨架/五种构建目标/预编译 APK 全文 + `Android.bp` 类型与属性对照/`select()` 条件编译/`bpfmt` + `androidmk` 迁移与 8 处手改点 + `init.rc` 服务块全文写法/触发时机表/新服务完整 5 步（含 `.te` 与 `file_contexts`）/`avc: denied` 三段读法 + 编译验证命令 + 15 条现场坑）；给 `maven-gradle-build-course` 新增 **附录 C《Groovy DSL 与 Kotlin DSL 逐块对照》**（同一 JVM 模块全文双版本 + 19 项差异表 + `ext` vs `extra` + `settings` 对照 + 版本目录 + 迁移 7 步 + 何时仍用 Groovy），原「附录 C 模板」顺延为 **附录 D**；两课 TOC 分组、`TOTAL` 进度总数（26→28 / 22→23）、`N 节` 计数、页内标题与 `course.json`/`courses.manifest.json` 标题计数同步；重跑 `build_catalog.py`（169 门 / 4,889 课不变，search-index 7,544 标题）；**其中附录 E 后经用户纠正已从应用课移出，改放 Framework 课（见 Phase 60）** | ✅ 已完成 |

| **Phase 60** | **AOSP 构建/启动脚本三件套移入 Framework 课（Framework 11 → 12 附录）+ 回滚后恢复应用课附录 C/D** | 按用户纠正，把 `Android.mk` / `Android.bp` / `init.rc` 从 `android-app-zero-to-pro` 整块移出（删 `### 附录 E` 至「老师傅压箱底」之间的 md、删 `<article id="lesson-29">` 与对应 TOC 项，`TOTAL` 29→28、`toc-count` 5→4、标题「24 课 + 5 附录」→「24 课 + 4 附录」，`course.json` 与 `courses.manifest.json` 同步），改写为 **`android-framework-course` 附录十二《AOSP 构建与启动脚本三件套：Android.mk、Android.bp、init.rc》**（10 节：三者身份对照 / Android.mk 五步骨架+五种构建目标+预编译 APK / Android.bp 类型与属性对照+`select()`+`bpfmt` / 两写法逐行对照表 / `androidmk` 迁移与 8 处手改点 / init.rc 服务块+触发时机表+关键字表 / 新服务完整 5 步（含 `.te` 与 `file_contexts`）/ `avc: denied` 三段读法+`audit2allow` / 编译验证命令 / 15 条现场坑+自测 3 问）；改该课自有构建器 `scripts/build_html.py` 8 处（新增 `build_md`→`BUILD_MD_HTML` const、`parse_all` 元组、断言、全书连读 banner、`buildscripts` 路由、顶部「构建/启动脚本」按钮、hero 文案一至十二）并重跑 `python build_html.py`（`722,927 bytes`，Basics=20 / Stages=11 / Lessons=70 / LC=150 / IQ=100 全断言通过）；另修窄屏把 `Android.mk` 折断的问题（原 5 列表格改为 4 条要点列表）、`<title>` 与 hero「11 附录」统一为 12，`courses.manifest.json` 的 `meta_tag` 同步为 `20基础+70主修+12附录`；**同期发现用户本地回滚把应用课附录 C（Kotlin vs Java）与 D（工程级 Gradle 双写法）、Gradle 课附录 C（Groovy vs Kotlin DSL）一并回退**，用 `chunks/` 内原文重渲并二次插入恢复：应用课回到 **28 节（24 课 + 4 附录）**、`TOTAL=28`、TOC 附录 4；Gradle 课回到 **23 节（20 课 + 3 附录 + 模板速查）**、`TOTAL=23`、附录 D 模板补回 Groovy `build.gradle` 版；两课正文大标题与 `course.json` 计数同步，`build_catalog.py` 重跑（169 门 / 4,889 课，`45.02 MB`，search-index `684.2 KB` / `7,545` 标题） | ✅ 已完成 |

| **Phase 61** | **新写附录补逐行注释（Kotlin/Java、Gradle 双写法、mk/bp/rc）** | 用户反馈「代码和配置看不懂」，给四处新增附录的每段代码逐个补中文行内注释：应用课附录 C（Activity 骨架、点击、线程/协程、data class、单例、Room×2、kts 依赖）、附录 D（settings×2、根 build×2、老式 buildscript、app/build 全文×2、签名×2、flavor×2、packaging×2、gradle.properties、libs.versions.toml）、Gradle 课附录 C（JVM 脚本×2、ext/extra、settings×2、toml）、Framework 课附录十二（预编译 APK 的 mk、bp 主块、android_app_import、select 块、`.te`）；另把附录十二首表 5 列改回要点列表（窄屏会把 `Android.mk` 折断）并同步 project md、重跑 `build_html.py`（724,746 → 725,1xx bytes，断言全过）与 `build_catalog.py` | ✅ 已完成 |
| **Phase 62a** | **新增金融知识与宏观/资产配置双专精课 + 身份文档全面同步（169 → 171 门 · 49 子类 · 33 路线）** | 全面更新 `AGENTS.md` 与 `prompts/mentor_persona.md`（补齐金融通识、169→171 门漏写领域、逆向/金融/棋牌/医疗安全红线）；升级 `finance` 域为 `金融、财税与法务` 并新增独立子分类 `fin-macro-invest`（专属趋势折线图标）及路线 `finance-literacy-path`（零基础起步）；落地 2 门零荐股纯科普课程 + 2 个暗黑自适应离线模拟器：`finance-macro-economics-course`（24 课 + 2 附录 + 复利/定投/通胀购买力缩水模拟器）与 `asset-allocation-investing-basics`（24 课 + 2 附录 + 四笔钱配置/最大回撤/房贷对比器）；同步编译新课、重建目录索引与 `index.html` 静态数字 | ✅ 已完成 |

| **Phase 62b** | **逆向工程实战线补齐（Android / Windows 两门实验课）+ 五级阶梯路线（171 → 173 门 · 34 路线）** | 按用户「逆向 app 和电脑端软件、新手看得懂、零基础到深入」的要求：先写 `REVERSE_ENGINEERING_TRACK_PLAN.md`（现状盘点、缺口、五级阶梯、名词四层表、2026 技术地图、REA 模型选型、验收标准）；新增 `android-reverse-engineering-lab`（24 课 + 2 附录：aapt2/jadx/apktool/smali/Frida/objection/mitmproxy/查壳认知/毕业报告）与 `desktop-reverse-engineering-lab`（24 课 + 2 附录：PE/x64dbg 三类断点/Ghidra 与 IDA/.NET/Electron/PyInstaller/Go/壳/正向加固）；两门课均以自建程序为靶子、代码块全带中文注释、零外链；生成两张明亮日系动漫无人物封面并接入；manifest 新增 roadmap `reverse-engineering-five-steps`（7 步，必修 5） | ✅ 已完成 |

| **Phase 63** | **全站视觉系统 v4 重写 + 页面骨架重构 + 新增「今日」工作台视图（174 门 · 5,005 课）** | 新建 `assets/styles.v4.css`（约 1,090 行）作为唯一主样式（旧 `assets/styles.css` 原样保留可一键回滚）：4px 基数间距 `--s1..--s7`、圆角 8/14/20/22/26、`--accent:#5b6cf5` + `--accent-2:#ff9dc2` + `--accent-3:#4fd1b5` 三色渐变；新增 `.scene` 场景层（动漫背景图 + 纱幕 + 颗粒，`html` 承载底色、`body` 透明以修复背景被遮住）；顶栏 64px + 分段控件（今日/书架/路线），侧栏改浮动圆角面板；卡片圆角 22、封面 158px；设置面板改双栏（左：主题 / 场景强度；右：布局 / 字体 / 字号 / 密度 / 欢迎栏 / 快捷键 / 数据与备份）。
**新增两张 1600×900 日系动漫背景**（`assets/covers/bg-anime-day.jpg` 校园屋顶云海、`bg-anime-night.jpg` 城市夜景星空，均无人物无文字，各约 190–210 KB），日间主题配日图、夜间主题配夜图，并新增「场景背景强度：清晰 / 柔化 / 关闭」三档（`hub_prefs_v1.scene`）。
**`index.html` 骨架重构**：新增 `<section id="todayRoot">` 今日视图、`◆ 今日 / 书架 / 路线` 三视图切换（`#/today`、`#/shelf`、`#/roadmap` hash 路由）、阅读器顶栏 54px、备份弹窗、环形进度 SVG 渐变。
**`assets/app.js` 新功能**：`renderToday()` 今日工作台（按时段问候 + 中文日期、连续天数 / 总进度 / 已学完 / 收藏四枚指标、继续学习主卡、今日三条任务可打勾（`hub_today_v1`）、28 天学习热力（`hub_days_v1`）、推荐下一门（封面 + 一键进入）、路线进度（前 5 步 + 完成度）、最近阅读）；`setView()` 重写与 hash 路由；新增「清除本机进度」。
**本轮同时修掉**：`body` 实色背景盖住负 z-index 场景层、书架 hero 主卡被拉伸变形、设置面板只显示单栏、今日迷你卡文字横向溢出、路线「看完整路线」按钮溢出、状态筛选胶囊用深色底与浅色主题冲突、主题缩略图夜间四款难区分（加主题色圆点 + 降低蒙层）、页脚写死 `173 门 / 4,989 节` → 已改为 `174 门 / 5,005 节`、`styles.v4.css` / `app.js` 加 `?v=5` 防缓存。**路线视图再升级**：每条路线加完成度进度条、起点高亮、步进卡片箭头与渐变连接线、阶段标签加渐变圆点。截图存档 `docs/upgrade-v5/`（今日上/下、书架、路线、设置、夜间 共 6 张） | ✅ 已完成

**当前实测快照**：
- **总课程**：**180 门**（技术/AI/硬件/制造 **125 门** + 起步/商业产品创作/金融财税法务/生活艺术与娱乐 **55 门**；含 17 门 `scratch` 只读镜像 + 163 门原生课程）
- **总正课**：**5,209 节正课** + 352+ 附录 + **118 个原生离线互动工具 + 10 个镜像部件** + **4 套可运行实战工程**（`taskhub-fullstack` + `backend-auth-outbox-starter` + `ai-rag-eval-starter` + `binary-app-auditor`）+ **1,620 项老师傅 v2 真传条目**
- **分类与路线**：**8 大独立顶级域 × 55 个超精细子分类**，**36 条全从零基础起步学习路线图（180/180 全闭环）**
- **总体积**：`52.34 MB`（`courses/`），`assets/covers/` 含 **180/180 门专属封面** + 8 域兜底横幅 + 2 张日夜背景，`data/catalog.js` **`623.7 KB`**，`data/search-index.js` **`735.2 KB`**（**`8,058`** 标题 + 高频术语，搜索时懒加载）
- **自动化验证**：`python scripts/verify_hub.py` 扫描全站 HTML、`styles.v4.css`、3 份 JS `node --check`、180/180 离线高亮与 `① ②` 序号精确单次注入、零笔记框残留、零外链/零 LaTeX 泄漏/Logo 资产完备/进度键 180/180 唯一/36/36 路线零基础起步零倒置零孤岛。

---

## 二、P0 / P1 / P2 清单状态

- [x] **补充 `.gitignore`**、加固 `assets/app.js` 白名单备份恢复、升级 `AGENTS.md`（157 门原生课与 4 套参考工程防误删红线）
- [x] **纯静态免服务架构**：删除 `start.bat`、`start.ps1`、`scripts/serve_hub.py`、`cover-generations/` 与 5 份过时历史计划文档，升级版 `verify_hub.py`（全站 HTML + `styles.v4.css` + 3 份 JS `node --check` + 高亮/序号精确单次注入 + 零笔记框 + 路线前置零倒置 + 离线公式与小工具回归防线）
- [x] **收藏夹、视觉系统 v4（今日/书架/路线三视图 + 日夜背景）/ 4 种布局 / 手机 H5、懒加载正文术语检索、`Esc`/后退返回原视图、双 Tab 抽屉、174/174 老师傅 v2 真传手册、双层 `① ② ③` 顺序编号、174 门专属封面 + 8 域兜底横幅、专属品牌 Logo 图标套件**
- [x] **文档同步**：`AGENTS.md`、`README.md`、`DESIGN.md`、`PLAN.md` 已全部对齐 174 门纯静态实测口径
- [x] **全站 28/28 门偏薄讲义补厚**：已将剩余 16 门进阶/专题/棋牌原生讲义（`graphics-shader-webgl-course`、`rl-llm-alignment-course`、`data-engineering-warehouse`、`design-patterns-ddd-course`、`regex-compiler-ast-course`、`cv-embodied-ai-course`、`diffusion-image-ai-course`、`pytorch-ai-engineering-course`、`gpu-cuda-triton-infra`、`quantum-computing-intro`、`poker-cards-zero-to-pro`、`automotive-electronics-adas`、`rust-systems-course`、`av-ffmpeg-webrtc-course`、`ai-livestreaming-course`、`mahjong-zero-to-pro`）全部补厚至 `>200` 字/课并重编通过
- [ ] **可选后续扩展（P2）**：如需公开推送 GitHub，清理 `prompts/` 内极少数旧绝对路径引用；可在真实桌面/移动端浏览器做一次视觉与交互终验。

## Phase 64 · 全站升级收尾（2026-12-27 夜间）

- 两门逆向实验课补 `.prereq-card` 前置卡片（零基础可学 + 合法边界 + 工具基线 + 先修课链接），desktop 课完成态键由 `rev_desktop_v1_done` 更正为 `rev_desktop_lab_v1_done` 并同步 manifest。
- 路线 `reverse-engineering-five-steps` 调整步骤顺序（去掉前置倒置），`verify_hub.py` 判定通过。
- Framework 课（自有构建器）补齐统一标准：新增**附录十三「老师傅压箱底：实战绝招与随身工具箱」**（5 绝招 / 工具箱表 / 3 个一招验真 / 6 条翻车复盘，正文源 `courses/android-framework-course/scripts/_master_md.txt`）；构建器 `build_html.py` 增补离线高亮块注入（`_hl_block.txt`）与附录十三渲染、导航 tab、首页入口；重建后页内 `__ZTJH_HL__` / `__ZTJH_ORDER__` / META 面板齐备。
- `python scripts\verify_hub.py` 全绿：**ZeroToJobHub static portal passed all checks**（174 门 / 5,005 节 / 34 路线 / 47.52 MB）。
- 回归截图归档：`docs/upgrade-v5/10-today.png`、`11-shelf.png`、`12-roadmap.png`、`13-framework-master.png`。

## Phase 65 · 双层 `① ② ③` 编号、跑得快专精课与全仓深度审查清理（2026-12-27）

- 新增 `scripts/lesson_order_badges.js`（课内阶段/课时 `①–⑳` 编号）并在门户侧以拓扑排序 `trackSortedCourses` 为子分类内课程加上 `① ② ③` 序号；去除扑克/字牌/麻将中的家庭角色措辞，新增 `paodekuai-zero-to-pro`（20 课 + 2 附录 + 15/16 张规则与记牌器小工具）。
- 修复 `assets/app.js`：`openReader` / `closeReader` 保护 `history.pushState` 并在关闭阅读器时恢复 `#/${activeView}`；`setView` 保留 `location.search`；精简并修正侧栏分类点击切换逻辑（从其他分类/视图切入时展开而非意外收起）；`index.html` 升版 `assets/app.js?v=6`。
- 清理根目录过期/高危临时脚本 `__plan2.py` 与 `__titles.py`（保留被 `PLAN.md` Phase 63 明确留作回滚的 `assets/styles.css` 与 `build_catalog.py` 引用的 8 域兜底封面）。
- 升级 `scripts/verify_hub.py`：主样式改检 `assets/styles.v4.css`、补齐 3 份 JS `node --check`、补页脚计数一致性检查、强制 `ZTJH_HL_START`/`ZTJH_ORDER_START` 精确单次注入与零笔记框残留防线；同步更新 `README.md` / `DESIGN.md` / `AGENTS.md` / `PLAN.md` 并修正 Phase 62 重号（`62a` / `62b`）。


## Phase 66 · 课程达标审计后的补全与修复（2026-12-27）

对照《ZeroToJobHub 新用户课程达标审计报告（174 门版）》的抽查发现，本轮只做定点补全（不新增课程）：

- `courses/typescript-language-course/chapters/book.md` 第 22 课：`isTodo` 补上 `title: string` 与有限数字 `id` 的校验（旧例只验 `id`，`{id:123}` 也能通过），并注明 `{id:123}` → false / 正常 Todo → true 的可复跑断言；重编该课 md/html。
- `courses/python-zero-to-job/chapters/book.md` 附录 C：补上第二个文件 `test_notes.py`（3 个 unittest 用例：创建+列表、空标题 422、删除不存在 404）；隔离环境实跑 3/3 OK（FastAPI 0.168.5 / httpx 0.29.0 / Python 3.11.6）。
- `courses/data-engineering-warehouse/chapters/book.md` 第 14 课：把「数据质量 6 维度」的 5 条并项拆回 6 条（完整性、唯一性、准确性、一致性、及时性、有效性）。
- `courses/c-zero-to-job/projects/http_server/src/main.c`：`ConnState`/`WorkerCtx` 增加 `gen` 代际号（每次 accept 递增），工作线程用 `close_client_gen()` 先比对代际再 close，防 fd 被复用后旧线程误关新连接；WSL gcc `make` 通过（-Wall -Wextra -Werror），本机 18765 端口 GET / → 200（仅冒烟）。
- 两个 `reverse-engineering-lab` 的 `lessons` 26 → 24（正文 24 个「第 N 课」+ 2 附录被误计为正课）；`build_catalog.py` 重算为 **174 门 / 5,005 课**，`README.md` / `DESIGN.md` / `PLAN.md` / `index.html` 的 5,009 → 5,005 同步。
- 回归：`python scripts/build_catalog.py` → `python scripts/verify_hub.py` 全绿。


## Phase 67 · 加课：花生壳内网穿透 + Apifox 接口调试实战（2026-12-27）

- `backend-zero-to-first-api` 新增 **第 23 课《没有公网 IP 怎么演示：花生壳内网穿透 + 动态域名（DDNS）》**（阶段四改为 第 17–23 课）：公网 IP / DDNS / 内网穿透三名词、花生壳客户端建映射 4 步、回调 `notify_url` 用法、安全红线（不映射 3306/6379/22/3389）、frp/cloudflared/ngrok 替代；`lessons` 22→23，`course.json` / manifest / 目录同步；第 11 课补 Apifox 图形化替代指针与工具箱。
- `software-testing-automation-course` 第 8 课扩写为《Postman / Apifox / Bruno 接口调试与集合变量》：三工具对照表、Apifox 上手 8 步（环境变量 / 后置提取 token / 导入 OpenAPI / Mock / 自动化断言）、5 分钟练习。
- `build_catalog.py` → **174 门 / 5,006 课**（+1） / 47.60 MB / 7,741 标题；`verify_hub.py` PASS（303 个 HTML）。


## Phase 68 · 全课程五级阶梯达标体检 + 4 门最薄核心课样板补强（2026-12-27）

- 新增 `docs/curriculum-ladder-standard.md`：零基础 → 入门 → 进阶 → 深入 → 精通 的**可观察标准**（每级要有可运行证据 / 自测 / 诚实边界；`prereqLevel` 是先修门槛，不是评级）。
- 新增 `docs/curriculum-ladder-audit.csv`：174 门逐门 `lessons / non_whitespace_chars / chars_per_lesson / screen_flag` 底账（147 份 book 非空白 1,528,491；每课中位 400；<400 字/课 73 门，<300 24 门，<250 9 门；重复≥5 次整行仅占 2.6%）。
- 给最薄的 4 门求职核心课各加 `## 附录 D：五级阶梯通关实验（可跑 · 可验）`：`cloud-arch-iac-finops-course`（SLA 预算+ipaddress 子网+设计单+AZ 演练）、`backend-perf-troubleshooting-course`（cProfile/tracemalloc/SQLite 索引对照/止血复盘）、`distributed-systems-consensus-course`（quorum/Lamport 时钟/唯一约束幂等/故障注入单）、`high-concurrency-net-io-course`（C10K 内存账/selectors echo/asyncio Semaphore/压测报告）；四课各 4 档、含可运行代码、预期输出与验收，已重编 md/html。
- 回归：`build_catalog.py` → 174 门 / 5,006 课 / 47.60 MB / search-index 703.2 KB / 7,741 标题；`verify_hub.py` → 303 HTML PASS。
- 结论不变：**不是「基本都是五级达标」**：零基础→入门有真材料，进阶/深入/精通只有少数方向够格；本轮只做 4 门样板，其余 69 门薄课仍未改。

## Phase 69 · 新增第 175 门《审计零基础到精通》+ 审计求职路线（2026-12-27）

- 新增 `courses/audit-zero-to-pro/`：**24 课 + 2 附录**（5 阶段：审计是什么/职业道德 → 风险评估/重要性/证据/抽样 → 四大业务循环 → 内控与舞弊 → 审计报告/IT 审计/审计求职），由 `hobby_book_builder.py` 生成 md 31.7KB / HTML 106.3KB（含 `.prereq-card`、离线高亮、① ② 序号）。
- `data/courses.manifest.json` 新条目（group finance / track life-fin-law / prereq_level 零基础 / 官方链接：财政部、中注协、审计署 / master 九项），新增路线 `audit-career-path`（35 条路线）；`build_catalog.py` 重算：**175 门 / 5,030 课 / 47.76 MB**，catalog.js 606.9KB、search-index 706.0KB（7,777 标题）。
- README / DESIGN / AGENTS / index.html 的 174→175、5,006→5,030、47.60→47.76 等计数同步；`verify_hub.py`：**304 个 HTML / 175 门 / 5,030 课 / 175/175 / PASS**。

### 补充（同日）新增 4 门课封面
- 为 `finance-macro-economics-course`（金融通识与宏观经济）、`asset-allocation-investing-basics`（资产配置）、`paodekuai-zero-to-pro`（跑得快）、`audit-zero-to-pro`（审计）生成 1200×675 日系动漫场景封面（无人物无文字，112–164 KB），落盘 `assets/covers/by-course/`。
- `build_catalog.py` 重建：175 门 / 5,030 节 / 亮路线 35 条 / 47.76 MB；`verify_hub.py` 全绿。

## Phase 70 · 夜间紫色字体护眼优化 + DeepSeek 审计补强批次 + UI 精简 + Android 零基础扩写（2026-12-27）

- **夜间护眼修复**：调低深色主题紫色高亮与标签饱和度、提高对比度，解决夜间阅读刺眼问题。
- **五级阶梯审计 v2 复核与批次推进**：对 DeepSeek 审计合集逐条复核并输出 7 条修正口径（统一 `priority` 单列、区分源-产物漂移与平铺稿、剥离字数与先修门槛、拆 4 套标准模板、单列安全关键 5 门）；通过任务单完成 Batch 1–12 定点补强。
- **UI 精简**：移除“全部难度”右侧冗余的“全部”项，删除卡片右侧“分栏书脊列表”及其冗余代码。
- **Android 零基础补全**：将 `android-app-zero-to-pro` 大幅扩充为 34 课完整零基础路径，覆盖环境、Kotlin、Compose、生命周期、网络、本地存储、发布与排障。
- **全库“去附录纯正文”审计与豆包配图总规划**：落盘 `docs/all-courses-body-audit-and-rewrite-plan-2026-12-27.md`（识别 `avg` 被附录拉高但正文仍偏薄的盲区）与 `docs/doubao-prompts-all-306-complete.md` + `docs/doubao-prompts-pilates-hiking-10.md`（共 316 条豆包生图提示词；`assets/illustrations/` 下已有部分 WebP 素材待后续统一接入 HTML）。

## Phase 71 · 居家哑铃/八管拉力器、健身塑型五级阶梯、富贵包与说话卡顿专题（2026-12-27）

- 为 `fitness-zero-to-coach`、`posture-presence-course`、`abs-core-fatloss-course` 补充**双可调哑铃（单支 20kg / 共 40kg）+ 八管拉力器**居家训练方案。
- 审计并增补 11 节健身/塑型新课（工具 vs 无工具五级阶梯、7 大常见塑型痛点、`RAMP` 热身/拉伸、筋膜滚轴与筋膜枪安全红线、减载周 Deload 与经期友好调整）：`fitness` 44→47、`abs` 22→26、`posture` 22→26。
- `posture-presence-course` 新增第 27 课（**富贵包与脖子前倾**，并联动 `fitness` 第 41 课 8 分钟加练）与第 28 课（**说话卡顿/停顿/跟着念也卡壳**，含语言治疗师 SLP / 神经科就医红线，温和去羞耻）。

## Phase 72 · 新增第 176 门《普拉提》与第 177 门《爬山与徒步安全》+ 跑前动态热身纠偏（2026-12-27）

- 新增 **`pilates-zero-to-pro`**（30 课 + 3 附录 + 老师傅压箱底 + 1200×675 专属封面）与 **`hiking-zero-to-pro`**（24 课 + 3 附录 + 老师傅压箱底 + 1200×675 专属封面）。
- 纠偏“跑步前/爬山前静态拉伸”常见误区 → **运动前动态热身激活、运动后静态拉伸放松**，同步更新 `running-zero-to-pro` 第 5–6 课定位。

## Phase 73 · 实用英语替换为 72 课全新教程 + 拥挤分类拆分（49 → 54）（2026-12-27）

- 停用旧 30 课英语课，迁入用户提供的 72 课全新教程至 `courses/practical-english-course/`（113,176 字、内置离线 `speechSynthesis` TTS、`ext_scripts=0`），注入 `.prereq-card` / `ZTJH_MASTER_END` / `ZTJH_HL` / `ZTJH_ORDER`，对齐 `done_key`（`eng_course_72_state_v1`），修复 4 份 `book.md` 内 6 处跨课旧链接并重编。
- 将 5 个过挤/混合子类拆细为 **54 个子分类**（`dev-reverse-theory`/`dev-reverse-lab`、`ai-dl-llm`/`ai-infra-local`、`biz-adobe-design`/`biz-video-editing`、`dev-k8s-sec`/`dev-sec-defense`、`mob-ios-native`/`mob-harmony-flutter`），并刷新 `life-image` / `life-sports` 标签。

## Phase 74 · 重叠课程定位厘清 + Wave 1 四门安全关键课纯正文深度重写（2026-12-28）

- **重叠课程定位厘清**（零删课、零断链）：在 `data/courses.manifest.json` 明确区分 `harmonyos-arkts-course`（零基础先导）vs `harmonyos-flutter-course`（进阶实战），以及 `git-zero-to-pro`（主修独立课）vs `git-maven-gradle-course`（旧合集速查）。
- **Wave 1 安全关键 4 门课正文重写**（`## 附录 A` 至 EOF 字节级 MD5 原样保留，4 门均达 **`1,550–1,851` 字/课**纯正文均厚、`ext_scripts=0`、`HL=1`、`ORDER=1`、`<details>` `12/12` 平衡）：
  - `electrician-strong-current-course`（26 课 + 3 附录，均 `1,850.7` 字/课，最小 `1,495`，修正 `L1-N=220V`、`(30/50)^3=0.216`、TT `15.7A/157V`、CAT III/True-RMS、`Y-Δ FR=0.58×In`、VFD `537V DC` 等技术口径）
  - `cnc-machining-cad-cam-course`（24 课 + 3 附录，均 `1,564.8` 字/课，最小 `1,242`，含逐行注释 G/M 代码）
  - `hardware-fasteners-metal-course`（24 课 + 3 附录，均 `1,684.6` 字/课，最小 `1,358`）
  - `mold-injection-stamping-course`（24 课 + 3 附录，均 `1,551.0` 字/课，最小 `1,298`，12 行试模缺陷排障表）

## Phase 75 · 新增日常生活必修 3 门课（177 → 180 门 · 55 子类 · 36 路线）（2026-12-28）

- 新增子分类 **`life-daily-skills`**（`居家做饭、租房家装与用车保养`，`54 → 55`）与闭环路线 **`daily-life-survival`**（`35 → 36`），落盘 3 门零基础到精通课程并完成全课补厚（`<250 = 0`、`<350 = 0`）与 3 张 1200×675 专属日系无人物封面：
  - `home-cooking-mealprep-course`（20 课 + 2 附录，均 **`604.4`** 字/课，最小 `490`，HTML `112.9 KB`；油锅禁泼水、木耳防米酵菌酸、逆纹上浆与 90 分钟备餐流水线）
  - `renting-home-renovation-course`（20 课 + 2 附录，均 **`630.4`** 字/课，最小 `499`，HTML `113.5 KB`；产权三证、退租视频、打压闭水、承重墙/燃气/持证强电红线、科学除醛与 CMA）
  - `car-buying-maintenance-safety`（20 课 + 2 附录，均 **`581.0`** 字/课，最小 `415`，HTML `111.0 KB`；油/混/电算账、定金 vs 订金、保养手册反过度消费、高速 9 字保命铁律与涉水禁二次点火）
- 重建 `data/catalog.js`（`623.7 KB`）与 `data/search-index.js`（`735.2 KB` / `8,058` 标题）：**180 门（IT=125, hobby=55）· 5,209 节正课 · 52.34 MB · 180/180 专属封面与官网直链 · 55 子分类 · 36 路线**。
