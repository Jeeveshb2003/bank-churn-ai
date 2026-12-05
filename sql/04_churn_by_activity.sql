-- Churn rate by active-member flag and gender
SELECT IsActiveMember,
       Gender,
       COUNT(*)                              AS customers,
       SUM(Exited)                           AS churned,
       ROUND(100.0 * SUM(Exited) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY IsActiveMember, Gender
ORDER BY IsActiveMember, Gender;
