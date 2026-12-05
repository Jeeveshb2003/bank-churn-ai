-- Churn rate by age band
SELECT CASE WHEN Age < 30 THEN '1) <30'
            WHEN Age < 40 THEN '2) 30-39'
            WHEN Age < 50 THEN '3) 40-49'
            WHEN Age < 60 THEN '4) 50-59'
            ELSE '5) 60+' END                AS age_band,
       COUNT(*)                              AS customers,
       SUM(Exited)                           AS churned,
       ROUND(100.0 * SUM(Exited) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY age_band
ORDER BY age_band;
