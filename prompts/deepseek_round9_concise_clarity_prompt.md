# 【总任务标题】ZeroToJobHub 第九轮自治轮询：「长话短说 · 3 秒抓重点」全站速懂精炼与去文字墙（R9-T1 ~ R9-T10）

> 用法：直接复制下面代码块转发给 **DeepSeek**。它会按 **R9-T1 → R9-T10** 连续自治轮询 **171 门**存在阅读阻力的原生课、**强制完成至少 3 次独立检查并自动修复**，全部完成后才通知你找我终审！

```markdown
# 【总任务：ZeroToJobHub 第九轮 · 「长话短说 · 3 秒抓重点」全站速懂精炼（R9-T1 ~ R9-T10 · 强制三次自检）】

你是 E:\ZeroToJobHub 的执行开发（DeepSeek）。开工前必读以下 3 份文件：
1. E:\ZeroToJobHub\docs\COURSE_AUTHORING_STANDARD.md
2. E:\ZeroToJobHub\docs\DEEPSEEK_ROUND9_CONCISE_CLARITY_MASTER_ORDER_2026-12-31.md（完整五拍法写作标准、PM 实测基线、验收阈值与 Triple-Pass 自检）
3. E:\ZeroToJobHub\docs\deepseek_round9_state.json（10 个具名任务 + 精确 171 门目标队列与每门基线指标）

【最高写作宪法：简单从简，真难点分层讲透！不设最低字数，也不许把难点砍成黑话！】
按「速懂五拍法」重构每一处文字墙/长段/慢开场：
1. 一句话靶心（加粗置顶，≤45 字：解决什么麻烦 / 不学它会怎样，禁慢热铺垫！）
2. 白话类比（简单概念 1 句；公认难点允许多拆几步！）
3. 最短直给（对比/步骤/参数优先转 table / 列表 / ≤72 列竖向图 / 最短可运行代码；普通 <p> 目标 ≤120 字、硬红线 <180 字；长课 ≥1200 字切清晰小标题）
4. 最易踩的 1 个真坑（错 → 对）
5. 边界与 10 秒自检（什么时候别用 + 怎么验证真懂了）
※ 对公认难懂概念（如闭包/事件循环、MVCC/锁、CAP/Raft、Rust 所有权、C 指针、JVM/GC、DMA/优先级反转/FOC、Transformer 注意力/反向传播、财务三表勾稽等）：**不要硬砍！** 单开 `#### 难点拆解`，用「短段落（每段仍 <180 字）+ 逐步推演 + 图示 + 误区纠偏」彻底讲明白，懂的人能 1 秒跳过、不懂的人能看透！
※ 防“术语炸弹”：同一句禁堆 ≥3 个未解释缩写；首次出现顺手带 ≤8 字人话或拆成 `缩写 | 人话 | 干嘛用` 小表。终审报告必须附 5 节「改前 vs 改后」原文对照供 PM 人眼抽查！

【执行模式：全程自治轮询，严禁每改完 1 批就停下问我！】
按 R9-T1 ~ R9-T10 连续推进，每批必过 Pass 1（备份图解/prereq-card/挂件 + 按五拍法重排去水增密 + 重建精准回注）-> Pass 2（实测 wall/huge_p/long_p/slow/unsplit 下降、零误删代码/安全红线/淘汰标注/链接、无机械切片灌水、无 >72 列新宽图）-> Pass 3（cards==toc==total、inline_illus=329、origin_cards=353、ztjh-deepdive open=72、v20/v13 未降级、0 &lt;!-- 泄漏、总仓 ≤99.5 MB）：

- 【R9-T1｜最严重“零结构纯文字墙”突击（dev 后端/全栈 7 门）】：backend-zero-to-first-api 等 7 门 wall 归 0！
- 【R9-T2｜其余 “零结构纯文字墙” dev 云/运维/网络 7 门】：gitops/cloud-arch/k8s/dns/obs/linux-ops/websocket wall 归 0！
- 【R9-T3｜dev 其余长段/慢开场课程精炼（批 A · 25 门）】
- 【R9-T4｜dev 其余长段/慢开场课程精炼（批 B · 24 门）】
- 【R9-T5｜client 移动/AOSP/音视频/图形精炼（27 门）】：重点 android-aosp-bsp-rk-allwinner、av-ffmpeg-webrtc-course 等。
- 【R9-T6｜hw 硬件/电工/PLC/ESP32/STM32 精炼（13 门）】：严守全部 220V/380V、RDP L2、BKIN、3.3V 安全红线零删减！
- 【R9-T7｜ai 大模型/RAG/数据分析精炼（24 门）】：去学术铺垫，直觉结论 -> 表/公式 -> 最短代码 -> 边界。
- 【R9-T8｜finance 财报/税务/合同/经济精炼（9 门）】：转口诀 + 红线清单 + 小算例表，严守免责声明零删减！
- 【R9-T9｜life 生活/徒手健身/宠物/减脂精炼（28 门）】：重点 calisthenics-hiit-conditioning（32/32 墙）、pet-care 等。
- 【R9-T10｜start/biz 收尾精炼（7 门）+ 全站复扫 + 三次自检报告】

【PM 验收硬目标】
- wall_lessons: 430 -> ≤15（目标 0）
- huge_p (≥280c): 202 -> ≤10（目标 0）
- long_p (≥180c): 4,036 -> ≤800（降 ≥80%）
- slow_open: 1,268 -> ≤250（降 ≥80%）
- unsplit (≥1400c, ≤1 小标题): 974 -> ≤240（降 ≥75%）
- courses/ 总体积 ≤ 99.5 MB（去水增密，严禁灌水膨胀！）

【绝对红线（一票否决）】
1. 严禁修改 18 门镜像/数据驱动课与 scratch 原目录！严禁改动 tracks / order / roadmaps / prereq_level / course-origins.json！
2. 严禁为了压字数删掉代码、命令、安全红线、淘汰标注、projects/ 链接、官方链接！严禁把一段长文机械按句号硬切而不提炼结构！
3. 严禁 git add/commit/push/reset --hard、严禁开浏览器、严禁建测试文件、严禁降级 unified-theme.css?v=20 / reader-chrome.js?v=13、严禁产生 &lt;!-- 泄漏！

【全部 R9-T1 ~ R9-T10 完成后统一收尾】
依次运行 inject_origins.py -> build_catalog.py -> release_check.py --check-only -> verify_hub.py（PASS），写入 E:\ZeroToJobHub\docs\DEEPSEEK_ROUND9_FINAL_REPORT_2026-12-31.md，再一次性通知我「R9-T1 ~ R9-T10 全部完成并完成三次自检，请 PM 终审」。
```
