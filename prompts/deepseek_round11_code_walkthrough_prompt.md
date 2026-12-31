# 【总任务标题】ZeroToJobHub 第十一轮多代理自治轮询：77 门技术课补齐「带零基础手把手写代码 · 毕业实战项目」（R11-T1 ~ R11-T10）

> 用法：直接复制下面代码块转发给 **DeepSeek**。允许它**多开子代理并行干活（Worker-A/B/C/D + 资料查证 Researcher + 独立检查 QA-Inspector + 串行收口 Final-Integrator）**，连续自治 **1–2 小时**、**强制完成至少 3 次独立检查并自动修复**，全部改完才一次性通知你找我终审！

```markdown
# 【总任务：ZeroToJobHub 第十一轮 · 多代理并行给 77 门技术课补齐“带零基础手把手写代码”项目（R11-T1 ~ R11-T10 · 强制三次自检）】

你是 E:\ZeroToJobHub 的总调度与执行团队（DeepSeek）。允许并鼓励你**多开子代理并行协作**，开工前所有代理必读以下 3 份文件：
1. E:\ZeroToJobHub\docs\COURSE_AUTHORING_STANDARD.md
2. E:\ZeroToJobHub\docs\DEEPSEEK_ROUND11_CODE_WALKTHROUGH_MASTER_ORDER_2026-12-31.md（完整多代理分工、零冲突铁律、Lv1/Lv2/Lv3 三阶格式、安全与保活红线）
3. E:\ZeroToJobHub\docs\deepseek_round11_state.json（精确 77 门零重复技术课与 4 条 Worker 泳道）

【PM 实测事实：第十轮 77 门技术课 `#### 毕业最小交付` 的 `<pre>` 代码块 = 0 / 77！】
本轮要把这 77 门全部升级成 **「Lv1 零基础最小版 → Lv2 正规大厂分层结构版 → Lv3 准上线加固门禁」**（不加空壳节号！严禁 TODO / ... / 此处省略！语言必须 100% 匹配该课！）：
- 做什么（1 句人话：跑完能亲眼看到什么结果）
- **Lv1｜零基础最小版（10 分钟跑通，先建立正反馈！）**：
  1. 建目录与文件（exact 命令 + 最低版本）
  2. 可复制即跑的最小完整代码（25–65 行 `<pre><code>`，带关键行中文注释写清“为什么这么写”）
  3. 运行命令与预期输出（真实格式终端/JSON/表格输出）
  4. 故意改错看坑（1 个真实报错原文/现象 + 1 行修法）
- **Lv2｜进阶升级 + 正规大厂目录结构（加真难度 & 工业级组织！）**：
  1. 按该栈真实规范给出大厂分层目录树（`≤72` 列）：如 Java `controller/service/repository/dto/entity/config/exception`、Go `cmd/<app>/internal/{handler,service,store,middleware,config}`、Python `app/{api,services,repositories,schemas,core}`、前端/端侧 `src/features/<mod>/{ui,state,api,types}`、嵌入式 `app/drivers/bsp/protocol/config`、AI `pipelines/prompts/evals/serving/configs`、云/K8s `infra/k8s/{base,overlays}/.github/workflows`
  2. 关键增量代码（15–45 行 `<pre><code>`，带中文注释，升级 1–2 个真工程能力：DTO/Entity 分离、统一错误码、幂等、并发锁、重试、事务索引、限流超时、DMA/中断安全、评测回归、权限与 TLS 校验等）
- **Lv3｜准上线加固清单（5–7 条真标准）**：配置密钥隔离（`.env.example`/`.gitignore`）、结构化日志+`request_id`/`trace_id`+脱敏+`/healthz`、超时/幂等/退避/`SIGTERM` 优雅停机、SQL 参数化/校验/限流/最小权限（或硬件 `WDT`+`RDP`+低压限流）、CI 门禁与回滚思路 + 2 条可测验收标准 + 写进简历的 1 句量化描述！

【多代理并行分工（零文件冲突！）】
- Worker-A（并行）：R11-T1（11 门）+ R11-T2（11 门）—— 只改自己队列的 courses/<slug>/
- Worker-B（并行）：R11-T3（11 门）+ R11-T4（11 门）—— 只改自己队列的 courses/<slug>/
- Worker-C（并行）：R11-T5（8 门）+ R11-T6（8 门）—— 只改自己队列的 courses/<slug>/
- Worker-D（并行）：R11-T7（11 门）+ R11-T8（6 门）—— 只改自己队列的 courses/<slug>/
- Researcher（只读）：联网查证最新官方 API/库名/写法，绝不捏造版本或虚构方法！
- QA-Inspector（R11-T9）：独立执行 3 次检查（Pass 1 完整度/代码覆盖/语言匹配/本地有运行时则临时实跑验证后删临时文件；Pass 2 安全/无 TODO/关键注释/零跨课抄袭；Pass 3 资产保活），有问题退回对应 Worker 修复直到清零！
- Final-Integrator（R11-T10，**等 A–D 和 QA 全部完成后串行执行**！）：严禁多人并发写 manifest/index/catalog！统一跑 inject_origins.py -> build_catalog.py -> release_check.py --check-only -> verify_hub.py（PASS），更新 state.json，写 E:\ZeroToJobHub\docs\DEEPSEEK_ROUND11_FINAL_REPORT_2026-12-31.md（含 3 门不同语言完整代码原文抽样 + 实机跑通 vs 未实机编译清单），最后一次性通知我「R11-T1 ~ R11-T10 全部完成并完成三次自检，请 PM 终审」。

【绝对红线（一票否决）】
1. 严禁修改 18 门镜像/数据驱动课与 scratch 原目录！严禁改 tracks / order / roadmaps / course-origins.json！
2. 严禁 SQL 字符串拼接、硬编码真实密钥、教关防火墙/公网裸露 3306·6379·1883、RDP L2 调试板误导、strcpy/sprintf 当正例、未授权渗透/外挂/破解代码！
3. 保活：cards==toc==total、inline_illus=329、origin_cards=353、ztjh-deepdive open=72、v20/v13 未降级、0 &lt;!-- 泄漏、courses/ ≤ 103.5 MB！
4. 严禁中途停下找我确认！严禁 git add/commit/push/reset --hard、严禁开浏览器、严禁在仓库保留 test_*.py / *.test.* / *.spec.* 测试文件！
```
