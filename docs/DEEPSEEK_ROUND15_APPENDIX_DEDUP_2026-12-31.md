# Round 15 任务单：全站附录去重与瘦身（正课已覆盖的附录直接删除）

> **状态**：`READY_FOR_DEEPSEEK`（注：检测到 `docs/DEEPSEEK_ROUND14_STATE.json` 已为 `DONE (22/22)`，但 `docs/DEEPSEEK_ROUND14_FINAL_REPORT_2026-12-31.md` 尚未落盘——请开工前先补出 R14 报告！）
> **精确目标清单**：[`docs/DEEPSEEK_ROUND15_TARGETS.json`](./DEEPSEEK_ROUND15_TARGETS.json)

## 一、实测现状（323 门原生 `book.md` 课程）

| 分类 | 段数 | 占比 / 说明 |
| :--- | ---: | :--- |
| **高重复（`≥ 70%` 关键词已在正课出现）** | **295 段** | 涉及 **185** 门课——基本是正课已讲内容的复读速查/清单/红线 |
| **中度重复（`45%–69%`）** | **127 段** | 需逐段核查：若独有信息仅 1–5 行，先并入对应正课再删附录 |
| **低重复（`< 45%`）** | **52 段** | 多为正课未展开的独立资料/对照表/模板，确认确有价值再留 |
| **名词缩写速查表（`### 零基础常见名词与缩写速查表`）** | **276 段** | 仅删除与正课明显重复或串学科的词条，其余默认保留 |

### 重合度最高 Top 25（优先核查删除）

| 课程 slug | 词项重合率 | 字符数 | 附录标题 |
| :--- | ---: | ---: | :--- |
| `bouldering-climbing-movement-course` | 100.0% (13/13) | 3333 | ### 附录：速查表与自查清单（合并） |
| `cloud-arch-iac-finops-course` | 100.0% (35/35) | 2806 | ### 专项1·附录 D：30 个跨云实战演练与验收题 |
| `cloud-arch-iac-finops-course` | 100.0% (6/6) | 1786 | ### 专项1·附录 H：45 分钟三云上线桌面演练 |
| `ecommerce-zero-to-pro` | 100.0% (7/7) | 1704 | ### 附录 B：15 道电商新手高频自测 |
| `enterprise-rag-knowledge-base-course` | 100.0% (25/25) | 1575 | ### 附录 C：企业 RAG 上线前安全、权限与防幻觉核对清单（Go-Live Checklist） |
| `industrial-plc-newenergy` | 100.0% (21/21) | 1499 | ### 附录 B：OT/IT 联调安全 LOTO 10 项自检与上位机上线验收清单 |
| `ai-coding-ide-cursor-claudecode-course` | 100.0% (35/35) | 1496 | ### 附录 C：AI 编程工程效能公式与团队成熟度评估量表（L1–L5） |
| `bluetooth-wifi-wireless-course` | 100.0% (84/84) | 1451 | ### 附录 A 无线互联核心参数、协议、权限与错误码速查 |
| `econometrics-applied-economics-policy-course` | 100.0% (12/12) | 1390 | ### 附录 C：实证论文与政策评估报告 12 条审稿体检清单 |
| `pilates-zero-to-pro` | 100.0% (12/12) | 1243 | ### 附录 B 4 套即用周期课表模板 |
| `mobility-stretching-myofascial` | 100.0% (5/5) | 1221 | ### 附录 B 12 道参考问答：工具禁区、剂量和红旗 |
| `webpack-build-course` | 100.0% (20/20) | 1207 | ### 专项1·附录 C：12 道折叠自测 |
| `dtc-shopify-brand-overseas-course` | 100.0% (9/9) | 1202 | ### 附录 C：DTC 上线、收单与隐私 14 项自查清单 |
| `ecommerce-data-ops-pricing-course` | 100.0% (6/6) | 1161 | ### 附录 C：大促与库存资金 12 项上线检查 |
| `realtime-media-server-rtc-course` | 100.0% (44/44) | 1074 | ### 附录 A：主流开源 RTC / SIP / 安防媒体服务器选型速查表 |
| `everyday-law-rights-defense-course` | 100.0% (10/10) | 948 | ### 附录 B：高频维权热线与一页取证口诀 |
| `ai-app-architecture-llmops-gateway-course` | 100.0% (15/15) | 924 | ### 附录 C：AI 应用生产监控核心告警阈值参考基线 |
| `paid-ads-media-buying-course` | 100.0% (9/9) | 891 | ### 附录 C：上线前 12 项投放止损清单 |
| `android-aosp-bsp-rk-allwinner` | 100.0% (49/49) | 772 | ### 专项1·附录 A 文件系统、双栈 OTA、BCB/payload 与安全认证速查 |
| `cloud-arch-iac-finops-course` | 100.0% (13/13) | 750 | ### 专项1·附录 E：三云月度审计模板 |
| `car-projection-dev-course` | 100.0% (31/31) | 698 | ### 附录 A 五大生态协议、授权、模板与限制速查 |
| `ecommerce-zero-to-pro` | 100.0% (6/6) | 648 | ### 附录 A：电商底层公式、成本与转化速查表 |
| `webpack-build-course` | 100.0% (16/16) | 634 | ### 专项1·附录 A：工具链选型对照表 |
| `pilates-reformer-mastery` | 100.0% (12/12) | 631 | ### 附录 A 经典动作 × 弹簧 × 目标 × 禁忌速查表 |
| `seo-geo-search-growth-course` | 100.0% (15/15) | 619 | ### 附录 A：SEO/GEO 技术、内容与指标速查表 |

## 二、处置铁律（宁删勿留废话，零误伤独有价值）

1. **高重复附录（`≥ 70%`）→ 默认删除**：
   - 先扫一遍该附录里有没有正课**真没写过**的关键提醒（如某条命令、参数、红线、数值）；
   - 有 → 用 1–3 行精炼折进最相关的那一课；
   - 无 → **直接整段删除！**
2. **中度重复附录（`45%–69%`）→ 逐段判断**：
   - 如果只是把正课表格换个皮重排一遍 → 折入独有行后删除；
   - 如果是正课没有的成体系实操清单/代码模板/15 道互动折叠自测题 → 精简重复项后保留。
3. **自测题例外规则**：标题含 `自测` / `问答` / `演练` 的附录，若题目本身有练习价值可保留；纯复读结论的总结表直接删除。
4. **清理空壳与同步课数**：
   - 若某门课 `## 附录` 下所有子附录都被删空 → 连同 `## 附录` 标题一并删除！
   - 删完某课附录后，必须**同步更新**该课 `book.md` H1 标题、`course.json`（`title`）、`data/courses.manifest.json`（`title` / `lessons` / `meta_tag`）里的附录数与总篇数！
   - 若剩余附录编号断档（如删掉 `附录 A` 只剩 `附录 B / C`），重新连续编号或去掉多余字母前缀。
5. **安全红线（同 R14）**：
   - **严禁修改 18 门只读镜像课程**；
   - **本轮暂不动 `html-css-js-foundation`**（其附录 A/C/D 重合率分别为 92.6% / 82.8% / 85.0%，待用户单独确认后处理）；
   - **重建前保存全部 `<figure class="ztjh-inline-illus">` 并在重建后回填**，断言 `after_figs == before_figs` 且 `WIDGET` 数不减；
   - **严禁 `git commit` / `git push` / `git reset` / `git checkout`**，严禁新建测试文件或打开浏览器。

## 三、自主轮巡与 3 轮自检

1. 先检查并补齐 `docs/DEEPSEEK_ROUND14_FINAL_REPORT_2026-12-31.md`（汇总 R14 已完成的 22 批成果）。
2. 按 `docs/DEEPSEEK_ROUND15_TARGETS.json` 顺序分批（每批 15–20 门）处理 `PENDING` 课程，每批跑 **3 轮自检**（PASS 1：确认高重复附录已清理且无空 `## 附录` 残留；PASS 2：确认无独有关键要点/配图/`WIDGET` 丢失且无“见附录 X”断链；PASS 3：重建 HTML + 回填配图 + `inject_origins.py` + `build_catalog.py` 退出码 `0` 且课数零漂移），更新 `TARGETS.json` 中该课 `status: "DONE"`。
3. 全部完成后跑 `python scripts/build_catalog.py`、`python scripts/release_check.py --check-only` 与 `python scripts/verify_hub.py`（全绿 `PASS`），输出 `docs/DEEPSEEK_ROUND15_FINAL_REPORT_2026-12-31.md` 后一次性向用户汇报验收。
