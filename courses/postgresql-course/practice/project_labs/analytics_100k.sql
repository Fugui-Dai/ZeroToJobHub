-- =====================================================================
-- 项目二（第 54 课）：10 万行电商模拟数据生成与核心分析模板 (analytics_100k.sql)
-- 想升级到 100 万行？只需把下面的 100000 改成 1000000（耗时约几秒～十几秒）
-- 建议在独立新库中运行：CREATE DATABASE analytics_lab; \c analytics_lab
-- =====================================================================

SET client_encoding = 'UTF8';

DROP TABLE IF EXISTS fact_orders;
DROP TABLE IF EXISTS dim_users;

CREATE TABLE dim_users (
    user_id BIGINT PRIMARY KEY,
    city TEXT NOT NULL,
    channel TEXT NOT NULL,
    signup_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE fact_orders (
    order_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES dim_users(user_id),
    category TEXT NOT NULL,
    status TEXT NOT NULL,
    amount NUMERIC(10, 2) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL
);

-- 1. 生成 15,000 个用户（覆盖 2026 年全年）
INSERT INTO dim_users (user_id, city, channel, signup_at)
SELECT
    u,
    (ARRAY['上海','北京','深圳','杭州','广州','成都'])[(random() * 5)::INT + 1],
    (ARRAY['抖音','微信','小红书','搜索引擎','老客推荐'])[(random() * 4)::INT + 1],
    '2026-01-01 00:00:00+08'::TIMESTAMPTZ + (random() * 330) * INTERVAL '1 day'
FROM GENERATE_SERIES(1, 15000) AS u;

-- 2. 生成 100,000 笔订单（保证下单时间晚于注册时间）
INSERT INTO fact_orders (user_id, category, status, amount, created_at)
SELECT
    u.user_id,
    (ARRAY['科技','文学','童话','经管','工具书'])[(random() * 4)::INT + 1],
    (ARRAY['paid','paid','paid','paid','cancelled','refunded'])[(random() * 5)::INT + 1],
    ROUND((random() * 240 + 25)::NUMERIC, 2),
    u.signup_at + (random() * 90) * INTERVAL '1 day' + (random() * 86400) * INTERVAL '1 second'
FROM GENERATE_SERIES(1, 100000) AS g
JOIN LATERAL (
    SELECT user_id, signup_at
    FROM dim_users
    WHERE user_id = ((random() * 14999)::INT + 1)
) AS u ON true
WHERE g > 0;

CREATE INDEX idx_fact_orders_created ON fact_orders(created_at);
CREATE INDEX idx_fact_orders_user ON fact_orders(user_id);
ANALYZE dim_users;
ANALYZE fact_orders;

-- =====================================================================
-- 分析报表 1：月度 GMV、订单数、客单价、环比（统一北京时间口径！）
-- =====================================================================
WITH monthly AS (
    SELECT
        DATE_TRUNC('month', created_at AT TIME ZONE 'Asia/Shanghai')::DATE AS month,
        COUNT(*) AS order_cnt,
        COUNT(DISTINCT user_id) AS buyer_cnt,
        SUM(amount) AS gmv
    FROM fact_orders
    WHERE status = 'paid'
    GROUP BY 1
)
SELECT
    month,
    order_cnt,
    buyer_cnt,
    gmv,
    ROUND(gmv / NULLIF(order_cnt, 0), 2) AS aov,
    ROUND(100.0 * (gmv - LAG(gmv) OVER (ORDER BY month)) / NULLIF(LAG(gmv) OVER (ORDER BY month), 0), 2) AS mom_pct
FROM monthly
ORDER BY month;

-- =====================================================================
-- 分析报表 2：各获客渠道的客单价与营收占比
-- =====================================================================
SELECT
    u.channel,
    COUNT(*) AS order_cnt,
    SUM(o.amount) AS gmv,
    ROUND(100.0 * SUM(o.amount) / NULLIF(SUM(SUM(o.amount)) OVER (), 0), 2) AS gmv_share_pct
FROM fact_orders o
JOIN dim_users u ON u.user_id = o.user_id
WHERE o.status = 'paid'
GROUP BY u.channel
ORDER BY gmv DESC;

-- =====================================================================
-- 分析报表 3：首购月 Cohort 次月留存矩阵（超适合放进 Metabase 与简历！）
-- =====================================================================
WITH paid_months AS (
    SELECT DISTINCT
        user_id,
        DATE_TRUNC('month', created_at AT TIME ZONE 'Asia/Shanghai')::DATE AS order_month
    FROM fact_orders
    WHERE status = 'paid'
),
first_month AS (
    SELECT user_id, MIN(order_month) AS cohort_month
    FROM paid_months
    GROUP BY user_id
)
SELECT
    f.cohort_month,
    COUNT(*) AS cohort_size,
    ROUND(100.0 * COUNT(m1.user_id) / NULLIF(COUNT(*), 0), 2) AS m1_retention_pct,
    ROUND(100.0 * COUNT(m2.user_id) / NULLIF(COUNT(*), 0), 2) AS m2_retention_pct
FROM first_month f
LEFT JOIN paid_months m1
    ON m1.user_id = f.user_id AND m1.order_month = (f.cohort_month + INTERVAL '1 month')::DATE
LEFT JOIN paid_months m2
    ON m2.user_id = f.user_id AND m2.order_month = (f.cohort_month + INTERVAL '2 month')::DATE
GROUP BY f.cohort_month
ORDER BY f.cohort_month;
