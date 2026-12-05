# Model results

Source files: `results/metrics.json`, `results/shap_importance.csv`, `results/risk_tiers.csv` (seed 42).

## Test-set performance (n = 2,000; 407 churners)
| Metric | Logistic Regression | XGBoost |
|---|---|---|
| ROC-AUC | 0.775 | **0.864** |
| Recall (churn) | 0.715 | **0.730** |
| Precision (churn) | 0.387 | **0.529** |
| F1 (churn) | 0.502 | **0.613** |
| 5-fold CV ROC-AUC (train) | 0.766 | **0.862** |

### Confusion matrices (rows = actual, columns = predicted)
**Logistic Regression**
| | Pred stay | Pred churn |
|---|---|---|
| Actual stay | 1,132 | 461 |
| Actual churn | 116 | 291 |

**XGBoost**
| | Pred stay | Pred churn |
|---|---|---|
| Actual stay | 1,328 | 265 |
| Actual churn | 110 | 297 |

XGBoost finds 6 more churners than the baseline while cutting false alarms by 196 (461 → 265).

![ROC curves](../charts/roc_curves.svg)

## SHAP feature importance (XGBoost, test set)
| Rank | Feature | Mean \|SHAP\| | Effect |
|---|---|---|---|
| 1 | Age | 0.852 | Higher age → higher risk |
| 2 | NumOfProducts | 0.766 | Non-linear (2 products lowest risk) |
| 3 | IsActiveMember | 0.409 | Active → lower risk |
| 4 | Gender (Male = 1) | 0.250 | Male → lower risk |
| 5 | Geography_Germany | 0.187 | Germany → higher risk |
| 6 | Balance | 0.151 | Mixed |
| 7 | AgeTenureRatio | 0.127 | Mixed |
| 8 | EstimatedSalary | 0.123 | Weak |

![SHAP summary](../charts/shap_summary.svg)

## Risk tiers (5-fold out-of-fold, all 10,000 customers)
| Tier | Customers | % of customers | Actual churn | Share of churners | Avg age | Avg products | Active share |
|---|---|---|---|---|---|---|---|
| High | 1,844 | 18.4% | 65.4% | 59.2% | 47.8 | 1.44 | 27.9% |
| Medium | 2,340 | 23.4% | 22.2% | 25.5% | 40.6 | 1.26 | 50.4% |
| Low | 5,816 | 58.2% | 5.4% | 15.3% | 35.5 | 1.67 | 59.4% |

The High tier churns at about 12 times the Low tier's rate. Contacting only the High tier (18% of customers) reaches
59% of churners.

![Risk tiers](../charts/risk_tiers.svg)
