-- Churn rate by number of products held
SELECT NumOfProducts,
       COUNT(*)                              AS customers,
       SUM(Exited)                           AS churned,
       ROUND(100.0 * SUM(Exited) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY NumOfProducts
ORDER BY NumOfProducts;
