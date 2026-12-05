# Data dictionary

Source: [Kaggle – shrutimechlearn/churn-modelling](https://www.kaggle.com/datasets/shrutimechlearn/churn-modelling) · 10,000 rows · 14 columns · no nulls.

| Column | Type | Description | Used in model? |
|---|---|---|---|
| RowNumber | int | Row index | No (identifier) |
| CustomerId | int | Unique customer ID | No (identifier) |
| Surname | text | Customer surname | No (identifier) |
| CreditScore | int | Credit score (350–850) | Yes |
| Geography | text | France / Germany / Spain | Yes (one-hot encoded) |
| Gender | text | Male / Female | Yes (Male = 1) |
| Age | int | Age in years (18–92) | Yes |
| Tenure | int | Years with the bank (0–10) | Yes |
| Balance | float | Account balance (~36% are 0) | Yes |
| NumOfProducts | int | Number of bank products held (1–4) | Yes |
| HasCrCard | 0/1 | Has a credit card | Yes |
| IsActiveMember | 0/1 | Active member flag | Yes |
| EstimatedSalary | float | Estimated annual salary | Yes |
| **Exited** | 0/1 | **Target**: 1 = customer left the bank | Target |

## Engineered features (`src/features.py`)
| Feature | Definition | Why |
|---|---|---|
| BalanceZero | 1 if Balance == 0 | Zero-balance accounts behave differently |
| BalanceToSalary | Balance / EstimatedSalary | How much of the customer's wealth is held with the bank |
| AgeTenureRatio | Tenure / Age | Share of life spent as a customer (loyalty relative to age) |
| ProductsPerTenure | NumOfProducts / (Tenure + 1) | How fast products were added |
| Geography_France/Germany/Spain | One-hot | Country effect |

Class balance: 2,037 churned (20.37%), 7,963 stayed.
