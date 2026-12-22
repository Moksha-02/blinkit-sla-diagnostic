-- Question A3: SLA compliance by week (STRFTIME %W weeks 44-47 mapped to Weeks 1-4)
SELECT
    CAST(STRFTIME('%W', order_ts) AS INTEGER) - 43 AS week_num,
    STRFTIME('%W', order_ts) AS iso_week,
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) AS on_time_orders,
    ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_pct
FROM orders_clean
WHERE status = 'delivered'
GROUP BY iso_week
ORDER BY iso_week;
