-- 1) 队列留存：首个活跃月为 cohort，再看 M+1 / M+2 是否仍活跃。
WITH monthly_activity AS (
    SELECT DISTINCT customer_id, substr(entry_date, 1, 7) AS active_month
    FROM journal_entries
    WHERE status = 'posted' AND customer_id IS NOT NULL
),
ordered_activity AS (
    SELECT
        customer_id,
        active_month,
        FIRST_VALUE(active_month) OVER (
            PARTITION BY customer_id ORDER BY active_month
        ) AS cohort_month,
        (
            CAST(substr(active_month, 1, 4) AS INTEGER)
            - CAST(substr(
                FIRST_VALUE(active_month) OVER (
                    PARTITION BY customer_id ORDER BY active_month
                ), 1, 4
            ) AS INTEGER)
        ) * 12
        + CAST(substr(active_month, 6, 2) AS INTEGER)
        - CAST(substr(
            FIRST_VALUE(active_month) OVER (
                PARTITION BY customer_id ORDER BY active_month
            ), 6, 2
        ) AS INTEGER) AS month_offset
    FROM monthly_activity
),
cohort_flags AS (
    SELECT
        cohort_month,
        customer_id,
        MAX(month_offset = 1) AS active_m1,
        MAX(month_offset = 2) AS active_m2
    FROM ordered_activity
    GROUP BY cohort_month, customer_id
)
SELECT
    cohort_month,
    COUNT(*) AS cohort_customers,
    SUM(active_m1) AS retained_m1,
    ROUND(100.0 * SUM(active_m1) / COUNT(*), 2) AS retention_m1_pct,
    SUM(active_m2) AS retained_m2,
    ROUND(100.0 * SUM(active_m2) / COUNT(*), 2) AS retention_m2_pct
FROM cohort_flags
GROUP BY cohort_month
ORDER BY cohort_month;

-- 2) 月度净现金流环比：LAG 读取上月，NULLIF 防除零。
WITH monthly_net AS (
    SELECT
        substr(e.entry_date, 1, 7) AS month,
        SUM(
            CASE l.direction
                WHEN 'D' THEN l.amount_cents
                ELSE -l.amount_cents
            END
        ) AS net_cents
    FROM journal_entries AS e
    JOIN journal_lines AS l ON l.entry_id = e.id
    JOIN accounts AS a ON a.id = l.account_id
    WHERE e.status = 'posted' AND a.code = '1002'
    GROUP BY substr(e.entry_date, 1, 7)
)
SELECT
    month,
    net_cents,
    LAG(net_cents) OVER (ORDER BY month) AS previous_net_cents,
    ROUND(
        100.0 * (
            net_cents - LAG(net_cents) OVER (ORDER BY month)
        ) / NULLIF(ABS(LAG(net_cents) OVER (ORDER BY month)), 0),
        2
    ) AS mom_growth_pct
FROM monthly_net
ORDER BY month;

-- 3) 每月费用账户 Top-N：ROW_NUMBER 允许稳定指定并列排序规则。
WITH expense_by_account AS (
    SELECT
        substr(e.entry_date, 1, 7) AS month,
        a.code AS account_code,
        a.name AS account_name,
        SUM(l.amount_cents) AS expense_cents
    FROM journal_entries AS e
    JOIN journal_lines AS l ON l.entry_id = e.id
    JOIN accounts AS a ON a.id = l.account_id
    WHERE e.status = 'posted'
      AND a.account_type = 'expense'
      AND l.direction = 'D'
    GROUP BY substr(e.entry_date, 1, 7), a.code, a.name
),
ranked AS (
    SELECT
        month,
        account_code,
        account_name,
        expense_cents,
        ROW_NUMBER() OVER (
            PARTITION BY month
            ORDER BY expense_cents DESC, account_code
        ) AS position
    FROM expense_by_account
)
SELECT month, position, account_code, account_name, expense_cents
FROM ranked
WHERE position <= 3
ORDER BY month, position;
