-- High-balance customers (top quartile of non-zero balances) and their churn
WITH ranked AS (
  SELECT *, NTILE(4) OVER (ORDER BY Balance) AS balance_quartile
  FROM customers WHERE Balance > 0
)
SELECT balance_quartile,
       COUNT(*)                              AS customers,
       ROUND(AVG(Balance), 0)                AS avg_balance,
       ROUND(100.0 * SUM(Exited) / COUNT(*), 2) AS churn_rate_pct
FROM ranked
GROUP BY balance_quartile
ORDER BY balance_quartile;
