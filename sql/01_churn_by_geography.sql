-- Churn rate by country
SELECT Geography,
       COUNT(*)                              AS customers,
       SUM(Exited)                           AS churned,
       ROUND(100.0 * SUM(Exited) / COUNT(*), 2) AS churn_rate_pct,
       ROUND(AVG(Balance), 0)                AS avg_balance
FROM customers
GROUP BY Geography
ORDER BY churn_rate_pct DESC;
