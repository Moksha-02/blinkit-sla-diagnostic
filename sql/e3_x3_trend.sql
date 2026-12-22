-- Question E3 (X3): Weekly Evening share and compliance inside vs outside Evening
SELECT
    CAST(STRFTIME('%W', order_ts) AS INTEGER) - 43 AS week_num,
    COUNT(*) AS total_delivered,
    ROUND(100.0 * SUM(CASE WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 19 AND 21 THEN 1 ELSE 0 END) / COUNT(*), 2) AS evening_share_pct,
    ROUND(100.0 * SUM(CASE WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 19 AND 21 AND delivery_minutes <= 10 THEN 1 ELSE 0 END) /
          SUM(CASE WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 19 AND 21 THEN 1 ELSE 0 END), 2) AS evening_compliance_pct,
    ROUND(100.0 * SUM(CASE WHEN NOT (CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 19 AND 21) AND delivery_minutes <= 10 THEN 1 ELSE 0 END) /
          SUM(CASE WHEN NOT (CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 19 AND 21) THEN 1 ELSE 0 END), 2) AS non_evening_compliance_pct
FROM orders_clean
WHERE status = 'delivered'
GROUP BY week_num
ORDER BY week_num;
