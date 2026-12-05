"""Shared feature engineering."""
import pandas as pd
DROP = ["RowNumber", "CustomerId", "Surname"]
def build(df: pd.DataFrame):
    d = df.drop(columns=DROP).copy()
    d["BalanceZero"] = (d.Balance == 0).astype(int)
    d["BalanceToSalary"] = d.Balance / d.EstimatedSalary
    d["AgeTenureRatio"] = d.Tenure / d.Age
    d["ProductsPerTenure"] = d.NumOfProducts / (d.Tenure + 1)
    d["Gender"] = (d.Gender == "Male").astype(int)           # 1 = Male
    d = pd.get_dummies(d, columns=["Geography"], dtype=int)
    y = d.pop("Exited")
    return d, y
