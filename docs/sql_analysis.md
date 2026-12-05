# SQL analysis

`src/load_db.py` loads the CSV into SQLite (`data/churn.db`, table `customers`). `src/run_sql.py` runs each file in
`sql/` and writes `results/sql_*.csv`.

## 1. Churn by geography (`01_churn_by_geography.sql`)
| Geography | Customers | Churned | Churn % | Avg balance |
|---|---|---|---|---|
| Germany | 2,509 | 814 | 32.44 | 119,730 |
| Spain | 2,477 | 413 | 16.67 | 61,818 |
| France | 5,014 | 810 | 16.15 | 62,093 |

Germany churns at about twice the rate of the other countries despite much higher balances.

## 2. Churn by age band (`02_churn_by_age_band.sql`, `CASE` bucketing)
| Age band | Customers | Churned | Churn % |
|---|---|---|---|
| < 30 | 1,641 | 124 | 7.56 |
| 30–39 | 4,346 | 473 | 10.88 |
| 40–49 | 2,618 | 806 | 30.79 |
| 50–59 | 869 | 487 | 56.04 |
| 60+ | 526 | 147 | 27.95 |

Churn peaks at ages 50–59.

## 3. Churn by number of products (`03_churn_by_products.sql`)
| Products | Customers | Churned | Churn % |
|---|---|---|---|
| 1 | 5,084 | 1,409 | 27.71 |
| 2 | 4,590 | 348 | 7.58 |
| 3 | 266 | 220 | 82.71 |
| 4 | 60 | 60 | 100.00 |

## 4. Churn by activity and gender (`04_churn_by_activity.sql`)
| Active | Gender | Customers | Churned | Churn % |
|---|---|---|---|---|
| 0 | Female | 2,259 | 725 | 32.09 |
| 0 | Male | 2,590 | 577 | 22.28 |
| 1 | Female | 2,284 | 414 | 18.13 |
| 1 | Male | 2,867 | 321 | 11.20 |

## 5. Balance quartiles, non-zero balances (`05_high_value_at_risk.sql`, CTE + `NTILE(4)` window)
| Quartile | Customers | Avg balance | Churn % |
|---|---|---|---|
| 1 | 1,596 | 81,902 | 20.61 |
| 2 | 1,596 | 110,269 | 27.38 |
| 3 | 1,596 | 129,155 | 25.31 |
| 4 | 1,595 | 158,008 | 23.01 |

Customers with a non-zero balance churn above the overall 20.37% rate in every quartile, which puts high-value
customers at risk.
