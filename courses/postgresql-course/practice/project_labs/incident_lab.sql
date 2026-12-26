-- =====================================================================
-- 项目四（第 56 课）：4 大线上灾难本地复现实验脚本 (incident_lab.sql)
-- 请仅在本地练习库（bookstore 或新建 incident_lab 库）分段手动运行，
-- 切勿一口气全选执行，因为“死锁”需要开两个窗口！
-- =====================================================================

-- ---------------------------------------------------------------------
-- 灾难 1：慢查询与索引失效
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS lab_orders;
CREATE TABLE lab_orders (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id BIGINT NOT NULL,
    email TEXT NOT NULL,
    amount NUMERIC(10, 2) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL
);

INSERT INTO lab_orders (customer_id, email, amount, created_at)
SELECT
    (random() * 20000)::INT + 1,
    'User' || g || '@example.com',
    ROUND((random() * 300 + 20)::NUMERIC, 2),
    '2026-01-01'::TIMESTAMPTZ + (random() * 365) * INTERVAL '1 day'
FROM GENERATE_SERIES(1, 200000) AS g;
ANALYZE lab_orders;

-- Step A（记录优化前耗时：预计 Seq Scan，数十毫秒）
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, amount FROM lab_orders WHERE customer_id = 1234;

-- Step B（修复：建索引后再测一次！）
CREATE INDEX idx_lab_orders_customer ON lab_orders(customer_id);
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, amount FROM lab_orders WHERE customer_id = 1234;

-- Step C（复现函数导致索引失效 -> 改用表达式索引）
CREATE INDEX idx_lab_orders_email ON lab_orders(email);
EXPLAIN ANALYZE SELECT id FROM lab_orders WHERE LOWER(email) = 'user12345@example.com'; -- 失效！
CREATE INDEX idx_lab_orders_email_lower ON lab_orders(LOWER(email));
EXPLAIN ANALYZE SELECT id FROM lab_orders WHERE LOWER(email) = 'user12345@example.com'; -- 命中！

-- ---------------------------------------------------------------------
-- 灾难 2：双会话死锁复现（需要开窗口 A 和窗口 B！）
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS lab_accounts;
CREATE TABLE lab_accounts (id INT PRIMARY KEY, balance INT NOT NULL);
INSERT INTO lab_accounts VALUES (1, 1000), (2, 1000);

-- [窗口 A 第1步] BEGIN; UPDATE lab_accounts SET balance = balance - 10 WHERE id = 1;
-- [窗口 B 第1步] BEGIN; UPDATE lab_accounts SET balance = balance - 10 WHERE id = 2;
-- [窗口 A 第2步] UPDATE lab_accounts SET balance = balance + 10 WHERE id = 2;  -- 阻塞
-- [窗口 B 第2步] UPDATE lab_accounts SET balance = balance + 10 WHERE id = 1;  -- 约 1 秒后报错 deadlock detected！
-- 排查：开第 3 个窗口执行：
-- SELECT pid, pg_blocking_pids(pid) AS blocked_by, LEFT(query, 60) FROM pg_stat_activity WHERE cardinality(pg_blocking_pids(pid)) > 0;
-- 根治：所有代码统一按 id 从小到大顺序加锁！

-- ---------------------------------------------------------------------
-- 灾难 3：表膨胀与死元组飙升
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS lab_bloat;
CREATE TABLE lab_bloat (id INT PRIMARY KEY, payload TEXT);
INSERT INTO lab_bloat SELECT g, repeat('a', 100) FROM GENERATE_SERIES(1, 20000) AS g;

SELECT pg_size_pretty(pg_relation_size('lab_bloat')) AS size_before;
-- 反复整表更新 5 次，制造 10 万个死元组
UPDATE lab_bloat SET payload = repeat('b', 100);
UPDATE lab_bloat SET payload = repeat('c', 100);
UPDATE lab_bloat SET payload = repeat('d', 100);
UPDATE lab_bloat SET payload = repeat('e', 100);
UPDATE lab_bloat SET payload = repeat('f', 100);

SELECT pg_size_pretty(pg_relation_size('lab_bloat')) AS size_after_updates;
SELECT relname, n_live_tup, n_dead_tup, last_autovacuum
FROM pg_stat_user_tables WHERE relname = 'lab_bloat';

-- 普通 VACUUM：回收内部可复用空间，但物理文件一般不缩回操作系统
VACUUM ANALYZE lab_bloat;
SELECT pg_size_pretty(pg_relation_size('lab_bloat')) AS size_after_vacuum;

-- ---------------------------------------------------------------------
-- 灾难 4：误删关键表并用备份救回（在终端执行！）
-- ---------------------------------------------------------------------
-- 1) 提前备份：
--    pg_dump -Fc -U postgres -d bookstore -t lab_orders -f lab_orders_bak.dump
-- 2) 模拟事故：
--    DROP TABLE lab_orders;
-- 3) 恢复并校验行数：
--    pg_restore -U postgres -d bookstore lab_orders_bak.dump
--    SELECT COUNT(*) FROM lab_orders;   -- 应精确恢复到 200000 行！
