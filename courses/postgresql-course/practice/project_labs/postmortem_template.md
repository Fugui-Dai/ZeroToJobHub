# PostgreSQL 故障排查与复盘报告（Postmortem 模板）

> 完成 `incident_lab.sql` 的 4 个实验后，把下面 `[方括号]` 里的内容换成你自己的**真实数据、截图和 SQL**，放进 GitHub 作品集里！

## 实验环境
- PostgreSQL 版本：`[如 PostgreSQL 19.x / 18.x / 17.x]`
- 运行方式：`[Windows / macOS / Linux 本机 或 Docker Compose]`
- 测试数据规模：`[如 200,000 行]`

---

## 故障 1：慢查询与函数包裹导致索引失效
- **现象与复现 SQL**：`[贴 SQL]`
- **排查依据（EXPLAIN ANALYZE 关键行）**：
  - 优化前：`[Seq Scan / Execution Time: XX.XX ms / Buffers read: XX]`
  - 优化后：`[Index Scan / Execution Time: X.XX ms]`
- **根因**：`[无索引 / LOWER(email) 导致普通 B-Tree 失效]`
- **修复与防再发规范**：`[建索引 / 表达式索引；线上一律加 CONCURRENTLY 并设 lock_timeout]`

---

## 故障 2：双会话死锁（Deadlock）
- **复现过程**：`[窗口 A 先锁 id=1 再锁 id=2；窗口 B 反序]`
- **捕获报错原文**：`[ERROR: deadlock detected ...]`
- **根因与排查 SQL**：`[pg_blocking_pids() 截图/输出]`
- **根治措施**：`[统一按主键升序加锁，缩短事务持锁时长]`

---

## 故障 3：高频更新引发死元组堆积与表膨胀
- **观测指标**：
  - 更新前表体积：`[X MB]`
  - 5 次整表更新后体积：`[X MB]`，死元组 `n_dead_tup = [XXXXX]`
  - 执行 `VACUUM ANALYZE` 后体积：`[X MB]`（解释为何未立即缩小给操作系统！）
- **生产治理策略**：`[调优单表 autovacuum 阈值；极端膨胀避开 VACUUM FULL，PG 18 及更早用 pg_repack，PG 19 可评估原生 REPACK (CONCURRENTLY)]`

---

## 故障 4：误删核心表与备份恢复演练
- **备份命令**：`pg_dump -Fc ...`
- **事故与恢复耗时**：`[如 12 秒恢复完成]`
- **数据校验**：恢复前 `200,000` 行 → 恢复后 `[200,000]` 行，金额校验一致 ✅
- **防再发措施**：`[遵循 3-2-1 备份原则；应用账号回收 DROP 权限；定期做恢复演练；生产配置 PITR]`
