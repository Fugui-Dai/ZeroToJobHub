# 代码评审、分支策略、语义化版本与 ADR：高质量工程协作


- 把 Code Review 从格式挑刺提升为共同承担正确性、边界、安全、可维护性与交付风险。
- 课程覆盖小粒度 PR、建设性评语、Conventional Commits、SemVer、Trunk-Based / GitHub Flow / GitFlow 取舍、Issue 与看板、RFC/ADR、技术债、跨团队交接、无指责复盘与质量度量。 工具参数与平台菜单以官方文档为准。

## 阶段一｜零基础（第 1–5 课）

### 第 1 课 `【零基础必修】` 代码评审的真正目标：降低风险、传递上下文

**生活类比**：Code Review 不是考场批改卷子证明谁得分高，而是航班起飞前的双人检查单——核心目标是提前拦截会伤及用户的缺陷，并让至少两名工程师理解这次变更的上下文，避免知识锁死在个人脑海里。

**六维评审视角表（优先顺序由上至下）**：

| 维度 | 核心检查问题 | 是否可交由工具自动化 |
| --- | --- | --- |
| **1. 正确性** | 是否真正解决需求？核心逻辑与不变量是否成立？ | 靠单测/集成测试辅助，主要靠人工 |
| **2. 边界与异常** | 空值、并发、超时、重试、重复提交、权限越界如何表现？ | 主要靠人工 + 边界用例 |
| **3. 安全与隐私** | 是否含硬编码密钥、SQL 拼接、越权、日志明文敏感信息？ | 部分靠 SAST/密钥扫描，逻辑越权靠人工 |
| **4. 可维护性** | 命名与职责是否清晰？改动半年后他人能否 5 分钟读懂？ | 人工判断 |
| **5. 性能与容量** | 是否引入 N+1 查询、全表扫描、无界内存加载？ | 压测辅助 + 人工识别 |
| **6. 风格与格式** | 缩进、引号、import 排序是否一致？ | **完全交给 Linter/Formatter** |

**错误做法 vs 正确做法**：在 PR 评论区争论 20 楼缩进或个人命名偏好，却漏掉支付接口未做幂等校验 → 启用自动化 Formatter 消除格式争论，人工注意力集中在前 5 维风险。

> **主流开发工具 / IDE**：推荐使用 **VS Code（Remote-SSH / YAML / Docker / Git / GitLens 扩展）** 或 **JetBrains 系列 IDE**，不要用系统记事本编写代码与配置。

### 第 2 课 `【零基础必修】` 小批量 PR：四百行是注意力预算

经验研究表明，单次人工评审超过约 400 行有效代码变更（LOC）后，缺陷检出率显著下降，容易滑向“扫一眼点 LGTM”。**拆分原则是保持每段可独立构建、可测试、可回滚**：

```text
大需求（1,800 行混杂改动）
  ├── PR 1: refactor(order): 提取金额校验纯函数（180 行，无行为变化）
  ├── PR 2: feat(order): 增加优惠券叠加规则接口与单测（260 行，默认开关关闭）
  ├── PR 3: feat(order): 接入前端结算页调用（220 行）
  └── PR 4: docs(order): 补充接口契约与回滚手册（80 行）
```

**例外**：纯自动生成代码（如 lockfile、protobuf 产出）或纯重命名迁移，在 PR 描述里注明生成命令，评审者可重点核对变更源头而非逐行阅读产物。

### 第 3 课 `【零基础必修】` 写清 PR 意图：标准 PR 描述模板

只写“修复 Bug”或“优化代码”会迫使评审者靠猜还原上下文。在仓库添加 `.github/PULL_REQUEST_TEMPLATE.md`（或 GitLab `.gitlab/merge_request_templates/Default.md`）：

```markdown
## 背景与关联 Issue
Closes #412 — 并发重复点击提交订单时可能扣减两次库存。

## 改动摘要（保持最小范围）
- 在 `CreateOrderService` 增加基于 `idempotency_key` 的唯一键冲突处理。
- 补充并发重复请求的单元测试与集成断言。
- 未改动前端表单交互及结算金额计算逻辑。

## 边界与兼容性
- 新增字段为可选且向后兼容旧版客户端。
- 涉及数据库唯一索引迁移（上线前先确认无历史重复数据）。

## 验证证据
- 本地执行 `pytest tests/test_order_idempotency.py`：4 passed。
- 预发环境双并发回放返回同一 `order_id`，库存仅扣减 1 次。

## 风险与回滚方案
- 若索引迁移超时，按文档回滚 DDL 并将 `enable_strict_idem` 开关置为 `false`。
```

### 第 4 课 `【零基础必修】` 评审正确性与边界：从失败路径开始看

审查函数或接口时先列出 4 组必查问题，不顺着“快乐路径”一扫而过：
1. **输入边界**：`null` / 空字符串 / 空列表 / 负数 / 超长输入 / 重复元素 / 时区跨天。
2. **状态机合法性**：已取消订单能否再次支付？已退款能否再次发货？
3. **并发与幂等**：用户双击或网关超时重试是否会产生双倍写入？
4. **租户与权限隔离**：接口参数传入他人 `user_id` 或 `order_id` 时是否校验归属（防 IDOR 越权）？

**错误代码 vs 正确代码（评审实战示例）**：

```python
# 错误：先查后改存在并发竞态，且未校验订单归属当前用户
def cancel_order(order_id, current_user):
    order = db.get_order(order_id)
    if order.status == "PAID":
        order.status = "CANCELLED"
        db.save(order)

# 正确：条件原子更新 + 租户归属约束 + 显式返回结果
def cancel_order(order_id, current_user):
    updated = db.execute(
        "UPDATE orders SET status='CANCELLED' WHERE id=%s AND user_id=%s AND status='PAID'",
        (order_id, current_user.id),
    )
    if updated == 0:
        raise ConflictError("订单不存在、无权操作或状态不可取消")
```

### 第 5 课 `【零基础必修】` 建设性评语：前缀标签与四要素写法

评审评语使用统一**严重级别前缀**，避免作者把个人建议误判为阻断要求：

| 前缀 | 含义 | 是否阻断合并 |
| --- | --- | --- |
| **`[blocker]`** | 明确缺陷、越权、数据丢失、严重性能退化 | 是 |
| **`[must-verify]`** | 缺少关键边界测试或回滚说明 | 是（补证据即可） |
| **`[suggestion]`** | 更清晰的写法或潜在优化，非必须本 PR 改 | 否 |
| **`[question]`** | 请求解释设计背景或前提 | 否（澄清即可） |
| **`[nit]`** | 微小命名/注释偏好（若无规范支撑） | 否 |

**劣质评语 vs 建设性评语**：
- 劣质：“这里写得不对，你总是忘记并发。”
- 建设性：`[blocker]` 当两个相同 `idempotency_key` 请求同时到达第 42 行时，两次 `SELECT` 都会查到空并插入重复订单。建议加数据库唯一索引并捕获冲突返回首次记录。

**实战 Diff 走查示例（5 条分级行内评语）**：

```diff
+ async function exportOrders(req, res) {
+   const ids = req.body.orderIds;
+   const sql = `SELECT * FROM orders WHERE id IN (${ids.join(",")})`;
+   const rows = await db.query(sql);
+   logger.info("exported rows", { user: req.user, rows });
+   res.setHeader("Content-Type", "text/csv");
+   res.send(toCsv(rows));
+ }
```

| 行/位置 | 分级 | 评审意见示例 |
| --- | --- | --- |
| `sql` 拼接 | **`[blocker]`** | `ids` 直接拼接进 SQL 存在注入风险且未限制 `tenant_id`（可导出他人订单）。改用参数化占位符并加 `AND tenant_id = ?`。 |
| `logger.info` | **`[blocker]`** | 日志直接输出整行订单数据，可能泄露手机号/地址。仅记录 `request_id`、`user_id`、`row_count`。 |
| `ids.join(",")` | **`[must-verify]`** | 缺少空数组与最大数量校验（如 `1..5000`），空数组会导致 SQL 语法报错。补边界校验与对应单测。 |
| `SELECT *` | **`[suggestion]`** | 显式列出导出字段，避免未来新增敏感内部列被意外导出。 |
| `toCsv(rows)` | **`[question]`** | 若字段以 `=`, `+`, `-`, `@` 开头，Excel 打开可能触发公式注入，业务端是否已做 CSV 转义？ |

> 图解占位 `P-287`：小粒度 PR、自动检查、同行评审、修改复审与合入打标的闭环流程图。目标文件 `assets/illustrations/code-review-engineering-collaboration/02-code-review-pr-loop.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

## 阶段二｜入门（第 6–10 课）

### 第 6 课 `【核心必学】` Conventional Commits：让提交信息表达机器可读意图

标准格式：`<type>(<scope>): <简明祈使句>`，可选正文解释“为何改”，footer 关联 Issue 或声明破坏性变更。

```text
feat(auth): 支持 OAuth2 PKCE 校验流程
fix(billing): 修复月末跨时区账单重复扣费 (#412)
refactor(parser): 提取 CSV 转义逻辑以降低嵌套层级
perf(search): 为商品标题查询增加复合索引
docs(adr): 新增消息队列选型决策记录 ADR-0007
ci(lint): 在 PR 流程增加 gitleaks 密钥扫描

feat(api)!: 移除 v1 已废弃的 /orders/legacy 端点

BREAKING CHANGE: 调用方需在 2027-01-31 前迁移至 GET /v2/orders，返回字段 amount 统一为整数分。
```

**错误做法 vs 正确做法**：把删除公共字段的破坏性提交写成 `fix: clean up response` → 自动化工具会误发修订号 `1.2.1` 而非主版本 `2.0.0`，导致下游升级后线上报错。

**自动化提交校验配置（Commitlint）**：

```json
// .commitlintrc.json（配合 Husky commit-msg 钩子与 CI 校验）
{
  "extends": ["@commitlint/config-conventional"],
  "rules": {
    "type-enum": [
      2, "always",
      ["feat", "fix", "docs", "test", "refactor", "perf", "build", "ci", "chore", "revert"]
    ],
    "header-max-length": [2, "always", 72],
    "subject-empty": [2, "never"]
  }
}
```

> **提示**：仓库本地钩子仅作快速反馈（可被 `--no-verify` 跳过），必须在 CI 服务端对 PR 标题或提交范围做二次校验。若采用 Squash Merge，重点强制校验 PR 标题符合规范即可。

### 第 7 课 `【核心必学】` 原子提交与历史整理：每个提交独立可解释、可回退

**原子提交**：一次提交只做一件完整的事，检出任意提交都应能编译通过。本地整理杂乱 WIP 提交可在**尚未推送到共享分支**的前提下使用交互式变基：

```bash
# 仅在个人未共享特性分支上整理最近 4 次提交
git rebase -i HEAD~4
# 编辑器中把零碎 "wip" / "fix typo" 改为 squash 或 fixup

# 若推送前发现某条已合并主干的提交有缺陷，安全撤销应使用 revert 而非强推重写
git revert <commit-sha>
```

**红线**：严禁对 `main`、`release/*` 等共享分支执行 `git push --force`；若必须更新自己独享的 PR 分支，仅允许 `git push --force-with-lease`。

### 第 8 课 `【核心必学】` 自动 Changelog 与发布说明：从提交到用户语言

面向工程内部的提交日志（如 `refactor(cache): adjust LRU eviction`）不能直接原样发给客户。发布说明由**自动分类草稿 + 人工编辑摘要**组成：

```markdown
## v2.0.0 (2026-12-26)
### 破坏性变更（需迁移）
- 移除 `/v1/orders/legacy`；请改用 `/v2/orders`（金额字段改为整数分）。

### 新功能
- 登录模块支持 OAuth2 PKCE 安全校验。

### 问题修复
- 修复月末跨时区账单重复扣费问题（#412）。

### 升级步骤与回滚
1. 执行 `migrate_20261226.sql`（向后兼容）；2. 滚动发布服务；3. 若异常，切回 `v1.9.4` 镜像。
```

### 第 9 课 `【核心必学】` SemVer 语义化版本：`MAJOR.MINOR.PATCH` 兼容契约

| 变更场景 | 升级级别 | 示例 (`1.4.2` →) | 消费者动作 |
| --- | --- | --- | --- |
| 删除/重命名公共 API 字段或改变返回语义 | **MAJOR** | `2.0.0` | 需修改调用代码 |
| 新增可选字段、新端点（完全向后兼容） | **MINOR** | `1.5.0` | 可直接升级并按需启用 |
| 修复内部缺陷、性能优化、不改外部契约 | **PATCH** | `1.4.3` | 建议直接升级 |
| 破坏性变更预发布测试版 | **Pre-release** | `2.0.0-rc.1` | 仅限灰度测试 |

**注意**：在 `0.x.y` 初始探索阶段，公共接口尚不稳定；一旦对外承诺稳定服务或发布公共 SDK，必须从 `1.0.0` 起严格遵守 SemVer。

**破坏性数据库/接口变更无停机三步法（Expand-and-Contract）**：

直接在一个 PR 中重命名线上字段或删表列会导致发布瞬间旧服务实例崩溃。应拆为三个独立阶段推进：

```text
第 1 阶段 (Expand)：   新增新列 new_name，代码双写 old_name + new_name，读兼容两边
第 2 阶段 (Migrate)：  后台批量回填历史旧数据 → 切读流量至 new_name → 观察稳定
第 3 阶段 (Contract)： 下一个主版本发布确认零读取后，移除旧列与双写代码
```

**典型错误**：同一个迁移脚本同时执行 `ALTER TABLE orders RENAME COLUMN amount TO amount_cents` 与发布新代码——滚动更新期间旧容器报错 `Unknown column 'amount'`。

### 第 10 课 `【核心必学】` Issue、标签、里程碑与验收标准（DoD）

模糊需求（“优化导出功能”）会直接导致无限返工。标准 Issue 须包含 **用户结果、边界与非目标、验收条件、依赖与风险**：

```markdown
### 目标与背景
运营在导出一万行以上订单时超时失败，需支持异步导出并站内下载。

### 非目标（本期不做）
- 不支持自定义 SQL 导出；不改变现有 Excel 列顺序。

### 验收标准 (Acceptance Criteria)
- [ ] 单次导出 10 万行在 60 秒内生成文件，不阻塞主请求。
- [ ] 导出文件仅允许发起者本人及同租户管理员下载（防越权）。
- [ ] 临时文件 24 小时后自动清理。
```

## 阶段三｜进阶（第 11–16 课）

### 第 11 课 `【核心必学】` Trunk-Based Development：短分支与 Feature Flag

所有开发者围绕单一主干 `main` 高频集成（分支生命周期 ≤ 1–2 天），未完成功能通过**功能开关（Feature Flag）**隐藏在暗发布路径中：

```python
# 用开关隔离新结算流程，出现线上异常无需回滚整包即可秒级关闭
if feature_flags.is_enabled("new_checkout_v2", user_id=ctx.user_id):
    return run_checkout_v2(order)
return run_checkout_v1(order)
```

**开关治理要求**：每个开关在创建时必须登记**负责人、默认安全值、清理截止日期**；全量稳定后 2–4 周内发 PR 删除旧分支代码，防止开关组合爆炸。

### 第 12 课 `【核心必学】` GitHub Flow：主干 + 短特性分支轻量协作

```text
main ──●─────────●──────────●──────● (随时可部署)
        \       /            \    /
         ●──●──● (feat/412)   ●──● (fix/419)
           PR+CI+Review         PR+CI+Review
```

七步闭环：① 从 `main` 切短分支 → ② 小步原子提交 → ③ 开 PR 填模板 → ④ 自动 CI/扫描全绿 → ⑤ 同行评审通过 → ⑥ 合并至 `main` 并删分支 → ⑦ 自动发布并保留一键回滚镜像。

### 第 13 课 `【核心必学】` GitFlow 与发布分支：适用场景与代价

```text
main    ──●───────────────────────● (v1.0.0) ────● (v1.0.1)
           \                     / \            /
release/1.0 ─────●───────●──────●   ●──(hotfix)●
                /         \          \
develop ──●──●──●──●──●────●──────────● (cherry-pick 回合！)
```

- **代价**：长期双主干（`main` + `develop`）导致合并冲突累积、测试重复执行、hotfix 易漏回 `develop`。
- **价值**：当客户端/SDK/嵌入式设备必须同时维护 `1.x` 与 `2.x` 多条线上不兼容版本时，发布分支提供了清晰的补丁隔离轨道。

**多版本紧急修复 `cherry-pick` 标准命令（避免遗漏回溯来源）**：

```bash
# 1. 在主干完成并合并修复 PR（假设合并提交为 a1b2c3d）
# 2. 基于需要修补的旧发布分支切出热修分支
git fetch origin
git switch -c hotfix/1.4-billing origin/release/1.4

# 3. 使用 -x 参数在提交信息里自动附加 "(cherry picked from commit ...)" 便于审计
git cherry-pick -x a1b2c3d

# 4. 推送并走精简 PR + CI + 打修订标签 v1.4.3
git push -u origin hotfix/1.4-billing
git tag -a v1.4.3 -m "fix(billing): 修复月末跨时区账单重复扣费"
git push origin v1.4.3
```

### 第 14 课 `【核心必学】` 分支策略选型决策表

| 产品形态 | 推荐策略 | 理由 |
| --- | --- | --- |
| 持续部署的 Web / 微服务后端 | **Trunk-Based / GitHub Flow** | 单一线上版本，发布快、合并摩擦低 |
| 桌面软件 / App / 公共 SDK（多版本并行） | **发布分支模型（精简 GitFlow）** | 需向旧版本定向 cherry-pick 安全修复 |
| 强监管 / 金融核心（需冻结审批与审计） | **主干 + 受保护 `release/*` 分支** | 便于留存发版冻结窗口与双人审批证据 |

> 图解占位 `P-286`：Trunk-Based 短分支、GitHub Flow 与 GitFlow 多分支泳道对比图。目标文件 `assets/illustrations/code-review-engineering-collaboration/01-branch-strategies-compare.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

### 第 15 课 `【核心必学】` 评审吞吐与 WIP 限流：等待中的 PR 也是库存

打开 15 个无人评审的 PR 会造成高昂的上下文切换与合并冲突。团队建立轻量 SLA：
- **首次响应时间** ≤ 1 个工作日（紧急修复 ≤ 1 小时）；
- **单人并发 WIP 上限**：同时处于“开发中 / 待评审”的需求不超过 2–3 项，优先帮同事审完已有 PR 再开新分支；
- **拆分等待指标**：区分“等自动 CI”、“等评审者首评”、“等作者返工”，定位真正瓶颈而非笼统催人。

<!-- WIDGET:pr_semver_lab -->

### 第 16 课 `【核心必学】` RFC（征求意见稿）：在昂贵实现前对齐方案

跨团队接口、新存储组件或核心协议改动前先写 2 页 RFC，包含：**背景与约束、非目标、方案 A/B 对比（含成本/风险/可逆性）、放弃理由、决策人与截止时间**。

**反模式**：代码写完 3,000 行再补 RFC 只是走过场追认；无决策人与截止日期的 RFC 会演变成无限争论。

**可复用 RFC 精简模板（控制 1–2 页以内）**：

```markdown
# RFC-014：订单大批量异步导出方案
- 作者：@alice   决策人：@platform-lead   截止意见日期：2026-12-30
- 状态：Draft / Review / Approved / Rejected

## 1. 背景与目标
当前同步导出超过 1 万行常触发 504 超时。目标支持 10 万行内 60 秒完成、不占用主业务线程。

## 2. 非目标
不改导出列定义、不开放自定义 SQL 查询。

## 3. 候选方案对比
| 方案 | 优点 | 缺点/风险 | 预估工时 |
| --- | --- | --- | --- |
| A: 调大网关超时同步导出 | 改动最小 | 仍耗尽数据库连接池，治标不治本 | 0.5 人日 |
| B: 任务队列 + 对象存储预签名链接 | 解耦主链路、可重试限流 | 需维护 24h 自动清理策略 | 4 人日 |

## 4. 推荐方案与安全约束
推荐方案 B。下载接口强校验 `tenant_id` 与发起人，预签名链接有效期 15 分钟。
```

## 阶段四｜深入（第 17–21 课）

### 第 17 课 `【进阶精通】` ADR（架构决策记录）：存下“当初为什么”

ADR 存放在仓库 `docs/adr/0007-use-outbox-for-events.md`，随代码一同评审与演进：

```markdown
# ADR-0007：使用 Transactional Outbox 保障订单事件可靠投递

- 状态：已接受（Accepted）
- 日期：2026-12-26
- 决策人：订单与平台组

## 背景与约束
订单落库后直接发送 MQ 存在“库成功但消息丢失”窗口，当前团队无力运维完整 Debezium CDC 集群。

## 决策方案
采用本地 Outbox 事件表与订单同事务写入，由后台轮询进程幂等投递至 MQ。

## 备选方案与放弃理由
- 直接双写 MQ：网络抖动会导致状态不一致，放弃。
- 引入 Debezium CDC：运维复杂度高于当前日增 20 万单规模，暂缓。

## 已知后果与重审信号
- 接受秒级投递延迟与清理任务维护成本。
- 当日增事件超过 500 万或延迟要求 < 200ms 时，重审迁移至 CDC 方案。
```

决策推翻时**不删除旧 ADR**，仅将状态改为 `Superseded by ADR-0012`，保留完整决策演进史。

### 第 18 课 `【进阶精通】` 架构评审边界：分级触发避免“全会或无会”
**一句话：架构评审分级触发，避免“每个小改动都开大会”或“重大改动没人看”。**

| 变更等级 | 触发条件 | 所需评审层级 |
| --- | --- | --- |
| **L1 常规改动** | 单模块内部修复、样式、补单测 | 1 名同组工程师 PR 评审 |
| **L2 跨模块/契约** | 新增公共 API、改核心表字段、加依赖 | 模块负责人 + 消费方评审 |
| **L3 高风险横切** | 认证鉴权、支付资金、数据迁移、新中间件 | RFC/ADR + 安全与平台代表评审 |

- 架构评审分级触发，避免“每个小改动都开大会”或“重大改动没人看”。
- 可以定三档：轻量评审用于单模块、无跨服务契约、可快速回滚的改动，由模块 owner 在 PR 内看架构影响；标准评审用于新增外部依赖、数据库 schema、跨模块接口或性能敏感路径，要求写一页设计说明（背景、约束、方案、替代方案、风险、回滚），由相关 owner 异步评论；重大评审用于资金/权限/数据迁移、跨团队依赖或不可逆变更，需要同步会议和明确的决策记录。
- 分级标准写进团队文档，不靠个人感觉。

- 评审前准备比开会重要：作者先写清问题边界、非目标和容量假设，标出最需要别人挑战的两三个决策；评审者只聚焦架构风险，不把命名/格式拖进来。 会议输出必须落到决策、负责人、截止时间和待验证假设，不接受“大家再想想”就散会。 对紧急故障修复可先用轻量通道，但事后补架构复盘，检查是否留下长期债。
- 验收产出是一张评审分级表和一份样例设计记录，证明小改动不被流程拖慢、大改动不会绕过关键评审。
### 第 19 课 `【进阶精通】` 技术债登记与偿还：量化风险排优先级

用一张表把口头抱怨的“烂代码”转化为可排期工程风险：

| 债务项 | 触发频率 / 故障风险 | 拖慢变更耗时 | 偿还动作 | 触发窗口 |
| --- | --- | --- | --- | --- |
| 结算模块无并发幂等索引 | 高（大促偶发双扣） | 每次排障 4 小时 | 加唯一索引 + 兼容回滚开关 | 本迭代 P0 |
| 老报表服务依赖已停更库 | 低（无公网暴露） | 每季度升版本受阻 | 迁移至新 SDK | 下季度 20% 专项 |

每迭代预留固定比例（如 15%–20%）处理高影响债务，不做缺乏测试保护的大规模推倒重写。

- 技术债登记不是吐槽清单，而是带影响和偿还条件的风险账。 每条债写清位置、现象、为什么当时妥协、现在的影响（缺陷率、交付速度、安全/成本、人员依赖）、触发偿还的条件（例如并发到某阈值、第三方库 EOL、改动该模块时）、最小偿还方案和验证方式。
- 不要把所有“代码不好看”都记成债；没有业务影响的风格问题交给格式化和团队约定，真正要管的是会阻碍变更、制造事故或增加不可接受成本的债。

- 排优先级用“发生概率 × 影响 × 触达频率 ÷ 偿还成本”，并和产品一起决定何时还。 偿还最好绑定在相关业务变更上，例如改支付模块时顺手拆掉重复校验，而不是单独停下所有需求做大重构；大债拆成可回滚的小步，每一步有测试和指标。 定期检查债是否过时，已不用的模块直接归档而不是继续维护。
- 验收产出是一张债务看板：负责人、触发条件、计划、验证指标和最近复核日期；错误做法是只记“以后重构”却不设触发点，或借还债之名做无边界重写。 每季度要清理已失效的债务条目，避免看板只剩噪声。
### 第 20 课 `【进阶精通】` 跨团队交接与运行手册（Runbook）

代码合入不等于交付完成。涉及线上服务的交接须含 **1 页 Runbook**：服务用途与依赖拓扑、核心监控面板与告警阈值、常见 3 类故障定位命令、一键降级/回滚步骤、值班升级联系人与**受控密钥管理系统入口**（严禁把密码明文写进交接文档）。用“新人按文档独立演练一次小故障排查”作为交接完成标准。

**可复用 Runbook 最小模板**：

```markdown
# Runbook：order-export-worker
- 负责人组：@acme/order-team   升级渠道：值班群 / On-Call 轮值表
- 依赖组件：PostgreSQL 只读从库、Redis 队列、私有对象存储桶 `exports-prod`
- 密钥位置：受控 Vault 路径 `secret/prod/order-export`（禁写明文）

## 常见告警与快速止血
1. `ExportQueueLag > 500`：检查 Worker Pod OOM 或从库延迟；临时水平扩容 Worker 至 6 副本。
2. `ExportDownload403Spike`：核查预签名时钟偏移或租户鉴权配置变更，必要时切回前一镜像版本。

## 一键回滚步骤
1. 关闭入口开关 `export_async_enabled = false`（降级提示用户稍后重试）；
2. 部署回滚至上一个稳定 Tag（见发布记录）；3. 在事故群同步状态与恢复时间。
```

### 第 21 课 `【进阶精通】` 异步与远程评审礼仪
**一句话：异步与远程评审礼仪。**

- 跨时区协作时，在最终 Review 留言开头给出 5 行总结，避免作者猜语气：**① 总体结论**（Approve / Request Changes / Comment）；**② 阻断项清单**（链接到行号）；**③ 非阻断建议**；**④ 待异步确认的上下文问题**；**⑤ 下一步动作**（如“改完 `idempotency_key` 校验后可直接合并，无需再次等我起床”）。

- 异步和远程评审的核心是“上下文完整、反馈可行动、节奏可预期”。 作者发 PR 时写清背景、目标、非目标、验证方式、风险、截图和需要评审者重点看的文件/决策；改动大时先发设计摘要或录 3 分钟讲解，不要只丢一个链接说“PTAL”。
- 评审者按优先级给意见：阻断是正确性/安全/数据风险，建议是性能和可维护性，nit 是命名/格式；每条意见说明原因和可选方案，尽量给代码建议或测试用例，避免“这里不太好”这种让人猜的反馈。

- 远程协作要尊重时区和响应窗口：设定团队可接受的首次响应时间，紧急问题电话/即时消息，异步问题用评论线程；不要连续 @ 或跨时区深夜催。 作者对意见逐条回复，说明已改、为什么暂不改或提出替代；有分歧时用数据、最小复现或短会解决，不把争论拖成几十条线程。 评审通过后补一条总结，记录关键决策和遗留项。
- 验收产出是一份 PR 沟通样例：背景、优先级意见、作者回复、决策和后续任务，证明远程协作也能留下可追溯的工程判断。
## 阶段五｜精通（第 22–26 课）

### 第 22 课 `【进阶精通】` 评审容量与 `CODEOWNERS`：避免单点瓶颈

在仓库配置 `.github/CODEOWNERS`（或 GitLab 对应文件）自动指派评审组而非绑定单个员工姓名：

```text
# 格式：<路径模式>  @组织/团队组（至少两人轮换，防单点休假阻塞）
*                      @acme/core-devs
/db/migrations/        @acme/dba-group @acme/backend-leads
/infra/terraform/      @acme/platform-sre
/src/auth/             @acme/security-reviewers @acme/backend-leads
```

每月统计关键目录评审集中度：若超过 60% 的合并仅依赖同一位负责人，立即安排“影子评审（Shadow Review）”培养第二负责人。

### 第 23 课 `【进阶精通】` 自动门禁与人工判断分工

```yaml
# .github/workflows/pr-gate.yml — 确定性规则全部前移到 CI
name: PR Quality Gate
on: [pull_request]
jobs:
  checks:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }
      - name: Secret Scan
        run: gitleaks detect --no-banner --source .
      - name: Lint & Format
        run: npm run lint && npm run format:check
      - name: Unit Tests
        run: npm test -- --ci
```

**分工原则**：CI 负责 100% 确定性规则（格式、静态分析、密钥扫描、单测、依赖漏洞）；人工评审聚焦业务不变量、架构边界、权限隔离与可读性。**CI 全绿不等于可免除人工评审。**

**受保护分支门禁配置清单（GitHub / GitLab 通用）**：

| 规则项 | 推荐值 | 防护目标 |
| --- | --- | --- |
| Require PR/MR before merging | 开启（≥1 人批准，核心仓 ≥2 人） | 杜绝单人直推跳过评审 |
| Require status checks to pass | 必过 `lint`, `test`, `secret_scan` | 确保确定性门禁全绿 |
| Dismiss stale approvals | 开启 | 阻止获批后追加未审高风险提交 |
| Require conversation resolution | 开启 | 防止未关闭阻断意见被误合并 |
| Require up-to-date branch | 推荐开启（或配合合并队列） | 避免交叉冲突破坏主干 |
| Block force pushes & deletions | 开启 | 保护审计历史与主干可用性 |

**团队评审反模式 vs 健康模式速查**：

| 反模式 | 健康做法 |
| --- | --- |
| “橡皮图章”秒点 LGTM | 检查至少 1 个边界与失败路径再批准 |
| “资深专家守门”所有 PR 等一人 | 按领域拆 `CODEOWNERS` 组并轮换影子评审 |
| “借口紧急”永久关闭保护规则 | 留审计工单的临时通道 + 24h 补审 |
| PR 评论区变成设计架构辩论赛 | 超过 3 轮未达成一致转 15 分钟同步通话或写 RFC |

### 第 24 课 `【进阶精通】` 安全、隐私与合规评审检查单

凡涉及账号认证、支付退款、数据导出、第三方 Webhook 或文件上传的 PR，必须核验：
1. **授权校验**：是否每次操作均校验资源归属与当前角色权限（防越权）；
2. **输入与注入防护**：SQL 使用参数化绑定、文件路径防目录穿越、HTML 输出防 XSS；
3. **凭据与日志脱敏**：无硬编码密钥/令牌，日志不打印明文手机号、身份证、Token 或请求体密码；
4. **供应链依赖**：新增开源包核对官方来源、维护活跃度与开源许可证合规性。
5. **敏感缺陷讨论保密**：发现可利用漏洞时通过私有安全通道上报，不把利用步骤公开贴进普通 PR 评论。

### 第 25 课 `【进阶精通】` 无指责事故复盘模板

复盘聚焦**系统防线缺失**而非追究个人粗心：

```markdown
# 事故复盘：2026-12-20 订单取消接口偶发越权（SEV-2）
- 影响范围：持续 18 分钟，影响 3 笔测试租户异常取消（无资金损失）。
- 发现与恢复时间线：14:02 发布 → 14:11 告警触发 → 14:15 开关回滚 → 14:20 恢复。
- 五个为何（摘要）：接口缺租户过滤 → 评审漏查权限边界 → 自动化用例无跨租户测试 → 无统一数据访问中间件拦截。
- 已有防线（奏效）：灰度监控 9 分钟发现异常、Feature Flag 4 分钟完成无损止血。
- 行动项（带负责人与截止日）：
  1. [2026-12-24 @张工] 在 DAO 层强制注入租户上下文。
  2. [2026-12-27 @李工] 集成测试新增跨租户越权阻断必跑用例。
```

### 第 26 课 `【进阶精通】` 质量度量与反指标（避免数字表演）

采用 DORA 工程效能框架结合反指标平衡质量与速度，**指标仅用于团队复盘改进，严禁用于个人绩效排名**：

| 健康领先指标 | 度量目的 | 禁止使用的个人考核指标（会导致刷量） |
| --- | --- | --- |
| **变更前置时间（PR 开到合入）** | 发现评审与流水线等待瓶颈 | 按每日提交数 / 代码行数考核 |
| **变更失败率 & MTTR** | 衡量发布稳定性与止血速度 | 按提 PR 评论条数或挑错数考核 |
| **小 PR 占比（≤400 行）** | 鼓励拆分与降低评审认知负荷 | 按“找到 Bug 数”惩罚开发作者 |

- 质量度量要避免数字表演。 代码评审可以看“评审响应时长、缺陷在哪个阶段被发现、返工率、PR 大小、关键路径的测试覆盖和变更失败率”，但不要按评论条数、代码行数或“发现 Bug 数”给个人排名，否则会制造刷评论、拆小问题或故意不给通过。
- 指标要说明口径、样本量和反指标，例如缩短评审时长可能以漏掉风险为代价，就要同时看线上回归和评审逃逸。

- 度量用于改进流程而不是评价个人。 每月抽样复盘：哪些问题本来能在设计/测试阶段发现、哪类 PR 经常返工、哪些模块长期缺 owner、评审是否被少数人瓶颈。 针对原因调整 PR 模板、拆分策略、CI 检查或分工，而不是发一张排行榜。 对数据异常先检查口径和样本，公开讨论指标被钻空子的风险。
- 验收产出是一页质量仪表盘：指标、口径、趋势、反指标、采取的行动和效果；错误做法是把评论数、提交行数当生产力，最后大家只做容易变好看的表面工作。 所有指标都要能回到真实缺陷或交付结果，不能只展示好看的变化。

> **配套实战工程**：[taskhub-fullstack](../../projects/taskhub-fullstack/README.md) 可直接运行。建议动手：审查鉴权、错误码、密钥管理与测试缺口并写清改动依据。
#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：给一个真实变更生成可执行的 PR 门禁：检查目标、非目标、回滚、证据、改动规模与高风险模式。

**Lv1｜零基础最小版（10 分钟跑通）**

最低版本：`Python 3.12+`、`Git 2.40+`。

建目录（exact 命令）：

```bash
mkdir -p review-lab && cd review-lab
```

准备最小 PR 描述与补丁样例：

```bash
cat > PR.md <<'MD'
目标：为缓存增加过期边界
非目标：不改持久化存储
回滚：revert 本次提交即可恢复旧逻辑
证据：pytest tests/test_cache.py 通过
MD
cat > change.diff <<'DIFF'
diff --git a/src/cache.py b/src/cache.py
--- a/src/cache.py
+++ b/src/cache.py
@@ -1 +1 @@
-return value
+return value if now < expires_at else None
diff --git a/tests/test_cache.py b/tests/test_cache.py
--- a/tests/test_cache.py
+++ b/tests/test_cache.py
@@ -1 +1 @@
-assert value
+assert expired_value is None
DIFF
```

完整代码 `review_gate.py`：按评审清单机械化阻断缺项、超 400 行与危险模式。

```python
from pathlib import Path
import re
import sys

MAX_CHANGED_LINES = 400
REQUIRED = ("目标", "非目标", "回滚", "证据")

def parse_pr(text: str) -> dict[str, str]:
    sections = {}
    # 模板字段缺失时保留空值，交给统一门禁一次性报出
    for line in text.splitlines():
        if "：" in line:
            key, value = line.split("：", 1)
            sections[key.strip()] = value.strip()
    return sections

def parse_diff(text: str) -> tuple[list[str], int]:
    files = re.findall(r"^diff --git a/(\S+) b/\S+$", text, re.M)
    changed = 0
    # 只数真实增删行，避免 diff 文件头把变更规模放大
    for line in text.splitlines():
        if line.startswith(("+++", "---", "@@", "diff ", "index ")):
            continue
        if line.startswith(("+", "-")):
            changed += 1
    return files, changed

def main() -> None:
    pr_text = Path(sys.argv[1] if len(sys.argv) > 1 else "PR.md").read_text(
        encoding="utf-8"
    )
    diff_text = Path(sys.argv[2] if len(sys.argv) > 2 else "change.diff").read_text(
        encoding="utf-8"
    )
    sections = parse_pr(pr_text)
    missing = [key for key in REQUIRED if not sections.get(key)]
    if missing:
        raise SystemExit(f"PR_GATE_FAIL missing={','.join(missing)}")
    files, changed = parse_diff(diff_text)
    if not files or changed == 0:
        raise SystemExit("PR_GATE_FAIL empty_diff")
    if changed > MAX_CHANGED_LINES:
        raise SystemExit(f"PR_GATE_FAIL changed={changed}")
    # 风险标记用例在合并前 fail closed，不进入人工抽查队列
    if "<<<<<<<" in diff_text or "eval(" in diff_text:
        raise SystemExit("PR_GATE_FAIL risk_marker")
    touches_code = any(path.startswith("src/") for path in files)
    has_test = any(path.startswith("tests/") for path in files)
    if touches_code and not (has_test or "测试" in sections["证据"]):
        raise SystemExit("PR_GATE_FAIL missing_test_evidence")
    print(f"review_gate=PASS files={len(files)} changed={changed} sections=4")

if __name__ == "__main__":
    main()
```

运行命令与预期输出：

```bash
python review_gate.py PR.md change.diff
```

```text
review_gate=PASS files=2 changed=4 sections=4
```

真实报错：删掉 `PR.md` 的“回滚”行后退出：`PR_GATE_FAIL missing=回滚`。修法：在 PR 描述补上 `回滚：revert 本次提交并恢复旧配置`，再重跑脚本。

**Lv2｜进阶升级（正规大厂目录结构）**

```text
collab-repo/
├── .github/pull_request_template.md # 目标/非目标/证据/回滚
├── .github/workflows/review.yml     # CI 运行 PR 与 ADR 门禁
├── docs/adr/0007-cache-eviction.md  # 架构决策记录
├── scripts/review_gate.py           # 改动大小与风险检查
├── scripts/adr_lint.py              # ADR 与提交标题检查
├── src/cache/                       # 业务源码
└── tests/cache/                     # 可复现测试证据
```

关键增量 `adr_lint.py`：检查 ADR 是否有状态、背景、决策、两个备选方案、后果与回滚，并校验语义化 PR 标题。

```python
from pathlib import Path
import re
import sys

REQUIRED = ("状态", "背景", "决策", "备选方案", "后果", "回滚")
TITLE = re.compile(r"^(feat|fix|docs|refactor|test|chore|perf)(\([^)]+\))?: .+$")

def main() -> None:
    adr_path = Path(sys.argv[1])
    title = sys.argv[2]
    text = adr_path.read_text(encoding="utf-8")
    # ADR 必须把状态、背景、后果和回滚写全，避免只留口头决策
    missing = [part for part in REQUIRED if f"{part}：" not in text]
    if missing:
        raise SystemExit(f"ADR_FAIL missing={','.join(missing)}")
    alternatives_block = text.split("备选方案：", 1)[1].split("后果：", 1)[0]
    # 至少记录两种被否决方案，保证取舍过程可复审
    alternative_count = len(re.findall(r"(?m)^\s*[-*]\s+\S", alternatives_block))
    if alternative_count < 2:
        raise SystemExit("ADR_FAIL alternatives<2")
    if not TITLE.match(title):
        raise SystemExit("TITLE_FAIL expected feat(scope): summary")
    # 标题格式用于生成可追溯发布说明，不合法就阻断合并
    print(
        f"adr=PASS alternatives={alternative_count} "
        f"title=PASS path={adr_path.name}"
    )

if __name__ == "__main__":
    main()
```

把上面的代码保存为 `scripts/adr_lint.py`（与目录树一致），再准备样例并运行：

```bash
mkdir -p scripts docs/adr
cat > docs/adr/0007-cache-eviction.md <<'MD'
# ADR 0007：缓存过期策略
状态：Accepted
背景：热点键长期占用内存
决策：采用有界 TTL 与容量淘汰
备选方案：
- 只做 TTL，不限制容量
- 只做 LRU，不设过期时间
后果：读路径增加一次时间比较
回滚：关闭开关并恢复旧策略
MD
python scripts/adr_lint.py docs/adr/0007-cache-eviction.md "feat(cache): add bounded ttl"
```

```text
adr=PASS alternatives=2 title=PASS path=0007-cache-eviction.md
```

**Lv3｜准上线加固（Production Readiness Gate）**

- **密钥隔离**：评审样例与 CI 日志不贴真实令牌、私有 URL、客户数据；敏感配置用 `.env.example` 与仓库 Secret，发现泄露先吊销再清理。
- **可追踪评审**：门禁输出统一 JSON，包含 `pr_id`、提交 SHA、规则版本、耗时与命中规则；用户邮箱、Cookie、访问令牌全部脱敏。
- **稳定性与超时**：门禁只读文件、不执行 PR 代码；单次检查设置 60 秒超时，重复触发结果幂等，取消或失败时保留上次成功检查状态。
- **安全与权限**：CI 使用 `pull_request` 而非高权限 `pull_request_target`，`permissions: contents: read`；改鉴权、支付、迁移路径必须增加安全评审人和双人批准。
- **CI 与回滚**：PR 模板强制目标/非目标/证据/回滚，合并要求代码检查与 ADR；发布保留版本号，异常用 revert 回滚并记录 ADR 状态变化。
- **验收**：①缺少回滚、超过 400 行或测试证据不足的 PR 100% 被门禁拦截；②同一提交连续运行两次检查，结果、规则命中与 SHA 完全一致。
- **简历**：示例写法（按团队报表替换数值）：为 12 个团队仓库建立 PR/ADR 门禁，评审前置发现 26 个风险，平均评审等待从 18 小时降至 5 小时。

## 附录

### 附录 A：PR/MR 检查表与 Conventional Commits 速查

- 评审顺序：变更说明（背景、最小范围、兼容性、回滚） → 正确性与边界（空值、并发、状态机、权限、事务清理） → 工程性（命名、职责、可观察错误日志、契约测试） → 安全与供应链（密钥、参数化 SQL、新增依赖来源与许可证、日志脱敏） → 结论与严重级别标签（`[blocker]` / `[must-verify]` / `[suggestion]` / `[question]` / `[nit]`）。

- Conventional Commits 常用 type：`feat`（新功能）、`fix`（修缺陷）、`docs`（文档）、`test`（测试）、`refactor`（纯重构）、`perf`（性能优化）、`build`（构建）、`ci`（流水线）、`chore`（杂务）、`revert`（回滚）。
- 破坏性变更在 type 后加 `!` 并在 footer 写 `BREAKING CHANGE:`。

### 附录 B：12 道折叠自测

<details><summary>1. 为什么评审中应把缩进与引号争论交给自动化工具？</summary>人工注意力有限，消耗在机械风格上会挤压对并发竞态、越权与数据损坏的检出能力。
</details>
<details><summary>2. PR 超过 400 行有效改动时通常应如何处理？</summary>按“前置重构 → 核心接口与开关 → 上层接入 → 文档”拆分为可独立构建回滚的多个小 PR。
</details>
<details><summary>3. 评审评论加 `[blocker]` 与 `[nit]` 前缀的意义是什么？</summary>明确区分阻断合并的风险与个人偏好，减少作者猜测与无谓拉扯。
</details>
<details><summary>4. 删除 API 返回字段应升级 SemVer 的哪一位？</summary>主版本号（MAJOR），因为破坏了现有消费者契约。
</details>
<details><summary>5. 为什么禁止对共享主干执行 `git push --force`？</summary>会改写他人已拉取的提交历史，造成协作冲突与审计链丢失；撤销已合入变更应使用 `git revert`。
</details>
<details><summary>6. Trunk-Based Development 依赖哪两项工程前提？</summary>可靠的自动化 CI 回归门禁，以及能隔离未完成代码与快速止血的 Feature Flag。
</details>
<details><summary>7. 什么产品形态更适合维护 `release/*` 发布分支？</summary>需长期同时维护多个不兼容版本的客户端、SDK、固件或强监管产品。
</details>
<details><summary>8. RFC 与 ADR 的核心区别是什么？</summary>RFC 在实现前征求多方意见做方案对齐；ADR 在决策敲定后记录最终选型、被弃方案、代价与重审信号。
</details>
<details><summary>9. `CODEOWNERS` 绑定个人账号有什么隐患？</summary>单人休假或离职会阻塞所有相关目录合入；应绑定至少两名成员的团队组并定期轮换。
</details>
<details><summary>10. CI 全绿后是否还需要人工评审？</summary>需要。自动化门禁只覆盖确定性规则，无法替代业务语义、并发模型与越权逻辑审查。
</details>
<details><summary>11. 无指责复盘的核心产出是什么？</summary>还原时间线、识别生效与缺失的系统防线，并落实带负责人和截止日的工程改进项，而非停在“加强培训”。
</details>
<details><summary>12. 为什么不能按提交数或代码行数考核工程师？</summary>会激励拆碎无意义提交、堆积冗余代码、隐报问题并回避高风险关键任务。
</details>

### 附录 C：常见问题排查表

| 症状 | 常见根因 | 排查动作 | 改进措施 |
| --- | --- | --- | --- |
| PR 积压无人评审 | 单 PR 过大、WIP 无上限或所有者单点 | 统计等待耗时落在哪一阶段 | 拆分 PR ≤400 行、限制并发 WIP、扩充 `CODEOWNERS` 组 |
| 合并后频繁线上报错 | 仅测快乐路径、缺灰度开关 | 回查事故时间线与漏测边界 | 强制填 PR 边界与回滚模板、高风险变更接入开关 |
| Changelog 失真错版 | 提交 type 随意标或漏标 `!` | 审计近期提交记录 | 启用 Commitlint 并在发版前人工核对用户级说明 |
| Feature Flag 堆积失控 | 开关只增不减无人清理 | 定期扫描超 30 天全量开关 | 建开关台账并设定清理截止日任务 |
| 评审氛围紧张防御 | 使用攻击性措辞、偏好当阻断 | 抽检高频拉扯 PR 评论 | 推行前缀分级标签与“对事不对人”证据化表达 |

#### R3 定向补强 · code-review-engineering-collaboration

##### 反适用边界：什么时候不要用
- 拼写、格式和明显静态问题先让自动工具处理，不占用多人逐行指出；涉及几十个文件的大迁移已证明等价时，不应用拥挤 diff 强迫审查猜测，改用分层提交与自动差异证据。 紧急回滚可先止血，但“线上很急”不是永久绕过审查：事后补看原因、代码和恢复测试。
- 评论不要只给“这里不好”，应说明风险与建议；也不要为了显得严格要求作者遵循个人偏好。 不能用审查替代集成测试、威胁建模和运行监控。

##### 学习方法：先复述意图再找反例
读 PR 先看目标、影响范围、数据迁移和测试，再顺着一个真实输入走。假学习是凭变量名审美给结论；应至少提出一个可能失败的边界、一个可验证问题或明确“此部分已核对”。每次评论按严重度区分阻塞、建议和问题，作者逐条回应，不靠表情猜。复盘保留哪些评论真的避免了缺陷，避免流程变成人际评分。

##### 最小实践闭环：把 600 行改成可审查的一组
- 虚构一个订单状态修改，把提取纯函数、加唯一约束、迁移和 UI 文案拆成有依赖顺序的小提交，每个提交可编译且说明为何。 为并发重复请求写一个失败用例，在修后转绿；同时列出权限、回滚与日志脱敏检查。
- 完成证据包括审查清单、作者与 reviewer 的一次往返、阻塞项验证、机器检查、被否决建议及理由、合并前最终 diff 和回滚方法。 目标是让陌生人能在十五分钟内理解改动及风险，不是让评论数量很多。

### 实战要点与随身工具箱

#### 一、评审先找“会伤到谁”，再谈代码好不好看
拿到 PR 先读说明与范围，确认谁依赖这条路径、坏了有什么后果、有哪些验证证据；再沿输入、权限、状态机、并发与清理逐层核查。格式交由工具，人聚焦风险。

#### 二、分支和版本都是对外承诺
短分支依赖随时可发布的自动化门禁与开关；发布分支解决多版本兼容但增加合并成本。版本号与迁移说明直接面向消费者，遇到事故先靠开关或回滚恢复用户，再深挖根因。

#### 三、协作改进看数据不看人头
持续追踪变更前置时间、变更失败率与小 PR 占比，拒绝个人刷量考核；每月复盘 2–3 个真实 PR 与事故，把教训固化进模板、CI 门禁与 ADR 文档中。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`PR`** | Pull Request | 合并请求：提交代码前请队友审查改动再合入主分支 |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`MR`** | Merge Request | 合并请求（GitLab 里的 PR） |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`YAML`** | YAML Ain't Markup Language | 靠缩进表示层级的配置文件格式（Docker/K8s/CI 常用） |
| **`XSS`** | Cross-Site Scripting | 跨站脚本攻击：往网页塞恶意 JS 偷凭证或冒充操作 |
| **`SSH`** | Secure Shell | 加密远程登录协议，运维安全连进 Linux 服务器敲命令 |
| **`SLA`** | Service Level Agreement | 对外承诺的服务可用率合同（如 `99.9%`） |
| **`MTTR`** | Mean Time To Repair | 平均故障恢复时间：出事到修好平均多久 |
| **`LRU`** | Least Recently Used | 最近最少使用缓存淘汰策略 |
| **`CSV`** | Comma-Separated Values | 逗号分隔纯文本表格，Excel 和代码都能直接读写 |
| **`SQL`** | Structured Query Language | 结构化查询语言：跟关系型数据库查数改数的通用语言 |
| **`Git`** | Git | 分布式版本控制工具：记录代码历史、支持分支协作和回滚 |


### 精通级毕业验收项目与交付标准（代码评审、分支策略、语义化版本与 ADR：高质量工程协作（26 课 + 3 附录））

- **综合实战任务**：搭建一条包含回归用例、报告输出与失败截图/日志归档的自动化验证流程。核心检验术语：`PR`、`SDK`、`API`、`MR`。
- **安全与边界红线**：版本控制禁提交密钥与大临时产物，留清 README 复现步骤。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 能稳定区分“真实业务缺陷”与“脆弱用例/环境抖动” | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 盲目堆一堆依赖固定 `sleep` 的脆测试，失败了没人信 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
