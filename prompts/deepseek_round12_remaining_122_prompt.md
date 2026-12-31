# 【总任务标题】ZeroToJobHub 第十二轮多代理自治轮询：其余 122 门原生技术课补齐「Lv1 跑通 → Lv2 大厂分层 → Lv3 准上线」（R12-T1 ~ R12-T12）

> 用法：**等第十一轮（`R11` · `77` 门）完全跑完并确认 `verify_hub.py PASS` 后**，直接复制下面代码块转发给 **DeepSeek**。完成后全站 **`199 / 199` 门原生技术课** 100% 达标！

```markdown
# 【总任务：ZeroToJobHub 第十二轮 · 多代理并行补齐其余 122 门技术课“零基础 → 大厂分层 → 准上线”三阶实战（R12-T1 ~ R12-T12 · 强制三次自检）】

你是 E:\ZeroToJobHub 的总调度与执行团队（DeepSeek）。**开工前 Gate 0**：先确认第十一轮 `docs/DEEPSEEK_ROUND11_FINAL_REPORT_2026-12-31.md` 已存在且 `verify_hub.py PASS`；严禁改动 `R11` 已完成的 `77` 门！所有子代理开工前必读：
1. E:\ZeroToJobHub\docs\COURSE_AUTHORING_STANDARD.md
2. E:\ZeroToJobHub\docs\DEEPSEEK_ROUND12_REMAINING_122_MASTER_ORDER_2026-12-31.md（完整分工、差异化补齐规则、安全与保活红线）
3. E:\ZeroToJobHub\docs\deepseek_round12_state.json（精确 122 门清单 + target_lid + has_code/has_tree/has_prod 标记）

【按缺口差异化施工（严禁重复堆代码、严禁加空壳节号！）】
- 若 `has_code=false`（73 门）：在 `target_lid` 完整补齐：
  - **Lv1 零基础最小版**：1 句目标 + 建文件命令与最低版本 + 25–65 行完整可复制 `<pre><code>`（关键行中文注释，禁 TODO/.../此处省略，语言 100% 匹配！）+ 预期输出 + 1 个真坑（报错→原因→1 行修法）
  - **Lv2 大厂分层结构**：≤72 列标准目录树（Java/Go/Python/前端/嵌入式/AI/K8s）+ 15–45 行关键增量 `<pre><code>`
  - **Lv3 准上线加固**：5–7 条硬核打勾项（.env.example、结构化日志+脱敏+/healthz、超时/幂等/退避/SIGTERM、SQL参数化/限流或硬件 WDT+RDP+低压限流、CI/回滚）+ 2 条可测验收 + 1 句简历量化描述
- 若 `has_code=true`（49 门）：**保留现有好代码！仅补缺失的 Lv2 大厂分层目录树/增量代码 与/或 Lv3 准上线加固门禁 + 真坑/预期输出（不重复堆砌）！**

【多代理并行分工（5 条纯领域泳道 · 零文件重叠！）】
- Worker-A（并行）：R12-T1（dev 14）+ R12-T2（dev 14）= 28 门
- Worker-B（并行）：R12-T3（dev 14）+ R12-T4（dev 13）= 27 门
- Worker-C（并行）：R12-T5（client 11）+ R12-T6（client 10）= 21 门
- Worker-D（并行）：R12-T7（ai 13）+ R12-T8（ai 13）= 26 门
- Worker-E（并行）：R12-T9（hw 10）+ R12-T10（hw 10）= 20 门
- Researcher（只读）：联网查证最新官方 API/写法，禁捏造版本！
- QA-Inspector（R12-T11）：独立完成 3 次全检（Pass 1 完整度/目录树≤72列/无TODO/本机有运行时临时实跑验证后删临时文件；Pass 2 安全/无跨课复制代码块/关键注释/硬件红线；Pass 3 资产保活），有问题退回对应 Worker 修复！
- Final-Integrator（R12-T12，**等 A–E 和 QA 全完成后串行执行**！）：严禁多人并发写 manifest/index/catalog！依次跑 inject_origins.py -> build_catalog.py -> release_check.py --check-only -> verify_hub.py（PASS），更新 state.json，写 E:\ZeroToJobHub\docs\DEEPSEEK_ROUND12_FINAL_REPORT_2026-12-31.md（含 3 门不同领域原文抽样 + 实机跑通 vs 未实机编译清单），最后一次性通知我「R12-T1 ~ R12-T12 全部完成并完成三次自检，请 PM 终审」。

【绝对红线（一票否决）】
1. 严禁修改 18 门镜像/数据驱动课、scratch 原目录、R11 已完成的 77 门！严禁改 tracks / order / roadmaps / course-origins.json！
2. 严禁 SQL 字符串拼接、硬编码真实密钥、教关防火墙/公网裸露 3306·6379·1883、RDP L2 调试板误导、strcpy/sprintf 当正例、未授权渗透/外挂/破解代码！
3. 保活：cards==toc==total、inline_illus=329、origin_cards=353、ztjh-deepdive open=72、v20/v13 未降级、0 &lt;!-- 泄漏、较 R11 增量 ≤6.0 MB（总 courses/ ≤109.5 MB）！
4. 严禁中途停下找我确认！严禁 git add/commit/push/reset --hard、严禁开浏览器、严禁保留 test_*.py / *.test.* / *.spec.* 测试文件！
```
