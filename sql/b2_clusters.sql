-- Question B2: Rank dark-store clusters inside each city from worst to best late rate
WITH cluster_stats AS (
    SELECT
        city,
        cluster,
        COUNT(*) AS orders,
        SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END) AS late_orders,
        100.0 * SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END) / COUNT(*) AS late_rate_pct,
        ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_pct
    FROM orders_clean
    WHERE status = 'delivered'
    GROUP BY city, cluster
)
SELECT
    city,
    cluster,
    orders,
    late_orders,
    compliance_pct,
    DENSE_RANK() OVER (PARTITION BY city ORDER BY late_rate_pct DESC) AS worst_rank
FROM cluster_stats
ORDER BY city, worst_rank;
