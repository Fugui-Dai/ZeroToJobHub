# 【总任务标题】ZeroToJobHub 第十轮自治轮询：158 门课补齐「最小真实可交付项目」+ 2 套高频工程骨架（R10-T1 ~ R10-T10）

> 用法：建议 **Round 9 跑完验收后再发本段**给 DeepSeek（或用文末说明串联执行）。它会按 **R10-T1 → R10-T10** 连续自治轮询、**强制完成 3 次独立检查**，全部完成后才通知你找我终审！

```markdown
# 【总任务：ZeroToJobHub 第十轮 · 全站 158 门课补齐最小真实项目 + 2 套高频工程骨架（R10-T1 ~ R10-T10 · 强制三次自检）】

你是 E:\ZeroToJobHub 的执行开发（DeepSeek）。开工前必读以下 3 份文件：
1. E:\ZeroToJobHub\docs\COURSE_AUTHORING_STANDARD.md
2. E:\ZeroToJobHub\docs\DEEPSEEK_ROUND10_PROJECTS_CAPSTONE_MASTER_ORDER_2026-12-31.md（完整分型规则、2 套新工程规格、红线与 Triple-Pass 自检）
3. E:\ZeroToJobHub\docs\deepseek_round10_state.json（10 个具名任务 + 精确 158 门缺/弱项目课程清单）

【执行原则：长话短说，绝不灌水！每门课在最后一节正课末尾嵌入 ≤350 字紧凑 `#### 毕业最小交付` 卡（不新加空壳节号）】
按学科精准分型：
- dev/client/ai/hw（77 门）：可运行代码/固件/压测报告（目标 + 目录/接线 ≤10 行 + 3 条可测指标 + 1 个真坑 + 1 句简历量化模板）
- finance/biz（23 门）：真实数字算例表/分析文档 + 3 条避坑红线 + 验收判据（附免责声明）
- start（16 门）：1 页纸即用产出模板 + 3 条合格打勾
- life（42 门）：7 天实操打卡挑战 + 安全/停练红线

【任务清单（全程自治，严禁中途停下问我！）】
- 【R10-T1｜dev 后端/前端/数据库/安全“实战项目卡”补齐（批 A · 22 门）】
- 【R10-T2｜dev 后端/架构/运维/语言“实战项目卡”补齐（批 B · 22 门）】
- 【R10-T3｜client 移动/AOSP/游戏/音视频项目补齐（16 门）】
- 【R10-T4｜ai 大模型/算法/数据可评测项目补齐（11 门）】
- 【R10-T5｜hw 硬件/芯片/FPGA/无线动手项目补齐（6 门）】
- 【R10-T6｜finance 财报/税务/法律/经济实操案例交付补齐（12 门）】
- 【R10-T7｜biz 商业/运营/设计/电商可交付作品补齐（11 门）】
- 【R10-T8｜start 学习/沟通/英语“1 页纸可交付挑战”补齐（16 门）】
- 【R10-T9｜life 生活/运动/艺术“7 天实操打卡挑战”补齐（批 A · 21 门）】
- 【R10-T10｜life（批 B · 21 门）+ 创建 2 套零依赖工程骨架】：
  1. projects/sql-ledger-analytics-starter/（SQLite 复式记账 + T+1 对账 + 窗口函数报表，挂接 sql/billing/payment/backend-business）
  2. projects/mini-http-api-go-starter/（Go 标准库 net/http + 限流 + context 超时 + 优雅停机，挂接 go/api-grpc/high-concurrency/distributed）

【绝对红线（一票否决）】
1. 严禁跨课抄模板/Mad-Libs 灌水（≥3 门重复段落 = 0！）！每门必须紧扣该课专属内容！
2. 严禁修改 18 门镜像/数据驱动课与 scratch 原目录！严禁改动 tracks / order / roadmaps / course-origins.json！
3. 严禁删掉现有代码、安全红线、淘汰标注、official_links；SQL 必参数化、零硬编码密码；严禁 >72 列新增 ASCII 宽图、&lt;!-- 泄漏！
4. 保活：cards==toc==total、inline_illus=329、origin_cards=353、ztjh-deepdive open=72、v20/v13 未降级、courses/ ≤100.5 MB！
5. 严禁 git commit/push/reset --hard、严禁开浏览器、严禁新建 test_*.py 测试文件！

【全部 R10-T1 ~ R10-T10 完成后统一收尾】
依次运行 inject_origins.py -> build_catalog.py -> release_check.py --check-only -> verify_hub.py（PASS），写入 E:\ZeroToJobHub\docs\DEEPSEEK_ROUND10_FINAL_REPORT_2026-12-31.md，再一次性通知我「R10-T1 ~ R10-T10 全部完成并完成三次自检，请 PM 终审」。
```
